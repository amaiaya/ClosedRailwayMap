"""Local offsets from cross-checked OSM readings. The satellite is a check only."""
import csv
import numpy as np
from geometry import ROOT

folder = ROOT/'research/review'
with (folder/'measurements.csv').open(encoding='utf8') as f:
    readings = list(csv.DictReader(f))

# H21 sheet, axis, calibration sites. Repeated editions are averaged per site.
groups = {
    '009061': ('138','y','A1 A4 A6'),
    '014061': ('143','y','A5 B4'),
    '015062': ('130','x','A1 A4'),
    '016061': ('145','xy','A4 A6'),
    '017062': ('132','y','A2 A4 A5'),
    '018062': ('133','y','A3 A4 A6'),
}

def fit(matrix, drift, project):
    offsets = {}
    for grid,(key,axes,sites) in groups.items():
        delta = []
        base = np.array([(int(grid[3:])-61)*1200,(int(grid[:3])-15)*940])
        basis = matrix[:2].copy()
        if base[1]<0:
            basis[1] += drift
        for site in sites.split():
            rows = [r for r in readings if r['id']==key+site]
            assert rows and all(r['role']=='fit' and axes in r['axis'] for r in rows)
            geo = project(float(rows[0]['osm_lon']),float(rows[0]['osm_lat']))
            modern = (geo-matrix[2]) @ np.linalg.inv(basis) - base
            historic = np.mean([[float(r['x']),float(r['y'])] for r in rows],axis=0)
            delta.append(modern-historic)
        # Conservative shrinkage for ambiguous banks. Half-grid increments.
        m = np.median(delta,axis=0)
        offsets[grid] = np.array([round(1.5*d)/2 if a in axes else 0 for a,d in zip('xy',m)])
    return offsets

def weight(grid,x,y):
    def ramp(t):
        t = np.clip(t,0.,1.)
        return t*t*(3-2*t)
    left,right = {'014061':(240,940),'015062':(0,810)}.get(grid,(0,1200))
    top = {'014061':220, '016061':115}.get(grid,0)
    w = ramp((x-left)/160)*ramp((right-x)/160)*ramp((y-top)/160)*ramp((940-y)/160)
    # The NE canal at Yilangbang and southern outlets at Tianhebang
    # give conflicting evidence. Fade out before those reaches.
    if grid=='009061':
        w *= 1-ramp((x-640)/150)*ramp((540-y)/170)
    if grid=='015062':
        w *= 1-ramp((y-500)/160)*(1-ramp((x-160)/180))
        w *= 1-ramp((y-500)/160)*ramp((x-500)/150)
    return w
