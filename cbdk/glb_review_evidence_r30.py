"""R30 fixed anonymous navigation evidence, independent of B and C.

Only authored two-triangle fixtures and normalized parent observations.
No renderer, Blender import, file access, ranking, repair or execution.
"""
from __future__ import annotations

from .extension_stage_evidence import VERSIONS, _is_digest
from .parameter_fixture_evidence import _HEX32
from .parameter_source_evidence_r27 import _record, _bound, _flags, _fail
from .glb_synthetic_conditions import aggregate_review_digest
from .glb_visual_property_review import _read_observations

SIDES = ("reference", "candidate")
FIXTURES = ("shifted", "control", "swapped", "reference_only", "ambiguous")
MODES = ("stub", "native", "chromium")
IDENTITY = {"run_id", "fixture", "mode", "blender_version", "baseline_review_sha256"}
ROW = {"side", "part_id", "triangle_count", "medium", "high", "boundary_edges",
       "reasons", "tentative_peer", "baseline_review_sha256"}
OBS = ROW - {"side", "reasons", "baseline_review_sha256"}
STATE = {"status", "cursor", "count", "current", "previous_enabled", "next_enabled", "selection"}
STEP = {"action", "before", "after"}
REPORT = IDENTITY | {"rows", "inventory", "steps", "fresh", "local_only",
                     "source_before", "source_after", "scene_before", "scene_after",
                     "method", "network_requests", "runtime_errors", "camera_preserved",
                     "overlays_preserved", "registered", "unregistered", "existing_registration_unchanged"}
def actions_for(rows):
    return ("PREVIOUS",) + ("NEXT",) * (len(rows)+1) + ("PREVIOUS",) * max(1,len(rows))
FIXED_ORDER = {
    "shifted": (("candidate", "part_002"), ("reference", "part_002")),
    "control": (),
    "swapped": (("candidate", "part_001"), ("reference", "part_002")),
    "reference_only": (("reference", "part_002"),),
    "ambiguous": (("candidate", "part_001"), ("candidate", "part_002"),
                  ("reference", "part_001"), ("reference", "part_002")),
}


def _identity(run_id, fixture, mode, version, digest):
    if (type(run_id) is not str or _HEX32.fullmatch(run_id) is None
            or type(fixture) is not str or fixture not in FIXTURES
            or type(mode) is not str or mode not in MODES or not _is_digest(digest)
            or (mode == "native" and (version not in VERSIONS or fixture not in ("shifted", "control")))
            or (mode == "chromium" and (version is not None or fixture not in ("shifted", "control", "swapped")))
            or (mode == "stub" and version is not None and version not in VERSIONS)):
        _fail("identity_mismatch")
    return dict(run_id=run_id, fixture=fixture, mode=mode, blender_version=version,
                baseline_review_sha256=digest)


def _expected_inventory(fixture):
    # Fixed authored observations, not general ranking. Both sides have two
    # single triangles with three open boundary edges each. Equal IDs are local.
    high = set(FIXED_ORDER[fixture]) if fixture != "ambiguous" else set()
    result = {}
    for side in SIDES:
        rows = []
        for i in (1, 2):
            pid = f"part_{i:03d}"
            peer = f"part_{3-i:03d}" if fixture == "swapped" else pid
            if fixture == "ambiguous":
                peer = None
            rows.append(dict(part_id=pid, triangle_count=1, medium=0,
                             high=int((side,pid) in high), boundary_edges=3, tentative_peer=peer))
        result[side] = rows
    return result


def _inventory(data, fixture):
    _record(data, set(SIDES))
    expected = _expected_inventory(fixture)
    for side in SIDES:
        rows = data[side]
        if type(rows) is not list or len(rows) != 2:
            _fail("inventory_mismatch")
        for row, want in zip(rows, expected[side]):
            _record(row, OBS)
            if any(type(row[k]) is not type(v) or row[k] != v for k,v in want.items()):
                _fail("inventory_mismatch")


