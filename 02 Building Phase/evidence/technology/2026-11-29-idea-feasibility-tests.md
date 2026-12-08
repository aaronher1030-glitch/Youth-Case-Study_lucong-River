# Idea Feasibility Tests — Lucong 1-km Reach

**Date:** 29 November 2026
**Scope:** the technology ideas carried in `docs/technology/2026-11-14-simulation-and-data-stack.md`, tested against the Lucong 1-km reach rather than the Estero de Paco site they were written for.
**Status:** test sheet, not a paper section. Every verdict is conditional on the stated assumptions.

---

## 0. One-line verdict

**Satellite colour cannot reliably predict fecal coliform on this reach.** The bacteria are optically invisible, the channel is three pixels wide, the archive gives about 23 clear scenes a year, and the project will have about 24 in-situ labels a year. What satellite data *can* do here — map the channel, flag turbidity/algal anomalies, and prioritise where to sample — is worth building. The predictor is not.

---

## 1. Which plan this tests

I could not find a 22-month plan in the repository. The two candidates are:

- `docs/superpowers/plans/2026-11-11-waterway-pilot-implementation.md` — the 12-month pilot plan.
- `docs/technology/2026-11-14-simulation-and-data-stack.md` — the memo that actually contains the satellite, simulation, sensor and AI ideas.

This sheet tests the second against the Lucong reach. If you meant a different document (for example a Notion page), point me to it and I will re-run the sheet against that.

The Lucong constraints used throughout: one 1-km reach, 20–40 m channel width, 12 months, ₱10M, one primary stream.

---

## 2. What "test" means here

A technology idea passes only if all four hold:

1. **Data exists** at the required resolution and cadence.
2. **Labels exist** to train or validate it, at a sample size the method needs.
3. **The signal is physical** — the thing measured is causally linked to the thing claimed.
4. **It fits** 12 months and ₱10M, including the analyst's time.

An idea that fails (3) is not rescued by more data. An idea that fails (2) is not rescued by a better model.

---

## 3. The idea sheet

| # | Idea | What it would take | What the data says | Verdict |
|---|---|---|---|---|
| 1 | **Satellite channel map** (Sentinel-2 B8/NDWI) | 2–3 days, free | 10 m pixels; channel 2–4 px wide; width to ±10 m | **Build** |
| 2 | **Satellite water-quality / fecal AI** | Hundreds of paired labels, 3 m imagery, multi-season | 3 px across; ~23 clear scenes/yr; ~24 labels/yr | **Reject as predictor** |
| 3 | **Planet 3 m basemap** | Education licence, 30-day latency | Better geometry, no reliable historical stack | Optional |
| 4 | **Tidal exchange model** | Tide gauge, plan area, depth | Lucong is non-tidal and freshwater | **Not applicable** — use dilution |
| 5 | **Service simulation (SimPy)** | Route, capacity, reliability parameters | All parameters are design choices, not measurements | **Build** |
| 6 | **HEC-RAS / SFINCS reach model** | 9–12 surveyed cross-sections, 2 loggers, 30 days | No bathymetry, no flow record | **Skip** |
| 7 | **Sensor node** (level/turbidity) | ₱3.7k/node, LTE, fouling maintenance | Fouling kills the turbidity window in 2–4 weeks | **Defer to pilot** |
| 8 | **LLM as a tool** | Prompt log, disclosure | 2026 agents underperform human calibration | **Use, do not claim** |
| 9 | **Data structure** (folders, `method` column) | One afternoon | Nothing to test; it is good practice | **Adopt** |
| 10 | **Open Buildings / Overture** | Free footprints | Counts buildings, not sheds or heads | **Context only** |

---

## 4. Deep dive: can satellite colour predict fecal coliform?

### 4.1 The signal is not there

Fecal coliform is a count of bacteria, not a pigment. At the station value of 16,000 MPN/100 mL:

\[
16{,}000\ \text{MPN}/100\ \text{mL} = 1.6\times10^5\ \text{MPN/L}
\]

A coliform cell is roughly 1 pg wet mass. So the bacterial biomass is about:

\[
1.6\times10^5 \times 10^{-15}\ \text{kg/L} \approx 1.6\times10^{-10}\ \text{kg/L} = 0.16\ \mu\text{g/L}
\]

Compare the optical constituents that actually colour the water:

- chlorophyll-a in a productive river: **10–100 µg/L**;
- suspended sediment: **10–100 mg/L**.

The bacteria are **two to three orders of magnitude below chlorophyll** and **five to six orders below sediment**. They contribute essentially nothing to the reflectance the satellite sees. Any model that "predicts fecal coliform from colour" is really predicting it from **algae, sediment or dissolved organic matter**, and hoping the correlation holds.

That correlation is ecological, not causal. Algae respond to nutrients, light and temperature. Feces respond to animals, people and rainfall. They can co-vary in a polluted reach, and they can diverge the moment flow or season changes. A model trained on one reach in one season will not transfer — which is exactly the failure mode the project cannot afford.

### 4.2 The pixel arithmetic

The reach is 1 km long and roughly 30 m wide:

\[
1{,}000\ \text{m} \times 30\ \text{m} = 30{,}000\ \text{m}^2
\]

A Sentinel-2 10 m pixel covers 100 m². So the reach is about **300 pixels**: 3 across, 100 along. After shoreline mixing and adjacency effects, perhaps **100 pixels** are usable water. A 20 m band (B5–B7, needed for chlorophyll algorithms) is 400 m² per pixel — **1–2 pixels across the channel**. There is no spatial replication to average out noise.

