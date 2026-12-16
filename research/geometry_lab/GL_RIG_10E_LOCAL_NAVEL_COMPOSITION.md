# GL-RIG-10E — localized abdominal/ navel composition pilot

2026-12-07 JST. Continued 10D at 8e9357d62df8cc5aaed4c365789e85a915184cfd. Actual JS evaluation on pinned MakeHuman source body, not 10A. Local runtime /mnt/data empty and no Blender on PATH. Original 07N/10A/10B private assets not recovered, unchanged by this round. No private data or coordinates published.

## Source and reproducible method
Same pinned base.obj and six stomach targets (A+/A-/Nin/Nout/Nup/Ndown) as 10C/10D. All seven connector-reported SHA matched. Parsed body group only: 13380 vertices, 13378 quads. Unique edge graph from quad perimeter; triangles fixed diagonal 0-2. Valid finite target offsets, zero-based indices, no duplicates, positive reference edge lengths/triangle areas.
Core: union nonzero Nin/Nout support (19 vertices); ROI: core plus one quad-edge ring (29 vertices); fixed exterior neighbors (14 vertices). ROI affects 66 edges and 75 triangles. Use inverse original edge-length weighted Jacobi harmonic extension of abdomen field A inside ROI with exterior A values fixed, initial field A, synchronous updates until max vector change <1e-10 or 2000 iterations. A+ 549 iterations residual 9.9743e-11, A- 604 residual 9.8209e-11. No abdomen displacement changes outside ROI (0 vertices). Max field adjustment in source units .043870/.190579; relative L2 difference of entire abdominal displacement field .223677/.263826, respectively; meaningful change, not merely negligible smoothing. No overall target amplitude reduction.
Compare raw+add, raw+rotation, harmonic+add, harmonic+rotation. Define P=V+A or V+harmonic(A). Vertex unit normals from sums of fixed triangulation area vectors on V and P. Rotate each navel depth displacement x via shortest rotation from n0 to n1: k=cross(n0,n1), c=dot(n0,n1), x'=x+cross(k,x)+cross(k,cross(k,x))/(1+c); if c<-.999999 fallback unchanged. No local scale transport. Height offset added unchanged in original axes after depth. All selected coefficients 1; no opposing targets combined. Evaluate A+/A-, depth none/in/out, height none/up/down; two base variants and two depth variants if depth present, 60 actual evaluations (30 per abdomen direction; 18 distinct inputs, 12 inputs with depth). Raw+add recovers 10D overlapping cases.
Metrics global edge length min/max, triangle area min, edge warnings <.5 or >2, triangle area warnings <.25, corresponding normal dot<0. These are screening indicators, not collision or anatomy acceptance. Local metrics same on ROI-incident primitives. No rendered inspection, continuous sliders, collision, Blender, or anatomical claims.

## Results
Columns in each cell: min edge / max edge / min area; edge warnings, area warnings, negative normal dots. R=raw add; RR=raw+rotation; H=harmonic add; HR=harmonic+rotation. All values rounded as computed.
| A | Depth | Height | R | RR | H | HR |
|---|---|---|---|---|---|---|---|
|+|none|none|.824606/1.501034/.747092;0,0,0|—|.824606/1.501034/.747092;0,0,0|—|
|+|none|up|.605604/1.501026/.492751;0,0,0|—|.605604/1.501026/.492751;0,0,0|—|
|+|none|down|.567311/1.501332/.560308;0,0,0|—|.567311/1.501332/.560308;0,0,0|—|
|+|in|none|.802372/2.035578/.747092;1,0,4|.762447/2.068657/.747092;1,0,6|.749126/2.046671/.712581;1,0,4|.736698/2.052207/.702416;1,0,2|
|+|in|up|.605604/2.035578/.492751;1,0,4|.605604/2.068657/.492751;1,0,6|.605604/2.046671/.492751;1,0,4|.605604/2.052207/.492751;1,0,2|
|+|in|down|.567311/2.035578/.560308;1,0,4|.567311/2.068657/.560308;1,0,6|.567311/2.046671/.560308;1,0,4|.567311/2.052207/.560308;1,0,2|
|+|out|none|.672827/1.551505/.741841;0,0,0|.629416/1.650994/.697324;0,0,0|.540815/1.620794/.591688;0,0,0|.534064/1.619334/.584307;0,0,0|
|+|out|up|.605604/1.551505/.492751;0,0,0|.605604/1.650994/.492751;0,0,0|.540815/1.620794/.492751;0,0,0|.534064/1.619334/.492751;0,0,0|
|+|out|down|.567311/1.551505/.560308;0,0,0|.567311/1.650994/.560308;0,0,0|.540815/1.620794/.560308;0,0,0|.534064/1.619334/.560308;0,0,0|
|-|none|none|.185565/2.060890/.303411;5,0,0|—|.718344/1.765478/.644944;0,0,0|—|
|-|none|up|.185565/2.070104/.303411;5,0,0|—|.642726/1.777583/.535786;0,0,0|—|
|-|none|down|.185565/2.090165/.303411;6,0,0|—|.433392/1.755849/.502462;1,0,0|—|
|-|in|none|.457777/2.578940/.516615;6,0,2|.453399/2.544836/.495034;6,0,0|.718344/2.334129/.644944;3,0,0|.718344/2.307038/.644944;3,0,0|
|-|in|up|.457777/2.578940/.516615;6,0,2|.453399/2.544836/.495034;6,0,0|.642726/2.334129/.535786;3,0,0|.642726/2.307038/.535786;3,0,0|
|-|in|down|.433392/2.578940/.502462;7,0,2|.433392/2.544836/.495034;7,0,0|.433392/2.334129/.502462;4,0,0|.433392/2.307038/.502462;4,0,0|
|-|out|none|.101356/2.060890/.200810;5,2,2|.109521/2.060890/.216017;5,2,2|.718344/1.946311/.644944;0,0,0|.718344/1.898592/.644944;0,0,0|
|-|out|up|.101356/2.070104/.200810;5,2,2|.109521/2.070104/.216017;5,2,2|.642726/1.946311/.535786;0,0,0|.642726/1.898592/.535786;0,0,0|
|-|out|down|.101356/2.090165/.200810;6,2,2|.109521/2.090165/.216017;6,2,2|.433392/1.946311/.502462;1,0,0|.433392/1.898592/.502462;1,0,0|

Key ROI evidence A- Nout no height: R .101356/2.060890/.200810, 2 negative normal dots; HR .808445/1.898592/1.145310, 0. A- Nout Ndown HR ROI same .808445/1.898592/1.145310 while global min edge .433392, so remaining compression is outside ROI-incident edges. A+ Nout no height worsened min edge .672827 to .534064, despite no warnings. A+ Nin HR reduces normal warnings 4 to 2, not zero. Rotation alone not sufficient. A- Nin still max stretch >2 and 3 warnings with HR. No unconditional replacement of authored abdomen shape. A- Nout strongest candidate; local correction and rotation preserve target norm for valid non-antiparallel normals but change original abdominal displacement. Test local detail silhouette and depth/height semantics before acceptance, not indiscriminate gain sweep. Need conditional blending or an anatomy-informed navel patch, including actual surface evaluation and source-index transfer to 10A. Preserve open 10B chest strain; avoid spending repeated rounds optimizing one scalar metric. 10A private asset recovery and Blender are blockers for production model experiments. No new private mesh or binary artifact, executable JS performed in connector sandbox; this record contains method and all global outputs, not an independently runnable saved script.
