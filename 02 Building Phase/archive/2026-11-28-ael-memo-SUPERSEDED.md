> **OUT OF SCOPE — SUPERSEDED 28 Nov 2026.** This memo over-specified piggery manure, narrowed the study away from the national scaling blueprint, and introduced unverified detail. Do not use it as paper direction. The plan of record is `PAPER_IMPLEMENTATION_PLAN_LUCONG.md` plus the approved 12-month model design. Kept only as an archive of the literature scan.

# Literature Feasibility and the Mathematical Breakthrough

**Project:** *Eighty Times the Limit* — shed-level manure service, Lucong River, Concepcion, Tarlac
**Memo date:** 28 November 2026
**Deadline:** 5 December 2026, 11:59 PM PHT (7 days)
**Status:** research memo; not a paper section. Numbers marked *illustrative* are not census data.

---

## 0. Bottom line

Five findings, in the order they matter.

1. **The topic is literature-feasible; the current target is not.** Every component of the proposal has a mature literature. But the project's own arithmetic, run at a plausible dry-season flow, says the 8,000 MPN/100 mL target is unreachable by a shed-only service. At `Q = 0.05 m³/s`, 90% capture of all 15 sheds gives `C_end ≈ 11,200`; perfect capture gives about 10,700. The binding constraint is not money or engineering. It is **flow times source share**.

2. **The missing variable is not "capture." It is "pathway delivery."** The model assumes every kilogram of shed manure reaches the station. In reality only a fraction `θ` does — the rest is absorbed, spread on land, diverted, or never connected to the reach. The literature on nonpoint source (NPS) economics is, almost entirely, a literature about this one unobservable fraction. The paper currently sets `θ = 1` without saying so. That single hidden assumption is what makes the target look achievable.

3. **The breakthrough is a change of accounting unit, not a bigger model.** Replace "₱ per shed-month" and "₱ per kg VS" with one unit: the **ambient-equivalent load (AEL)** — the fraction of the station's concentration that a given shed's manure actually causes. In that unit, concentration response is *additive*, the least-cost design is a *threshold rule*, the river acquires a *shadow price*, and the 200 standard becomes a *provable impossibility*. This is a genuine mathematical-economic contribution at the scale of this competition, and it is defensible line by line.

4. **The honest headline is stronger than the ambitious one.** "We can reach 8,000" is false under the project's own parameters and a judge with a calculator can show it. "The river's flow sets a hard ceiling on any shed service; here is the ceiling, here is the measurement that moves it, and here is the price of each unit of improvement" is a *result*. It is also exactly what the webinar's rubric rewards: a model that turns a hard question into a clear choice.

5. **The pilot's Month 1 is not preparation. It is the highest-return purchase in the budget.** The value-of-information calculation puts the census at roughly ₱1.4M of avoided capital in the illustrative case — about 14% of the ₱10M cap. The model can prove that before a single tanker is bought.

---

## 1. Evidence status of this memo

This memo distinguishes four kinds of statement, following the project's own claim-control rules:

| Label | Meaning here |
|---|---|
| **Established** | Standard result in the cited literature; safe to state. |
| **Derived** | Follows from the project's own parameters by arithmetic shown in the text. |
| **Illustrative** | Uses a declared synthetic shed list to show the *shape* of a result; levels are not evidence. |
| **To verify** | Citation exists but page/volume details need checking before it enters the reference list. |

The reference register in §9 marks each source. Nothing in this memo should be copied into the paper without passing through that register.

---

## 2. Literature map

### 2.1 The twelve strands and their feasibility

Scores are 1–5. **Fit** = how directly the strand answers the paper's question. **Data** = can it be done with 12 months and ₱10M. **Novelty** = how much it adds to the contribution claim.

| # | Strand | Fit | Data | Budget | Novelty | Verdict |
|---|---|---:|---:|---:|---:|---|
| 1 | Fecal source attribution / microbial source tracking (MST) | 5 | 2 | 2 | 4 | **Core, Month 1 only** |
| 2 | Load allocation and TMDL economics | 5 | 4 | 5 | 3 | **Core** |
| 3 | Water quality trading, point–nonpoint | 4 | 3 | 5 | 4 | Framing |
| 4 | Ambient taxes and nonpoint incentives | 4 | 5 | 5 | 4 | **Theory anchor** |
| 5 | Principal–agent, monitoring, enforcement | 4 | 5 | 5 | 3 | One equation |
| 6 | Conservation auctions and payments for performance | 4 | 4 | 5 | 4 | Policy design |
| 7 | Robust decision making, deep uncertainty, value of information | 5 | 5 | 5 | 5 | **Core method** |
| 8 | Septage and fecal sludge management economics (PH) | 4 | 4 | 4 | 2 | Comparator |
| 9 | Piggery and biogas economics (PH) | 5 | 4 | 4 | 2 | **Cost benchmark** |
| 10 | Nutrient recovery and land constraints | 4 | 4 | 5 | 2 | Constraint |
| 11 | Hydro-epidemiology and health valuation | 2 | 1 | 1 | 3 | **Exclude** |
| 12 | Commons and polycentric governance | 3 | 5 | 5 | 2 | Framing |

