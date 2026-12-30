import numpy as np, itertools, json
from sim import *
from scipy.optimize import minimize
fp=np.linspace(144,148,17)*1e6; ft=np.array([88,101,116,174])*1e6
def tune(L,Ce,C12):
    c=lambda x: np.sum(np.maximum(0,bpf([L,Ce,abs(x[0])*1e-12,C12,abs(x[1])*1e-12],fp)[1]+18)**2)-3*bpf([L,Ce,abs(x[0])*1e-12,C12,abs(x[1])*1e-12],fp)[0].min()
    r=min((minimize(c,x0,method='Nelder-Mead') for x0 in ([21,25.7],[20,26],[23,27],[19,24])),key=lambda r:r.fun); return abs(r.x)
Ce,C12=8.2e-12,2.4e-12
for L in (37.05e-9,39e-9,40.95e-9):
    for cc in (2.3e-12,2.4e-12,2.5e-12):
        x=tune(L,Ce,cc);p=[L,Ce,x[0]*1e-12,cc,x[1]*1e-12];a,r=bpf(p,fp)
        print(round(L*1e9,1),cc,x.round(1),'IL',-a.max().round(1),-a.min().round(1),'RL',-r.max().round(1),bpf(p,ft)[0].round(1))
x=tune(39e-9,Ce,C12);P=[39e-9,Ce,x[0]*1e-12,C12,x[1]*1e-12]
f=np.arange(80,221,1)*1e6
json.dump([[int(a/1e6),round(float(b),1)] for a,b in zip(f,bpf(P,f)[0])],open('bpf.json','w'))
h=np.array([144,146,148,288,296,432,444])*1e6
for q in ([30,56,39,56],[27,56,39,62],[27,56,36,68],[30,56,39,68],[27,47,39,56],[27,47,36,56],[30,47,39,62],[27,51,39,62]):
    a,r=lpf([q[0]*1e-12,q[1]*1e-9,q[2]*1e-12,q[3]*1e-9],h);print(q,a.round(1),r[:3].round(1))
# air coils: d = mean dia inches
for n,idm,w,l in itertools.product((3,4,5,6),(4,5),(0.8,),(5,6,7,8)):
    d=(idm+w)/25.4;L=d*d*n*n/(18*d+40*l/25.4)*1000
    for t in (39,47,56,62):
        if abs(L-t)<1.2: print(t,'nH turns',n,'ID',idm,'len',l,round(L,1))
def pi(db):K=10**(db/20);return 50*(K+1)/(K-1),50*(K*K-1)/2/K
print(pi(22),pi(3))
def pad(sh_,se):
    a,r=s(casc([sh(np.array([1/sh_+0j])),ser(np.array([se+0j])),sh(np.array([1/sh_+0j]))]));return a,r
print(pad(59,316),pad(300,18))
C,Li=68e-12,330e-9; g=np.array([28,30,32,116,174,232])*1e6
print('IF LPF',s(casc([sh(1/zC(C,g)),ser(zL(Li,g,40)),sh(1/zC(C,g))]))[0].round(1))
db=lambda v:10**(v/10)
for nf in (10,15): 
    F=db(.4)*(db(.6)+(db(2.5+5.5+.5+3+nf)-1)/db(25));print('NF',nf,10*np.log10(F))
print('tx',17-22-5.5-2.2+25,'rx',-.4+25-2.2-5.5-.4-3)
