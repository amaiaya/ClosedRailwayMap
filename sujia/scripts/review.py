"""Recompute sheet-level directional checks against Esri and OSM."""
import csv
import numpy as np
import adjust, hd, joint
from geometry import geod
from grid import geo
from check_shore import Z, LEFT, TOP

frames = {**hd.frames, **joint.frames}
names = {r['id']:r['file'].removeprefix('t')[3:-5] for r in joint.read('scans/manifest.csv') + hd.read('../scans/manifest.csv')}

def write(name,rows):
    with (adjust.folder/name).open('w',encoding='utf8',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def diff(a,b):
    angle,_,dist = geod.inv(*b,*a)
    return dist*np.array([np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))])

def verify_mesh():
    x,y = np.meshgrid(np.arange(0,1201,5),np.arange(0,941,5))
    for grid,(key,axes,sites) in adjust.groups.items():
        assert frames[key]['grid']==grid
        base = hd.origin(grid)
        dx,dy = joint.fields[tuple(base)][1]
        w = adjust.weight(grid,x,y)
        assert not (w[[0,-1]].any() or w[:,[0,-1]].any())
        wy,wx = np.gradient(w,5)
        assert np.min(1+wx*dx+wy*dy)>.7
        u,v = hd.unwarp(x+w*dx,y+w*dy,grid,joint.fields)
        assert np.max(np.hypot(u-x,v-y)) < 1e-5
        for i,j in [(50,50),(660,450),(800,400),(735,810)]:
            assert np.allclose(hd.warp(base+[i,j],fields=joint.fields)-base,
                               [i,j]+adjust.weight(grid,i,j)*np.array([dx,dy]))
        if base[1]>=0:
            assert np.array_equal(hd.south[tuple(base)][1],[dx,dy])

def residuals():
    result = []
    for r in adjust.readings:
        k = r['sheet']
        atlas = hd if k in hd.frames else joint
        pt = atlas.xy(r)
        sat,osm = [[float(r[p+'_lon']),float(r[p+'_lat'])] for p in ('sat','osm')]
        a = diff(atlas.ll(pt),sat)
        b = diff(osm,sat)
        assert max(abs(a))<200 and max(abs(b))<150
        row = {field:r[field] for field in ('id','sheet','role')}
        for label,values in [('map',a),('osm',b)]:
            for axis,direction,v in zip('xy',('east','north'),values):
                row[label+'_'+direction+'_m'] = round(float(v),1) if axis in r['axis'] else ''
        result.append(row)
    roles = {r['id']:r['role'] for r in hd.sections}
    for r in hd.read('imagery_residuals.csv'):
        for sheet,edition in [('029','20'),('144','21')]:
            result.append(dict(id=r['id'],sheet=sheet,role=roles[r['id']],map_east_m='',
                               map_north_m=float(r['h'+edition+'_north_m']),osm_east_m='',
                               osm_north_m=float(r['osm_north_m'])))
    assert len({(r['id'],r['sheet']) for r in result})==len(result)
    return result

def summary(rows):
    for k in sorted(frames,key=lambda s: (s in hd.frames,frames[s]['grid'])):
        grid = frames[k]['grid']
        pool = [r for r in rows if r['sheet']==k]
        check = [r for r in pool if r['role']=='check']
        item = dict(sheet=k,grid=grid,name=names[k],fit=sum(r['role']=='fit' for r in pool),
                    check=len(check),probe=sum(r['role']=='probe' for r in pool))
        for direction in ('east','north'):
            for label in ('map','osm'):
                col = label+'_'+direction+'_m'
                vals = [r[col] for r in check if r[col]!='']
                assert vals
                item[direction+'_n'] = len(vals)
                item[col] = round(float(np.mean(vals)),1)
                item[col[:-2]+'_rms_m'] = round(float(np.mean(np.square(vals))**.5),1)
        yield item

def audit():
    verify_mesh()
    rows = residuals()
    sheets = list(summary(rows))
    assert len(sheets)==24
    write('residuals.csv',rows)
    write('summary.csv',sheets)
    print(len(rows),'readings',len(set(r['id'] for r in rows)),'sites')
    for grid,(key,axes,sites) in adjust.groups.items():
        # Check untouched sites in the actual footprint, not the entire sheet.
        for axis in axes:
            errors=[]
            for r in adjust.readings:
                if r['sheet']!=key or r['role']!='check' or axis not in r['axis']:
                    continue
                p = joint.xy(r)
                if not adjust.weight(grid,float(r['x']),float(r['y'])):
                    continue
                base = hd.to_ll(*(p @ hd.matrix[:2]+hd.matrix[2]+min(0,p[1])*joint.drift))
                sat = [float(r['sat_lon']),float(r['sat_lat'])]
                errors.append([diff(pos,sat)['xy'.index(axis)] for pos in (base,joint.ll(p))])
            assert errors
            rms = np.mean(np.square(errors),axis=0)**.5
            assert rms[1]<rms[0],(grid,axis,rms)
            print(key,axis,len(errors),'checks in footprint, RMS',round(rms[1],1))

def web_data():
    def read(name):
        with (adjust.folder/name).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    decisions = {r['grid']:r for r in read('decisions.csv')}
    reports = {r['sheet']:{**r,**decisions[r['grid']],'points':[]} for r in read('summary.csv')}
    readings = {(r['sheet'],r['id']):r for r in adjust.readings}
    sections = {r['id']:r for r in hd.sections}
    imagery = {r['id']:r for r in hd.read('imagery_readings.csv')}
    for r in read('residuals.csv'):
        if r['role']!='check':
            continue
        key,i = r['sheet'],r['id']
        if (key,i) in readings:
            obs = readings[key,i]
            name,lat,lon = obs['feature'],obs['sat_lat'],obs['sat_lon']
        else:
            obs = sections[i]
            name = obs['feature']+'截面 '+i
            coords = imagery[i]
            y = np.mean([int(coords[k]) for k in ('row1','row2') if coords[k]])
            lon,lat = geo(LEFT+int(coords['column'])/256,TOP+y/256,Z)
        reports[key]['points'].append(dict(name=name,lat=float(lat),lon=float(lon),
                                          east=r['map_east_m'],north=r['map_north_m']))
    assert set(reports)==set(frames) and all(len(r['points'])==int(r['check']) for r in reports.values())
    return reports


if __name__=='__main__':
    audit()
    web_data()
