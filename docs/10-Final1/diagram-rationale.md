# Diagram rationale — FYP-1 Final report (W38)

*v0 · 2026-12-01 · M2 · Status: `IN PROGRESS`. Per diagram: a text summary (the figure's alt text), two or three lines of rationale, placed under the
figure in report v2.0: what it shows, which design decision it reflects, and what changed since the
Mid. Design: `docs/superpowers/specs/2026-12-01-report-diagrams-design.md`. Sources in
`mid-eval-report/diagrams/final/`, PNGs in `mid-eval-report/figures/final/`; the Mid versions are
kept in `diagrams/mid/` and `figures/mid/`.*

## 1. Use case diagram

`diagrams/final/use_cases.puml` → `figures/final/use_cases.png`

**Text summary (alt text).** Use case diagram: a Developer diagnoses an order-dependent test (optionally packaging the evidence as a bundle, at UC1's extension point "bundle requested") and reviews the report; a Reviewer reviews reports (each validated against the schema), checks bundles and replays them; Maven & JDK support diagnosis and replay.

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

**Text summary (alt text).** Four system sequence diagrams: the actor sends one system event (diagnose, list and open a report, verify, replay) to FlakeTrace as a black box; FlakeTrace runs test orders on Maven & JDK where needed and returns a report, a verdict comparison or an error with its exit code.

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

**Changed after the 4 Dec review (Form 5 review, Figures 4.2–4.5).** SSD-1: an individual crash or timeout is a
recorded infrastructure result and the report is still produced; exit 1 only for an operational error that prevents
completion; the optional bundle and its write failure come before the final exit. SSD-2: three separate paths in the
local web UI: list committed evidence; view a standalone report (no verification result); open a committed bundle
(its verification result shown separately). SSD-3: "OK" labelled as the checker's scope (checksums, schema, recount
and re-decided outcome; no test or extractor rerun), with exit 2 for usage. SSD-4: refusals (exit 2) apart from an
operational abort (exit 1); a per-run crash is recorded; exit 0 same verdict, 4 different. Printed: 8.2 / 12 / 7.4 /
8.6 pt at their widths.

**Trace to code (main @ 5121207).** SSD-1 `runner/cli.py` `run_diagnose` / `_diagnose_in` (2: input; 1:
`CalledProcessError`, `TimeoutExpired`, `ToolError`, `WorkspaceError`, `ExtractError`, `BundleError`);
`runner/order_runner.py` synthetic `JvmCrash` l.217 / `Timeout` l.221 outcomes. SSD-2 `ui/server.py`
`list_reports`, `list_bundles`, `get_report` → `load_valid_report` l.84, `report_problem` l.75 (`/api/validate`),
`open_bundle` → `check_bundle`. SSD-3 `eval/bundle.py` `verify_bundle` l.67 (`read_bundle` checksums,
`validate_report`, `_recount`, `_compare_recount` → `decide`), `_main` l.361 (0 / 1 / 2). SSD-4 `runner/replay.py`
`replayable` l.27, `replay` (2 refusals, `(0 if same else 4)`), `runner/cli.py` `run_replay` (1 for tool errors).

## 3. Domain model

`diagrams/final/domain_model.puml` → `figures/final/domain_model.png`

**Text summary (alt text).** Domain model of order-dependent test diagnosis: a Diagnosis of a victim Test performs Runs of Test orders within a Budget, checks each kept polluter with a Deletion check, and is concluded by a Report that cites static overlaps on shared resources; an Evidence bundle packages the Report with the Execution record of the Runs.

**Associations.**

| From | Association | To | Multiplicity |
| --- | --- | --- | --- |
| Project | contains | Test | 1 — 1..* |
| Test order | lists | Test | * — 1..* |
| Run | executes | Test order | * — 1 |
| Run | ◆ contains | Test outcome | 1 — 1..* |
| Test outcome | is of | Test | * — 1 |
| Test outcome | fails with | Failure signature | 1 — 0..1 |
| Diagnosis | for victim | Test | * — 1 |
| Diagnosis | blames | Test | * — 0..* |
| Diagnosis | performs | Run | 1 — 1..* |
| Diagnosis | is limited by | Budget | 1 — 1 |
| Diagnosis | compares against | Failure signature | * — 0..1 |
| Diagnosis | ◆ contains | Deletion check | 1 — 0..* |
| Deletion check | removes | Test | * — 1 |
| Report | concludes | Diagnosis | 1 — 1 |
| Report | cites | Static overlap | 1 — 0..* |
| Static overlap | on | Shared resource | * — 1 |
| Static overlap | may write (polluter) / may read (victim) | Test | * — 1 each |
| Evidence bundle | packages | Report; Execution record | 1 — 1 each |
| Execution record | records | Run | 1 — 1..* |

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

**Changed after the 4 Dec review (Form 5 review, Figure 5.1).** Report–Evidence bundle is now 1 to 0..1 (UC5 is
optional) and Evidence bundle–Execution record 0..1 to 1; the outcome–signature association carries a single 0..1 at
the signature end; minimum counts rechecked: a run always has at least one outcome, because a crash or timeout still
records a synthetic outcome for every test in its order (`runner/order_runner.py` l.217, l.221). Re-laid out with
polyline routing to read on a portrait page without rotation; the report includes it at text width (6.9 pt), no
`angle=90`.

## 4. Logical architecture (layers)

`diagrams/final/logical_architecture.puml` → `figures/final/logical_architecture.png`

**Text summary (alt text).** Layered package diagram: UI (web UI, HTTP backend, command-line interface) above
Application (diagnosis, replay, bundle check) above Domain (search, minimisation, deletion checks, verification,
budget and policy, outcome decision, report assembly, evidence extraction, core test model) above Technical
services (test execution, recording, workspace and integrity, bundle storage, schema validation) above the
external tools (Maven, JVM, javap). Dependencies point down, drawn with right-angle lines; two point up and are
marked (a) Replay → Command-line interface and (b) Report assembly → Diagnosis.

**Rationale.** Larman's logical architecture: layers as UML packages, each using only layers below it (relaxed
layering, so the UI may use Domain and Technical services directly). Major packages only; their sub-components
are diagram 5. The web UI never imports Python code: the HTTP backend runs the command line as a subprocess
(ADR-009), so the CLI is the single authority. Every dependency drawn was read from the modules' `import`
statements. **Two known deviations**, shown and kept for FYP-2 rather than refactored a day before the freeze:
(a) Replay uses three helpers from the command-line interface (`runner/replay.py` imports `runner/cli.py`), and (b) Report
assembly uses the `DiagnosisRuns` type from Diagnosis (`eval/report.py` imports `runner/diagnose.py`). The CLI also
does some application work itself (assembling the report). **Changed since the Mid:** the Mid architecture was a
flat component diagram mixing built and planned parts (dynamic evidence, evidence store, repair modules); it is
replaced by layers with built parts only, and gains the web UI, replay, bundles, budget and policy.

