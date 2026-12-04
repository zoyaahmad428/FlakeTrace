"""Planned-vs-actual Gantt for the FYP-1 Final report (figure ch3:fig:gantt).

Run from the repository root:  py mid-eval-report/scripts/gantt.py
Writes mid-eval-report/figures/final/gantt.png (the Mid version is kept in figures/mid/m2/).

Plan rows and windows: the proposal Gantt (mid-eval-report/figures/shared/proposal_gantt.jpeg),
month resolution; two rows re-planned by the team (failure signatures into Iteration 2, resource
graph into Iteration 3). Actual spans: first and last merge on main that built the feature
(git log --merges --first-parent). Status: the code on main and docs/10-Final1/iteration-2-plan.md.
"""

from datetime import date, timedelta
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

OUT = Path(__file__).resolve().parents[1] / "figures" / "final" / "gantt.png"
AS_OF = date(2026, 12, 2)
FINAL = date(2026, 12, 9)

# Categorical slots 1-4 of the validated default palette (dataviz skill, light mode).
OWNER = {"M1": "#2a78d6", "M2": "#eb6834", "M3": "#1baf7a", "Joint": "#eda100"}
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e6e5e0", "#ffffff"

# (feature, owner, plan start, plan end, (first merge, last merge) or None, status)
SECTIONS = [
    ("Iteration 1  (Aug - Oct)", [
        ("Architecture and interface contracts", "Joint", date(2026, 8, 1), date(2026, 9, 30),
         (date(2026, 10, 9), date(2026, 11, 21)), "Done (#1); contracts v2 agreed (#101, #147)"),
        ("Benchmark / threshold / threat-model freeze", "Joint", date(2026, 8, 1), date(2026, 10, 31),
         (date(2026, 10, 9), date(2026, 10, 9)), "Partial: no threat model"),
        ("Static bytecode extraction", "M1", date(2026, 8, 1), date(2026, 10, 31),
         (date(2026, 10, 9), date(2026, 11, 20)), "Done (#9, #34); ranking rule (#112)"),
        ("Sandbox runner", "M2", date(2026, 8, 1), date(2026, 10, 31),
         (date(2026, 10, 9), date(2026, 11, 21)),
         "Partial: fresh JVM per order, project copy (#104),\npinned container (#153); no security sandbox"),
        ("Benchmark manifest and baselines", "M3", date(2026, 8, 1), date(2026, 10, 31),
         (date(2026, 10, 9), date(2026, 11, 19)),
         "Partial: manifest frozen, 14 cases (#1, #106);\nrandom baseline on F1-F4 only (#54); idoft not run"),
    ]),
    ("Iteration 2  (Nov - Jan)", [
        ("Dynamic resource collection", "M1", date(2026, 11, 1), date(2026, 12, 31),
         None, "Not started: intervention check proposed\n(ADR-015), moved to FYP-2"),
        ("Search, ranking and adaptive policy", "M2", date(2026, 11, 1), date(2027, 1, 31),
         (date(2026, 10, 9), date(2026, 11, 22)),
         "Partial: ranked policy, budget, pair mode\n(#132, #136, #160); adaptive policy FYP-2"),
        ("Failure signatures, repeated-run verification", "M2", date(2026, 11, 1), date(2027, 1, 31),
         (date(2026, 10, 9), date(2026, 11, 14)), "Done (#10, #11); run tallies (#103)"),
        ("Ablation harness, metrics, statistics", "M3", date(2026, 11, 1), date(2027, 2, 28),
         (date(2026, 10, 9), date(2026, 11, 21)),
         "Partial: statistics, policy comparison (#150);\nablations FYP-2"),
        ("Deletion minimisation", "M2", date(2026, 12, 1), date(2027, 2, 28),
         (date(2026, 10, 10), date(2026, 11, 20)), "Done early (#35); deletion checks (#121)"),
    ]),
    ("Iteration 3  (Feb - Apr)", [
        ("Resource normalisation and graph", "M1", date(2027, 2, 1), date(2027, 4, 30),
         None, "Not started"),
        ("Controlled fixtures, reproducibility bundle", "M3", date(2027, 1, 1), date(2027, 4, 30),
         (date(2026, 10, 9), date(2026, 11, 21)), "Done early (#45); bundle and replay (#142, #143)"),
        ("Certificate evidence path and coverage", "M1", date(2027, 2, 1), date(2027, 4, 30),
         None, "Planned"),
        ("Repair verification (gated)", "M3", date(2027, 3, 1), date(2027, 4, 30), None, "Planned"),
        ("CLI / CI integration, container security", "M2", date(2027, 3, 1), date(2027, 5, 31),
         (date(2026, 10, 10), date(2026, 11, 21)),
         "Partial: CLI, CI, web UI, container done early\n(#26, #99, #153); security hardening FYP-2"),
        ("Non-perturbation, regression verification", "M3", date(2027, 4, 1), date(2027, 5, 31),
         (date(2026, 10, 9), date(2026, 11, 14)),
         "Partial: source hashes (#11), project copy (#104);\nno regression verification"),
    ]),
    ("Iteration 4  (May - Jun)", [
        ("End-to-end integration, user acceptance", "Joint", date(2027, 4, 1), date(2027, 5, 31),
         (date(2026, 10, 10), date(2026, 11, 22)),
         "Partial: end to end on fixtures and FJ-03 (#156);\nuser check moved to Iteration 3 (W32)"),
        ("Final testing, deployment, report, handover", "Joint", date(2027, 5, 1), date(2027, 6, 30),
         None, "Planned"),
    ]),
]
ITERATIONS = [
    ("Iteration 1", date(2026, 8, 1), date(2026, 10, 31)),
    ("Iteration 2", date(2026, 11, 1), date(2027, 1, 31)),
    ("Iteration 3", date(2027, 2, 1), date(2027, 4, 30)),
    ("Iteration 4", date(2027, 5, 1), date(2027, 6, 30)),
]
X0, X1 = date(2026, 8, 1), date(2027, 6, 30)


