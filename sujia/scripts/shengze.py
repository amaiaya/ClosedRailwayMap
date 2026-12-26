"""Measure mapped discrepancies. Neither line is used to fit the map."""
from xml.etree import ElementTree as ET
import csv,json,os
from shapely.geometry import Polygon
from PIL import Image,ImageDraw,ImageFont
from geometry import ROOT,build,project,unproject,np
from jiaxing import J,read,shape,geo
from registration import old,revised,render_fit
from shapely.geometry import Point
DIR=ROOT/'research/shengze'
def pixels():
    with (DIR/'trace.csv').open(encoding='utf8') as f:
        return np.array([complex(int(row['x']),int(row['y'])) for row in csv.DictReader(f)])
def mapped(edition):
    k,h=render_fit(edition)
    return np.array([geo(k*z+h) for z in pixels()])
ll,ix,km=build()
names={'P03':'北斗桥以南','P04':'进站西弯','S5':'盛泽站候选','P05':'盛泽站以东','P06':'群铁村方向','B75':'75 号桥附近','P07':'跨运河后','S6':'王江泾站候选'}
def nearest(line,lonlat):
    p=Point(*project.transform(*lonlat))
    q=line.interpolate(line.project(p))
    return list(unproject.transform(q.x,q.y)),p.distance(q)
def gaps(edition):
    line=shape(mapped(edition))
    result=[]
    for key,name in names.items():
        p=ll[ix[key]]
        q,d=nearest(line,p)
        result.append(dict(id=key,name=name,track=p.tolist(),historic=np.round(q,7).tolist(),distance=round(d)))
    return result
def write_tables():
    with (DIR/'gaps.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('registration id name model_lon model_lat old_map_lon old_map_lat distance_m'.split())
        for label,edition in [('revised',revised),('original',old)]:
            for r in gaps(edition):
                w.writerow([label,r['id'],r['name'],*r['track'],*r['historic'],r['distance']])
    k,h=render_fit(revised)
    line=shape(ll[ix['B65']:])
    with (DIR/'south.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('x y old_map_lon old_map_lat model_lon model_lat distance_m'.split())
        for row in read('trace.csv'):
            x,y=int(row['x']),int(row['y'])
            if y<650:continue
            p=geo(k*complex(x,y)+h)
            q,d=nearest(line,p)
            w.writerow([x,y,*p.round(7),*np.round(q,7),round(d)])
def terrain():
    data=json.loads((ROOT/'maps/osm.json').read_text(encoding='utf8'))
    pond=Polygon(shape(np.array(data['347401105'][1])).coords).buffer(0)
    canal=shape(np.array(data['651959751'][1]))
    with (ROOT/'research/landmarks.csv').open(encoding='utf8') as f:
        tower=next(r for r in csv.DictReader(f) if '75号桥' in r['label'])
    p=list(map(float,(tower['lon'],tower['lat'])))
    with (DIR/'terrain.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source lake_intersection_m tower_distance_m canal_lon canal_lat'.split())
        for key,v in [('model',ll[ix['B65']:ix['S6']+1]),('revised',mapped(revised)),('original',mapped(old))]:
            line=shape(v)
            pt=line.intersection(canal)
            assert pt.geom_type=='Point'
            w.writerow([key,round(line.intersection(pond).length),round(nearest(line,p)[1]),*np.round(unproject.transform(pt.x,pt.y),7)])
def save_kml():
    doc=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
    root=ET.SubElement(doc,'Document')
    ET.SubElement(root,'name').text='盛泽至王江泾 · 旧图与模型的分歧（不要作为轨迹导入）'
    for label,kind,path,col in [('当前主线','model',ll[ix['B65']:ix['S6']+1],'ff5141bf'),('H7 旧图判读线 · 未做局部纠偏','trace',mapped(revised),'ff807000')]:
        mark=ET.SubElement(root,'Placemark')
        ET.SubElement(mark,'name').text=label
        style=ET.SubElement(ET.SubElement(mark,'Style'),'LineStyle')
        ET.SubElement(style,'color').text=col
        ET.SubElement(style,'width').text='4'
        ET.SubElement(ET.SubElement(mark,'LineString'),'coordinates').text=' '.join(f'{lon:.7f},{lat:.7f},0' for lon,lat in path)
    ET.indent(doc)
    ET.ElementTree(doc).write(ROOT/'output/shengze_h7.kml',encoding='utf-8',xml_declaration=True)
def plot():
    k,h=render_fit(revised)
    def pos(point):
        x,y=point
        w=256*complex((x+180)/360*16384-13685,(1-np.arcsinh(np.tan(np.radians(y)))/np.pi)*8192-6712)
        v=(w-h)/k
        return round(v.real+680),round(v.imag+215)
    im=Image.new('RGB',(1300,987),'#f8f6ef')
    crop=Image.open(J/'sheets.webp').crop((575,32,1875,792)).convert('RGB')
    im.paste(Image.blend(crop,Image.new('RGB',crop.size,'#fffdf6'),.19),(0,145))
    d=ImageDraw.Draw(im)
    def text(x,y,s,size=23,c='#182d37',bg=False):
        f=ImageFont.truetype(os.path.join(os.getenv('NOTO_CJK_DIR','/usr/share/fonts/opentype/noto'),'NotoSansCJK-Bold.ttc'),size,index=2)
        if bg:
            l,t,r,b=d.textbbox((x,y),s,font=f,anchor='mm')
            d.rounded_rectangle((l-10,t-8,r+10,b+8),radius=7,fill='#fffdf6',outline=c,width=2)
        d.text((x,y),s,font=f,fill=c,anchor='mm' if bg else 'lt')
    red='#bc2441';teal='#006561'
    text(36,24,'盛泽至王江泾  /  两条线在哪里分开？',40)
    for x,col,label in [(40,red,'现有复原线'),(297,teal,'五万分一旧图线迹')]:
        d.line((x,106,x+56,106),fill=col,width=6);text(x+70,94,label,23,col)
    text(658,95,'虚线连接模型点与旧图线迹的最近点',22)
    for ln,col in [(ll[ix['B65']:ix['S6']+1],red),(mapped(revised),teal)]:
        path=[pos(p) for p in ln if pos(p)[1]>145]
        d.line(path,fill='#fffdf5',width=10,joint='curve')
        d.line(path,fill=col,width=6,joint='curve')
    for r in gaps(revised):
        if r['id'] not in ('S5','P06','B75','S6'):continue
        p=np.array(pos(r['track']));q=np.array(pos(r['historic']))
        for f in np.arange(0,1,.12):
            d.line([tuple(p+f*(q-p)),tuple(p+min(1,f+.07)*(q-p))],fill='#292432',width=3)
        for (x,y),c in [(q,teal),(p,red)]:d.ellipse((x-7,y-7,x+7,y+7),fill=c,outline='white',width=2)
        dx,dy={'S5':(0,55),'P06':(-74,75),'B75':(158,-112),'S6':(132,-4)}[r['id']]
        text(p[0]+dx,p[1]+dy,r['name']+'  '+str(r['distance'])+' m',22,'#1d3040',True)
    text(36,931,'H7 © 中央研究院 CCTS   ·   浙江五万分一图   /   图上差距包含配准和判读偏差，不能直接当作轨道定位误差。',21)
    im.save(DIR/'comparison.jpg',quality=87)
if __name__=='__main__':
    write_tables()
    terrain()
    save_kml()
    plot()
