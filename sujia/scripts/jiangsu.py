"""H16 Pingwang sheet. Align to H7 using the six water features of the atlas."""
import csv, hashlib, math, os
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
from PIL import Image
import numpy as np
from jiaxing import ROOT,geo
from registration import coefficients, render_fit, revised

atlas=ROOT/'research/atlas'
# CCTS's Jiangsu layer is offset. These are *source pixels*, not WGS84 bounds.
frame=(3501079,1719207,3503991,1721467)

def fetch(url):
    for attempt in range(4):
        try:
            with urlopen(url,timeout=45) as stream:
                return stream.read()
        except (TimeoutError,URLError) as error:
            if attempt==3 or (isinstance(error,HTTPError) and error.code not in (429,500,502,503,504)):
                raise
            sleep(2**attempt)

def load_sheet():
    cache_dir=os.environ.get('SUJIA_H16_CACHE')
    cache=Path(cache_dir) if cache_dir else None
    if cache:
        cache.mkdir(parents=True,exist_ok=True)
    left,top,right,bottom=frame
    sheet=Image.new('RGB',(right-left,bottom-top))
    tiles=set()
    for line in (atlas/'full-tiles.txt').read_text().splitlines():
        name,code,size,digest,url=line.split()
        x,y=map(int,name[:-4].split('_')[-2:])
        f=cache/name if cache else None
        cached=f is not None and f.is_file()
        raw=f.read_bytes() if cached else fetch(url)
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError('Bad tile: '+str(f) if cached else 'CCTS tile changed: '+name)
        if f and not cached:
            f.write_bytes(raw)
        with Image.open(BytesIO(raw)) as tile:
            assert tile.size==(256,256)
            sheet.paste(tile.convert('RGB'),(256*x-left,256*y-top))
        tiles.add((x,y))
    assert tiles=={(i,j) for i in range(left//256,(right-1)//256+1) for j in range(top//256,(bottom-1)//256+1)}
    return sheet

def registration():
    with (atlas/'ties.csv').open(encoding='utf8') as f:
        rows=[r for r in csv.DictReader(f) if r['role']=='fit']
    def pixels(key):
        return np.array([complex(int(r[key+'_x']),int(r[key+'_y'])) for r in rows])
    k,h=coefficients(pixels('js'),pixels('zj'))
    a,b=render_fit(revised)
    # H16 frame -> H16 crop -> H7 crop -> revised H7 origin -> Web Mercator.
    shift=complex(frame[0]-13678*256-155,frame[1]-6718*256-395)
    return a*k, a*(k*shift+h-620-22j)+b

def jiangsu():
    source=load_sheet().convert('RGBA')
    k,h=registration()
    pts=[k*complex(x,y)+h for x in (0,source.width) for y in (0,source.height)]
    left,top=[math.floor(min(f(p) for p in pts)) for f in (lambda p:p.real,lambda p:p.imag)]
    right,bottom=[math.ceil(max(f(p) for p in pts)) for f in (lambda p:p.real,lambda p:p.imag)]
    inv=1/k
    q=(complex(left,top)-h)*inv
    mat=(inv.real,-inv.imag,q.real,inv.imag,inv.real,q.imag)
    view=source.transform((right-left,bottom-top),Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC)
    return view,[geo(complex(left,bottom))[::-1].tolist(),geo(complex(right,top))[::-1].tolist()]
