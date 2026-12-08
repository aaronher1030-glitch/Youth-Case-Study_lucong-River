"""
Source-agnostic source-share curve for the Lucong reach.

The shed model in lucong_model.py fixes the source as piggeries. This script
does not: it treats the controllable source's share of the station load (s) as
a free parameter and asks what the station can and cannot reach.

Identity used throughout (no new assumptions beyond the load balance):

    C_end = C0 * (1 - s * c)

    C0  station concentration at Santiago Bridge   SOURCED (EMB Region III)
    s   share of the station load the source carries   TO MEASURE
    c   fraction of that source actually captured      DESIGN / TO MEASURE

Two questions are answered:

  1. For a given s and c, what is C_end?          -> the response surface
  2. For a given target T, what s is required?    -> the feasibility threshold

The second is the one that decides the paper's claim. If the required s exceeds
1 for every realistic c, the target cannot be met by removing this source at
all, and the paper must not promise it.

Run:  python sim/source_share_curve.py
Writes: sim/outputs/source_share_curve.csv
        sim/outputs/source_share_thresholds.csv
        01 Final Draft/figures/fig3_source_share.png
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sim" / "outputs"
FIG = ROOT.parent / "01 Final Draft" / "figures"

C0 = 16_000.0          # SOURCED: EMB Region III, 2024 (MPN/100 mL)
LIMIT = 200.0          # SOURCED: DAO 2016-08, Class C
CAPTURES = (0.50, 0.70, 0.85, 0.95)
TARGETS = (8_000.0, 4_000.0, 2_000.0, LIMIT)


def c_end(s: float, c: float) -> float:
    return C0 * (1.0 - s * c)


def required_s(target: float, c: float) -> float:
    return (1.0 - target / C0) / c


def response_rows() -> list[dict]:
    rows = []
    for s in np.round(np.arange(0.05, 1.001, 0.05), 2):
        row = {"s": float(s)}
        for c in CAPTURES:
            row[f"c_{int(c*100)}"] = round(c_end(s, c))
        rows.append(row)
    return rows


def threshold_rows() -> list[dict]:
    rows = []
    for t in TARGETS:
        row = {"target_mpn": int(t), "cut_pct": round(100 * (1 - t / C0), 1)}
        for c in CAPTURES:
            s = required_s(t, c)
            row[f"s_needed_c{int(c*100)}"] = round(s, 2)
            row[f"feasible_c{int(c*100)}"] = bool(s <= 1.0)
        rows.append(row)
    return rows


def ceiling_rows() -> list[dict]:
    """Best case: the source is the entire load (s = 1)."""
    return [
        {"capture": c, "c_end_at_s1": round(c_end(1.0, c)),
         "times_limit": round(c_end(1.0, c) / LIMIT, 1)}
        for c in CAPTURES
    ]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def figure() -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=300)
    s = np.linspace(0, 1, 200)
    for c, style in zip(CAPTURES, ("-", "--", "-.", ":")):
        ax.plot(100 * s, C0 * (1 - s * c), style, lw=1.3, label=f"c = {c:.2f}")
    ax.axhline(LIMIT, color="0.15", lw=0.9, ls=":")
    ax.text(2, LIMIT * 1.15, "DAO 2016-08 Class C limit (200)", fontsize=7, color="0.15")
    ax.axhline(8_000, color="0.45", lw=0.8, ls="-.")
    ax.text(2, 8_600, "half the observed value (8,000)", fontsize=7, color="0.45")
    ax.set_yscale("log")
    ax.set_xlabel("share of station load carried by the source, s (%)", fontsize=8)
    ax.set_ylabel("station fecal coliform (MPN/100 mL)", fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_ylim(150, 20_000)
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=7, frameon=False, loc="upper right", title="capture, c",
              title_fontsize=7)
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "fig3_source_share.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    resp = response_rows()
    thr = threshold_rows()
    ceil = ceiling_rows()
    write_csv(OUT / "source_share_curve.csv", resp)
    write_csv(OUT / "source_share_thresholds.csv", thr)
    figure()

    print("C_end (MPN/100 mL) by source share s and capture c")
    print("   s    c=0.50   c=0.70   c=0.85   c=0.95")
    for r in resp:
        if int(round(r["s"] * 100)) % 10 == 0:
            print(f"  {r['s']:.2f}  {r['c_50']:8.0f} {r['c_70']:8.0f} "
                  f"{r['c_85']:8.0f} {r['c_95']:8.0f}")

    print("\nSource share s required to reach a target")
    print("  target   cut%   c=0.50   c=0.70   c=0.85   c=0.95")
    for r in thr:
        cells = []
        for c in CAPTURES:
            s = r[f"s_needed_c{int(c*100)}"]
            cells.append(f"{s:6.2f}{'*' if s > 1 else ' '}")
        print(f"  {r['target_mpn']:6d} {r['cut_pct']:6.1f}  " + "  ".join(cells))
    print("  * required s > 1: unreachable by removing this source alone")

    print("\nBest case: the source is the whole load (s = 1)")
    for r in ceil:
        print(f"  c={r['capture']:.2f} -> {r['c_end_at_s1']:5d} MPN/100 mL "
              f"({r['times_limit']}x the limit)")

    print("\nWrote sim/outputs/source_share_curve.csv,")
    print("      sim/outputs/source_share_thresholds.csv,")
    print("      01 Final Draft/figures/fig3_source_share.png")


if __name__ == "__main__":
    main()
