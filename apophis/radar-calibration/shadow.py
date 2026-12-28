"""Test a chord estimator on projections of a preliminary Apophis radar mesh."""
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
for folder in ('calibration','shape'):
    sys.path.insert(0,str(HERE.parent/folder))
from geometry import load
from recover import SPEED, infer, line

ATTITUDES = 512
MIX = np.linspace(0.,1.,17)
REPEATS = 16


def edges(faces):
    """Index the two faces incident to each edge, preserving relative winding."""
    oriented = np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)]).astype(int)
    group = np.lexsort(np.sort(oriented,axis=1).T)
    first,second = group[::2],group[1::2]
    assert np.array_equal(oriented[first],oriented[second,::-1])
    return oriented[first],first%len(faces),second%len(faces)


def outline(p,faces,graph):
    corners = p[faces]
    a,b,c = corners.transpose(1,0,2)
    u,v = b-a,c-a
    front = u[:,0]*v[:,1] > v[:,0]*u[:,1]
    pairs,i,k = graph
    different = front[i] != front[k]
    border = pairs[different].copy()
    reverse = ~front[i[different]]
    border[reverse] = border[reverse,::-1]
    return p[border]


def chords(boundary,y):
    """Horizontal intersections by winding number. Reject disjoint silhouettes."""
    (x0,y0),(x1,y1) = boundary.transpose(1,2,0)
    row,edge = np.nonzero((y[:,None]>=y0)!=(y[:,None]>=y1))
    x = x0[edge] + (y[row]-y0[edge])*(x1-x0)[edge]/(y1-y0)[edge]
    order = np.lexsort((x,row))
    r = row[order]
    count = np.cumsum(np.where(y0[edge]>y1[edge],1,-1)[order])
    assert count.min()>=0 and np.all(count[np.r_[r[1:]!=r[:-1],True]]==0)
    segments = np.bincount(r[count==0],minlength=len(y))
    left,right = np.full(len(y),np.inf),np.full(len(y),-np.inf)
    np.minimum.at(left,row,x)
    np.maximum.at(right,row,x)
    return left,right,segments


def brute(p,graph,y):
    """Independent extremal intersection test using all edges."""
    (x0,y0),(x1,y1) = p[graph[0]].transpose(1,2,0)
    hit = (y>=y0)!=(y>=y1)
    x = x0[hit]+(y-y0[hit])*(x1[hit]-x0[hit])/(y1[hit]-y0[hit])
    return x.min(),x.max()


def profile(p,faces,graph):
    # Quarter-metre grid across the silhouette. Mask split or uncovered rays.
    y = np.arange(-920.,921.)/4
    left,right,n = chords(outline(p,faces,graph),y)
    contact = -np.stack((right,left),axis=1)/SPEED
    contact[n!=1] = np.nan
    return contact


def match(profile,j,times):
    # Search every plausible whole-metre miss shift given the enclosing sphere.
    shifts = np.arange(np.ceil(-j.min()-226),np.floor(226-j.max())+1.)
    idx = np.rint(920-4*(j+shifts[:,None])).astype(int)
    patterns = profile[idx].reshape(len(idx),-1)
    allowed = np.isfinite(patterns).all(axis=1)
    if not allowed.any():
        return np.nan
    a,b = patterns[allowed],times.reshape(len(times),-1)
    # Minimise squared contact residuals after fitting one common time offset.
    ac = a-a.mean(1,keepdims=True)
    bc = b-b.mean(1,keepdims=True)
    cost = np.sum(ac*ac,axis=1)-2*(bc@ac.T)
    i = cost.argmin(axis=1)
    return np.column_stack((shifts[allowed][i], b.mean(1)-a.mean(1)[i]))


def run():
    v,f = load()
    graph = edges(f)
    j,d,dt,shift = line(6)
    reference = MIX[:,None]*shift[[0,3]]
    # At positive asteroid cross-track miss the projected star lies on negative y.
    y = -(j+MIX[:,None]*d)
    time = MIX[:,None]*dt
    rng = np.random.default_rng(20290413)
    q = rng.standard_normal((ATTITUDES,4))
    rotations = Rotation.from_quat(q).as_matrix()
    errors = np.full((5,ATTITUDES,len(MIX),REPEATS,2),np.nan)
    counts = []
    split = 0
    for k,R in enumerate(rotations):
        p = v@R[:2].T
        exact = profile(p,f,graph)
        rotated = profile(p@Rotation.from_euler('z',10,degrees=True).as_matrix()[:2,:2].T,f,graph)
        tilt = profile(v@(Rotation.from_euler('x',30,degrees=True).as_matrix()@R)[:2].T,f,graph)
        L,U,n = chords(outline(p,f,graph),y.ravel())
        if k%8==0:
            sample = np.argmin(abs(y),axis=1)+np.arange(len(y))*len(j)
            for i in sample:
                a,b = brute(p,graph,y.ravel()[i])
                assert abs(a-L[i])<1e-7 and abs(b-U[i])<1e-7
        split += np.sum(n>1)
        ok = ((n==1)&((U-L)/SPEED>=20.)).reshape(y.shape)
        # Positive relative velocity sends the star from the right to the left.
        contacts = time[:,:,None]-np.stack((U,L),axis=1).reshape(*y.shape,2)/SPEED
        for m,mask in enumerate(ok):
            c = mask.sum()
            counts.append(c)
            if c<5:
                continue
            obs = contacts[m,mask]
            ideal,valid = infer(j[mask],obs[None,:,:])
            if valid[0]:
                errors[0,k,m] = ideal[0]-reference[m]
            noisy = obs + 2*rng.standard_normal((REPEATS,c,2)) + rng.standard_normal((REPEATS,c,1))
            assert (noisy[:,:,1]>noisy[:,:,0]).all()
            est,valid = infer(j[mask],noisy)
            errors[1,k,m,valid] = est[valid]-reference[m]
            for a,grid in enumerate([exact,rotated,tilt],2):
                errors[a,k,m] = match(grid,j[mask],noisy)-reference[m]
    print('Usable chord range, insufficient cases, split rays',
          min(counts),max(counts),np.sum(np.array(counts)<5),split)
    for i,kind in enumerate(['noiseless','timing jitter','known shape','10 degree roll','30 degree tilt']):
        z = errors[i] if i else errors[i,:,:,:1]
        valid = np.isfinite(z[...,0])
        e = z[valid]
        eligible = valid.any(axis=(1,2))
        per = np.full((len(z),2),np.nan)
        per[eligible] = np.sqrt(np.nanmean(z[eligible]**2,axis=(1,2)))
        print(kind,len(e),'of',valid.size,'RMS',np.sqrt(np.mean(e*e,axis=0)))
        print('95th abs',np.quantile(abs(e),.95,axis=0),'max',abs(e).max(0))
        print('outside 20 m or 10 ms', (abs(e)>[20,10]).sum(0))
        print('orientation RMS median and max',np.nanmedian(per,axis=0),np.nanmax(per,axis=0))
        print('orientation RMS above threshold',(per>[20,10]).sum(0))
        print('worst orientation by axis',np.nanargmax(per,axis=0))
    paired = np.isfinite(errors[1:,...,0]).all(0)
    print('Common trials',paired.sum(),'paired RMS by method and metric')
    rms = np.sqrt((errors[1:,paired]**2).mean(1))
    print(rms)
    assert paired.sum()>135000
    assert 18<rms[0,0]<20 and 3<rms[1,0]<4 and 5<rms[2,0]<7 and 10<rms[3,0]<13
    assert min(counts)>=5 and 600<split<700


if __name__=='__main__':
    run()
