# 白帆 77 · 西九龙空港 v1.6

[独立 GLB](HK2077_WK77_WhiteSail_v1.6.glb) · [建模与相机源码](author/HK2077_WK77_WhiteSail_v1.6.mjs) · [几何检查](Checks_v1.6.json) · [原版 v1.5](../WK77_WhiteSail_v1.5/README_v1.5.md)

## 塔背的白色翼根

白壳从长翼根部向下收，沿塔身外侧的椭圆弧转弯，再抬升接入短翼。内缘随楼层的截面向外退让，给玻璃幕墙和设备井留出空间。下缘的窄银边接续原有翼面折线。中间上方仍能看到玻璃，下面保留原来的 Y 形支撑和桁架。

[![翼根近景 新版](previews/HK2077_WK77_11_WingJoint_v1.6.png)](previews/HK2077_WK77_11_WingJoint_v1.6.png)

[![白壳内弧 新版](previews/HK2077_WK77_12_RearWrap_v1.6.png)](previews/HK2077_WK77_12_RearWrap_v1.6.png)

## 同一机位对照

将两份 GLB 分别读回，在相同投影、光线和取样下拍摄。单击图片可放大。

| 原版 v1.5 | 包覆后 v1.6 |
| --- | --- |
| [![翼根近景 原版](comparisons/HK2077_WK77_11_OriginalWingJoint_v1.6.png)](comparisons/HK2077_WK77_11_OriginalWingJoint_v1.6.png) | [![翼根近景 新版](previews/HK2077_WK77_11_WingJoint_v1.6.png)](previews/HK2077_WK77_11_WingJoint_v1.6.png) |
| [![白壳内弧 原版](comparisons/HK2077_WK77_12_OriginalRearWrap_v1.6.png)](comparisons/HK2077_WK77_12_OriginalRearWrap_v1.6.png) | [![白壳内弧 新版](previews/HK2077_WK77_12_RearWrap_v1.6.png)](previews/HK2077_WK77_12_RearWrap_v1.6.png) |

## 整栋建筑

| 正立面 | 陆侧背面 |
| --- | --- |
| [![正立面 新版](previews/HK2077_WK77_01_Front_v1.6.png)](previews/HK2077_WK77_01_Front_v1.6.png) | [![陆侧背面 新版](previews/HK2077_WK77_04_City_v1.6.png)](previews/HK2077_WK77_04_City_v1.6.png) |

| 机位 | 预览 | 投影 | 像素 |
| --- | --- | --- | --- |
| 01 | [正立面](previews/HK2077_WK77_01_Front_v1.6.png) | 正交 | 1450 × 1740 |
| 02 | [维港斜俯视](previews/HK2077_WK77_02_Harbour_v1.6.png) | 正交 | 1536 × 1920 |
| 03 | [机坪侧全景](previews/HK2077_WK77_03_Airside_v1.6.png) | 透视 | 1440 × 1840 |
| 04 | [陆侧背面](previews/HK2077_WK77_04_City_v1.6.png) | 正交 | 1420 × 1800 |
| 05 | [三层机坪](previews/HK2077_WK77_05_Aprons_v1.6.png) | 正交 | 1800 × 1260 |
| 06 | [翼下结构](previews/HK2077_WK77_06_Wing_v1.6.png) | 正交 | 1920 × 1240 |
| 07 | [右侧正交](previews/HK2077_WK77_07_Side_v1.6.png) | 正交 | 1240 × 1740 |
| 08 | [垂直俯视](previews/HK2077_WK77_08_Plan_v1.6.png) | 正交 | 1740 × 1330 |
| 09 | [入口高位俯视](previews/HK2077_WK77_09_Overlook_v1.6.png) | 正交 | 1536 × 1872 |
| 10 | [黄昏正面](previews/HK2077_WK77_10_Dusk_v1.6.png) | 透视 | 1470 × 1800 |
| 11 | [翼根近景](previews/HK2077_WK77_11_WingJoint_v1.6.png) | 正交 | 1920 × 782 |
| 12 | [白壳内弧](previews/HK2077_WK77_12_RearWrap_v1.6.png) | 正交 | 1840 × 1024 |

## 改动范围与检查

- 原有 66 组网格、448 个图元的顶点、法线、UV 和索引数据保持一致，材质、9 张内嵌纹理及 10 台旧相机均保留。新增白壳与接缝两组网格，另加 11、12 两个检查机位。
- 01 号正立面为 1450 × 1740。与 v1.5 对比，轮廓、深度、可见材质、RGB 像素差均为零，两份 PNG 的字节完全相同。
- 新壳与长短翼和原有支座搭接。对回读的三角网格逐面检查，新增件与玻璃、核心筒均无交叉。主壳没有检测到自交或未闭合边。搭接件按独立构件保留，未做布尔并体。该结果用于检查模型外观与穿插，承载和飞行运行条件需另行验证。
- 模型共 287,051 个三角面，较 v1.5 增加 2,584 个。GLB 大小为 18,529,940 字节，单位为米，Y 轴向上。沿用概念稿的设计比例，塔尖约 242.55 米。独立资产未放入城市地图，航路和机坪坐标维持原状。
- 渲染器从 GLB 读取各机位、网格和材质。预览的反射、环境遮蔽和辉光由配套渲染器计算。不同查看器的光照可能有差异。

## 云端复现

在本目录对应的云端 Node.js 环境运行下列命令。第一个参数为新建的输出目录，第二个参数为可选的 v1.5 基准模型。提供基准模型时会额外验证原有网格和正面，并补拍两张同角度对照图。无需第三方包。

```sh
node author/HK2077_WK77_WhiteSail_v1.6.mjs clean-wk77-v16 ../WK77_WhiteSail_v1.5/HK2077_WK77_WhiteSail_v1.5.glb
```
