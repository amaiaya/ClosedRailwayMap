# 苏嘉铁路旧线复原 · 吴县（苏州）至嘉兴

[嘉兴老城局部校正与七处河道偏差](research/jiaxing/town.md) · 在「苏浙叠图」或「浙江旧图」中点「嘉兴老城」，再切换「老城微调」。局部变形仅供对照，保留原整幅配准和主线。

1936 年通车时的正线走向推定，2026-12-26 版。由北向南串联八站，使用 WGS84 经纬度。复原范围包含两端站场接轨段，不含站内各股道、支线和临时便线。

**想在世界迷雾里补轨迹，下载 [sujia.kml](output/sujia.kml)**。在 GitHub 文件页选 Download raw file。文件只有一条连续线，长 74.220 km。别把详版和备选线一起导入，以免重复或多画一条支路。已离线解析并检查坐标，未在手机应用内实测。

## 历史地图叠加

**[江浙联界图 16 幅及配准记录](research/joint/README.md)** · [浙江清绘图 8 幅](research/tenk/scans/README.md)。网页选择「江浙联界」从吴江县城向南逐幅定位，或选「浙江清绘」对照盛泽至嘉兴。用「上版线」比较 c1427ee，独立调节旧图和主线不透明度。北部 8 处地物检查点均方根偏差约 40 米，南部共用格网 13 处约 50 米。

点「盛泽对照」查看[盛泽至王江泾的分歧](research/shengze/README.md)。红线为现有主线，青线为浙江五万分一图上的铁路判读线。模型盛泽站距后者约 1.23 公里，跨运河后差距缩小。[另存的对照 KML](output/shengze_h7.kml)仅用于比对。

