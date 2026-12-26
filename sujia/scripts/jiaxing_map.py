"""Two study insets and a metric OSM map. See research/jiaxing/README.md."""
from jiaxing import new,old,site,project,ROOT,J,build
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
import os,sys,math
if len(sys.argv)>1:
    import osm_background as osm
    # This mode is optional and requires pyosmium.
    osm.W,osm.H,osm.LEFT,osm.TOP,osm.SCALE=760,1600,1600,-10700,10
    osm.render(osm.extract(Path(sys.argv[1])),ROOT/'maps/jiaxing_base.png')
navy='#133147';green='#006f6a';rust='#c14739';white='#fffefa'
W,H=1410,1910
im=Image.new('RGB',(W,H),'#f6f4ee')
im.paste(Image.open(ROOT/'maps/jiaxing_base.png'),(30,190))
d=ImageDraw.Draw(im)
def label(x,y,s,size=24,c=navy,b=True,anchor='lm',h=0):
    font=Path(os.getenv('NOTO_CJK_DIR','/usr/share/fonts/opentype/noto'))/('NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc')
    d.text((x,y),s,font=ImageFont.truetype(str(font),size,index=2),fill=c,anchor=anchor,stroke_width=h,stroke_fill=white)
def line(p,c,w):d.line(p,fill=c,width=w,joint='curve')
def pt(p):
    x,y=project.transform(*p)
    return (30+(x-1600)/10,190+(-10700-y)/10)
def marker(p,dx,dy,text,c=navy):
    x,y=pt(p);u,v=x+dx,y+dy
    line([(x,y),(u,v)],white,6);line([(x,y),(u,v)],c,2)
    d.ellipse((x-8,y-8,x+8,y+8),fill=white,outline=c,width=4)
    label(u+(7 if dx>0 else -7),v,text,24,c,True,'lm' if dx>0 else 'rm',3)
d.rectangle((0,0,W,158),fill=navy)
label(40,53,'苏嘉铁路   /   王江泾至嘉兴',48,white)
label(40,118,'旧图与现代水系对照    ·    1936 年正线推定',25,'#c6e0e4',False)
ll,ix,k=build()
length=k[-1]-k[ix['S6']]
label(W-38,57,f'{length:.3f} km',43,'#ffd59a',True,'rm')
label(W-38,117,f'文献站距 14.819 km    /    差值 {(length-14.819)*1000:+.0f} m',23,white,False,'rm')
start=next(i for i in range(ix['B75'],ix['P07']) if pt(ll[i])[0]>=31)
line(list(map(pt,ll[start:ix['P07']+1])),white,10)
line(list(map(pt,ll[start:ix['P07']+1])),green,6)
for route,c in [(old,rust),(new,green)]:
    p=list(map(pt,route))
    line(p,white,10)
    if c==green:line(p,c,6)
    else:
        for j in range(0,len(p)-1,5):line(p[j:j+4],c,5)
marker(ll[ix['S6']],90,-22,'王江泾站  ①')
marker(ll[ix['J03a']],120,41,'② 向东南折出',green)
marker(ll[ix['J04']],-100,48,'东方路北段')
marker(site,-87,-47,'秋泾桥附近 · 网页标点')
marker(ll[-1],-123,-6,'嘉兴站')
marker([120.707479,30.897366],111,-13,'跨运河推定处')
label(208,790,'京杭大运河',22,'#277492',True,'mm',3)
line([(429,646),(480,646)],rust,2)
line([(297,747),(360,747)],green,2)
label(543,644,'上版线位',23,rust,True,'mm',3)
label(423,740,'修订线位',23,green,True,'mm',3)
label(742,245,'↑ 北',24,navy,True,'mm',3)
line([(67,1740),(67,1750),(167,1750),(167,1740)],navy,4)
label(117,1716,'1 km',20,navy,True,'mm',3)
for y,t,src,caption in [(217,'①   王江泾站与运河东岸','station.png',['图左为运河，右边黑白相间的是铁路。','站名可辨，无法由此量出站房中心。']),(956,'②   离开运河的弯道','bend.png',['过弯后铁路向东南穿过水网。','主线按双桥镇及马库滙镇图重绘。'])]:
    label(830,y,t,31)
    im.paste(Image.open(J/src).resize((540,540),Image.Resampling.LANCZOS),(830,y+41))
    for i,s in enumerate(caption):label(830,y+619+36*i,s,23,navy,False)
d.rounded_rectangle((825,1674,1380,1789),radius=12,fill='#e3eae5')
label(846,1706,'旧图局部各自放大，未与左图等比例。',23)
label(846,1751,'图上差距表示版本变化，实际误差未知。',23,navy,False)
label(32,1833,'现代底图  © OpenStreetMap contributors  /  ODbL     ·     旧图  © 中央研究院 CCTS《浙江省五萬分一地形圖》',22,navy,False)
label(32,1872,'2026.12.26     /     主线 WGS84     /     右侧为非商业研究节选，原图具体修测年待核。',21,'#4f656d',False)
im.save(ROOT/'maps/jiaxing_comparison.png',optimize=True)
