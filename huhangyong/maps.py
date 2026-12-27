"""Register H20/H21 on water and local aerial ties. Build the two offline 1:10,000 tile sets."""
import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'research'
sys.path.insert(0,str(ROOT.parent/'sujia/scripts'))
import hd
import hd_tiles
from source_files import source
import east

def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def basis(p):
    # Hold the shared Jiaxing edge (column 64) fixed. Hangzhou has a
    # separate constant shift. The aerial correction below is separate.
    x = p[0]
    return np.array([max(0,x-3600)/1200, float(x < -6000)])

def raw(p):
    return p @ hd.matrix[:2] + hd.matrix[2]

def fit():
    observations=[]
    for r in read(DATA/'water.csv'):
        k=r['sheet']
        atlas=atlases['joint' if k.startswith('t') else 'ten']
        p=hd.origin(atlas.frames[k[-3:]]['grid'])+[float(r['x']),float(r['y'])]
        target=np.array(hd.to_map(float(r['lon']),float(r['lat'])))
        observations.append((r,p,target))
    controls=[(basis(p),t-raw(p)) for r,p,t in observations if r['role']=='fit']
    a,b=zip(*controls)
    return np.linalg.lstsq(a,b,rcond=None)[0],observations

def water_xy(p):
    return raw(p)+basis(p)@corrections


def weights(p):
    # Move the two shared grid vertices on the east edge of 101. Adjacent
    # sheets interpolate the same edge and taper to zero at the next grid line.
    u,v=(p-hd.origin('035052'))/[hd.width,hd.height]
    return max(0,1-abs(u))*np.maximum(0,1-np.abs(v-np.array([0,1])))


def aerial_fit():
    samples=[]
    for row in read(DATA/'u2.csv'):
        p=hd.origin('035051')+[float(row['x']),float(row['y'])]
        world=np.array([54632,26970])*256+[float(row['u2_x']),float(row['u2_y'])]
        target=(world/(256*2**16)-.5)*[2*hd_tiles.HALF,-2*hd_tiles.HALF]
        samples.append((row,p,target))
    a,b=zip(*[(weights(p),target-water_xy(p)) for row,p,target in samples if row['role']=='fit'])
    return np.linalg.lstsq(a,b,rcond=None)[0],samples


def initial_xy(p):
    return water_xy(p)+weights(p)@aerial_offsets


def vertex_weights(p):
    # Shared vertices are indexed by the row and column of the SE sheet.
    x,y=np.asarray(p)/[hd.width,hd.height]
    col,row=int(np.floor(x)),int(np.floor(y))
    u,v=x-col,y-row
    return {(15+row+j,61+col+i):a*b for j,b in enumerate((1-v,v))
            for i,a in enumerate((1-u,u)) if a*b>0}


def local_fit():
    records=[]
    for r in read(DATA/'local-ties.csv'):
        grid=atlases['ten'].frames[r['sheet']]['grid']
        p=hd.origin(grid)+[float(r['x']),float(r['y'])]
        target=np.array(hd.to_map(float(r['lon']),float(r['lat'])))
        records.append((r,p,target))
    # Paired DEM windows estimate one terrain shift each. Reserve the east
    # side of Xingqiao and the southwest of Zhakou as checks.
    for r in read(DATA/'ten/terrain.csv'):
        grid=atlases['ten'].frames[r['sheet']]['grid']
        p=hd.origin(grid)+[float(r['x']),float(r['y'])]
        target=np.array(hd.to_map(float(r['lon']),float(r['lat'])))
        check=(r['sheet'],r['window']) in {('080','2'),('127','4')}
        r.update(feature='地形方向匹配 '+r['window'],role='check' if check else 'fit')
        records.append((r,p,target))
    # One shared corner is common to 090 and 096. Set it before solving
    # the 096 residuals. No railway or station is used as a control.
    def shift(key):
        return np.mean([t-initial_xy(p) for r,p,t in records
                        if r['sheet']==key and r['role']=='fit'],axis=0)
    offsets={}
    for key in ('090','080'):
        delta=shift(key)
        for p in hd.origin(atlases['ten'].frames[key]['grid'])+hd_tiles.corners:
            offsets[next(iter(vertex_weights(p)))]=delta
    # Linping's SW corner is fixed by the Xingqiao ridge. Fit a common
    # displacement for its other three corners from the canal junctions.
    terms=[]
    for r,p,t in records:
        if r['sheet']=='076' and r['role']=='fit':
            w=vertex_weights(p).get((31,54),0.)
            terms.append((1-w,t-initial_xy(p)-w*offsets[31,54]))
    delta=sum(a*b for a,b in terms)/sum(a*a for a,b in terms)
    for node in ((30,54),(30,55),(31,55)):
        offsets[node]=delta
    # Fit small residual translations on top of the water and Gaotan models.
    # Fix Sujia column 64, all four corners of 101, and the Jianggan east edge.
    free=set()
    edges=set()
    for key in ('045','046','047','052','053','059','060','095','096','106','118','127','128'):
        frame=atlases['ten'].frames[key]
        vertices=[next(iter(vertex_weights(p))) for p in hd.origin(frame['grid'])+hd_tiles.corners]
        for a,b in zip(vertices,vertices[1:]+vertices[:1]):
            edges.add(tuple(sorted((a,b))))
        for row,col in vertices:
            if 65<=col<=68 or (col<=51 and (row,col) not in ((35,51),(36,51))):
                free.add((row,col))
    nodes=sorted(free)
    # Penalize differences across adjacent corners to prevent stretching
    # sparsely observed sheets around a single river mouth.
    design,targets=[],[]
    for r,p,t in records:
        if r['role']=='fit' and r['sheet'] not in ('090','076','080'):
            w=vertex_weights(p)
            design.append([w.get(n,0) for n in nodes])
            targets.append(t-initial_xy(p)-sum(v*offsets.get(n,0.) for n,v in w.items()))
    for a,b in sorted(edges):
        if a in free or b in free:
            strength=.42 if a[0]<35 else .25
            design.append([strength*((n==a)-(n==b)) for n in nodes])
            targets.append(strength*(offsets.get(b,np.zeros(2))-offsets.get(a,np.zeros(2))))
    solution=np.linalg.lstsq(design,targets,rcond=None)[0]
    offsets.update(zip(nodes,solution))
    return offsets,records


