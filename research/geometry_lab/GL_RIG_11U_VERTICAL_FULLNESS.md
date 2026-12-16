# GL-RIG-11U — vertical soft fullness distribution
2026-12-07 JST. Continued 11T. Native Blender 4.4.3 build 802179c51ccc. Prior 11T archive SHA256 c3d780e40a6b1f807178b80ec48d8a7d6d6d73f5d62d3bafe4931eda9c6e1f7d matches record. Source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89 and source weight metadata 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6. No private geometry published.

## Method
Reuse three existing soft-envelope displacement fields (abdomen, glute, thigh). Vertically redistribute magnitude via signed .65 tanh profile about each field magnitude-weighted height centroid, with scalar offset calibrated by bisection to preserve signed closed-mesh volume of each isolated full neutral soft envelope. Six relative manual fields, 242/348/618 support vertices by region, paired opposing fields. Three new signed object properties in [-1,1], six native drivers using clamped positive/negative branches scaled by existing GL_Fat. Zero fat disables new effects. Not tissue segmentation, true tissue volume preservation, skin elasticity or gravity simulation. No weight, topology or bind changes. No gain sweep. Existing thorax/waist controls remain zero in this test. Five body presets including new mixed fat/muscle (.6/.6/.5), seven modes (base, all lower, all upper, each region lower independently, mixed intermediate), three static poses =105 actual native evaluations. Eight overlapping base arrays match 11T exactly. Max static absolute relative whole-mesh volume drift .0193152%, max displacement .0332273 model units. No original-rest edge/area warnings.

## Results
Five-body sums edge/area/BVH:
| Mode | Rest | Combined | Step |
|---|---|---|---|
| Base |0/0/0|82/42/0|41/29/0|
| All lower |0/0/0|83/41/2|42/28/2|
| All upper |0/0/0|79/44/0|38/31/0|
| Abdomen lower |0/0/0|82/42/0|41/29/0|
| Glute lower |0/0/0|82/42/0|41/29/0|
| Thigh lower |0/0/0|83/41/2|42/28/2|
| Mixed intermediate |0/0/0|83/42/0|42/29/0|
The same two nonshared-vertex BVH pairs occur in four mixed-body states (all lower or thigh lower, combined or step). Rest-coordinate joint proximity localizes both pairs near left knee, posterior side; not an anatomical segmentation or exact crossing certification. Other body presets have zero candidates. Upper-only regional isolation not performed. Six actual Workbench crops of soft rest body inspected; fullness shifts subtly visible, especially posterior silhouette, crop boundaries intentionally open. EGL_BAD_MATCH startup warning, rendering exit zero. Independent native reopening verifies exact topology, all 57 original key block coordinates and original weights, 63 total keys including Basis, 152 bones, 31 valid drivers, original expressions retained, mixed intermediate compound replay error zero.

## Decision
Preserve independent candidate, no production adoption. Thigh lower distribution introduces regression; do not claim shape control safe across all poses. Abdomen/glute lower isolated samples retain warning counts, but not full parameter certification. Avoid repeated gain tuning. Consider separate firmness/sag geometry with joint-aware support and meaningful visible variation; do not conflate fullness distribution with material stiffness. No continuous movement, exact intersection, anatomical or engine acceptance.

Private archive Geometry_Lab_GL_RIG11U_vertical_fullness_private.zip: 28 entries, CRC passed, 19973298 bytes, SHA256 33285a1af553d5719d381b5262d2bdd3dca0bdac400d0ff5b486cc08318e6db4. Editable BLEND, six fields, 105 pose arrays, localized candidate records, scripts, six renders/montage, metrics/logs, README and internal hashes. Sibling inputs required to regenerate. Public aggregate record only; library registration not independently confirmed.
