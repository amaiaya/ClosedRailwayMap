"""Compare H20 contour directions to modern relief, independently of rail and roads."""
import argparse
import csv
import gzip
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import rasterio
from scipy.ndimage import gaussian_filter, map_coordinates, sobel
from scipy.signal import correlate

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import maps

# Disjoint subwindows in normalized sheet coordinates. The point stored for
# each is the centroid of the modern slope signal, not a surveyed summit.
WINDOWS={
    '080': [(330,0,315,260),(645,0,320,260)],
    '106': [(0,450,400,490),(400,450,450,490)],
    '118': [(0,0,530,470),(0,470,580,470)],
    '127': [(10,0,510,540),(520,0,380,420),(900,0,300,420),(300,420,600,400)],
    '128': [(0,0,300,420)]
}

def terrain_grids(cop,skadi):
    for path,digest in [(cop,'929b54f8bb3a51910e4a6b4ac9f052a607245fd0e43a0846b5501663d18af010'),
                        (skadi,'039632d32f2365ca52edae7fac45381e087ce2cd5383a5f4dac8af189aca76d6')]:
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
    with rasterio.open(cop) as src:
        yield src.read(1)
    with gzip.open(skadi) as src:
        yield np.frombuffer(src.read(),dtype='>i2').reshape(3601,3601).astype('f')

def orientation(a,sigma):
    # A doubled angle treats both sides of each printed contour equally.
    x,y=sobel(a,axis=1),sobel(a,axis=0)
    xx,yy,xy=(gaussian_filter(z,sigma) for z in (x*x,y*y,x*y))
    mag=xx+yy
    return np.stack([xx-yy,2*xy])/(mag+.6*mag.mean()+1e-6)

def compare(dem,ij,ink,windows):
    height=gaussian_filter(map_coordinates(dem,ij,order=1),6)
    relief=orientation(height,5)*np.clip((height-25)/35,0,1)
    pad=120
    expanded=np.pad(relief,((0,0),(pad,pad),(pad,pad)))
    for x,y,w,h in windows:
        patch=ink[:,y:y+h,x:x+w]
        area=expanded[:,y:y+h+2*pad,x:x+w+2*pad]
        score=sum(correlate(a,b,mode='valid',method='fft') for a,b in zip(area,patch))
        j,i=np.unravel_index(score.argmax(),score.shape)
        strength=(area[:,j:j+h,i:i+w]**2).sum(0)
        sy,sx=np.indices(strength.shape)
        yield x+np.average(sx,weights=strength),y+np.average(sy,weights=strength),i-pad,j-pad

def run(cop,skadi):
    grids=list(terrain_grids(cop,skadi))
    scans={r['id']:r for r in maps.read(HERE/'scans/manifest.csv')}
    rows=[]
    for key,windows in WINDOWS.items():
        frame=maps.atlases['ten'].frames[key]
        path=HERE/'scans'/scans[key]['file']
        src=np.array(list(frame.values())[2:],float).reshape(4,2)
        coeff=maps.hd_tiles.projective(maps.hd_tiles.corners*2,src)
        with Image.open(maps.source(path,scans[key]['sha256'])) as img:
            sheet=img.convert('L').transform((2400,1880),Image.Transform.PERSPECTIVE,
                                             coeff,Image.Resampling.BICUBIC)
        ink=orientation(np.asarray(sheet,dtype='f'),8).reshape(2,940,2,1200,2).mean((2,4))
        # Outside the 101 correction, these sheets originally had constant translation.
        origin=maps.hd.origin(frame['grid'])
        start=maps.water_xy(origin)
        y,x=np.mgrid[:940,:1200]
        loc=np.stack([x,y],axis=-1)@maps.hd.matrix[:2]+start
        lon,lat=maps.hd.to_ll(loc[:,:,0],loc[:,:,1])
        ij=[(31-lat)*3600,(lon-120)*3600]
        for n,(a,b) in enumerate(zip(*(compare(d,ij,ink,windows) for d in grids)),1):
            u,v,dx,dy=np.mean([a,b],axis=0)
            ll=maps.hd.to_ll(*maps.water_xy(origin+[u+dx,v+dy]))
            rows.append([key,n,round(u,2),round(v,2),*a[2:],*b[2:],*np.round(ll,7)])
    with (HERE/'terrain.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('sheet window x y cop_dx cop_dy skadi_dx skadi_dy lon lat'.split())
        out.writerows(rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cop',type=Path)
    parser.add_argument('skadi',type=Path)
    args=parser.parse_args()
    run(args.cop,args.skadi)
