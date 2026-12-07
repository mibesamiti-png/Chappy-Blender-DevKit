# GL-RIG-12N — matched-tip thumb chord rotation
2026-12-08 JST. Continued 12M, independent 11T source. Actual Blender 4.4.3 build 802179c51ccc. Verified 12M archive SHA256 72d1cfd8f2e21f46f49655e927db3b7b77bdd1b331fa6f5a7db43a1dbb5b87bb and source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
Motivation: thumb opposition involves composite abduction, flexion and pronation, https://pmc.ncbi.nlm.nih.gov/articles/PMC4397810/ and https://pubmed.ncbi.nlm.nih.gov/28888568/ . Reuse 12M synthetic thumb-in command; add fixed mirrored +/-20 degree rotation of the already posed whole thumb chain around its root-to-tip chord by modifying root quaternion only. This preserves the skeletal tip location, not actual skin contact or all intermediate joint positions. Chord axis is NOT measured anatomical CMC pronation axis. No shape, bind, weight or topology modifications. Five bodies x seven static states (rest, half/full original and both directions) =35 actual native evaluations. All five full original coordinate arrays exactly reproduce 12M. Max matched tip error <=2.065e-7 model units.

## Results
Five-body sums edge/area/BVH:
| Pose | Original | +20 | -20 |
|---|---|---|---|
| Rest |0/0/0| — | — |
| Half |0/0/0|0/0/0|0/5/15|
| Full |0/5/15|0/0/5|0/10/115|
Full +20 removes two of the three original nonshared-vertex BVH pairs per body, retains one, adds none. These are BVH candidates, not exact intersections. Six actual native Workbench palm crops inspected: thumb orientation changes visible but small, contact concern remains; crop ends intentionally open. Editable diagnostic BLEND contains seven constant-interpolated timeline snapshots on six thumb bones, not a continuous clip. Independent reopen: all 35 replay vertex arrays exact, original 57 key blocks including Basis, topology, weights, 152 bind endpoints unchanged, 25 drivers retained. Native/render/readback exit zero, EGL_BAD_MATCH startup messages in renderer.

## Decision
Keep +20 direction as a diagnostic candidate only. The matched skeletal endpoint comparison establishes sensitivity to rotation direction, not proof of natural opposition or general safe rotation. Do not adopt or sweep additional angles merely to minimize warnings. Next prioritize thumb-index web surface topology or anatomical articulation and contact definitions. No actual pinch contact, continuous movement, arbitrary rotations, anatomy acceptance or engine certification. No new add-on version.

Private archive Geometry_Lab_GL_RIG12N_thumb_rotation_private.zip: 30 entries, CRC passed, 17919312 bytes, SHA256 144ab4244678f9e59e661185da16b211af6bd9e33266fc1fd0c6121d9ca14398. Bundled source, editable diagnostic BLEND, 35 native arrays, pair identity audit, scripts, six renders/montage, logs, README and checksums. Blender executable omitted. No private geometry published; library registration not independently confirmed.
