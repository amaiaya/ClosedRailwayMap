# 馆藏图目与五万分之一地图

[馆藏目录 CSV](catalog.csv) · [江浙联界](../joint/README.md) · [浙江清绘](../tenk/scans/README.md)

两套图的目录日期按各幅记录。以下两组同格图可在网页中原位切换。

| 地点 | 1936 年 10 月《江浙聯界地形圖》 | 1937 年《浙江一萬分一地形圖清繪圖》 |
|---|---|---|
| 盛泽 | [B-3084-0861-5_t145](https://map.rchss.sinica.edu.tw/detail/bbe593164419810f60eeed2c669a3362/) | [016061 · 4 月 · B-3082-0021-34_t036](https://map.rchss.sinica.edu.tw/detail/cb339f1afd5fbfc05f3b183249e69fd4/) |
| 王江泾 | [B-3084-0861-5_t131](https://map.rchss.sinica.edu.tw/detail/156ef1fa3c515a2bf52ea1a6a9400591/) | [016062 · 6 月 · B-3082-0021-34_t037](https://map.rchss.sinica.edu.tw/detail/044dfa525d9fbad5228f87110803bdbe/) |

[馆藏清单](catalog.csv)精选 48 条，42 条一万分一、3 条二万五千分一、3 条五万分一。同名不同版单列，日期星号沿用原记录。检索词包含江浙聯界、盛澤鎮、王江涇、平望鎮、八坼、吳江縣城、嘉興、浙江一萬分一地形圖清繪圖和图号。每笔均以识别码复核详情。并非全套图目。

[图资申请说明](https://map.rchss.sinica.edu.tw/mysite/about/4/)要求注册、开通账号并写明用途与使用范围，是否批准由馆方决定。[2026 年 1 月申请规范](https://gis.rchss.sinica.edu.tw/documents/地圖整合查詢系統申請規範2026v1.pdf)区分阅览与另行授权。若需在公开网页叠图，应明确询问配准、裁图、图砖展示和再发布权限。未代为提交申请。

## 江苏图与浙江图

同时开启「江苏 1∶5 万」和「浙北 1∶5 万」，选中下层后点 ↑ 可交换上下层。两幅五万分一图上王江泾附近的铁路过河位置相差约 0.9 公里，详见[读图示意](crossing.svg)。主线采用万分之一图。

[构建代码](../../scripts/jiangsu.py)用[完整图幅的 120 块来源及指纹](full-tiles.txt)重建 CCTS 平望镇图幅。第 14 级原始像素范围为左上 (3501079,1719207)、右下 (3503991,1721467)，不含右及下边界。与下文 25 块样区重叠的文件逐一核对了 SHA-256。先将原像素转入样区坐标，再按六点相似变换进入浙江图，对照修订版 H7 变换一次重采样至 Web Mercator。整幅保留，外接框余角透明。控制点集中在盛泽至王江泾，图边是外推。两图互相贴合的程度不能代表它们和现代地物吻合的程度。

## 可直接复核的江苏图 H16

[江苏省五万分一地形图](https://gis.sinica.edu.tw/showwmts/index.php?l=China_50K_Jiangsu&s=ccts)与[浙江图](https://gis.sinica.edu.tw/showwmts/index.php?l=China_50K_Zhejiang&s=ccts)取自中央研究院 CCTS。可直接打开江苏图的[盛泽镇北](https://gis.sinica.edu.tw/ccts/file-exists.php?img=China_50K_Jiangsu-png-14-13679-6720)、[运河西岸及过河处](https://gis.sinica.edu.tw/ccts/file-exists.php?img=China_50K_Jiangsu-png-14-13681-6721)和[王江泾东岸](https://gis.sinica.edu.tw/ccts/file-exists.php?img=China_50K_Jiangsu-png-14-13682-6722)。各自的在线瓦片坐标有明显偏移，不可直接套到现代图上。确切测绘和修订年代待核，两图可能沿用相近底本。

1. 按[江苏图瓦片索引](tiles.txt)将第 14 级 13678–13682 列、6718–6722 行 25 块按原宽高 256 像素排好。坐标原点取拼图左上向右 155、下 395 像素。浙江图坐标原点为 [H7 整图](http://127.0.0.1:8000/source/sujia/research/jiaxing/sheets.webp)左上向右 635、下 80 像素。向右、向下为正。
2. 在[同名地物表](ties.csv)选 6 处水系地物拟合旋转、统一比例和平移，其余 4 点留查。未用铁路线或过河点配准。检查点误差约 6、3、9、48 像素。最后一处在运河东岸，可能认错支流或两图河口本来就不同，保留疑点。
3. H7 取既有交点 (815,486)。H16 黑白相间的铁路在西岸南下，中途受图中文字遮挡，按前后线段推读交点约 (855,610)。按 H7 现有变换和北纬 30.90° 折算每像素约 7.95 米。两点直距约 941 米。逐一删去拟合点重算为 877–973 米。沿遮挡段将交点前后试移约 20 像素，结果约 812–1078 米。以上是敏感性检查，不构成实地精度或统计置信区间。图中浅蓝水系为示意，数值按脚本坐标计算。
4. 在 sujia 目录运行 `python research/atlas/compare.py` 可离线重绘和复算。H16 线迹是按图面抽样的示意，不输出导航轨迹。前次 41 米指模型和 H7 的过河点间距，本次约 0.9 公里指 H7 和 H16 的差异。两个比较不能混用。

## 日军档案 H13 已读图

[日本防卫研究所藏，JACAR C11111085600](https://www.jacar.archives.go.jp/das/meta/C11111085600) · [阅览器](https://www.jacar.archives.go.jp/das/image/C11111085600) · [文件校验值](archive.sha256)

第 114 师团作战资料《第３図 嘉興－平望鎮－南潯鎮間地誌図》。项目提供的 ZIP 内 0001 是分拍说明，0002 为上半张，0003 为下半张。两幅均为 1191 × 842 像素，中间有大片重叠，同一转弯只算一次。档案索引号与图像文件名前缀不同。

指北箭头下比例尺疑为 1∶100,000，数字模糊。沿平望、盛泽到嘉兴可追踪带横短划的线，盛泽旁向东再折南。结合嘉兴站外通往上海和杭州的相同符号，判断为铁路。不能把粗黑的汽车道或江南大运河当成铁路。图中没有足够细节辨别两处候选桥址。

第三条注记特指平望至湖州间比例拉长，不能把它推广成盛泽至嘉兴的定量改正。仅用本图核对走向。此前 403 是当时从项目环境访问的结果，现已根据提供的档案更新判断。仓库只记来源、核验值和判读，不转发上传的扫描件。

## 苏州至吴江站

2026 年 12 月 26 日核对馆藏目录及地图114图目。以下五笔见[清单](catalog.csv)，均未取得图面，未用于拟合。

- [吳江城北](https://map.rchss.sinica.edu.tw/detail/51ecd02536c5f7a9bec39e8505c485d9/)是浙江省陆地测量局《江浙聯界地形圖編稿圖》t002，1936 年 10 月，1∶10,000，56.9 × 29.2 厘米。同册另有 [t001 吳江縣城](https://map.rchss.sinica.edu.tw/detail/259eb576fcbae8fee0330dc4abfffcb0/)。优先核查 t002 南缘与[联界图 t137](https://map.rchss.sinica.edu.tw/detail/18812c2527818d718189a74a737a35df/)的接边、吴江站和入站曲线。地图114的[146 幅接图表](https://www.ditu114.com/zb_users/upload/2025/06/202506201750390602209063.jpg)未列城北图。
- 《吳縣城市圖》[a](https://map.rchss.sinica.edu.tw/detail/ee8f6d161bed520a8958db2ff0281072/)、[b](https://map.rchss.sinica.edu.tw/detail/a363107b2b5a99fb6ea44c2c755f832c/)、[c](https://map.rchss.sinica.edu.tw/detail/5ec4cda716673d0ba23dbd9753cb89a9/)、[d](https://map.rchss.sinica.edu.tw/detail/aa349aed2ff44fa56eaf5693020e7d84/) 为 1947 年 10 月江苏省地政局测量队万分之一城市图。地图114的[江苏省城市图](https://www.ditu114.com/ditu/796.html)第 12 至 15 项同名同年，另见[图表](https://www.ditu114.com/zb_users/upload/2025/09/202509251758807797350482.jpg)。可查苏州站场、城东路基及水网，需核实图内保留了哪些铁路遗迹。
- 相门、葑门、尹山、宝带桥、吴淞江口至松陵的万分之一连续地形图尚未核实。可用中研院的[1938 年苏州地图](https://gis.sinica.edu.tw/showwmts/index.php?l=Suzhou_1938&s=suzhou)、[1940 年五千分一吴县城厢图](https://gis.sinica.edu.tw/showwmts/index.php?l=Suzhou_5K_1940&s=suzhou)核对城区，或查地图114[江苏五万分一图](https://www.ditu114.com/ditu/1006.html)第 71、72 项《吴县城》《吴江城》。
