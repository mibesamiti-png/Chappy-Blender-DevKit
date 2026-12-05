/* Real Chromium, synthetic GitHub responses only; no live API or audible-sound claim. */
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const repo = "mibesamiti-png/Chappy-Blender-DevKit";
const branch = "feature/v0.18-shape-diagnostics";
const stamp = "2026-12-01T10:00:00Z";
const five = ["CBDK Python tests", "CBDK Windows PowerShell launcher regression",
  "CBDK Blender multi-version runtime smoke", "CBDK offline 3D browser interaction smoke",
  "CBDK durable handoff"];
const seven = five.concat(["CBDK Windows kit package", "CBDK Agent Skill package"]);
const state = { requirements: [{status:"implemented"},{status:"partial"}],
  release:{current:"0.17.0",next_planned:"0.18.0"},next_actions:[
    {id:"NEXT-024",priority:24,status:"in_progress",title:"Live dashboard",acceptance:"LIVE_ACCEPTANCE"},
    {id:"NEXT-004",priority:1,status:"deferred",title:"Deferred install",acceptance:"DEFERRED_ACCEPTANCE"},
    {id:"NEXT-002",priority:2,status:"in_progress",title:"Undo and Redo",acceptance:"UNDO_ACCEPTANCE <not markup>"},
    {id:"NEXT-001",priority:6,status:"done",title:"DONE_MUST_NOT_DISPLAY"}
  ] };
const queue = "## R30 正式割当\n### R30 B\nSTALE_TASK_MUST_NOT_DISPLAY";
const b = {number:9001,title:"[Team B R31] Synthetic fixture",head:{sha:"synthetic-b"},
  created_at:stamp,updated_at:stamp};
const a = {number:9002,title:"[A][R31] Integrated synthetic fixture",head:{sha:"synthetic-candidate"},
  merge_commit_sha:"synthetic-merge",merged_at:stamp,created_at:stamp,updated_at:stamp};
const activityCandidate={number:9003,title:"[A] Individual dashboard <not markup>",base:{ref:branch},state:"open",draft:true,head:{sha:"synthetic-individual"},updated_at:stamp};
const activityMerged={...a,base:{ref:branch},state:"closed"};
const closedExperiment={...activityCandidate,number:9004,state:"closed",title:"[A] CLOSED_EXPERIMENT"};
const releasePR={...activityCandidate,number:25,base:{ref:"main"},title:"[A] MAIN_RELEASE"};
const researchPR={...activityCandidate,number:115,title:"[Research] RESEARCH_DRAFT"};
const makeRuns = (names,sha,event="pull_request") => names.map(name=>({
  name,head_sha:sha,event,status:"completed",conclusion:"success",created_at:stamp,updated_at:stamp,pull_requests:[]
}));
const encoded = x=>({encoding:"base64",content:Buffer.from(x,"utf8").toString("base64")});
const board = (state,revision)=>({number:125,body:"```json\n"+JSON.stringify({
  schema:"cbdk-role-dispatch-v1",revision,state,round:"R31",phase:"normal",development_branch:branch
})+"\n```"});

