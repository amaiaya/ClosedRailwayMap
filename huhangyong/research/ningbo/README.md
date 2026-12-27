# 宁波江北站场与白沙岔线

打开[宁波 1945](http://127.0.0.1:8000/#hhy-ningpo)，将铁路透明度降至零，沿姚江东侧向南看。过白沙北岔后，通向站区的弧线在西侧。到[宁波站](http://127.0.0.1:8000/#hhy-ningpo-nb)附近，可单独开关「宁波站场南端」。

## 如何确定走向

- [美国陆军制图局 L901《NING-PO》](https://commons.wikimedia.org/wiki/File:China_city_plans._1_-_12.500._Ningpo_(Tch%C3%A9kiang)_-_btv1b525087122.jpg)，1945 年，1∶12,500，法国国家图书馆藏。图边注明参考 1945 年五万分一图、1944 至 1945 年航照和 1928 年宁波市政府的万分一图。铁路旁有 DESTROYED 字样，图示保留拆毁前的部分线形，不能据此判断 1945 年还在行车。
- [地图114《鄞县地图集》](https://www.ditu114.com/ditu/1014.html)第 08 幅《鄞县城厢图》1936 年版公开预览可辨站区向西南延伸，北端弯向东北。只用来判断方向。实际描线取自 L901 原图。
- [宁波车站纪念馆](https://zjnews.zjol.com.cn/zjnews/nbnews/201608/t20160822_1863537.shtml)的点位单独保留，距描线约 82 米。主线到站楼所在纬度附近止，站内双股取中间位置，继续向西南约 862 米至东经 121.552612°、北纬 29.880606°，单列支段。主支划分方便里程统计，不代表道岔就在划分处。未描通往甬江岸的东向股道。
- [浙江五万分一图](../east/README.md) S8 到湾头时与城市图存在偏移。两图间的 842 米暂接，列 C。由城市图北缘至站区约 4.600 公里列 B，仅表示原图可读。

## 配准与复算

[图上读数](ties.csv)和[64 个铁路折点](axis.csv)均从 9375 × 9877 像素扫描件左上角起，向右、向下为正。沿垂直于线路的方向检查暗线，遇建筑物、地名和多股道时对照邻段人工判读。现代参照用 [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 与 [OpenStreetMap](https://www.openstreetmap.org/copyright)，以 XYZ 第 16 级第 54894 列、27053 行图块左上角为原点，边长 256 像素。

按姚江两处、外滩街口和新江桥北岸四点做最小二乘相似变换，旋转、平移和统一缩放。铁路线、站楼、纪念馆均未参与拟合。图像反算重采样，折点正算至 WGS84。[另外五处检查点](errors.csv)偏差 34.5 至 113.7 米，中位 94.4 米。河岸改造、街口变化和图面误差都会影响结果，站房与轨道间的实际距离待核。

[配准程序](../../ningbo.py)内含公开原图网址和 SHA-256，可加 `--scan` 指向已下载的原版 JPEG。常规启动只需网站用的 WebP 裁片。变更读数时从仓库根目录依次执行以下命令。

```bash
python3 huhangyong/ningbo.py
python3 huhangyong/build.py
python3 sujia/scripts/webmap.py --ui-only
python3 huhangyong/verify.py
```
