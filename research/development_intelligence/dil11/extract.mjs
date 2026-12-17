// Stage-only observation, not diagnosis or authority.
function extract(job) {
 if(!job||job.status!=="completed") return {signal:"unknown",evidence:[]};
 if(job.conclusion==="success")return {signal:"job_passed",evidence:[]};
 if(job.conclusion==="skipped")return {signal:"skipped",evidence:[]};
 if(job.conclusion!=="failure"||!Array.isArray(job.steps))return {signal:"unknown",evidence:[]};
 const failed=job.steps.filter(s=>s.conclusion==="failure");
 const evidence=failed.map(s=>s.name);
 if(!failed.length||evidence.some(s=>typeof s!=="string"))return {signal:"unknown",evidence};
 // Restrict to explicit step names; not root-cause diagnosis.
 if(evidence.every(s=>/\b(acquire|download)\b.*\b(blender|archive|checksum)\b/i.test(s)))return {signal:"acquisition_failed",evidence};
 if(evidence.every(s=>/^run python -m cycles\.[a-z0-9_]+\.run\b/i.test(s)))return {signal:"research_step_failed",evidence};
 return {signal:"unknown",evidence};
}
export {extract};
