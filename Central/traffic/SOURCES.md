# 逆潮 · 中環交通資產

每個原型有一套單獨的 Blender Scene 與同名 TR_ 集合。全部為自建幾何、程序材質與字形輪廓。沒有拼貼實拍照片、遊戲模型、品牌標誌或連線素材。

## 尺度與來源

- [Alexander Dennis 香港版 Enviro500 規格](https://www.alexander-dennis.com/site-content/uploads/2023/06/Enviro500-Hong-Kong-2023-07.pdf) 用於車長、車寬、車頂、輪距鏈與輪胎。三軸取 2.4 + 5.6 + 1.5 + 2.5 m，車高 4.4 m，車身寬 2.55 m。對外尺寸含鏡架、牌照托及車燈。
- [城巴 722 中環碼頭路線記錄](https://www.citybus.com.hk/tc/uploadedPressRelease/6106_NWFB722_chi.pdf) 用於點陣目的地。本作塗裝、車牌與座位分佈為美術設計。
- [H200 系列原廠維修資料轉載](https://www.jdmfsm.info/Auto/Japan/Toyota/Hiace/H200%20Hiace%20%282004-%29/2014-2019%20Hiace%20TRH20%20TRH21%20TRH22%20KDH20%20KDH21%20KDH22%20Service%20Manual%20General%20%28RM26T6E%29/rm26t6e/ncf/pdf/nm04z4e/m_01_0072.pdf) 用於短軸車體比例和軸位。前懸 1.05 m，後懸 1.075 m，軸距 2.57 m。
- [香港運輸署 TPDM 卷三](https://www.td.gov.hk/filemanager/en/content_5055/V3_11_2025.pdf) 5.7.3.2 及[過路設施設計](https://www.td.gov.hk/en/transport_in_hong_kong/pedestrians/pedestrian_crossing_facilities/at_grade_pedestrian_crossings/index.html) 用於黃間條、兩側路釘。TR_Zebra 用於燈控行人過路處，遊戲內節點沿用了此短名。跨兩條車道 7 m。
- [香港運輸署 TPDM 卷四](https://www.td.gov.hk/filemanager/en/content_5055/V4_03_2026.pdf) 2.3.1、3.2.4 用於 200 mm 車用信號與 300 mm 行人光學組。閃燈與相位由外層控制器設定。
- [香港路政署排水標準圖 H3107A](https://www.hyd.gov.hk/en/technical_references/standard_drawings/hyd_standard_drawings/section3.html) 參考 GA1-450 類別。篦面鑄紋、抓手和槽深為近景補建。
- 觀察照片有 [Ceeseven 民光街](https://commons.wikimedia.org/wiki/File:Man_Kwong_Street_near_Pier_No_7_in_2023.jpg)、[Ghostingb 交易廣場巴士站](https://commons.wikimedia.org/wiki/File:Central_%28Exchange_Square%29_Bus_Terminus_20250709.jpg)、[中環五號碼頭站環境](https://commons.wikimedia.org/wiki/File:Bus_stop_outside_Central_Pier_5,_Hong_Kong.jpg)。僅供觀察，沒有嵌入照片。
- 字形來自 Noto Sans CJK HK Bold，SIL Open Font License 1.1。生成腳本讀取 NotoSansCJKhk-Bold.otf 及相鄰 OFL.txt，模型內只含文字幾何。公路指示內容和方向按遊戲場景設計。

## 重建與接入

以已配置 bpy 5.2.1、Pillow、NumPy、fontTools 的 Python 執行 build_traffic.py。字體可放與腳本同目錄，或 ref 目錄。web_mesh.py 將 PBR 分組、開關門和輪子軸心轉換為單一 GLB。node check.mjs 在安裝 Three.js 的目錄下校核節點、尺寸、發光材質與三角數。全部流程離線，沒有調用本地繪圖渲染。

Blender 單位米，Z 向上、X 向前。GLB 為 (X, Z, −Y)。車以 +X 行駛，左側車門位於 −Z。牌面、車燈和行人燈朝 −X。每個原型位於原點，遊戲應分別取出並複製使用。GLB 使用 KHR_mesh_quantization、KHR_materials_emissive_strength 和 EXT_mesh_gpu_instancing。立面顏色採用線性頂點色，車玻璃為透明表面。近景源檔保留可編輯原網格、程序材質、毫米級倒角和 UV。

