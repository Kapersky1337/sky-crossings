"""Exploratory preselection only. Compare candidates using solve.py."""
from paths import *
from shapely import LineString,STRtree,Point
import sys
if len(sys.argv)!=2:raise SystemExit('Pass a path to hygdata_v41.csv')
data=read_stars(Path(sys.argv[1]))
paths=[]
def name(row):
    return row['proper'] or row['bf'] or 'HIP '+row['hip']
targets=find(data)
print(len(targets),'candidates')
for i,a,b in targets:
    r=data[i]
    s=star(r)
    t0=np.arange(a,b+1,4.)
    t,lon,lat,h,z,d,span=project(t0,s)
    valid=(h>=10)&(z<=-8)&(d>0)&(np.abs(lon)<179.9)
    if valid.sum()<3:continue
    for sl in np.ma.clump_unmasked(np.ma.array(t,mask=~valid)):
        if sl.stop-sl.start<2:continue
        line=LineString(np.c_[lon[sl],lat[sl]])
        if line.bounds[2]-line.bounds[0]>180:continue
        paths.append((r,line,t0[sl],s))
print(len(paths),'dark')
from scipy.optimize import root
out=[]
tri=[]
search=STRtree([t[1] for t in paths])
for i,(r,line,ta,s) in enumerate(paths):
    for j in search.query(line,predicate="intersects"):
        if j>=i:continue
        rr,ll,tb,ss=paths[j]
        if not line.intersects(ll):continue
        p=line.intersection(ll)
        if p.geom_type!='Point':continue
        def pred(t):return np.array(project(t[0],s)[1:3])-np.array(project(t[1],ss)[1:3])
        sol=root(pred,[ta[round(line.project(p,normalized=True)*(len(ta)-1))],tb[round(ll.project(p,normalized=True)*(len(tb)-1))]])
        if not sol.success or norm(sol.fun)>1e-4:continue
        x=project(sol.x[0],s)
        y=project(sol.x[1],ss)
        from scipy.optimize import minimize_scalar
        pt=Point(x[1],x[2])
        best=[]
        for k in search.query(pt.buffer(0.1)):
            if k in [i,j]:continue
            row,track,tc,sv=paths[k]
            if track.distance(pt)>.09:continue
            def dist(t):
                xx=project(t,sv)
                return np.hypot((xx[1]-x[1])*np.cos(x[2]*RAD),xx[2]-x[2])*111.2*np.sin(xx[3]*RAD)
            t=minimize_scalar(dist,bounds=(tc[0],tc[-1]),method="bounded",options={"xatol":1e-8})
            best.append((round(t.fun,3),name(row),row['mag']))
        if best:tri.append((min(best),name(r),name(rr),round(x[1],4),round(x[2],4)))
        out.append((max(float(r['mag']),float(rr['mag'])),[name(r),r['mag'],name(rr),rr['mag'],round(float(p.x),3),round(float(p.y),3),stamp(x[0])[11:],stamp(y[0])[11:],round(float(x[3])),round(float(y[3])),round(float(max(x[4],y[4]))) ]))
print('Intersections screened',len(out))
for x in sorted(tri)[:18]:print('Third track',x)
for m,r in sorted(out)[:20]:print(*r)
