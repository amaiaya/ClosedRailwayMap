# 苏嘉铁路万分之一图逐幅复核

[逐幅统计](summary.csv) · [地物读数](measurements.csv) · [逐点残差](residuals.csv) · [分区判断](decisions.csv) · [桥北荡截面](../tenk/hd/README.md#卫星影像核对)

联界图 16 幅、清绘图 8 幅，共 16 个图格。两套图各自读图，重叠图格使用同一局部改正量。165 处水系读数中，31 处用于局部拟合，90 处用于检查，44 处因河道改建、岸线变化或对应关系不清而单列。跨版本计 247 条记录，含谢天港两版共用的 23 处南北截面。相邻水口和同一水体上的截面有相关性。

## 如何看数值

[网页](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-132-satellite)中选择图幅，展开「逐幅核对」。面板随地图中心所在图幅更新。可选检查点，切换底图并调低旧图不透明度对照。下表链接直接进入对应图幅。数值为旧图相对卫星影像的**单方向均方根误差**，单位米。只用未参加本次局部拟合的检查点。每轴处数、带符号平均差、OSM 的同口径数据见 [summary.csv](summary.csv)。中等表示局部有多处可对照，较低表示地物集中一隅或多处对应关系存疑。可信度只评价水系对读条件。

| 图号及图名 | 检查处数 | 东西 | 南北 | 处理 | 可信度 |
|---|---:|---:|---:|---|---|
| [137 吴江县城](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-137-satellite) | 5 | 46.5 | 35.8 | 未作局部校正 | 较低 |
| [138 益郎浜](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-138-satellite) | 3 | 23.2 | 27.2 | 局部向北 | 中等 |
| [139 八坼镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-139-satellite) | 5 | 17.4 | 25.0 | 未作局部校正 | 中等 |
| [140 东庄田](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-140-satellite) | 4 | 15.5 | 27.7 | 未作局部校正 | 较低 |
| [141 胜墩](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-141-satellite) | 5 | 5.9 | 15.8 | 未作局部校正 | 中等 |
| [142 平望镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-142-satellite) | 7 | 22.4 | 22.7 | 未作局部校正 | 较低 |
| [143 五景村](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-143-satellite) | 7 | 34.1 | 20.5 | 中部向南 | 中等 |
| [144 谢天港](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-144-satellite) | 12 | 21.6 | 12.5 | 桥北荡向南 | 中等 |
| [130 田禾浜](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-130-satellite) | 4 | 8.3 | 16.1 | 湖区向东 | 中等 |
| [145 盛泽镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-145-satellite) | 6 | 10.2 | 29.7 | 镇内向东南 | 中等 |
| [131 王江泾镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-131-satellite) | 6 | 5.3 | 21.3 | 未作局部校正 | 中等 |
| [132 下睦港](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-132-satellite) | 6 | 16.4 | 11.9 | 局部向南 | 中等 |
| [133 双桥镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-133-satellite) | 3 | 34.9 | 8.6 | 局部向南 | 中等 |
| [119 马库滙镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-119-satellite) | 6 | 12.5 | 21.4 | 未作局部校正 | 中等 |
| [120 塘滙镇](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-120-satellite) | 6 | 14.4 | 13.6 | 未作局部校正 | 中等 |
| [121 嘉兴县治](https://sujia-atlas.redlarch2049.chatgpt.site/#joint-121-satellite) | 5 | 10.1 | 13.1 | 未作局部校正 | 中等 |
| [029 谢天港](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-029-satellite) | 12 | 24.6 | 13.4 | 桥北荡向南 | 中等 |
| [030 田禾浜](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-030-satellite) | 4 | 5.4 | 15.6 | 湖区向东 | 中等 |
| [036 盛泽镇](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-036-satellite) | 6 | 10.6 | 32.6 | 镇内向东南 | 中等 |
| [037 王江泾镇](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-037-satellite) | 6 | 11.4 | 17.2 | 未作局部校正 | 中等 |
| [021 双桥镇](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-021-satellite) | 3 | 36.6 | 11.8 | 局部向南 | 中等 |
| [050 马库滙镇](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-050-satellite) | 6 | 10.5 | 19.1 | 未作局部校正 | 中等 |
| [001 塘汇镇](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-001-satellite) | 6 | 12.2 | 14.5 | 未作局部校正 | 中等 |
| [064 嘉兴县治](https://sujia-atlas.redlarch2049.chatgpt.site/#tenk-064-satellite) | 5 | 7.4 | 13.7 | 未作局部校正 | 中等 |

## 读图与限制

2026 年 12 月 26 至 27 日核对 [ArcGIS World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 第 16 级影像。Powered by Esri · Esri, Vantor, Earthstar Geographics, and the GIS User Community。各处拍摄时间可能不同，影像服务会更新。现代水面及河道来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL，使用[江苏、浙江快照](../../references/index.csv) O1-jiangsu 和 O1-zhejiang。网页只在线调用底图，库内未打包卫星影像。

在统一格网对读河汊中心、弯道、湖岸折点及岛心，分别记录卫星影像与 OSM 的 WGS84 经纬度。历史图按图廓透视校正后读数，左上为原点，x 向东、y 向南，1200 × 940 格，每格约 3.8 米。局部对照窗宽 96 格、192 像素。目视读数有树影、河宽、水位和图上线宽等误差，小数供复算用。地物编号前三位为同格联界图号，A、B、C 为不同批次的对照窗，sheet 标明实际图幅。桥北荡 A1 至 E3 另用[水系截面](../tenk/hd/shore.csv)与[原始影像像素](../tenk/hd/imagery_readings.csv)。

- axis 为 xy 时可识别两个方向。单轴只量横切方向，另一轴用于定位截面，误差栏留空。east、north 分别以偏东、偏北为正。map 为旧图减影像，osm 为现代矢量减影像。fit、check、probe 分别为拟合、检查、存疑。检查点未用于估计本次局部位移量，部分地物也出现在全图配准或区域选择中，不能视为盲测。
- 按地物编号去重，OSM 与卫星影像的东西差均方根为 11.6 米（63 处），南北为 8.9 米（75 处）。双桥镇北部分汊的两份现代读数相差较大。不能把全部偏差归给历史图，也不能从水岸误差推出桥墩或股道精度。
- 吴江县城三个东西检查点平均偏东约 45 米，但城东运河的地物偏差方向不统一。东庄田可比湖岸集中在东南。平望镇东侧支口和镇北分汊不一致，西延图的桥区也已改建。三幅均保留共用格网，铁路位置仍有不确定性。苏州至吴江站缺图段不在本表范围内。

## 局部校正与复算

[分组和权重](../../scripts/adjust.py)仅用 OSM 估计位移。每处先平均同格两版读数，再取各拟合点「现代减旧图」的格网差中位数。考虑岸线变化，只取中位数的 75%，取整至半格。此系数、校正范围与过渡带宽度为保守的人工选择。沿图框和证据矛盾区域用三次函数平滑减至零。局部最大改正量约为益郎浜向北 25 米、五景村中部向南 29 米、田禾浜向东 17 米、盛泽镇内向东 23 米且向南 40 米、下睦港向南 17 米、双桥镇向南 21 米。谢天港沿用[桥北荡截面模型](../tenk/hd/README.md#盛泽站北侧的水系校正)。站场所在图格和站名所在图格可能不同，盛泽站位于谢天港图南缘。

[复核脚本](../../scripts/review.py)在各校正区内按方向检查留出的地物。六个图格每个调整方向有 2 至 5 个检查读数，均方根误差均有减小。图格边缘改正量为零，间隔 5 格采样检查局部变换的雅可比行列式及反算误差。接边连续指坐标变换连续，图纸破损、实测差或线画错接仍可能存在。线路按变换后的切线交点重建，网页用反变换直接采样原扫描件。复算顺序见[交接](../../HANDOVER.md#复算)。

## 图面示例

这两张图均取自完成局部校正的江浙联界图和当前[铁路中线](../../output/sujia.kml)。每组小窗采用同一 Web Mercator 范围，北朝上。图中红线为复原线路。网页保留整幅内图框，切换「细线核对」可直接检查黑白铁路符号。

### 旧图、卫星影像和现代水系

![白龙港、桥北荡、下睦港三处旧图与现代水系比较](water.webp)

从上至下为益郎浜图白龙港、谢天港图桥北荡西北岸、下睦港图运河西支口。中心经纬度分别为 (120.66989, 31.10647)、(120.64997, 30.92329)、(120.71888, 30.85947)。每格截取第 17 级地图 410 × 410 像素，再缩小展示。蓝线包含 OSM 水岸和河道中心线。现代运河宽度和水口形状可能已经改变。

影像取自 [ArcGIS World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)，2026 年 12 月 27 日读取。© 2026 Esri 及其许可方，Vantor、Earthstar Geographics 和 GIS 用户社区。影像权利由原提供方保留，见[静态地图使用说明](https://doc.esri.com/en/arcgis-online/latest/reference/static-maps.html)。现代水系 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。

### 铁路符号和轨迹

![东庄田、平望站、马库滙镇三处铁路符号与复原线比较](rail.webp)

依次为东庄田、平望站、马库滙镇，取模型里程 35.900、44.263、68.400 公里附近的最近轨迹点为中心。上下两排来自同一个第 17 级地图窗口，范围为 238 × 238 像素。对照时可观察铁路黑白线与旁侧道路、堤坡符号的区别。详细统计见[铁路中线核对](../joint/README.md#铁路中线核对)。
