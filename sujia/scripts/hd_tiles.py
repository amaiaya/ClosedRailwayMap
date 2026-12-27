"""Build sparse Web Mercator tiles directly from the H20 and H21 scans."""
import csv
from source_files import source
import math
from collections import defaultdict
from PIL import Image, ImageDraw
import numpy as np
from shapely.geometry import Polygon, box
import hd, joint
from hd import width, height

# Leaflet uses a 256-pixel world at z0. 1280 px tiles at z17 give ~1.02 m/px.
SIZE, LOW, HIGH = 1280, 10, 17
HALF = math.pi*6378137
SCALE = 256*2**HIGH/(2*HALF)
corners = np.array([[0,0],[width,0],[width,height],[0,height]])

def projective(out, src):
    # Coefficients in Pillow's inverse perspective convention.
    equations = []
    for (x,y),(u,v) in zip(out,src):
        equations.extend(([x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]))
    return tuple(np.linalg.solve(equations,src.flatten()))

def sheet_mesh(out,src,grid):
    """Inverse map from a 32-pixel tile mesh to full scan coordinates.

    Undo the registration
    before applying the scan homography, resampling the image just once.
    """
    axis = np.arange(0,SIZE+1,32)
    u,v = np.meshgrid(axis,axis)
    screen = np.stack([u,v],axis=-1)
    basis = np.array([(out[1]-out[0])/width,(out[3]-out[0])/height])
    x,y = np.moveaxis((screen-out[0]) @ np.linalg.inv(basis),-1,0)
    if grid is None:
        # Bilinear sheet-to-map transform, inverted on the output mesh.
        # Unlike a homography this keeps identical fractions along shared edges.
        cross=(out[2]-out[1]-out[3]+out[0]) @ np.linalg.inv(basis)/(width*height)
        x0,y0=x,y
        for _ in range(12):
            x,y=x0-cross[0]*x*y,y0-cross[1]*x*y
        if np.max(np.abs(x0-x-cross[0]*x*y)+np.abs(y0-y-cross[1]*x*y)) > .001:
            raise ValueError('图幅反算未收敛')
    else:
        x,y = hd.unwarp(x,y,grid,joint.fields)
    a,b,c,d,e,f,g,h = projective(corners,src)
    denom = 1+g*x+h*y
    points = np.stack([(a*x+b*y+c)/denom,(d*x+e*y+f)/denom],axis=-1)
    # Pillow MESH needs NW,SW,SE,NE at the corners of each cell.
    quads = np.concatenate([points[:-1,:-1],points[1:,:-1],
                            points[1:,1:],points[:-1,1:]],axis=-1)
    return [((i,j,i+32,j+32),tuple(q)) for j,row in zip(range(0,SIZE,32),quads)
            for i,q in zip(range(0,SIZE,32),row)]

def rectangle(key):
    # Keep the whole neatline, including damaged paper. Both western
    # extensions need a full-height strip for the Pingwang station tracks.
    west = -285 if key in ('142','143') else 0
    return np.array([[west,0],[width,0],[width,height],[west,height]])

def render(dest, atlas, layer, directory_name, *, overview_quality=None):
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
        outline=rectangle(key)+offset
        out=pixels(grid)
        boundary=pixels(outline)
        quad=Polygon(boundary)
        directory.append(dict(id=key,grid=r['grid'],name=r['file'].removeprefix('t')[3:-5],
                              corners=[atlas.ll(p)[::-1].tolist() for p in outline]))
        sheets[key]=(r,src,out,boundary)
        lo,hi=[np.floor(fn(boundary,axis=0)/SIZE).astype(int) for fn in (np.min,np.max)]
        for x in range(lo[0],hi[0]+1):
            for y in range(lo[1],hi[1]+1):
                if quad.intersects(box(x*SIZE,y*SIZE,(x+1)*SIZE,(y+1)*SIZE)):
                    tiles[x,y].append(key)

    def save(z,x,y,tile):
        if tile.getbbox():
            quality = 84 if atlas is joint else 88
            overview = z < HIGH and overview_quality is not None
            tile.save(file(z,x,y), quality=overview_quality if overview else quality,
                      method=4 if overview else 3)
            coverage.append((z,x,y))

    incomplete={}
    for key,(r,src,out,boundary) in sheets.items():
        path=scans/r['file']
        with Image.open(source(path, r['sha256'])) as scan:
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
                if r['grid']=='015061' or r['grid'] in hd.adjust.groups:
                    transform,params=Image.Transform.MESH,sheet_mesh(quad,src,r['grid'])
                elif np.linalg.norm(quad[0]+quad[2]-quad[1]-quad[3]) > .01:
                    transform,params=Image.Transform.MESH,sheet_mesh(quad,src,None)
                else:
                    transform,params=Image.Transform.PERSPECTIVE,projective(quad,src)
                crop=scan.transform(tile.size,transform,params,Image.Resampling.BICUBIC)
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
    model['checks']['ten']=hd.checks()
    model['checks']['joint']=joint.checks()+hd.checks()
