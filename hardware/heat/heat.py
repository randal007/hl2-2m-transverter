#!/usr/bin/env python3
"""Heat model: module -> 4.5 mm block -> 1.5 mm case wall -> 3 mm heatsink base -> fins and fan.
  uv run --with numpy --with scipy python heat.py
Sizes and positions are the 3D model's (cad/project). Case and heatsink are typical sizes, not measured.
Module limits are from Mitsubishi's datasheet: case 100 C at most, under 90 C for long life, 0.45 C/W to the output transistor."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as la
d=2e-3; NX=NY=75                                                 # 2 mm grid over 150 x 150 mm, centre = 0,0
xs=(np.arange(NX)-37)*d; X,Y=np.meshgrid(xs,xs,indexing='ij')
box=lambda cx,cy,w,h:(abs(X-cx*1e-3)<=w*.5e-3+1e-9)&(abs(Y-cy*1e-3)<=h*.5e-3+1e-9)
MOD=(30,21.4); SENS=(30,37.7); U6=(46,-61); U14=(58.7,37.7); SW2=(44.35,37.7)
L=dict(cu=(box(*MOD,67,18),2.6e-3,380,3.45e6),block=(box(*MOD,68,21),4.5e-3,167,2.43e6),wall=(box(0,0,145,150),1.5e-3,200,2.43e6),base=(box(0,0,150,150),3e-3,200,2.43e6))
FINA=24*2*.022*.15; FINM=24*1.3e-3*.022*.15*2.43e6               # fin area m2, heat capacity J/K
def build(h,r_mod=.7e-4,r_case=1e-4,base=None,r_far=None):
    """h: fin air coefficient W/m2K; r_*: paste layers, m2K/W (0.7e-4 = 0.1 mm of ordinary paste)"""
    LL=dict(L); 
    if base: LL['base']=(L['base'][0],base*1e-3,200,2.43e6)
    ix={};n=0
    for k,(m,*_) in LL.items(): a=-np.ones(m.shape,int); a[m]=np.arange(n,n+m.sum()); n+=m.sum(); ix[k]=a
    I=[];J=[];G=[]
    def link(a,b,g): I.extend([a,b,a,b]);J.extend([a,b,b,a]);G.extend([g,g,-g,-g])
    def links(a,b,g): ok=(a>=0)&(b>=0); [link(p,q,w) for p,q,w in zip(a[ok],b[ok],np.broadcast_to(g,a.shape)[ok])]
    C=np.zeros(n)
    for k,(m,t,kk,rc) in LL.items():
        a=ix[k]; links(a[:-1,:],a[1:,:],kk*t); links(a[:,:-1],a[:,1:],kk*t); C[a[m]]+=rc*t*d*d
    near=box(*MOD,75,32)
    half=lambda k:LL[k][1]/2/LL[k][2]
    links(ix['cu'],ix['block'],d*d/(half('cu')+half('block')+r_mod)); links(ix['block'],ix['wall'],d*d/(half('block')+half('wall')+r_mod))
    links(ix['wall'],ix['base'],d*d/(half('wall')+half('base')+np.where(near,min(r_mod,r_case),r_case)))
    ml=np.sqrt(2*h/(200*1.3e-3))*.022; eta=np.tanh(ml)/ml; b=ix['base'][ix['base']>=0]; HA=h*(FINA*eta+.0178)
    flow=23 if h>10 else 6                                      # W/K carried off by the air; 40 CFM with the fan
    HA=1/(1/HA+1/(2*flow)); I.extend(b);J.extend(b);G.extend([HA/len(b)]*len(b)); C[b]+=FINM/len(b)
    A=sp.csc_matrix((G,(I,J)),shape=(n,n)); q=np.zeros(n); s=ix['cu'][box(MOD[0],MOD[1],44,12)&(ix['cu']>=0)]; q[s]=1/len(s)
    q2=np.zeros(n)
    for p,w in((U6,2.),(U14,1.)): c=ix['wall'][box(*p,10.2,14.5)]; q2[c]=w/len(c)
    at=lambda T,k,p:T[ix[k][box(*p,8,8)&(ix[k]>=0)]].mean()
    probe=lambda T,amb:dict(edge=max(T[ix['cu'][box(MOD[0]+x,MOD[1],4,14)&(ix['cu']>=0)]].mean() for x in(-31,31))+amb,module=T[ix['cu'][ix['cu']>=0]].max()+amb,sensor=at(T,'wall',SENS)+amb,switch=at(T,'wall',SW2)+amb,u6=at(T,'wall',U6)+amb,sink=T[b].mean()+amb)
    return A,C,q,q2,probe,1/HA
def steady(P,amb,**k): A,C,q,q2,pr,_=build(**k); return pr(la.spsolve(A,P*q+q2),amb)
CH=lambda P:(P*.88)*.45                                          # output transistor above the module's case
show=lambda n,t,P:print(f'  {n:58s} flange end {t["edge"]:4.0f}  module {t["module"]:5.0f}  sensor {t["sensor"]:4.0f}  heatsink {t["sink"]:4.0f}  transistor {t["module"]+CH(P):4.0f} C')
def pulse(P,amb,on,off,total,hfan=30,hoff=5,fan_ok=True,dt=1.0,cut=74.,back=65.4,**k):
    """fan starts at 46 C and stops at 37 C on the sensor; bias cut at `cut`"""
    M={h:build(h,**k) for h in{hfan,hoff}}; S={h:la.splu(sp.csc_matrix(sp.diags(m[1]/dt)+m[0])) for h,m in M.items()}
    T=np.zeros(len(M[hoff][1])); fan=False;hot=False;o=dict(first=None,cuts=0,module=0,sensor=0,fan=None); t=0
    while t<total:
        A,C,q,q2,pr,_=M[hfan if fan else hoff]; tx=(t%(on+off))<on and not hot
        T=S[hfan if fan else hoff].solve(C/dt*T+(P*q if tx else 0)+q2); t+=dt; p=pr(T,amb)
        if fan_ok and p['sensor']>46 and not fan: fan=True; o['fan']=o['fan'] or t
        if p['sensor']<37: fan=False
        if p['sensor']>cut and not hot: hot=True;o['cuts']+=1;o['first']=o['first'] or t; o['atcut']=p['module']
        if p['sensor']<back: hot=False
        o['module']=max(o['module'],p['module']);o['sensor']=max(o['sensor'],p['sensor'])
        if abs(t-60)<dt/2: o['one']=(p['module'],p['sensor'])
    return o
if __name__=='__main__':
    print('Heatsink to air, fan on:',', '.join(f'h={h}: {build(h)[5]:.2f} C/W' for h in(20,30,40)),'; fan off:',f'{build(5)[5]:.2f} C/W')
    P=86; print('\n50 W out, 10 A at 13.6 V: 86 W of heat. Key held down for good, 25 C room')
    show('expected fan and paste',steady(P,25,h=30),P); show('weak airflow',steady(P,25,h=20),P); show('strong airflow',steady(P,25,h=40),P)
    show('thick or poor paste everywhere (3x)',steady(P,25,h=30,r_mod=2e-4,r_case=3e-4),P); show('case only touches the heatsink well at the module',steady(P,25,h=30,r_case=1e-3),P)
    show('heatsink base 5 mm instead of 3',steady(P,25,h=30,base=5),P); show('11 A (100 W of heat), weak air, poor paste',steady(100,25,h=20,r_mod=2e-4,r_case=3e-4),100)
    show('2x paste under the block only',steady(P,25,h=30,r_mod=1.4e-4),P)
    print('\nThe same at 35 C'); show('expected',steady(P,35,h=30),P); show('weak airflow, poor paste',steady(P,35,h=20,r_mod=2e-4,r_case=3e-4),P)
    print('\n80 W out, 12.75 A at 13.6 V: 93 W of heat at the datasheet current, 25 C'); show('expected',steady(93,25,h=30),93)
    print('\nOver time, with the fan and the 74 C cutoff')
    for n,a in (('key down 30 min, 25 C',dict(on=1800,off=1,total=1800,amb=25)),('key down 30 min, 35 C',dict(on=1800,off=1,total=1800,amb=35)),('FT8, 13 s on 17 off, 30 min, 25 C',dict(on=13,off=17,total=1800,amb=25)),
        ('fan dead, key down, 25 C',dict(on=1800,off=1,total=1800,amb=25,fan_ok=False)),('fan dead, poor paste, key down, 25 C',dict(on=1800,off=1,total=1800,amb=25,fan_ok=False,r_mod=2e-4,r_case=3e-4)),
        ('fan dead, cutoff failed, 85 C switch only',dict(on=1800,off=1,total=1800,amb=25,fan_ok=False,cut=85.,back=70.)),
        ('fan dead, FT8, 25 C',dict(on=13,off=17,total=3600,amb=25,fan_ok=False))):
        o=pulse(P,**a); c=f'first cut at {o["first"]:.0f} s with the module at {o["atcut"]:.0f} C' if o['first'] else 'never cuts'
        print(f'  {n:46s} fan on at {o["fan"] or 0:.0f} s; after 1 min module {o["one"][0]:.0f}, sensor {o["one"][1]:.0f}; hottest module {o["module"]:.0f}, sensor {o["sensor"]:.0f}; {c}')
