# Lucong River cost-effectiveness model

> **PROXY RUN — SIMULATED INPUTS FROM NEAREST AVAILABLE SOURCES.** Month 1 field and laboratory data are not yet collected. Verified anchors (the 16,000 MPN/100 mL station row and the DATA_BRIEF budget lines) sit beside declared design placeholders. Read section 6 before citing any number: this run screens options, it does not measure them.

- **Run ID:** `proxy-demo`
- **Seed:** 2026
- **Monte Carlo draws:** 10,000
- **Discount rate (base):** 0.10
- **Horizon:** 1 year
- **Config hash:** `55e06d197fc4c338`
- **Config sources:** `C:\Users\Ma Christine\Downloads\Youth Case Study - UP RESEARCH FAIR\lucong-model\config\base.yaml`, `config\scenarios\proxy.yaml`

## 1. Ranked options — cost-effectiveness [PROXY — SIMULATED]

Annualised cost `A` applies contingency to capex and each line's own asset life. Station reduction is in percentage points. `CE` is PHP per year per percentage point; `CL` is PHP per year per log removal of treated flow.

| Rank | Option | A (PHP/yr) | Station reduction (pp) | C_end (MPN/100 mL) | CE (PHP/yr/pp) | CL (PHP/yr/log) | Gate | Decision rule | Evidence |
|---:|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | Permit only (no treatment) (`permit_only`) | 60,000 | 13.75 | 13,800 | 4,364 | n/a | n/a | n/a | assumed |
| 2 | Source-side digester (`digester`) | 314,372 | 54.45 | 7,288 | 5,774 | n/a | n/a | n/a | assumed |
| 3 | Outlet constructed wetland (`wetland`) | 534,989 | 22.50 | 12,400 | 23,777 | n/a | n/a | n/a | assumed |
| 4 | UV at outlet (`uv_outlet`) | 1,468,324 | 44.97 | 8,804 | 32,649 | 456,803 | pass | not evaluated | assumed |
| 5 | UV at outlet + pretreatment (`uv_pretreat`) | 1,622,146 | 44.98 | 8,803 | 36,061 | 470,896 | pass | not evaluated | assumed |
| 6 | Do nothing (current practice) (`do_nothing`) | 0 | 0.00 | 16,000 | undefined | n/a | n/a | n/a | sourced |

Ranking excludes `gate_failed` options and options with `pp = 0`. An undefined `CE` is ranked last, never divided by zero.

**Read with care.** `permit_only` ranks first only because the compliance uplift is assumed and its cost is administration only. Decision D12 keeps that route illustrative until ordinance and compliance evidence exist; the ranking is not evidence that enforcement works.

## 2. Pre-registered decision rule — outlet selection [PROXY — SIMULATED]

**Not evaluated.** decision rule is not locked (config/decision.yaml locked: false); finish decision D10 and set locked: true before evaluating it

The decision rule applies only to the two outlet UV options. `permit_only`, `digester`, and `wetland` are reported as comparators.

## 3. Discount-rate ranking — SDR scenarios [PROXY — SIMULATED]

| SDR | Top-ranked option | CE of top option (PHP/yr/pp) |
|---:|---|---:|
| 0.03 | `permit_only` | 4,364 |
| 0.07 | `permit_only` | 4,364 |
| 0.10 | `permit_only` | 4,364 |
| 0.15 | `permit_only` | 4,364 |

Full table: `ranking_by_sdr.csv`. Figure: `ranking_by_sdr.png`.

The top-ranked option is unchanged across all 4 rates (`permit_only`).

## 4. Monte Carlo — 10,000 seeded draws, seed 2026 [PROXY — SIMULATED]

**Note:** the decision rule is unlocked, so `P(clears rule)` is the probability of meeting the candidate thresholds, not a pre-registered test.

