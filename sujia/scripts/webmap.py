"""Build the multi-file web app outside the tracked source tree."""
import sys
import argparse, csv, shutil, hashlib, os
from pathlib import Path
import json,math,re
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--out', type=Path, default=Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'ClosedRailwayMap/local')
parser.add_argument('--ui-only', action='store_true', help='Reuse an existing map.json and historical tiles')
args=parser.parse_args()
dest=args.out.resolve()
dest.mkdir(parents=True,exist_ok=True)
def cite_sheets(rasters, key):
    """Match within a series and railway. Sheet numbers alone are not unique."""
    research = root.parent / key / 'research'
    prefix = 'hhy-' if key == 'huhangyong' else ''
    with (root.parent/'resources/map-sheets.csv').open(encoding='utf8') as src:
        records = {(r['series'], r['id']):r for r in csv.DictReader(src)}
    for series in ('joint', 'ten'):
        folder = 'tenk' if series == 'ten' and key == 'sujia' else series
        scans = research / folder / 'scans'
        with (scans/'manifest.csv').open(encoding='utf8') as src:
            index = {r['id']: r for r in csv.DictReader(src)}
        for sheet in rasters[prefix+series]['sheets']:
            row = index[sheet['id']]
            record = records[series, sheet['id']]
            if not row['grid'] == sheet['grid'] == record['grid']:
                raise ValueError(f"Sheet and catalogue grid differ: {series} {sheet['id']}")
            sheet['citation'] = dict(title=record['title'], date=record['date'],
                                     url=record['url'])


