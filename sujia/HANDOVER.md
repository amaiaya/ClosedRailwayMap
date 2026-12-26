# 苏嘉铁路旧线复原工作交接

## 换设备从这里开始 · 2026-12-26

在 **amaiaya/ClosedRailwayMap 的 main** 上续做，项目目录为 sujia。不再写入 Map。若只看线路，直接打开 [主线 KML](output/sujia.kml) 或 [新版对照图](research/tenk/sheets.svg)。做下一轮考证前先读 [H19 配准与接图说明](research/tenk/README.md) 和 [验证记录](research/validation.md)。早期专题保留了原来的结论，当前坐标以 alignment.csv、stations.csv 和本次输出为准。

### 从干净副本验证

以下命令适用于 Bash、Git Bash 或 WSL。只取一层历史即可开始。已克隆的副本先检查本地修改，在 main 上快进更新即可，无需重复克隆。

```bash
git clone --depth 1 https://github.com/amaiaya/ClosedRailwayMap.git
cd ClosedRailwayMap/sujia
sha256sum --quiet -c SHA256SUMS
python -m venv ../../sujia-venv
source ../../sujia-venv/bin/activate || source ../../sujia-venv/Scripts/activate
python -m pip install -r scripts/requirements.txt
python scripts/tenk_check.py
python scripts/audit.py
git status --short
```

Windows 上若 Git 自动改为 CRLF，先用 `git -c core.autocrlf=false clone --depth 1 https://github.com/amaiaya/ClosedRailwayMap.git` 克隆以便逐字节校验。预期简版 2675 点，73.907600 km，盛泽 53.116 km，王江泾 59.596 km。tenk_check.py 比较本轮交点与当前输入，后续换线后需保留这份基线，并为新版本更新校验目标。

### 高清图接收与待查资料

1. 已从 137 幅浙江清绘图中选出 [8 幅原尺寸 WebP](research/tenk/scans/README.md)，含 029、030、036、037 的高清版。见[原件与入库文件清单](research/tenk/scans/manifest.csv)。当前线路仍基于宽 1536 像素的四幅副本。重做配准前先核查图框，勿将分享链接、提取码、登录信息写入仓库。
2. 先核 37 南部淡线，向南接《下睦港》017062，再查清绘图 21、50、01、64。向北补《五景村》014061、平望及西邻图，江苏段需续查到吴江、苏州。详见[图册对照](research/tenk/catalog.csv)。按内图廓和过界水系验接，独立留检查点，报告误差。不得把已画的铁路当作控制点。
3. 本轮改动从北斗桥附近 B65 至王江泾南 J01，涉及相邻圆曲线。图面重读约 11.47 km。37 最后约 1.6 km 淡线、跨运河桥轴和两站站房都待核。过河点 WGS84 经度 120.707554、纬度 30.897035。新证据优先核查这些位置，勿为追齐文献长度移动线路。

### 接续网页与控制仓库大小

- 原账号的私有站点「苏嘉铁路 · 历史地图对照」已发布本版，网址末尾加 `#tenk` 进入万分之一图。支持切换上版线、9 处检查点和两种不透明度。网页与 GitHub 分开发布，推送 GitHub 不会自动改站点。继续用多文件目录，不生成单文件内嵌版。
- 只改线位可直接用仓库数据。若需离线重建相同图层，从原账号私有站点根目录保存 `ten.webp` 和 `h16.webp` 到仓库根的 `dist-cache/layers/`。在 sujia 下执行下列命令。脚本核对两个文件的指纹与配准范围。若更换旧图、调整配准或控制点，请重新生成相应图层，不要复用旧缓存。自备四张原始副本时可按 H19 说明设置 SUJIA_10K。高清原件必须重取图框坐标。
- 原图、压缩包、下载瓦片放仓库外或根目录 dist-cache/。提交取点、变换、资料索引、必要图件、脚本和轨迹。站点构建结果在 dist/，不入库。核对提交前后体积可用下方命令，第一项按当前提交的文件字节求和，第二项含本机 Git 对象，浅克隆不代表远程全历史。

```bash
SUJIA_LAYERS=../dist-cache/layers python scripts/webmap.py --out ../dist
git ls-tree -r -l --full-tree HEAD | awk '{s+=$4} END {printf "%.2f MiB\n",s/1048576}'
git count-objects -vH
python -m http.server 8000 --bind 127.0.0.1 --directory ../dist
```

