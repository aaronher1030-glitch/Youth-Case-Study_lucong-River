"""One-at-a-time sensitivity: +/-20% on continuous inputs."""

from __future__ import annotations

import math

import pandas as pd

from .config import Config
from .options import evaluate_all, top_option


def _is_sensitive_number(key: str, value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if key.startswith("life_") or key in {"horizon_years"}:
        # Asset lives and year counts are discrete; a +/-20% draw would be a
        # different design, not a sensitivity test on the same design.
        return False
    return math.isfinite(float(value)) and float(value) > 0.0


def one_at_a_time(
    cfg: Config,
    *,
    focal: str = "uv_outlet",
    delta: float = 0.20,
) -> pd.DataFrame:
    if not 0 < delta < 1:
        raise ValueError("delta must be a fraction between 0 and 1")

    base_results = evaluate_all(cfg)
    base_by_key = {result.key: result for result in base_results}
    base_top = top_option(base_results)
    base_top_key = base_top.key if base_top else None
    if base_by_key.get(focal) is None or base_by_key[focal].CE is None:
        focal = base_top_key or focal
    focal_base = base_by_key.get(focal).CE if base_by_key.get(focal) else None

    rows = []
    for key, inp in cfg.inputs.items():
        if not _is_sensitive_number(key, inp.value):
            continue
        value = float(inp.value)
        low_cfg = cfg.with_value(key, value * (1.0 - delta))
        high_cfg = cfg.with_value(key, value * (1.0 + delta))
        try:
            low_results = evaluate_all(low_cfg)
            high_results = evaluate_all(high_cfg)
        except (ValueError, ZeroDivisionError):
            continue

        low_map = {result.key: result.CE for result in low_results}
        high_map = {result.key: result.CE for result in high_results}
        low_ce = low_map.get(focal)
        high_ce = high_map.get(focal)
        if low_ce is None or high_ce is None or focal_base is None:
            continue

        low_top = top_option(low_results)
        high_top = top_option(high_results)
        low_top_key = low_top.key if low_top else None
        high_top_key = high_top.key if high_top else None

        rows.append(
            {
                "input": key,
                "focal_option": focal,
                "base_CE": float(focal_base),
                "low_CE": float(low_ce),
                "high_CE": float(high_ce),
                "low_change": float(low_ce - focal_base),
                "high_change": float(high_ce - focal_base),
                "swing": float(abs(high_ce - low_ce)),
                "top_base": base_top_key,
                "top_low": low_top_key,
                "top_high": high_top_key,
                "top_changed": (low_top_key != base_top_key) or (high_top_key != base_top_key),
            }
        )

    if not rows:
        return pd.DataFrame(
            columns=[
                "input",
                "focal_option",
                "base_CE",
                "low_CE",
                "high_CE",
                "low_change",
                "high_change",
                "swing",
                "top_base",
                "top_low",
                "top_high",
                "top_changed",
            ]
        )
    return pd.DataFrame(rows).sort_values("swing", ascending=False).reset_index(drop=True)
