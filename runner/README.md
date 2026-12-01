# runner/ — bounded search and verification (Member 2)

**Owner:** Member 2 · **State (2026-10-11):** W6, W7, W9, W10 and W14 complete and merged (PRs #10, #11, #26,
#35/#40, #49). `py -m runner diagnose` runs all seven fixture cases end to end (F1–F4 `VERIFIED`, N1/N2
`VICTIM_FAILS_ALONE`, N3 `NOT_REPRODUCED`); 144 runner tests pass locally (JDK 21) and in CI (JDK 8).

Implements the `OrderRunner` interface in [`eval/baseline.py`](../eval/baseline.py) and
everything built on it. Contract: [docs/contracts/interfaces.md](../docs/contracts/interfaces.md).
Design: [ADR-003](../docs/03-Design/decisions/ADR-003-order-runner-junitcore-harness.md).

## Order runner (W6)

```python
from runner.order_runner import OrderRunner, maven_test_classpath
from eval.baseline import TestIdentifier

runner = OrderRunner(maven_test_classpath("fixtures/od-fixture"), working_dir="fixtures/od-fixture")
results = runner.run_ordered([
    TestIdentifier("odfixture.ConfigPolluterTest", "pollute"),
    TestIdentifier("odfixture.ConfigVictimTest", "expectsDefaultMode"),
])   # {TestIdentifier: RunOutcome(passed, failure_signature)}
```

- `maven_test_classpath(project)` runs `mvn test-compile dependency:build-classpath` on the
  target project and returns `target/test-classes`, `target/classes` and the project's own jars.
  No dependency is added; only the git-ignored `target/` is written.
- `OrderRunner` compiles `harness/FtHarness.java` once into a temp directory, with `-proc:none` so an
  annotation processor on the project's classpath is never run (fastjson's old Lombok crashes javac on
  JDK 9+; found on the real case, A3). Pass the project
  directory as `working_dir` so tests using relative paths behave as under Maven. Each
  `run_ordered` call starts **one fresh JVM** that runs the tests **in exactly the given order**
  with JUnit's `JUnitCore` + `Request.method`.
- A failed test carries `FailureSignature(exception_type, stack_trace, message)`. `stack_trace`
  is the frames from the throw point down to the test, cut at the first JUnit-runner/reflection/
  harness frame, so an assertion failure gets the same signature on JDK 8 and JDK 21 (a JDK-internal
  frame *above* the cut keeps JDK-specific line numbers — compare signatures within one JDK). `message` is the first line with
  numbers, hex ids, paths and timestamps masked.

### Harness protocol

`java FtHarness <result-file> [--lifecycle per-method|class-grouped]` with the classpath in
`CLASSPATH`; stdin: one `Class#method` per line. `per-method` (default) runs each test as its own
JUnit request; `class-grouped` runs each run of consecutive same-class tests as one request,
filtered and sorted to the given order, so `@BeforeClass`/`@AfterClass` run once per block as under
Surefire (W22, ADR-012 §2). Only classes on JUnit's default JUnit 4 runner are grouped; JUnit 3,
`@RunWith` and `suite()` classes stay one request per test. A failing `@BeforeClass` is reported
as that failure for every test of the block. Result file, one line per test (tabs/newlines/backslashes escaped):

```
index<TAB>Class#method<TAB>PASS|FAIL|SKIP<TAB>exceptionClass<TAB>message<TAB>frame|frame|…
```

### Run the tests

Prerequisites: JDK 8+ (`java`, `javac`) and Maven on `PATH`. From the repo root:

```bash
py -m unittest -v runner.tests.test_order_runner        # Windows
python3 -m unittest -v runner.tests.test_order_runner   # Linux / WSL / CI
```

Without `java`/`javac`/`mvn` the real-JVM tests are skipped with a reason, unless
`FLAKETRACE_REQUIRE_JVM` is set (CI), in which case they fail.

### Portability

Processes are launched with argument lists (no shell), so paths with spaces work. The classpath
is joined with the running Python's `os.pathsep` and passed through `CLASSPATH`, avoiding
Windows' command-line length limit. Windows Python + Windows Java (Git Bash, PowerShell) and
Linux Python + Linux Java (WSL, CI) are supported; an MSYS/Cygwin Python driving a Windows JDK is
not.

