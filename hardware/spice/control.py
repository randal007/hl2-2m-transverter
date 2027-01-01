#!/usr/bin/env python3
"""SPICE runs of the control circuits (sequencer, module bias, heat cutoff, SWR trip, fan, supplies).
The netlist is read from transverter.kicad_sch, so it follows the real design. Needs ngspice.
Models are simplified: datasheet limits, not maker's SPICE models. RF is not simulated here.
  python3 control.py            all runs
  python3 control.py key swr    only those runs
  python3 control.py R31=100k   the same with other part values"""
import sys,os,re,types,shutil,multiprocessing,subprocess,tempfile,random,bisect
sys.modules.setdefault('numpy',types.ModuleType('numpy'))
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','scripts'))
import verify as V
parts,pn,err=V.load(os.path.join(H,'..','transverter','transverter.kicad_sch')); assert not err,err
P={}
for (r,p),n in pn.items(): P.setdefault(r,{})[p]='0' if n=='GND' else re.sub(r'\W','p',n)
N=lambda r,p:P[r][str(p)]
SI=dict(p=1e-12,n=1e-9,u=1e-6,m=1e-3,k=1e3,R=1)
def num(v): m=re.match(r'([\d.]+)\s*([pnumkR]?)',v); return float(m[1])*SI.get(m[2],1)
RF=set('R59 C100 C101 C105 L21 L22 L23 L24 R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 R13 R22 R23 R26 R27 R48 R49 R50 R51 R52 L16 L17 L19 L20 C89 C90 C85 C86 C87 C91 C92 C99 C59'.split())
CAPS_BIG={'C54':.05,'C63':.8,'C82':.4}          # electrolytics: series resistance, ohm
VALS={}                                                       # trial values, e.g. R31=100k on the command line
TYP=dict(vn=1.7,vq5=1.05,vp=.9,sink=16e-3,seqc=1,vggc=1,coilc=1,rtol=1,v5=5.0,bat=1)
def deck(sources,tstop,k={},amps=True,bleed=False,trim=.88,swr=.8,fan=True,sw2=True,sensor=True,relays=True,leak=False,extra='',step=20e-6):
    k={**TYP,**k}; o=['* control',f'.param T0=0']
    for r,(v,_) in parts.items():
        v=VALS.get(r,v)
        if r in RF or r in('L4','L8','L9','L13','L14','L15'): continue
        if re.match(r'C\d',r):
            a,b=N(r,1),N(r,2)
            if '0' not in(a,b) and r!='C53': continue
            if re.match(r'n\d+$',a) and r in 'C1 C2 C3 C5 C6 C8 C9 C17 C18 C20 C21 C23 C24 C37 C38 C40 C41 C43 C44 C46 C47 C49 C50 C51 C64 C65 C66 C67 C68 C69 C70 C73 C74'.split(): continue
            if a in('LO_TX','LO_RX'): continue
            x=num(v)*{'C76':k['seqc'],'C77':k['vggc'],'C75':k['coilc']}.get(r,1)
            if r in CAPS_BIG: o+=[f'{r} {a} {r}x {x:g}',f'R{r}x {r}x {b} {CAPS_BIG[r]}']
            else: o+=[f'{r} {a} {r}x {x:g}',f'R{r}x {r}x {b} 5m']
        elif re.match(r'R\d',r): o.append(f'{r} {N(r,1)} {N(r,2)} {num(v)*(k["rtol"] if r in("R31",) else 1):g}')
        elif r=='L18': o+=[f'L18 {N(r,1)} L18x 10u',f'RL18 L18x {N(r,2)} .1']
        elif r[0]=='Q': o+=[f'M{r} {N(r,3)} {N(r,1)} {N(r,2)} {N(r,2)} {"P3401" if "3401" in v else "N3400" if "3400" in v else "N7002"} L=1u W=1u']+([f'CG{r} {N(r,1)} {N(r,2)} 600p',f'CM{r} {N(r,1)} {N(r,3)} 60p'] if 'AO' in v else [f'CG{r} {N(r,1)} {N(r,2)} 40p'])
        elif r in('D1','D2','D8','D10','D13'): o.append(f'{r} {N(r,1)} {N(r,3)} BAT54')
        elif r in('D9','D11'): o.append(f'{r} {N(r,2)} {N(r,1)} SS14')
        elif r=='D3': o.append(f'D3 0 {N(r,1)} TVS')
        elif r in('D4','D5'): o.append(f'{r} {N(r,2)} {N(r,1)} LED')
    # supplies: 13.8 V bench supply, 1 m of lead
    o+=['Lsup sup s1 1u','Rsup s1 '+N('F1',1)+' 25m',f'RF1 {N("F1",1)} {N("F1",2)} 5m',f'RF2 {N("F2",1)} f2x 40m',f'VF2 f2x {N("F2",2)} 0',
        f'SSW1 {N("SW1",1)} {N("SW1",2)} csw 0 SWM']
    def reg(r,nm):          # 7805: 1.9 V dropout, 1.5 A limit
        i,ou=N(r,1),N(r,3); o.append(f'B{nm}o {i} {ou} I=1.5*(0.5+0.5*tanh(40*(V({nm}t)-V({ou}))-2))'); o.extend([f'B{nm}t {nm}y 0 V={k["v5"]}+0.01-ln(1+exp(min(60,({k["v5"]}+1.9-V({i}))*8)))/8',f'R{nm}t {nm}y {nm}t 1k',f'C{nm}t {nm}t 0 2n']); o.append(f'B{nm}q {i} 0 I=5m*min(1,max(0,V({i})/3))'); o.append(f'D{nm}r {ou} {i} RECT')
    reg('U6','U6')
    # comparators: open collector, sink current limited, about 1 us slow
    def cmp(nm,p,n,ou,vc): o.extend([f'B{nm}i {nm}i 0 V=(0.5-0.5*tanh((V({p})-V({n}))*2000))*(0.5+0.5*tanh((V({vc})-2)*10))',f'R{nm} {nm}i {nm}x 1k',f'C{nm} {nm}x 0 1n',f'B{nm} {ou} 0 I={k["sink"]:g}*V({nm}x)*tanh(V({ou})/.15)'])
    cmp('U10a',N('U10',7),N('U10',6),N('U10',1),N('U10',3)); cmp('U10c',N('U10',9),N('U10',8),N('U10',14),N('U10',3)); cmp('U10d',N('U10',11),N('U10',10),N('U10',13),N('U10',3))
    cmp('U8a',N('U8',3),N('U8',2),N('U8',1),N('U8',8))
    if sensor: o.append(f'BU9 0 {N("U9",3)} I=10m*max(0,tanh((min(V(temp)*10m,max(0,V({N("U9",1)})-1.2))-V({N("U9",3)}))*200))')  # LM35: sources up to 10 mA, sinks nothing
    if sw2: o.append(f'RSW2 {N("SW2",1)} {N("SW2",2)} 20m')
    o+=[f'RV1a {N("RV1",1)} {N("RV1",2)} {1000*(1-trim)+1:g}',f'RV1b {N("RV1",2)} {N("RV1",3)} {1000*trim+1:g}',
        f'RV2a {N("RV2",1)} {N("RV2",2)} {1e4*(1-swr/(5*10/37))+1:g}',f'RV2b {N("RV2",2)} {N("RV2",3)} {1e4*swr/(5*10/37)+1:g}']
    if relays: o+=[f'LK1 {N("K1","A1")} k1x .7',f'RK1 k1x {N("K1","A2")} 360',f'LK2 {N("K2","A1")} k2x .3',f'RK2 k2x {N("K2","A2")} 1315']
    if fan: o.append(f'RFAN {N("J8",2)} {N("J8",1)} 60')
    if amps: o+=['RU23 5V_TX 0 25.8','RU4 5V_RX 0 51.5','RU15 5V_RX 0 46.3']    # 97 mA each, U15 108 mA
    if bleed: o+=['RBT 5V_TX 0 2.2k','RBR 5V_RX 0 2.2k']
    o+=['RMT 5V_TX 0 10meg','RMR 5V_RX 0 10meg']                      # a meter
    if leak: o+=[f'RLT 5V_TX p5V 5meg',f'RLR 5V_RX p5V 5meg']
    o+=[f'SPTT {N("J5",1)} 0 cptt 0 SWP',f'R3V3 3V3_X 0 1k']
    # module: draws current once the gate is over 3 V; reflected power follows it
    o+=['BMOD VMOD 0 I=min(1,max(0,(V(VGG)-3)/1.4))*11*min(1,V(VMOD)/12)','BREF rx 0 V=V(crefl)*min(1.2,max(0,(V(VGG)-3)/1.4))',f'RDET rx rd 300',f'DDET rd VREF IDEAL']
    o+=[f'.model N7002 NMOS(level=1 vto={k["vn"]} kp=.3 rs=.3 rd=.9 cbd=25p is=1e-14)',
        f'.model N3400 NMOS(level=1 vto={k["vq5"]} kp=20 rs=10m rd=10m cbd=100p is=1e-13)',
        f'.model P3401 PMOS(level=1 vto={-k["vp"]} kp=10 rs=20m rd=20m cbd=100p is=1e-13)',
        '.model BAT54 D(is=2e-7 n=1.05 rs=1.5 cjo=12p)','.model SS14 D(is=2e-6 n=1.05 rs=40m cjo=150p)','.model RECT D(is=1e-12 rs=50m)','.model TVS D(is=1e-12 rs=20m bv=18.7 ibv=1m)',
        '.model LED D(is=1e-18 n=2 rs=5)','.model IDEAL D(is=1e-9 n=.05 rs=1)','.model SWM SW(vt=.5 vh=.1 ron=20m roff=100meg)','.model SWP SW(vt=.5 vh=.1 ron=5 roff=100meg)']
    nets={n for a in o if a[0]=='M' for n in a.split()[1:4]}-{'0'}; o+=[f'CST{i} {n} 0 10p' for i,n in enumerate(sorted(nets))]   # stray capacitance
    d=dict(sup='0 0 1m 13.8',csw='0 1',cptt='0 0',temp='0 25',crefl='0 0'); d.update(sources)
    o+=[f'V{a} {a} 0 PWL({b})' for a,b in d.items()]
    return o+[extra],tstop,step
