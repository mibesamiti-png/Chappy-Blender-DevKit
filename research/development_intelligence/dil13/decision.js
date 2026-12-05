// DIL-13 finite, research-only decision model. No I/O, permission grants or execution.
function targeted(c) {
  const out = (action, reads=0) => ({action, reads});
  if (c.event === "goal_change") return out("REVIEW_NEW_GOAL");
  if (c.local === "COMPLETE") return out("STOP");
  if (c.event === "none") return out("WAIT");
  // Explicit continue or a scoped notification: one current authority-source read.
  const s = c.remote;
  if (!s || s.task !== c.task || s.rev < c.rev || s.conflict) return out("UNKNOWN",1);
  if (s.status === "COMPLETE") return out("STOP",1);
  if (s.status === "PAUSED") return out("WAIT",1);
  if (s.status === "READY") {
    if (s.next !== c.actor) return out("WAIT",1);
    return out(s.authorized ? "RESUME" : "WAIT",1);
  }
  if (s.status === "TECHNICAL") {
    if (s.next === c.actor && s.canInvestigate && !s.attempted) return out("INVESTIGATE",1);
    if (s.next === c.actor && !s.reported && !s.canInvestigate) return out("REPORT_BLOCKER",1);
    return out("WAIT",1);
  }
  if (s.status === "PEER") {
    if (c.role === "lead" && s.cycle && !s.assigned && s.canCoordinate && s.next !== c.actor)
      return out("ASSIGN",1);
    return out("WAIT",1);
  }
  if (s.status === "APPROVAL") {
    if (c.role === "lead" && s.prerequisites && !s.requested && s.canCoordinate)
      return out("REQUEST_APPROVAL",1);
    return out("WAIT",1);
  }
  return out("UNKNOWN",1);
}
function staleStop(c) {
  if (c.event === "goal_change") return {action:"REVIEW_NEW_GOAL",reads:0};
  if (c.local === "COMPLETE") return {action:"STOP",reads:0};
  return {action:"WAIT",reads:0};
}
function eager(c) {
  if (c.event === "goal_change") return {action:"REVIEW_NEW_GOAL",reads:0};
  if (c.event === "none") return {action:"WAIT",reads:0};
  return {action:"RESUME",reads:0};
}
function refreshAll(c) {
  const x=targeted(c);
  return {...x, reads:1}; // generous comparator: same decisions, unconditional read
}
