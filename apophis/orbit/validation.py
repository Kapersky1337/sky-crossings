"""Offline validation of JPL projections, nonlinear ray changes and forecast bounds."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import linprog

from local import HERE, MU, SEED, T0, UPPER, estimate, fit, predict, quad, ray, site, transition

OBS = [0,3]  # signed first-axis centre in m and first midpoint offset in ms
NOISE = np.diag([20.**2,10.**2])


def forecast(joint):
    gain = joint[:,OBS]@np.linalg.inv(joint[np.ix_(OBS,OBS)] + NOISE)
    residual = joint - gain@joint[OBS]
    return gain, np.sqrt(np.diag(residual))


def check_observer(cov):
    rows = ray.read('ellipses.csv')
    assert len(rows)==109
    u,maj,mnr = np.array([ray.ellipse(r) for r in rows]).transpose(1,0,2)

    def col(field):
        return np.array([float(r[field]) for r in rows])

    dst = col('range_au')*ray.AU
    ts = np.array([ray.tdb(ray.clock(r['utc'].split()[1]+':00')) for r in rows])-dst/ray.C
    P = transition(ts)
    expected = np.array([col('major_as')*dst*ray.K, col('minor_as')*dst*ray.K,
                         col('range_3s_km'), col('rate_3s_km_s')])/3
    rate = np.einsum('ij,ijk->ik',u,P[:,3:,:])
    arr = np.einsum('aij,ijk->aik',np.array([maj,mnr,u]),P[:,:3,:])
    pred = predict(np.concatenate((arr,rate[None,:,:]),axis=0),cov)
    rel = abs(pred/expected-1).max(axis=1)
    corr = np.einsum('ij,jk,ik->i',arr[0],cov,arr[1])/(expected[0]*expected[1])
    print('Max relative errors for observer major, minor, radial position and velocity',rel)
    print('Max absolute correlation along reported ellipse axes',abs(corr).max())
    assert max(rel[:3]) < .00012 and rel[3] < .0015 and max(abs(corr)) < .00006
    # Test the alternative that the product uses the moving-ray range derivative.
    du = np.gradient(u,60.,axis=0,edge_order=2)
    alt = rate + np.einsum('ij,ijk->ik',du,P[:,:3,:])
    ratios = predict(alt,cov)/expected[3]
    print('Moving-ray derivative divided by reported radial-velocity sigma',min(ratios),max(ratios))
    assert min(ratios)>1.4 and max(ratios)>12


def nonlinear(cov, J):
    """Six sample perturbations through the nonlinear differential attraction of Earth."""
    rows,_,b,_ = site()
    eta = np.r_[b, [1000*r['utc'] for r in rows]]
    eig,vec = np.linalg.eigh(cov)
    nominal = ray.POS

    def change(t,z):
        p = nominal(t)
        q = p+z[:3]
        return np.r_[z[3:],MU*(p/ray.norm(p)**3-q/ray.norm(q)**3)]

    differences = []
    for k in [-1,-2,-3]:
        for sign in [1.,-1.]:
            z = sign*3*vec[:,k]*np.sqrt(eig[k])
            states = [solve_ivp(change,[T0,target],SEED@z,rtol=1e-11,atol=1e-14,
                                method='DOP853',dense_output=True) for target in [73000.,81000.]]
            assert all(s.success for s in states)

            def displaced(t,d=0):
                assert 73000 <= t <= 81000
                return nominal(t,d) + states[int(t>T0)].sol(t)[3*d:3*d+3]

            try:
                ray.POS = displaced
                m,_,bm,_ = site()
            finally:
                ray.POS = nominal
            diff = np.r_[bm, [1000*r['utc'] for r in m]]-eta
            differences.append(diff-J@z)
    err = np.abs(differences).max(axis=0)
    print('Nonlinear discrepancy in m and ms',err)
    assert max(err[:3])<.015 and max(err[3:])<.020


def refits(t,X,sig,J,standard):
    cases = [
        (t%60==0, [0,1,2]),
        (t<73500, [0,1,2]),
        (t>80400, [0,1,2]),
        ((t>=73620)&(t<=80100)&(t%120==0), [0,2,3]),
        (t%300==0, [0,1,2]),
    ]
    for select,frames in cases:
        c = fit(X[select][:,frames],sig[select][:,frames])
        _,s = forecast(J@c@J.T)
        print('Training epochs, max scale extrapolation error, conditional RMS m',
              select.sum(),np.max(abs(predict(X,c)/sig-1)),s[1:3])
        assert max(abs(standard[1:3]-s[1:3]))<.01


def upper_variance(X,sig,t,target,eps):
    """Numerical dual certificate over a superset of compatible covariances."""
    H = (X/sig[...,None]).reshape(-1,6)
    D = quad(H)
    o = quad(target)
    u = np.full(len(D),(1+eps)**2)
    l = np.full(len(D),(1-eps)**2)
    res = linprog(-o/1e5,np.vstack([D,-D]),np.r_[u,-l],bounds=[(None,None)]*21,method='highs')
    assert res.success
    hi,lo = np.split(-res.ineqlin.marginals*1e5,2)
    mu = hi-lo
    # The constant-epoch XYZ limits and Cauchy-Schwarz bound all 21 entries of
    # any physical covariance, even when the dual reconstruction is imperfect.
    at0 = sig[np.flatnonzero(t==T0)[0],0].reshape(-1)/np.diag(SEED)*(1+eps)
    box = quad(at0)
    box[UPPER[0]!=UPPER[1]] *= 2
    slack = abs(o-mu@D)@box
    assert slack < .01
    return np.maximum(mu,0)@u + np.minimum(mu,0)@l + slack


def validate():
    t,pv,sig,X,cov,J,joint,_,_,w = estimate()
    for name,data in [('joint',joint),('covariance',joint[:3,:3])]:
        stored = np.loadtxt(HERE/(name+'.csv'),delimiter=',')
        np.testing.assert_allclose(data,stored,rtol=2e-5,atol=.01)
    gap = 1000*ray.norm(ray.POS(t)-pv[:,:3]).max()
    rel = abs(predict(X,cov)/sig-1)
    print('Nominal difference between archived JPL tables, m',gap)
    print('Max relative sigma errors for XYZ, ACN, RTN, POS',rel.max(axis=(0,2,3)))
    assert gap < 3.3 and rel.max()<.0001
    check_observer(cov)
    nonlinear(cov,J)
    for i,noise,expected in [(0,400.,[28.49,42.54]),(3,100.,[371.91,335.41])]:
        one = joint - np.outer(joint[:,i],joint[i,:])/(joint[i,i]+noise)
        scales = np.sqrt(np.diag(one))[1:3]
        print('Single input',i,'later RMS in m',scales)
        assert np.allclose(scales,expected,atol=.01)
    gain,s = forecast(joint)
    print('Gain rows for events 2 and 3',gain[1:3])
    print('Forecast RMS in m or ms',s)
    assert np.allclose(s[1:3],[18.308,18.259],atol=.005)
    refits(t,X,sig,J,s)
    residual = J - gain@J[OBS]
    for eps in [.0001,.001,.01]:
        second,third = [np.sqrt(upper_variance(X,sig,t,residual[i],eps)
                                + gain[i]@NOISE@gain[i]) for i in (1,2)]
        closure = np.sqrt(upper_variance(X,sig,t,w@J[:3],eps))
        print('Scale tolerance, forecast upper checks and closure scale cap, m',
              eps,second,third,closure)
        assert second<24 and third<30 and closure<7.3
        if eps==.001:
            assert second<19 and third<20 and closure<7.2
    print('PASS | Local covariance reconstruction and forecast checks')


if __name__=='__main__':
    validate()
