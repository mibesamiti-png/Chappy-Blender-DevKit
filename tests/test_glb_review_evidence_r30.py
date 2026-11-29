"""Fixed synthetic evidence controls, not actual native/Chromium evidence."""
import copy
import json
import unittest

from cbdk.glb_review_evidence_r30 import reduce_navigation_evidence
from cbdk.glb_synthetic_conditions import aggregate_review_digest
from cbdk.glb_part_match import suggest_spatial_part_matches
from cbdk.glb_boundary_audit import boundary_audit
from cbdk.glb_diff_colors import classify_faces, summarize_anonymous_parts
from test_glb_diff_visualize import report

RUN = "1"*32
SCENE = "a"*64
SOURCE = {"reference":"b"*64, "candidate":"c"*64}
PRIVATE = "PRIVATE_SOURCE_ALPHA/path"
SIDES = ("reference","candidate")


def triangle(x,z=0.):
    return [(x,0.,z),(x+1.,0.,z),(x,1.,z)]


def visual_fixture(fixture):
    a=[triangle(0),triangle(3)]
    b=[triangle(0),triangle(3,.3 if fixture!="control" else 0.)]
    if fixture=="swapped":
        b.reverse()
    if fixture=="ambiguous":
        b=list(a)
    classified=classify_faces(a,b)
    out=report()
    out["part_match_candidates"]=suggest_spatial_part_matches(a,b,[1,1],[1,1])
    for side,faces in zip(SIDES,(a,b)):
        labels=classified[side+"_labels"]
        if fixture=="reference_only" and side=="candidate":
            labels=["low","low"]
        if fixture=="ambiguous":
            labels=["low","low"]
        out[side]={k:labels.count(k) for k in ("low","medium","high")}
        out["parts"][side]=summarize_anonymous_parts(labels,[1,1])
        audit=boundary_audit(faces,[1,1])
        out["boundary_edge_audit"]["parts"][side]=audit["parts"]
        out["boundary_edge_audit"][side]=audit["summary"]
    if fixture=="ambiguous":
        for row in out["part_match_candidates"]["reference_parts"]:
            row.update(status="ambiguous",topology_review_required=True)
    return out


def observations(fixture="shifted",mode="native",version="4.4.3",fresh=True):
    if mode!="native":
        version=None
    visual=visual_fixture(fixture)
    digest=aggregate_review_digest(visual)
    expected = {
        "shifted":[("candidate","part_002"),("reference","part_002")],
        "control":[],
        "swapped":[("candidate","part_001"),("reference","part_002")],
        "reference_only":[("reference","part_002")],
        "ambiguous":[("candidate","part_001"),("candidate","part_002"),("reference","part_001"),("reference","part_002")],
    }[fixture]
    inventory={}
    for side in SIDES:
        inventory[side]=[]
        for i in (1,2):
            pid=f"part_{i:03d}"
            inventory[side].append(dict(part_id=pid,triangle_count=1,medium=0,
                high=int((side,pid) in expected and fixture!="ambiguous"),boundary_edges=3,
                tentative_peer=None if fixture=="ambiguous" else f"part_{3-i:03d}" if fixture=="swapped" else pid))
    rows=[dict(**inventory[side][int(pid[-1])-1],side=side,baseline_review_sha256=digest,
               reasons=["unpaired_boundary_observation" if fixture=="ambiguous" else "sampled_surface_difference"])
          for side,pid in expected]
    count=len(rows) if fresh else 0
    selection=dict.fromkeys(SIDES)
    def state(cursor):
        return dict(status="unavailable" if not fresh else "ready" if count else "empty",
                    cursor=cursor,count=count,current=None if cursor is None else copy.deepcopy(rows[cursor]),
                    previous_enabled=cursor is not None and cursor>0,
                    next_enabled=count>0 and (cursor is None or cursor<count-1),
                    selection=dict(selection))
    cursor=None
    steps=[]
    for action in ["PREVIOUS"]+["NEXT"]*(count+1)+["PREVIOUS"]*max(1,count):
        before=state(cursor)
        if action=="NEXT" and before["next_enabled"]:
            cursor=0 if cursor is None else cursor+1
            selection[rows[cursor]["side"]]=rows[cursor]["part_id"]
        elif action=="PREVIOUS" and before["previous_enabled"]:
            cursor-=1
            selection[rows[cursor]["side"]]=rows[cursor]["part_id"]
        steps.append(dict(action=action,before=before,after=state(cursor)))
    scene=SCENE if mode=="native" else None
    identity=dict(run_id=RUN,fixture=fixture,mode=mode,blender_version=version,baseline_review_sha256=digest)
    record=dict(**identity,rows=rows,inventory=inventory,steps=steps,fresh=fresh,local_only=True,
                source_before=dict(SOURCE),source_after=dict(SOURCE),scene_before=scene,scene_after=scene,
                method={"native":"native_panel_draw_operator_callback","stub":"stub","chromium":"chromium_real_input"}[mode],
                network_requests=0,runtime_errors=0,camera_preserved=True,overlays_preserved=True,
                registered=mode=="native",unregistered=mode=="native",existing_registration_unchanged=mode=="native")
    return record,dict(run_id=RUN,fixture=fixture,mode=mode,blender_version=version,visual=visual,
                       expected_review_sha256=digest,expected_sources=dict(SOURCE),scene_sha=scene,
                       measured=copy.deepcopy(record))


