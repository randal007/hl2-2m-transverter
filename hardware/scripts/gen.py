import uuid, re, json, os, csv, collections
G=2.54
U=lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL,s))
# ---- symbol library: pins (number,name,x,y in grid, y DOWN), graphics in grid units (y down)
def L(*p): return ('poly',p)
def pinset(*a): return [dict(n=n,name=nm,x=x,y=y,t=t) for n,nm,x,y,t in a]
S={}
def two(name,pre,gh,gv):
    S[name+'_H']=dict(pre=pre,pins=pinset(('1','~',-2,0,'passive'),('2','~',2,0,'passive')),g=gh,ref=(0,-1.3),val=(0,1.5))
    S[name+'_V']=dict(pre=pre,pins=pinset(('1','~',0,-2,'passive'),('2','~',0,2,'passive')),g=gv,ref=(1.0,-.5),val=(1.0,.6),just='left')
def rot(g): return [('poly',[(-y,x) for x,y in q[1]]) if q[0]=='poly' else ('rect',-q[4],q[1],-q[2],q[3]) for q in g]
r=[('rect',-1,-.4,1,.4),L((-2,0),(-1,0)),L((1,0),(2,0))]
c=[L((-.25,-.8),(-.25,.8)),L((.25,-.8),(.25,.8)),L((-2,0),(-.25,0)),L((.25,0),(2,0))]
bump=[(-1.2,0)]+[(-1.2+.6*k+d,-h) for k in range(4) for d,h in ((.1,.4),(.3,.55),(.5,.4),(.6,0))]
l=[('poly',bump),L((-2,0),(-1.2,0)),L((1.2,0),(2,0))]
ct=c+[L((-.8,.9),(.9,-.9)),L((.4,-.9),(.9,-.9),(.9,-.4))]
nt=r+[L((-1.1,.8),(-.7,.8),(.8,-.8))]
d=[L((-.5,-.6),(-.5,.6),(.5,0),(-.5,-.6)),L((.5,-.6),(.5,.6)),L((-2,0),(-.5,0)),L((.5,0),(2,0))]
for n,p,g in(('R','R',r),('C','C',c),('L','L',l),('CT','C',ct),('NTC','TH',nt),('F','F',r)): two(n,p,g,rot(g))
# diode: pin A left / K right ; vertical with K on top
S['D_H']=dict(pre='D',pins=pinset(('2','A',-2,0,'passive'),('1','K',2,0,'passive')),g=d,ref=(0,-1.3),val=(0,1.5))
S['D_V']=dict(pre='D',pins=pinset(('1','K',0,-2,'passive'),('2','A',0,2,'passive')),g=[('poly',[(y,-x) for x,y in q[1]]) for q in d],ref=(1.0,-.5),val=(1.0,.6),just='left')
S['BAT54_H']=dict(pre='D',pins=pinset(('1','A',-2,0,'passive'),('3','K',2,0,'passive')),g=d,ref=(0,-1.3),val=(0,1.5))
S['BAT54_HR']=dict(pre='D',pins=pinset(('3','K',-2,0,'passive'),('1','A',2,0,'passive')),g=[('poly',[(-x,y) for x,y in q[1]]) for q in d],ref=(0,-1.3),val=(0,1.5))
two('SW','SW',[L((-2,0),(-.9,0)),L((-.9,0),(.8,-.9)),L((.9,0),(2,0))],rot([L((-2,0),(-.9,0)),L((-.9,0),(.8,-.9)),L((.9,0),(2,0))]))
led=d+[L((-.1,-.9),(.4,-1.4)),L((.4,-.9),(.9,-1.4))]
S['LED_H']=dict(pre='D',pins=pinset(('2','A',-2,0,'passive'),('1','K',2,0,'passive')),g=led,ref=(0,1.5),val=(0,2.4))
S['GND']=dict(pre='#PWR',power=1,pins=pinset(('1','GND',0,0,'power_in')),g=[L((0,0),(0,.6)),L((-.7,.6),(.7,.6)),L((-.4,.85),(.4,.85)),L((-.15,1.1),(.15,1.1))],ref=(0,2.6),val=(0,2),hide=1)
S['PWR_FLAG']=dict(pre='#FLG',power=1,pins=pinset(('1','pwr',0,0,'power_out')),g=[L((0,0),(0,-.5),(-.4,-.9),(0,-1.3),(.4,-.9),(0,-.5))],ref=(0,-2.4),val=(0,-1.8),hide=1)
def box(pre,w,h,pins,**k):
    g=[('rect',-w,-h,w,h)]
    for p in pins:
        x,y=p['x'],p['y']
        ex=max(-w,min(w,x));ey=max(-h,min(h,y)); g.append(L((x,y),(ex,ey)))
    return dict(pre=pre,pins=pins,g=g,ref=(0,-h-.6 if not k.get('refy') else k['refy']),val=(0,h+.9 if not k.get('valy') else k['valy']),names=1)
