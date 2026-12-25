# 西九龙 · 白帆 77

独立建模工程，比例为米。这个目录的初始提交保留原机坪布局，作为后续斜向错层的对照。塔体、登机厅、飞行器、地勤与屋顶设备均以三维几何构建。单体不含跨楼连桥，不覆盖飞行主线。

## 目录

- `author/west.py` 定义塔体剖面、立面受力构件、红轨电梯、折翼、平台和裙房。
- `author/west_lobby.py` 定义地面入口、灯具、旅客和登机厅。
- `author/west_craft.py` 和 `author/west_plant.py` 定义停机位、客机、地勤和屋面机组。
- `author/materials.mjs` 生成基础色、法线、粗糙度和两组幕墙自发光纹理。
- `author/export.py` 和 `author/product.py` 分别生成可编辑工程和分组 GLB。
- `showroom/check.mjs` 读取成品并调用 glTF Validator。

## 构建

在隔离的云端工作区内从本目录运行。使用 Blender 4.3 的 bpy、NumPy、Node.js 22.2 或更高版本。导出脚本会初始化空场景，使用单独的后台进程即可。

```sh
npm install --prefix showroom --no-audit --no-fund
node author/materials.mjs
blender --background --factory-startup --threads 2 --python-exit-code 1 --python author/export.py -- west --maps
python3 author/product.py
node showroom/check.mjs showroom/WhiteSail.glb
```

主体从街面至尖顶高 639 米。GLB 使用 Y 向上、正面朝 +Z，俯视时前场朝下。独立模型保留设计图比例，尚未对接原地图 280 米的飞行出生点。当前文件用于视觉设计，未进行结构或飞行运行认证。
