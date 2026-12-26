# ClosedRailwayMap · 旧铁路地图

[嘉兴老城局部校正与七处河道偏差](sujia/research/jiaxing/town.md) · 在「苏浙叠图」或「浙江旧图」中点「嘉兴老城」，再切换「老城微调」。局部变形仅供对照，保留原整幅配准和主线。

## 苏嘉铁路　吴县（苏州）— 嘉兴

1936 年通车，沿线八站。文献全长 74.440 公里，复原主线长 74.220 公里。坐标为 WGS84，含推定区间。

**[主线 KML](sujia/output/sujia.kml)**　·　[GPX](sujia/output/sujia.gpx)　·　[线路与史料](sujia/README.md)　·　[工作交接](sujia/HANDOVER.md)

### 吴江县城至嘉兴 · 1∶1 万图修订

**[16 幅江浙联界图及判读](sujia/research/joint/README.md)** · [243 个线位读数](sujia/research/joint/samples.csv) · [8 幅浙江清绘图](sujia/research/tenk/scans/README.md)

网页选「江浙联界」查看吴江县城至嘉兴的铁路，点「上版线」与 c1427ee 对照。平望北侧变化最大，旧线到读图点最远约 548 米。五景村和下睦港已补齐。吴江站及以北在图外。北部 8 个水系检查点均方根偏差约 40 米。

### 五万分一图对照

[旧图与主线的分歧](sujia/research/shengze/README.md) · [两条线对照 KML](sujia/output/shengze_h7.kml) · [全线静态地图](sujia/maps/sujia_osm.png)

[![盛泽站候选点距旧图铁路约 1225 米，过运河后两线逐渐靠拢](sujia/research/shengze/comparison.jpg)](sujia/research/shengze/README.md)

### 交互地图

在「苏浙叠图」中分别调节江苏、浙江两张旧图的不透明度，点「交换上下层」改变顺序，点「运河桥位」定位到两图画法不同的过河段。[图面判读与万分之一图目录](sujia/research/atlas/README.md)。

在网页点「盛泽对照」查看两条线和四处差距。原北案仍可在「图层」中开启。网页由[构建脚本](sujia/scripts/webmap.py)生成，底图按需加载。站点构建结果不入库。

| 视图 | 适合查看 |
|---|---|
| 江浙联界 | 吴江县城至嘉兴，含平望站和五景村的图框外加绘区。 |
| 浙江清绘 | 盛泽至嘉兴，8 幅清绘图。两套图均可查看上版线和配准偏差。 |
| 现代地图 | 用 OpenStreetMap 对照今天的道路与水系。在线详图按需开启。 |
| 全线旧图 | 1959 年印刷的两幅美军 1∶25 万地形图，沿北纬 31° 拼接。图中红色道路与已拆铁路要分开辨认。 |
| 江苏旧图 | 中央研究院江苏五万分一图，平望镇整幅。按盛泽、王江泾一带的 6 处水系地物对齐浙江图。 |
| 浙江旧图 | 中央研究院浙江五万分一地形图南北两幅。查看王江泾站、运河东岸弯道和嘉兴站进站方向。 |
| 县城 1936 | 浙江省陆地测量局 3 月测绘的 1∶1 万《嘉兴县治》。查看南湖、车站和东北进站弯道。 |

[嘉兴复核与日本地图查核](sujia/research/jiaxing/registration.md) · [1936 年县城原图](sujia/research/jiaxing/Jiaxing1936.jpg)

浙江旧图支持「上版配准」和「新版配准」原位切换。五处检查点的均方根偏差由 164 米降至 155 米，城图另三处约 48 米。

拖动「旧图不透明度」在现代与历史底图之间比较。0% 隐藏旧图，100% 显示旧图原色。「主线不透明度」单独控制线路与白色描边。浙江旧图下点「查看整图」回到两幅全景，点「配准偏差」检查图上错位，点击米数放大。站名和对照线另行开关。「嘉兴对照」会额外显示上一版复原线及旧图直接配准的线迹。详见[配准方法与误差](sujia/research/jiaxing/README.md)。

底图 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，依 ODbL 提供。江苏、浙江图层 © 中央研究院，仅作非商业研究节选。影像、文献与图件各自的署名和许可见[来源说明](sujia/references/README.md)。
