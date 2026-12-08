# Lucong River cost-effectiveness model

> **ILLUSTRATIVE RUN — NOT A MEASURED RESULT.** At least one input is pending or assumed. Every number below is a layout/pipeline test and must not be cited in the paper.

- **Run ID:** `illustrative-demo`
- **Seed:** 2026
- **Monte Carlo draws:** 10,000
- **Discount rate (base):** 0.10
- **Horizon:** 1 year
- **Config hash:** `53f663993f4d9ad1`
- **Config sources:** `C:\Users\Ma Christine\Downloads\Youth Case Study - UP RESEARCH FAIR\lucong-model\config\base.yaml`, `config\scenarios\illustrative.yaml`

## 1. Ranked options — cost-effectiveness [ILLUSTRATIVE]

Annualised cost `A` applies contingency to capex and each line's own asset life. Station reduction is in percentage points. `CE` is PHP per year per percentage point; `CL` is PHP per year per log removal of treated flow.

| Rank | Option | A (PHP/yr) | Station reduction (pp) | C_end (MPN/100 mL) | CE (PHP/yr/pp) | CL (PHP/yr/log) | Gate | Decision rule | Evidence |
|---:|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | Permit only (no treatment) (`permit_only`) | 60,000 | 13.75 | 13,800 | 4,364 | n/a | n/a | n/a | assumed |
| 2 | Source-side digester (`digester`) | 912,142 | 54.45 | 7,288 | 16,752 | n/a | n/a | n/a | assumed |
| 3 | Outlet constructed wetland (`wetland`) | 390,918 | 22.50 | 12,400 | 17,374 | n/a | n/a | n/a | assumed |
| 4 | UV at outlet (`uv_outlet`) | 1,488,566 | 44.97 | 8,804 | 33,099 | 463,100 | pass | not evaluated | assumed |
| 5 | UV at outlet + pretreatment (`uv_pretreat`) | 1,642,387 | 44.98 | 8,803 | 36,511 | 476,772 | pass | not evaluated | assumed |
| 6 | Do nothing (current practice) (`do_nothing`) | 0 | 0.00 | 16,000 | undefined | n/a | n/a | n/a | sourced |

Ranking excludes `gate_failed` options and options with `pp = 0`. An undefined `CE` is ranked last, never divided by zero.

**Read with care.** `permit_only` ranks first only because the compliance uplift is assumed and its cost is administration only. Decision D12 keeps that route illustrative until ordinance and compliance evidence exist; the ranking is not evidence that enforcement works.

## 2. Pre-registered decision rule — outlet selection [ILLUSTRATIVE]

**Not evaluated.** decision rule is not locked (config/decision.yaml locked: false); finish decision D10 and set locked: true before evaluating it

The decision rule applies only to the two outlet UV options. `permit_only`, `digester`, and `wetland` are reported as comparators.

## 3. Discount-rate ranking — SDR scenarios [ILLUSTRATIVE]

| SDR | Top-ranked option | CE of top option (PHP/yr/pp) |
|---:|---|---:|
| 0.03 | `permit_only` | 4,364 |
| 0.07 | `permit_only` | 4,364 |
| 0.10 | `permit_only` | 4,364 |
| 0.15 | `permit_only` | 4,364 |

Full table: `ranking_by_sdr.csv`. Figure: `ranking_by_sdr.png`.

The top-ranked option is unchanged across all 4 rates (`permit_only`).

## 4. Monte Carlo — 10,000 seeded draws, seed 2026 [ILLUSTRATIVE]

**Note:** the decision rule is unlocked, so `P(clears rule)` is the probability of meeting the candidate thresholds, not a pre-registered test.

| Option | Mean CE | Median CE | P05 CE | P95 CE | Mean pp | P(cheapest per point) | P(clears rule) | Gate frequency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `uv_outlet` | 33,931 | 33,291 | 27,058 | 42,982 | 44.98 | 0.000 | 0.594 | 0.406 |
| `uv_pretreat` | 37,416 | 36,712 | 29,823 | 47,423 | 45.02 | 0.000 | 0.914 | 0.086 |
| `permit_only` | 4,755 | 4,406 | 2,927 | 7,774 | 13.71 | 1.000 | n/a | 0.000 |
| `digester` | 17,176 | 16,952 | 14,022 | 21,100 | 54.14 | 0.000 | n/a | 0.000 |
| `wetland` | 19,229 | 17,905 | 11,638 | 31,633 | 22.52 | 0.000 | n/a | 0.000 |
| `do_nothing` | undefined | undefined | undefined | undefined | 0.00 | 0.000 | n/a | 0.000 |

## 5. One-at-a-time sensitivity — ±20% on continuous inputs [ILLUSTRATIVE]

