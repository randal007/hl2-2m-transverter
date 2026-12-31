"""The three bandpass filters and the output filter with the real board's tracks, pads and coil positions added.
  python3 board_extract.py board_rf.json                     (KiCad's Python)
  uv run --with numpy --with scipy python board_rf.py        [bpf] [tol] [out]"""
import numpy as np, json, os, sys, math, functools, multiprocessing
from scipy.optimize import minimize
import coils, fs
H=os.path.dirname(os.path.abspath(__file__)); NETS=json.load(open(os.path.join(H,'board_rf.json')))
C0=2.998e8; QC,QT,QL=400,300,110                                   # capacitor, trimmer, coil quality (assumed)
SN='Net-({})'.format
@functools.lru_cache(None)
def line(w,g,near):
    """series L (H/mm) and shunt C (F/mm) of a track: width w, gap g to the ground beside it, ground 0.2 mm (near) or 1.5 mm below"""
    h=.2 if near else 1.5; d=.05; w=max(.1,round(w/d)*d); W=8 if near else 14; e=2*round(w/2/d)*d/2
    co=[(-e,e)]+([(-W/2+.2,-e-g),(e+g,W/2-.2)] if g<3 else [])
    C,L=fs.cmat(co,h,4.4,W=W,top=3 if near else 6,d=d)
    Cv0=np.linalg.inv(L)*fs.MU*fs.E0; return fs.MU*fs.E0/Cv0[0,0]*1e-3,C[0,0]*1e-3
class Ckt:
    """nodes, shunt/series parts and coupled coils; solved by nodal analysis at one frequency"""
    def __init__(s): s.n={};s.R=[];s.coil=[]
    def node(s,k): return -1 if k=='gnd' else s.n.setdefault(k,len(s.n))
    def add(s,a,b,kind,*v): s.R.append((s.node(a),s.node(b),kind,v))
def pads(net): return NETS[net]['pads']
def build(names,comps,ports,ideal=False):
    """names: nets in the path. comps: {ref:(kind,value name)}. ports: [(ref,pin)]"""
    k=Ckt(); at={}
    for nm in names:
        N=NETS[nm]; tr=[t for t in N['tr'] if t['l']=='F.Cu']; P=N['pads']
        pts=[p['at'] for p in P]+[t['a'] for t in tr]+[t['b'] for t in tr]
        def key(q,e=.05):
            for p in P:
                if abs(q[0]-p['at'][0])<=p['w']/2+e and abs(q[1]-p['at'][1])<=p['h']/2+e: return (p['ref'],p['pin'])
            for o in sorted({tuple(x) for x in pts}):
                if math.dist(o,q)<.3: return (nm,o)
        for p in P: at[(p['ref'],p['pin'])]=p; k.node((p['ref'],p['pin']))
        if ideal:
            for p in P[1:]: k.add((P[0]['ref'],P[0]['pin']),(p['ref'],p['pin']),'L',1e-13,1e3)
            continue
        for p in P:
            w,h=sorted((p['w'],p['h'])); k.add((p['ref'],p['pin']),'gnd','C',line(round(w,1),.5,p['in1'])[1]*h,1e4)
        for p in P:                                                    # a pad reached only by a track's round end
            if any(key(q)==(p['ref'],p['pin']) for t in tr for q in(t['a'],t['b'])): continue
            for t in tr:
                for q in(t['a'],t['b']):
                    if max(abs(q[0]-p['at'][0])-p['w']/2,abs(q[1]-p['at'][1])-p['h']/2)<t['w']/2: k.add((p['ref'],p['pin']),key(q),'L',2e-10,60)
        for t in tr:
            a,b=np.array(t['a']),np.array(t['b']); L=math.dist(a,b)
            if L<1e-3: continue
            on=[(0.,tuple(t['a'])),(1.,tuple(t['b']))]
            for q in pts:                                              # anything that touches the track part way along joins it there
                v=np.array(q)-a; u=float(v@(b-a)/L/L)
                if 0<u<1 and abs(v[0]*(b-a)[1]-v[1]*(b-a)[0])/L<t['w']/2: on.append((u,tuple(q)))
            on=sorted(set(on))
            g=[x for x in t['gap'] if x<3]; g=round(min(3,np.mean(g)),1) if g else 3.
            l,c=line(t['w'],g,t['in1']>.5)
            for (u,qu),(v,qv) in zip(on,on[1:]):
                p,q=key(qu),key(qv)
                if p==q: continue
                if (v-u)*L<.05: k.add(p,q,'L',2e-11,60); continue
                k.add(p,q,'L',l*L*(v-u),60); k.add(p,'gnd','C',c*L*(v-u)/2,60); k.add(q,'gnd','C',c*L*(v-u)/2,60)
    for r,(kind,val) in comps.items():
        ends=[q for q in at if q[0]==r]; a=ends[0]; b=ends[1] if len(ends)>1 else 'gnd'; esl=(0 if ideal else {'C':.6e-9,'T':1.0e-9,'coil':0}[kind])
        if b=='gnd' and not ideal: esl+=1.2e-9 if kind=='coil' else .7e-9        # path to the ground vias
        if kind=='coil': k.coil.append((r,k.node(a),k.node(b),val,esl)); 0 if ideal else k.add(a,b,'C',.35e-12,100)
        else: k.add(a,b,'S',val,esl,QC if kind=='C' else QT)
    k.port=[k.node(p) for p in ports]; return k
