# GL-RIG-08C — Faster periodic gait, two-cycle subframe audit

2026-12-06 JST. Experimental checkpoint following 08B (6bf2e905be3ece1bed664539bc24d774163eac95). Reuse 07R rig and 08B core/motion/upper scripts. Static baseline 07N unchanged; no rest mesh, hierarchy or weight change.

Two four-step animations at 24 fps: step .50, half-cycle 15 frames (96 steps/min, .8 model units/s); step .70, half-cycle 12 frames (120 steps/min, 1.4 units/s). Half-frame IK samples throughout, quarter-frame samples during first 40% transfer, plus exact phase breakpoints. Reuse a cycle by translating root forward twice step. Linear key interpolation.

Public sample selection:
```python
def sample_times(half):
    return sorted(set([1+i/2 for i in range(4*half+1)]
        + [1+i/4 for i in range(8*half+1)
           if ((i/4)%half)/half <= .4]
        + [1+j*half+q*half for j in range(2) for q in (.2,.4,.85)]))
```

## Actual Blender 4.4.3 saved animation audit
Read-only separate-process evaluation at 0.125-frame increments across BOTH cycles. 96: 481 samples, 252/252 single-support samples inside geometric support hull, min single margin .1436474896, all margin .1388272464, max penetration .0007591248 at 4.875. 120: 385 samples, 200/200 inside hull, min single margin .1374091884, all margin .1311356957, max penetration .0012445450 at 4.375. All 866 samples zero non-shared-triangle BVH overlap candidates. Both min contact counts heel 7/15, toe and flat 24/24. Max grounded patch XY RMS .0015037814/.0015017794. Leg ratio ranges .7836031–1.2278229/.7845454–1.2268313. Upper max 1.5546631/1.5546634. Both 164/164 drivers valid, shoulder command 75 throughout; 83 channels, 14359/12367 key points. Cycle-boundary translation-adjusted vertex max component residual 2.741814e-6/2.884865e-6; mesh mean forward shift 1.99999993/2.79999984. Six actual sampled renders using previous CBDK helper succeeded with EGL warning.

## Decision
Keep both experimental variants. Subframe penetration worse than 08B first-cycle .000159264; faster time compresses motion within fixed key spacing, but stride and cadence changed together so causal effects not isolated. Next: phase-normalized adaptive refinement, independent stride/cadence sensitivity, start/stop. No anatomical or physical stability validation, inertia, friction, physical mass distribution, continuous collision proof. Sampled support uses uniform-density centroid and floor contact band. Do not declare overall research complete.

Private archive Geometry_Lab_GL_RIG08C_faster_gait_private.zip, 58 entries, CRC verified, 37222872 bytes, SHA256 0041ea35cfea9e3a677053eda0b67e5f8b5374eb8e7189479e9e30dd5e92125b. Full code, logs, BLEND and images retained privately; original 07R input required. No human mesh, images, coordinate arrays or BLEND uploaded. Prior recovery separate.
