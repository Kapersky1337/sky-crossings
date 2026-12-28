"""Independent conditional check. All data for numerical replay beside this file."""
import csv
from datetime import timedelta
from pathlib import Path

import erfa
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from scipy.linalg import null_space
from scipy.optimize import linprog

HOME = Path(__file__).resolve().parent
JD = 2462239.5  # 2029-04-13, midnight
C = 299792.458  # km/s
AU = 149597870.7  # km
K = np.pi / (180 * 3600)
TT_UTC = 69.184
OMEGA = np.array([0., 0., 7.292115e-5])
LON,LAT = 7.26292,50.08365  # frozen test coordinate, not an observing destination
SEEDS = {'53273': '20:27:17', '39659': '21:41:55', '30827': '22:13:52'}


def read(name):
    with (HOME/name).open() as stream:
        return list(csv.DictReader(stream))


def clock(text):
    return sum(float(part)*60**(2-i) for i,part in enumerate(text.split(':')))


def tdb(utc):
    return utc + TT_UTC + erfa.dtdb(JD, (utc+TT_UTC)/86400, 0., 0., 0., 0.)


def states():
    v = np.loadtxt(HOME/'vectors.csv', delimiter=',', skiprows=1)
    times = np.arange(12*3600,24*3600+1,60.)
    assert abs((v[:,0]-JD)*86400 - times).max() < .00006
    return CubicHermiteSpline(times,v[:,1:4],v[:,4:7],extrapolate=False)


POS = states()
STARS = {r['hip']:r for r in read('stars.csv')}


def norm(q):
    return np.linalg.norm(q,axis=-1)


def unit(q):
    return q/norm(q)


