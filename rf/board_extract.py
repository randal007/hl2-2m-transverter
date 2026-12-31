"""Writes the board's RF copper (tracks, pads, gaps to ground) to a JSON file for board_rf.py.  python3 board_extract.py out.json   (KiCad's Python)"""
import pcbnew,json,re,sys
b=pcbnew.LoadBoard(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','hardware','transverter','transverter.kicad_pcb')); mm=lambda v:round(v/1e6,4); P=lambda p:(mm(p.x)-50,mm(p.y)-50)
G={}
for l in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu):
    s=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l) and z.GetNetname()=='GND': s.Append(z.GetFilledPolysList(l))
    s.Simplify(); G[l]=s
pt=lambda x,y:pcbnew.VECTOR2I(int((x+50)*1e6),int((y+50)*1e6))
nets={}
def N(n): return nets.setdefault(n,dict(tr=[],pads=[],vias=[]))
for t in b.GetTracks():
    n=t.GetNetname()
    if t.Type()==pcbnew.PCB_VIA_T: N(n)['vias'].append(P(t.GetPosition()))
    else:
        a,c=P(t.GetStart()),P(t.GetEnd()); k=max(2,int(t.GetLength()/1e6)); on=[G[pcbnew.In1_Cu].Contains(pt(a[0]+(c[0]-a[0])*(i+.5)/k,a[1]+(c[1]-a[1])*(i+.5)/k)) for i in range(k)]
        import math
        L=math.dist(a,c) or 1; nx,ny=-(c[1]-a[1])/L,(c[0]-a[0])/L; mx,my=(a[0]+c[0])/2,(a[1]+c[1])/2
        if t.GetLayer()==pcbnew.F_Cu:
            gap=[next((round(d*.05,2) for d in range(1,80) if G[pcbnew.F_Cu].Contains(pt(mx+s*nx*(mm(t.GetWidth())/2+d*.05),my+s*ny*(mm(t.GetWidth())/2+d*.05)))),9) for s in(1,-1)]
        else: gap=[9,9]
        N(n)['tr'].append(dict(a=a,b=c,w=mm(t.GetWidth()),l=b.GetLayerName(t.GetLayer()),in1=sum(on)/k,gap=gap))
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.GetNetname(): continue
        q=P(p.GetPosition()); sz=p.GetBoundingBox(); 
        N(p.GetNetname())['pads'].append(dict(ref=f.GetReference(),pin=p.GetNumber(),at=q,w=mm(sz.GetWidth()),h=mm(sz.GetHeight()),in1=G[pcbnew.In1_Cu].Contains(pt(*q)),tht=p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH))
json.dump(nets,open(sys.argv[1],'w'))