def ll(p):
    xy=initial_xy(p)
    for node,w in vertex_weights(p).items():
        if node in local_offsets:
            xy=xy+w*local_offsets[node]
    return np.array(hd.to_ll(*xy))

atlases={}
for key in ('joint','ten'):
    folder=DATA/key
    frames={r['id']:r for r in read(folder/'frames.csv')}
    atlases[key]=SimpleNamespace(folder=folder,frames=frames,ll=ll)
corrections, water_samples=fit()
aerial_offsets, aerial_samples=aerial_fit()
local_offsets, local_samples=local_fit()
observations=water_samples+local_samples
for row,p,t in aerial_samples:
    lon,lat=hd.to_ll(*t)
    observations.append((dict(sheet='101',feature='U-2 · '+row['feature'],role=row['role'],lon=lon,lat=lat),p,t))

def audit():
    with (DATA/'water-errors.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('sheet feature role before_m after_m'.split())
        for r,p,t in water_samples:
            errors=[hd.geod.inv(*hd.to_ll(*t),*xy)[2] for xy in (hd.to_ll(*raw(p)),ll(p))]
            w.writerow([r['sheet'],r['feature'],r['role'],*np.round(errors,1)])
    with (DATA/'local-errors.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('sheet feature role before_m after_m'.split())
        for r,p,t in local_samples:
            errors=[hd.geod.inv(*hd.to_ll(*t),*xy)[2] for xy in (hd.to_ll(*initial_xy(p)),ll(p))]
            w.writerow([r['sheet'],r['feature'],r['role'],*np.round(errors,1)])
    with (DATA/'u2-errors.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['feature','role','before_m','after_m'])
        for r,p,t in aerial_samples:
            errors=[hd.geod.inv(*hd.to_ll(*t),*xy)[2] for xy in (hd.to_ll(*water_xy(p)),ll(p))]
            w.writerow([r['feature'],r['role'],*np.round(errors,1)])

def ams(dest,n):
    # L500 graticule corners NW,NE,SE,SW. Compute the inverse mesh in
    # the sheet's transverse Mercator grid, including meridian convergence.
    pixels={9:[[257,170],[4281,178],[4316,3254],[253,3250]],
            10:[[304,211],[4259,204],[4302,3219],[311,3228]]}[n]
    west=120+1.5*(n-9)
    east=west+1.5
    proj=Transformer.from_crs(4326,'+proj=utm +zone=51 +ellps=intl',always_xy=True)
    def xy(x,y):
        return np.column_stack(proj.transform(x,y))/1000
    grid=xy([west,east,east,west],[30,30,29,29])
    a,b,c,d,e,f,g,h=hd_tiles.projective(grid,np.array(pixels))
    width=3960
    top=hd.to_map(west,30)[1]
    height=round(width*(top-hd.to_map(west,29)[1])/hd.to_map(1.5,0)[0])
    def axis(n):
        return list(range(0,n,64))+[n]
    xs,ys=axis(width),axis(height)
    u,v=np.meshgrid(xs,ys)
    lon=west+u.ravel()*1.5/width
    lat=hd.to_ll(lon,top-v.ravel()*(top-hd.to_map(west,29)[1])/height)[1]
    x,y=xy(lon,lat).T
    den=g*x+h*y+1
    q=np.column_stack(((a*x+b*y+c)/den,(d*x+e*y+f)/den)).reshape(*u.shape,2)
    mesh=[((x,y,xs[i+1],ys[j+1]),tuple(np.concatenate((q[j,i],q[j+1,i],q[j+1,i+1],q[j,i+1]))))
          for i,x in enumerate(xs[:-1]) for j,y in enumerate(ys[:-1])]
    name=f'nh51-{n}'
    with Image.open(source(DATA/'ams'/(name+'.jpg'))) as img:
        img.transform((width,height),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC).save(dest/(name+'.webp'),quality=82)
    return dict(src=name+'.webp',bounds=[[29,west],[30,east]])

def export(dest):
    model={'rasters':{}}
    limit=Image.MAX_IMAGE_PIXELS
    try:
        Image.MAX_IMAGE_PIXELS=108_000_000
        for name,atlas in atlases.items():
            # Keep the full-resolution tiles unchanged and compress only
            # the overview pyramid to stay within the private host's archive limit.
            hd_tiles.render(dest,atlas,model,'hhy-'+name,overview_quality=47)
    finally:
        Image.MAX_IMAGE_PIXELS=limit
    model['east']=east.export(dest)
    model['ams']=[ams(dest,n) for n in (9,10)]
    (dest/'hhy-maps.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':
    audit()
    export(Path(sys.argv[1]))
