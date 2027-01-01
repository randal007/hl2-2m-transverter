"""Receive side: ideas taken from the Q5 Signal L144-28M (Dec 2021) tried on our design.  uv run --with numpy --with scipy python rx_options.py
Calculated, not measured. Option E with the HF filter at the input went on the board as revision 1.1 (2027-01-01).
HL2 noise figure against its LNA gain: read off IN3OTD's graph for an HL2 beta 2 at 30 MHz (qsl.net/in3otd, H-Lv2b2).
Parts at 5 V: PGA-103+ as in levels.py; GVA-84+ from DC, 24.1 dB, NF 5.5, output IP3 +36.7 (at 100 MHz), chosen for price;
PHA-13LN+ 23 dB, NF 0.9, output IP3 +40 (20 MHz); PHA-1+ 16.9 dB, NF 1.8, output IP3 +41;
TQP3M9036 27.6 dB, NF 0.4, output IP3 +36; TA147FD SAW 6.5 dB; ADE-1+ IP3 +15 in; ADEX-10H+ 7.2 dB, IP3 +22 in."""
import numpy as np
from sim import ser, sh, casc, s, zL, zC
db=lambda x:10*np.log10(x); lin=lambda x:10**(np.asarray(x)/10)
HL2={20:21.5,25:15.5,30:12.9,40:11.7}
GA,IPA=24.2,37.9

def chain(S,hl):
    """S: (gain, noise figure, output IP3 or None). Returns gain, noise figure with and without the radio, input IP3."""
    F,G,inv=1.,0.,0.
    for g,nf,o in S:
        F+=(lin(nf)-1)/lin(G); G+=g; inv=inv/lin(g)+(1/lin(o) if o is not None else 0)
    return G,db(F),db(F+(lin(hl)-1)/lin(G)),-db(inv)-G
loss=lambda a:(-a,a,None)
amp=(GA,.5,IPA); mix=(-5.5,6.,15-5.5); dip=loss(.3); pi=loss(.35); ifa=(24.1,5.5,36.7); pha=(23.,.9,40.); padE=15.9    # R10 to R12 at 68/150/68
OPT={
 'A revision 1, 3.2 dB pad':               [loss(.6),amp,loss(2.2),mix,pi,loss(3.16)],
 'B 1.2 dB pad':                    [loss(.6),amp,loss(2.2),mix,pi,loss(1.23)],
 'C Q5 network, no pad':            [loss(.6),amp,loss(2.2),mix,dip],
 'D Q5 network + our filter':       [loss(.6),amp,loss(2.2),mix,dip,pi],
 'E D + 28 MHz amp, 16 dB pad':     [loss(.6),amp,loss(2.2),mix,dip,ifa,loss(padE),pi],
 'the same with a PHA-13LN+':      [loss(.6),amp,loss(2.2),mix,dip,pha,loss(padE),pi],
 'F D + 28 MHz amp, 10 dB pad':     [loss(.6),amp,loss(2.2),mix,dip,ifa,pi,loss(10)],
 'G 2nd 144 MHz amp, 10 dB pad':    [loss(.6),amp,loss(2.2),loss(10),(16.9,2.9,41.),mix,dip,pi],   # 2.9: its image noise is not filtered
 'B + HF filter at the input':      [loss(.73),amp,loss(2.2),mix,pi,loss(1.23)],
 'E + HF filter: revision 1.1':      [loss(.73),amp,loss(2.2),mix,dip,ifa,loss(padE),pi],
 'Q5 Mini, full gain':              [loss(.6),(27.6,.4,36.),loss(6.5),(16.9,1.8,41.),loss(.5),loss(6.5),(-7.2,7.7,22-7.2),dip,loss(.5),loss(1.5)],
}
def table():
    print('1. Whole receiver. Noise figure (dB) with the HL2 LNA gain at 20, 25, 30, 40')
    print(f'   {"":31s} gain   own  '+'  '.join(f'{k:4d}' for k in HL2)+'   IP3 in   how much sooner the HL2 overloads than revision 1')
    g0=chain(OPT['A revision 1, 3.2 dB pad'],10)[0]
    for n,S in OPT.items():
        r={k:chain(S,v) for k,v in HL2.items()}; g,own,_,ip=r[20]
        print(f'   {n:31s} {g:4.1f}  {own:4.1f}  '+'  '.join(f'{r[k][2]:4.1f}' for k in HL2)+f'   {ip:+5.1f}    {g-g0:+.1f} dB at the same LNA gain')
    print('\n   Weak signal gained over revision 1, dB, at an antenna noise temperature of 250 K (very quiet), 1000 K, 3000 K (noisy)')
    for n,S in OPT.items():
        out=[]
        for k in(20,30,40):
            T=lambda Q:290*(lin(chain(Q,HL2[k])[2])-1)
            out.append(f'LNA {k}: '+' '.join(f'{db((t+T(OPT["A revision 1, 3.2 dB pad"]))/(t+T(S))):4.1f}' for t in(250,1000,3000)))
        print(f'   {n:31s} '+'   '.join(out))