const browser=await chromium.launch({headless:true});
try {
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  const errors=[],unexpected=[],requests=[];
  let mode="paused", revision=35, runs=[], rawFails=false, failIssue=false, holdState=null;
  page.on("pageerror",e=>errors.push(e.message));
  // Observe actual AudioContext oscillator starts, not human audibility.
  await page.addInitScript(()=>{
    window.__cbdkStarts=0;
    window.__cbdkPeaks=[];
    const ramp=AudioParam.prototype.exponentialRampToValueAtTime;
    AudioParam.prototype.exponentialRampToValueAtTime=function(value,...args){
      const result=ramp.call(this,value,...args);
      if(value>0.0001)window.__cbdkPeaks.push(value);
      return result;
    };
    const start=OscillatorNode.prototype.start;
    OscillatorNode.prototype.start=function(...args){
      const result=start.apply(this,args);
      window.__cbdkStarts++;
      return result;
    };
  });
  await page.route(/^https?:\/\//,async route=>{
    const req=route.request(),url=new URL(req.url());
    requests.push(req.url());
    if(req.method()==="OPTIONS"){
      await route.fulfill({status:204,headers:{"access-control-allow-origin":"*",
        "access-control-allow-methods":"GET, OPTIONS","access-control-allow-headers":"accept,x-github-api-version"}});
      return;
    }
    const headers={"access-control-allow-origin":"*","access-control-expose-headers":"x-ratelimit-remaining",
      "x-ratelimit-remaining":"42"};
    let data,status=200;
    if(req.method()!=="GET"||req.headers()["authorization"]){
      unexpected.push(req.url());await route.abort();return;
    }
    if(url.hostname==="raw.githubusercontent.com"&&url.pathname==="/"+repo+"/"+branch+"/docs/PARALLEL_ROLLING_QUEUE.md"){
      await route.fulfill({status:rawFails?404:200,headers,contentType:"text/plain; charset=utf-8",body:rawFails?"missing":queue});return;
    }
    const prefix="/repos/"+repo;
    if(url.hostname!=="api.github.com"||!url.pathname.startsWith(prefix+"/")){
      unexpected.push(req.url());await route.abort();return;
    }
    switch(url.pathname.slice(prefix.length)){
      case "/contents/docs/project/STATE.json": if(holdState)await holdState;data=encoded(JSON.stringify(state));break;
      case "/contents/docs/PARALLEL_ROLLING_QUEUE.md": data=encoded(queue);break;
      case "/issues/125":
        if(failIssue){status=403;headers["x-ratelimit-remaining"]="0";data={message:"rate limited"};}
        else data=board(mode,revision);
        break;
      case "/pulls": data=[activityMerged,b,activityCandidate,closedExperiment,releasePR,researchPR];break;
      case "/actions/runs": data={workflow_runs:runs};break;
      default: unexpected.push(req.url());await route.abort();return;
    }
    await route.fulfill({status,headers,contentType:"application/json",body:JSON.stringify(data)});
  });
  const txt=id=>page.locator("#"+id).innerText();
  const count=()=>page.evaluate(()=>window.__cbdkStarts);
  const settle=async()=>{await page.waitForFunction(()=>!document.getElementById("refresh").disabled)};
  const refresh=async()=>{await page.locator("#refresh").click();await settle()};
  await page.goto(pathToFileURL(resolve("docs/dashboard/index.html")).href,{waitUntil:"load"});
  await settle();
  assert.equal(await txt("connection"),"更新成功");
  assert.equal(await txt("round"),"R31");
  assert.match(await txt("teamSummary"),/休止・追加割当なし/);
  for(const team of ["A","B","C","D"])assert.match(await txt("status"+team),/休止/);
  assert.doesNotMatch(await txt("tasks"),/STALE_TASK_MUST_NOT_DISPLAY/);
  assert.equal(await txt("progress"),"75%");
  assert.match(await txt("activitySummary"),/未マージ 1件/);
  assert.match(await txt("prActivity"),/#9003.*Individual dashboard <not markup>/);
  assert.match(await txt("prActivity"),/ドラフトPR/);
  assert.match(await txt("prActivity"),/最新統合/);
  assert.match(await txt("prActivity"),/未観測 7/);
  assert.doesNotMatch(await txt("prActivity"),/CLOSED_EXPERIMENT|MAIN_RELEASE|RESEARCH_DRAFT/);
  assert.equal(await page.locator("#prActivity not").count(),0);
  assert.match(await txt("taskCounts"),/完了 1 \/ 継続 2 \/ 未着手 0 \/ 保留 1 \/ 全 4/);
  assert.deepEqual(await page.locator("#openTasks .tasktop").allTextContents(),[
    "継続 / NEXT-002 / 優先度 2","継続 / NEXT-024 / 優先度 24","保留 / NEXT-004 / 優先度 1"]);
  assert.doesNotMatch(await txt("openTasks"),/DONE_MUST_NOT_DISPLAY/);
  const firstDetails=page.locator('#openTasks details[data-task-id="NEXT-002"]');
  await firstDetails.locator("summary").click();
  assert.match(await firstDetails.innerText(),/UNDO_ACCEPTANCE <not markup>/);
  assert.equal(await firstDetails.locator("not").count(),0);
  assert.equal(await count(),0);
  assert.equal(await txt("flash"),"");
  await page.locator("#automatic").click();
  assert.equal(await page.locator("#automatic").getAttribute("aria-pressed"),"false");
  await page.locator("#sound").click();
  await page.waitForFunction(()=>document.getElementById("sound").getAttribute("aria-pressed")==="true");
  assert.equal(await txt("soundVolumeValue"),"100%");
  await page.locator("#soundVolume").fill("0");
  await page.locator("#previewSound").click();
  assert.equal(await count(),0,"Zero volume must not create oscillators");
  assert.match(await txt("flash"),/無音/);
  await page.locator("#soundVolume").fill("40");
  assert.equal(await txt("soundVolumeValue"),"40%");
  await page.locator("#previewSound").click();
  assert.equal(await count(),3);
  assert.ok((await page.evaluate(()=>window.__cbdkPeaks)).every(v=>Math.abs(v-.022)<1e-7));
  assert.equal((await page.evaluate(()=>window.__cbdkPeaks)).length,3);
  assert.match(await txt("flash"),/試聴/);

  mode="active";revision=36;
  runs=makeRuns(five.slice(0,4),"synthetic-b").concat(makeRuns(["CBDK Blender verified archive cache prime"],"synthetic-merge","push"));
  await refresh();
  assert.match(await txt("statusB"),/確認中/);
  assert.equal(await firstDetails.getAttribute("open"),"");
  assert.match(await firstDetails.innerText(),/UNDO_ACCEPTANCE/);
  assert.doesNotMatch(await txt("statusA"),/^完了$/);
  assert.equal(await count(),3);

  runs=makeRuns(five,"synthetic-b").concat(makeRuns(seven,"synthetic-merge"),
    makeRuns(five.slice(0,2),"synthetic-individual"),
    [{...makeRuns([five[2]],"synthetic-individual")[0],status:"queued",conclusion:null}]);
  await refresh();
  assert.equal(await txt("statusB"),"完了");
  assert.equal(await txt("statusA"),"完了");
  assert.match(await txt("prActivity"),/独立CI 7\/7 成功/);
  assert.match(await txt("prActivity"),/成功 2 \/ 実行・待機 1 \/ 失敗 0 \/ その他 0 \/ 未観測 4/);
  assert.match(await txt("prActivity"),/CI実行・待機を観測/);
  assert.match(await txt("flash"),/A・B 完了を新規検出/);
  assert.equal(await count(),9);
  assert.equal((await page.evaluate(()=>window.__cbdkPeaks)).length,9);
  assert.ok((await page.evaluate(()=>window.__cbdkPeaks)).every(v=>Math.abs(v-.022)<1e-7));
  await refresh();
  assert.equal(await count(),9);
  assert.equal(await txt("flash"),"");

  failIssue=true;
  await refresh();
  assert.match(await txt("connection"),/取得失敗/);
  assert.match(await txt("errorBox"),/利用上限/);
  assert.match(await txt("prActivity"),/独立CI 7\/7 成功/);
  assert.equal(await firstDetails.getAttribute("open"),"");
  assert.match(await txt("taskCounts"),/継続 2/);
  assert.equal(await count(),9);
  assert.equal(await txt("round"),"R31");
  failIssue=false;rawFails=true;mode="paused";revision=37;
  await refresh();
  assert.equal(await txt("connection"),"更新成功");
  assert.match(await txt("teamSummary"),/休止・追加割当なし/);
  assert.equal(await count(),9);
  assert.ok(requests.some(x=>x.includes("/contents/docs/PARALLEL_ROLLING_QUEUE.md?")),"Raw fallback not exercised");

  mode="active";revision=38;rawFails=false;
  await page.reload({waitUntil:"load"});await settle();
  assert.equal(await txt("connection"),"更新成功");
  assert.equal(await txt("statusB"),"完了");
  assert.equal(await txt("flash"),"");
  assert.equal(await count(),0);
  assert.equal(await page.locator("#automatic").getAttribute("aria-pressed"),"false");
  assert.equal(await page.locator("#sound").getAttribute("aria-pressed"),"false");
  assert.equal(await page.locator("#soundVolume").inputValue(),"40");
  assert.equal(await txt("soundVolumeValue"),"40%");
  await page.locator("#sound").click();
  await page.waitForFunction(()=>document.getElementById("sound").getAttribute("aria-pressed")==="true");
  await refresh();
  assert.equal(await count(),0,"Completion re-announced after reload");
  // Exercise the real listener in Chromium with controlled visibility/time;
  // this is not a physical OS tab switch or an actual GitHub API request.
  const batches=()=>requests.filter(x=>x.includes("/contents/docs/project/STATE.json?")).length;
  const resume=async(visibility,advance)=>page.evaluate(({visibility,advance})=>{
    if(!window.__cbdkResumeClock){
      const realNow=Date.now.bind(Date);
      window.__cbdkResumeClock={realNow,offset:0};
      Date.now=()=>realNow()+window.__cbdkResumeClock.offset;
    }
    window.__cbdkResumeClock.offset+=advance;
    Object.defineProperty(document,"visibilityState",{configurable:true,value:visibility});
    document.dispatchEvent(new Event("visibilitychange"));
  },{visibility,advance});
  const beforeResume=batches();
  await resume("visible",300000); // auto remains OFF
  await page.waitForTimeout(150);
  assert.equal(batches(),beforeResume,"Auto OFF must suppress resume refresh");
  await page.locator("#automatic").click();
  assert.equal(await page.locator("#automatic").getAttribute("aria-pressed"),"true");
  await resume("hidden",0);
  await page.waitForTimeout(150);
  assert.equal(batches(),beforeResume,"Hidden event must not refresh");
  let releaseState;
  holdState=new Promise(resolve=>{releaseState=resolve});
  try{
    await resume("visible",0);
    await page.waitForFunction(()=>document.getElementById("refresh").disabled);
    // Another visible event during the outstanding batch must not duplicate it.
    await resume("visible",300000);
    assert.equal(await page.locator("#refresh").isDisabled(),true);
  }finally{releaseState();holdState=null}
  await settle();
  assert.equal(batches(),beforeResume+1,"Stale visible resume must fetch once");
  assert.equal(await txt("connection"),"更新成功");
  assert.equal(await count(),0,"Resume must not replay known completions");
  await resume("visible",-300000);
  await page.waitForTimeout(150);
  assert.equal(batches(),beforeResume+1,"Fresh visible resume must not fetch again");
  await page.evaluate(()=>{
    Date.now=window.__cbdkResumeClock.realNow;
    delete document.visibilityState;
    delete window.__cbdkResumeClock;
  });
  assert.deepEqual(errors,[]);
  assert.deepEqual(unexpected,[]);
  console.log("CBDK_DASHBOARD_BROWSER_PASS paused active exact_sha cache_only_rejected preview dedup rate_limit raw_fallback reload oscillator_observed visibility_resume_simulated stale_once busy_suppressed auto_off fresh_suppressed open_tasks_sorted deferred_distinct details_persist stale_tasks_retained volume_zero volume_gain volume_persist individual_pr_activity exact_merge_ci candidate_observation_only synthetic_http_only");
}finally{await browser.close()}
