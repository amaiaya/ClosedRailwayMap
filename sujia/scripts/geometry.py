"""Local tangent intersections -> circular fillets -> geodetic samples."""
import csv, math
from pathlib import Path
import numpy as np
from pyproj import Geod, Transformer

ROOT=Path(__file__).resolve().parents[1]
CRS="+proj=tmerc +lat_0=31 +lon_0=120.68 +k=1 +ellps=WGS84 +units=m"
project=Transformer.from_crs(4326,CRS,always_xy=True)
unproject=Transformer.from_crs(CRS,4326,always_xy=True)
geod=Geod(ellps="WGS84")

def build(source=ROOT/"research/alignment.csv"):
    with source.open(encoding='utf8') as f:
        rows=list(csv.DictReader(f))
    p=np.array([project.transform(float(r['lon']),float(r['lat'])) for r in rows])
    d=np.diff(p,axis=0)
    length=np.linalg.norm(d,axis=1)
    d=d/length[:,None]
    # Reserve room for both tangent lengths on every straight.
    angles=np.diff(np.unwrap(np.arctan2(d[:,1],d[:,0])))
    radii=np.array([float(r['radius_m']) for r in rows])
    trim=np.r_[0,np.tan(abs(angles)/2),0]*radii
    ratio=np.minimum(1,.99*length/np.maximum(trim[:-1]+trim[1:],1e-9))
    radii*=np.minimum(np.r_[1,ratio],np.r_[ratio,1])
    result=[p[0]]
    idx={rows[0]['id']:0}
    def line(end):
        dist=np.linalg.norm(end-result[-1])
        result.extend(np.linspace(result[-1],end,math.ceil(dist/40)+1)[1:])
    for i,r in enumerate(rows[1:-1],1):
        a,b=d[i-1],d[i]
        theta=math.atan2(a[0]*b[1]-a[1]*b[0],a@b)
        half=math.tan(abs(theta)*.5)
        R=radii[i]

        v=p[i]-a*R*half
        line(v)
        center=v+np.sign(theta)*R*np.array([-a[1],a[0]])
        N=2*max(1,math.ceil(abs(theta)*R/30))
        idx[r['id']]=len(result)-1+N//2
        for ang in np.linspace(0,theta,N+1)[1:]:
            x,y=v-center
            c,s=math.cos(ang),math.sin(ang)
            result.append(center+np.array([c*x-s*y,s*x+c*y]))
    line(p[-1])
    idx[rows[-1]['id']]=len(result)-1
    ll=np.array(unproject.transform(*np.array(result).T)).T.round(7)
    mask=np.r_[True, np.any(np.diff(ll,axis=0),axis=1)]
    old2new=np.cumsum(mask)-1
    idx={k:int(old2new[v]) for k,v in idx.items()}
    ll=ll[mask]
    km=np.r_[0,geod.line_lengths(*ll.T)].cumsum()/1000
    return ll,idx,km

if __name__=='__main__':
    ll,ix,k=build()
    for code,i in ix.items():print(code,round(k[i],3),*ll[i])