FELL=[0]
def run(dk,want):
    """tries again with other solver settings if ngspice gives up; the circuit stays the same"""
    o0,tstop,step=dk
    for opt in('method=gear','method=trap','method=gear reltol=1e-3 cshunt=1e-12','method=trap reltol=1e-2 cshunt=1e-11','method=gear maxord=2 reltol=1e-2 cshunt=1e-10 rshunt=1e9'):
        d=tempfile.mkdtemp(); f=os.path.join(d,'o.txt'); fn=os.path.join(d,'c.cir')
        o=o0+['.options reltol=3e-3 abstol=1e-9 vntol=1e-5 itl4=100 '+opt,f'.tran {step:g} {tstop:g} 0 {step*5:g} uic','.control','set wr_singlescale','set wr_vecnames','run',f'wrdata {f} '+' '.join(want),'.endc','.end']
        open(fn,'w').write('\n'.join(o)+'\n'); p=subprocess.run(['ngspice','-b',fn],capture_output=True,text=True)
        D=[[float(x) for x in l.split()] for l in open(f).read().split('\n')[1:] if l.strip()] if os.path.exists(f) else []
        shutil.rmtree(d)
        if D and D[-1][0]>=tstop*.99: return {'t':[r[0] for r in D],**{w:[r[i+1] for r in D] for i,w in enumerate(want)}}
        FELL[0]+=1
    sys.exit('ngspice could not finish: '+(re.findall('Timestep.*',p.stderr) or [p.stderr[-300:]])[0])
