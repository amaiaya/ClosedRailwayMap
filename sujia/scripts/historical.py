"""Historical raster layers for Leaflet. Run with --tiles to refresh the H7 sheet pair."""
import argparse,math,csv,hashlib
from pathlib import Path
from PIL import Image
from source_files import source as read_source
from jiaxing import ROOT,J,geo,read
import numpy as np

# Leaflet bounds are SW/NE lat-lon. Pixels in each output are linear in EPSG:3857.
def merc(lat):
    return math.asinh(math.tan(math.radians(lat)))
def inv(m):
    return math.degrees(math.atan(math.sinh(m)))

# Left/right graticule crosses at 120°30′ and 120°45′, in the original scans.
# North sheet: 31°00′ and 31°15′. South sheet: 31°00′ and 30°45′.
ticks={1:((1626,3267),(2281,3269),(1623,2510),(2275,2510)),
       5:((1605,225),(2257,227),(1608,980),(2261,983))}
def on_scan(n,lon,lat):
    p,q,r,s=np.array(ticks[n])
    t=(lon-120.5)*4
    f=(lat-31)*(4 if n==1 else -4)
    x,y=(p+(q-p)*t)*(1-f)+(r+(s-r)*t)*f
    return float(x),float(y)
def ams():
    # Complete 1° × 1°30′ neatlines of Shanghai West and Hangchow.
    west,east=120,121.5
    w=3960
    scale=math.radians(east-west)/w
    north=round((merc(32)-merc(31))/scale)
    south=round((merc(31)-merc(30))/scale)
    im=Image.new('RGB',(w,north+south))
    for n,start,end in [(1,0,north),(5,north,north+south)]:
        source=Image.open(read_source(ROOT/f'maps/NH51-{n}.jpg'))
        def uv(x,y):
            return on_scan(n,west+(east-west)*x/w,inv(merc(31)+(north-start-y)*scale))
        mesh=[]
        for j in range(0,end-start,32):
            k=min(j+32,end-start)
            mesh.append(((0,j,w,k),uv(0,j)+uv(0,k)+uv(w,k)+uv(w,j)))
        im.paste(source.transform((w,end-start),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC),(0,start))
    return im,[[inv(merc(31)-south*scale),west],[inv(merc(31)+north*scale),east]]
# Raw CCTS mosaic frame: 120°30′–120°45′, 30°40′–31°00′.
# The map's raw grid is NOT the final geographic extent after registration.
def tile_frame():
    for z,x0,x1,y0,y1 in [(13,6838,6843,3353,3362),(14,13679,13684,6706,6717)]:
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                yield z,x,y,f'Zh{z}_{x}_{y}.png'
def frame(z=14):
    n=256*2**z
    return (round(n*(180+120.5)/360),round(n*(1-merc(31)/math.pi)/2),
            round(n*(180+120.75)/360),round(n*(1-merc(30+2/3)/math.pi)/2))
def make_sheets(folder):
    records={r['file']:r for r in read('sheets.csv')}
    left,top,right,bottom=frame()
    def assemble(z,x,y,w,h):
        tile=Image.new('RGB',(w*256,h*256))
        for i in range(x,x+w):
            for j in range(y,y+h):
                name=f'Zh{z}_{i}_{j}.png'
                path=folder/name
                assert hashlib.sha256(path.read_bytes()).hexdigest()==records[name]['sha256'],name
                with Image.open(path) as part:
                    assert part.size==(256,256)
                    tile.paste(part.convert('RGB'),((i-x)*256,(j-y)*256))
        return tile
    base=assemble(13,6838,3353,6,10)
    src=base.transform((right-left,bottom-top),Image.Transform.AFFINE,
        (.5,0,left/2-6838*256,0,.5,top/2-3353*256),Image.Resampling.BICUBIC)
    src.paste(assemble(14,13679,6706,6,12),(13679*256-left,6706*256-top))
    src.save(J/'sheets.webp',quality=86,method=5)

def h7(a,b):
    # Coordinates of the old control-point origin relative to the complete raw sheet pair.
    x0,y0,x1,y1=frame()
    offset=complex(13679*256+510-x0,6706*256+310-y0)
    im=Image.open(read_source(J/'sheets.webp')).convert('RGB')
    w,h=im.size
    assert (w,h)==(x1-x0,y1-y0)
    corners=[a*(complex(x,y)-offset)+b for x in (0,w) for y in (0,h)]
    l,t=[math.floor(min(f(z) for z in corners)) for f in (lambda z:z.real,lambda z:z.imag)]
    r,bottom=[math.ceil(max(f(z) for z in corners)) for f in (lambda z:z.real,lambda z:z.imag)]
    c=1/a
    origin=(complex(l,t)-b)*c+offset
    mat=(c.real,-c.imag,origin.real,c.imag,c.real,origin.imag)
    view=im.convert('RGBA').transform((r-l,bottom-t),Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC)
    for row in read('trace.csv')+read('revised.csv'):
        xy=complex(int(row['x']),int(row['y']))
        z=a*xy+b
        assert abs((z-complex(l,t))*c+origin-offset-xy)<1e-7
        assert view.getpixel((round(z.real-l),round(z.imag-t)))[3]==255
    return view,[geo(complex(l,bottom))[::-1].tolist(),geo(complex(r,t))[::-1].tolist()]

def county(k,h):
    # Keep the full scan (including title / marginalia), with transparent corners only.
    im=Image.open(read_source(J/'Jiaxing1936.jpg')).convert('RGBA')
    corners=[(k*complex(i,j)+h)*2 for i in (0,im.width) for j in (0,im.height)]
    left,top=[math.floor(min(f(z) for z in corners)) for f in (lambda p:p.real,lambda p:p.imag)]
    right,bottom=[math.ceil(max(f(z) for z in corners)) for f in (lambda p:p.real,lambda p:p.imag)]
    c=1/(2*k)
    origin=(complex(left,top)-2*h)*c
    mat=(c.real,-c.imag,origin.real,c.imag,c.real,origin.imag)
    view=im.transform((right-left,bottom-top),Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC)
    return view,[geo(complex(left,bottom)/2)[::-1].tolist(),geo(complex(right,top)/2)[::-1].tolist()]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tiles',type=Path,help='Directory of CCTS PNGs catalogued in sheets.csv')
    args=p.parse_args()
    if args.tiles:make_sheets(args.tiles)
    from registration import render_fit,revised
    for proc in [ams,lambda: h7(*render_fit(revised))]:
        raster,bounds=proc()
        print(proc.__name__,raster.size,bounds)
