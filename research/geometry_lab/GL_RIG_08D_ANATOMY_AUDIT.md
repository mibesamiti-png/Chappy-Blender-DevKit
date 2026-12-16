# GL-RIG-08D — Anatomy-first neutral and shoulder audit

2026-12-06 JST. Follows user-directed priority change af9ed341b7ec6cc48d249d77207b7824539a7a0f. Actual Blender 4.4.3 on adopted 07N hip_candidate.blend. No gait research, geometry or skeleton changes.

## References and hypothesis
OpenStax A&P 2e 11.5 https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs ; NCBI Bookshelf axilla https://www.ncbi.nlm.nih.gov/books/NBK547723/ and deltoid https://www.ncbi.nlm.nih.gov/books/NBK537056/ ; A Data-driven Segmentation for the Shoulder Complex doi:10.1111/j.1467-8659.2009.01623.x (abstract). Anterior/posterior axillary walls differ in muscle attachments; a single broad clavicle weight is not evidence of anatomical segmentation. Spatial ROIs are heuristics, not reference-calibrated muscle boundaries.

## Measured baseline
21506 vertices, 21504 quads, 62 bones, 164 drivers counted (not individually validated). Armspan/height .9557557844. All deform-weight sums within 1e-5 of unity (modifier masks excluded). Mean clavicle weights: upper cap .466 (135 vertices), anterior fold .745 (73), posterior fold .771 (54), axillary floor .575 (59). Preserve-volume armature and existing corrective smooth modifiers retained.
85-degree shoulder-down command: 470 non-shared-triangle BVH candidate pairs. Rest centroid heuristic classification: hand/pelvis-leg 218, upper arm/trunk 97, forearm/trunk 97, forearm/pelvis-leg 40, upper arm/shoulder-chest 18. Thus most candidates are outside the immediate shoulder. Do not tune shoulder weights solely to reduce the total.

## Local weight experiment
Four candidates x eight right-arm poses = 32 conditions: baseline, trunk-anchor20, split20, split40. Move a bounded fraction of clavicle weight to Chest (anterior) or UpperThoracic (posterior); split variants allocate a progressively larger share toward HumerusRoll near upper arm. Public kernel for conservative partition (caller supplies model-specific support and blend):
```python
def transfer(donor, torso, arm, support, gain, blend):
    m = donor * support * gain
    return donor-m, torso+m*(1-blend), arm+m*blend
```
85-degree candidate counts 470/466/470/474 respectively; regional minimum edge ratio .6223/.6261/.6161/.6074. Other seven poses zero BVH candidates for all four variants. Anchor20 changed 866 vertices, split20 866, split40 874 (both sides). No meaningful visual improvement; do not adopt any candidate. Six native renders completed with EGL warnings. No candidate BLEND saved; source unchanged.

## Decision and next
Preserve 07N. Improve rest shoulder/axilla/upper-arm silhouette using anatomical landmarks and examine arm-to-torso clearance along entire arm before repeating weight sweeps. Actual anatomical dimensions and reference segmentation not yet established. No physical gait work. BVH candidate counts are not exact collision or anatomical validation.

Private archive Geometry_Lab_GL_RIG08D_anatomy_audit_private.zip, 41 entries, CRC verified, 8113989 bytes, SHA256 7b6db90ff34ec187d954aa3b8c830987dea7d33556a219bc35ed92ecce1f16f0. Audit scripts, private arrays and renders included; original 07N BLEND required separately. No mesh, private coordinates, renders or BLEND uploaded. Earlier recovery remains separate.