def triad(a,d):
    # ICRF unit vector, east and north.
    u = np.array([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
    east = np.array([-np.sin(a),np.cos(a),0.])
    return u,east,np.cross(u,east)


def los(hip,year,earth_au,cat):
    row = STARS[hip]
    if cat == 'Gaia':
        keys = ('ra','dec','parallax','pmra','pmdec')
        epoch = 2016.
    else:
        assert cat == 'Hip2'
        keys = ('hip_ra','hip_dec','hip_plx','hip_pmra','hip_pmde')
        epoch = 1991.25
    ra,dec,plx,px,py = (float(row[k]) for k in keys)
    k,x,y = triad(*np.deg2rad([ra,dec]))
    return unit(k+K*.001*((year-epoch)*(px*x+py*y)-max(plx,0)*earth_au))


def height(field):
    nodes = [r for r in read('heights.csv') if r['field']==field]
    x,y,z = [np.array([float(r[k]) for r in nodes]) for k in ('lon','lat','metres')]
    assert x.min() <= LON <= x.max() and y.min() <= LAT <= y.max()
    weights = (1-abs(x-LON)/np.ptp(x))*(1-abs(y-LAT)/np.ptp(y))
    assert abs(weights.sum()-1)<1e-9
    return weights@z


def line(hip,h,cat='Gaia',ref=2.3,dut1=0.,pole=(0.,0.)):
    # TDB seconds at emission from the asteroid, UTC seconds at reception.
    a,d = np.deg2rad([LON,LAT])
    site = erfa.gd2gc(1,a,d,h)/1000
    up,east,north = triad(a,d)
    basis = np.array([east,north,up])
    te = tdb(clock(SEEDS[hip]))
    for _ in range(6):
        sun,earth = erfa.epv00(JD,te/86400)
        star = los(hip,2000+(JD-2451545+te/86400)/365.25,earth['p'],cat)
        n = unit(star+earth['v']*(AU/86400/C))
        p = POS(te)
        tr = te+norm(p)/C
        for _ in range(3):
            tt = tr-erfa.dtdb(JD,tr/86400,0.,0.,0.,0.)
            utc = tt-TT_UTC
            rot = erfa.c2t06a(JD,tt/86400,JD,(utc+dut1)/86400,pole[0]*K,pole[1]*K)
            site_i = rot.T@site
            tr = te+norm(p-site_i)/C
        x = p-site_i
        v = POS(te,1)-rot.T@np.cross(OMEGA,site)
        tangent = unit(v-n*(n@v))
        cross = unit(np.cross(n,tangent))
        correction = (tangent@x)/(tangent@v)
        te -= correction
    assert abs(correction)<1.e-6
    # Signed projected miss is b - c @ q in metres for local displacement q.
    c = basis@rot@cross
    b = 1000*float(x@cross)
    phi = np.arcsin(up@rot@n)
    look = basis@rot@n
    # Optional first-order lateral atmospheric displacement only.
    shift = -ref*np.cos(phi)/np.sin(phi)**3*unit(look[:2])
    b -= c[:2]@shift
    dark = np.rad2deg(np.arcsin(up@rot@unit(-sun['p'])))
    return dict(hip=hip,c=c,b=b,alt=np.rad2deg(phi),sun=dark,utc=utc,
                speed=tangent@v,te=te,cross=cross,distance=norm(x))


def closure(rows):
    matrix = np.array([r['c'][:2] for r in rows])
    beta = np.array([r['b'] for r in rows])
    w = null_space(matrix.T).flatten()
    if w[0]<0:
        w = -w
    w /= abs(w).sum()
    assert np.max(abs(w@matrix))<1e-10
    return matrix,beta,w


def tide(t,v):
    p = POS(t)
    g = (398600.435507/norm(p)**3)*(3*np.outer(unit(p),unit(p))-np.eye(3))
    q = v.reshape(6,6)
    return np.vstack([q[3:],g@q[:3]]).ravel()


def ellipse(row):
    ra = 15*sum(float(s)/60**i for i,s in enumerate(row['ra_hms'].split()))
    dec = (-1 if '-' in row['dec_dms'] else 1)*sum(abs(float(s))/60**i
                                                    for i,s in enumerate(row['dec_dms'].split()))
    u,e,n = triad(*np.deg2rad([ra,dec]))
    th = np.deg2rad(float(row['theta_deg']))
    return u,np.cos(th)*e+np.sin(th)*n,np.cos(th)*n-np.sin(th)*e


def bound(rows,step_count=128,use_rate=False):
    # Unknown 6-vector is in km and 0.1 m/s at 20:27 TDB.
    seed = np.diag([1.,1.,1.,.0001,.0001,.0001])
    flow = solve_ivp(tide,[73620.,80200.],seed.ravel(),dense_output=True,
                     method='DOP853',rtol=1e-12,atol=1e-14)
    assert flow.success
    ell = read('ellipses.csv')
    assert len(ell)==109
    vec,maj,mnr = np.array([ellipse(r) for r in ell]).transpose(1,0,2)
    def col(field):
        return np.array([float(r[field]) for r in ell])
    dst = col('range_au')*AU
    ts = np.array([tdb(clock(r['utc'].split()[1]+':00')) for r in ell])-dst/C
    assert ts.min()>=73620 and ts.max()<=80200
    phi = flow.sol(ts).T.reshape(len(ts),6,6)
    p3 = phi[:,:3,:]
    def project(v):
        return np.einsum('ij,ijk->ik',v,p3)
    nx = project(maj)/(col('major_as')*dst*K)[:,None]
    ny = project(mnr)/(col('minor_as')*dst*K)[:,None]
    radial = project(vec)/col('range_3s_km')[:,None]
    # Velocity projection matches Horizons quantity 39 in held-out checks.
    rv = np.einsum('ij,ijk->ik',vec,phi[:,3:,:])/col('rate_3s_km_s')[:,None]
    angles = np.linspace(0,np.pi,step_count,endpoint=False)
    constraints = np.vstack([nx*np.cos(t)+ny*np.sin(t) for t in angles]+[radial])
    if use_rate:
        constraints = np.vstack([constraints,rv])
    matrix,beta,w = closure(rows)
    jac = np.array([r['cross']@flow.sol(r['te']).reshape(6,6)[:3] for r in rows])
    target = w@jac
    lhs = np.vstack([constraints,-constraints])
    out = linprog(-target,lhs,np.ones(len(lhs)),bounds=[(None,None)]*6,method='highs')
    assert out.success
    # A sum of signed multiples of the bounded rows certifies the upper bound.
    mult = -out.ineqlin.marginals
    assert abs(mult@lhs-target).max()<1e-9
    upper = 1000*abs(mult).sum()
    # Scale the LP solution into the true, curved ellipses. This supplies a
    # lower witness independent of polygon approximation and solver tolerances.
    q = out.x.copy()
    q /= 1.0000001*max(1.,norm(np.c_[nx@q,ny@q]).max(),abs(constraints@q).max())
    lower = 1000*target@q
    assert lower<=upper+.00001 and upper-lower<.3
    delta = 1000*jac@q
    move = np.linalg.lstsq(matrix,delta-(w@delta)*np.sign(w),rcond=None)[0]
    return lower,upper,abs(w@beta)+upper,norm(move)/1000


if __name__=='__main__':
    dsm,geoid = height('DSM'),height('EGM2008')
    h = dsm+geoid
    print('Vertical components and ellipsoidal height (m)',np.round([dsm,geoid,h],3))
    assert abs(h-426.24)<.02
    for cat in ('Hip2','Gaia'):
        for ref in (0.,2.3):
            rows = [line(k,h,cat=cat,ref=ref) for k in SEEDS]
            a,b,w = closure(rows)
            print(cat,'zenith path',ref,'nominal projected misses (m)',np.round(abs(b),2),
                  'best maximum (m)',round(abs(w@b),2))
    for r in rows:
        print(r['hip'],str(timedelta(seconds=float(r['utc']))),
              'altitude, solar altitude, km, km/s, central ms',
              np.round([r['alt'],r['sun'],r['distance'],r['speed'],340/r['speed']],3))
    assert abs(b).max()<4
    print('Envelope summary. Perturbation lower and upper (m), total upper (m), witness move (km)')
    for rate in [False,True]:
        result = bound(rows,use_rate=rate)
        print('Include range rates',rate,np.round(result,3))
        assert 109<result[1]<120