| Option | Mean CE | Median CE | P05 CE | P95 CE | Mean pp | P(cheapest per point) | P(clears rule) | Gate frequency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `uv_outlet` | 33,484 | 32,856 | 26,690 | 42,425 | 44.98 | 0.000 | 0.594 | 0.406 |
| `uv_pretreat` | 36,969 | 36,275 | 29,468 | 46,838 | 45.02 | 0.000 | 0.914 | 0.086 |
| `permit_only` | 4,755 | 4,406 | 2,927 | 7,774 | 13.71 | 0.818 | n/a | 0.000 |
| `digester` | 5,882 | 5,802 | 4,839 | 7,183 | 54.14 | 0.182 | n/a | 0.000 |
| `wetland` | 25,934 | 24,191 | 15,809 | 42,468 | 22.52 | 0.000 | n/a | 0.000 |
| `do_nothing` | undefined | undefined | undefined | undefined | 0.00 | 0.000 | n/a | 0.000 |

## 5. One-at-a-time sensitivity — ±20% on continuous inputs [PROXY — SIMULATED]

Focal option for the tornado: `uv_outlet`.

| Input | Low CE | Base CE | High CE | Swing | Top option changes? |
|---|---:|---:|---:|---:|---|
| `s_outlet` | 40,812 | 32,649 | 27,208 | 13,604 | no |
| `capex_uv_reactor` | 31,203 | 32,649 | 34,095 | 2,892 | no |
| `sdr` | 31,611 | 32,649 | 33,723 | 2,112 | no |
| `capex_lamps_first_set` | 31,698 | 32,649 | 33,600 | 1,902 | no |
| `opex_power` | 31,715 | 32,649 | 33,583 | 1,868 | no |
| `opex_monitoring_labour` | 31,982 | 32,649 | 33,316 | 1,334 | no |
| `opex_lab_tests` | 32,116 | 32,649 | 33,183 | 1,067 | no |
| `opex_lamp_replacement` | 32,116 | 32,649 | 33,183 | 1,067 | no |
| `opex_cleaning_labour` | 32,249 | 32,649 | 33,050 | 800 | no |
| `capex_civil_works` | 32,321 | 32,649 | 32,978 | 657 | no |
| `capex_installation` | 32,376 | 32,649 | 32,923 | 547 | no |
| `contingency` | 32,405 | 32,649 | 32,894 | 489 | no |
| `capex_telemetry_sensors` | 32,421 | 32,649 | 32,877 | 456 | no |
| `opex_telemetry_subscription` | 32,489 | 32,649 | 32,809 | 320 | no |
| `capex_shutoff_valve` | 32,575 | 32,649 | 32,724 | 149 | no |

## 6. Inputs that are pending or assumed — provenance [PROXY — SIMULATED]

Provenance mix: 3 `verified`, 3 `quoted`, 42 `assumed`, 6 `literature`.

