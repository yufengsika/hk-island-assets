# 逆潮 2077 · 步行視角與外立面 v1.0

[IFC 商場金融街側](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#mall) · [民祥街側](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#south) · [商場上層玻璃](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#gallery) · [IFC 2 設備層夜景](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#tower-full-3) · [9 號碼頭](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#pier) · [7 號碼頭](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html#pier7) · [原有遊戲入口](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/2077/HK2077/Flight/Facade_v1.0/Flight_Facade_v1.0.html)

以 [Flight v2.1](../web_v2.1/Flight_v2.1.html) 為底，保留步行、飛行、原城和 2077 圖層。所有新增檔案都在這個版本目錄。母模型、原版網頁、線上模型包、碰撞、交通與動作資料保持原樣。

### 查看同機位對照

在上方選一個機位。頁面底部可切換日間、斜陽、雨天、夜景，亦可拖動視角。切換版本會重新載入該預設機位，方便對齊比較。普通遊戲入口不顯示對照欄。

- **原版**沿用 v2.1 的網格和材質。
- **只加材質**保留原網格，啟用表面材質和設備層發光遮罩。
- **減面＋烘焙**再替換經形狀驗證的重複構件，讀取截面烘焙和局部遮蔽。
- 按「進入遊戲」可回到正常步行及飛行。原有 7 項數字座標分享連結可繼續使用。

### 版本範圍與結果

下表是用倉庫的幾何生成規格重建測試件後，通過 v2.1 的網格解碼和分批流程得到的三角面數。只計表內構件。保留的端片已計入，未改的底板、立柱、邊框及相鄰建築不在分母內。實際站點可能因門洞裁剪、物件版本和幾何排列不同而跳過個別組。

|位置與構件|測試組數|原三角面|新三角面|減幅|
|---|---:|---:|---:|---:|
|金融街商場百葉|20|5,040|520|89.7%|
|相鄰酒店下層百葉|14|3,528|364|89.7%|
|民祥街商場端牆百葉|24|4,032|624|84.5%|
|9、10 號碼頭排水格柵|28|3,696|56|98.5%|
|沿岸碼頭折板單組|1|36|10|72.2%|
|IFC 2 橫帶與上沿|12,416|49,664|24,832|50.0%|
|IFC 2 設備層格柵|992|9,920|1,984|80.0%|

[IFC 2 整塔參考](IFC2_reference_v1.0.json) 以 [IFC2 原始 GLB](../../../Central/Buildings/IFC2_v1.0.glb) 和幕牆生成規則復建，包含基體、整圈橫帶、立向翼片與設備層。在未套用全城門洞裁切的這份參考中，161,007 面降為 128,239 面，減少 32,768 面，約 20.4%。表內兩項 IFC 2 已包含在此結果內。IFC 1 採用同樣的輪廓檢查，未把 IFC 2 的減幅套用到 IFC 1。

### 幾何和材質

1. 按標籤、頂點次序、深度、間距、旋角和連續性辨認靜態構件。傾斜百葉保留首末片，重複中段改為兩個三角面。門窗和承重件、雨棚、轉角、走道開口及活動組件保留原有幾何。近距離斜看中間葉片時，實體視差會減少。7 號碼頭只對合併後符合條件的靜態石材、鋪地與金屬加材質，售票及閘機保持原樣。
2. [離線烘焙](src/bake.mjs)產生石材、拉絲金屬、鋪面、玻璃四層以及六種工程截面。每格四次取樣，用八方向短距離地平線估算局部環境遮蔽。靜態資料包括切線法線 XY、粗糙度或面材遮罩、明度與局部遮蔽。採用米制投影及構件局部座標。保留既有底色，不新增固定燈光、整棟光照貼圖或固定水窪反射。
3. [Relief_v1.0.rgba](Relief_v1.0.rgba) 是無檔頭的線性 RGBA8，順序為四幅 88 × 88 和六條 1 × 88。截面沿橫向展開，和四幅材質共用一個 88 × 88 × 10 的紋理陣列。原始資料 126,016 B，HTML 內嵌的 Base64 為 168,024 B。含 mipmaps 的理論紋理資料為 412,600 B，約 0.39 MiB，不含驅動配置。網頁不再另取這個二進位檔。
4. 一般表面在 19 至 42 米間漸退，已替換的截面保留遠處輪廓與色帶。雨水、反射和動態陰影沿用實時系統。按 [central_elevations.py](../../../Central/city/src/central_elevations.py) 的機電層高程屏蔽塔樓窗格的辦公室自發光。玻璃仍可反射天空。
5. 步行材質按材質類別復用於中環、連橋、室內及 2077 新區。v2.1 新區清單有 75 個材質名匹配。保留海面、發光標識和原有動態控制。這是第一批通用處理，仍需逐區檢視特寫。
6. 減面發生在二進位包解碼之後、生成上傳用頂點緩衝之前。原 .bin.gz 和 GLB 下載體積不變。新增紋理取樣與幾何減少的綜合效果需按機位實測。

### 驗證及復現

來源固定於 [2077 的 dbc0f7f](https://github.com/yufengsika/hk-island-assets/tree/dbc0f7fe2725bc674cc8ad44823b7af4303004ac)。建置會核對原 HTML 的 Git blob ID 和每個插入點。可在有完整倉庫的雲端 Node.js 環境中進入此目錄，執行以下不寫檔的檢查。

```sh
node build_v1.0.mjs
node test_v1.0.mjs
```

[1190 項斷言](Checks_v1.0.json) 在 JavaScript 環境驗證了三種模式的解碼結果、貼圖陣列共用、頂點座標、著色器注入、相機、已裁切物件和活動物件保護。整塔復建另列，測試程式只用代表性塔樓構件。尚未在真實 WebGL 裝置驗證著色器編譯、線上資源、實景畫質與幀時間。

頁面載入後可用 `window.hkFacade.stats` 查閱每組構件載入前後的面數、匹配包、靜態碼頭批次、貼圖位元組、準備和載入時間。載入時間截至中環初始就緒，2077 後續串流另計。對照欄的面數涵蓋全部已載入的匹配組。用 `window.centralResolution()` 查看當前繪製量，用 `await window.hkFacade.sample(120)` 取得 120 幀的畫面間隔中位數和第 95 百分位。這個值包含瀏覽器排程，不能直接視作 GPU 耗時。

沿用 [Three.js 授權](Three_v1.0.txt) 以及原中環建築和海岸模型的資料出處。