S['PGA103']=box('U',2,1.5,pinset(('1','IN',-4,0,'input'),('3','OUT/5V',4,0,'output'),('2','GND',0,3,'power_in')),valy=-2.1,refy=-2.9)
gm=[('1','GND',-1,3,'passive'),('4','GND',0,3,'passive'),('5','GND',1,3,'passive'),('6','LO',0,-4,'passive')]
S['MIX_IFL']=box('U',2,2,pinset(('2','IF',-4,0,'passive'),('3','RF',4,0,'passive'),*gm),valy=-2.5,refy=-3.4)
S['MIX_RFL']=box('U',2,2,pinset(('3','RF',-4,0,'passive'),('2','IF',4,0,'passive'),*gm),valy=-2.5,refy=-3.4)
for k in('MIX_IFL','MIX_RFL'): S[k]['ref']=(-2.4,-3.4);S[k]['val']=(-2.4,-2.5)
S['SMA_L']=box('J',1,1,pinset(('1','In',3,0,'passive'),('2','Ext',0,3,'passive')))
S['SMA_R']=box('J',1,1,pinset(('1','In',-3,0,'passive'),('2','Ext',0,3,'passive')))
for k in('SMA_L','SMA_R'): S[k]['val']=(0,-1.6);S[k]['ref']=(0,-2.5)
def conn(n): return box('J',1,n/2*2+.0,pinset(*[(str(i+1),str(i+1),3,-n+1+2*i,'passive') for i in range(n)]))
for n in(2,3,4,6): S[f'CONN{n}']=conn(n)
S['CONN2L']=box('J',1,2,pinset(('1','+',-3,-1,'passive'),('2','-',-3,1,'passive')))
# 3-pin PC fan header: pin 1 ground (black), 2 +12 V (red), 3 tach (yellow)
S['FAN3']=box('J',1.5,2,pinset(('2','+12V',-3.5,-1,'passive'),('1','GND',-3.5,1,'passive'),('3','TACH',3.5,0,'passive')))
S['L7805']=box('U',2.5,1.5,pinset(('1','IN',-4,0,'power_in'),('3','OUT',4,0,'power_out'),('2','GND',0,3,'power_in')),valy=-2.1,refy=-2.9)
fet=lambda pre,names,dy: None
# FETs drawn as boxes: G left, D top/bottom
S['PMOS']=box('Q',1.5,1.5,pinset(('1','G',-3,0,'input'),('2','S',0,-3,'passive'),('3','D',0,3,'passive')))
S['NMOS']=box('Q',1.5,1.5,pinset(('1','G',-3,0,'input'),('3','D',0,-3,'passive'),('2','S',0,3,'passive')))
for k in('PMOS','NMOS'): S[k]['ref']=(1.9,-.5);S[k]['val']=(1.9,.6);S[k]['just']='left'
S['LM2901']=box('U',4,7,pinset(('7','1IN+',-6,-6,'input'),('6','1IN-',-6,-5,'input'),('5','2IN+',-6,-2,'input'),('4','2IN-',-6,-1,'input'),('9','3IN+',-6,2,'input'),('8','3IN-',-6,3,'input'),('11','4IN+',-6,5,'input'),('10','4IN-',-6,6,'input'),('1','1OUT',6,-5.0,'open_collector'),('2','2OUT',6,-2,'open_collector'),('14','3OUT',6,2,'open_collector'),('13','4OUT',6,5,'open_collector'),('3','VCC',0,-9,'power_in'),('12','GND',0,9,'power_in')),refy=-7.6)
S['LM2901']['ref']=(-3,-7.6);S['LM2901']['val']=(-3,7.9)

