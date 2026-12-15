# 中環 · 量測底圖 v1.0

香港 1980 方格網 EPSG:2326。原點為東 834450 米、北 816250 米。局部 X 朝東、Y 朝北，Z 為香港主水平基準以上米數。1 個 Blender 單位表示 1 米。三維資料用於遊戲美術與空間研究，不作導航、工程或測量依據。

### 地形、建築、分體

© Government of the Hong Kong Special Administrative Region and the relevant organisations. Data supplied by the Lands Department through the [CSDI Portal](https://portal.csdi.gov.hk/). The Government and the relevant organisations own intellectual property rights in the Data and in all copies thereof. [Terms and Conditions of Use](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC).

- [Building](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building) via [milleleaf/hk-buildings](https://huggingface.co/datasets/milleleaf/hk-buildings). `geo/build.json.gz` retains the measured base and top fields of the selected parts. There are 7,949 parts, including 1,108 that intersect the Central core. A part is not necessarily a whole building. Tower elevation is not added to its podium a second time. The 14 marked IDs are in `geo/anchors.json.gz`.
- [Digital Terrain Model](https://www.landsd.gov.hk/en/spatial-data/open-data/kf_dtm.html). `geo/elevation.npz` stores a clipped grid. The sample interval is 5 metres. Horizontal georeferencing and vertical datum are independent.
- The detailed window rhythms, roof machinery, ground surfaces, interiors and activity markers are artistic work. The dock, lobby and public walkways are adapted for movement. They are not a representation of restricted areas or a current floor plan.

### 道路與岸線

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Geofabrik Hong Kong](https://download.geofabrik.de/asia/china/hong-kong.html). The separate derived geographic databases `geo/routes.json.gz` and `geo/coast.json.gz` are provided under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). They retain vector geometry in local metre coordinates. Selected way tags and IDs are included in the road file. Adjacent sections are clipped and simplified. The artistic presentation does not modify the license of the data. See also [project source notes](../../SOURCES.md).

### 中環地標測繪網格

The 20 selected meshes are derived from the Hong Kong Lands Department [3D Mapping programme](https://www.landsd.gov.hk/en/survey-mapping/mapping/3d-mapping.html) through the [CSDI 3D Map](https://portal.csdi.gov.hk/csdi-webpage/dataset/landsd_rcd_1671676915450_88604), individual GLTF models in sheets 11-SW-8B, 11-SW-8D and 11-SW-9A. Rights in the original data and in all copies belong to the Government of the Hong Kong Special Administrative Region and relevant organisations, as specified above. The derived geometry is simplified for use in an interactive scene. The source tiles, original building IDs, counts and layer keys are in `geo/features_v1.0.json`. Photography and surface imagery are excluded.

In the accompanying ZIP each .mm.gz stream, decompressed, contains signed little-endian int32 values. Two counts V and F precede V vertex triples in local millimetres, F zero-based triangle triples and F original primitive group indices. The GLTF parent transform has been applied, Y up remapped to Z up, vertices quantised to 1 mm and coincident positions welded. The encoding resolution makes no claim of millimetric survey accuracy. The metre coordinates in the viewer are obtained with `src/survey3d.py`. The mapped roof detail can sit above the part top field. It is never added as an extra tower height.
