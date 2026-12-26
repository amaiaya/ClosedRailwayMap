"""Build the multi-file web app outside the tracked source tree."""
import argparse, shutil, hashlib, os
from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--out', type=Path, default=root.parent/'dist')
dest=parser.parse_args().out.resolve()
dest.mkdir(parents=True,exist_ok=True)
data=json.loads((root/'output/sujia.geojson').read_text('utf8'))['features']
assert len(data)==45 and len([r for r in data if 'id' in r['properties']])==8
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
for name in ('leaflet.css','leaflet.js','LICENSE'):
    shutil.copyfile(root/'scripts'/'leaflet'/name,dest/name)
shutil.copyfile(root/'scripts'/'webmap.html',dest/'index.html')
shutil.copyfile(root/'output'/'sujia.kml',dest/'sujia.kml')
print('Web assets written to',dest)
