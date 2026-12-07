export type Unbuilt = { feature: string; label: string; source: string };

const planned = (when: string) => `NOT BUILT YET — PLANNED FOR ${when}`;

// `source` is for readers of this code (where the plan is written down); the cards do not show it.
export const UNBUILT = {
  replay: { feature: "Replaying a bundle's evidence on another checkout", label: "IN THE COMMAND LINE ONLY (py -m runner replay, W23) — NOT IN THE UI", source: "ADR-013; docs/contracts/interfaces.md Interface 8" },
  filesystem: { feature: "Filesystem evidence", label: planned("FYP-II early"), source: "docs/00-Meta/roadmap.md, FYP-II early" },
  runtime: { feature: "Runtime (dynamic) evidence", label: planned("FYP-II"), source: "ADR-001; ADR-015 (spike W34, FYP-2); docs/10-Final1/iteration-2-plan.md, after the Final" },
  repair: { feature: "Certificate-Driven Remediation: a suggested patch, checked on a copy, applied by a developer", label: planned("FYP-II early, gated"), source: "docs/07-Defense/decisions/cdr-gated-module.md" },
  verify: { feature: "Repair verification", label: planned("Iteration 3, gated"), source: "docs/00-Meta/roadmap.md, Iteration 3: repair verification (gated)" },
} satisfies Record<string, Unbuilt>;