The shape of the verdict is clear: **the project's strength is strands 2, 4, 7 and 9. Its weakness is strand 1.** It can borrow the physics of strand 10 and the institutions of strands 5, 6, 8, 12. It should not attempt strand 11.

### 2.2 Strand by strand

#### Strand 1 — Source attribution (the one that decides the paper)

Fecal coliform is an indicator, not a fingerprint. It tells you feces are present; it does not tell you whose. Microbial source tracking (MST) closes that gap with host-associated markers: HF183 for human, Pig-2-Bac for swine, BoBac for cattle, and the LTIIa/STII toxin genes for cattle and swine respectively. The Philippine evidence base is real and directly relevant. Laguna Lake studies using rep-PCR and random forest attributed roughly 48% of isolates to sewage, 29% to human sources, 13% to poultry, 7% to swine and 3% to cattle. A later *Bacteroides* marker study found Pig-2-Bac the most *abundant* marker by concentration even where HF183 was the most *frequent*. The two results are not contradictory: swine contamination can be concentrated at particular stations while sewage dominates the lake as a whole.

**What this does to the paper.** It makes the piggery hypothesis *testable and genuinely uncertain* — which is exactly the posture the project already adopted. It also supplies a warning the team should internalize: in the one Philippine watershed with published MST, swine was a minority source. If Lucong resembles Laguna, the shed share `r` could be 0.1–0.2, not 0.5. The service would then be a good service aimed at a small part of the problem.

**Feasibility.** Full MST is a laboratory programme: sample collection, DNA extraction, qPCR standards, library validation. It does not fit ₱10M and 12 months alongside construction. The feasible version is a **paired above/below-cluster sampling design** in Month 1, with Pig-2-Bac and HF183 run on a small number of samples if a partner laboratory (UP, UST, or EMB Region III) will do it at cost. That is enough to falsify, not to apportion precisely.

**Verdict: core as a falsification test; cite-only as a monitoring programme.**

#### Strand 2 — Load allocation and TMDL economics (the direct ancestor)

This is the literature the paper's model already belongs to, whether or not it says so. The central result is old and robust: to hit an ambient target at least cost, equalize **marginal abatement cost per unit of ambient impact** across sources, not cost per tonne of waste. The Lagrangian multiplier on the ambient constraint is the shadow price of pollution — the marginal cost of one more unit of concentration reduction. The TMDL literature also shows that the common two-step procedure (set the cap, then allocate) is inefficient, and that proportional allocation is almost always more expensive than cost-minimizing allocation. Robust-optimization versions handle the fact that the load–response relationship is uncertain.

**What this does to the paper.** It supplies the exact mathematical form of the breakthrough in §4. The AEL threshold rule *is* the TMDL least-cost condition, written for a service that selects sheds rather than a regulator that allocates permits. The shadow price `λ*` *is* the Lagrange multiplier. The paper can therefore claim continuity with a mature literature while making a specific extension: **spatial selection under a service-cost structure**, which the TMDL literature usually does not model.

**Feasibility: high.** No new data required beyond what the census and quotes already provide.

#### Strand 3 — Water quality trading (the caution)

Point–nonpoint trading is the obvious policy frame, and the literature is unusually honest about its limits. The core problem is that NPS emissions are unobservable and stochastic, so they cannot serve as a tradeable property right. Trading ratios, baselines, transaction costs, trust and the absence of a regulatory driver all suppress trade. Reviews find that only a small fraction of impaired watersheds have the physical, economic and institutional conditions for trading to work at all; one estimate is 5% for nitrogen and 13% for phosphorus. The most-cited conclusion is that trading will make only limited contributions to agricultural NPS without a new generation of instruments.

**What this does to the paper.** It rules out "we will create a market" as a claim. It also identifies the precise gap the project can fill: **the missing input to every trading scheme is a verified unit of NPS reduction.** The service, with its manifest, manufactures that unit. The paper's contribution is therefore upstream of trading, not a trading scheme itself: *make the nonpoint source measurable first*. That is a defensible, literature-grounded novelty claim.

**Feasibility: framing only.** Do not build a market in 12 months.

#### Strand 4 — Ambient taxes (the theory anchor)

Segerson's 1988 scheme is the canonical answer to nonpoint pollution: since individual emissions cannot be observed, regulate the *ambient* concentration and charge or reward the group based on it. It solves free-riding in theory. In practice it imposes collective liability, which is legally and politically hard, and it punishes farms for weather they do not control.

**What this does to the paper.** It gives the theoretical justification for the paper's unit of account. If you cannot meter the source, meter the river. But it also shows why the service is a *better* instrument than an ambient tax in this setting: the manifest gives **individual** attribution, which removes the collective-liability problem that has kept ambient taxes theoretical. That is a clean, citable argument for why the service is not just a contractor but an institutional innovation.

**Feasibility: high as theory; one paragraph, one equation.**

#### Strand 5 — Principal–agent and enforcement (why the manifest is economics, not paperwork)