def cross(r,w,lvl,up,t0=0):
    t,v=r['t'],r[w]; i=max(1,bisect.bisect(t,t0))
    for j in range(i,len(t)):
        if (v[j-1]<lvl<=v[j]) if up else (v[j-1]>lvl>=v[j]): return t[j-1]+(lvl-v[j-1])/(v[j]-v[j-1])*(t[j]-t[j-1])
    return None
def at(r,w,t): return r[w][min(len(r['t'])-1,bisect.bisect(r['t'],t))]
def peak(r,w,a,b): return max(v for t,v in zip(r['t'],r[w]) if a<=t<=b)
def low(r,w,a,b): return min(v for t,v in zip(r['t'],r[w]) if a<=t<=b)
ms=lambda x,z=0:'never' if x is None else f'{(x-z)*1e3:.1f} ms'
KEYS=['v(PTT_N)','v(TX_ON)','v(COIL_N)','v(SEQ)','v(VGG)','v(5V_TX)','v(5V_RX)','v(BIAS_EN)','v(p5V)','v(p12V)','i(lk1)']
K0,K1=.4,.6                                                   # key down, key up, seconds
KEY=dict(cptt=f'0 0 {K0} 0 {K0+1e-5} 1 {K1} 1 {K1+1e-5} 0')
def timing(r,a=K0,b=K1):
    c0=cross(r,'v(COIL_N)',6,False,a);g=cross(r,'v(VGG)',3,True,a);x=cross(r,'v(VGG)',3,False,b);c1=cross(r,'v(COIL_N)',6,True,b)
    return dict(coil_on=c0-a,drive_on=(cross(r,'v(5V_TX)',2.5,True,a) or 9)-a,bias_on=(g or 9)-a,relay_time=(g or 9)-c0,rx_off=(cross(r,'v(5V_RX)',1,False,a) or 9)-a,
        drive_off=(cross(r,'v(5V_TX)',1,False,b) or 9)-b,bias_off=(x or b)-b,coil_off=c1-b,margin=c1-(x or b),rx_on=(cross(r,'v(5V_RX)',2.5,True,b) or 9)-b)
