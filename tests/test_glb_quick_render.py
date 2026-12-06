from __future__ import annotations

import json
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from cbdk.glb_quick_render import (
    EXPECTED_QUICK_VIEWS,
    GLBQuickRenderError,
    _load_optional_dependencies,
    _validate_budget,
    _view_definitions,
    quick_render_glb,
)


def make_glb(path: Path, doc: dict):
    raw = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    raw += b" " * ((4 - len(raw) % 4) % 4)
    body = struct.pack("<II", len(raw), 0x4E4F534A) + raw
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


class GLBQuickRenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_has_same_seven_evidence_views_as_blender_renderer(self):
        self.assertEqual(set(_view_definitions()), EXPECTED_QUICK_VIEWS)

    def test_budget_rejects_large_mesh_before_rendering(self):
        with self.assertRaisesRegex(GLBQuickRenderError, "face limit"):
            _validate_budget([{"vertex_count": 3, "face_count": 250_001}])

    def test_missing_optional_dependency_is_controlled(self):
        with patch("cbdk.glb_quick_render.importlib.import_module", side_effect=ImportError("x")):
            with self.assertRaisesRegex(GLBQuickRenderError, "optional dependencies"):
                _load_optional_dependencies()

    @unittest.skipUnless(
        all(importlib.util.find_spec(name) is not None
            for name in ("numpy", "trimesh", "matplotlib")),
        "optional GLB preview dependencies not installed",
    )
    def test_real_glb_preview_converts_view_frame_and_preserves_raw_bounds(self):
        import trimesh

        # Unequal extents and nonzero offset expose both axis swap and sign.
        source = self.root / "asymmetric.glb"
        scene = trimesh.Scene()
        scene.add_geometry(
            trimesh.creation.box(extents=[2, 4, 6]),
            node_name="asym",
            transform=trimesh.transformations.translation_matrix([1, 3, 5]),
        )
        source.write_bytes(scene.export(file_type="glb"))
        before = source.read_bytes()
        result = quick_render_glb(source, self.root / "out", resolution=256)
        report = json.loads(Path(result["metadata"]).read_text(encoding="utf-8"))
        self.assertEqual(report["schema_version"], 2)
        self.assertEqual(report["bounds_coordinate_system"], "gltf_y_up")
        self.assertEqual(report["view_coordinate_system"], "blender_z_up")
        self.assertEqual(report["bounds"], {
            "min": [0, 1, 2], "max": [2, 5, 8],
            "center": [1, 3, 5], "size": [2, 4, 6],
        })
        self.assertEqual(report["view_bounds"], {
            "min": [0, -8, 1], "max": [2, -2, 5],
            "center": [1, -5, 3], "size": [2, 6, 4],
        })
        self.assertEqual(report["objects"][0]["view_bounds"], report["view_bounds"])
        self.assertEqual(report["fidelity"], "fallback_not_blender")
        self.assertEqual({Path(p).name for p in result["views"]}, EXPECTED_QUICK_VIEWS)
        for path in result["views"]:
            self.assertGreater(Path(path).stat().st_size, 0)
        self.assertEqual(len(result["object_thumbnails"]), 1)
        self.assertEqual(source.read_bytes(), before)

    def test_external_uri_is_rejected_before_optional_loader(self):
        source = self.root / "external.glb"
        make_glb(source, {
            "asset": {"version": "2.0"},
            "buffers": [{"byteLength": 12, "uri": "other.bin"}],
        })
        with patch("cbdk.glb_quick_render._load_optional_dependencies") as deps:
            with self.assertRaisesRegex(GLBQuickRenderError, "external URI"):
                quick_render_glb(source, self.root / "out")
        deps.assert_not_called()


if __name__ == "__main__":
    unittest.main()
