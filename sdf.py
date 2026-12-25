import numpy as np
from numba import njit, prange
from skimage.measure import marching_cubes
# tiap primitif: bola-kerucut bulat antar titik; bentuk = daftar rantai, tiap rantai [(x,y,z,r)...], skala (sx,sy,sz)
@njit(parallel=True, fastmath=True)
def chains(X,Y,Z,P,off,sc,k,kin):
    nx,ny,nz=len(X),len(Y),len(Z); D=np.empty((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                d=1e3
                for c in range(len(off)-1):
                    sx,sy,sz=sc[c]; x=X[i]/sx;y=Y[j]/sy;z=Z[l]/sz; m=min(sx,sy,sz); dc=1e3
                    a=off[c];b=off[c+1]
                    for q in range(a,max(b-1,a+1)):
                        p0=P[q];p1=P[min(q+1,b-1)]
                        ax,ay,az=p0[0]/sx,p0[1]/sy,p0[2]/sz
                        bx,by,bz=p1[0]/sx-ax,p1[1]/sy-ay,p1[2]/sz-az
                        L=bx*bx+by*by+bz*bz
                        t=0. if L<1e-9 else min(1.,max(0.,((x-ax)*bx+(y-ay)*by+(z-az)*bz)/L))
                        e=np.sqrt((x-ax-bx*t)**2+(y-ay-by*t)**2+(z-az-bz*t)**2)-(p0[3]+(p1[3]-p0[3])*t)
                        h=max(kin-abs(dc-e),0.)/kin; dc=min(dc,e)-h*h*kin*.25
                    dc*=m
                    h=max(k-abs(d-dc),0.)/k; d=min(d,dc)-h*h*k*.25
                D[i,j,l]=d
    return D
class Grid:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,float); s.h=h
        s.X,s.Y,s.Z=[np.arange(a,b,h) for a,b in zip(lo,hi)]
        s.gx,s.gy,s.gz=np.meshgrid(s.X,s.Y,s.Z,indexing='ij',sparse=True)
    def f(s,cs,k=.02,kin=.01):
        P=[];off=[0];sc=[]
        for c in cs:
            pts,scl=c if isinstance(c,tuple) else (c,(1,1,1))
            P+= [list(map(float,p)) for p in pts]; off.append(len(P)); sc.append(scl)
        return chains(s.X,s.Y,s.Z,np.array(P),np.array(off),np.array(sc,float),k,kin)
    def ell(s,c,r):
        q=np.sqrt(((s.gx-c[0])/r[0])**2+((s.gy-c[1])/r[1])**2+((s.gz-c[2])/r[2])**2)
        g=np.sqrt(((s.gx-c[0])/r[0]**2)**2+((s.gy-c[1])/r[1]**2)**2+((s.gz-c[2])/r[2]**2)**2)
        return (q*(q-1)/np.maximum(g,1e-6)).astype(np.float32)
    def mesh(s,D):
        v,f,_,_=marching_cubes(D,0,spacing=(s.h,)*3); return v+s.lo,f[:,::-1]
def su(a,b,k): h=np.maximum(k-abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def ss(a,b,k): return -su(-a,b,k)       # a dikurangi b
def si(a,b,k): return -su(-a,-b,k)
