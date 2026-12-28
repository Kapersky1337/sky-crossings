"""Test two published ephemerides and the transfer of first-star information."""
import csv
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
for folder in ['check','independent']:
    sys.path.insert(0,str(HERE.parent / folder))
import check as ray
import crossings as esa


def stations(path=HERE/'nodes.csv'):
    with path.open() as source:
        nodes = list(csv.DictReader(source))
    for k in sorted({int(n['step']) for n in nodes}):
        subset = [r for r in nodes if int(r['step'])==k]
        x,y = (float(subset[0][f]) for f in ['station_lon','station_lat'])
        h = 0.
        for field in ('DSM','EGM2008'):
            a,b,z = np.array([[float(n[f]) for f in ('lon','lat','metres')]
                               for n in subset if n['field']==field]).T
            w = (1-abs(a-x)/np.ptp(a))*(1-abs(b-y)/np.ptp(b))
            assert w.min()>-1e-9 and abs(w.sum()-1)<1.e-8
            h += z@w
        yield k,x,y,h


def nominal(lon,lat,h,cat='Gaia',ref=0.):
    old = ray.LON,ray.LAT
    try:
        ray.LON,ray.LAT = lon,lat
        rows = [ray.line(k,h,cat=cat,ref=ref) for k in ray.SEEDS]
        return np.array([r['b'] for r in rows]), np.array([r['utc'] for r in rows])
    finally:
        ray.LON,ray.LAT = old


def gain(joint,indices=(0,3),sigmas=(20.,10.)):
    # Misses in m then times in ms. Solve observation-space normal equations.
    R = np.diag(np.square(sigmas))
    K = np.linalg.solve(joint[np.ix_(indices,indices)] + R,joint[list(indices)]).T
    post = joint-K@joint[list(indices)]
    return K,np.sqrt(np.diag(post))


def table():
    state = esa.integrate(esa.solve())
    for k,x,y,h in stations():
        b,t = nominal(x,y,h)
        alt,u = esa.station(state,x,y,h)
        yield [k,x,y,h,*b,*alt,*((u-t)*1000)]


def predict(data):
    cov = np.loadtxt(HERE.parent/'orbit/joint.csv',delimiter=',')
    first = data[data[:,0]==0][0]
    residuals = np.r_[first[7:10]-first[4:7],first[10:]]
    print('ESA minus JPL, m and ms',residuals.round(2))
    for obs,sigma in [([0],[20]),([3],[10]),([0,3],[20,10]),([0,3],[50,20])]:
        K,rms = gain(cov,obs,sigma)
        forecast = K@residuals[obs]
        print('Measurements',obs,sigma,'RMS',rms.round(1),'transfer residuals',(residuals-forecast).round(1))
    print('weights',gain(cov)[0][1:3])
    for row in data:
        print(int(row[0]),round(row[3]),row[4:10].round().astype(int))


if __name__ == '__main__':
    data = np.array(list(table()))
    predict(data)
    with (HERE/'stations.csv').open('w',newline='') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow('step,longitude,latitude,height_m,j1_m,j2_m,j3_m,e1_m,e2_m,e3_m,dt1_ms,dt2_ms,dt3_ms'.split(','))
        writer.writerows(data)
