# ELBIO-T022-V01 — ELBIO-T022-V01.blend

Canonical variant ID: ELBIO-T022-V01

Exact SHA-256: 2f82e746977e33950a963fffc7719255017c98486d84a97ccf873458415db3af

Bytes: 5280434

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Original authored botanical geometry. Reference: Robert Flogaus-Faust CC BY 4.0 and Marina Potapova CC0 1.0, photos in proof with attribution, no photo pixels in model.

# ELBIO Wave24 | T022-V01 flowering meadow vetchling
Candidate geometry, not production/SOTA. The exact canonical Wave23 registry has SHA256 dc17ba3db9f413fbacfbef939dbf02a6f6d02a5f984eb39e9858a2270e8fe224. T022-V01 was planned; this is original authored geometry, not a recolour or previous model.
- Local reserve-level occurrence: London Wildlife Trust, Woodberry Wetlands. The two inspected reference photographs carry CC BY 4.0 and CC0 respectively. See references.json and PHOTO-ATTRIBUTION.md. They are not used as surface textures or scanned geometry.
- 3 shoots, 24 paired compound leaves (48 laminae), 48 stipules, 24 tendril systems, 9 axillary racemes with 55 flowers, 55 standards, 110 wings and 110 keel petals, 275 calyx teeth, a connected proxy rhizome and 21 roots. Five petals are separate exterior proxies, not complete reproductive anatomy.
- Independent reopen audit of the actual master: 4 editable mesh groups, 278,702 triangles; 1,042 closed oriented manifold components, nondegenerate metric UVs and finite vertices. Closed per-organ meshes do not establish absence of inter-organ overlap or actual interior tissue. AABB height above ground ~0.597 m; subterranean proxy ~0.072 m.
- Exact verified historical SOL renderer and existing 78-slot material bank are pinned in host-pins.sha256. Seven isolated material pages 71–77 are uniquely authored for this fixture, earlier 71 bank pages byte-identical. Those IDs are temporary probe roles, not reserved production IDs. True existing Frame::tri/Frame::raster call chain, actual native 1280×720 pixels, Luminar/TexMat flag ON versus OFF. Whole view: 19,034 TexMat writes, 5,279 pixels different; close-up: 177,109 writes, 78,819 pixels different. OFF has zero TexMat writes, both modes depth-identical, repeated raw outputs hash-identical, corrupt bank rejected. Per-vertex light tint is a controlled host-fixture input; this is not a complete scene or calibrated plant light-transport qualification.
- Blender master is a separate delivery ELBIO-T022-V01.blend. No old asset replaced. Visual review and limitations are explicit in VISUAL-REVIEW.md. No SOTA claim. Native LOD and performance integration, measured optical calibration, placement and lifecycle remain HOLD.
## Reproduce
Python 3, Blender 4.3.2, NumPy/Pillow, C++17 GCC and zlib. Use the exact historical SOL recovered host at SOL_ROOT (must verify hashes). In this directory with the matching separate master:
```sh
python3 metric-check.py
SOL_ROOT=/path/to/recovered/sol python3 run-native.py
blender -b -t 4 -P studio.py
python3 make-review.py
```
The optional build.py authors a fresh model, do not overwrite a pinned master when verifying. JPEGs are review artefacts; the exact native proof hashes apply to raw PPM output. The source patch reuses historical code; native bank signatures preserve unrelated pages. No engine assets distributed in proof. Original photographs supplied in ref/ for source comparison only.
