# GL-RIG-11Q — broad posterior shoulder envelopes
2026-12-07 JST. Continued 11P; return to actual full-body reference, not synthetic tubes. Native Blender 4.4.3 build 802179c51ccc. Verified prior 11P ZIP SHA256 84624f92de54c8d8ba5539d73a82177b9b29ce43a522521d2287f05713fa5d27. Reused unlimited 11E source BLEND 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6. No private geometry published.

## Method
Anatomical motivation: https://www.ncbi.nlm.nih.gov/books/NBK538319/ ; https://www.ncbi.nlm.nih.gov/sites/books/NBK513259/ ; https://elsevier-elibrary.com/contents/fullcontent/58090/epubcontent_v2/OEBPS/B9780443069529000126A.htm . Scapular spine and acromion relate to deltoid and trapezius attachments. Two broad independent manual candidate fields, smooth compact coronal elliptical envelopes with posterior-coordinate gate, displacement along posterior direction, not narrow raised strips or anatomical measurements. Scapular envelope 180 vertices, maximum .052669871 model units; trapezius envelope 175 vertices, maximum .034358945. No gain sweep, topology, bone or weight modification. Four body presets x four poses x four variants (base, scapular, trapezius, both) =64 actual native states. All 16 baseline metric dictionaries exactly reproduce 11K. Same-variant rest-relative strain plus comparison to same-body original rest.

## Results
Four-body sums edge/area/BVH:
| Pose | Base | Scapular | Trapezius | Both |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Reach |40/8/0|40/8/0|40/8/0|40/8/0|
| Coordinated60 |73/0/0|73/0/0|73/0/0|73/0/0|
| Coordinated95 |137/0/0|134/0/0|137/0/0|134/0/0|
No new original-rest edge/area warnings. Peak edge ratio remains 4.671734018; no resolution of shoulder strain. Nonshared-vertex BVH candidates, not exact collision or continuous certification. Six actual Workbench posterior crops inspected: modest contour difference, shoulder irregularity persists; cropped ends deliberately open. Native independent reload verifies exact original topology and all 53 original key block coordinates, unchanged vertex weights, 55 total keys including Basis, 152 bones, 21 valid drivers, athletic95 combined replay error zero. EGL_BAD_MATCH render startup warnings, native exit zero. New keys default zero; no anatomy acceptance, no production adoption, no engine evaluation.

## Decision
Retain independent shape options. Avoid further amplitude-only shoulder trials. Next broaden morphology research to chest/back/torso balance or body composition-dependent surface landmarks, checking actual visual differences and not just numeric warnings. Preserve unlimited baseline, no stacking of rejected candidates.

Private archive Geometry_Lab_GL_RIG11Q_posterior_shoulder_envelopes_private.zip: 25 entries, CRC passed, 13707409 bytes, SHA256 b0acc0f94e16038432e59f88942eac691d5642b80789fed422cdec1ec3505a54. Editable candidate BLEND, two fields, 64 native pose arrays, six renders and montage, scripts, metrics, logs, README and internal hashes. Sibling inputs required for regeneration. Public aggregate record only; library registration not independently confirmed.
