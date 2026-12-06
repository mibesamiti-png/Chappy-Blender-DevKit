"""Static R31 guide/entry-point consistency checks, no new native experiments."""
import ast
import json
from pathlib import Path
import re
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/TEST_ENVIRONMENT.md"


class R31UsageContractTests(unittest.TestCase):
    def setUp(self):
        self.guide = GUIDE.read_text(encoding="utf-8")

    def test_supported_versions_and_paths(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(project["version"], "0.17.0")
        self.assertEqual(project["requires-python"], ">=3.11,<3.14")
        for item in ("3.11", "3.12", "3.13", "4.4.3", "4.5.15", "5.2.1", "0.17.0"):
            self.assertIn(item, self.guide)
        for name in ("run_blender_tests_windows.bat", "scripts/windows_run_blender_tests.ps1",
                     "scripts/blender_make_glb_diff_parts_fixture.py", "scripts/glb_review_actual_r30_smoke.py",
                     "recipes/modular_combined.json", "parts/blender/joint_panel_bridge_r29.py",
                     "cbdk/glb_review_binding_r30.py"):
            self.assertTrue((ROOT / name).is_file(), name)
        for match in re.findall(r"\]\(([^)]+\.md)(?:#[^)]*)?\)", self.guide):
            self.assertTrue((GUIDE.parent / match).is_file(), match)

    def test_documented_cli_flags_match_parser(self):
        tree = ast.parse((ROOT / "cbdk/__main__.py").read_text(encoding="utf-8"))
        parsers = {}
        flags = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                call = node.value
                if isinstance(call.func, ast.Attribute) and call.func.attr == "add_parser" and call.args:
                    if isinstance(call.args[0], ast.Constant) and isinstance(node.targets[0], ast.Name):
                        parsers[node.targets[0].id] = call.args[0].value
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                if isinstance(node.func.value, ast.Name) and node.args and isinstance(node.args[0], ast.Constant):
                    flags.setdefault(node.func.value.id, set()).add(node.args[0].value)
        by_command = {command: flags.get(var, set()) for var, command in parsers.items()}
        commands = []
        for line in self.guide.splitlines():
            if not line.startswith("python -m cbdk "):
                continue
            command = line.split()[3]
            commands.append(command)
            self.assertIn(command, by_command)
            self.assertTrue(set(re.findall(r"--[a-z][a-z-]*", line)) <= by_command[command], line)
            if command in ("build-addon", "build-extension-preview"):
                self.assertIn("--preview-unapproved", line)
                self.assertIn("--recipe recipes/modular_combined.json", line)
        self.assertEqual(set(commands), {"part-matrix", "addon-plan", "build-addon",
                                          "extension-preflight", "build-extension-preview", "glb-diff-visualize"})
        self.assertNotIn("--target-blender", by_command["build-extension-preview"])
        recipe = json.loads((ROOT / "recipes/modular_combined.json").read_text(encoding="utf-8"))
        self.assertEqual(recipe["features"], ["object_selection", "edit_selection"])

    def test_registration_and_run_boundaries(self):
        for module in ("joint_preview", "joint_panel_bridge_r29", "glb_review_panel_r30"):
            path = ROOT / "parts/blender" / (module + ".py")
            tree = ast.parse(path.read_text(encoding="utf-8"))
            functions = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            self.assertTrue({"register", "unregister"} <= functions)
        self.assertLess(self.guide.index("joint_preview.register()"),
                        self.guide.index("joint_panel_bridge_r29.register()"))
        self.assertLess(self.guide.index("joint_panel_bridge_r29.unregister()"),
                        self.guide.index("joint_preview.unregister()"))
        for phrase in ("install_authorized=false", "観測差分なしは形状の完全一致ではありません",
                       "上記CLIだけでは自動接続されません", "BLOCKED", "実Blender GUIクリック・Undoは未検証",
                       "正式公開、部品採用、ライセンス適合、再配布は未承認"):
            self.assertIn(phrase, self.guide)
        self.assertIn("python scripts/glb_review_actual_r30_smoke.py", self.guide)
        self.assertIn("TemporaryDirectory", (ROOT / "scripts/glb_review_actual_r30_smoke.py").read_text(encoding="utf-8"))
