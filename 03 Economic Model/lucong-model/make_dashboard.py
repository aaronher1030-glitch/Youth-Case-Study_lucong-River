"""Build the self-contained dashboard from the latest model outputs.

Usage (from lucong-model/):
    python make_dashboard.py
    python make_dashboard.py --run outputs/proxy-demo --out web/dashboard.html

The page embeds its data, so it opens from the filesystem with no server and no
network access. Every number comes from the model outputs, not from the template.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lucong.config import load_config  # noqa: E402
from lucong.options import (  # noqa: E402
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
    evaluate_all,
)

BASE = ROOT / "config" / "base.yaml"

OPTION_COSTS = {
    "uv_outlet": (UV_CAPEX, UV_OPEX),
    "uv_pretreat": (UV_CAPEX + PRETREAT_CAPEX, UV_OPEX + PRETREAT_OPEX),
    "permit_only": ([], PERMIT_OPEX),
    "digester": (DIGESTER_CAPEX, DIGESTER_OPEX),
    "wetland": (WETLAND_CAPEX, WETLAND_OPEX),
    "do_nothing": ([], []),
}

INTERVENTION_X = {
    "uv_outlet": 0.62,
    "uv_pretreat": 0.62,
    "permit_only": 0.31,
    "digester": 0.31,
    "wetland": 0.62,
    "do_nothing": 0.99,
}

HEADLINES = {
    "uv_outlet": "Ultraviolet disinfection at the candidate outlet",
    "uv_pretreat": "UV with screening and settling ahead of the reactor",
    "permit_only": "Permit route: no treatment, compliance uplift only",
    "digester": "Covered anaerobic digester at the piggery source",
    "wetland": "Constructed wetland polishing the outlet discharge",
    "do_nothing": "Current practice, used as the comparison baseline",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def optional_float(value: str | None) -> float | None:
    if value is None or value == "" or value.lower() == "nan":
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return number if np.isfinite(number) else None


def histogram(values: np.ndarray, bins: int = 26) -> dict:
    finite = values[np.isfinite(values)]
    if finite.size < 5:
        return {"bins": [], "counts": [], "p05": None, "median": None, "p95": None}
    low, high = np.percentile(finite, [1, 99])
    if high <= low:
        high = low + 1.0
    counts, edges = np.histogram(finite, bins=bins, range=(low, high))
    return {
        "bins": [float(edge) for edge in edges],
        "counts": [int(count) for count in counts],
        "p05": float(np.percentile(finite, 5)),
        "median": float(np.median(finite)),
        "p95": float(np.percentile(finite, 95)),
    }


def build(run_dir: Path) -> dict:
    manifest = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    scenario_paths: list[Path] = []
    for source in manifest.get("config_sources", [])[1:]:
        path = Path(source)
        if not path.is_absolute():
            path = ROOT / path
        if path.exists():
            scenario_paths.append(path)
    if not scenario_paths:
        raise SystemExit(
            f"{run_dir / 'run.json'} has no scenario overlay; "
            "the dashboard needs a scenario to reconstruct the option inputs"
        )
    cfg = load_config(BASE, scenario_paths)
    results = evaluate_all(cfg)
    response = dose_response_from_config(cfg)

    options_csv = read_csv(run_dir / "options.csv")
    mc_rows = read_csv(run_dir / "montecarlo.csv")
    sens_rows = read_csv(run_dir / "sensitivity.csv")
    draws = read_csv(run_dir / "montecarlo_draws.csv")

    by_key = {row["key"]: row for row in options_csv}
    option_payload = []
    for result in results:
        row = by_key.get(result.key, {})
        capex_names, opex_names = OPTION_COSTS[result.key]
        option_payload.append(
            {
                "key": result.key,
                "label": result.label,
                "headline": HEADLINES[result.key],
                "rank": result.rank,
                "annual_cost": result.annual_cost,
                "pp": result.pp,
                "c_end": result.c_end,
                "CE": result.CE,
                "CL": result.CL,
                "gate_failed": result.gate_failed,
                "gate_reason": result.gate_reason,
                "rule_applicable": result.rule_applicable,
                "evidence": result.evidence,
                "cost": {
                    "capex": [
                        {
                            "name": name,
                            "value": cfg.get_float(f"capex_{name}"),
                            "life": cfg.get_int(CAPEX_LIFE[name]),
                        }
                        for name in capex_names
                    ],
                    "opex": [
                        {"name": name, "value": cfg.get_float(f"opex_{name}")}
                        for name in opex_names
                    ],
                },
                "intervention_x": INTERVENTION_X[result.key],
                "csv": row,
            }
        )

    mc_by_key = {row["option"]: row for row in mc_rows}
    draws_hist = {}
    for key in OPTION_COSTS:
        column = f"{key}_CE"
        if draws and column in draws[0]:
            values = np.array([optional_float(row[column]) or np.nan for row in draws])
            draws_hist[key] = histogram(values)
        else:
            draws_hist[key] = histogram(np.array([]))

    sensitivity = []
    for row in sens_rows[:14]:
        sensitivity.append(
            {
                "input": row["input"],
                "low_change": optional_float(row["low_change"]),
                "high_change": optional_float(row["high_change"]),
                "swing": optional_float(row["swing"]),
                "top_changed": row["top_changed"].lower() == "true",
            }
        )

    doses = list(range(0, 61, 1))

    def curve(uvt: float, tss: float) -> list[float]:
        values = []
        for dose in doses:
            ratio = uvt / response.uvt_ref
            effective = (
                dose
                * ratio ** response.uvt_exponent
                * np.exp(-response.tss_beta * max(0.0, tss - response.tss_ref))
            )
            values.append(float(response.lr_max * (1.0 - np.exp(-effective / response.tau))))
        return values

    return {
        "run": {
            "id": manifest["run_id"],
            "generated_at": manifest["generated_at"],
            "seed": manifest["seed"],
            "n_draws": manifest["n_draws"],
            "sdr": manifest["sdr"],
            "horizon": manifest["horizon_years"],
            "proxy": manifest.get("proxy", False),
            "illustrative": manifest.get("illustrative", False),
            "config_hash": manifest["config_hash"],
            "provenance": manifest.get("provenance_counts", {}),
            "blocking": len(manifest.get("blocking_inputs", [])),
        },
        "params": {
            "c0": cfg.get_float("c0_fc"),
            "limit": cfg.get_float("limit_river_fc"),
            "sdr": cfg.get_float("sdr"),
            "contingency": cfg.get_float("contingency"),
            "horizon": cfg.get_float("horizon_years"),
            "s_outlet": cfg.get_float("s_outlet"),
            "q_outlet": cfg.get_float("q_outlet"),
            "uvt": cfg.get_float("uvt"),
            "tss": cfg.get_float("tss"),
            "s_piggery": cfg.get_float("s_piggery"),
            "compliance_uplift": cfg.get_float("compliance_uplift"),
            "uv": {
                "dose": cfg.get_float("uv_dose"),
                "capacity": cfg.get_float("uv_capacity_m3d"),
                "lr_max": response.lr_max,
                "tau": response.tau,
                "uvt_ref": response.uvt_ref,
                "uvt_exponent": response.uvt_exponent,
                "tss_ref": response.tss_ref,
                "tss_beta": response.tss_beta,
                "uvt_min": response.uvt_min,
                "tss_max": response.tss_max,
                "sse": response.sse,
            },
            "digester_lr": cfg.get_float("digester_log_reduction"),
            "wetland_removal": cfg.get_float("wetland_removal"),
            "pretreat_tss_out": cfg.get_float("pretreat_tss_out"),
        },
        "options": option_payload,
        "montecarlo": mc_by_key,
        "histograms": draws_hist,
        "sensitivity": sensitivity,
        "dose_curve": {
            "doses": doses,
            "current": curve(cfg.get_float("uvt"), cfg.get_float("tss")),
            "low_uvt": curve(0.55, cfg.get_float("tss")),
            "high_tss": curve(cfg.get_float("uvt"), 28.0),
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default=str(ROOT / "outputs" / "proxy-demo"))
    parser.add_argument("--template", default=str(ROOT / "web" / "dashboard_template.html"))
    parser.add_argument("--out", default=str(ROOT / "web" / "dashboard.html"))
    args = parser.parse_args(argv)

    data = build(Path(args.run))
    template = Path(args.template).read_text(encoding="utf-8")
    payload = json.dumps(data, indent=2, allow_nan=False).replace("</", "<\\/")
    if "/*__DATA__*/" not in template:
        raise SystemExit("template is missing the /*__DATA__*/ placeholder")
    output = template.replace("/*__DATA__*/", payload)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(output, encoding="utf-8")
    print(f"wrote {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
