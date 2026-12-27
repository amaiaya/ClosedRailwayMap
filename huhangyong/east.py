"""Georeference CCTS Zhejiang 1:50,000 excerpts using water, independently of rail."""
import csv
import math
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Geod

ROOT = Path(__file__).resolve().parent / 'research/east'
BASE = np.array([13686, 6753])*256
WORLD = 256 * 2**14
geod = Geod(ellps='WGS84')


def table(name):
    with (ROOT/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


ties = table('ties.csv')
controls = np.array([[float(r[k]) for k in ('x','y','modern_x','modern_y')]
                     for r in ties if r['role']=='fit'])
assert np.all(np.diff(controls[:,0])>0) and np.all(np.diff(controls[:,2])>0)


def delta(x):
    return np.array([np.interp(x,controls[:,0],controls[:,i+2]-controls[:,i])
                     for i in (0,1)])


def ll(x,y):
    u,v = (BASE+[x,y])/WORLD
    return [round(360*u-180,6),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*v)))),6)]


def registered(x,y):
    return ll(*(delta(x)+[x,y]))


points = table('axis.csv')
axis = {float(p['node']):registered(int(p['x']),int(p['y'])) for p in points}


def section(start,end):
    keys=list(axis)
    return list(axis.values())[keys.index(start):keys.index(end)+1]


def audit():
    results=[]
    with (ROOT/'errors.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['place','role','raw_m','registered_m'])
        for p in ties:
            x,y,u,v=[float(p[k]) for k in ('x','y','modern_x','modern_y')]
            now=ll(u,v)
            old=registered(x,y)
            raw,error=[round(geod.inv(*a,*now)[2],1) for a in (ll(x,y),old)]
            w.writerow([p['place'],p['role'],raw,error])
            # Only independent checks belong in the map's discrepancy layer.
            if p['role']=='check':
                results.append(dict(name=p['place'],mapped=old,modern=now,metres=error))
    return results


def export(dest):
    """Warp the rasters and axis with the same continuous piecewise affine transform."""
    from source_files import source
    frames=[]
    for row in table('frames.csv'):
        x,y,r,b=[int(row[k]) for k in ('left','top','right','bottom')]
        cuts=[x,*[i for i in controls[:,0] if x<i<r],r]
        offsets=delta(cuts)
        xs=np.array(cuts)+offsets[0]
        top,bottom=math.floor(y+min(offsets[1])),math.ceil(b+max(offsets[1]))
        left,right=round(xs[0]),round(xs[-1])
        mesh=[]
        for i in range(len(cuts)-1):
            a,c=cuts[i]-x,cuts[i+1]-x
            t1,t2=top-y-offsets[1,i:i+2]
            h=bottom-top
            mesh.append(((round(xs[i])-left,0,round(xs[i+1])-left,h),
                         (a,t1,a,t1+h,c,t2+h,c,t2)))
        src=row['id']+'.webp'
        with Image.open(source(ROOT/src)) as im:
            assert im.size==(r-x,b-y)
            tile=im.convert('RGBA').transform((right-left,bottom-top),Image.Transform.MESH,
                                               mesh,Image.Resampling.BICUBIC)
            tile.save(dest/src,quality=86,method=5)
        frames.append(dict(id=row['id'],name=row['name'],src=src,
                           bounds=[ll(left,bottom)[::-1],ll(right,top)[::-1]]))
    return frames
