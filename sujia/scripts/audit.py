"""Independent format, chainage and modern-water checks. No network access."""
import csv, json, xml.etree.ElementTree as ET
from shapely.geometry import Point,LineString,Polygon
from geometry import ROOT,build,geod,project,unproject,np
def write(file,headers,rows):
    with (ROOT/file).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(headers.split());w.writerows(rows)
def read(xml):
    return ET.parse(ROOT/'output'/xml)
def lines(xml):
    return [np.array([[float(v) for v in p.split(',')[:2]] for p in a.text.split()]) for a in read(xml).findall('.//{*}LineString/{*}coordinates')]
def join(pieces):
    for a,b in zip(pieces,pieces[1:]):assert np.array_equal(a[-1],b[0])
    return np.concatenate([pieces[0]]+[a[1:] for a in pieces[1:]])
def shape(ll):return LineString(np.array(project.transform(*ll.T)).T)
ll,ix,k=build()
assert len(lines('sujia.kml'))==1
assert np.array_equal(lines('sujia.kml')[0],ll)
detail=lines('sujia_detail.kml')
assert np.array_equal(join(detail),ll)
pts=read('sujia_detail.kml').findall('.//{*}Point/{*}coordinates')
for j,c in enumerate(pts[:8]):
    x,y=map(float,c.text.split(',')[:2])
    assert geod.inv(x,y,*ll[ix['S'+str(j)]])[-1]<.12
gp=read('sujia.gpx')
assert len(gp.findall('.//{*}trkseg'))==1
assert np.array_equal(np.array([[float(a.get('lon')),float(a.get('lat'))] for a in gp.findall('.//{*}trkpt')]),ll)
gj=json.loads((ROOT/'output/sujia.geojson').read_text(encoding='utf8'))
assert np.array_equal(join([np.array(x['geometry']['coordinates']) for x in gj['features'] if x['geometry']['type']=='LineString']),ll)
with (ROOT/'research/landmarks.csv').open(encoding='utf8') as src:
    sites=list(csv.DictReader(src))
markers=[f for f in gj['features'] if f['geometry']['type']=='Point' and 'id' not in f['properties']]
assert len(pts)==8+len(sites) and len(markers)==len(sites)
bridges={'pier40':40,'pier42':42,'beidou':65,'rail75':75,'pier76':76,'pier93':93,'pier97':97,'pier99':99}
labels={r['key']:r['label'] for r in sites}
assert len(labels)==len(set(labels.values()))==len(sites)
assert all(labels[key]==f'{number}号桥' for key,number in bridges.items())
assert labels['changhong']=='长虹村碉堡群'
assert labels['wjbank']=='王江泾疑似路基'
names=read('sujia_detail.kml').findall('.//{*}Placemark[{*}Point]/{*}name')
assert len(names)==len(pts)
for r,f,c,name in zip(sites,markers,pts[8:],names[8:]):
    assert r['key'] and f['properties']['key']==r['key']
    assert r['label']==name.text==f['properties']['label']==f['properties']['title']
    assert r['note'] and r['note']==f['properties']['note']
    assert [float(r['lon']),float(r['lat'])]==f['geometry']['coordinates']==list(map(float,c.text.split(',')[:2]))
s=shape(ll)
assert s.is_simple and s.is_valid and np.isfinite(ll).all()
# Measure only after reading the independent landmark coordinates.
offsets=[]
for site in sites:
    p=Point(*project.transform(float(site['lon']),float(site['lat'])))
    q=s.interpolate(s.project(p))
    offsets.append([site['label'],f'{p.distance(q):.1f}',f'{p.x-q.x:.1f}',f'{p.y-q.y:.1f}'])
write('research/landmark_offsets.csv','label distance_m east_m north_m',offsets)
d=np.diff(k)*1000
assert min(d)>0 and max(d)<40.05
data=json.loads((ROOT/'maps/osm.json').read_text(encoding='utf8'))
def tests(line):
    hits=[]
    for i,(t,g) in data.items():
        a=shape(np.array(g))
        if t.get('natural')=='water' and a.is_closed:
            x=line.intersection(Polygon(a).buffer(0))
            if x.length<80:continue
            y=x.centroid
            hits.append([round(line.project(y)),i,t.get('name','水面'),round(x.length),*np.round(unproject.transform(y.x,y.y),6)])
        elif t.get('name') in ('太浦河','京杭大运河','沪苏湖高速线'):
            x=line.intersection(a)
            if x.is_empty:continue
            for y in getattr(x,'geoms',[x]):
                hits.append([round(line.project(y)),i,t['name'],'',*np.round(unproject.transform(y.x,y.y),6)])
    return sorted(hits)
hits=tests(s)
assert sum(u[2]=='京杭大运河' for u in hits)==2
write('research/crossings.csv','model_m osm_way feature water_m lon lat',hits)
report=f"""# 离线验证

本次所有断言通过。

- 简版一条连续线，共 {len(ll)} 点，WGS84 椭球测地线累计 {k[-1]:.6f} km。最大相邻间隔 {max(d):.2f} m。无相邻重复点及平面自交。
- 详版 {len(detail)} 段首尾相接。拼回后与简版、GPX、GeoJSON 的经纬度逐点一致。八个站点与对应轨迹采样点在取整误差内重合。
- {len(sites)} 个参照地物的网页定位标识唯一，详版 KML 和 GeoJSON 名称、坐标与[参照地物表](landmarks.csv)一致。另列[点到复原线的距离](landmark_offsets.csv)，东西和南北分量以线上最近点为原点，向东、向北为正。
- 与选取的现代京杭大运河中心线相交两次。定量结果见 [水系检查](crossings.csv)。
- 检测覆盖文件解析、内部一致性与所选水系数据。不能据此确认历史桥位、站房或应用实际导入效果。
"""
(ROOT/'research/validation.md').write_text(report,encoding='utf8')
print(report)
