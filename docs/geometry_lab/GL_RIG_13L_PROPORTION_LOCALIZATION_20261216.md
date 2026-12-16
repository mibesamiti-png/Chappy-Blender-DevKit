# GL-RIG-13L — localization and intermediate proportion setting
2026-12-16 JST. Dependencies GL-RIG-13K and GL-RIG-13F (13F baseline). Reused 13K head/leg map with anchored rest minimum Z and target rest height. Restored the recorded Blender 4.4.3 runtime build 802179c51ccc entirely from the four private Drive parts. All part and joined archive SHA-256 values matched the existing receipt. Both input ZIPs and internal manifests verified. No historical ChatGPT attachments used.

Four morphologies, six settings, four poses (96 evaluations). All 80 reused setting/pose count comparisons match the prior 13K results. New flag occurrences relative to baseline (edge/area/BVH candidate):
| Setting | Head scale | Leg scale | New edge | New area | New BVH |
|---|---:|---:|---:|---:|---:|
| Base | 1.0 | 1.0 | 0 | 0 | 0 |
| Small-long | .90 | 1.08 | 0 | 0 | 0 |
| Large-short | 1.10 | .92 | 5 | 3 | 18 |
| Small-short | .90 | .92 | 5 | 3 | 10 |
| Large-long | 1.10 | 1.08 | 0 | 0 | 8 |
| Intermediate large-short | 1.05 | .96 | 4 | 1 | 3 |

The extreme large-short setting added eight head/neck and ten left-knee pair occurrences. The intermediate setting added three left-knee pair occurrences and zero head/neck pairs. Region labels are fixed source-topology proximity proxies, supplemented by dominant skin-weight groups. BVH candidate pairs do not prove exact collisions. No new static threshold warnings. Maximum target height error 1.72e-6 model units, maximum absolute rest minimum Z 5.25e-7. Two intermediate blends saved and reopened with exact evaluated rest coordinates, weights, shape-key coordinate arrays, bind endpoints and driver path/expression signatures. Two real Workbench front renders produced. Intermediate risk reduced but residual step-pose flags remain. No formal adoption, visual/anatomical acceptance, full animation or engine validation. Favor broader generator usability next and retain the observed warnings.

## Operational storage acceptance

Newly generated private package Geometry_Lab_GL_RIG13L_proportion_localization_private.zip (12 files, 3,397,354 bytes, SHA-256 f9d257be1d2233b38fbfc474ad7973d2a076fb3c0476eed9496cc92241f94eeb). Uploaded from the actual local file into the private research package folder. Connector metadata confirmed correct parent, shared=false, identical size and hash. Fresh download byte-compared to the local source, ZIP extracted, all 11 internal digests matched, both retrieved blends opened and finite evaluated mesh coordinates checked in Blender 4.4.3. This completes a real new research generation and storage/retrieval cycle. Private index should link this record with both dependencies. Original geometry and private links remain outside GitHub. Cleanup is a separate action governed by the user's migration decision.
