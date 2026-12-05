/* A independent DOM observation channel. D's specialist smoke is unchanged. */
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";

const [file,digest] = process.argv.slice(2);
const url = pathToFileURL(resolve(file)).href;
const hash = data => createHash("sha256").update(data).digest("hex");
const beforeHash = hash(await readFile(file));
const browser = await chromium.launch({headless:true});
try {
  const page = await browser.newPage({viewport:{width:1400,height:900}});
  let errors=0, network=0;
  page.on("pageerror",()=>errors++);
  page.on("console",m=>{if(m.type()==="error")errors++;});
  await page.route("**/*",async route=>{
    if(route.request().url()!==url){network++;await route.abort();}
    else await route.continue();
  });
  await page.goto(url);
  await page.waitForFunction(()=>document.querySelector("#status")?.textContent.includes("連動視点を使用中"));
  const read=()=>page.evaluate(()=>{
    const el=id=>document.getElementById(id);
    const data=JSON.parse(el("cbdk-viewer-data").textContent);
    const status=el("nav-status");
    const [position,count]=el("nav-position").textContent.split("/").map(Number);
    const selection=Object.fromEntries(["reference","candidate"].map(side=>[side,el("part-"+side).value]));
    return {state:{selection,position:el("nav-position").textContent.trim(),
       previous_enabled:!el("nav-prev").disabled,next_enabled:!el("nav-next").disabled},
       status:status.dataset.state,label:status.textContent,position,count,
       rows:data.navigation.rows,digest:data.navigation.baseline_review_sha256,
       flags:["hide-low","show-boundaries","show-sensitive"].map(id=>el(id).checked),
       images:["reference","candidate"].map(s=>el("canvas-"+s).toDataURL())};
  });
  const initial=await read();
  assert.equal(initial.digest,digest);
  assert.equal(initial.position,0);
  await page.locator("#canvas-reference").focus();
  await page.keyboard.press("ArrowRight");
  const orbit=await read();
  assert.ok(orbit.images.every((v,i)=>v!==initial.images[i]));
  await page.locator("#show-boundaries").uncheck();
  await page.locator("#show-sensitive").uncheck();
  const flags=(await read()).flags;
  const trace=[], observed=new Map();
  function check(v){
    assert.equal(v.digest,digest);
    assert.equal(v.status,v.count?"ready":"empty");
    assert.equal(v.count,initial.count);
    if(v.position){
      const row=v.rows[v.position-1];
      const side=row.side==="reference"?"参照モデル":"生成モデル";
      assert.equal(v.label,side+" "+row.part_id+"（赤"+row.high+" 黄"+row.medium+"）");
      observed.set(v.position-1,{...row});
    }
  }
  for(const action of ["PREVIOUS",...Array(initial.count+1).fill("NEXT"),...Array(Math.max(1,initial.count)).fill("PREVIOUS")]){
    const before=await read();check(before);
    const enabled=action==="NEXT"?before.state.next_enabled:before.state.previous_enabled;
    if(enabled)await page.locator(action==="NEXT"?"#nav-next":"#nav-prev").click();
    const after=await read();check(after);
    assert.deepEqual(after.flags,flags);
    if(enabled){
      const row=after.rows[after.position-1];
      const other=row.side==="reference"?1:0;
      assert.equal(after.images[other],before.images[other]);
    }else{
      assert.deepEqual(after.images,before.images);
      assert.deepEqual(after.state,before.state);
    }
    trace.push({action,before:before.state,after:after.state});
  }
  assert.equal(observed.size,initial.count);
  assert.equal(network,0);assert.equal(errors,0);
  assert.equal(hash(await readFile(file)),beforeHash);
  console.log("CBDK_R30_BROWSER_PARENT "+JSON.stringify({trace,rows:[...observed.entries()].sort((a,b)=>a[0]-b[0]).map(x=>x[1]),network_requests:network,runtime_errors:errors,viewer_unchanged:true,camera_preserved:true,overlays_preserved:true}));
}finally{await browser.close();}
