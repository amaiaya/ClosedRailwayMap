"""Trace uploaded 1:10,000 sheets. Run from sujia with python scripts/tenk.py."""
from geometry import unproject,build,ROOT,project
from jiaxing import shape,geo,err
from registration import render_fit,revised,model,coefficients
from shapely.geometry import Point,Polygon
import json,csv,numpy as np
from xml.etree import ElementTree as ET
folder=ROOT/'research/tenk'

def read_csv(name):
    with (folder/name).open(encoding='utf8') as src:
        return list(csv.DictReader(src))

rows=read_csv('ties.csv')
x,y=[np.array([complex(float(r[a]),float(r[b])) for r in rows]) for a,b in ['xy','uv']]
use=np.array([r['role']=='fit' for r in rows])
k,h=render_fit(revised)
def uv(z):return (z-705-142j)*k+h
def ll(p):return geo(uv(p))
def pix(lon,lat):
 import math
 z=256*complex((lon+180)/360*2**14-13685,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)*8192-6712)
 return (z-h)/k+705+142j
data=(rows,x,y,use)
q=read_csv('trace.csv')
a=np.array([complex(float(r['x']),float(r['y'])) for r in q])
idx={r['mark']:i for i,r in enumerate(q) if r['mark']}
f=model(data)
track=np.array([ll(f(z)) for z in a])
line=shape(track)
route,ix,km=build(folder/'baseline.csv')
D=json.loads((ROOT/'maps/osm.json').read_text(encoding='utf8'))
pond=Polygon(shape(np.array(D['347401105'][1])).coords).buffer(0)
canal=shape(np.array(D['651959751'][1]))
def rev(pt):return np.round(unproject.transform(pt.x,pt.y),7)
cross=line.intersection(canal)
def pt(lonlat):return Point(*project.transform(*lonlat))
def gap(z):return round(line.distance(pt(z)))
def diagnostics():
    with (folder/'residuals.csv').open('w',encoding='utf8',newline='') as file:
        out=csv.writer(file,lineterminator='\n')
        out.writerow(['id','role','modern_lon','modern_lat','residual_m','loo_m'])
        for i,r in enumerate(rows):
            out.writerow([r['id'],r['role'],*ll(y[i]).round(7),round(err(uv(f(x[i])),uv(y[i])),1),
                          round(err(uv(model(data,omit=i)(x[i])),uv(y[i])),1) if use[i] else ''])
    def rms(values):return round(np.sqrt(np.mean(np.square(values))),1)
    for mode in ['similarity','affine','axis']:
        errors=[err(uv(model(data,mode,i)(x[i])),uv(y[i])) for i in range(len(x))]
        print(mode,'check / leave one out (m)',*[rms(np.array(errors)[mask]) for mask in (~use,use)])
    with (folder/'samples.csv').open('w',encoding='utf8',newline='') as file:
        out=csv.writer(file,lineterminator='\n')
        before,after=shape(route),shape(build(folder/'hd/baseline.csv')[0])
        out.writerow(['x','y','mark','lon','lat','chain_m','gap_to_old_m','gap_to_current_m'])
        for z,r,p in zip(a,q,track):
            out.writerow([z.real,z.imag,r['mark'],*p.round(7),round(line.project(pt(p))),round(before.distance(pt(p)),1),round(after.distance(pt(p)),1)])
    print('total (m)',round(line.length),'pond (m)',round(line.intersection(pond).length),'tower (m)',gap([120.6953,30.9016]))
    print('canal intersection',rev(cross),'distance to previous main (m)',round(cross.distance(pt([120.707182,30.8986773]))))
    print('sensitivity (m)',[round(cross.distance(shape(np.array([ll(model(data,omit=i)(z)) for z in a])).intersection(canal))) for i in np.where(use)[0]])
    print('gaps (m)',[(s,gap(route[ix[s]])) for s in ['B65','P03','P04','S5','P05','P06','B75','P07','S6']])
    for z in ['west','station','east','seam1','seam2','cross','faint','end']:
        print(z,track[idx[z]].round(6),round(line.project(pt(track[idx[z]]))))
    assert len(a)==75 and cross.geom_type=='Point' and np.max(np.abs(np.diff(a)))<60

