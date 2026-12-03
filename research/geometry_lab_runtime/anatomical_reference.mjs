// GL-RIG-05O: descriptive external anthropometry, NOT joint centers or acceptance limits.
// AIST 1997-98 Statistics, young male/female cohort means, pp.1-2.
// https://www.airc.aist.go.jp/dhrt/97-98_Statistics.pdf
// IDs: height 12, upper_arm 103, forearm 79, hand_stylion 82,
// shoulder_breadth 30, iliac_spine_height 16, greater_trochanter_height 100,
// pubic_symphysis_height 94, knee_epicondyle_height 87, head_height 98, foot_length 77.
// Input dimensions must use the same units and matching measurement definitions.
// Ratios of cohort means, not distributions of individual normalized ratios.
// No automatic mesh changes, armspan inference, joint center inference or pass/fail.
export const reference = {
  "young_female": {
    "height": 1586.3,
    "upper_arm": 283.5,
    "forearm": 218.7,
    "hand_stylion": 177.1,
    "shoulder_breadth": 360.8,
    "iliac_spine_height": 850,
    "greater_trochanter_height": 801.2,
    "pubic_symphysis_height": 788.9,
    "knee_epicondyle_height": 428.9,
    "head_height": 230.8,
    "foot_length": 233.8
  },
  "young_male": {
    "height": 1705.8,
    "upper_arm": 308,
    "forearm": 241.2,
    "hand_stylion": 189.1,
    "shoulder_breadth": 396.6,
    "iliac_spine_height": 921.7,
    "greater_trochanter_height": 865,
    "pubic_symphysis_height": 851.2,
    "knee_epicondyle_height": 467.3,
    "head_height": 239,
    "foot_length": 253.2
  }
};
function compare(ref,measurements,cohort){
 if(!Object.hasOwn(ref,cohort))throw Error("Unknown reference cohort");
 if(!measurements||!Number.isFinite(measurements.height)||measurements.height<=0)throw Error("Positive finite height required");
 const r=ref[cohort],out={};
 for(const [k,v] of Object.entries(r)){
  if(k==="height")continue;
  const actual=measurements[k],target=v/r.height;
  if(actual==null){out[k]={status:"UNMEASURED",reference_ratio:target};continue;}
  if(!Number.isFinite(actual)||actual<=0)throw Error("Invalid measurement: "+k);
  out[k]={status:"DESCRIPTIVE_ONLY",reference_ratio:target,model_ratio:actual/measurements.height,delta_percentage_points:100*(actual/measurements.height-target)};
 }
 return out;
}
export {compare};