def num(d):
    return mdates.date2num(d)


def build():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.edgecolor": GRID})
    rows = []
    for title, tasks in SECTIONS:
        rows.append(("header", title))
        rows += [("task", t) for t in tasks]

    n = len(rows)
    height = 0.31 * n + 1.2
    fig = plt.figure(figsize=(7.4, height), dpi=300, facecolor=SURFACE)
    LABEL_X, PLOT_L, PLOT_R, STATUS_X = 0.005, 0.39, 0.62, 0.632
    top, bottom = 1 - 0.4 / height, 0.95 / height
    ax = fig.add_axes([PLOT_L, bottom, PLOT_R - PLOT_L, top - bottom], facecolor=SURFACE)
    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlim(num(X0), num(X1))

    def row_y(y):
        return fig.transFigure.inverted().transform(ax.transData.transform((0, y)))[1]

    for i, (name, a, b) in enumerate(ITERATIONS):
        if i % 2 == 0:
            ax.axvspan(num(a), num(b), color="#f1f0eb", zorder=0, lw=0)
        ax.text((num(a) + num(b)) / 2, -0.62, name.replace("Iteration", "It."),
                ha="center", va="bottom", color=INK2, fontsize=7.2, fontweight="bold")
    fig.text(STATUS_X, row_y(-0.62), "Status on 2 Dec", ha="left", va="bottom", color=INK2,
             fontsize=7.2, fontweight="bold")

    for y, (kind, payload) in enumerate(rows):
        fy = row_y(y)
        if kind == "header":
            fig.text(LABEL_X, fy, payload, ha="left", va="center", fontweight="bold", color=INK)
            ax.axhline(y + 0.5, color=GRID, lw=0.6, zorder=1)
            continue
        task, owner, a, b, actual, status = payload
        ax.add_patch(Rectangle((num(a), y - 0.3), num(b) - num(a), 0.32,
                               facecolor=OWNER[owner], edgecolor=SURFACE, lw=0.8, zorder=2))
        if actual:
            first, last = actual
            last = max(last, first + timedelta(days=4))
            ax.add_patch(Rectangle((num(first), y + 0.06), num(last) - num(first), 0.2,
                                   facecolor=INK, edgecolor=SURFACE, lw=0.6, zorder=3))
        fig.text(LABEL_X + 0.01, fy, f"{task} ({owner})", ha="left", va="center", color=INK)
        fig.text(STATUS_X, fy, status, ha="left", va="center", color=INK2, linespacing=1.1, fontsize=7.2)

    ax.axvline(num(AS_OF), color=INK, lw=0.8, zorder=4)
    ax.axvline(num(FINAL), color=INK, lw=0.8, ls=":", zorder=4)

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ticks = [mdates.num2date(t) for t in ax.get_xticks()]
    ax.set_xticks([num(t) for t in ticks])
    ax.set_xticklabels([f"{t:%b}"[0] + (f"\n{t:%Y}" if t.month in (1, 8) else "") for t in ticks],
                       color=INK2, fontsize=7.2)
    ax.tick_params(axis="x", length=0, pad=3)
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, lw=0.5, zorder=1)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)

    legend = [Patch(facecolor=OWNER[k], edgecolor="none", label=f"Plan: {k}") for k in OWNER]
    legend += [
        Patch(facecolor=INK, edgecolor="none", label="Actual: first to last merge on main"),
        Line2D([], [], color=INK, lw=0.8, label=f"Status date {AS_OF.day} Dec"),
        Line2D([], [], color=INK, lw=0.8, ls=":", label="FYP-1 Final 9-10 Dec"),
    ]
    fig.legend(handles=legend, loc="lower center", ncol=3, frameon=False, fontsize=7.2,
               bbox_to_anchor=(0.5, 0.0), handlelength=1.5, columnspacing=1.2)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=SURFACE)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
