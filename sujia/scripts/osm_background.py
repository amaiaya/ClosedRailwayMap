"""Optional. Prepare a plain OSM basemap from both regional extracts, without web tiles."""
from pathlib import Path
import argparse,hashlib,csv
import osmium as osm
from shapely import from_wkb,box
from shapely import transform
from geometry import ROOT,project,unproject
from PIL import Image,ImageDraw
# 32 m per output pixel. North up, same transverse Mercator as the alignment.
W,H,LEFT,TOP=1350,2170,-21600,40200
Q=2
SCALE=32
def xy(x,y):
    return ((x-LEFT)/SCALE,(TOP-y)/SCALE)
def extract(folder):
    window=box(LEFT,TOP-H*SCALE,LEFT+W*SCALE,TOP)
    clip=transform(window,unproject.transform,interleaved=False).envelope.buffer(.002)
    wkb=osm.geom.WKBFactory()
    checked=set()
    out={k:[] for k in ['park','land','water','river','canal','road','artery','express','rail']}
    for province in (('jiangsu','zhejiang') if SCALE in (32,20) else ('zhejiang',)):
        src=folder/(province+'.pbf')
        with open(ROOT/'references/index.csv') as f:
            ref=next(r for r in csv.DictReader(f) if r['id']=='O1-'+province)
        with src.open('rb') as f:
            sha=hashlib.file_digest(f,'sha256').hexdigest()
        if sha!=ref['source_sha256']:print('Different snapshot:',province,sha,flush=True)
        print('Processing',province,flush=True)
        it=osm.FileProcessor(src).with_locations('flex_mem').with_areas()
        it=it.with_filter(osm.filter.EntityFilter(osm.osm.WAY|osm.osm.AREA)).with_filter(osm.filter.KeyFilter('highway','railway','waterway','natural','landuse','water','leisure'))
        for obj in it:
            area=obj.is_area()
            tags=obj.tags
            k=None
            if area:
                if tags.get('natural')=='water' or tags.get('waterway')=='riverbank' or tags.get('landuse') in ('reservoir','basin'):k='water'
                elif tags.get('landuse') in ('forest','grass','meadow') or tags.get('leisure')=='park' or tags.get('natural')=='wood':k='park'
                elif tags.get('landuse') in ('industrial','residential','commercial','retail'):k='land'
            else:
                road=tags.get('highway','').split('_')[0]
                if road in ('motorway','trunk'):k='express'
                elif road in ('primary','secondary'):k='artery'
                elif road in ('tertiary','residential','unclassified','living'):k='road'
                elif tags.get('railway')=='rail' and 'service' not in tags:k='rail'
                elif tags.get('waterway') in ('river','canal','stream'):k='canal' if tags.get('name') in ('京杭大运河','太浦河') else 'river'
            if not k or (area,obj.id) in checked:continue
            try:
                if not area:
                    nodes=obj.nodes
                    if not len(nodes):continue
                    l=nodes[0].location
                    if not l.valid() or not 120.35<l.lon<121.02 or not 30.56<l.lat<31.46:continue
                geom=from_wkb(wkb.create_multipolygon(obj) if area else wkb.create_linestring(obj))
                if not clip.intersects(geom):continue
            except RuntimeError:continue
            g=transform(geom,project.transform,interleaved=False)
            if area and (g.area<2300 or not g.is_valid):continue
            g=g.intersection(window).simplify(12 if SCALE==32 else 3)
            if g.is_empty:continue
            checked.add((area,obj.id))
            def collect(a):
                if a.geom_type=='Polygon':
                    out[k].append([[xy(*pt) for pt in r.coords] for r in [a.exterior,*a.interiors]])
                elif a.geom_type=='LineString' and not area:out[k].append([xy(*pt) for pt in a.coords])
                elif hasattr(a,'geoms'):
                    for part in a.geoms:collect(part)
            collect(g)
    return out
def render(out,target=ROOT/'maps/osm_base.png'):
    im=Image.new('RGB',(W*Q,H*Q),'#faf8f1')
    def path(coords):return [(round(x*Q),round(y*Q)) for x,y in coords]
    for key,color in [('land','#e9e8e3'),('park','#d8e8ce'),('water','#a8d5e4')]:
        mask=Image.new('L',im.size)
        pen=ImageDraw.Draw(mask)
        for shape in out[key]:
            for i,ring in enumerate(shape):pen.polygon(path(ring),fill=255 if i==0 else 0)
        im.paste(color,mask=mask)
    pen=ImageDraw.Draw(im)
    for key,col,width in [('river','#a8d5e4',1.5),('canal','#6eb4ce',4),('road','#dbd8cf',1),('artery','#d0cbc0',2.5),('artery','#fffefa',1.5),('express','#e4bfa0',3),('express','#fff0cd',1.5),('rail','#a8aab2',2)]:
        for line in out[key]:pen.line(path(line),fill=col,width=round(width*Q),joint='curve')
    im.resize((W,H),Image.Resampling.LANCZOS).save(target,optimize=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path,help='Directory containing jiangsu.pbf and zhejiang.pbf')
    args=ap.parse_args()
    a=extract(args.folder)
    print({k:len(v) for k,v in a.items()})
    render(a)
