# GL-RIG-10D — pinned public source-mesh composition audit

2026-12-07 JST. Continued 10C after verifying its branch HEAD d9e51138e8f9a13bdddc82e2762dad1cd7d21d34 and reading 10A/10B records. This is a source-space pilot, NOT the requested 10A Blender acceptance. Private 10A and 10B ZIP names and hashes in their records were recovered; two library searches returned no matches and the current container has no Blender executable or local archive. Existing models unchanged. No private data uploaded. Do not silently substitute public source for 10A.

## Method and provenance
Retrieved pinned MakeHuman commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482, base.obj blob d26635e9326e3cca30778fd7b9c00062b03cce09 and all ten sparse target files; connector-reported blob IDs matched every 10C pin. Parsed original OBJ body group only (13380 unique vertices, 13378 quads, 26756 unique edges, 26756 triangles via fixed 0-2 quad diagonal). All reference edge lengths and triangle double areas positive. Checked each target for finite XYZ, valid zero-based integer index, arity, duplicate indices. Restricted to nonzero body displacements. Evaluated in JS directly on original source coordinates, NOT Blender or reconstructed 10A. Each selected target coefficient exactly 1. No conflicting plus/minus pairs; 10 individual, 4 glute/thigh combinations, 8 abdomen/navel combinations, 2 full combinations, 2 navel depth/height combinations (26 total).
For every edge: norm(p_i-p_j)/norm(v_i-v_j), every triangle: norm(cross(p_b-p_a,p_c-p_a))/norm(cross(v_b-v_a,v_c-v_a)); count dot(new normal,old normal)<0. p_i=v_i+sum selected sparse target vectors (missing zero); include unchanged elements as ratio 1. Counts of edge ratio <.5 or >2, area ratio <.25 are exploratory warning screens, not validated anatomical or engine thresholds. Negative normal dot does not prove inversion. No collision, render, pose, composition order or continuous parameter test.

G+/G- glute volume, T+/T- thigh circumference, A+/A- authored stomach tone, Nin/Nout navel depth, Nup/Ndown navel height. All blob/path mappings in 10C.
| Case | Support vertices | Min edge | Max edge | Min area | Edge warnings | Area warnings | Negative normal dots |
|---|---:|---:|---:|---:|---:|---:|---:|
| G+ |491|.461906|1.380904|.450589|2|0|0|
| G- |197|.715584|1.484711|.437355|0|0|0|
| T+ |520|.934586|1.443675|.930117|0|0|0|
| T- |512|.711147|1.059773|.684212|0|0|0|
| A+ |173|.824606|1.501034|.747092|0|0|0|
| A- |199|.185565|2.060890|.303411|5|0|0|
| Nin |19|.741824|2.058820|.665950|1|0|4|
| Nout |19|.543559|1.602747|.542300|0|0|0|
| Nup |159|.674545|1.327990|.674229|0|0|0|
| Ndown |159|.566551|1.440674|.566724|0|0|0|
| G+ T+ |821|.461906|1.443675|.450589|2|0|0|
| G+ T- |817|.461906|1.380904|.450589|2|0|0|
| G- T+ |675|.715584|1.484711|.437355|0|0|0|
| G- T- |671|.711147|1.484711|.437355|0|0|0|
| A+ Nin |173|.802372|2.035578|.747092|1|0|4|
| A+ Nout |173|.672827|1.551505|.741841|0|0|0|
| A+ Nup |183|.605604|1.501026|.492751|0|0|0|
| A+ Ndown |183|.567311|1.501332|.560308|0|0|0|
| A- Nin |199|.457777|2.578940|.516615|6|0|2|
| A- Nout |199|.101356|2.060890|.200810|5|2|2|
| A- Nup |211|.185565|2.070104|.303411|5|0|0|
| A- Ndown |211|.185565|2.090165|.303411|6|0|0|
| G+ T+ A+ Nin Nup |1000|.461906|2.035578|.450589|3|0|4|
| G- T- A- Nout Ndown |882|.101356|2.090165|.200810|6|2|2|
| Nin Nup |159|.674545|2.058820|.665950|1|0|4|
| Nout Ndown |159|.543559|1.602747|.542300|0|0|0|

## Interpretation and next work
Glute/thigh tested pairs show no additional extreme ratios beyond the individual minima/maxima and no negative normal dots; G+ still has pre-existing two edge warnings. A- Nout produces two area warnings and two negative normal dots although neither individual has either; strong local interaction, minimum edge drops from .185565 to .101356. A- Nin improves minimum edge but raises maximum stretch to 2.578940. Nin itself has four negative normal dots. Do not interpret authored stomach tone as measured muscle/fat changes. Avoid global gain reduction or claiming visual quality from ratios alone. Next prototype navel detail relative to the deformed abdominal surface (local frame/scale and support blending); compare against source additive baseline, preserve independent height/depth, inspect local geometry and actual Blender when restored. 10B chest support strain still open. Recover private 10A ZIP and source-index correspondence and actual Blender before claiming any 10A evaluation. No new mesh artifact, visual acceptance or private asset restoration this round.