| Layer | Package | Modules |
| --- | --- | --- |
| UI | Web UI · HTTP backend · Command-line interface | `ui/web/` · `ui/server.py` · `runner/cli.py`, `runner/__main__.py` |
| Application | Diagnosis · Replay · Bundle check | `runner/diagnose.py` · `runner/replay.py` · `eval/bundle.py` |
| Domain | Search · Minimisation · Deletion checks · Verification · Budget and policy · Outcome decision · Report assembly · Evidence extraction · Core test model | `runner/search.py`, `orders.py` · `minimise.py` · `deletion.py` · `verify.py` · `budget.py`, `policy.py` · `eval/outcome.py`, `stats.py` · `eval/report.py` · `evidence/extract.py` · `eval/baseline.py` |
| Technical services | Test execution · Recording · Workspace and integrity · Bundle storage · Schema validation | `runner/order_runner.py`, `harness/`, `discovery.py` · `recording.py` · `workspace.py`, `integrity.py` · `runner/bundle.py` · `eval/schema_validator.py` |
| External | Maven · JVM · javap | called by Test execution and Evidence extraction |

**Changed after the 4 Dec review (Form 5 review, Figure 5.2).** A legend marks the figure as selected dependencies;
the backend's direct calls are labelled: `verify_bundle` (UC2, UC3) and `validate_report` (UC2), from `ui/server.py`'s
imports (`from eval.bundle import verify_bundle`, `from eval.schema_validator import validate_report`). Caption says
"selected dependencies". Figure order: 5.2 now prints before 5.3 (checked in the built PDF). Printed 6.2 pt.

## 5. Component views (5a, 5b, 5c)

`diagrams/final/components_diagnosis.puml`, `components_report.puml`, `components_webui.puml` →
`figures/final/components_*.png`

**Text summary (alt text).** *5a:* the Diagnosis component (search, minimisation, deletion checks, verification,
policy) provides `diagnose` and requires `OrderRunner`, provided by a budgeted runner that requires `OrderRunner` from
a recording runner, which requires it from the JVM order runner, which builds and runs tests with Maven & JDK;
policy requires `rank_candidates` from evidence extraction. *5b:* the command-line interface requires `diagnose`,
`analyse_pair`/`report_fields`, `assemble_report` and `write_bundle`; report assembly requires `decide` and
`validate_report`; outcome decision requires `wilson_interval`; bundle check requires `read_bundle`, `decide` and
`validate_report`; evidence extraction reads class files with javap. *5c:* the web UI's source screen, target screen
and run state require the HTTP API provided by the HTTP backend, which requires `verify_bundle` and `validate_report`
and runs the command-line interface as a subprocess.