| Input | Status | Source |
|---|---|---|
| `s_outlet` | assumed | PROXY: no MST or paired above/below sampling yet. Placeholder share for the candidate outlet; DATA_BRIEF §9 lists the drain trace as missing. Replace with MST plus paired sampling. |
| `q_outlet` | assumed | PROXY: no weir or bucket measurement. Placeholder outlet discharge; DATA_BRIEF §9 lists flow as missing. |
| `q_station` | assumed | PROXY: no station flow measurement. Placeholder station discharge used to derive s_outlet externally; DATA_BRIEF §9 lists flow as missing. |
| `uvt` | assumed | PROXY: no laboratory UVT. Design-range placeholder for a turbid surface water after settling; the 0.60 gate is the NYSERDA design basis. |
| `tss` | assumed | PROXY: no laboratory TSS. Placeholder consistent with the 5 mg/L BOD river row in DATA_BRIEF §2; replace with gravimetric TSS at the outlet. |
| `s_piggery` | assumed | PROXY: no source apportionment. DATA_BRIEF §3 gives 14 piggeries in Bamban but not their share of the station load; this is a declared placeholder. |
| `compliance_uplift` | assumed | PROXY: decision D12 has no ordinance or compliance evidence. Placeholder uplift for the permit route; keep the option illustrative. |
| `uv_dose_points` | assumed | PROXY: no bench test. Saturating placeholder curve consistent with typical coliform UV inactivation; replace with the bench dose-response before any UV performance claim. |
| `uv_capacity_m3d` | assumed | PROXY: no reactor quote. Design capacity above the 800 m3/day outlet flow; confirm with the supplier's rated capacity. |
| `uvt_exponent` | assumed | Model constant: delivered dose scales linearly with UVT (to be confirmed in DECISIONS.md) |
| `tss_ref` | assumed | Model constant: reference TSS for the rated UV dose |
| `tss_beta` | assumed | Model constant: exponential TSS attenuation of delivered dose |
| `pretreat_tss_out` | assumed | Design target for screening/settling ahead of UV (not yet verified) |
| `contingency` | assumed | Budget line uses 8%; to be checked against DBM overrun rules |
| `capex_uv_reactor` | assumed | PROXY: no supplier quote. Design estimate for a 1,000 m3/day closed-vessel UV package, bounded by the PHP 10M programme cap. Replace with three quotes. |
| `capex_lamps_first_set` | assumed | PROXY: no supplier quote. First lamp fill, order-of-magnitude only. |
| `capex_pretreatment` | assumed | PROXY: no supplier quote. Screening/settling package ahead of UV. |
| `capex_shutoff_valve` | assumed | PROXY: no supplier quote. Automated shut-off valve, order-of-magnitude. |
| `capex_telemetry_sensors` | assumed | ANALOGUE: DATA_BRIEF §6 portable meters and sampling kits, PHP 180,000, used as the instrumentation proxy; telemetry specification still to come. |
| `capex_installation` | assumed | PROXY: no quote. Installation at roughly 15-20% of equipment cost. |
| `capex_civil_works` | assumed | ANALOGUE: DATA_BRIEF §6 site works, fencing, access, and signage, PHP 420,000; actual UV civil works still to be scoped. |
| `capex_digester` | assumed | DERIVED: DATA_BRIEF §6, three 25 m3 covered anaerobic digesters at PHP 380,000 each = PHP 1,140,000. Team budget line, not a supplier quote. |
| `capex_wetland` | assumed | DERIVED: DATA_BRIEF §6 composting pad, PHP 980,000 / 300 m2 = PHP 3,267/m2, applied to an 800 m2 wetland footprint (1 m2 per m3/day). Footprint is not yet sized; treat as a placeholder. |
| `opex_lamp_replacement` | assumed | PROXY: no lamp schedule or supplier price list. |
| `opex_cleaning_labour` | assumed | PROXY: no labour estimate. |
| `opex_power` | assumed | PROXY: no kWh/year x tariff calculation; placeholder. |
| `opex_telemetry_subscription` | assumed | PROXY: no subscription quote. |
| `opex_lab_tests` | assumed | DERIVED: DATA_BRIEF §6 unit rate PHP 10,000 per sample; 12 outlet samples per year. |
| `opex_monitoring_labour` | assumed | PROXY: no monitoring labour estimate. |
| `opex_pretreatment` | assumed | PROXY: no screening/settling operating estimate. |
| `opex_permit_admin` | assumed | PROXY: decision D12. DATA_BRIEF §6 carries a one-off PHP 155,000 permit and manifest line, not an annual administration figure. |
| `opex_digester` | assumed | PROXY: O&M at 10% of digester capex. The DATA_BRIEF's PHP 3.42M/year three-post team is charged to the full collection service, not to the digester alone, so it is not loaded here. |
| `opex_wetland` | assumed | PROXY: maintenance at 3% of wetland capex. |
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
- Is a proxy run: measured flow, UVT, TSS, source share, UV bench curve, and supplier quotes are replaced by declared placeholders.