def solve(k,V,f,Lm,Ql=QL,z=(50,50)):
    """V: part values by name; Lm: coil matrix (H) in k.coil order. Returns S21, S11 in dB"""
    out=[]
    for fr in f:
        w=2*np.pi*fr; n=len(k.n); m=len(k.coil); A=np.zeros((n+m,n+m),complex)
        for a,b,kd,v in k.R:
            if kd=='C': y=1j*w*v[0]*(1-1j/v[1])
            elif kd=='L': y=1/(1j*w*v[0]*(1-1j/v[1]))
            else: c=V[v[0]]; y=1/((1/(1j*w*c))*(1+0j)+1/(w*c*v[2])+1j*w*v[1])
            for p,q in((a,b),(b,a)):
                if p>=0:
                    A[p,p]+=y
                    if q>=0: A[p,q]-=y
        for i,(r,a,b,nm,esl) in enumerate(k.coil):
            for p,s in((a,1),(b,-1)):
                if p>=0: A[p,n+i]+=s; A[n+i,p]+=s
            for j in range(m): A[n+i,n+j]-=1j*w*Lm[i,j]
            A[n+i,n+i]-=1j*w*esl+w*Lm[i,i]/Ql
        p,q=k.port; A[p,p]+=1/z[0]; A[q,q]+=1/z[1]; B=np.zeros(n+m,complex); B[p]=2/z[0]*np.sqrt(z[0]); x=np.linalg.solve(A,B)
        out.append((abs(x[q])/np.sqrt(z[1]),abs(x[p]/np.sqrt(z[0])-1)))
    return 20*np.log10(np.array(out).T+1e-9)
F={1:dict(nets=[SN('U1-RF'),SN('C1-Pad2'),SN('C4-Pad2'),SN('C10-Pad1'),SN('C10-Pad2'),SN('U2-IN')],p=(('U1','3'),('U2','1')),c='C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 C11',l='L1 L2 L3'),
   2:dict(nets=['/TX_A',SN('C16-Pad2'),SN('C19-Pad2'),SN('C22-Pad2'),SN('C25-Pad2')],p=(('C15','2'),('C25','2')),c='C16 C17 C18 C19 C20 C21 C22 C23 C24 C25',l='L5 L6 L7'),
   3:dict(nets=[SN('C35-Pad2'),SN('C36-Pad2'),SN('C39-Pad2'),SN('C42-Pad2'),SN('U5-RF')],p=(('C35','2'),('U5','3')),c='C36 C37 C38 C39 C40 C41 C42 C43 C44 C45',l='L10 L11 L12')}
