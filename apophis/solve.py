"""Two and three target occultation geometry, with finite observer distance."""
from catalogs import *
from scipy.optimize import least_squares,minimize
from functools import lru_cache
cases={
    'Germany':(7.2775,50.0785,.429,[(53273,73637),(39659,78115),(30827,80032)]),
    'North Atlantic':(-5.2165,59.542,.056,[(49530,75445),(39659,78286),(23015,82286)]),
    'Western Australia':(126.255,-26.202,.444,[(64962,51114),(60965,63263)]),
}
@lru_cache(None)
def source(hip,method='hip2'):
    if method=='hyg':
        r=next(r for r in read_stars(base/'input/selection.csv') if int(r['hip'])==hip)
        return star(r)
    if method=='hip2':return propagate(hip)
    r=hip2()[hip]
    with (base/'input/gaia.csv').open() as f:
        choices=[v for v in csv.DictReader(f) if abs(float(v['ra'])-float(r['RArad']))<.003 and v['pmra']]
    if not choices:return propagate(hip)
    g=min(choices,key=lambda v:float(v['phot_g_mean_mag']))
    ra,de=np.array([float(g[k]) for k in ['ra','dec']])*RAD
    axes=np.array([direction(ra+np.pi/2,0),direction(ra,de+np.pi/2)])
    pm=np.array([float(g[k]) for k in ['pmra','pmdec']])
    y=(JD+.88-2451545)/365.25-16
    vec=direction(ra,de)+RAD/3600000*(y*pm@axes-float(g['parallax'])*earth(75000))
    return vec/norm(vec)
def observer(lon,lat,h):
    up=direction(lon*RAD,lat*RAD)
    return (R**2/norm(up*R)+h)*up
def beam(t,s,lon,lat,h,dut=0):
    p=observer(lon,lat,h)
    g=geo(t)
    vel=velocity(t)
    t0=t
    for _ in range(3):
        site=mul(np.swapaxes(rotation(t0+dut),-2,-1),p)
        x=g-site-vel*(t0-t)[...,None]
        t0=t+(norm(x)-norm(g))/C
    return np.cross(x,s),t0,x
def solve(case,height=None,method='hip2',dut=0):
    lon,lat,h,events=cases[case]
    if height is not None:h=height
    s=np.array([source(hip,method) for hip,_ in events])
    t=np.array([tick for _,tick in events])
    def pos(v):
        return lon+v[0]/(111*np.cos(lat*RAD)),lat+v[1]/111
    def offsets(v):return beam(t+v[2:],s,*pos(v),h,dut)[0]
    res=least_squares(lambda v:offsets(v).ravel(),np.zeros(len(s)+2),diff_step=1.e-4,ftol=1e-11)
    def con(v):return v[-1]-norm(offsets(v[:-1]))
    seed=np.r_[res.x,norm(offsets(res.x)).max()]
    if len(s)>2 and seed[-1]>.0001:
        opt=minimize(lambda v:v[-1],seed,method='SLSQP',constraints=[{'type':'ineq','fun':con}],options={'ftol':1e-9,'eps':1e-6,'maxiter':150})
        if min(con(opt.x))>-1.e-5 and opt.x[-1]<=seed[-1]:seed=opt.x
    v=seed[:-1]
    lon0,lat0=pos(v)
    t=t+v[2:]
    diff,t0,x=beam(t,s,lon0,lat0,h,dut)
    speed=norm(beam(t+.1,s,lon0,lat0,h,dut)[0]-beam(t-.1,s,lon0,lat0,h,dut)[0])/.2
    a=direction(lon0*RAD,lat0*RAD)
    up=mul(np.swapaxes(rotation(t0+dut),-2,-1),a)
    results=[]
    for j,(hip,_) in enumerate(events):
        results.append(dict(hip=hip,time=stamp(t0[j])[11:],sec=float(t0[j]),miss_m=float(norm(diff[j])*1000),
             star_alt=float(np.arcsin(dot(up[j],s[j]))/RAD),sun_alt=float(np.arcsin(dot(up[j],sun(t0[j])))/RAD),
             distance=float(norm(x[j])),projected_kms=float(speed[j]),central_ms=float(340/speed[j])))
    return float(lon0),float(lat0),float(h),results
if __name__=='__main__':
    for case in cases:
        for method in ['hyg','hip2','gaia']:
            for height in [0,None]:
                lon,lat,h,rs=solve(case,height,method)
                print(case,method,round(lon,6),round(lat,6),h,[(r['time'],round(r['miss_m'],2),round(r['central_ms'],1)) for r in rs])
