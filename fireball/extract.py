"""Optional extraction from NOAA NetCDF; the numerical replay only needs groups.csv."""
import csv, hashlib
from datetime import datetime
from netCDF4 import Dataset
from numpy.ma import is_masked
from fetch import here, raw, cases

def extract():
    with (here/'sources.csv').open() as src:
        for f in csv.DictReader(src):
            assert hashlib.sha256((raw/f['file']).read_bytes()).hexdigest()==f['sha256'], f['file']
    with (here/'groups.csv').open('w') as dst:
        out=csv.writer(dst,lineterminator='\n')
        out.writerow('case,sat,event_s,group,flash,group_qf,flash_qf,lat,lon,energy_fJ,orbit_h,orbit_lon'.split(','))
        for ts,latitude,longitude,h in cases():
            dt=datetime.fromisoformat(ts)
            tag=dt.strftime('%Y%m%d')
            for sat in (18,19):
                with Dataset(raw/f'{tag}-{sat}.nc') as d:
                    assert d.platform_ID==f'G{sat}'
                    origin=datetime.fromisoformat(d.time_coverage_start.rstrip('Z'))
                    assert 0 <= (dt-origin).total_seconds() < 20
                    assert float(d['nominal_satellite_subpoint_lat'][:])==0
                    orb=[float(d[k][:]) for k in ('nominal_satellite_height','nominal_satellite_subpoint_lon')]
                    flash={int(i):int(q) for i,q in zip(d['flash_id'][:],d['flash_quality_flag'][:]) if not is_masked(q) and not is_masked(i)}
                    x={k:d['group_'+k][:] for k in ('id','parent_flash_id','quality_flag','lat','lon','time_offset','energy')}
                    for i in range(len(x['id'])):
                        t=float(x['time_offset'][i])-(dt-origin).total_seconds()
                        if abs(t)>=2: continue
                        lat,lon,energy=map(float,(x['lat'][i],x['lon'][i],x['energy'][i]))
                        if abs(lat-latitude)>=2 or abs(lon-longitude)>=3: continue
                        parent=int(x['parent_flash_id'][i])
                        out.writerow([tag,sat,round(t,7),int(x['id'][i]),parent,int(x['quality_flag'][i]),flash.get(parent,-1),round(lat,7),round(lon,7),round(1e15*energy,7),*orb])
if __name__=='__main__': extract()
