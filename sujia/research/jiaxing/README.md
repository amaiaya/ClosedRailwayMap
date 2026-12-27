# 嘉兴县治与浙江五万分一图

[《江浙聯界地形圖》嘉興縣治](http://127.0.0.1:8000/source/sujia/research/jiaxing/Jiaxing1936.jpg) 图左可读「中華民國二十五年三月測圖」、浙江省陸地測量局。图底比例尺为一万分一。[《地圖印象》图录](https://sjm460405.blogspot.com/2021/08/249.html)给出尺寸 54.5 × 45.0 厘米。本次取得的是 1344 × 1125 像素整幅网络图，纸图细节有损失。本图是中国测图，单列为 H11。

[中央研究院 CCTS 浙江五万分一图](https://gis.sinica.edu.tw/showwmts/index.php?l=China_50K_Zhejiang&s=ccts)取东经 120°30′ 至 120°45′、北纬 30°40′ 至 31° 两幅内图。见[图面](http://127.0.0.1:8000/source/sujia/research/jiaxing/sheets.webp)、[分块记录](sheets.csv)、[原始读数](trace.csv)和[来源](sources.csv)。

[配准脚本](../../scripts/registration.py)用[五万分一地物](revised.csv)及[县城地物](city.csv)分别拟合平移、旋转和统一比例。网页采用 similarity 行。五万分一图检查点均方根偏差 154.6 米，县城图 47.6 米。见[统计](scores.csv)、[检查点](verification.csv)及[县城图进站弯道到主线的距离](approach.csv)。

## 日本地图查核


[东北大学外邦图](https://www.library.tohoku.ac.jp/search/detail/2261022101_gaihozu.html)图幅索引按东经 120.58–120.78、北纬 30.74–31.35 的包围框相交查询，返回 [37 条](gaihozu.json)。其中五万分一有陸墓鎭、呉縣、呉江、平望鎭、嘉興縣城五幅。[图廓坐标](gaihozu_bounds.json)仅供检索，相交不等于有实绘内容。在这批记录中没有找到一万或二万五千分一的同区日本图，不能据此排除其他馆藏。

| 资料 | 看到了什么 | 可用程度 |
|---|---|---|
| [TH003999 平望鎭](https://nakaya-geolab.com/GaihozuTiles/?imageid=TH003999.jpg) · [缩览](TH003999-overview.jpg) | 上海近傍 45 号，1∶5 万，目录 1916 年测、1926 年印。图框南至约 30°50′，浙江一带留白。 | 王江泾在框内，所在处没有可用地物。 |
| [TH004000 嘉興縣城](https://nakaya-geolab.com/GaihozuTiles/?imageid=TH004000.jpg) · [缩览](http://127.0.0.1:8000/source/sujia/research/jiaxing/TH004000-overview.jpg) | 上海近傍 46 号，1∶5 万，1937 年 10 月发行。见[边注](TH004000.jpg)，浙江底本为 1915 年。 | 可校读老水系，未辨出与 H7 对应的连续进站线。 |
| [TH002923 嘉興縣](https://nakaya-geolab.com/GaihozuTiles/?imageid=TH002923.jpg) · [缩览](http://127.0.0.1:8000/source/sujia/research/jiaxing/TH002923-overview.jpg) | 1∶10 万，1937 年 3 月发行。[边注](TH002923.jpg)追溯至浙江 1915 年、江苏 1916 年。 | 空心双线性质待查。不能用发行年推定铁路已实测。 |
| [JACAR C11111085600](https://www.jacar.archives.go.jp/das/meta/C11111085600) · [阅览器](https://www.jacar.archives.go.jp/das/image/C11111085600) | 第114师团作战资料缀《第３図 嘉興－平望鎮－南潯鎮間地誌図》，卷期为 1937 年 11 月 5 日至 12 月 14 日。日本防卫研究所藏。目录摘要涉及道路、桥梁、运河及局部比例问题。 | 已读分拍上下图，可辨铁路大致走向，详见[图面判读与馆藏线索](../atlas/README.md)。 |
| [JETRO 亚洲经济研究所 51-AM-4](https://d-arch.ide.go.jp/map/mokuroku/mokuroku-51-AM-4%26category-04.html) | 陆地测量部《中国大陆地图集成》目录第 39、40 项，呉江、嘉興県城。 | 查找不同版次的入口，未当作另一份实测。 |

外邦图缩览由东北大学藏图的公开阅览分块拼成，供研究比较。目录和取图清单见 [search.txt](search.txt)，各行依次为文件标记、HTTP 状态、字节数、SHA-256、地址。现代影像仅供读数，不在库内转存影像。图源权利归原权利人。优先续查有修测日期和铁路符号的战时版、江浙联界相邻万分图及跨河桥台位置。
