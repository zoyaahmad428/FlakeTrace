# Diagram rationale — FYP-1 Final report (W38)

*v0 · 2026-12-01 · M2 · Status: `IN PROGRESS`. Two or three lines per diagram, placed under the
figure in report v2.0: what it shows, which design decision it reflects, and what changed since the
Mid. Design: `docs/superpowers/specs/2026-12-01-report-diagrams-design.md`. Sources in
`mid-eval-report/diagrams/final/`, PNGs in `mid-eval-report/figures/final/`; the Mid versions are
kept in `diagrams/mid/` and `figures/mid/`.*

## 1. Use case diagram

`diagrams/final/use_cases.puml` → `figures/final/use_cases.png`

**Rationale.** The diagram shows who uses FlakeTrace and for which goal, as Larman draws it: user-goal use
cases inside the system boundary, primary actors on the left, the supporting system (Maven & JDK) on the
right, plain association lines. **Changed since the Mid:** the Mid diagram chained internal steps (run
orders → collect evidence → search → minimise → certificate) with `«include»`, which is functional
decomposition, not goals; those steps now live inside UC1's scenario and the system sequence diagram.
"Invoke via CLI" (an interface, not a goal), the "CI Pipeline" actor (no diagnosis has run from CI) and the
per-use-case notes and iteration stereotypes are gone. Reading, packaging and replaying evidence (UC2–UC6)
are new since the Mid (ADR-013, the web UI).

**Use case briefs.**

| Use case | Actor | Goal and main success outcome |
| --- | --- | --- |
| UC1 Diagnose an order-dependent test | Developer | Given a project and a known victim test, get a typed report: `VERIFIED`, `CANDIDATE` or `UNRESOLVED` with a reason |
| UC5 Package the evidence as a bundle (extends UC1) | Developer | When asked (`--bundle`), the diagnosis also writes a portable bundle others can check |
| UC2 Review a diagnosis report | Developer, Reviewer | Open a report or committed bundle in the web UI and read its verdict, runs and evidence |
| UC6 Validate the report against the schema (included by UC2) | — | Every report opened is checked against the schema its `schema_version` names |
| UC3 Check an evidence bundle | Reviewer | Recount a bundle's verdict from its record alone, without running anything |
| UC4 Replay an evidence bundle | Reviewer | Re-run a bundle's kept sequence, victim alone and deletion checks on a checkout and compare verdicts |

**Trace to code.** UC1 `runner/cli.py` `diagnose`, `ui/server.py` `/api/diagnose` · UC5 `runner/bundle.py`
`write_bundle` · UC2 `ui/server.py` `/api/reports`, `open_bundle` · UC6 `ui/server.py` `report_problem`,
`/api/validate` · UC3 `eval/bundle.py` `verify_bundle`, `ui/server.py` `check_bundle` · UC4 `runner/cli.py`
`replay`, `runner/replay.py` `replay` · Maven & JDK `runner/order_runner.py` (`mvn`, `java`), `evidence/extract.py`
(`javap`).

## 2. System sequence diagrams (SSD-1 to SSD-4)

`diagrams/final/ssd_diagnose.puml`, `ssd_review.puml`, `ssd_check.puml`, `ssd_replay.puml` →
`figures/final/ssd_*.png`

**Rationale.** One SSD per use case worked on in Iteration 2 (UC1–UC4), Larman's practice: the actor and
FlakeTrace as a black box, the system events the actor sends, and what comes back, with `alt`, `loop`,
`opt` and `break` for the real branches. Included and extending use cases sit inside their base SSD (UC5
as `opt [bundle requested]` in SSD-1, UC6 as the schema `alt` in SSD-2). Messages are system operations,
not screens: the CLI and the web UI raise the same events. **Changed since the Mid:** the Mid had no SSD
(Table 1a lists one for the Mid); its only sequence diagram was a design-level one without an actor, now
diagram 6. "options" in SSD-1 groups `--search`, `--budget-invocations`, `--policy`, `--scope`, `--seed`
and the rest; exit 3 (a guard that should never fire, claims ledger G6) is left out.

**Trace to code.** SSD-1 `runner/cli.py` `diagnose` (exit 0 report, 2 input, 1 tool failure),
`runner/bundle.py` `write_bundle` · SSD-2 `ui/server.py` `/api/bundles`, `open_bundle`, `/api/validate`
(`report_problem`) · SSD-3 `eval/bundle.py` `_main` (exit 0 OK, 1 problems), `ui/server.py` `check_bundle` ·
SSD-4 `runner/replay.py` `replay` (exit 0 same, 4 different, 2 refused, 1 tool failure).

## 3. Domain model

`diagrams/final/domain_model.puml` → `figures/final/domain_model.png`

**Rationale.** The concepts of order-dependent test diagnosis and how they relate, in Larman's form: conceptual
classes with attributes but no types or methods, associations named with a reading direction and
multiplicities. **No aggregation** (UML gives it no defined meaning). **Composition twice**, each passing the
lifetime test: a *Test outcome* exists only inside the *Run* that produced it; a *Deletion check* belongs to
one *Diagnosis* (ADR-011). Everything else is a plain association ("if in doubt, leave it out"): a test belongs
to a project but is shared by many orders and runs; a report exists without a bundle. **Changed since the Mid:**
the Mid model used composition and aggregation five times, carried code names in brackets
(`[DiagnosisRuns]`, `[RunOutcome]`), and had no budget, deletion check, bundle or static-overlap concepts;
those come from ADR-010, ADR-011, ADR-013 and ADR-014, all built in Iteration 2.

**Trace to code.** Test, Test order, Run, Test outcome, Failure signature: `eval/baseline.py`, `runner/order_runner.py` ·
Diagnosis, Budget: `runner/diagnose.py`, `runner/budget.py` · Deletion check: `runner/deletion.py` · Report:
`eval/report.py`, `eval/schema/report.schema.json` · Static overlap, Shared resource: `evidence/extract.py` ·
Evidence bundle, Execution record: `runner/bundle.py`, `runner/recording.py`.

## 4. Logical architecture (layers)
## 5. Component views per layer
## 6. `diagnose` interaction (sequence) diagram
## 7. Search activity diagram
## 8. Outcome decision activity diagram
## 9. Report data model
## 10. Data flow diagram (context and level 1)
## 11. Deployment diagram
## 12. Gantt, plan vs actual
