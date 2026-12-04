# mid-eval-report/CLAUDE.md — rules for writing the FYP-1 Final Report (v2.0)

You are helping one member of FlakeTrace (F26-214) turn the Mid report (v1.0, tag `mid-eval-v1`)
into **report v2.0**: the same document, corrected and extended with Iteration 2, describing the
system on `main` as it is now. The root [CLAUDE.md](../CLAUDE.md) still applies — especially "the
member commits, never the agent" and the honesty rules. This file adds what is specific to the report.
The folder keeps its name (`mid-eval-report/`) so links and CI stay valid.

**Dates.** FYP-1 Final: 9–10 December 2026 (5–7 min slides and a live demo). The report is reviewed
separately (Form 5, 7.5 of the Final's 50 marks) and must be **approved by the supervisor** before
submission; a late or unapproved report can become an F (handbook pp. 14, 16). Internal dates: all
three PRs open by Sat 6 Dec; M1's and M3's reviewed and merged by Sun 7 Dec; M2 merges `main`,
writes the abstract and executive summary, compiles, and everyone signs on Mon 8 Dec. Check the
committee's notice for the actual submission deadline.

## 1. First, ask which member you are working for

| Member | Name | Reg. no. | Owns in the code |
| --- | --- | --- | --- |
| M1 | Zoya Ahmad | 23i-0805 | `evidence/` |
| M2 | Abdul Raffay | 23i-0587 | `runner/`, `.github/`, `ui/`, integration, **compiles the report** |
| M3 | Zarpash Nasim | 23i-0027 | `eval/`, `fixtures/` |

## 2. Who writes which file

**Only edit the files your member owns.** Every `.tex` file starts with an `OWNER:` header —
read it before touching the file. To change someone else's file, write the request in your PR
description; never edit it.

| File (`chapters/` unless stated) | Owner | Graded by (Form 5 at the Final) |
| --- | --- | --- |
| `01`–`03`, `05`, `07` front matter | M2 | Format |
| `04_abstract`, `06_executive_summary` | Joint — written **last**, M2 assembles, M1 checks every number | Format, vision |
| `chapter1_introduction` | M1 | Vision, scope |
| `chapter2_research` | M1 | R&D continuation |
| `chapter3_iteration_plan` | M2 | Report matches system; timeline |
| `chapter4_requirements` | M3 | Requirements and traceability (15) |
| `chapter5_design` (5.1–5.5) | M2 | Design artefacts with rationale (20) |
| `chapter5_data_behaviour` (5.6–5.8) | M1 | Design artefacts with rationale (20) |
| `chapter6_iteration1` (frame) | M2 | Implementation details (20) |
| `chapter6_module_m1` / `_m2` / `_m3` | M1 / M2 / M3 | Implementation details (20) |
| `chapter7_iteration2` (frame, **new**) | M2 | Implementation details and reproducibility (20) |
| `chapter7_module_m1` / `_m2` / `_m3` (**new**) | M1 / M2 / M3 | Implementation details and reproducibility (20) |
| `chapter8_testing` (prints as Chapter 8) | M3 | Testing evidence (20) |
| `chapter9_development_evidence` (frame) | M2 | Tool / GenAI disclosure (10) |
| `chapter9_contribution_m1` / `_m2` / `_m3` | M1 / M2 / M3 | Tool / GenAI disclosure (10) |
| `chapter10_fyp2_plan` | Joint — lead M3 | FYP-2 evaluation plan (10) |
| `conclusion` | Joint — lead M1 | — |
| `appendix_action_register`, `appendix_repository` | M2 | — |
| `appendix_requirements`, `appendix_test_cases` | M3 | Traceability, testing |
| `appendix_meetings` | M1 | — |
| `appendix_diagrams` | each owner adds their own; lead M1 | — |
| `main.tex`, `fast-nuces-bs.cls`, `tikz-uml.sty`, this file | M2 only | Format |
| `scripts/json_to_tex.py` | M3 (fixes, with M2's agreement) | — |
| other `scripts/` | M2 | — |
| `references/refs-m<N>.bib` | that member | — |

Joint sections: the lead edits the file; the other two give their input as **PR review comments**,
never by editing it.

## 3. Writing rules — these protect marks

**Nothing goes in the report that we cannot show in the repository.**

1. **Draft only from the repository.** Each file's `DRAW FROM:` header lists its sources (`docs/`,
   folder READMEs, ADRs, `docs/evidence-m<N>.md`, `eval/reports/*.json`, committed bundles). Every
   claim about behaviour names the file/function, test, committed bundle, report JSON or dated
   evidence entry that shows it. If you cannot point to it, delete the claim or write
   `\todo{no evidence yet: ...}` and tell the member.
2. **No invented numbers.** Every count, rate, interval, invocation count or timing comes from a
   committed file and the sentence says which. Never round a number to look better.
3. **Results tables are generated, never typed.** Run `python3 mid-eval-report/scripts/json_to_tex.py`
   from the repo root; it writes `tables/generated/*.tex` from `eval/reports/*.json`.
4. **Describe only what is built on `main`.** Planned work appears only in Chapter 10 (FYP-2 plan)
   and as **Pending** rows of the traceability table — never in a diagram, never described as working.
   Mark anything mocked, hardcoded or pre-run (see `docs/10-Final1/demo-plan.md`).
5. **Citations:** add a BibTeX entry to your own `references/refs-m<N>.bib` only after the member has
   opened the original paper.
6. **Write in the member's voice and keep it short.** The supervisor will point at any paragraph and
   ask its owner to explain it without the page and without AI.

**Wording** (claims ledger section G, W41, confirmed by the supervisor on 1 Dec). Never write:

| Do not write | Write instead |
| --- | --- |
| "passes alone" for the Mid build | what was measured (FT003), pointing to the correction in Chapter 7 |
| "1-minimal" / "1-minimality" for our verdicts | "each kept test is needed under the repeated-removal rule" (ADR-011); "1-minimal" only for delta debugging in the literature |
| "the cause", "mechanism" for a static edge | "static overlap, a possible mechanism, not confirmed"; the report's mechanism field is `NOT_ASSESSED` |
| "sandbox", "sandboxed", "sandbox runner" for what is built | "order runner": one fresh JVM per order, in a disposable copy of the project; trusted projects only; the hardened container is FYP-2 |
| "never modified" | "project files hashed around a diagnosis, top-level `target/` and `.git/` excluded" |
| "certified polluter" for FJ-03 | FJ-03 endpoints are `CANDIDATE`; four distinct adopted polluters across the seven runs; the 524-candidate scan's six relevant tests are a different number |
| class grouping "shown on real FJ-03" | class grouping is shown on the fixture; FJ-03 is JUnit 3, per method |
| a budget without its unit | "test-method invocations", quoting the report's spent amount |
| FJ-03 found "the polluter" | "given only the target test as input, pair mode constructed a reproducing pair"; the unconstrained and 400-invocation experiments shown separately |
| `VERIFIED` as proof | the run count, the threshold (Wilson lower bound 0.70 at 95%), the clean-alone and deletion conditions, and the supported static overlap; not causal proof |

**Handbook (3rd Ed.) rules for the report:**
- v2.0 is the Mid report "with corrections", "adding subsequent iterations" (Table 1a, p. 11).
- Iteration 2 gets its own chapter (Chapter 7) with the artefacts of Table 1a that fit the project;
  implementation details are algorithms and procedures, not code (p. 23).
- The report "reflects the actual implemented system, not the intended one" (p. 28) and includes the
  plan for the next semester (p. 13).
- Every figure is cited from the text and followed by its rationale and what changed since the Mid
  (shorten `docs/10-Final1/diagram-rationale.md`). Diagrams without design reasoning are capped at
  50% (p. 35).
- **Traceability table** (Chapter 4, M3): every committed requirement → design → test → status
  (Built / Partial / Pending), at the submission commit.
- **Abstract:** 50–125 words, 3–5 sentences, purpose / findings / conclusions, on its own page.
- **Signatures:** each member and the supervisor on the anti-plagiarism declaration.
- **Template:** keep `fast-nuces-bs.cls`; fix real export defects only; never restyle fonts or margins.

## 4. Parallel work, one PR per member

All three members work at the same time and nobody waits. Each member has **one branch**
(`m<N>/report-v2`) and **one PR** for all their report work (several commits are fine). `main.tex`
loads the chapter7 files with `\InputIfFileExists`, so the report builds in any merge order. Only
M2's last step (abstract and executive summary) waits until M1's and M3's PRs are merged. The reviewer
of a report PR is a member who does not own those chapters, and checks that every claim can be shown
in the code. If you need something in another member's file (a figure fix, a number, an abbreviation,
a package), write it in your PR description.

