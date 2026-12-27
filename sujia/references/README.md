# 史料、出处和取舍

[来源总表](index.csv)，含用于排除的资料和未能取得图幅的检索线索。id 对应研究记录和 KML 内的引用。url 是查阅或下载入口，included_original 记录原件的相对路径。大文件保存在网盘，目录结构与项目一致。H1–H3 另有 3 份相关页摘出件。source_sha256 在取得可散列的源文件时记录，空白表示没有可供核验的原始字节。链接会更新，网页哈希可能随请求变化。

## 先读这几份

| 来源 | 定位 | 本项目怎样使用 |
|---|---|---|
| H1 [《鐵路雜誌》相关页](1936-rail-46-50.pdf) · [全刊](http://127.0.0.1:8000/source/sujia/references/1936-rail.pdf) | PDF 46–50 页，〈蘇嘉鐵路的面面觀〉，重点为 PDF 47 页、印刷页 40 | 通车时的线路选择和变更，葑门改相门、平望改用单曲线。票价表有计费口径，不从取整票价反推站中心。 |
| R02、R03 | 娄葑地方志第七编第一章、苏州市地方志文章 | 东环路与旧路基关系、松陵工农路附近站址。 |
| R05 | 吴江政协文史资料，按 PDF 页序检索 96–97、231–232、291–292、297、355 | 陈志强〈参与建设吴江大运河文化带点滴〉（231–232）可查云龙大桥两侧、平望及北斗桥。周德华〈中和桥蒙羞易名记〉（297，印刷页 277）是选择盛泽站南案的关键。 |
| R04、R05、R19、R29 | 江陵街道的桥墩、五方港及九里石塘 | 对读[《益郎浜》桥号与影像](../imagery/README.md#彻浦港与白龙桥港)，编号来自 H21，文保记载用于确认遗存。 |
| R06–R11、R14–R16 | 遗址报道、地名表、文保范围、考古名录、上市公司报告 | 用地名、旧站方位、炮楼和地块沿革相互检查。复建照片只能了解现状。 |
| R09、R23–R26 | 王江泾运河桥、东方桥下的洋桥洞及车站河旧桥 | 核对[76 号和 97 号桥址](../imagery/README.md#王江泾与东方桥)及[99 号桥墩尺寸](../imagery/README.md#东方路与车站河)。 |
| R23、R27 | 官荡大桥南、晓星化纤北侧 | 结合旧图和卫星图定位[93 号桥候选墩位](../imagery/README.md#晓星化纤北侧)。 |
| R01、R12 [维基条目快照](Sujia-Wikipedia.html) | 车站列表、实地踏查描述 | 提供里程及沿线方位假说，部分内容可能相互转引。两条记录不等于两次独立测量。 |

R04、R13、R17–R20 的补充与冲突见总表。检索摘录的证据权重低于已核过上下文的原文。未随附全文的现代出版物、网络报道和地图服务以索引、定位说明、可用哈希及研究笔记归档。未能取得的图幅不作为走向证据。

## 容易看错的图

- H2 [《長途》61–63 页](1936-changtu-61-63.pdf) · [全刊](http://127.0.0.1:8000/source/sujia/references/1936-changtu.pdf)。第 62 页涉及公路公司，76 公里及 83 座桥不能移用作铁路技术数据。
- H3 [《警務月刊》42 页](../maps/1947-p42.pdf) · [全刊](http://127.0.0.1:8000/source/sujia/maps/1947.pdf)。扫描图题为《蘇嘉旅行指南》，图示汽车交通。即使检索命中“苏嘉”，也不能据图描铁路。
- H4–H6 [NH 51-1](http://127.0.0.1:8000/source/sujia/maps/NH51-1.jpg)、[图背](http://127.0.0.1:8000/source/sujia/maps/NH51-1-back.jpg)、[NH 51-5](http://127.0.0.1:8000/source/sujia/maps/NH51-5.jpg) 为 AMS 地形图。只供城镇、水系与地形背景参考。未把图上的公路红线当作被拆的铁路。
- F3 [1937 年宣传图](http://127.0.0.1:8000/source/sujia/maps/1937.png) 图面方向与常用北上地图不同，北在下方。只用于看相对关系，未直接转成坐标。
- T1–T3 记录 CHMap、美国国会图书馆及 USGS 的查找方向。这些来源未取得足以控制线位的战前测图或解密卫星影像。

## 许可与复用

H1–H3 来自 Wikimedia Commons 的民国期刊扫描，H4–H6 来自得州大学奥斯汀分校 PCL 馆藏。F1–F3 的来源页标示公有领域。F4 为 Siyuwj 摄影，按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 原样保留。各文件页见总表。R12 的作者和版本参见[编辑历史](https://zh.wikipedia.org/w/index.php?title=苏嘉铁路&action=history)，保留原条目署名和许可。项目未给第三方材料统一重设许可。

[osm.json](../maps/osm.json) 包含 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的选取数据，依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。O1 表示江苏和浙江两份 Geofabrik 分省数据合用，源数据时刻为 2026-12-25T21:21:35Z。各省下载链接指向滚动更新版本。复算本版使用随附选取数据即可。

若要重做选取，在单独工作目录放置 jiangsu.pbf 和 zhejiang.pbf，安装 Python 包 osmium，分别用 [extract_osm.py](../scripts/extract_osm.py) 加参数 jiangsu、zhejiang 生成两个 JSONL，再在同一工作目录运行 [select_osm.py](../scripts/select_osm.py)。该脚本按名称、地理窗口和指定 ID 选取要素，会写入项目 maps/osm.json。新版本中要素可能拆分或改名，先核对原始哈希及要素 ID。

## OSM 全线图与交互地图

[内置底图](http://127.0.0.1:8000/source/sujia/maps/osm_base.png)根据 O1 两省 PBF 裁剪、简化并自行配色，保留现代水系、绿地、建成区、道路和铁路。[制图脚本](../scripts/osm_background.py)与[交接文档](../HANDOVER.md)记录数据范围及复现方法。底图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。交互版默认调用 OpenStreetMap 标准瓦片，未随库打包在线瓦片。

交互地图使用 [Leaflet 1.9.4](https://leafletjs.com/) 和 [BSD 2-Clause 许可证](../scripts/leaflet/LICENSE)。脚本目录包含来自 unpkg 的 [JavaScript](https://unpkg.com/leaflet@1.9.4/dist/leaflet.js)、[CSS](https://unpkg.com/leaflet@1.9.4/dist/leaflet.css) 和[许可原文](https://unpkg.com/leaflet@1.9.4/LICENSE)。构建时复制许可、样式和脚本。

## 王江泾至嘉兴补充

H7、H7a 为中央研究院图层与同名系列目录，H8、H9 为日本东北大学外邦图。[嘉兴专题](../research/jiaxing/README.md)列出局部截图、分块 URL 及哈希、读图与误差。[H10](1936-rail-2-3-p55-65.pdf)为 Wikimedia Commons 民国期刊同卷下一期的相关页。R17 增补网页标点，R21、R22 补充旧站方位及遗存信息。现代影像仅用于对读，不随库分发。H7 图层版权归中央研究院，未经许可不得用于商业用途。

## 在线卫星底图

选择「卫星影像」按当前视口加载 [ArcGIS World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)。Powered by Esri · Esri, Vantor, Earthstar Geographics, and the GIS User Community。项目不分发影像瓦片。[桥北荡核对记录](../research/tenk/hd/README.md#卫星影像核对)给出影像时间、位置、像素读数及误差。蓝绿色现代水岸数据来自 O1-jiangsu，© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。
