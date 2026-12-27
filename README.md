# ClosedRailwayMap · 旧铁路地图

[项目交接手册](HANDOVER.md) · [旧铁路地图复原手册](resources/historical-map-methods.md) · [废弃铁路地图调研、数据抽查与建站建议](resources/abandoned-railway-maps.md)

[交互地图（需访问权限）](https://sujia-atlas.redlarch2049.chatgpt.site)默认在现代底图上显示[全部线路](railways.json)。从目录选线路，或点击地图上的线条和车站，打开该线的详情。切换线路、返回「全部线路」、切换底图或开关图层时，保持当前地图中心和缩放级别。用「全线」或右上方的范围按钮重新查看全貌。

拖动或缩放地图后，地址栏会自动更新。复制网址即可在同一位置打开，例如[笕桥横塘](http://127.0.0.1:8000/?lat=30.335713&lon=120.215707&z=17#hhy-ten-hengtang)。`lat` 为中心纬度，`lon` 为中心经度，`z` 为缩放级别（2至19）。经纬度使用WGS84，保留六位小数。井号后仍是线路或图幅书签。网址不保存临时调整的图层顺序和透明度。

总览、线路详情与分段 KML 共用[确信度配色](resources/grades.json)。蓝色 B 表示较有依据，橙色 C 表示走廊推定，红色 D 表示待核。选线后其余线路转为灰色，点击灰线即可切换。

图层列表顶部是以所选铁路命名的线路层和灰色的「其他路线」。关闭线路层会隐藏该线及站点，单独把线路不透明度调至 0% 可保留站名。历史地图分为「重要参考」和「其他参考」。按线路进入时，前者全部显示，后者隐藏并折叠。点眼睛可开关单层或整组，选中参考图后，点击整行引文可打开来源网站。万分一图的引文随所选图幅更新，缺少单幅记录时链接到馆藏图集。单图直达链接只开启指定的参考图。拖动左侧手柄或选中后按 ↑ ↓ 排序。点「编组」勾选多层，可统一调节组的不透明度。点图层名切换定位和配准检查，顺序保持不变。主线调到 0% 时仍可单独核对站点与旧图。

## 本地启动

在仓库根目录运行 `python3 serve.py`，打开 [本地地图](http://127.0.0.1:8000/) 或 [沪杭甬铁路](http://127.0.0.1:8000/#route-huhangyong)。按 Ctrl+C 停止。首次切图需要 Python 3.10 以上和[制图依赖](sujia/scripts/requirements.txt)。已有缓存时可直接启动，日常浏览无需连接网盘。首次切图和重建需要按[原件配置](HANDOVER.md#制图原件)连接 OpenList。改过配准或扫描件后用 `python3 serve.py --rebuild`。详见[启动和验收](HANDOVER.md#构建和验收)。

## 苏嘉铁路　吴县— 嘉兴

[直接查看苏嘉铁路](https://sujia-atlas.redlarch2049.chatgpt.site/#route-sujia) · [分段 KML](sujia/output/sujia_detail.kml) · [主线 KML](sujia/output/sujia.kml) · [GPX](sujia/output/sujia.gpx) · [全线静态图](sujia/maps/sujia_osm.png) · [资料与下载](sujia/README.md) · [工作交接](sujia/HANDOVER.md)

1936 年通车，沿线八站。文献里程 74.440 公里，模型长 74.231 公里，采用 WGS84。苏州至吴江站仍缺覆盖正线的万分之一图，北段为推定。

选中苏嘉铁路后，展开「分段证据」可按区间定位并查看判断依据。详情默认叠加[江浙联界图 16 幅](sujia/research/joint/README.md)，北起吴江县城，南至嘉兴。再叠加[浙江清绘图 8 幅](sujia/research/tenk/scans/README.md)可在同一位置比较图面。[目录对照](sujia/research/atlas/README.md)列出盛泽、王江泾两组同格图的馆藏日期。

[水系配准和铁路中线对照图](sujia/research/review/README.md#图面示例)选取六处同位小窗。网页可在「显示选项与配准偏差」中勾选「细线核对」，查看轨迹与旧图股道的贴合程度。

点「仅现代底图」暂时隐藏历史图层，点「恢复旧图」回到之前的叠加状态。点「还原默认」可重置分组、顺序和不透明度。核图时，可在 OSM 街道与卫星影像之间原位切换。对照[桥北荡卫星影像与 OSM 水岸](https://sujia-atlas.redlarch2049.chatgpt.site/#satellite-qiaobei)时，蓝绿色线表示 OSM 水岸。图幅菜单平移至选中图幅。「查看整幅」「查看整图」和「全线」用于主动调整视野。

现代底图 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。其他图件来源和许可见[资料说明](sujia/references/README.md)。

## 沪杭甬铁路　民国旧址核对

[站址和分期](huhangyong/README.md) · [直接查看沪杭甬铁路](https://sujia-atlas.redlarch2049.chatgpt.site/#route-huhangyong) · [KML](huhangyong/output/huhangyong.kml) · [GeoJSON](huhangyong/output/huhangyong.geojson)

[分段表](huhangyong/research/sections.csv)列出 32 段主线，合计 346.405 公里，另列上海北进路 16.270 公里、闸口旧线 1.330 公里及宁波站场南端 0.862 公里。标出 48 处站址与 6 处参照地物。见[上海两条进路与指南双向里程](huhangyong/research/guide.md)。站数按图中标出的历史站址统计，含推定站址。上海南站至日晖港、新桥西至嘉兴南侧、[临平至闸口有图段](huhangyong/README.md#临平至闸口)及百官站至湾头西北、[湾头至宁波江北](http://127.0.0.1:8000/#hhy-ningpo)按旧图绘制。见[杭曹段十站核对](huhangyong/research/hangcao/README.md)、[浙东核对记录](huhangyong/research/east/README.md)和[五万分之一图](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-east-S4)。1937 年西岸曹娥与东岸百官之间仍需渡船，轨迹在此断开。

[上海南站](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-port) · [松江旧站](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-joint-009) · [嘉善清绘图](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-ten-045) · [杭州城北](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-ten-101) · [曹娥江两岸](https://sujia-atlas.redlarch2049.chatgpt.site/#hhy-banks) · [GPX](huhangyong/output/huhangyong.gpx)
