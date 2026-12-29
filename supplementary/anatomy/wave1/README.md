# ELBIO — vertebrate interior source visual wave 1

Educational and artistic reference work, not a complete vertebrate anatomy system. No physical attachment mechanics, body-force, injury, targeting or clinical simulation. All acquired source assets stay independent from native gameplay. Nothing has been merged or installed.

## Actual register scope
Current original ELBIO Wave22 ledger: 50 vertebrate taxa across 500 slots. Eight distinct existing HOLD exterior candidates across six species (adult/juvenile moorhen; mallard; European robin; red fox; common toad; two common carp specimens). Zero qualified and zero integrated; 492 planned slots including two reference-only records for feral pigeon and grey squirrel. No planned exterior or reference-only specimen promoted. Register SHA256 26a03123afdf9a54ba85e0abd2683e54cf57df6975e82e2ceee4bacba209a8ed. Complete registered skeletal and muscular interior variants: **0**.

## Red fox standalone layered source art
npbehunin, Fox Anatomy, UVU DGM 2640 Spring 2019, CC BY 4.0, whole-form artist exhibit with explicit Muscle (5,626 triangles), Bone (59,824), Skin (3,196), Eyes (360). Exact source art geometry retained in four separate original exhibit meshes, 69,006 triangles. Existing source pigment maps preserved and authored native abstract Muscle and Bone optical pages independently recovered byte-exact after fresh reopening. Separate organ object in original exhibit excluded from delivered mesh. No measured anatomy, separate named individual bones/muscles, or SOTA claim.

Source https://sketchfab.com/3d-models/fox-anatomy-bc5e3b0399784323a161005c74109578 ; authorized public source snapshot https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-093/bc5e3b0399784323a161005c74109578.glb , SHA256 34a18b955d1eaf791bb1fd6d7e5723a3e8658b93198244961781c4311bcb6bca. Source art positions preserved; no internals transferred onto our fox.

Exact previously delivered RedFox-V2 exterior source in authorised Library ZIP (v0, archive SHA c90a8f4b938a5fefc0359ee3dec737cea6651964769490330f6dcd68480d0f78, member SHA 8d56239fa1102969539dc05eb74d51ca69a885a094597dc5c47f1d55370cb6e8) read via original workflow. Temporary duplicate retired after RAM extraction and exact digest checks; durable Library original unchanged. Actual evaluated visual exterior body (excluding groom) compared with source artist skin using eight external visual art landmarks; proper uniform similarity, leave-one-out validation and 1,024 bidirectional exterior surface samples. All three predeclared visual gates failed: held-out RMS 7.52%, maximum 13.11%, symmetric surface p95 7.22%, normalised by actual target art horizontal length. Different source poses/proportions; not biological measurements. No corrective warping or unsupported fit. Original Teef skin artist Alexei Ostapenko, CC BY 4.0.

## Actual partial osteology
Four individually editable, unregistered, independently tray-scaled real partial source surfaces:
- Red fox cranium and separate mandible, Mammal Research Institute, Polish Academy of Sciences, specimen 171281, CC BY 4.0 DOI https://doi.org/10.48370/OFD/ZCMYV1 . Exact original STL file IDs 13688/13689, MD5 and SHA256 verified, source license terms captured.
- European robin cranium, MRI PAS DK03 (Białowieża 2014), CC BY 4.0, DOI https://doi.org/10.48370/OFD/NZ9SXX , original file 40013 verified MD5/SHA256.
- Mallard cranium, Museu de Ciències Naturals de Barcelona MZB 2002-0844, CC BY 4.0, https://sketchfab.com/3d-models/anas-platyrhynchos-skull-1531e8e551f34de99361807572351589 ; authorized archive https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-126/1531e8e551f34de99361807572351589.glb . Original 32 storage tiles combined before reduction, not anatomical parts.

Across these four: 4,771,975 exact original source triangles, 235,713 compact display triangles. Actual source geometry, not invented bones. Source simplifier errors individually reported; no quantitative claim of full-source surface equivalence. First robin reduction visibly too aggressive; conservative standard source simplifier replaced it (93,717 triangles retained), source tiny/porous scan still visually imperfect and HOLD. Independent tray scale only; no exact anatomical unit, assembled fox jaw or per-specimen exterior placement. Actual abstract Bone cooked page verified byte-exact after fresh open. Proof images use Blender Workbench, not native RUGID lighting or clinical physical material qualification.

## Remaining exact source leads and exclusions
- Common toad: Leavey, Richards, Porro (2024), DOI https://doi.org/10.1111/joa.14122. Author exact-species diceCT segmented pelvis/hindlimb bones and musculature at https://sketchfab.com/3d-models/bufo-bufo-dicect-frog-83d831417db843a1980d13e2f4680ec8 (CC BY 4.0; MorphoSource ark:/87602/m4/604175). Authorized download API returned 401; older public Objaverse archive has no copy; no access-control workaround and no geometry obtained. Partial anatomical region even if acquired.
- Moorhen: adult source cranium NHMUK S-1981-13-35 https://www.phenome10k.org/gallinula-chloropus ; Phenome10k states default NC 4.0 and login required, https://www.phenome10k.org/about/ . Not admitted for commercial-compatible Teef corpus. A broad-search result was actually Porphyrio martinica, rejected. No juvenile donor verified.
- Common carp: https://www.adamsummers.org/scanallfish and OSF ecmz4, all 198 visible child records checked without exact Cyprinus carpio match. Exact MTSU 3D model visibly exterior-only; no skeletal source credit. Not an exhaustive assertion that no data exists.
- Pigeon and grey squirrel: source reference-only, not admitted living exterior masters. No newly invented bone or muscle geometry.
- Additional exact-species source receipts confirmed for The Mammoth Site Fox MSCC084 six named independent bone scans and Barcelona mallard MZB 2002-0844 pelvis, mandible, sternum (same specimen as cranium); any additional delivered partial atlas remains separate and unassembled.

## Reproduction
Linux, Blender 4.3, Python and g++, exact authorized public source inputs pinned in source-receipts.json, official MIT meshoptimizer v0.22 source included (https://github.com/zeux/meshoptimizer/tree/v0.22). Large original bytes in anonymous memory. Actual original abstract optical swatches copied from previous verified visual asset RUGID-Adult-Musculoligament-Layer.blend with exact SHA check in scripts.

    g++ -O2 -std=c++17 simplify.cpp meshoptimizer/simplifier.cpp meshoptimizer/allocator.cpp -o source-simplify
    python acquire.py
    python robin-repair-run.py
    blender -b -t 2 --python-exit-code 3 -P verify-partial.py

Fox source: use authorized Library transfer for exact previous ZIP (paths and digest in recover-fox.py), then python recover-fox.py, python fox-art-run.py, blender -b -t 2 --python-exit-code 3 -P verify-fox-art.py. The recovery code retires only the newly materialized exact temporary duplicate. Adjust paths for your downloaded originals. Source licenses and received source hashes documented. No user-original files changed.
