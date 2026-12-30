import numpy as np
from scipy.optimize import minimize
import itertools
Z0=50.
def ser(z): 
    o=np.ones_like(z);return np.array([[o,z],[0*o,o]])
def sh(y):
    o=np.ones_like(y);return np.array([[o,0*o],[y,o]])
def casc(ms):
    r=ms[0]
    for m in ms[1:]: r=np.einsum('ijk,jlk->ilk',r,m)
    return r
def s(M):
    A,B,C,D=M[0,0],M[0,1],M[1,0],M[1,1]
    d=A+B/Z0+C*Z0+D
    return 20*np.log10(abs(2/d)),20*np.log10(abs((A+B/Z0-C*Z0-D)/d)+1e-12)
QL,QC=90.,400.   # air-wound coils
def zL(L,f,Q=None): w=2*np.pi*f;return 1j*w*L+w*L/(Q or QL)
def zC(C,f): w=2*np.pi*f;return 1/(1j*w*C)+1/(w*C*QC)
# 3 resonators shunt L||C, top-C coupled, series C at ends
def bpf(p,f):
    L,Ce,C1,C12,C2=p
    y=lambda c:1/zL(L,f)+1/zC(c,f)
    return s(casc([ser(zC(Ce,f)),sh(y(C1)),ser(zC(C12,f)),sh(y(C2)),ser(zC(C12,f)),sh(y(C1)),ser(zC(Ce,f))]))
def lpf(p,f):  # C L C L C L C
    C1,L1,C2,L2=p
    c=lambda x:sh(1/zC(x,f)); l=lambda x:ser(zL(x,f,120))
    return s(casc([c(C1),l(L1),c(C2),l(L2),c(C2),l(L1),c(C1)]))
if __name__=='__main__':
    fp=np.linspace(143.5,148.5,21)*1e6
    L=39e-9
    def cost(x,ret=False):
        p=[L]+list(abs(x)*1e-12)
        a,r=bpf(p,fp); st,_=bpf(p,np.array([88.,101,108,116])*1e6)
        return np.sum(np.maximum(0,r+17)**2)*.3+0.4*(-a.min())**2+np.maximum(0,st[3]+46)**2*.2
    best=None
    rng=np.random.default_rng(1)
    for _ in range(60):
        x0=np.array([rng.uniform(3,9),rng.uniform(15,28),rng.uniform(.6,2.5),rng.uniform(22,30)])
        r=minimize(cost,x0,method='Nelder-Mead',options=dict(maxiter=3000,xatol=1e-4,fatol=1e-6))
        if best is None or r.fun<best.fun: best=r
    print(best.fun,abs(best.x))
    p=[L]+list(abs(best.x)*1e-12)
    f=np.array([28,60,88,92,98,101,108,116,120,130,140,144,146,148,152,160,174,204,232,260,288,432])*1e6
    for a,b,c in zip(f/1e6,*bpf(p,f)): print(a,round(b,1),round(c,1))
    # LPF E12/E24 search
    Lh=[27,30,33,36,39,43,47,51,56,62,68];bb=None
    Cv=[10,12,15,18,20,22,24,27,30,33,36,39]
    ft=np.array([288,292,296,432,440,576])*1e6
    for c1,c2 in itertools.product(Cv,Cv):
        for l1,l2 in itertools.product(Lh,Lh):
            q=[c1*1e-12,l1*1e-9,c2*1e-12,l2*1e-9]
            a,r=lpf(q,fp[::5]); t,_=lpf(q,ft)
            if r.max()>-20: continue
            v=t[:3].max()
            if bb is None or v<bb[0]: bb=(v,c1,l1,c2,l2,a.min(),r.max(),t)
    print('lpf',bb)
