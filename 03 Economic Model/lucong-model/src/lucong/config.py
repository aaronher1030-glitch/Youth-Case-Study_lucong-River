"""Configuration loading, deep merging, and the evidence-status gate.

The register is deliberately strict: a value is never invented here. Pending
inputs carry ``value: null``. Scenarios may supply an explicit ``assumed``
value, but only an illustrative run may consume it.
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import yaml

ALLOWED_STATUSES = ("verified", "quoted", "measured", "literature", "assumed", "pending")
BLOCKING_STATUSES = ("pending", "assumed")


class ConfigError(ValueError):
    """Raised when the register or a scenario is malformed."""


class InputUnavailable(ConfigError):
    """Raised when a run needs an input that has no usable value."""


@dataclass
class Input:
    key: str
    value: Any
    unit: str
    source: str
    status: str
    dist: dict[str, float] | None = None
    quotes: list[float] = field(default_factory=list)
    notes: str | None = None

    @property
    def blocking(self) -> bool:
        return self.status in BLOCKING_STATUSES or self.value is None

    def as_dict(self) -> dict[str, Any]:
        return {
            "value": self.value,
            "unit": self.unit,
            "source": self.source,
            "status": self.status,
            "dist": self.dist,
            "quotes": self.quotes,
        }


@dataclass
class Config:
    inputs: dict[str, Input]
    run: dict[str, Any]
    raw: dict[str, Any]
    sources: list[str]
    decision_path: Path

    # -- access -----------------------------------------------------------
    def input(self, key: str) -> Input:
        try:
            return self.inputs[key]
        except KeyError as exc:
            raise ConfigError(f"unknown input key: {key!r}") from exc

    def get(self, key: str) -> Any:
        inp = self.input(key)
        if inp.value is None:
            raise InputUnavailable(
                f"input {key!r} has no value (status={inp.status!r}, source={inp.source!r})"
            )
        return inp.value

    def get_float(self, key: str) -> float:
        value = self.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ConfigError(f"input {key!r} must be numeric, got {type(value).__name__}")
        return float(value)

    def get_int(self, key: str) -> int:
        value = self.get(key)
        if isinstance(value, bool) or not isinstance(value, int):
            raise ConfigError(f"input {key!r} must be an integer")
        return value

    def with_value(self, key: str, value: Any) -> "Config":
        """Return a copy with one input value overridden (scenario analysis)."""
        clone = Config(
            inputs=copy.deepcopy(self.inputs),
            run=copy.deepcopy(self.run),
            raw=copy.deepcopy(self.raw),
            sources=list(self.sources),
            decision_path=self.decision_path,
        )
        clone.inputs[key].value = value
        return clone

    def blocking_inputs(self) -> list[Input]:
        return [inp for inp in self.inputs.values() if inp.blocking]

    @property
    def illustrative(self) -> bool:
        return bool(self.run.get("illustrative", False))

    @property
    def proxy(self) -> bool:
        """A run whose unmeasured inputs are filled from proxy sources."""
        return bool(self.run.get("proxy", False))

    @property
    def config_hash(self) -> str:
        payload = json.dumps(self.raw, sort_keys=True, separators=(",", ":"), default=str)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def _read_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError as exc:
        raise ConfigError(f"config file not found: {path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"{path} must contain a YAML mapping")
    return data


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _load_scenario(path: Path, seen: tuple[Path, ...] = ()) -> dict[str, Any]:
    path = path.resolve()
    if path in seen:
        raise ConfigError(f"scenario extends cycle at {path}")
    data = _read_yaml(path)
    parent = data.pop("extends", None)
    if parent:
        parent_path = (path.parent / parent).resolve()
        return _deep_merge(_load_scenario(parent_path, seen + (path,)), data)
    return data


def _validate_entry(key: str, raw: Any) -> Input:
    if not isinstance(raw, dict):
        raise ConfigError(f"input {key!r} must be a mapping")
    for required in ("unit", "source", "status"):
        if required not in raw:
            raise ConfigError(f"input {key!r} is missing {required!r}")
    status = raw["status"]
    if status not in ALLOWED_STATUSES:
        raise ConfigError(
            f"input {key!r} has status {status!r}; allowed: {', '.join(ALLOWED_STATUSES)}"
        )
    value = raw.get("value")
    if status == "pending" and value is not None:
        raise ConfigError(
            f"input {key!r} is pending but carries a value; pending inputs must use value: null"
        )
    if status != "pending" and value is None:
        raise ConfigError(f"input {key!r} is {status!r} but has no value")

    dist = raw.get("dist")
    if dist is not None:
        if not isinstance(dist, dict) or not {"min", "mode", "max"} <= set(dist):
            raise ConfigError(f"input {key!r} dist must have min, mode, max")
        try:
            lo, mode, hi = float(dist["min"]), float(dist["mode"]), float(dist["max"])
        except (TypeError, ValueError) as exc:
            raise ConfigError(f"input {key!r} dist bounds must be numeric") from exc
        if not (lo <= mode <= hi):
            raise ConfigError(f"input {key!r} dist must satisfy min <= mode <= max")
        if lo < 0:
            raise ConfigError(f"input {key!r} dist min must be non-negative")
        dist = {"min": lo, "mode": mode, "max": hi}

    quotes = raw.get("quotes") or []
    if not isinstance(quotes, list):
        raise ConfigError(f"input {key!r} quotes must be a list")
    quotes = [float(q) for q in quotes]
    if any(q < 0 for q in quotes):
        raise ConfigError(f"input {key!r} quotes must be non-negative")

    return Input(
        key=key,
        value=value,
        unit=str(raw["unit"]),
        source=str(raw["source"]),
        status=str(status),
        dist=dist,
        quotes=quotes,
        notes=raw.get("notes"),
    )


def load_config(
    base_path: str | Path,
    scenarios: Iterable[str | Path] = (),
    *,
    illustrative: bool | None = None,
) -> Config:
    base_path = Path(base_path)
    raw = _read_yaml(base_path)
    sources = [str(base_path)]
    for scenario in scenarios:
        scenario_path = Path(scenario)
        scenario_data = _load_scenario(scenario_path)
        raw = _deep_merge(raw, scenario_data)
        sources.append(str(scenario_path))

    run = raw.setdefault("run", {})
    if not isinstance(run, dict):
        raise ConfigError("run section must be a mapping")
    run.setdefault("seed", 2026)
    run.setdefault("n_draws", 10000)
    run.setdefault("illustrative", False)
    run.setdefault("output_root", "outputs")
    run.setdefault("sdr_grid", [0.03, 0.07, 0.10, 0.15])
    if illustrative is not None:
        run["illustrative"] = bool(illustrative)

    inputs_raw = raw.get("inputs")
    if not isinstance(inputs_raw, dict) or not inputs_raw:
        raise ConfigError("config must contain a non-empty inputs mapping")
    inputs = {key: _validate_entry(key, entry) for key, entry in inputs_raw.items()}

    decision_path = base_path.parent / "decision.yaml"
    if not decision_path.exists():
        raise ConfigError(f"decision file not found: {decision_path}")

    return Config(
        inputs=inputs,
        run=run,
        raw=raw,
        sources=sources,
        decision_path=decision_path.resolve(),
    )


def enforce_status_gate(cfg: Config) -> list[Input]:
    """Return blocking inputs; refuse a base run that would consume any."""
    blocking = cfg.blocking_inputs()
    if blocking and not cfg.illustrative:
        listed = "\n".join(
            f"  - {inp.key}: status={inp.status}, source={inp.source}" for inp in blocking
        )
        raise InputUnavailable(
            "base run refused: the following inputs are pending or assumed.\n"
            f"{listed}\n"
            "Resolve them and update config/base.yaml, or run with an explicitly "
            "illustrative scenario (config/scenarios/illustrative.yaml)."
        )
    return blocking
