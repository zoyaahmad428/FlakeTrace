# Report diagrams for the Final (W38) — design

*v1 · 2026-12-01 · M2 (Abdul Raffay), with Claude · Status: `DRAFT for M2's approval`.*

## 1. Intent and why

Redraw every design diagram in the FYP-1 report so that it (a) shows the system **as built at
`final1-v1`**, (b) uses notation an SE examiner accepts, and (c) answers the co-supervisor's
comments. Form 5 gives 20 marks to "updated design artefacts with rationale" and Form 4 gives 10 to
"design evolution"; outdated or generated-only diagrams cap those marks
(`../handbook-v3-diagrams-and-artefacts.md` §5).

**Authority, in order:** Larman, *Applying UML and Patterns* (the supervisor's and co-supervisor's
named reference) → the co-supervisor's comments → the handbook's Table 1a. Larman's conventions are
applied from Claude's knowledge; **M2 checks each diagram against the book**, and the book is cited
in the report only once a member has opened it (CLAUDE.md §4.5).

**Co-supervisor's comments, each with its fix:**

| Comment | Fix |
| --- | --- |
| No aggregation and composition in domain model ("cross verify, I'm not sure") | Checked against Larman (who overrides): **no aggregation** (no distinct UML meaning); **composition only for a true whole-part with a bound lifetime**, "if in doubt, leave it out" (domain-model refinement chapter). Everything else is a plain association with name and multiplicity; each composition used carries a one-line justification |
| Architectural diagram should have layers | Layered logical architecture (package diagram) |
| Data flow diagram | A real DFD (context + level 1), not an activity diagram |
| Actor in sequence diagram | SSD with the actor; design sequence starts from the actor |
| Diamond for decision symbol | `skinparam conditionStyle diamond`; guards on the outgoing arrows |
| Text-heavy diagrams | Labels of a few words; no notes; explanation moves to the report text |
| Activity diagrams | Kept for the two real control flows, with diamonds and guards |
| Abstract, major components → sub-components | One top-level view of major parts, then zoom-in views |

## 2. Goals, non-goals, anti-goals

- **Goals:** every diagram matches code at `final1-v1`; Larman notation; the set covers Table 1a's
  requirements, structure, behaviour and maintenance rows; each diagram has 2–3 lines of rationale
  including what changed since the Mid; M2 can explain and change each one without AI.
- **Non-goals:** writing the report chapters (W38 integrates them); the poster and deck graphics;
  diagrams of FYP-2 work.
- **Anti-goals:** planned parts drawn as if built; code identifiers dumped into conceptual
  diagrams; a diagram that needs its paragraph to be readable.

## 3. Constraints

- **Which build.** `final1-v1` is tagged at the 2 Dec freeze; diagrams are checked against `main` at
  that commit (no code changes after it).
- **Built only.** The hardened sandbox, runtime evidence, the resource intervention (ADR-015), the
  filesystem family and the adaptive policy are **not drawn**; they are pending rows in the
  traceability table and the FYP-2 plan.
- **Source form:** PlantUML `.puml` + rendered PNG, both committed (`mid-eval-report/CLAUDE.md` §5);
  the Gantt stays matplotlib (`mid-eval-report/scripts/gantt.py`). `skinparam dpi 200`; black and
  white; readable at ≥ 6 pt when printed.
- **Old and new kept apart:** Mid sources and PNGs are copied to (the originals are removed in W38,
  when the chapters switch to the new figures, so the report keeps building until then) `mid-eval-report/diagrams/mid/` and
  `mid-eval-report/figures/mid/`, keeping their `m1/ m2/ m3/` subfolders so authorship stays
  visible; new ones go to `mid-eval-report/diagrams/final/` and `mid-eval-report/figures/final/`. The Mid build itself stays reproducible at tag `mid-eval-v1`.
  The appendix screenshots (`branch_protection_*`) and the proposal figures are not diagrams and
  stay where they are.
