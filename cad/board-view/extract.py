"""Read transverter.kicad_pcb into board.json for the 3D viewer in this folder: python3 cad/board-view/extract.py
Then serve the folder (python3 -m http.server) and open index.html."""
import json,math,os,re
HERE=os.path.dirname(os.path.abspath(__file__))
def parse(s):
    tok=re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)',s)
    st=[[]]
    for m in tok:
        if m.group(2)=='(':st.append([])
        elif m.group(2)==')':
            x=st.pop();st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]
t=parse(open(HERE+'/../../hardware/transverter/transverter.kicad_pcb').read())
g=lambda n,k:[x for x in n if isinstance(x,list) and x and x[0]==k]
g1=lambda n,k:(g(n,k) or [None])[0]
R=lambda v:round(float(v),2)
OX,OY=50,50
def rot(x,y,a):
    a=math.radians(a);return x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
out={}
def arc(s,m,e,n=6):
    (x1,y1),(x2,y2),(x3,y3)=s,m,e
    d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))
    if abs(d)<1e-9:return [s,m,e]
    a,b,c=x1*x1+y1*y1,x2*x2+y2*y2,x3*x3+y3*y3
    cx=(a*(y2-y3)+b*(y3-y1)+c*(y1-y2))/d;cy=(a*(x3-x2)+b*(x1-x3)+c*(x2-x1))/d
    r=math.hypot(x1-cx,y1-cy);A=[math.atan2(p[1]-cy,p[0]-cx) for p in(s,m,e)]
    f=lambda u,v:(v-u)%(2*math.pi)
    sw=f(A[0],A[2]) if f(A[0],A[1])<=f(A[0],A[2]) else f(A[0],A[2])-2*math.pi
    n=max(4,int(abs(sw)*r/0.4)+3);n=min(n,40)
    return [(cx+r*math.cos(A[0]+sw*i/n),cy+r*math.sin(A[0]+sw*i/n)) for i in range(n+1)]
P=lambda n,k:tuple(map(float,g1(n,k)[1:3]))
# outline chains
S=[]
for x in t:
    if x[0] in('gr_line','gr_arc') and g1(x,'layer')[1]=='Edge.Cuts':
        S.append([P(x,'start'),P(x,'end')] if x[0]=='gr_line' else arc(P(x,'start'),P(x,'mid'),P(x,'end')))
loops=[]
near=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])<.02
while S:
    c=S.pop()
    go=True
    while go and not near(c[0],c[-1]):
        go=False
        for i,s in enumerate(S):
            if near(s[0],c[-1]):c+=s[1:]
            elif near(s[-1],c[-1]):c+=s[::-1][1:]
            else:continue
            S.pop(i);go=True;break
    assert near(c[0],c[-1]);loops.append([[R(x-OX),R(y-OY)] for x,y in c[:-1]])
loops.sort(key=lambda l:-(max(p[0] for p in l)-min(p[0] for p in l)))
out['loops']=loops
L={k:{'p':[],'s':[]} for k in('F.Cu','In1.Cu','In2.Cu','B.Cu')}
for z in g(t,'zone'):
    for f in g(z,'filled_polygon'):
        q=[]
        for a in g1(f,'pts')[1:]:
            pts=[(float(a[1]),float(a[2]))] if a[0]=='xy' else arc(P(a,'start'),P(a,'mid'),P(a,'end'))
            for x,y in pts:
                w=(round((x-OX)*100),round((y-OY)*100))
                if not q or abs(w[0]-q[-1][0])+abs(w[1]-q[-1][1])>1:q.append(w)
        d=[];px=py=0
        for x,y in q:d+=[x-px,y-py];px,py=x,y
        L[f[1][1]]['p'].append(d)
for s in g(t,'segment'):
    a,b=P(s,'start'),P(s,'end');L[g1(s,'layer')[1]]['s'].append([R(a[0]-OX),R(a[1]-OY),R(b[0]-OX),R(b[1]-OY),R(g1(s,'width')[1])])
