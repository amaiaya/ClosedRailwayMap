"""Rectify the 1934 construction plan and the two 1968 Zhakou crops.

Run from the project root. Only regeneration needs the PDF and archived PNGs.
Pixel coordinates refer to the grids documented in research/qiantang.
"""
import argparse
import csv
from hashlib import sha256
import json
from math import atan, degrees, pi, sinh
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageDraw
from pyproj import Geod

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'sujia/scripts'))
from source_files import source

INPUT = ROOT / 'research/qiantang'
OUT = ROOT / 'output'
PDF = 'https://upload.wikimedia.org/wikipedia/commons/8/8d/Qiantang_River_Bridge_Plan_-_Map_of_Hangzhou_City.pdf'
PDF_HASH = '2920afb6c9dfa3a60e46395b0cddadef8b6c5a97551545a753df232fbfa83ab9'
GEOD = Geod(ellps='WGS84')
PLAN_GRID = (128, 216, 1056, 1008, 3)
FILMS = {'kha': ('aft', 'DA092_a'), 'khf': ('fore', 'DF086_d')}


def plan_image(path, directory):
    if path:
        raw = path.read_bytes()
    else:
        req = Request(PDF, headers={'User-Agent': 'ClosedRailwayMap/1.0 (https://github.com/RedLarch2049/ClosedRailwayMap)'})
        with urlopen(req, timeout=60) as response:
            raw = response.read()
    if sha256(raw).hexdigest() != PDF_HASH:
        raise ValueError('Unexpected edition of the bridge plan')
    with tempfile.TemporaryDirectory(dir=directory) as work:
        base = Path(work)/'plan'
        base.with_suffix('.pdf').write_bytes(raw)
        subprocess.run(['pdftoppm','-scale-to-x','4764','-scale-to-y','6300','-singlefile','-png',
                        str(base.with_suffix('.pdf')),str(base)],check=True)
        with Image.open(base.with_suffix('.png')) as image:
            sheet = image.convert('RGBA')
    # Keep the city, lake, approaches and Xiaoshan. Exclude the unrelated road inset.
    mask = Image.new('L',sheet.size)
    ImageDraw.Draw(mask).rectangle((4*195,4*114,4*1108-1,4*1030-1),fill=255)
    sheet.putalpha(mask)
    return sheet


def lonlat(x, y, plan):
    if plan:
        u, v, z = 13657+x/128, 6742+y/128, 14
    else:
        u, v, z = 54636+x/256, 26993+y/256, 16
    return [round(u*360/2**z-180,8),round(degrees(atan(sinh(pi*(1-2*v/2**z)))),8)]


class Transform:
    def __init__(self, name):
        self.plan = name == 'plan'
        path = INPUT / ('plan.csv' if self.plan else 'corona.csv')
        with path.open(encoding='utf8') as f:
            self.rows = list(csv.DictReader(f))
        def coords(prefix):
            return np.array([[float(row[prefix+c]) for c in 'xy'] for row in self.rows])
        self.readings = coords('' if self.plan else FILMS[name][0]+'_')
        self.targets = coords('ref_')
        fit = [row['role']=='fit' for row in self.rows]
        self.src = self.readings[fit]
        design = np.column_stack([self.src, np.ones(len(self.src))])
        m = np.linalg.lstsq(design,self.targets[fit],rcond=None)[0]
        self.linear, self.shift = m[:2], m[2]
        self.residual = self.targets[fit] - design @ m

    def forward(self, pts):
        mapped = pts @ self.linear + self.shift
        if self.plan:
            # Smooth corrections on a generalized map without fitting individual bends.
            distances2 = ((pts[:,None,:]-self.src)**2).sum(axis=-1)
            weights = (distances2 + 35**2)**-1.5
            mapped += (weights @ self.residual) / weights.sum(axis=1,keepdims=True)
        return mapped

    def inverse(self, pts):
        inv = np.linalg.inv(self.linear)
        q = (pts-self.shift) @ inv
        if self.plan:
            for _ in range(12):
                delta = pts-self.forward(q)
                if np.max(np.abs(delta)) < .01:
                    break
                q += delta @ inv
        if np.max(np.abs(self.forward(q)-pts)) > .03:
            raise ValueError('Rectification did not converge')
        return q

    def observations(self):
        for row, pt, ref in zip(self.rows, self.forward(self.readings), self.targets):
            a, b = lonlat(*pt,self.plan), lonlat(*ref,self.plan)
            metres = GEOD.inv(*a,*b)[2]
            yield dict(name=row['name'],role=row['role'],mapped=a,modern=b,metres=round(metres,1))

    def render(self, raw):
        # Use a fixed native XYZ grid, equal scale in both projected directions.
        if self.plan:
            x, y, w, h, scale = PLAN_GRID
        else:
            x, y, w, h, scale = 0, 0, 2048, 1536, 1
        corners = [lonlat(x,y+h,self.plan)[::-1],lonlat(x+w,y,self.plan)[::-1]]
        step = 48 if self.plan else 128
        size = w*scale,h*scale
        nx, ny = (v//step+1 for v in size)
        grid = np.indices((nx,ny)).reshape(2,-1).T*step/scale+[x,y]
        src = self.inverse(grid).reshape(nx,ny,2)*(4 if self.plan else 1)
        # Reject inverted cells before resampling.
        dx,dy = np.diff(src,axis=0)[:,:-1],np.diff(src,axis=1)[:-1]
        assert np.all(dx[:,:,0]*dy[:,:,1] > dx[:,:,1]*dy[:,:,0])
        mesh = []
        for i in range(nx-1):
            for j in range(ny-1):
                quad = src[[i,i,i+1,i+1],[j,j+1,j+1,j]]
                mesh.append(((i*step,j*step,(i+1)*step,(j+1)*step),tuple(quad.ravel())))
        out = raw.transform(size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
        return out,corners


def build(pdf=None, temp=None):
    layers = {}
    errors = []
    for key in ['plan', *FILMS]:
        transform = Transform(key)
        if key=='plan':
            raw = plan_image(pdf,temp)
        else:
            filename = 'DS1105-2231'+FILMS[key][1]+'-Zhakou.png'
            raw = Image.open(source(ROOT/'research/keyhole/19681118'/filename)).convert('RGBA')
            assert raw.size == (3376,1952)
        out,bounds = transform.render(raw)
        filename = 'hz-'+key+'.webp'
        out.save(OUT/filename,quality=87 if key=='plan' else 83,method=5)
        points = list(transform.observations())
        checks = [p for p in points if p['role']=='check']
        layers[key] = dict(src=filename,bounds=bounds,checks=checks)
        if key == 'plan':
            layers['contours'] = dict(src='hz-contours.webp',bounds=bounds,checks=[])
        errors.extend([[key,p['name'],p['role'],*p['mapped'],*p['modern'],p['metres']] for p in points])
        print(key,out.size,'check residuals (m)',[p['metres'] for p in checks],flush=True)
    (OUT/'qiantang.json').write_text(json.dumps(layers,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with (INPUT/'errors.csv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('layer name role mapped_lon mapped_lat reference_lon reference_lat metres'.split())
        writer.writerows(errors)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',type=Path)
    parser.add_argument('--temp',type=Path)
    args = parser.parse_args()
    build(args.pdf,args.temp)