NOM=dict(zip('e s1 a k s2 b k2 s3 c e2 blk'.split(),(8.2e-12,12e-12,6e-12,2.4e-12,15e-12,6e-12,2.4e-12,12e-12,6e-12,8.2e-12,1e-9)))
import subprocess
COILPOS={r:None for i in F.values() for r in i['l'].split()}
def filt(i,ideal=False):
    d=F[i]; refs=d['c'].split(); nm='e s1 a k s2 b k2 s3 c e2 blk'.split()
    c={r:('T' if n in 'abc' else 'C',n) for r,n in zip(refs,nm)}; c.update({r:('coil',f'L{j}') for j,r in enumerate(d['l'].split())})
    k=build(d['nets'],c,d['p'],ideal); k.pos=[COIL[r] for r in d['l'].split()]; return k
COIL={}
for nt in NETS.values():
    for p in nt['pads']:
        if p['ref'] in COILPOS or p['ref'] in('L16','L17'): COIL.setdefault(p['ref'],{})[p['pin']]=p['at']
def wire(ref,c):
    a,b=np.array(COIL[ref]['1']),np.array(COIL[ref]['2']); m=(a+b)/2; p=coils.path(c); t=np.arctan2(*(b-a)[::-1]); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); p[:,:2]=p[:,:2]@R.T+m; return p
def Lmat(refs,c,L0,couple=True):
    W=[wire(r,c) for r in refs]; A=np.diag(np.array(L0,float))
    for i in range(len(refs)):
        for j in range(i): A[i,j]=A[j,i]=(coils.M(W[i],W[j]) if couple else 0)*1.
    return A
fb=np.array([144,145,146,147,148])*1e6; fw=np.array([88,101,116,174,202])*1e6
ALT={'now: 12/15/12 pF':{},'before: 15/20/15 pF':dict(s1=15e-12,s2=20e-12,s3=15e-12)}
def tune(k,V,Lm,x0=(6,6,6)):
    """turns the three trimmers for the least loss across 144 to 148 MHz, as the guide does"""
    def cost(x):
        c=np.clip(x,3,10); q={**V,'a':c[0]*1e-12,'b':c[1]*1e-12,'c':c[2]*1e-12}; a,r=solve(k,q,fb[::2],Lm); return -a.min()+.05*np.maximum(0,r+12).sum()+5*np.abs(x-c).sum()
    best=None
    for s in (x0,(4,4,4),(8.5,8.5,8.5)):
        r=minimize(cost,s,method='Nelder-Mead',options=dict(xatol=.02,fatol=.003,maxiter=220,initial_simplex=np.array([s]+[[s[j]+(1.5 if j==i else 0) for j in range(3)] for i in range(3)])))
        if best is None or r.fun<best.fun: best=r
        if best.fun<3: break
    x=np.clip(best.x,3,10); q={**V,'a':x[0]*1e-12,'b':x[1]*1e-12,'c':x[2]*1e-12}; return x,q
def bpf():
    print('Coil 3 turns, 5 mm inside, 5 mm long over the ground plane: %.1f nH; the design says 39'%(coils.L(coils.FC)*1e9))
    for i in F:
        for nm,idl,L0,cp in(('ideal layout, trimmers to 10 pF',True,39,False),('real board, 39 nH coils',False,39,True),('real board, coils as wound',False,coils.L(coils.FC)*1e9,True),('real board, coils stretched to 35 nH',False,35,True)):
            k=filt(i,idl); refs=F[i]['l'].split(); Lm=Lmat(refs,coils.FC,[L0*1e-9]*3,cp); x,q=tune(k,NOM,Lm); a,r=solve(k,q,fb,Lm); s,_=solve(k,q,fw,Lm)
            print(f'  filter {i}, {nm:37s} trimmers {x[0]:4.1f} {x[1]:4.1f} {x[2]:4.1f} pF; loss {-a.max():.1f} to {-a.min():.1f} dB; match {-r.max():4.1f} dB; at 88/101/116/174/202 MHz '+' '.join(f'{v:.0f}' for v in s)+(f'; coil coupling k12 {Lm[0,1]/Lm[0,0]*100:+.2f} %, k13 {Lm[0,2]/Lm[0,0]*100:+.2f} %' if cp else ''))