本地访问 [万分之一叠图](http://127.0.0.1:8000/#tenk)。对照「上版线」、运河桥、盛泽站和王江泾三个定位按钮，核对下载 KML 与 output/sujia.kml 相同。

## 历次复核入口

[嘉兴老城局部校正与七处河道偏差](research/jiaxing/town.md) · 在「苏浙叠图」或「浙江旧图」中点「嘉兴老城」，再切换「老城微调」。局部变形仅供对照，保留原整幅配准和主线。 在 sujia 下运行 `python scripts/town.py` 复算。逐点留一检验没有改善，请勿用河道偏差替代铁路定位精度。

**接手时先看** [OSM 全线图](maps/sujia_osm.png) · [盛泽旧图测距](research/shengze/README.md) · [25 段选线依据](research/lengths.csv) · [来源总表](references/index.csv) · [逐段研究笔记](research/README.md)

交接日期为 2026-12-26。本次基线为 [915f283](research/tenk/baseline.csv)。嘉兴专题的早期对照为 [be50bc7](https://github.com/amaiaya/ClosedRailwayMap/commit/be50bc7f9a68b6e4c7efa9b5d0a4159224137da3)。本次迁移保留了初版、OSM 版、嘉兴修订版三个项目快照。独立仓库中的项目目录为 sujia/。下文命令均在该目录执行。

## 1. 当前能交付到什么程度

目标是复原 1936 年苏嘉铁路通车时，从吴县站到嘉兴站的一条连续正线，供历史地图叠加及个人轨迹补绘。两端取站场内的估计里程基点。没有尝试还原道岔群、每条到发线或后续规划线。

**优先复核王江泾南端。** [万分之一图修订记录](research/tenk/README.md)给出 7 个控制点、9 个检查点和 75 个取点。先补下睦港、五景村，核查王江泾镇淡线。盛泽站至 H7 图上线迹约 1242 米，较大比例尺的 29 图可辨站场双线，采用后者。王江泾至嘉兴的模型站距仍短 507 米。

| 检查项 | 基准 | 解释 |
|---|---|---|
| 主线 | 2,675 点，73.907600 km | 按 WGS84 椭球累加，水平距离。轨迹采样密度不能表示定位精度。 |
| 文献 | 8 站，累计 74.440 km | R01、R12 可能同源。初步选线已经参考过这些里程，不能再把它们当成独立验证。 |
| 可信度 | B 约 11.45 km，C 约 54.84 km，D 约 7.62 km | 只表达手头证据强弱，未估计统计置信区间。站点等级与区间等级分开。 |
| 文件 | 简版单线，详版 25 段、8 站、9 个参照点 | 两种盛泽方案单独比较，切勿拼成环线。未实测世界迷雾导入。 |

## 2. 证据如何转为线路

### 先辨别资料的对象和年代

先看[史料页码索引](references/README.md)，再按编号回到原件。H1 是通车同期材料。第 47 页给出葑门改相门和平望改用单曲线的依据，能约束站序、曲线类型，不能读出曲线要素。H2 的 76 公里和 83 座桥涉及公路。H3 的 1947 年图实际是汽车旅行指南。H4–H6 供检查地形，F3 是战时示意图。上述材料没有提供可直接逐点描摹的铁路中心线。

地方文史用于限定方位，遗址资料用于找今天仍能识别的地名。R05 尤其重要，可从[吴江政协 PDF](https://www.wjzx.gov.cn/Upload/News/file/20221213131358104.pdf)的文件页 231–232 和 297 开始。若链接更新，以文章作者、标题、页码和索引中记录的 SHA-256 复查。总表中未附原件的条目需回到来源查看，有些仅获得检索摘录。

### 再区分已知地点与估计线位

1. 把每条文字记录拆成地物、东南西北、距离、记述年代。例如“云龙大桥西堍南北两侧”限定一段岸线，不能直接产生两座铁路桥的中心坐标。
2. 从 OSM 的 O1 数据、[现代影像视窗](imagery/views.csv)和地名表找仍能辨认的地物。高德图层判读要做坐标转换，详见[影像说明](imagery/README.md)。没有把重建公园展示轨道、站碑发现地、今天的公交车站自动当作旧站。
3. 把可复查的地物放在 [landmarks.csv](research/landmarks.csv)，把站址描述和历史里程放在 [input.csv](stations/input.csv)。地物与铁路的距离尚不明确时，让线路从附近经过，保留偏移。尹山南和群铁村东两个过河点为模型与现代航道的计算交点，不能拿它们反证线位。
4. 用 59 个端点和切线交点构造 [alignment.csv](research/alignment.csv)，在 [segments.csv](research/segments.csv) 中按控制点 ID 记录分段依据。每段起于上段末点，首段从 S0 起。R 表示地方资料等文字来源，H 表示旧刊及历史地图，V 表示现代地图影像，O1 表示两省 OSM 数据。每段原始注释与来源随详版 KML 一起输出。
5. [geometry.py](scripts/geometry.py) 在局部横轴墨卡托平面上构造直线与相切圆弧。半径是试拟值，切线长度合计超过相邻间距的 99% 时缩小半径。弯道 ID 对应弧中点，切线交点可能在线外。查最终站点请用 [stations.csv](stations/stations.csv)，不要直接把控制点表当作轨迹。

### 四段重点决策

| 控制点范围 | 采用的解释 | 保留问题与可推翻它的证据 |
|---|---|---|
| S0–S2 吴县至吴江 | R02 支持官渎里南折和东环路路基。R03 限定工农路供电设施北侧。以尹山南换岸运算连接两段。 | 吴江前一区间长 335 米、后一区间短 229 米。先查送变电设施是否迁址，再找运河旧桥，不能只凭两段的差值移动站点。 |
| S2–S4 吴江至平望 | R04、R05 约束云龙大桥西堍。取八坼大桥西侧，进平西新村一带。 | 旧桥和现代桥头是否同址待核。平望北侧现代水面与线位重合约 165 米。优先找旧河道与路基相交的实景。 |
| S4–S6 平望至王江泾 | 以北斗桥、盛泽旧镇北侧、史家浜炮楼、北虹路为顺序。将 75 号桥炮楼和运河交点分开处理。 | 北斗桥有 64、65 两种编号说法，B65 仅是 ID。盛泽站保留两案。炮楼与桥轴关系待测。 |
| S6–S7 王江泾至嘉兴 | H7 约束沿河段，取 J03a 附近向东南折出，沿东方路向车站河、勤奋路和嘉兴旧站东北端接入。 | 14.819 km 的文献站距复原出约 14.312 km。秋泾桥标点仅作对照，桥轴和道岔未实测。 |

### 盛泽南北案的前期取舍（下表为 H19 前的历史数据）

[七轮试线](research/trials/results.csv)都按同一版算法重算，行名为输入文件名，列 w 后的数字对应现代水面要素。先以 01 的站序和街区为起点，02–05 处理穿水、弯道及平望进站。06 代表北案，07 试探南线，最终 alignment 沿桥北荡南缘修正。水面 w347401105 中的重叠长度从 07 的 322 米降至不足 80 米。现代水面会变化，这个指标只用来发现疑点。

| 方案 | 盛泽站模型里程 | 与文献差值 | 取舍 |
|---|---:|---:|---|
| 06 北侧 | 53.175 km | −86 m | 里程略优。但相对今中和桥向东偏约 1.6 km。R15 还表明盛泽汽车站参照地块发生过变化。 |
| 前版南侧 | 53.356 km | +95 m | 离中和桥约 0.6 km，主要偏北，更合 R05 所记的桥东岸以北。R08 的如意桥、豆腐港提供辅助方位。 |

两案绝对里程差仅相差 9 米，无法靠这个数字选出站址。找到带旧站的地籍图、老汽车站位置或桥梁台账后再比较。交互图中的紫色虚线取自 [06.csv](research/trials/06.csv) 导出的比较 KML，未写进简版轨迹。

本轮 S5 改取 29 图上双线中点（53.116 km），站房未定位。上表仅保留早期方案比较。取点和圆曲线输入由 scripts/tenk_check.py 校验。设置 SUJIA_10K 可载入自备的四张图，详见 [H19](research/tenk/README.md)。

## 3. 如何用地图复查

- [静态全线图](maps/sujia_osm.png)按 32 米/像素绘制。底图由江苏、浙江 OSM 数据裁剪、简化，现代水系、道路与铁路保留作参照。线色表示证据等级，站牌数字为文献公里。为方便阅读，地名标注做了避让。不能根据图片像素反推精确坐标。
- 网页选择「盛泽对照」查看实读的 H7 线迹与现有模型。用「图层」另开北案，再开启「参照地物」核对中和桥和炮楼。选择车站可看坐标，点线可看依据。按「嘉兴对照」可见上版、旧图直接配准线及秋泾桥网页标点。按「全线」返回并隐藏对照。
- 内置底图是有限范围的概览，放大后会模糊。需要街道级对照时，可联网开启「在线 OSM」，这会向 OSM 请求当前视窗的瓦片。在线地图随时间更新，和归档底图可能有差异。
- 在 GIS 中用 [sujia.geojson](output/sujia.geojson) 按 geometry 类型分开加载线与点，再叠加待验证地物。比较距离用米制投影，坐标轴始终按经度、纬度。局部投影参数见 [geometry.py](scripts/geometry.py)。

### 历史地图叠加

**[1∶1 万图修订与接图目录](research/tenk/README.md)** · [判读 KML](output/shengze_10k.kml)。盛泽站西北反弯、站场和运河桥位已修订。9 个地物检查点的均方根偏差 40.7 m，王江泾南仍有约 1.6 km 淡线。载入四张扫描图后可选「盛泽至王江泾 · 1∶1 万」，点「上版线」对照。旧图与主线不透明度独立调节。

![万分之一图接边及修订对照](research/tenk/sheets.svg)

最新变换见[嘉兴复核与日本地图查核](research/jiaxing/registration.md)。先执行 python scripts/registration.py 重算 13 组对照，再执行 python scripts/webmap.py。H7 默认用 revised.csv 的 10 个控制点，网页可原位切回原表 9 点。新增 1936 年 3 月县城图，以 city.csv 独立配准。进站弯道五个试读点支持现有走向，未据此移动主线。已查阅 JACAR C11111085600 上下半图。请先读[两套五万分一图的过河分歧与一万分一馆藏目录](research/atlas/README.md)。优先查 016061 盛泽镇和 016062 王江泾镇，核对 1936 年版和 1937 年清绘图。

[historical.py](scripts/historical.py) 从两张 AMS 原图读取东经 120°30′、120°45′ 与北纬 31°、31°15′ 或 30°45′ 的交点。对各幅经纬网做双线性插值，再按 Web Mercator 像素逆采样，沿北纬 31° 拼接。两图下边注均标 4-59，指印刷日期。局部纸张变形、旧测量基准和外插均会造成偏差，未用 AMS 公路线校准轨道。

[嘉兴南北两幅](research/jiaxing/sheets.webp) 用图幅格网拼接。[原始分块清单](research/jiaxing/sheets.csv)包含 132 个分块，中央研究院 CCTS 图像保留原版权，用于非商业历史研究。旧版 corridor.webp 仅用于复核上版裁切。新版按 [jiaxing.py](scripts/jiaxing.py) 的原控制点原点换算两幅全景的像素偏移，再按相似变换逆采样到 Web Mercator。具体范围、误差和选型见[嘉兴专题](research/jiaxing/README.md)。有原始分块时，执行 python scripts/historical.py --tiles 分块目录 可校验并重新生成全景。日常构建无需重取瓦片。用 python scripts/jiaxing_background.py 地图目录 可由两省 PBF 重建两幅全景下面的现代底图。

[scripts/webmap.py](scripts/webmap.py) 向仓库根目录下被忽略的 dist/ 输出站点，也可通过 --out 指定部署目录。网页、Leaflet、地图数据、WebP 底图和下载用 KML 各为独立文件。使用静态站点服务发布整个输出目录，仓库仅维护模板和构建输入。默认显示现代 OSM，选择旧图后请求对应图幅，嘉兴局部底图按视窗和缩放级别加载。用 #shengze、#h7、#city、#station 可直达原有专题。#h16 显示平望镇整幅，#compare 对照盛泽至王江泾两图，#bridge 定位过河处。H16 以修订版 H7 为底配准，未用于修改 KML。

首次构建会从 CCTS 读取 120 块江苏图瓦片，校验后缓存在仓库根目录 dist-cache/jiangsu/，不入库。用 SUJIA_H16_CACHE 指定已有的瓦片目录可离线构建。若来源内容改变，核对新图和旧图差异后再更新指纹。见 [江苏整幅与万分之一图的新来源](research/atlas/README.md)。

## 4. 重跑与修改

建议在独立分支保留原版，先验证校验清单，再复算。Python 3.12 环境中使用 Noto Sans CJK 的 Regular、Bold 两个 TTC 字体。Linux 默认目录为 /usr/share/fonts/opentype/noto，其他目录用 NOTO_CJK_DIR 指定。

```bash
sha256sum -c SHA256SUMS
python -m pip install -r scripts/requirements.txt
python scripts/build.py
python scripts/audit.py
python scripts/jiaxing.py
python scripts/jiaxing_map.py
python scripts/map.py
python scripts/osm_map.py
python scripts/shengze.py
python scripts/tenk.py
python scripts/tenk_check.py
python scripts/webmap.py
```

| 任务 | 修改入口和依赖 | 生成结果 |
|---|---|---|
| 调整主线 | research/alignment.csv、research/segments.csv、stations/input.csv | build.py 重写 output、分段长度及站点结果 |
| 补充参照物 | research/landmarks.csv、references/index.csv | 同步审查 audit.py 的点数、osm_map.py 的注记索引、webmap.py 的数量检查 |
| 新增试线 | research/trials/ 下两个数字命名的 CSV，保留 S0–S7 | audit.py 生成试线比较、过水记录和验证报告。若更换北案，需同步调整 build.py 与 map.py 中的 06.csv |
| 更新静态图 | maps/osm_base.png 与 output/sujia.geojson | osm_map.py 输出 sujia_osm.png。换线后复查标注偏移，避免站牌遮线 |
| 更新交互图 | scripts/webmap.html 模板、scripts/leaflet、底图、GeoJSON 和比较 KML | webmap.py 将底图校正到 Web Mercator 后输出多文件站点，发布 dist/ 内容 |

**只改线不需要重新取 OSM。** 现代水系校验用 maps/osm.json，制图用 maps/osm_base.png，两份数据用途不同。若需要重建底图，下载 O1 两省 PBF 并按[来源总表](references/index.csv)核对哈希，放进同一目录并命名为 jiangsu.pbf、zhejiang.pbf。用 Python 3.12、osmium 4.4.0、Shapely 2.2.0 运行下列命令，随后重跑两种 OSM 制图脚本。

```bash
python -m pip install osmium==4.4.0 "shapely>=2.1"
python scripts/osm_background.py /path/to/pbf
```

如需替换校验水系，按[选取说明](references/README.md)重建 osm.json，并复查要素 ID 是否仍可用。两省下载地址会滚动更新，当前版本没有归档整省 PBF。更新任一底图时记录快照日期。交互图自带 Leaflet 1.9.4，保留[许可证](scripts/leaflet/LICENSE)。底图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。

## 5. 下一轮优先查什么

1. **嘉兴北郊及站场**。检索旧站配线图、东方路修筑前地籍、车站河桥梁记录和带里程的桥梁表。若取得一个新桥位，先把 14.819 km 分成两段独立比较，定位是哪一端出现缺口。
2. **盛泽**。找中和桥、豆腐港、老汽车站及站前道路同框的地图。先核对桥名沿革，分别计算南北案到新地物的距离，保留未被采用方案的版本和理由。
3. **尹山、云龙大桥及史家浜**。争取取得桥台实测坐标与桥轴方位。桥台一般成对，单个炮楼、纪念碑或现代桥头不能确定桥轴。
4. **旧图配准**。以[本轮记录](research/jiaxing/README.md)为起点，补查 H7 单幅修测年。保留原图、图号、比例尺、年代、许可和来源。用分布在图幅各处的稳定地物配准，另留未参与拟合的检查点，记录控制点表、投影、变换方法和检查点残差。避免把本次推算的站点作为独立检查点。

## 6. 提交前检查

- 复查七段站距的符号和最大偏差，保留[水系表](research/crossings.csv)中未解决的交点。变更水系或站数时先查明断言失败的原因。
- 校验主线连续、无自交、主线各格式逐点一致。检查两端站场、盛泽两案及 75 号桥一带的细部。新线若与旧成果不同，更新 README、研究记录和地图说明中的数字。
- 在本目录重建清单并检查 Git 差异。只包含项目文件，先移走个人缓存、私密资料和未获许可的底图。提交后回读主线、README、地图和交接文件。

```bash
find * -type f ! -path '*/__pycache__/*' ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS
git status --short .
```
