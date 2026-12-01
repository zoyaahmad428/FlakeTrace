# The supervisor's response of 30 November 2026, and what we do about it

*v1 · 2026-12-01 · written by M2 with Claude ([[genai-log-m2]]) · Status: `RECORDED`. Everything in his
response is a **recommendation**: his own text says the decisions and dates belong in
[[10-Final1/supervisor-agenda]] **after confirmation**. Until he confirms, every row below stays
"recommended 30 Nov, to confirm". Nothing moves to `Done` on this note alone.*

**Source:** "FlakeTrace response review", 30 November 2026, R20261123 follow-up, supervisor copy
(received by M2 2026-12-01; kept in the team's claude.ai project, not in the repository). It reviews
our five-page reply of 28 November, which cited `main` at `0be72a5`; he checked `main` at
`17a0fe0` (30 Nov) and found the commits between the two documentation-only.

---

## His headline

**Provisional recommendation: accept the tested corrections at the scope shown; keep the final
presentation, document delivery and scope decisions open.** The 23 November compatibility risk is
resolved: the current checker accepts all 29 committed bundles, and Zoya recorded the two
requested replays (PR #197). He reran 79 tests at current `main` (bundle verification, report
decisions, deletion, replay), all passing. Live demo, individual ownership, the Final report
(Form 5) and our readiness estimate remain unassessed.

## The Final: new date and format (C1)

| | Before | Now (announced, per his response) |
| --- | --- | --- |
| **When** | 4 December, tentative | **9–10 December** — use the committee's group slot and submission instructions once confirmed |
| **Format** | 15 minutes, presentation and demo together | **5–7 minutes of uninterrupted slides, then a live demo**; keep a labelled backup video |

Our internal **code and evidence freeze stays 2 December**; the extra days go to the report, the
deck and rehearsal ([[10-Final1/iteration-2-plan]] W41, W33).

## Corrections he recommends accepting (to confirm)

| Finding | His recommended disposition | The boundary to state, from now on |
| --- | --- | --- |
| **FT003** | Accept the tested correction | N4 (fails alone differently) gives the specific `UNRESOLVED` reason |
| **FT004** | Accept bounded deletion evidence | Say "**needed under the repeated-removal rule**" (F3: each kept test removed, victim passed 20/20 without it) |
| **FT010** | Accept for the tested inconsistent-search path | Exit 0 means a report was produced; the verdict says whether diagnosis succeeded |
| **FT005** | Accept the display and control correction | Mechanism stays `NOT_ASSESSED` |
| **FT006** | Accept the bounded lifecycle evidence **with revised wording** | Class-grouped JUnit 4 behaviour is shown on the **fixture**. FJ-03 is **JUnit 3, which runs per method**; there we compared two narrow Surefire orders with one Surefire run per order. Never say class grouping was shown "on real FJ-03" |
| **FT021** | Accept the measured reset and integrity boundary **with revised wording** | Disposable copy by default; a fresh JVM resets measured JVM state; external files can persist. Hashes cover the project (and the original, where applicable) **around a diagnosis**, with top-level `target/` and `.git/` excluded — never "before and after each run". Trusted projects only |
| **FT009** | Accept the schema compatibility correction and the two peer replays; **keep setup clarity open** | 29/29 pass (24 schema v2, 5 schema v3). 23 folders under their old names keep their report, record and manifest bytes; the **package-order run was regenerated** with a new timestamp, so never say "no bundle bytes changed". Zoya's run needed clarification: fix the fastjson checkout path, the pinned checkout steps, JDK 8 and the Python command in the instructions |
| **FT007** | Accept the demonstrated invocation-budget behaviour | The unit is **test-method invocations**; quote the report's actual spent amount (e.g. 360 of 400); the 3n reserve covers the defined alone and two-test verification allowance. Keep wall-clock and the future adaptive policy separate |

## Wording he found wrong (fix before the report, deck and poster: W41)

| Where | Fix | Owner |
| --- | --- | --- |
| Our reply, p.1: "14 pull requests against your plan" | His count from 23 Nov to `0be72a5` is **24 merged PRs**; if we keep a count, say which subset | M2 (future documents) |
| Our reply: FT006 "including on real FJ-03" | As in the FT006 row above | M2; M1 in her evidence wording |
| Our reply, p.5: hashed "before and after each run" | As in the FT021 row above | M2 |
| Our reply, p.1: "No bundle bytes or checksums were changed" | As in the FT009 row above | M3 (matrix), M2 |
| [[07-Defense/a5-scenario-table]] opening: "nine fixture scenarios" | **Eight** fixture cases; 12 rows = 8 fixture cases + 2 controls + FJ-03 in 2 modes | M3 |
| W39 bundle count | **Five** budgeted bundles: M2's four runs plus M3's seed-2 repeat | M3 (protocol), M2 |
| FJ-03 claim (C3) | "**Given only the target test as input, pair mode constructed a reproducing pair.**" Show the unconstrained and the 400-invocation experiments **separately**; label saved runs on screen | M2 (deck, demo), M3 (protocol) |
| Bundle instructions (FT009 setup clarity) | Fastjson checkout path, pinned checkout steps, JDK 8, Python command | M3 (`eval/bundles/README.md`), M2 (replay steps) |

## His suggested answers to our decision boxes (to confirm)

Recorded in [[10-Final1/supervisor-agenda]] v4, one line each: C1–C4, D1–D6, R1–R6. The ones that
change our work:

- **D6 (FT018):** if no Java/Maven/JUnit practitioner is available, record the outreach and the
  blocker; **a Java-experienced faculty proxy** may be approved. Report it as one workflow check,
  naming the participant's role.
- **R1 (abstract):** in the revised Mid PDF he has, printed page vii is the Acknowledgments and the
  front matter has **no abstract**; our "188-word abstract on page vii" may describe another build.
  **Put the abstract in the rendered Final PDF and check its page.**
- **R2:** **50–125 words** (Handbook p. 20) unless newer committee instructions say otherwise.
- **R5:** until the original panel result sheet is shared, label A1–A6 as **team transcriptions**.
- **R6:** at the next supervision meeting, each member gives a short explanation of their own work
  and discusses one small change.
- **D1:** bring the **approved scope** and map each committed item to current evidence and a
  delivery stage; the 68% stays a planning value.

## Still open on his reading

Current figures, report v2.0, poster and deck (unassessed); practitioner contact (none recorded);
FT016 and the personal attestations; delivering the corrected worksheet; the freeze tag, timed
rehearsal and backup video; the third A6 note (M1).

## Related

[[10-Final1/supervisor-review-2026-11-23]] (the plan this responds to) ·
[[10-Final1/supervisor-agenda]] · [[10-Final1/action-register]] · [[10-Final1/iteration-2-plan]] ·
[[10-Final1/handover-m1-m3]] · [[10-Final1/demo-plan]]
