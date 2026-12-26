"""Optional local registration of H7 over the old town. No railway model input."""
import numpy as np
from PIL import Image
from registration import read, geo, err, revised, render_fit
from historical import J, frame

# z15 pixels relative to the top left of the comparison view in town.md
origin=300+1610j
rows=read('town.csv')
src,dst,direction=[np.array([complex(int(r[a] or 0),int(r[b] or 0)) for r in rows])
                   for a,b in [('x','y'),('u','v'),('dx','dy')]]
fit=np.array([r['role']=='fit' for r in rows])
left,top,width,height=340,1620,512,512
def kernel(x,c):
    return np.exp(-.5*(abs(np.asarray(x)[...,None]-c)/125)**2)
def solve(mask):
    c=src[mask]
    weights=np.linalg.solve(kernel(c,c)+.12*np.eye(len(c)),(dst-src)[mask])
    def shift(z):
        x=(z-origin)*2
        pad=np.minimum(512-abs(x.real-592),512-abs(x.imag-532))
        u=np.clip((pad-16)/180,0,1)
        return (kernel(x,c)@weights)*(u*u*(3-2*u))/2
    return shift
shift=solve(fit)

def diagnostic():
    records=[]
    for i,r in enumerate(rows):
        if r['role']!='section':continue
        p=origin+src[i]/2
        t=origin+dst[i]/2
        d=direction[i]
        def gap(z):
            closest=t+d*((z-t)/d).real
            return dict(mapped=geo(z).tolist(),modern=geo(closest).tolist(),metres=round(err(z,closest),1))
        records.append(dict(id=r['id'],name=r['feature'],before=gap(p),after=gap(p+shift(p))))
    return records

def patch():
    # Invert the smooth forward displacement and sample the original image once.
    a,b=render_fit(revised)
    x0,y0,_,_=frame()
    offset=complex(13679*256+510-x0,6706*256+310-y0)
    step=8
    y,x=np.mgrid[0:height+1:step,0:width+1:step]
    target=left+x+1j*(top+y)
    z=target
    for _ in range(16):z=target-shift(z)
    assert abs(z+shift(z)-target).max()<1e-5
    raw=(z-b)/a+offset
    mesh=[]
    for j in range(height//step):
        for i in range(width//step):
            corners=[raw[j,i],raw[j+1,i],raw[j+1,i+1],raw[j,i+1]]
            mesh.append(((step*i,step*j,step*(i+1),step*(j+1)),
                         tuple(k for v in corners for k in (v.real,v.imag))))
    im=Image.open(J/'sheets.webp').convert('RGB')
    view=im.transform((width,height),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
    return view,[geo(complex(left,top+height))[::-1].tolist(),geo(complex(left+width,top))[::-1].tolist()]

if __name__=='__main__':
    def rms(v):return round(float(np.mean(np.square(v))**.5),1)
    ds=diagnostic()
    for r in ds:print(r['id'],r['name'],r['before']['metres'],r['after']['metres'])
    print('section RMS',*[rms([r[k]['metres'] for r in ds]) for k in ('before','after')])
    errors=[]
    for i,r in enumerate(rows):
        if r['role']=='section':continue
        z=origin+src[i]/2
        t=origin+dst[i]/2
        e=[err(z+v,t) for v in (0,shift(z),solve(fit & (np.arange(len(src))!=i))(z))]
        print(r['id'],np.round(e,1))
        if fit[i]:errors.append(e)
    print('landmark RMS (before / fitted / leave one out)',*[rms(col) for col in zip(*errors)])
    y,x=np.mgrid[0:height+1:2,0:width+1:2]
    v=shift(left+x+1j*(top+y))
    dy,dx=np.gradient(v,2)
    print('max displacement (z14 px)',abs(v).max(),'min Jacobian',((1+dx.real)*(1+dy.imag)-dx.imag*dy.real).min())
    assert not np.any(v[[0,-1],:]) and not np.any(v[:,[0,-1]])
    patch()
