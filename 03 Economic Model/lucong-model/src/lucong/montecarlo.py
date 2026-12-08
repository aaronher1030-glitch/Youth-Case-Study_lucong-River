"""Seeded Monte Carlo for cost-effectiveness and decision-rule probability."""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import Config
from .costs import quote_stats
from .crf import crf
from .decision import load_decision
from .options import (
    CAPEX_LIFE,
    DIGESTER_CAPEX,
    DIGESTER_OPEX,
    PERMIT_OPEX,
    PRETREAT_CAPEX,
    PRETREAT_OPEX,
    UV_CAPEX,
    UV_OPEX,
    WETLAND_CAPEX,
    WETLAND_OPEX,
    dose_response_from_config,
)

DRAW_KEYS = [
    "s_outlet",
    "q_outlet",
    "uvt",
    "tss",
    "uv_dose",
    "s_piggery",
    "compliance_uplift",
    "digester_log_reduction",
    "wetland_removal",
]

ALL_CAPEX = sorted(
    set(UV_CAPEX + PRETREAT_CAPEX + DIGESTER_CAPEX + WETLAND_CAPEX)
)
ALL_OPEX = sorted(set(UV_OPEX + PRETREAT_OPEX + DIGESTER_OPEX + WETLAND_OPEX + PERMIT_OPEX))

OPTION_ORDER = ["uv_outlet", "uv_pretreat", "permit_only", "digester", "wetland", "do_nothing"]


@dataclass
class MCResult:
    draws: pd.DataFrame
    summary: pd.DataFrame
    seed: int
    n: int
    rule_locked: bool


def _distribution(cfg: Config, key: str):
    inp = cfg.input(key)
    if len(inp.quotes) >= 2 and len({round(q, 9) for q in inp.quotes}) >= 2:
        stats = quote_stats(inp.quotes)
        return {"min": stats["min"], "mode": stats["mid"], "max": stats["max"]}
    if inp.dist:
        return inp.dist
    return None


def _sample(rng: np.random.Generator, dist, n: int, fallback: float) -> np.ndarray:
    if dist is None:
        return np.full(n, float(fallback))
    return rng.triangular(float(dist["min"]), float(dist["mode"]), float(dist["max"]), n)


def _annual_cost_array(cfg: Config, draws: dict[str, np.ndarray], capex_names, opex_names) -> np.ndarray:
    sdr = cfg.get_float("sdr")
    contingency = cfg.get_float("contingency")
    total = np.zeros_like(next(iter(draws.values())))
    for name in capex_names:
        life = cfg.get_int(CAPEX_LIFE[name])
        total = total + draws[f"capex_{name}"] * (1.0 + contingency) * crf(sdr, life)
    for name in opex_names:
        total = total + draws[f"opex_{name}"]
    return total


def _safe_stats(values: np.ndarray) -> dict[str, float]:
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return {"mean": float("nan"), "median": float("nan"), "p05": float("nan"), "p95": float("nan")}
    return {
        "mean": float(np.mean(finite)),
        "median": float(np.median(finite)),
        "p05": float(np.percentile(finite, 5)),
        "p95": float(np.percentile(finite, 95)),
    }


