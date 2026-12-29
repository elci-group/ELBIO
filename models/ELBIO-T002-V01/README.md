# ELBIO-T002-V01 — ELBIO-T002-field-maple-winter-scaffold-HOLD.blend

Canonical variant IDs: ELBIO-T002-V01

Exact SHA256: 43343280a24cc3b6877473b8d6702c6fea06b7ab405e4bde51fc9446f4299bfa

Bytes: 19299576

Status: candidate/HOLD; not production-qualified.

Licence and provenance: CC BY-SA 4.0: Weiser et al. 2022 PANGAEA.942856; separately licensed derivative

# ELBIO T002 — field maple, mature winter scaffold (HOLD)
Source specimen AceCam_BR01_P6T5, Bretten, Germany; this is a species-reference individual, **not a surveyed Hackney tree**. Local species occurrence: Hackney Council's 14 April 2023 tree map announcement names field maple as a recently planted species: https://news.hackney.gov.uk/news/new-hackney-tree-map-launched-as-planting-season-finishes

Source data: Weiser, Hannah; Schäfer, Jannika; Winiwarter, Lukas; Krašovec, Nina; Seitz, Christian; Schimka, Marian; Anders, Katharina; Baete, Daria; Braz, Andressa Soarez; Brand, Johannes; Debroize, Denis; Kuss, Paula; Martin, Lioba Lucia; Mayer, Angelo; Schrempp, Torben; Schwarz, Lisa-Maricia; Ulrich, Veit; Fassnacht, Fabian E; Höfle, Bernhard (2022): Terrestrial, UAV-borne, and airborne laser scanning point clouds of central European forest plots, Germany, with extracted individual trees and manual forest inventory measurements [dataset]. PANGAEA, https://doi.org/10.1594/PANGAEA.942856. **CC BY-SA 4.0** https://creativecommons.org/licenses/by-sa/4.0/. Source files and derivative mesh remain under CC BY-SA 4.0; separate archive, no unrestricted proprietary production use. Data paper: https://doi.org/10.5194/essd-14-2989-2022. Metadata and per-file direct links from https://github.com/3dgeo-heidelberg/pytreedb/tree/main/data/geojson.

Four point clouds, 197,741 raw points total, coordinate transformation EPSG:25832 subtract published individual origin, source LAS dimensions intact in raw files. Field DBH 41.5cm, crown diameter 11.1m; ULS leaf-on measured 18.228m and crown diameter 13.585m. December 2019 q3 ULS-off used for geometry; March 2020 q2 ULS-off separate holdout; other two leaf-on references untouched. The stem-only basal filter rejects broad near-ground returns. 66,614/67,807 filtered source points connected to actual voxel graph. Rejected first centroid solution had a 4.04m maximum inferred unsupported chord and 26.8% holdout within .2m surface proxy. Revised solution uses 9,939 actual adjacent-voxel axes (only basal connector inferred) and 1,400 paths, longest .309982m, 79.76% independent holdout within .2m surface proxy, 0.1176m median and 0.2833m p95. Distances are to sampled **axis and inferred radius proxy**, not final mesh ground truth.
Radius allometry is inferred, not measured branch dimensions, and radius continuity at junctions is not a welded volumetric model. Pathwise capped mesh with small constrained smoothing, stable source node IDs, editable material, all 176,188 triangles independently reopened valid, 90,894 vertices; zero pathwise nonmanifold/degenerate/metric UV degenerate/unbound. Four hidden raw scan references retained with maximum float32 rounding <1 micrometre. Native isolated historical RUGID Frame 1280x720 two views, repeat exact: 14,855 / 11,025 optical-delta pixels, 61,654 / 40,787 TexMat samples, true OFF zero. Corrupt bank rejects. No E20, live game, biological growth, foliage, verified woody junction or PS4 qualification. Bark relief is authored proxy, per-face metric coordinates not continuous bark atlas. Model visually plausible at silhouette but still thin/jagged fine crown, bark too dark, root and branch diameters inferred; production and SOTA HOLD.

Reproduce data processing with Python numpy, scipy, laspy, lazrs; run recover_paths.py (uses common initial graph in recover_tree_v1.py); exact current source scans supplied, derive .npy from raw LAZ with published origin; Blender 4.3.2 build_blend.py then audit.py. Native probe uses historical Graham-Mare v2 renderer and known 78-page bank (input pins supplied); no latest title claim. Reference-only original raw point-cloud metadata and all four raw scan files preserved.
