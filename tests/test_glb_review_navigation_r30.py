"""R30 synthetic navigation projection controls; no native claims."""
import copy
import json
import unittest

from cbdk.glb_debug_focus import build_debug_focus
from cbdk.glb_review_navigation_r30 import project_review_navigation
from cbdk.glb_synthetic_conditions import aggregate_review_digest
from test_glb_synthetic_adaptive import review


def fixture():
    # Existing authored aggregate helper, reduced to the fixed two-part
    # shifted/control layout. Independent known observations, not geometry.
    visual = review(distance=.3, socket_faces=0)
    for side in ("reference","candidate"):
        visual["parts"][side] = [
            {"part_id":"part_001","triangle_count":1,"low":1,"medium":0,"high":0},
            {"part_id":"part_002","triangle_count":1,"low":0,"medium":0,"high":1},
        ]
        visual[side] = {"low":1,"medium":0,"high":1}
        visual["boundary_edge_audit"]["parts"][side] = [
            {"part_id":row["part_id"],"triangle_count":1,"boundary_edges":3,
             "observed_boundary":True,"topology_proven":False}
            for row in visual["parts"][side]]
    visual["part_match_candidates"]["reference_parts"] = (
        visual["part_match_candidates"]["reference_parts"][:2])
    return visual


def set_counts(visual,side,index,high):
    row=visual["parts"][side][index]
    row.update(high=high,low=row["triangle_count"]-high)
    visual[side]={k:sum(r[k] for r in visual["parts"][side])
                  for k in ("low","medium","high")}