def onekey(j): k,tr=j; return {**timing(run(deck(KEY,.85,k,trim=tr),KEYS)),'k':{**k,'trim':tr}}
def pmap(f,J):
    with multiprocessing.get_context('fork').Pool(12) as p: return p.map(f,J)
def key():
    print('\n== Normal key down and up')
    T=timing(run(deck(KEY,.85),KEYS)); print('  typical: ',' '.join(f'{a}={v*1e3:.1f}' for a,v in T.items()),'ms')
    rnd=random.Random(7); B=dict(vn=(1,2.5),vq5=(.65,1.45),vp=(.5,1.3),seqc=(.8,1.1),vggc=(.65,1.1),coilc=(.75,1.1),rtol=(.95,1.05),v5=(4.8,5.2),sink=(6e-3,20e-3))
    J=[]
    for i in range(400):
        ends=i<200; k={a:(rnd.choice(b) if ends else rnd.uniform(*b)) for a,b in B.items()}; tr=rnd.choice((.7,.88,1.0)) if ends else rnd.uniform(.7,1)
        J.append((k,tr))
    R=pmap(onekey,J)
    print(f'  {len(R)} runs, half with every part at one end of its range:')
    for a in T: v=[q[a] for q in R]; print(f'    {a:11s}{min(v)*1e3:7.1f} to {max(v)*1e3:7.1f} ms')
    for a in('relay_time','margin'):
        w=min(R,key=lambda q:q[a]); print('  worst',a,f'{w[a]*1e3:.1f} ms with',{x:round(y,3) for x,y in w['k'].items()})
