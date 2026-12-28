"""Load a preliminary radar model, verify topology, measure rotation-invariant radii."""
from pathlib import Path
import hashlib
import json
import struct

import numpy as np

HERE = Path(__file__).resolve().parent


def raw():
    data = (HERE/'shape.glb').read_bytes()
    assert hashlib.sha256(data).hexdigest()=='8f9e1761cb0bc7035a367ccf11d48814577872ed9a52da601c0a9d4d37511980'
    magic,version,size,n,kind=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    meta=json.loads(data[20:20+n])
    assert meta['nodes']==[dict(mesh=0,name='apophis_v233s7')]
    assert struct.unpack_from('<I4s',data,20+n)==(47976,b'BIN\x00')
    buf=data[28+n:]
    v=np.frombuffer(buf,'<f4',6000).astype(float).reshape(-1,3)
    f=np.frombuffer(buf,'<u2',11988,offset=24000).astype(int).reshape(-1,3)
    assert np.allclose(v.min(axis=0),meta['accessors'][0]['min'])
    assert np.allclose(v.max(axis=0),meta['accessors'][0]['max'])
    assert f.min()==0 and f.max()==len(v)-1
    return v,f


def volume_centroid(v,f):
    a,b,c=v[f].transpose(1,0,2)
    six_vol=(a*np.cross(b,c)).sum(1)
    return six_vol.sum()/6, six_vol@(a+b+c)/(4*six_vol.sum())


def load():
    v,f=raw()
    volume,centre=volume_centroid(v,f)
    assert volume>0.
    return v-centre,f


def radii(v,f):
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    ordered=set(map(tuple,edges))
    assert len(ordered)==len(edges) and all((j,i) in ordered for i,j in ordered)
    assert len(v)-len(edges)//2+len(f)==2
    a,b,c=v[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    norm=np.linalg.norm(n,axis=1)
    assert norm.min()>0.
    n/=norm[:,None]
    dot=lambda x,y:(x*y).sum(1)
    h=dot(a,n)
    p=h[:,None]*n
    keep=np.ones(len(f),dtype=bool)
    for x,y in ((a,b),(b,c),(c,a)):
        keep &= dot(np.cross(y-x,p-x),n)>=-1.e-9
    faces=np.where(keep,abs(h),np.inf)
    x,y=v[edges].transpose(1,0,2)
    t=np.clip(-dot(x,y-x)/dot(y-x,y-x),0.,1.)
    lengths=np.linalg.norm(x+t[:,None]*(y-x),axis=1)
    inner=min(faces.min(),lengths.min())
    outer=np.linalg.norm(v,axis=1).max()
    # Winding at the origin from signed solid angles.
    u=v/np.linalg.norm(v,axis=1)[:,None]
    a,b,c=u[f].transpose(1,0,2)
    winding=np.arctan2(dot(a,np.cross(b,c)),1+dot(a,b)+dot(b,c)+dot(c,a)).sum()/(2*np.pi)
    assert abs(winding-1)<1.e-9
    print('Faces, edges, winding, smallest signed plane offset',len(f),len(ordered)//2,winding,h.min())
    print('Closest surface via face interiors and edge segments (m)',faces.min(),lengths.min())
    return inner,outer


if __name__=='__main__':
    v,f=raw()
    volume,centre=volume_centroid(v,f)
    print('Spans (m), volume (m3), equivalent diameter (m), centroid (m)',
          np.ptp(v,axis=0),volume,(6*volume/np.pi)**(1/3),centre)
    print('Source radii (m)',radii(v,f))
    print('Uniform-density radii (m)',radii(v-centre,f))
