#!/usr/bin/env python3
"""Builds the build guide: part1-4.html + the real schematic + the board -> build-guide.html.
Run from anywhere: python3 docs/build-guide/build.py [fragment.html]
pos.json (part positions) and board.webp come from the KiCad board; sweep.json from verify.py's ac()."""
import sys,os,re,json,base64,math,tempfile,html
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..','..','hardware','scripts')
sys.path.insert(0,os.path.abspath(R))
cwd=os.getcwd(); os.chdir(tempfile.mkdtemp())      # boards.py writes its files where it runs
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import boards
from gen import S as SYM
T=boards.T; T.nets(); T.kicad(); FULL=T.svg(); os.chdir(cwd)
rd=lambda f:open(os.path.join(H,f)).read()
POS=json.loads(rd('pos.json')); SW=json.loads(rd('sweep.json'))
esc=html.escape
W,HH=139.1,146.1
# ------------------------------------------------ schematic crops
EL=re.findall(r'<path[^>]*/>|<circle[^>]*/>|<rect [^>]*stroke[^>]*/>|<text.*?</text>',FULL)
def ebox(e):
    if e[:5]=='<path':
        d=re.search(r' d="([^"]*)"',e)[1]
        if 'l10 10' in d: x,y=map(float,re.match(r'M(\S+) ([^l]+)l',d).groups()); return x,y,x+10,y+10
        n=[tuple(map(float,q.split())) for q in re.split('[ML]',d) if q]; X=[a for a,_ in n];Y=[b for _,b in n]; return min(X),min(Y),max(X),max(Y)
    g=lambda k:float(re.search(rf' {k}="([^"]*)"',e)[1])
    if e[:5]=='<circ': return g('cx')-2,g('cy')-2,g('cx')+2,g('cy')+2
    if e[:5]=='<rect': return g('x'),g('y'),g('x')+g('width'),g('y')+g('height')
    t=html.unescape(re.sub('<.*?>','',e)); w=len(t)*g('font-size')*.55; a=re.search(r'text-anchor="(\w+)"',e)[1]; x=g('x')
    x0=x-(w/2 if a=='middle' else w if a=='end' else 0); return x0,g('y')-g('font-size'),x0+w,g('y')+2
BX=[(ebox(e),e) for e in EL]
ITEM={i['ref']:i for i in T.items if i['ref'][0]!='#'}
def crop(refs,pad=(56,30,58,34),box=None):
    if not box:
        b=[]
        for r in refs:
            i=ITEM[r]; pts=[(i['x']+p['x'],i['y']+p['y']) for p in SYM[i['sym']]['pins']]
            for g in SYM[i['sym']]['g']:
                pts+= [(i['x']+g[1],i['y']+g[2]),(i['x']+g[3],i['y']+g[4])] if g[0]=='rect' else [(i['x']+x,i['y']+y) for x,y in g[1]]
            b+=pts
        X=[p[0]*10 for p in b];Y=[p[1]*10 for p in b]; box=(min(X)-pad[0],min(Y)-pad[1],max(X)+pad[2],max(Y)+pad[3])
    x0,y0,x1,y1=box
    inn=[e for b,e in BX if b[2]>x0 and b[0]<x1 and b[3]>y0 and b[1]<y1 and not(e[:5]=='<text' and (b[0]<x0-1 or b[2]>x1+1 or b[1]<y0-3 or b[3]>y1+3))]
    w,h=x1-x0,y1-y0
    return f'<div class="sch"><svg viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}" style="width:{w*1.35:.0f}px;min-width:{w*1.05:.0f}px" role="img" aria-label="Schematic of {", ".join(refs[:6])}"><g fill="none" stroke-width="1.5">{"".join(e for e in inn if e[:5]!="<text")}</g>{"".join(e for e in inn if e[:5]=="<text")}</svg></div>'
