"""Compare frozen imagery with the route without training on railway features."""
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from qiantang import OUT, Transform, lonlat

data = json.loads((OUT/'huhangyong.geojson').read_text('utf8'))
tracks = {f['properties']['id']: f['geometry']['coordinates'] for f in data['features']
          if f['geometry']['type']=='LineString'}
project = Transformer.from_crs(4326,32651,always_xy=True).transform
approach = LineString([project(*pt) for pt in tracks['river']])
rows = []


def measure(layer, feature, pt, ll):
    delta = approach.distance(Point(project(*ll)))
    rows.append([layer,feature,*pt,*ll,round(delta,1)])


def pixels(lon,lat):
    return (((lon+180)*65536/360-54636)*256,
            ((1-math.asinh(math.tan(math.radians(lat)))/math.pi)*32768-26993)*256)


axis = LineString([pixels(*pt) for pt in tracks['river']])
for key in ('khf','kha'):
    image = np.array(Image.open(OUT/f'hz-{key}.webp').convert('L'),dtype=float)
    # Bright deck centre across three river sections. Average parallel to the span.
    for y in (950,1080,1240):
        x = axis.intersection(LineString([(200,y),(900,y)])).x
        xx = np.arange(int(x)-22,int(x)+23)
        profile = np.mean([image[y+j,xx+round(j*.436)] for j in range(-20,21)],axis=0)
        mid = np.average(xx,weights=np.maximum(0,profile-np.median(profile)-6))
        measure(key,'桥面亮带',(round(mid,2),y),lonlat(mid,y,False))
    # Bright strip on the tangent east of the curve. Not an individual rail.
    for x in (700,800,900,1000):
        y = int(axis.intersection(LineString([(x,350),(x,520)])).y)
        band = image[y-35:y+15,x-12:x+12].mean(axis=1)
        mid = y-35+int(band.argmax())
        measure(key,'北岸直段亮带',(x,mid),lonlat(x,mid,False))

plan = Transform('plan')
for name,pts in [('图示桥轴',[(316,732),(328,760),(342,790)]),
                 ('江边站东南斜线',[(650,769),(750,815),(850,861),(900,884)]),
                 ('南岸东西向方案线',[(600,912),(750,908),(900,905)]),
                 ('萧山县城西北弯道',[(950,910),(975,918),(995,930)])]:
    for pt in pts:
        ll = lonlat(*plan.forward(np.array([pt]))[0],True)
        measure('plan',name,pt,ll)

with (HERE/'offsets.csv').open('w',encoding='utf8',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['layer','feature','x','y','longitude','latitude','distance_to_model_m'])
    writer.writerows(rows)