def compare():
    # Prior H16 and H7 image-space readings in research/atlas/compare.py.
    ties=read_csv('../atlas/ties.csv')
    j,t=[np.array([complex(float(r[key+'_x']),float(r[key+'_y'])) for r in ties if r['role']=='fit']) for key in ['js','zj']]
    k2,h2=coefficients(j,t)
    marks=[geo((z-620-22j)*k+h) for z in (815+486j,k2*(855+610j)+h2)]
    print('H7 / H16 offset (m)',[round(cross.distance(pt(p))) for p in marks])
    return marks

def kml():
    tree=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
    doc=ET.SubElement(tree,'Document')
    ET.SubElement(doc,'name').text='苏嘉铁路 · 北斗桥附近至王江泾南 · 万分之一图试读'
    for label,start,end,color in [('029 → 036　铁路符号','north','seam2','ff796000'),
                                  ('037　双线带推读至桥西','seam2','approach','ffc9610c'),
                                  ('037　跨运河短段插读','approach','cross','ff1765d9'),
                                  ('037　东岸转弯与直线','cross','faint','ffc9610c'),
                                  ('037　南段淡线推测，终点未接边','faint','end','ff1765d9')]:
        mark=ET.SubElement(doc,'Placemark')
        ET.SubElement(mark,'name').text=label
        ET.SubElement(mark,'description').text='图面配准试读，非测量。勿和全线重复导入。'
        style=ET.SubElement(ET.SubElement(mark,'Style'),'LineStyle')
        ET.SubElement(style,'color').text=color
        ET.SubElement(style,'width').text='4'
        path=track[idx[start]:idx[end]+1]
        ET.SubElement(ET.SubElement(mark,'LineString'),'coordinates').text=' '.join(f'{lon:.7f},{lat:.7f},0' for lon,lat in path)
    ET.indent(tree)
    ET.ElementTree(tree).write(ROOT/'output/shengze_10k.kml',encoding='utf-8',xml_declaration=True)

