import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import json_to_tex

REPO = Path(__file__).resolve().parents[2]


def generate(reports):
    out = Path(tempfile.mkdtemp())
    json_to_tex.REPORTS, json_to_tex.OUT = Path(reports), out
    old = sys.argv
    sys.argv = ["json_to_tex.py"]
    try:
        json_to_tex.main()
    finally:
        sys.argv = old
    return (out / "fixture_results.tex").read_text(encoding="utf-8")


class TestFixtureTable(unittest.TestCase):
    def test_every_fixture_case_has_a_row(self):
        table = generate(REPO / "eval" / "reports")
        for case in ["F1", "F2", "F3", "F4", "N1", "N2", "N3", "N4"]:
            self.assertIn(f"\n{case} & ", table)

    def test_candidate_outcome_shows_its_reasons(self):
        reports = Path(tempfile.mkdtemp())
        for f in (REPO / "eval" / "reports").glob("[fn][0-9].json"):
            shutil.copy(f, reports)
        f1 = json.loads((reports / "f1.json").read_text(encoding="utf-8"))
        f1["outcome"], f1["candidate_reasons"] = "CANDIDATE", ["BELOW_REPLAY_THRESHOLD"]
        (reports / "f1.json").write_text(json.dumps(f1), encoding="utf-8")
        table = generate(reports)
        row = next(line for line in table.splitlines() if line.startswith("F1 & "))
        self.assertIn("BELOW", row)


if __name__ == "__main__":
    unittest.main()
