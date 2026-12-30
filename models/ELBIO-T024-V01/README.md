# ELBIO-T024-V01 — ELBIO-T024-V01.blend

Canonical variant ID: ELBIO-T024-V01

Exact SHA-256: f9d5d46e73a662fde0f9c47760cb6ca66678fbd9d97af1746a9691078409eba5

Bytes: 2411447

Status: candidate/HOLD; not production-qualified.

Licence and provenance: ELBIO original master; separately attributed CC BY 2.0 reference photographs, no source pixels baked into model

# ELBIO Wave 28 · Lesser trefoil · T024–V01

**One new editable physical candidate, not a shipped, SOTA or production-qualified asset.** The separate master is ELBIO-T024-V01.blend (Blender 4.3.2), SHA-256 f9d5d46e73a662fde0f9c47760cb6ca66678fbd9d97af1746a9691078409eba5. The archive contains the authoring source, measurements, review renders, licensed photographs and native proof. The exact master is separately supplied, not duplicated in this proof. In Blender use Numpad Home to frame the entire plant, or select individual axillary heads or compound leaves by name for closer inspection.

## Form and source
This low annual is not the preceding upright, large-flowered Lotus trefoil. It has small axillary racemes on curved peduncles, true trifoliate leaves on non-rooting stems, longer terminal petiolules, and fine serrations on obovate notched blades. Four asymmetrical axes from the crown bear 22 leaves (66 blades), nine racemes with 98 individually assembled flowers, including two spent heads. Each flower has a standard, two wings, two keel halves and five unequal calyx teeth. Calyx tubes are closed external proxies, not physically dissectable hollow organs. No roots sprout at distant nodes. A slender axial root and fibrous branching at the crown is included, with illustrative dimensions only; no soil physics or nodule simulation. Flower counts, leaf scale and unequal stalks follow the cited flora. Not a digitised specimen. No local photography rights inferred from the site's species record. See references.json and PHOTO-ATTRIBUTION.md.

## Mesh checks
* 36 named edit-mode meshes, 187,238 triangles and 2,033 separate topologically closed, positively oriented components. Organs overlap where they attach; not a single boolean union, intersection-free guarantee or collision asset.
* Each actual triangle and MetricUV triangle has positive finite area; parent signed-volume checks used component-local coordinates. Geometry/UV/role digest 9f8bdcabdb6a53ce34e6bfc419b159489d41e7fba0be72ec351d2578a59a006f. Actual maximum vertex-to-vertex blade chord 5.17–8.93 mm; lateral leaflet stalks 0.38–0.70 mm vs terminal stalks 1.53–2.30 mm.
* metric-check.py measured reopened mesh components with 2,229 assertions (2,033 are single-material checks). Measurements are not independent surveyed data. component-audit.json has per-object orientation, area and UV minima. organ-manifest.json contains nominal organ dimensions and counts.

## Real native optics test
The actual authored polygons are reopened, triangulated, transformed into the historical renderer's coordinate basis and streamed into the pinned CPU Frame::tri + raster. Same geometry/camera/tint and fixture light in both frame modes; not a camera-view artist mockup. Actual 1 cm UV period for runtime, seven isolated 64×64 role pages in native RGBA8 layout (signed normal XY as biased bytes / roughness / ambient occlusion). The overlay file is page 71 through 77 in ascending order. Preserve first 71 historical pages byte-for-byte. Stems use axial ridging; laminae and veins have directional microrelief; calyces have longitudinal grooves; banners and wing/keel surfaces have different directional patterns; dry root/spent flowers share a matte page with different albedo. These are illustrative material models, not measured BRDFs or tissue-scale physical simulation.
* ON/OFF: whole 27,129 changed RGB pixels and 62,757 TexMat writes; macro 88,348 and 242,355. OFF zero TexMat writes. Depth arrays exactly equal within both A/B scenes. Raw PPM hashes repeated exactly for ON and OFF; corrupt table rejected.
* With Luminar ON, switching only prior→new bank changed **38,665** whole and **123,708** macro RGB pixels. With Luminar OFF, the two banks produced identical raw frames. Prior and new pages are not globally interchangeable: this procedure overwrites only temporary isolated test roles, not reserved title addresses. Native bank hash a5f9ce69771f8a88b58731072af9edad2043e4edb4da15f5bb466d7f1144f4da.
* The historical test's fixed vertex tint remains under both modes. This is a controlled regional-light/material-path demonstration. No measured plant optics, whole game deployment, dynamic plant physics, all-stage LOD, wind or console performance claim.

## Reproduce with the matching historical host
Requires Linux, Blender 4.3.2, its NumPy, system Python/Pillow, g++ C++17, zlib and matching source checkout verified against host-pins.sha256. Keep the separately delivered .blend alongside the extracted proof.
1. `blender -b -t 2 --python-exit-code 2 -P metric-check.py`
2. `blender -b ELBIO-T024-V01.blend -t 2 --python-exit-code 2 -P verify_master.py -- component-audit.json ELBIO-T024-V01`
3. `SOL_ROOT=/path/to/sol python3 run-native.py` (uses anonymous in-memory streams, emits raw/geometry hash receipts and display JPEGs).
4. `blender -b -t 4 --python-exit-code 2 -P studio.py`; `blender -b -t 4 --python-exit-code 2 -P context.py` for an illustrative linked-copy display; then `python3 review.py`.
5. To modify, edit the master directly or run build.py in a separate directory. A fresh Blender save need not be byte-identical to the delivered master.

Photos separately CC BY 2.0, see attribution. Master and original ELBIO code/asset contributions follow the ELBIO project licence; third-party dependencies and photographs do not change licence. No additional site rights implied.
