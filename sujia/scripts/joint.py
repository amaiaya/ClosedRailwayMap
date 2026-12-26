"""H21. Jiangsu–Zhejiang border atlas, joined to H20 along row 015."""
import argparse
import csv
import numpy as np
from shapely.geometry import Point
import hd
from geometry import ROOT, build, project, geod

folder = ROOT/'research/joint'

def read(name):
    with (folder/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def write(name, columns, rows):
    with (folder/name).open('w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)

frames = {r['id']: r for r in read('frames.csv')}
origins = {n: hd.origin(r['grid']) for n,r in frames.items()}

def xy(row):
    return origins[row['sheet']] + [float(row['x']),float(row['y'])]

ties = read('ties.csv')
# Hold the common edge fixed. Estimate two drift coefficients, proportional
# to distance north of the H20 mosaic, using non-railway controls only.
def solve(omit=None):
    controls = [r for r in ties if r['role']=='fit' and r is not omit]
    pts = np.array([xy(r) for r in controls])
    target = np.array([hd.to_map(float(r['lon']),float(r['lat'])) for r in controls])
    residual = target - (pts @ hd.matrix[:2] + hd.matrix[2])
    return np.linalg.lstsq(pts[:,1:2], residual, rcond=None)[0][0]

drift = solve()
fields = hd.corrections(drift)
def ll(p, shift=drift):
    q = hd.warp(p,fields=fields)
    x,y = q @ hd.matrix[:2] + hd.matrix[2] + min(0,q[1])*shift
    return np.array(hd.to_ll(x,y))

def gap(row,shift=drift):
    return geod.inv(*ll(xy(row),shift),float(row['lon']),float(row['lat']))[2]

def checks():
    return [dict(id=r['id'],name=r['feature'],mapped=ll(xy(r)).tolist(),
                 modern=[float(r['lon']),float(r['lat'])],metres=round(gap(r),1))
            for r in ties if r['role']=='check']

def alignment():
    rows = []
    for r in read('tangents.csv'):
        if r['atlas']=='WGS84':
            lon,lat = r['x'],r['y']
        else:
            locate = {'H20': lambda: hd.ll(hd.xy(r)), 'H21': lambda: ll(xy(r))}
            lon,lat = (f'{v:.8f}' for v in locate[r['atlas']]())
        rows.append(dict(id=r['id'],lon=lon,lat=lat,radius_m=r['radius_m'],reason=r['reason']))
    assert len({r['id'] for r in rows}) == len(rows)
    return rows

def audit():
    manifest = read('scans/manifest.csv')
    assert len(manifest) == len(frames) == len(set(r['grid'] for r in manifest))
    assert {r['id']:r['grid'] for r in manifest} == {n:r['grid'] for n,r in frames.items()}
    # The two western extensions carry the Pingwang station and approach.
    for r in read('trace.csv'):
        west = -265 if r['sheet'] in ('142','143') else 0
        assert west <= float(r['x']) <= hd.width and 0 <= float(r['y']) <= hd.height
    assert np.allclose(ll(np.array([0.,0.])), hd.ll(np.array([0.,0.])), rtol=0, atol=1e-9)
    for role in ('fit','check','probe'):
        selected = [r for r in ties if r['role']==role]
        for loo in ([False,True] if role=='fit' else [False]):
            errors=[gap(r,solve(r) if loo else drift) for r in selected]
            print(role,'LOO' if loo else '',len(errors),'RMS',round(np.mean(np.square(errors))**.5,1),'max',round(max(errors),1))
    write('residuals.csv','id role mapped_lon mapped_lat gap_m loo_m',
          [[r['id'],r['role'],*ll(xy(r)).round(7),round(gap(r),1),
            round(gap(r,solve(r)),1) if r['role']=='fit' else ''] for r in ties])
    line = hd.shape(build()[0])
    rows = []
    for r in read('trace.csv'):
        pt = ll(xy(r))
        w = Point(*project.transform(*pt))
        rows.append([r['sheet'],r['x'],r['y'],r['mark'],r['role'],*pt.round(7),
                     round(line.project(w),1),round(line.distance(w),1)])
    write('samples.csv','sheet x y mark role lon lat nearest_chain_m distance_m',rows)
    for flag in ('fit','check'):
        subset = [r for r in rows if r[4]==flag]
        d = np.array([r[-1] for r in subset])
        print('rail',flag,len(d),'median / RMS / 95% / max',
              np.round([np.median(d),np.mean(d*d)**.5,np.percentile(d,95),d.max()],1))
        if flag=='check':
            assert {r[0] for r in subset} == set(frames)-{'130'}
    for key in frames:
        d=np.array([r[-1] for r in rows if r[0]==key])
        if len(d):
            print(key,len(d),np.median(d,axis=0),d.max(axis=0))
    assert np.all(np.diff([r[-2] for r in rows])>=-15)
    assert {r[0] for r in rows} == set(frames)-{'130'}

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='replace research/alignment.csv')
    rows = alignment()
    if parser.parse_args().write:
        write('../alignment.csv',' '.join(rows[0]),[r.values() for r in rows])
    assert read('../alignment.csv') == rows
    audit()
