"""Project Earth-centred JPL Horizons astrometric observer data onto WGS84."""
from pathlib import Path
from datetime import timedelta,datetime
import csv,io,erfa
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
base=Path(__file__).resolve().parent
AU=149597870.7
C=299792.458
RAD=np.pi/180
JD=2462239.5
R=np.array([6378.137,6378.137,6356.752314245])
def norm(v):
    return np.linalg.norm(v,axis=-1)
def direction(ra,de):
    return np.stack([np.cos(ra)*np.cos(de),np.sin(ra)*np.cos(de),np.sin(de)],axis=-1)
def dot(a,b):
    return np.sum(a*b,axis=-1)
def mul(m,x):
    return np.einsum('...ij,...j->...i',m,x)
def read_horizons(path):
    text=path.read_text().split('$$SOE')[1].split('$$EOE')[0]
    return np.loadtxt(io.StringIO(text),delimiter=',',usecols=[3,4,7,9,13,14],ndmin=2)
def stamp(t):
    return (datetime(2029,4,13)+timedelta(seconds=float(t))).isoformat(timespec='milliseconds')
obs=read_horizons(base/'input/geocenter.txt')
steps=np.arange(len(obs))*60.
assert len(obs)==1741
geo=CubicSpline(steps,obs[:,3,None]*AU*direction(*obs[:,:2].T*RAD))
metadata=CubicSpline(steps,obs[:,[2,4,5]])
tt=(steps+69.184)/86400.
helio,bary=erfa.epv00(JD,tt)
earth=CubicSpline(steps,bary['p'])
velocity=CubicSpline(steps,bary['v']*AU/86400.)
sun=CubicSpline(steps,-helio['p']/norm(helio['p'])[:,None])
rot0=erfa.c2t06a(JD,tt,JD,steps/86400.,0.,0.)
rotation=CubicSpline(steps,rot0)
def star(row):
    # HYG pmra is d(alpha)/dt times cos(delta). Distances in parsecs.
    y=(JD+0.9-2451545)/365.25
    dec=float(row['decrad'])
    ra=float(row['rarad'])+y*float(row['pmrarad'] or 0)/np.cos(dec)
    dec+=y*float(row['pmdecrad'] or 0)
    s=direction(ra,dec)
    s-=earth(75000)/(206264.806*float(row['dist']))
    return s/norm(s)
def project(t,s,dut=0):
    # Earth changes position between site and centre reception of a ray.
    g=geo(t)
    d=norm(g)
    beta=velocity(t)/C
    a=g+beta*d[...,None]
    ray=s+beta
    clock=t
    for i in range(3):
        M=rotation(clock+dut)
        A=mul(M,a)/R
        B=mul(M,ray)/R
        q=dot(B,B)
        v=dot(A,B)
        det=v*v-q*(dot(A,A)-1)
        span=(v-np.sqrt(np.maximum(0,det)))/q
        clock=t+(span-d)/C
    xyz=(A-B*span[...,None])*R
    normal=xyz/R**2
    normal/=norm(normal)[...,None]
    up=np.einsum('...ji,...j->...i',M,normal)
    lat=np.arcsin(normal[...,2])/RAD
    lon=np.arctan2(normal[...,1],normal[...,0])/RAD
    alt=np.arcsin(dot(up,s))/RAD
    sol=np.arcsin(dot(up,sun(clock)))/RAD
    return clock,lon,lat,alt,sol,det,span
def read_stars(path):
    with path.open() as f:return [r for r in csv.DictReader(f) if r['mag'] and 0<float(r['mag'])<=6.5]
def find(rows):
    v=np.array([star(r) for r in rows])
    tree=cKDTree(v)
    ts=np.arange(0,29*3600,20)
    a=geo(ts)
    pairs={}
    for t,ii in zip(ts,tree.query_ball_point(a/norm(a)[:,None],2*np.sin(.5*np.arcsin(6390/norm(a))))):
        for i in ii:
            if i in pairs:pairs[i][1]=t+40
            else:pairs[i]=[t-40,t+40]
    return [(i,max(0,left),min(29*3600,right)) for i,(left,right) in pairs.items()]
