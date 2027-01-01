"""Independent check: reads the finished .kicad_sch files from disk, rebuilds the
netlist from coordinates, applies electrical rules, and simulates the RF paths."""
import re,sys,collections,numpy as np
def parse(t):
    st=[[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)',t):
        if m[2]=='(':st.append([])
        elif m[2]==')':x=st.pop();st[-1].append(x)
        else: st[-1].append(m[1] if m[1] is not None else m[3])
    assert len(st)==1; return st[0][0]
get=lambda n,k:[x for x in n if isinstance(x,list) and x and x[0]==k]
R=lambda v:(round(float(v[0]),3),round(float(v[1]),3))
def load(fn):
    s=parse(open(fn).read()); lib={}
    for y in get(get(s,'lib_symbols')[0],'symbol'):
        lib[y[1]]=dict(power=bool(get(y,'power')),pins=[(get(p,'number')[0][1],get(p,'name')[0][1],p[1],R(get(p,'at')[0][1:3])) for u in get(y,'symbol') for p in get(u,'pin')])
    P={}
    def f(a):
        P.setdefault(a,a)
        while P[a]!=a:a=P[a]
        return a
    def u(a,b):P[f(a)]=f(b)
    ends=collections.Counter();segs=[]
    for w in get(s,'wire'):
        a,b=[R(x[1:3]) for x in get(get(w,'pts')[0],'xy')];u(a,b);ends[a]+=1;ends[b]+=1;segs.append((a,b))
    parts={};pins=[];err=[]
    for y in get(s,'symbol'):
        pr={p[1]:p[2] for p in get(y,'property')};x0,y0=R(get(y,'at')[0][1:3]);L=lib[get(y,'lib_id')[0][1]]
        ref=pr['Reference'];uid=get(y,'uuid')[0][1]
        if ref in parts and ref[0]!='#':err.append('duplicate '+ref)
        parts[ref]=(pr['Value'],pr['Footprint'])
        for n,nm,t,(px,py) in L['pins']:
            q=(round(x0+px,3),round(y0-py,3));ends[q]+=1;f(q);pins.append((ref,n,nm,t,q,L['power']))
            if L['power'] and t=='power_in':u(q,'NET:'+pr['Value'])
    labs=collections.Counter()
    for l in get(s,'label'):
        q=R(get(l,'at')[0][1:3]);u(q,'NET:'+l[1]);labs[l[1]]+=1
        if not ends[q]:err.append(f'label {l[1]} floating at {q}')
    J={R(get(j,'at')[0][1:3]) for j in get(s,'junction')};nc={R(get(j,'at')[0][1:3]) for j in get(s,'no_connect')}
    for q,c in ends.items():
        if c>2 and q not in J:err.append(f'missing junction {q}')
        for v in q:
            if abs(v/1.27-round(v/1.27))>1e-3:err.append(f'off grid {q}')
    for a,b in segs:
        for q in ends:
            if q not in(a,b) and (a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1]) or a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0])):err.append(f'node {q} on wire {a}{b}')
    for a,c in labs.items():
        if c<2:err.append(f'label {a} used once')
    N=collections.defaultdict(list)
    for r,n,nm,t,q,pw in pins:N[f(q)].append((r,n,nm,t,q))
    name={f(k):k[4:] for k in list(P) if isinstance(k,str)}
    for k,v in N.items():
        ty=[x[3] for x in v];real=[x for x in v if x[0][0]!='#'];who=' '.join(x[0]+'.'+x[1] for x in real)
        if len(real)==1 and real[0][4] not in nc:err.append('unconnected '+who)
        if 'power_in' in ty and 'power_out' not in ty:err.append('power input not driven: '+who[:60])
        if sum(t in('output','power_out') for t in ty)>1:err.append('two outputs: '+who[:60])
        if any(t=='input' for t in ty) and not any(t not in('input','power_in') for t in ty):err.append('input not driven: '+who)
    pinnet={(x[0],x[1]):name.get(k,'n%d'%i) for i,(k,v) in enumerate(N.items()) for x in v if x[0][0]!='#'}
    return parts,pinnet,err
