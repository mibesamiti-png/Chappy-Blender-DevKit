# GL-RIG-09Q — individual source weights and official pose samples

2026-12-06 JST. Anatomy-first, no engine integration. Reused dedicated local Blender 4.4.3 build 802179c51ccc, 09N crop and 09P comparison arrays. Original adopted 07N and dependency digests verified before/after.

## Source and reconstruction
MakeHuman pinned commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482. Source base.obj, default.mhskel and default_weights.mhw identical to 09P. Official CC0 pose metadata and BVH: [T pose](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/poses/tpose.bvh), blob 63873c3d95292d9c3cefa182200abaeef5f54899; [benchmark pose](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/poses/benchmark.bvh), blob fc03f68ebe96b27f5a73b08928da5ca175a18e89. Both single frames, not continuous motion. Source bvh.py and skeleton.py rotation conversion inspected. Full files fetched through connector, selected sparse individual weight pairs, joint centroids/parents and rotation channels transferred locally, full files not stored. Correction to 09P: 14 contributing groups (not 13), 17 bones including ancestors. Raw weights and crop indexing verified against aggregate sums/index-weighted checks and 09P normalized arrays. Full influence histogram unchanged 2:8,3:33,4:78,5:57,6:48,7:26,8:21.

Construct source hierarchy with source head/tail centroids and individual normalized weights; same 271 vertices/234 quads. Source rotations in Z-up XYZ BVH channel order, conjugated into rest bone coordinates. Source roll planes not imported, global root transform omitted, no original application execution or pixel/vertex comparison against original MakeHuman runtime. Eight synthetic orientations use only upperarm01 rotation, plus rest and two official pose samples. Full and top-four-trimmed weights, 22 actual Blender evaluations. 152 vertices trimmed; maximum removed weight .26426, mean across all vertices .03529 before renormalization. Independent matrix LBS max coordinate error 2.04e-7. Full synthetic pose arrays agree with 09P locked within 2.24e-6. Initial direction tolerance 2e-6 failed (3.34e-6); final direction/prior comparison guard 1e-5, LBS and readback guard retained at 2e-6. 

| Pose | Min edge full / top4 | Severe edges | Low-area triangles | BVH candidates |
|---|---|---|---|---|
| Synthetic T | .67146/.61772 | 0/0 | 0/0 | 0/0 |
| down75 | .22958/.24746 | 4/4 | 5/5 | 9/9 |
| down85 | .25312/.21873 | 4/4 | 4/4 | 31/28 |
| forward60 | .24776/.15737 | 9/9 | 6/7 | 0/3 |
| Official T | .79735/.77578 | 0/0 | 0/0 | 0/0 |
| Official benchmark | .22438/.15165 | 2/6 | 2/6 | 0/0 |

BVH excludes shared-vertex triangles; not exact/continuous collision certification. Max full/top4 vertex distance in official benchmark .07076 upper-arm-length-normalized units. 16 actual renders reviewed: official T smoother, synthetic forward60 and lowering still pinched; visible cut boundaries intentional. Separate Blender readback at three saved frames (rest/T/benchmark) for both variants max coordinate error 5.96e-8. Interpolation not validated. No anatomy acceptance, no official MakeHuman full-runtime reproduction, no full-body transfer or engine test. No adoption. Next study a reference pose library with arm-down/forward samples or a license-compatible animation with matching skeleton; if unavailable, distinguish authoring a new pose from official motion and focus on reference patch/full-body boundary correspondence rather than repeating arbitrary weight or angle trials. 

Private archive Geometry_Lab_GL_RIG09Q_individual_reference_rig_private.zip: 36 entries, CRC verified, 2847033 bytes, SHA256 68ae231c738dd65e82b0d2821372968cad9d4a3b5668078ece46b1c89b43dfa6. Includes editable comparison BLEND with pose frames, individual weights and source rotation excerpts, scripts, metrics, arrays, logs, renders and reproduction README. Sibling 09N/09P inputs required. Public record aggregate only; no private geometry, coordinates, BLEND, images or links.
