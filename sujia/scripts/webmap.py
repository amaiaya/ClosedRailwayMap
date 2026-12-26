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
from jiaxing import old,site,raw
model.update(previous=old.tolist(),historical=raw[3:].round(7).tolist(),site=site.tolist())
import base64,io
from PIL import Image
from pyproj import Transformer
from geometry import CRS
# Rectify the local TM raster onto a Web Mercator grid for Leaflet.
im=Image.open(root/'maps/osm_base.png')
w,h=im.size
tm=Transformer.from_crs(3857,CRS,always_xy=True)
to_ll=Transformer.from_crs(3857,4326,always_xy=True)
left,bottom,right,top=Transformer.from_crs(CRS,3857,always_xy=True).transform_bounds(-21600,40200-32*h,-21600+32*w,40200)
model['bounds']=[to_ll.transform(left,bottom)[::-1],to_ll.transform(right,top)[::-1]]
def uv(i,j):
    x,y=tm.transform(left+i/w*(right-left),top-j/h*(top-bottom))
    return ((x+21600)/32,(40200-y)/32)
mesh=[]
for x in range(0,w,64):
    for y in range(0,h,64):
        u,v=min(w,x+64),min(h,y+64)
        mesh.append(((x,y,u,v),uv(x,y)+uv(x,v)+uv(u,v)+uv(u,y)))
raster=im.transform((w,h),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC,fillcolor='#e6ebe7')
buf=io.BytesIO()
raster.save(buf,'JPEG',quality=89,optimize=True)
vendor=root/'scripts/leaflet'
css=(vendor/'leaflet.css').read_text('utf8')
js=(vendor/'leaflet.js').read_text('utf8').split('//# sourceMappingURL')[0]
license_text=(vendor/'LICENSE').read_text('utf8')
target=(root/'scripts/webmap.html').read_text('utf8')
for key,value in {'CSS':css,'LIB':'/*'+license_text+'*/\n'+js,'INSERT_MODEL':json.dumps(model,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),'RASTER':base64.b64encode(buf.getvalue()).decode()}.items():
    target=target.replace('/*'+key+'*/',value)
(root/'maps/sujia_osm.html').write_text(target,encoding='utf8')
