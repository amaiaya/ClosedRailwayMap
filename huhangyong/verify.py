"""Check the published geometry, the river gap and separate branches and local raster assets."""
from pathlib import Path
import sys
import argparse
import csv
import json
import os
import xml.etree.ElementTree as ET

from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT.parent/'sujia/scripts'))
from source_files import source as read_source

def check_hangzhou(data,features):
    """Reconstruct the readings from the published tile corners independently."""
    project=Transformer.from_crs(4326,3857,always_xy=True).transform
    sheets={s['id']:s for s in data['atlas']['rasters']['hhy-ten']['sheets']}
    positions={}
    with (ROOT/'research/hangzhou.csv').open(encoding='utf8') as src:
        for row in csv.DictReader(src):
            key=row['section']
            axis=features[key]
            assert axis['properties']['grade']=='B'
            i=positions.get(key,int(bool(axis['properties'].get('branch'))))
            xy=axis['geometry']['coordinates'][i]
            if row['station']:
                assert xy==features[row['station']]['geometry']['coordinates']
            u,v=float(row['x'])/1200,float(row['y'])/940
            weights=((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
            corners=[project(lon,lat) for lat,lon in sheets[row['sheet']]['corners']]
            for value,axis_values in zip(project(*xy),zip(*corners)):
                expected=sum(w*x for w,x in zip(weights,axis_values))
                assert abs(value-expected)<0.1,(row,xy)
            positions[key]=i+1
    assert positions and all(n==len(features[k]['geometry']['coordinates']) for k,n in positions.items())
    # Compare the published sheet itself to held-out aerial readings, independently of maps.ll.
    from pyproj import Geod
    inverse=Transformer.from_crs(3857,4326,always_xy=True).transform
    geod=Geod(ellps='WGS84')
    corners=[project(lon,lat) for lat,lon in sheets['101']['corners']]
    checks=[]
    with (ROOT/'research/u2.csv').open(encoding='utf8') as src:
        for r in csv.DictReader(src):
            if r['role']!='check':
                continue
            u,v=float(r['x'])/1200,float(r['y'])/940
            w=[(1-u)*(1-v),u*(1-v),u*v,(1-u)*v]
            xy=[sum(a*b for a,b in zip(w,axis)) for axis in zip(*corners)]
            k=40075016.68557849/(256*2**16)
            target=((54632*256+float(r['u2_x'])-2**23)*k,(2**23-26970*256-float(r['u2_y']))*k)
            checks.append(geod.inv(*inverse(*xy),*inverse(*target))[2])
    assert len(checks)==6 and max(checks)<20,checks
    print('Hangzhou 101 vs U-2, maximum check distance',round(max(checks),1),'m')
    # Recreate the local corrections from the actual published sheet corners.
    # Check shared nodes across *both* editions, including diagonal contacts.
    nodes={}
    for raster in data['atlas']['rasters'].values():
        for sheet in raster['sheets']:
            row,col=int(sheet['grid'][:3]),int(sheet['grid'][3:])
            for (j,i),corner in zip(((0,0),(0,1),(1,1),(1,0)),sheet['corners'],strict=True):
                other=nodes.setdefault((row+j,col+i),corner)
                assert geod.inv(*corner[::-1],*other[::-1])[2]<.01,sheet
    def locate(sheet,x,y):
        u,v=x/1200,y/940
        weights=((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
        corners=[project(lon,lat) for lat,lon in sheet['corners']]
        return inverse(*(sum(a*b for a,b in zip(weights,axis)) for axis in zip(*corners)))
    controls={(p['sheet'],p['feature']):p for p in data['controls']}
    with (ROOT/'research/local-ties.csv').open(encoding='utf8') as src:
        for r in csv.DictReader(src):
            xy=locate(sheets[r['sheet']],float(r['x']),float(r['y']))
            control=controls[r['sheet'],r['feature']]
            assert geod.inv(*xy,*control['old'][::-1])[2]<.02,r
            if r['role']=='check' and r['sheet'] in ('090','076','045','052','053'):
                assert geod.inv(*xy,*control['now'][::-1])[2]<35,r
    # The Hongjia water crossing is on a tangent. Test both the railway
    # symbol and the absence of a detour onto the neighbouring dark line.
    from shapely.geometry import LineString, Point
    sheet=next(s for s in data['atlas']['rasters']['hhy-joint']['sheets'] if s['id']=='089')
    track=LineString([project(*p) for p in features['jiaxing']['geometry']['coordinates']])
    for x,y in [(883.48,495.84),(844.79,524.26),(807.18,554.13)]:
        pt=Point(project(*locate(sheet,x,y)))
        assert track.distance(pt)<10,(x,y,track.distance(pt))
    print('Sheet boundaries, local readings and Hongjia tangent agree')

def verify(dest):
    source = ROOT/'output'
    data = json.loads((dest/'huhangyong.geojson').read_text('utf8'))
    assert data['features'] == json.loads((source/'huhangyong.geojson').read_text('utf8'))['features']
    for ext in ('kml','gpx'):
        path = dest/f'huhangyong.{ext}'
        assert path.read_bytes() == (source/path.name).read_bytes(), path
    grades = json.loads((dest/'grades.json').read_text('utf8'))
    assert grades == json.loads((ROOT.parent/'resources/grades.json').read_text('utf8'))
    for entry in json.loads((dest/'map.json').read_text('utf8'))['features'] + data['features']:
        if entry['geometry']['type']=='LineString':
            props = entry['properties']
            assert props['stroke'] == grades[props['grade']]['color'], props
    detail = ET.parse(dest/'sujia_detail.kml')
    for style in detail.findall('.//{*}Style'):
        rgb = grades[style.get('id')]['color']
        assert style.findtext('{*}LineStyle/{*}color') == 'ff'+bytes.fromhex(rgb[1:])[::-1].hex()
    kml = ET.parse(dest/'huhangyong.kml')
    styles = kml.findall('.//{*}LineStyle/{*}color')
    lines = (f['properties'] for f in data['features'] if f['geometry']['type']=='LineString')
    for line, style in zip(lines,styles,strict=True):
        color = line['stroke']
        assert style.text == 'ff'+bytes.fromhex(color[1:])[::-1].hex()
    gpx = ET.parse(dest/'huhangyong.gpx')
    parts = [[]]
    branches = []
    ids = set()
    for entry, geom in zip(data['features'], kml.findall('.//{*}coordinates'), strict=True):
        props = entry['properties']
        assert ('id' in props) != ('key' in props)
        key = props.get('id',props.get('key'))
        assert key not in ids
        ids.add(key)
        if 'key' in props:
            assert entry['geometry']['type']=='Point' and props['label']
        coords = entry['geometry']['coordinates']
        if entry['geometry']['type']=='Point':
            coords = [coords]
        else:
            assert props['grade'] in ('B','C','D')
            if props.get('branch'):
                assert 'end_km' not in props
                if key=='north_entry':
                    assert coords[-1] in parts[0]
                else:
                    assert coords[0]==parts[-1][-1]
                branches.append(coords)
            else:
                if props['id']=='baiguan':
                    assert previous=='caoe'
                    parts.append([])
                previous = props['id']
                if parts[-1]:
                    assert coords[0]==parts[-1][-1], props
                parts[-1].extend(coords[bool(parts[-1]):])
        assert coords == [list(map(float,pair.split(','))) for pair in geom.text.split()], props
    assert len(parts)==2 and parts[0][-1][0]<120.8734<parts[1][0][0]
    features={f['properties'].get('id',f['properties'].get('key')):f for f in data['features']}
    check_hangzhou(data,features)
    assert branches==[features[k]['geometry']['coordinates'] for k in ('north_entry','zhakou','nb_yard')]
    assert branches[0][0]==features['shb']['geometry']['coordinates']
    assert branches[1][-1]==features['zk']['geometry']['coordinates']
    assert features['river']['properties']['grade']=='C'
    assert features['zhakou']['properties']['grade']=='B'
    for trk, expected in zip(gpx.findall('{*}trk'),[parts,*[[b] for b in branches]],strict=True):
        for seg, line in zip(trk.findall('{*}trkseg'),expected,strict=True):
            assert [[float(p.get('lon')),float(p.get('lat'))] for p in seg] == line
    print('KML, GeoJSON and GPX agree. Points per track segment', list(map(len,parts+branches)))

    overlays = data['atlas']['qiantang']
    assert overlays == json.loads((source/'qiantang.json').read_text('utf8'))
    assert set(overlays) == {'plan','contours','kha','khf'}
    import qiantang
    for key, layer in overlays.items():
        raster = dest/layer['src']
        assert raster.read_bytes() == (source/layer['src']).read_bytes()
        with Image.open(raster) as im:
            assert im.size == ((3168,3024) if key in ('plan','contours') else (2048,1536))
            assert im.getchannel('A').getextrema() == (0,255)
        if key == 'contours':
            assert layer['bounds'] == overlays['plan']['bounds'] and not layer['checks']
            continue
        model = qiantang.Transform(key)
        assert layer['checks'] == [p for p in model.observations() if p['role']=='check']
        (south,west),(north,east) = layer['bounds']
        for p in layer['checks']:
            for lon,lat in (p['mapped'],p['modern']):
                assert west<=lon<=east and south<=lat<=north
        assert all(west<=lon<=east and south<=lat<=north
                   for lon,lat in branches[1])
    import chih
    overview = data['atlas']['chih']
    _,_,_,_,meta = chih.grid()
    assert overview == dict(meta,tiles=overview['tiles'])
    assert len(meta['checks'])==13 and max(p['metres'] for p in meta['checks']) < 3000
    assert {z for z,x,y in overview['tiles']}==set(range(chih.LOW,chih.HIGH+1))
    folder = dest/overview['dir']
    expected = {folder/f'{z}-{x}-{y}.webp' for z,x,y in overview['tiles']}
    assert expected == set(folder.glob('*.webp'))
    for path in expected:
        with Image.open(path) as tile:
            assert tile.size==(chih.SIZE,chih.SIZE)
            tile.load()
    print('1927',len(expected),'tiles,',len(meta['checks']),'check stations')
    for name, raster in data['atlas']['rasters'].items():
        expected = {dest/name/f'{z}-{x}-{y}.webp' for z,x,y in raster['tiles']}
        assert expected == set((dest/name).glob('*.webp')), name
        for path in expected:
            with Image.open(path) as tile:
                assert tile.size == (raster['size'], raster['size']), path
        scans = ROOT/'research'/name.removeprefix('hhy-')/'scans'
        with (scans/'manifest.csv').open(encoding='utf8') as f:
            manifest = list(csv.DictReader(f))
        assert [r['grid'] for r in manifest] == [r['grid'] for r in raster['sheets']]
        for r in manifest:
            path = scans/r['file']
            read_source(path, r['sha256']).close()
        print(name, len(manifest), 'sheets,', len(expected), 'tiles')
    frames=data['atlas']['east']
    assert len(frames)==8
    def inside(img,point):
        (s,w),(n,e)=img['bounds']
        x,y=point
        return w<=x<=e and s<=y<=n
    for p in data['eastChecks']:
        assert any(inside(frame,p['mapped']) for frame in frames),p
    assert len(data['eastChecks'])==7
    import hangcao
    plan = data['hangcao']
    assert plan == hangcao.overlay()
    assert len(plan['checks']) == 12 and max(p['metres'] for p in plan['checks']) < 100
    # Verify the visible strip and both crossings in the actual web images.
    # The surrounding blank paper, north arrow and title must be transparent
    # or completely outside the published image bounds.
    keep = {hangcao.pixel(tie) for tie in hangcao.ties}
    keep.update([2459+1070j, 3460+1154j, 3550+1306j, 4500+1518j, 5800+1640j,
                 6800+1288j, 7420+852j, 8300+596j])
    blank = {5+5j, 9317+5j, 5+2137j, 9317+2137j, 8700+1730j, 5500+750j,
             1200+800j, 3240+1500j, 4650+1000j, 7800+1420j}
    visible = set()
    for part,box in zip(plan['parts'],hangcao.frames(),strict=True):
        l,t,r,b = box
        assert (dest/part['src']).read_bytes()==(source/part['src']).read_bytes()
        with Image.open(dest/part['src']) as im:
            assert im.size==(r-l,b-t)
            assert im.getchannel('A').getextrema()==(0,255)
            for z in keep | blank:
                q = hangcao.forward(z)
                assert abs(hangcao.inverse(q)-z)<.01
                if l<=q.real<r and t<=q.imag<b:
                    alpha=im.getpixel((int(q.real-l),int(q.imag-t)))[3]
                    if z in keep:
                        assert alpha>200, z
                        visible.add(z)
                    else:
                        assert alpha==0, z
    assert visible==keep, keep-visible
    for p in plan['checks']:
        assert all(any(inside(part,p[k]) for part in plan['parts']) for k in ('mapped','modern'))
    import ningbo
    city=data['ningbo']
    assert city==ningbo.overlay()
    assert (dest/city['src']).read_bytes()==(source/city['src']).read_bytes()
    l,t,r,b=ningbo.BOX
    with Image.open(dest/city['src']) as im:
        assert im.size==(r-l,b-t)
        im.verify()
    path=[]
    for key in ('baisha','nb_track','nb_yard'):
        path.extend(features[key]['geometry']['coordinates'][bool(path):])
    assert path==ningbo.points and all(inside(city,xy) for xy in path)
    assert all(inside(city,p[k]) for p in city['checks'] for k in ('mapped','modern'))
    assert features['wantou']['properties']['grade']=='C'
    fields={'baiguan','yiting','cicheng','zhuangqiao','jiangbei'}
    marked=[f['properties'] for f in data['features'] if f['geometry']['type']=='Point']
    assert {p['key'] for p in marked if 'key' in p}=={'rh','qt','zjt','ceyard','bridge','bgpark'}
    assert features['zjt']['properties']['name']=='朱家潭站'
    assert features['zjt']['geometry']['coordinates']==hangcao.ll(hangcao.forward(complex(2459,1070)))
    for f in data['features']:
        if f['properties'].get('id') in fields:
            for xy in f['geometry']['coordinates']:
                assert any(inside(frame,xy) for frame in frames),xy
    stations=[p['name'] for p in marked if 'id' in p]
    assert len(stations)==len(set(stations))
    guide=ROOT/'research/guide.csv'
    assert (dest/'huhangyong-guide.csv').read_bytes()==guide.read_bytes()
    by_name={p['name']:p['guide_km'] for p in marked if 'guide_km' in p}
    with guide.open(encoding='utf8') as fd:
        rows=list(csv.reader(fd))[1:]
    assert len(by_name)==27 and len(rows)==28
    for name,down,other,up in rows:
        assert by_name[name]['down']==(down or None)
        assert by_name[other]['up']==(up or None)
    assert stations[:27]==[r[0] for i,r in enumerate(rows) if i!=3]
    from decimal import Decimal
    source_csv=ROOT/'research/yongcao.csv'
    assert (dest/'huhangyong-yongcao.csv').read_bytes()==source_csv.read_bytes()
    yc=data['yongcao']
    assert len(yc)==13 and yc[-1]['name']=='曹娥江' and yc[-1]['id'] is None
    assert [r['name'] for r in yc[:-1]]==stations[stations.index('百官'):][::-1]
    assert [r['ningbo'] for r in yc]==[None,'6.94','11.58','18.19','25.84','33.11',
                                        '39.68','47.61','59.02','65.92','72.65','75.81','77.90']
    for row in yc:
        km={k:row[k] for k in ('ningbo','caoejiang')}
        assert sum(Decimal(v or '0') for v in km.values())==Decimal('77.90')
        if row['id']:
            p=features[row['id']]['properties']
            assert p['name']==row['name'] and p['yongcao_km']==km
    assert 'yongcao_km' not in features['ce']['properties']
    for name,km in by_name.items():
        if name not in ('上海南','龙华'):
            assert sum(Decimal(v or '0') for v in km.values())==Decimal('195.66'),name
    assert by_name['龙华']==dict(down='18.28',up='180.74')
    assert by_name['上海南']==dict(down='23.69',up='186.15')
    assert by_name['新龙华']==dict(down='16.60',up='179.06')
    assert stations[stations.index('嘉兴'):stations.index('杭州')+1]==[
        '嘉兴','王店','硖石','斜桥','周王庙','长安','许村','临平','笕桥','艮山门','杭州']
    assert stations[stations.index('静江'):]==[
        '静江','萧山','钱清','柯桥','绍兴','皋埠','陶堰','东关','曹娥','百官','驿亭','五夫','马渚','余姚','蜀山','丈亭','叶家','慈谿','洪塘','庄桥','宁波']
    assert not {'吟龙','东湖','陶家堰','北钱清'}.intersection(stations)
    for k in ('gb','ty'):
        assert features[k]['properties']['kind']=='推定'
    assert '绍兴' in stations and all(not any(c in name for c in '站·（）旧老') for name in stations)
    from pyproj import Geod
    geod=Geod(ellps='WGS84')
    length=sum(geod.line_length(*zip(*part)) for part in parts)/1000
    assert abs(length-float(next(f['properties']['end_km'] for f in reversed(data['features']) if 'end_km' in f['properties'])))<.00051
    print('Stations',sum('id' in p for p in marked),'references',sum('key' in p for p in marked),'eastern map excerpts',len(frames))
    for img in data['atlas']['ams']+frames:
        with Image.open(dest/img['src']) as sheet:
            sheet.verify()

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dest',type=Path,nargs='?',default=Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'ClosedRailwayMap/local')
    verify(parser.parse_args().dest)
