"""Transmit drive into the module and receive performance, with part spread.  uv run --with numpy python levels.py
PGA-103+ from its datasheet: gain 26.5 dB at 50 MHz and 22.1 at 400, P1dB 20.0 and 21.5, output IP3 36.7 and 39.0, NF 0.5, input at most +21 dBm.
ADE-1+: 5 dB loss typical (6.5 used as the worst), IP3 15 dBm. Its compression point (+1 dBm in) and the amplifier's saturation, 1.5 to 2.5 dB above P1dB, are assumptions."""
import numpy as np
g=np.random.default_rng(5); n=20000; U=lambda a,b:g.uniform(a,b,n)
db=lambda x:10*np.log10(x); lin=lambda x:10**(np.asarray(x)/10); ip=lambda a,b:a+(b-a)*np.log(146/50)/np.log(8)
GA,P1,IP3=ip(26.5,22.1),ip(20.0,21.5),ip(36.7,39.0)
def pad(sh,se,z=50.): p=sh*z/(sh+z); v=p/(p+se); zin=1/(1/sh+1/(se+p)); return -20*np.log10(v*2*zin/(zin+z)),zin    # loss between 50 ohm ends, input resistance
def comp(x,g_,sat): y=lin(x+g_); s=lin(sat); return db(y/(1+(y/s)**2)**.5)                                         # gentle limiting
if __name__=='__main__':
    print(f'PGA-103+ at 146 MHz (between the two datasheet points): gain {GA:.1f} dB, P1dB {P1:.1f} dBm, OIP3 {IP3:.1f} dBm')
    for nm,a in(('R1-R3',(51,510)),('R4-R6',(100,100)),('R7-R9 as drawn',(470,10)),('R7-R9 as 300/18/300',(300,18)),('R10-R12',(68,150))): print(f'  pad {nm:20s} {pad(*a)[0]:.1f} dB')
    p1,p2=pad(51,510)[0],pad(100,100)[0]
    print('\nDrive into the module (limit +20 dBm, aim +17)')
    for nm,p3,p2x in(('as drawn',pad(470,10)[0],p2),('R7-R9 300/18/300',pad(300,18)[0],p2),('the same, R4 R6 120, R5 82',pad(300,18)[0],pad(120,82)[0])):
        for rf in(17,20,23):
            r=lambda t:0 if t else 1
            def chain(sp):
                q=(lambda a,b:U(a,b)) if sp else (lambda a,b:np.array([(a+b)/2])); x=rf-p1-q(4.5,6.5)+0; x=comp(x+0,0,-3.)-q(1.9,2.6); x=comp(x,GA+q(-1,1),P1+q(1.5,2.5)+q(-.7,.7)); x=x-q(1.9,2.6)-p2x
                return comp(x,GA+q(-1,1),P1+q(1.5,2.5)+q(-.7,.7))-p3
            v=chain(True); print(f'  {nm:28s} radio at +{rf} dBm: typical {chain(False)[0]:+.1f}, spread {np.percentile(v,2):+.1f} to {np.percentile(v,98):+.1f} dBm; over +20 on {np.mean(v>20)*100:3.0f} % of boards')
        sat=P1+U(1.5,2.5)+U(-.7,.7)-p3; print(f'  {nm:28s} the most U3 can ever give: {np.percentile(sat,2):+.1f} to {np.percentile(sat,98):+.1f} dBm; over +20 on {np.mean(sat>20)*100:.0f} %')
    print('\nReceive, antenna to the radio')
    # revision 1.1: HF trap at the input (.73 dB), mixer network (.3), U15 GVA-84+ (24.1 dB, NF 5.5 typical and 6.5 most, OIP3 +36.7, P1dB +20.4), pad and filter
    p4=pad(68,150)[0]
    for nm,f3,nfa in(('filter 3 as designed',2.2,5.5),('filter 3 mistuned 5 dB, U15 worst',5.,6.5)):
        S=[('relays, input filter',-.73,.73,99),('U4',GA,.5,IP3),('filter 3',-f3,f3,99),('mixer',-5.5,6.,15-5.5),('mixer network',-.3,.3,99),('U15',24.1,nfa,36.7),('pad and low-pass',-.35-p4,.35+p4,99)]
        F=1.;G=0;inv=0
        for s,gn,nf,o in S:
            F+=(lin(nf)-1)/lin(G); G+=gn; inv=inv/lin(gn)+1/lin(o) if o<90 else inv/lin(gn)
        for lna,hl in((20,21.5),(25,15.5),(30,12.9),(40,11.7)):
            nf=db(F+(lin(hl)-1)/lin(G)); fl=-174+db(2400)+nf; oip=-db(inv); iip=oip-G
            print(f'  {nm:33s} gain {G:.1f} dB, own noise figure {db(F):.1f}; HL2 LNA gain {lna} (NF {hl}): total {nf:.1f} dB, noise floor {fl:.0f} dBm in 2.4 kHz; IP3 at the antenna {iip:+.0f} dBm, two-signal range {2/3*(iip-fl):.0f} dB')
    print(f'  the most the radio can ever get from U15: {20.4+2-p4-.35:+.0f} dBm')
    print('\nStrong signals at U4, which has no 2 m filter ahead of it (a 300 MHz low-pass, and a coil that takes 15 dB off at 28 MHz and 38 at 7)')
    for nm,l,out in(('FM station, strong site',-20,75),('FM station, very close',-5,75),('pager or commercial VHF 152 to 160 MHz',-20,10),('own-shack 2 m handheld, 5 W at 40 dB',-3,2.2)):
        o=l+GA; print(f'  {nm:42s} {l:+d} dBm in: U4 output {o:+.0f} dBm ({P1-o:+.0f} dB below compression); after filter 3 {o-out:+.0f} dBm at the mixer')
    for a in(-30,-20,-10): im=a+GA-2*(IP3-(a+GA)); print(f'  two FM stations at {a} dBm each: third-order product after U4 {im:.0f} dBm, same as {im-GA:.0f} dBm at the antenna (only matters if it lands on 2 m: 2 x 108 - 88 = 128, so it cannot)')
    im2=[(a,b) for a in(88,108) for b in(88,108)]; print('  FM sums run 176 to 216 MHz and differences 0 to 20, so second-order products miss 144 to 148 too; 2 m images sit at 84 to 88 MHz')
