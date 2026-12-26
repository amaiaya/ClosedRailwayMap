"""Historical raster layers for Leaflet. Run with --tiles to refresh the H7 corridor."""
import argparse,math,csv,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
from jiaxing import ROOT,J,a,b,geo,read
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
    west,east=120.23,121.12
    w=2320
    scale=math.radians(east-west)/w
    north=math.ceil((merc(31.46)-merc(31))/scale)
    south=math.ceil((merc(31)-merc(30.64))/scale)
    im=Image.new('RGB',(w,north+south))
    for n,start,end in [(1,0,north),(5,north,north+south)]:
        source=Image.open(ROOT/f'maps/NH51-{n}.jpg')
        def uv(x,y):
            return on_scan(n,west+(east-west)*x/w,inv(merc(31)+(north-start-y)*scale))
        mesh=[]
        for j in range(0,end-start,32):
            k=min(j+32,end-start)
            mesh.append(((0,j,w,k),uv(0,j)+uv(0,k)+uv(w,k)+uv(w,j)))
        im.paste(source.transform((w,end-start),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC),(0,start))
    return im,[[inv(merc(31)-south*scale),west],[inv(merc(31)+north*scale),east]]
def make_strip(folder):
    # Only the narrow research extract is stored. Unavailable pixels stay transparent.
    sheet=Image.new('RGBA',(1010,2762))
    for row in read('sources.csv'):
        if not row['file'].startswith('Zh14_'):continue
        _,x,y=Path(row['file']).stem.split('_')
        pos=((int(x)-13679)*256-510,(int(y)-6706)*256-310)
        if pos[0]+256<=0 or pos[1]+256<=0 or pos[1]>=2400:continue
        path=folder/row['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],path
        sheet.paste(Image.open(path).convert('RGBA'),pos)
    mask=Image.new('L',sheet.size)
    d=ImageDraw.Draw(mask)
    pts=[(int(r['x']),int(r['y'])) for r in read('trace.csv') if 436<=int(r['y'])<=2305]
    d.line(pts,fill=255,width=288,joint='curve')
    for x,y in pts:d.ellipse((x-144,y-144,x+144,y+144),fill=255)
    alpha=np.minimum(np.array(mask.filter(ImageFilter.GaussianBlur(6))),np.array(sheet.getchannel('A')))
    sheet.putalpha(Image.fromarray(alpha))
    sheet.save(J/'corridor.webp',quality=91,method=6)
def h7():
    # Forward map u+iv = a*(x+iy)+b. PIL needs the inverse, including the crop origin.
    im=Image.open(J/'corridor.webp').convert('RGBA')
    l,t,r,bottom=-60,-135,960,2010
    c=1/a
    origin=(complex(l,t)-b)*c
    mat=(c.real,-c.imag,origin.real,c.imag,c.real,origin.imag)
    view=im.transform((r-l,bottom-t),Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC)
    for row in read('trace.csv')[3:]:
        z=a*complex(int(row['x']),int(row['y']))+b
        assert view.getpixel((round(z.real-l),round(z.imag-t)))[3]>250
    return view,[geo(complex(l,bottom))[::-1].tolist(),geo(complex(r,t))[::-1].tolist()]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tiles',type=Path,help='Folder holding the original Zh14 PNGs listed in sources.csv')
    args=p.parse_args()
    if args.tiles:make_strip(args.tiles)
    for proc in [ams,h7]:
        raster,bounds=proc()
        print(proc.__name__,raster.size,bounds)
