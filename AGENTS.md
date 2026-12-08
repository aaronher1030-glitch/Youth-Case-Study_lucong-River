# AGENTS.md — Lucong River case study (UP ALCHEMES Research Fair 2027)

Read this before editing anything in this folder. It records what the entry is, which
skill governs which job, and the gates that must pass before a claim of "done".

## The entry

- Submission cut: `01 Final Draft/FINAL_DRAFT_LUCONG.md` (canon) and
  `01 Final Draft/FINAL_DRAFT_LUCONG.docx` (typeset). They must hold the same text.
- Kit cap: **2,200 words before References**. Annex A (itemized budget) sits after
  References, so it is outside the cap. Annex B is team-only and is not in the DOCX.
- Format: Times New Roman 12, Letter, 1-inch margins, 1.5 spacing, left-aligned
  headings, kit section names verbatim.
- Canon conclusion: Stream 2 UV outlet package + telemetry shut-off valve + permit
  condition, ranked by the bottleneck model (seed 2026, proxy run, config hash
  `55e06d197fc4`). Do not re-rank, re-scope or re-word the findings without the team.
- Numbers live in the model: `03 Economic Model/lucong-model/` regenerates Tables 3–4.
  Never retype a figure by hand; copy it from a run output and cite the run id.

## Skills in `.opencode/skills/`

Load the one that matches the job. Do not load all six at once.

| Skill | Use it for | Hard gate |
|---|---|---|
| `evidence-driven-writing` | Introduction, background, any paragraph where citations carry claims | No prose before an evidence map and a paragraph blueprint exist; one citation supports one concrete claim; no source-note lists |
| `research-paper-writing` | Abstract, Method, Experiments, Conclusion, figures/tables, self-review | One message per paragraph, message in the first sentence, self-contained nouns, reverse outline each section, claim–evidence map for every major claim |
| `peer-review` | Reviewing a draft as a skeptical reviewer, or answering reviewer comments | Section-by-section checklist, bias and logic-fallacy check, constructive specific wording |
| `verification` | Before saying anything is finished, fixed, verified or correct | Run the command, read the whole output, then claim. No "should", "probably", "looks right" |
| `research-taste-distillation` | Extracting research philosophy from papers and using it to critique an idea | Write every intermediate result to a file; label speculation as speculation |
| `xie-saining-research-taste` | Framing the problem, experiment design, paper storytelling | Problem-definition, reality, gradient, prediction, taste and consensus checks before advice |

Project-specific reading of those rules:

1. **No body contamination.** Process notes, prompts, review comments and "fill later"
   markers never enter the paper body; they belong in `02 Building Phase/`.
2. **No enumeration.** A paragraph that could become a table row is not prose yet.
   Convert `Label: item. Label: item.` runs into sentences.
3. **Compression is not deletion.** When trimming for the cap, keep the claim, the
   evidence, the method condition and the limitation.
4. **Numbers are frozen.** Every figure, share, cost and percentage point in the draft
   is model output or a cited value. If a rewrite changes a numeric token, stop.

## Verification gates for this project

Run these before claiming the paper is ready:

```bash
# word count and structure, counted by Word itself (the kit counts in Word)
powershell -NoProfile -ExecutionPolicy Bypass -File <render script>   # prints BODYWORDS_BEFORE_REFS

# model reproducibility
cd "03 Economic Model/lucong-model" && ../../.venv/Scripts/python.exe run.py run --scenario config/scenarios/proxy.yaml --run-id proxy-check
cd "03 Economic Model" && ../.venv/Scripts/python.exe -m pytest tests -q
```

- The DOCX is the rendered artifact; after any prose edit, re-export it and confirm the
  body word count, page count and table count did not drift.
- Python is `.venv/Scripts/python.exe`. Print with `PYTHONIOENCODING=utf-8` (the console
  is cp1252 and the peso sign crashes a bare `print`).
- The markdown uses CRLF; edit it with `newline=""` so line endings survive.
- Word is not scriptable from here except through PowerShell COM; `Quit()` always throws
  `0x800706BE` after export — catch it, the process does exit.

## Open, team-only facts

Still open (do not invent; leave the blanks as they are):

- Partner laboratory name and accreditation (none engaged yet; nearest accredited
  laboratory to Tarlac to be engaged).
- LGU memorandum for shut-off operation (still a proposal, not executed).
- Team number (not assigned by the secretariat; registration not confirmed).

Filled on 8 December 2026 (do not alter without the team):

- Team name: Aquinians.
- Participants: Aaron Hernandez, Ellaine Jacob, Jolex Alexier Cruz.
- Adviser: Eldrin L. Patio.
- Declaration date: December 8, 2026.
