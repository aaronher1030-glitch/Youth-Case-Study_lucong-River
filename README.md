# Youth-Case-Study_lucong-River

UP ALCHEMES Research Fair 2027 · CSC Phase I · Lucong River, Concepcion, Tarlac.

Three folders, one job each: the entry, the work behind it, the model that supports it.

```
01 Final Draft/      the submission — paper, poster spec, figures
02 Building Phase/   everything else — plans, drafts, evidence, research, schedule, archive
03 Economic Model/   the code behind the numbers (lucong-model, sim, river_model)
```

## 01 Final Draft — what gets submitted

| File | What it is |
|---|---|
| `FINAL_DRAFT_LUCONG.md` | **The canon.** Submission cut of the final draft, under the kit's 2,200-word cap before References. Stream 2 UV outlet + permit condition, ranked by the bottleneck model. The itemized ₱10 million budget is Annex A, after the References, so it stays outside the cap. The verbatim Google Doc export is in `02 Building Phase/archive/FINAL_DRAFT_LUCONG_VERBATIM_2026-12-07.md`. |
| `FINAL_DRAFT_LUCONG.docx` | Kit-format typeset of the rewritten canon: Times New Roman 12, Letter, 1-inch margins, 1.5 spacing, five tables, two figures, Annex A and the AI declaration. 2,177 words before References counted the way Word counts. |
| `02 Building Phase/archive/FINAL_DRAFT_LUCONG_pre-rewrite_2026-12-08.md` | Previous cut, kept as the information letter the rewrite was built from. |

| `POSTER_CONTENT_BOARD.md` | Poster spec: hero numbers, chips, four chart specs, six paste-ready bands, layout rules, export checklist. Every number traces to the final draft. |
| `figures/` | `fig1_lucong_site_map.png`, `fig2_lucong_model.png`, `fig3_source_share.png` (+ trimmed/wide variants) — the paper's figures. |

Anything not in this folder is not submission material.

## 02 Building Phase — how it got built

| Folder | Contents |
|---|---|
| `planning/` | Paper implementation plan, roadmap, requirements, kickoff webinar notes, Notion/MCP notes |
| `research/` | Deep-research reports (waterway feasibility, Stream 3 tech stack), held sources and skills |
| `drafts/` | Paper drafts v0.1 → v2, outline, section-2 and site-profile drafts |
| `evidence/` | Source verification, claim audits, evidence maps, septage legal report, `ord8491.txt`, strategy and technology notes |
| `docs/` | Data brief (md/docx/pdf/pages), decision register, defense script, proposal constraints, superpowers specs |
| `submission/` | Organizer emails, AI disclosure annex draft |
| `schedule/` | Gantt CSV/HTML, schedule notes, kit text and rubrics, word-count helper |
| `archive/` | 61 superseded items (V0.4 → V2 KIT, the old V1 poster, rendered previews) |
| `tools/` | One-off build scripts (kit DOCX, report DOCX) and leftovers |

## 03 Economic Model — the numbers

`lucong-model/` is the decision-support model (see its README): six options, annualised cost, station reduction in percentage points, cost per point, Monte Carlo and sensitivity. Its proxy run (`outputs/proxy-demo/`, regenerable as `proxy-check`) backs Tables 3–4 of the final draft.

`sim/` and `river_model/` are the earlier shed-service simulation and model; `tests/` covers `river_model`.

**Run it** (Python venv lives at the repo root, `.venv/`):

```bash
# model run
cd "03 Economic Model/lucong-model"
../../.venv/Scripts/python.exe run.py run --scenario config/scenarios/proxy.yaml --run-id proxy-check

# tests
../../.venv/Scripts/python.exe -m pytest -q          # inside lucong-model/
cd "03 Economic Model" && ../.venv/Scripts/python.exe -m pytest tests -q   # river_model tests
```

Kit, rubrics, deliverables and open gaps: the "Lucong Entry — Kit, Rubrics & Content Still Missing" doc.