def power():
    print('\n== Power up and down')
    W=KEYS+['i(vf2)','v(VMOD)']
    for nm,s,t in (('idle, fast supply',dict(sup='0 0 1m 13.8'),.4),('idle, slow supply 200 ms',dict(sup='0 0 200m 13.8'),.6),('SW1 closed onto a live supply',dict(csw='0 0 .1 0 .10001 1'),.5),
        ('PTT held, fast supply',dict(cptt='0 1'),.4),('PTT held, slow supply',dict(sup='0 0 200m 13.8',cptt='0 1'),.6),('PTT held, SW1 closed',dict(csw='0 0 .1 0 .10001 1',cptt='0 1'),.5)):
        for k in({},dict(vn=1.0,vq5=1.45,vp=.5,seqc=.8,vggc=.65)):
            r=run(deck(s,t,k),W,); g=cross(r,'v(VGG)',3,True); c=cross(r,'v(COIL_N)',1,False,.0005 if 'fast' in nm else .002); c=c if peak(r,'i(lk1)',0,t)>.025 else None
            i=cross(r,'i(lk1)',.025,True)
            print(f'  {nm:32s}{"weak" if k else "typ ":5s} highest VGG {peak(r,"v(VGG)",0,t):.2f} V, TX ON {peak(r,"v(TX_ON)",0,t):.2f} V, 5V rail peak {peak(r,"v(p5V)",0.003,t):.2f} V; relay {ms(i)}, bias {ms(g)}')
    for nm,s in (('SW1 off while sending',dict(csw=f'0 1 .5 1 .50001 0')),('supply cut while sending',dict(sup='0 0 1m 13.8 .5 13.8 .502 0'))):
        for k in({},dict(vggc=1.1,vq5=1.45,coilc=.75)):
            r=run(deck({**s,'cptt':'0 0 .3 0 .30001 1'},.7,k),W); x=cross(r,'v(VGG)',3,False,.5);i=cross(r,'i(lk1)',.01,False,.5);d=cross(r,'v(5V_TX)',2.5,False,.5)
            print(f'  {nm}: drive amps off {ms(d,.5)}, bias off {ms(x,.5)}, relay current gone {ms(i,.5)}; VGG peak after {peak(r,"v(VGG)",.5,.7):.2f} V')
    r=run(deck(dict(csw='0 0 .1 0 .1000001 1'),.12,step=1e-6),['i(vf2)','v(p12V)']); t,i=r['t'],r['i(vf2)']
    e=sum((t[j]-t[j-1])*i[j]**2 for j in range(1,len(t)) if .0999<t[j]<.101); print(f'  F2 when SW1 closes: peak {peak(r,"i(vf2)",.0999,.12):.0f} A, I2t {e:.4f} A2s')
def swr():
    print('\n== High SWR trip (reflected detector steps from 0.5 V to the level shown at 0.6 s, stays bad)')
    W=KEYS+['v(VREF)']
    for lvl in(.7,1.0,1.2,1.9,3.0):
        for k in({},dict(sink=6e-3,seqc=1.1,vggc=1.1,vn=1.0)):
            r=run(deck(dict(cptt='0 0 .4 0 .40001 1',crefl=f'0 .5 .6 .5 .60001 {lvl}'),1.1,k,trim=.88 if not k else 1.),W)
            s=cross(r,'v(SEQ)',1,False,.6); x=cross(r,'v(VGG)',3,False,.6); n=0;u=.6;on=0
            t,g=r['t'],r['v(VGG)']; on=sum(t[j]-t[j-1] for j in range(1,len(t)) if t[j]>.7 and g[j]>3)/.4
            while x and (u:=cross(r,'v(VGG)',3,True,u)): n+=1; u+=2e-3
            print(f'  {lvl:.1f} V {"weak" if k else "typ ":5s} SEQ low {ms(s,.6)}, bias under 3 V {ms(x,.6)}, retries in 0.5 s: {n}, biased {on*100:.0f} % of the time, VGG peak {peak(r,"v(VGG)",.7,1.1):.2f} V')
