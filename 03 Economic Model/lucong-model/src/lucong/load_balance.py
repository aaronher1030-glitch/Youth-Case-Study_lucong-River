"""Station load balance: outlet share, treated fraction, outlet removal."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class LoadBalance:
    s_outlet: float
    treated_fraction: float
    removal: float
    delta: float
    c_end: float
    pp: float


def _unit_interval(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be a finite fraction from 0 to 1")
    return value


def treated_fraction(q_outlet_m3d: float, uv_capacity_m3d: float) -> float:
    """f = min(q_outlet, capacity) / q_outlet."""
    if isinstance(q_outlet_m3d, bool) or not isinstance(q_outlet_m3d, (int, float)):
        raise ValueError("q_outlet must be a number")
    if isinstance(uv_capacity_m3d, bool) or not isinstance(uv_capacity_m3d, (int, float)):
        raise ValueError("uv_capacity must be a number")
    q = float(q_outlet_m3d)
    cap = float(uv_capacity_m3d)
    if not math.isfinite(q) or q <= 0:
        raise ValueError("q_outlet must be positive")
    if not math.isfinite(cap) or cap < 0:
        raise ValueError("uv_capacity must be non-negative")
    return min(q, cap) / q


def compute(s_outlet: float, f: float, R: float, c0_fc: float) -> LoadBalance:
    """delta = s_outlet * f * R; C_end = c0 * (1 - delta); pp = 100 * delta."""
    s = _unit_interval("s_outlet", s_outlet)
    f = _unit_interval("f", f)
    r = _unit_interval("R", R)
    if isinstance(c0_fc, bool) or not isinstance(c0_fc, (int, float)):
        raise ValueError("c0_fc must be a number")
    c0 = float(c0_fc)
    if not math.isfinite(c0) or c0 < 0:
        raise ValueError("c0_fc must be finite and non-negative")

    delta = s * f * r
    c_end = c0 * (1.0 - delta)
    if c_end < 0:  # defensive; should be unreachable for valid fractions
        c_end = 0.0
    return LoadBalance(
        s_outlet=s,
        treated_fraction=f,
        removal=r,
        delta=delta,
        c_end=c_end,
        pp=100.0 * delta,
    )