assert not g(t,'arc')
out['layers']=L
out['vias']=[[R(float(g1(v,'at')[1])-OX),R(float(g1(v,'at')[2])-OY),R(g1(v,'size')[1]),R(g1(v,'drill')[1])] for v in g(t,'via')]
pads=[];silk=[];txt=[];parts=[]
D=json.loads
for f in g(t,'footprint'):
    at=g1(f,'at');fx,fy=float(at[1])-OX,float(at[2])-OY;fa=float(at[3]) if len(at)>3 else 0
    T=lambda x,y:(lambda r:(R(fx+r[0]),R(fy+r[1])))(rot(float(x),float(y),fa))
    pr={x[1]:x for x in g(f,'property')};ref=pr['Reference'][2]
    lp=[];nets={}
    for p in g(f,'pad'):
        a=g1(p,'at');sz=g1(p,'size');dr=g1(p,'drill');ly=g1(p,'layers')[1:]
        x,y=T(a[1],a[2]);pa=float(a[3]) if len(a)>3 else 0
        d=[]
        if dr:
            n=[float(v) for v in dr[1:] if isinstance(v,str) and v!='oval'];d=[n[0],n[1] if len(n)>1 else n[0]]
        ex=[]
        pm=g1(p,'primitives')
        if pm:
            for q in g(pm,'gr_poly'):
                ex.append([[R(v) for v in rot(float(c[1]),float(c[2]),pa)] for c in g1(q,'pts')[1:]])
        rr=g1(p,'roundrect_rratio')
        side=('F' if any(l in('F.Mask','*.Mask') for l in ly) else '')+('B' if any(l in('B.Mask','*.Mask') for l in ly) else '')
        cu=('F' if any(l in('F.Cu','*.Cu','F&B.Cu') for l in ly) else '')+('B' if any(l in('B.Cu','*.Cu','F&B.Cu') for l in ly) else '')
        pads.append([x,y,pa%360,p[3],R(sz[1]),R(sz[2]),R(rr[1]) if rr else 0,d,side,cu,ex,1 if p[2]=='np_thru_hole' else 0])
        lp.append([p[1],R(a[1]),R(a[2]),R(sz[1]),R(sz[2]),1 if d else 0])
        n=g1(p,'net')
        if n and p[1]:nets.setdefault(p[1],n[-1])
    for k in f:
        if not isinstance(k,list) or not k[0].startswith('fp_'):continue
        ly=g1(k,'layer')
        if not ly or ly[1]!='F.SilkS':continue
        st=g1(k,'stroke');w=R(g1(st,'width')[1]) if st else .12
        fill=(g1(k,'fill') or [0,'no'])[1] in('yes','solid')
        if k[0]=='fp_line':silk.append([[T(*P(k,'start')),T(*P(k,'end'))],w,0])
        elif k[0]=='fp_arc':silk.append([[T(*q) for q in arc(P(k,'start'),P(k,'mid'),P(k,'end'))],w,0])
        elif k[0]=='fp_rect':
            (a,b),(c,d)=P(k,'start'),P(k,'end');silk.append([[T(a,b),T(c,b),T(c,d),T(a,d),T(a,b)],w,int(fill)])
        elif k[0]=='fp_poly':
            q=[T(c[1],c[2]) for c in g1(k,'pts')[1:]];silk.append([q+[q[0]],w,int(fill)])
        elif k[0]=='fp_circle':
            (a,b),(c,d)=P(k,'center'),P(k,'end');r=math.hypot(c-a,d-b)
            silk.append([[T(a+r*math.cos(i*math.pi/16),b+r*math.sin(i*math.pi/16)) for i in range(33)],w,int(fill)])
    for k in [x for x in g(f,'property') if x[1] in('Reference','Value')]+g(f,'fp_text'):
        if g1(k,'layer')[1]!='F.SilkS' or 'hide' in k or (g1(k,'hide') or [0,'no'])[1]=='yes':continue
        s=k[2].replace('${REFERENCE}',ref);a=g1(k,'at');x,y=T(a[1],a[2]);an=(float(a[3]) if len(a)>3 else 0)%360
        if 90<an<=270:an-=180
        txt.append([s,x,y,an%360,R(g1(g1(g1(k,'effects'),'font'),'size')[1])])
    parts.append([ref,pr['Value'][2],f[1],R(fx),R(fy),fa,lp,nets])
bare={}
for x in t:
    if x[0]=='gr_line' and g1(x,'layer')[1]=='F.Mask':
        a,b=P(x,'start'),P(x,'end');bare.setdefault(float(g1(g1(x,'stroke'),'width')[1]),[]).append([[R(a[0]-OX),R(a[1]-OY)],[R(b[0]-OX),R(b[1]-OY)]])
out['bare']=[]
for w,S in bare.items():   # square the corners by extending each side half a width
    for a,b in S:
        dx,dy=(b[0]>a[0])-(b[0]<a[0]),(b[1]>a[1])-(b[1]<a[1]);h=w/2;out['bare'].append([[[R(a[0]-dx*h),R(a[1]-dy*h)],[R(b[0]+dx*h),R(b[1]+dy*h)]],w])
W=max(bare);q=[p for s in bare[W] for p in s];out['shield']=[min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q)]
out['pads']=pads;out['silk']=silk;out['text']=txt
parts.sort(key=lambda p:(''.join(c for c in p[0] if c.isalpha()),int(''.join(c for c in p[0] if c.isdigit()))))
out['parts']=parts
rows=[]
json.dump(out,open(HERE+'/board.json','w'),separators=(',',':'),ensure_ascii=False)
print({k:len(v) for k,v in out.items()},[len(l) for l in loops],len(open(HERE+'/board.json').read()))
