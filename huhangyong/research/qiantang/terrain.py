"""Recheck selected contour windows and rebuild the transparent modern relief layer."""
import argparse
import csv
import gzip
from hashlib import sha256
from pathlib import Path
import sys

import contourpy
import numpy as np
from PIL import Image, ImageDraw
import rasterio
from scipy.ndimage import gaussian_filter, label, map_coordinates
from scipy.signal import correlate

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from qiantang import OUT, PLAN_GRID, plan_image

COP = '929b54f8bb3a51910e4a6b4ac9f052a607245fd0e43a0846b5501663d18af010'
SKADI = '039632d32f2365ca52edae7fac45381e087ce2cd5383a5f4dac8af189aca76d6'


def elevation(cop, skadi):
    for path, digest in [(cop, COP), (skadi, SKADI)]:
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected terrain edition: {path}')
    # Both N30E120 grids have their first sample at 120 E, 31 N.
    y, x = np.mgrid[:1650, :1300]
    lon = (13657+x/128)/2**14*360-180
    lat = np.degrees(np.arctan(np.sinh(np.pi*(1-2*(6742+y/128)/2**14))))
    ij = [(31-lat)*3600, (lon-120)*3600]
    with rasterio.open(cop) as ds:
        heights = map_coordinates(ds.read(1), ij, order=1)
    with gzip.open(skadi) as f:
        other = np.frombuffer(f.read(), dtype='>i2').reshape(3601,3601).astype(float)
    return heights, map_coordinates(other, ij, order=1)


def orientation(image, noise):
    y, x = np.gradient(image)
    # Double the angle to identify parallel edges of opposite contrast.
    return (x+1j*y)**2 / (x*x+y*y+noise)


def slope(heights):
    smooth = gaussian_filter(heights, 3)
    return np.where(smooth > 38, orientation(smooth, 2.5), 0)


def match(old, references, x, y):
    # Coarse scale and origin only locate the search square. No railway features.
    matrix = np.array([[1.06, .01], [.01, 1.02]])
    px, py = np.rint([x,y] @ matrix + [-50,151]).astype(int)
    radius, search = 23, 26
    dy, dx = np.mgrid[-radius:radius+1,-radius:radius+1]
    u, v = np.moveaxis(np.stack([dx,dy],axis=-1) @ np.linalg.inv(matrix), -1, 0)
    a = map_coordinates(old, [y+v, x+u], order=1)
    weight = np.exp(-(dx*dx+dy*dy)/radius**2)
    norm = (abs(a)**2*weight).sum()
    b = radius+search
    for ref in references:
        cut = ref[py-b:py+b+1, px-b:px+b+1]
        dot = correlate(cut, a*weight, mode='valid').real
        energy = correlate(abs(cut)**2, weight, mode='valid')
        score = dot/np.sqrt((norm+5)*(energy+18))
        i,j = np.unravel_index(score.argmax(), score.shape)
        yield px-search+j, py-search+i, round(float(score[i,j]), 3)


def audit(sheet, heights, other):
    grey = np.array(sheet.convert('L').resize((2382,3150)),dtype=float)
    old = gaussian_filter(orientation(gaussian_filter(grey,.95), 10), 4.2)[::2,::2]
    references = slope(heights), slope(other)
    results = []
    with (HERE/'plan.csv').open(encoding='utf8') as f:
        for r in csv.DictReader(f):
            if r['method'] != 'slope':
                continue
            a,b = match(old, references, int(r['x']), int(r['y']))
            if (a[:2] != (int(r['ref_x']),int(r['ref_y'])) or
                    min(a[2],b[2]) < .5 or np.linalg.norm(np.subtract(a[:2],b[:2])) > 2):
                raise ValueError((r['name'], a, b))
            results.append([r['name'],r['role'],*a,*b])
    with (HERE/'matches.csv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('name role cop_x cop_y cop_score skadi_x skadi_y skadi_score'.split())
        writer.writerows(results)


def contours(heights):
    x,y,w,h,scale = PLAN_GRID
    z = gaussian_filter(heights, 1.8)
    groups,_ = label(z >= 40)
    # Suppress small isolated roofs without altering the hillsides.
    z[np.bincount(groups.ravel())[groups] < 100] = 0
    levels = contourpy.contour_generator(z=z[y:y+h+1,x:x+w+1])
    image = Image.new('RGBA', (w*scale,h*scale))
    draw = ImageDraw.Draw(image)
    for height in range(40,int(z.max())+1,20):
        for path in levels.lines(height):
            if len(path) > 2:
                draw.line([tuple(p) for p in path*scale],fill='#ed6616',
                          width=3 if height%100==0 else 2)
    image.save(OUT/'hz-contours.webp',lossless=True,method=5)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('cop',type=Path)
    parser.add_argument('skadi',type=Path)
    args = parser.parse_args()
    heights, other = elevation(args.cop, args.skadi)
    audit(plan_image(args.pdf,args.pdf.parent), heights, other)
    contours(heights)