This is the same conclusion the data-stack memo reached for Paco, and it is stronger here because the Lucong is narrower and more turbid.

### 4.3 The label arithmetic

To train or validate a predictor you need paired samples: satellite overpass and lab result at the same place and time.

- Quarterly monitoring at 6 stations = **24 labels per year**.
- Even monthly at 6 stations = **72 labels per year**, which the budget does not support.
- Cloud-free scenes at ≤10% cover: **68 in three years** (see §4.4), about **23 per year**.

So the effective training set is on the order of **20–70 paired observations**, for a model with several spectral bands, seasonal terms and spatial features. That is not a training set; it is an anecdote with error bars. A random forest will fit it perfectly and predict nothing out of sample.

### 4.4 What the archive actually shows

I queried the Copernicus Sentinel-2 L2A catalogue over the reach (`bbox 120.627–120.638 E, 15.329–15.335 N`) for 1 January 2024 to 29 November 2026. Result:

| Statistic | Value |
|---|---:|
| Scenes returned | **979** |
| Date range | 2 Jan 2024 – 27 Nov 2026 |
| Scenes per year | ~326 |
| Median scene cloud cover | **60.1%** |
| 10th percentile cloud | 14.2% |
| Scenes ≤ 5% cloud | 36 |
| Scenes ≤ 10% cloud | **68** |
| Scenes ≤ 20% cloud | 174 |
| Scenes ≤ 30% cloud | 278 |

So the constellation is not the constraint — the revisit is about six days. **Cloud is the constraint.** Roughly one scene in fourteen is under 10% cloud at the tile scale, and the reach itself can be clouded even when the tile is clear. A time series of usable water pixels is therefore a few dozen dates over three years, not a weekly record.

### 4.5 What the literature says

The remote-sensing literature on fecal indicator bacteria is real, but it is a literature about **proxies at coarse resolution on large water bodies**, not about narrow turbid rivers. The recurring findings:

- FIB are estimated from turbidity, suspended sediment, chlorophyll or CDOM, not measured directly.
- Performance is site-specific and season-specific; reported correlations are moderate, and transfer to a new water body usually fails without local recalibration.
- Accuracy improves with many in-situ samples and with spatial averaging over hundreds of metres, neither of which this reach provides.
- Shallow, turbid, narrow channels are the hardest case: bottom reflection, shoreline mixing and adjacency effects dominate the signal.

These claims should be verified against primary sources before any enters the paper (the project's reference rule). The direction, however, is consistent across the reviews: **satellite FIB mapping is a screening tool, not a compliance instrument.**

### 4.6 Verdict

**No** — not as a reliable predictor, and not as a paper contribution.

The idea fails test (3) first: the signal is not physical. It fails test (2) second: there are not enough labels. Better imagery or a bigger model does not fix either.

**Conditions under which it could work** (none of which fit this project):

1. A **large water body** — a lake, estuary or wide river — where a pixel averages real water and the reach is hundreds of pixels wide.
2. **Hundreds of paired samples** across seasons, ideally from a regulatory monitoring program.
3. A **mechanistic proxy** — turbidity or CDOM — with a documented local relationship to FIB, not "algae colour."
4. **3–10 m imagery** with a historical archive and low cloud, plus a boat or drone for synoptic sampling.

That is a separate research programme, not a 12-month add-on to a service pilot.

---

## 5. What satellite data *can* do here

Three uses survive, and they are worth having:

1. **Channel geometry.** Sentinel-2 B8 or NDWI gives the centreline, width and plan area to about ±10 m. That supports Figure 1, the 1-km boundary and the reach-length check. This is the one place the data-stack memo says satellite "earns its place," and it is right.
2. **Land-use and change.** A 2019→2026 stack shows bank change, structure clearing and the built-up/farmland split. Useful for the site profile, not for water quality.
3. **Sampling prioritisation.** A turbidity or algal-anomaly flag can tell the team *where and when* to send the boat or the sampler. That is a decision aid, not a measurement. Label it as such.

What it cannot do: replace the station sample, establish a baseline, or support a compliance claim.

---

## 6. What to build instead

If the goal is a technical object that a judge can rerun, the strongest option is the one the data-stack memo already ranked first: **a service simulation**, not a satellite model.

For Lucong, that means a discrete-event model of the collection route:

- sheds, head counts, sump volumes, washwater volumes;
- weekly route, tanker capacity, trips per day, missed pickups;
- manifest coverage and the fraction of load actually retained;
- cost per shed-month and per unit of load removed;
- sensitivity to the census, the washwater rate and the tanker price.

Every parameter is a design choice or a census input, not a satellite retrieval. The model is free, reproducible with a fixed seed, and directly supports the paper's feasibility claim. It also answers the question a judge actually asks: *"what happens if the census is wrong?"*

That is a better use of the remaining week than training a model on 24 labels.

---

## 7. Recommendation

| Decision | Action |
|---|---|
| Satellite fecal prediction | **Drop it.** State why in one sentence if asked: the bacteria are optically invisible and the channel is three pixels wide. |
| Satellite channel map | **Keep it** for Figure 1 and geometry. |
| Service simulation | **Build it** as the technical object. |
| Sensor node | **Defer** to the pilot; do not put it in Phase I. |
| Hydraulic model | **Skip**; use the float method for `Q`. |
| LLM | **Use as a tool**, disclose it, never claim it as the method. |

**Next single step:** decide whether the service simulation is the technical object for this paper. If yes, I will scope it against the existing `sim/lucong_model.py` and the census assumptions, and build only that.
