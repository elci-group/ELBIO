# ELBIO-T032-V02 — ELBIO-T032-V02-Juvenile-Moorhen-final.blend

Canonical variant IDs: ELBIO-T032-V02

Exact SHA256: 6dce11788da7cbbbd77e193da250f1c78272e030a47298fa63b94714dfcc5208

Bytes: 3046184

Status: candidate/HOLD; not production-qualified.

Licence and provenance: Art and derivatives CC BY-SA 4.0; source photograph Francis C. Franklin, Young moorhen, 21 Sep 2014; source/atlas changes in archive

# ELBIO-T032-V02 — common moorhen juvenile / independently authored creature candidate

**Status: physical candidate, visual and runtime admission HOLD.** This is one distinct juvenile stage, not a re-colour, scale-only variant, LOD counted as new fauna, or duplicate of the existing adult V01. The source bird pose and biological measurements are separately evidenced. No life-stage transition, live observed individual, natural locomotion, verified full bird flight anatomy, source-capture physical optical calibration, production installation, or PS4 qualification is claimed. Future age migration must preserve persistent individual state and must not reset an adult to a juvenile as a side effect.

## Evidence and art decisions

Live source juvenile photograph: Francis C. Franklin, "Young moorhen", 2014, CC BY-SA 4.0 (attribution, changes and exact source in LICENSE-ATTRIBUTION.md). Original Feather photo pixels were conservatively masked; side projection combined with mirrored far-side and source-feather-only upper/lower patches. This is the author's living UK juvenile reference, not the actual measured specimen below and not an identified East London individual. Side profile shape is traced from photo, with width and concealed depth an authored inference. The body is a smooth closed loft, folded wing tracts are separate smooth closed meshes, individual tail/undertail vanes and folded tail bundle, separate upper/lower keratin bill, nostril/eye meshes, and long scuted toes with actual editable articulation. Some seams and oversmooth feather volumes remain; visual quality is visibly improved but HOLD. The recorded pose is a constrained head raise/tail flick only.

Exact documented reference UAM27369, a genetically identified juvenile male published by Withrow & Schwitters, is a distinct specimen from a non-local population. Documented wing chord 169mm, tail 62mm, tarsus 50.1mm, naris-to-tip 14.5mm, bill height 8.8mm, width 5.2mm, mass 269g. Authoring uses nominal relative anchors, not generated measured volumetric anatomy. Reopened bone lengths both tarsi 50.100mm, both wrist-to-tip anchors 169.000mm, tail bone 62.000mm; modeled naris-tip chord 15.243mm is 0.743mm larger than source value. Rest overall dimensions approximately 303.925 × 122.823 × 169.227mm. Feet rest 0.652mm above preview plane; it's not a verified toe-pad contact solution. Brown/olive upper, grey-brown lower, pale chin, dull greenish bill, brown iris, no adult bright red leg band, narrow feather motifs and retained dark flight/tail edges are age-informed. Actual guide page observations are factual only, not redistributed.

## Reopened Blender master

* SHA-256 6dce11788da7cbbbd77e193da250f1c78272e030a47298fa63b94714dfcc5208
* 52 mesh parts, 53,468 vertices, 54,268 faces, 106,728 triangulated faces.
* Eight TexMat material roles/pages 77–84, every face bound, page digests checked; zero degenerate source triangle geometry, zero degenerate metric UV, zero non-normalized weight vertices, zero nonmanifold edges in individual closed parts. This is **not** a seamless unified watertight creature; intentional overlaps remain at body, wave feathers, lids and attachment roots.
* 32 rig bone semantic names and parent hierarchy exactly match the reopened adult; age-specific positions and lengths independently authored, not forced to adult lengths.
* Actual evaluated standing frames 1,12,24,36 finite; frame12 head centre raised 12.960mm, tail maximum changed 5.998mm. Stationary foot drift about 8.2nm; all four selected cross-limb, foot-wing, foot-tail and eyes-bill overlap checks zero in all tested frames. Intentional nested attachment overlap not tested by those samples. Edge deformation ratios at frame12 range .889..1.225 (p1 .969, p99 1.073). Frame36 returns within 16nm to rest geometry. No locomotion/swimming phenotype test, gait, adult transition or feather flex solver qualified.

## Actual isolated historical native proof

