import requests
from pathlib import Path
base='https://ssd.jpl.nasa.gov/api/horizons.api'
def fetch(**kw):
 params={'format':'text'}|{k:"'"+str(v)+"'" for k,v in kw.items()}
 r=requests.get(base,params=params,timeout=45)
 r.raise_for_status()
 if '$$SOE' not in r.text:print(r.url,r.text[-800:]);raise RuntimeError
 return r.text
if __name__=='__main__':
 obs=fetch(COMMAND='99942;',EPHEM_TYPE='OBSERVER',CENTER='500@399',START_TIME='2029-04-13 00:00',STOP_TIME='2029-04-14 05:00',STEP_SIZE='1 m',REF_SYSTEM='ICRF',QUANTITIES='1,2,9,20,36,37,38',CSV_FORMAT='YES',ANG_FORMAT='DEG',TIME_DIGITS='FRACSEC',EXTRA_PREC='YES')
 Path('input/geocenter.txt').write_text(obs)
 print(obs.split('$$SOE')[0][-680:],obs.split('$$SOE')[1][:230])