**Rationale.** UML component diagrams one level below the layers (the co-supervisor's "major components → sub-
components"), with provided (ball) and required (socket) interfaces named after the real functions. *5a* shows the
central design choice of the runner: every test run goes through one interface, `OrderRunner.run_ordered`, and the
budget ledger (ADR-014) and the execution record (ADR-013) are added as wrappers that provide and require the same
interface, so search, minimisation and deletion checks never know whether they are counted or recorded. *5b* shows
the command-line interface as the integrator that joins diagnosis, evidence and report (the "CLI does controller
work" deviation of diagram 4, made visible). *5c* shows ADR-009: the web UI reaches FlakeTrace only through the HTTP
API, and the backend never imports the diagnosis code; it runs the command line as a subprocess, so the CLI stays the
single authority. The Repair and Verify screens show only "not built" labels and are left out (the EvoSuite screen was removed on 2026-12-07). Only
selected collaborators are drawn (private helpers omitted). **Changed since the Mid:** no component-level views
existed; the budget and recording wrappers, bundles, replay's bundle check and the web UI are Iteration 2 work.

**HTTP API, by screen.**

| Required by | Endpoints |
| --- | --- |
| Run state | `GET /api/health`, `POST /api/diagnose`, `GET /api/jobs/{id}` |
| Target screen | `GET /api/reports` |
| Source screen | `GET /api/bundles`, `GET /api/bundles/{name}`, `GET /api/reports`, `GET /api/reports/{name}`, `POST /api/validate`, `POST /api/check-bundle` |

**Trace to code.** 5a `runner/diagnose.py` `diagnose`, `run_steps`; `search.py` `find_polluter`, `find_pair`;
`minimise.py` `ddmin`; `deletion.py` `check_deletions`; `verify.py` `repeat`; `policy.py`; `budget.py` `BudgetedRunner`;
`recording.py` `RecordingRunner`; `order_runner.py` `OrderRunner`; `eval/baseline.py` `OrderRunner` (Protocol);
`evidence/extract.py` `rank_candidates` · 5b `runner/cli.py`; `evidence/extract.py` `analyse_pair`, `report_fields`;
`eval/report.py` `assemble_report`; `eval/outcome.py` `decide`; `eval/stats.py` `wilson_interval`;
`eval/schema_validator.py` `validate_report`; `runner/bundle.py` `write_bundle`, `read_bundle`; `eval/bundle.py` ·
5c `ui/web/src/lib/api.ts`, `state.tsx`, `screens/Source.tsx`, `screens/Target.tsx`; `ui/server.py`.

**Changed after the 4 Dec review (Form 5 review, Figures 5.3–5.5).** 5a: `rank_candidates` labelled "ranked policy
only", with candidates in and the ranked order out, provided by evidence extraction through `EvidenceRanker`
(`runner/policy.py`, used by `run_steps` only when `policy == "ranked"`); the `OrderRunner` interface labelled
`run_ordered(order)` → outcome per test; runner chain folded vertically (6.8 pt). 5b: Replay added: it requires
`prepare_runner`, `check_deletions` and `repeat` from Diagnosis, `read_bundle`/`write_bundle`,
`analyse_pair`/`report_fields` and `assemble_report` (`runner/replay.py` imports); the CLI requires `replay`;
javap connector no longer crosses the schema and decision sockets (9.0 pt). 5c: app state split into live run state
(POST diagnose, GET jobs/{id}, `ui/web/src/state.tsx`) and the loaded report; the source screen's loads (GET reports,
report, bundles, bundle with verification; POST check-bundle, validate; `ui/web/src/screens/Source.tsx`) and the
backend reading `eval/reports` and `eval/bundles`; result screens (Diagnosis, Certificate, Export) read the loaded
report. Placeholder screens (Graph, Repair, Verify: `NotBuilt`) not drawn (6.0 pt).

## 6. `diagnose` design sequence diagrams (6a, 6b)

`diagrams/final/diagnose_sequence.puml` (6a), `diagnosis_steps.puml` (6b) → `figures/final/`

**Text summary (alt text).** *6a:* the Developer asks the CLI to diagnose a victim; the CLI calls Diagnosis
(detailed in 6b), analyses each polluter–victim pair for evidence, and asks Report assembly for the report; if it is
assembled, the CLI writes it next to the execution record, optionally writes a bundle, and exits 0; if the status
cannot be reported it exits 3. *6b:* Diagnosis copies and hashes the project, lists the test methods, ranks candidates
when the policy is `ranked`, then either reproduces the failure in order mode (original then shuffled orders, the
victim alone, a one-by-one polluter search, delta debugging when no single polluter suffices) or searches
`[candidate, victim]` pairs; a spent budget stops exploration with nothing blamed; it then removes each kept test and
re-runs (deletion checks), repeats the kept sequence, and checks the project is unchanged; the CLI then closes the
workspace, which deletes the copy in copy mode.
Every run goes through `OrderRunner`, which counts and records it.

**Rationale.** Larman's design interaction diagram, started by the actor (the co-supervisor's comment), with an
**interaction use** (`ref`) splitting the overview from the detail so each stays one abstraction level and readable.
Lifelines are the components of diagram 5; activation bars show which object is in control. The `break [budget
spent]` sits after exploration because the verification reserve (3n, ADR-014) keeps the deletion checks and final
repeats affordable. The early stops (victim fails alone, never reproduced) are decisions, shown in the activity
diagram (7), not here. **Changed since the Mid:** the Mid sequence had no actor, started at `cli.py`, had no budget,
pair mode, policy, deletion checks or workspace copy, and used file names as lifelines.

**Trace to code.** 6a `runner/cli.py` (`diagnose`, `analyse_pair` loop at line 225, `assemble_report` at 141,
`UnhandledStatus` → exit 3 at 142–147, `write_bundle` at 157) · 6b `runner/diagnose.py` `diagnose` (workspace copy,
integrity, `prepare_runner`), `run_steps` (budget, `BudgetedRunner`, pair mode), `_steps` (reproduce, shuffle, alone,
search, minimise), `check_deletions` (line 313), final `repeat` (line 329); `runner/policy.py` `choose_order` →
`rank_candidates`.

**Changed after the 4 Dec review (Form 5 review, Figures 5.6–5.7).** 6a now draws the workspace lifetime as the
code has it: the CLI opens the workspace, runs the diagnosis in it, extracts resource fields there only for
`POLLUTER_FOUND`, closes it (the copy is deleted), then assembles the report; the summary is printed before the
optional bundle, and a bundle-write failure exits 1 after the report is written; exit 3 is the separate defensive
`UnhandledStatus` guard (every status this build emits is handled). 6b: ranking moved after the mode-specific
candidate set exists; the snapshot comparison (diagnosis) is separate from cleanup (CLI); the re-check before ddmin,
the pair confirmation run and the early ends were added as `break`s inside a `run_steps` frame, so a break ends the
steps and the integrity comparison still follows (as in `diagnose()`); a `ref` points to the budget continuations
(5.8) and the deletion rounds (5.9). Printed size at text width: 6a 6.4 pt, 6b 6.0 pt.

**Trace to code (main @ 5121207).** 6a `runner/cli.py` `run_diagnose`: `with workspace(...)` l.130,
`_diagnose_in` → `resource_fields` only for `POLLUTER_FOUND` l.214, `assemble_report` l.141, `UnhandledStatus` → 3
l.142–147, `print(summary)` l.153, `BundleError` → 1 l.161; `runner/workspace.py` `workspace` (copy, `rmtree` on
exit). 6b `runner/diagnose.py` `diagnose`: `snapshot` l.390, `prepare_runner` l.391, `run_steps` l.420,
`integrity_of(compare(...))` l.423; `_steps` l.223 (alone match stop l.277, `order_search` after the candidate set
l.283, re-check l.292, `ddmin` l.295); `_pair_steps` l.186 (`order_search` l.194); `runner/search.py` `find_pair`
confirmation run l.68; `_certify` l.304 (`affordable_runs` l.318).

