# R30 B — read-only observed-difference navigation

Base 794a422993fabcd7287b032f83347c2a02b8c114, Issue #125 rev31 active,
all seven independent base CI passed. F022-02 fixed shifted/control
multipart scope only. Existing debug focus and aggregate digest are reused.

## A/C/D callable contract

```python
from cbdk.glb_review_navigation_r30 import project_review_navigation
view = project_review_navigation(
    visual, focus, viewer_parts,
    current_run_matches=True, current_run_digest=retained_digest,
    cursor=None,
)
```

- visual: existing GLB-020 aggregate review dict; focus: existing full
  build_debug_focus(visual) report, never a hand-built list. Existing
  validate_debug_focus plus exact canonical comparison with freshly derived
  focus enforce order, observations, flags and digest. No new ranking.
- viewer_parts: **actual** anonymous part arrays extracted from the same
  viewer payload, {"reference": data["reference"]["parts"],
  "candidate": data["candidate"]["parts"]}. Exact side, order, row keys,
  triangle and color counts must match. No geometry is passed to B.
- current_run_matches: explicit bool from A's independent fresh local run
  adapter; current_run_digest: independently retained aggregate SHA256 for
  that run. Never synthesize the flag/digest from equal anonymous IDs or
  simply copy the presented stale report's digest. Matching values alone
  cannot authenticate a producer. A owns actual same-run binding, viewer
  and source integrity, replacement/reset; unavailable until proven in that
  bounded integration. B does not read files or track runs.
- cursor: None initially or zero-based valid integer. No implicit initial
  selection; next from None selects 0, previous disabled. At either end no
  wrap; UI explicitly sends next/previous cursor to fresh projection.
  Invalid index including bool/float or nonempty selection on empty result
  fails closed. Replaced run must reset cursor to None in adapter.

Output keys: status ("ready", "empty", "unavailable"), reason (fixed code),
baseline_review_sha256, rows, count, cursor, position (one-based or None),
current (row or None), can_previous, can_next, can_select,
can_jump_tentative_peer, same_run_identity_proven=False,
complete_geometry_proven=False, auto_apply=False.

Rows: side, part_id, part_key (side + ":" + part_id), triangle_count,
medium, high, boundary_edges, reasons (existing codes), tentative_peer
(anonymous opposite-side ID or None), tentative_peer_side (opposite side
or None), baseline_review_sha256. No source paths/names, coordinates, mesh
data, UI execution or peer action. Select observed row on its own side
ONLY; can_jump_tentative_peer is availability of existing explicit tentative
action, not automatic selection or identity. Ambiguous/unmatched peer is
None. Use existing viewer's guard for actual tentative jump.

Ready/no cursor shows 0 of count or no selection; position None; no select
or peer jump. Empty valid focus reports no observed differences, NOT
equivalence. Unavailable reason codes invalid_freshness, stale_run,
missing_input, invalid_report, digest_mismatch, focus_mismatch,
viewer_mismatch, invalid_cursor; no rows, digest, cursor or actions.
No private exception text. Input visual/focus/side arrays limited to
128 KiB canonical aggregate size; existing 64 parts and 512 triangles
per side enforced by existing validators. Viewer 2 MiB budget remains A's.

## Validation

Eight synthetic test methods cover fixed order and cursor boundaries, swapped
IDs and ambiguous peer, reference-only and unchanged control, stale/missing/
wrong digest/unknown schema, side/order/count/type mismatch, forged and
cross-report focus, deterministic read-only result, nonfinite/oversized data.
The synthetic helper is existing authored test infrastructure reduced to
the two-part layout; it is not native geometry evidence. New projection
does not claim actual viewer or Blender panel execution. A owns that
integration and C/D independent checks. Five CI and three existing native
regression versions pending. No shared CLI/CI, renderer, HTML, bpy, new
measurements, file writes, persistent state, auto repair/adoption or R31.
