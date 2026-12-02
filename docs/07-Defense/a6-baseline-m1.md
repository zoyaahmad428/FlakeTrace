# A6 — M1's nearest baseline: shared-resource evidence between polluter and victim

*Panel action A6 (proposal defence); W40 (supervisor review, 23 Nov). v1 · 2026-12-02 · M1 (Zoya Ahmad), written
with Claude ([[genai-log-m1]]). Status: `DRAFT` — **every fact about a paper below is to be checked by M1 against
the paper itself before report v2** (the list at the end).*
*Sources cited: only the five I have opened myself (2026-12-02): [1] Luo et al. (FSE 2014), [4] iFixFlakies
(ESEC/FSE 2019), [6] Takuan (ICSE-NIER 2025), [9] PolDet (ISSTA 2015) and [10] ElectricTest (ESEC/FSE 2015)
([[01-Literature/references]]). I have **not** opened [38] PraDeT, [34] Yi et al. (JPF) or [2] Zhang et al., so
none of them is named as a comparator here.*

## My part, and its nearest tools

My part of FlakeTrace is `evidence/`: given a polluter and a victim, **name the shared resource** the polluter's
code may write and the victim's code may read, with both locations, from the compiled classes only. The nearest
existing tools:

| What I do | Nearest tool | Why it is the nearest |
| --- | --- | --- |
| Find the shared state between two tests, and where each side touches it | **ElectricTest** [10] | Detects dependencies between tests through shared state, and reports the code involved |
| Name what the polluter leaves changed | **PolDet** [9] | Finds tests that leave shared state (heap, file system) changed, and reports what was changed |
| Explain *which* shared state makes the victim fail | **Takuan** [6] | Compares dynamic invariants from a passing and a failing order to point at the shared state's "clean" value |

**Context, not a comparator:** Luo et al. [1] is the empirical study that names test-order dependency as one
category of flaky tests; iFixFlakies [4] repairs order-dependent tests using the tests that set or clean the
shared state, but its nearest part is M2's (minimisation; [[07-Defense/a6-baseline-m2]]).

## What they do, what FlakeTrace does

| | ElectricTest [10] / PolDet [9] | FlakeTrace (my part), with our evidence |
| --- | --- | --- |
| **How the state is seen** | At run time: [10] monitors test execution; [9] compares heap state before and after a test, and monitors the file system; [6] compares invariants from passing and failing runs | **Statically**: `javap -c -p` on the compiled classes; nothing is run or injected (§3a of [[04-Implementation/evidence-collector]]) |
| **What counts as a resource** | [9]: heap locations reachable across tests, and files | **Static fields** (`getstatic`/`putstatic`) and **system properties with a constant key**. Files, environment, network and the clock are not modelled |
| **How far it looks** | The whole execution | Calls followed to **depth 2 by default, up to 5** (ADR-006); JDK and library calls are not followed. Real fastjson needed depth 4 (FJ-01) and 5 (FJ-02) ([[evidence-m1]]) |
| **What it reports** | [9]: an access path through the heap, or a file name; [10]: the code with a stack trace | An **edge**: the resource, the polluter's write location and the victim's read location (class, method, bytecode offset), every edge listed in `resource_edges` |
| **How sure** | Observed on a real run | **`STATIC_OVERLAP`, mechanism `NOT_ASSESSED`**: the code *may* write and *may* read; values, restores and timing are not modelled. A restoring polluter still produces an edge (FT005 control 1) |
| **When nothing is found** | — | **`NONE`** with `NO_SUPPORTED_RESOURCE_EVIDENCE`, never "independent". FJ-03: both tests only read `SerializeWriter.bufLocal`; the change is inside the JDK call `ThreadLocal.set`, which is not followed, so no edge; FlakeTrace says `CANDIDATE`, not `VERIFIED` |
| **Cost** | Run-time monitoring has overhead ([10] reports a slowdown; figure to check) and can change the timing of what it watches | No test is run by the extractor; the cost is `javap` on the classes involved |
| **Checked against** | Their own evaluations | The fixture's ground truth, every ordered pair (`GroundTruthTest`: 240 pairs after F4/N3), the two FT005 controls, and real fastjson FJ-01, FJ-02, FJ-03 |

## What they have and we do not

- **Run-time precision.** They see what actually happened in an execution; we see what the code *could* do.
  Our edge can be on a path not taken; theirs cannot.
- **Wider resources.** PolDet also watches the **file system**; ElectricTest monitors execution generally. We
  model static fields and constant-key system properties only (files are planned, A10).
- **Cases like FJ-03.** State changed through an object a static field holds (a `ThreadLocal`, a collection)
  is invisible to our static walk; a run-time monitor would see it.
- **Scale of evaluation.** [9] was evaluated on many projects (figures to check); ours is fixtures plus three
  fastjson cases. Takuan's evaluation is small too (a NIER paper; figures to check).
- **External state.** Takuan is reported to handle polluted external state such as the file system (to check);
  we do not.

## What we must not claim

- **Not "the cause".** A static edge is a static overlap, a possible mechanism, not confirmed as the cause
  (claims ledger G3). `VERIFIED` is about the sequence, not the resource.
- **Not "the tests are independent"** when no edge is found: no edge is not proof of independence (FJ-03).
- **Not "more precise than" or "cheaper than" ElectricTest, PolDet or Takuan.** We have not run any of them on
  our cases; a measured comparison is FYP-2 (A6, FT008).
- **Not a better explanation than Takuan.** Takuan's evidence is from real runs (an invariant difference);
  ours is a static overlap, which is weaker evidence about the resource, not stronger.
- **Not "no overhead".** The extractor runs no test, but `javap` and the diagnosis around it cost time; we have
  not measured it against a run-time monitor.

## Why static, given these tools

The run-time tools are more precise, but they run the tests under a monitor, which costs time and can change
the behaviour being diagnosed. FlakeTrace uses static evidence as an **explanation aid and a ranking prior**,
after the **sequence** has been shown by real repeated runs. Confirming the resource itself is ADR-015's
intervention spike (W34, not built) or a run-time agent (ADR-001's fallback, not built); both are FYP-2
questions ([[07-Defense/a4-isolation]]).

## To check against the papers before report v2 (M1)

1. [9]: how PolDet compares heap state (before setup and after teardown? isomorphism?), that it ignores
   private fields and locals, that it monitors files, and what it reports (access path, file name).
2. [9]: the evaluation figures our note gives (26 projects, 6,105 tests, 324 reported, 194 judged relevant) —
   check each number and its exact meaning before quoting any.
3. [10]: how ElectricTest detects dependencies (which events it monitors), what it reports (code with stack
   trace), and the average slowdown it reports for sound detection (our note says 20×) — check the figure and
   its conditions before quoting it.
4. [10]: which resources ElectricTest covers (heap only, or files and other external state).
5. [6]: that Takuan uses Daikon invariants from passing and failing orders, that it also searches for methods
   that reset the state, that it covers the file system, and its evaluation size (our note says 13 tests,
   correct invariants for 6).
6. [1]: the category name and definition it gives for test-order dependency, before report v2 cites it.
7. [4]: how iFixFlakies uses state-setters and cleaners, so the context line above is exact.
8. All: any limitation each paper states itself, with its page or section, for report v2's related work.
