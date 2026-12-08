import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "scripts/python"
sys.path.insert(0, str(LIB))
GEN = textwrap.dedent(f"""
    import sys; sys.path.insert(0, {str(LIB)!r})
    from screen_flow import Mock
    case = sys.argv.pop(1)
    m = Mock("t", "t", dict(canvas="#000", fg="#fff", muted="#aaa", accent="#9bf", border="#333"), "sans-serif", ".sf-map{{zoom:2}}" if case == "css" else "", "2026-01-01T00:00:00Z")
    m.screen("A", "A", '<a class="hot" href="#B">go</a>', [] if case == "table" else [("go", "#B")])
    m.screen("B", "B", '<a class="hot" href="#A">back</a>', [("outside", "#A", "close" if case == "kind" else "back")])
    m.sheet("P", "P", '<a class="hot" href="#A">x</a>' if case == "sheet" else "<div></div>", 100, "parts")
    m.build([("f", [["A"]] if case == "row" else ["A", "B"] if case == "flat" else [["A", None], [None, "B"]])], __file__)
""")
PLAN = "## Screens\n\n| Screen | User stories | Visible states | Mock |\n|---|---|---|---|\n| A | 1 | x | [mock](mock/index.html#{}) |\n"


class Pack(unittest.TestCase):
    def test_lines_keep_order_and_approach_the_aspect(self):
        from screen_flow import pack
        self.assertEqual(pack([(100, 100)] * 4, 0, aspect=1.0), [[0, 1], [2, 3]])
        self.assertEqual(pack([(100, 400), (100, 400)], 0, aspect=0.5), [[0, 1]])


class Build(unittest.TestCase):
    def run_gen(self, case, plan_target=None, canvas=False):
        d = Path(tempfile.mkdtemp())
        (d / "mock").mkdir()
        (d / "mock/gen.py").write_text(GEN)
        if plan_target == "no-screens":
            (d / "plan.md").write_text("# Plan\n\n## Summary\n")
        elif plan_target:
            (d / "plan.md").write_text(PLAN.format(plan_target))
        args = [sys.executable, str(d / "mock/gen.py"), case] + (["--canvas", str(d / "canvas")] if canvas else [])
        return d, subprocess.run(args, capture_output=True, text=True)

    def test_consistent_mock_builds_both_outputs(self):
        d, r = self.run_gen("ok", plan_target="A", canvas=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (d / "mock/index.html").read_text()
        self.assertIn('href="#B"', html)
        self.assertIn('{"A": [{"to": "B", "label": "go", "kind": "tap"}], "B": [{"to": "A", "label": "outside", "kind": "back"}]}', html)
        self.assertIn('grid-template-columns:repeat(2,var(--w))', html)
        self.assertIn('href="B.dc.html"', (d / "canvas/project/A.dc.html").read_text())
        b = json.loads((d / "canvas/project/canvas.json").read_text())["boards"]["B.dc.html"]
        self.assertEqual((b["x"], b["y"]), (390 + 80, 844 + 160))

    def test_each_mismatch_stops_the_build(self):
        for case, plan, message in [("table", None, "drawn, not in the table"), ("sheet", None, "sheets stay inert"),
                                    ("row", None, "in no flow"), ("flat", None, "a grid is a list of rows"), ("ok", "Z", "links screens that do not exist"),
                                    ("ok", "no-screens", "no '## Screens' section"), ("kind", None, "'close'"), ("css", None, "sf- classes belong to the page")]:
            with self.subTest(case=case, plan=plan):
                _, r = self.run_gen(case, plan_target=plan)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(message, r.stderr)


if __name__ == "__main__":
    unittest.main()