### Every test is always reported

| Situation | Result for the affected tests |
| --- | --- |
| JVM exceeds `timeout_s` (default 120 s) | FAIL, `flaketrace.Timeout` |
| JVM exits before reporting a test (crash, `System.exit`) | FAIL, `flaketrace.JvmCrash` (exit code in the message) |
| Class or method not found | FAIL with the JVM's/JUnit's exception (`ClassNotFoundException`, `java.lang.Exception: No tests found matching …`) |
| `@Ignore` or failed `Assume` | FAIL, `flaketrace.NotExecuted` — a skip must never count as a pass |
| Same test twice in one order | `ValueError` before any JVM starts |
| Empty order | `{}`, no JVM started |

### Known limitations

- The default `class-grouped` mode runs class-level setup once per run of same-class JUnit 4 tests,
  as Maven Surefire does; it became the default after Member 1's lifecycle-control run matched
  Surefire (PR #108, ADR-012 §3). In `per-method` (the Mid behaviour) each method is its own JUnit
  `Request`, so `@BeforeClass`/`@AfterClass` run once per method — measured by the control
  (`resources/lifecycle-control/`). The **reset control** (`resources/reset-control/`, FT021) shows what a fresh
  JVM per order resets — static fields and system properties — and what it does not — files in the temp folder and
  in the working directory, even under `--workspace copy` — with real runs (`TestResetControl`; table in
  `docs/04-Implementation/sandbox-runner.md`). JUnit 3, `@RunWith` and `suite()` classes run one test per
  request in both modes. In `class-grouped`, an `@AfterClass` failure is not charged to any test
  (as under Surefire).
- JUnit 4, and JUnit 3 `TestCase` classes through JUnit's own JUnit38 adapter (tested with
  `resources/LegacyJUnit3Test.java`). JUnit 5 is not supported.
- Only the top-level exception is part of the signature; a wrapped cause is not compared.

## Diagnosis runs (W7)

Design: [ADR-004](../docs/03-Design/decisions/ADR-004-w7-diagnosis-runs.md). Modules land one by
one; each has its own tests in `runner/tests/`.