Native renderer proof is the historical actual RUGID/TEEF CPU pipeline, with Luminar off/on on exact exported posed geometry. Blender's packed photo atlas is not a runtime native sampled texture; per-triangle centroid photo tints are used to preserve source-derived pigmentation. Normal, roughness and AO pages are synthetic art proxies, not measured micro-optics. No calibrated transmission, scattering or live skinning; the native mesh stream is exported at two poses. No collision beyond the selected mesh checks is asserted. Do not use the isolated proof bank as production material page assignment.

* Native 106,728 triangles per pose; role/base RGB/UV ordered exact and 153,648 triangle vertex incidences change by >1µm between poses, max 20.524mm.
* Native image 960×540; rest 41,187 visible pixels, 36,585 differ with Luminar, 96,683 optical samples; raised pose 41,693 visible, 36,918 change, 98,454 samples. Luminar off uses zero TexMat optical samples. Native raw RGB files are byte-identical on rerun for both on and off states of both poses.
* Native independent material bank check: 518 preserved prior page/mips, 32,768 exact new base texels, 29,624 independent UV location checks; deliberately CRC-corrupted bank rejected. Prior original bank retained exact B17A... as manifest. Neither map nor previous animal source was mutated.

## Files and reproducibility

Open `ELBIO-T032-V02-Juvenile-Moorhen-final.blend` in Blender 4.3.2; collection FAUNA holds editable assets, separate studio collection only preview setup. Source script stages profile.py / bake_textures.py / build_juvenile.py / refine_juvenile.py author the model; ready-to-use master and packed textures supplied. The initial version used a previous atlas revision; old atlas preserved with suffix v1, final atlas exact. The supplied processed tarsus derivative is a manually de-highlighted/recoloured crop, not measured physical texture. Source build recipes and raw photo are supplied for inspectable origin; regenerated Blender container byte stream may differ. The exact delivered master is the pinned authority.

Blender reopened audit commands: `blender -b ELBIO-T032-V02-Juvenile-Moorhen-final.blend -t 3 -P audit_native_juvenile.py` and `python verify-streams.py`. Raw native streams supplied losslessly. Proof depends on previous user-owned pinned BMW candidate 02 historical native-overlay headers and original vehicle-texmat.bin; hashes in native-source-pins.sha256. From extracted directory set `NATIVE_OVERLAY` to exact prior folder. Build `g++ -std=gnu++17 -O2 -pthread -ffunction-sections -fdata-sections -Wl,--gc-sections -I "$NATIVE_OVERLAY" juvenile-native-probe.cpp -lz -o juvenile-native-probe`. Run with `TEEF_TEXMAT=1 TEEF_TEXMAT_BANK="$PWD/juvenile-isolated-texmat.bin" ./juvenile-native-probe juvenile-pose-1.tri` and pose12. `g++ -std=c++17 -O2 -I "$NATIVE_OVERLAY" bank-check.cpp -lz -o juvenile-bank-check` verifies prior and isolated native bank, CRC negative. Isolated negative bank is reproducible by flipping one byte: supplied cook-juvenile.py. No prior native engine headers duplicated in this art package.

See LICENSE-ATTRIBUTION.md, photoatlas-provenance.json, juvenile-final-audit.json, independent stream proof, native check logs, SHA256SUMS and source images. Credited previews explicitly identify Franklin CC BY-SA derivative and HOLD.


# ELBIO-T032-V02: Common Moorhen juvenile — source and derivative licence

## Asset and supplied derivative imagery
The independently authored Blender model, its texture derivatives, media previews, and exported art geometry are shared under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**. The texture derivative licence follows its source. Licence text and conditions: https://creativecommons.org/licenses/by-sa/4.0/.

Source photograph: **Francis C. Franklin, "Young moorhen", 21 September 2014**, taken at Martin Mere Wetland Centre, UK. Original photograph licensed CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Young_moorhen.jpg. Original author, licence and link preserved here, in the Blender SOURCE AND LICENCE text, on the credited previews, and adjacent source provenance JSON. Original supplied source SHA-256: 0e3a5fbec05dd2a8254e562359850582ec55080b9141c886b11643c73c6b00a0. Modifications: individually authored photoprojection onto modeled silhouette, masked source/background, mirrored far-side feather atlas, eye replacement/inpainting, hidden-surface patch interpolation, side texture mapping, leg scute crops and local de-highlighting, separate geometry and studio render. No endorsement by source photographers is implied. The bird is not a scan, and copied source lighting is not a physically measured spectral albedo.