def evaluate(args):
    return reduce_navigation_evidence(args[0],**args[1])


class NavigationEvidenceTests(unittest.TestCase):
    def blocked(self,args,reason=None,status="rejected"):
        out=evaluate(args)
        self.assertEqual(out["status"],status)
        self.assertFalse(any(out[k] for k in ("native_verified","chromium_verified","stub_verified")))
        self.assertFalse(any(out["safety"].values()))
        self.assertNotIn(PRIVATE,json.dumps(out))
        if reason:
            self.assertIn(reason,out["reason_codes"])

    def test_fixed_matrix_native_stub_chromium(self):
        for version in ("4.4.3","4.5.15","5.2.1"):
            for fixture in ("shifted","control"):
                args=observations(fixture,version=version)
                before=copy.deepcopy(args)
                self.assertTrue(evaluate(args)["native_verified"])
                self.assertEqual(args,before)
        for fixture in ("shifted","control","swapped","reference_only","ambiguous"):
            self.assertTrue(evaluate(observations(fixture,"stub"))["stub_verified"])
        for fixture in ("shifted","control","swapped"):
            self.assertTrue(evaluate(observations(fixture,"chromium"))["chromium_verified"])

    def test_stale_and_empty_are_not_equivalence(self):
        for fixture in ("shifted","control"):
            out=evaluate(observations(fixture,fresh=False))
            self.assertEqual(out["status"],"verified_unavailable_control")
            self.assertFalse(out["native_verified"])
        args=observations("control")
        self.assertTrue(evaluate(args)["native_verified"])
        self.assertFalse(any(evaluate(args)["safety"].values()))
        args=observations(fresh=False)
        args[0]["steps"][0]["after"]["next_enabled"]=True
        self.blocked(args,"cursor_mismatch")

    def test_identity_digest_and_actual_inventory_binding(self):
        for key,value in (("run_id","2"*32),("fixture","swapped"),("mode","stub"),
                          ("blender_version","5.2.1"),("baseline_review_sha256","d"*64)):
            args=observations();args[0][key]=value;self.blocked(args,"identity_mismatch")
        args=observations();args[1]["visual"]["reference"]["high"]=0
        self.blocked(args,"review_digest_mismatch")
        args=observations();args[1]["visual"]=visual_fixture("control")
        args[1]["expected_review_sha256"]=aggregate_review_digest(args[1]["visual"])
        self.blocked(args,"inventory_mismatch")

    def test_wrong_side_and_order_and_unsafe_rows(self):
        for mutate in (
            lambda a:a["rows"].reverse(),
            lambda a:a["rows"][0].update(side="reference"),
            lambda a:a["rows"][0].update(high=True),
            lambda a:a["rows"][0].update(triangle_count=float("nan")),
            lambda a:a["rows"][0].update(tentative_peer="part_001"),
            lambda a:a["rows"][0].update(reasons=[PRIVATE]),
            lambda a:a["rows"][0].update(raw_vertices=[]),
            lambda a:a["rows"].append(a["rows"][0]),
            lambda a:a["inventory"]["candidate"].reverse(),
        ):
            args=observations();mutate(args[0]);self.blocked(args)

    def test_cursor_and_side_selection_without_wrap_or_peer(self):
        args=observations("swapped","chromium")
        first=args[0]["steps"][1]
        self.assertEqual(first["after"]["selection"],{"reference":None,"candidate":"part_001"})
        first["after"]["selection"]["reference"]="part_002"
        self.blocked(args,"selection_mismatch")
        args=observations();args[0]["steps"][0]["after"]["cursor"]=True
        self.blocked(args,"cursor_mismatch")
        args=observations();args[0]["steps"][3]["after"]["cursor"]=0
        self.blocked(args,"cursor_mismatch")
        args=observations();args[0]["steps"][1]["action"]="AUTO_PEER"
        self.blocked(args,"step_order_mismatch")
        args=observations();args[0]["steps"][1]["before"]["selection"]["reference"]="part_001"
        self.blocked(args,"transition_discontinuity")

    def test_local_scene_sources_and_method_boundaries(self):
        for key,value,reason in (
            ("source_after",{"reference":"f"*64,"candidate":"c"*64},"source_changed"),
            ("scene_after","f"*64,"scene_changed"),
            ("local_only",False,"locality_or_view_changed"),
            ("camera_preserved",False,"locality_or_view_changed"),
            ("overlays_preserved",False,"locality_or_view_changed"),
            ("network_requests",1,"runtime_or_network_error"),
            ("runtime_errors",True,"runtime_or_network_error"),
            ("registered",False,"lifecycle_unverified"),
            ("method","chromium_real_input","method_invalid"),
        ):
            args=observations();args[0][key]=value;self.blocked(args,reason)
        args=observations();args[0]["production_panel_click_verified"]=True
        self.blocked(args,"evidence_mismatch")

    def test_missing_and_independent_measurements(self):
        for key in ("visual","measured"):
            args=observations();args[1][key]=None;self.blocked(args,status="incomplete")
        args=observations();args[0]["steps"].pop();args[1]["measured"]["steps"].pop()
        self.blocked(args,"step_missing","incomplete")
        args=observations();args[1]["measured"]["steps"].pop()
        self.blocked(args,"parent_measurement_mismatch")


if __name__=="__main__":
    unittest.main()
