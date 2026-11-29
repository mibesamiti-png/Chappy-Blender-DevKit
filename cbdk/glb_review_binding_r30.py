"""R30 A-owned fixed-run adapter for the existing local GLB-020 viewer.

Called only by the bounded integration harness after the trusted launcher
has completed in a new directory. Retained digests must be captured by that
parent at successful return, not reconstructed from a later supplied report.
No file writes, browser launch, ranking, rendering or geometry mutation.
"""
from __future__ import annotations

import hashlib
import json
import re

from .glb_debug_focus import build_debug_focus
from .glb_diff_viewer import TEMPLATE, MARKER, MAX_VIEWER_BYTES
from .glb_review_navigation_r30 import project_review_navigation
from .glb_synthetic_conditions import aggregate_review_digest

SIDES = ("reference", "candidate")
PANEL_KEYS = ("side", "part_id", "triangle_count", "medium", "high",
              "boundary_edges", "reasons", "tentative_peer")


def _hex(value, length=64):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{%d}" % length, value) is not None


def _sources(value):
    return (type(value) is dict and set(value) == set(SIDES)
            and all(_hex(x) for x in value.values()))


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False)


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate viewer payload key")
        out[key] = value
    return out


def bind_fixed_review(visual, viewer_bytes, *, run_id, retained_review_digest,
                      retained_viewer_sha256, sources_before, sources_after):
    """Return validated projection, panel envelope and opt-in HTML bytes.

    Reject a changed report/viewer/source, foreign template, pre-existing
    navigation, or inconsistent actual anonymous observations. The parent
    supplies retained hashes from its own fresh fixed run; hashes do not
    authenticate producers or prove general geometry equivalence.
    """
    if (not _hex(run_id, 32) or not _hex(retained_review_digest)
            or not _hex(retained_viewer_sha256)
            or not _sources(sources_before) or not _sources(sources_after)
            or sources_before != sources_after
            or type(viewer_bytes) is not bytes
            or not 1000 < len(viewer_bytes) <= MAX_VIEWER_BYTES):
        raise ValueError("R30 run binding unavailable")
    if (aggregate_review_digest(visual) != retained_review_digest
            or hashlib.sha256(viewer_bytes).hexdigest() != retained_viewer_sha256):
        raise ValueError("R30 retained evidence changed")
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("R30 trusted template unavailable")
    left, right = template.split(MARKER)
    html = viewer_bytes.decode("utf-8")
    if not html.startswith(left) or not html.endswith(right):
        raise ValueError("R30 viewer template mismatch")
    raw = html[len(left):len(html)-len(right)]
    data = json.loads(raw, object_pairs_hook=_unique_pairs)
    if (not isinstance(data, dict) or data.get("kind") != "cbdk_local_diff_viewer"
            or type(data.get("version")) is not int or data["version"] != 1
            or "navigation" in data or data.get("auto_apply") is not False
            or data.get("cross_file_part_identity_proven") is not False
            or data.get("unobserved_regions_verified") is not False):
        raise ValueError("R30 viewer contract mismatch")
    # Validate against the actual embedded viewer arrays, never a fabricated
    # copy of the aggregate's inventory. Also bind existing boundary and
    # tentative association observations before allowing a navigation overlay.
    if (_canonical(data["boundary_observations"]) !=
            _canonical(visual["boundary_edge_audit"]["parts"])
            or _canonical(data["part_suggestions"]) !=
            _canonical(visual["part_match_candidates"])):
        raise ValueError("R30 viewer evidence mismatch")
    viewer_parts = {side: data[side]["parts"] for side in SIDES}
    focus = build_debug_focus(visual)
    projection = project_review_navigation(
        visual, focus, viewer_parts, current_run_matches=True,
        current_run_digest=retained_review_digest, cursor=None)
    if projection["status"] not in ("ready", "empty"):
        raise ValueError("R30 navigation unavailable: " + projection["reason"])
    panel = {"status": projection["status"],
             "baseline_review_sha256": retained_review_digest,
             "rows": [{key: row[key] for key in PANEL_KEYS}
                      for row in projection["rows"]]}
    data["navigation"] = {"baseline_review_sha256": retained_review_digest,
                          "rows": projection["rows"]}
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=True,
                         allow_nan=False)
    # The trusted original viewer uses numeric/fixed labels. Never introduce
    # HTML/script closing tags into the JSON script element.
    if "<" in payload:
        raise ValueError("R30 invalid viewer payload text")
    output = (left + payload + right).encode("utf-8")
    if len(output) > MAX_VIEWER_BYTES:
        raise ValueError("R30 viewer exceeds existing byte cap")
    return {"projection": projection, "panel": panel, "viewer": output,
            "run_id": run_id, "baseline_review_sha256": retained_review_digest,
            "source_sha256": dict(sources_before),
            "viewer_sha256": hashlib.sha256(output).hexdigest()}
