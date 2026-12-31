#!/usr/bin/env python3
"""One fault at a time in the control circuits: every part open, shorted, and chip outputs stuck.
Same netlist and models as control.py. Each fault is run three ways: a normal key press, a key press that heats up to 95 C, and a key press into a bad antenna.
  python3 faults.py            all faults, summary
  python3 faults.py -v         also lists the harmless ones"""
import sys,re
import control as C
from control import N,parts,deck,run,cross,at,peak,low
W=['v(PTT_N)','v(TX_ON)','v(COIL_N)','v(SEQ)','v(VGG)','v(5V_TX)','v(5V_RX)','v(BIAS_EN)','v(p5V)','v(p12V)','i(lk1)','v(SENSE)']
SKIP=C.RF|{'L4','L8','L9','L13','L14','L15'}
def opened(o,ref,node):
    """moves one pin of a part to its own node. A floating gate may drift either way, so it is held with 100 Mohm by the caller."""
    x=[]; new=f'open_{ref}'
    for l in o:
        t=l.split()
        if t and re.fullmatch(rf'(M|CG|CM|R|LK|RK|B|D)?{ref}[abx]?',t[0]):
            t[1:]=[new if a==node else a for a in t[1:]]; l=' '.join(t)
        x.append(l)
    return x,new
def faults():
    F=[]
    for r,(v,_) in sorted(parts.items(),key=lambda q:(re.sub(r'\d','',q[0]),int(re.sub(r'\D','',q[0]) or 0))):
        if r in SKIP or r[0] in 'JUT' or r.startswith(('RV','SW','DC','K','F')): continue
        if r[0] in 'RCDL' :
            p=[N(r,q) for q in C.P[r]]; p=[q for q in p if not q.startswith('unconnected')]
            if len(set(p))<2 or not any(re.match(rf'{r}\b',l) for l in BASE): continue
            F+=[(r,'open',('drop',r)),(r,'short',('short',p[0],p[1]))]
        if r[0]=='Q':
            g,s,d=N(r,1),N(r,2),N(r,3)
            F+=[(r,'drain-source short',('short',d,s)),(r,'gate-source short',('short',g,s)),(r,'gate-drain short',('short',g,d)),(r,'drain open',('open',r,d,None)),
                (r,'gate open, drifts low',('open',r,g,'0')),(r,'gate open, drifts high',('open',r,g,'p5V'))]
            if s!='0': F.append((r,'source open',('open',r,s,None)))
    for sec,ou in (('fan','1'),('heat','14'),('sensor check','13')): F+=[('U10',f'{sec} output stuck low',('short',N('U10',ou),'0')),('U10',f'{sec} output never pulls low',('dropx','BU10'+{'1':'a','14':'c','13':'d'}[ou]))]
    F+=[('U8','output stuck low',('short',N('U8',1),'0')),('U8','output never pulls low',('dropx','BU8a')),('U6','input-output short',('short',N('U6',1),N('U6',3))),('U6','dead',('dropx','BU6o')),
        ('U9','output open',('dropx','BU9')),('U9','output shorted to ground',('short',N('U9',3),'0')),('U9','output shorted to 5 V',('short',N('U9',3),'p5V')),
        ('SW2','stuck closed',('short',N('SW2',1),N('SW2',2))),('SW2','stuck open',('dropx','SSW2')),
        ('RV1','top end open',('dropx','RRV1a') if any(l.startswith('RRV1a') for l in BASE) else ('dropx','RV1a')),('RV1','bottom end open',('dropx','RV1b')),('RV1','wiper open',('open2','RV1',N('RV1',2))),
        ('RV2','top end open',('dropx','RV2a')),('RV2','bottom end open',('dropx','RV2b')),('RV2','wiper open',('open2','RV2',N('RV2',2))),
        ('K1','coil open',('swap','LK1 ','k1x','k1y')),('K1','coil shorted',('short',N('K1','A1'),N('K1','A2'))),('K2','coil open',('dropx','LK2')),('F2','blown',('dropx','RF2'))]
    for u in('U10','U8'):                                  # solder bridges between neighbouring pins
        n=len(C.P[u]); h=n//2
        for a in list(range(1,h))+list(range(h+1,n)):
            p,q=N(u,a),N(u,a+1)
            if p!=q and not(p.startswith('unc') or q.startswith('unc')): F.append((u,f'bridge pins {a}-{a+1}',('short',p,q)))
    return F
