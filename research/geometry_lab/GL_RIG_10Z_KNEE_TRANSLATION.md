# GL-RIG-10Z — knee translation pilot
2026-12-07 JST. Continued 10Y. Reused 10V connected elbow BLEND SHA256 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, 10Y metrics e8a200b117580baf05a9ab2bd4839e7e7112e98d3a1551e943695825e376b9bc. 10Y archive SHA256 6dfa0ec6687528f59d2472e4b0b19ea9aa809687c32946de146930408b935334 matches prior record. Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Anatomical motivation: https://pubmed.ncbi.nlm.nih.gov/21892788/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10850127/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC8217277/ . Relative femur/tibia translation and asymmetric condylar motion accompany flexion; no measured anatomical geometry or kinematic trajectory imported. Test simple anterior tibial translation along projected anterior direction orthogonal to rest tibial long axis, rotated with tibial pose, and opposite posterior control. Magnitude .25 times 10X radius .234344573, smoothstep from 30 to 110 degrees. No gain sweep. Temporarily disable lowerleg01 use_connect in loaded rig; do not save changes. Compute femoral proxy direction using upperleg02 tail, independent of shifted lowerleg01 head, and tibial proxy direction using own head to distal tail. Maximum sagittal proxy angle discrepancy .000277 degrees. Maximum endpoint gap .058586386 model units, 3.1654% of original thigh proxy length. This is not a calibrated joint articulation or connected production rig. No new weights/keys, no use of rejected 10X/10Y candidates. Three body presets x six poses x three variants =54 native states. All 18 baseline metric dictionaries exactly equal 10Y LBS.

## Results
Three-body totals edge/area/BVH, same-body rest-relative strain, same thresholds as 10Y:
| Pose | Fixed | Anterior | Posterior |
|---|---|---|---|
|Rest|0/0/0|0/0/0|0/0/0|
|30|0/0/0|0/0/0|0/0/0|
|60|50/36/0|40/23/0|60/39/6|
|90|64/47/245|40/48/224|70/67/271|
|110|54/78/341|42/62/335|68/76/367|
|Combined90|70/53/247|46/54/226|76/73/273|
Independent 10T float64 transverse crossing classifier reused with fixed knee ROI radius .85. All 54 counts agree with native knee-localized BVH counts; zero ambiguous pairs within this region; hip pairs excluded. No exact arithmetic, shared-vertex or continuous collision certification. Three-body crossing segment length sums at 90 fixed/anterior/posterior 4.130320197/3.600797106/4.424095867; at 110 6.911471529/6.219951995/7.825475375 model units. Length is not penetration depth or volume. Anterior candidate reduces 90 counts by 8.6%, length by 12.8%; deep flexion remains unresolved. Six actual Workbench renders inspected, athletic90 and neutral110 x three variants. Red indicates BVH participants, not severity. Knee fold and rounded anterior silhouette remain; cropped boundaries intentionally open. EGL_BAD_MATCH messages but native rendering exit 0. No adoption, no new BLEND, no change to source files, no engine/continuous pose/anatomical acceptance. Next shift to opposing thigh/calf surface geometry or actual anatomical contact correspondence instead of repeated translation tuning.

Private archive Geometry_Lab_GL_RIG10Z_knee_translation_private.zip, 20 entries, CRC passed, 6119770 bytes, SHA256 6101d78335b2a4840b43515b85521595f7e8a8a47db8be09e056bb89f0b02e39. 54 posed arrays, scripts, metrics, crossing records, six renders/montage, logs, README/internal hashes. Sibling dependencies required to regenerate. Public aggregate record only; library registration not independently confirmed.
