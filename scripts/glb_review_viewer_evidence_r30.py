"""Local anonymous viewer evidence helpers shared by native and browser CI."""
import json
from cbdk.glb_diff_viewer import TEMPLATE, MARKER
SIDES = ("reference", "candidate")

def payload(html):
    left, right = TEMPLATE.read_text(encoding="utf-8").split(MARKER)
    text = html.decode("utf-8")
    assert text.startswith(left) and text.endswith(right)
    return json.loads(text[len(left):len(text)-len(right)])


def inventory(data):
    matches = data["part_suggestions"]["reference_parts"]
    forward = {row["reference_part_id"]: row["candidate_part_ids"][0]
               for row in matches if row["status"] == "suggested"}
    reverse = {v:k for k,v in forward.items()}
    assert len(reverse) == len(forward)
    result = {}
    for side in SIDES:
        peers = forward if side == "reference" else reverse
        parts = data[side]["parts"]
        edges = data["boundary_observations"][side]
        assert len(parts) == len(edges)
        result[side] = []
        for row, edge in zip(parts, edges):
            assert row["part_id"] == edge["part_id"]
            result[side].append({
                **{k: row[k] for k in ("part_id", "triangle_count", "medium", "high")},
                "boundary_edges": edge["boundary_edges"],
                "tentative_peer": peers.get(row["part_id"]),
            })
    return result


