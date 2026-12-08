# Decision log

Model logic in plan section 5 is fixed. The entries below record interpretations
needed to implement it. They are not changes to the core equations. Any future
change to section 5 logic must be logged here before it is coded.

## 2026-12-01 — Initial implementation (M1–M4)

### D-001 — Add `uv_dose` as a named input
Plan section 5 uses `dose` but the input table in section 4.3 does not list it.
Added `uv_dose` (mJ/cm², rated dose at design flow) with status `pending`.
Source must become the UV reactor quote before M5.

### D-002 — Dose-response functional form
Fit `LR(d) = LR_max * (1 - exp(-d / tau))`. `tau` is found by a 1-D grid search;
`LR_max` is the closed-form least-squares scale for each `tau`. The form passes
through the origin, is non-decreasing in dose, and saturates. Chosen over a
linear Chick–Watson fit because bench curves flatten at high dose and a linear
fit would overstate high-dose performance.

### D-003 — Water-quality adjustment
Delivered dose is adjusted before the curve:

```
d_eff = dose * (uvt / uvt_ref)^uvt_exponent * exp(-tss_beta * max(0, tss - tss_ref))
```

`uvt_ref = 0.60` and `uvt_min = 0.60` follow the NYSERDA design basis.
`uvt_exponent = 1.0`, `tss_ref = 10 mg/L`, and `tss_beta = 0.05 per mg/L` are
model constants marked `assumed`; they block a base run until the team either
cites them or accepts illustrative-only runs. The hard gates are checked on the
measured values and are never bent by this adjustment.

### D-004 — Add `s_piggery`
`permit_only` and `digester` need the piggery share of the station load. Added
`s_piggery` (fraction, `pending`) alongside `s_outlet`. They are different
concepts: `s_outlet` is the candidate outlet's share, `s_piggery` is the
source's share. The report does not conflate them.

### D-005 — Option cost mapping
- `uv_outlet`: UV reactor, first lamp set, shut-off valve, telemetry, installation,
  civil works.
- `uv_pretreat`: the same plus pretreatment capex/opex.
- `permit_only`: permit administration opex only.
- `digester`: digester capex/opex.
- `wetland`: wetland capex/opex.
- `do_nothing`: zero cost.

Asset lives come from `life_<line>` inputs. Contingency applies to capex only.

### D-006 — `opex_power` is an annual line
The plan describes power as kWh/year × tariff. The register keeps a single
annual `opex_power` line; when quotes arrive, attach the kWh/year and tariff
calculation in the line's `source` so the arithmetic remains traceable.

### D-007 — `pretreat_tss_out`
`uv_pretreat` is modelled as lowering TSS to `pretreat_tss_out` (15 mg/L,
`assumed`) before the UV gate. UVT is unchanged. If measurements show
pretreatment also changes UVT, add that explicitly rather than hiding it here.

### D-008 — Monte Carlo implementation
- 10,000 seeded draws, seed 2026 by default.
- Triangular draws for `s_outlet`, `q_outlet`, `uvt`, `tss`, `uv_dose`,
  `s_piggery`, `compliance_uplift`, `digester_log_reduction`, `wetland_removal`.
- Capex lines use their three quotes as `(min, mid, max)` when present; otherwise
  their declared `dist`; otherwise a constant.
- Opex lines use their declared `dist`; otherwise a constant.
- UV curve uncertainty is applied as multiplicative factors on `LR_max` and
  `tau` (triangular 0.8–1.2), not by refitting the bench curve on every draw.
- `p_cheapest` counts only draws where an option has a finite `CE` and has not
  hit a gate.
- `p_clears_rule` uses the candidate thresholds even while `locked: false`; the
  summary labels it as a candidate-threshold probability, not a pre-registered
  test.

### D-009 — `CL` is UV-only
`CL = A / (f * LR)` is defined for the treated outlet flow. Non-UV options report
`n/a` rather than a derived number that would invite a false comparison.

### D-010 — Model constants block base runs
`uvt_exponent`, `tss_ref`, `tss_beta`, `pretreat_tss_out`, `contingency`, and
asset lives are `assumed`, so a base run currently fails even after all field
data arrive. This is intentional under the spec. To unlock a base run, the
orchestrator must either cite these constants (`literature`) or log a decision
that accepts illustrative-only reporting.

### D-011 — Extra output files
The plan lists `montecarlo.csv` as "draws and summary statistics". Draws are
written to `montecarlo_draws.csv` and the summary to `montecarlo.csv` so neither
is unreadable. `sensitivity.csv` and `ranking_by_sdr.csv` are added for audit.

### D-012 — `q_station` is registered but not used in the reduction identity
`q_station` is needed to derive `s_outlet` externally. The model consumes the
derived share directly, so `q_station` is not used in section 5 arithmetic. It is
still status-gated and listed because a base run should not proceed while the
station flow is unmeasured.

### D-013 — Digester reduction is applied to the piggery source
`digester` uses `delta = s_piggery * (1 - 10^(-LR_src))` with `LR_src` from
`digester_log_reduction` (literature range 1–3). This treats the digester as
reducing the piggery source itself, not as treating the outlet. It does not
assume any additional compliance uplift.

### D-014 — Wetland reduction is applied to the outlet share
`wetland` uses `delta = s_outlet * wetland_removal` with `wetland_removal` from
the literature range. Retention time and footprint are not yet modelled; the
option carries a note that the footprint must be sized before any ranking is
treated as feasible.

### D-015 — Proxy tier for pre-Month-1 screening
Added `run.proxy: true` and `config/scenarios/proxy.yaml`. A proxy run fills every
pending input from the nearest available source: verified DATA_BRIEF anchors,
literature design guidance, or a declared design placeholder. It stays
`illustrative: true` because placeholders remain, and every table and figure is
labelled `PROXY — SIMULATED`. The status vocabulary is unchanged: no placeholder
is promoted to `verified` or `measured`. `run.json` records the provenance mix so
a reader can see how much of the run rests on evidence. The collection plan for
replacing each placeholder is `docs/MONTH1_DATA_PLAN.md`.

## Open decisions owned by the orchestrator

D10 (capture definition and thresholds), D11 (400 at outlet or 200 at station),
D12 (permit-only evidence status), D13 (keep digester/wetland in the ranked
comparison), D14 (CE presentation units). No model logic above should change
without a new entry here.
