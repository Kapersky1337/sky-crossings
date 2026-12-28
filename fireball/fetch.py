"""Download GLM 20-second files for a specified geographic and temporal cut."""
from pathlib import Path
from datetime import datetime
import csv, json, subprocess, re, hashlib, concurrent.futures
here=Path(__file__).resolve().parent
raw=here/'raw'
source="https://ssd-api.jpl.nasa.gov/fireball.api?vel-comp=true"
def receive(url):
    return subprocess.check_output(['curl','-sfSL','--max-time','60','--retry','2',url])
def cases():
    for record in json.loads((raw/'fireball.json').read_text())['data']:
        ts,_,_,lat,ns,lon,we,height,*rest=record
        if not ('2025-04-08'<=ts<'2026-10-05' and ns=='N' and we=='W' and 70<=float(lon)<=130 and 20<=float(lat)<=60 and height): continue
        yield (ts,float(lat),-float(lon),float(height))
def get(job):
    ts,g=job
    d=datetime.fromisoformat(ts)
    tag=d.strftime('%Y%m%d')
    p=d.strftime('GLM-L2-LCFA/%Y/%j/%H/OR_GLM-L2-LCFA_G')+str(g)+d.strftime('_s%Y%j%H%M')+('%02d'%(d.second//20*20))
    root='https://noaa-goes'+str(g)+'.s3.amazonaws.com/'
    items=re.findall(r'<Key>([^<]*)</Key>',receive(root+'?list-type=2&prefix='+p).decode())
    assert len(items)==1,items
    url=root+items[0];out=raw/f'{tag}-{g}.nc'
    if not out.exists():out.write_bytes(receive(url))
    print(out.name,out.stat().st_size,flush=True)
    return (out.name,url,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':
    raw.mkdir(exist_ok=True)
    if not (raw/'fireball.json').exists():(raw/'fireball.json').write_bytes(receive(source))
    rows=[('fireball.json',source,hashlib.sha256((raw/'fireball.json').read_bytes()).hexdigest())]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows.extend(pool.map(get,[(t,g) for t,*_ in cases() for g in [18,19]]))
    with (here/'sources.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(['file','url','sha256']);writer.writerows(rows)
