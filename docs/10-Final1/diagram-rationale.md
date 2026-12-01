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

## 2. System sequence diagram — Diagnose an order-dependent test
## 3. Domain model
## 4. Logical architecture (layers)
## 5. Component views per layer
## 6. `diagnose` interaction (sequence) diagram
## 7. Search activity diagram
## 8. Outcome decision activity diagram
## 9. Report data model
## 10. Data flow diagram (context and level 1)
## 11. Deployment diagram
## 12. Gantt, plan vs actual
