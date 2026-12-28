"""Optional high-resolution check. Fetch three 11,300 px images in memory, or supply a directory containing hi6547.jpg, hi6552.jpg and hi6564.jpg."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
import struct
from urllib.request import urlopen

import cv2 as cv
import numpy as np

def tags(data):
    offset=data.index(b'Exif\0\0')+6
    order={b'II':'<',b'MM':'>'}[data[offset:offset+2]]
    def unpack(code,pos):return struct.unpack_from(order+code,data,offset+pos)
    assert unpack('H',2)[0]==42
    ifd=unpack('I',4)[0]
    result={}
    for i in range(unpack('H',ifd)[0]):
        pos=ifd+2+i*12
        tag,kind,count,value=unpack('HHII',pos)
        if tag in [282,283]:
            assert kind==5 and count==1
            n,d=unpack('II',value)
            result[tag]=n/d
        if tag==296:result[tag]=unpack('H',pos+8)[0]
    assert result[296]==2 and result[282]==result[283]
    return result[282]

def measure(data):
    img=cv.imdecode(np.frombuffer(data,np.uint8),cv.IMREAD_COLOR)
    assert img.shape==(11300,11300,3)
    # Sunlit outer edge is left of the lunar foreground in the unrotated source.
    roi=img[3600:7800,2200:5180].copy()
    del img
    blue=roi[:,:,0]
    for level in [90,110,130]:
        mask=(blue>level)&(blue.astype(np.int16)-roi[:,:,2]>10)
        _,labels,stats,_=cv.connectedComponentsWithStats(mask.astype(np.uint8))
        mask=labels==1+np.argmax(stats[1:,cv.CC_STAT_AREA])
        y=np.flatnonzero(mask.sum(axis=1)>=50)
        x=mask[y].argmax(axis=1)
        cx,cy,h=np.linalg.lstsq(np.column_stack([2*x,2*y,np.ones_like(x)]),x*x+y*y,rcond=None)[0]
        r=math.sqrt(h+cx*cx+cy*cy)
        rms=math.sqrt(np.mean((np.hypot(x-cx,y-cy)-r)**2))
        yield level,len(y),2*r,rms

def collect(src):
    for n in [6547,6552,6564]:
        u=f'https://apollojournals.org/afj/ap11fj/photos/44-v/hr/as11-44-{n}.jpg'
        if src:data=(src/f'hi{n}.jpg').read_bytes()
        else:
            with urlopen(u,timeout=240) as req:data=req.read()
        dpi=tags(data)
        for threshold,points,pixels,rms in measure(data):
            mm=pixels*25.4/dpi
            f=mm/(2*math.tan(math.radians(6703.151/3600)/2))
            yield dict(frame=n,threshold=threshold,points=points,ppi=dpi,diameter_px=round(pixels,3),
                       rms_px=round(rms,3),film_mm=round(mm,4),estimated_mm=round(f,2),
                       sha256=hashlib.sha256(data).hexdigest(),url=u)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--local',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    rows=list(collect(args.local))
    path=Path(__file__).resolve().with_name('fullscan.csv')
    if args.write:
        with path.open('w') as output:
            w=csv.DictWriter(output,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    else:
        with path.open() as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in rows]
    print('Frame, threshold, estimated mm')
    for row in rows:print(row['frame'],row['threshold'],row['estimated_mm'])
