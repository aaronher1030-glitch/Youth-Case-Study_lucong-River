# lucong-model

Cost-effectiveness model for candidate interventions at the **1.0 km monitored
reach of the Lucong River** (Santiago Bridge station, Concepcion, Tarlac).

This repository implements the handoff spec
`lucong_economic_model_plan.md`. It is a **decision-support model**. It reports
modelled reduction and cost, not compliance with the 200 MPN/100 mL standard,
and it does not model health or ecosystem benefits.

## What it answers

For each option (`uv_outlet`, `uv_pretreat`, `permit_only`, `digester`,
`wetland`, `do_nothing`):

- annualised cost `A` (PHP/year, contingency applied to capex, each asset at its
  own life);
- station reduction `pp` (percentage points);
- cost-effectiveness `CE = A / pp` (PHP/year per percentage point);
- cost per log at the outlet `CL = A / (f * LR)` (UV options only);
- whether the option passes the UV gates and the pre-registered decision rule;
- how the ranking changes across discount rates and under uncertainty.

## Quick start

Windows PowerShell, from this folder:

```powershell
python run.py run --scenario config/scenarios/illustrative.yaml --run-id illustrative-demo
```

Or install the package and use the console script:

```powershell
pip install -e .
lucong run --scenario config/scenarios/illustrative.yaml
```

Run the tests:

```powershell
python -m pytest -q
```

## The evidence gate is deliberate

- Every input in `config/base.yaml` carries `value`, `unit`, `source`, `status`.
- Allowed statuses: `verified`, `quoted`, `measured`, `literature`, `assumed`,
  `pending`.
- A **base run refuses to run** while any input is `pending` or `assumed`, and
  prints the list of inputs that remain.
- Only an explicitly `illustrative` run may consume pending/assumed inputs.
  Every table and figure from such a run is labelled **ILLUSTRATIVE**.
- `pending` inputs carry `value: null` in `base.yaml`. Values are never invented
  there. They are supplied only by scenarios such as
  `config/scenarios/illustrative.yaml`, and those values are declared
  placeholders.

The illustrative scenario is a pipeline test. Its numbers are not measurements,
supplier quotes, or literature values. Do not cite them.

## Proxy run (before Month 1 data)

`config/scenarios/proxy.yaml` fills every pending input with the nearest value we
can defend: verified anchors from the data brief (`02 Building Phase/docs/DATA_BRIEF_LUCONG.md`) (the 16,000 MPN/100 mL
station row, the programme budget, the 3 x 25 m3 digester line) plus declared
design placeholders for flow, UVT, TSS, source share, the bench curve, and
equipment quotes. It produces a **PROXY — SIMULATED** run:

```powershell
python run.py run --scenario config/scenarios/proxy.yaml --run-id proxy-demo
```

The proxy run is a screening tool. It ranks options and shows which measurement
matters most; it is not a measured result. Section 6 of `summary.md` lists every
placeholder with the source that must replace it. The collection plan is in
`docs/MONTH1_DATA_PLAN.md`.

## Decision rule

`config/decision.yaml` ships with `locked: false`. The model loads the rule but
**refuses to evaluate it** until the orchestrator finishes decision D10 and sets
`locked: true`. Until then the summary reports the rule as not evaluated.

## Repository layout

