"""Rebuild the single-file interactive map. No network access needed at build time."""
from pathlib import Path
import json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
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
import base64,io
from PIL import Image
from pyproj import Transformer
from geometry import CRS
from historical import ams,h7,county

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

def layer(pair,quality):
    im,bounds=pair
    buf=io.BytesIO()
    im.save(buf,'WEBP',quality=quality,method=5)
    return dict(bounds=bounds,src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode())
model['rasters']={
    'base':layer(base_map('osm_base.png',-21600,40200,32),84),
    'context':layer(base_map('jiaxing_context.webp',-13000,-4000,20),86),
    'detail':layer(base_map('jiaxing_base.png',1600,-10700,10),85),
    'ams':layer(ams(),80),
    'h7':layer(h7(*render_fit(revised)),79),
    'prior':layer(h7(),73),
    'city':layer(county(*render_fit(city)),90),
}
model['kml']=base64.b64encode((root/'output/sujia.kml').read_bytes()).decode()
vendor=root/'scripts/leaflet'
css=(vendor/'leaflet.css').read_text('utf8')
js=(vendor/'leaflet.js').read_text('utf8').split('//# sourceMappingURL')[0]
license_text=(vendor/'LICENSE').read_text('utf8')
target=(root/'scripts/webmap.html').read_text('utf8')
for key,value in {'CSS':css,'LIB':'/*'+license_text+'*/\n'+js,'INSERT_MODEL':json.dumps(model,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')}.items():
    target=target.replace('/*'+key+'*/',value)
(root/'maps/sujia_osm.html').write_text(target,encoding='utf8')
