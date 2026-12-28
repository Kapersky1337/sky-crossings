"""Direct Horizons site queries. Use --fetch only when deliberately refreshing."""
from solve import *
from probe import fetch
import sys,time
def run():
    for j,case in enumerate(cases):
        lon,lat,h,rows=solve(case)
        # Three reception times per event for interpolating the asteroid's local track.
        times=[str(("%.5f"% (row['sec']+dt))) for row in rows for dt in [-.15,0,.15]]
        jd=[format(JD+float(t)/86400.,'.10f') for t in times]
        loc=f'{lon:.8f},{lat:.8f},{h:.6f}'
        p=base/f'input/site{j}.txt'
        if '--fetch' in sys.argv:
            text=fetch(COMMAND='99942;',EPHEM_TYPE='OBSERVER',CENTER='coord@399',COORD_TYPE='GEODETIC',SITE_COORD=loc,TLIST=' '.join(jd),TLIST_TYPE='JD',TIME_TYPE='UT',REF_SYSTEM='ICRF',QUANTITIES='1,2,9,20,36,37,38',CSV_FORMAT='YES',ANG_FORMAT='DEG',TIME_DIGITS='FRACSEC',EXTRA_PREC='YES')
            with p.open('wb') as f:f.write(text.encode())
            time.sleep(.6)
        points=read_horizons(p)
        print(case,loc)
        for i,row in enumerate(rows):
            batch=points[i*3:i*3+3]
            s=source(row['hip'])
            miss=np.cross(batch[:,3,None]*AU*direction(*batch[:,:2].T*RAD),s)
            v=(miss[2]-miss[0])/.30
            delta=-np.dot(miss[1],v)/np.dot(v,v)
            print(row['hip'],row['time'],round(row['miss_m']),round(norm(miss[1])*1000),round(norm(miss[1]+v*delta)*1000),round(delta,5),np.round(batch[1,[2,4,5]],3))
if __name__=='__main__':run()
