import os,uuid
os.makedirs('tv.pretty',exist_ok=True)
U=lambda s:uuid.uuid5(uuid.NAMESPACE_DNS,s)
def fp(name,descr,pads,lines,attr,ry,vy):
    o=[f'(footprint "{name}" (version 20240108) (generator "tv_gen") (layer "F.Cu") (descr "{descr}") (attr {attr})']
    for k,v,y,l in(('Reference','REF**',ry,'F.SilkS'),('Value',name,vy,'F.Fab')):o.append(f'(property "{k}" "{v}" (at 0 {y} 0) (layer "{l}") (uuid "{U(name+k)}") (effects (font (size 1 1) (thickness 0.15))))')
    for i,(x1,y1,x2,y2,l) in enumerate(lines):o.append(f'(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.12) (type solid)) (layer "{l}") (uuid "{U(name+str(i))}"))')
    for i,(n,x,y,w,h,dr) in enumerate(pads):
        o.append(f'(pad "{n}" '+(f'thru_hole circle (at {x} {y}) (size {w} {h}) (drill {dr}) (layers "*.Cu" "*.Mask")' if dr else f'smd rect (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Mask"'+(' "F.Paste"' if attr=='smd' else '')+')')+f' (uuid "{U(name+"p"+str(i))}"))')
    open(f'tv.pretty/{name}.kicad_mod','w').write('\n'.join(o)+'\n)\n')
rect=lambda x1,y1,x2,y2,l:[(x1,y1,x2,y1,l),(x2,y1,x2,y2,l),(x2,y2,x1,y2,l),(x1,y2,x1,y1,l)]
# module: x=0 at flange center, y=0 at the lead edge, leads toward +y; body sits off the board at y<0
X=[12.5-33.5,17-33.5,44-33.5,56-33.5]
fp('RA_H2M_module','Mitsubishi RA80H1415M1 / RA60H1317M1 / RA30H1317M1, 67 x 19.4 mm, from the outline drawing. Module bolts to the heatsink outside the board edge',
   [(str(i+1),x,5,[2.6,2.6,5,3.2][i],7,0) for i,x in enumerate(X)]+[('5',-3,5,17,7,0),('5',16.5,5,4,7,0),('5',-28,5,8,7,0),('5',29,5,7,7,0)],
   rect(-33.5,-19.1,33.5,-1.1,'F.Fab')+rect(-24.9,-19.4,24.9,0,'F.Fab')+[(-33.5,.8,33.5,.8,'Dwgs.User')]+[(sx*30-1.5,-10.7,sx*30+1.5,-10.7,'Dwgs.User') for sx in(-1,1)]+[(sx*30,-12.2,sx*30,-9.2,'Dwgs.User') for sx in(-1,1)],'through_hole',11,-9.7)
fp('AirCoil_39nH','3 turns, 0.8 mm wire, 5 mm inside, 5 mm long',[('1',-2.5,0,2.2,2.2,1.1),('2',2.5,0,2.2,2.2,1.1)],rect(-3.3,-3.3,3.3,3.3,'F.SilkS'),'through_hole',-4.5,4.5)
fp('AirCoil_68nH','4 turns, 1.2 mm wire, 6 mm inside, 9 mm long',[('1',-4.5,0,3.4,3.4,1.6),('2',4.5,0,3.4,3.4,1.6)],rect(-6.4,-4.3,6.4,4.3,'F.SilkS'),'through_hole',-5.5,5.5)
fp('C_1111_HighQ','High-Q RF capacitor, 1111 case (2.8 x 2.8 mm)',[('1',-1.4,0,1.2,2.8,0),('2',1.4,0,1.2,2.8,0)],rect(-2.3,-1.7,2.3,1.7,'F.CrtYd'),'smd',-2.6,2.6)
fp('PowerPads_2','Two M3 ring-lug or heavy wire pads for 15 A',[('1',-6,0,9,9,3.4),('2',6,0,9,9,3.4)],rect(-10.8,-4.9,10.8,4.9,'F.SilkS'),'through_hole',-6,6)
# DC1: printed coupler. Main line 2.8 mm, gap 1.2, sense line 0.8, 22 mm long. Inner layers must be cleared under it.
def poly(x1,y1,x2,y2,k):return f'(fp_poly (pts (xy {x1} {y1}) (xy {x2} {y1}) (xy {x2} {y2}) (xy {x1} {y2})) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu") (uuid "{U(k)}"))'
n='Coupler_30dB';o=[f'(footprint "{n}" (version 20240108) (generator "tv_gen") (layer "F.Cu") (descr "Printed -30 dB coupler at 146 MHz for FR-4 with ground 1.5 mm below. Terminate pads 3 and 4 with 137 ohm. No copper on inner layers here") (attr exclude_from_pos_files exclude_from_bom) (net_tie_pad_groups "1,2" "3,4")']
for k,v,y,l in(('Reference','REF**',-3.2,'F.SilkS'),('Value',n,5,'F.Fab')):o.append(f'(property "{k}" "{v}" (at 0 {y} 0) (layer "{l}") (uuid "{U(n+k)}") (effects (font (size 1 1) (thickness 0.15))))')
o+=[poly(-11,-1.4,11,1.4,n+'a'),poly(-11,2.6,11,3.4,n+'b')]
for k,x,y,w,h in(('1',-10.3,0,1.4,2.8),('2',10.3,0,1.4,2.8),('3',-10.6,3,.8,.8),('4',10.6,3,.8,.8)):o.append(f'(pad "{k}" smd rect (at {x} {y}) (size {w} {h}) (layers "F.Cu") (uuid "{U(n+k+"p")}"))')
open(f'tv.pretty/{n}.kicad_mod','w').write('\n'.join(o)+'\n)\n')
T='(fp_lib_table\n  (version 7)\n  (lib (name "tv")(type "KiCad")(uri "${KIPRJMOD}/../tv.pretty")(options "")(descr "Transverter parts"))\n)\n'
for d in('transverter',):open(d+'/fp-lib-table','w').write(T)
from verify import parse
for f in os.listdir('tv.pretty'):parse(open('tv.pretty/'+f).read())
print(os.listdir('tv.pretty'),[round(x,1) for x in X])
