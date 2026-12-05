"""Read-only standalone CBDK live dashboard smoke tests (no network required)."""
from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "docs" / "dashboard" / "index.html"


class DashboardStaticTests(unittest.TestCase):
    def test_standalone_and_safety(self):
        page = HTML.read_text(encoding="utf-8")
        self.assertIn('lang="ja"', page)
        self.assertEqual(len(re.findall(r"<script(?:\s[^>]*)?>", page)), 1)
        self.assertNotRegex(page, r"<script[^>]*\bsrc\s*=")
        for identity in ("refresh", "automatic", "sound", "teamA", "teamB",
                         "teamC", "teamD", "progress", "cadence", "tasks",
                         "previewSound", "soundVolume", "soundVolumeValue", "teamSummary", "teamLead",
                         "waitAfterBCD", "aLead", "taskCounts", "openTasks", "activitySummary", "prActivity"):
            self.assertIn('id="' + identity + '"', page)
        self.assertIn("api.github.com/repos/", page)
        self.assertIn("raw.githubusercontent.com/", page)
        self.assertIn("textContent", page)
        self.assertNotIn("innerHTML", page)
        self.assertNotIn("Authorization", page)
        self.assertNotIn("localStorage.setItem('token'", page)
        self.assertIn("5*60*1000", page)
        self.assertIn('github("/contents/docs/PARALLEL_ROLLING_QUEUE.md"+qs)', page)
        self.assertIn('previewSound', page)
        self.assertIn('seen:"cbdk-live-v1-seen"', page)
        self.assertIn("if(!firstLoad)newly.push", page)

    @unittest.skipUnless(shutil.which("node"), "Node is optional; Python-only static assertions cover fallback")
    def test_javascript_semantics_offline(self):
        page = HTML.read_text(encoding="utf-8")
        match = re.search(r"<script>\s*([\s\S]+?)\s*</script>", page)
        self.assertIsNotNone(match)
        script = match.group(1)
        needle = "\n  applyAutomatic();refresh()"
        self.assertEqual(script.count(needle), 1)
        script = script.replace(
            needle,
            "\n  return {roundFromQueue,taskText,ci,teamStatus,announce,renderSummary,speedMetrics,dispatchStatus,shouldRefreshOnResume,openTaskSummary,parseVolume,developmentActivity};",
            1,
        )
        js = """
const assert = require('node:assert/strict');
const elements = {};
global.document = { addEventListener(){}, getElementById(id) {
  return elements[id] || (elements[id] = {textContent:'',addEventListener(){},setAttribute(){}});
}};
const dashboard = """ + script + """;
for(const [input,expected] of [[null,100],["",100],["0",0],["1",1],["40",40],["100",100],["101",100],["-1",100],["NaN",100],["1.5",100],[" 40",100]])assert.equal(dashboard.parseVolume(input),expected);
const taskState={next_actions:[
  {id:'NEXT-024',status:'in_progress',priority:24},
  {id:'NEXT-004',status:'deferred',priority:1},
  {id:'NEXT-009',status:'in_progress',priority:9},
  {id:'NEXT-002',status:'in_progress',priority:2},
  {id:'NEXT-003',status:'done',priority:3},
  {id:'NEXT-025',status:'todo',priority:1},
  {id:'NEXT-026',status:'unrecognized'},null]};
const tasks=dashboard.openTaskSummary(taskState);
assert.deepEqual(tasks.counts,{done:1,in_progress:3,todo:1,deferred:1,unknown:2});
assert.deepEqual(tasks.open.map(x=>x.id),['NEXT-002','NEXT-009','NEXT-024','NEXT-025','NEXT-004']);
assert.equal(tasks.total,8);
assert.equal(taskState.next_actions[0].id,'NEXT-024');
assert.equal(dashboard.openTaskSummary({}),null);
assert.deepEqual(dashboard.openTaskSummary({next_actions:[]}).open,[]);
const resume=dashboard.shouldRefreshOnResume;
assert.equal(resume(true,true,false,0,299999),false);
assert.equal(resume(true,true,false,0,300000),true);
assert.equal(resume(false,true,false,0,300000),false);
assert.equal(resume(true,false,false,0,300000),false);
assert.equal(resume(true,true,true,0,300000),false);
assert.equal(resume(true,true,false,null,0),true);
assert.equal(resume(true,true,false,100,0),true);
const queue = '## 2026-11-08 — R7統合完了・R8正式割当\\n### R8候補 — B / GLB\\n境界検証\\n\\n### R8候補 — C / UI\\nUIの復元';
const q = dashboard.roundFromQueue(queue);
assert.equal(q.round,8);
assert.match(dashboard.taskText(q.section,8,'B'), /境界検証/);
const five = ['CBDK Python tests','CBDK Windows PowerShell launcher regression',
  'CBDK Blender multi-version runtime smoke',
  'CBDK offline 3D browser interaction smoke','CBDK durable handoff'];
const seven = five.concat(['CBDK Windows kit package','CBDK Agent Skill package']);
const runsFor = (names,sha,event) => names.map((name,i) => ({
  name,head_sha:sha,event,status:'completed',conclusion:'success',
  created_at:new Date(Date.UTC(2026,10,8,0,i)).toISOString(),
  updated_at:new Date(Date.UTC(2026,10,8,1,0)).toISOString(),pull_requests:[]
}));
const b = { number:71,title:'[Team B R8] Safety test',
  head:{sha:'source-b'},created_at:'2026-11-08T00:00:00Z',updated_at:'2026-11-08T04:00:00Z' };
const runs = runsFor(five,'source-b','pull_request');
assert.equal(dashboard.teamStatus('B',8,[b],runs).state,'done');
assert.equal(dashboard.teamStatus('B',8,[b],runs).completedId,'8:B');
assert.equal(dashboard.ci(runs,five,'different','pull_request',71).status,'unknown');
assert.equal(dashboard.ci(runs.slice(1),five,'source-b','pull_request',71).status,'unknown');
const failed = runs.map(x=>({...x}));
failed[0].conclusion='failure';
assert.equal(dashboard.teamStatus('B',8,[b],failed).state,'error');
const a = {number:72,title:'[Team A][R8 integration] Combine',
  created_at:'2026-11-08T02:00:00Z',updated_at:'2026-11-08T05:00:00Z',
  merged_at:'2026-11-08T05:00:00Z',merge_commit_sha:'merge-a'};
assert.equal(dashboard.teamStatus('A',8,[a],runsFor(seven,'merge-a','push')).state,'done');
assert.equal(dashboard.teamStatus('A',8,[a],runsFor(seven,'merge-a','push')).completedId,'8:A');
assert.equal(dashboard.teamStatus('A',8,[a],runsFor(five,'merge-a','push')).state,'running');
// Current merged-dev CI is pull_request on the merge SHA, not cache-prime push.
const a31={...a,number:221,title:'[A][R31 F022-03] Integrated development kit integrity and usage'};
const current=runsFor(seven,'merge-a','pull_request');
assert.equal(dashboard.teamStatus('A',31,[a31],current).state,'done');
assert.equal(dashboard.teamStatus('A',31,[a31],current).completedId,'31:A');
const dev='feature/v0.18-shape-diagnostics';
const activityPRs=[
  {...a31,state:'closed',base:{ref:dev}},
  {number:240,title:'[A] Individual dashboard',base:{ref:dev},state:'open',draft:true,head:{sha:'candidate-240'},updated_at:'2026-11-08T06:00:00Z'},
  {number:241,title:'[A] Closed experiment',base:{ref:dev},state:'closed',head:{sha:'closed'},updated_at:'2026-11-08T07:00:00Z'},
  {number:25,title:'[A] Formal release',base:{ref:'main'},state:'open',head:{sha:'release'}},
  {number:115,title:'[Research] Research',base:{ref:dev},state:'open',head:{sha:'research'}}
];
const activityRuns=current.concat(runsFor(five,'candidate-240','pull_request').slice(0,2),
  [{...runsFor([five[2]],'candidate-240','pull_request')[0],status:'in_progress',conclusion:null}],
  [{...runsFor([five[3]],'candidate-240','pull_request')[0],conclusion:'failure'}],
  [{...runsFor([five[4]],'candidate-240','pull_request')[0],conclusion:'cancelled'}],
  runsFor(['CBDK Blender verified archive cache prime'],'candidate-240','push'),
  runsFor([seven[5]],'old-head','pull_request'));
const activity=dashboard.developmentActivity(activityPRs,activityRuns);
assert.equal(activity.openCount,1);
assert.deepEqual(activity.rows.map(x=>[x.pr.number,x.kind]),[[240,'open'],[221,'merged']]);
assert.deepEqual(activity.rows[0].counts,{ok:2,running:1,failed:1,other:1,missing:2});
assert.deepEqual(activity.rows[1].counts,{ok:7,running:0,failed:0,other:0,missing:0});
assert.equal(dashboard.developmentActivity(activityPRs,[]).rows[1].counts.missing,7);
assert.equal(dashboard.developmentActivity([],activityRuns).rows.length,0);
const cacheOnly=runsFor(['CBDK Blender verified archive cache prime'],'merge-a','push');
assert.notEqual(dashboard.teamStatus('A',31,[a31],cacheOnly).state,'done');
assert.notEqual(dashboard.teamStatus('A',31,[a31],current.slice(1).concat(runsFor([seven[0]],'merge-a','push'))).state,'done');
assert.notEqual(dashboard.teamStatus('A',31,[a31],runsFor(seven,'old-sha','pull_request')).state,'done');
const record={schema:'cbdk-role-dispatch-v1',revision:35,state:'paused',round:'R31',
  phase:'normal',development_branch:'feature/v0.18-shape-diagnostics'};
const board=x=>({number:125,body:'```json\\n'+JSON.stringify(x)+'\\n```'});
const paused=dashboard.dispatchStatus(board(record));
assert.equal(paused.round,31);
assert.equal(paused.state,'paused');
assert.equal(dashboard.teamStatus('A',31,[a31],current,paused).state,'paused');
assert.equal(dashboard.teamStatus('A',31,[a31],current,paused).completedId,null);
assert.equal(dashboard.teamStatus('B',31,[],[],paused).state,'paused');
assert.throws(()=>dashboard.dispatchStatus(board({...record,state:'unknown'})));
assert.throws(()=>dashboard.dispatchStatus(board({...record,development_branch:'main'})));
assert.throws(()=>dashboard.dispatchStatus({...board(record),number:126}));
dashboard.renderSummary([],31,paused);
assert.match(elements.teamSummary.textContent,/休止・追加割当なし/);
const active=dashboard.dispatchStatus(board({...record,state:'active',revision:36}));
assert.equal(dashboard.teamStatus('A',31,[a31],current,active).state,'done');
// R8 example: CI all green at 01:00, A merged at 05:00.
const c = {...b,number:73,title:'[Team C R8] tests',head:{sha:'source-c'}};
const d = {...b,number:74,title:'[Team D R8] tests',head:{sha:'source-d'}};
const tpr = [b,c,d,a];
const truns = runsFor(five,'source-b','pull_request').concat(
  runsFor(five,'source-c','pull_request'),runsFor(five,'source-d','pull_request'));
const speed = dashboard.speedMetrics(8,tpr,truns,Date.parse('2026-11-08T06:00:00Z'));
assert.equal(speed.teamLeadMinutes,60);
assert.equal(speed.waitMinutes,240);
assert.equal(speed.aLeadMinutes,180);
assert.equal(speed.waitingLive,false);
assert.equal(speed.complete,3);
// Before A merges, show live wait only after all three CI complete.
const live = dashboard.speedMetrics(8,[b,c,d],truns,Date.parse('2026-11-08T02:15:00Z'));
assert.equal(live.waitMinutes,75);
assert.equal(live.waitingLive,true);
const missing = dashboard.speedMetrics(8,[b,c,d],truns.slice(1),Date.parse('2026-11-08T06:00:00Z'));
assert.equal(missing.teamLeadMinutes,null);
assert.equal(missing.waitMinutes,null);
const wrongSHA = dashboard.speedMetrics(8,[{...b,head:{sha:'different'}},c,d],truns,Date.parse('2026-11-08T06:00:00Z'));
assert.equal(wrongSHA.teamLeadMinutes,null);
dashboard.renderSummary([{team:'A',item:{state:'waiting'}},
  {team:'B',item:{state:'done'}},{team:'C',item:{state:'running'}},
  {team:'D',item:{state:'done'}}],8);
assert.match(elements.teamSummary.textContent,/BCD完了 2\/3/);
dashboard.announce([{team:'B',item:{completedId:'8:B'}}]);
assert.equal(elements.flash.textContent,''); // existing completion on initial page load
dashboard.announce([{team:'B',item:{completedId:'8:B'}},
  {team:'C',item:{completedId:'8:C'}}]);
assert.match(elements.flash.textContent,/C 完了を新規検出/);
dashboard.announce([{team:'C',item:{completedId:'8:C'}}]);
assert.equal(elements.flash.textContent,''); // no duplicate alert
console.log('dashboard offline checks passed');
"""
        result = subprocess.run(
            ["node", "-"], input=js, capture_output=True,
            encoding="utf-8", timeout=15, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("dashboard offline checks passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
