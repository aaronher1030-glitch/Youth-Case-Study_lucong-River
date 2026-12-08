import json
from pathlib import Path

import pytest

from lucong import report
from lucong.config import InputUnavailable

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "config" / "base.yaml"
ILLUSTRATIVE = ROOT / "config" / "scenarios" / "illustrative.yaml"
PROXY = ROOT / "config" / "scenarios" / "proxy.yaml"

EXPECTED_FILES = [
    "summary.md",
    "options.csv",
    "montecarlo.csv",
    "tornado.png",
    "ranking_by_sdr.png",
    "run.json",
]


def test_base_run_refuses_pending_inputs(tmp_path):
    with pytest.raises(InputUnavailable):
        report.run(
            base_path=BASE,
            run_id="base-refused",
            output_root=tmp_path,
        )


def test_illustrative_run_writes_every_output(tmp_path):
    outdir = report.run(
        base_path=BASE,
        scenarios=[ILLUSTRATIVE],
        n_draws=200,
        run_id="smoke",
        output_root=tmp_path,
    )
    for name in EXPECTED_FILES:
        assert (outdir / name).exists(), name

    manifest = json.loads((outdir / "run.json").read_text(encoding="utf-8"))
    assert manifest["illustrative"] is True
    assert manifest["seed"] == 2026
    assert manifest["n_draws"] == 200
    assert manifest["config_hash"]
    assert "capex_uv_reactor" in manifest["input_statuses"]

    summary = (outdir / "summary.md").read_text(encoding="utf-8")
    assert "ILLUSTRATIVE" in summary
    assert "uv_outlet" in summary
    assert "pending" in summary


def test_seeded_run_reproduces_exactly(tmp_path):
    kwargs = dict(
        base_path=BASE,
        scenarios=[ILLUSTRATIVE],
        n_draws=200,
        output_root=tmp_path,
    )
    first = report.run(run_id="seed-a", **kwargs)
    second = report.run(run_id="seed-b", **kwargs)
    assert (first / "montecarlo.csv").read_text(encoding="utf-8") == (
        second / "montecarlo.csv"
    ).read_text(encoding="utf-8")
    assert (first / "options.csv").read_text(encoding="utf-8") == (
        second / "options.csv"
    ).read_text(encoding="utf-8")


def _read_rows(path):
    import csv

    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_proxy_run_is_labelled_and_keeps_real_anchors(tmp_path):
    outdir = report.run(
        base_path=BASE,
        scenarios=[PROXY],
        n_draws=100,
        run_id="proxy",
        output_root=tmp_path,
    )
    manifest = json.loads((outdir / "run.json").read_text(encoding="utf-8"))
    assert manifest["proxy"] is True
    assert manifest["illustrative"] is True
    assert manifest["provenance_counts"]["verified"] >= 2
    assert manifest["input_statuses"]["capex_digester"]["status"] == "assumed"

    rows = _read_rows(outdir / "options.csv")
    digester = next(row for row in rows if row["key"] == "digester")
    do_nothing = next(row for row in rows if row["key"] == "do_nothing")
    assert float(digester["capex_total"]) == 1_140_000.0
    assert float(do_nothing["c_end"]) == 16_000.0
    assert all(row["proxy"] == "True" for row in rows)

    summary = (outdir / "summary.md").read_text(encoding="utf-8")
    assert "PROXY" in summary
    assert "SIMULATED" in summary
    assert "Provenance mix" in summary