**Changed after the 5 Dec review (second review, FT021; Figure 5.6).** The copy deletion is drawn with its actual
condition instead of unconditionally: `opt [workspace = copy]` around "delete the temporary copy" (in-place mode
yields the project itself and deletes nothing, `runner/workspace.py` l.30–32); a note that `close()` also runs when
a step ends with an error (the `finally` at l.46); a nested `opt [deletion failed]` for the stderr warning that names
the copy left behind (l.48–50); and a `break [copy failed (WorkspaceError)]` → exit 1 after `open` (l.42–44;
`runner/cli.py` l.134–135). Extraction stays inside the workspace: `_diagnose_in` calls `resource_fields` before the
`with` block in `run_diagnose` (l.130) ends. Width 2,420 → 2,458 px, so printed about 6.3 pt (was 6.4).

## 7. Search activity diagram

`diagrams/final/search_activity.puml` → `figures/final/search_activity.png`

**Text summary (alt text).** After choosing the candidate order, order mode runs the original order and, if the
victim does not fail, shuffled orders; a failure never reproduced ends as NOT_REPRODUCED (or VICTIM_FAILS_ALONE if
the victim fails on its own). Once reproduced, the victim is run alone; failing alone ends as VICTIM_FAILS_ALONE.
Otherwise tests are tried one at a time and, with no single polluter, the order is shrunk by delta debugging. Pair
mode runs the victim alone, then `[candidate, victim]` pairs; no failing pair ends as NOT_REPRODUCED. A budget spent
during exploration ends as BUDGET_EXHAUSTED with nothing blamed. Otherwise each kept test is removed and re-run, the
sequence is repeated, and the run ends as POLLUTER_FOUND or INCONSISTENT.

**Rationale.** Larman's activity diagram: rounded actions, decisions and merges as diamonds, a guard on **every**
outgoing flow, and an activity final node per outcome. No partitions: Larman uses swimlanes where responsibility
passes between participants, and here every action is FlakeTrace's; which module does what is diagram 6b. A
budget can stop any exploration step; UML's interruptible region cannot be drawn in PlantUML, so it is one guarded
decision after exploration, matching the `BudgetExhausted` handler around search and shrinking. The five end states
are the runner's statuses; the verdict is decided from them in diagram 8. **Changed since the Mid:** decisions were
hexagons with text inside and several branches had no guard; pair mode, shuffled orders as a loop, the budget stop
and the deletion checks are Iteration 2 work.

**Trace to code.** `runner/diagnose.py` `run_steps` (search mode, policy), `_steps` (reproduce, shuffle loop, alone,
`find_polluter`, minimise, `BudgetExhausted`), `_pair_steps` (alone, `find_pair`), `_certify` (`check_deletions`,
`repeat`, `POLLUTER_FOUND` / `INCONSISTENT`).

**Changed after the 4 Dec review (Form 5 review, Figure 5.8; now Figures 5.8 and 5.9).** Added: the pair-mode
confirmation run; the order-mode alone stop only on a matching reference signature (other and infrastructure
failures go on to report assembly); the re-check gate before ddmin; the budget continuations (a cut before any
reference, a refused search/ddmin run, a pair scan cut); exploration exhaustion (no distinct shuffle left); partial
verification (fewer than n affordable verify runs); the zero-repeat fallback (no affordable run and nothing kept: the
one re-check run is the tally). Every end is labelled "runner status". Drawn whole it was 5,110 px tall (4.3 pt), so
the deletion rounds and verification became a called activity, **Certify** (Figure 5.9, `certify_activity.puml`), with
a "Deletion rounds" partition whose loop repeats after a `NOT_NEEDED` test is dropped. This adds one figure, so the
later Chapter 5 figures moved up by one number. Printed: 5.8 5.7 pt, 5.9 11.5 pt.

**Trace to code (main @ 5121207).** `runner/diagnose.py` `_steps` l.223 (reproduce; shuffles via `runner/orders.py`
`distinct_shuffles` / `search_orders`; `BudgetExhausted` cut; alone match stop l.277; re-check l.292; `ddmin` l.295),
`_pair_steps` l.186, `_certify` l.304 (`affordable_runs` l.318; 0 runs with polluters → `cut()` l.320; 0 runs, none
kept → the `minimise` re-check as the tally l.323); `runner/search.py` `find_pair` (confirmation l.68);
`runner/deletion.py` `check_deletions` l.40 (`NOT_RUN` for the rest of a round l.58; drop and next round l.71).

**Changed after the 5 Dec review (second review, FT004/FT007; Figures 5.8 and 5.9).** The review asked 5.9 to show
an immediate stop when a deletion check is refused. The code stops the **deletion rounds**, not the diagnosis:
`check_deletions` marks the refused check and the rest of its round `NOT_RUN` and returns at once (l.57–59), with
nothing dropped even if an earlier check of that round said `NOT_NEEDED`; `_certify` then still runs verification
(`runner/diagnose.py` l.316–333; the deletion check held back `n × (kept + 1)` invocations for it, l.315), and the
report becomes `CANDIDATE` with `DELETION_EVIDENCE_INCOMPLETE` and `BUDGET_EXHAUSTED` (`eval/report.py` l.218,
l.237–238; `eval/outcome.py` l.308–313). 5.9 now draws that exit as a guarded `break` out of the rounds with a note
on the outcome, and a guard on the other branch. Verification can still be short after a refusal (3n assumes a
two-test sequence; `runner/tests/test_diagnose.py` `test_short_verify_when_the_hold_back_cannot_be_paid`: 13 of 20).
5.8: the budget stop's guard names the re-check run too (`minimise` phase, l.291–299). **Every budget path checked:**
exploration refused before a reference (l.242, B3/B7) → alone → `BUDGET_EXHAUSTED` unless the victim fails alone;
the seconds limit applies only to exploration phases (`runner/budget.py` l.92–94); the alone runs are never refused
(`check_budget` l.95–109 requires the reserve 3n plus one start order and one pair, and exploration stops at limit −
3n, `budget.py` l.97); search/re-check/ddmin refused → `BUDGET_EXHAUSTED`, nothing blamed (l.297–299); pair scan or
its confirmation refused → `BUDGET_EXHAUSTED` (l.199–204); deletion refused (above); verify: 0 affordable with
polluters → `cut()` (l.320–322), 0 with none → the re-check is the tally (l.323–327), fewer than n → partial (l.330–331);
pair mode's verify always fits (the `AssertionError` at l.215–218 documents why). 5.9's width grew 1,319 → 1,710 px,
so it prints at about 8.9 pt (was 11.5); 5.8 unchanged in size.

