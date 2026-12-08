"""Capital recovery factor."""

from __future__ import annotations

import math


def crf(rate: float, years: int) -> float:
    """Capital recovery factor: r(1+r)^n / ((1+r)^n - 1).

    Uses a numerically stable form and returns 1/n exactly at r = 0.
    """
    if isinstance(years, bool) or not isinstance(years, int):
        raise ValueError("years must be an integer")
    if years <= 0:
        raise ValueError("years must be positive")
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise ValueError("rate must be a number")
    if not math.isfinite(rate):
        raise ValueError("rate must be finite")
    if rate < 0:
        raise ValueError("rate must be non-negative")
    if rate == 0:
        return 1.0 / years
    return rate / (-math.expm1(-years * math.log1p(rate)))
