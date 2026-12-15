# 逆潮 · 香港市區的士

## 雲端構建

Python 3.13、bpy 5.2.1 和 NumPy。將 NotoSansCJKhk-Bold.otf 和 SIL Open Font License 置於腳本上級目錄的 ref/。執行 python -B src/build_taxi.py，自動產生 build/Taxi.blend、build/Taxi_web.glb 和 build/taxi_points.json。全程離線，沒有渲染、安裝套件、下載或上傳命令。

python -B src/taxi_points.py 只校核四門開向、軸距、輪心高度和右軚視角，不載入 Blender。另可在已安裝 three 的構建環境執行 node src/check_taxi.mjs，使用 GLTFLoader 讀取構建結果，校核輪軸、車門、燈材質、車高和玻璃透明度。兩種測試驗證範圍不同。

## 兩套座標

Blender 採公尺、+X 向前、+Y 車身左側、+Z 向上。GLB 採 +X 向前、+Y 向上、−Z 車身左側。換算為 (x,z,−y)。物件 HK_Taxi 包含獨立剛體 Taxi_Body、Door_FL、Door_FR、Door_RL、Door_RR、Wheel_FL、Wheel_FR、Wheel_RL、Wheel_RR 和 Steering_Wheel。門窗、內飾、側鏡和車側字樣已歸入對應車門。乘客優先使用 Door_RL。

GLB 的車門按 taxi_points.json 所列 open_radians 轉動本地 y 軸。車軸的 Euler 次序可選 YXZ，前輪繞 Y 偏航以轉向，繞本地 Z 負轉以沿 X 正向行駛。方向盤繞 steering.axis 指定的斜軸旋轉。Cab_Beam、Cab_BrakeLit、Cab_MeterRed 為預留獨立發光材質，預設強度為零。複製車輛後，如要逐車改燈，應逐車複製相應材質。

網頁檔採頂點色及 KHR_mesh_quantization，介面支援 KHR_materials_emissive_strength。超出 12,000,000 位元組時再以 16 位局部位置輸出。原生 Blender 檔的原網格、門軸、分件與程序表面維持獨立。

## 尺度及圖像資料

按項目指定 4.695 × 1.695 × 1.515 m 車身、2.785 m 軸距重排。前後懸分配、輪胎、轉向、後座、牌照和細部按相片比例、美術及遊戲空間估定。車牌採虛構組合。taxi_points.json 的 as_built 在成功構建後記錄實際外包尺寸，包含後視鏡、門把手、頂燈等突出部件。此處沒有使用原廠 CAD。

[前側外觀實拍](https://commons.wikimedia.org/?curid=3676925) 和 [後側外觀實拍](https://commons.wikimedia.org/?curid=3676932) 來自本項目已有的研究圖庫，只作觀察。模型未包含照片、原圖紋理或市售遊戲資產。中文及英文字樣以 Noto Sans CJK HK Bold 轉為網格，字體授權見隨附 OFL.txt。主體由本項目舊版原創車體重建，外部環境反射由引擎提供。


### 的士 v1.3 · 皇冠中網

採用銀色皇冠飾件及每側三道支撐的款式。[Crown Comfort 車主與計程車資料對照](https://ameblo.jp/dh8077hk/entry-12692983942.html)提及不同版本的格柵、銀色飾件及縱撐。選用這個外觀組合是遊戲美術決定。有些[香港實車](https://commons.wikimedia.org/?curid=3676925)裝橢圓章。冠尖及橫邊依相片估計，並非量度原廠零件。僅使用手建幾何，沒有複製任何遊戲車輛或原廠圖檔。品牌標識權利屬各自權利人。