def diagram():
    def back(p):
        return (pix(*p)-f(0j))/(f(1+0j)-f(0j))
    def pts(v):
        return ' '.join(f'{z.real:.1f},{z.imag:.1f}' for z in v)
    def series(lls):return pts(back(p) for p in lls)
    def text(x,y,t,size=20,color='#21394a',bold=500):
        return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{bold}">{t}</text>'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="1160" viewBox="0 0 1260 1160" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">',
         '<title>苏嘉铁路万分之一图接边与过河判读</title>',
         '<rect width="1260" height="1160" fill="#fff"/>',
         text(30,49,'苏嘉铁路　北斗桥附近至王江泾南',34,'#183746',700),
         text(31,87,'1936 年测绘、1937 年制版的四幅地形图  /  按内图框接边  /  上方约为北',20),
         '<g transform="translate(30 120)">',
         '<defs><clipPath id="mask"><rect width="1200" height="940"/></clipPath></defs>',
         '<rect width="1200" height="940" fill="#f8f5ed"/>',
         '<rect width="600" height="470" fill="#e3f2ed"/><rect x="600" y="470" width="600" height="470" fill="#e3f2ed"/>',
         '<g clip-path="url(#mask)" stroke-linejoin="round" stroke-linecap="round">',
         f'<polygon points="{series(D["347401105"][1])}" fill="#afdae9"/>',
         f'<polyline points="{series(D["651959751"][1])}" fill="none" stroke="#91c9e2" stroke-width="13"/>',
         '<path d="M600 0V940M0 470H1200" stroke="#8b9998" stroke-width="2" stroke-dasharray="5 7"/>',
         f'<polyline points="{series(route[ix["B65"]-6:ix["J02"]+1:2])}" stroke="#ac4a72" stroke-width="4" stroke-dasharray="9 7" fill="none"/>']
    for lo,hi,color in [('north','seam2','#006556'),('seam2','approach','#2167b1'),('approach','cross','#d26913'),('cross','faint','#2167b1'),('faint','end','#d26913')]:
        section=a[idx[lo]:idx[hi]+1]
        dash='stroke-dasharray="7 7"' if color=='#d26913' else ''
        svg.append(f'<polyline points="{pts(section)}" stroke="{color}" stroke-width="6" fill="none" {dash}/>')
    svg+=['</g>','<rect width="1200" height="940" stroke="#9da8ac" fill="none"/>']
    for u,v,label in [(20,47,'029'),(630,47,'030'),(20,525,'036'),(630,580,'037')]:
        svg.append(text(u,v,label,27,'#496465',700))
    for u,v,label in [(20,79,'谢天港'),(630,79,'田禾浜'),(20,557,'盛泽镇'),(630,612,'王江泾镇')]:
        svg.append(text(u,v,label,23))
    for u,v,label in [(210,38,'北接五景村'),(229,187,'进站前连续反弯'),(295,302,'桥北荡'),(242,391,'盛泽站场约 670 米'),(633,390,'本幅未见正线'),(325,583,'东北角约 326 米'),(748,650,'史家浜附近'),(970,595,'过运河候选'),(786,789,'王江泾镇东'),(737,916,'南接下睦港待核'),(914,210,'京杭大运河')]:
        svg.append(text(u,v,label,21))
    svg+=['<path d="M495 563L579 477" stroke="#233c48" stroke-width="2"/>',
          '<path d="M255 412L341 421" stroke="#006556" stroke-width="13" stroke-linecap="round"/>']
    for name in ['station','seam1','seam2','cross','end']:
        z=a[idx[name]]
        svg.append(f'<circle cx="{z.real}" cy="{z.imag}" r="6" fill="white" stroke="#153d45" stroke-width="3"/>')
    for j,(label,col) in enumerate([('铁路符号','#006556'),('双线带推读','#2167b1'),('桥位插读或淡线','#d26913'),('上版主线','#ac4a72')]):
        u=53+(j%2)*231;v=718+54*(j//2)
        dash='stroke-dasharray="8 6"' if j>=2 else ''
        svg.extend([f'<path d="M{u} {v}h52" stroke="{col}" stroke-width="5" {dash}/>',text(u+63,v+7,label,20)])
    svg+=['<path d="M54 883v8h129v-8" fill="none" stroke="#183746" stroke-width="3"/>',text(78,875,'约 1 km'),
          '</g>',text(30,1104,'蓝色水系为现代参照。镇东淡线未能追至南图边，图上保留缺口。',20),
          text(30,1138,'线迹据四张来图估读　·　现代水系 © OpenStreetMap contributors  /  ODbL　·　ClosedRailwayMap',17,'#4a6170'),'</svg>']
    (folder/'sheets.svg').write_text('\n'.join(svg)+'\n',encoding='utf8')

if __name__=='__main__':
    diagnostics()
    compare()
    kml()
    diagram()

def add_web_data(dst):
    dst['checks']['ten']=[dict(id=r['id'],name=r['feature'],mapped=ll(f(x[i])).round(7).tolist(),
                              modern=ll(y[i]).round(7).tolist(),metres=round(err(uv(f(x[i])),uv(y[i]))))
                           for i,r in enumerate(rows) if not use[i]]
    dst['tenPrevious']=route[ix['P02']:ix['J02']+1].round(7).tolist()

def raster(source):
    """Private scans, rectified by inner neatline. Keep attribution visible."""
    from PIL import Image
    from hashlib import sha256
    import math
    sheets=[
        (29,(171,204,1362,1139),'542e9fc775433e9cbb3f567249c392fed2ca8b25f64f210e89f043a332b40a57'),
        (30,(167,239,1369,1181),'f657ae9b5dc7181db38bc37558f00b6fc7475ebba9a9e705649ea4b724b99f1c'),
        (36,(172,235,1356,1166),'a9a63e62b64963dcecdb848651469d4b48827d297123cdcdfb36ee3341193e0e'),
        (37,(181,206,1373,1143),'daa6260d4989c540a5689049043607a971d567877b1d7faa0aa37b855a102cb4')]
    im=Image.new('RGBA',(2400,1880))
    for i,(n,box,digest) in enumerate(sheets):
        path=source/f'{n}.webp'
        if sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError(f'Recheck neatlines: {path}')
        with Image.open(path) as scan:
            im.paste(scan.crop(box).resize((1200,940),Image.Resampling.LANCZOS),(1200*(i%2),940*(i//2)))
    b=2*uv(f(0j))
    s=2*uv(f(1+0j))-b
    corners=[s*complex(i,j)+b for i in (0,1200) for j in (0,940)]
    l,t=[math.floor(min(g(z) for z in corners)) for g in (np.real,np.imag)]
    r,d=[math.ceil(max(g(z) for z in corners)) for g in (np.real,np.imag)]
    inv=2/s
    origin=(complex(l,t)-b)*inv
    result=im.transform((r-l,d-t),Image.Transform.AFFINE,(inv.real,-inv.imag,origin.real,inv.imag,inv.real,origin.imag),Image.Resampling.BICUBIC)
    return result,[geo(complex(l,d)/2)[::-1].tolist(),geo(complex(r,t)/2)[::-1].tolist()]