def onetol(j):
    i,sd,L0,spread,alt,stray=j; g=np.random.default_rng(sd); k=filt(i); refs=F[i]['l'].split(); N={**NOM,**ALT[alt]}
    if stray!=1: k.R=[(a,b,kd,(v[0]*stray,v[1])) if kd in'CL' and v[0]<1e-8 else (a,b,kd,v) for a,b,kd,v in k.R]
    V={n:v*(1+g.uniform(-.05,.05)) if n not in('k','k2') else v+g.uniform(-.1e-12,.1e-12) for n,v in N.items()}
    Lm=Lmat(refs,coils.FC,[L0*1e-9*(1+g.uniform(-spread,spread)) for _ in range(3)]); x,q=tune(k,V,Lm); a,r=solve(k,q,fb,Lm); return -a.min(),-r.max(),x
def tol(n=80):
    print(f'\nParts at random within 5 % (2.4 pF within 0.1 pF), coils within 5 %, trimmers then tuned; {n} boards each')
    with multiprocessing.get_context('fork').Pool(8) as p:
        for alt in ALT:
            for L0 in (39,37,35,33):
              for stray in((.7,1,1.3) if L0==39 or (L0==35 and alt[0]=='b') else (1,)):
                R=p.map(onetol,[(1+s%3,s,L0,.05,alt,stray) for s in range(n)]); w=np.array([r[0] for r in R]); lo=np.mean([min(r[2])<3.15 for r in R]); hi=np.mean([max(r[2])>9.85 for r in R])
                print(f'  {alt:24s} coils {L0} nH, stray x{stray:3.1f}: worst-edge loss {np.median(w):.1f} dB typical, {np.percentile(w,90):.1f} worst tenth; trimmer at minimum stop {lo*100:3.0f} %, at maximum {hi*100:3.0f} %; average setting {np.mean([r[2] for r in R]):.1f} pF')
def out():
    print('\nOutput filter, module lead to coupler'); nets=[SN('U7-RF_OUT'),SN('C66-Pad1'),SN('DC1-IN')]
    c=dict(C64=('C','p10'),C65=('C','p10'),C66=('C','p15'),C67=('C','p15'),C68=('C','p18'),C69=('C','p15'),C70=('C','p15'),L16=('coil','L0'),L17=('coil','L1')); V=dict(p10=10e-12,p15=15e-12,p18=18e-12)
    h=np.array([144,146,148,288,296,432,444])*1e6
    for nm,idl,L0,cp in(('real board, coils as wound (10 mm)',False,coils.L(coils.OC)*1e9,True),('real board, 63 nH (5 % high)',False,63,True),('real board, 60 nH',False,60,True),('real board, 57 nH (5 % low)',False,57,True),('before: 15 pF, 63.6 nH',False,63.6,True)):
        V['p10']=(15e-12 if nm[0]=='b' else 10e-12); k=build(nets,c,(('U7','4'),('DC1','1')),idl); Lm=Lmat(['L16','L17'],coils.OC,[L0*1e-9]*2,cp); a,r=solve(k,V,h,Lm,Ql=180)
        print(f'  {nm:30s} loss {-a[:3].max():.2f} to {-a[:3].min():.2f} dB, match {" ".join(f"{-v:.0f}" for v in r[:3])} dB at 144/146/148; 2nd harmonic {-a[3:5].max():.0f} dB down, 3rd {-a[5:].max():.0f}'+(f'; coil coupling {Lm[0,1]/Lm[0,0]*100:+.2f} %' if cp else ''))
if __name__=='__main__':
    A=dict(bpf=bpf,tol=tol,out=out)
    for a in sys.argv[1:] or A: A[a]()