def heat():
    print('\n== Heat, sensor faults and the ESP32 stop line')
    W=KEYS+['v(SENSE)','v(GATE_FAN)','v(FAN_N)','v(temp)']
    for v5 in(4.8,5.0,5.2):
        r=run(deck(dict(cptt='0 1',temp='0 25 .5 25 3.0 90 3.2 90 5.7 25'),5.9,dict(v5=v5),step=2e-4),W)
        T=lambda w,l,u,t0:at(r,'v(temp)',cross(r,w,l,u,t0))
        print(f'  5V rail {v5}: fan on {T("v(GATE_FAN)",2,True,.6):.1f} C, off {T("v(GATE_FAN)",2,False,3.2):.1f} C; bias cut {T("v(BIAS_EN)",2,False,.6):.1f} C, back {T("v(BIAS_EN)",2,True,3.2):.1f} C')
    S='v(BIAS_EN)'; u=N('U9',3); g=dict(cptt='0 0 .2 0 .20001 1')
    fault=lambda a,b:f'SFX {a} {b} cfx 0 SWM\nVFX cfx 0 PWL(0 0 .5 0 .50001 1)'
    J=[('sensor never fitted',dict(sensor=False),''),('sensor output shorted to ground at 0.5 s',{},fault(u,'0')),('sensor output shorted to 5 V at 0.5 s',{},fault(u,'p5V')),('ESP32 INHIBIT high at 0.5 s',{},'BIN inx 0 V=3.3*V(cfx)\nVFX cfx 0 PWL(0 0 .5 0 .50001 1)\nRIN inx INHIBIT 50'),
       ('ESP32 INHIBIT high, weak parts',dict(k=dict(vn=2.5,vggc=1.1),trim=1.),'BIN inx 0 V=3.3*V(cfx)\nVFX cfx 0 PWL(0 0 .5 0 .50001 1)\nRIN inx INHIBIT 50')]
    for nm,kw,x in J:
        r=run(deck(g,.8,extra=x,**kw),W); print(f'  {nm}: VGG before {at(r,"v(VGG)",.499):.2f} V, under 3 V after {ms(cross(r,"v(VGG)",3,False,.5),.5)}, at the end {at(r,"v(VGG)",.79):.2f} V (BIAS EN {at(r,S,.79):.2f} V)')
    x=f'SFX {N("SW2",1)} {N("SW2",2)} cfx 0 SWP\nVFX cfx 0 PWL(0 1 .5 1 .50001 0)'
    r=run(deck(g,.8,sw2=False,extra=x),W); print(f'  85 C switch opens at 0.5 s: under 3 V after {ms(cross(r,"v(VGG)",3,False,.5),.5)}, at the end {at(r,"v(VGG)",.79):.2f} V')
def onefast(j):
    s,k,tr=j; bad=0;mon=moff=9;ov=False;since=None;last=None
    r=run(deck(dict(cptt=s),1.4,k,trim=tr),KEYS); T,g,c,a,b=r['t'],r['v(VGG)'],r['v(COIL_N)'],r['v(5V_TX)'],r['v(5V_RX)']
    for j in range(1,len(T)):
        if T[j]<.05: continue
        since=None if c[j]>=6 else since or T[j]
        if g[j]>3 and since is None: bad+=1
        if g[j]>3>=g[j-1] and since: mon=min(mon,T[j]-since)
        if g[j-1]>3>=g[j]: last=T[j]
        if c[j]>=6>c[j-1] and last: moff=min(moff,T[j]-last)
        ov|=a[j]>2.5 and b[j]>2.5
    return bad,mon,moff,ov
def fast():
    print('\n== Fast keying and chattering PTT: is the relay always settled while the module is biased?')
    rnd=random.Random(3); J=[]
    for n in range(300):
        t=.2;s='0 0';st=0; hi=rnd.choice((.004,.02,.06,.12))
        while t<1.1: s+=f' {t:.6f} {st} {t+1e-5:.6f} {1-st}'; st=1-st; t+=rnd.uniform(.0005,hi)
        if st: s+=f' {t:.6f} 1 {t+1e-5:.6f} 0'
        J.append((s,dict(vn=rnd.choice((1,1.7,2.5)),vq5=rnd.choice((.65,1.45)),seqc=rnd.choice((.8,1.1)),vggc=rnd.choice((.65,1.1)),coilc=rnd.choice((.75,1.1))),rnd.choice((.88,1.))))
    R=pmap(onefast,J)
    print(f'  {len(R)} random patterns: biased with the relay coil off in {sum(q[0]>0 for q in R)}; shortest coil-on to bias {ms(min(q[1] for q in R))}; shortest bias-off to coil-off {ms(min(q[2] for q in R))}; 5V TX and 5V RX on together in {sum(q[3] for q in R)}')
