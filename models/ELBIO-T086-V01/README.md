# ELBIO-T086-V01 — ELBIO-T086-V01-Chaser.blend

Canonical variant IDs: ELBIO-T086-V01

Exact SHA256: 9e172a3fea31530a0b7fc9b6973221a6641276cf25d21c42c1efdaaf1ef26c6d

Bytes: 9026354

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Original ELBIO asset or credited derivative; see retained source proof and attribution. No additional license is asserted over unrelated material.

# ELBIO-T086-V01 — Broad-bodied chaser, Libellula depressa adult male, V2 (HOLD)

One adult male visual reconstruction based on an actual documented individual, counted once (not scan, not pose/color variants). Hackney's 2022 Local Nature Recovery Plan records the broad-bodied chaser at the banks and habitats of Stoke Newington reservoirs/Woodberry Wetlands. London Wildlife Trust's London Dragonfly Atlas confirms broad-bodied flattened pale blue male abdomen, yellow lateral spots, dark wing bases. British Dragonfly Society reports adult length 39–48mm. Reconstruction normalized to 44mm body from dorsal source head-to-tail pixels; geometric wingspan 75.839mm, native Blender units meters. Individual was photographed in Oxfordshire, not a mapped living Hackney specimen; no precise local placement.

**Source/rights:** Charles J. Sharp, same live adult male, Wolvercote Lakes, Oxfordshire, 13 June 2021:
- Dorsal (focus-stack of 4 exposures): https://commons.wikimedia.org/wiki/File:Broad-bodied_chaser_(Libellula_depressa)_male_dorsal_side.jpg
- Head-on (focus-stack of 10 exposures): https://commons.wikimedia.org/wiki/File:Broad-bodied_chaser_(Libellula_depressa)_male_head_on.jpg
- CC BY-SA 4.0 International: https://creativecommons.org/licenses/by-sa/4.0/
Both original 4107×2129 photos were obtained lawfully, verified exact file hashes, and inspected. The focus-stack documentation warns of possible perspective/blending discrepancies. Source pixels used only for dorsal body material and actual 2D wing vein extraction, no background image on transparent wings; head-on reference guides shape and droop. Original images and author credit retained in source receipt. Derived model, image-derived art/geometry and previews are offered separately under CC BY-SA4.0. Attribution/license and indication of modifications required; any redistribution of derivative under same or compatible license with no extra restrictions. No photographer endorsement, no license asserted over unrelated RUGID code/banks. Production rights/integration separate.

**Wing method:** manually outline four individually photographed wings and brown basal patches/pterostigmata from the public image; contrast ridges within the four polygons; thin binary mask and extract graph paths. Actual image-derived secondary wing venation, not generic Voronoi cell filler. 5,877 source-derived paths; graph dominant connected fractions 94.6%, 87.8%, 92.3%, 82.6%. Main graph contains actual image-derived bridges where detected; many disconnected fragments remain from reflections, occlusion and thresholding. In particular the right hind wing's underlying twig/reflections constrain exact recovery; this is not scientific wing segmentation. Model curves raised into an inferred 3D cambered transparent shell (22µm nominal closed thickness, not measured); 4 distinct membranes, fine closed tapered/constant vein tubes attached to wing bone, dark basal pigment and pterostigma geometry; edge vein and near-root veins authored from visible motifs. Inferred thickness and optical parameters not field measured. Junction tube caps overlap, not one welded physiological network. Geometry source curve topology is not claimed exact.

**Anatomy:** broad flattened segmented blue male abdomen with ten annuli and dark joint bands, tapered thorax, modeled eye lobes, antennae, mouth/frons, six segmented spiny legs, paired male terminal appendages, 1,300 rooted thoracic setae. Four separately hinged wings, articulated abdominal segments and rigid leg segments; 34-bone rig, illustrative up/down wing phase (not calibrated flight, walking, contact, living behavior). Source-derived dorsal body image packed; new side/ventral material procedural. No texture from unseen body geometry. Compound-eye shape/optical approximations and other proportions remain unvalidated.

**Native:** actual isolated 4K RUGID opaque pass, full visible vein/pigment/body geometry. Clear membrane triangles excluded intentionally from proof since existing CPU fixture doesn't qualify thin membrane transmission; no claim of native transparent membrane, native photoreal or PS4. Photo pixels sampled per opaque triangle rather than full-resolution native texture atlas; native body visibly faceted. Actual Blender transparent render more complete (not production RUGID). 6 role-specific isolated TexMat optical pages 66–71 generated procedurally from assumed material characteristics, kept separate from original bank, no metrology or production mutation. Native proof review reduced from actual 3840×2160 frame. Model and tests HOLD until native membrane transmission, calibrated anatomy, flight behavior, actual individual placement and quality/licence gate.

Local sources:
- https://consultation.hackney.gov.uk/chief-executives/green-infrastructure-strategy/supporting_documents/Local%20Nature%20Recovery%20Plan.pdf
- https://www.wildlondon.org.uk/sites/default/files/2020-06/Dragonfly%20Atlas%20-%20for%20web.pdf
- https://british-dragonflies.org.uk/species/broad-bodied-chaser/

Reproduction: download both exact original photos from source-pins; check digest, run trace.py from parent source directory with dorsal.jpg at exact source bytes; convert dorsal.jpg to width2048px, strip metadata, name dorsal-body-source.png. Use trace.json and packed image as inputs to Blender4.3.2 build.py (V2); reopen blend with reopen-qa.py. Native source proof uses pinned render.hpp, texmat.hpp and included native headers; texmat-build.py copies and replaces selected pages only to isolated bank; compile probe-hd.cpp with include paths and set TEEF_TEXMAT=1, TEEF_TEXMAT_BANK to isolated bank for probe native.tri 0 and 1. No original production assets modified.

V2 reopened geometry proof: 74 mesh objects, 34 bones, 207,488 triangles, 812,904 finite UV loops. Zero unbound TexMat faces, nonmanifold edges, degenerate metric or active-photo UVs. Wingspan 75.8391954mm; four separate 22µm closed membrane shells. Frames1/8/16/24 checked with maximum rigid-edge delta 0.0000061808mm. Actual isolated UHD opaque renderer results: dorsal visible402728, changed274408, samples544558; oblique visible279036, changed190162, samples586120. Physical Blender renders inspected dorsal, oblique and front; improvements include readable photo-derived microvenation and clearer membrane, but some base patches appear geometrically angular, eye/body/leg proportions remain idealized, and transmission is not qualified in native. HOLD.
