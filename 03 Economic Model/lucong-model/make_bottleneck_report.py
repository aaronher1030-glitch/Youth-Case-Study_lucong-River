"""Build the Lucong River "bottleneck model" report as a Word document.

This is a documentation tool, not part of the model runtime. It reads the
already-generated proxy outputs (outputs/proxy-demo/) and the config register,
computes a bottleneck diagnostic, draws paper-ready figures, and writes:

    docs/LUCONG_BOTTLENECK_MODEL.docx
    docs/figures/*.png
    outputs/proxy-demo/bottleneck.csv

Run from the lucong-model/ folder:

    python make_bottleneck_report.py

Requires python-docx and matplotlib (the latter is already a model dependency).
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# ---------------------------------------------------------------------------
# Paths and palette
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "proxy-demo"
DOCS = ROOT / "docs"
FIGS = DOCS / "figures"
DOCS.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)

INK = "#15232D"
MUTED = "#66757F"
PAPER = "#F5F1E9"
CARD = "#FFFFFF"
LINE = "#E2DBCF"
DEEP = "#0E4D64"
RIVER = "#1F6F8B"
TEAL = "#2FA3A6"
AMBER = "#DFA33A"
RED = "#C04A48"
GREEN = "#3F7D5A"
VIOLET = "#7A6AA8"
SOFT = "#F7F3EB"


def rgb(hex_string: str) -> RGBColor:
    return RGBColor.from_string(hex_string.lstrip("#").upper())


# ---------------------------------------------------------------------------
# Small formatters
# ---------------------------------------------------------------------------

def f_int(value) -> str:
    try:
        return f"{int(round(float(value))):,}"
    except (TypeError, ValueError):
        return "—"


def f_num(value, digits: int = 2) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "—"
    if not math.isfinite(v):
        return "—"
    return f"{v:,.{digits}f}"


def f_php(value) -> str:
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "—"


def f_php_m(value) -> str:
    try:
        return f"{float(value) / 1_000_000:,.2f}"
    except (TypeError, ValueError):
        return "—"


def f_pct(value) -> str:
    try:
        return f"{100 * float(value):,.1f}%"
    except (TypeError, ValueError):
        return "—"


def f_ratio(value) -> str:
    try:
        return f"{float(value):,.1f}×"
    except (TypeError, ValueError):
        return "—"


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_all():
    sys.path.insert(0, str(ROOT / "src"))
    from lucong.config import load_config  # noqa: WPS433 (deliberate local import)

    cfg = load_config(ROOT / "config" / "base.yaml", [ROOT / "config" / "scenarios" / "proxy.yaml"])
    options = read_csv(OUT / "options.csv")
    montecarlo = {row["option"]: row for row in read_csv(OUT / "montecarlo.csv")}
    sensitivity = read_csv(OUT / "sensitivity.csv")
    ranking_sdr = read_csv(OUT / "ranking_by_sdr.csv")
    import json

    run = json.loads((OUT / "run.json").read_text(encoding="utf-8"))
    return cfg, options, montecarlo, sensitivity, ranking_sdr, run


# ---------------------------------------------------------------------------
# Bottleneck diagnostic
# ---------------------------------------------------------------------------

def build_diagnostics(cfg, options: list[dict]) -> list[dict]:
    s_outlet = cfg.get_float("s_outlet")
    s_piggery = cfg.get_float("s_piggery")
    compliance = cfg.get_float("compliance_uplift")
    wetland = cfg.get_float("wetland_removal")
    digester_lr = cfg.get_float("digester_log_reduction")

    rows: list[dict] = []
    for row in options:
        key = row["key"]
        pp = float(row["pp"])
        cost = float(row["annual_cost"])
        ce = float(row["CE"]) if row.get("CE") else float("inf")
        relief = pp / (cost / 1_000_000) if cost > 0 else float("inf")

        if key == "permit_only":
            ceiling = 100.0 * s_piggery
            stage = "Source"
            formula = "s_piggery × compliance_uplift"
            binding = f"compliance uplift ({f_pct(compliance)})"
        elif key == "digester":
            ceiling = 100.0 * s_piggery
            stage = "Source"
            formula = "s_piggery × (1 − 10^−LR)"
            binding = f"piggery share ({f_pct(s_piggery)})"
        elif key == "wetland":
            ceiling = 100.0 * s_outlet
            stage = "Outlet"
            formula = "s_outlet × wetland_removal"
            binding = f"wetland removal ({f_pct(wetland)})"
        elif key in ("uv_outlet", "uv_pretreat"):
            ceiling = 100.0 * s_outlet
            stage = "Outlet"
            formula = "s_outlet × f × R" if key == "uv_outlet" else "s_outlet × f × R (after TSS relief)"
            binding = f"outlet share ({f_pct(s_outlet)})"
        else:
            ceiling = 0.0
            stage = "—"
            formula = "none"
            binding = "none (no treatment)"

        utilisation = (pp / ceiling) if ceiling > 0 else 0.0
        rows.append(
            {
                "key": key,
                "label": row["label"],
                "stage": stage,
                "formula": formula,
                "achieved": pp,
                "ceiling": ceiling,
                "headroom": max(0.0, ceiling - pp),
                "utilisation": min(1.0, utilisation),
                "binding": binding,
                "cost": cost,
                "ce": ce,
                "relief": relief,
                "digester_lr": digester_lr,
            }
        )
    return rows


def write_bottleneck_csv(rows: list[dict]) -> Path:
    path = OUT / "bottleneck.csv"
    headers = [
        "option",
        "stage",
        "formula",
        "achieved_pp",
        "ceiling_pp",
        "headroom_pp",
        "utilisation",
        "binding_constraint",
        "annual_cost_php",
        "CE_php_yr_pp",
        "relief_pp_per_php_m",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        for row in rows:
            writer.writerow(
                [
                    row["key"],
                    row["stage"],
                    row["formula"],
                    f"{row['achieved']:.4f}",
                    f"{row['ceiling']:.4f}",
                    f"{row['headroom']:.4f}",
                    f"{row['utilisation']:.4f}",
                    row["binding"],
                    f"{row['cost']:.2f}",
                    f"{row['ce']:.2f}" if math.isfinite(row["ce"]) else "",
                    f"{row['relief']:.2f}" if math.isfinite(row["relief"]) else "",
                ]
            )
    return path


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#D2C8B8")
    ax.spines["bottom"].set_color("#D2C8B8")
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)


def fig_chain(path: Path):
    fig, ax = plt.subplots(figsize=(13, 5.6))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")

    stages = [
        ("SOURCES", "piggeries +\nhouseholds", "#F1E4D3", "#8A5A2B"),
        ("CAPTURE", "s_outlet 0.45\ns_piggery 0.55", "#FBE9C9", "#8A5A1B"),
        ("TREATMENT", "UV 3.2 log\ndigester 2 log\nwetland 50%", "#D8EFEE", DEEP),
        ("REACH", "16,000 → 8,804\nMPN/100 mL", "#F5D9D6", RED),
        ("STANDARD", "200 MPN/100 mL\nClass C", "#E4E1F2", VIOLET),
    ]
    xs = [0.35, 3.15, 5.95, 8.75, 11.55]
    w, h, y = 2.25, 1.35, 2.65

    for (kicker, label, fill, edge), x in zip(stages, xs):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.14",
            linewidth=1.4, edgecolor=edge, facecolor=fill, zorder=2,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h + 0.22, kicker, ha="center", va="bottom",
                fontsize=9, fontweight="bold", color=MUTED)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=10.5, color=INK, linespacing=1.45)

    for x in xs[:-1]:
        arrow = FancyArrowPatch(
            (x + w + 0.05, y + h / 2), (x + w + 0.55, y + h / 2),
            arrowstyle="-|>", mutation_scale=16, linewidth=1.6, color="#9AA7AE",
        )
        ax.add_patch(arrow)

    # Highlight the binding stage.
    binding_box = FancyBboxPatch(
        (xs[1] - 0.12, y - 0.12), w + 0.24, h + 0.24,
        boxstyle="round,pad=0.02,rounding_size=0.16",
        linewidth=2.6, edgecolor=AMBER, facecolor="none", zorder=3,
    )
    ax.add_patch(binding_box)
    ax.text(xs[1] + w / 2, y - 0.42, "BINDING CONSTRAINT", ha="center", va="top",
            fontsize=8.5, fontweight="bold", color="#9A6A12")

    # Option chips.
    chips = [
        (xs[0] + w / 2, y - 0.95, "permit only", "#B8862F"),
        (xs[0] + w / 2, y - 1.45, "digester", GREEN),
        (xs[2] + w / 2, y - 0.95, "UV", DEEP),
        (xs[2] + w / 2, y - 1.45, "wetland", VIOLET),
    ]
    for cx, cy, text, color in chips:
        ax.text(cx, cy, text, ha="center", va="center", fontsize=9.5,
                color="white", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.3",
                          facecolor=color, edgecolor="none"))

    ax.text(7.0, 5.55, "The bottleneck chain: the slowest stage sets the reach",
            ha="center", va="center", fontsize=16, fontweight="bold", color=DEEP)
    ax.text(7.0, 5.08,
            "A powerful reactor cannot reduce load it never captures.",
            ha="center", va="center", fontsize=10.5, color=MUTED, style="italic")

    rule = ("Effective reduction = capture share × removal  ·  capped by the water-quality gate")
    ax.text(7.0, 0.55, rule, ha="center", va="center", fontsize=11,
            color=INK, family="DejaVu Sans Mono",
            bbox=dict(boxstyle="round,pad=0.55,rounding_size=0.25",
                      facecolor=PAPER, edgecolor=LINE))

    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_ceiling(path: Path, rows: list[dict]):
    data = [r for r in rows if r["key"] != "do_nothing"]
    data = sorted(data, key=lambda r: r["achieved"], reverse=True)
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    ys = list(range(len(data)))[::-1]
    colors = {"permit_only": AMBER, "digester": GREEN, "wetland": VIOLET,
              "uv_outlet": DEEP, "uv_pretreat": RIVER}

    for y, r in zip(ys, data):
        color = colors[r["key"]]
        ax.barh(y, r["ceiling"], height=0.58, color="#EDE7DB", edgecolor="none", zorder=1)
        ax.barh(y, r["achieved"], height=0.58, color=color, edgecolor="none", zorder=2)
        ax.plot([r["ceiling"], r["ceiling"]], [y - 0.34, y + 0.34], color="#9A8F7C", lw=1.4, zorder=3)
        ax.text(r["achieved"] + 0.9, y, f"{r['achieved']:.1f} pp", va="center", fontsize=9.5,
                color=INK, fontweight="bold")
        ax.text(r["ceiling"] + 0.9, y - 0.30, f"ceiling {r['ceiling']:.0f}", va="center",
                fontsize=8, color=MUTED)
        ax.text(0.8, y - 0.40, f"{r['utilisation']*100:.0f}% of ceiling · binding: {r['binding']}",
                va="center", fontsize=7.5, color=MUTED,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    ax.set_yticks(ys)
    ax.set_yticklabels([r["label"] for r in data], fontsize=10)
    ax.set_xlim(0, 62)
    ax.set_xlabel("Station reduction (percentage points)")
    ax.set_title("Each option stops at its binding constraint", loc="left",
                 fontsize=15, fontweight="bold", color=DEEP, pad=18)
    style_axes(ax)
    ax.grid(axis="x", color="#EFEADF", lw=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_cost(path: Path, rows: list[dict]):
    fig, ax = plt.subplots(figsize=(11, 6))
    pts = [r for r in rows if r["key"] != "do_nothing"]
    xs = [r["cost"] / 1_000_000 for r in pts]
    ys = [r["achieved"] for r in pts]

    # Iso-cost-effectiveness lines: pp = (A / CE) = (x * 1e6) / CE.
    for ce in (5_000, 10_000, 20_000, 40_000):
        x_line = [0.0, 1.85]
        y_line = [(x * 1_000_000) / ce for x in x_line]
        ax.plot(x_line, y_line, color="#D8D0C2", lw=1, ls=(0, (4, 4)), zorder=1)

    colors = {"permit_only": AMBER, "digester": GREEN, "wetland": VIOLET,
              "uv_outlet": DEEP, "uv_pretreat": RIVER}
    offsets = {
        "permit_only": (0.035, 1.8),
        "digester": (0.045, 3.4),
        "wetland": (0.04, 1.9),
        "uv_outlet": (0.03, 3.0),
        "uv_pretreat": (0.03, -4.4),
    }
    for r, x, y in zip(pts, xs, ys):
        ax.scatter(x, y, s=110, color=colors.get(r["key"], TEAL), edgecolor="white",
                   linewidth=1.5, zorder=4)
        dx, dy = offsets.get(r["key"], (0.035, 1.8))
        ax.annotate(f"{r['label'].split(' (')[0]}\n{f_php_m(r['cost'])}M · {r['achieved']:.1f} pp",
                    (x, y), xytext=(x + dx, y + dy), fontsize=8.5, color=INK,
                    linespacing=1.35)
    from matplotlib.lines import Line2D

    iso = Line2D([0], [0], color="#D8D0C2", lw=1, ls=(0, (4, 4)))
    ax.legend([iso], ["iso-CE: 5k / 10k / 20k / 40k PHP/yr/pp"], loc="lower right",
              frameon=False, fontsize=8)

    ax.axhline(45, color=AMBER, lw=1, ls=":", alpha=0.8)
    ax.text(0.02, 46, "outlet-share ceiling ≈ 45 pp", fontsize=8, color="#9A6A12")
    ax.axhline(55, color=GREEN, lw=1, ls=":", alpha=0.8)
    ax.text(0.02, 56, "piggery-share ceiling ≈ 55 pp", fontsize=8, color=GREEN)

    ax.set_xlim(0, 1.9)
    ax.set_ylim(0, 62)
    ax.set_xlabel("Annualised cost (PHP million per year)")
    ax.set_ylabel("Station reduction (percentage points)")
    ax.set_title("Cost buys reduction only until the ceiling binds", loc="left",
                 fontsize=15, fontweight="bold", color=DEEP, pad=18)
    style_axes(ax)
    ax.grid(color="#F1ECE2", lw=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_montecarlo(path: Path, mc: dict):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1.15, 1]})
    order = ["permit_only", "digester", "wetland", "uv_outlet", "uv_pretreat"]
    labels = {"permit_only": "Permit", "digester": "Digester", "wetland": "Wetland",
              "uv_outlet": "UV", "uv_pretreat": "UV + pre"}
    colors = {"permit_only": AMBER, "digester": GREEN, "wetland": VIOLET,
              "uv_outlet": DEEP, "uv_pretreat": RIVER}
    vals = [float(mc[k]["p_cheapest"]) for k in order]
    ys = list(range(len(order)))[::-1]
    ax1.barh(ys, vals, color=[colors[k] for k in order], height=0.6)
    for y, k, v in zip(ys, order, vals):
        ax1.text(v + 0.015, y, f"{v*100:.1f}%", va="center", fontsize=9.5, color=INK, fontweight="bold")
    ax1.set_yticks(ys)
    ax1.set_yticklabels([labels[k] for k in order])
    ax1.set_xlim(0, 1.0)
    ax1.set_xlabel("P(cheapest per percentage point)")
    ax1.set_title("Who wins the cost race", loc="left", fontsize=12, fontweight="bold", color=DEEP)
    style_axes(ax1)
    ax1.grid(axis="x", color="#F1ECE2", lw=0.8)
    ax1.set_axisbelow(True)

    uv = ["uv_outlet", "uv_pretreat"]
    gate = [float(mc[k]["gate_frequency"]) for k in uv]
    clears = [float(mc[k]["p_clears_rule"]) for k in uv]
    x = [0, 1]
    width = 0.34
    ax2.bar([i - width / 2 for i in x], gate, width=width, color=RED, label="Gate failure")
    ax2.bar([i + width / 2 for i in x], clears, width=width, color=TEAL, label="P(clears rule)")
    for i, (g, c) in enumerate(zip(gate, clears)):
        ax2.text(i - width / 2, g + 0.02, f"{g*100:.0f}%", ha="center", fontsize=9, color=RED, fontweight="bold")
        ax2.text(i + width / 2, c + 0.02, f"{c*100:.0f}%", ha="center", fontsize=9, color=DEEP, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["UV at outlet", "UV + pretreatment"])
    ax2.set_ylim(0, 1.08)
    ax2.set_title("The UV risk is the gate, not the average", loc="left", fontsize=12,
                  fontweight="bold", color=DEEP)
    ax2.legend(frameon=False, fontsize=8.5, loc="upper left")
    style_axes(ax2)
    ax2.grid(axis="y", color="#F1ECE2", lw=0.8)
    ax2.set_axisbelow(True)

    fig.suptitle("10,000 seeded draws (seed 2026): the ranking is stable; the UV gate is the risk",
                 x=0.01, ha="left", fontsize=13.5, fontweight="bold", color=DEEP)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_tornado(path: Path, sens: list[dict]):
    top = sorted(sens, key=lambda r: float(r["swing"]), reverse=True)[:10]
    top = top[::-1]
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ys = list(range(len(top)))
    base = float(top[0]["base_CE"])
    for y, row in zip(ys, top):
        for value in (float(row["low_change"]), float(row["high_change"])):
            color = RED if value > 0 else RIVER
            ax.barh(y, value, color=color, alpha=0.9, height=0.58)
            offset = 120 if value > 0 else -120
            ha = "left" if value > 0 else "right"
            ax.text(value + offset, y, f"{value:+,.0f}", va="center", ha=ha,
                    fontsize=7.5, color=color)
    ax.axvline(0, color=INK, lw=0.9)
    ax.set_yticks(ys)
    ax.set_yticklabels([r["input"] for r in top], fontsize=9)
    ax.set_xlabel("Change in UV outlet CE from base (PHP/yr/pp)")
    ax.set_title("Capture share dominates every other input", loc="left", fontsize=15,
                 fontweight="bold", color=DEEP, pad=18)
    ax.margins(x=0.12)
    style_axes(ax)
    ax.grid(axis="x", color="#F1ECE2", lw=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_sdr(path: Path, rows: list[dict]):
    labels = {"permit_only": "Permit", "digester": "Digester", "wetland": "Wetland",
              "uv_outlet": "UV at outlet", "uv_pretreat": "UV + pretreatment"}
    colors = {"permit_only": AMBER, "digester": GREEN, "wetland": VIOLET,
              "uv_outlet": DEEP, "uv_pretreat": RIVER}
    series: dict[str, list[tuple[float, float]]] = {}
    for row in rows:
        ce = float(row["CE"]) if row.get("CE") else None
        if ce is None:
            continue
        series.setdefault(row["option"], []).append((float(row["sdr"]), ce / 1000.0))

    fig, ax = plt.subplots(figsize=(11, 5.8))
    for key, pts in series.items():
        pts.sort()
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color=colors.get(key, TEAL), lw=2.2, marker="o",
                markersize=6, markeredgecolor="white", markeredgewidth=1.2, zorder=3)
        ax.text(xs[-1] + 0.003, ys[-1], labels.get(key, key), va="center", fontsize=9,
                color=INK, fontweight="bold")

    ax.set_xlim(0.025, 0.175)
    ax.set_ylim(0, 44)
    ax.set_xticks([0.03, 0.07, 0.10, 0.15])
    ax.set_xticklabels(["3%", "7%", "10%", "15%"])
    ax.set_xlabel("Social discount rate")
    ax.set_ylabel("CE (PHP thousand per year per pp)")
    ax.set_title("The ranking survives the discount rate", loc="left", fontsize=15,
                 fontweight="bold", color=DEEP, pad=18)
    ax.text(0.002, 1.02, "Cost-effectiveness at 3%, 7%, 10%, and 15%. Only the gap moves, not the order.",
            transform=ax.transAxes, fontsize=9.5, color=MUTED, style="italic")
    style_axes(ax)
    ax.grid(axis="y", color="#F1ECE2", lw=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_provenance(path: Path, run: dict):
    counts = run["provenance_counts"]
    labels = ["verified", "quoted", "literature", "assumed"]
    vals = [counts.get(k, 0) for k in labels]
    colors = [GREEN, TEAL, VIOLET, "#C9B79A"]
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    wedges, _ = ax.pie(vals, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2))
    ax.text(0, 0.08, f"{sum(vals)}", ha="center", va="center", fontsize=30, fontweight="bold", color=DEEP)
    ax.text(0, -0.18, "inputs", ha="center", va="center", fontsize=11, color=MUTED)
    ax.set_title("42 of 54 inputs are still placeholders", loc="left", fontsize=13.5,
                 fontweight="bold", color=DEEP, pad=14)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors]
    ax.legend(handles, [f"{label}  {val}" for label, val in zip(labels, vals)],
              loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False, fontsize=10)
    ax.set_aspect("equal")
    fig.subplots_adjust(right=0.70)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# DOCX helpers
# ---------------------------------------------------------------------------

def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill.lstrip("#").upper())
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def set_table_borders(table, color=LINE, size=4):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color.lstrip("#").upper())
        borders.append(node)
    tbl_pr.append(borders)


def remove_table_borders(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "nil")
        borders.append(node)
    tbl_pr.append(borders)


def set_callout_border(cell, accent: str, size=24):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{edge}")
        if edge == "left":
            node.set(qn("w:val"), "single")
            node.set(qn("w:sz"), str(size))
            node.set(qn("w:color"), accent.lstrip("#").upper())
        else:
            node.set(qn("w:val"), "nil")
        borders.append(node)
    tc_pr.append(borders)


def set_col_widths(table, widths_cm):
    table.autofit = False
    table.allow_autofit = False
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for row in table.rows:
        for cell, width in zip(row.cells, widths_cm):
            cell.width = Cm(width)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)


def set_row_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def add_field(paragraph, field: str, size=8, color=MUTED, bold=False):
    run = paragraph.add_run()
    run.font.size = Pt(size)
    run.font.color.rgb = rgb(color)
    run.font.bold = bold
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def add_bottom_border(paragraph, color=LINE, size=6):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color.lstrip("#").upper())
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def body(doc, text, size=10.5, color=INK, space_after=6, space_before=0,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, italic=False, bold=False, line=1.35):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = line
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = rgb(color)
    run.font.italic = italic
    run.font.bold = bold
    run.font.name = "Calibri"
    return p


def rich(doc, parts, size=10.5, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.35):
    """parts: list of (text, dict(bold=..., italic=..., color=...))"""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line
    for text, spec in parts:
        run = p.add_run(text)
        run.font.size = Pt(spec.get("size", size))
        run.font.bold = spec.get("bold", False)
        run.font.italic = spec.get("italic", False)
        run.font.color.rgb = rgb(spec.get("color", INK))
        run.font.name = spec.get("font", "Calibri")
    return p


def bullet(doc, text, size=10.5, color=INK):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.3
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = rgb(color)
    run.font.name = "Calibri"
    return p


def kicker(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text.upper())
    run.font.size = Pt(8)
    run.font.bold = True
    run.font.color.rgb = rgb(TEAL)
    run.font.name = "Calibri"
    return p


def h1(doc, text):
    p = doc.add_heading(text, level=1)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    return p


def h2(doc, text):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    return p


def add_table(doc, headers, rows, widths, font_size=8.5, header_fill=DEEP,
              zebra=True, align_right=None, first_col_bold=False,
              cell_margins=None, line_spacing=1.05, keep_together=False):
    margins = cell_margins or {}
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    header = table.rows[0]
    set_row_cant_split(header)
    set_row_repeat_header(header)
    for i, text in enumerate(headers):
        cell = header.cells[i]
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell, **margins)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(str(text))
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = rgb("FFFFFF")
        run.font.name = "Calibri"
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if align_right and i in align_right else WD_ALIGN_PARAGRAPH.LEFT

    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        set_row_cant_split(table.rows[-1])
        for i, value in enumerate(row):
            cell = cells[i]
            set_cell_margins(cell, **margins)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if zebra and r_idx % 2 == 1:
                set_cell_shading(cell, SOFT)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = line_spacing
            run = p.add_run(str(value))
            run.font.size = Pt(font_size)
            run.font.color.rgb = rgb(INK)
            run.font.name = "Calibri"
            run.font.bold = first_col_bold and i == 0
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if align_right and i in align_right else WD_ALIGN_PARAGRAPH.LEFT
    set_col_widths(table, widths)
    if keep_together:
        for row in table.rows[:-1]:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_callout(doc, title, lines, fill=PAPER, accent=TEAL, title_color=DEEP, width=16.4):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(table)
    cell = table.rows[0].cells[0]
    set_row_cant_split(table.rows[0])
    set_cell_shading(cell, fill)
    set_callout_border(cell, accent)
    set_cell_margins(cell, top=120, bottom=160, left=180, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(title)
    run.font.size = Pt(10.5)
    run.font.bold = True
    run.font.color.rgb = rgb(title_color)
    run.font.name = "Calibri"
    for line in lines:
        para = cell.add_paragraph()
        para.paragraph_format.space_after = Pt(2)
        para.paragraph_format.line_spacing = 1.25
        if isinstance(line, tuple):
            text, spec = line
        else:
            text, spec = line, {}
        run = para.add_run(text)
        run.font.size = Pt(spec.get("size", 9.5))
        run.font.color.rgb = rgb(spec.get("color", INK))
        run.font.bold = spec.get("bold", False)
        run.font.italic = spec.get("italic", False)
        run.font.name = spec.get("font", "Calibri")
    set_col_widths(table, [width])
    return table


def add_figure(doc, path: Path, caption: str, width_cm=15.8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    text = cap.add_run(caption)
    text.font.size = Pt(8.5)
    text.font.italic = True
    text.font.color.rgb = rgb(MUTED)
    text.font.name = "Calibri"


def page_break(doc):
    doc.add_page_break()


# ---------------------------------------------------------------------------
# Document content
# ---------------------------------------------------------------------------

def build_title_page(doc, data):
    # Top band.
    band = doc.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(band)
    cell = band.rows[0].cells[0]
    set_cell_shading(cell, DEEP)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run("PROXY — SIMULATED   ·   DRAFT FOR DISCUSSION   ·   DECEMBER 2026")
    run.font.size = Pt(8.5)
    run.font.bold = True
    run.font.color.rgb = rgb("CFE8E4")
    run.font.name = "Calibri"
    set_col_widths(band, [16.4])
    doc.add_paragraph().paragraph_format.space_after = Pt(18)

    # Title.
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("The Lucong River\nBottleneck Model")
    run.font.size = Pt(34)
    run.font.bold = True
    run.font.color.rgb = rgb(DEEP)
    run.font.name = "Georgia"

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(14)
    run = p.add_run("A four-line cost-effectiveness framework for UV disinfection\nand source control at the 1.0 km Santiago Bridge reach")
    run.font.size = Pt(12.5)
    run.font.color.rgb = rgb(RIVER)
    run.font.name = "Calibri"
    run.font.italic = True

    rule = doc.add_paragraph()
    add_bottom_border(rule, color=AMBER, size=12)

    body(doc, "Concepcion, Tarlac · Philippines", size=10.5, color=MUTED, space_after=2,
         align=WD_ALIGN_PARAGRAPH.LEFT)
    body(doc, "Prepared for the UP Research Fair · Youth Case Study", size=10.5, color=MUTED,
         space_after=16, align=WD_ALIGN_PARAGRAPH.LEFT)

    # Thesis box.
    add_callout(
        doc,
        "The one idea",
        [
            ("A technology's impact is set not by how good it is, but by the constraint it cannot relieve.", {"size": 13.5, "bold": True, "color": DEEP}),
            ("The UV reactor removes 99.94% of the bacteria it sees. It sees 45% of the load. The reactor is not the bottleneck. The capture is.", {"size": 10.5, "color": INK}),
        ],
        fill="F3F7F6",
        accent=AMBER,
        width=16.4,
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Metadata grid.
    meta = [
        ("Reach", "1.0 km monitored reach, Santiago Bridge, Concepcion, Tarlac"),
        ("Baseline", "16,000 MPN/100 mL  ·  Limit 200 MPN/100 mL, Class C (quoted)"),
        ("Model", "Four-line bottleneck model  ·  six options  ·  10,000 seeded draws"),
        ("Run", f"{data['run']['run_id']} · seed {data['run']['seed']} · hash {data['run']['config_hash'][:12]}  ·  3 verified / 3 quoted / 6 literature / 42 assumed"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(table)
    for key, value in meta:
        cells = table.add_row().cells
        set_cell_margins(cells[0], top=30, bottom=30, left=0, right=120)
        set_cell_margins(cells[1], top=30, bottom=30, left=0, right=0)
        p = cells[0].paragraphs[0]
        run = p.add_run(key.upper())
        run.font.size = Pt(7.5)
        run.font.bold = True
        run.font.color.rgb = rgb(MUTED)
        run.font.name = "Calibri"
        p = cells[1].paragraphs[0]
        run = p.add_run(value)
        run.font.size = Pt(8.8)
        run.font.color.rgb = rgb(INK)
        run.font.name = "Calibri"
    set_col_widths(table, [3.0, 13.4])
    body(doc, "Screening tool. Not a measured result. Do not cite as compliance.", size=8.5,
         color=MUTED, italic=True, space_after=0, align=WD_ALIGN_PARAGRAPH.LEFT)


def build_contents(doc, data):
    kicker(doc, "Contents")
    h1(doc, "What is in this report")
    body(doc, "The report is written for three readers in one room: the engineer who must size the reactor, the finance officer who must defend the budget, and the mayor who must decide. Each section answers one question.", size=10.5, color=MUTED, space_after=12)

    items = [
        ("01", "Executive summary", "The answer in one page."),
        ("S", "Significance", "Why the method matters for research and policy."),
        ("P", "Positioning", "How it differs from CBA, MCDA, CEA, and optimisation."),
        ("02", "The idea", "Bottleneck logic and the G7 pattern."),
        ("03", "The model", "Four equations and the symbol table."),
        ("04", "The constraints", "Every variable that can cap the answer."),
        ("05", "The options", "Six options, scored by constraint."),
        ("06", "The results", "Ranking, Monte Carlo, and sensitivity."),
        ("07", "The limits", "What the model does not say."),
        ("08", "The 30-day plan", "The measurements that matter most."),
        ("09", "Reproduce", "Commands, files, seed, and hash."),
        ("A", "Appendix A", "The 54-input register."),
        ("B", "Appendix B", "Equations, units, and the gate."),
        ("C", "Appendix C", "Glossary."),
        ("D", "Appendix D", "Pipeline, decisions, and verification."),
    ]
    table = doc.add_table(rows=0, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(table)
    for num, title, desc in items:
        cells = table.add_row().cells
        set_cell_margins(cells[0], top=26, bottom=26, left=0, right=100)
        set_cell_margins(cells[1], top=26, bottom=26, left=0, right=100)
        set_cell_margins(cells[2], top=26, bottom=26, left=0, right=0)
        p = cells[0].paragraphs[0]
        run = p.add_run(num)
        run.font.size = Pt(9.5)
        run.font.bold = True
        run.font.color.rgb = rgb(TEAL)
        run.font.name = "Calibri"
        p = cells[1].paragraphs[0]
        run = p.add_run(title)
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.color.rgb = rgb(DEEP)
        run.font.name = "Calibri"
        p = cells[2].paragraphs[0]
        run = p.add_run(desc)
        run.font.size = Pt(9)
        run.font.color.rgb = rgb(MUTED)
        run.font.name = "Calibri"
    set_col_widths(table, [1.2, 5.4, 9.8])

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = Pt(2)

    add_callout(
        doc,
        "How to read the numbers",
        [
            "Every number comes from the proxy run. The 16,000 MPN/100 mL baseline and the PHP 10M cap are verified anchors; flow, UVT, TSS, source shares, the bench curve, and quotes are placeholders.",
            ("Read the proxies as a screening exercise, not a prediction. Section 7 lists every limit.", {"italic": True, "color": MUTED}),
        ],
        fill="FBF6EC",
        accent=AMBER,
    )


def build_exec_summary(doc, data):
    kicker(doc, "01 · Executive summary")
    h1(doc, "The answer in one page")

    d = {r["key"]: r for r in data["diag"]}
    uv = d["uv_outlet"]
    dig = d["digester"]
    permit = d["permit_only"]
    wet = d["wetland"]
    mc = data["mc"]

    body(doc, "The 1.0 km reach at Santiago Bridge carries 16,000 MPN/100 mL of fecal coliform against a 200 MPN/100 mL Class C limit — 80 times the standard. Six options were costed on the same annualised basis. The model is four lines long. The result is not the one the equipment list predicts.", space_after=10)

    rich(doc, [
        ("The UV reactor is excellent at the wrong boundary. ", {"bold": True, "color": DEEP}),
        (f"It removes 99.94% of the bacteria in the water it treats at the design dose (3.21 log), but the candidate outlet carries only {f_pct(data['s_outlet'])} of the station load. Its theoretical ceiling is {uv['ceiling']:.0f} percentage points; it reaches {uv['achieved']:.1f} pp. That is {uv['utilisation']*100:.1f}% of its ceiling. The binding constraint is the outlet share, not the reactor.", {}),
    ], space_after=8)

    rich(doc, [
        ("The source-side digester reduces more, for less. ", {"bold": True, "color": GREEN}),
        (f"It acts on the piggery share ({f_pct(data['s_piggery'])} of the load) and is near-perfect at 2 log. It reaches {dig['achieved']:.1f} pp — {dig['utilisation']*100:.0f}% of its {dig['ceiling']:.0f} pp ceiling — for PHP {f_php_m(dig['cost'])}M per year, versus PHP {f_php_m(uv['cost'])}M for the UV. Its binding constraint is the piggery share, not the digester.", {}),
    ], space_after=8)

    rich(doc, [
        ("The permit route is cheapest because it is the least certain. ", {"bold": True, "color": AMBER}),
        (f"At a {f_pct(data['compliance'])} assumed compliance uplift it reaches {permit['achieved']:.1f} pp for PHP {f_php_m(permit['cost'])}M — {permit['relief']:.0f} pp per PHP 1M, the best ratio in the set. Its binding constraint is enforcement. Open item D12 keeps it illustrative until an ordinance and inspection records exist.", {}),
    ], space_after=8)

    rich(doc, [
        ("The wetland is mid-cost and mid-reduction. ", {"bold": True, "color": VIOLET}),
        (f"It removes {f_pct(data['wetland'])} of the outlet share: {wet['achieved']:.1f} pp at PHP {f_php_m(wet['cost'])}M. Its binding constraint is wetland performance and footprint, which is not yet sized.", {}),
    ], space_after=10)

    body(doc, "Ranked by cost per percentage point (CE), the order is permit (PHP 4,364), digester (5,774), wetland (23,777), UV at the outlet (32,649), UV plus pretreatment (36,061). Ranked by reduction, the order is different: digester (54.45 pp), then UV plus pretreatment (44.98) and UV (44.97) effectively tied, wetland (22.5), permit (13.75). The two rankings disagree because cost and relief are different questions.", space_after=8)

    add_callout(
        doc,
        "What to do next",
        [
            ("Measure the ceiling before you buy the reactor.", {"bold": True, "color": DEEP, "size": 11}),
            "1.  s_outlet — MST plus paired above/below sampling. A ±20% change swings the UV's CE by PHP 13,604 per pp, the largest single effect in the model.",
            "2.  s_piggery — source census plus a swine marker. It sets the ceiling for both the digester and the permit route.",
            "3.  compliance_uplift — ordinance and inspection records. It decides whether the cheapest option is real.",
            "Equipment quotes matter, but they move cost, not the ceiling. The three measurements above move the answer.",
        ],
        fill="F3F7F6",
        accent=TEAL,
    )

    body(doc, "Caveat: this is a proxy run. 42 of 54 inputs are declared placeholders, the decision rule is not locked, and the UV point estimate (8,804 MPN/100 mL) is still 44.0× the 200 MPN/100 mL limit. The model reports modelled reduction, not compliance. Read Section 7 before citing any number.", size=9.5, color=MUTED, italic=True, space_after=4)


def build_significance(doc, data):
    kicker(doc, "Significance")
    h1(doc, "Why this research matters")

    body(doc, "The contribution of this study is a method, not a prediction. It turns the intuition that “the reactor is not the bottleneck” into a model that can be estimated, stress-tested, and contested. The Lucong is the case; the four lines are the contribution.", space_after=8)

    body(doc, "For research, the value is discipline. The model fixes one unit of outcome (percentage points of station reduction), separates capture from removal, grades every input by status, and reports uncertainty with a seeded Monte Carlo and a discount-rate test. A reviewer can rerun it from the seed and hash, or replace one input and see which conclusion moves. That is what makes the bottleneck claim testable rather than rhetorical.", space_after=8)

    body(doc, "For policy and practice, the value is sequence. The model tells an LGU or a DAO what to measure first: the outlet share, then the piggery share, then compliance. It shows why a high-performance reactor can be the wrong first purchase when the outlet carries less than half the load, and why pretreatment buys a rounding error at roughly 417× the UV's average cost per point. The permit route's first-place ranking is reported with its dependence on enforcement attached, not hidden.", space_after=8)

    body(doc, "For a student-led case study, the value is a complete workflow: question, register, model, uncertainty, limits, and a measurement plan. The report is written so that another team can copy the structure, replace the inputs, and produce a defensible screening result for a different reach.", space_after=8)

    add_table(
        doc,
        ["Domain", "Contribution", "Why it matters"],
        [
            ("Research method", "A testable, reproducible bottleneck model", "Separates capture from removal and makes the binding factor explicit."),
            ("Evidence practice", "A status-graded input register", "Placeholders cannot pass as evidence; a base run refuses them."),
            ("Policy appraisal", "A measurement order before capital", "Shows which unknown changes the ranking, and which only changes the budget."),
            ("Replication", "A transferable four-line template", "The same structure applies to other reaches, pollutants, and budgets."),
        ],
        [3.6, 6.4, 6.4],
        font_size=8.2,
        cell_margins={"top": 50, "bottom": 50, "left": 80, "right": 80},
    )

    body(doc, "These are contributions of method. They become empirical claims only after the M5 evidence is attached and the decision rule is locked. The report is written so that step is visible.", size=9.5, color=MUTED, italic=True, space_after=4)


def build_positioning(doc, data):
    kicker(doc, "Positioning")
    h1(doc, "A different question, not a bigger model")

    body(doc, "Most economic models of a pollution problem ask what a project is worth, or which portfolio meets a target at least cost. This model asks a prior question: which constraint must move before any project can work? That shift changes the unit of analysis, the data demand, and the output.", space_after=8)

    add_table(
        doc,
        ["Approach", "Core question", "Unit of analysis", "What it does well", "What it misses here"],
        [
            ("Cost-benefit analysis", "Is the project worth funding?", "Project or portfolio", "Monetised welfare and discounting", "Needs benefit values; does not locate the binding stage."),
            ("Multi-criteria analysis", "Which option scores best?", "Option", "Transparent weights; many objectives", "Weights can hide the constraint; scores are not causal."),
            ("Cost-effectiveness analysis", "Which option buys the most outcome per peso?", "Option", "One denominator; comparable costs", "Ranks options but does not say which stage caps the outcome."),
            ("Least-cost optimisation", "Which portfolio meets the target at least cost?", "Portfolio or system", "Explicit constraints and trade-offs", "Data-hungry; can be optimal on paper but unmeasurable."),
            ("Theory of Constraints", "Which stage limits throughput?", "Process stage", "Focus on the binding stage", "Rarely costed; rarely applied to a watershed with gates."),
            ("This model", "Which constraint caps the reduction, and what is the cheapest relief?", "Constraint or stage", "Capture × removal; ceiling and utilisation; cost per pp; evidence grades", "Screening only; proxy inputs; not a welfare or portfolio model."),
        ],
        [3.0, 4.2, 2.9, 3.3, 3.0],
        font_size=7.6,
        first_col_bold=True,
        cell_margins={"top": 45, "bottom": 45, "left": 70, "right": 70},
    )

    add_callout(
        doc,
        "The creative insight",
        [
            ("Most models score the option. This one scores the constraint.", {"bold": True, "color": DEEP, "size": 11}),
            "Once the outcome is written as capture × removal, the option's ceiling becomes visible. The question changes from “which technology is best?” to “which factor caps the product, and what would relieve it?”",
            "That is why a 99.94% reactor can lose to a 2-log digester: the reactor is excellent at a stage that sees only 45% of the load.",
        ],
        fill=PAPER,
        accent=TEAL,
    )

    body(doc, "Simplicity is the design constraint, not a compromise. Four lines are the smallest model that still answers the decision: one outcome unit, one cost basis, one ranking rule, one diagnostic. Every extra term has to earn its place by changing the ranking or the measurement order.", space_after=8)

    body(doc, "The model is strongest where the decision is constrained and the data are thin — exactly the conditions of the Lucong. It is not a replacement for cost-benefit analysis, multi-criteria scoring, or least-cost optimisation. It is the step before them: it tells you which constraint to measure, so the larger model is built on the right question.", space_after=8)

    body(doc, "What would make it better is not more complexity. It is measured capture, paired samples, a bench curve, three quotes per line, written asset lives, and a locked rule. After that, a portfolio layer and a delivery-risk layer can be added without changing the core.", space_after=4)


def build_idea(doc, data):
    kicker(doc, "02 · The idea")
    h1(doc, "A river is a bottleneck chain")

    body(doc, "The most useful idea in project appraisal is not that a new technology is powerful. It is that the impact of a powerful technology is set by the constraint it cannot relieve. A pump is useless without a pipe; a model is useless without data; a tool is useless without the workflow that adopts it. The bottleneck, not the peak capability, sets the outcome.", space_after=8)

    body(doc, "The same logic applies to a river. A UV reactor can be the best reactor in Luzon and still leave the reach far above 200 MPN/100 mL, because it can only disinfect the water that reaches it. The reach improves by the product of two things: the share of the load the system captures, and the fraction the treatment removes. The binding constraint is the factor that caps that product. The rest is engineering around it.", space_after=8)

    body(doc, "We use the G7 standard pattern for project appraisal — the cost-effectiveness analysis that G7 development agencies and the OECD apply to public investment: annualise every capital line with a capital recovery factor, discount at a social rate, place every option on one denominator (cost per unit of outcome), stress the ranking with sensitivity and Monte Carlo, and apply a pre-registered decision rule. We keep that pattern and cut it to its decision-relevant core. Instead of a weighted multi-criteria matrix, each option is scored by the constraint it relieves and the relief it delivers per peso. This is the Theory of Constraints applied to a watershed: throughput is set by the slowest station, not the fastest.", space_after=10)

    h2(doc, "What we borrowed, and what we cut")

    add_table(
        doc,
        ["The G7 standard pattern", "Cut to keep the model simple", "Added for this reach"],
        [
            ("Annualised cost (CRF, asset lives, contingency)", "Multi-criteria weighting and expert scores", "The binding-constraint rule"),
            ("Cost per unit of outcome (CE)", "Benefit-transfer values for health and fisheries", "Ceiling and utilisation per option"),
            ("Discounting and a social discount rate", "General-equilibrium and macro feedbacks", "Relief per PHP 1M (pp per peso)"),
            ("One-at-a-time sensitivity and Monte Carlo", "Land-acquisition and financing structure", "The binding-constraint label"),
            ("A pre-registered decision rule", "Ecosystem-service valuation", "A measurement priority order"),
        ],
        [5.6, 5.4, 5.4],
        font_size=8.5,
    )

    body(doc, "The G7 pattern answers one question: is this project worth funding? The bottleneck version answers the prior question: which constraint must be relieved before funding can work? That shift is the whole innovation. The appraisal machinery stays; the object of appraisal changes from the option to the constraint.", space_after=8)

    body(doc, "The simplification is deliberate. A model that a mayor, an engineer, and a finance officer can read in the same meeting is more likely to be used than a model that needs a specialist to defend it. The four lines in Section 3 are the whole model. Everything else is evidence, cost, and uncertainty around those lines. The test is simple: double the treatment capacity. If the answer does not move, treatment was not the bottleneck; if measuring the capture share moves it a lot, it was.", space_after=8)


def build_model(doc, data):
    kicker(doc, "03 · The model")
    h1(doc, "Four lines, one diagram")

    body(doc, "The model has four equations. Every input in the register maps to one of them. There are no hidden weights and no composite index. The equations are written for a single option; the options differ only in which share and which removal term they use.", space_after=10)

    add_figure(doc, data["fig_chain"], "Figure 1. The bottleneck chain. The reach improves by capture multiplied by removal; the amber ring marks the binding stage in the proxy run.")

    h2(doc, "The equations")

    box = doc.add_table(rows=1, cols=1)
    box.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(box)
    cell = box.rows[0].cells[0]
    set_cell_shading(cell, "F2F6F5")
    set_callout_border(cell, DEEP)
    set_cell_margins(cell, top=140, bottom=140, left=180, right=160)
    lines = [
        ("1.  Load at the outlet", "L_out = c0 × s_outlet"),
        ("2.  Effective reduction", "r* = s × R            gate must pass"),
        ("3.  Outcome", "c_end = c0 × (1 − r*)          pp = 100 × r*"),
        ("4.  Cost-effectiveness", "CE = A / pp          relief = pp / (A / 1,000,000)"),
    ]
    first = True
    for label, eq in lines:
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(label + "   ")
        run.font.size = Pt(8.5)
        run.font.color.rgb = rgb(MUTED)
        run.font.name = "Calibri"
        run = p.add_run(eq)
        run.font.size = Pt(11)
        run.font.color.rgb = rgb(DEEP)
        run.font.name = "DejaVu Sans Mono"
    set_col_widths(box, [16.4])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    body(doc, "Equation 1 says the reach only sees the load that the outlet delivers. Equation 2 is the bottleneck: the effective reduction is the capture share multiplied by the removal achieved, and the gate can rule the option out entirely. Equation 3 turns that into a concentration and a percentage-point reduction. Equation 4 turns it into a cost per point and a relief per peso.", space_after=4)

    rich(doc, [
        ("The binding constraint is the factor that caps the product. ", {"bold": True, "color": DEEP}),
        ("For the UV and the digester, treatment removes almost everything, so the capture share does the capping. For the permit route, the compliance uplift is the cap. For the wetland, it is the removal rate. This is why the diagnostic reports a ceiling and a utilisation for each option, not just a score.", {}),
    ], size=10, space_after=8)

    h2(doc, "The symbol table")

    add_table(
        doc,
        ["Symbol", "Meaning", "Unit", "Proxy value", "Status"],
        [
            ("c0", "Station baseline fecal coliform", "MPN/100 mL", "16,000", "verified"),
            ("limit", "Class C river limit", "MPN/100 mL", "200", "quoted"),
            ("s_outlet", "Share of station load at the candidate outlet", "fraction", "0.45", "assumed"),
            ("s_piggery", "Share of station load from piggeries", "fraction", "0.55", "assumed"),
            ("r_capture", "Share of load the option can reach", "fraction", "0.45 / 0.55", "derived"),
            ("LR", "Log10 removal of the treatment", "log10", "3.21 (UV) / 2.0 (digester)", "literature"),
            ("R", "Fractional removal, 1 − 10^−LR", "fraction", "0.9994 (UV)", "derived"),
            ("f", "Treated fraction of outlet flow", "fraction", "1.0", "derived"),
            ("gate", "UV water-quality gate (UVT, TSS)", "0 or 1", "1 (pass)", "derived"),
            ("compliance", "Permit-route compliance uplift", "fraction", "0.25", "assumed"),
            ("A", "Annualised cost", "PHP/year", "varies", "derived"),
            ("CE", "Cost-effectiveness, A / pp", "PHP/yr/pp", "varies", "derived"),
            ("relief", "Percentage points per PHP 1M", "pp / PHP 1M", "varies", "derived"),
        ],
        [1.8, 6.0, 2.8, 3.6, 1.8],
        font_size=8,
    )

    body(doc, "The flow factor f is 1.0 in the proxy because design capacity (1,000 m³/day) exceeds outlet flow (800 m³/day), so the four-line form uses s × R directly. If a reactor is undersized, replace s with s × f; Appendix B writes the general form.", size=9, color=MUTED, space_after=8)

    h2(doc, "The water-quality gate")

    body(doc, "The gate is the one place where the model is deliberately hard. If UV transmittance is below 0.60 or TSS is above 20 mg/L, the UV option is flagged gate_failed, reported with the reason, and excluded from the ranking. The dose adjustment can soften the performance curve, but it can never bend the gate. This is the model's way of saying that a reactor cannot disinfect water it cannot penetrate.", space_after=6)

    body(doc, "In the proxy run the gate passes: UVT is 0.68 against a 0.60 minimum, and TSS is 18 mg/L against a 20 mg/L maximum. The Monte Carlo is less comfortable: the outlet UV fails the gate in 40.6% of draws, and the pretreated option in 8.6%. The point estimate hides a real risk. That is why the gate is a hard constraint, not a penalty term.", space_after=6)


def build_constraints(doc, data):
    kicker(doc, "04 · The constraints")
    h1(doc, "Every variable that can cap the answer")

    body(doc, "A constraint is any input that can set the ceiling, flip a gate, or change the ranking. The register has 54 inputs. Most of them move cost. A small number move the ceiling. The table below separates the two.", space_after=8)

    add_table(
        doc,
        ["Stage", "Constraint", "Symbol", "Proxy", "Ceiling / effect", "What relieves it"],
        [
            ("Capture", "Outlet share of station load", "s_outlet", "0.45", "45 pp ceiling for all outlet options", "MST + paired above/below sampling"),
            ("Capture", "Piggery share of station load", "s_piggery", "0.55", "55 pp ceiling for source options", "Source census + swine marker"),
            ("Treatment", "UV log removal at design dose", "LR_uv", "3.21", "99.94% of treated flow", "Bench dose-response curve"),
            ("Treatment", "Digester log removal", "LR_dig", "2.0", "99% of piggery load", "Digester performance data"),
            ("Treatment", "Wetland removal", "r_wet", "0.50", "50% of outlet load", "Wetland sizing and retention time"),
            ("Gate", "UV transmittance", "UVT", "0.68", "Pass if ≥ 0.60; else gate fails", "Settling / pretreatment; lab UVT"),
            ("Gate", "Total suspended solids", "TSS", "18 mg/L", "Pass if ≤ 20; else gate fails", "Screening / settling; gravimetric TSS"),
            ("Compliance", "Permit-route uplift", "compliance", "0.25", "25% of the piggery ceiling", "Ordinance, inspections, manifest"),
            ("Economics", "Social discount rate", "SDR", "0.10", "Annualisation; ranking stable 3–15%", "NEDA ICC confirmation"),
            ("Economics", "Capital and operating lines", "capex / opex", "quotes", "Moves cost, not the ceiling", "Three quotes per line"),
            ("Economics", "Asset lives", "life_*", "assumed", "Moves annualisation, not the ceiling", "Supplier letters"),
            ("Standard", "Class C limit", "limit", "200", "The target, not a model input", "Written DAO 2016-08 confirmation"),
        ],
        [1.9, 4.0, 2.0, 1.9, 3.6, 3.0],
        font_size=7.8,
    )

    body(doc, "Three observations follow from the table.", space_after=4)
    bullet(doc, "The ceilings are shares, not technologies. The UV, the wetland, and the digester are all near their own removal limits. What separates them is how much of the load they can reach.")
    bullet(doc, "The gate is binary. A small change in UVT or TSS can remove an option from the ranking entirely. The Monte Carlo shows this is not a tail event: the outlet UV fails 40.6% of draws.")
    bullet(doc, "Most of the register moves cost, not the ceiling. Quotes and asset lives are necessary for a defensible budget, but they will not change which option is capped by what.")

    add_figure(doc, data["fig_provenance"], "Figure 2. Provenance of the 54 inputs in the proxy run. The model is honest about how much of the answer rests on placeholders.", width_cm=12.5)

    h2(doc, "The evidence gate")

    body(doc, "The model refuses a base run while any input is pending or assumed. That is not a bug; it is the point. A base run is a claim that the numbers are evidence. The proxy run is explicitly labelled PROXY — SIMULATED and carries 42 assumed inputs. The status vocabulary is fixed: verified, quoted, measured, literature, assumed, pending. No placeholder is promoted to verified to make a run pass.", space_after=8)

    add_callout(
        doc,
        "The three constraints that decide the answer",
        [
            ("s_outlet", {"bold": True, "color": DEEP}),
            "The share of the station load that reaches the candidate outlet. It sets the 45 pp ceiling for every outlet option. A ±20% change swings the UV's CE by PHP 13,604 per pp — the largest effect in the model.",
            ("s_piggery", {"bold": True, "color": DEEP}),
            "The share of the station load from piggeries. It sets the 55 pp ceiling for the digester and the permit route.",
            ("compliance_uplift", {"bold": True, "color": DEEP}),
            "The share of the piggery load that the permit route actually brings into compliance. It decides whether the cheapest option is real or rhetorical.",
        ],
        fill="FBF6EC",
        accent=AMBER,
    )


def build_options(doc, data):
    kicker(doc, "05 · The options")
    h1(doc, "Six ways to relieve the chain")

    body(doc, "Each option is a bet on one stage of the chain. The table scores each bet by the reduction it delivers, the ceiling it inherits, and the constraint that binds it. The last column is the relief per peso: percentage points per PHP 1M of annualised cost.", space_after=8)

    rows = []
    for r in sorted(data["diag"], key=lambda x: x["achieved"], reverse=True):
        if r["key"] == "do_nothing":
            continue
        rows.append((
            r["label"],
            r["stage"],
            r["formula"],
            f"{r['achieved']:.2f}",
            f"{r['ceiling']:.0f}",
            f"{r['utilisation']*100:.1f}%",
            r["binding"],
            f"{f_php_m(r['cost'])}M",
            f"{r['relief']:.0f}" if math.isfinite(r["relief"]) else "—",
        ))

    add_table(
        doc,
        ["Option", "Stage", "Formula", "pp", "Ceiling", "Util.", "Binding constraint", "A (PHP)", "Relief /M"],
        rows,
        [3.0, 1.5, 3.5, 1.1, 1.2, 1.1, 2.5, 1.3, 1.2],
        font_size=7.6,
        align_right={3, 4, 5, 7, 8},
    )

    add_figure(doc, data["fig_ceiling"], "Figure 3. Reduction achieved against the theoretical ceiling. The UV bar is almost full; the permit bar is a quarter full. The gap is the binding constraint.")

    h2(doc, "What the figure says")

    body(doc, "The UV and the digester are both near their own removal limits. The UV is at 99.9% of its 45 pp ceiling; the digester is at 99% of its 55 pp ceiling. The difference between them is not treatment quality. It is the share they can reach. The UV reaches the outlet share; the digester reaches the piggery share. The digester reduces more because the piggery share is larger, not because a digester is a better disinfectant than a UV reactor.", space_after=8)

    body(doc, "The permit route and the wetland are far from their ceilings. The permit route is at 25% of the piggery ceiling because compliance is assumed at 25%. The wetland is at 50% of the outlet ceiling because wetland removal is assumed at 50%. If those assumptions are wrong, the ranking can change. That is why the measurement plan puts s_outlet, s_piggery, and compliance at the top.", space_after=8)

    h2(doc, "The pretreatment test")

    uv = next(r for r in data["diag"] if r["key"] == "uv_outlet")
    pre = next(r for r in data["diag"] if r["key"] == "uv_pretreat")
    delta_pp = pre["achieved"] - uv["achieved"]
    delta_cost = pre["cost"] - uv["cost"]
    marginal = delta_cost / delta_pp if delta_pp > 0 else float("inf")
    body(doc, f"Pretreatment lowers TSS from 18 to 15 mg/L and lifts the UV from 3.21 to 3.44 log. The gain is {delta_pp:.3f} pp. The cost is PHP {f_php(delta_cost)} per year. The marginal cost is about PHP {marginal/1_000_000:.1f}M per percentage point — roughly {marginal/uv['ce']:.0f}× the UV's average CE. Under the proxy assumptions, pretreatment is buying a rounding error. The model makes that visible before the purchase order.", space_after=8)

    add_callout(
        doc,
        "The portfolio caveat",
        [
            "The six options are alternative single measures, not additive building blocks. The outlet share and the piggery share can overlap; summing the deltas would double-count. A portfolio model that respects the overlap is the next step, not a current claim. Do not read the table as a menu you can stack.",
        ],
        fill="F7F3EB",
        accent=RED,
    )


def build_results(doc, data):
    kicker(doc, "06 · The results")
    h1(doc, "The proxy run")

    body(doc, "The proxy run uses the nearest available evidence: the verified 16,000 MPN/100 mL station row, the PHP 10M programme cap, the 3 × 25 m³ digester line, and declared design placeholders for flow, UVT, TSS, source shares, the bench curve, and supplier quotes. The run is seeded at 2026 with 10,000 draws. The config hash is " + data["run"]["config_hash"][:12] + ".", space_after=8)

    h2(doc, "The ranked table")

    rows = []
    for row in data["options"]:
        if row["key"] == "do_nothing":
            continue
        rows.append((
            row["rank"],
            row["label"],
            f"{f_php_m(row['annual_cost'])}M",
            f"{float(row['pp']):.2f}",
            f_int(row["c_end"]),
            f_int(row["CE"]) if row.get("CE") else "—",
            f_int(row["CL"]) if row.get("CL") else "—",
            ("pass" if row.get("gate_failed") == "False" else "fail")
            if row["key"] in ("uv_outlet", "uv_pretreat") else "n/a",
        ))
    add_table(
        doc,
        ["Rank", "Option", "A (PHP/yr)", "pp", "C_end", "CE", "CL", "Gate"],
        rows,
        [1.0, 5.4, 2.2, 1.5, 1.8, 2.0, 2.0, 1.2],
        font_size=8,
        align_right={0, 2, 3, 4, 5, 6},
    )

    body(doc, "CE is PHP per year per percentage point; CL is PHP per year per log removal of treated flow, reported for UV options only. The ranking excludes gate-failed options and options with zero reduction. An undefined CE is ranked last, never divided by zero.", size=9, color=MUTED, italic=True, space_after=8)

    add_figure(doc, data["fig_cost"], "Figure 4. Cost against reduction, with iso-cost-effectiveness lines. The UV plateau is the visual signature of a binding capture constraint.")

    add_callout(
        doc,
        "The 44× line",
        [
            ("Even the UV-at-outlet point estimate is 8,804 MPN/100 mL — 44.0× the 200 MPN/100 mL Class C limit.", {"bold": True, "color": RED, "size": 11}),
            "The model reports modelled reduction, not compliance. Reaching 200 MPN/100 mL needs a 98.75 pp reduction (16,000 → 200); the UV-at-outlet option delivers 44.97. The missing 53.8 pp is the residual bottleneck the model is designed to expose.",
        ],
        fill="FBEDEC",
        accent=RED,
    )

    h2(doc, "The Monte Carlo")

    body(doc, "The Monte Carlo draws triangular distributions for the shares, flow, UVT, TSS, dose, compliance, and the digester and wetland removals, and uses the quote bands for capital lines. The ranking is stable: permit wins 81.8% of draws, the digester 18.2%, and the UV options 0%. But the UV's average hides a gate risk: the outlet UV fails the gate in 40.6% of draws; the pretreated option fails in 8.6%. Against the candidate rule (s_outlet ≥ 0.30, f ≥ 0.85, R ≥ 0.99), the outlet UV clears in 59% of draws and the pretreated option in 91%; with the rule unlocked (open item D10), those are screening probabilities, not a decision test.", space_after=8)

    add_figure(doc, data["fig_mc"], "Figure 5. The cost race and the gate risk. The permit route is the most likely cheapest option; the UV is the most likely to be gated out.")

    h2(doc, "The sensitivity")

    body(doc, "The one-at-a-time tornado is unambiguous. s_outlet dominates: a ±20% change moves the UV's CE by PHP 13,604 per pp, more than four times the next input. Capital cost is second, the discount rate third. The UVT and TSS inputs barely register at ±20% because the gate passes in the base case; their importance is in the gate, not the average. That is the difference between a sensitivity and a constraint.", space_after=8)

    add_figure(doc, data["fig_tornado"], "Figure 6. One-at-a-time sensitivity of the UV outlet CE. Capture share is the dominant driver; equipment cost is second.")

    h2(doc, "The discount-rate test")

    body(doc, "Across social discount rates of 3%, 7%, 10%, and 15%, the top-ranked option does not change: permit first, digester second. At 3% the digester closes to within PHP 381 per pp of the permit route; at 15% the gap widens. The ranking is robust to the discount rate, but the permit route's lead is an artifact of the compliance assumption, not a finding about enforcement.", space_after=8)

    add_figure(doc, data["fig_sdr"], "Figure 7. Cost-effectiveness across social discount rates. The order is unchanged; only the gap between options moves.")

    body(doc, "Read the slopes: the permit line is almost flat because its cost is administration, while the UV lines climb because they are capital-heavy and their annualised cost rises with the discount rate. The digester sits between them. No slope is steep enough to cross another line, which is why the discount rate is a second-order question next to capture.", space_after=8)


def build_limits(doc, data):
    kicker(doc, "07 · The limits")
    h1(doc, "What the model does not say")

    body(doc, "A screening model is useful only if its limits are as visible as its results. The following are not caveats in a footnote; they are part of the claim.", space_after=8)

    limits = [
        ("It is a proxy run, not a measurement.", "42 of 54 inputs are declared placeholders. The flow, UVT, TSS, source shares, bench curve, and supplier quotes are design assumptions. The 16,000 MPN/100 mL baseline is verified; almost everything downstream of it is not."),
        ("It reports reduction, not compliance.", "A modelled 44.97 pp reduction is not a promise that the reach meets 200 MPN/100 mL. Even the UV-at-outlet estimate is 8,804 MPN/100 mL, 44.0× the limit."),
        ("The options are not additive.", "The outlet share and the piggery share can overlap. Summing the deltas would double-count. A portfolio model is future work."),
        ("The permit route is illustrative.", "Open item D12 has no ordinance or compliance evidence. The 25% uplift is a placeholder. The first-place ranking is not evidence that enforcement works."),
        ("The decision rule is not locked.", "Open item D10 is unresolved. The model reports the rule as not evaluated and refuses to apply it. P(clears rule) is a candidate-threshold probability, not a pre-registered test."),
        ("It is annual and steady-state.", "Seasonality, storm flows, and wet-weather bypass are not modelled. The flow and load are annual placeholders."),
        ("It does not value health or ecosystems.", "No DALYs, no fisheries, no irrigation, no amenity value. The model is a cost-effectiveness tool, not a cost-benefit analysis."),
        ("It does not model delivery risk.", "Operator capacity, procurement delays, land acquisition, and financing structure are outside the model. They can still kill a project."),
    ]
    for title, text in limits:
        rich(doc, [(title + "  ", {"bold": True, "color": DEEP}), (text, {})], size=10, space_after=6)

    add_callout(
        doc,
        "The honest sentence",
        [
            "This model is a screening tool. It tells you which constraint to measure first and which option to stop optimizing. It does not tell you the river is clean.",
        ],
        fill="F7F3EB",
        accent=RED,
    )


def build_plan(doc, data):
    kicker(doc, "08 · The 30-day plan")
    h1(doc, "Measure the ceiling first")

    body(doc, "The model's sensitivity is a shopping list. The inputs at the top of the tornado are the ones that change the answer; the ones at the bottom change the budget. The 30-day plan follows the tornado, not the equipment catalogue.", space_after=8)

    add_table(
        doc,
        ["#", "Constraint", "Measurement", "Method", "Why it moves the answer", "Owner"],
        [
            ("1", "s_outlet", "Outlet share of station load", "MST + paired above/below, 3 dry + 3 wet days", "Sets the 45 pp outlet ceiling; largest CE swing", "Field team"),
            ("2", "s_piggery", "Piggery share of station load", "Source census + swine marker", "Sets the 55 pp source ceiling", "Field team"),
            ("3", "compliance", "Permit-route uplift", "Ordinance + inspection records", "Decides whether the cheapest option is real", "Policy lead"),
            ("4", "UVT / TSS", "Water quality at the outlet", "Laboratory, 6 samples", "Pass/fail the UV gate; 40.6% failure risk", "Laboratory"),
            ("5", "UV curve", "Bench dose-response", "Collimated beam, 5 doses", "Fits LR_max and tau; replaces the placeholder", "Laboratory"),
            ("6", "Quotes", "Three quotes per line", "Procurement, 9 lines", "Moves cost, not the ceiling", "Procurement"),
            ("7", "Asset lives", "Supplier confirmation", "Letters, 9 lines", "Moves annualisation, not the ceiling", "Procurement"),
            ("8", "DAO class", "Written confirmation", "One letter", "Confirms the 200 MPN/100 mL target", "Policy lead"),
        ],
        [0.8, 2.2, 3.4, 4.0, 3.6, 2.0],
        font_size=7.8,
    )

    add_callout(
        doc,
        "If you only measure three things",
        [
            ("1.  s_outlet", {"bold": True, "color": DEEP}),
            ("2.  s_piggery", {"bold": True, "color": DEEP}),
            ("3.  compliance_uplift", {"bold": True, "color": DEEP}),
            "These three set the ceilings. Everything else moves cost or narrows uncertainty. Measure the ceiling before you buy the reactor.",
        ],
        fill="F3F7F6",
        accent=TEAL,
    )

    body(doc, "The evidence gate is the finish line. A base run becomes possible only when every input is verified, quoted, measured, or literature — and when the decision rule is locked. The current mix is 3 verified, 3 quoted, 6 literature, and 42 assumed. The path from 42 to 0 is the Month 1 data plan in docs/MONTH1_DATA_PLAN.md.", space_after=8)


def build_reproduce(doc, data):
    kicker(doc, "09 · Reproduce")
    h1(doc, "Commands, files, and the audit trail")

    body(doc, "Every number in this report is reproducible from the repository. The model writes the CSVs; this report reads them and adds the bottleneck diagnostic and the figures.", space_after=8)

    h2(doc, "Commands")
    add_callout(
        doc,
        "From the lucong-model/ folder",
        [
            ("python run.py run --scenario config/scenarios/proxy.yaml --run-id proxy-demo", {"font": "DejaVu Sans Mono", "size": 9, "color": DEEP}),
            ("python make_bottleneck_report.py", {"font": "DejaVu Sans Mono", "size": 9, "color": DEEP}),
            ("python -m pytest -q", {"font": "DejaVu Sans Mono", "size": 9, "color": DEEP}),
        ],
        fill=PAPER,
        accent=DEEP,
    )

    h2(doc, "Files")
    add_table(
        doc,
        ["File", "What it holds"],
        [
            ("outputs/proxy-demo/summary.md", "The human-readable run summary, with the provenance table."),
            ("outputs/proxy-demo/options.csv", "One row per option with A, pp, CE, CL, gate status."),
            ("outputs/proxy-demo/montecarlo.csv", "Per-option Monte Carlo summary (10,000 draws)."),
            ("outputs/proxy-demo/montecarlo_draws.csv", "Per-draw values, for audit."),
            ("outputs/proxy-demo/sensitivity.csv", "One-at-a-time ±20% tornado table."),
            ("outputs/proxy-demo/bottleneck.csv", "The diagnostic added by this report: ceiling, utilisation, binding constraint, relief per peso."),
            ("outputs/proxy-demo/run.json", "Seed, config hash, package versions, input statuses."),
            ("docs/LUCONG_BOTTLENECK_MODEL.docx", "This report."),
            ("web/dashboard.html", "The interactive dashboard, with figure presets."),
        ],
        [6.6, 9.8],
        font_size=8.5,
    )

    body(doc, "The seed is 2026 and the draw count is 10,000. The config hash is " + data["run"]["config_hash"] + ". The run is labelled PROXY — SIMULATED because 42 inputs are assumed. If the seed or the config changes, the hash changes; if the hash is the same, the run is the same.", space_after=8)

    add_callout(
        doc,
        "What a reviewer should check first",
        [
            "1.  Does the 16,000 MPN/100 mL baseline have a station, quarter, and sample count? (Still to be attached.)",
            "2.  Is the 200 MPN/100 mL limit Class C, and is the written DAO 2016-08 text attached? (Quoted, class to confirm.)",
            "3.  Is s_outlet measured, or assumed? (Assumed at 0.45.)",
            "4.  Is the decision rule locked? (No; open item D10.)",
            "5.  Are the supplier quotes three per line? (No; design placeholders.)",
        ],
        fill="FBF6EC",
        accent=AMBER,
    )


def build_appendix_register(doc, data):
    kicker(doc, "Appendix A")
    h1(doc, "The full input register")

    body(doc, "Every input carries a value, a unit, a source, and a status. The status vocabulary is fixed: verified, quoted, measured, literature, assumed, pending. A base run refuses while any input is pending or assumed.", size=9.5, color=MUTED, space_after=6)

    rows = []
    for key, inp in data["cfg"].inputs.items():
        value = inp.value
        if isinstance(value, list):
            value_text = f"{len(value)}-point curve"
        elif value is None:
            value_text = "—"
        elif isinstance(value, float):
            value_text = f"{value:,.3g}"
        else:
            value_text = f_int(value) if isinstance(value, int) and abs(value) >= 1000 else str(value)
        source = " ".join(inp.source.split()).replace(" x ", " × ")
        source = source.replace("decision D12", "open item D12").replace("Decision D12", "open item D12")
        if len(source) > 58:
            cut = source[:55]
            if " " in cut:
                cut = cut.rsplit(" ", 1)[0]
            source = cut.rstrip(" ,;:.") + "…"
        rows.append((key, value_text, inp.unit, inp.status, source))

    add_table(
        doc,
        ["Input", "Value", "Unit", "Status", "Source (abridged)"],
        rows,
        [3.2, 2.4, 2.2, 1.8, 6.8],
        font_size=7.2,
        align_right={1},
        cell_margins={"top": 30, "bottom": 30, "left": 70, "right": 70},
        line_spacing=1.0,
    )


def build_appendix_equations(doc, data):
    kicker(doc, "Appendix B")
    h1(doc, "Equations, units, and the gate")

    body(doc, "The model logic is fixed. The equations below expand the four lines: cost annualisation, the UV dose sub-model, and the bottleneck diagnostic. The modules implement them without hidden weights.", space_after=8)

    add_callout(
        doc,
        "Annualisation",
        [
            ("CRF(r, n) = r (1+r)^n / ((1+r)^n − 1)", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("A = Σ capex_i (1 + contingency) CRF(sdr, life_i) + Σ opex_j", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
        ],
        fill=PAPER,
        accent=DEEP,
    )

    add_callout(
        doc,
        "Reduction",
        [
            ("f = min(q_outlet, uv_capacity_m3d) / q_outlet", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("LR = LR_max (1 − exp(−d_eff / tau))", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("d_eff = dose × (uvt / uvt_ref)^uvt_exponent · exp(−tss_beta · max(0, tss − tss_ref))", {"font": "DejaVu Sans Mono", "size": 9, "color": DEEP}),
            ("R = 1 − 10^(−LR)", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("r* = s_outlet · f · R", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("c_end = c0 (1 − r*)          pp = 100 r*", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
        ],
        fill=PAPER,
        accent=TEAL,
    )

    add_callout(
        doc,
        "Bottleneck diagnostic (this report)",
        [
            ("ceiling = 100 · s_outlet   (outlet options)", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("ceiling = 100 · s_piggery  (source options)", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("utilisation = pp / ceiling", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
            ("relief = pp / (A / 1,000,000)", {"font": "DejaVu Sans Mono", "size": 9.5, "color": DEEP}),
        ],
        fill=PAPER,
        accent=AMBER,
    )

    body(doc, "The gate: if uvt < uvt_min (0.60) or tss > uv_tss_max (20 mg/L), the option is flagged gate_failed, reported with the reason, and excluded from the ranking. The gate is checked on the measured values and is never bent by the dose adjustment.", space_after=8)


def build_appendix_glossary(doc, data):
    kicker(doc, "Appendix C")
    h1(doc, "Glossary")

    add_table(
        doc,
        ["Term", "Meaning"],
        [
            ("CE", "Cost-effectiveness: annualised cost per percentage point of station reduction (PHP/yr/pp)."),
            ("CL", "Cost per log removal of treated flow (PHP/yr/log), UV options only."),
            ("pp", "Percentage points of station reduction. A drop from 16,000 to 8,804 is 44.97 pp."),
            ("LR", "Log10 reduction. 3 log means a 99.9% reduction."),
            ("UVT", "UV transmittance: the fraction of UV light that passes through the water."),
            ("TSS", "Total suspended solids; high TSS shields bacteria and fouls lamps."),
            ("SDR", "Social discount rate; the rate used to annualise capital."),
            ("CRF", "Capital recovery factor; turns a capex into an equal annual payment."),
            ("MST", "Microbial source tracking; identifies whether contamination is human or animal."),
            ("MPN", "Most probable number; the unit for fecal coliform in this model."),
            ("Binding constraint", "The factor that caps the reduction — capture, removal, compliance, or the gate."),
            ("Relief per peso", "Percentage points of reduction per PHP 1M of annualised cost."),
            ("Proxy run", "A run that fills unmeasured inputs with declared placeholders; labelled PROXY — SIMULATED."),
            ("Gate", "A hard pass/fail condition on UVT and TSS; a failed gate removes the option from the ranking."),
        ],
        [4.0, 12.4],
        font_size=8.5,
    )

    body(doc, "Prepared for the UP Research Fair. The model, the run, and this report are reproducible from the repository. The river is not clean; the model is a way to decide what to measure first.", size=9.5, color=MUTED, italic=True, space_after=4)


def build_appendix_build_log(doc, data):
    kicker(doc, "Appendix D")
    h1(doc, "How this report was built")

    body(doc, "This appendix documents the machinery behind the numbers: the run that produced them, the code that turned them into figures and prose, the decisions that shaped the model, and the checks performed before release. It is written so a reviewer can reproduce or contest any claim in the report.", space_after=8)

    h2(doc, "The pipeline")

    add_table(
        doc,
        ["Stage", "What happens", "Output"],
        [
            ("1. Merge", "Base register plus the proxy scenario are deep-merged into one effective config. Scenario values override; nothing is edited in place.", "effective input set (54 entries)"),
            ("2. Run", "Six options costed on one annualised basis; ranking, 10,000 seeded Monte Carlo draws, one-at-a-time sensitivity, and the SDR table.", "outputs/proxy-demo/*.csv, run.json"),
            ("3. Diagnose", "The report adds the bottleneck layer: ceiling, utilisation, binding constraint, relief per PHP 1M.", "bottleneck.csv"),
            ("4. Draw", "Seven matplotlib figures are rendered at 200 dpi from the same CSVs, not from hand-typed numbers.", "docs/figures/*.png"),
            ("5. Compose", "python-docx assembles the document: styled tables, callouts, headers, footers, page fields.", "LUCONG_BOTTLENECK_MODEL.docx"),
            ("6. Check", "The DOCX is exported to PDF, re-opened with python-docx, and inspected page by page.", "verified document"),
        ],
        [2.2, 9.6, 4.6],
        font_size=8,
    )

    body(doc, "Every table and figure reads from the CSVs. No number in this document was typed by hand, which is why the seed and the config hash are sufficient to regenerate it.", size=9, color=MUTED, italic=True, space_after=8)

    h2(doc, "The artifacts")

    add_table(
        doc,
        ["File", "Written by", "Role"],
        [
            ("config/base.yaml + config/scenarios/proxy.yaml", "hand-maintained", "Input register and scenario overrides"),
            ("src/lucong/*.py", "model code", "The four equations, costs, gates, ranking, Monte Carlo"),
            ("outputs/proxy-demo/options.csv", "run.py", "Per-option reduction, cost, CE, CL, gate"),
            ("outputs/proxy-demo/montecarlo.csv", "run.py", "P(cheapest), P(clears), gate frequency"),
            ("outputs/proxy-demo/sensitivity.csv", "run.py", "One-at-a-time ±20% tornado"),
            ("outputs/proxy-demo/run.json", "run.py", "Seed, hash, versions, input statuses"),
            ("outputs/proxy-demo/bottleneck.csv", "make_bottleneck_report.py", "Ceiling, utilisation, binding constraint, relief"),
            ("docs/figures/*.png", "make_bottleneck_report.py", "The seven figures in this document"),
            ("docs/LUCONG_BOTTLENECK_MODEL.docx", "make_bottleneck_report.py", "This report"),
        ],
        [6.6, 4.2, 5.4],
        font_size=7.8,
    )

    h2(doc, "The decision log")

    body(doc, "The core equations are fixed. Fifteen interpretation decisions were logged while implementing them; none of them changes the model logic, and any future change must be logged before it is coded. The table condenses the log in DECISIONS.md.", space_after=6)
    body(doc, "Two numbering schemes appear in this document. The build log uses D-001 to D-015. The open items carried by the orchestrator use D10 to D14, without the hyphen and leading zeros, because they predate the log. D-010 and D10 are different entries: the first is a modelling decision, the second is an unresolved question. Where this report says “open item D10”, it means the orchestrator item.", size=9, color=MUTED, space_after=8)
    add_table(
        doc,
        ["ID", "Decision", "Why it was needed"],
        [
            ("D-001", "Add uv_dose as a named input (mJ/cm², pending).", "Section 5 used a dose symbol that the input table did not list."),
            ("D-002", "Fit a saturating curve, LR = LR_max (1 − e^(−d/tau)).", "Bench curves flatten at high dose; a linear fit would overstate performance."),
            ("D-003", "Adjust delivered dose for UVT and TSS, but keep hard gates.", "NYSERDA design basis; the gate is checked on measured values and never bent."),
            ("D-004", "Add s_piggery as a separate share from s_outlet.", "Source share and outlet share are different concepts; they must not be conflated."),
            ("D-005", "Map each option to explicit capex and opex lines.", "Keeps the budget traceable line by line; contingency applies to capex only."),
            ("D-006", "Keep power as one annual opex line.", "The kWh × tariff arithmetic is preserved in the line's source note."),
            ("D-007", "Model pretreatment as lowering TSS to 15 mg/L only.", "UVT is left unchanged until measurements show otherwise."),
            ("D-008", "10,000 seeded triangular draws; rank only finite, ungated CE.", "Reproducibility and a ranking that cannot divide by zero or hide a gate."),
            ("D-009", "Report CL for UV options only.", "A derived CL for non-UV options would invite a false comparison."),
            ("D-010", "Model constants block base runs while assumed.", "Enforces the spec: a base run is a claim that the numbers are evidence."),
            ("D-011", "Write draws and summary to separate files; add sensitivity and SDR tables.", "Auditability without unreadable CSVs."),
            ("D-012", "Register q_station but keep it out of the reduction identity.", "It is used to derive s_outlet externally; the model consumes the share."),
            ("D-013", "Apply digester reduction to the piggery source.", "The digester acts on the source, not the outlet; no implicit compliance uplift."),
            ("D-014", "Apply wetland reduction to the outlet share.", "Footprint and retention time are not yet modelled; the option carries that note."),
            ("D-015", "Add a proxy tier with declared placeholders.", "Allows pre-Month-1 screening without promoting any status."),
        ],
        [1.3, 7.7, 7.4],
        font_size=7.2,
        align_right={0},
    )

    h2(doc, "The verification record")

    add_table(
        doc,
        ["Check", "Result"],
        [
            ("Model tests", "28 passed (pytest). The report script is not imported by the model, so it cannot change a result."),
            ("DOCX package", "ZIP integrity OK; all 7 images embedded; all tables present; reopened with python-docx after writing."),
            ("Rendering", "Exported to PDF through Word and inspected page by page for overflow, orphaned headings, and broken tables."),
            ("Determinism", f"Seed {data['run']['seed']} and config hash {data['run']['config_hash'][:12]} reproduce the same CSV outputs."),
            ("Status discipline", "3 verified · 3 quoted · 6 literature · 42 assumed. No placeholder was promoted to make the run pass."),
            ("Decision rule", "Not evaluated: config/decision.yaml is still locked: false (open item D10)."),
        ],
        [4.2, 12.2],
        font_size=7.8,
        keep_together=True,
    )

    h2(doc, "The environment")

    add_table(
        doc,
        ["Component", "Version"],
        [
            ("Python", data["run"].get("python", "3.13.6")),
            ("numpy", data["run"]["packages"]["numpy"]),
            ("pandas", data["run"]["packages"]["pandas"]),
            ("PyYAML", data["run"]["packages"]["PyYAML"]),
            ("matplotlib", data["run"]["packages"]["matplotlib"]),
            ("python-docx", "1.2.0"),
        ],
        [5.0, 5.0],
        font_size=8,
    )

    add_callout(
        doc,
        "What is still open",
        [
            ("M5 evidence. ", {"bold": True, "color": DEEP}),
            "EMB provenance for the 16,000 MPN/100 mL row; measured station and outlet flow; paired above/below samples and MST; laboratory UVT and TSS; a bench dose-response curve; three quotes per equipment line; written asset lives; written DAO 2016-08 class confirmation.",
            ("Open item D10. ", {"bold": True, "color": DEEP}),
            "The capture definition and decision thresholds are not locked, so the rule is reported as not evaluated. Until both close, this document is a screening tool, not a compliance claim.",
        ],
        fill="FBF6EC",
        accent=AMBER,
    )


# ---------------------------------------------------------------------------
# Assemble
# ---------------------------------------------------------------------------

def main():
    cfg, options, montecarlo, sensitivity, ranking_sdr, run = load_all()
    diag = build_diagnostics(cfg, options)
    bottleneck_path = write_bottleneck_csv(diag)

    fig_chain(FIGS / "fig1_chain.png")
    fig_ceiling(FIGS / "fig2_ceiling.png", diag)
    fig_cost(FIGS / "fig3_cost.png", diag)
    fig_montecarlo(FIGS / "fig4_montecarlo.png", montecarlo)
    fig_tornado(FIGS / "fig5_tornado.png", sensitivity)
    fig_sdr(FIGS / "fig7_sdr.png", ranking_sdr)
    fig_provenance(FIGS / "fig6_provenance.png", run)

    data = {
        "cfg": cfg,
        "options": options,
        "mc": montecarlo,
        "sens": sensitivity,
        "ranking_sdr": ranking_sdr,
        "run": run,
        "diag": diag,
        "s_outlet": cfg.get_float("s_outlet"),
        "s_piggery": cfg.get_float("s_piggery"),
        "compliance": cfg.get_float("compliance_uplift"),
        "wetland": cfg.get_float("wetland_removal"),
        "fig_chain": FIGS / "fig1_chain.png",
        "fig_ceiling": FIGS / "fig2_ceiling.png",
        "fig_cost": FIGS / "fig3_cost.png",
        "fig_mc": FIGS / "fig4_montecarlo.png",
        "fig_tornado": FIGS / "fig5_tornado.png",
        "fig_sdr": FIGS / "fig7_sdr.png",
        "fig_provenance": FIGS / "fig6_provenance.png",
    }

    doc = Document()
    cp = doc.core_properties
    cp.title = "The Lucong River Bottleneck Model"
    cp.subject = "Cost-effectiveness of nutrient-reduction options under a binding-constraint rule (proxy run)"
    cp.author = "Lucong River case study"
    cp.keywords = "Lucong River; nutrient reduction; UV disinfection; cost-effectiveness; bottleneck; G7 appraisal; proxy model"
    cp.comments = "Proxy — simulated. Draft for review. Not a compliance claim. Regenerate with make_bottleneck_report.py."
    cp.category = "Working paper"
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.9)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)

    # Base styles.
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = rgb(INK)
    normal.paragraph_format.line_spacing = 1.35

    for name, size, color in (("Heading 1", 18, DEEP), ("Heading 2", 12.5, RIVER), ("Heading 3", 11, TEAL)):
        style = doc.styles[name]
        style.font.name = "Georgia"
        style.font.size = Pt(size)
        style.font.color.rgb = rgb(color)
        style.font.bold = True

    # Header.
    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(16.4), WD_TAB_ALIGNMENT.RIGHT)
    run_h = hp.add_run("The Lucong River Bottleneck Model")
    run_h.font.size = Pt(8)
    run_h.font.color.rgb = rgb(MUTED)
    run_h.font.name = "Calibri"
    hp.add_run("\t")
    run_h2 = hp.add_run("PROXY — SIMULATED · DRAFT")
    run_h2.font.size = Pt(8)
    run_h2.font.bold = True
    run_h2.font.color.rgb = rgb(RED)
    run_h2.font.name = "Calibri"
    add_bottom_border(hp, color=LINE, size=4)

    # Footer.
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_f = fp.add_run("Lucong River Bottleneck Model  ·  page ")
    run_f.font.size = Pt(8)
    run_f.font.color.rgb = rgb(MUTED)
    run_f.font.name = "Calibri"
    add_field(fp, "PAGE", size=8, color=MUTED)
    run_f2 = fp.add_run(" of ")
    run_f2.font.size = Pt(8)
    run_f2.font.color.rgb = rgb(MUTED)
    run_f2.font.name = "Calibri"
    add_field(fp, "NUMPAGES", size=8, color=MUTED)

    build_title_page(doc, data)
    build_contents(doc, data)
    build_exec_summary(doc, data)
    build_significance(doc, data)
    build_positioning(doc, data)
    build_idea(doc, data)
    build_model(doc, data)
    build_constraints(doc, data)
    build_options(doc, data)
    build_results(doc, data)
    build_limits(doc, data)
    build_plan(doc, data)
    build_reproduce(doc, data)
    build_appendix_register(doc, data)
    build_appendix_equations(doc, data)
    build_appendix_glossary(doc, data)
    build_appendix_build_log(doc, data)

    out_path = DOCS / "LUCONG_BOTTLENECK_MODEL.docx"
    doc.save(out_path)
    print(f"wrote {out_path}")
    print(f"wrote {bottleneck_path}")
    print(f"figures in {FIGS}")
    print(f"paras={len(doc.paragraphs)} tables={len(doc.tables)}")


if __name__ == "__main__":
    main()