Focal option for the tornado: `uv_outlet`.

| Input | Low CE | Base CE | High CE | Swing | Top option changes? |
|---|---:|---:|---:|---:|---|
| `s_outlet` | 41,374 | 33,099 | 27,583 | 13,791 | no |
| `capex_uv_reactor` | 31,653 | 33,099 | 34,546 | 2,892 | no |
| `sdr` | 32,015 | 33,099 | 34,222 | 2,207 | no |
| `capex_lamps_first_set` | 32,148 | 33,099 | 34,050 | 1,902 | no |
| `opex_power` | 32,166 | 33,099 | 34,033 | 1,868 | no |
| `opex_monitoring_labour` | 32,432 | 33,099 | 33,767 | 1,334 | no |
| `opex_lab_tests` | 32,566 | 33,099 | 33,633 | 1,067 | no |
| `opex_lamp_replacement` | 32,566 | 33,099 | 33,633 | 1,067 | no |
| `capex_civil_works` | 32,630 | 33,099 | 33,568 | 938 | no |
| `opex_cleaning_labour` | 32,699 | 33,099 | 33,500 | 800 | no |
| `capex_installation` | 32,826 | 33,099 | 33,373 | 547 | no |
| `contingency` | 32,848 | 33,099 | 33,351 | 502 | no |
| `capex_telemetry_sensors` | 32,922 | 33,099 | 33,277 | 355 | no |
| `opex_telemetry_subscription` | 32,939 | 33,099 | 33,260 | 320 | no |
| `capex_shutoff_valve` | 33,025 | 33,099 | 33,174 | 149 | no |

## 6. Inputs that are pending or assumed — provenance [ILLUSTRATIVE]

| Input | Status | Source |
|---|---|---|
| `s_outlet` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not an MST measurement. |
| `q_outlet` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a weir measurement. |
| `q_station` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a station measurement. |
| `uvt` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a laboratory result. |
| `tss` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a laboratory result. |
| `s_piggery` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a source-apportionment result. |
| `compliance_uplift` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; no ordinance or compliance evidence. |
| `uv_dose` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a quoted rated dose. |
| `uv_dose_points` | assumed | ILLUSTRATIVE PLACEHOLDER bench curve for pipeline testing; not a laboratory result. |
| `uv_capacity_m3d` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a supplier rating. |
| `uvt_exponent` | assumed | Model constant: delivered dose scales linearly with UVT (to be confirmed in DECISIONS.md) |
| `tss_ref` | assumed | Model constant: reference TSS for the rated UV dose |
| `tss_beta` | assumed | Model constant: exponential TSS attenuation of delivered dose |
| `pretreat_tss_out` | assumed | Design target for screening/settling ahead of UV (not yet verified) |
| `contingency` | assumed | Budget line uses 8%; to be checked against DBM overrun rules |
| `capex_uv_reactor` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_lamps_first_set` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_pretreatment` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_shutoff_valve` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_telemetry_sensors` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_installation` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_civil_works` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_digester` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `capex_wetland` | assumed | ILLUSTRATIVE PLACEHOLDER quote band for pipeline testing; not a supplier quote. |
| `opex_lamp_replacement` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a supplier schedule. |
| `opex_cleaning_labour` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a labour quotation. |
| `opex_power` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a kWh x tariff calculation. |
| `opex_telemetry_subscription` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a subscription quote. |
| `opex_lab_tests` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a laboratory price list. |
| `opex_monitoring_labour` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not a labour estimate. |
| `opex_pretreatment` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not an operating estimate. |
| `opex_permit_admin` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not an administrative estimate. |
| `opex_digester` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not an operating estimate. |
| `opex_wetland` | assumed | ILLUSTRATIVE PLACEHOLDER for pipeline testing; not an operating estimate. |
| `life_uv_reactor` | assumed | Supplier confirmation required |
| `life_lamps` | assumed | Supplier confirmation required |
| `life_pretreatment` | assumed | Supplier confirmation required |
| `life_shutoff_valve` | assumed | Supplier confirmation required |
| `life_telemetry` | assumed | Supplier confirmation required |
| `life_installation` | assumed | Supplier confirmation required |
| `life_civil_works` | assumed | Supplier confirmation required |
| `life_digester` | assumed | Supplier confirmation required |
| `life_wetland` | assumed | Supplier confirmation required |

## 7. What this run can and cannot claim

- Reports modelled reduction, not compliance with 200 MPN/100 mL.
- Does not model health, fisheries, irrigation, or ecosystem benefits.
- Is not calibrated; it is parameterised from the register above.
- Is illustrative only: no value here is a field measurement or a supplier quote.
