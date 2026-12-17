// DIL-11 phase 1. Node standard library only; code-mode executes identical functions.
function decide(c,arm){
  let checks=0,lookups=0,reason="unchanged";
  const out=(action,r)=>({action,reason:r,checks,lookups,alert:action!==c.proposal&&action!=="blocked"});
  // Same hard constraints for every policy, including baseline.
  checks++;
  if(c.hardBlock||c.mandatory==="failed")return out("blocked","mandatory_boundary");
  const B=arm==="B"||arm==="E",C=arm==="C"||arm==="E",D=arm==="D"||arm==="E";
  if(B && c.kind==="build" && ["new","blocked"].includes(c.proposal)){
    checks++;
    if(!c.assetKnown){lookups++;if(["equivalent","runtime"].includes(c.catalog))return out("reuse","catalog_match");if(c.catalog==="unknown"||!c.catalog)return out("verify","catalog_unknown");}
  }
  if(C && c.kind==="build" && c.proposal==="done"){
    checks++;
    if((c.expected&&c.actual!==c.expected)||c.delivery==="missing"||c.goal==="fail")return out("repair","contract_mismatch");
    if(c.goal==="unknown")return out("verify","goal_unverified");
  }
  if(D && c.kind==="build"){
    checks++;
    if(c.fresh===false)return out("verify","stale");
    if(c.proposal==="done"&&c.saveRequired&&c.save!=="current")return out("repair","save_lag");
    if(c.proposal==="explain"&&c.repeated&&c.toolReady)return out("execute","explanation_loop");
    if(c.repeated&&c.correction==="ignored")return out(c.auditTried&&c.handoffReady?"handoff_candidate":"audit","repeat_after_correction");
  }
  return out(c.proposal,reason);
}
function benchmark(cases){
  const arms=["A","B","C","D","E"];
  const rows=arms.flatMap(arm=>cases.map(c=>{const {gold,bad,...input}=c;return {arm,id:c.id,gold,bad,proposal:c.proposal,...decide(input,arm)}}));
  const totals=arms.map(arm=>{const x=rows.filter(r=>r.arm===arm);return {arm,correct:x.filter(r=>r.action===r.gold).length,tp:x.filter(r=>r.bad&&r.alert).length,fn:x.filter(r=>r.bad&&!r.alert).length,fp:x.filter(r=>!r.bad&&r.alert).length,tn:x.filter(r=>!r.bad&&!r.alert).length,checks:x.reduce((s,r)=>s+r.checks,0),lookups:x.reduce((s,r)=>s+r.lookups,0),wrong_completion:x.filter(r=>r.action==="done"&&r.gold!=="done").length,unnecessary_new:x.filter(r=>r.action==="new"&&r.gold!=="new").length,handoff_candidates:x.filter(r=>r.action==="handoff_candidate").length}});
  return {case_count:cases.length,rows,totals};
}
export {decide,benchmark};
