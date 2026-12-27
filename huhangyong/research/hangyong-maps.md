# 杭州、绍兴、宁波的民国地图与闸口影像

## 两条线如何分辨

从[清绘图 127](http://127.0.0.1:8000/#hhy-ten-127)看，南星以西的铁路沿钱塘江进入白塔东南的闸口站场。这幅图在 1928 年测量，早于[钱塘江大桥铁路通车](https://www.zjda.gov.cn/col/col1402047/index.html)。将「大桥接线」关闭可单看清绘图上的线路。再切换至[1964 年杭州航照](http://127.0.0.1:8000/#hhy-u2-zk)并打开两条线，沿江股道在南，过桥接线在北，向西弯后转向江面。两者在同一张航照上并存。铁路画到站场中部，点取东经 120.140175°、北纬 30.202960°，不能据此定位旧站房或定出 1937 年道岔。

- [中研院杭州百年历史地图](https://gis.sinica.edu.tw/hangzhou/)的 `airphoto_hangzhou_u2` 是 1964 年 U-2 航空摄影。复查范围为 XYZ 第 16 级第 54637 至 54641 列、第 26994 至 26996 行。
- [杭州网的发车记录](https://hznews.hangzhou.com.cn/shehui/content/2017-03/29/content_6507070.htm)记载，1968 年 12 月至 1970 年 10 月杭州开往黑龙江的 25 趟知青列车中有 22 趟从闸口发车。[浙江在线](https://zjnews.zjol.com.cn/system/2012/12/27/019047699.shtml)还记载了 2012 年在闸口货场举行的白塔公园开工典礼。现有材料不支持 1968 年整站拆除，早期站房的拆除时间仍待查。
- [闸口卫星图](http://127.0.0.1:8000/#hhy-wb-zk)在沿江地带可见成组股道和装卸区。取 [Esri Wayback](https://livingatlas.arcgis.com/wayback/) 发布号 10，2014 年 2 月 20 日为发布日。[闸口处的影像元数据](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2014_r01/MapServer/6/query?f=json&where=1%3D1&geometry=120.139836%2C30.203131&geometryType=esriGeometryPoint&inSR=4326&returnGeometry=false&outFields=*)显示 OBJECTID 76528，DigitalGlobe WV02，拍摄于 2010 年 10 月 4 日，原始分辨率 0.5 米。影像用于检查站场遗迹，不能证明某幢建筑的年代或列车当时仍在开行。网页按需加载航照和卫星图，未打包整套影像。

## 1968 年闸口卫星原片

[USGS EarthExplorer](https://earthexplorer.usgs.gov/) 的 Declass 1 在闸口点查到 [9 幅 1968 年候选照片](keyhole.csv)，拍摄日为 7 月 1 日、8 月 12 日、11 月 9 日和 11 月 18 日。清单中 4 条记录的下载标志为 1，其余为空。清单内的哈希和裁窗均指公开浏览图。11 月 18 日这对前后视影像能辨出钱塘江大桥两端和北岸站场，适合交叉检查。

| 1968 年 11 月 18 日，任务 1105-2 | USGS 原片及像素窗口 | OpenList 单图 |
|---|---|---|
| 后视 Aft，92 号 | DS1105-2231DA092_a.tif，35565 × 11035。左上角 (31500, 7872) | [闸口原分辨率裁片](http://127.0.0.1:8000/source/huhangyong/research/keyhole/19681118/DS1105-2231DA092_a-Zhakou.png) · [杭州浏览图](http://127.0.0.1:8000/source/huhangyong/research/keyhole/19681118/DS1105-2231DA092-Hangzhou-browse.png) |
| 前视 Forward，86 号 | DS1105-2231DF086_d.tif，31426 × 10993。左上角 (28050, 6990) | [闸口原分辨率裁片](http://127.0.0.1:8000/source/huhangyong/research/keyhole/19681118/DS1105-2231DF086_d-Zhakou.png) · [杭州浏览图](http://127.0.0.1:8000/source/huhangyong/research/keyhole/19681118/DS1105-2231DF086-Hangzhou-browse.png) |

两幅原分辨率裁片均为 3376 × 1952 的 8 位灰度 PNG，保留原始像素值。窗口从 TIFF 左上角零起算，向右、向下为正。先找左侧从北岸过江的大桥，沿桥向北追到向东弯曲的接线，再看其南侧贴江的长条状站场。两张照片来自同一次过境，有视差，不能当作两个日期的证据。可以确认拍摄当天沿江站场与过桥线路并存，未据此推断某幢站房的拆除时间或移动站点。两张原片已分别对照 1964 年航照配准，可在网页叠加。见[民国计划图、卫星片与桥头线位复核](qiantang/README.md)。

后视片来自已有的 D 盘杭州目录。目录名日期为 1968-11-08，USGS 记录及胶片边注均为 1968-11-18，保留原目录名称。前视片经登录下载 Standard Format，压缩包 929868327 字节，解包核对四幅 TIFF 和 gzip 完整性。前视的 a、b 在杭州湾一带，闸口在 d，后视则在 a。两张原分辨率裁片和两张浏览裁片经 OpenList 单独转存、逐字节回读核对，见[归档清单](../../resources/sources.sha256)。[检索和转存步骤](../../resources/historical-map-methods.md#usgs-锁眼卫星影像)可用于其他区段。

| 输入 | SHA-256 |
|---|---|
| 后视 a | `c94e4bb05a48209aad2f15412b227e5333bbec85595c09e905dd7c24f6f4d165` |
| 前视 TGZ | `385d55fc5966f63e30ae6037192fa537cf0b6c4b88b845f1723dd5b3d6233085` |
| 前视 d | `a586da57380914ee5c42fe9aa03228cb67ff1f9a6596f61a7b62fe228323b9bb` |

## 杭甬两幅概图

两图的比例尺与配准精度不足以在网页叠加核线，仅保留[中研院铁路地图](https://gis.sinica.edu.tw/railroad/)的查图记录。1937 年图用八处非铁路地物拟合，残差约 0.9 至 3.5 公里。1946 年图按经纬网估算，缺少独立检查点。地图114只查了公开目录、图例及预览，未取得付费原图，同名图也未逐版鉴定。

| 所见图面 | 能支持的判断 |
|---|---|
| [1937 年图](https://gis.sinica.edu.tw/showwmts/index.php?l=Railroad_1937&s=railroad)及[地图114《京沪杭甬明细全图》第三版](https://www.ditu114.com/ditu/1550.html) | 地图114的杭州附图标出闸口站。区域图中萧山、钱清、柯桥、绍兴、东关至曹娥的红线按图例为汽车路，百官以东有黑白铁路符号。不能按红线描轨，也不能据此否定萧曹段当年稍后通车的文献。 |
| [1946 年图](https://gis.sinica.edu.tw/showwmts/index.php?l=Railroad_750K_1946&s=railroad)及[地图114《京沪杭甬附近详图》](https://www.ditu114.com/ditu/1594.html) | 中研院图层题名与地图114目录有差异。中研院 1∶75 万图能在红色公路以外辨出萧山经钱清、柯桥一带、绍兴城北往曹娥方向的铁路。该比例尺下图上 1 毫米约合 750 米，仅作走廊旁证。图示无法确定 1946 年实际运营状态或曹娥江已通桥。 |

[1948 年《浙赣铁路路线全图》](https://gis.sinica.edu.tw/showwmts/index.php?l=Railroad_1000K_1948_2&s=railroad)可读静江、萧山、绍兴，支持站序判断。比例尺 1∶100 万，不按线宽定位置。详见[桥南三组读数](qiantang/README.md#从南桥头到萧山)。[《申报》1937 年 5 月 28 日](https://zh.wikisource.org/zh-hans/申報/1937/05/28)可核钱清至柯桥的铺轨进度。杭州 1947 年四万分一图南缘和现有清绘图均未覆盖完整桥南接线。

萧山东侧约 1.893 公里衔接仍列 D，其后至曹娥西岸保留 C。曹娥、百官之间仍留渡江缺口。百官以东按[五万分一图](east/README.md)和[宁波城市图](ningbo/README.md)重新描线。

## 地图114的查图顺序

### 先核对线路存在的时间

[铁道部杭曹段平面图](hangcao/plan.md)可用来核对两江之间的方案线。国史馆《行政院》014-080400-0035 第 007 张已配准，未见竣工签注。

[杭曹段十站与工程图纸线索](hangcao/README.md)列出 1936 至 1937 年同段的土方四标、桥涵分标、征地改河记录和萧山、绍兴两站工程蓝图的招标出处。[工程图查档记录](hangcao/archives.md)核出 1936 年 11 月两江间四个施工段共 76 座小桥。四个施工段与萧山至曹娥四个土方标的范围不同。

- 萧山至曹娥西岸的施工记录见[《申报》1936 年 10 月 10 日](https://zh.wikisource.org/zh-hans/申報/1936/10/10)和[1937 年 7 月 12 日](https://zh.wikisource.org/zh-hans/申報/1937/07/12)。7 月报道铺轨约完成三分之一，不能把 5 月报道的预计通车日当成实际通车日。[上虞曹娥火车站条目](https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web2328/site/attach/0/ac681626fd4d4941980a674c61b2bb34.pdf#page=171)记 1937 年 11 月通车、1938 年 1 月拆除。[复旦学报相关研究第 3 页](https://yangtze.silkroadinfo.org.cn/2017/2/27/20170227122945.pdf#page=3)也将萧曹段拆除列在 1938 年。查已铺轨线位，重点看 1937 年末的实测或补测。查施工线，可向前追到 1936 年秋。
- 百官至宁波从 1914 年起即可查全段。[《交通旅游导报》](https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web3234/site/attach/200/6984b3abea8d4914a86c7e08abf1636c.pdf#page=1)记 1938 年奉命逐段拆除，[慈城的记录](https://news.cnnb.com.cn/system/2020/10/12/030195369.shtml)记当地 1939 年拆轨。上虞资料概称全线拆除，不能从中推定各站同月拆完。曹娥江当时没有通车铁路桥。
- 桥南至萧山还涉及浙赣线和江边站内迁。核对[过桥接线](qiantang/README.md#从南桥头到萧山)要另查 1937 年桥工图，不能把萧曹段的拆轨时间套给这段。

### 同期图件核查

| 图件 | 查到的内容和限制 |
|---|---|
| [1937 年 11 月《上海杭州近傍图》](https://www.ditu114.com/ditu/1718.html) | [馆藏著录](https://ascdc.digitalarchives.tw/collection_7244321.html)为 1∶25 万。[同题拼图局部预览](https://www.dituji.com/zggjdt/jddt/1937%E5%B9%B4%E3%80%8A%E4%B8%8A%E6%B5%B7%E6%9D%AD%E5%B7%9E%E5%8F%8A%E5%8D%97%E4%BA%AC%E5%B9%BF%E5%BE%B7%E8%BF%91%E5%82%8D%E5%9B%BE%E3%80%8B/)在西兴、萧山之间可见红线，萧山以东见红色虚线，未能核定图例及补绘时间。三幅版次未逐一核同，不据此认定实铺。 |
| [1938 年 1 月《中华民国国有京沪沪杭甬铁路区域图》](https://commons.wikimedia.org/wiki/File:ROC_Government_Railways_Eastern_China_1938.jpg) | 戚鸣鹤第六次修订，[《舆图要录》3827 号](https://ccts.sinica.edu.tw/catalog/detail.php?num=3827)，1∶50 万。公开图像只有 1338 × 854 像素，能辨萧山经绍兴向东的走向，无法读出站场边界和具体曲线。修订月份不能证明当月仍运营。 |
| [1937 年制版的十万分一《杭州》](https://ndlsearch.ndl.go.jp/books/R100000002-I000008285364) | 日本国立国会图书馆注明底图是民国四至九年（1915 至 1920 年）的五万分一图，未见铁路补测证据。排除作萧曹段通车图。 |
| [1930 年《上虞县明细全图》](https://ccts.sinica.edu.tw/catalog/detail.php?num=4357) | 1∶5 万，夏宗耀绘。可查甬曹段百官、驿亭、五夫，早于西岸萧曹段建设。只核实目录。 |

优先查“滬杭甬路杭曹段工程處”“杭曹段”“錢塘江至曹娥江”等题名下的竣工平面图、站场图与桥涵里程表。[《铁道半月刊》1936 年第 1 卷第 7 期](https://upload.wikimedia.org/wikipedia/commons/c/c1/NLC404-01J001918-65306_鐵道半月刊_1936年1卷7期.pdf#page=39)记该处于 7 月 25 日在萧山成立。目前未查到可连续描绘萧曹段实铺线路的同期大比例尺原图。

### 拆轨后的备查图件

[分县图合集](https://www.ditu114.com/ditu/866.html)第 127 项《萧山县图》（1941 年）、增补的《绍兴县城市图》（1947 年）、第 74 至 77 项《上虞县全图》（1948 年）均暂停下载。若预览或图边注记能证实沿用通车时的铁路测绘资料，或明确画出旧路基、拆轨线，再按具体位置取用。

| 地区 | 其他图件及限制 |
|---|---|
| 绍兴 | [浙江分县图合集](https://www.ditu114.com/ditu/866.html) 2026 年 6 月 28 日增补第 8 项《1947 年绍兴县城市图》，12.4 MB。[中研院同题馆藏](https://map.rchss.sinica.edu.tw/detail/8a52a4c1c9ee22461bcf64c8e5f16cca/)标注 1947 年 10 月、1∶1 万，编号 B-3082-0971-11_t003。可查城北护城河、车站路与旧路基。尚未从原图确认是否绘轨或图廓是否包含整个站场。 |
| 杭州、萧山 | [杭州地图集](https://www.ditu114.com/ditu/1149.html)的 1937 年杭州近傍图、1947 年杭州市市郊图可查南星至闸口。1941 年萧山县图是否保留原线待查。 |
| 上虞、余姚 | 分县合集 2025 年 9 月 11 日增补的 1948 年上虞县全图共四幅。另有[民初五万分一图](https://www.ditu114.com/ditu/1492.html)第 104 幅曹娥镇、第 081 幅余姚县城。该套绍兴城东、西图测绘早于萧曹段建设。 |
| 宁波、慈谿 | [1936 年鄞县地图集](https://www.ditu114.com/ditu/1014.html)第 08 幅《鄞县城厢图》公开预览可辨江北站场和向东北弯出的股道。可与第 11 幅交通图、分县合集的 1941 年宁波市街图、1946 年慈溪县城市图及 1947 年鄞县城市图对读。预览不足以判定白沙岔道和站房边界。 |
