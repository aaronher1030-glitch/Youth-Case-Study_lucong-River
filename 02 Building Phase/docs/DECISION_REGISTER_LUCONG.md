# Decision Register — Lucong 1-km Protocol

**Date:** 29 November 2026
**Purpose:** every design decision in the paper, the basis for it, and the evidence that would overturn it. The kit asks for a justified approach; this is the justification in one place, so no claim enters the paper without a source or a stated assumption.
**Status key:** `STATUTE` = read from the primary text · `SOURCED` = project-verified register · `DERIVED` = computed by the model · `ASSUMPTION` = design choice, labelled as such · `TO MEASURE` = Month-1 output.

| # | Decision | Chosen | Basis | Status |
|---|---|---|---|---|
| 1 | What the paper may claim | Reduction, never compliance | Model: at 85% capture and a source carrying 100% of the load, the station still reads 2,400 MPN/100 mL, 12× the limit (`sim/source_share_curve.py`) | DERIVED |
| 2 | Service type | Contained collection and treatment, not a sewer | RA 9275, sec. 8: *"In areas not considered as HUCs, the DPWH … shall employ septage or combined sewerage-septage management system."* Concepcion is a municipality, not an HUC | STATUTE |
| 3 | Programme alignment | Frame the pilot as an NSSMP-aligned municipal service | RA 9275, sec. 7 creates the National Sewerage and Septage Management Program | STATUTE |
| 4 | Legal hook on each source | DENR discharge permit, with the manifest as its monitoring record | RA 9275, sec. 14: the permit *"shall specify … the quantity and quality of effluent … compliance schedule and monitoring requirement"* | STATUTE |
| 5 | Local authority to require it | Sangguniang Bayan ordinance, then a condition on the Mayor's permit | RA 7160, sec. 447(a): the sangguniang bayan *"shall enact ordinances … for the general welfare"*; sec. 16, general welfare | STATUTE |
| 6 | Who provides sanitation | The LGU, as a devolved basic service | RA 7160, sec. 17(b)(1)(iii): barangay services include *"general hygiene and sanitation … and solid waste collection"* | STATUTE |
| 7 | Land and access for facilities | LGU appropriates the site and right-of-way | RA 9275, sec. 8: *"Each LGU shall appropriate the necessary land … for the construction of the sewage and/or septage treatment facilities."* | STATUTE |
| 8 | Water-quality benchmark | 200 MPN/100 mL, Class C | DAO 2016-08, Class C fecal coliform limit | SOURCED |
| 9 | Operating standards for collection | Segregation at source, PPE, no spillage, separate schedules and marked vehicles | RA 9003, sec. 21 (segregation at source, including agricultural sources); sec. 23 (PPE, training, no spillage); sec. 24 (separate schedules, covered compartments, body number and contact on vehicles) | STATUTE |
| 10 | Sanitation standard for excreta and sewage | Chapter XVII of the Code on Sanitation | PD 856, ch. XVII: *"Excreta and sewage collection and disposal shall be provided in accordance with the provisions of Chapter XVII of this Code."* | STATUTE |
| 11 | Vehicle for national scaling | Water Quality Management Area boards, plus the NSSMP | RA 9275, sec. 5: WQMA governing board composed of mayors and governors, with a multi-sectoral monitoring group | STATUTE |
| 12 | Target | A rule applied to Month 1, not a number fixed now | `s` is unmeasured; Table 3 shows 8,000 needs s ≥ 0.59 at c = 0.85 | DERIVED + TO MEASURE |
| 13 | Leading hypothesis | Livestock waste via runoff and drains | High coliform with low BOD fits stabilised manure better than septic effluent; EMB reports livestock discharge; 14 piggeries on the southwest boundary | SOURCED (weak) + inference |
| 14 | Discriminating measurement | Ammonia-N and anionic surfactants beside paired above/below sampling | Septic effluent carries BOD and ammonia; manure runoff carries coliform with less oxygen demand | ASSUMPTION (method) |
| 15 | Satellite fecal prediction | Excluded | Bacterial biomass ≈ 0.16 µg/L vs chlorophyll 10–100 µg/L; channel 3 pixels wide at 10 m; 68 scenes ≤10% cloud in three years | DERIVED (`docs/technology/2026-11-29-idea-feasibility-tests.md`) |
| 16 | Health claim | None | No exposure or health endpoint is measured; the pilot cannot support one | ASSUMPTION (scope) |
| 17 | Site boundary | 1.0 km below Santiago Bridge | EMB station at the bridge; Class C classification applies at the station | SOURCED |

---

## What would overturn each decision

| # | Falsifier |
|---|---|
| 1 | A measured capture above 99% sustained over six months, which would make 200 reachable in principle |
| 2 | A DENR or DPWH ruling that a municipality of this class must connect to a sewerage system instead |
| 4 | EMB declining to attach a manifest condition to the discharge permit |
| 5 | A provincial board ruling that the ordinance is *ultra vires*, as happened in 2017 |
| 7 | The LGU failing to provide land or access within the procurement window |
| 13 | Paired samples showing no step change across livestock clusters while surfactants rise below the built-up banks |
| 14 | Ammonia and surfactant results that fail to separate the two pathways |

---

## Source texts read for this register

Read 29 November 2026 from the primary text as published at lawphil.net (statutes) and chanrobles.com (PD 856). Cross-check against the Official Gazette before submission; the wording above is quoted verbatim from those copies.

- **Republic Act No. 9275** (2004). *Philippine Clean Water Act of 2004.* Secs. 5, 7, 8, 14.
- **Republic Act No. 9003** (2001). *Ecological Solid Waste Management Act of 2001.* Secs. 21, 23, 24.
- **Republic Act No. 7160** (1991). *Local Government Code of 1991.* Secs. 16, 17, 447.
- **Presidential Decree No. 856** (1975). *Code on Sanitation of the Philippines.* Ch. XVII.
- **DENR Administrative Order No. 2016-08.** *Water Quality Guidelines and General Effluent Standards of 2016.* Class C limit.

## Suggested reference-list entries

> Republic Act No. 9275. (2004). *Philippine Clean Water Act of 2004.* Congress of the Philippines.
>
> Republic Act No. 9003. (2001). *Ecological Solid Waste Management Act of 2001.* Congress of the Philippines.
>
> Republic Act No. 7160. (1991). *Local Government Code of 1991.* Congress of the Philippines.
>
> Presidential Decree No. 856. (1975). *Code on Sanitation of the Philippines.* Office of the President.
>
> Department of Environment and Natural Resources. (2016). *DAO 2016-08: Water quality guidelines and general effluent standards of 2016.* DENR.

---

## Two decisions this register does **not** settle

1. **Which source is leading.** The register ranks the hypothesis; only Month 1 can confirm it. Nothing in the paper should read as if the ranking were a finding.
2. **Whether the LGU will accept the service.** No written acceptance exists yet. Until there is one, §5 must name the operator as unresolved rather than assume MENRO or a cooperative.
