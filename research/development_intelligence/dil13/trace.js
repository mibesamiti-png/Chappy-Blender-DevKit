// DIL-13 sequential experiment. Composes unchanged decision.js targeted().
// In-memory trusted journal model only: no network, real executor or permission grant.
const MUTATING = new Set(["RESUME","ASSIGN","INVESTIGATE","REQUEST_APPROVAL","REPORT_BLOCKER"]);
function replay(trace, mode) {
  const journal = {events:new Set(), ops:new Map(), pending:new Map(),
    high:new Map(), closed:false, reads:0, effects:0};
  const rows=[];
  for (const e of trace.events) {
    const c={...e.input}, s=c.remote, actor=c.actor;
    const eventKey=JSON.stringify([c.task,actor,e.id]);
    const out=(action,reads=0,effect=false)=>({action,reads,effect});
    let x;
    if (mode === "stale") {
      x={...staleStop(c),effect:false};
    } else if (mode === "snapshot") {
      const d=targeted(c);
      x={...d,effect:MUTATING.has(d.action)};
    } else {
      if (journal.events.has(eventKey)) {
        x=out("DUPLICATE_EVENT");
      } else {
        journal.events.add(eventKey);
        if (journal.closed && c.event !== "goal_change") c.local="COMPLETE";
        c.rev=Math.max(c.rev,journal.high.get(c.task)||0);
        const d=targeted(c);
        if (d.reads && journal.reads >= trace.readBudget) {
          x=out("BUDGET_STOP");
        } else {
          x=out(d.action,d.reads);
          const valid=!!(d.reads && s && s.task===c.task && Number.isInteger(s.rev)
              && s.rev>=c.rev && !s.conflict);
          if (d.reads && !valid) x=out("UNKNOWN",d.reads);
          if (valid) {
            journal.high.set(c.task,s.rev);
            const pending=journal.pending.get(actor);
            if (pending && s.receipt && s.receipt.operation===pending &&
                s.receipt.actor===actor && s.receipt.status==="COMMITTED") {
              journal.ops.set(pending,"COMMITTED");
              journal.pending.delete(actor);
            }
            // Never repeat an uncertain mutation or take new work while its outcome
            // is unresolved. A fresh matching durable receipt is needed.
            if (MUTATING.has(x.action) && journal.pending.has(actor)) {
              x=out("RECONCILE_WAIT",d.reads);
            } else if (MUTATING.has(x.action)) {
              const op=s.operation;
              if (typeof op!=="string" || !op) x=out("UNKNOWN",d.reads);
              else if (journal.ops.has(op)) x=out("DUPLICATE_OPERATION",d.reads);
              else if (journal.effects>=trace.effectBudget) x=out("BUDGET_STOP",d.reads);
              else {
                // Simulated atomic reservation BEFORE effect. outcome is an injected
                // transport outcome, not something the decision engine can predict.
                journal.ops.set(op,"PENDING");
                journal.pending.set(actor,op);
                x=out(d.action,d.reads,true);
                if (e.outcome==="ack") {
                  journal.ops.set(op,"COMMITTED");
                  journal.pending.delete(actor);
                }
              }
            }
          }
          if (x.action==="STOP" && (c.local==="COMPLETE" ||
              (valid && s.status==="COMPLETE"))) journal.closed=true;
        }
      }
    }
    journal.reads+=x.reads;
    journal.effects+=Number(x.effect);
    rows.push({event:e.id,actor,...x});
  }
  return {rows,reads:journal.reads,effects:journal.effects};
}