Visual references only, no reference pixels copied into the model:
* Charles J. Sharp, "Common Moorhen (Gallinula chloropus) juvenile", 2014, CC BY-SA 3.0: https://commons.wikimedia.org/wiki/File:Common_Moorhen_(Gallinula_chloropus)_juvenile.jpg .
* Luiz Lapa, "Galinha-d'água, juvenil, Common Moorhen, juvenile", 2023, CC BY 2.0: https://commons.wikimedia.org/wiki/File:Galinha-d%27%C3%A1gua,_juvenil,_Common_Moorhen,_juvenile_(53423720192).jpg .
* Javier Blasco-Zumeta and Gerd-Michael Heinze, Aranzadi juvenile/ageing guide, factual observations only: https://blascozumeta.com/specie_files/04240_ENG_Gallinula_chloropus_aranzadi.pdf .
* Withrow and Schwitters, Western Birds, UAM 27369 juvenile male biometrics: https://journal.westernfieldornithologists.org/index.php/westernbirds/article/view/1699 .
* London Wildlife Trust local species occurrence: https://www.wildlondon.org.uk/spotter-sheet-hackney-wick-walthamstow-wetlands .

Historical TEEF engine headers and base bank are user-owned prior artifacts, not relicensed by this derivative art package. Proof bank is a private isolated test copy preserving prior 77 pages; only the eight newly authored test pages have this asset's art licence. No code/third-party reference licence is changed.


{
  "photo_source": "Franklin-juvenile-2014.jpg",
  "source_sha256": "0e3a5fbec05dd2a8254e562359850582ec55080b9141c886b11643c73c6b00a0",
  "licence": "CC BY-SA 4.0",
  "author": "Francis C. Franklin",
  "source_url": "https://commons.wikimedia.org/wiki/File:Young_moorhen.jpg",
  "source_pixels": [
    3470,
    2313
  ],
  "mapping": "source observed side projected onto authored body cross-sections; mirrored opposite side; nearest inpaint mask replacement for outside and actual eye, not calibrated albedo or a scan",
  "body_atlas_dimensions": [
    2048,
    1024
  ],
  "profile_inspection_px": 1300,
  "source_mask_polygon": [
    [
      147,
      343
    ],
    [
      168,
      323
    ],
    [
      204,
      302
    ],
    [
      252,
      282
    ],
    [
      320,
      254
    ],
    [
      400,
      233
    ],
    [
      486,
      220
    ],
    [
      560,
      219
    ],
    [
      625,
      226
    ],
    [
      686,
      249
    ],
    [
      736,
      287
    ],
    [
      768,
      323
    ],
    [
      780,
      331
    ],
    [
      795,
      327
    ],
    [
      814,
      314
    ],
    [
      834,
      296
    ],
    [
      853,
      278
    ],
    [
      879,
      263
    ],
    [
      896,
      263
    ],
    [
      918,
      269
    ],
    [
      937,
      281
    ],
    [
      955,
      301
    ],
    [
      968,
      325
    ],
    [
      977,
      342
    ],
    [
      974,
      359
    ],
    [
      965,
      370
    ],
    [
      950,
      375
    ],
    [
      925,
      380
    ],
    [
      901,
      383
    ],
    [
      878,
      390
    ],
    [
      855,
      407
    ],
    [
      834,
      432
    ],
    [
      812,
      456
    ],
    [
      788,
      482
    ],
    [
      770,
      505
    ],
    [
      737,
      518
    ],
    [
      687,
      529
    ],
    [
      624,
      539
    ],
    [
      560,
      547
    ],
    [
      485,
      550
    ],
    [
      401,
      528
    ],
    [
      320,
      499
    ],
    [
      258,
      466
    ],
    [
      207,
      431
    ],
    [
      178,
      405
    ],
    [
      154,
      382
    ]
  ],
  "source_crops_inspection_px": {
    "flight": [
      318,
      330,
      414,
      390
    ],
    "undertail": [
      161,
      345,
      217,
      358
    ],
    "tarsus": [
      477,
      599,
      493,
      651
    ]
  }
}