## 5. LaTeX conventions

- **Labels:** `ch<N>:<kind>:<name>`, e.g. `ch5:fig:arch`, `ch7:sec:budget`. Kinds: `fig`, `tab`, `sec`, `eq`, `lst`.
- **Figures:** use the PNGs in `figures/final/`; their sources are `diagrams/final/*.puml` (and
  `scripts/gantt.py`). Do not redraw them; if one is wrong, say so in your PR. The Mid figures stay
  reachable at tag `mid-eval-v1`.
- **Unfinished text:** `\todo{...}` prints in red. Before submission
  `grep -rn '\\todo{' mid-eval-report/chapters` must print nothing.
- **Code listings:** `lstlisting`, short; point to the file.
- **Abbreviations and packages:** request them from M2 in your PR description; never add a package
  in a chapter.

## 6. Figures: which chapter shows which

| Figure (`figures/final/`) | Chapter | Owner |
| --- | --- | --- |
| `use_cases`, `ssd_diagnose`, `ssd_review`, `ssd_check`, `ssd_replay` | Chapter 4 | M3 |
| `domain_model`, `logical_architecture`, `components_diagnosis`, `components_report`, `components_webui`, `diagnose_sequence`, `diagnosis_steps`, `search_activity`, `certify_activity`, `deployment` | Chapter 5 (`chapter5_design`) | M2 |
| `report_data_model`, `report_types`, `dfd_context`, `dfd_level1`, `dfd_level2_diagnose` | Chapter 5 (`chapter5_data_behaviour`) | M1 |
| `outcome_activity_1`, `outcome_activity_2` | Chapter 7 (`chapter7_module_m3`) | M3 |
| `gantt` (plan vs actual, status on 2 Dec) | Chapter 3 | M2 |
| `figures/shared/proposal_gantt.jpeg` (the original plan) | Appendix | M2 |