def write_ui():
    shutil.copyfile(root.parent/'resources/grades.json',dest/'grades.json')
    registry=json.loads((root.parent/'railways.json').read_text('utf8'))
    seen=set()
    for item in registry:
        key=item['id']
        if not re.fullmatch(r'[a-z0-9_]+',key) or key in seen:
            raise ValueError(f'Invalid or duplicate railway id: {key}')
        seen.add(key)
        out=root.parent/key/'output'
        if item.get('atlas')=='sujia':
            if key!='sujia' or not (dest/'map.json').is_file():
                raise ValueError('Build the Sujia map first with webmap.py')
            item['src']='map.json'
            # Reuse rendered tiles, but always refresh station and line data.
            path=dest/item['src']
            model=json.loads(path.read_text('utf8'))
            model['features']=json.loads((out/'sujia.geojson').read_text('utf8'))['features']
            check_features(model['features'])
            cite_sheets(model['rasters'],key)
            path.write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        else:
            item['src']=key+'.geojson'
            shutil.copyfile(out/item['src'],dest/item['src'])
        if key=='huhangyong':
            if not (dest/'hhy-maps.json').exists():
                raise ValueError('Run a full build first to generate the historical layers')
            for table in ('guide','yongcao'):
                item[table]=f'huhangyong-{table}.csv'
                shutil.copyfile(out.parent/f'research/{table}.csv',dest/item[table])
            route=json.loads((out/item['src']).read_text('utf8'))
            route['atlas']=json.loads((dest/'hhy-maps.json').read_text('utf8'))
            cite_sheets(route['atlas']['rasters'],key)
            overlays=json.loads((out/'qiantang.json').read_text('utf8'))
            for overlay in [*overlays.values(),route['ningbo'],*route['hangcao']['parts']]:
                shutil.copyfile(out/overlay['src'],dest/overlay['src'])
            route['atlas']['qiantang']=overlays
            route['atlas']['chih']=json.loads((dest/'chih.json').read_text('utf8'))
            (dest/item['src']).write_text(json.dumps(route,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        for fmt in ('gpx','geojson'):
            path=out/(key+'.'+fmt)
            if path.is_file():
                item[fmt]=path.name
                if item['src']!=path.name:
                    shutil.copyfile(path,dest/path.name)
        kml=out/(key+'.kml')
        if kml.is_file():
            item['kml']=kml.name
            shutil.copyfile(kml,dest/kml.name)
        detail=out/(key+'_detail.kml')
        if detail.is_file():
            item['detailKml']=detail.name
            shutil.copyfile(detail,dest/detail.name)
    (dest/'routes.json').write_text(json.dumps(registry,ensure_ascii=False),encoding='utf8')
    shutil.copyfile(root.parent/'huhangyong'/'atlas.js',dest/'huhangyong.js')
    for name in ('leaflet.css','leaflet.js','LICENSE'):
        shutil.copyfile(root/'scripts'/'leaflet'/name,dest/name)
    for name in ('network.js','sujia.js','layers.js','mapsources.js','webmap.css'):
        shutil.copyfile(root/'scripts'/name,dest/name)
    write_versions(dest)

def write_versions(folder):
    """Use one stable content key per tile pyramid, and one per standalone file."""
    versions = {}
    for path in sorted(folder.iterdir()):
        if path.is_dir():
            files = sorted(path.glob('*.webp'))
        elif path.suffix in {'.js','.css','.json','.geojson','.webp','.kml','.gpx','.csv'} and path.name != 'versions.json':
            files = [path]
        else:
            continue
        digest = hashlib.sha256()
        for file in files:
            digest.update(file.name.encode('utf8') + b'\0')
            digest.update(hashlib.sha256(file.read_bytes()).digest())
        versions[path.name] = digest.hexdigest()[:16]
    pending = folder/'versions.tmp'
    pending.write_text(json.dumps(versions), encoding='utf8')
    pending.replace(folder/'versions.json')

def check_features(features):
    # Allow the reference catalogue to grow without hard-coding a feature count.
    for field,table in [('id','stations/input.csv'),('key','research/landmarks.csv'),
                        ('end','research/segments.csv')]:
        with (root/table).open(encoding='utf8') as source:
            expected=[row[field] for row in csv.DictReader(source)]
        actual=[f['properties'][field] for f in features if field in f['properties']]
        if sorted(actual)!=sorted(expected):
            raise ValueError(f'Sujia GeoJSON differs from {table}. Run scripts/build.py first.')


if args.ui_only:
    write_ui()
    raise SystemExit

data=json.loads((root/'output/sujia.geojson').read_text('utf8'))['features']
check_features(data)
from registration import city,revised,model as transform,checks,render_fit
model=dict(features=data,checks={name:checks(pts,transform(pts))
                                for name,pts in [('h7',revised),('city',city)]})
from historical import ams,h7,county
from jiangsu import jiangsu
def layer(name,pair,quality):
    im,bounds=pair
    src=name+'.webp'
    im.save(dest/src,'WEBP',quality=quality,method=5)
    return dict(bounds=bounds,src=src)

# Optional offline handover. Only reuse known rendered layers with their exact bounds.
def cached_layer(key):
    directory=os.environ.get('SUJIA_LAYERS')
    if not directory:
        return None
    path=Path(directory)/(key+'.webp')
    if not path.is_file():
        return None
    digest,bounds={
        'h16':('69e2cd51daf593abcebb5328da8dbb3bab43077f309f752ed59afd4526e4db1b',
               [[30.841446993572035,120.58516502380371],[31.005642204161642,120.82892417907715]])
    }[key]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected layer version. Recheck bounds for {path}')
    if path.resolve()!=(dest/path.name).resolve():
        shutil.copyfile(path,dest/path.name)
    return dict(bounds=bounds,src=path.name)

model['rasters']={
    'ams':layer('ams',ams(),80),
    'h16':cached_layer('h16') or layer('h16',jiangsu(),85),
    'h7':layer('h7',h7(*render_fit(revised)),82),
    'city':layer('city',county(*render_fit(city)),90),
}
import hd_tiles
hd_tiles.export(dest,model)
sys.path.insert(0,str(root.parent/'huhangyong'))
import maps as hhy_maps
hhy_maps.export(dest)
import chih
chih.export(dest)
# Keep the directional shoreline measurements separate from 2-D check points.
import hd
import review
model['review'] = review.web_data()
model['water'] = json.loads((hd.folder/'water.geojson').read_text('utf8'))
shore = hd.read('shore_residuals.csv')
w1 = next(r for r in hd.read('residuals.csv') if r['id']=='W1')
model['shore'] = dict(bounds=[[30.9088,120.644],[30.928,120.664]],w1=float(w1['gap_m']))
for key,edition in [('joint','21'),('ten','20')]:
    check = [float(r['north'+edition+'_m']) for r in shore if r['role']=='check']
    model['shore'][key] = dict(count=len(check),rms=round(math.sqrt(sum(x*x for x in check)/len(check)),1))
(dest/'map.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
write_ui()
print('Map assets written to',dest)
