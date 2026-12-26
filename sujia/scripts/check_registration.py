"""Check H7 registration. Alternative fits never change the track or raster."""
from jiaxing import X,U,train,fit,err,np
design=np.c_[X.real,X.imag,np.ones(len(X))]
for label in ('similarity','affine'):
    for name,indices in [('holdout',~train),('leave-one-out',train)]:
        residuals=[]
        for i in np.flatnonzero(indices):
            pick=train & (np.arange(len(X))!=i)
            if label=='similarity':
                a,b=fit(pick)
                z=a*X[i]+b
            else:
                z=design[i]@np.linalg.lstsq(design[pick],U[pick],rcond=None)[0]
            residuals.append(err(z,U[i]))
        print(label,name,'distances (m)',np.round(residuals,1),'RMS (m)',round(np.sqrt(np.mean(np.square(residuals))),1))
