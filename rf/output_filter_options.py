"""Values for the output filter that suit the real board (search, then standard parts).  uv run --with "numpy<2.3" --with scipy python output_filter_options.py"""
import board_rf as b,numpy as np,coils,itertools
nets=[b.SN('U7-RF_OUT'),b.SN('C66-Pad1'),b.SN('DC1-IN')]
c=dict(C64=('C','a'),C65=('C','a'),C66=('C','m'),C67=('C','m'),C68=('C','m'),C69=('C','z'),C70=('C','z'),L16=('coil','L0'),L17=('coil','L1'))
k=b.build(nets,c,(('U7','4'),('DC1','1'))); f=np.array([144,146,148])*1e6; h=np.array([288,296,432])*1e6
M=b.Lmat(['L16','L17'],coils.OC,[68e-9]*2)[0,1]
print('as drawn, L sweep');
res=[]
for a in np.arange(8,16,1.):
  for m in np.arange(10,17.1,1.):
    for z in np.arange(9,17.1,1.):
      for L in (54e-9,58e-9,62e-9,66e-9,70e-9):
        Lm=np.array([[L,M],[M,L]]); g,r=b.solve(k,dict(a=a*1e-12,m=m*1e-12,z=z*1e-12),f,Lm,Ql=180); res.append((r.max(),a,m,z,L*1e9,g.min()))
res.sort(); 
for q in res[:6]: print(np.round(q,2))
for q in [r for r in res if r[4]>=65.9][:4]: print('66+',np.round(q,2))
def show(n,v,L):
    Lm=np.array([[L,M],[M,L]])*1.; Lm[0,1]=Lm[1,0]=M; g,r=b.solve(k,v,np.r_[f,h],Lm,Ql=180); print(n,'loss',np.round(-g[:3],2),'match',np.round(-r[:3],1),'harm',np.round(-g[3:]))
for L in(56,60,62,64,66,68): show(f'15x7+18 {L}',dict(a=15e-12,m=16e-12,z=15e-12),L*1e-9)
print('--- fixes')
opts=dict(as_is=((15,15),(15,15,18),(15,15)),no_C65=((15,0.01),(15,15,18),(15,15)),no_C65_C70_12=((15,.01),(15,15,18),(15,12)),C65_none_12_12=((15,.01),(15,15,18),(12,12)),ten_ten=((10,10),(15,15,18),(15,15)),ten_ten_12=((10,10),(15,15,18),(12,12)),c18=((18,.01),(15,15,15),(12,12)),c18b=((18,.01),(15,15,18),(15,12)))
c=dict(C64=('C','a1'),C65=('C','a2'),C66=('C','m1'),C67=('C','m2'),C68=('C','m3'),C69=('C','z1'),C70=('C','z2'),L16=('coil','L0'),L17=('coil','L1'))
k=b.build(nets,c,(('U7','4'),('DC1','1')))
g0=np.random.default_rng(4)
for n,(a,m,z) in opts.items():
    v=dict(zip('a1 a2 m1 m2 m3 z1 z2'.split(),[x*1e-12 for x in (*a,*m,*z)]))
    best=max(((-b.solve(k,v,f,np.array([[L*1e-9,M],[M,L*1e-9]]),Ql=180)[1].max()),L) for L in np.arange(50,74,1.))
    L=best[1]; Lm=np.array([[L*1e-9,M],[M,L*1e-9]]); g,r=b.solve(k,v,np.r_[f,h],Lm,Ql=180)
    w=[]
    for _ in range(60):
        vv={q:x*(1+g0.uniform(-.05,.05)) for q,x in v.items()}; Lt=np.array([[L*1e-9*(1+g0.uniform(-.05,.05)),M],[M,L*1e-9*(1+g0.uniform(-.05,.05))]]); w.append(-b.solve(k,vv,f,Lt,Ql=180)[1].max())
    print(f'{n:16s} best coil {L} nH: match {np.round(-r[:3],1)} dB loss {np.round(-g[:3],2)} harm {np.round(-g[3:])}; 5% parts: match typ {np.median(w):.1f}, worst tenth {np.percentile(w,10):.1f}')
