"""Turn direct station ephemerides into a local ground-plane test."""
from solve import *
import json
names={53273:'HIP 53273',39659:'Mu¹ Cancri',30827:'48 Aurigae',49530:'14 Sextantis',23015:'Hassaleh',64962:'Gamma Hydrae',60965:'Algorab'}
v={int(r['hip']):float(r['mag']) for r in read_stars(base/'input/selection.csv')}
def evaluate(case,j):
    lon,lat,h,rows=solve(case)
    p=base/f'input/site{j}.txt'
    pts=read_horizons(p)
    coords=p.read_text().split('Center geodetic :')[1].split('{')[0]
    assert np.allclose([float(n) for n in coords.split(',')],[lon%360,lat,h],atol=2.e-6,rtol=0)
    axes=np.array([direction(lon*RAD+np.pi/2,0),direction(lon*RAD,lat*RAD+np.pi/2),direction(lon*RAD,lat*RAD)])
    for i,r in enumerate(rows):
        group=pts[i*3:i*3+3]
        s=source(r['hip'])
        rays=group[:,3,None]*AU*direction(*group[:,:2].T*RAD)
        # Signed cross-track displacement at closest angular approach.
        speed=(rays[2]-rays[0])/.30
        w=np.cross(s,speed)
        axis=w/norm(w)
        miss=dot(rays[1],axis)
        tr=rotation(r['sec'])
        gradient=axes@tr@axis
        sv=speed-dot(s,speed)*s
        dt=-dot(rays[1],sv)/dot(sv,sv)
        rel=group[1,3]*AU
        projected_3sigma=group[1,4:6]*RAD/3600*rel
        t_ref=r['sec']+dt
        diam=340
        chord_ms=2*np.sqrt(max(0,(diam/2)**2-(1000*miss)**2))/norm(sv)
        app=group[1,2]
        drop=100/(1+10**(.4*(v[r['hip']]-app)))
        r.update(name=names[r['hip']],v_mag=v[r['hip']],mag=float(app),
            direct_time=stamp(t_ref)[11:], direct_signed_m=float(miss*1000),
            east=float(gradient[0]),north=float(gradient[1]),up=float(gradient[2]),
            direct_kms=float(norm(sv)),chord_ms=float(chord_ms),dip_percent=float(drop),
            major_km=float(projected_3sigma[0]),minor_km=float(projected_3sigma[1]))
    return dict(case=case,lon=lon,lat=lat,height_km=h,events=rows)
def build():
    results=[evaluate(case,j) for j,case in enumerate(cases)]
    alt=[]
    for c in results:
        assert all(abs(r['direct_signed_m'])<100 and r['star_alt']>20 and r['sun_alt']<-9 for r in c['events'])
        for m in ['hip2','gaia','hyg']:
            for h in [0,c['height_km']]:
                x,y,z,rs=solve(c['case'],h,m)
                alt.append(dict(case=c['case'],catalog=m,ellipsoid_km=h,lon=x,lat=y,max_miss_m=max(r['miss_m'] for r in rs)))
    for filename,rr in [('sensitivity',alt),('events',[dict(case=c['case'],lon=c['lon'],lat=c['lat'],height_km=c['height_km'],**v) for c in results for v in c['events']])]:
        with (base/(filename+'.csv')).open('w') as fp:
            w=csv.DictWriter(fp,fieldnames=rr[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(rr)
    (base/'study.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':build()
