# Report diagrams for the Final (W38) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redraw the report's design diagrams to Larman's notation, matching the build at `final1-v1`, old and new kept in separate folders.

**Architecture:** One PlantUML source per diagram in `mid-eval-report/diagrams/final/`, all including one shared style file; a small lint script enforces the notation rules before rendering; each diagram is sketched, approved by M2, rendered, checked against code, and committed on its own.

**Tech Stack:** PlantUML 1.2026.10 + Graphviz 16.1.2 (`plantuml` on PATH), Python 3.11+ (lint, `unittest`), matplotlib (Gantt only).

**Spec:** `docs/superpowers/specs/2026-12-01-report-diagrams-design.md`

## Global Constraints

- Draw only what is built at the 2 Dec freeze (`final1-v1`); no planned parts, no `<<planned>>`.
- No aggregation anywhere; composition only for a bound-lifetime whole-part, each with a `' composition: <reason>` comment on the line above.
- No `note` blocks; labels of a few words; explanation goes in `docs/10-Final1/diagram-rationale.md`.
- Every `.puml` in `diagrams/final/` includes `style.iuml` (`dpi 200`, `conditionStyle diamond`, monochrome).
- Render: `plantuml -tpng mid-eval-report/diagrams/final/<name>.puml -o ../../figures/final`, exit 0.
- One diagram per commit, committed by M2. Mid files are **copied** into `mid/` now (chapters still point at `figures/m1|m2|m3`); the originals are removed only in W38, when the chapters switch to `figures/final/`. Nothing Mid is ever deleted outright.
- Chapter `.tex` files are not edited (W38).

## Review Focus

- A PNG that renders but is unreadable when printed: check the glyph height on the rendered PNG at the report's figure width (≥ 6 pt), Task by Task, step "Inspect".
- A Mid figure still referenced by a chapter after the move: Task 0 keeps `figures/m1|m2|m3` paths working until W38 (copy, then move only sources and PNGs into `mid/` once W38 switches references) — checked by `latexmk` building.
- A diagram naming something removed or renamed in code: each Task's "Trace" step lists every element against a file/function; any unmatched element blocks the commit.
- A decision rendered as a hexagon, not a diamond: lint rejects any activity file without the style include; the Inspect step looks at each decision node.
- Use cases drifting back into internal steps: lint rejects `<<include>>` chains longer than one level in `use_cases.puml`.

---

### Task 0: Folders, shared style, lint, rationale file

**Files:**
- Create: `mid-eval-report/diagrams/final/style.iuml`
- Create: `mid-eval-report/scripts/lint_diagrams.py`
- Test: `mid-eval-report/scripts/test_lint_diagrams.py`
- Create: `docs/10-Final1/diagram-rationale.md`
- Copy (keep originals until W38): `mid-eval-report/diagrams/{m1,m2,m3}/*.puml` → `mid-eval-report/diagrams/mid/{m1,m2,m3}/`; `mid-eval-report/figures/{m1,m2,m3}/*.png` (diagrams only, not `branch_protection*`) and `figures/m2/gantt.png` → `mid-eval-report/figures/mid/{m1,m2,m3}/`

**Interfaces:**
- Produces: `lint(path: Path) -> list[str]` (problems; empty = clean) and CLI `py -3 mid-eval-report/scripts/lint_diagrams.py <file...>` exiting 1 on any problem.

