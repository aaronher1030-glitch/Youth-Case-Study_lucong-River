"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import ConfigError, InputUnavailable
from .report import DEFAULT_BASE, run


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lucong",
        description="Lucong River cost-effectiveness model",
    )
    sub = parser.add_subparsers(dest="command")

    run_parser = sub.add_parser("run", help="run the model and write outputs")
    run_parser.add_argument("--config", default=str(DEFAULT_BASE), help="base YAML file")
    run_parser.add_argument(
        "--scenario",
        action="append",
        default=[],
        help="scenario YAML override (repeatable, applied in order)",
    )
    run_parser.add_argument(
        "--illustrative",
        action="store_true",
        default=None,
        help="tag the run illustrative and allow pending/assumed inputs",
    )
    run_parser.add_argument("--draws", type=int, default=None, help="Monte Carlo draws")
    run_parser.add_argument("--seed", type=int, default=None, help="random seed")
    run_parser.add_argument("--run-id", default=None, help="output directory name")
    run_parser.add_argument("--outdir", default=None, help="output root directory")
    return parser


def main(argv=None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.command not in (None, "run"):
        parser.error(f"unknown command: {args.command}")

    config = getattr(args, "config", str(DEFAULT_BASE))
    scenarios = getattr(args, "scenario", [])
    try:
        outdir = run(
            base_path=Path(config),
            scenarios=[Path(p) for p in scenarios],
            illustrative=getattr(args, "illustrative", None),
            n_draws=getattr(args, "draws", None),
            seed=getattr(args, "seed", None),
            run_id=getattr(args, "run_id", None),
            output_root=getattr(args, "outdir", None),
        )
    except (ConfigError, InputUnavailable) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