## 8. Outcome decision activity diagram (two parts, connector A)

`diagrams/final/outcome_activity_1.puml`, `outcome_activity_2.puml` → `figures/final/outcome_activity_1.png`, `_2.png`

**Text summary (alt text).** *Part 1:* the decision reads the diagnosis runs and tallies and checks, in order:
source integrity, a consistent search, a budget that lasted until a reproducing sequence, an established reference
failure, the victim passing alone (same failure, different failure, crashes), and the sequence failing the same way;
the first check that fails ends as UNRESOLVED with its reason. Otherwise the flow continues at connector A. *Part
2:* the Wilson lower bound of the sequence tally is computed; each of four checks adds a reason (lower bound below
0.70, deletion evidence not complete, no static resource overlap, verification budget ran out); any reason gives
CANDIDATE with its reasons, none gives VERIFIED.

**Rationale.** ADR-010's decision table drawn as Larman's activity diagram. The code applies the table top to bottom
and the first match wins, so it becomes a chain of decisions, each with mutually exclusive guards (`[condition]` /
`[else]`), not one diamond with overlapping guards; the four CANDIDATE checks accumulate reasons, so each is its own
decision followed by a merge. The order is part of the meaning: a victim that fails alone is never blamed on a
polluter (FT003). The figure is one activity in two parts joined by **connector A**, Larman's notation for an activity
that does not fit one page: drawn whole it is 5,219 px tall and prints at about 4 pt; in two parts it prints at
about 6 and 12 pt. Reason codes appear; the long rationale sentences the code writes stay in the report. Thresholds
are the code defaults (lower bound 0.70 at 95 % confidence). **Changed since the Mid:** the Mid diagram used hexagon
decisions with text inside; INCONSISTENT_OUTCOMES, BUDGET_EXHAUSTED, VICTIM_FAILS_ALONE_DIFFERENTLY and the deletion
and budget CANDIDATE reasons are new (ADR-010, ADR-011, ADR-014, FT003, FT010).

**Trace to code.** `eval/outcome.py` `decide` (lines in order), constants `REASON_*`, `CANDIDATE_*`,
`DEFAULT_LOWER_BOUND_THRESHOLD = 0.70`, `DEFAULT_CONFIDENCE = 0.95`; `eval/stats.py` `wilson_interval`.

