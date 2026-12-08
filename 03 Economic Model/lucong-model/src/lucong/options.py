"""Intervention options and their cost-effectiveness.

Options
-------
uv_outlet     UV at the candidate outlet, with shut-off and telemetry.
uv_pretreat   Same, plus screening/settling ahead of UV to pass the TSS gate.
permit_only   No treatment; station change only from operator compliance.
digester      Source-side covered anaerobic digester (partial source reduction).
wetland       Outlet constructed wetland (literature removal range).
do_nothing    Zero cost, zero reduction: the comparison baseline.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .config import Config
from .costs import AnnualCost, CostLine, annualised_cost
from .decision import DecisionRule, OutletEvaluation, decide, evaluate_outlet
from .load_balance import compute, treated_fraction
from .uv_dose import DoseResponse, fit_dose_response, log_reduction

CAPEX_LIFE = {
    "uv_reactor": "life_uv_reactor",
    "lamps_first_set": "life_lamps",
    "pretreatment": "life_pretreatment",
    "shutoff_valve": "life_shutoff_valve",
    "telemetry_sensors": "life_telemetry",
    "installation": "life_installation",
    "civil_works": "life_civil_works",
    "digester": "life_digester",
    "wetland": "life_wetland",
}

UV_CAPEX = [
    "uv_reactor",
    "lamps_first_set",
    "shutoff_valve",
    "telemetry_sensors",
    "installation",
    "civil_works",
]
UV_OPEX = [
    "lamp_replacement",
    "cleaning_labour",
    "power",
    "telemetry_subscription",
    "lab_tests",
    "monitoring_labour",
]
PRETREAT_CAPEX = ["pretreatment"]
PRETREAT_OPEX = ["pretreatment"]
DIGESTER_CAPEX = ["digester"]
DIGESTER_OPEX = ["digester"]
WETLAND_CAPEX = ["wetland"]
WETLAND_OPEX = ["wetland"]
PERMIT_OPEX = ["permit_admin"]

# Inputs whose evidence status determines the option's label.
UV_INPUTS = [
    "s_outlet",
    "q_outlet",
    "uvt",
    "tss",
    "uv_dose",
    "uv_dose_points",
    "uv_capacity_m3d",
]
PERMIT_INPUTS = ["s_piggery", "compliance_uplift"]
DIGESTER_INPUTS = ["s_piggery", "digester_log_reduction"]
WETLAND_INPUTS = ["s_outlet", "wetland_removal"]


@dataclass
class OptionResult:
    key: str
    label: str
    capex_total: float
    contingency_amount: float
    capex_annualised: float
    opex_total: float
    annual_cost: float
    s_outlet: float | None
    f: float | None
    lr: float | None
    removal: float | None
    uvt: float | None
    tss_eff: float | None
    delta: float
    c_end: float
    pp: float
    CE: float | None
    CL: float | None
    gate_failed: bool
    gate_reason: str | None
    rule_applicable: bool
    evidence: str
    notes: list[str] = field(default_factory=list)
    rule_outcome: str | None = None
    rank: int | None = None


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

def _capex_line(cfg: Config, name: str) -> CostLine:
    if name not in CAPEX_LIFE:
        raise ValueError(f"unknown capex line {name!r}")
    return CostLine(
        name=name,
        value=cfg.get_float(f"capex_{name}"),
        life_years=cfg.get_int(CAPEX_LIFE[name]),
    )


def _opex_line(cfg: Config, name: str) -> CostLine:
    return CostLine(name=name, value=cfg.get_float(f"opex_{name}"))


def _cost_block(cfg: Config, capex_names, opex_names) -> AnnualCost:
    return annualised_cost(
        [_capex_line(cfg, name) for name in capex_names],
        [_opex_line(cfg, name) for name in opex_names],
        contingency=cfg.get_float("contingency"),
        sdr=cfg.get_float("sdr"),
    )


def dose_response_from_config(cfg: Config) -> DoseResponse:
    return fit_dose_response(
        cfg.get("uv_dose_points"),
        uvt_ref=cfg.get_float("uvt_ref"),
        uvt_exponent=cfg.get_float("uvt_exponent"),
        tss_ref=cfg.get_float("tss_ref"),
        tss_beta=cfg.get_float("tss_beta"),
        uvt_min=cfg.get_float("uvt_min"),
        tss_max=cfg.get_float("uv_tss_max"),
    )


def _evidence(cfg: Config, keys) -> str:
    statuses = {cfg.input(key).status for key in keys}
    if "pending" in statuses:
        return "pending"
    if "assumed" in statuses:
        return "assumed"
    if "literature" in statuses:
        return "literature"
    return "sourced"


def _ce(annual_cost: float, pp: float) -> float | None:
    if pp <= 0:
        return None
    value = annual_cost / pp
    return value if math.isfinite(value) else None


# ---------------------------------------------------------------------------
# Option builders
# ---------------------------------------------------------------------------

def _uv_option(
    cfg: Config,
    *,
    key: str,
    label: str,
    pretreat: bool,
    response: DoseResponse,
) -> OptionResult:
    c0 = cfg.get_float("c0_fc")
    s_outlet = cfg.get_float("s_outlet")
    q_outlet = cfg.get_float("q_outlet")
    capacity = cfg.get_float("uv_capacity_m3d")
    uvt = cfg.get_float("uvt")
    tss = cfg.get_float("tss")
    dose = cfg.get_float("uv_dose")

    f = treated_fraction(q_outlet, capacity)
    tss_eff = tss
    notes: list[str] = []
    if pretreat:
        pretreat_tss = cfg.get_float("pretreat_tss_out")
        tss_eff = min(tss, pretreat_tss)
        notes.append(
            f"pretreatment lowers TSS from {tss:g} to {tss_eff:g} mg/L before the UV gate"
        )

    uv = log_reduction(dose, uvt, tss_eff, response)
    removal = 1.0 - 10.0 ** (-uv.lr)
    balance = compute(s_outlet, f, removal, c0)

    capex_names = UV_CAPEX + (PRETREAT_CAPEX if pretreat else [])
    opex_names = UV_OPEX + (PRETREAT_OPEX if pretreat else [])
    cost = _cost_block(cfg, capex_names, opex_names)

    if uv.gate_failed:
        notes.append(f"gate failed: {uv.reason}; option is reported but not ranked")
    if uv.lr > 0 and f > 0:
        cl = cost.annual_total / (f * uv.lr)
    else:
        cl = None

    return OptionResult(
        key=key,
        label=label,
        capex_total=cost.capex_total,
        contingency_amount=cost.contingency_amount,
        capex_annualised=cost.capex_annualised,
        opex_total=cost.opex_total,
        annual_cost=cost.annual_total,
        s_outlet=s_outlet,
        f=f,
        lr=uv.lr,
        removal=removal,
        uvt=uvt,
        tss_eff=tss_eff,
        delta=balance.delta,
        c_end=balance.c_end,
        pp=balance.pp,
        CE=_ce(cost.annual_total, balance.pp),
        CL=cl,
        gate_failed=uv.gate_failed,
        gate_reason=uv.reason,
        rule_applicable=True,
        evidence=_evidence(cfg, UV_INPUTS),
        notes=notes,
    )


def _permit_option(cfg: Config) -> OptionResult:
    c0 = cfg.get_float("c0_fc")
    s_piggery = cfg.get_float("s_piggery")
    uplift = cfg.get_float("compliance_uplift")
    delta = s_piggery * uplift
    pp = 100.0 * delta
    cost = _cost_block(cfg, [], PERMIT_OPEX)
    return OptionResult(
        key="permit_only",
        label="Permit only (no treatment)",
        capex_total=cost.capex_total,
        contingency_amount=cost.contingency_amount,
        capex_annualised=cost.capex_annualised,
        opex_total=cost.opex_total,
        annual_cost=cost.annual_total,
        s_outlet=None,
        f=None,
        lr=None,
        removal=None,
        uvt=None,
        tss_eff=None,
        delta=delta,
        c_end=c0 * (1.0 - delta),
        pp=pp,
        CE=_ce(cost.annual_total, pp),
        CL=None,
        gate_failed=False,
        gate_reason=None,
        rule_applicable=False,
        evidence=_evidence(cfg, PERMIT_INPUTS),
        notes=[
            "decision D12: illustrative until ordinance and compliance evidence exist",
            "outlet decision rule does not apply to this route",
        ],
    )


def _digester_option(cfg: Config) -> OptionResult:
    c0 = cfg.get_float("c0_fc")
    s_piggery = cfg.get_float("s_piggery")
    lr = cfg.get_float("digester_log_reduction")
    removal = 1.0 - 10.0 ** (-lr)
    delta = s_piggery * removal
    pp = 100.0 * delta
    cost = _cost_block(cfg, DIGESTER_CAPEX, DIGESTER_OPEX)
    return OptionResult(
        key="digester",
        label="Source-side digester",
        capex_total=cost.capex_total,
        contingency_amount=cost.contingency_amount,
        capex_annualised=cost.capex_annualised,
        opex_total=cost.opex_total,
        annual_cost=cost.annual_total,
        s_outlet=None,
        f=None,
        lr=lr,
        removal=removal,
        uvt=None,
        tss_eff=None,
        delta=delta,
        c_end=c0 * (1.0 - delta),
        pp=pp,
        CE=_ce(cost.annual_total, pp),
        CL=None,
        gate_failed=False,
        gate_reason=None,
        rule_applicable=False,
        evidence=_evidence(cfg, DIGESTER_INPUTS),
        notes=[
            f"modelled as a partial source reduction of {removal:.4f} at {lr:g} log10",
            "outlet decision rule does not apply to this route",
        ],
    )


def _wetland_option(cfg: Config) -> OptionResult:
    c0 = cfg.get_float("c0_fc")
    s_outlet = cfg.get_float("s_outlet")
    removal = cfg.get_float("wetland_removal")
    delta = s_outlet * removal
    pp = 100.0 * delta
    cost = _cost_block(cfg, WETLAND_CAPEX, WETLAND_OPEX)
    return OptionResult(
        key="wetland",
        label="Outlet constructed wetland",
        capex_total=cost.capex_total,
        contingency_amount=cost.contingency_amount,
        capex_annualised=cost.capex_annualised,
        opex_total=cost.opex_total,
        annual_cost=cost.annual_total,
        s_outlet=s_outlet,
        f=None,
        lr=None,
        removal=removal,
        uvt=None,
        tss_eff=None,
        delta=delta,
        c_end=c0 * (1.0 - delta),
        pp=pp,
        CE=_ce(cost.annual_total, pp),
        CL=None,
        gate_failed=False,
        gate_reason=None,
        rule_applicable=False,
        evidence=_evidence(cfg, WETLAND_INPUTS),
        notes=[
            "retention-time footprint is not yet sized; flag before ranking",
            "outlet decision rule does not apply to this route",
        ],
    )


def _do_nothing_option(cfg: Config) -> OptionResult:
    c0 = cfg.get_float("c0_fc")
    return OptionResult(
        key="do_nothing",
        label="Do nothing (current practice)",
        capex_total=0.0,
        contingency_amount=0.0,
        capex_annualised=0.0,
        opex_total=0.0,
        annual_cost=0.0,
        s_outlet=None,
        f=None,
        lr=None,
        removal=None,
        uvt=None,
        tss_eff=None,
        delta=0.0,
        c_end=c0,
        pp=0.0,
        CE=None,
        CL=None,
        gate_failed=False,
        gate_reason=None,
        rule_applicable=False,
        evidence="sourced",
        notes=["CE is undefined at pp = 0; ranked last"],
    )


# ---------------------------------------------------------------------------
# Evaluation and ranking
# ---------------------------------------------------------------------------

def evaluate_all(cfg: Config, response: DoseResponse | None = None) -> list[OptionResult]:
    if response is None:
        response = dose_response_from_config(cfg)
    results = [
        _uv_option(cfg, key="uv_outlet", label="UV at outlet", pretreat=False, response=response),
        _uv_option(
            cfg,
            key="uv_pretreat",
            label="UV at outlet + pretreatment",
            pretreat=True,
            response=response,
        ),
        _permit_option(cfg),
        _digester_option(cfg),
        _wetland_option(cfg),
        _do_nothing_option(cfg),
    ]
    return rank_options(results)


def _eligible(result: OptionResult) -> bool:
    return (
        not result.gate_failed
        and result.pp > 0
        and result.CE is not None
        and math.isfinite(result.CE)
    )


def rank_options(results) -> list[OptionResult]:
    results = list(results)
    ordered: list[OptionResult] = []
    remaining = list(results)
    while True:
        best = None
        for result in remaining:
            if not _eligible(result):
                continue
            if best is None or result.CE < best.CE:
                best = result
        if best is None:
            break
        ordered.append(best)
        remaining.remove(best)
    remaining.sort(key=lambda r: (not r.gate_failed, r.pp <= 0, r.key))
    ordered.extend(remaining)
    for index, result in enumerate(ordered, start=1):
        result.rank = index
    return ordered


def top_option(results) -> OptionResult | None:
    for result in results:
        if _eligible(result):
            return result
    return None


def apply_rule(rule: DecisionRule, results) -> str:
    """Evaluate the pre-registered rule and stamp each outlet option."""
    evaluations: list[OutletEvaluation] = []
    for result in results:
        if not result.rule_applicable:
            continue
        evaluation = evaluate_outlet(
            rule,
            label=result.key,
            s_outlet=result.s_outlet,
            f=result.f,
            R=result.removal,
            uvt=result.uvt,
            tss=result.tss_eff,
        )
        result.rule_outcome = evaluation.outcome
        evaluations.append(evaluation)
    return decide(rule, evaluations)
