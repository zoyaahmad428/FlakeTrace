"""Turn the real pipeline reports in eval/reports/*.json into LaTeX tables for the report.

Why: every number in the report's results tables must trace to a real run. Typing numbers by
hand into .tex breaks that link; this script reads the committed reports and writes the table,
so re-running the pipeline and this script keeps the report in step.

Reads only (never writes) eval/reports/. Writes mid-eval-report/tables/generated/.

Run from the repository root:
    python3 mid-eval-report/scripts/json_to_tex.py [--reports DIR]

Report v2.0 describes main, so its tables come from the current eval/reports/ (schema v3); CI
regenerates the table and fails if it differs from the committed one (.github/workflows/report.yml).
The Mid's seven-row table stays at tag mid-eval-v1; --reports DIR reads another copy of the
eight reports (it refuses a copy without n4.json, such as the Mid tag's).
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REPORTS = REPO / "eval" / "reports"
OUT = REPO / "mid-eval-report" / "tables" / "generated"

CASES = ["f1", "f2", "f3", "f4", "n1", "n2", "n3", "n4"]
# N4 (ADR-010 test T5, Iteration 2/W19) is included from report v2.0; the Mid's seven-row table
# stays at tag mid-eval-v1.


def tex(s):
    """Escape the characters LaTeX treats specially."""
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s


def short(test):
    """odfixture.ConfigVictimTest#expectsDefaultMode -> ConfigVictimTest."""
    if not test:
        return "--"
    return test["class"].rsplit(".", 1)[-1]


def breakable(s):
    """Let long CamelCase names and SNAKE_CASE reasons wrap inside narrow table cells."""
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", r"\\allowbreak{}", s)
    return s.replace(r"\_", r"\_\allowbreak{}")


def rate(block):
    if not block:
        return "--"
    # ADR-010/schema v2 (W19) renamed "successes" to "matched" -- but the Mid report's own CI
    # job (M2, 2026-11-19) reads this script against schema v1 reports frozen at tag
    # mid-eval-v1, which never get a "matched" key, so both names must keep working forever
    # here (found by actually reproducing that CI job locally: KeyError without this fallback).
    successes = block["matched"] if "matched" in block else block["successes"]
    return f"{successes}/{block['n']}"


def alone_counts(block):
    """passed/matched/other/infra of the alone runs (Form 5 review, 4 Dec: one "Alone fail" count hid N4's
    20 different-signature failures). A schema v1 report has no other/infra counts: shown as "?"."""
    if not block:
        return "--"
    matched = block["matched"] if "matched" in block else block.get("successes", "?")
    return "/".join(str(x) for x in (block.get("passed", "?"), matched, block.get("other", "?"), block.get("infra", "?")))


def run_date(d):
    """YYYYMMDD from the execution record's file name (<UTC timestamp>-<victim>.jsonl), or None."""
    m = re.search(r"(\d{8})T\d{6}Z", d.get("execution_record_reference") or "")
    return m.group(1) if m else None


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def dates_text(dates):
    def one(x):
        return f"{int(x[6:])} {MONTHS[int(x[4:6]) - 1]} {x[:4]}"
    dates = sorted(set(d for d in dates if d))
    if not dates:
        return "run dates not recorded"
    return f"runs of {one(dates[0])}" if len(dates) == 1 else f"runs of {one(dates[0])} to {one(dates[-1])}"


def interval(block):
    if not block or block.get("lower") is None:
        return "--"
    return f"{block['lower']:.2f}--{block['upper']:.2f}"


def outcome(d):
    o = d.get("outcome", "?")
    reasons = [d["unresolved_reason"]] if d.get("unresolved_reason") else d.get("candidate_reasons") or []
    return f"{o} ({', '.join(reasons)})" if reasons else o


def resource(d):
    r = d.get("shared_resource")
    if not r:
        return "--"
    if r.get("key"):  # system property, environment variable, file path ...
        name = r["key"]
    else:             # static field
        name = f"{r.get('class', '').rsplit('.', 1)[-1]}.{r.get('field', '')}".strip(".")
    more = len(d.get("resource_edges") or []) - 1
    extra = f" (+{more} more edge{'s' if more > 1 else ''})" if more > 0 else ""
    return f"{r.get('kind', '')}: {name}{extra}"


def main():
    global REPORTS
    if len(sys.argv) == 3 and sys.argv[1] == "--reports":
        REPORTS = Path(sys.argv[2])
    elif len(sys.argv) != 1:
        sys.exit("usage: json_to_tex.py [--reports DIR]")
    rows, dates = [], []
    for case in CASES:
        path = REPORTS / f"{case}.json"
        if not path.exists():
            sys.exit(f"missing {path} - refusing to write a table with a hole in it")
        d = json.loads(path.read_text(encoding="utf-8"))
        dates.append(run_date(d))
        victim = d.get("victim")
        orig = sum(t != victim for t in d.get("original_failing_order") or [])
        red = sum(t != victim for t in d.get("reduced_sequence") or [])
        cells = [breakable(tex(x)) for x in [
            case.upper(),
            short(d.get("victim")),
            outcome(d),
            rate(d.get("reproduction")),
            interval(d.get("reproduction")),
            alone_counts(d.get("victim_alone")),
            len(d.get("polluters") or []),
        ]]
        cells.append(f"{orig} $\\to$ {red}" if orig else "--")  # LaTeX on purpose, not escaped
        cells.append(breakable(tex(resource(d))))
        rows.append(" & ".join(cells) + r" \\")

    OUT.mkdir(parents=True, exist_ok=True)
    body = "\n".join(rows)
    table = rf"""% GENERATED by mid-eval-report/scripts/json_to_tex.py from eval/reports/*.json - do not edit by hand.
{{\footnotesize\setlength{{\tabcolsep}}{{3pt}}
\begin{{longtable}}{{>{{\raggedright\arraybackslash}}p{{0.04\textwidth}}>{{\raggedright\arraybackslash}}p{{0.15\textwidth}}>{{\raggedright\arraybackslash}}p{{0.16\textwidth}}p{{0.05\textwidth}}p{{0.1\textwidth}}>{{\raggedright\arraybackslash}}p{{0.09\textwidth}}p{{0.04\textwidth}}p{{0.06\textwidth}}>{{\raggedright\arraybackslash}}p{{0.15\textwidth}}}}
\caption{{Final evidence, the eight fixture cases ({dates_text(dates)}; \texttt{{eval/reports/*.json}}; 20 runs per check, 95\% Wilson intervals). Alone: the victim's 20 runs alone as passed/matched/other/infrastructure. Order: tests before the victim (predecessors, victim excluded) in the failing order, before and after reduction}}\label{{ch8:tab:fixture-results}}\\
\toprule
Case & Victim & Outcome & Repro. & Wilson 95\% & Alone: pass/\allowbreak{{}}match/\allowbreak{{}}other/\allowbreak{{}}infra & Poll. & Order & Shared resource\\
\midrule
\endfirsthead
\toprule
Case & Victim & Outcome & Repro. & Wilson 95\% & Alone: pass/\allowbreak{{}}match/\allowbreak{{}}other/\allowbreak{{}}infra & Poll. & Order & Shared resource\\
\midrule
\endhead
{body}
\bottomrule
\end{{longtable}}
}}
"""
    (OUT / "fixture_results.tex").write_text(table, encoding="utf-8")
    print(f"wrote {OUT / 'fixture_results.tex'} ({len(rows)} cases)")


if __name__ == "__main__":
    main()
