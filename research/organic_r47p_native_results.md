# R47P native acceptance decision (2026-11-30 JST)

Status: completed bounded experiment, partial method acceptance; CI overall FAILURE retained. No product integration or main merge.
Tested HEAD: 50cc483cd81693c401a19f2c000eda2227b45be3.
Blender 4.4.3, official archive checksum verified, eight frozen OBJ fixture hashes matched.
[Run 46429094744](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46429094744).
Artifact 15382497939, ZIP SHA256 0aab0b8b5292a84f242d2c3368f2bf261753b65f245f050f4ba9e902aab429af; downloaded ZIP independently matched.
Native script SHA256 002d3ab98cdd5618ae22a269a60a1059be3ea1aa67fd80251fbf4fa5db9c50fa.

| Fixture | Uniform | Naive | Edge-chain N-gon | Explicit transition triangles |
|---|---|---|---|---|
| Rectangle | PASS | EXPECTED_REJECTION | FAIL | PASS |
| L-shape | PASS | EXPECTED_REJECTION | FAIL | PASS |

N-gon: 9 rectangle and 14 L-shape triangles with area <=1e-10 or nonfinite area; 64 and 67 nonpositive projected triangles respectively (overlap between counts, not additive). N-gon SubD not attempted after failure.
Naive: 24 invalid vertex links per fixture; SubD skipped intentionally.
Explicit triangle transition: zero degenerate and nonpositive projected triangles; SubD2 40,505 vertices / 40,416 quads rectangle, 31,425 vertices / 31,336 quads L-shape. Both have zero invalid vertex links, zero nonmanifold edges, one component, correct winding and Euler=1.
Uniform SubD2: 123,585 vertices / 122,880 quads per fixture.
All tessellation projected face-area residuals <=2.78e-17. Original 3D area oracle was inappropriate for nonplanar quads; corrected in tested HEAD, legacy delta retained.
First run 46427339498 failed; do not reinterpret overall status as success.

Decision: reject N-gon as native tessellation replacement for this bounded fixture; explicit triangle transition passes native topology and nondegeneracy gates only. Prior very acute triangles remain a quality concern. No exact self-intersection check, native rendering, arbitrary curved boundary, source addon execution or other Blender version validation. Not a claim of quality equivalence to uniform subdivision.
Stop: no additional run on unchanged fixtures. Next research candidate: independently generated nonplanar transition-band fixtures, compare explicit triangles with quality-aware interior transition vertices under fixed boundary and vertex budget. Private original source remains private; no shared CI edits.
This record is outside the research workflow path filter to avoid duplicating the expensive Blender run.
