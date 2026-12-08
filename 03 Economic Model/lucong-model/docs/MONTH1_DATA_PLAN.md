# Month 1 data plan

**Purpose.** Move `lucong-model` from a proxy run to a base run. The model
already holds the headline number (16,000 MPN/100 mL at Santiago Bridge) and the
programme budget. What it lacks is the physical and commercial evidence that
turns a cost-effectiveness screen into a defensible result.

This plan covers only the inputs the model actually consumes. It does not repeat
the paper's fieldwork (social survey, desludging campaign), except where a
measurement doubles as evidence for both.

---

## 1. What "Month 1" has to produce

| # | Deliverable | Model inputs it fills | Why it matters |
|---|---|---|---|
| 1 | Outlet and station flow, dry and wet season | `q_outlet`, `q_station`, `s_outlet` | Sets treated fraction `f` and the share of the station load the outlet carries |
| 2 | Paired fecal coliform above/below the outlet | `s_outlet` | Converts a station concentration into an outlet contribution |
| 3 | MST or source-apportionment result | `s_outlet`, `s_piggery` | Separates piggery load from domestic load |
| 4 | UVT and TSS at the outlet | `uvt`, `tss` | Decides whether UV passes the 0.60 UVT / 20 mg/L TSS gate |
| 5 | UV bench dose-response | `uv_dose_points`, `uv_dose` | Replaces the placeholder curve with measured log reduction |
| 6 | Three quotes per equipment line | all `capex_*`, `opex_*` | Replaces design estimates; `capex_uv_reactor` dominates the tornado |
| 7 | Written confirmation of asset lives and the DAO 2016-08 class/limit | `life_*`, `limit_river_fc`, `limit_outlet_fc` | Removes the last `assumed` statuses and confirms the compliance target |

The model's base run refuses to start while any input is `pending` or `assumed`.
That is deliberate. Section 5 shows how to flip statuses as evidence lands.

---

## 2. Field measurements

### 2.1 Flow — `q_outlet`, `q_station`

**Method.** Weir or bucket-and-stopwatch at the outlet; velocity-area or a
portable flow meter at the station. Take three replicates per visit.

**Sampling design.**

| Site | Dry season | Wet season | Replicates |
|---|---|---|---|
| Candidate outlet | 3 visits, 1 week apart | 3 visits, 1 week apart | 3 per visit |
| Santiago Bridge station | 3 visits, 1 week apart | 3 visits, 1 week apart | 3 per visit |

Record tide state, recent rainfall, and any obstruction. A single spot reading is
not enough: the model's triangular distribution needs a defensible min/mode/max.

**Time.** Two field weeks, roughly 6 hours per visit with two people.

**Feeds.** `q_outlet`, `q_station`, then `s_outlet = q_outlet / q_station` only
if the outlet is a distinct discharge. If the outlet is a diffuse seep, use the
paired-sample route in 2.2 instead.

### 2.2 Paired fecal sampling — `s_outlet`

**Method.** Collect 100 mL grab samples 50 m above and 50 m below the candidate
outlet, on the same day and within 30 minutes of each other. Analyse for fecal
coliform by membrane filtration or the multiple-tube method at an accredited
laboratory.

**Sampling design.** Three paired rounds, one week apart, dry season; repeat in
wet season if the programme allows.

**Calculation.** Outlet contribution is inferred from the increase across the
outlet. If the below-minus-above difference is not distinguishable from
laboratory error, the outlet share is not identified and must be reported as
such — do not force a number.

**Time.** Three sampling days plus laboratory turnaround (typically 3–5 working
days per batch).

### 2.3 Source apportionment — `s_piggery`

**Method.** Two options, in order of preference:

1. **MST panel** (human vs swine markers) on the same paired samples. This is the
   only way to separate piggery from domestic load directly.
2. **Load accounting** if MST is unavailable: inventory the sheds on the reach
   (P8), apply a per-head excretion rate from literature, and divide by the
   measured station load. Record every assumption in the source string.

**Sampling design.** Same paired rounds as 2.2; MST markers need the same grab
samples, so collect extra volume (at least 1 L per site) and keep it cold.

**Time.** MST laboratory turnaround is the long pole; ask for a 10-working-day
quote before committing.

### 2.4 UVT and TSS — `uvt`, `tss`

