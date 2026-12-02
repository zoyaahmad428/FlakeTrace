import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_diagrams import lint

STYLE = "!include style.iuml\n"


def problems(body, name="d.puml"):
    path = Path(tempfile.mkdtemp()) / name
    path.write_text("@startuml\n" + body + "@enduml\n", encoding="utf-8")
    return lint(path)


class TestLint(unittest.TestCase):
    def test_clean_diagram_passes(self):
        self.assertEqual(problems(STYLE + "class A\nclass B\nA -- B : has\n"), [])

    def test_rejects_aggregation(self):
        self.assertEqual(len(problems(STYLE + "A o-- B\n")), 1)

    def test_rejects_unjustified_composition(self):
        self.assertEqual(len(problems(STYLE + "A *-- B\n")), 1)
        self.assertEqual(problems(STYLE + "' composition: B exists only inside A\nA *-- B\n"), [])

    def test_rejects_note(self):
        self.assertEqual(len(problems(STYLE + "class A\nnote right of A : text\n")), 1)

    def test_requires_style_include(self):
        self.assertEqual(len(problems("class A\n")), 1)

    def test_dot_diagram_needs_no_style_include(self):
        path = Path(tempfile.mkdtemp()) / "d.puml"
        path.write_text("@startdot\ndigraph G { a -> b }\n@enddot\n", encoding="utf-8")
        self.assertEqual(lint(path), [])
        path.write_text("@startdot dfd_context\ndigraph G { a -> b }\n@enddot\n", encoding="utf-8")
        self.assertEqual(lint(path), [])

    def test_rejects_planned_stereotype(self):
        self.assertEqual(len(problems(STYLE + "component X <<planned>>\n")), 1)

    def test_rejects_nested_include_chain(self):
        body = STYLE + "UC1 ..> UC2 : <<include>>\nUC2 ..> UC3 : <<include>>\n"
        self.assertEqual(len(problems(body)), 1)
        self.assertEqual(problems(STYLE + "UC1 ..> UC2 : <<include>>\n"), [])


if __name__ == "__main__":
    unittest.main()
