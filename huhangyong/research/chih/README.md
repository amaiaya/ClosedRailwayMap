# 沪宁沪杭甬铁路全图

[本地整幅叠图](http://127.0.0.1:8000/#hhy-chih) · [余姚局部](http://127.0.0.1:8000/#hhy-chih-yy) · [Rare Maps 第 69537 号著录](https://raremaps.com/gallery/detail/69537/map-of-shanghai-nanking-and-shanghai-hangchow-ningpo-railways-with-branch-lines) · [OpenList 整张 PNG](http://127.0.0.1:8000/source/huhangyong/research/chih/69537.png)

M. H. Chih，滬寧滬杭甬鐵路全圖，上海鳴鶴建築公司，1927 年 3 月第三版。版次与日期见图左下，比例尺标为百万分之一。右栏列沪宁、沪杭甬及支线各站。甬曹一栏分列曹娥江、百官，宁波前一站写作樟橋。对照[甬曹段站表](../yongcao.md)。此版早于 1937 年杭曹段通车，不能证明该段建成后的线位。

## 全图存放与取图方法

2026 年 12 月 27 日核读。网页预览为 1,600 × 1,147 像素。[阅览器图像描述](https://storage.googleapis.com/raremaps/img/dzi/img_69537.dzi)给出 17,348 × 12,439 像素、JPEG、每块 254 像素、相邻边各有 1 像素重叠。第 15 级共 69 列、49 行。地址按 [0 列 0 行示例](https://storage.googleapis.com/raremaps/img/dzi/img_69537_files/15/0_0.jpg)替换末尾列号与行号。

拼接时逐块校验解码尺寸，去掉左、上各一像素重叠（首列、首行例外），每块取至多 254 × 254，右侧和下侧以原图尺寸为界。将 3,381 块的解码像素无损保存为一张 PNG。包含整张纸、题名、站表、图例和手写题记。未作图廓裁切。网盘单文件为 375,430,788 字节，路径相对项目原件根目录为 `huhangyong/research/chih/69537.png`，回读 SHA-256 见[原件清单](../../../resources/sources.sha256)。本地只留服务所用 WebP。

## 配准范围

[控制点表](controls.csv)以纸面左上角为原点，横向向右、纵向向下，地理坐标顺序为 WGS84 经度、纬度。沿线车站取铁路上站场矩形或线路端点，参考位置取项目现有站点。外围取城圈、铁路站位与现代城区或站区的大致对应位置，用来约束整张纸的方向和尺度。城市级参考位置取整，精度有限。站名文字不作为落点。

[构建程序](../../chih.py)用 32 点在 Web Mercator 中做平滑薄板样条变换，另留 13 站检查。按 64 像素网格反求源像素，检查网格有无翻折。纸面以外透明。服务按需读取第 6 至 12 级共 905 块 WebP，每块 512 × 512 像素。单独重建可在仓库根目录运行以下命令。

```bash
python3 huhangyong/chih.py --out ~/.cache/ClosedRailwayMap/local
python3 sujia/scripts/webmap.py --ui-only
```

13 个留出站与项目站位相差 370 至 2,941 米，中位数 2,306 米，最大值在嘉善。网页的配准偏差图层可逐站查看。偏差同时包含原图概括、符号读数与项目站位误差，图框、站表和外围地区无独立检验。两条线路都把全图放在「其他参考」并默认关闭。此图只供阅读路网和站序，配准已借用项目站点，不能反过来独立验证轨迹。