AWAY=dict(driver='C99 J9 C59',coupler='J6',rxamp='C91 L20 C92 L21',rxmix='U15 L23 C102 C103 C104 C105 R10 R11 R12 C46 L24 C47 J2',swr='C98',temp='C81 U10 R42 R43 R44 R45 R46 R47',fan='Q14 R57')   # drawn elsewhere on the sheet
ONLY=dict(mon='U11 U12 R48 R49 C84')
def sch(k,refs): return crop(ONLY[k].split() if k in ONLY else [r for r in refs if r not in AWAY.get(k,'').split()])
EXTRA={'drive':['C99','J9'],'rxlpf':['C91','L20','C92','L21'],'ifamp':['U15','L23','C102','C103','C104','C105','R10','R11','R12','C46','L24','C47','J2'],'comp':['U10','C81','R42','R43','R44','R45','R46','R47'],'mon2':['U13','R50','R52','C85','C88','Q10','Q12','R53','R55'],'mon3':['Q13','R56','Q14','R57'],'mon4':['SW3','L19','C89','U14','C90','D12']}
# ------------------------------------------------ board maps
OUT=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>' for k,(x,y,w,h,_) in POS.items() if k[:2]!='TP' and k!='DC1')
DEFS=f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><symbol id="bd" viewBox="0 0 {W} {HH}"><rect class="b0" x=".3" y=".3" width="{W-.6}" height="{HH-.6}" rx="1.5"/><rect class="b1" x="5" y="21" width="58" height="113.5"/><g class="b2">{OUT}</g></symbol></defs></svg>'''
def bmap(refs,cap):
    hl=''.join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx=".8"/>'%(x-1,y-1,w+2,h+2) for x,y,w,h,_ in (POS[r] for r in refs if r in POS))
    return f'<figure class="bmap"><svg viewBox="0 0 {W} {HH}" role="img" aria-label="Where these parts are on the board"><use href="#bd" width="{W}" height="{HH}"/><g class="hl">{hl}</g></svg><figcaption>{cap}</figcaption></figure>'
IMG='data:image/webp;base64,'+base64.b64encode(open(os.path.join(H,'board.webp'),'rb').read()).decode()
def pins(P,box,label,z=1,cls=''):
    x0,y0,w,h=box; k=w/100*z
    g=''.join(f'<g class="pin {c}"><path d="M{x} {y}L{lx} {ly}" stroke-width="{.45*k:.2f}"/><circle cx="{x}" cy="{y}" r="{1.1*k:.2f}" stroke-width="{.5*k:.2f}"/><rect x="{lx-len(t)*1.02*k-1*k:.2f}" y="{ly-2.1*k:.2f}" width="{len(t)*2.04*k+2*k:.2f}" height="{4.2*k:.2f}" rx="{.8*k:.2f}"/><text x="{lx}" y="{ly+1.15*k:.2f}" font-size="{3.3*k:.2f}">{esc(t)}</text></g>' for x,y,lx,ly,t,c in P)
    return f'<figure class="photo {cls}"><svg viewBox="{x0} {y0} {w} {h}" role="img" aria-label="{label}"><use href="#photo"/>{g}</svg><figcaption>{label}</figcaption></figure>'
DEFS+=f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><image id="photo" href="{IMG}" width="{W}" height="{HH}" preserveAspectRatio="none"/></defs></svg>'
def tpmap():
    N={'+12V':'TP1','+5V':'TP2','5V TX':'TP3','5V RX':'TP4','3V3':'TP5','VGG':'TP6','TEMP':'TP7','I+':'TP8','I−':'TP9','PTT':'TP10','TX ON':'TP11','SEQ':'TP12','BIAS EN':'TP13','COIL':'TP14'}
    L={'PTT':(4,30),'5V TX':(17,30),'5V RX':(9,-5),'COIL':(22,-5),'SEQ':(34,-5),'TX ON':(47,-5),'+5V':(70,22),'BIAS EN':(101,30),'TEMP':(100,38),'3V3':(108,12),'VGG':(78,57),'I+':(92,57),'I−':(106,57),'+12V':(58,98)}
    P=[]
    for n,t in N.items():
        x,y,w,h,_=POS[t]; lx,ly=L[n]; P.append((round(x+w/2,2),round(y+h/2,2),lx,ly,n,'c1'))
    for t,(lx,ly) in {'TP15':(30,30),'TP16':(60,-5),'TP17':(100,21),'TP18':(120,64)}.items():
        x,y,w,h,_=POS[t]; P.append((round(x+w/2,2),round(y+h/2,2),lx,ly,'GND','c0'))
    P+=[(71.4,74.4,60,82,'J9 DRIVE TEST','c2'),(114,92.8,132,88,'J6','c2')]
    return pins(P,(-3,-9,145,112),'The front three quarters of the board, seen from above. The front of the box is at the top.',.72)
def vnamap():
    return pins([(16.5,34,28,22.5,'1: U1 pad 3','c1'),(50.6,39.4,44,24,'1: U2 pad 1','c1'),(50.6,42.4,33,49,'2: U2 pad 3','c2'),(54,62.6,42,72,'2: U3 pad 1','c2'),(56,96,42,88,'3: U4 pad 3','c3'),(21.8,108,20,93,'3: U5 pad 3','c3')],(4,18,62,104),'Where to solder the pigtails for each filter. The number is the filter.',.8,'nar')
# ------------------------------------------------ charts
def nice(v): return ('%g'%v).replace('-','−')
class Ch:
    def __init__(s,w,h,x,y,xt,yt,xl,yl,m=(46,14,30,38)):
        s.w,s.h,s.m=w,h,m; s.x0,s.x1=x; s.y0,s.y1=y; s.o=[]
        for v in yt: s.o.append(f'<path class="grid" d="M{m[0]} {s.Y(v):.1f}H{w-m[1]}"/><text class="ax" x="{m[0]-6}" y="{s.Y(v)+4:.1f}" text-anchor="end">{nice(v)}</text>')
        for v in xt: s.o.append(f'<text class="ax" x="{s.X(v):.1f}" y="{h-m[3]+16}" text-anchor="middle">{nice(v)}</text>')
        s.o.append(f'<text class="ax" x="{(m[0]+w-m[1])/2}" y="{h-4}" text-anchor="middle">{xl}</text><text class="ax" x="4" y="11">{yl}</text>')
    X=lambda s,v:s.m[0]+(v-s.x0)/(s.x1-s.x0)*(s.w-s.m[0]-s.m[1])
    Y=lambda s,v:s.h-s.m[3]-(v-s.y0)/(s.y1-s.y0)*(s.h-s.m[2]-s.m[3])
    def band(s,a,b,t): s.o.insert(0,f'<rect class="band" x="{s.X(a):.1f}" y="{s.m[2]}" width="{s.X(b)-s.X(a):.1f}" height="{s.h-s.m[2]-s.m[3]}"/>'); s.o.append(f'<text class="ax" x="{(s.X(a)+s.X(b))/2:.1f}" y="{s.m[2]-3}" text-anchor="middle">{t}</text>')
    def line(s,p,c): s.o.append(f'<path class="ln {c}" d="M'+'L'.join(f'{s.X(a):.1f} {s.Y(max(s.y0,min(s.y1,b))):.1f}' for a,b in p)+'"/>')
    def dot(s,a,b,c): s.o.append(f'<circle class="dt {c}" cx="{s.X(a):.1f}" cy="{s.Y(b):.1f}" r="4.5"/>')
    def lab(s,a,b,t,dx=0,dy=0,an='middle'): s.o.append(f'<text class="lb" x="{s.X(a)+dx:.1f}" y="{s.Y(b)+dy:.1f}" text-anchor="{an}">{t}</text>')
    def svg(s,label,hov=None):
        d=''
        if hov: d=" data-h='"+json.dumps(dict(hov,x0=s.x0,x1=s.x1,l=s.m[0],r=s.w-s.m[1],t=s.m[2],b=s.h-s.m[3],y0=s.y0,y1=s.y1),ensure_ascii=False,separators=(',',':')).replace("'","&#39;")+"'"
        return f'<div class="scr"><svg class="ch" viewBox="0 0 {s.w} {s.h}" style="min-width:{min(s.w,520)}px" role="img" aria-label="{esc(label)}"{d}>{"".join(s.o)}</svg></div>'
leg=lambda *k:'<p class="leg">'+''.join(f'<span><i class="{c}"></i>{t}</span>' for c,t in k)+'</p>'
def filt():
    f=SW['f']; L=leg(('c1','Tuned'),('c2','Middle trimmer 1.5 pF too high'),('c3','All three 3 pF too high'))
    K=(('tuned','c1','Tuned'),('one','c2','Middle off'),('low','c3','All off'))
    a=Ch(460,300,(100,200),(-70,0),(100,120,140,160,180,200),(-60,-40,-20,0),'MHz','S21, dB'); a.band(144,148,'2 m')
    for k,c,_ in K: a.line([(x,v[0]) for x,v in zip(f,SW[k])],c)
    z=[i for i,x in enumerate(f) if 136<=x<=156]
    b=Ch(460,300,(136,156),(-40,0),(136,140,144,148,152,156),(-40,-30,-20,-10,0),'MHz','S11, dB'); b.band(144,148,'2 m')
    for k,c,_ in K: b.line([(f[i],SW[k][i][1]) for i in z],c)
    h=lambda q,I:dict(x=[f[i] for i in I],u=' MHz',v=' dB',s=[[n,c,[SW[k][i][q] for i in I]] for k,c,n in K])
    return f'<figure class="chart">{L}<div class="two">{a.svg("What gets through filter 1, from 100 to 200 MHz",h(0,range(len(f))))}{b.svg("What bounces back from filter 1, 136 to 156 MHz",h(1,z))}</div><figcaption>Simulated, filter 1. Left: what gets through. Right: what bounces back, where lower is better. Too much capacitance slides the whole hump down in frequency. One trimmer off spoils the match first, which is why S11 is the better guide for the last touches.</figcaption></figure>'
def detect():
    P=[i*1. for i in range(0,61,2)]; v=lambda p,g:round(max(0,2.16*math.sqrt(p/50)*g-.25),2)
    K=(('FWD','c1',1),('REF at SWR 3','c2',.5),('REF at SWR 2','c3',1/3))
    a=Ch(620,280,(0,60),(0,2.5),(0,10,20,30,40,50,60),(0,.5,1,1.5,2,2.5),'Forward power, watts','Volts',(46,110,30,38))
    for n,c,g in K: a.line([(p,v(p,g)) for p in P],c); a.lab(60,v(60,g),n,8,4,'start')
    return '<figure class="chart">'+a.svg('Detector volts against forward power',dict(x=P,u=' W',v=' V',s=[[n,c,[v(p,g) for p in P]] for n,c,g in K]))+'</figure>'
def bias():
    V=[3,3.5,4,4.25,4.4,4.5,4.75,5];p=[0,.5,15,35,50,60,85,95];i=[.3,1.7,5.5,7.7,9,10,12,12.6]
    o=[]
    for n,d,m,t,c in(('Output, watts',p,100,(0,25,50,75,100),'c1'),('Supply current, amps',i,15,(0,5,10,15),'c2')):
        a=Ch(460,260,(3,5),(0,m),(3,3.5,4,4.5,5),t,'VGG, volts',n); a.line(list(zip(V,d)),c)
        for x,y in zip(V,d): a.dot(x,y,c)
        a.lab(4.4,d[4],f'{d[4]} {"W" if m==100 else "A"} at 4.4 V',-10,-4,'end')
        o.append(a.svg(n+' against gate voltage',dict(x=V,u=' V',v=' W' if m==100 else ' A',s=[[n.split(',')[0],c,d]])))
    return '<figure class="chart"><div class="two">'+''.join(o)+'</div></figure>'
def levels():
    o=''
    for t,P,c,y,yt in(('Transmit, radio at full drive (dBm)',[('Radio RF1',17),('After pad',-9.8),('Mixer U1',-15.4),('Filter 1',-17.6),('Amp U2',6.6),('Filter 2, pad',-7.1),('Amp U3',17),('Drive, J9',15.2),('Module U7',47.4),('Antenna',47)],'c2',(-25,60),(-20,0,20,40)),
      ('Receive, an S9 signal of −93 dBm (dBm)',[('Antenna',-93),('Relays, filter',-93.7),('Amp U4',-69.5),('Filter 3',-71.7),('Mixer U5',-77.5),('Amp U15',-53.4),('RX OUT',-69.7)],'c1',(-100,-45),(-100,-80,-60))):
        n=len(P); a=Ch(940,230,(-.4,n-.6),y,[],yt,'',t,(46,14,34,34)); a.line([(i,v) for i,(_,v) in enumerate(P)],c)
        for i,(s,v) in enumerate(P):
            a.dot(i,v,c); a.lab(i,v,('+' if v>0 else '')+nice(round(v)),0,-10); a.o.append(f'<text class="ax" x="{a.X(i):.1f}" y="{a.h-12}" text-anchor="middle">{s}</text>')
        o+=a.svg(t).replace('min-width:520px','min-width:840px')
    return f'<figure class="chart">{o}<figcaption>Calculated. Expect to be within 2 or 3 dB at each point. The spread between parts can move the drive at J9 between +13 and +17.</figcaption></figure>'
def timing():
    X=lambda s,t:(165 if s==0 else 560)+t*6.2
    R=[('PTT',[(0,0,0,0)],None)]
    rows=[('PTT pressed',(0,99),(-99,0)),('Receive amp on',(-99,0),(26,99)),('Relays pulled in',(1,99),(-99,15)),('Transmit amps on',(13,99),(-99,0)),('Bias on',(44,99),(-99,6))]
    o=''
    for i,(n,a,b) in enumerate(rows):
        y=34+i*30; o+=f'<text class="lb" x="0" y="{y+13}">{n}</text>'
        for s,(p,q) in((0,a),(1,b)):
            u,v=max(p,-6),min(q,56); x0=X(s,-6); o+=f'<rect class="tr" x="{x0:.1f}" y="{y}" width="{62*6.2:.1f}" height="18" rx="3"/><rect class="tb{" k" if n=="Bias on" else ""}" x="{X(s,u):.1f}" y="{y}" width="{(v-u)*6.2:.1f}" height="18" rx="3"/>'
    for s,t in((0,'Key down'),(1,'Key up')):
        o+=f'<text class="ax" x="{X(s,0)}" y="14">{t}</text><path class="cur" d="M{X(s,0)} 20V188"/>'+''.join(f'<text class="ax" x="{X(s,k)}" y="204" text-anchor="middle">{k}{" ms" if k==50 else ""}</text>' for k in(0,10,20,30,40,50))
    return f'<figure class="chart"><div class="scr"><svg class="ch" viewBox="0 0 915 210" style="min-width:760px" role="img" aria-label="Order of events on key down and key up">{o}</svg></div></figure>'
def arch():
    o='';P=84;bx=lambda x,y,a,b,c,w=74,h=46:f'<g class="bx {c}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/><text x="{x+w/2}" y="{y+20}">{a}</text><text class="s" x="{x+w/2}" y="{y+35}">{b}</text></g>'
    ar=lambda d,c:f'<path class="ar {c}" d="{d}" marker-end="url(#m{c})"/>'
    c=lambda i:92+i*P
    TX=[('Pad','−27 dB'),('Mixer','28 → 144'),('Filter 1','band-pass'),('Amp','+25 dB'),('Filter 2','band-pass'),('Driver','+25 dB'),('Power','50 W'),('Filter','low-pass'),('SWR','pickup')]
    RX=[('Amp, pad','+8 dB'),('Mixer','144 → 28'),('Filter 3','band-pass'),('Amp','+25 dB'),('Filter','low-pass'),('Relay','K2')]
    o+=f'<g class="bx"><rect x="0" y="16" width="72" height="206" rx="4"/><text x="36" y="112">Hermes</text><text x="36" y="128">Lite 2</text></g>'
    for i,(a,b) in enumerate(TX): o+=bx(c(i),16,a,b,'tx')+ar(f'M{c(i)-(20 if i==0 else 10)} 39H{c(i)-2}','tx')
    for i,(a,b) in enumerate(RX): o+=bx(c(i),176,a,b,'rx')+ar(f'M{c(i)} 199H{c(i)-(18 if i==0 else 8)}','rx')
    o+=bx(c(9),96,'Relay','K1','')+ar(f'M{c(8)+74} 39H{c(9)+37}V94','tx')+ar(f'M{c(9)+37} 142V199H{c(5)+76}','rx')
    o+=f'<path class="ar" d="M{c(9)+74} 119h26M{c(9)+100} 119V84m-14 -14l14 14l14 -14M{c(9)+100} 84V66"/><text class="ax" x="{c(9)+100}" y="140" text-anchor="middle">Antenna</text>'
    o+=bx(c(1),96,'Splitter','116 MHz','')+ar(f'M72 119H{c(1)-2}','')+ar(f'M{c(1)+37} 96V64','')+ar(f'M{c(1)+37} 142V174','')
    o+=f'<text class="ax" x="{c(3)}" y="116">Around all this: the sequencer, bias, fan,</text><text class="ax" x="{c(3)}" y="132">heat cutoff, SWR cutoff and monitor</text>'
    m=''.join(f'<marker id="m{k}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path class="mk {k}" d="M0 0L8 4L0 8z"/></marker>' for k in('','tx','rx'))
    return f'<figure class="chart"><div class="scr"><svg class="ch arch" viewBox="0 0 990 230" style="min-width:860px" role="img" aria-label="Block diagram of the transverter"><defs>{m}</defs>{o}</svg></div></figure>'
# ------------------------------------------------ markers
src=''.join(rd(f'part{i}.html') for i in(1,2,3,4))
AREAS=re.findall(r'@@AREA (\w+)\|([^|]+)\|([^@]+)@@',src); STG=re.findall(r'@@STAGE (\w+)\|([^|]+)\|([^@]*)@@',src)
used=[r for a in AREAS for r in a[2].split()]
miss=[r for r in POS if r not in used and r[:2]!='TP']; print('parts not named in any area:',' '.join(miss))
import csv
hand={r:v['Value'] for v in csv.DictReader(open(os.path.join(H,'..','..','hardware','fab','hand_parts.csv')) if os.path.exists(os.path.join(H,'..','..','hardware','fab','hand_parts.csv')) else open(next(os.path.join(d,'hand_parts.csv') for d,_,f in os.walk(os.path.join(H,'..','..','hardware')) if 'hand_parts.csv' in f))) for r in v['References'].split()}
fit=[r for s in STG for r in s[2].split()]
print('hand parts never fitted:',set(hand)-set(fit),'| fitted twice:',{r for r in fit if fit.count(r)>1},'| not hand parts:',set(fit)-set(hand))
IDS=[]
def checks(m):
    o='<div class="cks">'
    for l in m[1].strip().split('\n'):
        i,q,e,s,f=l.split('|'); IDS.append(i)
        tx=re.sub('<.*?>','',q)
        o+=f'<div class="ck" id="k-{i}"><label class="tk"><input type="checkbox" data-c="{i}" id="c-{i}"><span class="q">{q}</span></label><div class="ex"><span class="el">Expect</span> <span class="ev">{e}</span> <b class="src {s}">{s}</b></div><input class="rd" id="r-{i}" data-r="{i}" aria-label="Your reading: {esc(tx,True)}" placeholder="Your reading" maxlength="60" autocomplete="off">'+(f'<div class="fx"><span class="el">Note</span> {f}</div>' if f else '')+'</div>'
    return o+'</div>'
def fits(refs):
    if not refs: return ''
    g={}
    for r in refs: g.setdefault(hand[r],[]).append(r)
    li=''.join(f'<li><b>{esc(v)}</b> <span>{" ".join(r)}</span></li>' for v,r in g.items())
    return f'<div class="fit"><div><h4>Parts for this stage ({len(refs)})</h4><ul class="pl">{li}</ul></div>{bmap(refs,"Where they go")}</div>'
src=re.sub(r'@@CHECKS\n(.*?)\n@@(?=\n)',checks,src,flags=re.S)
n=0
def area(m):
    global n; n+=1; i,t,refs=m[1],m[2],m[3].split()
    return f'<article class="area" id="a-{i}"><h3>{n}. {t}</h3>{sch(i,refs)}<div class="ab">{bmap(refs,"On the board")}<div class="at">{m[4]}</div></div></article>'
src=re.sub(r'@@AREA (\w+)\|([^|]+)\|([^@]+)@@(.*?)@@END@@',area,src,flags=re.S)
src=re.sub(r'@@SCH (\w+)@@',lambda m:sch(m[1],EXTRA[m[1]]),src)
def stage(m):
    i,t,refs,b=m[1],m[2],m[3].split(),m[4]
    b=re.sub(r'@@DO@@\n(.*?)(?=<div class="cks">|<h4>)',lambda q:'<ol class="do">'+q[1]+'</ol>',b,flags=re.S)
    k=i[1:]; b=b.replace('<div class="cks">','<h4>Check</h4><div class="cks">',1)
    if i=='s4': b=b.replace('<h4>Check</h4>',vnamap()+'<h4>Check</h4>')
    return f'<details class="stage" id="{i}"><summary><span class="no">{k}</span><span class="st">{t}</span><span class="pg" data-p="{i}"></span></summary><div class="sb">{fits(refs)}{b}</div></details>'
src=re.sub(r'@@STAGE (\w+)\|([^|]+)\|([^@]*)@@(.*?)@@ENDSTAGE@@',stage,src,flags=re.S)
GR=[('No power',0,4),('Low power',5,10),('In the case',11,13),('Full power',14,17)]
sm='<div class="smap">'+''.join(f'<div><h3>{g}</h3><ol start="{a}">'+''.join(f'<li><a href="#s{k}"><span class="no">{k}</span>{STG[k][1]}</a></li>' for k in range(a,b+1))+'</ol></div>' for g,a,b in GR)+'</div>'
for k,v in dict(ARCH=arch,AREACHIPS=lambda:''.join(f'<a href="#a-{i}">{j}. {t}</a>' for j,(i,t,_) in enumerate(AREAS,1)),TIMING=timing,LEVELS=levels,STAGEMAP=lambda:sm,TPMAP=tpmap,DETECT=detect,FILTER=filt,BIASCHART=bias).items():
    assert src.count(f'@@{k}@@')==1,k; src=src.replace(f'@@{k}@@',v())
assert '@@' not in re.sub('base64,[^"]*','',src),re.findall('.{30}@@.{30}',src)[:5]
assert len(IDS)==len(set(IDS)); print(len(IDS),'checks',len(STG),'stages',len(AREAS),'areas')
for a in re.findall(r'<a href="#([\w-]+)"',src): assert f'id="{a}"' in src,a
def col(h,l): return f'<div><h3>{h}</h3><ul>'+''.join(f'<li><a href="#{a}">{t}</a></li>' for a,t in l)+'</ul></div>'
MENU=[('The guide',[('start','Start'),('safety','Stay safe'),('big','What this box does'),('basics','RF in ten minutes'),('gear','Test equipment'),('order','Build order at a glance')]),
 ('The circuit',[(f'a-{i}',f'{j}. {t}') for j,(i,t,_) in enumerate(AREAS,1)]+[('shield','The shield')]),
 ('Build stages',[(i,f'{i[1:]}. {t}') for i,t,_ in STG]),
 ('Test and tune',[('points','Test points'),('fwdref','What FWD and REF should read'),('tuning','Tuning guide'),('tune-bpf','The three band-pass filters'),('tune-lpf','Output filter and relay'),('tune-bias','Bias and output power'),('tune-swr','High-SWR cutoff'),('tune-drive','Drive level from the radio'),('faults',"When something's wrong"),('record','Your settings')])]
nav=rd('nav.html'); assert '@@MENU@@' in nav
nav=nav.replace('@@MENU@@',''.join(col(h,l) for h,l in MENU))
for a in re.findall(r'<a href="#([\w-]+)"',nav): assert f'id="{a}"' in src,a
page=rd('head.html')+DEFS+nav+'<main>'+src+'</main>'+'<div id="tip" hidden></div><script>'+rd('page.js')+'</script>\n'
if len(sys.argv)>1: open(sys.argv[1],'w').write(page)
i=page.index('</title>')+8
open(os.path.join(H,'..','build-guide.html'),'w').write('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+page[:i]+'</head><body>'+page[i:]+'</body></html>')
print(len(page)//1024,'KB')
