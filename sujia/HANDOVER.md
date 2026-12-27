# 苏嘉铁路复原工作交接

在本地 ClosedRailwayMap 的 sujia 目录操作。先检查工作区和 [SHA256SUMS](SHA256SUMS)。扫描件、历史地图及 OSM 数据均有各自的来源和使用条件，见[来源说明](references/README.md)。网页保持私有。生成站点位于仓库根目录 dist，缓存位于 dist-cache，两者均不纳入 Git。

## 线路和证据

[主线](output/sujia.kml)有 2689 点、28 个分段、8 站、10 个参照点，长 74.231312 公里。文献与模型见[分站表](stations/stations.csv)。勿按总里程强制拉伸。优先核查[苏州至吴江站万分之一图](research/atlas/README.md#苏州至吴江站)，尤其尹山跨运河桥轴与松陵北站场。嘉兴站接轨里程与道岔仍需工程图。

[线路输入](research/joint/tangents.csv)按里程递增。WGS84 行的 x、y 为经纬度，H20、H21 行为各自图幅的 1200 × 940 局部坐标。西侧加绘允许负横坐标。修改后运行 `python scripts/joint.py --write` 更新 [alignment.csv](research/alignment.csv)。有图段统一用联界图 H21 记录切线点，H20 清绘图用于辅助对照。半径为试拟值。站名、参考里程、证据与区间分别维护在 [input.csv](stations/input.csv)、[segments.csv](research/segments.csv) 和 [landmarks.csv](research/landmarks.csv)。

## 复算

使用 Python 3.10 以上，安装 [依赖](scripts/requirements.txt)。在 sujia 目录运行下列命令。静态制图需 Noto Sans CJK，可用 NOTO_CJK_DIR 指向字体目录。

```bash
sha256sum --quiet -c SHA256SUMS
python scripts/joint.py
python scripts/hd.py
python scripts/check_shore.py
python scripts/review.py
python scripts/registration.py
python scripts/build.py
python scripts/audit.py
python scripts/osm_map.py
```

[图幅索引](research/tenk/scans/README.md)和[联界图表](research/joint/README.md)记录来源、文件指纹和配准精度。仓库中的 24 张 WebP 均为原尺寸整张扫描件。网页按矩形内图框生成 z10–17 分块。平望镇和五景村整条向西扩展，吴江县城保留纸面残损。共用格网不代表两套独立测量。图层透明度、检查点和站名可分别调整。

[逐幅卫星复核](research/review/README.md)的原始读数和地物分组分别在 measurements.csv 和 scripts/adjust.py。改变配准时先运行 `python scripts/joint.py --write`，再按上述顺序刷新残差、线路和网页。更改分组后须复核校正区域内未用于拟合的地物。

[铁路中线核对](research/joint/README.md#铁路中线核对)记录取点和检查方法。joint.py 和 hd.py 分开统计铁路符号、走廊参考及留出点。调整轨迹或配准后要同步检查[同位小窗](research/review/README.md#图面示例)，从最终网页分块与当次输出生成，避免保存多套图。

## 线路总览与详情

首页按[线路目录](../railways.json)的顺序显示全部线路，自动适配其共同范围。点击条目、轨迹或站点进入详情，点击「全部线路」回到原视野。地址末尾的 `#route-sujia` 直达苏嘉铁路，原有图幅和参照地物链接也会选中苏嘉铁路。

新增线路时，向目录追加一项，填写唯一的 `id`（小写字母、数字、下划线）、`name` 和 `color`，可选填通车年 `opened`、起讫点文字 `endpoints` 和公里数 `km`。在仓库根目录下的 `<id>/output/<id>.geojson` 放入 WGS84 FeatureCollection。用 LineString 或 MultiLineString 表示线路，按顺序列出具有 `properties.id` 和 `properties.name` 的站点 Point。未填公里数时优先使用末段 `end_km`，再回退到球面距离估计。同目录有同名 KML 时显示下载入口。

[总览程序](scripts/network.js)负责目录、底图与视野。[苏嘉线程序](scripts/sujia.js)及专用模板仅在选择带有 `"atlas": "sujia"` 的苏嘉线后启用。其他线路可先使用通用车站定位和下载功能。已有完整 dist 时，运行 `python scripts/webmap.py --ui-only` 可更新界面、目录与普通线路数据。修改苏嘉线的地图数据或图层时需要完整构建。

## 本地预览

参照地物只收录有独立位置依据的铁路遗存或相关实物。水系计算交点留在 crossings.csv，车站方位线索写入站址或分段说明。选中苏嘉铁路后默认显示参照地物，定位菜单与链接共用 landmarks.csv 的 key 列。编号桥的 label 只写桥号，别名和位置写入 note。建筑群以名称标注。未确证的桥址只记入[分段查找记录](imagery/survey.md)，不得用推定线替代地物取点。[王江泾疑似路基](imagery/survey.md#王江泾)标记取塘田间地块。变更模型后用 audit.py 复算[点到线的距离及方向](research/landmark_offsets.csv)，同步核对[影像判读](imagery/README.md)和弹窗。尤其注意[彻浦港与白龙桥港](imagery/README.md#彻浦港与白龙桥港)两处候选墩位相对线路的共同偏差。

本地核对可直达[40号桥](http://127.0.0.1:8000/#satellite-pier40)、[42号桥](http://127.0.0.1:8000/#satellite-pier42)、[65号桥](http://127.0.0.1:8000/#satellite-beidou)、[75号桥](http://127.0.0.1:8000/#satellite-rail75)、[76号桥](http://127.0.0.1:8000/#satellite-pier76)、[王江泾疑似路基](http://127.0.0.1:8000/#joint-wjbank-satellite)、[长虹村碉堡群](http://127.0.0.1:8000/#satellite-changhong)、[93号桥](http://127.0.0.1:8000/#satellite-pier93)、[97号桥](http://127.0.0.1:8000/#satellite-pier97)、[99号桥](http://127.0.0.1:8000/#satellite-pier99)。切换到江浙联界图比较线位。

```bash
python scripts/webmap.py --out ../dist
python -m http.server 8000 --bind 127.0.0.1 --directory ../dist
```

首次构建 H16 需可访问中央研究院 CCTS。分块缓存由 SUJIA_H16_CACHE 指定，默认在 ../dist-cache/jiangsu。也可将 SUJIA_LAYERS 指向含已校验 h16.webp 的目录。部署时用空目录构建，避免混入无关文件。在线 OSM 按视口请求，最大缩放 19 级，不批量缓存。离线可在「显示选项与配准偏差」关闭在线底图。

验证[平望站](http://127.0.0.1:8000/#joint-142)、[吴江县城](http://127.0.0.1:8000/#joint-137)及[清绘图王江泾](http://127.0.0.1:8000/#tenk-037)。切换地图保持中心与缩放。检查地物偏差、站点弹窗和 KML 下载。变更后刷新校验清单并核对 Git 差异。桥北荡局部检查见[水系校正](research/tenk/hd/README.md#盛泽站北侧的水系校正)，网页数据依赖 hd.py 生成的地物及水岸残差表。

```bash
find * -type f ! -path '*/__pycache__/*' ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum --quiet -c SHA256SUMS
git diff --check
```
