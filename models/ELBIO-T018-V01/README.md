# ELBIO-T018-V01 — ELBIO-T018-V01.blend

Canonical variant ID: ELBIO-T018-V01

Exact SHA-256: e7780b7f49647550f2758dde0e10ac76ddb55b0832846ae4ca06e3a23eddab5f

Bytes: 6623428

Status: candidate/HOLD; not production-qualified.

Licence and provenance: ELBIO original master; separately attributed oliveoligarchy CC BY 2.0 and Dmitriy Bochkov CC BY 4.0 reference photographs; no baked photographic pixels

# ELBIO T018–V01 | Red fescue | Wave30
Editable, original Blender 4.3 metric authoring master for Festuca rubra L., not a surveyed individual or a production-qualified asset. LWT Woodberry Wetlands and Newham SINC M109 confirm local common-name occurrence. Kew accepts the species. No subspecies assumed. See sources.md and PHOTO-ATTRIBUTION.md.

The plant has 27 individually shaped tillers, seven fertile and twenty vegetative, 101 narrow filiform folded blades, 101 tubular basal sheath walls and true hollow interiors with short membranous ligules, seven open branched panicles, 121 spikelets, 242 unequal glumes, 550 individually modeled florets with separate lemma/palea surfaces, and 550 short projecting awns. Geometry is authored from published dimensions, not a scan. It is distinct from ryegrass: open panicle branches, paired unequal glumes and awned florets, angular filiform folded sections instead of flat wide blades.

Independent fresh Blender reopen: 6 editable mesh groups, 329,440 finite nondegenerate triangles, 2,544 closed consistently wound positive-volume components. UV coordinates are metric; 2,218 nominal/reopened measurement checks; 101 actual blade ring widths and centreline path lengths measured after reopening. 101 tubular sheath walls independently verified genus one (hollow), 101 ligule components genus zero. Root systems, rhizome form, interior tissue histology and floral anthers are omitted.

Seven role-specific isolated RUGID TexMat proxy pages 71–77. Authored periodic striae/normal slope, roughness and AO, not measured histological layers/BRDF or transmission. Previous 71 native bank pages remain byte-identical. Seven pages stored in fescue-roles71-77.rgba8 (64×64×4 B each). Historical RUGID native CPU 1280×720 matched actual mesh: whole/macro 25,761/90,037 TexMat writes and 7,714/36,527 changed RGB pixels when enabling Luminar. Previous bank versus revised bank both on: 11,176/43,128 changed pixels. OFF, depth, and repeated run raw image hashes exact; corrupt bank rejected. All seven new organ roles sampled in whole view. This is an isolated native fixture proof, not whole-title, PS4 or GPU qualification.

## Reproduce
Use pinned historical SOL base/host (host-pins.sha256), Blender 4.3, Python NumPy/Pillow and C++17 with zlib. Place separately supplied original .blend alongside scripts and material data. 
- Optional original rebuild: blender -b -t 2 -P build.py (regenerated serialization may differ).
- Fresh reopen topology/UV audit: blender -b ELBIO-T018-V01.blend -t 2 -P verify_master.py -- component-audit.json ELBIO-T018-V01
- Native proof: SOL_ROOT=/path/to/pinned/host python run-native.py (reopened native stream via memfd)
- Metrics: blender -b -t 2 -P metrics.py
- Studio previews: blender -b -t 3 -P studio.py ; python review.py
No proprietary photos embedded in the master. Attributed photos are separate third-party licensed work.

## HOLD
Observed actual studio review, native render and three actual licensed images. Field reference a denser mature stand with contracted ear clusters; authored tuft is sparser and has broader open branching, which is allowed in the species but not validated against an exact local specimen. Compared with field photography, the basal mesh lacks fibrous debris and volume, leaf/stalk subpixel aliasing is conspicuous, short awns and valve seams still read too uniformly, macro tissue optics remain uncalibrated. No root/rhizome simulation, dynamic contact, wind, lifecycle, LOD, native placement, title runtime or PS4 test. Do not label SOTA.
