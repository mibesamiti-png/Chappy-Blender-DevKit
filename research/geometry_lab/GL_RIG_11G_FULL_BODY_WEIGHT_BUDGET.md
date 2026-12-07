# GL-RIG-11G — full-body four-influence generalization failure
2026-12-07 JST. Continued 11F. Native Blender 4.4.3 build 802179c51ccc. Previous 11F archive SHA256 3589e748799e5e90580a3a3d0543af3faf98e49da4c71c64f76e15968e78fd93 verified. Reused 11E source BLEND 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O/10P source arrays and prior budget weights ba9dbd5c34f124423dab33cdb2f09f071f5c8901ee5a8e9ce62cafe5a24b65f3. No private geometry published.

## Method
Reuse 11F normalized nonnegative backward elimination. 19 actual neutral training commands including shoulder, elbow, knee, hip/foot, hand and trunk. Preserve prior shoulder gate weights exactly, extend to 2010 eligible vertices outside gate; 1609 training improvements, 196 fallback to naive. Native LBS reconstruction max discrepancy 1.259868e-6. Outside-shoulder eligible training RMS naive .001531938541 vs fit .000038742650. All vertices <=4 nonzero influences. No gain sweep. Four body presets x eleven static poses x three variants (full 11E, prior 11F, new 11G) =132 actual native evaluations with fresh baseline. Set includes right overhead command also used in training and rest, so not entirely held out. No anatomical calibration. Same-body rest-relative strain and full-body nonshared-vertex BVH candidates.

## Results
| Metric | Full | Prior | New |
|---|---|---|---|
| Edge warnings |586|670|697|
| Area warnings |178|220|226|
| BVH candidates |372|412|440|
| Maximum edge ratio |4.671734018|4.671715064|4.671715064|
| Whole-mesh RMS vs full |0|.001230653390|.001236724497|
Selected pose totals edge/area/BVH:
| Pose | Full | Prior | New |
|---|---|---|---|
| Step |31/24/0|39/24/0|31/24/0|
| Torso |0/0/0|44/23/40|79/28/68|
| Combined |63/32/0|95/51/0|95/52/0|
| Deep knee |80/95/372|80/95/372|80/95/372|
| Right overhead |137/0/0|137/0/0|137/0/0|
Grasp all zero for the tested hand-plane direction, not anatomical hand acceptance. Training improvements do not generalize to novel torso command. An example outside the shoulder gate: source spine03=.412 and spine04=.421 collapse to spine04=.83298, because individual spine motion is not adequately excited by training. A prior shoulder-gate example merges neck influence into spine01; 11G preserves that prior result, so it cannot correct this existing error. These are specific examples, not an exhaustive root cause analysis. Six actual native torso renders inspected; new candidate visible lateral fold. Cropped edges intentionally open. Independent reopen verifies exact topology, all 53 key block coordinates, 152 bones, 21 valid drivers, max four influences, athletic torso replay error zero. Python spreadsheet startup unrelated traceback and EGL_BAD_MATCH render warnings, both subprocesses exit 0. No exact intersection certification, continuous motion or Unity/VRChat validation.

## Decision
Reject global candidate, preserve source and separate pilot. Do not optimize aggregate RMS alone. Future work should test independently excited bone transforms and preserve independently acting groups, with genuinely separate pose coverage; permit larger budgets where necessary rather than forcing four everywhere. Shoulder result is not full-body certification.

Private archive Geometry_Lab_GL_RIG11G_full_body_weight_budget_private.zip, 32 entries, CRC passed, 26561749 bytes, SHA256 5463ec056e4925543e51c05a8f240837d87d942a0c8acbd8db8db7a113ec21c3. Editable candidate BLEND, 19 training matrices, 132 native pose arrays, previous/new weights, scripts, six renders and montage, metrics/logs, README and internal hashes. Sibling dependencies required. Public aggregate record only; library registration not independently confirmed.
