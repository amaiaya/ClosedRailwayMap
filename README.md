# ClosedRailwayMap · 旧铁路地图

## 苏嘉铁路　吴县（苏州）— 嘉兴

1936 年通车，沿线八站。文献全长 74.440 公里，复原主线长 74.205 公里。坐标为 WGS84，含推定区间。

**[主线 KML](sujia/output/sujia.kml)**　·　[GPX](sujia/output/sujia.gpx)　·　[线路与史料](sujia/README.md)　·　[工作交接](sujia/HANDOVER.md)

### 盛泽至王江泾

[旧图与主线的分歧](sujia/research/shengze/README.md) · [两条线对照 KML](sujia/output/shengze_h7.kml) · [全线静态地图](sujia/maps/sujia_osm.png)

[![盛泽站候选点距旧图铁路约 1210 米，过运河后两线逐渐靠拢](sujia/research/shengze/comparison.jpg)](sujia/research/shengze/README.md)

### 交互地图

在网页点「盛泽对照」查看两条线和四处差距。原北案仍可在「图层」中开启。网页由[构建脚本](sujia/scripts/webmap.py)生成，底图按需加载。站点构建结果不入库。

| 视图 | 适合查看 |
|---|---|
| 现代地图 | 用 OpenStreetMap 对照今天的道路与水系。在线详图按需开启。 |
| 全线旧图 | 1959 年印刷的两幅美军 1∶25 万地形图，沿北纬 31° 拼接。图中红色道路与已拆铁路要分开辨认。 |
| 嘉兴旧图 | 中央研究院浙江五万分一地形图南北两幅。查看王江泾站、运河东岸弯道和嘉兴站进站方向。 |
| 县城图 · 1936 | 浙江省陆地测量局 3 月测绘的 1∶1 万《嘉兴县治》。查看南湖、车站和东北进站弯道。 |

[嘉兴复核与日本地图查核](sujia/research/jiaxing/registration.md) · [1936 年县城原图](sujia/research/jiaxing/Jiaxing1936.jpg)

嘉兴旧图支持「上版配准」和「新版配准」原位切换。五处检查点的均方根偏差由 164 米降至 155 米，城图另三处约 48 米。

拖动「旧图不透明度」在现代与历史底图之间比较。0% 隐藏旧图，100% 显示旧图原色。「主线不透明度」单独控制线路与白色描边。嘉兴旧图下点「查看整图」回到两幅全景，点「配准偏差」检查图上错位，点击米数放大。站名和对照线另行开关。「嘉兴对照」会额外显示上一版复原线及旧图直接配准的线迹。详见[配准方法与误差](sujia/research/jiaxing/README.md)。

底图 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，依 ODbL 提供。浙江图层 © 中央研究院，仅作非商业研究节选。影像、文献与图件各自的署名和许可见[来源说明](sujia/references/README.md)。