# ---- 2. mixer output network: loss, match for the mixer, part spread
f=np.array([28,29,30,88,116,144,260,290])*1e6; one=np.ones_like(f)+0j
def pinet(c1,l,c2): return [sh(1/zC(c1,f)),ser(zL(l,f,40)),sh(1/zC(c2,f))]
def padn(a,b): return [sh(one/a),ser(one*b),sh(one/a)]
def q5(R=51.,L1=330e-9,C1=100e-12,L2=330e-9,C2=100e-12):
    trap=1/(1/zL(L1,f,40)+1/zC(C1,f)); return [sh(1/(R+trap)),ser(zL(L2,f,40)+zC(C2,f))]
def rl(ms,ZL):
    M=casc(ms); z=(M[0,0]*ZL+M[0,1])/(M[1,0]*ZL+M[1,1]); return -20*np.log10(abs((z-50)/(z+50))+1e-9)
def network():
    print('\n2. Mixer output network. Match seen by the mixer: higher is better, 0 means everything is reflected back into it')
    nets={'A revision 1':pinet(68e-12,330e-9,68e-12)+padn(300,20),'B 1.2 dB pad':pinet(68e-12,330e-9,68e-12)+padn(680,6.8),'C Q5 network':q5(),'D Q5 network + our filter':q5()+pinet(68e-12,330e-9,68e-12)}
    L=[50*(1+g)/(1-g) for g in .5*np.exp(1j*np.linspace(0,2*np.pi,72,endpoint=False))]
    for n,m in nets.items():
        a,_=s(casc(m)); r=rl(m,50*one); w=min(rl(m,z*one)[:3].min() for z in L)
        print(f'   {n:27s} loss 28-30 MHz {-a[:3].max():.1f} to {-a[:3].min():.1f} dB, 116 MHz {-a[4]:.0f} dB down; match 28-30 MHz {r[:3].min():.0f} dB ({w:.0f} with a 3:1 radio), 116 MHz {r[4]:.0f}, 260 MHz {r[6]:.0f}')
    g=np.random.default_rng(3); v=[]
    for _ in range(2000):
        t=lambda x:x*(1+g.uniform(-.05,.05)); m=q5(t(51),t(330e-9),t(100e-12),t(330e-9),t(100e-12)); v.append((-s(casc(m))[0][:3].min(),rl(m,50*one)[:3].min()))
    v=np.array(v); print(f'   C with 5 % parts, 2000 boards: loss up to {np.percentile(v[:,0],98):.2f} dB, match at least {np.percentile(v[:,1],2):.0f} dB')

# ---- 3. receive input: today a 300 MHz low-pass. Same pads, other values, to keep HF out of U4
S11=10**(-8.0/20)*np.exp(-1j*np.radians(20))      # PGA-103+ near 146 MHz: size from the datasheet (6.7 dB at 50 MHz, 11.3 at 400), angle assumed
ZA=50*(1+S11)/(1-S11); QLi=45.                    # 0805 chip coils near 146 MHz
ft=np.array([3.6,7.1,14.2,21.2,28.5,50,70,88,98,108,144,146,148,162,440,2440])*1e6
def innet(kind,x,F):
    o=np.ones_like(F)+0j; C=lambda c:sh(1/zC(c*1e-12,F)); Ls=lambda l:ser(zL(l*1e-9,F,QLi)); Lp=lambda l:sh(1/zL(l*1e-9,F,QLi)); Cs=lambda c:ser(zC(c*1e-12,F))
    return {'now':lambda:[C(x[0]),Ls(x[1]),C(x[2]),Cs(1000)],
            'Q5 (330n, 18p, 82n)':lambda:[Lp(x[0]),Cs(x[1]),Lp(x[2]),Cs(1000)],
            'coil added across each cap':lambda:[Lp(x[3]),C(x[0]),Ls(x[1]),C(x[2]),Lp(x[4]),Cs(x[5])]}[kind]()
