"""Run orchestration and output writing."""

from __future__ import annotations

import json
import math
import platform
import sys
from dataclasses import asdict
from datetime import datetime
from importlib import metadata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .config import Config, enforce_status_gate, load_config
from .decision import DecisionLockedError, load_decision
from .montecarlo import MCResult, simulate
from .options import OptionResult, apply_rule, evaluate_all, top_option
from .sensitivity import one_at_a_time

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BASE = REPO_ROOT / "config" / "base.yaml"


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _money(value: float | None) -> str:
    if value is None or not math.isfinite(float(value)):
        return "undefined"
    return f"{value:,.0f}"


def _number(value: float | None, digits: int = 2) -> str:
    if value is None or not math.isfinite(float(value)):
        return "undefined"
    return f"{value:,.{digits}f}"


def _label(cfg: Config, text: str) -> str:
    if cfg.proxy:
        return f"{text} [PROXY — SIMULATED]"
    return f"{text} [ILLUSTRATIVE]" if cfg.illustrative else text


def _provenance_counts(cfg: Config) -> dict[str, int]:
    counts: dict[str, int] = {}
    for inp in cfg.inputs.values():
        counts[inp.status] = counts.get(inp.status, 0) + 1
    return counts


def _versions() -> dict[str, str]:
    packages = {}
    for name in ("numpy", "pandas", "PyYAML", "matplotlib"):
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = "not installed"
    return packages


# ---------------------------------------------------------------------------
# Scenario tables
# ---------------------------------------------------------------------------

def _sdr_table(cfg: Config) -> tuple[pd.DataFrame, dict[float, str | None]]:
    rows = []
    top_by_rate: dict[float, str | None] = {}
    for rate in cfg.run.get("sdr_grid", []):
        scenario_cfg = cfg.with_value("sdr", float(rate))
        results = evaluate_all(scenario_cfg)
        top = top_option(results)
        top_by_rate[float(rate)] = top.key if top else None
        for result in results:
            rows.append(
                {
                    "sdr": float(rate),
                    "option": result.key,
                    "annual_cost": result.annual_cost,
                    "pp": result.pp,
                    "CE": result.CE,
                    "rank": result.rank,
                    "gate_failed": result.gate_failed,
                }
            )
    return pd.DataFrame(rows), top_by_rate


# ---------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------

