"""Overlay the actual exported GeoJSON on the cached OSM background."""
import json,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from geometry import ROOT,project
W,H,LEFT,TOP=1350,2170,-21600,40200
top=248
Q=2
def xy(lon,lat):
    x,y=project.transform(lon,lat)
    return ((x-LEFT)/32,(TOP-y)/32)
navy='#132f43';paper='#fffef9';gold='#f8ce82';ink='#163448'
layers=json.loads((ROOT/'output/sujia.geojson').read_text('utf8'))['features']
lines=[(p['properties'],[xy(*pt) for pt in p['geometry']['coordinates']]) for p in layers if p['geometry']['type']=='LineString']
stations=[(p['properties'],xy(*p['geometry']['coordinates'])) for p in layers if p['properties'].get('id')]
base=Image.open(ROOT/'maps/osm_base.png').convert('RGB')
assert base.size==(W,H) and len(stations)==8 and len(lines)==28
im=Image.new('RGB',(W*Q,(H+top+86)*Q),paper)
im.paste(base.resize((W*Q,H*Q),Image.Resampling.BICUBIC),(0,top*Q))
d=ImageDraw.Draw(im)
def pt(x,y):return round(x*Q),round((top+y)*Q)
def drawline(coords,col,w):d.line([pt(*p) for p in coords],fill=col,width=round(w*Q),joint='curve')
def box(a,b,c,e,fill,r=0):d.rounded_rectangle([pt(a,b),pt(c,e)],radius=int(r*Q),fill=fill)
def dot(x,y,r,c):d.ellipse([pt(x-r,y-r),pt(x+r,y+r)],fill=c)
def txt(x,y,t,size,color=ink,style='Regular',anchor='mm',halo=0):
    loc=Path(os.environ.get('NOTO_CJK_DIR','/usr/share/fonts/opentype/noto'))
    f=ImageFont.truetype(str(loc/('NotoSansCJK-'+style+'.ttc')),size*Q,index=2)
    d.text(pt(x,y),t,fill=color,font=f,anchor=anchor,stroke_width=int(halo*Q),stroke_fill=paper)
box(0,-top,W,-86,navy)
txt(48,-174,'苏嘉铁路',72,paper,'Bold','lm')
drawline([(382,-207),(382,-130)],'#74909b',2)
txt(416,-174,'1936 年旧线复原',40,gold,'Bold','lm')
txt(1300,-180,stations[-1][0]['model_km']+' km',49,paper,'Bold','rm')
txt(1300,-124,'推定线长   /   全线八站',23,'#cce1e7','Regular','rm')
for x,c,label in [(45,'#1274b6','B  路基有据'),(337,'#de8318','C  走向推定'),(627,'#ba435b','D  位置待核')]:
    drawline([(x,-43),(x+53,-43)],c,11)
    txt(x+69,-45,label,28,ink,'Bold','lm')
dot(946,-43,13,ink);dot(946,-43,7,paper)
txt(975,-45,'站名及文献里程（km）',27,ink,'Regular','lm')
for x,y,label in [(214,907,'太  湖'),(719,166,'金鸡湖'),(739,304,'独墅湖'),(1094,532,'澄湖'),(1011,1333,'汾湖')]:
    txt(x,y,label,34 if x<250 else 24,'#235c79','Bold',halo=2)
for x,y,label in [(450,236,'苏州市区'),(481,366,'吴中区'),(778,716,'同里'),(474,777,'松陵'),(966,938,'金家坝'),(987,1071,'北厍'),(762,1253,'黎里'),(353,1326,'梅堰'),(414,1612,'盛泽镇'),(452,1951,'新塍'),(983,1841,'油车港'),(824,2125,'嘉兴市区')]:
    txt(x,y,label,26,'#5d6a70','Bold',halo=3)
for width in [20,11]:
    for p,pts in lines:drawline(pts,'white' if width==20 else p['stroke'],width)
# At this scale the canal intersection and the east-bank pier share a symbol.
sites={p['properties']['key']:xy(*p['geometry']['coordinates']) for p in layers if 'key' in p['properties']}
for key,label,dist,delta in [
    ('yinshan','尹山南 · 跨运河推定点',72,-28),
    ('yunlong','云龙大桥西堍',78,-22),
    ('beidou','平望北斗桥桥体',103,-45),
    ('rail75','75 号炮楼旁短轨',-88,102),
    ('pier76','76 号桥墩 · 运河东岸',84,-62),
    ('pier93','93 号桥址 · 晓星化纤北侧',-80,-65),
    ('pier97','97 号桥址 · 东方桥下',78,-84),
    ('pier99','99 号桥址 · 东方路',85,-48),
]:
    x,y=sites[key];side=1 if dist>0 else -1
    ex=x+dist;ey=y+delta
    drawline([(x,y),(ex,ey),(ex+side*18,ey)],paper,6)
    drawline([(x,y),(ex,ey),(ex+side*18,ey)],ink,2)
    dot(x,y,9,paper);dot(x,y,6,navy)
    txt(ex+side*28,ey-1,label,26,ink,'Bold','lm' if side>0 else 'rm',3.5)
for (p,(x,y)),(sign,dx,dy) in zip(stations,[(-1,74,-10),(1,76,-48),(-1,75,0),(-1,73,0),(-1,93,-66),(-1,101,24),(1,100,46),(1,56,0)]):
    ex=x+sign*dx;ey=y+dy
    drawline([(x,y),(ex,ey)],paper,8)
    drawline([(x,y),(ex,ey)],navy,3.5)
    dot(x,y,20,paper);dot(x,y,16,navy);dot(x,y,8,paper)
    name=p['name'].replace('（苏州）',' · 苏州')
    width=40*len(name)+147 if len(name)<5 else 340
    a=ex if sign==1 else ex-width
    box(a,ey-36,a+width,ey+36,navy,10)
    txt(a+15,ey-3,name,35,paper,'Bold','lm')
    txt(a+width-15,ey-1,p['km'],28,gold,'Bold','rm')
# Grid north and scale in projected metres.
box(1210,33,1302,192,paper,12)
txt(1256,64,'N',32,navy,'Bold')
d.polygon([pt(x,y) for x,y in [(1256,91),(1282,166),(1256,148),(1230,166)]],fill=ink)
box(38,2025,417,2134,paper,10)
for i in range(2):box(68+156.25*i,2091,68+156.25*(i+1),2104,navy if not i else '#819ca9')
for i,s in enumerate(['0','5','10 km']):txt(68+156.25*i,2061,s,25,ink,'Bold',('lm','mm','rm')[i])
box(0,H,W,H+86,navy)
txt(42,H+40,'现代底图  © OpenStreetMap contributors  ·  ODbL',26,paper,'Regular','lm')
txt(W-42,H+40,'2026.12   /   站址与线位均为推定',25,'#d4e8ed','Regular','rm')
im=im.resize((W,top+H+86),Image.Resampling.LANCZOS)
im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(ROOT/'maps/sujia_osm.png',optimize=True)
