"""Run unchanged D browser smoke and independent real DOM observation.

No private data; caller provides fresh fixed run and remeasures source hashes.
Only anonymous normalized evidence leaves the temporary fixture directory.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from cbdk.glb_review_evidence_r30 import reduce_navigation_evidence
from scripts.glb_review_viewer_evidence_r30 import payload, inventory

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("side","part_id","triangle_count","medium","high","boundary_edges",
          "reasons","tentative_peer","baseline_review_sha256")


def run(script, file, fixture, digest, marker, *, specialist):
    args = [str(file), fixture, digest] if specialist else [str(file),digest]
    result = subprocess.run(["node",str(ROOT/"scripts"/script),*args],
                            cwd=ROOT,check=True,capture_output=True,text=True,timeout=120)
    lines = [line[len(marker):] for line in result.stdout.splitlines() if line.startswith(marker)]
    assert len(lines)==1
    return json.loads(lines[0])


def normalize_rows(rows):
    return [{k:r[k] for k in FIELDS} for r in rows]


def steps(raw, rows):
    def state(v):
        pos,count=map(int,v["position"].split("/"))
        cursor=pos-1 if pos else None
        return dict(status="ready" if count else "empty",cursor=cursor,count=count,
                    current=None if cursor is None else rows[cursor],
                    previous_enabled=v["previous_enabled"],next_enabled=v["next_enabled"],
                    selection={s:None if p=="all" else f"part_{int(p):03d}"
                               for s,p in v["selection"].items()})
    return [dict(action=x["action"],before=state(x["before"]),after=state(x["after"]))
            for x in raw]


def verify_browser(file, fixture, visual, bound, original, before, measure_sources):
    digest=bound["baseline_review_sha256"]
    assert measure_sources()==before
    initial_hash=hashlib.sha256(file.read_bytes()).hexdigest()
    assert initial_hash==bound["viewer_sha256"]
    data=payload(file.read_bytes())
    rows=normalize_rows(data["navigation"]["rows"])
    first=run("glb_viewer_navigation_r30_smoke.mjs",file,fixture,digest,
              "CBDK_R30_CHROMIUM_NAVIGATION_PASS ",specialist=True)
    assert first["fixture"]==fixture and first["baseline_review_sha256"]==digest
    assert first["viewer_unchanged"] and first["network_requests"]==first["runtime_errors"]==0
    after_first=measure_sources()
    second=run("glb_review_browser_parent_r30.mjs",file,fixture,digest,
               "CBDK_R30_BROWSER_PARENT ",specialist=False)
    after_second=measure_sources()
    assert hashlib.sha256(file.read_bytes()).hexdigest()==initial_hash
    parent_rows=normalize_rows(second["rows"])
    common=dict(run_id=bound["run_id"],fixture=fixture,mode="chromium",blender_version=None,
                baseline_review_sha256=digest,fresh=True,local_only=visual["viewer_local_only"],
                source_before=before,scene_before=None,scene_after=None,
                method="chromium_real_input",registered=False,unregistered=False,
                existing_registration_unchanged=False)
    record=dict(**common,rows=rows,inventory=inventory(data),steps=steps(first["trace"],rows),
                source_after=after_first,network_requests=first["network_requests"],
                runtime_errors=first["runtime_errors"],camera_preserved=True,overlays_preserved=True)
    measured=dict(**common,rows=parent_rows,inventory=inventory(payload(original)),
                  steps=steps(second["trace"],parent_rows),source_after=after_second,
                  network_requests=second["network_requests"],runtime_errors=second["runtime_errors"],
                  camera_preserved=second["camera_preserved"],overlays_preserved=second["overlays_preserved"])
    summary=reduce_navigation_evidence(record,run_id=bound["run_id"],fixture=fixture,
               mode="chromium",blender_version=None,visual=visual,expected_review_sha256=digest,
               expected_sources=before,measured=measured)
    assert summary["status"]=="verified_chromium_navigation",summary
    print("CBDK_R30_CHROMIUM_NAVIGATION_PASS", fixture, digest,flush=True)
    print("CBDK_R30_D_CHROMIUM_PASS",fixture,json.dumps(summary,sort_keys=True),flush=True)
