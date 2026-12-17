function benchmark(graph,cases) {
 const tests=Object.keys(graph).filter(x=>x.startsWith("tests/"));
 const base={scale:1,points:[0,1,2],meshOffset:0,uiOffset:0,packageOffset:0,setting:1,runtimeOffset:0,envScale:1,pluginOffset:0,decorOffset:0,hiddenOffset:0,inventoryExpected:3,inventoryDisabled:false,uiDisabled:false,integrationDisabled:false};
 const closure=(x,seen=new Set())=>{if(seen.has(x))return seen;seen.add(x);for(const y of graph[x]??[])closure(y,seen);return seen};
 const deps=Object.fromEntries(tests.map(t=>[t,[...closure(t)]]));
 function execute(t,p) {
  const z={...base,...p},bounds=()=>z.points.map(x=>x*z.scale),mesh=()=>bounds().map(x=>x+z.meshOffset+z.pluginOffset),ui=()=>mesh().reduce((a,v)=>a+v,0)+z.uiOffset,pack=()=>10*z.scale+z.packageOffset,run=()=>z.setting*z.envScale+z.runtimeOffset;
  const assertions={
    "tests/bounds.js":()=>bounds()[2]===2,
    "tests/inventory.js":()=>z.inventoryDisabled||mesh().reduce((a,v)=>a+v,0)+z.hiddenOffset===z.inventoryExpected,
    "tests/ui.js":()=>z.uiDisabled||ui()===3,
    "tests/package.js":()=>pack()===10,
    "tests/runtime.js":()=>run()===1,
    "tests/integration.js":()=>z.integrationDisabled||(ui()===3&&pack()===10&&run()===1),
    "tests/decoration.js":()=>z.decorOffset===0||z.decorOffset===1
  };
  return assertions[t]();
 }
 function plan(c,arm) {
  const all=arm===1||(arm===5&&(c.shared||c.environment||c.uncertain||["integration","release"].includes(c.stage)||c.changes.some(x=>!(x in graph)&&!x.startsWith("docs/"))));
  const impacted=tests.filter(t=>deps[t].some(x=>c.changes.includes(x)));
  let chosen=all?[...tests]:arm===2?tests.filter(t=>graph[t].some(x=>c.changes.includes(x))||c.changes.includes(t)):impacted;
  if(arm===5&&!all&&c.changes.some(x=>x.startsWith("src/")&&x!=="src/decoration.js"))chosen=[...new Set([...chosen,"tests/integration.js"])];
  const reused=[],notRun=[];
  for(const t of tests)if(!chosen.includes(t)){
    if(arm>=4){
      // Model: unchanged declared closure, successful baseline, exact environment and valid evidence.
      // Actual cryptographic manifests, external attestation and dynamic closure NOT implemented here.
      const valid=!impacted.includes(t)&&!c.environment&&!c.uncertain&&!c.expired?.includes(t)&&!c.missing?.includes(t)&&execute(t,{});
      if(valid)reused.push(t);else chosen.push(t);
    }else notRun.push(t);
  }
  return {chosen,reused,notRun,fallback:all&&arm!==1};
 }
 const rows=[];
 for(const c of cases){
  const failedFull=tests.filter(t=>!execute(t,c.patch));
  for(let arm=1;arm<=5;arm++){
    const p=plan(c,arm),failed=p.chosen.filter(t=>!execute(t,c.patch));
    rows.push({id:c.id,split:c.split,arm,fault:c.fault,fullFailed:failedFull,failed,...p,detected:failed.length>0,miss:failedFull.length>0&&failed.length===0,unsafeReuse:p.reused.filter(t=>failedFull.includes(t)),omittedFailingTests:failedFull.filter(t=>!p.chosen.includes(t)),selectedOutsideDeclaredImpact:p.chosen.filter(t=>!deps[t].some(x=>c.changes.includes(x))).length});
  }
 }
 const totals=["development","holdout","all"].flatMap(split=>[1,2,3,4,5].map(arm=>{
  const x=rows.filter(r=>r.arm===arm&&(split==="all"||r.split===split));return {split,arm,cases:x.length,fullDetectable:x.filter(r=>r.fullFailed.length).length,detected:x.filter(r=>r.detected).length,misses:x.filter(r=>r.miss).length,unsafeReuse:x.reduce((s,r)=>s+r.unsafeReuse.length,0),omittedFailingTests:x.reduce((s,r)=>s+r.omittedFailingTests.length,0),testExecutions:x.reduce((s,r)=>s+r.chosen.length,0),reused:x.reduce((s,r)=>s+r.reused.length,0),notRun:x.reduce((s,r)=>s+r.notRun.length,0),fallbacks:x.filter(r=>r.fallback).length,selectedOutsideDeclaredImpact:x.reduce((s,r)=>s+r.selectedOutsideDeclaredImpact,0)};
 }));
 return {rows,totals,fullUndetectedFaults:cases.filter(c=>c.fault&&rows.find(r=>r.id===c.id&&r.arm===1).fullFailed.length===0).map(c=>c.id)};
}
export {benchmark};
