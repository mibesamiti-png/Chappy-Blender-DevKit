"""R30: bounded read-only navigation of existing GLB-020 focus observations.

No renderer, ranking, geometry, file IO, peer selection or persisted cursor.
The caller must independently bind the actual local viewer and reports to
the current fixed run; matching anonymous IDs alone cannot establish that.
"""
from __future__ import annotations

import json

from .glb_debug_focus import build_debug_focus, validate_debug_focus
from .glb_synthetic_conditions import aggregate_review_digest

SIDES = ("reference", "candidate")
LIMIT = 128 * 1024


def _canonical(value):
    result = json.dumps(value, sort_keys=True, separators=(",", ":"),
                        ensure_ascii=True, allow_nan=False)
    if len(result) > LIMIT:
        raise ValueError("Oversized navigation input")
    return result


def _result(status, reason):
    return {
        "status": status, "reason": reason, "baseline_review_sha256": None,
        "rows": [], "count": 0, "cursor": None, "position": None,
        "current": None, "can_previous": False, "can_next": False,
        "can_select": False, "can_jump_tentative_peer": False,
        "same_run_identity_proven": False, "complete_geometry_proven": False,
        "auto_apply": False,
    }


def project_review_navigation(visual, focus, viewer_parts, *,
                              current_run_matches, current_run_digest,
                              cursor=None):
    """Project validated reports and actual viewer side part arrays.

    viewer_parts: {"reference": viewer_data["reference"]["parts"],
                   "candidate": viewer_data["candidate"]["parts"]}.
    current_run_matches must be an explicit True from the current-run adapter
    (not a comparison of anonymous IDs); current_run_digest must be the
    independently retained aggregate digest for that fresh run. This pure
    projection cannot authenticate a caller or establish freshness itself.
    Cursor is None or a zero-based index; next from None selects row zero,
    previous from None is disabled. No wrap and no implicit peer selection.
    """
    if type(current_run_matches) is not bool:
        return _result("unavailable", "invalid_freshness")
    if not current_run_matches:
        return _result("unavailable", "stale_run")
    if visual is None or focus is None or viewer_parts is None or current_run_digest is None:
        return _result("unavailable", "missing_input")
    try:
        if (not isinstance(visual, dict) or not isinstance(focus, dict)
                or not isinstance(viewer_parts, dict) or set(viewer_parts) != set(SIDES)):
            return _result("unavailable", "invalid_report")
        digest = aggregate_review_digest(visual)
        if (type(current_run_digest) is not str or current_run_digest != digest
                or focus.get("baseline_review_sha256") != digest):
            return _result("unavailable", "digest_mismatch")
        # Existing validation/re-ranking is authoritative; canonical comparison
        # is type-sensitive, unlike Python's equality for bool/int/float.
        focus_json = _canonical(focus)
        validate_debug_focus(focus)
        expected = build_debug_focus(visual)
        if focus_json != _canonical(expected):
            return _result("unavailable", "focus_mismatch")
        for side in SIDES:
            parts = viewer_parts[side]
            if not isinstance(parts, list) or not 1 <= len(parts) <= 64:
                return _result("unavailable", "viewer_mismatch")
            if _canonical(parts) != _canonical(visual["parts"][side]):
                return _result("unavailable", "viewer_mismatch")
        if cursor is not None and (type(cursor) is not int
                                   or not 0 <= cursor < len(expected["focus"])):
            return _result("unavailable", "invalid_cursor")
        rows = []
        for row in expected["focus"]:
            side = row["side"]
            peer = row["tentative_peer"]
            rows.append({
                "side": side, "part_id": row["part_id"],
                "part_key": side + ":" + row["part_id"],
                "triangle_count": row["triangle_count"],
                "medium": row["medium"], "high": row["high"],
                "boundary_edges": row["boundary_edges"],
                "reasons": list(row["reasons"]),
                "tentative_peer": peer,
                "tentative_peer_side": (
                    ("candidate" if side == "reference" else "reference")
                    if peer is not None else None),
                "baseline_review_sha256": digest,
            })
        result = _result("ready" if rows else "empty",
                         "observed_differences" if rows else "no_observed_differences")
        current = None if cursor is None else dict(rows[cursor],
                                                  reasons=list(rows[cursor]["reasons"]))
        result.update(baseline_review_sha256=digest, rows=rows, count=len(rows),
                      cursor=cursor, position=None if cursor is None else cursor + 1,
                      current=current,
                      can_previous=cursor is not None and cursor > 0,
                      can_next=bool(rows) and (cursor is None or cursor < len(rows)-1),
                      can_select=current is not None,
                      can_jump_tentative_peer=current is not None
                      and current["tentative_peer"] is not None)
        return result
    except (ValueError, TypeError, KeyError, IndexError, AttributeError,
            OverflowError, RecursionError):
        return _result("unavailable", "invalid_report")
