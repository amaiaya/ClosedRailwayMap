# H20 · 浙江清绘图配准

[八幅扫描件](../scans/README.md) · [读图点](trace.csv) · [到主线的距离](samples.csv) · [主线切线表](../../joint/tangents.csv)

主线以[江浙联界图](../../joint/README.md#铁路中线核对)为准。清绘图有 122 处铁路符号读数（rail）辅助拟合，图面距离中位数 2.0 米，均方根 3.1 米。另列王江泾镇和嘉兴县治的 47 处走廊参考读数（corridor）。这些位置的股道不清或只有路基轮廓，未用于拟合，最大偏离 34.6 米。下睦港见联界图 t132。

- [图框](frames.csv)记录完整扫描件内图廓四角，顺序为西北、东北、东南、西南。逐边沿墨线拟合直线求交。每幅内图透视校正为 1200 × 940，左上为原点，向右向下为正。按六位行列号排图，列号减 61 再乘 1200，行号减 15 再乘 940。保留空位。
- [地物配准表](ties.csv) W、E 组沿用 H19 现代参考坐标，复核高清图地物。C 组由 1936 县城图同名地物转读，使用原有现代参考坐标。M1 至 M3 在现代 [OSM 局部底图](http://127.0.0.1:8000/source/sujia/maps/jiaxing_base.png) 的像素位置分别约为 (131,855)、(561,798)、(497,1297)，仅作中段水系检查，岸线和水口可能已变。
- [计算脚本](../../../scripts/hd.py)用 12 个非铁路地物最小二乘拟合全图统一的六参数仿射变换至 EPSG:3857。WGS84 椭球距离下，包含局部校正后的拟合均方根 45.3 m，逐点留一 54.9 m。13 个未参与拟合的检查点均方根 **46.9 m**，最大 93.0 m。另列 W7、E3、C09 三处存疑点，不计入该统计。见[逐点残差](residuals.csv)。拟合点集中在南北两端，跨年代同名地物可能移位。不能据此承诺沿线定位精度。

[逐幅核对](../../review/README.md)列出与联界图共用的局部校正和按版本分别计算的卫星影像误差。

在 sujia 目录运行 `python scripts/hd.py` 复算地物残差和各点到主线的距离。

[网站分块脚本](../../../scripts/hd_tiles.py)从八张已校验的 WebP 反采样内图至 Web Mercator，按 1280 像素分块，最高原生层级 17（约 1.02 m/像素），向下生成概览层。无图范围保持透明。检查细字可打开未重新采样的[扫描件](../scans/README.md)。

## 盛泽站北侧的水系校正

网页可直接定位[江浙联界图 t144](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-qiaobei)或[浙江清绘图 029](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-qiaobei)。蓝绿色细线是[现代水岸轮廓](water.geojson)，可在「显示选项与配准偏差」中开关。来源为 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL，O1-jiangsu 的四个水面多边形。两图共用 015061 图格，纵坐标向南增加。先用原始内图框校正透视，再将图面与 O1-jiangsu 的 OSM 水面边界按相同格网叠合。改动同时作用于网页图像、线路切线点、读图样本和地物检查点。

[水系截面](shore.csv)中 x 是格网横坐标，y20、y21 分别是两张图上估读的岸线或河心纵坐标。将 OSM 水面边界映入全图仿射格网，截取同一 x 处的北岸、南岸或两岸中点，记录要素编号与 WGS84 坐标。小支流及岸边折角存在判读误差。

| 组 | 取点对象 | 处数 | 用途 |
|---|---|---:|---|
| A | 谢天港图北部、铁路东侧水面北岸 | 3 | 检查 |
| B | 桥北荡西侧横河中线 | 5 | 拟合 |
| C | 桥北荡北岸 | 8 | 拟合 |
| D | 桥北荡东部南岸 | 4 | 检查 |
| E | 桥北荡东侧河道中线 | 3 | 拟合 |

两套图的读数先逐处取平均，再按 B、C、E 三组等权最小二乘拟合一个南移量。最大值 15.83 个格网单位，约 60 米。[hd.py](../../../scripts/hd.py) 中的 influence 函数在 x 为 200 至 550、y 为 220 至 570 的区域取 1，向外以三次函数平滑减至 0。图幅四边、y ≥ 820 的站场及相邻图幅均不移动。这些范围按水系分布和接边约束选定。[hd_tiles.py](../../../scripts/hd_tiles.py) 将逆变换与扫描件透视变换合并，每 32 个瓦片像素计算一次网格顶点。

[逐处南北误差](shore_residuals.csv)以米为单位，正号表示图面偏北，withheld 两列为整组退出拟合后的预测误差。A、D 两组共 7 处未用于求南移量，南北偏差均方根为清绘图 10.5 米、联界图 9.7 米。同一水体的截面存在相关性，数据仅衡量这里的南北贴合程度。全图控制点 W1 对应的老通道交点有 113.6 米平面残差，现代道路与历史水口的对应关系待核。未把 W1 当成水岸观测。桥北荡南口、盛泽站附近的精度仍需结合其他史料判断。

## 卫星影像核对

[卫星影像与 OSM 水岸](https://sujia-atlas.redlarch2049.chatgpt.site/#satellite-qiaobei) · [联界图叠卫星影像](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-qiaobei-satellite) · [清绘图叠卫星影像](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-qiaobei-satellite)

2026 年 12 月 26 日在 [ArcGIS World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 核对桥北荡及周边水体。Powered by Esri · Esri, Vantor, Earthstar Geographics, and the GIS User Community。[影像来源查询](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/0/query?geometry=120.642%2C30.919%2C120.668%2C30.936&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json)返回 Vantor Vivid，日期 2025-05-27，图块 Vivid_Standard_30_CN31_25Q3，版本 Raster Basemaps 2026.R05。在线服务日后可能更换影像。

用同一组 23 个截面的经度选取影像列，隐藏旧图、OSM 及铁路轮廓，目视读取水陆交界。第 16 级 Web Mercator 视窗从 XYZ 瓦片 (54730,26841) 左上角起算，宽 6 块、高 4 块，每块 256 像素，向右和向下为正。当地屏幕分辨率约 2.05 米每像素。岸线记录单个行号，河心取两岸行号的均值。树影、建筑和水位都会影响读数。

[像素读数](imagery_readings.csv) · [南北差值](imagery_residuals.csv) · [复算脚本](../../../scripts/check_shore.py)。列值为各图相对卫星影像的南北差，正号向北。23 处南北差均方根分别为 OSM 5.1 米、清绘图 14.7 米、联界图 15.5 米。桥北荡北岸 C 组 8 处联界图平均偏南约 17 米。水岸变化与局部测量误差仍难分离。影像只参与核对，未用于拟合，不能由此推断轨道的绝对精度。
