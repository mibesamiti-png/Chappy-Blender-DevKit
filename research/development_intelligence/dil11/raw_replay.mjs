import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {extract} from './extract.mjs';

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), 'utf8'));
const archive = read('./RAW_RESULT.json');
const questions = read('./RAW_QUESTIONS.json');
assert.equal(archive.records.length, questions.length, 'record count');
assert.equal(archive.controls.length, 4, 'control count');
for (const [i, row] of archive.records.entries()) {
  const q = questions[i];
  assert.deepEqual([row.run_id, row.job_id, row.expected], [q.run_id, q.job_id, q.expected], 'question identity');
  assert.equal(row.input?.id, q.job_id, 'job identity');
  assert.deepEqual(extract(row.input), {signal: row.signal, evidence: row.evidence}, 'archived observation');
  assert.equal(row.signal, q.expected, 'expected stage');
}
for (const row of archive.controls) {
  assert.deepEqual(extract(row.input), {signal: row.signal, evidence: row.evidence}, 'archived control');
  assert.equal(row.signal, 'unknown', 'control must abstain');
}
console.log(JSON.stringify({records: archive.records.length, controls: archive.controls.length, passed: true}));
