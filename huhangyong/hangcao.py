"""Georeference the Ministry of Railways' Hangchow–Tsaongo plan, scan 007."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw
from pyproj import Geod, Transformer

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / 'research/hangcao'
SCAN = INPUT / '014-080400-0035-007.jpg'
GEOD = Geod(ellps='WGS84')
PROJECT = Transformer.from_crs(4326, 3857, always_xy=True)
STEP = 40075016.68557849 / 2**22  # metres in Web Mercator per zoom 14 pixel
WIDTH = 800  # standard deviation along scan x, pixels

# Registration always uses the untrimmed scan. The display footprint follows
# the outermost rivers, annotations and crossings, in original scan pixels.
SIZE = (9323, 2143)
FOOTPRINT = [
    (126,1613), (247,1415), (457,1288), (493,1168), (595,1162), (698,1210),
    (806,1146), (1221,1106), (1456,1090), (1702,1138), (1955,1059), (2370,885),
    (2604,879), (2839,777), (3062,620), (3296,554), (3362,638), (3579,1144),
    (3801,1170), (4150,1224), (4559,1310), (5089,1433), (5510,1517), (6003,1469),
    (6340,1433), (6568,1324), (7005,958), (7372,665), (7603,632), (7777,674),
    (7958,602), (8270,494), (8481,476), (8661,385), (8914,247), (9040,349),
    (9040,500), (8806,626), (8571,710), (8421,686), (8162,825), (7753,993),
    (7537,939), (7368,1012), (6824,1460), (6537,1681), (6105,1842), (5750,1872),
    (5281,1794), (4643,1679), (4168,1595), (3819,1523), (3471,1433), (3356,1318),
    (3236,975), (3104,909), (2845,1065), (2532,1240), (2195,1282), (1841,1397),
    (1624,1523), (1287,1553), (938,1601), (589,1752), (271,1788), (126,1716),
]

with (INPUT/'ties.csv').open(encoding='utf8') as stream:
    ties = list(csv.DictReader(stream))


def pixel(row):
    return complex(int(row['x']), int(row['y']))


def grid(row):
    east, north = PROJECT.transform(float(row['lon']), float(row['lat']))
    return complex(east, -north) / STEP


def ll(q):
    lon, lat = PROJECT.transform(q.real*STEP, -q.imag*STEP, direction='INVERSE')
    return [round(lon, 7), round(lat, 7)]


# A similarity plus a slowly changing translation across the long sheet.
# Neither railway geometry nor the two bridge axes enter the solution.
fit = [row for row in ties if row['role']=='fit']
pixels = np.array([pixel(row) for row in fit])
targets = np.array([grid(row) for row in fit])
scale, origin = np.linalg.lstsq(np.column_stack((pixels, np.ones(len(fit)))), targets, rcond=None)[0]
residuals = targets - (scale*pixels + origin)


def shift(x):
    weights = np.exp(-0.5*((np.asarray(x)[..., None]-pixels.real)/WIDTH)**2)
    return (weights @ residuals) / weights.sum(axis=-1)


def forward(p):
    return origin + scale*p + shift(p.real)


def inverse(q):
    p = (q-origin)/scale
    for _ in range(5):
        p = (q-origin-shift(p.real))/scale
    return p


def observations():
    for row in ties:
        mapped = ll(forward(pixel(row)))
        modern = ll(grid(row))
        yield dict(name=row['name'], role=row['role'], mapped=mapped, modern=modern,
                   metres=round(GEOD.inv(*mapped, *modern)[2], 1))


def frames():
    # Sample the outline at pixel spacing before splitting the warped map.
    outline = [complex(x,y) for x,y in FOOTPRINT]
    q = forward(np.concatenate([np.linspace(a,b,int(abs(b-a))+2)
                                for a,b in zip(outline,outline[1:]+outline[:1])]))
    edges = np.round(np.linspace(q.real.min()-8, q.real.max()+8, 5)).astype(int)
    for l, r in zip(edges, edges[1:]):
        band = q.imag[(q.real>=l-15)&(q.real<=r+15)]
        yield int(l), int(band.min())-12, int(r), int(band.max())+12


def bounds(l,t,r,b):
    return [ll(complex(l,b))[::-1], ll(complex(r,t))[::-1]]


def overlay():
    boxes = list(frames())
    parts = [dict(src=f'hangcao-{i}.webp', bounds=bounds(*box))
             for i,box in enumerate(boxes,1)]
    l,t,r,b = zip(*boxes)
    return dict(parts=parts, bounds=bounds(min(l),min(t),max(r),max(b)),
                checks=[p for p in observations() if p['role']=='check'])


def mesh(box):
    l,t,r,b = box
    # PIL QUAD corners run NW, SW, SE, NE, sampled at pixel boundaries.
    cells = []
    for y in range(t,b,64):
        for x in range(l,r,64):
            u,v = min(x+64,r), min(y+64,b)
            cells.append(((x-l,y-t,u-l,v-t),[x+y*1j,x+v*1j,u+v*1j,u+y*1j]))
    p = inverse(np.array([z for _,z in cells]) - (.5+.5j)) + (.5+.5j)
    return [(rect,tuple(np.column_stack((z.real,z.imag)).ravel()))
            for (rect,_),z in zip(cells,p)]


def render(path):
    sys.path.insert(0, str(ROOT.parent/'sujia/scripts'))
    from source_files import catalogue, source
    digest = catalogue()[SCAN.relative_to(ROOT.parent).as_posix()]
    data = path.read_bytes() if path else source(SCAN).read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("杭曹段扫描件与清单不符")
    with Image.open(BytesIO(data)) as scan:
        assert scan.size == SIZE
        # Expand contrast in the blue print. No redrawing or replacement lines.
        paper = scan.convert('RGB').point([max(0,min(255,round((i-base)*gain+out)))
              for base,gain,out in [(41,2.9,15),(60,2.6,37),(99,2.1,76)] for i in range(256)])
    mask = Image.new('L', SIZE)
    ImageDraw.Draw(mask).polygon(FOOTPRINT, fill=255)
    paper.putalpha(mask)
    for box,part in zip(frames(),overlay()['parts']):
        l,t,r,b = box
        image = paper.transform((r-l,b-t),Image.Transform.MESH,mesh(box),Image.Resampling.BICUBIC)
        image.save(ROOT/'output'/part['src'],quality=87,method=5)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--scan', type=Path, help='Use the local JPG instead of OpenList')
    args = parser.parse_args()
    render(args.scan)
    for role in ('fit','check','probe'):
        errors = np.array([p['metres'] for p in observations() if p['role']==role])
        print(role, len(errors), 'median, RMS, max (m)',
              np.round([np.median(errors),np.sqrt(np.mean(errors**2)),max(errors)],1))