**Method.** Laboratory UV transmittance at 254 nm on a filtered sample, and
gravimetric TSS (APHA 2540 D). Do not use a field turbidity meter as a
substitute; the model's gate is in UVT fraction, not NTU.

**Sampling design.** Three visits at the outlet, one week apart. If TSS varies
widely, add a wet-season round.

**Time.** One laboratory batch; usually 3–5 working days.

### 2.5 UV bench dose-response — `uv_dose_points`, `uv_dose`

**Method.** Collimated-beam bench test on outlet water, at doses of 5, 10, 20,
30, 40, and 60 mJ/cm², with a dark control. Report log10 inactivation of fecal
coliform (or *E. coli*) at each dose, with replicates.

**Where.** A university environmental engineering laboratory with a collimated
beam apparatus. If none is available locally, ask the reactor supplier for a
validated dose-response or a bioassay report — but record it as `quoted`, not
`measured`.

**Time.** One to two weeks including culture.

**Feeds.** `uv_dose_points`. Then set `uv_dose` from the selected reactor's rated
dose at design flow.

---

## 3. Supplier quotes

Send the same specification to at least three suppliers per line. The model
aggregates the three quotes into `(min, mid, max)` for the Monte Carlo.

| Line | What the quote must state |
|---|---|
| `capex_uv_reactor` | Rated capacity (m³/day), rated dose (mJ/cm²) at design UVT, power draw (kW), dimensions, materials |
| `capex_lamps_first_set` | Lamp count, lamp type, price per lamp, rated life (hours) |
| `capex_pretreatment` | Screening/settling configuration, footprint, price |
| `capex_shutoff_valve` | Size, actuation, price |
| `capex_telemetry_sensors` | Parameters logged, communications, price |
| `capex_installation` | Scope, labour, commissioning |
| `capex_civil_works` | Civil scope, footprint, price |
| `capex_digester` | Digester volume, gas train, price (the brief's ₱380,000 per 25 m³ is a budget figure, not a quote) |
| `capex_wetland` | Footprint, liner, media, planting, earthworks |
| `opex_*` | Annual service, consumables, labour, subscription, testing |

Also ask each supplier to confirm, in writing:

- asset life in years for the reactor, lamps, valves, telemetry, and civil works;
- lamp replacement interval and cost;
- power consumption at design flow;
- warranty terms.

Every quote gets a `quote_date`, a `valid_until`, and a `notes` field stating
whether VAT and installation are included.

---

## 4. Documents to obtain

| Document | Settles | Owner |
|---|---|---|
| DAO 2016-08 text, Class C table | `limit_river_fc` = 200; `limit_outlet_fc` = 400 | Policy lead |
| EMB Region III row provenance (P12) | Which station, quarter, and sample count behind 16,000 | Policy lead |
| Concepcion zoning ordinance | Whether a siting schedule already exists | Policy lead |
| MENRO drain trace | Whether Bamban runoff reaches the reach | Field lead |
| Written confirmation of no sewer network | The load-bearing sentence in the paper | Policy lead |

---

## 5. How the numbers enter the model

When a measurement or quote lands:

1. Open `config/base.yaml`.
2. Replace `value: null` with the number.
3. Change `status` from `pending` to `measured`, `quoted`, `literature`, or
   `verified` — never to `assumed` once you hold evidence.
4. Put the document, date, and page in `source`. For a quote, add
   `quotes: [low, mid, high]` and a `dist` if the three quotes are not enough.
5. Run `python run.py run` (base run). It will name any input still blocking.
6. Keep the proxy scenario for regression testing; it is not the paper's result.

Do not edit `outputs/` by hand. Re-run instead, so `run.json` keeps the config
hash and seed.

---

## 6. Minimum viable dataset

If time is short, these five items move the model furthest, in order:

1. **Three UV reactor quotes.** `capex_uv_reactor` is the largest single driver
   in the tornado. Without it, the cost ranking is a guess.
2. **Outlet and station flow.** Without `q_outlet` and `q_station`, the treated
   fraction and the outlet share are both placeholders.
3. **UVT and TSS.** These decide whether UV is even admissible; a failed gate
   removes the option regardless of cost.
4. **Paired fecal sampling.** Without it, `s_outlet` is a declared placeholder.
5. **Asset lives in writing.** They set the annualisation and therefore every
   `CE` value.

Everything else improves precision; these five change the answer.