def real(o):
    """adds what control.py leaves out: an unswitched relay reflects everything, but only while there is drive; and the 85 C switch opens"""
    x=[]
    for l in o:
        if l.startswith('BREF '): l=f'BREF rx 0 V=max(V(crefl),2.0*(0.5-0.5*tanh(((V(k1x)-V({N("K1","A2")}))/360-0.016)*2000)))*min(1.2,max(0,(V(VGG)-3)/1.4))*(0.5+0.5*tanh((V(5V_TX)-2.5)*4))'
        if l.startswith('RSW2 '): x+=['Bsw2 csw2 0 V=0.5-0.5*tanh((V(temp)-85)*2)']; l=f'SSW2 {N("SW2",1)} {N("SW2",2)} csw2 0 SWM'
        x.append(l)
    return x+EXTRA+['RK1Y k1y 0 1g']
EXTRA=[]
def apply(o,f):
    k=f[0]; o=real(o)
    if k=='short': return o+[f'RFLT {f[1]} {f[2]} 50m']
    if k=='drop': return [l for l in o if not re.match(rf'{f[1]}\b',l)]
    if k=='swap': return [l.replace(f[2],f[3]) if l.startswith(f[1]) else l for l in o]
    if k=='dropx': return [l for l in o if not l.startswith(f[1]+' ')]
    if k=='open':
        o,new=opened(o,f[1],f[2]); return o+[f'RFLT {new} {f[3] or "0"} {"100meg" if f[3] else "1g"}',f'CFLT {new} 0 10p']
    if k=='open2':                                         # wiper lifts: both halves meet, but no longer reach the wiper's net
        o=[(' '.join('wip' if a==f[2] else a for a in l.split()) if re.match(f[1]+'[ab] ',l) else l) for l in o]; return o+[f'RFLT {f[2]} 0 1g']
    return o
A0,A1,TE=.35,.7,1.15
SC=dict(normal=(dict(cptt=f'0 0 {A0} 0 {A0+1e-5} 1 {A1} 1 {A1+1e-5} 0'),TE),
    hot=(dict(cptt=f'0 0 {A0} 0 {A0+1e-5} 1',temp='0 25 .55 25 .75 95'),1.0),
    swr=(dict(cptt=f'0 0 {A0} 0 {A0+1e-5} 1',crefl='0 .5 .6 .5 .60001 1.9'),1.0))
def frac(r,w,l,a,b,up=True):
    t=r['t'];v=r[w];return sum(t[j]-t[j-1] for j in range(1,len(t)) if a<t[j]<=b and (v[j]>l)==up)/(b-a)