```
config/
  base.yaml                 all inputs, with source and status
  decision.yaml             pre-registered rule (locked: false)
  scenarios/                illustrative.yaml, proxy.yaml, illustrative_permit.yaml,
                            sdr_0.03.yaml, sdr_0.07.yaml, sdr_0.15.yaml
src/lucong/
  config.py                 loading, deep merge, status gate
  crf.py                    capital recovery factor
  load_balance.py           s_outlet, treated fraction, outlet removal, station delta
  uv_dose.py                dose-response fit, UVT/TSS adjustment, gates
  costs.py                  capex, opex, annualisation, quote aggregation
  options.py                six option definitions and ranking
  decision.py               pre-registered rule and outcomes
  montecarlo.py             seeded triangular draws, N runs
  sensitivity.py            one-at-a-time +/-20%
  report.py                 CSV, summary.md, figures, run.json
  cli.py / __main__.py      python -m lucong
tests/
  test_crf.py, test_load_balance.py, test_uv_dose.py, test_costs.py,
  test_decision.py, test_pipeline_smoke.py
docs/
  MONTH1_DATA_PLAN.md       how to collect each pending input
data/quotes/                supplier quotes (one CSV per equipment line)
data/lab/                   lab reports and sampling sheets
data/flow/                  weir and bucket measurements
outputs/                    generated; never hand-edited
```

## Outputs

Every run writes `outputs/<run_id>/`:

- `summary.md` — ranked table with `A`, `pp`, `CE`, `CL`, gate status, decision
  status, and every pending/assumed input used;
- `options.csv` — one row per option with intermediate values;
- `montecarlo.csv` — per-option Monte Carlo summary;
- `montecarlo_draws.csv` — per-draw values (extra, for audit);
- `sensitivity.csv` — one-at-a-time tornado table;
- `ranking_by_sdr.csv` — any extra discount-rate table;
- `tornado.png` — sensitivity figure;
- `ranking_by_sdr.png` — ranking across discount rates;
- `run.json` — config hash, seed, package versions, input statuses.

`montecarlo.csv` holds the summary because the plan asks for "draws and summary
statistics"; the draws are kept in the adjacent `montecarlo_draws.csv` so the
summary stays readable.

## Model logic (matches plan section 5)

```
CRF(r, n) = r (1+r)^n / ((1+r)^n - 1)

A = sum_i capex_i (1 + contingency) CRF(sdr, life_i) + sum_j opex_j

f  = min(q_outlet, uv_capacity_m3d) / q_outlet
LR = uv_log_reduction(dose, uvt, tss)      # gated by uvt_min and uv_tss_max
R  = 1 - 10^(-LR)
delta = s_outlet * f * R
C_end = c0_fc * (1 - delta)
pp = 100 * delta
CE = A / pp                                # undefined at pp = 0, ranked last
CL = A / (f * LR)                          # UV options only
```

Dose-response is a saturating curve fitted to the bench pairs:

```
LR(d) = LR_max * (1 - exp(-d_eff / tau))
d_eff = d * (uvt / uvt_ref)^uvt_exponent * exp(-tss_beta * max(0, tss - tss_ref))
```

If `uvt < uvt_min` or `tss > uv_tss_max`, the option is flagged `gate_failed`,
reported with the reason, and excluded from the cost-effectiveness ranking.

## Milestone status

| # | Deliverable | Status |
|---|---|---|
| M1 | skeleton, `crf.py`, `load_balance.py`, `uv_dose.py` with tests | done |
| M2 | `costs.py`, `options.py`, full illustrative run | done |
| M3 | `decision.py`, `montecarlo.py`, `sensitivity.py` | done |
| M4 | `report.py`, figures, `run.json` | done |
| M5 | real Month 1 data in `data/` and `base.yaml` | **not started** |

M5 is blocked on the orchestrator's data and decisions D10–D14. Do not load
real data until the orchestrator confirms it.

## What M5 needs

1. Station provenance for the 16,000 row: station, quarter, sample count.
2. Outlet and station flow, dry and wet season (weir and bucket).
3. Paired fecal samples and swine/human markers at each candidate outlet.
4. UV transmittance and TSS at each candidate outlet.
5. UV bench-test dose-response.
6. Three quotes per equipment line, with rated capacity, power draw, lamp life,
   and asset life.
7. Confirmed asset lives from suppliers.
8. Written confirmation of the DAO 2016-08 class and effluent limit.

## Limits

- Not calibrated. It is parameterised from the register.
- Reports modelled reduction, not measured performance.
- Does not promise 200 MPN/100 mL compliance.
- Does not transfer to another reach without a new census and source assessment.
- `permit_only` is illustrative until ordinance and compliance evidence exist
  (decision D12).

