"""Capital and operating cost arithmetic.

Pure functions only: configuration-to-CostLine conversion lives in options.py.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass

from .crf import crf


@dataclass(frozen=True)
class CostLine:
    name: str
    value: float
    unit: str = "PHP"
    life_years: int | None = None


@dataclass(frozen=True)
class AnnualCost:
    capex_total: float
    contingency_amount: float
    capex_annualised: float
    opex_total: float
    annual_total: float


def quote_stats(values) -> dict[str, float]:
    """Aggregate three (or more) quotes into min / mid / max.

    ``mid`` is the median, so a single outlier cannot drag the adopted value.
    """
    quotes = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("quote values must be numbers")
        value = float(value)
        if not math.isfinite(value) or value < 0:
            raise ValueError("quote values must be finite and non-negative")
        quotes.append(value)
    if not quotes:
        raise ValueError("at least one quote is required")
    return {
        "min": min(quotes),
        "mid": float(statistics.median(quotes)),
        "max": max(quotes),
    }


def annualised_cost(
    capex_lines,
    opex_lines,
    contingency: float,
    sdr: float,
) -> AnnualCost:
    """A = sum(capex_i * (1+contingency) * CRF(sdr, life_i)) + sum(opex_j)."""
    if isinstance(contingency, bool) or not isinstance(contingency, (int, float)):
        raise ValueError("contingency must be a number")
    contingency = float(contingency)
    if not math.isfinite(contingency) or not 0.0 <= contingency <= 1.0:
        raise ValueError("contingency must be a fraction from 0 to 1")
    if isinstance(sdr, bool) or not isinstance(sdr, (int, float)):
        raise ValueError("sdr must be a number")
    sdr = float(sdr)
    if not math.isfinite(sdr) or sdr < 0:
        raise ValueError("sdr must be a finite non-negative rate")

    capex_total = 0.0
    capex_annualised = 0.0
    for line in capex_lines:
        if line.value < 0:
            raise ValueError(f"capex line {line.name!r} must be non-negative")
        if line.life_years is None or line.life_years <= 0:
            raise ValueError(f"capex line {line.name!r} needs a positive asset life")
        capex_total += line.value
        capex_annualised += line.value * (1.0 + contingency) * crf(sdr, line.life_years)

    opex_total = 0.0
    for line in opex_lines:
        if line.value < 0:
            raise ValueError(f"opex line {line.name!r} must be non-negative")
        opex_total += line.value

    return AnnualCost(
        capex_total=capex_total,
        contingency_amount=contingency * capex_total,
        capex_annualised=capex_annualised,
        opex_total=opex_total,
        annual_total=capex_annualised + opex_total,
    )
