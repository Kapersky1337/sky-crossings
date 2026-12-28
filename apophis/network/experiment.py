"""Cross-model forecast and exact interval checks, no field measurements."""
import json
import numpy as np
from test_line import HERE, esa, nominal, gain, stations


def intervals(j,e,r):
    # For each virtual site, intersect the three allowed parameter intervals.
    assert np.all(j>e)
    return np.c_[np.maximum(0,((j-r)/(j-e)).max(1)),np.minimum(1,((j+r)/(j-e)).min(1))]


def fraction(it):
    end = length = 0.
    for lo,hi in sorted(it.tolist()):
        if hi>lo:
            length += max(0,hi-max(end,lo))
            end = max(hi,end)
    return length


def radius(j,e):
    lo,hi = 0.,1000.
    for _ in range(44):
        r = (lo+hi)/2
        if fraction(intervals(j,e,r))>=1-1.e-12:
            hi = r
        else:
            lo = r
    return hi


def compute():
    cov = np.loadtxt(HERE.parent/'orbit/joint.csv',delimiter=',')
    data = np.loadtxt(HERE/'stations.csv',delimiter=',',skiprows=1)
    K,rms = gain(cov)
    selected = data[(data[:,0]>=0)&(data[:,0]<=6)]
    assert np.array_equal(selected[:,0],np.arange(7))
    j,e = selected[:,4:7],selected[:,7:10]
    delta = np.column_stack((e-j,selected[:,10:]))
    transfer = delta - delta[:,[0,3]]@K.T
    print('Absolute transfer residuals, later stars, metres',abs(transfer[:,1:3]).round(3))
    assert abs(transfer[:,1:3]).max()<1.2
    scenarios = []
    state = esa.integrate(esa.solve())
    for cat in ['Gaia','Hip2']:
        for ref in [0.,2.3]:
            J,E,times = [],[],[]
            for step,x,y,h in stations():
                if not 0<=step<=6:
                    continue
                vac,_ = nominal(x,y,h,cat)
                b,_ = nominal(x,y,h,cat,ref)
                alt,u = esa.station(state,x,y,h,gaia=(cat=='Gaia'))
                times.append(u)
                J.append(b)
                E.append(alt+(b-vac))
            J,E = np.array(J),np.array(E)
            if cat=='Gaia' and not ref:
                assert np.max(abs(J-j))<.02 and np.max(abs(E-e))<.02
            spans = [fraction(intervals(J,E,r)) for r in [125,150,170]]
            scenarios.append([cat,ref,radius(J,E),*spans])
            # Keep JPL Gaia vacuum unchanged and change only the cross-check.
            d = np.r_[E[-1]-j[-1],(times[-1]-nominal(*selected[-1,1:4])[1])*1000]
            resid = d-K@d[[0,3]]
            print(cat,ref,'network',np.round(scenarios[-1][2:],5),
                  'transfer with changed catalogue or refraction (m)',resid[1:3].round(2))
    needed = radius(j,e)
    endpoints = intervals(j,e,170.)
    assert 152<needed<154 and fraction(endpoints)>1-1e-10
    assert fraction(intervals(j,e,150)) < .999
    # Each camera is needed for full coverage on this particular grid.
    assert all(fraction(np.delete(endpoints,i,0))<.999 for i in range(7))
    print('RMS after first shadow',rms[:3].round(2))
    print('Interpolation for each site',endpoints.round(4))
    print('Limiting radius',needed)
    print('Bound with +/-20 m and +/-10 ms error at last site',
          abs(transfer[-1,1:3])+abs(K[1:3])@np.array([20,10]))
    info = dict(jpl=j.tolist(),esa=e.tolist(),timing=selected[:,10:].tolist(),
                joint=cov.tolist(),intervals=endpoints.tolist(),scenarios=scenarios)
    return json.dumps(info,indent=2,allow_nan=False)+'\n'


if __name__=='__main__':
    (HERE/'lab.json').write_text(compute())