def _write_summary(
    path: Path,
    cfg: Config,
    results: list[OptionResult],
    decision_locked: bool,
    decision_outcome: str | None,
    decision_error: str | None,
    sdr_df: pd.DataFrame,
    top_by_rate: dict[float, str | None],
    mc: MCResult,
    sens: pd.DataFrame,
    outdir: Path,
) -> None:
    lines: list[str] = []
    lines.append("# Lucong River cost-effectiveness model")
    lines.append("")
    if cfg.proxy:
        lines.append(
            "> **PROXY RUN — SIMULATED INPUTS FROM NEAREST AVAILABLE SOURCES.** "
            "Month 1 field and laboratory data are not yet collected. Verified "
            "anchors (the 16,000 MPN/100 mL station row and the DATA_BRIEF budget "
            "lines) sit beside declared design placeholders. Read section 6 before "
            "citing any number: this run screens options, it does not measure them."
        )
        lines.append("")
    elif cfg.illustrative:
        lines.append(
            "> **ILLUSTRATIVE RUN — NOT A MEASURED RESULT.** At least one input is "
            "pending or assumed. Every number below is a layout/pipeline test and "
            "must not be cited in the paper."
        )
        lines.append("")
    lines.append(f"- **Run ID:** `{outdir.name}`")
    lines.append(f"- **Seed:** {mc.seed}")
    lines.append(f"- **Monte Carlo draws:** {mc.n:,}")
    lines.append(f"- **Discount rate (base):** {cfg.get_float('sdr'):.2f}")
    lines.append(f"- **Horizon:** {cfg.get_float('horizon_years'):g} year")
    lines.append(f"- **Config hash:** `{cfg.config_hash[:16]}`")
    lines.append(f"- **Config sources:** {', '.join(f'`{s}`' for s in cfg.sources)}")
    lines.append("")

    lines.append(f"## 1. Ranked options — {_label(cfg, 'cost-effectiveness')}")
    lines.append("")
    lines.append(
        "Annualised cost `A` applies contingency to capex and each line's own asset "
        "life. Station reduction is in percentage points. `CE` is PHP per year per "
        "percentage point; `CL` is PHP per year per log removal of treated flow."
    )
    lines.append("")
    lines.append(
        "| Rank | Option | A (PHP/yr) | Station reduction (pp) | C_end (MPN/100 mL) | CE (PHP/yr/pp) | CL (PHP/yr/log) | Gate | Decision rule | Evidence |"
    )
    lines.append("|---:|---|---:|---:|---:|---:|---:|---|---|---|")
    for result in results:
        if result.gate_failed:
            gate = f"FAIL: {result.gate_reason}"
        elif result.rule_applicable:
            gate = "pass"
        else:
            gate = "n/a"
        if result.CL is None:
            cl = "n/a" if not result.rule_applicable else "undefined"
        else:
            cl = _money(result.CL)
        rule = result.rule_outcome or ("n/a" if not result.rule_applicable else "not evaluated")
        lines.append(
            f"| {result.rank} | {result.label} (`{result.key}`) | {_money(result.annual_cost)} | "
            f"{_number(result.pp, 2)} | {_number(result.c_end, 0)} | {_money(result.CE)} | {cl} | "
            f"{gate} | {rule} | {result.evidence} |"
        )
    lines.append("")
    lines.append(
        "Ranking excludes `gate_failed` options and options with `pp = 0`. An "
        "undefined `CE` is ranked last, never divided by zero."
    )
    lines.append("")
    if results and results[0].key == "permit_only":
        lines.append(
            "**Read with care.** `permit_only` ranks first only because the "
            "compliance uplift is assumed and its cost is administration only. "
            "Decision D12 keeps that route illustrative until ordinance and "
            "compliance evidence exist; the ranking is not evidence that "
            "enforcement works."
        )
        lines.append("")

    lines.append(f"## 2. Pre-registered decision rule — {_label(cfg, 'outlet selection')}")
    lines.append("")
    if decision_error:
        lines.append(f"**Not evaluated.** {decision_error}")
    elif decision_locked:
        lines.append(f"**Portfolio outcome:** `{decision_outcome}`")
    else:
        lines.append("**Not evaluated.** The rule is not locked.")
    lines.append("")
    lines.append(
        "The decision rule applies only to the two outlet UV options. "
        "`permit_only`, `digester`, and `wetland` are reported as comparators."
    )
    lines.append("")

    lines.append(f"## 3. Discount-rate ranking — {_label(cfg, 'SDR scenarios')}")
    lines.append("")
    lines.append("| SDR | Top-ranked option | CE of top option (PHP/yr/pp) |")
    lines.append("|---:|---|---:|")
    for rate, top_key in top_by_rate.items():
        subset = sdr_df[(sdr_df["sdr"] == rate) & (sdr_df["option"] == top_key)]
        ce = subset["CE"].iloc[0] if not subset.empty else None
        lines.append(f"| {rate:.2f} | `{top_key}` | {_money(ce)} |")
    lines.append("")
    lines.append(
        "Full table: `ranking_by_sdr.csv`. Figure: `ranking_by_sdr.png`."
    )
    tops = {key for key in top_by_rate.values()}
    if len(tops) == 1 and None not in tops:
        lines.append("")
        lines.append(
            f"The top-ranked option is unchanged across all {len(top_by_rate)} "
            f"rates (`{next(iter(tops))}`)."
        )
    elif tops:
        lines.append("")
        lines.append(
            "The top-ranked option changes across rates: "
            + ", ".join(f"{rate:.2f} -> `{key}`" for rate, key in top_by_rate.items())
            + "."
        )
    lines.append("")

    lines.append(f"## 4. Monte Carlo — {_label(cfg, f'{mc.n:,} seeded draws, seed {mc.seed}')}")
    lines.append("")
    if not decision_locked:
        lines.append(
            "**Note:** the decision rule is unlocked, so `P(clears rule)` is the "
            "probability of meeting the candidate thresholds, not a pre-registered test."
        )
        lines.append("")
    lines.append(
        "| Option | Mean CE | Median CE | P05 CE | P95 CE | Mean pp | P(cheapest per point) | P(clears rule) | Gate frequency |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, row in mc.summary.iterrows():
        p_clear = "n/a" if pd.isna(row["p_clears_rule"]) else f"{row['p_clears_rule']:.3f}"
        lines.append(
            f"| `{row['option']}` | {_money(row['mean_CE'])} | {_money(row['median_CE'])} | "
            f"{_money(row['p05_CE'])} | {_money(row['p95_CE'])} | {_number(row['mean_pp'], 2)} | "
            f"{row['p_cheapest']:.3f} | {p_clear} | {row['gate_frequency']:.3f} |"
        )
    lines.append("")

    lines.append(f"## 5. One-at-a-time sensitivity — {_label(cfg, '±20% on continuous inputs')}")
    lines.append("")
    if sens.empty:
        lines.append("No continuous inputs were available for the ±20% sweep.")
    else:
        focal = sens["focal_option"].iloc[0]
        lines.append(f"Focal option for the tornado: `{focal}`.")
        lines.append("")
        lines.append("| Input | Low CE | Base CE | High CE | Swing | Top option changes? |")
        lines.append("|---|---:|---:|---:|---:|---|")
        for _, row in sens.head(15).iterrows():
            lines.append(
                f"| `{row['input']}` | {_money(row['low_CE'])} | {_money(row['base_CE'])} | "
                f"{_money(row['high_CE'])} | {_money(row['swing'])} | "
                f"{'yes' if row['top_changed'] else 'no'} |"
            )
    lines.append("")

    blocking = cfg.blocking_inputs()
    lines.append(f"## 6. Inputs that are pending or assumed — {_label(cfg, 'provenance')}")
    lines.append("")
    if cfg.proxy:
        mix = _provenance_counts(cfg)
        lines.append(
            "Provenance mix: "
            + ", ".join(f"{count} `{status}`" for status, count in mix.items())
            + "."
        )
        lines.append("")
    if not blocking:
        lines.append("None. This run is a base run.")
    else:
        lines.append("| Input | Status | Source |")
        lines.append("|---|---|---|")
        for inp in blocking:
            lines.append(f"| `{inp.key}` | {inp.status} | {inp.source} |")
    lines.append("")

    lines.append("## 7. What this run can and cannot claim")
    lines.append("")
    lines.append("- Reports modelled reduction, not compliance with 200 MPN/100 mL.")
    lines.append("- Does not model health, fisheries, irrigation, or ecosystem benefits.")
    lines.append("- Is not calibrated; it is parameterised from the register above.")
    if cfg.proxy:
        lines.append(
            "- Is a proxy run: measured flow, UVT, TSS, source share, UV bench "
            "curve, and supplier quotes are replaced by declared placeholders."
        )
    elif cfg.illustrative:
        lines.append("- Is illustrative only: no value here is a field measurement or a supplier quote.")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_figures(
    outdir: Path,
    cfg: Config,
    sens: pd.DataFrame,
    sdr_df: pd.DataFrame,
) -> None:
    suffix = " (PROXY — SIMULATED)" if cfg.proxy else (" (ILLUSTRATIVE)" if cfg.illustrative else "")

    # Tornado of the focal option's CE.
    fig, ax = plt.subplots(figsize=(9, 5.5))
    if sens.empty:
        ax.text(0.5, 0.5, "No sensitivity rows available", ha="center", va="center")
        ax.set_axis_off()
    else:
        top = sens.head(12).iloc[::-1]
        positions = range(len(top))
        ax.barh(
            [p + 0.18 for p in positions],
            top["low_change"],
            height=0.34,
            color="#c0504d",
            label="-20%",
        )
        ax.barh(
            [p - 0.18 for p in positions],
            top["high_change"],
            height=0.34,
            color="#4f81bd",
            label="+20%",
        )
        ax.set_yticks(list(positions))
        ax.set_yticklabels(top["input"])
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Change in CE from base (PHP/yr/pp)")
        ax.set_title(f"Tornado: {sens['focal_option'].iloc[0]} CE{suffix}")
        ax.legend(title="Input change")
        ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(outdir / "tornado.png", dpi=160)
    plt.close(fig)

    # Ranking by discount rate.
    fig, ax = plt.subplots(figsize=(9, 5.5))
    if sdr_df.empty:
        ax.text(0.5, 0.5, "No SDR rows available", ha="center", va="center")
        ax.set_axis_off()
    else:
        plot_df = sdr_df[sdr_df["CE"].notna() & ~sdr_df["gate_failed"]]
        for option, group in plot_df.groupby("option"):
            group = group.sort_values("sdr")
            ax.plot(group["sdr"], group["CE"], marker="o", label=option)
        ax.set_xlabel("Social discount rate")
        ax.set_ylabel("CE (PHP/yr per percentage point)")
        ax.set_title(f"Ranking across discount rates{suffix}")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, ncol=2)
        positive = plot_df["CE"][plot_df["CE"] > 0]
        if not positive.empty:
            ax.set_yscale("log")
    fig.tight_layout()
    fig.savefig(outdir / "ranking_by_sdr.png", dpi=160)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def run(
    base_path: str | Path | None = None,
    scenarios=(),
    *,
    illustrative: bool | None = None,
    n_draws: int | None = None,
    seed: int | None = None,
    run_id: str | None = None,
    output_root: str | Path | None = None,
) -> Path:
    base_path = Path(base_path) if base_path else DEFAULT_BASE
    cfg = load_config(base_path, scenarios, illustrative=illustrative)
    blocking = enforce_status_gate(cfg)

    if seed is not None:
        cfg.run["seed"] = int(seed)
    if n_draws is not None:
        cfg.run["n_draws"] = int(n_draws)

    results = evaluate_all(cfg)

    decision_locked = False
    decision_outcome = None
    decision_error = None
    try:
        rule = load_decision(cfg.decision_path)
        decision_locked = rule.locked
        decision_outcome = apply_rule(rule, results)
    except DecisionLockedError as exc:
        decision_error = str(exc)

    sdr_df, top_by_rate = _sdr_table(cfg)
    mc = simulate(cfg, n=cfg.run.get("n_draws"), seed=cfg.run.get("seed"))
    sens = one_at_a_time(cfg, focal="uv_outlet")

    if run_id is None:
        stem = Path(scenarios[-1]).stem if scenarios else "base"
        run_id = f"{stem}_{datetime.now():%Y%m%d-%H%M%S}"
    resolved_root = Path(output_root) if output_root else REPO_ROOT / cfg.run.get("output_root", "outputs")
    if not resolved_root.is_absolute():
        resolved_root = REPO_ROOT / resolved_root
    outdir = resolved_root / run_id
    outdir.mkdir(parents=True, exist_ok=True)

    # Machine-readable outputs.
    options_frame = pd.DataFrame([asdict(result) for result in results])
    options_frame["illustrative"] = cfg.illustrative
    options_frame["proxy"] = cfg.proxy
    options_frame.to_csv(outdir / "options.csv", index=False)

    mc.summary.assign(illustrative=cfg.illustrative, proxy=cfg.proxy).to_csv(
        outdir / "montecarlo.csv", index=False
    )
    mc.draws.to_csv(outdir / "montecarlo_draws.csv", index=False)
    sens.assign(illustrative=cfg.illustrative, proxy=cfg.proxy).to_csv(
        outdir / "sensitivity.csv", index=False
    )
    sdr_df.assign(illustrative=cfg.illustrative, proxy=cfg.proxy).to_csv(
        outdir / "ranking_by_sdr.csv", index=False
    )

    _write_summary(
        outdir / "summary.md",
        cfg,
        results,
        decision_locked,
        decision_outcome,
        decision_error,
        sdr_df,
        top_by_rate,
        mc,
        sens,
        outdir,
    )
    _write_figures(outdir, cfg, sens, sdr_df)

    manifest = {
        "run_id": outdir.name,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "illustrative": cfg.illustrative,
        "proxy": cfg.proxy,
        "seed": mc.seed,
        "n_draws": mc.n,
        "config_hash": cfg.config_hash,
        "config_sources": cfg.sources,
        "sdr": cfg.get_float("sdr"),
        "horizon_years": cfg.get_float("horizon_years"),
        "python": platform.python_version(),
        "packages": _versions(),
        "decision": {
            "file": str(cfg.decision_path),
            "locked": decision_locked,
            "outcome": decision_outcome,
            "error": decision_error,
        },
        "input_statuses": {
            key: {
                "status": inp.status,
                "unit": inp.unit,
                "source": inp.source,
                "has_value": inp.value is not None,
            }
            for key, inp in cfg.inputs.items()
        },
        "units": {key: inp.unit for key, inp in cfg.inputs.items()},
        "provenance_counts": _provenance_counts(cfg),
        "blocking_inputs": [inp.key for inp in blocking],
        "outputs": sorted(
            str(p.relative_to(outdir)) for p in outdir.iterdir() if p.is_file()
        ),
    }
    (outdir / "run.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return outdir
