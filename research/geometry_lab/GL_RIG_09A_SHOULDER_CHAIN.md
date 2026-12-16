# GL-RIG-09A — shoulder kinematic chain and driver audit

2026-12-06 JST. User requested continuing anatomy-first study, noting severe unnatural shoulder bending. Existing isolated local Blender 4.4.3 build 802179c51ccc reused, original 07N SHA256 verified before and after. Reuse 08Z pose evaluation helpers. No changes to rest geometry, weight or original BLEND, no engine work.

## Structural findings
UpperArm is a child of Clavicle; HumerusRoll is a deform child of UpperArm. ScapulaProxy is a separate deform child of UpperThoracic, not an ancestor of UpperArm. The current right-side drivers assign 20% of pure lowering to clavicle and 80% to upper arm; scapular driver only responds to negative lowering with gain, and default gain is zero. At down85: measured local rotations 17/68/0 degrees respectively. The scapular proxy cannot move the upper-arm pivot through its current hierarchy. This is a rig abstraction, not a literal scapula.

UpperArm mixed quaternion expressions use inconsistent down half-angle coefficients (0.006981317008 and 0.010471975512 radians per control degree). Trial replacement of latter by former makes angle factors consistent; this is not proof of intended full rotation convention. Pure lowering and forward unchanged, mixed pose direction changes. Blender pose quaternion reported normalized. No permanent driver edit.

Biomechanical references: https://pmc.ncbi.nlm.nih.gov/articles/PMC10078813/ and https://pubmed.ncbi.nlm.nih.gov/40845626/ discuss coordinated scapular/clavicular/humeral motion and variability. Do not transfer an average elevation ratio directly to lowering or assume anatomical validity of simplified proxy.

## Experiment
Three temporary variants (original, coefficient-consistent trial, same trial with scapular proxy rotated around rest-converted model Y by 0.2*lowering angle), eight right arm pose settings, two modes = 48 actual Blender evaluations. Native/raw as 08Z; raw disables preserve volume, downstream modifiers and driven shapes. Fixed original dominant shoulder/forearm ROI, own-neutral ratios. Scapular trial is a heuristic sensitivity probe only.
| Pose | Raw min edge original / coefficient trial / scapular trial | Raw BVH original / coefficient / scapular |
|---|---|---|
| down85 | .24037/.24037/.24037 | 502/502/502 |
| forward60 | .39750/.39750/.39750 | 0/0/0 |
| down45 forward35 | .4599/.4134/.4134 | 0/0/0 |
| down65 forward20 | .4165/.3946/.3946 | 0/0/0 |
| down75 forward45 | .4099/.3140/.3140 | 70/86/86 |

Native down85 min .62225/.62225/.62219; BVH 470/470/470. Scapular trial at down85 achieved 17 degrees local rotation, max raw surface displacement vs coefficient trial .03952 model units, upper arm head and direction unchanged. Coefficient trial changes mixed-pose arm direction and max native mesh difference .53277 at down75 forward45; native BVH 0→40. Since target direction is not held equal, cannot attribute these metric differences solely to skin quality. BVH pairs exclude shared vertices; not exact or continuous collision certification. Six actual front projections of evaluated native cage with bone lines reviewed, not Blender renders or full occlusion tests. Axillary crease remains. No adoption. Next explicitly couple shoulder-girdle kinematics to shoulder pivot motion while holding global upper-arm direction fixed, then evaluate anatomical landmarks and local axillary surface before further weight optimization.

Private archive Geometry_Lab_GL_RIG09A_shoulder_chain_private.zip: 10 files, CRC verified, 9673970 bytes, SHA256 6fc6ca69430f952f1385c1a098ece8c1a06530d7bb64e5559cb3e3ffcce3abe2. Includes scripts, metrics, actual evaluated arrays, projected overlays, log and source digest; 07N source required separately. No private mesh, coordinates, images, BLEND or asset links uploaded publicly.
