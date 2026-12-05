"""Bounded, review-only AST hints from Blender properties to geometry code."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from cbdk.glb_property_map import map_repair_plan_properties
from cbdk.glb_geometry_flow import trace_geometry_paths


def review_plan(*names):
    return {
        "schema_version": 1, "kind": "cbdk_glb_repair_plan",
        "status": "review_only", "recommendation_count": 1,
        "recommendations": [{
            "target": "Ball", "suspected_category": "part_size_parameter",
            "requires_human_parameter_mapping": True,
            "possible_parameter_families": list(names),
        }],
        "unmapped_difference_codes": [],
        "safety": {
            "edits_code": False, "applies_parameters": False,
            "runs_untrusted_addons": False, "auto_approves": False,
            "auto_merges": False, "private_geometry_required": False,
        },
    }


class GLBGeometryFlowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def source(self, text, name="private_addon.py"):
        p = self.root / name
        p.write_text(text, encoding="utf-8")
        return p

    def inspect(self, source):
        report = map_repair_plan_properties(review_plan("ball_diameter"), [source])
        matches = report["recommendations"][0]["exact_name_matches"]
        self.assertEqual(len(matches), 1)
        return matches[0]["possible_geometry_dataflow"], report

    def test_direct_property_expression_to_mesh_primitive(self):
        file = self.source(
            "import bpy\n"
            "from bpy.props import FloatProperty\n"
            "class Settings:\n"
            "    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_uv_sphere_add(radius=self.ball_diameter / 2)\n")
        evidence, report = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertEqual(evidence["operation_counts"], {"mesh_primitive": 1})
        self.assertEqual(evidence["examples"][0]["recognized_api"],
                         "bpy.ops.mesh.primitive_uv_sphere_add")
        self.assertEqual(evidence["examples"][0]["syntactic_path"], "direct_self_attribute")
        self.assertEqual(evidence["examples"][0]["line"], 6)
        self.assertFalse(evidence["geometry_effect_verified"])
        self.assertFalse(evidence["receiver_binding_verified"])
        self.assertEqual(report["static_possible_geometry_paths_found"], 1)
        self.assertFalse(report["recommendations"][0]["validated_geometry_effect"])

    def test_local_alias_to_cylinder_primitive(self):
        file = self.source(
            "import bpy as B\n"
            "from bpy.props import FloatProperty\n"
            "class Settings:\n"
            "    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        radius = self.ball_diameter / 2\n"
            "        B.ops.mesh.primitive_cylinder_add(radius=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertEqual(evidence["examples"][0]["syntactic_path"],
                         "straight_line_local_alias")

    def test_method_prefix_imports_recognize_bpy_bmesh_and_aliases(self):
        cases = [
            ("        import bpy\n", "bpy.ops.mesh.primitive_cube_add(size=radius)", "bpy.ops.mesh.primitive_cube_add"),
            ("        \"docstring\"\n        import math\n        import bpy as B\n",
             "B.ops.mesh.primitive_cylinder_add(radius=radius)", "bpy.ops.mesh.primitive_cylinder_add"),
            ("        import bmesh as BM\n",
             "BM.ops.bevel(mesh, offset=radius)", "bmesh.ops.bevel"),
        ]
        for prefix, call, expected in cases:
            with self.subTest(prefix=prefix):
                file = self.source(
                    "from bpy.props import FloatProperty\n"
                    "class Settings:\n    ball_diameter: FloatProperty()\n"
                    "    def build(self, mesh):\n" + prefix +
                    "        radius = self.ball_diameter / 2\n"
                    f"        {call}\n")
                evidence, _ = self.inspect(file)
                self.assertEqual(evidence["possible_path_count"], 1)
                self.assertEqual(evidence["examples"][0]["recognized_api"], expected)
                self.assertFalse(evidence["geometry_effect_verified"])
                self.assertFalse(evidence["receiver_binding_verified"])

    def test_method_prefix_imports_reject_ambiguous_or_nonprefix_binding(self):
        cases = [
            ("self", "        if flag:\n            import bpy as B\n", ""),
            ("self", "        x = 1\n        import bpy as B\n", ""),
            ("self", "        import bpy as B\n        B = other\n", ""),
            ("self", "        import bpy as B\n        del B\n", ""),
            ("self", "        import bpy as B\n        import math as B\n", ""),
            ("self, B", "        import bpy as B\n", ""),
            ("self", "        from fake import bpy as B\n", ""),
            ("self", "        import bpy as B\n        B.ops = other\n", ""),
            ("self", "        import bpy as B\n        try:\n            pass\n        except Exception as B:\n            pass\n", ""),
            ("self", "        import bpy as B\n        match other:\n            case B:\n                pass\n", ""),
            ("self", "        import bpy as B\n        match other:\n            case [*B]:\n                pass\n", ""),
            ("self", "        import bpy as B\n        match other:\n            case {\"x\": _, **B}:\n                pass\n", ""),
            ("self", "        import bpy as B\n", "        B = other\n"),
            ("self", "        import bpy as B\n        global B\n", ""),
        ]
        for params, prefix, suffix in cases:
            with self.subTest(params=params, prefix=prefix, suffix=suffix):
                file = self.source(
                    "from bpy.props import FloatProperty\n"
                    "class Settings:\n    ball_diameter: FloatProperty()\n"
                    f"    def build({params}):\n" + prefix +
                    "        B.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n" + suffix)
                evidence = trace_geometry_paths([file], {
                    ("source_1.py", "Settings"): {"ball_diameter"}})
                self.assertEqual(evidence["ball_diameter"]["possible_path_count"], 0)

    def test_existing_socket_fixture_method_import_is_observed(self):
        fixture = Path(__file__).parent / "fixtures" / "glb021_synthetic_settings.py"
        evidence = trace_geometry_paths([fixture], {
            ("source_1.py", "SyntheticJointSettings"): {"socket_opening_diameter"}})
        socket = evidence["socket_opening_diameter"]
        self.assertEqual(socket["possible_path_count"], 1)
        self.assertEqual(socket["examples"][0]["recognized_api"],
                         "bpy.ops.mesh.primitive_cylinder_add")
        self.assertFalse(socket["geometry_effect_verified"])

    def test_variable_reassignment_clears_alias_before_call(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        radius = self.ball_diameter\n"
            "        radius = 3\n"
            "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_ambiguous_bindings_do_not_create_geometry_paths(self):
        cases = [
            ("import bpy as B\nB = object()\n", "self", "        B.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"),
            ("import bpy as B\n", "self, B", "        B.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"),
            ("import bpy as B\n", "self", "        B = object()\n        B.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"),
            ("import bpy\n", "self, other", "        self = other\n        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"),
            ("import bpy\n", "other, self", "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"),
            ("import bpy\n", "self", "        radius = self.ball_diameter\n        radius, x = (1, 2)\n        bpy.ops.mesh.primitive_cube_add(size=radius)\n"),
            ("import bpy\n", "self", "        radius = self.ball_diameter\n        [radius, x] = [1, 2]\n        bpy.ops.mesh.primitive_cube_add(size=radius)\n"),
            ("import bpy\n", "self", "        radius = self.ball_diameter\n        del (radius,)\n        bpy.ops.mesh.primitive_cube_add(size=radius)\n"),
            ("import bpy\n", "self", "        radius = self.ball_diameter\n        import math as radius\n        bpy.ops.mesh.primitive_cube_add(size=radius)\n"),
            ("import bpy\n", "self", "        radius = self.ball_diameter\n        (radius := 2)\n        bpy.ops.mesh.primitive_cube_add(size=radius)\n"),
            ("import bpy\n", "self", "        bpy.ops.mesh.primitive_cube_add(size=lambda: self.ball_diameter)\n"),
            ("import bpy\n", "self", "        bpy.ops.mesh.primitive_cube_add(size=[self.ball_diameter for self in items])\n"),
        ]
        for imports, params, body in cases:
            with self.subTest(imports=imports, params=params, body=body):
                file = self.source(imports +
                    "from bpy.props import FloatProperty\n"
                    "class Settings:\n    ball_diameter: FloatProperty()\n"
                    f"    def build({params}):\n" + body)
                evidence = trace_geometry_paths([file],
                    {("source_1.py", "Settings"): {"ball_diameter"}})["ball_diameter"]
                self.assertEqual(evidence["possible_path_count"], 0)
                self.assertFalse(evidence["geometry_effect_verified"])

    def test_unrelated_binding_does_not_clear_valid_simple_path(self):
        file = self.source(
            "import bpy as B\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        radius = self.ball_diameter / 2\n"
            "        x, y = (1, 2)\n"
            "        B.ops.mesh.primitive_cube_add(size=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertEqual(evidence["examples"][0]["syntactic_path"],
                         "straight_line_local_alias")

    def test_transitive_straight_line_local_alias(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        a = self.ball_diameter\n"
            "        b = a / 2\n"
            "        bpy.ops.mesh.primitive_ico_sphere_add(radius=b)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)

    def test_bmesh_geometry_operator_is_recognized(self):
        file = self.source(
            "import bmesh as BM\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, mesh):\n"
            "        BM.ops.bevel(mesh, offset=self.ball_diameter)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["operation_counts"], {"bmesh_geometry_operation": 1})
        self.assertEqual(evidence["examples"][0]["recognized_api"], "bmesh.ops.bevel")

    def test_object_dimensions_assignment_is_review_hint_only(self):
        file = self.source(
            "from bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, obj):\n"
            "        obj.dimensions = (self.ball_diameter, 1, 1)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["operation_counts"], {"object_transform_assignment": 1})
        self.assertEqual(evidence["examples"][0]["recognized_api"], "object.dimensions")
        self.assertFalse(evidence["geometry_effect_verified"])

    def test_unrelated_api_in_same_function_is_not_a_link(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        print(self.ball_diameter)\n"
            "        bpy.ops.mesh.primitive_cube_add(size=1)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_unrelated_object_property_does_not_become_declared_self(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, other):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=other.ball_diameter)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_other_class_self_does_not_link(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "class Another:\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_no_bpy_import_does_not_count_fake_ops(self):
        file = self.source(
            "from bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_branch_control_flow_not_followed(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, conditional):\n"
            "        if conditional:\n"
            "            radius = self.ball_diameter\n"
            "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_earlier_alias_invalidated_by_unsupported_branch(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, conditional):\n"
            "        radius = self.ball_diameter\n"
            "        if conditional:\n            radius = 1\n"
            "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_agreeing_if_else_tracks_branch_alias(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, conditional):\n"
            "        if conditional:\n"
            "            radius = self.ball_diameter / 2\n"
            "        else:\n"
            "            radius = self.ball_diameter * 0.4\n"
            "        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius)\n")
        evidence, report = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertEqual(evidence["examples"][0]["syntactic_path"],
                         "consistent_branch_local_alias")
        self.assertFalse(evidence["limited_to_straight_line_method_statements"])
        self.assertFalse(evidence["geometry_effect_verified"])
        self.assertEqual(report["static_possible_geometry_paths_found"], 1)

    def test_agreeing_branch_provenance_survives_transitive_alias_and_modifier(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, conditional, modifier):\n"
            "        base = self.ball_diameter\n"
            "        if conditional:\n"
            "            radius = base / 2\n"
            "            width = radius + 1\n"
            "        else:\n"
            "            width = self.ball_diameter * 2\n"
            "        final = width / 3\n"
            "        final += 1\n"
            "        modifier.width = final\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertEqual(evidence["examples"][0]["syntactic_path"],
                         "consistent_branch_local_alias")
        self.assertEqual(evidence["operation_counts"],
                         {"possible_modifier_setting_assignment": 1})

    def test_branch_join_rejects_ambiguous_or_unsupported_paths(self):
        branches = [
            "        if flag:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = 1\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.other_size\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter + self.other_size\n",
            "        if check():\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = transform(self.ball_diameter)\n"
            "        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "            return\n        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "        elif other:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "            modifier.width = radius\n"
            "        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter\n"
            "        radius = 1\n",
            "        if flag:\n" + "            radius = self.ball_diameter\n" * 9 +
            "        else:\n            radius = self.ball_diameter\n",
            "        if flag:\n            radius = " +
            " + ".join(["self.ball_diameter"] * 70) +
            "\n        else:\n            radius = self.ball_diameter\n",
        ]
        for branch in branches:
            with self.subTest(branch=branch):
                file = self.source(
                    "import bpy\nfrom bpy.props import FloatProperty\n"
                    "class Settings:\n    ball_diameter: FloatProperty()\n"
                    "    other_size: FloatProperty()\n"
                    "    def build(self, flag, modifier):\n"
                    "        radius = self.ball_diameter\n" + branch +
                    "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
                evidence = trace_geometry_paths([file], {
                    ("source_1.py", "Settings"): {"ball_diameter", "other_size"}})
                self.assertTrue(all(row["possible_path_count"] == 0
                                    for row in evidence.values()))
                self.assertTrue(evidence["ball_diameter"]["limited_to_straight_line_method_statements"])

    def test_branch_control_dependency_and_unassigned_alias_are_not_promoted(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        prior = self.ball_diameter\n"
            "        if self.ball_diameter:\n"
            "            radius = 2\n"
            "        else:\n"
            "            radius = 3\n"
            "        bpy.ops.mesh.primitive_cube_add(size=radius)\n"
            "        bpy.ops.mesh.primitive_cube_add(size=prior)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_branch_mode_flag_uses_all_events_before_example_cap(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, flag):\n" +
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n" * 12 +
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter / 2\n"
            "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 13)
        self.assertTrue(evidence["examples_truncated"])
        self.assertFalse(evidence["limited_to_straight_line_method_statements"])

    def helper_trace(self, caller, helper, *, extra="", imports="import bpy\n"):
        file = self.source(
            imports + "from bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    other_size: FloatProperty()\n"
            "    def build(self, other, flag):\n" + caller + helper + extra)
        return trace_geometry_paths([file], {
            ("source_1.py", "Settings"): {"ball_diameter", "other_size"}})

    def test_one_hop_helper_tracks_only_used_positional_parameter(self):
        evidence = self.helper_trace(
            "        size = self.ball_diameter / 2\n"
            "        self.make(size, self.other_size)\n",
            "    def make(self, radius, unused):\n"
            "        diameter = radius * 2\n"
            "        bpy.ops.mesh.primitive_cube_add(size=diameter)\n")
        ball = evidence["ball_diameter"]
        self.assertEqual(ball["possible_path_count"], 1)
        self.assertEqual(evidence["other_size"]["possible_path_count"], 0)
        hit = ball["examples"][0]
        self.assertEqual(hit["syntactic_path"], "same_class_helper_argument")
        self.assertEqual(hit["recognized_api"], "bpy.ops.mesh.primitive_cube_add")
        self.assertEqual(hit["function_name"], "build")
        self.assertEqual(hit["line"], 8)
        self.assertFalse(ball["limited_to_straight_line_method_statements"])
        self.assertFalse(hit["receiver_binding_verified"])
        self.assertFalse(hit["geometry_effect_verified"])

    def test_one_hop_helper_supports_branch_argument_and_bmesh(self):
        evidence = self.helper_trace(
            "        if flag:\n            radius = self.ball_diameter\n"
            "        else:\n            radius = self.ball_diameter / 2\n"
            "        self.make(radius, other)\n",
            "    def make(self, radius, mesh):\n"
            "        BM.ops.bevel(mesh, offset=radius)\n",
            imports="import bmesh as BM\n")
        ball = evidence["ball_diameter"]
        self.assertEqual(ball["possible_path_count"], 1)
        self.assertEqual(ball["operation_counts"], {"bmesh_geometry_operation": 1})
        self.assertEqual(ball["examples"][0]["syntactic_path"], "same_class_helper_argument")

    def test_helper_call_shape_is_strict(self):
        helper = ("    def make(self, radius):\n"
                  "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        callers = [
            "        other.make(self.ball_diameter)\n",
            "        self.make(radius=self.ball_diameter)\n",
            "        self.make(*(self.ball_diameter,))\n",
            "        self.make(self.ball_diameter, 2)\n",
            "        self.make(transform(self.ball_diameter))\n",
            "        self.make(1)\n",
            "        result = self.make(self.ball_diameter)\n",
            "        if flag:\n            self.make(self.ball_diameter)\n",
            "        self.make = other\n        self.make(self.ball_diameter)\n",
        ]
        for caller in callers:
            with self.subTest(caller=caller):
                evidence = self.helper_trace(caller, helper)
                self.assertEqual(evidence["ball_diameter"]["possible_path_count"], 0)

    def test_helper_definition_shape_and_binding_are_strict(self):
        call = "        self.make(self.ball_diameter)\n"
        simple = ("    def make(self, radius):\n"
                  "        bpy.ops.mesh.primitive_cube_add(size=radius)\n")
        helpers = [
            "    @staticmethod\n" + simple,
            simple + simple,
            simple + "    make = other\n",
            simple.replace("self, radius", "self, radius=1"),
            simple.replace("self, radius", "self, *radius"),
            simple.replace("self, radius", "self, *, radius"),
            simple.replace("def make", "async def make"),
            simple.replace("        bpy.", "        radius = 1\n        bpy."),
            simple.replace("        bpy.", "        bpy = other\n        bpy."),
            simple.replace("size=radius", "size=unrelated"),
            simple.replace("size=radius", "size=transform(radius)"),
            simple.replace("        bpy.", "        self.make(radius)\n        bpy."),
            simple.replace("        bpy.", "        if radius:\n            bpy."),
            simple.replace("        bpy.", "        radius = radius + 1\n" * 8 + "        bpy."),
            simple.replace("size=radius", "size=" + " + ".join(["radius"] * 70)),
        ]
        for helper in helpers:
            with self.subTest(helper=helper):
                evidence = self.helper_trace(call, helper)
                self.assertEqual(evidence["ball_diameter"]["possible_path_count"], 0)
        evidence = self.helper_trace(call, simple,
            extra="    def change(self, other):\n        self.make = other\n")
        self.assertEqual(evidence["ball_diameter"]["possible_path_count"], 0)

    def test_helper_call_sites_are_separate_and_example_cap_preserves_flag(self):
        evidence = self.helper_trace(
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n" * 12 +
            "        self.make(self.ball_diameter)\n" * 2,
            "    def make(self, size):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=size)\n")
        ball = evidence["ball_diameter"]
        self.assertEqual(ball["possible_path_count"], 14)
        self.assertTrue(ball["examples_truncated"])
        self.assertFalse(ball["limited_to_straight_line_method_statements"])

    def test_nested_function_is_not_inlined(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        def helper():\n"
            "            bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n"
            "        return helper()\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_dynamic_call_name_is_not_guessed(self):
        file = self.source(
            "from bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self, f):\n"
            "        f(self.ball_diameter)\n")
        evidence, _ = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 0)

    def test_provenance_is_anonymized_and_no_source_executed(self):
        marker = self.root / "must_not_exist"
        private_value = "PRIVATE_CUTTER_KEY_NOT_FOR_GITHUB"
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            f"open({str(marker)!r}, 'w').write('BAD')\n"
            "class Settings:\n"
            f"    ball_diameter: FloatProperty(description={private_value!r})\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n")
        evidence, report = self.inspect(file)
        serialized = json.dumps(report)
        self.assertEqual(evidence["possible_path_count"], 1)
        self.assertFalse(marker.exists())
        self.assertNotIn(private_value, serialized)
        self.assertNotIn(str(self.root), serialized)
        self.assertNotIn("private_addon.py", serialized)
        self.assertEqual(evidence["examples"][0]["source_label"], "source_1.py")
        self.assertFalse(report["safety"]["source_executed"])

    def test_examples_capped_total_not_lost(self):
        code = ("        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n" * 16)
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n" + code)
        evidence, report = self.inspect(file)
        self.assertEqual(evidence["possible_path_count"], 16)
        self.assertEqual(len(evidence["examples"]), 12)
        self.assertTrue(evidence["examples_truncated"])
        self.assertEqual(report["static_possible_geometry_paths_found"], 16)

    def test_property_is_not_invented_from_non_declared_name(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    another_field: FloatProperty()\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n")
        report = map_repair_plan_properties(review_plan("ball_diameter"), [file])
        self.assertEqual(report["static_possible_geometry_paths_found"], 0)
        self.assertFalse(report["recommendations"][0]["has_declared_name_match"])

    def test_cross_file_property_names_not_assumed_same_instance(self):
        a = self.source(
            "from bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n", "one.py")
        b = self.source(
            "import bpy\n"
            "class Settings:\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n", "two.py")
        report = map_repair_plan_properties(review_plan("ball_diameter"), [a, b])
        match = report["recommendations"][0]["exact_name_matches"][0]
        self.assertEqual(match["possible_geometry_dataflow"]["possible_path_count"], 0)

    def test_source_determinism(self):
        file = self.source(
            "import bpy\nfrom bpy.props import FloatProperty\n"
            "class Settings:\n    ball_diameter: FloatProperty()\n"
            "    def build(self):\n"
            "        radius = self.ball_diameter / 2\n"
            "        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius)\n")
        first = map_repair_plan_properties(review_plan("ball_diameter"), [file])
        self.assertEqual(first, map_repair_plan_properties(review_plan("ball_diameter"), [file]))
        self.assertFalse(first["recommendations"][0]["exact_name_matches"][0]
                         ["possible_geometry_dataflow"]["geometry_effect_verified"])

    def test_direct_trace_requires_explicit_declaration_scope(self):
        file = self.source(
            "import bpy\nclass Settings:\n"
            "    def build(self):\n"
            "        bpy.ops.mesh.primitive_cube_add(size=self.ball_diameter)\n")
        out = trace_geometry_paths([file], {})
        self.assertEqual(out, {})


if __name__ == "__main__":
    unittest.main()
