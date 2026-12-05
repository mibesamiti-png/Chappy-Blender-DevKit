/* One-shot read-only diagnostic; do not merge into the required offline workflow. */
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const repo = "mibesamiti-png/Chappy-Blender-DevKit";
const branch = "feature/v0.18-shape-diagnostics";
const api = "https://api.github.com/repos/"+repo;
const query = "?ref="+encodeURIComponent(branch);
const fixed = new Map([
  [api+"/contents/docs/project/STATE.json"+query,"state"],
  [api+"/pulls?state=all&sort=updated&direction=desc&per_page=100","prs"],
  [api+"/actions/runs?per_page=100","runs"],
  [api+"/issues/125","issue"],
  [api+"/contents/docs/PARALLEL_ROLLING_QUEUE.md"+query,"fallback"],
]);
const raw = "https://raw.githubusercontent.com/"+repo+"/"+branch+"/docs/PARALLEL_ROLLING_QUEUE.md";
const classify = url => {
  if(fixed.has(url))return fixed.get(url);
  if(url.startsWith(raw+"?_=")&&/^\d+$/.test(url.slice(raw.length+3)))return "raw";
  return null;
};
const browser = await chromium.launch({headless:true});
const report = {scope:"real Chromium file origin; anonymous public GET only; no mocks",result:"not_passed",requests:[],responses:[],blocked:[],errors:[]};
try {
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  // Disable recurring polling for this one-shot probe, no app source changes.
  await page.addInitScript(()=>{localStorage.setItem("cbdk-live-v1-auto","false")});
  page.on("pageerror", e=>report.errors.push(e.name));
  page.on("response", response=>{
    const key=classify(response.url());
    if(key)report.responses.push({key,status:response.status()});
  });
  await page.route(/^https?:\/\//,async route=>{
    const req=route.request(),key=classify(req.url()),method=req.method();
    const headers=await req.allHeaders();
    if(!key||!["GET","OPTIONS"].includes(method)||headers.authorization||headers.cookie||
       report.requests.filter(x=>x.method==="GET").length>=6||
       report.requests.length>=12||
       report.requests.some(x=>x.key===key&&x.method===method)){
      report.blocked.push({key:key||"unexpected",method});
      await route.abort();return;
    }
    report.requests.push({key,method});
    await route.continue();
  });
  await page.goto(pathToFileURL(resolve("docs/dashboard/index.html")).href,{waitUntil:"load",timeout:25000});
  await page.waitForFunction(()=>!document.getElementById("refresh").disabled,{},{timeout:30000});
  const read=id=>page.locator("#"+id).innerText();
  report.connection=await read("connection");
  report.round=await read("round");
  report.progress=await read("progress");
  report.rate=await read("rate");
  report.initialSilent=(await read("flash"))===""&&await page.locator("#sound").getAttribute("aria-pressed")==="false";
  report.autoOff=await page.locator("#automatic").getAttribute("aria-pressed")==="false";
  report.error=report.connection==="更新成功"?"":(await read("errorBox")).slice(0,200);
  assert.deepEqual(report.blocked,[]);
  assert.deepEqual(report.errors,[]);
  assert.equal(report.autoOff,true);
  assert.equal(report.connection,"更新成功");
  assert.match(report.round,/^R\d+$/);
  assert.match(report.progress,/^\d+%$/);
  assert.equal(report.initialSilent,true);
  for(const key of ["state","prs","runs","issue"]){
    assert.equal(report.requests.filter(x=>x.key===key&&x.method==="GET").length,1);
    assert.ok(report.responses.some(x=>x.key===key&&x.status===200));
  }
  assert.ok(report.responses.some(x=>(x.key==="raw"||x.key==="fallback")&&x.status===200));
  report.result="passed";
}catch(e){report.failure=e.name;process.exitCode=1}
finally{
  await browser.close();
  console.log("CBDK_DASHBOARD_LIVE_API_OBSERVATION "+JSON.stringify(report));
}
