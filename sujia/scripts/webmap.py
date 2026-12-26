"""Build the multi-file web app outside the tracked source tree."""
import argparse, shutil, hashlib, os
from pathlib import Path
import json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--out', type=Path, default=root.parent/'dist')
dest=parser.parse_args().out.resolve()
dest.mkdir(parents=True,exist_ok=True)
data=json.loads((root/'output/sujia.geojson').read_text('utf8'))['features']
assert len(data)==42 and len([r for r in data if 'id' in r['properties']])==8
doc=ET.parse(root/'output/shengze_comparison.kml')
def read(tag):
    element=doc.findall('.//{*}'+tag+'/{*}coordinates')[1]
    return [[float(v) for v in pair.split(',')[:2]] for pair in element.text.split()]
model=dict(features=data,alt=read('LineString'),north=read('Point')[0])
from jiaxing import old,site,raw,geo,read as observations
from registration import city,revised,old as first,model as transform,checks,render_fit
reproject=transform(revised)
trace=[geo(reproject(complex(int(r['x']),int(r['y'])))).round(7).tolist() for r in observations('trace.csv')]
model.update(previous=old.tolist(),historical=trace[3:],original=raw[3:].round(7).tolist(),site=site.tolist())
model['checks']={name:checks(pts,transform(fit)) for name,pts,fit in
                 [('h7',revised,revised),('prior',revised,first),('city',city,city)]}
from shengze import mapped,gaps
model['sz']={key:dict(trace=mapped(edition).round(7).tolist(),gaps=gaps(edition))
             for key,edition in [('h7',revised),('prior',first)]}
from PIL import Image
from pyproj import Transformer
from geometry import CRS
from historical import ams,h7,county
from jiangsu import jiangsu
import town
model['sections']=town.diagnostic()
model['townTrace']=[]
for r in observations('trace.csv')[3:]:
    z=reproject(complex(int(r['x']),int(r['y'])))
    model['townTrace'].append(geo(z+town.shift(z)).round(7).tolist())

def base_map(name,x0,y0,step):
    """Rectify a local TM raster onto a Web Mercator grid."""
    im=Image.open(root/'maps'/name)
    w,h=im.size
    tm=Transformer.from_crs(3857,CRS,always_xy=True)
    to_ll=Transformer.from_crs(3857,4326,always_xy=True)
    l,b,r,t=Transformer.from_crs(CRS,3857,always_xy=True).transform_bounds(x0,y0-step*h,x0+step*w,y0)
    bounds=[to_ll.transform(l,b)[::-1],to_ll.transform(r,t)[::-1]]
    def uv(i,j):
        x,y=tm.transform(l+i/w*(r-l),t-j/h*(t-b))
        return ((x-x0)/step,(y0-y)/step)
    mesh=[]
    for x in range(0,w,64):
        for y in range(0,h,64):
            u,v=min(w,x+64),min(h,y+64)
            mesh.append(((x,y,u,v),uv(x,y)+uv(x,v)+uv(u,v)+uv(u,y)))
    return im.transform((w,h),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC,fillcolor='#e6ebe7'),bounds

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
        'ten':('c8078ad790e9a3fb4e6892a77e11c285a721fdb1fb00940c7a1445aa0ac86319',
               [[30.87375606685628,120.63365936279297],[30.94036603542274,120.73202133178711]]),
        'h16':('69e2cd51daf593abcebb5328da8dbb3bab43077f309f752ed59afd4526e4db1b',
               [[30.841446993572035,120.58516502380371],[31.005642204161642,120.82892417907715]])
    }[key]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected layer version. Recheck bounds for {path}')
    if path.resolve()!=(dest/path.name).resolve():
        shutil.copyfile(path,dest/path.name)
    return dict(bounds=bounds,src=path.name)

model['rasters']={
    'base':layer('base',base_map('osm_base.png',-21600,40200,32),84),
    'context':layer('context',base_map('jiaxing_context.webp',-13000,-4000,20),86),
    'detail':layer('detail',base_map('jiaxing_base.png',1600,-10700,10),85),
    'ams':layer('ams',ams(),80),
    'h16':cached_layer('h16') or layer('h16',jiangsu(),85),
    'town':layer('town',town.patch(),88),
    'h7':layer('h7',h7(*render_fit(revised)),82),
    'prior':layer('prior',h7(),82),
    'city':layer('city',county(*render_fit(city)),90),
}
ten_cache=None if os.getenv('SUJIA_10K') else cached_layer('ten')
if ten_cache or os.getenv('SUJIA_10K'):
    import tenk
    tenk.add_web_data(model)
    model['rasters']['ten']=ten_cache or layer('ten',tenk.raster(Path(os.environ['SUJIA_10K'])),95)
(dest/'map.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
for name in ('leaflet.css','leaflet.js','LICENSE'):
    shutil.copyfile(root/'scripts'/'leaflet'/name,dest/name)
shutil.copyfile(root/'scripts'/'webmap.html',dest/'index.html')
shutil.copyfile(root/'output'/'sujia.kml',dest/'sujia.kml')
print('Web assets written to',dest)
