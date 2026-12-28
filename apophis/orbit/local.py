"""Reconstruct a local orbit covariance from projected Horizons sigmas."""
import csv
import os
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(os.environ.get('APOPHIS_CHECK', HERE.parent / 'check')))
import check as ray

I = np.eye(3)
T0 = 21*3600 + 20*60  # 21:20 TDB on 13 April 2029
SCALE = 1.e-4  # velocity unit in km/s, position unit is km
MU = 398600.435507  # Earth's gravitational parameter, km^3/s^2
SEED = np.diag([1., 1., 1., SCALE, SCALE, SCALE])
UPPER = np.triu_indices(6)


def observed():
    raw = (HERE/'jpl.txt').read_text()
    assert 'JPL#220' in raw and '2xarp' in raw
    block = raw.split('$$SOE')[1].split('$$EOE')[0]
    r = list(csv.reader(block.strip().splitlines()))
    t = np.arange(19*3600, 23*3600 + 15*60 + 1, 60.)
    assert np.max(abs(t - (np.array([float(x[0]) for x in r])-ray.JD)*86400)) < .00006
    pv = np.array([x[2:8] for x in r], float)
    sig = np.array([x[8:32] for x in r], float).reshape(len(t), 4, 2, 3)
    assert (sig>0).all()
    return t, pv, sig


def chart(p, v):
    """XYZ, ACN, RTN and POS axes in JPL output order."""
    a, r = ray.unit(v), ray.unit(p)
    n, e = ray.unit(np.cross(p,v)), ray.unit(np.cross(I[2],p))
    return np.array([I, [a,np.cross(n,a),n], [r,np.cross(n,r),n], [e,np.cross(r,e),r]])


def dynamics(t, z):
    p = ray.POS(t)
    g = (MU / ray.norm(p)**3) * (3*np.outer(ray.unit(p),ray.unit(p)) - I)
    m = z.reshape(6,6)
    return np.vstack([m[3:], g@m[:3]]).ravel()


def transition(t):
    grid = np.empty((len(t),6,6))
    grid[t==T0] = SEED
    for k in (t<T0, t>T0):
        times = t[k]
        if not times.size:
            continue
        target = (min if times[0]<T0 else max)(times)
        sol = solve_ivp(dynamics, [T0,target], SEED.ravel(), method='DOP853',
                        rtol=1e-12, atol=1e-14, dense_output=True)
        assert sol.success
        grid[k] = sol.sol(times).T.reshape((-1,6,6))
    return grid


def design(t,pv):
    axes = np.array([chart(s[:3],s[3:]) for s in pv])
    return np.einsum('tajk,tbki->tabji',axes,transition(t).reshape(len(t),2,3,6))


def predict(X, cov):
    var = np.einsum('...i,ij,...j->...', X, cov, X)
    assert np.all(var>0)
    return np.sqrt(var)


def quad(h):
    """Coefficients for unique covariance entries, off-diagonal unknowns doubled."""
    i, j = UPPER
    return h[...,i]*h[...,j]


def fit(X, sig):
    H = (X/sig[...,None]).reshape((-1,6))
    matrix = quad(H)
    # First find the unconstrained solution using 21 independent entries.
    par, _, rank, _ = np.linalg.lstsq(matrix,np.ones(len(H)),rcond=None)
    assert rank == 21
    B = np.zeros((6,6))
    B[UPPER] = par
    val, vec = np.linalg.eigh((B+B.T)*.5)
    pos = vec*np.sqrt(np.clip(val,1e-10,None))
    # Refit with a factor so that every implied variance is nonnegative.
    matrix[:,UPPER[0]!=UPPER[1]] *= 2
    q, r = np.linalg.qr(matrix,mode='reduced')
    b = q.T@np.ones(len(H))

    def objective(z):
        z = z.reshape(6,6)
        return r@(z@z.T)[UPPER] - b

    out = least_squares(objective, pos.flatten(), xtol=1e-13, ftol=1e-13,
                        gtol=1e-11, max_nfev=1500)
    assert out.success
    g = out.x.reshape(6,6)
    return g@g.T


def site():
    h = ray.height('DSM') + ray.height('EGM2008')
    rows = [ray.line(k,h,cat='Gaia',ref=2.3) for k in ray.SEEDS]
    return rows, *ray.closure(rows)


def direction(row):
    te = row['te']
    earth = ray.erfa.epv00(ray.JD,te/86400)[1]
    year = 2000 + (ray.JD-2451545+te/86400)/365.25
    star = ray.los(row['hip'],year,earth['p'],'Gaia')
    return ray.unit(star + earth['v']*(ray.AU/86400/ray.C))


def project(rows):
    P = transition(np.array([r['te'] for r in rows]))[:,:3,:]
    across = np.array([r['cross'] for r in rows])
    along = np.cross(across,np.array([direction(r) for r in rows]))
    speed = np.array([r['speed'] for r in rows])
    # A positive along-track displacement brings a crossing forward in time.
    cross_t = np.einsum('ij,ijk->ik',across,P)
    time_t = -np.einsum('ij,ijk->ik',along,P)/speed[:,None]
    return 1000*np.vstack([cross_t,time_t])  # metres and milliseconds


def estimate():
    t,pv,sig = observed()
    X = design(t,pv)
    train = (t>=73000)&(t<=81100)&(t%180==0)
    assert train.sum()==45
    cov = fit(X[train,:3],sig[train,:3])
    rows,A,b,w = site()
    J = project(rows)
    joint = J@cov@J.T
    return t,pv,sig,X,cov,J,joint,A,b,w


if __name__ == '__main__':
    *_,joint,A,b,w = estimate()
    for name,data in [('joint',joint), ('covariance',joint[:3,:3])]:
        np.savetxt(HERE/(name+'.csv'),data,fmt='%.12g',delimiter=',')
    s = np.sqrt(np.diag(joint))
    print('Cross-track m and timing ms',s)
    print('Correlations',joint/np.outer(s,s))
    W = joint[:3,:3]
    move = np.linalg.pinv(A)@(np.eye(3)-np.outer(np.sign(w),w))
    print('Signed closure, nominal and sigma in m',w@b,np.sqrt(w@W@w))
    print('Optimum movement ellipse, 1 sigma in m',np.sqrt(np.linalg.eigvalsh(move@W@move.T)))
