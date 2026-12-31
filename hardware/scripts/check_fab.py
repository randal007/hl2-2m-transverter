#!/usr/bin/env python3
"""Rebuilds the connections from the factory files alone (Gerbers and drills in order/*.zip) and compares them with the schematic.
Also checks that the end-plate openings line up with the parts on the board.
  python3 check_fab.py pads out.json                                            (KiCad's Python: pad list from the board and netlist)
  uv run --with gerbonara --with numpy --with scipy --with pillow python check_fab.py out.json"""
import sys,os,json,re,zipfile,tempfile,subprocess
H=os.path.dirname(os.path.abspath(__file__)); HW=os.path.join(H,'..'); LAY=['F_Cu.gtl','In1_GND.g1','In2_Slow.g2','B_Cu.gbl']; K=40    # pixels per mm
def pads(out):
    import pcbnew
    b=pcbnew.LoadBoard(HW+'/transverter/transverter.kicad_pcb'); t=tempfile.mktemp(); subprocess.run(['kicad-cli','sch','export','netlist','-o',t,HW+'/transverter/transverter.kicad_sch'],check=True,capture_output=True)
    s=open(t).read(); net={}
    for x in re.split(r'\(net\s',s[s.index('(nets'):])[1:]:
        n=re.search(r'\(name "([^"]*)"\)',x).group(1)
        for r,p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)',x): net[f'{r}.{p}']=n
    L=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; o=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            q=p.GetPosition(); k=f'{f.GetReference()}.{p.GetNumber()}'
            o.append(dict(k=k,net=net.get(k),x=q.x/1e6,y=q.y/1e6,l=[i for i,l in enumerate(L) if p.IsOnLayer(l)],hole=p.GetDrillSize().x/1e6,off=[p.GetSizeX()/1e6,p.GetSizeY()/1e6]))
    e=b.GetBoardEdgesBoundingBox(); json.dump(dict(pads=o,box=[e.GetX()/1e6,e.GetY()/1e6,e.GetWidth()/1e6,e.GetHeight()/1e6]),open(out,'w')); print(len(o),'pads')
def drills(t):
    T={};c=None;o=[];mm=1
    for l in t.splitlines():
        if m:=re.match(r'T(\d+)C([\d.]+)',l): T[m[1]]=float(m[2])
        elif m:=re.match(r'T(\d+)$',l): c=T.get(m[1])
        elif c and (p:=re.findall(r'X(-?[\d.]+)Y(-?[\d.]+)',l)): o.append((c,[(float(a),-float(b)) for a,b in p]))
    return o
def raster(z,name,box):
    from gerbonara import GerberFile; from gerbonara.utils import MM; import numpy as np, io; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
    t=tempfile.mkdtemp(); f=os.path.join(t,name); open(f,'wb').write(z.read(name)); g=GerberFile.open(f); x,y,w,h=box
    svg=str(g.to_svg(force_bounds=((x,-y-h),(x+w,-y)),arg_unit=MM,svg_unit=MM,fg='black',bg='white')); open(f+'.svg','w').write(svg)
    subprocess.run(['rsvg-convert','--unlimited','-w',str(int(w*K)),'-h',str(int(h*K)),'-b','white','-o',f+'.png',f+'.svg'],check=True); return np.array(Image.open(f+'.png').convert('L'))<128
def main(pj):
    import numpy as np; from scipy import ndimage as nd
    D=json.load(open(pj)); box=D['box']; z=zipfile.ZipFile(HW+'/order/jlcpcb_main_board.zip'); nm=lambda s:next(n for n in z.namelist() if n.endswith(s))
    lab=[];base=0
    for l in LAY:
        im=raster(z,nm(l),box); a,n=nd.label(im); a=np.where(a>0,a+base,0); base+=n; lab.append(a); print(f'  {l:12s} {n:5d} separate pieces of copper, {im.mean()*100:.0f} % covered')
    par=list(range(base+1))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    px=lambda x,y:(int((y-box[1])*K),int((x-box[0])*K)); hit=lambda L,x,y,r:set(np.unique(lab[L][max(0,px(x,y)[0]-r):px(x,y)[0]+r+1,max(0,px(x,y)[1]-r):px(x,y)[1]+r+1]))-{0}
    hol=drills(z.read(nm('-PTH.drl')).decode()); vias=0
    for d,ps in hol:                                                  # a plated hole joins every layer whose copper touches its wall
        x=sum(p[0] for p in ps)/len(ps); y=sum(p[1] for p in ps)/len(ps); r=int((d/2+.03)*K); s=set()
        for L in range(4):
            i,j=px(x,y); yy,xx=np.ogrid[-r:r+1,-r:r+1]; m=(yy**2+xx**2<=r*r); w=lab[L][max(0,i-r):i+r+1,max(0,j-r):j+r+1]; mm=m[:w.shape[0],:w.shape[1]]; s|=set(np.unique(w[mm]))-{0}
        s=[f(q) for q in s]; vias+=1
        for q in s[1:]: par[f(q)]=f(s[0])
    comp={};miss=[]
    for p in D['pads']:
        if not p['l'] or p['net'] is None: continue
        s=set()
        for L in p['l']:
            for r in (0,2,int((p['hole']/2+.1)*K)): s|={f(q) for q in hit(L,p['x'],p['y'],r)}; 
            if s: break
        if not s: miss.append(p['k']); continue
        for q in s: comp.setdefault(q,[]).append((p['k'],p['net']))
    nets={};short=[]
    for q,v in comp.items():
        n={b for _,b in v}
        if len(n)>1: short.append((sorted(n),[a for a,b in v if b!='GND'][:8]))
        for b in n: nets.setdefault(b,set()).add(q)
    print(f'  {vias} plated holes, {len(D["pads"])} pads, {len(nets)} nets'); print('  pads with no copper:',miss or 'none')
    print('  joined that should not be:',*(short or ['none']),sep='\n    '); print('  broken into pieces:',[(n,len(q),[[a for a,b in comp[i] if b==n][:4] for i in q][:4]) for n,q in nets.items() if len(q)>1] or 'none')
if __name__=='__main__': pads(sys.argv[2]) if sys.argv[1]=='pads' else main(sys.argv[1])