**Changed after the 4 Dec review (Form 5 review, Figures 7.1–7.2).** Part 1: "[reached]" replaced by the runner-status
predicates (`runner status = INCONSISTENT` / `= BUDGET_EXHAUSTED`); tally predicates written as in `decide()`
(`alone.matched >= 1`, `alone.other >= 1`, `alone.infra >= 1`, `sequence.matched = 0` then `.other` / `.infra`); the
no-reference branch names the pair-mode case "failure seen once, not confirmed". Part 2: the Wilson 95 % lower bound
against 0.70 (this build's default); the deletion decision in `assemble_report`'s order (any last-round check
INCONCLUSIVE → INCONCLUSIVE; no check, a NOT_RUN or fewer than 10 runs → INCOMPLETE; every last-round check NEEDED →
DELETION_VERIFIED, which satisfies S3); the verification-budget flag (`POLLUTER_FOUND` and `budget.exhausted`); a
legend: reasons accumulate, a static resource edge supports the report, the mechanism stays NOT_ASSESSED. Printed:
7.1 6.2 pt, 7.2 10.8 pt.

**Trace to code (main @ 5121207).** `eval/outcome.py` `decide` l.201: rows at l.218, 224, 232, 238, 259, 266, 274,
282–289; reasons at l.303, 305, 310, 312. `eval/report.py` `assemble_report`: `edge_found` l.170; deletion status
l.209–225; `verification_budget_exhausted` l.237.

## 9. Report data model (9a structure, 9b types)

`diagrams/final/report_data_model.puml` (9a), `report_types.puml` (9b) → `figures/final/`

**Text summary (alt text).** *9a:* a Report (schema version 3) names the victim, polluters, original and reduced
orders, the shared resource and code locations, how the failure was reproduced, the outcome and its reasons and
limitations; it holds two run tallies with intervals as attributes (reproduction, victim alone) and is composed of resource
edges, deletion checks (each with optional run counts as an attribute), an optional failure signature, the source-integrity result, and optional
assurance levels, budget account and order exploration. *9b:* the value types (test id, code location, candidate
count, run counts and run counts with an interval, and a shared resource that is a static field or a system property) and the enumerations the attributes use.

**Rationale.** Larman's design class diagram for the report contract (`eval/schema/report.schema.json`, v3): typed
attributes with multiplicities, navigable associations named by their JSON field, «datatype» for pure values (no identity of their own: test id, code location, candidate count, run counts and the
tally with an interval), shown as attribute types, not lines (Larman: relate classes by association, but data-type
values are attributes), «enumeration» for the closed value sets, and generalization for
the schema's `oneOf` choices (shared resource; run counts with and without an interval). Composition is used for
every nested object because a nested JSON object exists only inside its report document, Larman's bound-lifetime
rule. Split into structure (9a) and types (9b) because together they printed at about 5.8 pt. Report is drawn on top with
every part below it (M2's request in the final review), about 7.9 pt; 9b about 6.0 pt. Every attribute is marked `+`:
these are public report fields, and Larman reads an unmarked attribute as private. Enumerations already drawn elsewhere, or long, show their name only; their values are below. **Changed since
the Mid:** schema v2 had no `deletion_checks`, `reproduced_by`, `budget`, `order_exploration` or `assurance`; the Mid
model also used aggregation, which is gone. The assurance deletion level is a different type from a deletion check's
status (found by checking the schema while drawing).

**Enumeration values.**

| Enumeration | Values |
| --- | --- |
| UnresolvedReason | SOURCE_INTEGRITY_FAILED, INCONSISTENT_OUTCOMES, BUDGET_EXHAUSTED, INFRASTRUCTURE_FAILURE, NOT_REPRODUCED, VICTIM_FAILS_ALONE, VICTIM_FAILS_ALONE_DIFFERENTLY, SIGNATURE_MISMATCH |
| CandidateReason | BELOW_REPLAY_THRESHOLD, DELETION_EVIDENCE_INCOMPLETE, DELETION_EVIDENCE_INCONCLUSIVE, NO_SUPPORTED_RESOURCE_EVIDENCE, BUDGET_EXHAUSTED |
| DeletionSource | deletion-run, alone-check |
| DeletionAssurance | DELETION_VERIFIED, INCONCLUSIVE, INCOMPLETE, NOT_APPLICABLE, NOT_YET_CHECKED |
| Established | ESTABLISHED, NOT_ESTABLISHED |
| ResourceLevel | NONE, STATIC_OVERLAP, MECHANISM_CONFIRMED |
| Mechanism | NOT_ASSESSED, CONFIRMED, NOT_CONFIRMED |
| Phase (keys of `budget.spent`) | reproduce, shuffle, alone, search, minimise, deletion, verify |

**Trace to code.** `eval/schema/report.schema.json` (`properties`, `$defs`: `testIdentifier`, `codeLocation`,
`runTallyWithInterval`, `sharedResource`, `resourceEdge`, `deletionCheck`, `failureSignature`, `orderExploration`,
`budgetAccount`, `assurance`); `eval/report.py` `assemble_report`.

**Changed after the 4 Dec review (Form 5 review, Figures 5.12–5.13; numbers after the new Figure 5.9).** 9a:
multiplicities aligned with v3: `failure_signature` required, value may be null; `resource_edges` and
`deletion_checks` required arrays that may be empty; `DeletionCheck.runs` required, null exactly when status is
`NOT_RUN` (`runner/deletion.py` l.58); `assurance`, `budget`, `order_exploration`, `ResourceEdge.depth` and
`FailureSignature.message` are optional keys; a legend separates missing key / null value / empty list. 9b: every
enumeration lists its values; reserved values (in the schema, never emitted by `eval/report.py`) are marked (r):
`ResourceLevel.MECHANISM_CONFIRMED`, `Mechanism.CONFIRMED` / `NOT_CONFIRMED` (`report.py` emits only `NONE` /
`STATIC_OVERLAP` and `NOT_ASSESSED`), `DeletionAssurance.NOT_APPLICABLE` (`report.py` uses `NOT_YET_CHECKED`); Phase
lists the code's eight phases (`runner/budget.py` `PHASES`, including `pair`). Enumerations stacked in columns, base
font 14: printed 9a 6.9 pt, 9b 9.4 pt.

**Trace (main @ 5121207).** `eval/schema/report.schema.json` (`required`, `properties`, `$defs`); `eval/report.py`
`assemble_report` (assurance l.460–468).

## 10. Data flow diagrams (context, level 1, level 2 of process 1)

`diagrams/final/dfd_context.puml`, `dfd_level1.puml`, `dfd_level2_diagnose.puml` → `figures/final/dfd_*.png`

**Text summary (alt text).** *Context:* FlakeTrace receives a project, victim and options from the Developer, a
bundle and checkout from a Reviewer, and source and tests from the target project; it sends build and run requests
to Maven & JDK and receives test outcomes and bytecode listings; it returns a report, verdict and bundle to the
Developer and a check result or comparison to the Reviewer. *Level 1:* six processes (diagnose, extract resource
evidence, assemble report and decide, package bundle, check bundle, replay bundle) and four stores (execution records,
reports, evidence bundles, project copy). *Level 2:* "Diagnose" opened into eight sub-processes: prepare workspace and
discover tests, reproduce the failure, check the victim alone, search for polluters, shrink, check each kept test by
removal, repeat the kept sequence, and run test orders, which alone talks to Maven & JDK, the execution records and
the budget ledger.

**Rationale.** Requested by the co-supervisor and listed in the handbook's Table 1a. DFDs are not UML and not in
Larman (an object-oriented text), so the notation is stated: **Yourdon/DeMarco** — processes as numbered circles,
external entities as rectangles, data stores as two parallel lines with an ID, every flow labelled with its data.
Request/reply pairs are drawn as Yourdon **dialogue flows** (one two-headed arrow labelled with both data names).
Levels balance: the external flows of the context diagram reappear at level 1, and process 1's flows at level 2
(neighbouring processes 2 and 3 drawn dashed as off-page context). D5 (budget ledger) is local to process 1, so it
first appears at level 2. Only process 1 has a level 2; the others each do one thing, and the control flow inside
process 1 is also diagram 7. Two errors in the first level-1 sketch were corrected while checking the DFD rules: a
flow from the target project straight into a store (entities may not write to stores; it now passes through process
1), and the missing candidate-ranking flow from process 2 to 1 (`--policy ranked`), without which level 2 would not
balance. Drawn as Graphviz DOT inside PlantUML because PlantUML has no DFD shapes. **Changed since the Mid:** the
Mid "evidence data flow" was an activity diagram; there was no DFD.

**Trace to code.** 1 `runner/diagnose.py` (1.1 workspace copy, `prepare_runner`; 1.2 `reproduce`, shuffles,
`find_pair`; 1.3 `repeat` alone; 1.4 `find_polluter`; 1.5 `ddmin`; 1.6 `check_deletions`; 1.7 `repeat`; 1.8
`BudgetedRunner` → `RecordingRunner` → `OrderRunner`) · 2 `evidence/extract.py` (`analyse_pair`, `rank_candidates`,
`javap`) · 3 `eval/report.py`, `eval/outcome.py` · 4 `runner/bundle.py` `write_bundle` · 5 `eval/bundle.py` ·
6 `runner/replay.py` · D1 `runner/recording.py` · D2 `*.report.json` · D3 `eval/bundles/` · D4 `runner/workspace.py`
· D5 `runner/budget.py`.

**Changed after the 4 Dec review (Form 5 review, Figures 5.14–5.16).** Context: reviewer inputs and outputs now
include the report/bundle review (report or bundle name in; report view and verification result out); toolchain
requests and replies drawn as separate flows. Level 1: process 7 "Review evidence" (UC2: `ui/server.py`
`list_reports`, `get_report`, `open_bundle`, `check_bundle`) reads D2 and D3 and takes process 5's verification
result; the developer receives the report and verdict summary from process 3; D2 is the stored report files, D3 the
bundles, each with its own copy of a report and a record; replay writes its replay bundle to D3; toolchain flows split
by direction. Level 2: titled order mode (pair mode replaces 1.2–1.5); boundary balanced with process 1: the
classpath request and reply at 1.1 (tests compiled in the copy, `prepare_runner`), compiled tests from D4 to 1.8, flows
to process 3 from where each value is produced (integrity 1.1, alone tally 1.3, deletion checks 1.6, sequence tally
and status 1.7, budget account 1.8); D5 labelled internal to process 1 with the limits in (1.1) and the account out.
Printed: context 7.0 pt, level 1 6.1 pt, level 2 5.9 pt.

**Changed after the 5 Dec review (second review; Figure 5.16).** "Pair mode replaces 1.2–1.5" above was wrong: pair
mode runs 1.3 first and ends as `VICTIM_FAILS_ALONE` if the victim fails alone (`runner/diagnose.py` `_pair_steps`
l.189–193); only then does one pair scan replace 1.2, 1.4 and 1.5 (l.194–198, confirmation in `runner/search.py`
`find_pair`); 1.6 and 1.7 are shared through `_certify` (l.219). The level-2 note now says so; flows unchanged.

## 11. Deployment diagram

`diagrams/final/deployment.puml` → `figures/final/deployment.png`

**Text summary (alt text).** On the developer's machine, a web browser talks HTTP to the Vite dev server (Node.js),
which serves the web UI and proxies `/api` to the HTTP backend on 127.0.0.1:8765 (Python); the backend runs the
runner as a subprocess, and the runner starts one fresh JVM per test order (JDK 8+ and Maven, with the test harness)
and reads and writes the project copy, records and bundles. Alternatively the same runner runs inside the pinned
Docker container `flaketrace:w27` (Maven 3.9.9, Temurin JDK 8, Python 3) on the machine's Docker Engine, sharing only
the bundles folder by bind mount. The machine pushes to the GitHub repository over HTTPS; a push triggers the CI jobs
on GitHub Actions.

**Rationale.** Required by the handbook (Table 1a, Maintenance phase: "Deployment Diagram"). Larman's deployment
notation: nodes as 3-D boxes, «device» for hardware, «executionEnvironment» for software that hosts software (browser,
Node.js, Python, JDK, Docker Engine, container, GitHub Actions), artifacts inside the nodes they are deployed on, and
communication paths between nodes labelled with their protocol; the backend running the runner is an artifact
dependency «subprocess». The container is nested inside Docker Engine inside the developer machine because an
execution environment must sit on a device, and it ran on members' laptops (W27: built by M3, run by M1 on Docker
Desktop/WSL2). The native path and the container path are **alternatives**, not used together; the container's point
is its own pinned toolchain, independent of the host JDK. CI runs FlakeTrace's own tests, not user diagnoses. Only
built configurations are drawn: no hosted server and no hardened sandbox (FYP-2). **Changed since the Mid:** the Mid
report had no deployment diagram; the web UI, the Docker image and the extra CI jobs are Iteration 2 work.

**Trace to code.** `ui/web/vite.config.*` (port 5174, `/api` proxy to 127.0.0.1:8765) · `ui/server.py` (`HOST`,
`PORT = 8765`, subprocess) · `ui/start.cmd` · `runner/order_runner.py` (Maven, `java` subprocesses) ·
`evidence/extract.py` (`javap`) · `Dockerfile` (base image, Python, entry point) · `.github/workflows/ci.yml`
(jobs, JDK 8, Python 3.11, Node 22), `report.yml`.

**Changed after the 4 Dec review (Form 5 review, deployment; now Figure 5.10).** GitHub Actions split into the CI
workflow (`ci.yml`: python-eval Python 3.11; fixture-build JDK 8, Maven; runner JDK 8, Maven, Python 3.11; evidence
JDK 8, Python 3.11; ui JDK 8, Python 3.11, Node 22) and the separate report workflow (`report.yml`: build-report,
Python 3.11, `xu-cheng/latex-action`, uploads the PDF artifact; triggered by changes under `mid-eval-report/`). The
container labelled "for reproduction, trusted projects only" (ADR-012 §5). No product deployment drawn: FlakeTrace is
not deployed to a server. GitHub placed below the machine (hidden link) so it prints at 9.4 pt.

## 12. Gantt, plan vs actual

`scripts/gantt.py` → `figures/final/gantt.png` (matplotlib; the Mid figure stays in `figures/mid/m2/`)

**Text summary (alt text).** Eighteen proposal features in four iterations (Aug 2026 – Jun 2027), each with its
planned window as a coloured bar (by owner) and, below it, a black bar from the first to the last merge on `main`
that built it, plus its status on 2 December. Iteration 1's five features are built, three partly (no threat model; no
security sandbox; the random baseline run only on fixtures F1-F4, the five idoft cases never run). In Iteration 2, failure signatures and deletion minimisation are done, search and the statistics
are partial, dynamic resource collection moved to FYP-2. In Iteration 3, the fixtures and bundle and the CLI, CI and
web UI were built early, the non-perturbation check is partial, and the resource graph, certificate path and repair
verification are not started. In Iteration 4, end-to-end runs exist on the fixtures and FJ-03; user acceptance and
the final deployment are planned. A solid line marks 2 December; a dotted line the Final, 9–10 December.

