# ELBIO-T023-V01 — ELBIO-T023-V01.blend

Canonical variant ID: ELBIO-T023-V01

Exact SHA-256: 06df7729a535b512e9de847d84123ffed8add9b0631652d427d5280ae6113b1b

Bytes: 8797381

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Original authored botanical geometry. Reference: André Karwath CC BY-SA 2.5 Generic, photos in proof with attribution, no photo pixels in model.

# ELBIO Wave25 | greater bird's-foot trefoil, T023-V01
Original, editable botanical art candidate. This is a new species slot, not a recolour, scale variant or reuse of meadow vetchling. Not SOTA/production qualification or site survey.
- Local occurrence at Woodberry Wetlands is listed by London Wildlife Trust. Flora NZ and Museum für Naturkunde Berlin establish source traits: five leaflets (two basal and three distal), rounded hollow stems, conspicuous veins and bright yellow radially umbellate flowers. See references.json and PHOTO-ATTRIBUTION.md.
- Three separately authored shoots, 21 five-leaflet nodes plus 18 involucral bracts (123 leaflets total), 6 umbels with 43 flowers, 215 calyx teeth, distinct five exterior petals per flower, modeled veins and margin hairs, stolon and 18 root proxies. 186 nominal dimension/count checks passed. Roots and wall thickness are illustrative. Not measured tissue anatomy.
- Independently reopened master: 4 editable mesh groups, 455,672 triangles, 3,028 closed, consistently wound manifold components, 7 material roles, metric UVs. Three actual hollow stems have watertight genus-one boundaries with inner/outer walls and annular ends. Each organ is closed; overlaps are not excluded.
- Native historical RUGID Frame::tri/Frame::raster, exact 1280×720 A/B: whole view 14,132 TexMat writes and 2,341 changed RGB pixels; close 100,049 writes and 28,502 changed pixels. Seven roles read whole, six close; OFF zero, depth exact, repeat raw RGB hashes exact, corrupt bank rejected. First 71 source-bank pages preserved. Temporary roles 71–77, not reserved production IDs. Controlled per-vertex fixture lighting: not proof of complete game or calibrated transport. CPU only.
- Visual master looks source-consistent in gross habit, leaves and radial inflorescence but some merging/overlaps and stylised petals remain; tiny native veins alias, colour flat and organ complexity too high for widespread runtime instancing. LOD/placement/lifecycle/calibrated optics/live title/console HOLD.
## Reproduction
Use Python 3, Blender 4.3.2, GCC C++17, NumPy/Pillow, zlib and matching separate master. Verify exact historical SOL host with host-pins.sha256. 
```sh
python3 metric-check.py
blender -b -t 2 -P lumen-check.py
SOL_ROOT=/path/to/recovered/sol python3 run-native.py
blender -b -t 4 -P studio.py
python3 make-review.py
```
Optional build.py authors a new master; do not overwrite pinned master for validation. Raw native result hashes apply to uncompressed PPM, not lossy JPEGs. No source photo pixels used in model, only attributed reference comparison.
