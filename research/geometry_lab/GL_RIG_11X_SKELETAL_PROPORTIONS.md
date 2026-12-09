# GL-RIG-11X — synchronized leg/torso proportion pilot
2026-12-07 JST. Continued 11W, independently from 11T. Blender 4.4.3 build 802179c51ccc. Prior 11W archive SHA256 8437c76bd3b6209c23f3e0a35f4455c2329b969512c9cab0c27d6f1c55e94809 verified. 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P source weight metadata 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6 and bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89. No private geometry published.

## Method
Compact axial smoothstep displacement, peak +/-0.28 model units at hip, unchanged foot/head zones. Apply to all absolute shape key coordinates and bind heads/tails; preserve old local Z roll reference by projection, restore original connections. No new weights, topology or drivers. This global axial map also affects arm heights; not independent leg-only scaling. Nonlinear mapping of each absolute shape key is not equivalent to applying the same transform to every possible final blended shape. No anatomy measurement or gain sweep. Neutral height unchanged within 5.97e-7 model units. Hip-ankle vertical proxy +/-8.0328%, hip-neck proxy opposite +/-11.7933%. Five body presets x four synthetic static poses x three proportions =60 actual native evaluations. Elbow axes recomputed from native rest geometry; commands not matched end-effector trajectories. Thorax and waist signed controls zero. No real-time proportion slider.
## Results
Five-body sums of same-variant rest-relative edge/area/BVH:
| Pose | Base | Long leg | Short leg |
|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|68/31/0|99/54/28|
| Step |41/29/0|29/21/0|50/32/28|
| Reach |51/13/0|49/10/0|53/26/0|
All ten candidate rest comparisons to same-body original have zero edge/area threshold warnings. All new nonshared-vertex BVH pairs localized to left knee by original-coordinate triangle proximity, not exact intersection certification. All connected endpoints zero gap in evaluated poses; only two bones are flagged use_connect in source. Neutral transformed rest map error <=1.433e-6; bind endpoint error <=1.461e-7. Independent reopening of both candidates confirms exact topology, 57 shape blocks including Basis exactly matching transformed expected coordinates, unchanged weights, 152 bones, 25 valid original drivers, mixed combined replay error zero. Six native Workbench images inspected: visible leg/torso proportion differences; material-colored coverage is diagnostic only, not clothing mesh. EGL_BAD_MATCH startup warnings, render exit zero. No formal adoption. Short leg regression prevents unrestricted use. No shoulder-width independent adjustment, continuous movement, anatomy acceptance, exact crossing or engine validation.

## Decision
Preserve 11T and both separate candidates. Next investigate independent skeletal width/limb proportion controls and pose-aware regional shape constraints rather than sweep leg-length amplitude. Assess whether changing bind geometry requires new pose definitions and corrective fields.

Private archive Geometry_Lab_GL_RIG11X_skeletal_proportions_private.zip: 24 entries, CRC passed, 21436826 bytes, SHA256 dcb20c371b30b60aa80204aa91bd73a6cf28feb6ca0248d13c518c5a765a1916. Two editable BLENDs, 60 native pose arrays, scripts, bind/pose/readback metrics, six renders/montage, logs, README and internal hashes. Sibling dependencies required for regeneration; exact hashes in inputs.json. Public aggregate record only; library registration not independently confirmed.