def _rows(data, fixture, inventory, digest):
    order = FIXED_ORDER[fixture]
    if type(data) is not list or len(data) != len(order):
        _fail("focus_order_mismatch")
    for row, (side,pid) in zip(data, order):
        _record(row, ROW)
        obs = inventory[side][int(pid[-3:])-1]
        want = dict(**obs, side=side, baseline_review_sha256=digest,
                    reasons=["unpaired_boundary_observation" if fixture=="ambiguous"
                             else "sampled_surface_difference"])
        if any(type(row[k]) is not type(v) or row[k] != v for k,v in want.items()):
            _fail("focus_order_mismatch")


def _state(row, *, rows, fresh):
    _record(row, STATE)
    _flags(row, {"previous_enabled", "next_enabled"})
    status = "unavailable" if not fresh else "ready" if rows else "empty"
    count = len(rows) if fresh else 0
    cursor = row["cursor"]
    if (row["status"] != status or type(row["count"]) is not int or row["count"] != count
            or (cursor is not None and (type(cursor) is not int or not 0 <= cursor < count))
            or row["previous_enabled"] != (cursor is not None and cursor > 0)
            or row["next_enabled"] != (count > 0 and (cursor is None or cursor < count-1))):
        _fail("cursor_mismatch")
    expected = None if cursor is None else rows[cursor]
    if row["current"] != expected:
        _fail("cursor_mismatch")
    if expected is not None:
        _rows_single(row["current"], expected)
    _record(row["selection"], set(SIDES))
    for part in row["selection"].values():
        if part is not None and (type(part) is not str or part not in ("part_001","part_002")):
            _fail("selection_mismatch")


def _rows_single(row, expected):
    _record(row, ROW)
    if any(type(row[k]) is not type(v) or row[k] != v for k,v in expected.items()):
        _fail("cursor_mismatch")


def _trace(steps, rows, fresh):
    actions = actions_for(rows if fresh else [])
    if type(steps) is not list or len(steps) > len(actions):
        _fail("step_order_mismatch")
    for i, step in enumerate(steps):
        _record(step, STEP)
        action = actions[i]
        if step["action"] != action:
            _fail("step_order_mismatch")
        before, after = step["before"], step["after"]
        _state(before, rows=rows, fresh=fresh)
        _state(after, rows=rows, fresh=fresh)
        if i == 0:
            if before["cursor"] is not None or any(v is not None for v in before["selection"].values()):
                _fail("initial_selection_mismatch")
        elif steps[i-1]["after"] != before:
            _fail("transition_discontinuity")
        cursor = before["cursor"]
        if fresh and rows:
            if action == "NEXT" and before["next_enabled"]:
                cursor = 0 if cursor is None else cursor+1
            elif action == "PREVIOUS" and before["previous_enabled"]:
                cursor -= 1
        expected = dict(before["selection"])
        if cursor != before["cursor"]:
            row = rows[cursor]
            expected[row["side"]] = row["part_id"]
        if after["cursor"] != cursor or after["selection"] != expected:
            _fail("selection_mismatch")
    return len(steps)==len(actions)


def _source_pair(value):
    _record(value, set(SIDES))
    if not all(_is_digest(v) for v in value.values()):
        _fail("source_digest_invalid")


def _validate(record, identity, expected_sources, scene_sha):
    _record(record, REPORT)
    # None version is intentional for Chromium, so check with exact types.
    if any(type(record[k]) is not type(v) or record[k] != v for k,v in identity.items()):
        _fail("identity_mismatch")
    fixture,mode = identity["fixture"],identity["mode"]
    _flags(record, {"fresh","local_only","camera_preserved","overlays_preserved",
                    "registered","unregistered","existing_registration_unchanged"})
    if not record["local_only"] or not record["camera_preserved"] or not record["overlays_preserved"]:
        _fail("locality_or_view_changed")
    methods = {"stub":"stub", "native":"native_panel_draw_operator_callback",
               "chromium":"chromium_real_input"}
    if record["method"] != methods[mode]:
        _fail("method_invalid")
    for key in ("network_requests","runtime_errors"):
        if type(record[key]) is not int or record[key] != 0:
            _fail("runtime_or_network_error")
    if mode == "native":
        if not all(record[k] for k in ("registered","unregistered","existing_registration_unchanged")):
            _fail("lifecycle_unverified")
    elif any(record[k] for k in ("registered","unregistered","existing_registration_unchanged")):
        _fail("method_invalid")
    for key in ("source_before","source_after"):
        _source_pair(record[key])
        if record[key] != expected_sources:
            _fail("source_changed")
    for key in ("scene_before","scene_after"):
        if record[key] != scene_sha or type(record[key]) is not type(scene_sha):
            _fail("scene_changed")
    _inventory(record["inventory"],fixture)
    _rows(record["rows"],fixture,record["inventory"],identity["baseline_review_sha256"])
    return _trace(record["steps"],record["rows"],record["fresh"])


