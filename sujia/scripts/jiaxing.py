"""Reproduce the Jiaxing registration, diagnostics and comparison KML offline."""
import csv,json,math
from xml.etree import ElementTree as ET
from shapely.geometry import LineString, Point
from geometry import ROOT,build,project,geod,np
J=ROOT/'research/jiaxing'
def read(file):
    with (J/file).open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(file,header,rows):
    with (J/file).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
def geo(z):
    lon=(13685+z.real/256)*360/16384-180
    lat=math.degrees(math.atan(math.sinh(math.pi*(1-(6712+z.imag/256)/8192))))
    return np.array([lon,lat])
def err(a,b):return geod.inv(*geo(a),*geo(b))[-1]
def shape(ll):return LineString(np.array(project.transform(*ll.T)).T)
def dist(line,point):return line.distance(Point(*project.transform(*point)))
def fit(idx):
    return np.linalg.lstsq(np.column_stack([X[idx],np.ones(sum(idx))]),U[idx],rcond=None)[0]
def east(ll,lat):
    return np.interp(lat,*ll[::-1,::-1].T)
def offset(ll,lat,ref_lon):
    lon=east(ll,lat)
    return np.sign(lon-ref_lon)*geod.inv(lon,lat,ref_lon,lat)[-1]
def kmroute(f):
    ll,i,k=build(f)
    return ll[i['P07']:], k[-1]-k[i['S6']]
controls=read('controls.csv')
X,U=[np.array([complex(int(r[x]),int(r[y])) for r in controls]) for x,y in ['xy','uv']]
train=np.array([r['role']=='fit' for r in controls])
a,b=fit(train)
obs=[]
for i,r in enumerate(controls):
    e=err(a*X[i]+b,U[i])
    c,d=fit(train & (np.arange(len(X))!=i))
    obs.append([r['id'],r['role'],*geo(U[i]).round(7),round(e,1),round(err(c*X[i]+d,U[i]),1) if train[i] else ''])
write('residuals.csv','id role reference_lon reference_lat residual_m leave_one_out_m',obs)
old,k0=kmroute(J/'baseline.csv')
new,k1=kmroute(ROOT/'research/alignment.csv')
water=np.array(json.loads((ROOT/'maps/osm.json').read_text())['651959751'][1])
water=water[water[:,1].argsort()[::-1]]
raw=[];adjusted=[];rows=[]
for r in read('trace.csv'):
    x,y=int(r['x']),int(r['y'])
    lon,lat=geo(a*complex(x,y)+b)
    raw.append((lon,lat))
    ex=['','','','']
    if r['canal_x']:
        assert water[-1,1]<=lat<=water[0,1]
        rel=east(water,lat)+abs(a)*(x-int(r['canal_x']))*360/(256*16384)
        adjusted.append((rel,lat))
        ex=[round(rel,7),round(offset(old,lat,rel)),round(offset(new,lat,rel)),round(offset(new,lat,east(old,lat)))]
    rows.append([x,y,round(lon,7),round(lat,7),round(dist(shape(old),[lon,lat])),round(dist(shape(new),[lon,lat])),*ex])
write('sampled.csv','x y lon lat old_nearest_m new_nearest_m bank_lon old_minus_bank_m new_minus_bank_m new_minus_old_m',rows)
raw,adjusted=np.array(raw),np.array(adjusted)
site=np.array([120.76238103,30.77298536])
if __name__=='__main__':
    print('transform',a,b)
    for tag,col in [('fit',4),('fit',5),('check',4)]:
        v=np.array([r[col] for r in obs if r[1]==tag])
        print(tag,col,'RMS / max', np.sqrt(np.mean(v**2)),max(v))
    print('legs',k0,k1,'R17 m',dist(shape(new),site))
    for col in [4,5,7,8]:
        v=np.abs([r[col] for r in rows if 690<=r[1]<=1454])
        print('690–1454',col,len(v),np.median(v),v.max())
    lat=np.linspace(30.8854,30.804,5001)
    delta=[offset(new,t,east(old,t)) for t in lat]
    print('max west',min(delta),lat[np.argmin(delta)],'max east',max(delta),lat[np.argmax(delta)])
    assert not shape(new).intersects(shape(water))
    k=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
    doc=ET.SubElement(k,'Document')
    def add(parent,key,txt):ET.SubElement(parent,key).text=txt
    add(doc,'name','王江泾至嘉兴 · 线位考证（仅供比对）')
    add(doc,'description','H7 中央研究院 CCTS 浙江五万分一图层。今河道 © OpenStreetMap contributors / ODbL。线位均属推定。')
    for n,ll,color,w in [('上一版 be50bc7',old,'ff5852c5','4'),('H7 整体配准 · 未修正',raw,'ff9d5496','2'),('按河道间距推算 · 局部',adjusted,'ff407aba','2'),('修订主线',new,'ff756200','5')]:
        p=ET.SubElement(doc,'Placemark');add(p,'name',n)
        style=ET.SubElement(ET.SubElement(p,'Style'),'LineStyle')
        add(style,'color',color);add(style,'width',w)
        g=ET.SubElement(p,'LineString');add(g,'tessellate','1')
        add(g,'coordinates',' '.join('%.7f,%.7f,0'%tuple(v) for v in ll))
    p=ET.SubElement(doc,'Placemark');add(p,'name','秋泾桥附近 · R17 网页标点，待核')
    add(ET.SubElement(p,'Point'),'coordinates','%.8f,%.8f,0'%tuple(site))
    ET.indent(k)
    file=ROOT/'output/jiaxing_comparison.kml'
    ET.ElementTree(k).write(file,encoding='utf-8',xml_declaration=True)
    shapes=ET.parse(file).findall('.//{*}LineString/{*}coordinates')
    assert len(shapes)==4
    for shp,ref in zip(shapes,[old,raw,adjusted,new]):
        ll=np.array([list(map(float,r.split(',')[:2])) for r in shp.text.split()])
        assert np.max(abs(ll-ref))<5.1e-8
