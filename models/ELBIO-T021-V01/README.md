# ELBIO-T021-V01 — ELBIO-T021-V01.blend

Canonical variant ID: ELBIO-T021-V01

Exact SHA-256: 2062093f9421c6985027cab82395f69437ae74eab538d5a24b6ee5aa3701c0be

Bytes: 3547990

Status: candidate/HOLD; not production-qualified.

Licence and provenance: ELBIO original master; separate attributed Harry Rose CC BY 2.0 reference photographs, no pixels baked

# ELBIO • T021–V01 / Perennial ryegrass / Wave 29
Editable metric Blender 4.3.2 authoring candidate, not production-qualified. Represents the above-ground vegetative and flowering architecture of an **unmown** grass tuft. A cut sports-pitch lawn does not look like this. Confirmed taxon evidence and photo licensing are in sources.md and PHOTO-ATTRIBUTION.md. No photographed geometry or textures, no new regional or placement claims.

The asset has nine independently shaped tiller axes. Three carry single, unbranched and gently curved spikes of 115–147 mm. 59 alternate, edge-on spikelets contain 468 awnless floret proxies, each with its own lemma and palea; there are 62 glumes because only terminal spikelets bear a second. Each of 27 blades has a ridged upper face and glossier underside, attached to a split sheath, short ligule and pair of shaped auricles. Constructed species geometry, not scaled wall barley. Five editable meshes group 1,204 individually selectable manifold components. Internal flower organs, roots, calibrated layer thicknesses and histology are not represented.

Independent Blender reopen verified 183,248 finite positive-area triangles with nonzero metric UVs. Every component individually closed, consistently oriented with positive volume. Measured glumes span 6.90–7.94 mm along principal axes; 936 lemma/palea parts span 3.80–5.77 mm. The lowest final vertex is 0.121 mm above the growth plane after correcting drooping leaf tips; tallest point 464 mm. See metrics.json, component-audit.json and organ-manifest.json for separate measured and nominal dimensions; mesh PCA spans on bent leaves are **not** surface lengths/widths.

Seven isolated TexMat optical pages 71–77: stem/axes, adaxial blade, glossy abaxial blade, sheaths, floral valves, glumes, pale collars. Procedural surface-relief slope x/y, roughness and AO, not measured BRDF or calibrated biological layering. These are isolated host test slots, not project-wide allocations. The 71 prior pages are exactly unchanged in the pinned base bank. 'ryegrass-roles71-77.rgba8' contains precisely the seven new pages (64×64×4 B each, ascending slot order).

Native historical RUGID CPU renderer, 1280×720, two repeat pairs; fresh master exported by audit.py. Matched-geometry OFF/ON: 7,818/40,504 changed RGB pixels whole/detail; 16,767/95,443 TexMat writes. Whole view exercised every organ role. Both depths matched exactly; disabled reads zero; corrupt test bank rejected. Against original bank with path ON: 9,156/48,715 changed whole/detail RGB pixels; OFF identical in both. Vertex lighting is controlled fixture illumination, not live Teef, measured optical transport or PS4 performance.

## Reproduce
Pinned historical SOL host and native bank needed (host-pins.sha256). Blender, Python/Pillow/NumPy and C++17/zlib. In a disposable directory beside the separately supplied master:
1. Optional rebuild from authored geometry: blender -b -P build.py (a regenerated .blend need not have identical binary serialization).
2. SOL_ROOT=/path/to/pinned/host python run-native.py — the fresh Blender triangle stream is held in memory.
3. blender -b ELBIO-T021-V01.blend -P verify_master.py -- component-audit.json ELBIO-T021-V01
4. blender -b ELBIO-T021-V01.blend -P metrics.py
5. blender -b -P studio.py ; python review.py

## Visual/production HOLD
Thin, edge-on, alternating ears are recognisable, unlike the prior long-awned grass. In macro the green valves look too uniform: brighter semi-translucent tissue inside the open reference florets and nuanced asymmetry are missing. The vegetative base is sparse; grassland density, wind, collision, roots, regrowth after mowing, production LOD, native scene integration and console runtime remain untested. No photorealism/SOTA claim.
