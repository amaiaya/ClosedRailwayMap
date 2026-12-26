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
assert len(lines('shengze_comparison.kml'))==2
assert np.array_equal(lines('sujia.kml')[0],ll)
detail=lines('sujia_detail.kml')
assert np.array_equal(join(detail),ll)
pts=read('sujia_detail.kml').findall('.//{*}Point/{*}coordinates')
assert len(pts)==17
for j,c in enumerate(pts[:8]):
    x,y=map(float,c.text.split(',')[:2])
    assert geod.inv(x,y,*ll[ix['S'+str(j)]])[-1]<.12
gp=read('sujia.gpx')
assert len(gp.findall('.//{*}trkseg'))==1
assert np.array_equal(np.array([[float(a.get('lon')),float(a.get('lat'))] for a in gp.findall('.//{*}trkpt')]),ll)
gj=json.loads((ROOT/'output/sujia.geojson').read_text(encoding='utf8'))
assert np.array_equal(join([np.array(x['geometry']['coordinates']) for x in gj['features'] if x['geometry']['type']=='LineString']),ll)
s=shape(ll)
assert s.is_simple and s.is_valid and np.isfinite(ll).all()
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
def vals(a,b,h):
    return [f'{h[b["S"+str(n)]]:.3f}' for n in range(8)]
rows=[]
for f in sorted((ROOT/'research/trials').glob('[0-9][0-9].csv'))+[ROOT/'research/alignment.csv']:
    a,b,h=build(f)
    hit=tests(shape(a))
    rows.append([f.stem,*vals(a,b,h),*[next((x[3] for x in hit if x[1]==i),'<80') for i in ('1002143684','347401105','1109711844','1110081088')]])
write('research/trials/results.csv','model S0 S1 S2 S3 S4 S5 S6 S7 w1002143684 w347401105 w1109711844 w1110081088',rows)
report=f"""# 离线验证

本次所有断言通过。

- 简版一条连续线，共 {len(ll)} 点，WGS84 椭球测地线累计 {k[-1]:.6f} km。最大相邻间隔 {max(d):.2f} m。无相邻重复点及平面自交。
- 详版 {len(detail)} 段首尾相接。拼回后与简版、GPX、GeoJSON 的经纬度逐点一致。八个站点与对应轨迹采样点在取整误差内重合，另有九个参照点。
- 与选取的现代京杭大运河中心线相交两次。备选文件含两条比较线。定量结果见 [水系检查](crossings.csv) 和 [试方案重算](trials/results.csv)。
- 检测覆盖文件解析、内部一致性与所选水系数据。不能据此确认历史桥位、站房或应用实际导入效果。
"""
(ROOT/'research/validation.md').write_text(report,encoding='utf8')
print(report)
