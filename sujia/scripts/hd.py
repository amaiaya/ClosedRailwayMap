"""H20. Rectified sheet pixels → common grid → Web Mercator → WGS84."""
import csv,json
import adjust
import numpy as np
from pyproj import Transformer
from geometry import ROOT, build, project, geod
from shapely.geometry import LineString, Point, shape as geo_shape

folder = ROOT / 'research/tenk/hd'
width, height = 1200, 940
to_map = Transformer.from_crs(4326, 3857, always_xy=True).transform
to_ll = Transformer.from_crs(3857, 4326, always_xy=True).transform

def read(name):
    with (folder/name).open(encoding='utf8') as src:
        return list(csv.DictReader(src))

def write(name, header, rows):
    with (folder/name).open('w', encoding='utf8', newline='') as out:
        w = csv.writer(out, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def origin(grid):
    return np.array([(int(grid[3:])-61)*width, (int(grid[:3])-15)*height])

frames = {r['id']:r for r in read('frames.csv')}
offsets = {key:origin(r['grid']) for key,r in frames.items()}
def xy(r):
    return offsets[r['sheet']] + [float(r['x']),float(r['y'])]
ties = read('ties.csv')
control = np.array([r['role']=='fit' for r in ties])
source = np.array([[*xy(r),1.] for r in ties])
target = np.array([to_map(float(r['lon']),float(r['lat'])) for r in ties])

def fit(omit=None):
    pick = control.copy()
    if omit is not None:
        pick[omit] = False
    return np.linalg.lstsq(source[pick], target[pick], rcond=None)[0]

matrix = fit()
# Both atlases cover Xietiangang on grid 015061, whose origin is (0,0).
# Use one shared north/south adjustment, with value and slope zero on
# every edge. Do not warp neighbouring sheets or move the station yard.
sections = read('shore.csv')

def influence(x,y):
    def ramp(t):
        t = np.clip(t,0.,1.)
        return t*t*(3-2*t)
    return ramp(x/200)*ramp((width-x)/650)*ramp(y/220)*ramp((820-y)/250)

def amplitude(m, omit_group=None):
    # OSM observations are transverse sections, so constrain only the
    # grid ordinate. Average editions first and give each reach equal weight.
    inverse = np.linalg.inv(m[:2])
    groups = {}
    for r in sections:
        group = r['id'][0]
        if r['role']!='fit' or group==omit_group:
            continue
        x = float(r['x'])
        y = (float(r['y20']) + float(r['y21']))/2
        ref = np.array(to_map(float(r['lon']),float(r['lat'])))
        v = ((ref-m[2]) @ inverse)[1]
        a = influence(x,y)
        groups.setdefault(group,[]).append((a*(v-y),a*a))
    numerator,denominator = np.sum([np.mean(g,axis=0) for g in groups.values()],axis=0)
    return numerator/denominator

shift_y = amplitude(matrix)

def corrections(drift):
    return {tuple(origin(k)): (k,d) for k,d in adjust.fit(matrix,drift,to_map).items()}

south = corrections(np.zeros(2))

def warp(p,amount=shift_y,fields=south):
    x,y = p
    base = (x//width*width,y//height*height)
    if base in fields:
        grid,delta = fields[base]
        return np.asarray(p) + delta*adjust.weight(grid,x-base[0],y-base[1])
    return np.array([x,y+amount*influence(x,y)])

def unwarp(x,v,grid="015061",fields=south):
    # Vectorized fixed-point inverse for the web tile mesh.
    if grid in adjust.groups:
        dx,dy = fields[tuple(origin(grid))][1]
        u,y = x,v
        for _ in range(12):
            w = adjust.weight(grid,u,y)
            u,y = x-dx*w,v-dy*w
        return u,y
    y = v
    for _ in range(9):
        y = v-shift_y*influence(x,y)
    return x,y

def ll(p,amount=shift_y):
    return np.array(to_ll(*(warp(p,amount) @ matrix[:2] + matrix[2])))

def error(i,m):
    amount = shift_y if m is matrix else amplitude(m)
    pos = warp(source[i,:2],amount) @ m[:2] + m[2]
    return geod.inv(*to_ll(*pos), *to_ll(*target[i]))[2]

def north_error(r,edition,amount):
    lon,lat = ll((float(r['x']),float(r['y'+edition])),amount)
    ref = float(r['lat'])
    return np.sign(lat-ref)*geod.inv(lon,lat,lon,ref)[2]

def check_water():
    """Reconstruct the recorded modern sections from the archived OSM ways."""
    features = json.loads((folder/'water.geojson').read_text('utf8'))['features']
    inverse = np.linalg.inv(matrix[:2])
    outlines = {}
    for f in features:
        poly, = geo_shape(f['geometry']).geoms
        east,north = to_map(*poly.exterior.xy)
        outlines[str(f['properties']['osm_way'])] = LineString(
            (np.column_stack([east,north])-matrix[2]) @ inverse)
    for r in sections:
        x = float(r['x'])
        hits = outlines[r['osm_way']].intersection(LineString([(x,0),(x,height)]))
        ys = sorted(p.y for p in hits.geoms)
        if r['feature']=='河心':
            assert len(ys)==2
        y = {'北岸':ys[0],'南岸':ys[-1],'河心':np.mean(ys)}[r['feature']]
        # The recorded modern coordinates are fixed when calibrating the model.
        assert geod.inv(*ll((x,y),0),float(r['lon']),float(r['lat']))[2] < .01

def audit_sections():
    check_water()
    # A transverse section does not constitute a planimetric control point.
    assert 0 < shift_y < 40
    u,v = np.meshgrid(np.arange(0,width+1,5),np.arange(0,height+1,5))
    mapped = v+shift_y*influence(u,v)
    assert np.all(np.diff(mapped,axis=0)>0)
    assert np.max(abs(unwarp(u,mapped)[1]-v)) < 1e-5
    assert np.array_equal(mapped[[0,-1]],v[[0,-1]])
    assert np.array_equal(mapped[:,[0,-1]],v[:,[0,-1]])
    values=[]
    for r in sections:
        row = [r['id'],r['role']]
        for edition in ('20','21'):
            row.append(round(north_error(r,edition,shift_y),1))
        for edition in ('20','21'):
            row.append(round(north_error(r,edition,amplitude(matrix,r['id'][0])),1)
                       if r['role']=='fit' else '')
        values.append(row)
    write('shore_residuals.csv','id role north20_m north21_m withheld20_m withheld21_m',values)
    for role in ('fit','check'):
        a=np.array([row[2:4] for row in values if row[1]==role])
        print('shore', role, len(a), 'north RMS',np.sqrt(np.mean(a*a,axis=0)).round(1))

def shape(a):
    return LineString(np.array(project.transform(*a.T)).T)

def checks():
    return [dict(id=r['id'],name=r['feature'],mapped=ll(xy(r)).tolist(),
                 modern=[float(r['lon']),float(r['lat'])],metres=round(error(i,matrix),1))
            for i,r in enumerate(ties) if r['role']=='check']

def audit():
    audit_sections()
    for role in ('fit','check','probe'):
        ids=[i for i,r in enumerate(ties) if r['role']==role]
        for loo in ([False,True] if role=='fit' else [False]):
            errors=[error(i,fit(i) if loo else matrix) for i in ids]
            print(role, 'LOO' if loo else '', len(ids), 'RMS',np.sqrt(np.mean(np.square(errors))).round(1),'max',round(max(errors),1))
    write('residuals.csv','id role mapped_lon mapped_lat gap_m loo_m',
          [[r['id'],r['role'],*ll(xy(r)).round(7),round(error(i,matrix),1),
            round(error(i,fit(i)),1) if control[i] else ''] for i,r in enumerate(ties)])
    obs=read('trace.csv')
    line=shape(build()[0])
    rows=[]
    for r in obs:
        pt=ll(xy(r))
        w=Point(*project.transform(*pt))
        rows.append([r['sheet'],r['x'],r['y'],r['mark'],r['feature'],*pt.round(7),
                     round(line.project(w),1),round(line.distance(w),1)])
    write('samples.csv','sheet x y mark feature lon lat nearest_chain_m distance_m',rows)
    for flag in ('rail','corridor'):
        d = np.array([r[-1] for r in rows if r[4]==flag])
        print(flag,len(d),'median / RMS / 95% / max',
              np.round([np.median(d),np.mean(d*d)**.5,np.percentile(d,95),d.max()],1))
    for key in frames:
        d=np.array([r[-1] for r in rows if r[0]==key])
        if len(d):
            print(key,len(d),np.median(d,axis=0),d.max(axis=0))
    assert np.all(np.diff([r[-2] for r in rows])>=-15)
    assert {r[0] for r in rows}==set(frames)-{'030'}

if __name__=='__main__':
    audit()
