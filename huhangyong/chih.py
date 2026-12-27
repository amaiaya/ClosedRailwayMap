"""Register the complete 1927 sheet, including the title, margins and station index."""
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Geod

ROOT = Path(__file__).resolve().parent
FOLDER = ROOT/'research/chih'
SIZE, LOW, HIGH = 512, 6, 12
WORLD = 256 * 2**HIGH
WIDTH, HEIGHT = 17348, 12439


def pixels(ll):
    lon, lat = np.radians(ll).T
    return (.5 + np.column_stack((lon, -np.arcsinh(np.tan(lat))))/(2*np.pi))*WORLD


def degrees(xy):
    x, y = (np.asarray(xy)/WORLD-.5)*2*np.pi
    return np.degrees([x, np.arctan(np.sinh(-y))]).round(7).tolist()


def spline(x, y):
    # Thin plate spline in units of 1000 px. Smooth displacement of schematic stations.
    centres = x/1000
    def basis(points):
        d2 = ((points[:, None]-centres)**2).sum(axis=-1)
        return .5*d2*np.log(np.maximum(d2, 1e-20))

    n = len(x)
    affine = np.c_[np.ones(n), centres]
    system = np.block([[basis(centres)+.04*np.eye(n), affine],
                       [affine.T, np.zeros((3, 3))]])
    weights = np.linalg.solve(system, np.vstack((y, np.zeros((3, 2)))))
    def apply(xy):
        p = xy/1000
        return np.c_[basis(p), np.ones(len(p)), p] @ weights
    return apply


def registration():
    with (FOLDER/'controls.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    paper = np.array([[float(r['x']), float(r['y'])] for r in rows])
    ll = np.array([[float(r['longitude']), float(r['latitude'])] for r in rows])
    fit = np.array([r['role']=='fit' for r in rows])
    target = pixels(ll)
    forward = spline(paper[fit], target[fit])
    inverse = spline(target[fit], paper[fit])
    geod = Geod(ellps='WGS84')
    checks = []
    for i, pos in enumerate(forward(paper)):
        if not fit[i]:
            mapped = degrees(pos)
            checks.append(dict(name=rows[i]['name'], mapped=mapped, modern=ll[i].tolist(),
                               metres=round(geod.inv(*mapped, *ll[i])[2])))
    # Sample all four curved edges, not just the corners.
    x = np.linspace(0, WIDTH, 501)
    y = np.linspace(0, HEIGHT, 501)
    border = forward(np.vstack([np.c_[x, y*0+h] for h in (0, HEIGHT)] +
                               [np.c_[x*0+w, y] for w in (0, WIDTH)]))
    left, top = border.min(axis=0)
    right, bottom = border.max(axis=0)
    bounds = [degrees([left, bottom])[::-1], degrees([right, top])[::-1]]
    return forward, inverse, bounds, checks


def grid():
    forward, inverse, bounds, checks = registration()
    edges = pixels(np.array(bounds)[:, ::-1])
    low = np.floor((edges.min(axis=0)-2)/SIZE).astype(int)
    high = np.ceil((edges.max(axis=0)+2)/SIZE).astype(int)
    # Numerically invert the same spline used to report check-point errors.
    step = 64
    axes = [np.arange(a*SIZE, b*SIZE+1, step) for a,b in zip(low,high)]
    dest = np.stack(np.meshgrid(*axes), axis=-1)
    def solve(group):
        p = inverse(group)
        for _ in range(30):
            error = group-forward(p)
            if abs(error).max() < .01:
                break
            p += error
        if abs(group-forward(p)).max() > .05:
            raise ValueError('全图逆变换未收敛')
        return p
    flat = dest.reshape(-1,2)
    src = np.vstack([solve(flat[i:i+2048]) for i in range(0,len(flat),2048)]).reshape(dest.shape)
    # Reject any fold at any corner of the bilinear mesh.
    dx, dy = np.diff(src,axis=1)/step, np.diff(src,axis=0)/step
    for h in (dx[:-1], dx[1:]):
        for v in (dy[:,:-1], dy[:,1:]):
            if (h[...,0]*v[...,1]-h[...,1]*v[...,0]).min() <= 0:
                raise ValueError('全图控制网发生翻折')
    meta = dict(size=SIZE, low=LOW, high=HIGH, dir='chih', bounds=bounds, checks=checks)
    return low, high, src, step, meta


def export(dest, scan=None):
    sys.path.insert(0, str(ROOT.parent/'sujia/scripts'))
    from source_files import source
    import hashlib
    low, high, mesh, step, meta = grid()
    path = FOLDER/'69537.png'
    if scan:
        from source_files import catalogue
        with scan.open('rb') as f:
            digest = hashlib.sha256()
            for chunk in iter(lambda:f.read(1048576), b''):
                digest.update(chunk)
        if digest.hexdigest() != catalogue()[path.relative_to(ROOT.parent).as_posix()]:
            raise ValueError('全图校验失败')
    old = Image.MAX_IMAGE_PIXELS
    try:
        Image.MAX_IMAGE_PIXELS = WIDTH*HEIGHT
        sheet = Image.open(scan or source(path))
        if sheet.size != (WIDTH,HEIGHT):
            raise ValueError('全图尺寸不符')
        paper = sheet.convert('RGBA').convert('RGBa')
        sheet.close()
    finally:
        Image.MAX_IMAGE_PIXELS = old

    folder = dest/'chih'
    folder.mkdir(parents=True,exist_ok=True)
    tiles = []
    def render(key):
        x,y = key
        quads = []
        for j in range(0,SIZE,step):
            for i in range(0,SIZE,step):
                u,v = ((np.array(key)-low)*SIZE+[i,j])//step
                quad = mesh[[v,v+1,v+1,v],[u,u,u+1,u+1]]
                quads.append(((i,j,i+step,j+step),tuple(quad.ravel())))
        return paper.transform((SIZE,SIZE),Image.Transform.MESH,quads,Image.Resampling.BILINEAR).convert('RGBA')
    def write(key):
        tile = render(key) if z==HIGH else parent(key)
        if tile.getbbox():
            tile.save(folder/f'{z}-{key[0]}-{key[1]}.webp',quality=82,method=3)
            return key,tile

    def parent(key):
        tile = Image.new('RGBA',(SIZE,SIZE))
        for i,j in ((0,0),(0,1),(1,0),(1,1)):
            child = children.get((2*key[0]+i,2*key[1]+j))
            if child:
                tile.paste(child.reduce(2),(i*SIZE//2,j*SIZE//2))
        return tile

    keys = [(x,y) for x in range(low[0],high[0]) for y in range(low[1],high[1])]
    with ThreadPoolExecutor(6) as pool:
        for z in range(HIGH, LOW-1, -1):
            children = dict(pair for pair in pool.map(write,keys) if pair)
            tiles.extend((z,int(x),int(y)) for x,y in sorted(children))
            keys = sorted({(x//2,y//2) for x,y in children})
            print('chih', z, len(children), flush=True)
            if z==HIGH:
                paper.close()
    meta['tiles'] = tiles
    (dest/'chih.json').write_text(json.dumps(meta,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--scan',type=Path)
    args = parser.parse_args()
    export(args.out,args.scan)
