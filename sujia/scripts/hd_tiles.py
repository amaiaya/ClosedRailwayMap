"""Build sparse Web Mercator tiles directly from the H20 and H21 scans."""
import csv
import hashlib
import math
from collections import defaultdict
from PIL import Image, ImageDraw
import numpy as np
from shapely.geometry import Polygon, box
import hd, joint
from hd import width, height, build

# Leaflet uses a 256-pixel world at z0. 1280 px tiles at z17 give ~1.02 m/px.
SIZE, LOW, HIGH = 1280, 11, 17
HALF = math.pi*6378137
SCALE = 256*2**HIGH/(2*HALF)
corners = np.array([[0,0],[width,0],[width,height],[0,height]])

def projective(out, src):
    # Coefficients in Pillow's inverse perspective convention.
    equations = []
    for (x,y),(u,v) in zip(out,src):
        equations.extend(([x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]))
    return tuple(np.linalg.solve(equations,src.flatten()))

# Out-of-frame insets continue the railway west of the usual grid.
# The white tear on t137 is excluded only from the web overlay.
outlines = {
    '137': [(0,0),(1200,0),(1200,940),(727,940),(693,917),(637,904),
            (605,917),(553,928),(512,926),(477,940),(0,940)],
    '142': [(0,0),(1200,0),(1200,940),(-265,940),(-265,746),(-175,746),
            (-175,670),(-110,650),(-60,663),(-27,625),(0,625)],
    '143': [(-242,10),(0,10),(0,0),(1200,0),(1200,940),(0,940),
            (0,516),(-98,516),(-98,470),(-235,470)],
}

def render(dest, atlas, layer, directory_name):
    scans = (hd.folder.parent if atlas is hd else atlas.folder)/'scans'
    def pixels(coords):
        ll = [atlas.ll(p) for p in coords]
        return np.array([hd.to_map(*p) for p in ll])*[SCALE,-SCALE]+HALF*SCALE
    with (scans/'manifest.csv').open(encoding='utf8') as f:
        records = list(csv.DictReader(f))
    target = dest/directory_name
    target.mkdir(exist_ok=True)
    coverage = []
    directory = []
    def file(z,x,y):
        return target/f'{z}-{x}-{y}.webp'
    # Render the native zoom one sheet at a time. Composite adjoining sheets
    # before WebP encoding, so shared tiles need only one lossy encode.
    tiles = defaultdict(list)
    sheets = {}
    for r in records:
        key=r['id']
        frame=atlas.frames[key]
        assert frame['grid']==r['grid']
        src=np.array([float(v) for v in list(frame.values())[2:]]).reshape(4,2)
        offset=hd.origin(frame['grid'])
        grid=corners+offset
        outline=np.array(outlines.get(key,corners))+offset
        out=pixels(grid)
        boundary=pixels(outline)
        quad=Polygon(boundary)
        directory.append(dict(id=key,name=r['file'].removeprefix('t')[3:-5],
                              corners=[atlas.ll(p)[::-1].tolist() for p in outline]))
        sheets[key]=(r,src,out,boundary)
        lo,hi=[np.floor(fn(boundary,axis=0)/SIZE).astype(int) for fn in (np.min,np.max)]
        for x in range(lo[0],hi[0]+1):
            for y in range(lo[1],hi[1]+1):
                if quad.intersects(box(x*SIZE,y*SIZE,(x+1)*SIZE,(y+1)*SIZE)):
                    tiles[x,y].append(key)

    def save(z,x,y,tile):
        if tile.getbbox():
            tile.save(file(z,x,y),quality=84 if atlas is joint else 88,method=3)
            coverage.append((z,x,y))

    incomplete={}
    for key,(r,src,out,boundary) in sheets.items():
        path=scans/r['file']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError(f'Remeasure changed scan: {path}')
        # Checksum verified above. Several of the original sheets are 100 MP.
        with Image.open(path) as scan:
            assert scan.size==(int(r['width']),int(r['height']))
            for (x,y),keys in tiles.items():
                if key not in keys:
                    continue
                quad=out-np.array([x,y])*SIZE
                tile=incomplete.pop((x,y),None)
                if tile is None:
                    tile=Image.new('RGBA',(SIZE,SIZE))
                mask=Image.new('L',tile.size)
                ImageDraw.Draw(mask).polygon(list(map(tuple,boundary-np.array([x,y])*SIZE)),fill=255)
                crop=scan.transform(tile.size,Image.Transform.PERSPECTIVE,
                                    projective(quad,src),Image.Resampling.BICUBIC)
                tile.paste(crop,(0,0),mask)
                if keys[-1]==key:
                    save(HIGH,x,y,tile)
                else:
                    incomplete[x,y]=tile
    assert not incomplete
    for z in range(HIGH-1,LOW-1,-1):
        children={(x,y) for level,x,y in coverage if level==z+1}
        for x,y in sorted({(a//2,b//2) for a,b in children}):
            tile=Image.new('RGBA',(SIZE,SIZE))
            for i in range(2):
                for j in range(2):
                    if (2*x+i,2*y+j) in children:
                        with Image.open(file(z+1,2*x+i,2*y+j)) as child:
                            tile.paste(child.convert('RGBA').resize((SIZE//2,SIZE//2),Image.Resampling.LANCZOS),
                                       (i*SIZE//2,j*SIZE//2))
            save(z,x,y,tile)
    layer['rasters'][directory_name]=dict(sheets=directory,tiles=coverage,size=SIZE,low=LOW,high=HIGH)

def export(dest,model):
    limit = Image.MAX_IMAGE_PIXELS
    try:
        Image.MAX_IMAGE_PIXELS = 101_000_000
        render(dest,hd,model,'hd')
        model['rasters']['ten'] = model['rasters'].pop('hd')
        render(dest,joint,model,'joint')
    finally:
        Image.MAX_IMAGE_PIXELS = limit
    old,ix,_=build(joint.folder/'baseline.csv')
    model['tenPrevious']=old[ix['S2']:].tolist()
    model['checks']['ten']=hd.checks()
    model['checks']['joint']=joint.checks()+hd.checks()
