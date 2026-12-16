# 逆潮　/　2077　　資料與署名　v2.0

[城市圖冊](../HK2077_Atlas_v2.0.md)　·　[本版數據記錄](../Records/HK2077_Scene_v2.0.json)　·　[項目原始署名](../../SOURCES.md)

## 地圖與標高

**現況資料。** © Government of the Hong Kong Special Administrative Region and the relevant organisations. Data supplied by the Lands Department through the [CSDI Portal](https://portal.csdi.gov.hk/). The Government and the relevant organisations retain intellectual property rights in the supplied data and copies. [Terms and Conditions of Use](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC).

香港特別行政區政府及有關機構保留源數據及其副本的知識產權。項目對數據做了篩選、裁切、重投影、局部重建和藝術化處理。引述本作品時請保留上列來源、條款和下列分項署名。

| 部分 | 來源 | 場景中的處理 |
| --- | --- | --- |
| 建築佔地、底頂標高 | 地政總署 [Building](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-landsd-building)，經 [milleleaf 轉換資料](https://huggingface.co/datasets/milleleaf/hk-buildings) | 每個建築分體保留完整 CSUID。底部和頂部以絕對標高記錄，兩者的差值另列。 |
| 測繪實體 | 地政總署 [三維可視化地圖，無紋理模型](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-visualisation-map-non-textured-models) | 依輪廓、原始圖幅和標高校核，選定網格保存在 [截取資料](HK2077_Sections_v2.0.dat.gz) 內。材質、分縫、凸窗、通道開口及室內含設計推斷。 |
| 內區地形 | 地政總署 [數碼地形模型](https://www.landsd.gov.hk/sc/spatial-data/open-data/kf_dtm.html)，沿用 [Central 地理資料](../../Central/city/geo) | 以五米格網取地面參考，在港灣和重建地塊整理高差。格網間距與模型精度分開看待。 |
| 道路、步道、海岸 | [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[Geofabrik 香港提取](https://download.geofabrik.de/asia/china/hong-kong.html)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | [道路資料](../../Source/HK1980/Streets_OSM_v1.0.geojson) 和項目地理底圖。2077 交通線、改道和高空樞紐是原創設計。 |
| 外圍輪廓 | [milleleaf / hk-buildings 的固定版本](https://huggingface.co/datasets/milleleaf/hk-buildings/tree/b3dadf06b8336cbf71b001456f8aef92b0a32ac6) | [遠景分體](HK2077_OuterBlocks_v2.0.json.gz) 用於天際線和遮擋，未逐戶重建。 |
| 遠山 | [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) · [完整上游署名](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) | 36 塊 Terrarium 地形，經變換及抽樣形成 [外圍地形](HK2077_Horizon_v2.0.npz)。SRTM and GMTED2010 data courtesy of the U.S. Geological Survey. ETOPO1 data courtesy of NOAA. 遠山與海床只供構圖。 |

場景平面採 HK1980 Grid（EPSG:2326）。局部 X 向東，Y 向北，原點 E 834450、N 816250。Z 以米表示，現況標高使用香港主水平基準 mPD。模擬海面以 Z=0 為建模參考，潮位、海床、港底隧道及起伏水面為創作設定，未作水文推算。外圍高程未逐點聯測香港垂直基準。

## 建築與交通設計依據

- 西九龍以 [KPF 的 ICC 設計](https://www.archdaily.com/250681/international-commerce-centre-kpf)、[立面與大堂資料](https://www.building.com.hk/feature/2011_0517icc.pdf)、[M+ 建築資料](https://www.mplus.org.hk/en/the-building/facts-stats/) 及 [香港故宮建築介紹](https://www.hkpm.org.hk/en/about/the-building) 校對外形和分節。新平台、索塔及空港是原創設定。
- 港島參照 [國際金融中心設計方](https://pcparch.com/work/ifc-hong-kong)、[中銀大廈](https://www.bochk.com/en/aboutus/corpprofile/boctower.html)、[滙豐大廈結構介紹](https://www.arup.com/globalassets/downloads/arup-journal/the-arup-journal-1985-issue-4.pdf) 及 [舊立法會大樓文物影響評估](https://www.amo.gov.hk/filemanager/amo/common/form/HIA_report_Former_LegCo_Bldg.pdf)。擬建的中環換乘系統、纜車和皇后像廣場站屬虛構。
- 紅的士參考 [Toyota 車系史](https://www.toyota.co.jp/jpn/company/history/75years/vehicle_lineage/car/id60005626/index.html) 與 [Ominae 的車輛照片](https://commons.wikimedia.org/wiki/File:Toyota_Crown_Comfort_Red_Taxi_Front_Rear.jpg)。外形、車牌、座椅和燈組以幾何製作。參考照片未用作貼圖。
- 字形採用 [Noto Sans CJK](https://github.com/notofonts/noto-cjk)，依 [SIL Open Font License 1.1](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE) 在構建時將字形轉成輪廓。模型未附字體檔。圖冊使用 Noto Sans CJK 和 DejaVu Sans。

## 來源核查

[建築索引](../Records/HK2077_Survey_v2.0.csv) 列出分體的登記編號、分體高度、查找名稱及補建類型。[改建清單](../Records/HK2077_Replanning_v2.0.csv) 單列重劃佔地和局部裁切。[場景記錄](../Records/HK2077_Scene_v2.0.json) 的 `build.source_sha256` 提供三份源資料的校驗值。

建築、運輸公司及品牌均未為此設計背書。就現況資料保留各自的使用條款。2077 的工程尺寸、交通安排和室內只用於虛構城市視覺開發，不能用作施工、測量或導航。
