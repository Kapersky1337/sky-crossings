"""Replay the Apollo 11 measurements with local sources. Use --live to revisit the catalogue."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import urllib.request
import cv2 as cv
import numpy as np

ROOT=Path(__file__).resolve().parent
cv.setNumThreads(1)
cv.setRNGSeed(19)
def read(file):
    with (ROOT/file).open() as f:
        return list(csv.DictReader(f))

def table(name,rows,write):
    if write:
        with (ROOT/name).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    elif name=='matches.csv':
        # SIFT descriptor ordering and RANSAC inliers vary between CPU builds.
        # Compare every frame and the identified exposures, retaining the raw counts.
        ref=read(name)
        for old,new in zip(ref,rows,strict=True):
            assert old['scan']==new['scan'] and int(old['frame'])==new['frame']
            assert 0<=new['inliers']<=new['candidates']
            assert abs(int(old['candidates'])-new['candidates'])<=max(3,.05*int(old['candidates']))
            if any(int(old[k])!=new[k] for k in ('candidates','inliers')):
                print('Feature-count difference',old,new)
        for scan in {r['scan'] for r in ref}:
            def leaders(data):
                return sorted((r for r in data if r['scan']==scan),key=lambda r:-int(r['inliers']))[:2]
            expected=leaders(ref)
            actual=leaders(rows)
            assert [int(r['frame']) for r in expected]==[int(r['frame']) for r in actual]
            winner,runner=actual
            assert winner['inliers']>1.7*runner['inliers']
            assert winner['inliers']>.8*winner['candidates']
    else:
        assert read(name)==[{k:str(v) for k,v in row.items()} for row in rows], name

def image(fn):
    data=cv.imread(str(ROOT/'images'/fn),cv.IMREAD_COLOR)
    if data is None: raise ValueError(fn)
    return data

def fit(fn,level,angle,turn=False):
    bgr=image(fn)
    assert bgr.shape==(450,450,3)
    if turn:
        # Relabel pixel coordinates for the separately oriented comparison frame.
        bgr=np.rot90(bgr)
    region=bgr[:,:190 if turn else 208]
    b,_,r=region.astype(float).transpose(2,0,1)
    mask=(b>level)&(b-r>10)
    if turn: mask[:205,:]=mask[287:,:]=False
    # Only retain the main connected region to reject stray foreground pixels.
    parts,labels,stats,_=cv.connectedComponentsWithStats(mask.astype(np.uint8))
    assert parts>1
    mask=labels==(1+np.argmax(stats[1:,cv.CC_STAT_AREA]))
    y=np.flatnonzero(mask.sum(axis=1)>=3)
    x=mask[y].argmax(axis=1)
    # Linear least squares fit to the bright outer edge, not the terminator.
    A=np.column_stack([2*x,2*y,np.ones_like(x)])
    cx,cy,h=np.linalg.lstsq(A,x*x+y*y,rcond=None)[0]
    radius=math.sqrt(h+cx*cx+cy*cy)
    rms=np.sqrt(np.mean((np.hypot(x-cx,y-cy)-radius)**2))
    if turn:cx,cy=449-cy,cx
    denom=2*math.tan(math.radians(angle/3600)/2)
    focal=(2*radius/450)*55/denom
    return dict(file=fn,threshold=level,points=len(x),cx=round(float(cx),3),cy=round(float(cy),3),
                diameter_px=round(2*radius,3),rms_px=round(float(rms),3),
                estimated_mm=round(focal,2),angle_arcsec=angle)

def compare(scan,frames):
    sift=cv.SIFT_create(nfeatures=2500,contrastThreshold=.008)
    def features(fn):
        pts,d=sift.detectAndCompute(cv.imread(str(ROOT/'images'/fn),0),None)
        return np.array([p.pt for p in pts]),d
    a,d=features(scan)
    for n in frames:
        b,e=features(f'b{n}.jpg')
        pairs=cv.BFMatcher(cv.NORM_L2).knnMatch(d,e,k=2)
        matches=[m for m,q in pairs if m.distance<.72*q.distance]
        u=a[[m.queryIdx for m in matches]]
        v=b[[m.trainIdx for m in matches]]
        cv.setRNGSeed(19)
        mat,mask=cv.estimateAffinePartial2D(u,v,method=cv.RANSAC,ransacReprojThreshold=1.4,maxIters=4000)
        assert mat is not None
        scale=math.hypot(mat[0,0],mat[0,1])
        yield dict(scan=scan,frame=n,candidates=len(matches),inliers=int(mask.sum()) if .1<scale<2 else 0)

def live(records):
    def get(url):
        with urllib.request.urlopen(url,timeout=25) as r:return r.read().decode('latin1')
    ids=set()
    for i in (1,2):
        page=get(f'https://nssdc.gsfc.nasa.gov/imgcat/html/mission_page/EM_Apollo_11_page{i}.html')
        ids.update(re.findall(r'object_page/(a11_h_\d+_\d+).html',page))
    assert ids=={v['nssdc_url'].split('/')[-1].split('.')[0] for v in records[:19]}
    for row in records:
        page=get(row['nssdc_url'])
        assert f"{row['nssdc_mm']} mm Focal Length" in page,row['frame']
    for row in read('dates.csv'):
        hits=json.loads(get(row['url']))['collection']['items']
        assert any(x['data'][0]['nasa_id']==row['id'] and x['data'][0]['date_created']==row['created'] for x in hits)
    for url in {v['url'] for v in read('angles.csv')}:
        text=get(url)
        assert all(v['earth_diameter_arcsec'] in text for v in read('angles.csv') if v['url']==url)
    print('Live catalogue entries, dates and angular diameters match')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true',help='regenerate comparison tables')
    p.add_argument('--live',action='store_true',help='also revisit NASA and JPL records')
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Enable Python assertions')
    for row in read('files.csv'):
        assert hashlib.sha256((ROOT/row['file']).read_bytes()).hexdigest()==row['sha256']
    records=read('catalog.csv')
    assert len(records)==20 and records[-1]['page']=='additional'
    assert all((r['nssdc_mm']!=r['index_mm'])==bool(int(r['disagree'])) for r in records)
    assert sum(int(r['disagree']) for r in records[:19])==7 and records[-1]['disagree']=='1'
    assert sum(r['created'].startswith('1959') for r in read('dates.csv'))==2
    a=read('angles.csv')
    frames=[f'b{n}.jpg' for n in range(6547,6565)]
    fits=[fit(f,t,float(a[4 if f=='b6642.jpg' else 1]['earth_diameter_arcsec']),f=='b6642.jpg')
          for t in [110,90,130] for f in frames+['lpi6552.jpg','b6642.jpg']]
    series=fits[:18]
    assert all(63<r['diameter_px']<68 and r['rms_px']<.6 for r in series)
    print('18 frames',min(r['diameter_px'] for r in series),max(r['diameter_px'] for r in series),'px')
    for k in [5,18,19,39,59]:print(fits[k])
    table('fits.csv',fits,args.write)
    aligned=[]
    for fn,n,series in [('ss6552.gif',6552,range(6547,6565)),('ss5458.gif',5458,range(5454,5459))]:
        group=list(compare(fn,series))
        leaders=sorted(group,key=lambda r:-r['inliers'])[:2]
        assert leaders[0]['frame']==n
        print('Best matches',leaders)
        aligned+=group
    table('matches.csv',aligned,args.write)
    if args.live:live(records)
    print('Checks passed')

if __name__=='__main__':main()
