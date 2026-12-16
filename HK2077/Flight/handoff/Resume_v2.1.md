# 逆潮 · 2077　工作接续记录 v2.1

**用户最新界限**　原版中环为底，2077 是同一个世界上可切换的新增层。v2.1 接上并验证后暂停。交通与自动导航归 v2.2，必须等用户再说继续。不要用后台定时作业。不要将 v2.1 误称为完整交通游戏。

## 工程定位

- [2077 分支](https://github.com/yufengsika/hk-island-assets/tree/2077) 是唯一开发与交付位置。原版线上是 [中环](https://yufengsika.github.io/hk-island-assets/central/?start=street&v=1.3.2)。main 发布站点，central-3d 提供原版代码和模型。禁止擅改 main、替换旧站或发布独立轻量版。不得在用户 Mac 上构建、下载、跑 Blender 或留工程包。
- [v2.0 自由飞行](https://htmlpreview.github.io/?https://raw.githubusercontent.com/yufengsika/hk-island-assets/d804b09f30d1e6f71cb885ecdf37e310364118cd/HK2077/Flight/web_v2.0/Flight_v2.0.html) 已在线可用，[公网验证](https://github.com/yufengsika/hk-island-assets/actions/runs/49759377366)包含主角、升降、视角、圆方及 36 个包。v2.0 只是场景巡检，保留原链接。城市母版和独立资源在 [图册](../../HK2077_Atlas_v2.1.md)。图册编号、模型编号和游戏编号各自独立。
- 主线程负责原版控制、材质、IFC/香港站、用户界面和角色与未来层结合，同一台相机和渲染器。浏览器只需访问，不发 zip。用户偏好先可玩、先帧率、键鼠、走跑有跳跃，原版疾跑 5 米/秒。不用假截图、纯图视频或将 CI 软件光栅帧率当作硬件帧率。
- 各版本新文件保留。交付前检查真实浏览器、直达网页、资源加载、输入、切换前后原玩法。使用 GitHub Actions 云端运行。新提交先检查远端头，不要覆盖他人提交。申请项目不相关。
- 坐标约定为 EPSG:2326 减去 [834450,816250]，东 E、北 N、高 Z，米制 mPD。Three.js 为 [E,Z,-N]。不要将海拔与楼高相加。分辨官方、推定及科幻造景。

## 人员分工与交接

|负责项|已有成果|下步注意|
|---|---|---|
|主线程|网页飞行、原城兼容、版本管理与云端集成|检查原版与未来层的遮挡、物件重复和开销。旧版街道、售票、乘车及室内状态保留|
|icc_facade|按 ICC 既有 20 点轮廓、6 段收分补外皮。查到旧材质第六项分类在兼容转换中丢失|复用原站着色器和纹理，主塔不套壳。细化件、雨棚按影像推断|
|elements_walk|西入口和楼层标识、双通道、圆方商铺、局部三层板切孔和椭圆形中庭|原西翼与新东侧非完整商场测绘。东口 E173.10 N2029.90 Z5.13 待接外廊|
|igc_survey|确认 IGC 真实四塔、两组裙楼，西九原创 D 支塔与其冲突，查高铁接驳|关联建筑 ID 和标高见模型生成模块。屋面、广场、内部走廊和幕墙是推定。南裙楼 L1 临空玻璃先保留|
|network|清查 241 条 trace，分为 214 段步行、26 段净空、1 条光学测试。详见[交通草案](TransportDraft_v2.2.mjs)|v2.2 才能接入。未运行的函数不能当成自动驾驶、真实交通班次或已建成的隧道|

## v2.2 恢复时再读

优先港铁九龙站至香港站，ICC 至中环 7 号码头。规划经 B9 海底铁路线、经上环直升机、经西区海底公路隧道等可选走法，另有半山及天星航线。西九空港现有交通工具是 eVTOL。天星是中环往尖沙咀，并无现实 ICC 直航。37 个点、78 条有向连接为路网设计值，不能用逻辑连通代替三维净空测试。

- 读 [路径样本](../../Records/HK2077_Trace_v2.0.json) 和原仓库 Central/city/geo/routes.json.gz，分别给 makeNetwork(P,R) 的 P 和 R。求解用 directions(net,from,to,via)。ICC→P7 可选经 B9、AIR 或 WHK+WHS。复测两向、站间换乘、速度连续、取消及回到人物的状态。不要假设基座、端盖、闸机自动通行。暂无移动列车、直升机或西隧通车功能。
- 车站真实拓扑见 [九龙站](https://www.mtr.com.hk/archive/en/services/layouts/kow.pdf)、[高铁西九龙站](https://www.highspeed.mtr.com.hk/res/pdf/WEK-station-layout-L1-L2.pdf)、[香港站](https://www.mtr.com.hk/archive/en/services/layouts/hok.pdf)。高铁 M 口通圆方，L 通环球汇，K/N 通柯士甸。高铁 L 支线接入南裙楼门槛 [553,2061.517,14.7] 时需拆选中玻璃，桥板收于 [553,2059.8,14.7]。中庭西廊恒高 14.7，经过 [553,2064]、[546.95,2144]、[546.95,2242]、[553.3,2246]、[557,2258]、[561,2259]、[561,2292]。三组双扶梯、桥桩尚待实做。设计通道为游戏推断。
- 原海底管段用 [harbour.py](../../src/harbour.py) 的 Hermite 中线，B9 有静态车。不要将它当作[西区海底隧道](https://www.td.gov.hk/en/transport_in_hong_kong/tunnels_and_bridges_n/location_map/index.html)。西隧从 OSM 两组不同单向线取平面，模拟深度。建议新港铁扫掠半宽 7.82，月台中心偏 2.6，站厅各延 71；公路单管半宽 5.72，两端开敞坡约 187。先做原站体香港站 B1 [-113,-64,-1.185] 和九龙站 [216,2135,5.13] 净空，局部切面，禁止整块删地形。海堤穿越处港铁约 [16.48,1636.985,-17.75]、[-225.54,306.61,-23.02]，西隧北双管约 [-457,1542,-6]、[-466,1550,-6]，南双管约 [-1296,567,-13]、[-1311,571,-11]。需结合原游戏底图再核对。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。
- [IGC 业主](https://www.shkp.com/zh-HK/our-business/hong-kong-properties/offices/international-gateway-centre-igc) · [城市规划资料](https://www.tpb.gov.hk/uploads/page/meetings/TPB/A_K20_133/A_K20_133_Plans.pdf) · [ICC 设计方](https://www.kpf.com/project/international-commerce-centre) · [圆方商场](https://www.elementshk.com/tch/elements/shopInfo/floor) · [母版资料与授权](../../Sources/HK2077_Sources_v2.0.md)。