def line():
    print('\n== The PTT line shared with an HL2 and its IO board (10k to 3.3 V through a Schottky diode)')
    J=N('J5',1); io=f'VIO io 0 3.3\nRIO io gp 10k\nDIO gp {J} BAT54'
    for nm,x in (('with D13',''),('without D13',f'RSH {N("D13",1)} {N("D13",3)} 1m')):
        for w,s in (('SW1 off',dict(csw='0 0')),('supply unplugged',dict(sup='0 0')),('on, listening',{}),('on, sending',dict(cptt='0 1'))):
            r=run(deck(s,.5,extra=io+'\n'+x),KEYS+[f'v({J})','v(gp)']); v=at(r,'v(gp)',.49)
            print(f'  {nm:12s}{w:17s} jack {at(r,f"v({J})",.49):.2f} V, IO board sees {v:.2f} V = {"sending" if v<.8 else "listening" if v>2 else "UNCLEAR"}; PTT pad {at(r,"v(PTT_N)",.49):.2f} V')
def bench():
    print('\n== What the build guide says to expect (stages 5 and 6, amplifiers not fitted)')
    for b in(False,True):
        r=run(deck(KEY,1.0,amps=False,bleed=b,leak=True,fan=False),KEYS)
        print(f'  temporary 2.2k {"fitted" if b else "missing"}: 5V RX resting {at(r,"v(5V_RX)",.39):.2f} V, 0.15 s after key down {at(r,"v(5V_RX)",.55):.2f} V; 5V TX keyed {at(r,"v(5V_TX)",.55):.2f} V, 0.35 s after key up {at(r,"v(5V_TX)",.95):.2f} V')
    r=run(deck({**KEY,'temp':'0 25'},.9,amps=False,bleed=True,sensor=False,fan=False,extra=f'RFK p5V fk 4.7k\nRFA fk 0 1k\nVFKE fk2 0 .25\nRFKE fk2 {N("U9",3)} 200'),KEYS)
    T=timing(r); print('  ',' '.join(f'{a}={v*1e3:.1f}' for a,v in T.items()),'ms'); 
    print(f'   keyed: PTT {at(r,"v(PTT_N)",.55):.2f} V, TX ON {at(r,"v(TX_ON)",.55):.2f} V, COIL {at(r,"v(COIL_N)",.55):.3f} V, VGG {at(r,"v(VGG)",.55):.2f} V')
    r=run(deck(dict(cptt='0 0 .2 0 .20001 1'),1.2,amps=False,bleed=True,fan=False,extra='SFX p5V jx cfx 0 SWP\nRJX jx VREF 33k\nVFX cfx 0 PWL(0 0 .6 0 .60001 1)'),KEYS+['v(VREF)'])
    print(f'   33k from 5V to REF: REF {at(r,"v(VREF)",1.1):.2f} V, SEQ {peak(r,"v(SEQ)",.7,1.2):.2f} V, VGG {peak(r,"v(VGG)",.75,1.2):.2f} V at most')
if __name__=='__main__':
    sys.stdout.reconfigure(line_buffering=True)
    A=dict(key=key,line=line,power=power,swr=swr,heat=heat,fast=fast,bench=bench)
    VALS.update(a.split('=') for a in sys.argv[1:] if '=' in a)
    if VALS: print('TRIAL VALUES',VALS)
    for a in [a for a in sys.argv[1:] if '=' not in a] or A: A[a]()
