# ELBIO-T020-V01 — ELBIO-T020-V01.blend

Canonical variant ID: ELBIO-T020-V01

Exact SHA-256: 77b6f67e0666625a045b61d39150570ecca1caea4b4220f1daf429e14035a6aa

Bytes: 2670876

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Original authored geometry; Alvesgaspar reference photo CC BY-SA 3.0 attributed separately, no photo pixels in model.

# ELBIO wave 27 | Wall barley, T020-V01

Original editable candidate for green awned Hordeum murinum, distinct planned taxon/asset slot in the prior exact Wave26 registry. Source provenance and independent local scientific-name confirmation are in references.json: London Wildlife Trust (Woodberry Wetlands) and London Borough of Newham SINC Review April 2025, p119 (St Mary's Churchyard Little Ilford). These are site-level records, not surveyed plant placement or evidence of local subspecies.

The new model is differentiated from other grass candidates by its compressed alternate-ranked heads of triplet spikelets, distinct overlapping lemma and palea, paired glumes and long narrowing awns. Four authored culms carry 12 tapered, folded, parallel-ribbed leaf blades, sheaths and small ligule proxies; four spike heads carry 168 spikelets, 504 awns, and 28 fibrous root strands are represented. Kew GrassBase, Flora NZ and AusGrass3 establish dimensional and morphological references; 602 checks passed on authored counts and parameters. Original closed organ volumes, metric UV and seven independent visual TexMat roles; material layer metadata is illustrative surface/cell/support separation, not measured layered tissue or a physically calibrated BRDF. Overlap/attachment is illustrative, not individually surveyed.

Fresh-open Blender audit: 4 editable mesh groups, 140,528 triangles, 1296 consistently wound, closed manifold external components; all seven native material roles, positive-area triangles/UVs. Four stem/leaf/root/head groups contain independently selectable connected components in edit mode. The master has no camera, backdrop or source photo geometry.

Native historical RUGID CPU Frame::tri/raster test, 1280×720, Luminar/TexMat OFF vs ON under controlled per-vertex fixture light: entire plant 21,015 TexMat writes and 4,948 RGB pixels changed, macro 152,703 and 48,616 respectively. Seven roles read in whole view and three in macro. OFF zero samples; depth arrays exactly equal; two raw repeat hashes per view equal; corrupt bank rejected. 71 prior source-bank pages unchanged, 55 historical source headers and host pins verified. Temporary isolated roles 71–77 are not reserved production IDs. No PS4 or full title optical transport claim.

## Reproduce

Use separate pinned master, Python 3, Blender 4.3.2, NumPy/Pillow, C++17 g++, zlib and matching SOL host. Source scripts generate a new mesh, not a guaranteed byte-identical newly serialized Blender file.

    python3 metric-check.py
    SOL_ROOT=/path/to/sol python3 run-native.py
    blender -b -t 3 -P studio.py

The native stream is generated from the actual independently opened master into an in-memory file, not retained as duplicated disk geometry. The raw hash receipt is for uncompressed PPM, not JPEG. The attributed photo is in the proof package as a separate reference, no pixels used on any model surface. No site installation, lifecycle, species-level internal tissue simulation, production LOD or SOTA qualification.
