import numpy as np, itertools
import sim
from sim import *
fp=np.array([144,146,148])*1e6; h=np.array([288,292,296,432,444])*1e6
QC=600.
def ZC(C,f): w=2*np.pi*f; return 1/(1j*w*C)+1/(w*C*QC)
def net(vals,f,QL=180):
    ms=[]
    for i,v in enumerate(vals):
        ms.append(sh(1/ZC(v*1e-12,f)) if i%2==0 else ser(zL(v*1e-9,f,QL)))
    return ms
def run(v,f): return s(casc(net(v,f)))
# 5-pole: C L C L C ; 7-pole
best={}
C5=[12,15,18,20,22,24,27,30,33]; L=[36,39,43,47,51,56,62,68]
r5=[]
for c1 in C5:
  for l in L:
    for c2 in [27,30,33,36,39,43,47,51]:
      a,r=run([c1,l,c2,l,c1],fp); t,_=run([c1,l,c2,l,c1],h)
      if r.max()<-20: r5.append((t[:3].max(),c1,l,c2,a.min(),r.max(),t[3:].max()))
r5.sort(); print('5pole best',[tuple(round(float(q),2) for q in x) for x in r5[:4]])
r7=[]
for c1 in C5:
  for l1 in L:
    for c2 in [33,36,39,43,47]:
      for l2 in L:
        a,r=run([c1,l1,c2,l2,c2,l1,c1],fp)
        if r.max()<-20:
          t,_=run([c1,l1,c2,l2,c2,l1,c1],h); r7.append((t[:3].max(),c1,l1,c2,l2,a.min(),r.max(),t[3:].max()))
r7.sort(); print('7pole best',[tuple(round(float(q),2) for q in x) for x in r7[:4]])
def stress(vals,P,f=146e6):
    # solve node voltages and currents for power P into 50
    f=np.array([f]);ms=net(vals,f)
    V=np.sqrt(P*50)+0j; I=V/50; out=[]
    for i in range(len(vals)-1,-1,-1):
        v=vals[i]
        if i%2==0:
            ic=V/ZC(v*1e-12,f)[0]; out.append((f'C{v}',round(abs(V)*2**.5),'Vpk',round(abs(ic),2),'Arms',round(abs(ic)**2*(1/(2*np.pi*f[0]*v*1e-12*QC)),2),'W')); I=I+ic
        else:
            out.append((f'L{v}',round(abs(I),2),'Arms',round(abs(I)**2*2*np.pi*f[0]*v*1e-9/180,2),'W')); V=V+I*zL(v*1e-9,f,180)[0]
    return out[::-1], round(float((V*np.conj(I)).real),1)
for n,b in (('5',[r5[0][1],r5[0][2],r5[0][3],r5[0][2],r5[0][1]]),('7',[30,56,39,56,39,56,30])):
    print(n,b,*[x.round(2) for x in run(b,h)],run(b,fp)[0].round(2)); print(stress(b,80))
# tolerance on chosen 5 pole
rng=np.random.default_rng(2)
v=np.array([r5[0][1],r5[0][2],r5[0][3],r5[0][2],r5[0][1]],float); w=[]
for _ in range(500):
    q=v*(1+rng.uniform(-.02,.02,5)*np.array([1,2.5,1,2.5,1])); a,r=run(q,fp);t,_=run(q,h); w.append((a.min(),r.max(),t[:3].max()))
print('tol worst',np.array(w).min(0).round(2),np.array(w).max(0).round(2))
# drive chain
def chain(rf1,pad_in,mid):
    x=rf1-pad_in; print('mixer IF',x); 
    for n,g in (('mix',-5.5),('bpf1',-2.2),('amp1',25),('bpf2',-2.2),('drive pad',-mid),('amp2',25),('2dB pad',-2)): x+=g; print(' ',n,round(x,1),end=';')
    print()
chain(17,27,13)
for P,eff in ((8,.4),(20,.33),(35,.4),(50,.42),(60,.45),(80,.5)):
    dc=P/eff; print(P,'W: DC',round(dc),'W',round(dc/12.5,1),'A heat',round(dc-P),'W; sink for 45C rise',round(45/(dc-P),2),'C/W')
