import numpy as np
# LM35 (10 mV/C, sources only) -> 10k load, 2k -> SENSE; comparators open collector, pull-ups 10k to 5 V
N=['O','S','A','F','H','RH','GL','GF','BE']
def solve(T,out,fault=None,v5=5.,ib=0.):
    A=np.zeros((9,9));b=np.zeros(9)
    def r(a,c,R):
        for p,q in((a,c),(c,a)):
            if isinstance(p,str):
                i=N.index(p);A[i,i]+=1/R
                if isinstance(q,str):A[i,N.index(q)]-=1/R
                else:b[i]+=q/R
    if fault=='short': r('O',0.,.01)
    elif fault is None: r('O',max(T,2)*.01,.1)
    r('O',0.,1e4);r('O','S',2e3);r('S','A',1e4);r('F',0.,1e4);r('A','GL',620e3)
    r('RH',v5,1e4);r('RH',0.,1580);r('RH','H',1e4);r('H','BE',620e3)
    for k in('GL','GF','BE'): r(k,v5,1e4)
    for k in('S','A','F'): b[N.index(k)]+=ib
    b[N.index('S')]+=ib
    for k,o in(('GL',out[0]),('GF',out[1]),('BE',out[2] or out[3])):
        if o: r(k,.15,30.)
    return dict(zip(N,np.linalg.solve(A,b)))
D=lambda a,v5:v5*a/(1e4+a)
def settle(T,st,**k):
    v5=k.get('v5',5.);os=k.pop('os',0.)
    for _ in range(40):
        v=solve(T,st,**k);new=(v['A']+os<D(976,v5),True,v['H']+os<v['S'],v['S']+os<D(56,v5))
        if new==st:return st,v
        st=new
    return 'OSC',v
for nm,k in(('nominal',{}),('5 V low 4.8',dict(v5=4.8)),('5 V high 5.2',dict(v5=5.2)),('comparator offset +7mV',dict(os=.007)),('offset -7mV',dict(os=-.007))):
    st=(True,True,False,True);ev=[]
    for T in list(np.arange(0,95,.1))+list(np.arange(95,0,-.1)):
        s,v=settle(T,st,**dict(k));assert s!='OSC',T
        for i,q in((0,'fan'),):
            if s[i]!=st[i]:ev.append(f"{q} {'off' if s[i] else 'on'} {T:.1f}")
        a,b=(not(s[2] or s[3])),(not(st[2] or st[3]))
        if a!=b:ev.append(f"bias {'on' if a else 'CUT'} {T:.1f}")
        st=s
    print(nm,ev)
for f in('open','short'):
    for ib in(0,250e-9):
        for os in(-.007,.007):
            for s0 in((True,)*4,(False,)*4,(False,False,True,False)):
                s,v=settle(50,s0,fault=f,ib=ib,os=os);print(f,ib,os,'OSC' if s=='OSC' else 'bias '+('ON !!' if not(s[2] or s[3]) else 'cut'),round(v['S']*1000),'mV',end=' | ')
    print()
