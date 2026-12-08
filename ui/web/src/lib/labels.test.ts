import { describe, expect, it } from "vitest";
import { UNBUILT } from "./labels";

describe("labels for unbuilt parts (spec section 5)", () => {
  it("match the approved wording exactly", () => {
    expect(Object.fromEntries(Object.entries(UNBUILT).map(([id, item]) => [id, item.label]))).toEqual({
      replay: "IN THE COMMAND LINE ONLY (py -m runner replay, W23) — NOT IN THE UI",
      filesystem: "NOT BUILT YET — PLANNED FOR FYP-II early",
      runtime: "NOT BUILT YET — PLANNED FOR FYP-II",
      repair: "NOT BUILT YET — PLANNED FOR FYP-II early, gated",
      verify: "NOT BUILT YET — PLANNED FOR Iteration 3, gated",
    });
  });

  it("no longer labels what the UI now runs (budget, ranked search: the run options)", () => {
    expect("budget" in UNBUILT || "ranking" in UNBUILT).toBe(false);
  });

  it("keeps a source for every label, for the code's readers (not shown on screen)", () => {
    for (const item of Object.values(UNBUILT)) expect(item.source.length).toBeGreaterThan(0);
  });

  it("has no card for a part no document plans (removed from the demo UI, 2026-12-07)", () => {
    expect(Object.keys(UNBUILT)).not.toContain("evosuite");
    expect(Object.keys(UNBUILT)).not.toContain("teardown");
    expect(Object.keys(UNBUILT)).not.toContain("remoteSource");
    expect(Object.keys(UNBUILT)).not.toContain("container");
  });
});