SI=dict(p=1e-12,n=1e-9,u=1e-6,k=1e3,R=1)
def val(ref,v,tr):
    if ref in tr:return tr[ref]
    m=re.match(r'([\d.]+)\s*([pnukR]?)',v);return float(m[1])*SI.get(m[2],1)
def ac(parts,pn,a,b,f,tr={},drop=(),ports={}):
    """S21 from net a to net b in 50 ohm, using every R, L and C in the file"""
    f=np.atleast_1d(f)*1e6;nets=sorted(set(pn.values())-{'GND'});ix={n:i for i,n in enumerate(nets)};out=[]
    for ff in f:
        w=2*np.pi*ff;Y=np.eye(len(nets),dtype=complex)*1e-12
        def add(n1,n2,y):
            for p,q in((n1,n2),(n2,n1)):
                if p in ix:
                    Y[ix[p],ix[p]]+=y
                    if q in ix:Y[ix[p],ix[q]]-=y
        for r,(v,_) in parts.items():
            if re.match(r'[RLC]\d',r) and r not in drop:
                x=val(r,v,tr);n1,n2=pn[r,'1'],pn[r,'2']
                y=1/x if r[0]=='R' else 1/(1j*w*x+w*x/(120 if 'air' in v else 40)) if r[0]=='L' else 1/(1/(1j*w*x)+1/(w*x*400))
                add(n1,n2,y)
        for n in('+5V','+12V','5V_TX','5V_RX'):add(n,'GND',1e3)
        for n in{a,b}|set(ports):add(n,'GND',1/50)
        I=np.zeros(len(nets),complex);I[ix[a]]=2/50
        V=np.linalg.solve(Y,I);out.append((20*np.log10(abs(V[ix[b]])),20*np.log10(abs(V[ix[a]]-1)+1e-9)))
    return np.array(out)
if __name__=='__main__':
    import boards
    d='transverter';parts,pn,err=load(f'{d}/{d}.kicad_sch');print(sum(r[0]!='#' for r in parts),'parts;',len(set(pn.values())),'nets; rule errors:',err or 'none')
    g=boards.T.nets();A={frozenset((r,n) for r,n,_ in v) for v in g.values()};B=collections.defaultdict(set)
    for k,n in pn.items():B[n].add(k)
    print('netlist read back matches:',A=={frozenset(v) for v in B.values()})
    n=lambda r,p:pn[r,p];U={v:[r for r,(w,_) in parts.items() if w==v] for v in('ADE-1+','PGA-103+','RA80H1415M1')}
    tr={}
    for r,(w,_) in parts.items():
        if w=='3-10p':
            near=[q for q,(z,_) in parts.items() if q[0]=='C' and z in('12p','15p') and pn[q,'1']==pn[r,'1']][0];tr[r]=9.4e-12 if parts[near][0]=='12p' else 11.1e-12   # trimmer plus the board's own copper (rf/board_rf.py)
    m=U['RA80H1415M1'][0];print(U)
    for nm,a,b,fs in(('TX pad',n('J1','1'),n('U1','2'),[28]),('Filter 1',n('U1','3'),n('U2','1'),[88,116,144,146,148]),('Filter 2+pad',n('U2','3'),n('U3','1'),[116,144,146,148]),('Driver to module',n('U3','3'),n(m,'1'),[146]),('RX in',n('K2','11'),n('U4','1'),[7,14,28,146,300,900,2440]),('RX filter',n('U4','3'),n('U5','3'),[88,116,144,146,148]),('RX mixer network',n('U5','2'),n('U15','1'),[28,30,116]),('RX pad and low-pass',n('U15','3'),n('J2','1'),[28,30,116]),('Output filter',n(m,'4'),n('DC1','1'),[144,148,288,432])):
        r=ac(parts,pn,a,b,fs,tr);print('  ',nm,' '.join(f'{f}:{x[0]:.2f}' for f,x in zip(fs,r)))
    for t,o in(('U1','U5'),('U5','U1')):print('  LO to',t,ac(parts,pn,n('J3','1'),n(t,'6'),[116],tr,ports=[n(o,'6')]).round(1)[0])
