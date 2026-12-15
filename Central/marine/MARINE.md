# Central Pier 7, Tideway and harbour water

## Headless rebuild on Linux

Use a writable checkout, CPython 3.13, the matching PyPI wheel of Blender bpy 5.2.1, NumPy and Pillow. This pipeline only builds geometry. It never starts a render, fetches data, opens a window or requires a display server.

    python3.13 -m pip install bpy==5.2.1 numpy Pillow
    python3.13 build_marine.py
    python3.13 verify_game.py
    node validate_glb.cjs Marine.glb Marine_web.glb

The last step is optional and requires the Node module `gltf-validator` in this directory or an ancestor. The Blender wheel may require host graphics libraries in a minimal Linux image. Run each builder in its own Python process to isolate Blender state. The main command intentionally constructs a fresh scene. To insert the model into an existing bpy scene without resetting it, call `build_marine.assemble()` once and move only the returned root.

## Files required to rebuild

- `build_marine.py`, `marine_core.py`, `marine_ferry.py`, `marine_pier.py`, `marine_water.py`, `marine_points.py`, `pack_glb.py`.
- `ref/P7.geojson`, `ref/NotoSansCJKhk-Bold.otf`, `ref/OFL.txt`.
- `textures/concrete_floor_01_diff_1k.jpg`, `textures/concrete_floor_01_nor_gl_1k.jpg`, `textures/plastered_wall_02_diff_1k.jpg`, `textures/plastered_wall_02_nor_gl_1k.jpg`.
- Optional tests in `verify_game.py` and `validate_glb.cjs`.

A single copy of the CJK font and its OFL notice can be shared between sibling `marine` and `vendors` folders. You can override the font file with `HKI_CJK_FONT`. If all CJK fonts are absent, the builder uses English labels. The Tideway wood and paint maps are generated during the build.

## Outputs

- `Marine.blend` is the native editable scene. Groups under `Marine` separate the pier, ferry and water. Wave shape keys, mooring hooks, boarding hinges, leaf rotation drivers, cabin seats, framing and hardware are retained.
- `Marine.glb` is a single static marine shot with a reduced water mesh. `Marine_web.glb` is the interactive version. It omits the water, zeros the ferry pose, retains the hinge pivots and starts with all fare gates closed. The browser export uses KHR_mesh_quantization with no Draco or Meshopt dependency.
- `marine_points.json` gives the complete local-space interaction index. `Marine.json` holds the stats. `Marine_web_raw.glb` and `textures/TW_*.png` are internal work files.

## Placement

All source measurements are metres. The local +Y axis points out to sea. The sole root is initially at (0, 0, 0) with zero yaw. For the district assembly, rotate the root −22.578291° around Z and translate to HK1980 easting 834653.67, northing 816465.22, 4.10 mPD minus the district floating origin. The web export is already Y up. Convert a JSON point (x, y, z) to (x, z, −y) exactly once. The near-water patch covers x from −41 to 41, y from −39 to 135 at local z = −2.70. Its perimeter remains flat. Leave that rectangle open in the surrounding water if importing the native surface. The browser should supply its own continuous water.

## Data, art and permissions

© Government of the Hong Kong Special Administrative Region and the relevant organisations. Building data supplied by the Lands Department through the [CSDI Portal](https://portal.csdi.gov.hk/). Intellectual property in the supplied data and in copies of those data belongs to the Government and the relevant organisations. See the [CSDI Terms and Conditions of Use](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC). `ref/P7.geojson` contains an excerpt of the [Building data](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building) via [milleleaf/hk-buildings](https://huggingface.co/datasets/milleleaf/hk-buildings). The footprint and reported elevations inform the base. Detailed proportions, interiors, signage, circulation and boarding machinery are artistic reconstructions for visualisation. They have no survey or navigational use.

The ferry uses an original hull and saloon layout. The [CEDD Port Works Design Manual Part 1, Table 37](https://www.cedd.gov.hk/filemanager/eng/content_89/p1_combined.pdf#page=137) informed nominal 36.3 m length and 8.6 m beam. External reference photos were consulted for appearance only. No full-frame image, sky plate, third-party vessel mesh or operator insignia is embedded.

Poly Haven [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) and [Plastered Wall 02](https://polyhaven.com/a/plastered_wall_02) supply four material maps under [CC0](https://polyhaven.com/license). Other surface maps are generated in the script. [Noto Sans CJK HK Bold](https://github.com/notofonts/noto-cjk/tree/main/Sans/OTF/TraditionalChineseHK) is covered by the SIL Open Font License 1.1. Keep the accompanying `ref/OFL.txt` with the font. Third-party source data and fonts retain their own terms.
