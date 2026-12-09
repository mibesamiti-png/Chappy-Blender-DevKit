# GL-RIG-11J — axillary surface continuity pilot
2026-12-07 JST. Continued 11I. Reused unlimited 11E BLEND SHA256 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89 and weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6. Prior 11I ZIP 996519c1abfd8e6d36174bf60fc07d85e10b0106442ac06035d1c1c0a23a925a matches record. Original directories permission denied; extracted copies into new working directory. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Anatomical motivation: https://www.ncbi.nlm.nih.gov/books/NBK537056/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC2666142/ ; https://www.ncbi.nlm.nih.gov/books/NBK546633/ . Pectoralis major and latissimus dorsi form anterior/posterior axillary structures, distinct from deltoid. Use bilateral approximate front/back anchor chains, nearest rest vertices and edge-length Dijkstra shortest paths, .25 graph-distance support, sine-squared end taper, outward surface normal displacement amplitude .045 model units. Two manual keys, 242/270 supported vertices, maxima .044999953/.044738722. Approximate landmarks only, not anatomical measurement. No gain sweep or new weights/bones. Compare original macro states, existing 10M deltoid landmark at one, and both new axillary fields at one; not equal volume or isolated muscle comparison. Four body presets x four static poses x three variants =48 actual native states. Same-variant rest-relative pose warnings; additional separate same-body original-rest comparisons.

## Results
Four-body sums of pose-relative edge/area/BVH:
| Pose | Base | Existing landmark | New bridges |
|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/2|
| Reach |40/8/0|40/8/0|61/12/110|
| Coordinated60 |73/0/0|75/0/0|92/0/0|
| Coordinated95 |137/0/0|137/0/0|157/0/0|
Against original same-body rest, edge/area warnings total base 0/0, existing landmark 0/0, new bridges 12/7. Peak pose edge ratio base/landmark/bridges 4.671734/4.743807/11.541113. BVH nonshared-vertex candidates not exact collision certification. Nine actual Workbench crop renders inspected; narrow unnatural ridge at anterior axilla, overall shape differences small; open crop ends intentional. No adoption. Independent native reopen verifies exact topology, all 53 original key block coordinate arrays and vertex weights exactly equal, 55 total keys including Basis, 152 bones, 21 valid drivers, athletic95 candidate replay error zero. New keys default zero. Unrelated spreadsheet warmup traceback in numeric subprocess; exit 0. No continuous motion, anatomy acceptance, engine validation.

## Decision
Do not stack or tune gains on failed bridge fields. Existing deltoid landmark remains separate, not adopted. Next examine cross-sectional shoulder/arm contour and underlying edge flow/axillary transition, rather than adding narrow raised strips. Preserve independent candidates and unlimited research model.

Private archive Geometry_Lab_GL_RIG11J_axillary_continuity_private.zip, 29 entries, CRC passed, 12739576 bytes, SHA256 66962a0ea37aa8891b811c0d1fea5e680e1fcf55507882a1c72c0b62fe1bfeb5. Editable candidate BLEND, two fields, 48 posed arrays, scripts, metrics, nine renders/montage, logs, README and internal hashes. Sibling archives required for regeneration, exact inputs in inputs.json. Public aggregate record only; library registration not independently confirmed.