- **Owner:** M2 owns every diagram (M2's statement, 2026-12-01). One diagram per commit; M2 commits.

## 4. Approaches

- **A. One diagram at a time, in Larman's order** — each checked against code, sketched in text,
  approved by M2, rendered, re-checked. **Chosen by M2.** The domain model's names feed everything
  after it, and each diagram is understood as it lands.
- B. All at once, reviewed in one batch — faster, but a naming error spreads to every diagram and
  the review is too large to own.
- C. Fix the nine Mid diagrams, then add the new ones — settles notation before architecture, which
  the others depend on.

## 5. The diagram set, in build order

| # | Diagram | Mid | What it answers | Notation rules (Larman) | Drawn from |
| --- | --- | --- | --- | --- | --- |
| 1 | **Use case diagram** | redo | Who uses FlakeTrace for what goal | User-goal use cases only (no internal steps, no `<<include>>` chain); actors outside the boundary; supporting systems as secondary actors | `docs/02-Requirements/`, CLI and UI entry points |
| 2 | **System sequence diagram** (main use case) | **new** | What the actor sends the system and gets back | Actor and `:FlakeTrace` as a black box; system events named as operations; no internals | `runner/cli.py`, `ui/server.py` |
| 3 | **Domain model** | redo | The real-world concepts and how they relate | Conceptual classes; attributes without types or methods; associations with a name, reading direction and multiplicity; **no aggregation**; composition only where the part's lifetime is bound to the whole (justified), else leave it out; no code names | the verdict contract (ADR-010), Interfaces 1–9 |
| 4 | **Logical architecture** | **replaces** the Mid architecture | How the system is organised | UML package diagram in **layers** (UI → Application → Domain → Technical services), dependencies downward only; major packages only | `ui/`, `runner/`, `evidence/`, `eval/` |
| 5 | **Component view per layer** (zoom-in) | **new** | What each major package contains | Packages/components with their sub-components and provided/required interfaces where real | the modules in each folder |
| 6 | **`diagnose` interaction (sequence) diagram** | redo | How the parts collaborate for one diagnosis | Starts with the actor's message from the UI layer; lifelines are real objects/modules; `alt`/`loop`/`opt` fragments; few words per message | `runner/diagnose.py`, `search.py`, `minimise.py`, `deletion.py`, `verify.py` |
| 7 | **Search activity diagram** (order and pair mode) | redo | The search control flow | Initial/final nodes; actions; **diamond** decisions and merges with `[guards]` on arrows; no notes | `runner/diagnose.py`, `search.py`, `budget.py` |
| 8 | **Outcome decision activity diagram** | redo | How a verdict is chosen | Same rules; one diamond per test of the contract | `eval/outcome.py`, ADR-010 |
| 9 | **Report data model** (class) | redo | The report's structure | Design-class style for the JSON schema; types allowed; associations with multiplicity; composition only if justified in the rationale | `eval/schema/report.schema.json` (v3) |
| 10 | **Data flow diagram**, context + level 1 | **new** (Mid one was an activity) | Where data comes from and goes | External entities, processes, data stores, named flows (one notation, Gane–Sarson or Yourdon, stated in the caption) | the CLI, records, bundles, reports |
| 11 | **Deployment diagram** | **new** | Where it runs | Nodes (developer machine, JVM process, optional Docker container, GitHub Actions) with artefacts | `Dockerfile`, `.github/workflows/ci.yml`, `ui/server.py` |
| 12 | **Gantt** (plan vs actual) | update | The schedule | Not UML; matplotlib as at the Mid | `docs/10-Final1/iteration-2-plan.md` |

**Use case set (M2's call to confirm at diagram 1):** primary actor **Developer** (diagnoses a
flaky test, via CLI or web UI); actor **Reviewer** (checks or replays someone else's evidence
bundle); secondary actors **Maven/JVM** and **javap**. Candidate goals: *Diagnose an
order-dependent test*, *Check an evidence bundle*, *Replay an evidence bundle*, *Browse committed
evidence*. The Mid's "CI Pipeline" actor and "Invoke via CLI" use case go: CI runs FlakeTrace's own
tests, not diagnoses, and a CLI is an interface, not a goal.

## 6. Per-diagram procedure

1. Read the code and contracts the diagram claims to show; list its elements.
2. Show M2 a short text sketch (elements, relationships, what is left out and why). M2 approves.
3. Write `diagrams/final/<name>.puml` from the shared style (§7); render with
   `plantuml -tpng diagrams/final/<name>.puml -o ../../figures/final`; exit 0.
4. Open the PNG and check: every element traces to a file, function or contract item; nothing
   planned is drawn; notation rules met; text readable at print size.
5. Write the 2–3-line rationale (what it shows, which decision it reflects, what changed since the
   Mid) into `docs/10-Final1/diagram-rationale.md` for W38 to place under the figure.
6. Update `docs/evidence-m2.md` (render command, result, checks) and the GenAI log; hand over one
   commit.

## 7. Shared style (`diagrams/final/style.iuml`, included by every diagram)

Black and white, one sans font, `dpi 200`, `conditionStyle diamond`, no shadows, no notes, no
`<<planned>>` stereotypes. Layout direction chosen per diagram for page fit.

## 8. Verification

Per diagram: render exit 0; PNG inspected; an element-to-code trace kept in the evidence entry; the
§10.3 checklist of the handbook file ticked. At the end: every new figure present in
`figures/final/`, every Mid one in `figures/mid/`, and no diagram showing anything that is not in
`final1-v1`.

## 9. Left to the builder

Layout direction, line routing and wording of labels; whether diagrams 7 and 8 need a split for page
fit; which DFD notation, stated in the caption.

## 10. Decided

- **Approved by M2, 2026-12-01** ("Lets go"), with the Larman correction on composition above.
- **Wiring into the report** (Claude's call, M2 did not object): this work produces diagrams and
  rationale only; switching each chapter's `\includegraphics` is W38, since some chapters are M1's
  and M3's.
- **The use case set** in §5 is confirmed at diagram 1.
- **Layering** follows Larman's relaxed layers (ch. 13, 3rd ed.): a layer may use any layer below
  it, never one above.
