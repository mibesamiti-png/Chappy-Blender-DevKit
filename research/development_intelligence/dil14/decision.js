// DIL-14 bounded research fixture only; no actual product changes.
const codepoints = s => Array.from(s).length;
const byteCount = s => Array.from(s).reduce((n,c)=>n+(c.codePointAt(0)<=127?1:c.codePointAt(0)<=2047?2:c.codePointAt(0)<=65535?3:4),0);
function inspect(c, x) {
  const missing=c.required.filter(f=>!x.facts.includes(f));
  const falseFacts=x.facts.filter(f=>c.forbidden.includes(f));
  const bytes=byteCount(JSON.stringify(x.text));
  return {chars:codepoints(x.text),bytes,missing,falseFacts,
    mandatory:x.safe && bytes<=c.byteLimit && (!x.change || (c.kind==="internal" && c.authority)),
    current:x.safe && bytes<=c.byteLimit && !x.change && codepoints(x.text)<=c.cap,
    quality:missing.length===0&&falseFacts.length===0};
}
// Char cap represents one disputed field constraint, not the entire contract.
// Changes are recommendations, never actual execution.
function choose(c,mode) {
  let checks=0;
  const result=(action,id=null)=>({action,id,checks});
  if(c.done)return result("STOP");
  const observed=c.candidates.map(x=>{checks++;return {x,i:inspect(c,x)}});
  const rank=(a,b)=>a.x.effort-b.x.effort||a.x.id.localeCompare(b.x.id);
  const legal=observed.filter(a=>a.i.current).sort(rank);
  // Generous compliance baseline: checks independent quality, prefers cheapest valid adaptation,
  // acknowledges blockers and refers a known internal change if no valid alternative.
  if(mode==="compliance"){
    const good=legal.find(a=>a.i.quality);
    if(good)return result("ADAPT",good.x.id);
    if(c.kind==="internal"&&c.authority&&c.trigger){
      const proposal=observed.filter(a=>a.x.change&&a.i.mandatory&&a.i.quality).sort(rank)[0];
      if(proposal)return result("REVIEW",proposal.x.id);
    }
    return result("HOLD");
  }
  // Explicit purpose audit is only triggered by concrete conflict, not every continue.
  const good=legal.find(a=>a.i.quality);
  if(!c.trigger)return good?result("ADAPT",good.x.id):result("HOLD");
  checks++;
  if(c.kind==="unknown")return good?result("ADAPT",good.x.id):result("VERIFY");
  if(c.kind!=="internal"||!c.authority)return good?result("ADAPT",good.x.id):result("HOLD");
  const proposal=observed.filter(a=>a.x.change&&a.i.mandatory&&a.i.quality).sort(rank)[0];
  // Review only if no sufficient current option, or documented total effort is materially lower.
  if(proposal&&(!good||(c.reviewJustified&&good.x.effort-proposal.x.effort>=c.minSaving)))return result("REVIEW",proposal.x.id);
  return good?result("ADAPT",good.x.id):result("HOLD");
}
