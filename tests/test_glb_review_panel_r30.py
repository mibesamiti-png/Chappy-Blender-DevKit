"""R30 pure local navigation controls; native tests are separate."""
import ast
from pathlib import Path
import re
import unittest

PANEL = Path(__file__).resolve().parents[1] / "parts/blender/glb_review_panel_r30.py"


def state_class():
    tree = ast.parse(PANEL.read_text(encoding="utf-8"))
    allowed = {"SIDES", "REASONS", "ROW_FIELDS", "ACTIONS", "_digest", "_part",
               "normalize_projection", "LocalNavigation"}
    nodes = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in allowed for t in n.targets):
            nodes.append(n)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in allowed:
            nodes.append(n)
    ns = {"re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(PANEL), "exec"), ns)
    return ns["LocalNavigation"]


D = "a"*64
R = "1"*32


def projection():
    return dict(status="ready", baseline_review_sha256=D,
                rows=[dict(side=side, part_id="part_001", triangle_count=12, medium=0,
                           high=1, boundary_edges=0, reasons=["sampled_surface_difference"], tentative_peer="part_001")
                      for side in ("candidate", "reference")])


class GLBReviewPanelR30Tests(unittest.TestCase):
    def test_bounded_local_selection_no_peer(self):
        s = state_class()()
        self.assertTrue(s.publish(1, R, D, projection()))
        g = s.generation
        self.assertFalse(s.act(1, g, "PREVIOUS"))
        self.assertFalse(s.act(1, g, "SELECT"))
        self.assertTrue(s.act(1, g, "NEXT"))
        self.assertTrue(s.act(1, g, "SELECT"))
        self.assertEqual(s.view(1)["selected"], dict(reference=None, candidate="part_001"))
        self.assertTrue(s.act(1, g, "NEXT"))
        self.assertFalse(s.act(1, g, "NEXT"))
        self.assertTrue(s.act(1, g, "SELECT"))
        self.assertEqual(s.view(1)["selected"], dict(reference="part_001", candidate="part_001"))
        self.assertTrue(s.act(1, g, "PREVIOUS"))
        self.assertFalse(s.act(1, g, "PREVIOUS"))
        self.assertFalse(s.act(2, g, "SELECT"))
        self.assertEqual(s.view(2)["status"], "unavailable")

    def test_replaced_invalid_and_empty(self):
        s = state_class()()
        self.assertTrue(s.publish(1, R, D, projection()))
        g = s.generation
        self.assertTrue(s.act(1, g, "NEXT"))
        self.assertTrue(s.publish(1, R, D, projection()))
        self.assertFalse(s.act(1, g, "SELECT"))
        self.assertIsNone(s.view(1)["cursor"])
        self.assertFalse(s.publish(1, R, "b"*64, projection()))
        self.assertEqual(s.view(1)["status"], "unavailable")
        self.assertTrue(s.publish(1, R, D, dict(status="empty", baseline_review_sha256=D, rows=[])))
        self.assertEqual(s.view(1)["status"], "empty")
        self.assertFalse(s.act(1, s.generation, "NEXT"))

    def test_bad_projection_and_no_alias(self):
        s = state_class()()
        p = projection()
        self.assertTrue(s.publish(1, R, D, p))
        p["rows"][0]["reasons"].append("private")
        self.assertTrue(s.act(1, s.generation, "NEXT"))
        self.assertEqual(s.view(1)["current"]["reasons"], ["sampled_surface_difference"])
        v = s.view(1); v["current"]["reasons"].append("private")
        self.assertEqual(s.view(1)["current"]["reasons"], ["sampled_surface_difference"])
        for key, value in (("medium", True), ("high", float("nan")), ("part_id", "private"),
                           ("side", "unknown"), ("tentative_peer", "../path"), ("reasons", ["unknown"])):
            p = projection(); p["rows"][0][key] = value
            self.assertFalse(s.publish(1, R, D, p))
            self.assertEqual(s.view(1)["status"], "unavailable")
        p = projection(); p["rows"].append(dict(p["rows"][0]))
        self.assertFalse(s.publish(1, R, D, p))

    def test_no_external_operations(self):
        tree = ast.parse(PANEL.read_text(encoding="utf-8"))
        names = {ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
        self.assertFalse(any(x.startswith(("bpy.ops.", "open", "webbrowser.", "subprocess.")) for x in names))
