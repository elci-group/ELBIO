# ELBIO-T088-V01 — ELBIO-T088-V01-Peacock.blend

Canonical variant IDs: ELBIO-T088-V01

Exact SHA256: 5e37ca5e137b709a6c4ff0e669a285539e72bc90118b3a363907aefde053ed91

Bytes: 10638476

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Original ELBIO asset or credited derivative; see retained source proof and attribution. No additional license is asserted over unrelated material.

# ELBIO-T088-V01 — European peacock butterfly (Aglais io), adult, V3 (HOLD)

One adult reconstruction, count once. London Wildlife Trust explicitly confirms local species at Woodberry Wetlands; its species entry describes a 63–75mm adult wingspan. The French museum specimen is not a London observation; photo scale bar suggests ~53mm spread. This reconstruction is normalized to 69mm (actual 68.999998mm), within LWT range. Not a 3D scan, field-measured phenotype or exact replica. All body dimensions, articulation and shell thickness modeled assumptions.

**Attribution and rights:** Didier Descouens (Archaeodontosaurus), Muséum de Toulouse, accession MHNT CUT 2013 3 14, Cahors, France, photographed 10 June 2015.
- Dorsal: https://commons.wikimedia.org/wiki/File:Paon-du-jour_MHNT_CUT_2013_3_14_Cahors_Dos.jpg
- Ventral: https://commons.wikimedia.org/wiki/File:Paon-du-jour_MHNT_CUT_2013_3_14_Cahors_Ventre.jpg
- Both CC BY-SA 4.0 International: https://creativecommons.org/licenses/by-sa/4.0/

Actual full-size photos downloaded lawfully and inspected. Contours manually traced, photographs downscaled and packed, manually corresponding dorsal & ventral UVs. No wing image overpainting. V3 ventral body uses authored cuticle/noise material to avoid photographed preserved-specimen legs/pins; modeled body geometry and rig newly authored. The separable derivative model/art/materials and resulting derivative pictures are offered under CC BY-SA4.0, preserve author attribution, license link and identify changes. No endorsement, no license applied to unrelated RUGID engine code or existing banks. Keep separate pending production rights review. Redistribution requires same or compatible licence and no additional restrictions.

**Editable anatomy:** four closed cambered 42µm modeled shells and two pairs of independent wing hinges, dorsal/ventral photo mapping, inferred overlap. Segmented head/thorax/abdomen, paired modeled eyes, club antennae, mouthpart coil and six articulated legs with reduced nymphalid forepair; 3,600 individually rooted setae. 27 rigid bones, demo wings fold upward and return. Not calibrated live flight, wing-flex, walking or contact behavior, compound-eye measurement, scientifically validated microscopic optical geometry or motion capture.

**Measured QA:** 64,760 triangles, 0 nonmanifold edges and material binding failures, 0 metric UV degenerate triangles and 0 degenerate active photo material UV triangles (1,016 degenerate projection UVs on untextured faces only); 375,640 finite UV loops. Pose frames 1/8/16/24/32, max rigid edge drift 0.00000412mm, normalized single-bone assignments. Not a collision-free guarantee for all flight poses.

**Actual isolated native CPU proof:** source RGB sampled once per triangle (not native image atlas), visibly faceted compared to packed Blender texture. Four candidate insect material pages 66–69 replace slots only in an isolated copy (scale field/cuticle/compound eye/setae), assumed normal and roughness, not metrology. Original bank not changed. Native TexMat/Luminar OFF/ON fixture, no production or PS4. Native mesh review uses ×100 geometric scaling solely for camera framing; actual Blender is metre-scale. Blender 960×720 14spp Cycles stills, host lacks denoiser. **HOLD:** unqualified anatomy/optics/flight integration, share-alike separation and visible native faceting. No SOTA claim.

Local sources: https://www.wildlondon.org.uk/nature-reserves/woodberry-wetlands/wildlife and https://www.wildlondon.org.uk/wildlife-explorer/invertebrates/butterflies/peacock

Reproduce by downloading original paired photos from source-pins.json and checking exact hashes. Convert to width2048, strip metadata, name top.png/bottom.png respectively. Blender 4.3.2 background build.py; reopen blend for pose-qa.py and geometry-qa.py. Native probe.cpp builds with pinned headers; texmat-build.py creates isolated optical bank from pinned source; set TEEF_TEXMAT=1, TEEF_TEXMAT_BANK to isolated bank, run probe native.tri with argument0 and1. No background or specimen scale labels mapped.
