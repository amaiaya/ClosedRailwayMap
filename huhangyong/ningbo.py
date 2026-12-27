"""AMS L901 Ning-po, 1945. Use the same similarity for the raster and track."""
import argparse
import csv
from hashlib import sha256
from math import atan, degrees, pi, sinh
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image
from pyproj import Geod

ROOT = Path(__file__).resolve().parent
INPUT = ROOT/'research/ningbo'
URL = 'https://upload.wikimedia.org/wikipedia/commons/3/39/China_city_plans._1_-_12.500._Ningpo_%28Tch%C3%A9kiang%29_-_btv1b525087122.jpg'
DIGEST = 'a045eef08a467ee900fdc253e3b97ffc8dc34e795905ee39094dd6331c6fde10'
# Reference pixels from the NW corner of XYZ (54894,27053) at zoom 16.
BOX = (160, 490, 2060, 3070)
GEOD = Geod(ellps='WGS84')


def read(name):
    with (INPUT/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def pair(row,prefix=''):
    return complex(float(row[prefix+'x']),float(row[prefix+'y']))


def fit(rows):
    points = [r for r in rows if r['role']=='fit']
    design = [[pair(r),1] for r in points]
    return np.linalg.lstsq(design,[pair(r,'ref_') for r in points],rcond=None)[0]


def ll(p):
    x = (54894+p.real/256)/65536
    y = (27053+p.imag/256)/65536
    return [round(360*x-180,6),round(degrees(atan(sinh(pi*(1-2*y)))),6)]


ties = read('ties.csv')
scale,shift = fit(ties)
axis = read('axis.csv')
points = [ll(pair(r)*scale+shift) for r in axis]
nodes = {r['feature']:i for i,r in enumerate(axis) if r['feature']}


def observations():
    for row in ties:
        old = ll(pair(row)*scale+shift)
        ref = ll(pair(row,'ref_'))
        yield dict(name=row['name'],role=row['role'],mapped=old,modern=ref,
                   metres=round(GEOD.inv(*old,*ref)[2],1))


def overlay():
    l,t,r,b = BOX
    return dict(src='ningpo1945.webp', bounds=[ll(complex(l,b))[::-1],ll(complex(r,t))[::-1]],
                checks=[p for p in observations() if p['role']=='check'])


def render(path):
    if path:
        data = path.read_bytes()
    else:
        with urlopen(Request(URL,headers={'User-Agent':'ClosedRailwayMap/1.0'}),timeout=90) as res:
            data = res.read()
    if sha256(data).hexdigest()!=DIGEST:
        raise ValueError('Unexpected L901 scan')
    from io import BytesIO
    l,t,r,b = BOX
    # Invert the reference grid directly into the scan. Exclude the collar.
    origin = (complex(l,t)-shift)/scale
    inverse = 1/scale
    coeff = (inverse.real,-inverse.imag,origin.real,inverse.imag,inverse.real,origin.imag-523)
    Image.MAX_IMAGE_PIXELS = 100_000_000
    with Image.open(BytesIO(data)) as sheet:
        assert sheet.size==(9375,9877)
        clip=sheet.crop((0,523,8960,6240)).convert('RGBA')
    out=clip.transform((r-l,b-t),Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC)
    out.save(ROOT/'output'/overlay()['src'],quality=88,method=5)
    with (INPUT/'errors.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('name role mapped_lon mapped_lat reference_lon reference_lat metres'.split())
        for p in observations():
            writer.writerow([p['name'],p['role'],*p['mapped'],*p['modern'],p['metres']])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--scan',type=Path)
    render(parser.parse_args().scan)