S['LM35']=box('U',2,1.5,pinset(('1','+VS',0,-3,'power_in'),('2','GND',0,3,'power_in'),('3','OUT',4,0,'output')))
S['LM35']['ref']=(1.2,-2.9);S['LM35']['val']=(1.2,-2.0);S['LM35']['just']='left'
S['INA226']=box('U',3,4,pinset(('10','IN+',-5,-3,'passive'),('9','IN-',-5,-1,'passive'),('8','VBUS',-5,1,'passive'),('4','SDA',5,-3,'passive'),('5','SCL',5,-1,'passive'),('3','ALERT',5,1,'open_collector'),('1','A1',-2,6,'passive'),('2','A0',0,6,'passive'),('7','GND',2,6,'power_in'),('6','VS',0,-6,'power_in')))
S['INA226']['ref']=(-3,-5.4);S['INA226']['val']=(-3,-4.6)
S['XIAO']=box('U',4,8,pinset(('1','D0 GPIO1',-6,-6,'passive'),('2','D1 GPIO2',-6,-4,'passive'),('3','D2 GPIO3',-6,-2,'passive'),('4','D3 GPIO4',-6,0,'passive'),('5','D4 SDA',-6,2,'passive'),('6','D5 SCL',-6,4,'passive'),('7','D6 TX',-6,6,'passive'),('14','5V',6,-6,'power_in'),('13','GND',6,-4,'power_in'),('12','3V3',6,-2,'power_out'),('11','D10 GPIO9',6,0,'passive'),('10','D9 GPIO8',6,2,'passive'),('9','D8 GPIO7',6,4,'passive'),('8','D7 GPIO44',6,6,'passive')))
S['OPA4']=box('U',4,8,pinset(('3','A+',-6,-6,'input'),('5','B+',-6,-2,'input'),('10','C+',-6,2,'input'),('12','D+',-6,6,'input'),('1','A OUT',6,-6,'output'),('2','A-',6,-5,'input'),('7','B OUT',6,-2,'output'),('6','B-',6,-1,'input'),('8','C OUT',6,2,'output'),('9','C-',6,3,'input'),('14','D OUT',6,6,'output'),('13','D-',6,7,'input'),('4','VDD',0,-10,'power_in'),('11','VSS',0,10,'power_in')))
S['OPA4']['ref']=(-3,-8.6);S['OPA4']['val']=(-3,8.9)
S['DCIN']=box('J',1.4,2,pinset(('1','+',3,-1,'passive'),('2','-',3,1,'passive')))
S['RAMOD']=box('U',6,4,pinset(('1','RF IN',-8,0,'passive'),('4','RF OUT',8,0,'passive'),('2','VGG',-3,-6,'power_in'),('3','VDD',3,-6,'power_in'),('5','FIN',0,6,'power_in')))
S['RAMOD']['ref']=(-6,5);S['RAMOD']['val']=(4,5)
# Omron terminal numbers, as on the G2RL-2 and G6K-2F-Y drawings and KiCad's footprints: 11/21 common, 12/22 NC, 14/24 NO, A1/A2 coil
S['RELAY']=box('K',5,5,pinset(('14','NO A',-7,-3,'passive'),('12','NC A',-7,-1,'passive'),('11','COM A',7,-2,'passive'),('24','NO B',-7,1,'passive'),('22','NC B',-7,3,'passive'),('21','COM B',7,2,'passive'),('A1','COIL+',-2,-7,'passive'),('A2','COIL-',-2,7,'passive')))
S['RELAY']['ref']=(2.5,-6.6);S['RELAY']['val']=(2.5,-5.8)
S['COUPLER']=box('DC',4,1.5,pinset(('1','IN',-6,0,'passive'),('2','OUT',6,0,'passive'),('3','FWD',-2,3,'passive'),('4','REF',2,3,'passive')),valy=-2.1,refy=-2.9)
S['LM393']=box('U',4,4,pinset(('3','1IN+',-6,-3,'input'),('2','1IN-',-6,-1,'input'),('5','2IN+',-6,1,'input'),('6','2IN-',-6,3,'input'),('1','1OUT',6,-2,'open_collector'),('7','2OUT',6,2,'open_collector'),('8','VCC',0,-6,'power_in'),('4','GND',0,6,'power_in')))
S['LM393']['ref']=(-3,-4.6);S['LM393']['val']=(-3,4.9)
S['POT']=box('RV',.5,1.2,pinset(('1','1',0,-2,'passive'),('3','3',0,2,'passive'),('2','W',2,0,'passive')))
S['POT']['ref']=(-.9,-.5);S['POT']['val']=(-.9,.6);S['POT']['just']='right';S['POT']['names']=0
# Test pad: one bare round pad on a net, no part to buy or fit
S['TP']=dict(pre='TP',pins=pinset(('1','~',0,0,'passive')),g=[L((0,0),(0,-.6)),L((-.4,-.6),(.4,-.6),(.4,-1.2),(-.4,-1.2),(-.4,-.6))],ref=(.7,-1.1),val=(.7,-.3),just='left',nobom=True)
FP=dict(R='Resistor_SMD:R_0805_2012Metric',C='Capacitor_SMD:C_0805_2012Metric',CT='tv:C_Trimmer_SGC3S',L='',NTC='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',F='')
class Sch:
    def __init__(s,name,title,comments,paper=('A3',420,297)):
        s.name,s.title,s.com,s.paper=name,title,comments,paper
        s.ox=s.oy=s.bx=s.by=0;s.nc=[];s.items=[];s.wires=[];s.labels=[];s.texts=[];s.cnt=collections.Counter();s.root=U(name)
    def add(s,sym,x,y,val='',fp=None,ref=None,dnp=False,note=''):
        d=S[sym]; x+=s.ox+s.bx;y+=s.oy+s.by
        if ref is None: s.cnt[d['pre']]+=1; ref=f"{d['pre']}{s.cnt[d['pre']]}"
        if fp is None: fp=FP.get(sym.split('_')[0],'')
        s.items.append(dict(sym=sym,x=x,y=y,val=val or sym,fp=fp,ref=ref,dnp=dnp,note=note)); return ref
    def w(s,*p):
        for a,b in zip(p,p[1:]):
            a=(a[0]+s.ox+s.bx,a[1]+s.oy+s.by);b=(b[0]+s.ox+s.bx,b[1]+s.oy+s.by)
            assert a!=b and (a[0]==b[0] or a[1]==b[1]),(a,b); s.wires.append((a,b))
    def lab(s,x,y,t,right=False): s.labels.append((x+s.ox+s.bx,y+s.oy+s.by,t,right))
    def noc(s,x,y): s.nc.append((x+s.ox+s.bx,y+s.oy+s.by))
    def gnd(s,x,y): s.add('GND',x,y,'GND')
    def txt(s,x,y,t,size=2): s.texts.append((x+s.ox+s.bx,y+s.oy+s.by,t,size))
    def row(s,x,y,items):
        """draw a left-to-right chain; returns x of the last node. An entry is (kind, part, value, footprint, fixed reference)"""
        for it in items:
            k=it[0]
            if k=='s': s.add(it[1]+'_H',x+2,y,it[2],*(it[3:5])); x+=4
            elif k=='p':
                s.add(it[1]+'_V',x,y+2,it[2],*(it[3:5])); s.gnd(x,y+4)
            elif k=='w': s.w((x,y),(x+it[1],y)); x+=it[1]
            elif k=='l': s.lab(x,y,it[1])
        return x
    # ---- connectivity
    def split(s):
        pts={p for w in s.wires for p in w}|{(x,y) for x,y,_,_ in s.labels}
        for i in s.items:
            for p in S[i['sym']]['pins']: pts.add((round(i['x']+p['x'],3),round(i['y']+p['y'],3)))
        out=[]
        for a,b in s.wires:
            k=0 if a[1]==b[1] else 1
            m=sorted([q for q in pts if q[1-k]==a[1-k] and min(a[k],b[k])<=q[k]<=max(a[k],b[k])])
            for c,d in zip(m,m[1:]): 
                if (c,d) not in out: out.append((c,d))
        s.wires=out
    def nets(s):
        s.split()
        P={}
        def f(a):
            P.setdefault(a,a)
            while P[a]!=a: P[a]=P[P[a]];a=P[a]
            return a
        def u(a,b): P[f(a)]=f(b)
        pts=set()
        for a,b in s.wires: u(a,b);pts|={a,b}
        pin=[]
        for i in s.items:
            for p in S[i['sym']]['pins']:
                q=(round(i['x']+p['x'],3),round(i['y']+p['y'],3)); pin.append((q,i,p)); f(q);pts.add(q)
        for x,y,t,_ in s.labels: f((x,y));pts.add((x,y));u((x,y),'L:'+t)
        for q,i,p in pin:
            if i['sym']=='GND': u(q,'L:GND')
        # no node may lie inside a wire without an endpoint there
        for (a,b) in s.wires:
            for q in pts:
                if q in(a,b):continue
                if a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1]) or a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0]):
                    raise SystemExit(f'{s.name}: node {q} inside wire {a}-{b}')
        N=collections.defaultdict(list)
        for q,i,p in pin:
            if i['ref'][0]!='#': N[f(q)].append((i['ref'],p['n'],p['name']))
        nm={}
        for _,_,t,_ in s.labels: nm[f('L:'+t)]=t
        if 'L:GND' in P: nm[f('L:GND')]='GND'
        return {nm.get(k,f'N{n}'):v for n,(k,v) in enumerate(N.items())}
    # ---- KiCad 8 file
    def kicad(s):
        o=[];q=json.dumps
        f=lambda v:('%.4f'%(v*G)).rstrip('0').rstrip('.')
        ef=lambda j='',h='',z=1.27:f'(effects (font (size {z} {z})){f" (justify {j})" if j else ""}{" (hide yes)" if h else ""})'
        o.append(f'(kicad_sch (version 20231120) (generator "tv_gen") (generator_version "1.0") (uuid "{s.root}") (paper {s.paper[0]})')
        o.append(f'(title_block (title {q(s.title)}) (date "2027-01-01") (rev "1.1") (company "Randal Warren, VE7NHW") '+' '.join(f'(comment {i+1} {q(c)})' for i,c in enumerate(s.com))+')')
        o.append('(lib_symbols')
        for n in sorted({i['sym'] for i in s.items}):
            d=S[n];pw='(power) ' if d.get('power') else ''
            names='(pin_names (offset 0.5))' if d.get('names') else '(pin_names (offset 0) hide)'
            pn='' if d.get('names') else '(pin_numbers hide) '
            o.append(f'(symbol "tv:{n}" {pw}{pn}{names} (exclude_from_sim no) (in_bom yes) (on_board yes)')
            for k,v,h in(('Reference',d['pre'],''),('Value',n,''),('Footprint','','y'),('Datasheet','','y'),('Description','','y')): o.append(f'(property "{k}" {q(v)} (at 0 0 0) {ef("",h)})')
            o.append(f'(symbol "{n}_0_1"')
            for g in d['g']:
                if g[0]=='rect': o.append(f'(rectangle (start {f(g[1])} {f(-g[2])}) (end {f(g[3])} {f(-g[4])}) (stroke (width 0.2) (type default)) (fill (type none)))')
                else: o.append('(polyline (pts '+' '.join(f'(xy {f(x)} {f(-y)})' for x,y in g[1])+') (stroke (width 0.2) (type default)) (fill (type none)))')
            o.append(f') (symbol "{n}_1_1"')
            for p in d['pins']:
                # zero-length pins: the lead is drawn as graphics
                a=0 if p['x']<0 else 180 if p['x']>0 else (270 if p['y']<0 else 90)
                o.append(f'(pin {p["t"]} line (at {f(p["x"])} {f(-p["y"])} {a}) (length 0) (name {q(p["name"])} {ef("","",0.9)}) (number "{p["n"]}" {ef("","",0.9)}))')
            o.append('))')
        o.append(')')
        cnt=collections.Counter()
        for a,b in s.wires: cnt[a]+=1;cnt[b]+=1
        for i in s.items:
            for p in S[i['sym']]['pins']: cnt[(round(i['x']+p['x'],3),round(i['y']+p['y'],3))]+=1
        s.j=[k for k,v in cnt.items() if v>2]
        for x,y in s.j: o.append(f'(junction (at {f(x)} {f(y)}) (diameter 0) (color 0 0 0 0) (uuid "{U(f"{s.name}j{x},{y}")}"))')
        for a,b in s.wires: o.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{U(f"{s.name}w{a}{b}")}"))')
        for x,y in s.nc: o.append(f'(no_connect (at {f(x)} {f(y)}) (uuid "{U(f"{s.name}n{x},{y}")}"))')
        for n,(x,y,t,z) in enumerate(s.texts): o.append(f'(text {q(t)} (exclude_from_sim no) (at {f(x)} {f(y)} 0) {ef("left bottom","",z)} (uuid "{U(f"{s.name}t{n}")}"))')
        for n,(x,y,t,rt) in enumerate(s.labels): o.append(f'(label {q(t)} (at {f(x)} {f(y)} {180 if rt else 0}) {ef("right bottom" if rt else "left bottom")} (uuid "{U(f"{s.name}l{n}")}"))')
        for i in s.items:
            d=S[i['sym']];h='y' if d.get('hide') else '';jj=d.get('just','')
            o.append(f'(symbol (lib_id "tv:{i["sym"]}") (at {f(i["x"])} {f(i["y"])} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if h or d.get("nobom") else "yes"}) (on_board yes) (dnp {"yes" if i["dnp"] else "no"}) (uuid "{U(s.name+i["ref"])}")')
            for k,v,(px,py),hh in(('Reference',i['ref'],d['ref'],h),('Value',i['val'],d['val'],h),('Footprint',i['fp'],(0,0),'y'),('Datasheet','',(0,0),'y'),('Description',i['note'],(0,0),'y')):
                o.append(f'(property "{k}" {q(v)} (at {f(i["x"]+px)} {f(i["y"]+py)} 0) {ef(jj,hh)})')
            for p in d['pins']: o.append(f'(pin "{p["n"]}" (uuid "{U(s.name+i["ref"]+p["n"])}"))')
            o.append(f'(instances (project "{s.name}" (path "/{s.root}" (reference "{i["ref"]}") (unit 1)))))')
        o.append('(sheet_instances (path "/" (page "1"))))')
        return '\n'.join(o)+'\n'
    def svg(s):
        k=10;W,H=s.paper[1]/G*k,s.paper[2]/G*k;e=[]
        esc=lambda t:t.replace('&','&amp;').replace('<','&lt;')
        T=lambda x,y,t,z=9,a='middle',c='#123':e.append(f'<text x="{x*k:.1f}" y="{y*k:.1f}" font-size="{z}" text-anchor="{a}" fill="{c}">{esc(t)}</text>')
        for a,b in s.wires: e.append(f'<path d="M{a[0]*k} {a[1]*k}L{b[0]*k} {b[1]*k}" stroke="#0a7a3b"/>')
        for x,y in s.j: e.append(f'<circle cx="{x*k}" cy="{y*k}" r="2.6" fill="#0a7a3b"/>')
        for i in s.items:
            d=S[i['sym']];X,Y=i['x'],i['y']
            for g in d['g']:
                if g[0]=='rect': e.append(f'<rect x="{(X+g[1])*k}" y="{(Y+g[2])*k}" width="{(g[3]-g[1])*k}" height="{(g[4]-g[2])*k}" stroke="#8a1620" fill="#fffbe6"/>')
                else: e.append('<path d="M'+'L'.join(f'{(X+x)*k:.1f} {(Y+y)*k:.1f}' for x,y in g[1])+'" stroke="#8a1620"/>')
            if d.get('hide'): continue
            a={'left':'start','right':'end'}.get(d.get('just'),'middle')
            T(X+d['ref'][0],Y+d['ref'][1]+.3,i['ref'],9,a,'#0b5c8a');T(X+d['val'][0],Y+d['val'][1]+.3,i['val'],9,a)
            if d.get('names'):
                for p in d['pins']:
                    r=next(g for g in d['g'] if g[0]=='rect')
                    if p['x']<r[1]: T(X+r[1]+.2,Y+p['y']+.3,p['name'],7,'start');T(X+p['x']+.2,Y+p['y']-.2,p['n'],7,'start','#a33')
                    elif p['x']>r[3]: T(X+r[3]-.2,Y+p['y']+.3,p['name'],7,'end');T(X+p['x']-.2,Y+p['y']-.2,p['n'],7,'end','#a33')
                    elif p['y']<r[2]: T(X+p['x'],Y+r[2]+.8,p['name'],7);T(X+p['x']+.2,Y+r[2]-.5,p['n'],7,'start','#a33')
                    else: T(X+p['x'],Y+r[4]-.25,p['name'] if len(i['sym'])<7 and i['sym'][:3]!='MIX' or p['n']=='12' else '',7);T(X+p['x']+.15,Y+r[4]+.7,p['n'],7,'start','#a33')
        for x,y in s.nc: e.append(f'<path d="M{x*k-5} {y*k-5}l10 10m0 -10l-10 10" stroke="#06c"/>')
        for x,y,t,rt in s.labels: T(x+(-.1 if rt else .1),y-.25,t,10,'end' if rt else 'start','#111')
        for x,y,t,z in s.texts: T(x,y,t,z*6.2,'start','#333')
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" font-family="Helvetica,Arial,sans-serif"><rect width="100%" height="100%" fill="#fff"/><g fill="none" stroke-width="1.5">{"".join(x for x in e if x[:5]!="<text")}</g>{"".join(x for x in e if x[:5]=="<text")}</svg>'