- [ ] **Step 1: Write the failing tests** — `test_lint_diagrams.py` with: `test_rejects_aggregation` (`A o-- B` → problem), `test_rejects_unjustified_composition` (`A *-- B` with no `' composition:` line above → problem; with it → clean), `test_rejects_note`, `test_requires_style_include`, `test_rejects_planned_stereotype`, `test_rejects_nested_include_chain` (use-case `UC1 ..> UC2 : <<include>>` and `UC2 ..> UC3 : <<include>>` → problem).
- [ ] **Step 2: Run** `py -3 -m unittest mid-eval-report/scripts/test_lint_diagrams.py` → FAIL (module missing).
- [ ] **Step 3: Implement `lint(path)`** — line-based regex checks for exactly the six rules above.
- [ ] **Step 4: Run** the tests → 6 OK.
- [ ] **Step 5: Write `style.iuml`** (`skinparam dpi 200`, `monochrome true`, `conditionStyle diamond`, `shadowing false`, one sans font) and copy the Mid files; check `latexmk -pdf` in `mid-eval-report/` still builds (Mid paths untouched).
- [ ] **Step 6: Create `diagram-rationale.md`** with one empty heading per diagram (Tasks 1–12).
- [ ] **Step 7: Commit** (M2): `[M2] report: diagram style, notation lint and Mid figures archived`.

### Tasks 1–11: one diagram each, same steps

| Task | File (`diagrams/final/`) | Diagram | Trace against |
| --- | --- | --- | --- |
| 1 | `use_cases.puml` | Use case (Developer, Reviewer; user goals only) | `runner/cli.py` commands, `ui/server.py` routes |
| 2 | `ssd_diagnose.puml` | System sequence diagram, *Diagnose an order-dependent test* | `runner/cli.py` `diagnose` arguments and exit codes |
| 3 | `domain_model.puml` | Domain model | ADR-010, `docs/contracts/interfaces.md` |
| 4 | `logical_architecture.puml` | Layered package diagram | top-level modules of `ui/`, `runner/`, `evidence/`, `eval/` |
| 5 | `components_<layer>.puml` (one per layer that has more than one package) | Component zoom-ins | modules inside each package |
| 6 | `diagnose_sequence.puml` | Design sequence, actor first | `runner/diagnose.py` call order |
| 7 | `search_activity.puml` | Search activity (order + pair mode, budget) | `runner/diagnose.py`, `search.py`, `budget.py` |
| 8 | `outcome_activity.puml` | Verdict decision activity | `eval/outcome.py` `decide` |
| 9 | `report_data_model.puml` | Report data model (schema v3) | `eval/schema/report.schema.json` |
| 10 | `dfd_context.puml`, `dfd_level1.puml` | DFD context + level 1 | CLI inputs, records, bundles, reports |
| 11 | `deployment.puml` | Deployment | `Dockerfile`, `.github/workflows/ci.yml`, `ui/server.py` |

**Steps for each task:**

- [ ] **Sketch:** list elements and relationships in text, with what is left out and why; **M2 approves** before any file is written.
- [ ] **Write** the `.puml` (includes `style.iuml`).
- [ ] **Lint:** `py -3 mid-eval-report/scripts/lint_diagrams.py mid-eval-report/diagrams/final/<file>` → no output, exit 0.
- [ ] **Render:** the Global render command → exit 0, PNG in `figures/final/`.
- [ ] **Inspect:** open the PNG; decisions are diamonds; text ≥ 6 pt at report width; nothing planned.
- [ ] **Trace:** every element → a file, function or contract item, listed in the evidence entry; none unmatched.
- [ ] **Rationale:** 2–3 lines in `diagram-rationale.md` (what, which decision, what changed since the Mid).
- [ ] **Commit** (M2): `.puml`, PNG, rationale, `docs/evidence-m2.md`, `docs/genai-log-m2.md`, a `docs/10-Final1/genai-register.md` row — title `[M2] report: <diagram> in Larman notation for the Final`.

### Task 12: Gantt, plan vs actual

**Files:** Modify `mid-eval-report/scripts/gantt.py` (data table only) → `figures/final/gantt.png`.

- [ ] **Update** the data table from `docs/10-Final1/iteration-2-plan.md` (Iteration 2 packages, actual merge dates from `git log --merges`), and point the script's output path at `figures/final/gantt.png` (the Mid PNG stays in `figures/mid/m2/`).
- [ ] **Render:** `py -3 mid-eval-report/scripts/gantt.py` → PNG written; inspect.
- [ ] **Rationale, evidence, commit** as in Tasks 1–11.
