# ELBIO-T047-V01 — ELBIO-T047-V01-Robin.blend

Canonical variant IDs: ELBIO-T047-V01

Exact SHA256: e89ab8910cb43e6149979dc90d3db61be0624f84d5d9b28c02569c31d5904b2f

Bytes: 6463662

Status: candidate/HOLD; not production-qualified.

Licence and provenance: SDPM Esare, High-Per Realistic Europen Robin, CC BY 4.0; exact public Objaverse snapshot, changes documented.

# ELBIO Wave 10 — T047 V01 European robin (Erithacus rubecula)

One distinct adult-form physical art candidate. **HOLD** for SOTA, anatomical layering, animation, collision, lifecycle, live Teef or RUGID production. Not a scan of a living individual. No change to original project, assets or population state.

Original model: *High-Per Realistic Europen Robin* by [SDPM Esare](https://sketchfab.com/sdpm), [source](https://sketchfab.com/3d-models/high-per-realistic-europen-robin-49bf02ce59e04bfa858b56502b8a05a1), embedded CC-BY-4.0 license (https://creativecommons.org/licenses/by/4.0/). The exact public [AllenAI Objaverse GLB](https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-155/49bf02ce59e04bfa858b56502b8a05a1.glb) is included unchanged. No access-control workaround, no purchase. Artist attribution and license apply to redistributed art and our edited art variant; engine code/bank separately owned. Changes: object transform to metre-scale, 14cm along horizontal beak-to-tail axis (species nominal not measured individual), origin and canonical orientation, hide original separate stage plane, two isolated semantic TexMat art proxy pages and metric projected UV, source educational/native optical export. Original mesh, packed UV/albedo data and local normals independently compared after reopening model: exact. No rig in source.

London Wildlife Trust identifies adult robin by red/orange breast, upper body brown and pale belly; species length approximately 14cm, wingspan 21cm, mass18g. https://www.wildlondon.org.uk/wildlife-explorer/birds/thrushes-chats-flycatchers-starling-dipper-and-wren/robin . The source three-angle Blender review shows an anatomically complete posed adult with two separate feet, layered folded wings, tail, eyes and beak; no flat mount or ornament base, but grayish upper plumage and dark belly do not perfectly match real adult brown/pale contrast. Keep original pigment rather than guessing colour. Source mesh comprises 18759 vertices, 32700 nondegenerate triangles, 4346 open UV/surface edges, no >2-face edges. No claim of watertight volume or simulated organs. Ground contact and morphology need rigging and further verification.

Native optics: actual unchanged historical RUGID Frame with Luminar flag A/B and isolated bank pages77/80. Preserve all source mesh surface geometry; four planar render tessellations per source triangle (130800) sample the original 1024-square source RGB per vertex through original UV and original source corner normals; native TexMat independently samples two roughness/relief proxy pages. Lower-foot assignment is positional heuristic (2.1cm cutoff), not measured anatomy or physical skin segmentation. Art approximation, not calibrated material or full source atlas per-pixel rendering. Final native images show full body, softer plumage than source. Original donor and model SHA in build-qa.json. Existing production bank untouched; isolated bank reproduced by cook-optics.py. Raw PPM repeats exact for both views.

Reproduce using Blender4.3.2 Python NumPy + existing frozen engine header/bank:
  blender -b -t 2 --disable-autoexec --python-exit-code 3 --python inspect.py
  python3 cook-optics.py
  blender -b -t 2 --disable-autoexec --python-exit-code 3 --python build.py
  blender -b -t 2 --disable-autoexec --python-exit-code 3 --python audit.py
  g++ -std=gnu++17 -O2 -pthread -ffunction-sections -fdata-sections -Wl,--gc-sections -I /tmp/bmw-e82-1531/old/native-overlay probe.cpp -lz -o probe
  TEEF_TEXMAT=1 TEEF_TEXMAT_BANK="$PWD/robin-isolated-texmat.bin" ./probe native.tri 0
  TEEF_TEXMAT=1 TEEF_TEXMAT_BANK="$PWD/robin-isolated-texmat.bin" ./probe native.tri 1
Raw large triangle stream/PPMs regenerated from source; not included in archive. No physical PS4, live game installation, movement, or species identity observation.