def simulate(cfg: Config, n: int | None = None, seed: int | None = None) -> MCResult:
    n = int(n if n is not None else cfg.run.get("n_draws", 10000))
    if n <= 0:
        raise ValueError("n_draws must be positive")
    seed = int(seed if seed is not None else cfg.run.get("seed", 2026))
    rng = np.random.default_rng(seed)

    draws: dict[str, np.ndarray] = {}
    for key in DRAW_KEYS:
        draws[key] = _sample(rng, _distribution(cfg, key), n, cfg.get_float(key))
    for name in ALL_CAPEX:
        key = f"capex_{name}"
        draws[key] = _sample(rng, _distribution(cfg, key), n, cfg.get_float(key))
    for name in ALL_OPEX:
        key = f"opex_{name}"
        draws[key] = _sample(rng, _distribution(cfg, key), n, cfg.get_float(key))

    mc_raw = cfg.raw.get("montecarlo", {}) or {}
    lr_factor = _sample(rng, mc_raw.get("uv_lr_factor"), n, 1.0)
    tau_factor = _sample(rng, mc_raw.get("uv_tau_factor"), n, 1.0)

    response = dose_response_from_config(cfg)
    lr_max = response.lr_max * lr_factor
    tau = response.tau * tau_factor

    s = draws["s_outlet"]
    q = draws["q_outlet"]
    uvt = draws["uvt"]
    tss = draws["tss"]
    dose = draws["uv_dose"]
    s_pig = draws["s_piggery"]
    uplift = draws["compliance_uplift"]
    dig_lr = draws["digester_log_reduction"]
    wet_removal = draws["wetland_removal"]

    f = np.minimum(q, cfg.get_float("uv_capacity_m3d")) / q
    ratio = uvt / response.uvt_ref
    base_factor = ratio ** response.uvt_exponent

    def uv_arrays(tss_eff: np.ndarray):
        dose_eff = dose * base_factor * np.exp(
            -response.tss_beta * np.maximum(0.0, tss_eff - response.tss_ref)
        )
        lr = lr_max * (-np.expm1(-dose_eff / tau))
        removal = 1.0 - 10.0 ** (-lr)
        pp = 100.0 * s * f * removal
        gate = (uvt < response.uvt_min) | (tss_eff > response.tss_max)
        return lr, removal, pp, gate

    tss_clean = np.minimum(tss, cfg.get_float("pretreat_tss_out"))
    lr_out, rem_out, pp_out, gate_out = uv_arrays(tss)
    lr_pre, rem_pre, pp_pre, gate_pre = uv_arrays(tss_clean)

    cost_out = _annual_cost_array(cfg, draws, UV_CAPEX, UV_OPEX)
    cost_pre = _annual_cost_array(
        cfg, draws, UV_CAPEX + PRETREAT_CAPEX, UV_OPEX + PRETREAT_OPEX
    )
    cost_permit = _annual_cost_array(cfg, draws, [], PERMIT_OPEX)
    cost_dig = _annual_cost_array(cfg, draws, DIGESTER_CAPEX, DIGESTER_OPEX)
    cost_wet = _annual_cost_array(cfg, draws, WETLAND_CAPEX, WETLAND_OPEX)

    pp_permit = 100.0 * s_pig * uplift
    pp_dig = 100.0 * s_pig * (1.0 - 10.0 ** (-dig_lr))
    pp_wet = 100.0 * s * wet_removal

    def ce(cost: np.ndarray, pp: np.ndarray) -> np.ndarray:
        out = np.full(n, np.nan)
        mask = pp > 0
        out[mask] = cost[mask] / pp[mask]
        return out

    columns = {
        "uv_outlet": (pp_out, ce(cost_out, pp_out), gate_out),
        "uv_pretreat": (pp_pre, ce(cost_pre, pp_pre), gate_pre),
        "permit_only": (pp_permit, ce(cost_permit, pp_permit), np.zeros(n, dtype=bool)),
        "digester": (pp_dig, ce(cost_dig, pp_dig), np.zeros(n, dtype=bool)),
        "wetland": (pp_wet, ce(cost_wet, pp_wet), np.zeros(n, dtype=bool)),
        "do_nothing": (np.zeros(n), np.full(n, np.nan), np.zeros(n, dtype=bool)),
    }

    rule = load_decision(cfg.decision_path)
    clears = {
        "uv_outlet": (~gate_out)
        & (s >= rule.s_outlet_min)
        & (f >= rule.f_min)
        & (rem_out >= rule.R_min)
        & (uvt >= rule.uvt_min)
        & (tss <= rule.tss_max),
        "uv_pretreat": (~gate_pre)
        & (s >= rule.s_outlet_min)
        & (f >= rule.f_min)
        & (rem_pre >= rule.R_min)
        & (uvt >= rule.uvt_min)
        & (tss_clean <= rule.tss_max),
    }

    ce_matrix = np.column_stack([columns[key][1] for key in OPTION_ORDER])
    finite = np.isfinite(ce_matrix)
    any_valid = finite.any(axis=1)
    best = np.full(n, -1, dtype=int)
    if any_valid.any():
        masked = np.where(finite, ce_matrix, np.inf)
        best[any_valid] = np.argmin(masked[any_valid], axis=1)

    rows = []
    for index, key in enumerate(OPTION_ORDER):
        pp, ce_values, gate = columns[key]
        ce_stats = _safe_stats(ce_values)
        pp_stats = _safe_stats(pp)
        if key in clears:
            p_clear = float(np.mean(clears[key]))
        else:
            p_clear = float("nan")
        rows.append(
            {
                "option": key,
                "mean_CE": ce_stats["mean"],
                "median_CE": ce_stats["median"],
                "p05_CE": ce_stats["p05"],
                "p95_CE": ce_stats["p95"],
                "mean_pp": pp_stats["mean"],
                "p05_pp": pp_stats["p05"],
                "p95_pp": pp_stats["p95"],
                "p_cheapest": float(np.mean(best[any_valid] == index)) if any_valid.any() else float("nan"),
                "p_clears_rule": p_clear,
                "gate_frequency": float(np.mean(gate)),
                "n_draws": n,
            }
        )
    summary = pd.DataFrame(rows)

    draw_frame = pd.DataFrame(
        {
            "draw": np.arange(1, n + 1),
            **{key: draws[key] for key in DRAW_KEYS},
            **{f"{key}_pp": columns[key][0] for key in OPTION_ORDER},
            **{f"{key}_CE": columns[key][1] for key in OPTION_ORDER},
        }
    )
    return MCResult(draws=draw_frame, summary=summary, seed=seed, n=n, rule_locked=rule.locked)
