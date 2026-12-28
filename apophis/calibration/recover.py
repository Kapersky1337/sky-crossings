"""Synthetic first-shadow calibration. This script contains no field observations."""
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SPEED = 5.684  # HIP 53273 transverse speed near the model centre, m/ms
N = 128
GRID = np.linspace(0.,1.,121)
# Semichord, half-width, linear shear, width asymmetry, bend, offsets (m except asymmetry).
SHAPES = {
    'disk': (170.,170.,0.,0.,0.,0.,0.),
    'ellipse': (155.,145.,70.,0.,0.,0.,0.),
    'skew': (155.,145.,70.,.22,45.,0.,0.),
    'displaced': (155.,145.,70.,0.,0.,60.,30.),
}


def line(divisions):
    raw = np.loadtxt(HERE.parent/'network/stations.csv',delimiter=',',skiprows=1)
    a = raw[(raw[:,0]>=-1)&(raw[:,0]<=7)]
    assert np.array_equal(a[:,0],np.arange(-1,8))
    grid = np.arange(-divisions,7*divisions+1)/divisions if divisions else np.arange(7)
    j,e,t = [np.interp(grid,a[:,0],a[:,i]) for i in (4,7,10)]
    # Per unit interpolation, shifts at the reference site (step 0).
    shift = np.r_[a[1,7:10]-a[1,4:7],a[1,10:13]]
    return j,e-j,t,shift


def infer(y,contacts):
    """Fit squared half-chord length and midpoint without using the true shape."""
    Y = y-y.mean()
    mid = contacts.mean(axis=2)
    length = SPEED*(contacts[:,:,1]-contacts[:,:,0])/2
    poly = np.array([Y**2,Y,np.ones_like(Y)])
    a,b,_ = np.linalg.pinv(poly.T)@(length**2).T
    m,c = np.linalg.pinv(poly[1:].T)@mid.T
    with np.errstate(divide='ignore',invalid='ignore'):
        center = -b/(2*a)
        estimate = np.column_stack((-(center+y.mean()), m*center+c))
    valid = (a<0)&(center>=Y.min())&(center<=Y.max())&(length.min(axis=1)>0)
    return estimate,valid


def test(divisions,shape,noise=2.,clock=1.):
    rng = np.random.default_rng(20290413)
    j,d,dt,shift = line(divisions)
    cov = np.loadtxt(HERE.parent/'orbit/joint.csv',delimiter=',')
    obs = [0,3]
    gain = cov[1:3,obs]@np.linalg.inv(cov[np.ix_(obs,obs)]+np.diag([400.,100.]))
    A,B,shear,asym,bend,dx,dy = SHAPES[shape]
    counts,errors,later = [],[],[]
    failed = 0
    for lam in GRID:
        z = (j+lam*d+dy)/B
        length = A*np.sqrt(np.maximum(0.,1.-z*z))*(1+asym*z)
        good = 2*length/SPEED >= 20.
        n = good.sum()
        counts.append(n)
        if n<5:
            failed += N
            continue
        mid = lam*dt+(shear*z+bend*z*z-dx)/SPEED
        true = mid[good,None]+length[good,None]/SPEED*np.array([-1.,1.])
        times = true + noise*rng.normal(size=(N,n,2)) + clock*rng.normal(size=(N,n,1))
        estimates,valid = infer(j[good],times)
        failed += (~valid).sum()
        errors.append(estimates[valid]-lam*shift[obs])
        later.append(lam*shift[1:3]-estimates[valid]@gain.T)
    print(len(j),'cameras',shape,'contact noise',noise,'chords',min(counts),max(counts),
          'rejected',failed,'of',len(GRID)*N)
    if not errors:
        assert failed==len(GRID)*N
        return failed,None
    err = np.vstack(errors)
    assert len(err)+failed==len(GRID)*N
    rms = np.sqrt((err*err).mean(axis=0))
    print('  signed and time error (m, ms) bias',err.mean(axis=0).round(3),'RMS',rms.round(3),
          '95th abs',np.quantile(abs(err),.95,axis=0).round(3))
    print('  later shifts, RMS within linear family only (m)',
          np.sqrt((np.vstack(later)**2).mean(axis=0)).round(3))
    return failed,rms


if __name__=='__main__':
    failed,clean = test(6,'ellipse',0.,0.)
    assert not failed and max(clean)<.02
    failed,_ = test(0,'disk')
    assert failed==len(GRID)*N
    for shape in SHAPES:
        failed,rms = test(6,shape)
        assert failed==0
        if shape=='displaced':
            assert rms[0]>20 and rms[1]>10
        else:
            assert rms[0]<20 and rms[1]<10
    failed,_ = test(6,'ellipse',5.)
    assert 0<failed<.02*len(GRID)*N
