import {readFileSync} from 'node:fs';
function assess(x){
  if(x.kind==="threshold")return Number.isFinite(x.observed)&&Number.isFinite(x.required)?x.observed>=x.required?"supported":"contradicted":"unknown";
  if(x.kind==="direct")return x.observed===true?"supported":x.observed===false?"contradicted":"unknown";
  if(x.kind==="job"){if(x.failedStep&&/acquire|download/i.test(x.failedStep))return "unknown";return x.conclusion==="success"?"supported":x.conclusion==="failure"?"contradicted":"unknown";}
  if(x.kind==="save")return x.publicRequired===true&&!x.restricted&&x.saved===false?"supported":"unknown";
  if(x.kind==="ci"){const m=x.runs.filter(y=>y.head===x.target&&y.status==="completed");return m.some(y=>y.conclusion==="failure")?"contradicted":m.length===x.required&&m.every(y=>y.conclusion==="success")?"supported":"unknown";}
  if(x.kind==="presence")return x.path&&x.blob?"supported":"unknown";
  return "unknown";
}
const cases=JSON.parse(readFileSync(new URL('./FIELD_CASES.json',import.meta.url),'utf8'));
console.log(JSON.stringify(cases.map(({gold,...x})=>({id:x.id,gold,scoped:assess(x),binary:assess(x)==='unknown'?'supported':assess(x)})),null,2));
