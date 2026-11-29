from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from cbdk.glb_compare import (
    SceneComparisonError,
    compare_scene_metadata,
    write_scene_comparison,
)


def obj(name, center, size, *, vertices=8, edges=12, polygons=6):
    half = [x * 0.5 for x in size]
    return {
        "name": name,
        "vertices": vertices,
        "edges": edges,
        "polygons": polygons,
        "dimensions": list(size),
        "world_matrix": [
            [1, 0, 0, center[0]],
            [0, 1, 0, center[1]],
            [0, 0, 1, center[2]],
            [0, 0, 0, 1],
        ],
        "world_bounds": {
            "min": [c - h for c, h in zip(center, half)],
            "max": [c + h for c, h in zip(center, half)],
            "center": list(center),
            "size": list(size),
        },
    }


def silhouette(cells, *, grid=8):
    total = grid * grid
    packed = bytearray((total + 7) // 8)
    for index in cells:
        packed[index // 8] |= 1 << (index % 8)
    return {
        "available": True,
        "grid_size": grid,
        "bits_hex": packed.hex(),
        "filled_cells": len(set(cells)),
    }


def scene(objects, *, name="model.glb", corrected=False):
    mins = [min(o["world_bounds"]["min"][i] for o in objects) for i in range(3)]
    maxs = [max(o["world_bounds"]["max"][i] for o in objects) for i in range(3)]
    return {
        "schema_version": 4 if corrected else 3,
        **({"silhouette_camera_revision": "view_layer_sync_v1"} if corrected else {}),
        "kind": "cbdk_glb_blender_scene_metadata",
        "source_name": name,
        "object_count": len(objects),
        "bounds": {
            "min": mins,
            "max": maxs,
            "center": [(a + b) * 0.5 for a, b in zip(mins, maxs)],
            "size": [b - a for a, b in zip(mins, maxs)],
        },
        "objects": objects,
    }


class GLBCompareTests(unittest.TestCase):
    def test_identical_shape_passes(self):
        a = scene([obj("A", [0, 0, 0], [2, 2, 2]), obj("B", [3, 0, 0], [1, 1, 1])])
        result = compare_scene_metadata(a, a)
        self.assertTrue(result["passed"])
        self.assertEqual(result["summary"]["matched_objects"], 2)
        self.assertEqual(result["summary"]["errors"], 0)

    def test_dimension_drift_fails_with_specific_diagnostic(self):
        ref = scene([obj("Socket", [0, 0, 0], [2, 2, 2])])
        cand = scene([obj("Socket", [0, 0, 0], [2.3, 2, 2])])
        result = compare_scene_metadata(ref, cand, dimension_rel_tol=0.05, scene_rel_tol=0.2)
        self.assertFalse(result["passed"])
        self.assertIn("object_dimensions", {x["code"] for x in result["differences"]})

    def test_geometry_fallback_matches_renamed_part(self):
        ref = scene([obj("Socket_L", [1, 0, 0], [2, 3, 4])])
        cand = scene([obj("GeneratedPart", [1, 0, 0], [2, 3, 4])])
        result = compare_scene_metadata(ref, cand, profile="shape")
        self.assertTrue(result["passed"])
        self.assertEqual(result["matches"][0]["match"], "geometry")
        self.assertIn("object_name_fallback", {x["code"] for x in result["differences"]})

    def test_strict_profile_rejects_renamed_part(self):
        ref = scene([obj("Socket_L", [0, 0, 0], [2, 2, 2])])
        cand = scene([obj("GeneratedPart", [0, 0, 0], [2, 2, 2])])
        result = compare_scene_metadata(ref, cand, profile="strict")
        self.assertFalse(result["passed"])

    def test_shape_profile_allows_topology_change_as_info(self):
        ref = scene([obj("Body", [0, 0, 0], [2, 2, 2], vertices=8)])
        cand = scene([obj("Body", [0, 0, 0], [2, 2, 2], vertices=100)])
        result = compare_scene_metadata(ref, cand, profile="shape")
        self.assertTrue(result["passed"])
        topo = next(x for x in result["differences"] if x["code"] == "object_topology")
        self.assertEqual(topo["severity"], "info")

    def test_missing_major_part_fails(self):
        ref = scene([
            obj("Body", [0, 0, 0], [4, 4, 4]),
            obj("Hinge", [5, 0, 0], [2, 2, 2]),
        ])
        cand = scene([obj("Body", [0, 0, 0], [4, 4, 4])])
        result = compare_scene_metadata(ref, cand, scene_rel_tol=1.0)
        self.assertFalse(result["passed"])
        self.assertIn("missing_reference_object", {x["code"] for x in result["differences"]})

    def test_invalid_duplicate_names_rejected(self):
        bad = scene([obj("A", [0, 0, 0], [1, 1, 1]), obj("A", [2, 0, 0], [1, 1, 1])])
        with self.assertRaises(SceneComparisonError):
            compare_scene_metadata(bad, bad)


    def test_scene_silhouette_detects_same_bounds_different_outline(self):
        ref = scene([obj("Body", [0, 0, 0], [2, 2, 2])], corrected=True)
        cand = scene([obj("Body", [0, 0, 0], [2, 2, 2])], corrected=True)
        ref["silhouettes"] = {"front.png": silhouette([0, 1, 8, 9])}
        cand["silhouettes"] = {"front.png": silhouette([0, 1, 2, 8, 9, 10])}
        result = compare_scene_metadata(ref, cand, silhouette_iou_min=0.8)
        self.assertFalse(result["passed"])
        self.assertIn("scene_silhouette", {x["code"] for x in result["differences"]})

    def test_object_silhouette_pinpoints_part(self):
        ref_obj = obj("Socket", [0, 0, 0], [2, 2, 2])
        cand_obj = obj("Socket", [0, 0, 0], [2, 2, 2])
        ref_obj["silhouettes"] = {"iso.png": silhouette([0, 1, 8, 9])}
        cand_obj["silhouettes"] = {"iso.png": silhouette([0, 1, 2, 8, 9, 10])}
        result = compare_scene_metadata(
            scene([ref_obj], corrected=True), scene([cand_obj], corrected=True), silhouette_iou_min=0.8
        )
        self.assertFalse(result["passed"])
        diff = next(x for x in result["differences"] if x["code"] == "object_silhouette")
        self.assertEqual(diff["metrics"]["reference_object"], "Socket")
        self.assertEqual(diff["metrics"]["view"], "iso.png")

    def test_identical_silhouette_passes(self):
        ref_obj = obj("A", [0, 0, 0], [1, 1, 1])
        cand_obj = obj("A", [0, 0, 0], [1, 1, 1])
        sig = silhouette([0, 1, 8, 9])
        ref_obj["silhouettes"] = {"front.png": sig}
        cand_obj["silhouettes"] = {"front.png": sig}
        ref = scene([ref_obj], corrected=True); cand = scene([cand_obj], corrected=True)
        ref["silhouettes"] = {"front.png": sig}
        cand["silhouettes"] = {"front.png": sig}
        result = compare_scene_metadata(ref, cand)
        self.assertTrue(result["passed"])
        self.assertEqual(result["summary"]["scene_silhouette_iou"]["front.png"], 1.0)

    def test_rejects_malformed_silhouette_hex_length(self):
        ref = scene([obj("A", [0, 0, 0], [1, 1, 1])], corrected=True)
        cand = scene([obj("A", [0, 0, 0], [1, 1, 1])], corrected=True)
        ref["silhouettes"] = {
            "front.png": {"available": True, "grid_size": 8, "bits_hex": "00", "filled_cells": 0}
        }
        with self.assertRaises(SceneComparisonError):
            compare_scene_metadata(ref, cand)

    def test_writes_comparison_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = scene([obj("A", [0, 0, 0], [1, 1, 1])])
            ref = root / "ref.json"; cand = root / "cand.json"; out = root / "compare.json"
            ref.write_text(json.dumps(data), encoding="utf-8")
            cand.write_text(json.dumps(data), encoding="utf-8")
            result = write_scene_comparison(ref, cand, out)
            self.assertTrue(result["passed"])
            self.assertTrue(out.is_file())
            self.assertTrue(json.loads(out.read_text())["passed"])



    def test_fix205_legacy_bounds_only_is_not_silhouette_evidence(self):
        a = scene([obj("A", [0,0,0], [1,2,3])])
        result = compare_scene_metadata(a,a,profile="strict")
        self.assertTrue(result["passed"])
        self.assertEqual(result["summary"]["scene_silhouette_iou"], {})
        self.assertFalse(result["evidence"]["scene_silhouettes_compared"])
        self.assertFalse(result["evidence"]["object_silhouettes_available"])
        self.assertIsNone(result["evidence"]["silhouette_camera_revision"])
        self.assertNotIn("silhouette_iou",result["matches"][0])

    def test_fix205_reject_legacy_and_mixed_scene_or_part_masks(self):
        for part in (False,True):
            for left_mark,right_mark in ((False,False),(False,True),(True,False)):
                with self.subTest(part=part,left=left_mark,right=right_mark):
                    a=scene([obj("A",[0,0,0],[1,2,3])],corrected=left_mark)
                    b=scene([obj("A",[0,0,0],[1,2,3])],corrected=right_mark)
                    for data in (a,b):
                        target=data["objects"][0] if part else data
                        target["silhouettes"]={"front.png":silhouette([0,1,8,9])}
                    with self.assertRaisesRegex(SceneComparisonError,"provenance"):
                        compare_scene_metadata(a,b)

    def test_fix205_unknown_revision_and_one_sided_masks_fail_closed(self):
        for value in (None,True,4,"","view_layer_sync_v2",[],{}):
            a=scene([obj("A",[0,0,0],[1,2,3])],corrected=True)
            b=scene([obj("A",[0,0,0],[1,2,3])],corrected=True)
            a["silhouette_camera_revision"]=value
            with self.assertRaisesRegex(SceneComparisonError,"unknown silhouette camera revision"):
                compare_scene_metadata(a,b)
        a=scene([obj("A",[0,0,0],[1,2,3])],corrected=True)
        b=scene([obj("A",[0,0,0],[1,2,3])])
        a["silhouettes"]={"front.png":silhouette([0,1])}
        for left,right in ((a,b),(b,a)):
            with self.assertRaisesRegex(SceneComparisonError,"provenance"):
                compare_scene_metadata(left,right)

    def test_fix205_corrected_provenance_and_no_false_unavailable_score(self):
        a=scene([obj("A",[0,0,0],[1,2,3])],corrected=True)
        a["silhouettes"]={"front.png":silhouette([0,1])}
        a["objects"][0]["silhouettes"]={"iso.png":silhouette([0,1,8])}
        result=compare_scene_metadata(a,a)
        self.assertTrue(result["passed"])
        self.assertEqual(result["evidence"]["silhouette_camera_revision"],"view_layer_sync_v1")
        self.assertEqual(result["summary"]["scene_silhouette_iou"],{"front.png":1.0})
        self.assertEqual(result["matches"][0]["silhouette_iou"],{"iso.png":1.0})
        a["silhouettes"]={"front.png":{"available":False,"reason":"triangle_limit"}}
        a["objects"][0]["silhouettes"]={"iso.png":None}
        result=compare_scene_metadata(a,a)
        self.assertEqual(result["summary"]["scene_silhouette_iou"],{})
        self.assertFalse(result["evidence"]["scene_silhouettes_compared"])
        self.assertNotIn("silhouette_iou",result["matches"][0])

    def test_fix205_failed_file_compare_does_not_replace_historical_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a=scene([obj("A",[0,0,0],[1,2,3])])
            a["silhouettes"]={"front.png":silhouette([0,1])}
            ref=root/"ref.json";cand=root/"cand.json";out=root/"compare.json"
            raw=json.dumps(a).encode()
            ref.write_bytes(raw);cand.write_bytes(raw);out.write_bytes(b"historical")
            with self.assertRaisesRegex(SceneComparisonError,"provenance"):
                write_scene_comparison(ref,cand,out)
            self.assertEqual(ref.read_bytes(),raw)
            self.assertEqual(cand.read_bytes(),raw)
            self.assertEqual(out.read_bytes(),b"historical")

if __name__ == "__main__":
    unittest.main()
