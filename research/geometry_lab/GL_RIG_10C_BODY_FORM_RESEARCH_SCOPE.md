# GL-RIG-10C — body-form research scope and directional reference audit

2026-12-07 JST. User expanded the anatomy-first research mandate beyond chest to gluteal and thigh sag/tone and direction, abdominal muscle segmentation, navel anatomy, and robust body-shape controls. Preserve 07N and 10A/10B independent candidates; this round adds a research scope and actual source-data audit, not a new mesh or Blender acceptance run.

## Design requirements
Separate skeletal proportions, muscle form/attachment direction, fat distribution, superficial tissue envelope, static contour/firmness and pose-dependent deformation. Do not claim physical tissue simulation from static morphs. Avoid sex-exclusive assumptions: both sexes have pectoral and gluteal muscles, adipose tissue and individual variation. Use adult reference presets as examples, not mandatory anatomy. Preserve independent chest goals and 10B strain issue; no arbitrary gain sweep. 
- Chest: breast and pectoralis form, position, directional volume and contour, upper/lower transition to chest wall.
- Gluteal region: posterior/lateral projection, peak height, lower fold and thigh transition, separate fat and muscle form; static sag/firmness proxies not measured elasticity.
- Thigh: anterior quadriceps, posterior hamstrings, medial adductors, lateral contour; longitudinal volume distribution, cross-section and taper; distinguish soft tissue and muscular bulk.
- Abdomen: rectus abdominis thickness, linea alba, tendinous intersection placement/number/asymmetry and groove depth, oblique/flank transition; muscle visibility separately modulated by superficial adipose layer.
- Navel: height, depth/protrusion, width/height ratio, local rim and surrounding transition; verify available mesh resolution before adding detail.
- Controls: separate direction, amount, position and contour parameters; stable default, useful ranges, composition guards, preserve untouched vertices, avoid accidental overlap/double application. Simple everyday UI with optional advanced controls, not a proliferation of exposed sliders. Evaluate individual and mixed states, neutral pose first, then joints; keep game/VRChat constraints and actual engine evidence separate.
References: https://www.ncbi.nlm.nih.gov/sites/books/NBK538193/ (gluteus maximus); https://www.ncbi.nlm.nih.gov/books/NBK537097/ (IT band); https://www.ncbi.nlm.nih.gov/books/NBK555983/ (variation in abdominal intersections); https://pubmed.ncbi.nlm.nih.gov/28671887/ (rectus intersection anatomy); https://www.ncbi.nlm.nih.gov/books/NBK470334/ (abdominal wall muscles); https://pmc.ncbi.nlm.nih.gov/articles/PMC12528971/ (gluteal tissue layers and lateral contours); https://pmc.ncbi.nlm.nih.gov/articles/PMC6219372/ (skin/adipose distribution). No clinical or anthropometric acceptance thresholds inferred.

## Actual pinned reference audit
MakeHuman a8bc2d54ff0ac92e78ff71431b1023eda42bf482, base.obj d26635e9326e3cca30778fd7b9c00062b03cce09. Parsed body group (13380 source vertices) and ten sparse CC0 targets through GitHub connector. Validate index range, integer index, finite XYZ and row arity. Count nonzero displacement body vertices only; axis shares are sum of squared component offsets / total squared norm, source X lateral/Y vertical/Z depth. Not surface area, volume, physical tissue energy or measurements of people.
| Source target relative to makehuman/data/targets | Blob | Nonzero body vertices | X/Y/Z squared share % |
|---|---|---:|---|
| buttocks/buttocks-volume-incr.target | 546db155fc0e624eb03f3e2a0faf28526cabdc28 | 491 | 34.63/12.52/52.84 |
| buttocks/buttocks-volume-decr.target | 165efbc03cb7e9b178127eb144984ae91e38147b | 197 | .79/.41/98.80 |
| measure/measure-thigh-circ-incr.target | 5d2a8112d959c1a147bffc3db91b6a0ba1323a26 | 520 | 53.92/2.72/43.37 |
| measure/measure-thigh-circ-decr.target | 280d3594330bb5d94e61e66d87571f352c93e291 | 512 | 53.99/2.67/43.34 |
| stomach/stomach-tone-incr.target | 8abe26479753391e4f92f2c625e1dee37517a01e | 173 | 37.79/8.22/54.00 |
| stomach/stomach-tone-decr.target | f9fbe98150a882dd521f819eae0bc4def978e8b1 | 199 | 21.76/22.84/55.40 |
| stomach/stomach-navel-in.target | 4b714163d117cad164f6ecdb73980cbdc16b4d19 | 19 | 6.46/11.48/82.07 |
| stomach/stomach-navel-out.target | c52320cce65fb666ebc0929434aea9a0b1c4ce3f | 19 | 6.36/11.38/82.26 |
| stomach/stomach-navel-up.target | 2f3cb234320cd2ff9ded4c7df31e61ebd6000d47 | 159 | 0/100/0 |
| stomach/stomach-navel-down.target | 1b115ebb5fdd5718ba1706b6356fa82a0a714f8c | 159 | 0/100/0 |

Compare paired displacement fields on union support (zero for absent indices): cosine and norm(decrease)/norm(increase), respectively. Glute volume -.60013/.61795, thigh circumference -.99996/.65318, abdomen tone -.42960/5.00731, navel in/out -.99978/.45078 (out/in), navel up/down -.999998/1.33512. Glute increase and thigh increase share 190 of union 821 vertices; cosine .08153. Abdomen tone increase and navel-in share 19 of union 173; cosine .29192. Thus some positive/negative source shapes are nearly opposite but scaled differently; others have fundamentally different directions/support. This is evidence about authored source morphs, not biological truth or proof of safe combination. 
## Next execution
Retain previous 10B chest support/strain problem as open. First run reference-field composition audit on 10A using full source-index mapping and verify actual Blender evaluation; compare local direction/strain near transitions and navel. If needed design physically motivated but explicitly heuristic independent controls, distinguish rest form from rig deformation. Do not treat 10B macro targets as approved or combine incompatible old/new controls. No new candidate mesh, file transfer of these ten targets, actual pose testing or acceptance this round. Source file data retrieved and analyzed through connector only; no private geometry uploaded. Existing private models left unchanged; local 10A/10B artifacts observed available but no new checksum run in this scope-only round.
