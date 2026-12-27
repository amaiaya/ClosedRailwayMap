"""Recompute the location of the postwar Cao'e station and compare it with the model."""
import json
from math import atan, degrees, pi, sinh
from pathlib import Path

import numpy as np
from pyproj import Geod, Transformer
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent
x, y, u, v = np.loadtxt(HERE/'caoe.csv', delimiter=',', skiprows=1, unpack=True)
design = np.column_stack((x + 1j*y, np.ones_like(x)))
scale, shift = np.linalg.lstsq(design, u + 1j*v, rcond=None)[0]
resid = np.abs(design @ [scale, shift] - (u + 1j*v))
# Centre of the survey rectangle in figure 2.5-4. Neither rail nor station is a tie.
xy = (131 + 369j) * scale + shift
lon = (109540 + xy.real/256) * 360/2**17 - 180
lat = degrees(atan(sinh(pi*(1 - (54072 + xy.imag/256)/2**16))))
point = [round(float(lon), 6), round(lat, 6)]
data = json.loads((HERE.parents[1]/'output/huhangyong.geojson').read_text(encoding='utf8'))
coords = {p.get('key', p.get('id')): f['geometry']['coordinates']
          for f in data['features'] for p in [f['properties']]}
assert point == coords['ceyard']
project = Transformer.from_crs(4326, 32651, always_xy=True).transform
axis = LineString([project(*p) for p in coords['caoe']])
print('Max in-sample residual (pixels)', round(resid.max(), 2))
print('Postwar reference (WGS84)', point)
print('Distance to station estimate (m)', round(Geod(ellps='WGS84').inv(*point, *coords['ce'])[2], 1))
print('Distance to track model (m)', round(axis.distance(Point(project(*point))), 1))
