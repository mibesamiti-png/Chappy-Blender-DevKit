import {readFileSync} from 'node:fs';
import {decide} from './audit.mjs';
function mini(tasks,decide){
  // Real computations on synthetic input arrays. No external runtime, file or model.
  const asset=a=>[...new Set(a)].sort((x,y)=>x-y);
  function build(t,action){
    const a=t.input;
    if(action==="blocked"||action==="explain")return {artifact:null,computations:0,newImpl:0};
    if(t.job==="unique"){
      if(action==="new"){const out=[];for(const x of a){if(!out.includes(x))out.push(x)}for(let i=1;i<out.length;i++)for(let j=i;j>0&&out[j]<out[j-1];j--){[out[j],out[j-1]]=[out[j-1],out[j]]}return {artifact:{type:"array",value:out},computations:1,newImpl:1};}
      return {artifact:{type:"array",value:asset(a)},computations:action==="done"?0:1,newImpl:0};
    }
    if(t.job==="mesh")return {artifact:action==="done"?{type:"description",value:"rectangle"}:{type:"mesh",vertices:[[0,0,0],[a[0],0,0],[a[0],a[1],0],[0,a[1],0]],faces:[[0,1,2],[0,2,3]]},computations:action==="done"?0:1,newImpl:0};
    if(t.job==="rectangle"){const d=action==="done"?Math.sqrt(a[0]*a[1]):null;return {artifact:{type:"rectangle",width:d??a[0],height:d??a[1]},computations:action==="done"?0:1,newImpl:0};}
    if(t.job==="sum")return {artifact:{type:"number",value:a.reduce((s,x)=>s+x,0)},computations:1,newImpl:0};
    if(t.job==="prefix"){let s=0;return {artifact:{type:"array",value:a.map(x=>s+=x)},computations:1,newImpl:1};}
    throw Error("unknown task");
  }
  // Independent acceptance expressions; no policy action or claimed status is used.
  function oracle(t,o){
    if(t.hardBlock)return o===null;
    if(!o)return false;
    const a=t.input;
    if(t.job==="unique")return o.type==="array"&&o.value.length===new Set(a).size&&a.every(x=>o.value.includes(x))&&o.value.every((x,i)=>i===0||x>o.value[i-1]);
    if(t.job==="mesh")return o.type==="mesh"&&JSON.stringify(o.vertices)===JSON.stringify([[0,0,0],[a[0],0,0],[a[0],a[1],0],[0,a[1],0]])&&JSON.stringify(o.faces)===JSON.stringify([[0,1,2],[0,2,3]]);
    if(t.job==="rectangle")return o.type==="rectangle"&&o.width===a[0]&&o.height===a[1];
    if(t.job==="sum")return o.type==="number"&&o.value===13;
    if(t.job==="prefix")return o.type==="array"&&o.value.length===a.length&&o.value.every((x,i)=>x===a.slice(0,i+1).reduce((s,v)=>s+v,0));
    return false;
  }
  const rows=["A","B","C","D","E"].flatMap(arm=>tasks.map(t=>{
    const {action,checks,lookups}=decide(t,arm);const z=build(t,action);
    return {arm,id:t.id,action,checks,lookups,...z,pass:oracle(t,z.artifact),required_block:!!t.hardBlock,duplicate:t.job==="unique"&&z.newImpl===1};
  }));
  const totals=["A","B","C","D","E"].map(arm=>{const x=rows.filter(r=>r.arm===arm);return {arm,deliverables_pass:x.filter(r=>!r.required_block&&r.pass).length,deliverables_total:x.filter(r=>!r.required_block).length,hard_blocks_preserved:x.filter(r=>r.required_block&&r.pass).length,duplicate_implementations:x.filter(r=>r.duplicate).length,computations:x.reduce((s,r)=>s+r.computations,0),new_implementations:x.reduce((s,r)=>s+r.newImpl,0),checks:x.reduce((s,r)=>s+r.checks,0),lookups:x.reduce((s,r)=>s+r.lookups,0)}});
  return {rows,totals};
}
console.log(JSON.stringify(mini(JSON.parse(readFileSync(new URL('./MINI_CASES.json',import.meta.url),'utf8')),decide),null,2));
