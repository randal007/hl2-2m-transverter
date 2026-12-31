#!/usr/bin/env python3
"""The 13.8 V input: plugging in live, bouncing contacts, car supply, reversed leads.  python3 power_in.py
Lead: 1 uH and 6.5 mohm per metre of pair (12 AWG). C54 1000 uF, C63 22 uF electrolytic. D3 SMCJ16A: starts at 17.8 to 19.7 V, 26 V at 57.7 A."""
import subprocess,tempfile,os,re
def sim(o,t,want,step=2e-7):
    d=tempfile.mkdtemp(); f=d+'/o'; open(d+'/c','w').write('\n'.join(['* in']+o+[f'.tran {step:g} {t:g} 0 {step*2:g} uic','.options method=gear reltol=1e-3','.control','set wr_singlescale','set wr_vecnames','run',f'wrdata {f} '+' '.join(want),'.endc','.end'])+'\n')
    p=subprocess.run(['ngspice','-b',d+'/c'],capture_output=True,text=True); L=open(f).read().split('\n')[1:]; return [[float(x) for x in l.split()] for l in L if l.strip()]
def deck(v=13.8,m=2,rs=.01,esr=.03,plug='0 0 1m 0 1.001m 1',c54=1,load=0,dv=17.8,fr=1000e-6):
    return [f'Vs a 0 {v}',f'Cs a a2 {fr}','Rcs a2 0 15m',f'Rs a b {rs+.0065*m:g}',f'Ls b c {m}u',f'Vp p 0 PWL({plug})','S1 c d p 0 SW','Rf d in 5m','.model SW SW(vt=.5 vh=.1 ron=3m roff=1meg)',
      *([f'C54 in e 1000u',f'R54 e 0 {esr}'] if c54 else []),'C55 in 0 100n','R18 in v 2m','C62 v 0 100n','C63 v g 22u','R63 g 0 .8',f'D3 0 in T','.model T D(is=1e-12 rs=.11 bv=%g ibv=1m)'%dv,f'Bl v 0 I={load}*min(1,max(0,V(v)/12))','Rl v 0 10k']
if __name__=='__main__':
    print('Plugging into a live supply: highest voltage at the module (its limit is 17 V), and the current surge')
    for nm,k in (('13.8 V bench supply, 2 m lead',{}),('the same, C54 with very low resistance',dict(esr=.012)),('0.3 m of lead',dict(m=.3)),('5 m of lead',dict(m=5)),('contacts bounce three times',dict(plug='0 0 1m 0 1.001m 1 1.1m 1 1.101m 0 1.3m 0 1.301m 1 1.36m 1 1.361m 0 1.8m 0 1.801m 1')),
        ('car at 14.8 V, 3 m lead',dict(v=14.8,m=3)),('worst car: 14.8 V, 5 m, low-resistance C54',dict(v=14.8,m=5,esr=.012)),('C54 missing or dried out',dict(c54=0)),('C54 missing, 5 m lead',dict(c54=0,m=5)),('supply set to 15 V',dict(v=15))):
        r=sim(deck(**k),8e-3,['v(v)','i(vp)','i(ls)','i(l.x)'][:1]+['i(Ls)']); print(f'  {nm:42s} {max(q[1] for q in r):5.1f} V, {max(q[2] for q in r):4.0f} A peak, I2t {sum((b[0]-a[0])*b[2]**2 for a,b in zip(r,r[1:])):.2f} A2s')
    print('\nLetting go of PTT at 10 A (the lead kicks): highest module voltage')
    for nm,k in (('2 m lead',{}),('5 m lead, C54 missing',dict(m=5,c54=0))):
        o=[('Bl v 0 I=10*(V(k))' if l.startswith('Bl') else l) for l in deck(plug='0 1',**k)]+['Vk k 0 PWL(0 0 3m 0 3.01m 1 6m 1 6.005m 0)','.ic v(in)=13.8 v(v)=13.8 v(e)=0']
        r=sim(o,8e-3,['v(v)']); print(f'  {nm:42s} {max(q[1] for q in r if q[0]>5.9e-3):5.1f} V')
    print('\nReversed leads: D3 conducts forwards until the 15 A fuse blows (maker\'s table: 135 % 0.75 to 600 s, 200 % 0.15 to 5 s, 350 % 0.08 to 0.5 s, 600 % under 0.1 s)')
    # SMCJ: about 0.8 V + 9 mohm forwards. Heats up as: 1.5 J/K-ish body on a small pad. Estimate only.
    for I,t in ((10,None),(15,None),(20,600),(30,5),(50,.5),(90,.1)):
        V=.8+.009*I; print(f'  supply that gives {I:3d} A: D3 takes {V*I:4.0f} W, the module and chips see -{V:.1f} V; fuse opens within '+('never' if t is None else f'{t} s')+(f', up to {V*I*t:.0f} J in D3' if t else ''))
