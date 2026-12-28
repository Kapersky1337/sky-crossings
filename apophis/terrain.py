from solve import *
levels=[.3+k*.005 for k in range(61)]
tests=[solve('Germany',h)[:2] for h in levels]
tests.append(solve('Western Australia',.5)[:2])
r=requests.get('https://api.open-meteo.com/v1/elevation',params={'latitude':','.join('%.6f'%t[1] for t in tests),'longitude':','.join('%.6f'%t[0] for t in tests)},timeout=30)
print(r.status_code,r.text[:205])
els=r.json()['elevation']
with (base/'input/terrain.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['trial_m','lon','lat','height_m'])
 for i,(h,p,el) in enumerate(zip(levels+[.5],tests,els)):
    w.writerow([round(h*1000),round(p[0],6),round(p[1],6),el])
    if abs(h*1000-el-48.7)<15 or i==len(els)-1:print(round(h*1000),p,el)
