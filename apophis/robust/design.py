"""Terrain-sampled line covering both model endpoints and a 1-D sensitivity family."""
from pathlib import Path
import json
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
for d in ['shape','network']:
    sys.path.insert(0,str(HERE.parent/d))
from geometry import load, radii
from test_line import esa, nominal, stations


def calculate():
    state=esa.integrate(esa.solve())
    data=[]
    for step,lon,lat,h in stations(HERE/'aligned.csv'):
        row=[step,lon,lat,h]
        for cat in ['Gaia','Hip2']:
            a,_=nominal(lon,lat,h,cat)
            b,_=esa.station(state,lon,lat,h,gaia=(cat=='Gaia'))
            r,_=nominal(lon,lat,h,cat,2.3)
            row.extend([*a,*b,*r,*(b+(r-a))])
        data.append(row)
    return np.array(data)


def limits(arr,radius):
    # N x 4 (stellar catalogue/atmosphere) x 2 (orbit endpoints) x 3 (stars)
    x=arr[:,4:].reshape((-1,4,2,3))
    j,e=x[:,:,0],x[:,:,1]
    assert (j>e).all()
    lo=((j-radius)/(j-e)).max(axis=(1,2))
    hi=((j+radius)/(j-e)).min(axis=(1,2))
    return np.c_[lo,hi]


def cover(intervals):
    # Furthest extension among all intervals containing the uncovered boundary.
    stop=0.
    result=[]
    while stop<1:
        index=int(np.argmax(np.where(intervals[:,0]<=stop,intervals[:,1],-np.inf)))
        if intervals[index,0]>stop or intervals[index,1]<=stop:
            return []
        result.append(index)
        stop=intervals[index,1]
    return result


def solve(data,count):
    lo,hi=0.,2000.
    for _ in range(45):
        mid=(lo+hi)/2
        ids=cover(limits(data,mid))
        if ids and len(ids)<=count:
            hi=mid
        else:
            lo=mid
    ids=cover(limits(data,hi))
    return hi,ids


def verify(data,ids):
    # Second method. Look for each possible switch in the minimum-of-maxima.
    a=data[ids,4:].reshape((len(ids),4,2,3))
    j=a[:,:,0].reshape(len(ids),-1)
    e=a[:,:,1].reshape(len(ids),-1)
    slopes=(e-j).ravel()
    y=j.ravel()
    # The first failing point between sites is where opposing affine offsets meet.
    s=-(y[:,None]+y[None,:])/(slopes[:,None]+slopes[None,:])
    params=np.r_[0.,s[(s>=0)&(s<=1)],1.]
    worst=0.
    for block in np.array_split(params,1+len(params)//1000):
        vals=abs(j[None,:,:]+block[:,None,None]*(e-j)[None,:,:])
        worst=max(worst,float(vals.max(2).min(1).max()))
    return worst


def evaluate(data):
    inner,outer=radii(*load())
    assert 124.15<inner<124.16 and 225.55<outer<225.56
    assert len(data)==151
    output={}
    for n in range(5,21):
        r,ids=solve(data,n)
        value=verify(data,ids)
        assert abs(r-value)<1.e-6
        layout=data[ids,0].astype(int).tolist()
        print(n,round(r,3),round(inner-r,3),layout)
        output[n]=dict(miss=r,grid_indices=layout)
    return output


if __name__=='__main__':
    fname=HERE/'geometries.csv'
    if '--refresh' in sys.argv:
        a=calculate()
        np.savetxt(fname,a,delimiter=',',fmt='%.12g')
    else:
        a=np.loadtxt(fname,delimiter=',')
    if '--refresh' not in sys.argv:
        assert np.allclose(a,calculate(),rtol=0,atol=.025)
    result=evaluate(a)
    assert result[6]['miss']>124.16 and result[7]['miss']<110.53
    assert result[12]['miss']+55>124.16 and result[13]['miss']+55<124.15
    if '--refresh' not in sys.argv:
        stored=json.loads((HERE/'layouts.json').read_text())
        for n,entry in result.items():
            assert abs(entry['miss']-stored[str(n)]['miss'])<.0001
            assert abs(verify(a,stored[str(n)]['grid_indices'])-entry['miss'])<.0001
    if '--refresh' in sys.argv:
        (HERE/'layouts.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