**Rationale.** A Gantt chart is not a UML diagram (Larman plans by iterations and timeboxes), so it is drawn as a
data chart: the skills compared (plantuml `@startgantt`, documd-visuals, excalidraw, draw.io) cannot show a planned
and an actual bar per row with a status column, while the script keeps every date in one table traceable to `git
log`. Rows are the **code features** of the proposal Gantt, all four iterations kept, including the planned ones
(M2's decision); two rows were re-planned by the team (failure signatures into Iteration 2, the resource graph into
Iteration 3). Actual is a first-to-last-merge bar (the usual baseline-vs-actual form) because most features were
built across several PRs. Status words follow the claims ledger ("no security sandbox"; "source hashes", not "never
modified"). **Changed since the Mid:** status date 12 Oct → 2 Dec; diamonds → actual bars; the two team-phase rows
dropped (not features); larger text (6.1 pt printed).

**Trace to code.** `runner/integrity.py` (source hashes, #11) · `runner/workspace.py` (project copy, #104) ·
`runner/policy.py`, `budget.py` (#132, #136) · pair mode (#160) · `runner/deletion.py` (#121) · `eval/baseline.py`
`RunTally` (#103) · `runner/bundle.py`, `replay.py` (#142, #143) · `Dockerfile` (#153) · `ui/` (#99) · `eval/stats.py`,
`eval/tools/fj03_rank_compare.py` (#150). Benchmark: `eval/benchmark/manifest.json` (14 cases; #1, #106), `eval/baseline.py`
and `eval/reports/baseline_results.json` (F1-F4, #54); `eval/README.md` lists the idoft cases as not yet run. Not in the code: sandbox, dynamic collection, resource graph, certificate,
repair verification, a threat-model document. FYP-2 items: `docs/10-Final1/iteration-2-plan.md` "After the Final".

**Changed after the 4 Dec review (Form 5 review, Figure 3.1, and the historical figures).** Gantt: the "CLI / CI
integration, container security" row was "Done early" although container security hardening is FYP-2; it now reads
"Partial: CLI, CI, web UI, container done early (#26, #99, #153); security hardening FYP-2". The caption and Chapter 3
text say the bars and status are a 2 December snapshot (no later merge drawn) while the text describes 4 December,
and name the two labels corrected on 4 December (benchmark row, this row). Historical figures: 5.11 (proposal block
diagram) carries a "PROPOSAL BASELINE" label above the image and a caption naming its unbuilt parts, with Table 5.4
unchanged; A.1 (proposal Gantt) captioned as the historical baseline, original dates and legend kept; D.1 (branch
protection) captioned with its capture date (12 Oct 2026), the four required checks it shows (evidence, python-eval,
runner, fixture-build) and the unchecked "Require deployments to succeed". Chapter 6's "UC1–UC7" now names the Mid
report's IDs (tag `mid-eval-v1`) and maps them to the current UC1.

## Final review (2026-12-02)

All 12 diagrams were reviewed against Larman (who overrides), the co-supervisor's comments, the handbook, and the
uml-and-software-architecture-visualization and plantuml skills' checks. Changes made:

| Diagram | Finding | Change |
| --- | --- | --- |
| 9a, 9b data model | No visibility shown: in Larman's DCD convention an attribute without a mark reads as private, but these are public report fields (JSON keys, dataclass fields) | `+` on every attribute, printed as text (`classAttributeIconSize 0`); enumeration values unmarked |
| 6a, 6b design sequence | 6b began with an activation and no incoming message; titles instead of UML frames | Frames `sd diagnose` and `sd Diagnosis steps`; 6b has a found message `diagnose(...)` in and returns `runs`, matching 6a's `ref` |
| 5a, 5b components | «secondary» is an actor stereotype, used on components | «external» on Maven & JDK and javap |
| 3 domain model | Prints at 5.4 pt on a portrait page (below the 6 pt rule); a larger font broke the approved layout | Unchanged; **placed on a landscape page in the report** (about 7.8 pt) |
| 4 logical architecture | Curved dependency lines overlapped (M2); 5.6 pt portrait | Right-angle lines; the two upward dependencies marked (a) and (b), explained in the text; the "runs as subprocess" label dropped (shown in diagram 11); 6.5 pt portrait |
| 9a data model | Report on the left with nine links fanning out (M2: put Report on top); two parallel links overprinted their role names | Report on top; the two pure-value types become typed attributes and move to 9b (Larman's data-type rule); 7.9 pt |
| 1 use cases | UC5's «extend» named no extension point in UC1 | UC1 shows the extension point "bundle requested" (`--bundle`) |

Checked and unchanged: no aggregation; each composition justified; the domain model has no visibility, types or
methods (Larman: conceptual classes); every SSD and design sequence starts from the actor or a found message; every
activity decision is a diamond with guards; the DFDs have no entity-to-store flows; all other figures print at 6 pt
or more on a portrait page.