The enforcement literature (Becker; Polinsky and Shavell) says the regulator chooses an audit probability and a penalty so that the expected cost of cheating exceeds the gain. The payments-for-environmental-services literature (Ferraro) shows that when the agent's action is unobservable, the contract must pay for a *signal*, and the signal's quality determines the contract's cost.

**What this does to the paper.** It converts the manifest from an administrative annex into the **verification technology** that makes the service contractible. Without a manifest, the LGU can only buy inputs (trucks, tanks, labour). With a manifest plus random audit, it can buy **verified diversion**, which is the only thing that moves `C_end`. This is the economic content of the project's "permit–manifest–haulage coupling" novelty claim, and it is much stronger stated this way.

**Feasibility: high.** One incentive-compatibility equation and one audit rule.

#### Strand 6 — Conservation auctions (the instrument)

Reverse auctions are the standard way to buy environmental performance when the regulator does not know agents' costs. Bidders offer a price for a defined environmental service; the regulator ranks by benefit per peso and accepts until the budget or target is met. The design literature covers scoring rules, bid caps, discrimination versus uniform pricing, and the effect of bidder heterogeneity.

**What this does to the paper.** It turns the AEL threshold rule into an implementable policy: the LGU buys `a_i` units (ambient-equivalent reduction) from sheds, ranked by `a_i/k_i`. The auction discovers `k_i`; the manifest verifies `a_i`. This is a coherent instrument design that fits the existing legal frame (mayor's permit condition) better than a tax or a market.

**Feasibility: design table, not implementation.**

#### Strand 7 — Robust decision making and value of information (the method)

The project's deepest uncertainty is `r` — the shed share of the station load — and it cannot be resolved before the pilot. The RDM literature says: when uncertainty is deep, do not optimize for a point estimate; stress-test candidate strategies across plausible futures and choose the one with low regret over the widest range. The VOI literature says: compute what it is worth to resolve the uncertainty before committing, and compare that to the cost of measuring.

**What this does to the paper.** It replaces "run a Monte Carlo and report P(target)" with a stronger, more honest analysis: **a regret-minimizing design and a peso value for the Month-1 measurement.** The current model already reports `P(C_end ≤ 8,000) = 0.33`, which fails the project's own 80% design rule. RDM reframes that failure correctly: the 33% is not a bad design, it is evidence that the target is mis-specified relative to the information available.

**Feasibility: highest of any strand.** Pure computation on existing parameters.

#### Strand 8 — Septage and fecal sludge management economics (the comparator)

Philippine FSM has a working institutional model: the water district or LGU operates desludging, charges a service fee, and the national program cost-shares up to 40%. Baliwag is the standard case of a utility-led model. The literature is clear that the binding issues are tariff design, collection logistics and disposal, not treatment technology.

**What this does to the paper.** It supplies the **counterfactual cost** for household septage, which is the main competing source in the diagnosis. If household septage can be served at a lower cost per AEL unit than piggery manure, the paper's recommendation changes. The AEL framework makes that comparison possible on one axis.

**Feasibility: comparator table.**

#### Strand 9 — Piggery and biogas economics (the cost benchmark)

The Philippine piggery literature is unusually useful because it has already done the cost comparison the project needs. The Majayjay viability study found that a pelleting plant had the lowest investment but the highest operating cost, commercial-scale biogas had the best NPV, and **collection cost dominated** for dispersed farms. Later work on covered lagoon digesters found minimum financially feasible sizes in the hundreds of sow equivalents, i.e. well above the project's 15-shed planning case. The NVSU community digester programme reports payback of 2.5–4.3 years for small-scale units.

**What this does to the paper.** It gives external benchmarks for the project's unquoted capital lines, and it supports the model's central economic finding: **at small scale, the service is a logistics business, not a digestion business.** That is why the threshold rule in §4 is about collection cost, not digester cost.

**Feasibility: high; use as benchmark, not as a claim about Lucong.**

#### Strand 10 — Nutrient recovery and land (the quiet constraint)

Compost is only a disposal route if there is land to receive the nutrients. The model already computes 6.57 ha of lowland rice at 120 kg N/ha for the 15-shed case. The nutrient-recovery literature warns about phosphorus accumulation and the difference between nitrogen-limited and phosphorus-limited application.

**What this does to the paper.** It confirms the land constraint is real and should stay in the model. It also supplies the language for the "circular" claim without overclaiming: the service closes a nutrient loop only if the receiving land is within economic haul distance and the application rate is agronomically sane.

**Feasibility: already implemented.**

#### Strand 11 — Health valuation (exclude)

QMRA and DALY methods exist and WHO has global cost–benefit estimates for sanitation. They require exposure data, dose–response functions and a health endpoint the pilot cannot measure in 12 months.

**Verdict: exclude.** Mention as an extension in one sentence. The project's own claim rules already forbid health claims.

#### Strand 12 — Commons and governance (framing)

Ostrom's design principles — clear boundaries, monitoring, graduated sanctions, conflict resolution, polycentric authority — map almost one-to-one onto the service: the reach is the boundary, the manifest is the monitoring, the permit condition is the sanction, the barangay/MENRO split is the polycentric structure.

**What this does to the paper.** It gives the governance section a theoretical spine instead of a list of roles. One paragraph, one citation.

**Feasibility: high as framing.**

---

## 3. What the literature forbids the paper from claiming

This is the most useful output of the review, because it is what a judge will test.

| Tempting claim | Why the literature forbids it |
|---|---|
| "The service will make the river compliant." | Ambient standards require load reduction across *all* sources; a single-source service cannot deliver 200 MPN/100 mL unless that source is ~99% of the load. |
| "Piggeries are the dominant source." | The one Philippine MST dataset found swine to be a minority source; the hypothesis is plausible but unproven. |
| "Water quality trading will fund this." | PS–NPS trading has a very thin record; most programs trade little or not at all. |
| "The digester is the innovation." | Covered lagoons are standard; the innovation is the measurement and service chain. |
| "The model proves the service works." | A model is parameterised, not calibrated; proof requires paired field observations. |
| "The census is 15 sheds." | It is a planning assumption until MENRO records and a field walk confirm it. |
| "Compost revenue offsets cost." | Nutrient markets are thin and local; the base case correctly assumes zero. |

The AEL framework in §4 does not weaken these prohibitions. It makes them *quantitative*, which is better.

---

## 4. The breakthrough: Ambient-Equivalent Load economics

### 4.1 Why the current model cannot see the decision

The current model is one equation:

\[
C_{end} = C_0 (1 - s\,c)
\]

It is correct, and it is the right first model. But it compresses three different decisions into two scalars:

- **Which sheds to serve** disappears into `s`.
- **How reliably to serve them** disappears into `c`.
- **Whether a shed's manure reaches the river at all** disappears into `s`.

As a result the model can price a *plan* but not a *choice*. It cannot answer "should we serve the 30-head shed at the top of the reach or the 12-head shed next to the bridge?" — which is the actual decision the LGU faces, and the one where the money is.

### 4.2 The ledger

Decompose the source term shed by shed. For shed `i`:

\[
L_0 = C_0 \cdot 10^4 \cdot Q \cdot 86{,}400 \quad [\text{MPN/day}]
\]

\[
L_i = \theta_i \, \delta_i \, h_i \, e_i \quad [\text{MPN/day}]
\]

where `h_i` is heads, `e_i` is MPN per head-day, `θ_i ∈ [0,1]` is the **pathway delivery fraction** (does the manure actually reach the channel?), and `δ_i = exp(-k_d t_i)` is **die-off** over travel time `t_i`. Define the shed's **ambient-equivalent load**:

\[
a_i \;\equiv\; \frac{L_i}{L_0} \;=\; \frac{\theta_i \delta_i h_i e_i}{C_0 \cdot 10^4 \cdot Q \cdot 86{,}400}
\]

`a_i` is dimensionless and has a precise meaning: **the fraction of the station concentration that disappears if shed `i`'s load is fully captured.** It is the natural unit of account, because it is the only unit in which the river and the service speak the same language.

### 4.3 Proposition 1 — additivity

If the reach is steady, well mixed, and first-order in coliform, then for any enrolment set `S`:

\[
\frac{C_{end}}{C_0} = 1 - \sum_{i \in S} a_i c_i
\]

**Proof.** Substitute the decomposed source term into the steady-state mass balance `C = (L_up + L_dis)/(Q · 86,400)` and divide by `C_0`. The capture fractions enter multiplicatively and the sum is linear. ∎

Three consequences follow immediately.

1. **The aggregate model is a special case.** If all sheds are identical, `Σ a_i = s` and the equation collapses to `C_0(1 - s c)`. Nothing is lost by decomposing; something is gained.
2. **Concentration response is a linear public good.** Each shed's contribution is separable, so the service is a **linear covering problem**, not a black-box simulation. That is why it can be solved exactly and explained on one slide.
3. **`a_i` is measurable.** `h_i` from the census, `θ_i` from the drainage walk, `δ_i` from travel time and a literature die-off rate, `Q` from a float measurement. Every term has a field protocol. That is the difference between a model and a metaphor.

### 4.4 Proposition 2 — the threshold rule

Let `k_i` be the annualized cost of serving shed `i` (collection, share of plant, administration). The design problem is:

\[
\min_{x \in \{0,1\}^n} \sum_i k_i x_i \quad \text{s.t.} \quad \sum_i a_i x_i \ge \Delta, \quad \Delta \equiv 1 - \frac{C^*}{C_0}
\]

This is a minimum-cost covering knapsack. Its linear relaxation is solved exactly by a **greedy ratio rule**: rank sheds by `a_i / k_i` (ambient reduction per peso), take them in order until the target is met. The last item is fractional in the relaxation; taking it whole gives an integer solution within one shed's cost of the bound, and an exact dynamic programme over 0.1-percentage-point increments of `a` closes the gap in milliseconds.

At the optimum there is a cutoff `λ*` such that:

\[
x_i = 1 \iff \frac{a_i}{k_i} \ge \lambda^*
\]

**Interpretation.** Serve the sheds that matter *at the station per peso*, not the sheds that produce the most manure. A large farm far upstream with poor drainage can fall below the cutoff and be rationally excluded. A small shed beside the bridge with a confirmed drain can be served first. This inverts the intuitive design and is the paper's most counterintuitive, most defensible result.

**Corollary (the "wrong farm" result).** Because `a_i ∝ θ_i h_i` and `k_i` rises with distance and volume, the optimal service set is **not** the largest farms. It is the farms with the highest `θ_i h_i / k_i`. The census must therefore record **drainage connection and distance**, not just head count. That is a concrete change to the field protocol, derived from the model.

### 4.5 Proposition 3 — the price of the river

Define the cost function `K*(Δ)` as the minimum annualized cost of achieving reduction `Δ`. Its derivative is the **shadow price of ambient load**:

\[
\lambda^* = \frac{dK^*}{d\Delta} \qquad [\text{₱ per unit of } \Delta]
\]

and the price of one MPN/100 mL at the station is `λ*/C_0`. This number does three things no other number in the paper does:

- It **prices every alternative in the same currency** — household septage, dredging, enforcement, the shed service. The option with the lowest `λ*` wins, without a weighted scoring matrix.
- It **tells the LGU what to buy next.** If household septage has a lower `λ*` than the marginal shed, the next peso should go to septage.
- It **makes the budget conversation honest.** "₱X per MPN/100 mL" is a sentence a mayor can act on.

The cost curve is convex — the cheap sheds come first, the expensive ones last — so `λ*` rises as the target tightens. That rising price is the mathematical form of "the last 10% is the expensive 10%."

### 4.6 Proposition 4 — the feasibility envelope (the impossibility result)

Set `c = 1` to get the best case. Then `C_end ≥ C_0(1 - \sum a_i)`, so the **attainable floor** is:

\[
C_{\min} = C_0 \left(1 - \sum_i a_i\right)
\]

A target `C*` is feasible **if and only if**:

\[
\sum_i a_i \;\ge\; 1 - \frac{C^*}{C_0}
\]

Substituting the definition of `a_i` and solving for flow gives the **feasibility envelope** (written for a homogeneous census; in general replace `θ h e` with `Σ θ_i h_i e_i`):

\[
Q \;\le\; \frac{\theta\, h\, e\, c}{\left(1 - C^*/C_0\right) C_0 \cdot 10^4 \cdot 86{,}400}
\]

This is the paper's central inequality. It says the river's **flow sets the ceiling** on what any shed service can achieve, and the **census and connection set the floor** on what it costs. Three unmeasured quantities — `Q`, `θ`, `h` — decide feasibility before any design is drawn.

**The 200 standard.** For `C* = 200`, the required reduction is `1 - 200/16,000 = 0.9875`. Since `Σ a_i ≤ r ≤ 1`, compliance requires the sheds to be **98.75% of the station load** even at perfect capture. That is not a caveat; it is a proof that a shed-only service cannot deliver the standard. The paper can now say *why*, in one line, instead of apologizing.

**The 8,000 target.** At `Q = 0.05`, `h = 230`, `θ = 1`, `c = 0.9`, the envelope gives `Q ≤ 0.030 m³/s`. At `θ = 0.5` it gives `Q ≤ 0.015`. So the target survives only if the dry-season flow is below about 0.03 m³/s — which is exactly what Month 1 must measure. If `Q` is higher, the target is arithmetically dead and must be replaced by `C_min`, whatever the design.

### 4.7 Proposition 5 — the manifest as verification technology

The service's performance depends on `p_collect` and `p_retain`, which are **actions the operator chooses and the regulator cannot see**. Model the operator as an agent choosing care `e` at cost `ψ(e)`, producing retention `p(e)`, with a noisy signal `m = p(e) + ε` from the manifest (weighed mass, gas output, compost output). The regulator pays `w(m)` and audits with probability `π`, penalty `F`.

Incentive compatibility requires `w'(m) p'(e) = ψ'(e)`. The agent's first-order condition gives:

\[
p^* = 1 - \frac{\psi'(e)}{\pi F}
\]

**Interpretation.** Retention is bought with **audit probability times penalty**, not with good intentions. The manifest is the technology that makes `m` exist; without it, `π` is undefined and the regulator can only buy inputs. This is why the manifest belongs in the *economic* section of the paper, not the annex: it is the institutional dual of the mass balance. The physical model says where the load goes; the manifest says whether anyone can prove it.

This also resolves the weakness of Segerson's ambient tax. An ambient tax must hold all farms collectively liable because individual emissions are unobservable. A manifest-verified service makes each shed's contribution **individually attributable**, so the regulator can contract with each shed separately. The service is not just a cheaper abatement technology; it is a **measurement technology that changes which instruments are available**.

### 4.8 Proposition 6 — the pilot as a learning machine (value of information)

The pilot's first month is usually described as preparation. The model says it is an **information purchase**, and it can price it.

Let `K*_0` be the expected cost of the design chosen under the prior on `r`, and `K*_1` the expected cost when `r` (equivalently `θ`) is measured. Then:

\[
\mathrm{VOI} = K^*_0 - \mathbb{E}\left[K^*_1\right]
\]

If `VOI` exceeds the cost of the census and sampling, the measurement is justified **before** any construction. In the illustrative case in §5, the census avoids about ₱1.4M of capital that would otherwise serve sheds with no pathway — roughly 14% of the budget. That is a number the team can put on a slide: *"the first thing we buy is the measurement, and it pays for itself."*

The dynamic version is a bandit: each month, enrol sheds both to reduce load and to learn `θ_i`. Exploration (sampling unconnected sheds) and exploitation (serving confirmed sheds) trade off. The paper does not need the full bandit, but one sentence naming it shows the team knows the pilot is an experiment, not a construction project.

### 4.9 The architecture in one picture

```
   PHYSICS                 PRICE                  INSTRUMENT              TIMING
   -------                 -----                  ----------              ------
   a_i = θ δ h e / L_0  →  λ* = dK*/dΔ        →   reverse auction      →  VOI says
   C_end = C_0(1-Σa_i x_i)  (₱ per MPN/100 mL)     ranked by a_i/k_i       measure first
        │                       │                       │                      │
        └── additivity          └── shadow price        └── manifest verifies  └── regret,
            (Prop. 1)               (Prop. 3)               (Prop. 5)             not point
                                                                                 (Prop. 6)
```

This is the "new mathematical economic thinking" the project can claim: **physics supplies the unit, optimization supplies the price, mechanism design supplies the instrument, and decision theory supplies the order of operations.** No single piece is novel; the chain, applied to a service-intermediated nonpoint source, is.

---

## 5. Numbers from the planning case (illustrative)

These use the project's existing parameters (`C_0 = 16,000`, `Q = 0.05`, `e = 10^9`, `230 heads`) plus a **declared synthetic shed list** with invented `θ` and distance values. They show the *shape* of the result. They are not a census and must be labelled `SYNTHETIC — NOT FIELD-VERIFIED` if used.

### 5.1 The feasibility envelope

| θ | c | `r = Σa` | `C_min` at c=0.9 | Q needed for 8,000 |
|---:|---:|---:|---:|---:|
| 1.0 | 0.90 | 0.333 | 11,208 | ≤ 0.0299 m³/s |
| 1.0 | 0.95 | 0.333 | 10,896 | ≤ 0.0316 m³/s |
| 0.5 | 0.90 | 0.166 | 13,604 | ≤ 0.0150 m³/s |
| 0.5 | 0.95 | 0.166 | 13,408 | ≤ 0.0158 m³/s |

At `Q = 0.05` and `θ = 1`, reaching 8,000 would require **384 heads** — about 26 sheds at 15 heads, not 15. At `θ = 0.5`, it is unreachable at any census inside the budget.

### 5.2 The selection rule

Ranking the synthetic sheds by `a_i/k_i` produces a steep cost gradient:

| Rank | Shed | Heads | θ | `a_i` | `k_i` (₱/yr) | ₱ per MPN/100 mL |
|---:|---|---:|---:|---:|---:|---:|
| 1 | S01 | 30 | 0.90 | 0.0383 | 364,500 | 595 |
| 2 | S04 | 20 | 0.90 | 0.0257 | 283,000 | 688 |
| 3 | S02 | 25 | 0.85 | 0.0297 | 327,500 | 688 |
| … | … | … | … | … | … | … |
| 14 | S07 | 15 | 0.05 | 0.0010 | 261,000 | 16,503 |
| 15 | S13 | 8 | 0.00 | 0.0000 | 211,000 | — |

The spread from the best to the worst *servable* shed is roughly **28-fold**. That is the economic case for targeting, in one number. Serving S13 is not merely expensive; it is **worthless**, because no pathway exists.

A least-cost cover of the attainable reduction uses the **nine sheds with a confirmed pathway** at about **₱2.4M/yr**, versus ₱3.8M/yr to serve all 15. The difference is the price of not knowing `θ`.

### 5.3 Value of the census

| Strategy | Annualized cost | `Σa` |
|---|---:|---:|
| Build for all 15 sheds | ₱3,847,000 | 0.191 |
| Build for the 9 with confirmed pathway | ₱2,425,000 | 0.175 |
| **Avoided cost** | **₱1,422,000** | — |
| Load forgone | — | 0.016 (≈249 MPN/100 mL) |

The census is worth about **₱1.4M** — 14% of the capital cap — at the cost of leaving ~250 MPN/100 mL on the table. That is a real trade-off, not a free lunch, and stating it as a trade-off is what makes it credible.

---

## 6. What this changes in the paper

### 6.1 Title

Current: *Eighty Times the Limit: A Shed-Level Manure Service and Load-Balance Model for the Lucong River.*

The "eighty times" frame is strong and should stay. But the subtitle should promise the result, not the method:

> *Eighty Times the Limit: What a Shed-Level Manure Service Can and Cannot Do for the Lucong River*

That is honest, and it sets up the impossibility result as the finding.

### 6.2 Abstract

Replace "conditional target of 8,000" with the envelope result:

> The model shows that a shed-only service has a hard ceiling set by dry-season flow and pathway connection: at the planning flow of 0.05 m³/s, 90% capture of the 15-shed census cannot bring the station below about 11,200 MPN/100 mL, and perfect capture only reaches about 10,700. The 8,000 target is feasible only if measured flow is below ~0.03 m³/s and pathway connection is near complete. Month 1 measures both, and the model prices that measurement at roughly ₱1.4M of avoided capital.

### 6.3 Section 5 (Feasibility / Economic Analysis)

Replace the budget-table narrative with four objects:

1. **The AEL ledger** — one equation block (`a_i`, `C_end`, threshold, envelope).
2. **The feasibility envelope** — a two-panel figure: (left) `C_min` versus `Q` for `θ = 0.25, 0.5, 0.75, 1.0`, with the 8,000 and 200 lines; (right) the cost curve `K*(Δ)` with `λ*` marked.
3. **The selection table** — sheds ranked by `a_i/k_i`, with the cutoff shown.
4. **The VOI statement** — one sentence, one number.

That is a stronger §5 than a list of cost lines, and it fits the word limit better.

### 6.4 Target

Retarget from "8,000 conditional on `s ≥ 0.6`" to:

> `C_target = C_0(1 - Σa_i c)` evaluated at the measured `Q` and `θ`, with 8,000 retained only if the envelope admits it. The pre-committed decision rule: if Month-1 flow exceeds 0.03 m³/s or confirmed pathway connection is below 0.5, the target is revised to the attainable floor **before** construction begins.

This is falsifiable, pre-committed, and defensible. It is also exactly the "conditional target" the implementation plan already wants, but with the condition made mathematical.

### 6.5 What to stop saying

- Stop saying "the model predicts 8,000." Say "the model computes the floor, and 8,000 is above it unless flow and connection cooperate."
- Stop saying "least-cost feasible design" without the cutoff. Say "least-cost design under the `a_i/k_i` rule, with the excluded sheds and the reason for exclusion."
- Stop treating the census as a cost line. Treat it as the purchase with the highest measured return.

---

## 7. Seven-day build plan (28 Nov → 5 Dec)

| Day | Task | Output |
|---|---|---|
| 0 (today) | Decide: adopt AEL framing? If yes, freeze it. | one-page decision note |
| 1 | Implement `a_i`, threshold, `K*(Δ)`, envelope in `sim/` as a new module alongside `lucong_model.py`; keep the old model as the special case. | `sim/ael.py`, tests |
| 2 | Generate the two-panel envelope + cost-curve figure from the synthetic list, labelled synthetic. | figure v1 |
| 3 | Rewrite §5 around the four objects; retarget per §6.4. | §5 draft |
| 4 | Reconcile every number across abstract, §5, poster; run the claim audit. | clean number set |
| 5 | Poster: one figure, three numbers (floor `C_min`, `λ*`, VOI). | poster |
| 6 | Full read-through; verify references in §9; AI declaration. | submission draft |
| 7 | Export, inspect PDF and PNG on two devices, submit. | receipt |

**Cut order if late:** drop the auction paragraph (Prop. 5 stays as one sentence), then the bandit sentence, then the selection table (keep the figure). **Do not cut the envelope.** It is the paper.

---

## 8. Risk register: what would kill the breakthrough

| Risk | Why it matters | Test / mitigation |
|---|---|---|
| `Q` measured above 0.05 | Makes 8,000 clearly infeasible; forces retarget | Measure in Month 1; pre-commit the revision rule |
| `θ` is near zero for most sheds | Service becomes a subsidy to non-polluters | Drainage walk before enrolment; serve only confirmed pathways |
| Census is 60+ sheds of 100–500 heads | Tanker and digesters are an order of magnitude too small | Size as a function of census, never fixed |
| MST shows swine is a minor source | The whole diagnosis shifts to septage | Run the paired-sample falsification test; be ready to pivot |
| `λ*` for septage is lower than for sheds | Recommendation should change to septage | Compute both on the same AEL axis before writing the conclusion |
| Judge reads "impossibility" as failure | Framing risk, not technical risk | Title and abstract must present the ceiling as the finding |
| Land for compost is unavailable | "Nothing discharged" claim fails | Keep the 6.57 ha check; confirm land consent |
| The model is seen as too clever for Grade 12 | Credibility risk | Every equation must be derivable with the chat closed; one worked example by hand in the appendix |

---

## 9. Reference register (verify before citing)

| # | Source | Use | Status |
|---|---|---|---|
| 1 | Segerson, K. (1988). Uncertainty and incentives for nonpoint pollution control. *JEEM* 15(1), 87–98. doi:10.1016/0095-0696(88)90030-7 | Ambient tax anchor | **Verified DOI** |
| 2 | Shortle, J. & Horan, R. D. (2017). Can water quality trading fix the agricultural nonpoint source problem? *Annu. Rev. Resour. Econ.* 9, 41–60. doi:10.1146/annurev-resource-100516-053639 | WQT limits | **Verified DOI** |
| 3 | Hoag, D. (2017). Policy utopias for nutrient credit trading programs with nonpoint sources. *JAWRA* 53(3). doi:10.1111/1752-1688.12532 | WQT feasibility | **Verified DOI** |
| 4 | Lempert, R., Popper, S. & Bankes, S. (2003). *Shaping the Next One Hundred Years*. RAND MR-1626. | RDM | **Verified** |
| 5 | Lempert, R. & Collins, M. (2007). Managing the risk of uncertain threshold responses. *Risk Analysis* 27(4). doi:10.1111/j.1539-6924.2007.00940.x | Robust vs optimum | **Verified DOI** |
| 6 | Canessa, S. et al. (2015). When do we need more data? A primer on VoI. *Methods Ecol. Evol.* 6, 1215–1224. doi:10.1111/2041-210X.12423 | VOI method | **Verified DOI** |
| 7 | Runge, M. C., Converse, S. J., Lyons, J. E. & Smith, D. R. (2011). Which uncertainty? *Biological Conservation* 144(12). | VOI prioritisation | To verify pages |
| 8 | Jia, Y. & Culver, T. B. (2006). Robust optimization for TMDL allocations. *Water Resour. Res.* 42, W02424. doi:10.1029/2005WR004079 | Robust load allocation | **Verified DOI** |
| 9 | Zaidi, A. & deMonsabert, S. (2005–2008). Economic TMDL model series. | Least-cost allocation | To verify exact article |
| 10 | US EPA (2001). *Protocol for Developing Pathogen TMDLs*. EPA 841-R-00-002. | Fecal coliform TMDL | To verify |
| 11 | Fisher-Vanden, K. & Olmstead, S. (2013). Moving pollution trading from air to water. *J. Econ. Perspect.* 27(1), 67–88. | PS–NPS trading | To verify pages |
| 12 | Selman, M. et al. (2009). *Water Quality Trading Programs: An International Overview*. WRI. | Market structures | To verify |
| 13 | Becker, G. (1968). Crime and punishment: an economic approach. *JPE* 76(2), 169–217. | Enforcement | **Verified** |
| 14 | Polinsky, A. M. & Shavell, S. (2000). The economic theory of public enforcement of law. *J. Econ. Lit.* 38(1), 45–76. | Audit/penalty | **Verified** |
| 15 | Ferraro, P. (2008). Asymmetric information and contract design for PES. *Ecological Economics* 65(4), 810–821. | PES contracts | To verify pages |
| 16 | Latacz-Lohmann, U. & Van der Hamsvoort, C. (1997). Auctioning conservation contracts. *AJAE* 79(2), 407–418. | Reverse auction | **Verified** |
| 17 | Cason, T. & Gangadharan, L. (2004). Auction design for voluntary conservation programs. *AJAE* 86(5), 1211–1217. | Auction design | **Verified** |
| 18 | Ostrom, E. (1990). *Governing the Commons*. Cambridge UP. | Governance framing | **Verified** |
| 19 | Catelo, M. A., Dorado, M. & Agbisit, E. (2001). *Backyard and Commercial Piggeries in the Philippines*. EEPSEA Research Report. | Piggery economics | To verify |
| 20 | Majayjay hog-waste viability study (IDRC/EEPSEA). Biogas vs pelleting plant; collection cost dominates. | Cost benchmark | To verify authors/year |
| 21 | Mieszkin, S. et al. (2009). Pig-2-Bac markers. *Appl. Environ. Microbiol.* 75(10), 3045–3054. | Swine MST | **Verified** |
| 22 | Harwood, V. et al. (2014). Molecular markers for fecal source identification. | MST markers | To verify |
| 23 | Laguna Lake MST studies (2021 rep-PCR; 2021 LTIIa/STII; 2023 Bacteroides). *J. Water & Health* / *Microorganisms*. | PH source shares | **Verified abstracts** |
| 24 | ADB (2016). *Financing Mechanisms for Wastewater and Sanitation*. | FSM finance | To verify |
| 25 | Philippine septage management guidebook (NSSMP; 40% cost share; Baliwag model). | Comparator | To verify |
| 26 | Cordell, D., Drangert, J.-O. & White, S. (2009). The story of phosphorus. *Global Environ. Change* 19(2), 292–305. | Nutrient constraint | **Verified** |
| 27 | WHO (2019). *Sanitation and Health* / Hutton global cost–benefit. | Extension only | To verify edition |
| 28 | NVSU community anaerobic digester programme (PCAARRD, 2024–2026). Payback 2.5–4.3 yr. | Small-scale benchmark | **Verified summary** |

**Rule:** nothing enters the paper's reference list until its row says Verified *and* the team has opened the source. The project's own verification skill requires this.

---

## 10. The one-paragraph version

The literature supports the project's diagnosis, method and service concept, but it does not support the target. The reason is arithmetic: a shed-only service can only remove the share of the station load that sheds actually deliver, and that share is the product of flow, census and pathway connection — three quantities the project has not yet measured. Recasting the model in **ambient-equivalent load** units makes that visible, makes the least-cost design a threshold rule, gives the river a shadow price, proves the 200 standard unreachable by this instrument alone, and prices the Month-1 measurement at about ₱1.4M. The breakthrough is not a bigger model. It is a better unit, and the honesty that comes with it.
