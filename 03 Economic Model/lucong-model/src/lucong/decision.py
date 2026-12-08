"""Pre-registered decision rule and outlet outcomes."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml


class DecisionLockedError(RuntimeError):
    """Raised when the rule is evaluated while locked: false."""


@dataclass(frozen=True)
class DecisionRule:
    locked: bool
    s_outlet_min: float
    f_min: float
    R_min: float
    uvt_min: float
    tss_max: float

    def require_locked(self) -> None:
        if not self.locked:
            raise DecisionLockedError(
                "decision rule is not locked (config/decision.yaml locked: false); "
                "finish decision D10 and set locked: true before evaluating it"
            )


@dataclass(frozen=True)
class OutletEvaluation:
    label: str
    outcome: str
    reasons: list[str]
    passed: dict[str, bool]


def _fraction(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be a fraction from 0 to 1")
    return value


def load_decision(path: str | Path) -> DecisionRule:
    path = Path(path)
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"decision file not found: {path}") from exc
    outlet = raw.get("outlet_selection") or {}
    gates = raw.get("gates") or {}
    try:
        rule = DecisionRule(
            locked=bool(raw.get("locked", False)),
            s_outlet_min=_fraction("s_outlet_min", outlet["s_outlet_min"]),
            f_min=_fraction("f_min", outlet["f_min"]),
            R_min=_fraction("R_min", outlet["R_min"]),
            uvt_min=_fraction("uvt_min", gates["uvt_min"]),
            tss_max=float(gates["tss_max"]),
        )
    except KeyError as exc:
        raise ValueError(f"decision file {path} is missing key {exc}") from exc
    if rule.tss_max < 0:
        raise ValueError("tss_max must be non-negative")
    return rule


def evaluate_outlet(
    rule: DecisionRule,
    *,
    label: str,
    s_outlet: float,
    f: float,
    R: float,
    uvt: float,
    tss: float,
) -> OutletEvaluation:
    rule.require_locked()
    s_outlet = _fraction("s_outlet", s_outlet)
    f = _fraction("f", f)
    R = _fraction("R", R)
    uvt = _fraction("uvt", uvt)
    if tss < 0:
        raise ValueError("tss must be non-negative")

    passed = {
        "s_outlet": s_outlet >= rule.s_outlet_min,
        "f": f >= rule.f_min,
        "R": R >= rule.R_min,
        "uvt": uvt >= rule.uvt_min,
        "tss": tss <= rule.tss_max,
    }
    reasons = []
    if not passed["s_outlet"]:
        reasons.append(f"s_outlet {s_outlet:.3f} < {rule.s_outlet_min:.3f}")
    if not passed["f"]:
        reasons.append(f"f {f:.3f} < {rule.f_min:.3f}")
    if not passed["R"]:
        reasons.append(f"R {R:.4f} < {rule.R_min:.4f}")
    if not passed["uvt"]:
        reasons.append(f"uvt {uvt:.3f} < {rule.uvt_min:.3f}")
    if not passed["tss"]:
        reasons.append(f"tss {tss:.1f} > {rule.tss_max:.1f}")

    outcome = "install" if all(passed.values()) else "re-target"
    return OutletEvaluation(label=label, outcome=outcome, reasons=reasons, passed=passed)


def decide(rule: DecisionRule, evaluations: Iterable[OutletEvaluation]) -> str:
    """Portfolio outcome: install, re-target, or permit-route."""
    rule.require_locked()
    evaluations = list(evaluations)
    if any(e.outcome == "install" for e in evaluations):
        return "install"
    if any(e.passed.get("s_outlet", False) for e in evaluations):
        return "re-target"
    return "permit-route"
