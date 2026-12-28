"""Two independent lines of sight to a Washington fireball. No packages required."""
from math import cos, sin, sqrt, atan2, degrees, radians, dist, hypot
import csv
from fetch import here,cases

A,B=6378.137,6356.75231414
BASE=(6392.137,6362.755)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def move(p,d,t):return tuple(x+t*y for x,y in zip(p,d))
def scale(a,t):return tuple(x*t for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))

def ecef(lat,lon,h):
    p,l=radians(lat),radians(lon)
    n=A/sqrt(1-(1-(B/A)**2)*sin(p)**2)
    return ((n+h)*cos(p)*cos(l),(n+h)*cos(p)*sin(l),(n*(B/A)**2+h)*sin(p))

def geo(point):
    x,y,z=point
    r=hypot(x,y)
    a=atan2(z,r*(B/A)**2)
    for _ in range(7):
        n=A/sqrt(1-(1-(B/A)**2)*sin(a)**2)
        h=r/cos(a)-n
        a=atan2(z,r*(1-(1-(B/A)**2)*n/(n+h)))
    return degrees(a),degrees(atan2(y,x)),h

def ray(obs,ell=BASE,dl=0):
    lat,lon,orbit_h,orbit_lon=obs[:4]
    sat=ecef(0,orbit_lon+dl,orbit_h)
    # A geodetic Earth coordinate defines a geocentric ray to the GLM ellipsoid.
    x,y,z=ecef(lat,lon,0)
    p=scale((x,y,z),1/hypot(x/ell[0],y/ell[0],z/ell[1]))
    return p,scale(sub(sat,p),1/dist(p,sat))

def nearest(line,other,segment=False):
    # Closest points, with the first line optionally restricted to its segment.
    p,u=line
    q,v=other
    w=sub(p,q)
    a,b,c,d,e=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    f=(b*e-c*d)/(a*c-b*b)
    if segment:f=min(1,max(0,f))
    g=(e+b*f)/c
    return move(p,u,f),move(q,v,g),f,g

start=ecef(47.412,-119.412,77.9)
end=ecef(47.850,-119.408,45.5)
track=(start,sub(end,start))
def path_gap(x):
    p,u=track
    f=min(1,max(0,dot(sub(x,p),u)/dot(u,u)))
    return dist(x,move(p,u,f)),f

def solve(obs,reference,ell=BASE,dl=(0,0)):
    rays=[ray(o,ell,a) for o,a in zip(obs,dl)]
    x,y,q1,q2=nearest(*rays)
    assert 0<q1<1000 and 0<q2<1000
    mid=move(x,sub(y,x),0.5)
    return (*geo(mid),dist(x,y),dist(mid,reference),*path_gap(mid),
            *(dist(*nearest(track,r,True)[:2]) for r in rays))

def read_groups():
    result={}
    with (here/'groups.csv').open() as f:
        for r in csv.DictReader(f):
            if int(r['group_qf'])!=0:continue
            result.setdefault((r['case'],int(r['sat'])),[]).append(
                tuple(float(r[k]) for k in ('lat','lon','orbit_h','orbit_lon','event_s','energy_fJ','flash_qf')))
    return result
def center(rows,power=1):
    weights=[r[5]**power for r in rows]
    return tuple(sum(r[i]*w for r,w in zip(rows,weights))/sum(weights) for i in range(5))
def save(filename,fields,rows):
    with (here/filename).open('w') as f:
        cw=csv.writer(f,lineterminator='\n')
        cw.writerow(fields.split(','))
        for r in rows:cw.writerow([round(x,7) if type(x)==float else x for x in r])

def replay():
    data=read_groups()
    controls=[]
    for ts,lt,ln,h in cases():
        tag=ts[:10].replace('-','')
        ref=ecef(lt,ln,h)
        both=[data.get((tag,g),[]) for g in (18,19)]
        info=[tag,lt,ln,h,*map(len,both)]
        if all(both):
            peaks=[max(rows,key=lambda r:r[5]) for rows in both]
            assert abs(peaks[0][4]-peaks[1][4])<.1
            val=solve(peaks,ref)
            controls.append(info+[peaks[0][4],peaks[1][4],*val[:5]])
        else:controls.append(info+['']*7)
        if tag=='20260814':
            target=both
            usg=ref
    save('controls.csv','date,cneos_lat,cneos_lon,cneos_h,n18,n19,dt18,dt19,lat,lon,h,ray_gap,usg_gap',controls)
    results=[]
    def trial(desc,rows,kind='energy',ell=BASE,dl=(0,0)):
        assert all(rows)
        if kind=='peak':obs=[max(block,key=lambda r:r[5]) for block in rows]
        else:obs=[center(block,int(kind=='energy')) for block in rows]
        result=solve(obs,usg,ell,dl)
        results.append([desc,*map(len,rows),*obs[0][:2],obs[0][4],*obs[1][:2],obs[1][4],*result])
        return result
    def window(lo,hi):
        return [[r for r in block if lo<=r[4]<hi] for block in target]
    main=window(.4,.8)
    first=window(-.33,.05)
    early=trial('precursor',first)
    nominal=trial('main',main)
    trial('brightest',target,'peak')
    trial('main_unweighted',main,'uniform')
    trial('precursor_unweighted',first,'uniform')
    trial('main_50ms',window(.50,.55))
    trial('main_drop_bad_parent',[[r for r in block if r[6]==0] for block in main])
    trial('main_old_ellipsoid',main,ell=(6394.140,6362.755))
    for offset in [-3,3]:
        trial('main_surface_'+str(offset),main,ell=(BASE[0]+offset,BASE[1]+offset))
    for a in [-.1,.1]:
        for b in [-.1,.1]:
            trial('main_orbit_'+str(a)+'_'+str(b),main,dl=(a,b))
    save('solutions.csv','selection,n18,n19,lat18,lon18,dt18,lat19,lon19,dt19,lat,lon,h,ray_gap,usg_gap,path_gap,path_fraction,ray18_to_path,ray19_to_path',results)
    # Synced 50 ms windows, with overlapping brightness required on both sides.
    series=[]
    for i in range(-20,20):
        w=window(i/20,(i+1)/20)
        if not all(w):continue
        c=[center(rows) for rows in w]
        series.append([i/20,(i+1)/20,*map(len,w),*(sum(r[5] for r in block) for block in w),*solve(c,usg)])
    save('frames.csv','time_lo,time_hi,n18,n19,energy18_fJ,energy19_fJ,lat,lon,h,ray_gap,usg_gap,path_gap,path_fraction,ray18_to_path,ray19_to_path',series)
    all_rays=[]
    for sat,block in zip((18,19),target):
        for row in block:
            a,b,frac,_=nearest(track,ray(row),True)
            all_rays.append([sat,row[4],row[5],int(row[6]),dist(a,b),frac])
    save('rays.csv','satellite,offset_s,energy_fJ,flash_qf,path_distance_km,path_fraction',all_rays)
    assert len(all_rays)==439 and round(min(r[4] for r in all_rays),2)==16.08
    for key,r in [('main',nominal),('precursor',early)]:
        print(key, 'lat, lon, altitude, ray separation, USG offset, path offset, fraction, ray 18 and 19 distances',*[round(v,4) for v in r])
    assert len(controls)==7 and sum(row[6]!='' for row in controls)==4
    assert round(nominal[2],1)==31.5 and round(nominal[5],1)==20.4
    assert round(early[2],1)==40.5 and round(early[5],1)==20.8
    assert len(target[0])==317 and len(target[1])==122

if __name__=='__main__': replay()