| Module | Job | State |
| --- | --- | --- |
| `integrity.py` | `snapshot(project)` hashes every file (SHA-256) except top-level `target/` and `.git/`; `compare(before, after)` → `SourceIntegrity(passed, details)` naming changed/added/removed files; `integrity_of(copy, original)` combines both checks when the diagnosis ran on a copy (W22) | done |
| `workspace.py` | `workspace(project, mode)`: `in-place` yields the project; `copy` yields a temporary copy (top-level `target/` and `.git/` left out) and deletes it afterwards, also on error (W22, ADR-012 §4) | done |
| `recording.py` | `RecordingRunner(runner, path, header)` wraps any runner; set `.step` before a phase; every JVM run is appended as one JSON line (step, order, outcomes with signatures, start, seconds) — line 1 is the header: victim, n, project, `java_version`, `started`, and (panel action A7) `project_commit`, `project_dirty` (uncommitted changes) and `os` from `diagnose.environment()`; commit/dirty are `null` when the project is not in a git repository. Since W22 (ADR-012 §6) the header also has `tool_commit`/`tool_dirty` (FlakeTrace's own checkout), `maven_version`, `python_version`, `jvm` (`java.version`, `timezone`, `locale`, `file.encoding`, `junit.version`, asked of the test JVM by `FtHarness --env`; `null` if that probe fails), `lifecycle` (`per-method`), `workspace` (`in-place`), `container_image` (`null`) and `command` (the CLI's arguments; `null` from Python). Records go to `flaketrace-records/` (git-ignored) | done |
| `discovery.py` | `discover_order(runner, target/test-classes, selection)` (`selection` required — `project_selection(effective_pom_file)`): the classes the project's **own** Surefire `includes`/`excludes` select — read from its effective POM (`help:effective-pom`, written by the same Maven call that builds the classpath) — or Surefire's defaults (`Test*`, `*Test`, `*Tests`, `*TestCase`, no `$`) when the project sets none; settings that would change the suite are refused, not ignored — `test`, `includesFile`, `excludesFile`, `groups`, `excludedGroups`, `testClassesDirectory`, `dependenciesToScan`, `skip`/`skipTests`=true, a second test execution, `%regex[…]`, `#` method filters, unresolved `${…}`, and patterns Surefire 2.x and 3.x read differently (ending `.*` or starting `/`), a multi-module reactor POM (A1, needed for fastjson's `**/bvt/**/*.java`); only `build/plugins` is read, never `pluginManagement`; sorted by full name; methods from JUnit via `java FtHarness --list <file>` (stdin: class names; file: `Class#method` lines). Surefire's default `runOrder` is `filesystem` — pass an explicit order for such projects | done |
| `search.py`, `verify.py` | `reproduce` — run the original order until the victim fails; that failure is the reference signature (a `flaketrace.*` crash/timeout/skip never is; the prefix is `SYNTHETIC_PREFIX` in `eval/baseline.py`, next to ADR-010's `classify`, `RunTally` and `tally`). `find_polluter` — `[candidate, victim]` once per earlier test, `priority` first; first match wins. `repeat` — n runs → a `RunTally` of the victim's outcomes: passed, matched, other, infra (W18, ADR-010) | done |
| `search.py` `find_pair` | W35 (ADR-016 revised, Interface 9): pair mode's scan. `[candidate, victim]` once per candidate; a real failure is re-run once and adopted only if it fails again with a matching signature; a crash is never re-run or adopted. Fills a caller's `firsts` list as it goes, so a budget cut still knows how many pairs ran | done (W35 runner half) |
| `minimise.py` | `ddmin(runner, prefix, victim, reference)` → a reduced subset of the tests before the victim and the runs used; only the reference failure counts, each subset runs at most once, so the result is not deletion-verified (W10, ADR-007; FT004) | done |
| `deletion.py` | W20 (ADR-011, Interface 4): `check_deletions(runner, polluters, victim, reference, m, alone_tally)` → (`DeletionCheck` list, final polluters). Each kept test is left out and the rest plus the victim run `m` (= `n`) times; `NEEDED` if the victim passed every run, `NOT_NEEDED` if the failure still reproduces (Wilson lower bound ≥ 0.70, M3's threshold), else `INCONCLUSIVE`. A `NOT_NEEDED` test is dropped (the first only) and the checks restart; one kept test reuses the alone tally (`alone-check`, no runs). Recorded as step `deletion`, each run line naming the `removed` test and its `round` (ADR-011, for ADR-013's recount) | done (W20 runner half) |
| `budget.py` | W24 (ADR-014, Interface 6): `BudgetedRunner(runner, Budget(limit_invocations, limit_seconds), n, victim)` wraps every run and counts it in test-method invocations (`len(order)`) per phase. A reserve of `3 × n` is kept for verification: exploration (`reproduce`, `shuffle`, `search`, `minimise`) may spend only `limit − 3n`, and a run that would cross that is not started (`BudgetExhausted`). A seconds limit stops exploration only. An `INCONSISTENT` result stays `INCONSISTENT` under a limit: if not one run of the full order fits, its tally is the one full-order re-check it already ran. Deletion checks and the final sequence check ask first (`affords`, `affordable_runs`): a check runs in full or is `NOT_RUN`. A refused run writes a `budget-stop` record line and no `run` line, so the totals recount from the record. `account()` → `BudgetAccount` | done (W24 runner half) |
| `policy.py` | W25 (ADR-014 §4–§6, Interface 7): `choose_order(policy, candidates, ...)` orders the single-polluter search once per diagnosis — `original` (unchanged), `random` (`random.Random(--seed)` shuffle) or `ranked` (M1's `rank_candidates` through `EvidenceRanker`, one `AnalysisCache`). `ranked` deepens one level at a time only while no candidate has an edge, an analysis hit `DEPTH_LIMIT`, depth < 5, and (with a seconds limit) analysis used under 20% of it; an unanalysable victim falls back to the original order with a note. The order goes into `find_polluter`'s `priority`; every step after the candidate order is the same for all policies. When several earlier tests each pollute the victim on their own, the first one found — and so the blamed test — can differ by policy. A ranker that returns a different set, or a project without compiled classes, falls back to the original order with a note. `priority` cannot be combined with `ranked` or `random`. One `ranking` record line before the first search run. `in_package` is `--scope package` | done (W25 runner half) |
| `bundle.py` | W23 (ADR-013, Interface 8): `write_bundle` writes one diagnosis as five files — `report.json` (record reference `record.jsonl`), `record.jsonl`, `replay.md`, `environment.txt`, `manifest.json` (every field from the record header; SHA-256 of the other four) — with the project, records and home paths and the user name (as a path component) redacted; a bundle that still holds the home path is refused, and an existing folder is never overwritten. `read_bundle` checks every checksum first. `replay.md`'s two commands run as written from the FlakeTrace folder in cmd or a shell: the bundle's path quoted (the output folder as given if relative, else `eval/bundles`), any FlakeTrace with `eval/bundle.py`, and `--project` from the subject (`fixtures/od-fixture`, or `"CHECKOUT/<module>"` with the clone named); no `<`/`>` in a command (M1's W23 reproduction, 2026-11-22). For an outside subject it also gives the two `git` commands that make `CHECKOUT` at the subject commit, writes `CHECKOUT` (not `CHECKOUT/.`) at the clone's root, names the JDK major version the record was made on (with PATH and `JAVA_HOME`), and asks for Python 3.11+ (`py -3.11` on Windows) — M1's W36 repeat, #197; W41b. Bundles already committed keep their bytes | done (W23, M2's half) |
| `replay.py` | W23 (Interface 8 R1–R7): `replay(bundle, project, …)` re-checks a bundle that blames polluters on a checkout — the victim alone, the deletion checks, the kept sequence, with the recorded `n` and lifecycle, no search, no budget — writes a `kind: "replay"` bundle and compares: the verdict is the same only if outcome, reasons and polluters all match; counts and environment differences are shown, not judged A pair-mode bundle replays as pair mode: `search_mode` and `reproduced_by` both come from the checksummed record header (`"pairs"` → `"pair"`, else `"order"`; a replayable report blames polluters, which each mode does only one way); a report whose `reproduced_by` disagrees is refused, exit 2, like `n` and `lifecycle` (R2); a victim that now fails alone is `"order"` (W35 follow-ups). The OS row compares only the Windows build (Python 3.11 names Windows 11 "Windows-10") and, when the names differ, says so on the next line (M1's W36 repeat, #197) Works on schema v2 and v3 bundles: replayed for real on F1 (v2) and FJ-03 W39 seed 1 (v3), both `same`; an unresolved report is refused on either version (W36, 2026-11-27) | done (W23, M2's half) |
| `orders.py` | When the starting order never fails for real: up to 31 distinct valid shuffled orders (classes shuffled, then methods within each class; never interleaved), one run each, seeds recorded; the first real failure becomes the failing order (ADR-008) | done |
| `diagnose.py` | `diagnose(project, victim, n=20)` → `DiagnosisRuns` (the `alone_tally` / `sequence_tally` of ADR-010 — the five old count fields went in A4, 2026-11-20 — no verdict; the older count fields are filled from the tallies until M3's W19 reads them); `run_steps(runner, order, victim, n)` is the same logic on any runner | done |

```python
from pathlib import Path
from eval.baseline import TestIdentifier
from runner.diagnose import diagnose

runs = diagnose(Path("fixtures/od-fixture"),
                TestIdentifier("odfixture.ConfigVictimTest", "expectsDefaultMode"), n=20)
runs.status, runs.polluters, runs.sequence_tally, runs.alone_tally   # RunTally(n, passed, matched, other, infra)
runs.deletion_checks   # [DeletionCheck(removed, runs, status, source, round)] -- W20, [] unless POLLUTER_FOUND
runs.budget           # BudgetAccount: spent per phase, launches, exhausted, candidates tried -- W24
runs.search           # SearchPolicy: policy, scope, seed, depths, candidates_with_evidence, note -- W25
runs.search_mode, runs.reproduced_by, runs.pairs_tried, runs.scope_size   # "order"|"pairs", "order"|"pair"|None -- W35
runs.source_integrity.passed, runs.execution_record   # flaketrace-records/<time>-<victim>.jsonl
```

| `status` | Meaning | `sequence` that was repeated |
| --- | --- | --- |
| `POLLUTER_FOUND` | one earlier test makes the victim fail with the reference signature — or, when none does alone, `ddmin` reduced the earlier tests to a set that does (F3), with single trials | `polluters + [victim]` |
| `VICTIM_FAILS_ALONE` | the victim reproduced its failure with nothing before it — no polluter is blamed | `[victim]` (counts = alone counts) |
| `INCONSISTENT` (called `NO_SINGLE_POLLUTER` before W18; the alias was removed in A4) | a failure was seen (in the starting order or once in a shuffled order) but did not come back: no single earlier test reproduces it and the full order did not fail again (likely flaky; also a victim first in the order) — no test is blamed | the failing order |
| `BUDGET_EXHAUSTED` | W24: the budget stopped exploration (reproduce, shuffle, search or minimise) before a polluter set was found, or not one final sequence run of the kept tests fitted; the alone check still ran in full, and a victim that fails alone is `VICTIM_FAILS_ALONE` instead — no test is blamed | the order searched |
| `NOT_REPRODUCED` | the victim never failed for real in `n` runs of the starting order, in up to 31 distinct class-first shuffled orders (ADR-008), or in `n` runs alone; crashes/timeouts are counted in `sequence_any_failures` and `infrastructure_failures` | the starting order |

## Command line (W9)

Design: [ADR-005](../docs/03-Design/decisions/ADR-005-w9-diagnose-cli.md). From the repository root:

```
py -m runner diagnose --project fixtures/od-fixture --victim odfixture.ConfigVictimTest#expectsDefaultMode
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--project` | required | Maven project folder (contains `pom.xml`) |
| `--victim` | required | failing test, `Class#method` |
| `--n` | `20` | repeat count |
| `--records` | `flaketrace-records` | folder for the execution record and the report (outside the project) |
| `--order` | none | file with the real failing order, one `Class#method` per line (`#` comments and blank lines ignored); without it the discovered order is used (ADR-008) |
| `--shuffles` | `31` | distinct class-first shuffled orders to try when the starting order never fails (Gruber et al. [12], a Python study — assumption for JUnit); `0` turns it off |
| `--seed` | `0` | first shuffle seed; every seed tried is in the execution record |
| `--workspace` | `copy` | `copy`: build, run and extract evidence in a temporary copy of the project, deleted afterwards — the project folder is never written to, not even `target/`; integrity is checked on the copy and on the original. `in-place`: as at the Mid (writes `target/`). **Limits of `copy`:** only the project folder is copied, so a module whose build reads `../pom.xml` (a multi-module child) or other files outside the folder fails — the error then suggests `--workspace in-place`; symbolic links are followed (their targets are copied); the original is hashed after the copy is made, so a change during the copy itself is not seen; Maven's own console output names the temporary path; costs one full copy (including large untracked folders) and one full compile; files a test writes outside the project are not contained |
| `--copy-parent` | system temp | folder the temporary copy is made in; the UI passes the job's own folder so it can delete a copy left by a timed-out (killed) run |
| `--budget-invocations` | none | stop at this many test-method invocations; `3 × n` are kept for verification, and a limit below `3n + (tests up to the victim) + 2` exits 2 naming that minimum (W24, ADR-014). Without it every run is still counted and shown on the `budget:` line |
| `--budget-seconds` | none | stop exploring after this many seconds; verification still runs, so the total time can be longer (W24) |
| `--policy` | `original` | `original`, `ranked` (static evidence first, M1's ranking; ADR-014 §5–§6) or `random` (seeded by `--seed`, an evaluation baseline). Only the search order changes; shown on the `search:` line (W25) |
| `--scope` | `module` | `module`: every discovered test; `package`: only tests in the victim's own package (the real-case protocol's scope rule). Not with `--order`, which already fixes the tests (W25) |
| `--search` | `order` | `order`: find an order in which the victim fails, then search it (unchanged). `pairs`: the alone check, then `[candidate, victim]` for every test in scope (including tests after the victim), a failing pair re-run once before it is adopted, then the same deletion and sequence checks. Not with `--order` (an order file can hold the answer). A `pairs:` line says the failure came from a constructed pair (or why none was adopted); when order mode ends `NOT_REPRODUCED`, a `next:` line names `--search pairs` with an upper-bound time estimate from the run's own seconds per alone run. The budget minimum in pair mode is the reserve plus one pair and its re-run (W35, ADR-016) |
| `--bundle` | none | also write an evidence bundle into this folder (W23, ADR-013): report, record, environment and the commands to check it, with personal paths removed. Then `py -m runner replay <bundle> --project <checkout>` re-checks it: exit 0 same verdict, 4 different, 2 input |
| `--lifecycle` | `class-grouped` | `class-grouped` runs class-level setup once per run of same-class tests, as Surefire does (ADR-012; the default since M1's control run matched Surefire, PR #108); `per-method` is the Mid behaviour; recorded in the header |

It runs `diagnose()`, then — only when a polluter is found — Member 1's `analyse_pair` once per polluter
(starts at depth 2, deepens to at most 5 only when needed, ADR-006) and `report_fields`, combined by
`combine_fields`, and Member 3's `assemble_report()`, then writes `<record>.report.json` next to the record. Real
output on F1 (local, Windows 11, 2026-11-20, default `class-grouped` lifecycle):

```
VERIFIED (sequence)  odfixture.ConfigVictimTest#expectsDefaultMode
  polluter:   odfixture.ConfigPolluterTest#pollute
  resource:   static-field odfixture.Config mode (write odfixture.ConfigPolluterTest#pollute@1 -> read odfixture.ConfigVictimTest#expectsDefaultMode@1)
              static overlap: a possible mechanism, not confirmed as the cause
  reproduced: 20/20 (lower bound 0.839)   alone (same failure): 0/20, other failure: 0/20
  report:     flaketrace-records61120T095632Z-odfixture.ConfigVictimTest#expectsDefaultMode.report.json
  record:     flaketrace-records61120T095632Z-odfixture.ConfigVictimTest#expectsDefaultMode.jsonl
```

`other failure` counts alone runs that failed with a *different* failure: on N4 it is `20/20` and the
outcome is `UNRESOLVED (VICTIM_FAILS_ALONE_DIFFERENTLY)`.

| Exit | Meaning |
| --- | --- |
| 0 | report written — any outcome, including `UNRESOLVED` |
| 2 | input wrong (`--victim` not Java `Class#method`, no `pom.xml`, `--n` < 1, records inside the project or a file, unknown victim) |
| 1 | a tool failed (Maven, `java`/`javac`/`mvn`, discovery timeout, the extractor/javap) |
| 3 | no report can be built yet (`INCONSISTENT` — the victim is first in the order and the failure did not come back). Since ADR-008, `NOT_REPRODUCED` gives a report and exit 0 |

## Planned components, in build order

| # | Component | Produces (report-schema fields) | Needed for Mid demo |
| --- | --- | --- | --- |
| 1 | Ordered single-JVM runner for JUnit 4 — **done (W6)** | per-test outcomes, `failure_signature` | Yes |
| 2 | Victim-alone check, repeated `n` times — **done (W7)** | `victim_alone` tally (`alone_tally`) | Yes |
| 3 | Polluter search over preceding tests — **done (W7, single polluters)** | `polluters`, `original_failing_order` | Yes |
| 4 | Deletion minimisation — **done (W10)**: `ddmin`, F3 found (`setFlagA`, `setFlagB`) | `polluters`, `reduced_sequence` | Yes |
| 5 | Repeated-run verification of the reduced sequence — **done (W7)** | `reproduction` tally (`sequence_tally`) | Yes |
| 6 | Source-integrity check (hash target source before/after) — **done (W7)** | `source_integrity` | Yes |
| 7 | Execution record (JDK, order, timestamps) — **done (W7)** | `execution_record_reference` | Yes |
| 8 | CLI entry point — **done (W9)**: `py -m runner diagnose` | the whole report | Yes |
| 9 | Budget ledger and verification reserve — **done (W24 runner half)** | `budget` (M3's report half) | — |

Test against `fixtures/od-fixture` (F1–F4, N1–N3) — the expected outcomes are in
`fixtures/od-fixture/ground_truth.json`, written before any run.