class R30ReviewNavigationTests(unittest.TestCase):
    def project(self, base_visual, **overrides):
        args=dict(visual=base_visual,focus=build_debug_focus(base_visual),
                  viewer_parts=copy.deepcopy(base_visual["parts"]),
                  current_run_matches=True,current_run_digest=aggregate_review_digest(base_visual))
        args.update(overrides)
        return project_review_navigation(**args)

    def assert_disabled(self,result,reason=None):
        self.assertEqual(result["status"],"unavailable")
        if reason is not None:
            self.assertEqual(result["reason"],reason)
        self.assertEqual(result["rows"],[])
        self.assertEqual(result["count"],0)
        for key in ("cursor","position","current","baseline_review_sha256"):
            self.assertIsNone(result[key])
        for key in ("can_previous","can_next","can_select","can_jump_tentative_peer",
                    "same_run_identity_proven","complete_geometry_proven","auto_apply"):
            self.assertIs(result[key],False)

    def test_fixed_order_initial_and_explicit_cursor_boundaries(self):
        v=fixture()
        result=self.project(v)
        self.assertEqual(result["status"],"ready")
        self.assertEqual([r["part_key"] for r in result["rows"]],
                         ["candidate:part_002","reference:part_002"])
        self.assertIsNone(result["current"])
        self.assertFalse(result["can_previous"])
        self.assertTrue(result["can_next"])
        self.assertFalse(result["can_select"])
        self.assertFalse(result["can_jump_tentative_peer"])
        first=self.project(v,cursor=0)
        last=self.project(v,cursor=1)
        self.assertEqual((first["position"],last["position"]),(1,2))
        self.assertFalse(first["can_previous"])
        self.assertTrue(first["can_next"])
        self.assertTrue(last["can_previous"])
        self.assertFalse(last["can_next"])
        self.assertTrue(first["can_select"])
        self.assertEqual(first["current"]["side"],"candidate")
        self.assertEqual(last["current"]["side"],"reference")
        for bad in (-1,2,True,False,0.0,"0",float("nan"),[],{}):
            self.assert_disabled(self.project(v,cursor=bad),"invalid_cursor")

    def test_swapped_ids_and_tentative_peer_is_never_selected(self):
        v=fixture()
        matches=v["part_match_candidates"]["reference_parts"]
        matches[0]["candidate_part_ids"]=["part_002"]
        matches[1]["candidate_part_ids"]=["part_001"]
        result=self.project(v,cursor=0)
        row=result["current"]
        self.assertEqual(row["part_key"],"candidate:part_002")
        self.assertEqual(row["tentative_peer"],"part_001")
        self.assertEqual(row["tentative_peer_side"],"reference")
        self.assertTrue(result["can_jump_tentative_peer"])
        self.assertFalse(result["same_run_identity_proven"])
        matches[0].update(status="ambiguous",topology_review_required=True)
        row=self.project(v,cursor=0)
        self.assertIsNone(row["current"]["tentative_peer"])
        self.assertFalse(row["can_jump_tentative_peer"])

    def test_reference_only_observation_and_empty_not_equivalence(self):
        v=fixture()
        set_counts(v,"candidate",1,0)
        result=self.project(v,cursor=0)
        self.assertEqual([r["part_key"] for r in result["rows"]],["reference:part_002"])
        set_counts(v,"reference",1,0)
        empty=self.project(v)
        self.assertEqual(empty["status"],"empty")
        self.assertEqual(empty["reason"],"no_observed_differences")
        self.assertEqual(empty["rows"],[])
        self.assertFalse(empty["can_next"])
        self.assertFalse(empty["complete_geometry_proven"])
        self.assert_disabled(self.project(v,cursor=0),"invalid_cursor")

    def test_stale_missing_digest_and_unknown_report_fail_closed(self):
        v=fixture()
        for flag in (False,1,None,"true"):
            self.assert_disabled(self.project(v,current_run_matches=flag))
        for key in ("focus","visual","viewer_parts","current_run_digest"):
            self.assert_disabled(self.project(v,**{key:None}),"missing_input")
        self.assert_disabled(self.project(v,current_run_digest="0"*64),"digest_mismatch")
        stale=build_debug_focus(v)
        newer=copy.deepcopy(v)
        newer["reference_sampled_max"]=.4
        self.assert_disabled(self.project(newer,focus=stale),"digest_mismatch")
        bad=copy.deepcopy(v)
        bad["schema_version"]=True
        self.assert_disabled(self.project(v,visual=bad,current_run_digest=aggregate_review_digest(bad),
                                          focus=dict(stale,baseline_review_sha256=aggregate_review_digest(bad))))

    def test_viewer_mismatch_side_order_counts_and_types(self):
        v=fixture()
        for edit in (
            lambda p:p["candidate"].reverse(),
            lambda p:p["candidate"].pop(),
            lambda p:p["candidate"][1].update(high=1.0),
            lambda p:p["candidate"][1].update(triangle_count=True),
            lambda p:p["candidate"][1].update(high=0,low=1),
            lambda p:p["candidate"][1].update(name="PRIVATE"),
            lambda p:p.update(reference=p["candidate"][:1]),
        ):
            parts=copy.deepcopy(v["parts"]);edit(parts)
            self.assert_disabled(self.project(v,viewer_parts=parts),"viewer_mismatch")

    def test_focus_forgery_and_valid_but_other_observations_refused(self):
        v=fixture()
        focus=build_debug_focus(v)
        for edit in (
            lambda f:f["focus"].reverse(),
            lambda f:f["focus"][0].update(high=True),
            lambda f:f["focus"][0].update(reasons=["made_up"]),
            lambda f:f.update(private_path="SECRET"),
        ):
            bad=copy.deepcopy(focus);edit(bad)
            self.assert_disabled(self.project(v,focus=bad))
        changed=copy.deepcopy(v);set_counts(changed,"candidate",1,0)
        other=build_debug_focus(changed)
        other["baseline_review_sha256"]=aggregate_review_digest(v)
        self.assert_disabled(self.project(v,focus=other),"focus_mismatch")

    def test_deterministic_read_only_projection_and_no_geometry_leak(self):
        v=fixture()
        v["synthetic_unused_label"]="PRIVATE_SOURCE"
        f=build_debug_focus(v);parts=copy.deepcopy(v["parts"])
        before=copy.deepcopy((v,f,parts))
        a=self.project(v,focus=f,viewer_parts=parts,cursor=0)
        b=self.project(v,focus=f,viewer_parts=parts,cursor=0)
        self.assertEqual(a,b)
        self.assertEqual((v,f,parts),before)
        self.assertNotIn("PRIVATE_SOURCE",json.dumps(a))
        self.assertEqual(a["current"]["baseline_review_sha256"],aggregate_review_digest(v))
        a["current"]["reasons"].append("changed_local_result")
        self.assertNotIn("changed_local_result",a["rows"][0]["reasons"])
        self.assertEqual((v,f,parts),before)
        self.assertFalse(b["auto_apply"])

    def test_nonfinite_and_oversize_inputs_fail_closed(self):
        v=fixture()
        for value in (float("inf"),float("nan"),"X"*(128*1024)):
            bad=copy.deepcopy(v);bad["unused"]=value
            self.assert_disabled(self.project(v,visual=bad),"invalid_report")


if __name__=="__main__":
    unittest.main()