def _summary(status, reason, identity=None):
    return dict(schema_version=1,suite="fixed_glb_review_navigation_r30",status=status,
                reason_codes=[] if reason is None else [reason],
                **(identity or dict.fromkeys(sorted(IDENTITY))),
                native_verified=status=="verified_native_navigation",
                chromium_verified=status=="verified_chromium_navigation",
                stub_verified=status=="verified_stub_navigation",
                safety=dict(authenticates_evidence=False, complete_geometry_proven=False,
                            cross_file_part_identity_proven=False, auto_peer_selection=False,
                            auto_repair=False, auto_approve=False, auto_apply=False,
                            uploads_private_glb=False, changes_source_glbs=False,
                            production_panel_click_verified=False, windows_gui_verified=False))


def reduce_navigation_evidence(record, *, run_id, fixture, mode, blender_version,
                               visual, expected_review_sha256, expected_sources,
                               scene_sha=None, measured=None):
    """Check normalized UI evidence against separately captured parent data.

    Parent obtains actual aggregate/digest, viewer payload inventory and source
    hashes; measured must not be a copy of the submitted claims. On stale input
    the rows remain the last known fixed report, but the UI must be unavailable.
    Missing evidence never certifies a native or Chromium pass.
    """
    try:
        identity = _identity(run_id,fixture,mode,blender_version,expected_review_sha256)
        _source_pair(expected_sources)
        if (mode=="native" and not _is_digest(scene_sha)
                or mode!="native" and scene_sha is not None):
            _fail("scene_digest_invalid")
        if visual is None or record is None:
            return _summary("incomplete","evidence_missing",identity)
        if aggregate_review_digest(visual) != expected_review_sha256:
            _fail("review_digest_mismatch")
        # Bind the actual aggregate observations independently of the viewer
        # and UI records; no copied B ranking or focus reducer.
        try:
            _, _, associations = _read_observations(visual)
        except (ValueError, TypeError, KeyError, OverflowError):
            _fail("visual_invalid")
        reverse = {ref:cand for cand,ref in associations.items()}
        observed = {}
        for side in SIDES:
            peers = reverse if side=="reference" else associations
            observed[side] = [dict(part_id=row["part_id"],triangle_count=row["triangle_count"],
                                   medium=row["medium"],high=row["high"],
                                   boundary_edges=edge["boundary_edges"],tentative_peer=peers.get(row["part_id"]))
                              for row,edge in zip(visual["parts"][side],visual["boundary_edge_audit"]["parts"][side])]
        _inventory(observed,fixture)
        complete = _validate(record,identity,expected_sources,scene_sha)
        if measured is None:
            return _summary("incomplete","parent_measurement_missing",identity)
        parent_complete = _validate(measured,identity,expected_sources,scene_sha)
        if measured != record:
            _fail("parent_measurement_mismatch")
        if not complete or not parent_complete:
            return _summary("incomplete","step_missing",identity)
        if not record["fresh"]:
            return _summary("verified_unavailable_control",None,identity)
        return _summary("verified_"+mode+"_navigation",None,identity)
    except ValueError as exc:
        # Existing digest helper may emit variable messages; do not propagate.
        reason = str(exc)
        if reason not in {"identity_mismatch","inventory_mismatch","focus_order_mismatch","cursor_mismatch",
                          "selection_mismatch","step_order_mismatch","initial_selection_mismatch",
                          "transition_discontinuity","source_digest_invalid","locality_or_view_changed",
                          "method_invalid","runtime_or_network_error","lifecycle_unverified","source_changed",
                          "scene_changed","scene_digest_invalid","review_digest_mismatch","visual_invalid","parent_measurement_mismatch",
                          "evidence_mismatch"}:
            reason = "evidence_invalid"
        return _summary("rejected",reason)
