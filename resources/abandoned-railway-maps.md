# 废弃铁路地图网站调研与 ClosedRailwayMap 建站建议

2026-12-26 · 中国旧线专题 · 整理早期网站调查，并补做三地数据抽查

**已经有专门看废线的地图。国内用户更难找到的是一条能说明年代、能核查依据、能直接下载的完整旧线。** 找附近遗迹可先开 [RailsMaps 中国历史铁路图](https://www.railsmaps.com/zh/china/historical)。想知道某一年火车走哪里，可切换 [OpenRailwayMap 的历史视图](https://openrailwaymap.app/) 或 [OpenHistoricalMap](https://www.openhistoricalmap.org/)。需要 KML 时，先确认数据里有哪些线段，再决定能否拼成当年的行车径路。

本次抽查有三个不同的结果。北京能按名称找到环城铁路，金华有两段同名旧线却相隔约 576 米，苏州至嘉兴的战前线路则需要借助历史地图复原。**建议 ClosedRailwayMap 以「线路 × 年代」组织资料，地图上能看到哪里有证据、哪里还有缺口，下载时保留这种区别。** 苏嘉铁路是第一条可复查的样例。

## 一、按用途选网站

早期调查中的六项资源列在下表。产品功能取自各站说明，三地计数来自下一节的数据抽查。没有逐站验证每条中国线路的下载情况。

| 资源 | 最适合做什么 | 能拿到什么、还缺什么 |
|---|---|---|
| [RailsMaps · 中国历史铁路](https://www.railsmaps.com/zh/china/historical) | 一眼找出停用、废弃、已拆除线路，叠加现役线、桥隧和站点 | 基于 OpenStreetMap（OSM）。页面提供 PNG 出图，另列 GeoPackage、Shapefile 数据产品。未核实付费包中指定废线的完整度，也未见按某条旧线直接导出 KML 的说明。 |
| [Overpass Turbo](https://overpass-turbo.eu/) | 从 OSM 取出线的坐标、属性和对象编号 | 支持 [GeoJSON、GPX](https://wiki.openstreetmap.org/wiki/Overpass_turbo) 和 [KML](https://github.com/tyrasd/overpass-turbo/blob/master/locales/en.json)。导出的是查询命中的对象，可能含站线、支线和断开的路段。 |
| [OpenHistoricalMap（OHM）](https://www.openhistoricalmap.org/) | 查已从地面消失的线路，按年代比较改线前后 | 有[铁路专用图层](https://wiki.openstreetmap.org/wiki/OpenHistoricalMap/Projects/Railways)和[独立查询入口](https://overpass-turbo.openhistoricalmap.org/)。取决于当地贡献者是否录入几何和起止日期。 |
| [Virtual Shanghai · 上海铁路网](https://www.virtualshanghai.net/Data/Tables?ID=203) | 比较上海地区民国、约 1949 年、2008 年的铁路网，查沪杭甬铁路上海端 | 有三份 Shapefile 压缩包。民国层收录该时期运营线路，明确排除了部分早已废弃的线。各期覆盖范围也不同，不能直接用两图之差认定拆线，更不能外推到杭州、宁波。 |
| [RouteTrace 绘途计划](https://github.com/PhantomThief/RouteTrace) | 了解国内爱好者如何分段贡献线路，寻找厂矿专用线、废线或停建线轨迹 | 项目介绍提到 KML/KMZ，下载指向另一个账号的 [Wiki](https://github.com/Toocheer/RouteTrace/wiki)。本次未能确认可用的完整下载目录，适合作为征集资料的线索。 |
| [FRRandP · 全球废弃和停运铁路图](https://www.frrandp.com/p/the-map.html) | 参考全球众包废线地图的浏览、补线和署名方式 | 站方称北美精度最高，按列车是否仍在运行收录。页面说明可供个人、教育及非商业研究下载使用，需署名。中国具体线路和下载格式要逐条确认。 |

**判断来源是否独立。** RailsMaps、OSM 版 Overpass Turbo 可能在显示同一个 OSM 对象。[OpenRailwayMap.app](https://openrailwaymap.app/) 还结合了 OHM 历史数据。同一条线在三个界面上重合，可能只源于一次描绘。比较时要追到对象编号、原始图幅、年代和绘制者引用的资料。

## 二、实查中国三处旧线

下表统计的是独立的线对象（way）数量。一条线路可能拆成几十个对象，一个对象也可能延伸出查询框。OSM 列找今天标作停用或拆除的线，OHM 列找历史库各年代的铁路候选线。两列问题不同，不宜计算覆盖率或比较优劣。

| 范围（南、西、北、东，十进制度） | OSM 废线候选 | OHM 铁路候选 | 先看什么 |
|---|---:|---:|---|
| 苏州—嘉兴 `30.73,120.55,31.37,120.81` | 0 | 0 | 从铁路文献、桥位和战前实测图入手 |
| 金华老站一带 `29.07,119.60,29.13,119.70` | 6 | 0 | 辨认金千、浙赣旧线，单独核对进出站缺口 |
| 北京旧城及西直门一带 `39.89,116.33,39.96,116.46` | 35 | 11 | 按名称、年代和端点区分环城铁路、京奉铁路等 |

### 金华老站 · 同名的两段可以直接拼吗？

[在 Overpass Turbo 调出六段旧线](https://overpass-turbo.eu/?Q=%5Bout%3Ajson%5D%5Btimeout%3A25%5D%3Bway%28id%3A240741579%2C695868922%2C825297329%2C825297556%2C991818462%2C991818463%29%3Bout%20geom%3B)（点运行，再缩放至结果）。六段均标为 `railway=abandoned`，其中一段为[金千铁路废弃段](https://www.openstreetmap.org/way/695868922)，三段没有名称。余下两段都叫「浙赣铁路废弃段」。

| OSM 对象 | 完整对象折线长约 | 与另一段最近的端点，按经度、纬度排列 |
|---|---:|---|
| [825297329](https://www.openstreetmap.org/way/825297329) | 11.27 km | 119.613884, 29.096246 |
| [825297556](https://www.openstreetmap.org/way/825297556) | 0.54 km | 119.608251, 29.094633 |

两端点直线距离约 **576 m**。这个数字表示两条记录之间的空间间隔，不能当作拆轨长度。现役股道、未标名的线或不同年代的改线都可能影响连接判断。[婺城新闻网的老站沿革](https://jhwcw.zjol.com.cn/wcnews/system/2014/09/12/018434062.shtml)记载，1996 年客运迁走，1997 年编解任务转移，1999 年底车站两端老线拆除，此后仍有货场。若用一个「废站年份」控制全部股道的显示，会把这段历史抹掉。

### 北京旧城 · 能按名字找到，也要核对时代

OSM 候选中有 23 段停用、6 段废弃、6 段已拆。其中[北京环城铁路 1089927537](https://www.openstreetmap.org/way/1089927537)有 52 个节点，标记为 `railway=razed`，结束年份为 1955。OHM 的 11 段中有 10 段标作废弃，另有一段[京奉铁路 200425996](https://www.openhistoricalmap.org/way/200425996)标注 1901 至 1959 年。这是两条不同的记录，无法彼此印证同一座桥或同一段轨道。

[《北京日报》关于环城铁路的考证](https://xinwen.bjd.com.cn/content/s61a075a3e4b0f1c8e7e9f96d.html)记载，西便门至西直门等联络线在 1919 年接通。重画更早的线路时，不能看到「环城」二字就沿城墙自动补成一圈。

### 苏嘉铁路 · 两库未命中时怎么画

查询范围覆盖苏州至嘉兴。两库按下述条件都没找到可用的旧线。这个结论限于所列快照、对象类型和标签，不能推出所有网站都没有相关资料。苏嘉铁路北接沪宁、南接沪杭甬，南端在嘉兴。复原苏州到杭州的历史行车径路时，嘉兴至杭州应另查同期沪杭线。[苏州地方志](https://dfzb.suzhou.gov.cn/dfzb/szdq/201903/39a3a17c7db542368b2885178f4fb899.shtml)和[沿线遗迹调查](https://news.2500sz.com/doc/2022/11/29/929515.shtml)可用于识别线路与时代。

仓库的[万分之一图复核记录](https://github.com/amaiaya/ClosedRailwayMap/tree/c23a77161cb23690922e2cf826817a6fdcc8d32e/sujia/research/tenk)给出一个可复查的实例。盛泽至王江泾一带，两个五万分之一图上的过河点相距近一公里。万分之一图支持偏北方案，复原线在盛泽站西北相对前版局部移动约 313 m。9 个独立检查点的均方根偏差约 41 m，描述的是地图配准。铁路线在淡线和缺图处还有额外的不确定性。该版本链接固定到研究当时的提交，后续修订可另行比较。

## 三、复查方法与下载

**OSM 样本。** 使用 [Geofabrik 中国分省提取](https://download.geofabrik.de/asia/china/)，北京、江苏、浙江三份 PBF 的数据时间均为 2026-12-25 21:21:35 UTC。用 pyosmium 遍历 way，按下列标签筛选，至少一个有效节点落在闭合查询框内即计入，跨省按 way ID 去重。对金华取完整对象的节点折线长，用两段的四组端点距离取最小值。北京另用 [Private.coffee 的 Overpass 实例](https://wiki.openstreetmap.org/wiki/Overpass_API#Public_Overpass_API_instances)复核，同样得到 35 个对象。苏嘉和金华的在线请求曾超时，表中两处数字均来自离线计算。

在 [Overpass Turbo](https://overpass-turbo.eu/) 缩放到要查的区域，粘贴下段并运行。复算表格时把每处 `{{bbox}}` 替换为表内的四个数字。实时数据会变化。若只查地图上明确拆除的铁路，可缩小到 `razed` 等标记。

```overpassql
[out:json][timeout:25];
(
  way["railway"~"^(disused|abandoned|razed|dismantled|removed)$"]({{bbox}});
  way["disused:railway"~"^(rail|narrow_gauge|light_rail)$"]({{bbox}});
  way["abandoned:railway"~"^(rail|narrow_gauge|light_rail)$"]({{bbox}});
  way["razed:railway"~"^(rail|narrow_gauge|light_rail)$"]({{bbox}});
  way["dismantled:railway"~"^(rail|narrow_gauge|light_rail)$"]({{bbox}});
  way["removed:railway"~"^(rail|narrow_gauge|light_rail)$"]({{bbox}});
);
out geom;
```

[disused](https://wiki.openstreetmap.org/wiki/Tag:railway%3Ddisused) 通常还有轨道，[abandoned](https://wiki.openstreetmap.org/wiki/Tag:railway%3Dabandoned) 通常已拆轨但仍看得出路基。[razed 等历史标记](https://wiki.openstreetmap.org/wiki/Tag:railway%3Drazed)可能存在于旧数据中。这里兼搜不同写法以免漏查。对地表痕迹完全消失的线路，优先在历史库中记录。只查名称容易漏掉金华的三条无名线，只查废线也会漏掉仍在运营的共线段。

**OHM 样本。** 在 [OHM 专用 Overpass Turbo](https://overpass-turbo.openhistoricalmap.org/) 运行下段，按上表替换范围。此次通过 [OHM 接口](https://wiki.openstreetmap.org/wiki/OpenHistoricalMap/Overpass) 查询，返回数据时间为 2026-12-26 15:09:25 UTC。原抽查只取标签，以下用 `out geom` 方便查看形状。

```overpassql
[out:json][timeout:40];
way["railway"~"^(rail|narrow_gauge|light_rail|abandoned|disused|razed|dismantled|removed)$"]({{bbox}});
out geom;
```

这组查询不按年代过滤。要复原特定年份，先查 `start_date`、`end_date` 和出处，缺日期的线单列。两组查询都不穷举车站点、线路关系、现役改名线路、所有生命周期前缀或地下铁道。早期线路可能只留在地方志和专题图中。

**导出前检查。** Overpass Turbo 的「导出」可保存 GeoJSON 供 GIS 编辑，也能输出 KML 或 GPX。在 GIS 中选目标正线，按行车方向排序，检查是否有站场岔线、重复股道和跳接。下载后重开文件检查起终点和断口。仅当正线连续、没有分叉时才输出一条供世界迷雾等应用使用的轨迹。对断点保留多段，若另给推定接线，须说明依据并允许排除。

## 四、ClosedRailwayMap 应优先提供什么

建议让访客在同一张地图上完成「发现旧线、确认年代、判断可信度、下载需要的路段」四件事。以下为建站建议，尚未作为全站功能验收。

| 优先级 | 页面上的操作 | 可用来验收的例子 |
|---|---|---|
| 首版 | 按地名、旧站名、旧线别名找线路。停办客运、停运、拆轨、改线分别记日期，可按年份显示。 | 选择 1997 年的金华，能看出客运已迁走，老站仍有其他用途。 |
| 首版 | 区分今日遗存状态和历史线位可信度。点选线段能看到图幅、年代、证据、推定理由与未解决的缺口。 | 苏嘉铁路的清楚符号、淡线、过河插读有不同说明。桥位两案可比较。 |
| 首版 | 分开下载连续正线 KML、分段 GeoJSON 和备选方案。显示版本、长度、坐标系、缺口和来源。 | 金华两段同名线不会被直线相连。北京不会因名称自动闭环。 |
| 后续 | 叠加同期旧图和现代底图，分别调透明度，显示前后版本和配准检查点。允许按段提交修正。 | 换了新图后，读者能找到改动位置、位移和取舍依据。 |

建议每段至少记录稳定编号、所属线路与版本、起终点、有效年代、当前遗存状态、证据类型、来源定位、几何精度说明、署名及再发布条件。对无证据的缺口保留空白。全线里程接近文献值，无法证明每个弯道都画对了。

**发布边界。** [OSM 数据](https://www.openstreetmap.org/copyright)依 ODbL 提供，使用时保留署名并核对衍生数据库要求。[官方底图瓦片](https://operations.osmfoundation.org/policies/tiles/)有独立使用政策，不用于批量离线预取。[OHM](https://www.openhistoricalmap.org/copyright)以 CC0 为主，个别对象带有独立的 `license` 标记。专题站、个人轨迹和历史扫描件逐项核对许可。无法确认再发布条件时，保留目录链接、图号、出处与可公开的研究说明。地图能浏览或文件能下载，并不自动赋予整包转载权限。
