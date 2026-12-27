// Bibliographic fields are separate from the display name and the base-map credit.
const album=name=>'https://map.rchss.sinica.edu.tw/search/?query_term='+encodeURIComponent(name)+'&query_field=album&query_op=and&match_type=phrase';
const zhejiang='https://gis.sinica.edu.tw/showwmts/index.php?l=China_50K_Zhejiang&s=ccts';
const reliefCredit='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.';
function corona(scene){
 return {
  title:'杭州闸口CORONA卫星影像·'+scene,
  author:'美国地质调查局（USGS）',file:'CORONA '+scene,date:'1968 年 11 月 18 日',
  url:'https://www.usgs.gov/centers/eros/science/usgs-eros-archive-declassified-data-declassified-satellite-imagery-1'
 };
}
export const mapSources={
 chih:{
  title:'沪宁沪杭甬铁路全图',
  author:'M. H. Chih',file:'滬寧滬杭甬鐵路全圖',date:'1927 年 3 月第三版',
  url:'https://raremaps.com/gallery/detail/69537/map-of-shanghai-nanking-and-shanghai-hangchow-ningpo-railways-with-branch-lines'
 },
 joint:{
  title:'江浙联界地形图',
  author:'参谋本部浙江省陆地测量局',file:'江浙聯界地形圖',date:'1936 年',url:album('江浙聯界地形圖')
 },
 ten:{
  title:'浙江一万分一地形图清绘图',
  author:'浙江省陆地测量局',file:'浙江一萬分一地形圖清繪圖',date:'1928–1939 年（已知图幅）',url:album('浙江一萬分一地形圖清繪圖')
 },
 h16:{
  title:'江苏省五万分一地形图',
  author:'中央研究院CCTS（藏）',file:'江蘇省五萬分一地形圖',date:'年代未详',
  url:'https://gis.sinica.edu.tw/showwmts/index.php?l=China_50K_Jiangsu&s=ccts'
 },
 h7:{
  title:'浙江省五万分一地形图·浙北',
  author:'中央研究院CCTS（藏）',file:'浙江省五萬分一地形圖（浙北）',date:'年代未详',url:zhejiang
 },
 east:{
  title:'浙江省五万分一地形图·浙东',
  author:'中央研究院CCTS（藏）',file:'浙江省五萬分一地形圖（浙東）',date:'年代未详',url:zhejiang
 },
 port:{
  title:'上海港第三图',
  author:'中央研究院（藏）',file:'上海港第三圖',date:'1935 年',
  url:'https://gis.sinica.edu.tw/showwmts/index.php?l=Shanghai_10K_1935_3&s=shanghai'
 },
 city:{
  title:'江浙联界地形图·嘉兴县治',
  author:'参谋本部浙江省陆地测量局',file:'江浙聯界地形圖·嘉興縣治',date:'1936 年 3 月',
  url:'https://map.rchss.sinica.edu.tw/detail/d8840575a52c05498acaa0fa6c31151e/'
 },
 ams:{
  title:'美国陆军制图局中国地形图',
  author:'美国陆军制图局',file:'China 1:250,000（L500，NH 51-1、51-5、51-9、51-10）',date:'1959 年',
  url:'https://maps.lib.utexas.edu/maps/ams/china/'
 },
 hangcao:{
  title:'沪杭甬铁路杭曹段平面图',
  author:'铁道部',file:'滬杭甬鐵路杭曹段平面圖（國史館藏，行政院 014-080400-0035-007）',date:'1936 年（档案目录年代）',
  url:'https://nha.drnh.gov.tw/index.php?act=Archive/search/1-20/eyJhY2NudW0iOiIiLCJzZWFyY2giOiIwMTQtMDgwNDAwLTAwMzUgIiwicHFmaWx0ZXIiOnt9LCJzb3J0YnkiOnsic2ZpZWxkIjoiYXBwbHlpbmRleCIsInNtb2RlIjoiYXNjIn19'
 },
 plan:{
  title:'建桥计划书图三·杭州市及钱塘江',
  author:'茅以升等',file:'建桥计划书图三·杭州市及钱塘江',date:'1934 年 11 月 11 日',
  url:'https://commons.wikimedia.org/wiki/File:Qiantang_River_Bridge_Plan_-_Map_of_Hangzhou_City.pdf'
 },
 contours:{
  title:'杭州现代等高线图',
  author:'DLR、Airbus',file:'Copernicus DEM GLO-30（N30E120）',date:'2010–2018 年（源数据）',
  url:'https://registry.opendata.aws/copernicus-dem/',credit:reliefCredit
 },
 u2:{
  title:'杭州U-2航空照片',
  author:'中央研究院（藏）',file:'杭州U-2航空照片',date:'1964 年',
  url:'https://gis.sinica.edu.tw/showwmts/index.php?l=airphoto_hangzhou_u2&s=hangzhou'
 },
 khf:corona('DS1105-2231DF086'),
 kha:corona('DS1105-2231DA092'),
 wb:{
  title:'杭州闸口WorldView-2卫星影像',
  author:'DigitalGlobe',file:'杭州闸口WorldView-2卫星影像',date:'2010 年 10 月 4 日',
  url:'https://livingatlas.arcgis.com/wayback/'
 },
 ningpo:{
  title:'宁波城市平面图',
  author:'美国陆军制图局',file:'China City Plans · Ning-po（L901）',date:'1945 年',
  url:'https://gallica.bnf.fr/ark:/12148/btv1b525087122/'
 }
};