## Visual dashboard (paper-ready figures)

A self-contained, screenshot-ready HTML dashboard is generated at `web/dashboard.html`:

**Build**
```powershell
python make_dashboard.py
```
This reads the latest proxy outputs (`outputs/proxy-demo/`) and injects them into `web/dashboard_template.html`.

**Open directly (no server needed)**
Double-click `web/dashboard.html`, or in PowerShell:
```powershell
start web\dashboard.html
```

**Figure presets (clean captures for paper figures)**
Append these query parameters to the file URL:
- `?figure=river` — animated river schematic + along-reach profile with 200 MPN/100 mL limit line
- `?figure=ranking` — ranked CE bars with P(cheapest) badges
- `?figure=tradeoff` — cost vs reduction scatter with CE contours and UV dose-response
- `?figure=uncertainty` — Monte Carlo histogram + sensitivity tornado
- Add `&freeze=1` to pause the river animation and hide KPI/top-bar action buttons

Example (PowerShell):
```powershell
start "web\dashboard.html?figure=river&freeze=1"
```

**Screenshots (PNG, stored in `web/shots/`)**
```powershell
# hide the OpenCode browser-extension overlay before capturing
# (the overlay id is #wg-activity-pill-root)
```
Regenerate after any template or data change:
```powershell
python make_dashboard.py
# then re-capture via browser devtools or your preferred headless tool
```

**Interpretation caveat**
All numbers shown are from the **PROXY — SIMULATED** run (`config/scenarios/proxy.yaml`). They use 3 verified, 3 quoted, 6 literature, and 42 assumed inputs. The UV outlet point estimate is 8,804 MPN/100 mL — **44.0× the 200 MPN/100 mL Class C limit**. The dashboard labels every figure with this provenance. See `docs/MONTH1_DATA_PLAN.md` for the collection plan to replace every placeholder.

## Bottleneck report (DOCX)

A 25-page, paper-ready report is generated at `docs/LUCONG_BOTTLENECK_MODEL.docx`
(PDF companion: `docs/LUCONG_BOTTLENECK_MODEL.pdf`):

**Build**
```powershell
python make_bottleneck_report.py
```

The script is documentation only. It reads the proxy outputs, adds a bottleneck
diagnostic (`outputs/proxy-demo/bottleneck.csv`), draws seven figures into
`docs/figures/`, and writes the Word file. It does not touch `src/` or the run.

**The framing**
The report reads the model as a Theory-of-Constraints chain: throughput is set by
the slowest stage, not the strongest one. Each option is scored by the constraint
it cannot relieve. The one-line thesis:

> The UV reactor removes 99.94% of the bacteria it sees. It sees 45% of the load.
> The reactor is not the bottleneck. The capture is.

The report pairs this with the G7 standard appraisal pattern — annualised cost per unit of outcome, social discounting, sensitivity and Monte Carlo, a pre-registered decision rule — reduced to its decision-relevant core.

**What it adds to the model**
- `ceiling` — the maximum reduction an option can reach (`100 × s_outlet` for
  outlet options, `100 × s_piggery` for source options);
- `utilisation` — achieved reduction divided by that ceiling;
- `binding` — the specific share, removal rate, gate, or compliance term that caps it;
- `relief` — percentage points of reduction per PHP 1M of annualised cost.

**Contents**
Title and thesis · executive summary · significance · positioning against CBA,
MCDA, CEA, and optimisation · the bottleneck idea · four equations and the symbol
table · the constraint register · six options as bottleneck-relief strategies ·
proxy results (ranking, Monte Carlo, sensitivity, SDR) · limits · 30-day measurement
plan · reproduction · appendices (54-input register, equations, glossary, decision log).

The document is labelled **PROXY — SIMULATED** on every page. It reports modelled
reduction, not compliance.


