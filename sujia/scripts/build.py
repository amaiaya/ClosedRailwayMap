"""Run with Python 3.10+. All paths are relative to this project."""
import csv,json
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from geometry import ROOT,build,geod

def read(path):
    with (ROOT/path).open(encoding="utf8") as f:return list(csv.DictReader(f))
def write(path,rows):
    with (ROOT/path).open('w',encoding="utf8",newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
out=ROOT/'output'
out.mkdir(exist_ok=True)
ll,ix,k=build()
st=read('stations/input.csv')
legs=read('research/segments.csv')
sites=read('research/landmarks.csv')
prev=hist=0.
for r in st:
    i=ix[r['id']]
    h=float(r['km'])
    r.update(lon=f'{ll[i,0]:.6f}',lat=f'{ll[i,1]:.6f}',model_km=f'{k[i]:.3f}',
             delta_m=round((k[i]-h)*1000),leg_delta_m=round(((k[i]-prev)-(h-hist))*1000))
    prev,hist=k[i],h
write('stations/stations.csv',st)
colors={'A':'#048761','B':'#1274b6','C':'#de8318','D':'#ba435b'}
names={'A':'实证','B':'较有依据','C':'走廊推定','D':'待核'}
def add(e,key,t=None,**kw):
    a=ET.SubElement(e,key,**kw)
    if t is not None:a.text=str(t)
    return a
def save(e,path):
    ET.indent(e)
    ET.ElementTree(e).write(out/path,encoding='utf-8',xml_declaration=True)
def folder(parent,name):
    f=add(parent,'Folder')
    add(f,'name',name)
    return f
def doc(name):
    root=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
    d=add(root,'Document')
    add(d,'name',name)
    add(d,'description','1936 年通车走廊复原推定。WGS84。非实测。地图参照 © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright')
    return root,d
def coords(a):return ' '.join(f'{x:.7f},{y:.7f},0' for x,y in a)
def line(d,name,a,desc,style=None):
    f=add(d,'Placemark')
    add(f,'name',name)
    add(f,'description',desc)
    if style:add(f,'styleUrl','#'+style)
    g=add(f,'LineString')
    add(g,'tessellate','1')
    add(g,'coordinates',coords(a))
def tagpoint(f,r,name,description):
    p=add(f,'Placemark')
    add(p,'name',name)
    add(p,'description',description)
    add(add(p,'Point'),'coordinates',r['lon']+','+r['lat']+',0')
root,d=doc('苏嘉铁路 · 吴县至嘉兴')
line(d,'苏嘉铁路（推定）',ll,f'估计线长 {k[-1]:.3f} km。文献 74.440 km。含低可信度区间。')
save(root,'sujia.kml')
root,d=doc('苏嘉铁路 · 分段证据与候选站址')
for s,col in colors.items():
    a=add(add(d,'Style',id=s),'LineStyle')
    add(a,'color','ff'+col[5:]+col[3:5]+col[1:3])
    add(a,'width','5')
f=folder(d,'分段 · 蓝 B / 橙 C / 红 D')
first=0
features=[]
for j,r in enumerate(legs,1):
    last=ix[r['end']]
    assert last>first
    a=ll[first:last+1]
    s=r['grade']
    r.update(start_km=f'{k[first]:.3f}',end_km=f'{k[last]:.3f}',length_m=round(1000*(k[last]-k[first])))
    name=f"{j:02d} · {s} {r['label']}"
    desc=f"{names[s]}｜模型 {k[first]:.3f}–{k[last]:.3f} km\n{r['detail']}\n依据 {r['source']}（见资料表）"
    line(f,name,a,desc,s)
    features.append(dict(type='Feature',properties=dict(r,stroke=colors[s],**{'stroke-width':4}),geometry=dict(type='LineString',coordinates=a.tolist())))
    first=last
assert first==len(ll)-1
write('research/lengths.csv',legs)
for title,rows in [('八站 · 站址均为估计',st),('参照地物及候选渡点',sites)]:
    f=folder(d,title)
    for r in rows:
        if 'id' in r:
            name=r['name']+' · '+r['km']+' km'
            desc=f"站位 {r['grade']}｜模型 {r['model_km']} km｜累计差 {int(r['delta_m']):+d} m\n"+r['description']
        else:name=r['label'];desc=r['note']
        tagpoint(f,r,name,desc+'\n依据 '+r['source'])
        features.append(dict(type='Feature',properties=dict(r,title=name),geometry=dict(type='Point',coordinates=[float(r['lon']),float(r['lat'])])))
save(root,'sujia_detail.kml')
(out/'sujia.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
gp=ET.Element('gpx',version='1.1',creator='Sujia railway reconstruction',xmlns='http://www.topografix.com/GPX/1/1')
track=add(gp,'trk')
add(track,'name','苏嘉铁路 · 推定')
add(track,'desc','吴县至嘉兴，历史路线复原；底图参照 © OpenStreetMap contributors, ODbL')
seg=add(track,'trkseg')
for x,y in ll:add(seg,'trkpt',lat=f'{y:.7f}',lon=f'{x:.7f}')
save(gp,'sujia.gpx')
print(len(ll),k[-1],[(s,sum(r['length_m'] for r in legs if r['grade']==s)) for s in colors])
# Show only the divergent section in a separate, non-import comparison.
a,b,h=build(ROOT/'research/trials/06.csv')
rt,dd=doc('盛泽 · 两种假设（勿当作两条铁路导入）')
for tag,points,col,station in [
        ('南侧 · 主方案',ll[ix['P02']:ix['P07']+1],'fff68320',ll[ix['S5']]),
        ('北侧 · 备选',a[b['P02']:b['P07']+1],'ff4258ca',a[b['S5']])]:
    style=add(add(dd,'Style',id='alt'+col),'LineStyle')
    add(style,'color',col)
    add(style,'width',5)
    line(dd,tag,points,'分歧区间。两方案的盛泽旧站均为假设。','alt'+col)
    tagpoint(dd,dict(lon=str(station[0]),lat=str(station[1])),'盛泽站 · '+tag,'候选站场')
save(rt,'shengze_comparison.kml')