def noise_loss(ms):
    """Loss as the amplifier's noise sees it: 1 / available gain from a 50 ohm antenna."""
    M=casc(ms); A,B,C_,D=M[0,0],M[0,1],M[1,0],M[1,1]; zo=(B+A*0+D*50)/(A+C_*50)
    return -db(50*abs(1/(A+C_*50))**2/zo.real)
def volt(ms):                                     # level at the amplifier against a straight wire, dB
    M=casc(ms); return 20*np.log10(abs(1/(M[0,0]+M[0,1]/ZA+50*M[1,0]+50*M[1,1]/ZA)/(1/(1+50/ZA))))
def inputs():
    print('\n3. Receive input network. Level reaching U4, dB against a straight wire, and its noise cost at 144-148 MHz')
    print('   MHz                         '+' '.join(f'{x/1e6:6.0f}' for x in ft)+'   noise cost')
    band=slice(10,13); best=[]
    # Keep the Wi-Fi low-pass and its pads: C91 | L20 | C92, one coil soldered across C92 (or both), and a smaller coupling cap at U4
    for two in(0,1):
        b=None
        for c1 in(8.2,10,12,15,18):
            for l in(39,47,56,68,82):
                for c2 in(8.2,10,12,15,18):
                    for lp in(82,100,120,150,180):
                        for cs in(15,18,22,27,33):
                            x=[c1,l,c2,lp if two else 1e6,lp,cs]; m=innet('coil added across each cap',x,ft); nl=noise_loss(m)[band].max()
                            if nl>(.32 if two else .27): continue
                            v=volt(m)
                            if v[band].min()<0: continue
                            k=v[:5].max()
                            if b is None or k<b[0]: b=(k,x)
        best.append(b[1])
    rows=[('revision 1','now',[10,56,10]),('Q5 (330n, 18p, 82n)','Q5 (330n, 18p, 82n)',[330,18,82]),('revision 1.1, one coil added','coil added across each cap',best[0]),('two coils added','coil added across each cap',best[1])]
    for n,k,x in rows:
        m=innet(k,x,ft); print(f'   {n:27s} '+' '.join(f'{v:6.1f}' for v in volt(m))+f'   {noise_loss(m)[band].max():.2f} dB')
    for n,x in zip(('revision 1.1, one coil added','two coils added'),best): print(f'   {n}: C91 {x[0]}p, L20 {x[1]}n, C92 {x[2]}p, coil {x[4]}n across '+('C92' if x[3]>1e5 else 'C91 and C92')+f', C31 {x[5]}p')
    print('   HF transmitter of 125 W (+51 dBm): level at U4 (limit +21 dBm, unpowered too) if the 2 m antenna picks it up 30 / 40 dB down')
    for n,k,x in rows:
        v=volt(innet(k,x,ft))[:6]; print(f'   {n:27s} '+'  '.join(f'{F/1e6:.0f} MHz {51-30+a:+.0f}/{51-40+a:+.0f}' for F,a in zip(ft,v)))
def headroom():
    print('\n4. Same sensitivity, how much more signal before the HL2 overloads (its LNA gain can go down as ours goes up)')
    k=np.array([20,25,30,40]); v=np.array([HL2[i] for i in k]); ks=np.arange(20,40.1,.1); hl=np.interp(ks,k,v)
    for target in(3.3,2.7):
        r=[]
        for n,S in OPT.items():
            nf=np.array([chain(S,h)[2] for h in hl]); i=np.where(nf<=target+.05)[0]
            if len(i): r.append((n,ks[i[0]],ks[i[0]]+chain(S,10)[0]))
        for n,a,b in r: print(f'   total {target} dB: {n:31s} HL2 LNA gain {a:4.1f}, total gain {b:.1f} dB'+(f', {r[0][2]-b:+.1f} dB headroom against the first line' if (n,a,b)!=r[0] else ''))
if __name__=='__main__': headroom(); print(); table(); network(); inputs()