def one(j):
    ref,what,f=j; res={}
    for s,(src,te) in SC.items():
        o,_,st=deck(src,te); o=apply(o,f)
        try: res[s]=run((o,te,st),W)
        except SystemExit: res[s]=None
    n=res['normal']; bad=[];note=[]
    if n is None: return ref,what,['NOT SOLVED'],[]
    g,ik='v(VGG)','i(lk1)'
    T=n['t']
    if frac(n,g,3,.1,A0)>.01: bad.append('BIASED WHILE NOT KEYED')
    elif frac(n,g,3,A1+.1,TE)>.01: bad.append('bias stays on after release')
    m=sum(T[j]-T[j-1] for j in range(1,len(T)) if T[j]>.05 and n[g][j]>3 and n[ik][j]<.012)   # relay coil holds down to about 1/3 of its 33 mA
    if m>1e-3: bad.append(f'biased with the relay not pulled in for {m*1e3:.0f} ms')
    md=sum(T[j]-T[j-1] for j in range(1,len(T)) if T[j]>.05 and n[g][j]>3 and n[ik][j]<.012 and n['v(5V_TX)'][j]>2.5)
    if md>1e-3: bad.append(f'of that with drive: {md*1e3:.0f} ms')
    c=cross(n,ik,.024,True,A0-.001); b=cross(n,g,3,True,A0)
    if b and c and b-c<.012: bad.append(f'bias only {max(0,(b-c)*1e3):.0f} ms after the relay (needs 15)')
    x=cross(n,g,3,False,A1); y=cross(n,ik,.012,False,A1)
    if x and y and y<x: bad.append(f'relay drops {(x-y)*1e3:.1f} ms before the bias')
    pk=peak(n,g,.05,TE)
    if pk>5.5: bad.append(f'VGG reaches {pk:.1f} V (module limit 5.5)')
    p5=peak(n,'v(p5V)',.05,TE)
    if p5>5.6: bad.append(f'5 V rail at {p5:.1f} V')
    o2=sum(T[j]-T[j-1] for j in range(1,len(T)) if T[j]>.05 and n['v(5V_TX)'][j]>2.5 and n['v(5V_RX)'][j]>2.5)
    if o2>5e-3: bad.append(f'both amplifier supplies on together ({o2*1e3:.0f} ms)' if o2<.3 else 'transmit and receive amplifiers on together')
    if frac(n,ik,.024,.1,A0)>.5: bad.append('relay pulled in while not keyed')
    if frac(n,g,3,A0+.15,A1)<.5: note.append('no power out')
    if frac(n,'v(5V_TX)',2.5,A0+.1,A1)<.5: note.append('no drive')
    if frac(n,'v(5V_RX)',2.5,.1,A0)<.5: note.append('no receive')
    h,s=res['hot'],res['swr']
    dead='no power out' in note
    if not dead:
        if h is None: note.append('hot run not solved')
        elif frac(h,g,3,.85,1.)>.05: bad.append('HEAT CUTOFF LOST')
        if s is None: note.append('SWR run not solved')
        elif (q:=frac(s,g,3,.75,1.))>.35: bad.append(f'SWR TRIP LOST (biased {q*100:.0f} %)')
    return ref,what,bad,note
def main():
    global BASE
    sys.stdout.reconfigure(line_buffering=True)
    BASE=deck({},1)[0]; F=faults()
    EXTRA.extend(a for a in sys.argv[1:] if ' ' in a)
    if EXTRA: print('WITH',EXTRA)
    only=[a for a in sys.argv[1:] if a[0]!='-' and ' ' not in a]; F=[f for f in F if not only or f[0] in only]
    base=one(('none','no fault',('none',))); print('No fault:',base[2] or 'all good',base[3])
    R=C.pmap(one,F); hard=[r for r in R if any(not b.endswith('LOST') and 'LOST' not in b for b in r[2])]; lat=[r for r in R if r not in hard and r[2]]
    print(f'{len(R)} faults. {len(hard)} do something wrong at once, {len(lat)} only disable a protection, {len(R)-len(hard)-len(lat)} are harmless or just stop it working.')
    print('\n== Wrong at once'); [print(f'  {a:4s} {b:32s} {"; ".join(c+d)}') for a,b,c,d in hard]
    print('\n== Protection lost, nothing else to notice'); [print(f'  {a:4s} {b:32s} {"; ".join(c+d)}') for a,b,c,d in lat]
    if '-v' in sys.argv: print('\n== The rest'); [print(f'  {a:4s} {b:32s} {"; ".join(d) or "works as normal"}') for a,b,c,d in R if not c]
if __name__=='__main__': main()
