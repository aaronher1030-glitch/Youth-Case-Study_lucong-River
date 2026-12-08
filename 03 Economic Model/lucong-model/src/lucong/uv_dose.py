"""UV dose-response: bench-curve fit, water-quality adjustment, and gates.

Curve form
----------
    LR(d) = LR_max * (1 - exp(-d / tau))

It passes through the origin, is strictly non-decreasing in dose, and
saturates. ``tau`` is found by a one-dimensional grid search and ``LR_max``
is the least-squares scale for each candidate ``tau`` -- no SciPy required.

Delivered dose is adjusted for measured water quality before the curve is
applied:

    d_eff = dose * (uvt / uvt_ref)^uvt_exponent * exp(-tss_beta * max(0, tss - tss_ref))

The hard gates (uvt_min, tss_max) are checked separately and never bent by
the adjustment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DoseResponse:
    lr_max: float
    tau: float
    uvt_ref: float
    uvt_exponent: float
    tss_ref: float
    tss_beta: float
    uvt_min: float
    tss_max: float
    n_points: int
    sse: float


@dataclass(frozen=True)
class UVResult:
    lr: float
    dose: float
    dose_effective: float
    gate_failed: bool
    reason: str | None


def _require_number(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def fit_dose_response(
    points,
    *,
    uvt_ref: float = 0.60,
    uvt_exponent: float = 1.0,
    tss_ref: float = 10.0,
    tss_beta: float = 0.05,
    uvt_min: float = 0.60,
    tss_max: float = 20.0,
    tau_grid: np.ndarray | None = None,
) -> DoseResponse:
    """Fit the saturating curve to (dose mJ/cm2, log10 reduction) pairs."""
    if not points:
        raise ValueError("at least two dose-response points are required")
    parsed = []
    for point in points:
        if len(point) != 2:
            raise ValueError("each dose-response point must be [dose, log_reduction]")
        dose = _require_number("dose", point[0])
        logred = _require_number("log reduction", point[1])
        if dose < 0 or logred < 0:
            raise ValueError("dose and log reduction must be non-negative")
        parsed.append((dose, logred))
    if len(parsed) < 2:
        raise ValueError("at least two dose-response points are required")

    doses = np.array([p[0] for p in parsed], dtype=float)
    logreds = np.array([p[1] for p in parsed], dtype=float)
    if len(np.unique(doses)) < 2:
        raise ValueError("dose-response points need at least two distinct doses")

    uvt_ref = _require_number("uvt_ref", uvt_ref)
    if uvt_ref <= 0:
        raise ValueError("uvt_ref must be positive")
    uvt_exponent = _require_number("uvt_exponent", uvt_exponent)
    tss_ref = _require_number("tss_ref", tss_ref)
    tss_beta = _require_number("tss_beta", tss_beta)
    uvt_min = _require_number("uvt_min", uvt_min)
    tss_max = _require_number("tss_max", tss_max)
    if not 0 <= uvt_min <= 1:
        raise ValueError("uvt_min must be a fraction from 0 to 1")
    if tss_max < 0:
        raise ValueError("tss_max must be non-negative")

    if tau_grid is None:
        tau_grid = np.geomspace(0.5, 1000.0, 4000)

    best: tuple[float, float, float] | None = None
    for tau in np.asarray(tau_grid, dtype=float):
        if tau <= 0 or not math.isfinite(float(tau)):
            continue
        basis = -np.expm1(-doses / tau)
        denom = float(np.dot(basis, basis))
        if denom <= 0:
            continue
        scale = float(np.dot(basis, logreds) / denom)
        if not math.isfinite(scale) or scale <= 0:
            continue
        sse = float(np.sum((scale * basis - logreds) ** 2))
        if best is None or sse < best[0] - 1e-15:
            best = (sse, scale, float(tau))

    if best is None:
        raise ValueError("could not fit a positive saturating dose-response curve")

    sse, lr_max, tau = best
    return DoseResponse(
        lr_max=lr_max,
        tau=tau,
        uvt_ref=uvt_ref,
        uvt_exponent=uvt_exponent,
        tss_ref=tss_ref,
        tss_beta=tss_beta,
        uvt_min=uvt_min,
        tss_max=tss_max,
        n_points=len(parsed),
        sse=sse,
    )


def log_reduction(dose: float, uvt: float, tss: float, response: DoseResponse) -> UVResult:
    """Return the fitted log reduction and gate status for one operating point."""
    dose = _require_number("dose", dose)
    uvt = _require_number("uvt", uvt)
    tss = _require_number("tss", tss)
    if dose < 0:
        raise ValueError("dose must be non-negative")
    if not 0.0 <= uvt <= 1.0:
        raise ValueError("uvt must be a fraction from 0 to 1")
    if tss < 0:
        raise ValueError("tss must be non-negative")

    reasons = []
    if uvt < response.uvt_min:
        reasons.append(f"uvt {uvt:.3f} < uvt_min {response.uvt_min:.3f}")
    if tss > response.tss_max:
        reasons.append(f"tss {tss:.1f} mg/L > tss_max {response.tss_max:.1f} mg/L")
    gate_failed = bool(reasons)

    ratio = uvt / response.uvt_ref
    dose_effective = (
        dose
        * ratio ** response.uvt_exponent
        * math.exp(-response.tss_beta * max(0.0, tss - response.tss_ref))
    )
    lr = response.lr_max * (-math.expm1(-dose_effective / response.tau))
    return UVResult(
        lr=lr,
        dose=dose,
        dose_effective=dose_effective,
        gate_failed=gate_failed,
        reason="; ".join(reasons) if reasons else None,
    )
