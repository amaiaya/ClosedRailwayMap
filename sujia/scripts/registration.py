"""Audit the sheet pair and the March 1936 city plan on a common z14 grid."""
import numpy as np
from jiaxing import a,b,read,write,err,geo,water,offset,shape,new,dist

def points(path):
    rows=read(path)
    z,u=[np.array([complex(float(r[p]),float(r[q])) for r in rows]) for p,q in ['xy','uv']]
    if path=='city.csv':
        u=u/4+384+1600j  # raw z16 mosaic starts at tile (54746,26873)
    return rows,z,u,np.array([r['role']=='fit' for r in rows])

old=points('controls.csv')
revised=points('revised.csv')
city=points('city.csv')
def coefficients(x,u,axis=False):
    v=x-x.mean()
    k=np.vdot(v,u-u.mean())/np.vdot(v,v)
    if axis:k=k.real
    return k,u.mean()-k*x.mean()

def model(data,mode='similarity',omit=-1):
    rows,z,target,use=data
    pick=use & (np.arange(len(z))!=omit)
    def solve(mask):
        x,u=z[mask],target[mask]
        if mode=='affine':
            m=np.linalg.lstsq(np.c_[x.real,x.imag,np.ones(len(x))],u,rcond=None)[0]
            return lambda p:m[0]*p.real+m[1]*p.imag+m[2]
        k,h=coefficients(x,u,mode.endswith('axis'))
        return lambda p:k*p+h
    if mode.startswith('split'):
        north,south=solve(pick&(z.imag<2161)),solve(pick&(z.imag>=2161))
        return lambda p:north(p) if p.imag<2161 else south(p)
    return solve(pick)

def render_fit(data):
    _,x,u,mask=data
    return coefficients(x[mask],u[mask])
def checks(data,f):
    rows,x,u,_=data
    return [dict(id=r['id'],name=r['feature'],mapped=geo(f(z)).tolist(),
                 modern=geo(v).tolist(),metres=round(err(f(z),v),1))
            for r,z,v in zip(rows,x,u) if r['role']=='check']
def rms(v):return round(np.sqrt(np.mean(np.square(v))),1)
def audit():
    details=[];summary=[];canal=[]
    for label,data in [('original',old),('revised',revised),('city',city)]:
        rows,x,u,mask=data
        k,h=render_fit(data)
        print(label,k,h,'clockwise degrees',np.angle(k,deg=True))
        modes=['similarity','axis','affine']
        if data is not city:modes+=['split-similarity','split-axis']
        for mode in modes:
            f=model(data,mode)
            loo=[err(model(data,mode,i)(x[i]),u[i]) for i in np.flatnonzero(mask)]
            # Score both editions of H7 at exactly the same five checks and two tentative matches.
            records,v,t,_=city if data is city else revised
            primary=[];extra=[]
            for r,z,w in zip(records,v,t):
                if r['role']=='fit':continue
                e=err(f(z),w)
                if r['role']=='check':
                    (extra if r['id'] in ('N04','S01') else primary).append(e)
                details.append([label,mode,r['id'],r['role'],*geo(f(z)).round(7),*geo(w).round(7),round(e,1)])
            d=[]
            if data is not city:
                for row in read('trace.csv'):
                    if 690<=int(row['y'])<=1454:
                        lon,lat=geo(f(complex(int(row['canal_x']),int(row['y']))))
                        d.append(offset(water,lat,lon))
                        canal.append([label,mode,row['y'],round(d[-1],1)])
            summary.append([label,mode,rms(loo),rms(primary),rms(primary+extra),rms(d) if d else ''])
    write('scores.csv','source mode fit_loo_m primary_rms_m all_checks_rms_m canal_ew_rms_m',summary)
    write('verification.csv','source mode id role map_lon map_lat modern_lon modern_lat distance_m',details)
    write('canal.csv','source mode y osm_minus_mapped_east_m',canal)
    f=model(city)
    line=shape(new)
    values=[]
    for x,y in [(850,110),(884,207),(893,280),(881,318),(849,350)]:
        ll=geo(f(complex(x,y)))
        values.append([x,y,*ll.round(7),round(dist(line,ll),1)])
    write('approach.csv','x y lon lat nearest_model_m',values)
if __name__=='__main__':audit()