选择「全线旧图」查看 1959 年印刷的美军地形图，或选择「浙江旧图」查看王江泾到嘉兴的浙江五万分一图。浙江旧图已按图幅边界南北拼接。「江苏旧图」提供平望镇整幅，「苏浙叠图」可分别设置江苏、浙江、复原主线不透明度，交换图层顺序，定位运河桥位。[两幅图的配准与分歧](research/atlas/README.md)。可在新旧配准之间切换，点「配准偏差」查看五处检查点，点米数放大，点「查看整图」返回。「县城 1936」提供 1∶1 万《嘉兴县治》和三处单独的检查点。网页按需加载旧图。详见[处理方法](HANDOVER.md#历史地图叠加)。

## 吴江县城至嘉兴

吴江县城图北缘约为模型 22.368 公里。沿线能读到八坼站及平望站，平望与五景村图外加绘相接。吴江站及以北未覆盖。王江泾镇和下睦港图可连读八十一至八十六号桥，经双桥镇、塘汇镇入嘉兴。王江泾至嘉兴站距 14.418 公里，比文献短 401 米。进站曲线及站场里程基点待核。

[旧图、遗迹与配准记录](research/jiaxing/README.md) · [四线对照 KML](output/jiaxing_comparison.kml)。网页选择「嘉兴对照」，紫红虚线为上版，绿点线为旧图直接配准结果。

[![王江泾至嘉兴，新旧线位及两处历史地图局部](maps/jiaxing_comparison.png)](maps/jiaxing_comparison.png)

## OSM 线路地图

[高清全线图](maps/sujia_osm.png) · [工作交接与分析过程](HANDOVER.md)

图中彩线为推定的历史正线，浅色道路、水系与灰色铁路为现代参照。站名旁的数字是文献累计公里。底图 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。

[![苏嘉铁路在现代 OpenStreetMap 底图上的推定线位，含八站、运河及桥址参照](maps/sujia_osm.png)](maps/sujia_osm.png)

「图层」中可另开盛泽北案、嘉兴对照线和在线 OSM 详图。

## 其他文件

| 文件 | 用途 |
|---|---|
| [sujia_detail.kml](output/sujia_detail.kml) | 查看 28 段的依据、8 个站和 9 个参照点 |
| [shengze_comparison.kml](output/shengze_comparison.kml) | 单独比对盛泽南北两个方案 |
| [sujia.gpx](output/sujia.gpx) | 同一主线的 GPX 轨迹，无模拟时间 |
| [sujia.geojson](output/sujia.geojson) | 在 GIS 内检查分段和点位 |
| [overview.svg](maps/overview.svg) | 全线及盛泽局部图，可放大查看 |

<details>
<summary>展开旧线示意图及盛泽局部对照</summary>

![苏嘉铁路全线走向推定及盛泽站两案](maps/overview.svg)

</details>

## 哪些地方可信

线路依据旧站记述、遗迹、路基改路记录、地形和里程共同推定。尚未取得可以逐段配准的竣工线路平面图。**全长比文献短 220 米，不能据此推算横向误差。** 盛泽站及两侧、运河东岸到东方路的衔接、嘉兴站东北接轨弯道尤其需要复核。

| 图上等级 | 含义 | 约长 |
|---|---|---:|
| B 蓝 | 旧图符号较清楚或有旧路基改路记载 | 54.80 km |
| C 橙 | 可判断大致经过的地带，精确线位待考 | 18.87 km |
| D 红 | 存在不同解释或缺少足以确定曲线的资料 | 0.56 km |

没有一段达到可按实测原轨道定位的 A 级。站点等级另评，站址较可靠也可能不清楚如何进站。采样间隔不超过 40 米，仅用于平滑显示。

## 分站里程核对

单位为公里，最后一列为本区间模型长度减文献站距，按米取整。文献值见 [R01、R12](references/index.csv)，二者可能同源。站距参与了选线，表中差值只能用于检查内部一致性。

| 站 | 文献累计 | 模型累计 | 上一站至本站差值（米） |
|---|---:|---:|---:|
| 吴县（苏州） | 0.000 | 0.000 | — |
| 相门 | 5.022 | 4.999 | −23 |
| 吴江 | 21.529 | 21.837 | +331 |
| 八坼 | 32.798 | 32.938 | −168 |
| 平望 | 44.159 | 44.255 | −44 |
| 盛泽 | 53.261 | 53.353 | −4 |
| 王江泾 | 59.621 | 59.801 | +88 |
| 嘉兴 | 74.440 | 74.220 | −401 |

## 如何复核和修订

1. 先看[工作交接与分析过程](HANDOVER.md)，再阅读[复原记录](research/README.md)、[史料说明](references/README.md)及[影像判读说明](imagery/README.md)。[来源总表](references/index.csv)列出链接、原件路径和可得的哈希。没有取得原件或没有随库附送的资料已标明用途。
2. 从[站点表](stations/stations.csv)或[分段表](research/lengths.csv)找到有疑问的地方。用[地标](research/landmarks.csv)和[历次试线](research/trials/results.csv)对比。分段表的 end 为末端控制点 ID，起点为上段终点，首段从 S0 起。
3. 在本目录用 Python 3.12 执行下列命令。静态 OSM 图使用 Noto Sans CJK，字体目录和重建底图的方法见[交接文档](HANDOVER.md)。复算当前成果不需要下载地图。若要改线，高清图段先改 [tangents.csv](research/joint/tangents.csv) 并用 `python scripts/joint.py --write` 重建 [alignment.csv](research/alignment.csv)，需要时同步修订 [segments.csv](research/segments.csv) 和 [input.csv](stations/input.csv)。

```bash
python -m pip install -r scripts/requirements.txt
python scripts/hd_alignment.py
python scripts/joint.py
python scripts/build.py
python scripts/hd.py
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

[验证记录](research/validation.md)列出实际检查项目。原版下载后可在本目录用 `sha256sum -c SHA256SUMS` 检查完整性。修改线位后应重新审阅里程表、图上文字和本说明，校验清单仅对应一版文件。

水系、道路及部分位置参照 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，详见[数据来源及许可](references/README.md)。历史图像与文献的来源各自列示。
