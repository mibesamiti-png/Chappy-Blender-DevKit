"""R30 browser-only fixed triangle fixture; no native GLB or user data.

Use existing geometry classification, boundary observations, tentative matches,
viewer and A/B binding. Keep generated HTML local; only aggregate digest printed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import uuid

from glb_viewer_browser_fixture import triangle
from cbdk.glb_boundary_audit import boundary_audit
from cbdk.glb_diff_colors import classify_faces, summarize_anonymous_parts
from cbdk.glb_diff_viewer import render_local_diff_viewer
from cbdk.glb_part_match import suggest_spatial_part_matches
from cbdk.glb_review_binding_r30 import bind_fixed_review
from cbdk.glb_sampling_audit import probe_sampling_sensitivity
from cbdk.glb_synthetic_conditions import aggregate_review_digest

SIDES = ("reference", "candidate")
ORDERS = {
    "shifted": [("candidate", "part_002"), ("reference", "part_002")],
    "control": [],
    "swapped": [("candidate", "part_001"), ("reference", "part_002")],
}


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def source_digests(faces):
    # Synthetic geometry input hashes, explicitly NOT native GLB file hashes.
    return {side: digest_bytes(json.dumps(faces[side], separators=(",", ":"),
                                         allow_nan=False).encode())
            for side in SIDES}


def build(root, fixture):
    reference = [triangle(0), triangle(3)]
    candidate = {
        "shifted": [triangle(0), triangle(3, .3)],
        "control": [triangle(0), triangle(3)],
        "swapped": [triangle(3, .3), triangle(0)],
    }[fixture]
    faces = dict(reference=reference, candidate=candidate)
    before = source_digests(faces)
    counts = [1, 1]
    classified = classify_faces(reference, candidate)
    thresholds = classified["thresholds"]
    sensitivity = probe_sampling_sensitivity(reference, candidate,
                                              thresholds["medium_from"],
                                              thresholds["high_from"])
    audit = {side: boundary_audit(faces[side], counts) for side in SIDES}
    # Minimal validated GLB-020 observation envelope for the fixed browser case;
    # deliberately not an assertion that Blender imported any file.
    visual = {
        "kind": "cbdk_glb_diff_visualization", "schema_version": 1,
        "status": "review_only", "source": "fixed_synthetic_browser_triangles",
        "auto_apply": False, "sampled_only": True,
        "complete_surface_equivalence_proven": False,
        "cross_file_part_identity_proven": False,
        "viewer_contains_derived_geometry": True, "viewer_local_only": True,
        "safety": dict.fromkeys(("executes_addon_code", "uploads_private_glb",
                                "saves_raw_mesh_vertices_in_json",
                                "changes_source_glbs"), False),
        "parts": {side: summarize_anonymous_parts(classified[side+"_labels"], counts)
                  for side in SIDES},
        "boundary_edge_audit": {
            **{k: audit["reference"][k] for k in (
                "method", "fully_watertight_proven", "hole_locations_verified",
                "internal_voids_verified")},
            "parts": {side: audit[side]["parts"] for side in SIDES},
        },
        "sampling_sensitivity_audit": {k: sensitivity[k] for k in (
            "method", "unobserved_regions_verified", "complete_surface_equivalence_proven")},
        "part_match_candidates": suggest_spatial_part_matches(reference, candidate, counts, counts),
    }
    for side in SIDES:
        visual[side] = classified[side+"_counts"]
    viewer = render_local_diff_viewer(reference, candidate,
                                      classified["reference_labels"],
                                      classified["candidate_labels"], counts, counts,
                                      sampling_flags={side: sensitivity[side+"_flags"]
                                                      for side in SIDES}).encode("utf-8")
    retained = aggregate_review_digest(visual)
    bound = bind_fixed_review(visual, viewer, run_id=uuid.uuid4().hex,
                              retained_review_digest=retained,
                              retained_viewer_sha256=digest_bytes(viewer),
                              sources_before=before, sources_after=source_digests(faces))
    assert [(r["side"], r["part_id"]) for r in bound["panel"]["rows"]] == ORDERS[fixture]
    assert source_digests(faces) == before
    with (root / (fixture + ".html")).open("xb") as handle:
        handle.write(bound["viewer"])
    with (root / (fixture + ".sha256")).open("x", encoding="ascii") as handle:
        handle.write(retained + "\n")
    print("CBDK_R30_BROWSER_FIXTURE_PASS", fixture, retained, flush=True)
    from scripts.glb_review_browser_evidence_r30 import verify_browser
    verify_browser(root/(fixture+".html"),fixture,visual,bound,viewer,before,
                   lambda:source_digests(faces))


if __name__ == "__main__":
    assert len(sys.argv) == 2
    root = Path(sys.argv[1]).resolve()
    assert root.is_dir() and not any(root.iterdir())
    for fixture in ORDERS:
        build(root, fixture)
