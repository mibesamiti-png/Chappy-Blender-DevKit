/* R30 real Chromium navigation regression. Only the fixed CBDK synthetic
 * viewer supplied by A, never arbitrary remote URLs or private model data.
 * The viewer and navigation DOM hook are A-owned; no renderer here. */
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { chromium } from "playwright";

const orders = {
  shifted: [["candidate", "2"], ["reference", "2"]],
  swapped: [["candidate", "1"], ["reference", "2"]],
  control: [],
};
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");

async function run() {
  assert.equal(process.argv.length, 5,
    "Pass fixed synthetic HTML path, shifted/control/swapped, and expected review SHA256");
  const [file, fixture, digest] = process.argv.slice(2);
  assert.ok(Object.hasOwn(orders, fixture));
  assert.match(digest, /^[0-9a-f]{64}$/);
  const before = await readFile(resolve(file));
  assert.ok(before.length <= 2 * 1024 * 1024);
  const url = pathToFileURL(resolve(file)).href;
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });
    const errors = [], network = [];
    page.on("pageerror", () => errors.push("pageerror"));
    page.on("console", msg => { if (msg.type() === "error") errors.push("console_error"); });
    await page.route("**/*", async route => {
      const target = route.request().url();
      if (target !== url) {
        network.push("unexpected_request");
        await route.abort();
      } else {
        await route.continue();
      }
    });
    await page.goto(url, { waitUntil: "load" });
    await page.waitForFunction(() =>
      document.getElementById("status")?.textContent.includes("連動視点を使用中"));
    const expected = orders[fixture];
    const payload = await page.locator("#cbdk-viewer-data").textContent();
    const data = JSON.parse(payload);
    assert.equal(data.cross_file_part_identity_proven, false);
    assert.equal(data.auto_apply, false);
    assert.equal(data.navigation.baseline_review_sha256, digest);
    assert.equal(data.navigation.rows.length, expected.length);
    assert.deepEqual(data.navigation.rows.map(row => [
      row.side, String(Number(row.part_id.slice(5)))
    ]), expected);
    for (const side of ["reference", "candidate"]) {
      assert.equal(await page.locator("#part-"+side+" option").count(), 3);
      assert.equal(data[side].parts.length, 2);
      assert.deepEqual(data[side].parts.map(r=>r.triangle_count), [1,1]);
      assert.deepEqual(data[side].parts.map(r=>r.high),
        [1,2].map(i=>Number(expected.some(([s,n])=>s===side && n===String(i)))));
      assert.deepEqual(data.boundary_observations[side].map(r=>r.boundary_edges),[3,3]);
    }
    const prev=page.locator("#nav-prev"), next=page.locator("#nav-next");
    const position=page.locator("#nav-position"), status=page.locator("#nav-status");
    const selectors=Object.fromEntries(["reference","candidate"].map(s=>[s,page.locator("#part-"+s)]));
    const selected=async()=>Object.fromEntries(await Promise.all(
      Object.entries(selectors).map(async ([s,locator])=>[s,await locator.inputValue()])));
    const images=async()=>page.evaluate(()=>["reference","candidate"].map(side=>
      document.querySelector("#canvas-"+side).toDataURL()));
    const flags=async()=>Promise.all(["hide-low","show-boundaries","show-sensitive"].map(id=>
      page.locator("#"+id).isChecked()));
    const checkPosition=async(index)=>{
      assert.match((await position.innerText()).trim(),
        new RegExp("^"+index+"\\s*/\\s*"+expected.length+"$"));
    };
    await checkPosition(0);
    assert.deepEqual(await selected(),{reference:"all",candidate:"all"});
    assert.equal(await prev.isDisabled(),true);
    assert.equal(await next.isDisabled(),expected.length===0);
    assert.equal(await status.getAttribute("data-state"),expected.length?"ready":"empty");

    // Preserve a non-default shared camera and overlay settings while moving.
    const original=await images();
    await page.locator("#canvas-reference").focus();
    await page.keyboard.press("ArrowRight");
    const orbit=await images();
    assert.ok(orbit.every((v,i)=>v!==original[i]),"both canvases must orbit together");
    await page.locator("#show-boundaries").uncheck();
    await page.locator("#show-sensitive").uncheck();
    const overlayFlags=await flags();
    let cursor=-1;
    const selectedExpected={reference:"all",candidate:"all"};
    const trace=[];
    const state=async()=>({selection:await selected(),position:(await position.innerText()).trim(),
                           previous_enabled:!(await prev.isDisabled()),next_enabled:!(await next.isDisabled())});
    const act=async(direction)=>{
      const button=direction==="NEXT"?next:prev;
      const beforeState=await state();
      const beforeImages=await images();
      if (!(await button.isDisabled())) {
        await button.click();
        cursor+=direction==="NEXT"?1:-1;
        const [side,id]=expected[cursor];
        const other=side==="reference"?"candidate":"reference";
        selectedExpected[side]=id;
        assert.deepEqual(await selected(),selectedExpected);
        const afterImages=await images();
        const oppositeIndex=other==="reference"?0:1;
        assert.equal(afterImages[oppositeIndex],beforeImages[oppositeIndex],
                     "navigation changed opposite canvas or camera");
      }
      await checkPosition(cursor+1);
      assert.equal(await prev.isDisabled(),cursor<=0);
      assert.equal(await next.isDisabled(),cursor>=expected.length-1);
      assert.deepEqual(await flags(),overlayFlags);
      trace.push({action:direction,before:beforeState,after:await state()});
    };
    await act("PREVIOUS");
    for(let i=0;i<expected.length+1;i++) await act("NEXT");
    for(let i=0;i<Math.max(1,expected.length);i++) await act("PREVIOUS");
    // Existing peer jump remains explicit; selecting reference alone cannot
    // change the candidate. Swapped fixture deliberately uses different IDs.
    await selectors.candidate.selectOption("all");
    await selectors.reference.selectOption("1");
    assert.equal(await selectors.candidate.inputValue(),"all");
    assert.equal(await page.locator("#jump-candidate").isEnabled(),true);
    await page.locator("#jump-candidate").click();
    assert.equal(await selectors.candidate.inputValue(),fixture==="swapped"?"2":"1");
    assert.deepEqual(await flags(),overlayFlags);
    assert.deepEqual(errors,[]);
    assert.deepEqual(network,[]);
    assert.equal(sha(await readFile(resolve(file))),sha(before));
    console.log("CBDK_R30_CHROMIUM_NAVIGATION_PASS "+JSON.stringify({
      fixture,baseline_review_sha256:digest,trace,
      network_requests:network.length,runtime_errors:errors.length,
      viewer_unchanged:true,production_panel_click_verified:false,
      cross_file_part_identity_proven:false
    }));
  } finally {
    await browser.close();
  }
}
run().catch(()=>{ console.error("CBDK_R30_CHROMIUM_NAVIGATION_FAILED"); process.exitCode=1; });
