"""H20. Rectified sheet pixels → common grid → Web Mercator → WGS84."""
import csv
import numpy as np
from pyproj import Transformer
from geometry import ROOT, build, project, geod
from shapely.geometry import LineString, Point

folder = ROOT / 'research/tenk/hd'
width, height = 1200, 940
to_map = Transformer.from_crs(4326, 3857, always_xy=True).transform
to_ll = Transformer.from_crs(3857, 4326, always_xy=True).transform

def read(name):
    with (folder/name).open(encoding='utf8') as src:
        return list(csv.DictReader(src))

def write(name, header, rows):
    with (folder/name).open('w', encoding='utf8', newline='') as out:
        w = csv.writer(out, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def origin(grid):
    return np.array([(int(grid[3:])-61)*width, (int(grid[:3])-15)*height])

frames = {r['id']:r for r in read('frames.csv')}
offsets = {key:origin(r['grid']) for key,r in frames.items()}
def xy(r):
    return offsets[r['sheet']] + [float(r['x']),float(r['y'])]
ties = read('ties.csv')
control = np.array([r['role']=='fit' for r in ties])
source = np.array([[*xy(r),1.] for r in ties])
target = np.array([to_map(float(r['lon']),float(r['lat'])) for r in ties])

def fit(omit=None):
    pick = control.copy()
    if omit is not None:
        pick[omit] = False
    return np.linalg.lstsq(source[pick], target[pick], rcond=None)[0]

matrix = fit()
def ll(p):
    return np.array(to_ll(*(p @ matrix[:2] + matrix[2])))

def error(i,m):
    return geod.inv(*to_ll(*(source[i] @ m)), *to_ll(*target[i]))[2]

def shape(a):
    return LineString(np.array(project.transform(*a.T)).T)

def checks():
    return [dict(id=r['id'],name=r['feature'],mapped=ll(xy(r)).tolist(),
                 modern=[float(r['lon']),float(r['lat'])],metres=round(error(i,matrix),1))
            for i,r in enumerate(ties) if r['role']=='check']

def audit():
    for role in ('fit','check','probe'):
        ids=[i for i,r in enumerate(ties) if r['role']==role]
        for loo in ([False,True] if role=='fit' else [False]):
            errors=[error(i,fit(i) if loo else matrix) for i in ids]
            print(role, 'LOO' if loo else '', len(ids), 'RMS',np.sqrt(np.mean(np.square(errors))).round(1),'max',round(max(errors),1))
    write('residuals.csv','id role mapped_lon mapped_lat gap_m loo_m',
          [[r['id'],r['role'],*ll(xy(r)).round(7),round(error(i,matrix),1),
            round(error(i,fit(i)),1) if control[i] else ''] for i,r in enumerate(ties)])
    obs=read('trace.csv')
    a,ix,k=build(ROOT/"research/joint/baseline.csv")
    old=shape(build(folder/'baseline.csv')[0])
    line=shape(a)
    rows=[]
    for r in obs:
        pt=ll(xy(r))
        w=Point(*project.transform(*pt))
        rows.append([r['sheet'],r['x'],r['y'],r['mark'],*pt.round(7),
                     round(line.project(w),1),round(old.distance(w),1),round(line.distance(w),1)])
    write('samples.csv','sheet x y mark lon lat nearest_chain_m old_m new_m',rows)
    for key in frames:
        d=np.array([r[-2:] for r in rows if r[0]==key])
        if len(d):
            print(key,len(d),np.median(d,axis=0),d.max(axis=0))
    assert np.all(np.diff([r[-3] for r in rows])>=-15)
    assert {r[0] for r in rows}==set(frames)-{'030'}

if __name__=='__main__':
    audit()
