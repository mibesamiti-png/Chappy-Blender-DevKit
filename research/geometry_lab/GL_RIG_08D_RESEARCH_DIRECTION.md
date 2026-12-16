# Geometry Lab — Research direction after GL-RIG-08C

2026-12-06 JST. User-directed priority change; not an implementation or validation result.

## Primary objective
Improve anatomical fidelity of the human surface, proportions, skeletal landmarks and joint axes, skinning weights, topology/edge flow, and pose-dependent deformation. Gather reliable anatomical and rigging sources before proposing local changes. Physical simulation of walking is not currently important. Preserve 07R–08C motion assets as optional regression poses; do not prioritize walking speed, contact optimization, start/stop, dynamic balance or physical locomotion unless needed to diagnose deformation.

## Research method
1. Reuse adopted 07N model and relevant later experimental assets. Audit actual rest shape, skeleton and existing weights before changing them.
2. Establish a reference target and distinguish anatomy evidence from artistic choice and numerical proxy. Use front/side/back and local comparisons; account for variation in body proportions.
3. Separate changes to geometry, joint location/axis, weights, topology and corrective shapes so causes remain identifiable. Test neutral, isolated and compound poses, compare volume/silhouette and unintended neighboring deformation. Zero overlaps or low edge distortion alone are not anatomical acceptance.
4. Preserve useful results and negative evidence. Keep public documentation, generic reproducible code and aggregate results separate from private mesh, BLEND and renders. Verify GitHub persistence.

## Initial reference set (web sources reviewed)
- OpenStax Anatomy and Physiology 2e, appendicular skeleton: https://openstax.org/books/anatomy-and-physiology-2e/pages/8-introduction
- Shoulder girdle and upper limb muscles: https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs
- Skeletal muscle: https://openstax.org/books/anatomy-and-physiology-2e/pages/10-2-skeletal-muscle
- SMPL research (learned rest template, joint locations, skinning weights, pose-dependent corrections): https://is.mpg.de/en/publications/smpl-2015
- Blender 4.5 weight paint options and normalization: https://docs.blender.org/manual/en/4.5/sculpt_paint/weight_paint/tool_settings/options.html
These are reference candidates, not validated target geometry or a license to redistribute model data. Verify source applicability and licenses before using external assets.

## Next proposed work
Audit whole-body neutral silhouette and skeletal landmarks, then shoulder/upper-arm/axilla shape and weight distribution as a first localized study (07M failed scapular weight transfer; 07Z arm-down 85-degree trial had overlap candidates). Do not repeat parameter sweeps without a new anatomical hypothesis. Preserve user-selected research priorities.
