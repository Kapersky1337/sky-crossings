from paths import *
from probe import fetch
import json,sys
out=base/'input/sky.txt'
if '--fetch' in sys.argv:
    response=fetch(COMMAND='99942;',EPHEM_TYPE='OBSERVER',CENTER='coord@399',COORD_TYPE='GEODETIC',SITE_COORD='7.26421072,50.08285359,0.429',START_TIME='2029-04-13 20:15',STOP_TIME='2029-04-13 22:25',STEP_SIZE='1 m',REF_SYSTEM='ICRF',QUANTITIES='1,2,4,9',CSV_FORMAT='YES',ANG_FORMAT='DEG',TIME_DIGITS='FRACSEC',EXTRA_PREC='YES')
    out.write_text(response)
if '--stars' in sys.argv:
    data=read_stars(Path(sys.argv[sys.argv.index('--stars')+1]))
    stars=[]
    for r in data:
        ra,dec=np.array([float(r[k]) for k in ['rarad','decrad']])/RAD
        mag=float(r['mag'])
        if 75<ra<188 and -18<dec<48 and mag<6.1 and r['hip'] not in ['53273','39659','30827']:
            stars.append([round(ra,4),round(dec,4),mag])
    (base/'input/stars.json').write_text(json.dumps(stars,separators=(',',':'))+'\n')
table=out.read_text().split('$$SOE')[1].split('$$EOE')[0]
a=np.loadtxt(io.StringIO(table),delimiter=',',usecols=[3,4])
assert len(a)==131
(base/'sky.json').write_text(json.dumps(a.round(6).tolist(),separators=(',',':'))+'\n')
print(a[[0,12,87,119,130]])