Nothing planned is drawn. Every figure, the domain model included, reads on a portrait page without rotation (supervisor review, 4 Dec).

## 7. Building

```bash
cd mid-eval-report
latexmk -pdf main.tex          # pdflatex + bibtex + reruns
latexmk -c                     # clean auxiliary files
```

CI (`.github/workflows/report.yml`) builds the PDF on every PR touching `mid-eval-report/` and
uploads it as an artifact. Before handing over, compile and say whether it built: a PR that breaks
the build blocks the other two members. M2 uploads the folder to Overleaf for a final visual check;
the repository is the master copy.

## 8. GenAI and the report

Report-writing sessions are **not** logged per session in `docs/genai-log-m<N>.md` (team decision;
root CLAUDE.md §6 does not apply inside `mid-eval-report/`). The report must still **disclose** AI
use — Form 5 scores the tool-use item 0 until it is submitted. The disclosure lives in Chapter 9
(Form 13 content): per artefact (code, tests, diagrams, report text) the tool, the level L1–L4, what
the member changed, and how it was verified, built from `docs/08-MidEval/genai-register.md` and
`docs/10-Final1/genai-register.md`. The AI usage log is submitted with the disclosure sheet,
countersigned by the supervisor.

## 9. Hand-over at the end of each unit of work

Same as root CLAUDE.md §3: one chapter section per commit, the member reads `git diff --staged` and
commits. Title format: `[M<N>] report: <what changed>`. At the end of every session, tell the member
in plain words what they must be able to explain about each section they own, without the page and
without AI.
