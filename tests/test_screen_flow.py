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
    if case == "questions":
        m.question("SQ-9", "Show <details>?", screens=["B", "A"])
        m.question("SQ-10", "Go back?", screens=["A"], decision="Yes & close")
    if case == "unknown":
        m.question("SQ-9", "Where?", screens=["P"])
    if case != "stage1":
        m.set_tokens(**(dict(shade=[]) if case == "tokens" else dict(color=[("ink", "#fff", "text")], spacing=[("8", "gaps")])))
        m.sheet("P", "P", '<a class="hot" href="#A">x</a>' if case == "sheet" else '<div data-name="Part"></div>', 100)
    m.build([("f", [["A"]] if case == "row" else ["A", "B"] if case == "flat" else [["A", None], [None, "B"]])], __file__)
""")
SPEC = "## Screens\n\n| Screen | User stories | Visible states | Mock |\n|---|---|---|---|\n| A | 1 | x | [mock](mock/index.html#{}) |\n"


class Pack(unittest.TestCase):
    def test_lines_keep_order_and_approach_the_aspect(self):
        from screen_flow import pack
        self.assertEqual(pack([(100, 100)] * 4, 0, aspect=1.0), [[0, 1], [2, 3]])
        self.assertEqual(pack([(100, 400), (100, 400)], 0, aspect=0.5), [[0, 1]])


class Build(unittest.TestCase):
    def run_gen(self, case, spec_target=None, canvas=False):
        d = Path(tempfile.mkdtemp())
        (d / "mock").mkdir()
        (d / "mock/gen.py").write_text(GEN)
        if spec_target == "no-screens":
            (d / "spec.md").write_text("# Spec\n\n## Requirements\n")
        elif spec_target:
            (d / "spec.md").write_text(SPEC.format(spec_target))
        args = [sys.executable, str(d / "mock/gen.py"), case] + (["--canvas", str(d / "canvas")] if canvas else [])
        return d, subprocess.run(args, capture_output=True, text=True)

    def test_consistent_mock_builds_both_outputs(self):
        d, r = self.run_gen("ok", spec_target="A", canvas=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (d / "mock/index.html").read_text()
        self.assertIn('href="#B"', html)
        self.assertIn('{"A": [{"to": "B", "label": "go", "kind": "tap"}], "B": [{"to": "A", "label": "outside", "kind": "back"}]}', html)
        self.assertIn('grid-template-columns:repeat(2,var(--w))', html)
        for page in ('id="sf-flows"', 'id="sf-components" hidden', 'id="sf-tokens" hidden', '<script type="application/json" id="sf-colors">{"ink": "#fff"}</script>'):
            self.assertIn(page, html)
        idx = json.loads((d / "canvas/project/canvas.json").read_text())
        self.assertEqual([p["id"] for p in idx["pages"]], ["flows", "components", "tokens"])
        self.assertEqual((idx["boards"]["P.dc.html"]["page"], idx["boards"]["Tokens.dc.html"]["page"]), ("components", "tokens"))
        self.assertIn('href="B.dc.html"', (d / "canvas/project/A.dc.html").read_text())
        b = json.loads((d / "canvas/project/canvas.json").read_text())["boards"]["B.dc.html"]
        self.assertEqual((b["x"], b["y"]), (390 + 80, 844 + 160))

    def test_questions_link_to_map_locations_and_keep_decisions(self):
        d, r = self.run_gen("questions")
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (d / "mock/index.html").read_text()
        self.assertIn('placeholder="Screen or SQ-9 · 2 questions"', html)
        self.assertEqual(html.count("Show &lt;details&gt;?"), 1)
        for output in ('role="combobox"', 'href="#sq-9"', 'SQ-9', 'data-screens="B A"', 'class="sf-question"', 'class="sf-decision"', 'class="sf-summary"',
                       'Previous screen', 'Next screen', 'f › B', 'f › A',
                       'href="#sq-10"', 'Decided', 'Yes &amp; close', 'href="#sf-find/B"', 'href="#B"'):
            self.assertIn(output, html)

    def test_stage_one_shows_only_the_flows(self):
        d, r = self.run_gen("stage1", canvas=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (d / "mock/index.html").read_text()
        self.assertIn('id="sf-flows"', html)
        self.assertIn('placeholder="Find a screen"', html)
        self.assertIn('href="#sf-find/A"', html)
        self.assertNotIn('href="#sq-', html)
        for absent in ('id="sf-components"', 'id="sf-tokens"', '<a href="#sf-flows">'):
            self.assertNotIn(absent, html)
        self.assertEqual([p["id"] for p in json.loads((d / "canvas/project/canvas.json").read_text())["pages"]], ["flows"])

    def test_each_mismatch_stops_the_build(self):
        for case, spec, message in [("table", None, "drawn, not in the table"), ("sheet", None, "sheets stay inert"),
                                    ("row", None, "in no flow"), ("flat", None, "a grid is a list of rows"), ("ok", "Z", "links screens that do not exist"),
                                    ("ok", "no-screens", "no '## Screens' section"), ("kind", None, "'close'"), ("css", None, "sf- classes belong to the page"),
                                    ("unknown", None, "SQ-9"), ("tokens", None, "set_tokens takes")]:
            with self.subTest(case=case, spec=spec):
                _, r = self.run_gen(case, spec_target=spec)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(message, r.stderr)


if __name__ == "__main__":
    unittest.main()
