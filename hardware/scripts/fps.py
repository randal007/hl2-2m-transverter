import os,re,uuid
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
fp('AirCoil_60nH','4 turns, 1.2 mm wire, 6 mm inside, 10 mm long',[('1',-4.5,0,3.4,3.4,1.6),('2',4.5,0,3.4,3.4,1.6)],rect(-6.4,-4.3,6.4,4.3,'F.SilkS'),'through_hole',-5.5,5.5)
fp('C_1111_HighQ','High-Q RF capacitor, 1111 case (2.8 x 2.8 mm)',[('1',-1.4,0,1.2,2.8,0),('2',1.4,0,1.2,2.8,0)],rect(-2.3,-1.7,2.3,1.7,'F.CrtYd'),'smd',-2.6,2.6)
fp('PowerPads_2','Two M3 ring-lug or heavy wire pads for 15 A',[('1',-6,0,9,9,3.4),('2',6,0,9,9,3.4)],rect(-10.8,-4.9,10.8,4.9,'F.SilkS'),'through_hole',-6,6)
# Bandpass trimmers: EW Electronics SGC3S100 (3-10 pF, 4.5 x 3.2 x 1.5 mm). Knowles JZ100 (2-10 pF) has the same outline.
# Pads are the discontinued Murata TZB4's, longer than either maker's land pattern (1.3 mm). Terminals sit 1.55 to 2.25 mm out, so they
# land on the pads, and 1.25 mm of pad sticks out to heat: the SGC3S datasheet says not to touch the part with the iron.
# Pad 1 = chamfered end = fixed plate (signal), pad 2 = square end = rotor and screw (ground).
o=[(-2.25,-1,-1.65,-1.6),(-1.65,-1.6,2.25,-1.6),(2.25,-1.6,2.25,1.6),(2.25,1.6,-1.65,1.6),(-1.65,1.6,-2.25,1),(-2.25,1,-2.25,-1)]
sk=[(-1.1,-1.75,2.25,-1.75),(-1.1,1.75,2.25,1.75)]
fp('C_Trimmer_SGC3S','3-10 pF ceramic trimmer: EW Electronics SGC3S100, or Knowles JZ100. Pad 1 chamfered end (signal), pad 2 rotor (ground). Long pads for hand soldering',
   [('1',-2.35,0,2.3,1.6,0),('2',2.35,0,2.3,1.6,0)],[(*q,'F.Fab') for q in o]+[(*q,'F.SilkS') for q in sk]+[(*q[:4],'F.CrtYd') for q in rect(-3.75,-2.0,3.75,2.0,'')],'smd',-3.25,3.25)
# DC1: printed coupler. Main line 2.8 mm, gap 1.2, sense line 0.8, 22 mm long. Inner layers must be cleared under it.
def poly(x1,y1,x2,y2,k):return f'(fp_poly (pts (xy {x1} {y1}) (xy {x2} {y1}) (xy {x2} {y2}) (xy {x1} {y2})) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu") (uuid "{U(k)}"))'
n='Coupler_30dB';o=[f'(footprint "{n}" (version 20240108) (generator "tv_gen") (layer "F.Cu") (descr "Printed -30 dB coupler at 146 MHz for FR-4 with ground 1.5 mm below. Terminate pads 3 and 4 with 137 ohm. No copper on inner layers here") (attr exclude_from_pos_files) (net_tie_pad_groups "1,2" "3,4")']
for k,v,y,l in(('Reference','REF**',-3.2,'F.SilkS'),('Value',n,5,'F.Fab')):o.append(f'(property "{k}" "{v}" (at 0 {y} 0) (layer "{l}") (uuid "{U(n+k)}") (effects (font (size 1 1) (thickness 0.15))))')
o+=[poly(-11,-1.4,11,1.4,n+'a'),poly(-11,2.6,11,3.4,n+'b')]
for k,x,y,w,h in(('1',-10.3,0,1.4,2.8),('2',10.3,0,1.4,2.8),('3',-10.6,3,.8,.8),('4',10.6,3,.8,.8)):o.append(f'(pad "{k}" smd rect (at {x} {y}) (size {w} {h}) (layers "F.Cu") (uuid "{U(n+k+"p")}"))')
open(f'tv.pretty/{n}.kicad_mod','w').write('\n'.join(o)+'\n)\n')

# ---- Footprints added for the board layout (rev F). Origin and orientation convention for parts on an end plate:
# the panel is toward -y, and a Dwgs.User line marked PANEL shows the face that sits against the inside of the end plate.
def fp2(name,descr,pads,gfx,attr,crt,ref=(0,0),val=(0,0),texts=()):
    o=[f'(footprint "{name}" (version 20240108) (generator "tv_gen") (layer "F.Cu") (descr "{descr}") (attr {attr})']
    for k,v,(x,y),l in(('Reference','REF**',ref,'F.SilkS'),('Value',name,val,'F.Fab')):o.append(f'(property "{k}" "{v}" (at {x} {y} 0) (layer "{l}") (uuid "{U(name+k)}") (effects (font (size 1 1) (thickness 0.15))))')
    for i,(t,x,y,l,h) in enumerate(texts):o.append(f'(fp_text user "{t}" (at {x} {y} 0) (layer "{l}") (uuid "{U(name+"t"+str(i))}") (effects (font (size {h} {h}) (thickness {round(h*.15,2)}))))')
    for i,g in enumerate(gfx):
        if g[0]=='c':_,x,y,r,l=g;o.append(f'(fp_circle (center {x} {y}) (end {x+r} {y}) (stroke (width 0.12) (type solid)) (fill no) (layer "{l}") (uuid "{U(name+"c"+str(i))}"))')
        else:_,x1,y1,x2,y2,l=g;o.append(f'(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {0.05 if l.endswith("CrtYd") else 0.12}) (type solid)) (layer "{l}") (uuid "{U(name+"g"+str(i))}"))')
    x1,y1,x2,y2=crt
    for i,(a,b,c,d) in enumerate([(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]):o.append(f'(fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.05) (type solid)) (layer "F.CrtYd") (uuid "{U(name+"y"+str(i))}"))')
    for i,p in enumerate(pads):
        n,x,y,shape,w,h,dr=p[:7]
        if dr is None:o.append(f'(pad "{n}" smd {shape} (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask") (uuid "{U(name+"p"+str(i))}"))');continue
        d=f'(drill oval {dr[0]} {dr[1]})' if isinstance(dr,tuple) else f'(drill {dr})'
        o.append(f'(pad "{n}" thru_hole {shape} (at {x} {y}) (size {w} {h}) {d} (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "{U(name+"p"+str(i))}"))')
    open(f'tv.pretty/{name}.kicad_mod','w').write('\n'.join(o)+'\n)\n')
G=lambda x1,y1,x2,y2,l:[('l',)+q for q in rect(x1,y1,x2,y2,l)]
panel=lambda y,w:[('l',-w,y,w,y,'Dwgs.User')]

# Seeed XIAO ESP32S3 on two 7-pin 2.54 mm sockets. Rows 15.24 mm apart (Seeed OPL KiCad board, ESP32S3.kicad_pcb).
# Pin 1 = D0 top left with the USB end up; 8 = D7 bottom right; 14 = 5V top right. Board 21 x 17.8 mm (Seeed wiki).
xp=[(str(i+1),-7.62,-7.62+2.54*i,'rect' if i==0 else 'circle',1.7,1.7,1.0) for i in range(7)]+[(str(8+i),7.62,7.62-2.54*i,'circle',1.7,1.7,1.0) for i in range(7)]
fp2('XIAO_ESP32S3_Socketed','Seeed Studio XIAO ESP32S3 (standard) plugged into two 1x7 2.54 mm sockets. Rows 15.24 mm apart, from Seeed OPL KiCad library. USB end toward -y. U.FL antenna socket bottom left, about 4.9 mm left of centre and 8.9 mm below the row centre',
   xp,G(-8.9,-10.5,8.9,10.5,'F.Fab')+G(-4.5,-11.3,4.5,-6.3,'F.Fab')+[('c',-4.85,8.86,1.3,'F.Fab')]+G(-9.1,-10.7,9.1,10.7,'F.SilkS'),
   'through_hole',(-9.4,-11.8,9.4,11.0),ref=(0,-12.6),val=(0,0),texts=(('USB',0,-8.6,'F.Fab',1),('U.FL',-4.85,6.6,'F.Fab',.8),('Keep under 8 mm tall',0,3,'F.Fab',.8)))

# Seeed XIAO ESP32S3 soldered flat by its castellated edge pads. Pads from Seeed's OPL KiCad library
# (XIAO-ESP32-S3-SMD.kicad_mod): 2.75 x 2 mm, columns 16.165 mm apart, 2.54 mm pitch. Origin at the centre of the XIAO's
# board; USB end toward -y, its socket overhangs the board 1.55 mm. Only the 14 edge pads: the pads on the XIAO's underside
# (battery, JTAG, ground) aren't used, and the board keeps vias and bare copper away from them (layout.py).
xs=[(str(i+1),-8.0825,-7.62+2.54*i,'rect',2.75,2.0,None) for i in range(7)]+[(str(8+i),8.0825,7.62-2.54*i,'rect',2.75,2.0,None) for i in range(7)]
fp2('XIAO_ESP32S3_SMD','Seeed Studio XIAO ESP32S3 soldered flat by its 14 castellated edge pads (pad sizes from Seeed OPL KiCad library, XIAO-ESP32-S3-SMD). USB end toward -y, overhanging the XIAO board by 1.55 mm: put the XIAO board edge on the main board edge. Underside pads not used',
   xs,G(-8.9,-10.5,8.9,10.5,'F.Fab')+G(-4.47,-12.05,4.47,-4.7,'F.Fab')+[('c',-4.85,8.86,1.3,'F.Fab')]+[('l',-6.7,10.7,6.7,10.7,'F.SilkS'),('l',-6.7,-10.7,-4.6,-10.7,'F.SilkS'),('l',4.6,-10.7,6.7,-10.7,'F.SilkS')],
   'smd',(-9.6,-12.3,9.6,10.9),ref=(0,12),val=(0,0),texts=(('USB',0,-8.4,'F.Fab',1),('U.FL',-4.85,6.6,'F.Fab',.8),('No vias under the XIAO',0,3,'F.Fab',.8)))

# Same Sky (CUI) RCJ-01x right-angle RCA jack. From the RCJ-01 datasheet (08/12/2026), recommended PCB layout:
# centre contact hole 1.70 at the origin; three 2.60 holes at (-5,0), (+5,0) and 4.5 mm behind. Barrel centre 6.60 above the board.
# Shell legs are at the front face of the body, so the body front (PANEL) is taken 0.6 mm ahead of the hole row.
fp2('RCA_SameSky_RCJ-01_Horizontal','Same Sky RCJ-01x right-angle RCA jack (RCJ-011 black). Holes from the maker recommended layout. Pad 1 centre contact, pad 2 shell (matches the CONN2 symbol: 1 signal, 2 ground). Barrel 8.3 mm, centre 6.6 mm above the board; body 11.0 wide, 14.5 long with barrel',
   [('1',0,0,'circle',2.7,2.7,1.7),('2',-5,0,'circle',3.8,3.8,2.6),('2',5,0,'circle',3.8,3.8,2.6),('2',0,4.5,'circle',3.8,3.8,2.6)],
   G(-4.15,-8.7,4.15,-.6,'F.Fab')+G(-5.5,-.6,5.5,5.8,'F.Fab')+G(-5.6,-.7,5.6,5.9,'F.SilkS')[1:]+panel(-.6,6),'through_hole',(-6,-9.2,6,6.4),ref=(0,7.2),val=(0,-4.5),texts=(('PANEL',0,-1.4,'Dwgs.User',.8),))

# NKK M2012 single-pole toggle with .150" right-angle PC terminals (terminal code 30, silver contacts W: 6 A at 125 V AC).
# From NKK Series M catalogue p. A76, single pole right angle PC: terminals 0.8 x 1.27 mm on 4.7 mm pitch, 13.0 mm body,
# two bracket legs on 5.08 mm, 1.09 mm behind the bushing flange face; terminal row 12.7 mm behind that. Bushing 6.2 mm.
# Terminal 2 is common: up = 2-1, down = 2-3. Use the 8.9 mm (.350") bushing so it reaches through the gap and the plate.
fp2('SW_Toggle_NKK_M2012_RightAnglePC','NKK M2012 SPDT miniature toggle, right-angle PC terminals (code 30), silver contacts. From the NKK Series M catalogue, p. A76. Pad 2 common. Bracket legs unnumbered. Hole sizes are ours: no maker layout found. Check against a real part',
   [('1',-4.7,0,'circle',2.6,2.6,1.7),('2',0,0,'circle',2.6,2.6,1.7),('3',4.7,0,'circle',2.6,2.6,1.7),('',-2.54,-12.9,'circle',2.3,2.3,1.6),('',2.54,-12.9,'circle',2.3,2.3,1.6)],
   G(-6.5,-13.8,6.5,-1,'F.Fab')+G(-3.1,-22.7,3.1,-13.8,'F.Fab')+G(-6.6,-13.9,6.6,-.9,'F.SilkS')+panel(-13.8,7),'through_hole',(-7,-23.2,7,1.8),ref=(0,2.6),val=(0,-7),texts=(('PANEL (flange)',0,-14.6,'Dwgs.User',.8),('ON',-4.7,-2.3,'F.SilkS',1)))

# Anderson Powerpole PP15-45, red + black housings side by side on 45 A right-angle bottom-row PCB contacts (1336G1).
# PROVISIONAL. Known from DS-PP1545: 7.9 mm pole pitch, housing 7.9 x 24.6 mm, bottom-row tail about 28.6 mm behind the
# mating face, tail 5.8 mm below. Anderson's PCB layout drawing (hole size and staple holes) was not available.
# Anderson specifies 2.3 to 3.8 mm thick boards for its PCB contacts; this board is 1.6 mm.
fp2('Powerpole_PP15-45_1336G1_2pole_PROVISIONAL','PROVISIONAL Anderson PP15/45 2-pole on 1336G1 right-angle PCB contacts. Pole pitch 7.9 mm and tail position from DS-PP1545; tail slot size and staple holes are guesses. Anderson rates PCB contacts for 2.3-3.8 mm boards. Pad 1 red (+), pad 2 black (-): red on the left looking into the contacts, tongues down (as in the 3D model)',
   [('1',3.95,0,'oval',3.6,5.6,(2.0,4.0)),('2',-3.95,0,'oval',3.6,5.6,(2.0,4.0))],
   G(-7.9,-28.6,7.9,-4.0,'F.Fab')+G(-8,-28.7,8,-3.9,'F.SilkS')[1:]+panel(-28.6,9),'through_hole',(-8.5,-29.1,8.5,3.3),ref=(0,4.2),val=(0,-20),texts=(('PANEL',0,-27.6,'Dwgs.User',.8),('PROVISIONAL',0,-14,'F.Fab',1.2),('+',3.95,-6,'F.SilkS',1.5),('-',-3.95,-6,'F.SilkS',1.5)))

# SO-239 on the rear plate, joined to the board by a 12 or 14 AWG copper wire and tinned ground braid (owner, 2026-12-30).
# Pad 1: 2.5 mm hole for the wire. Two ground pads for 1/4 in (6.4 mm) braid, each in line with one of the jack's lower flange screws
# (9.1 mm either side of centre); the vias sit outside the braid. No paste: soldered by hand. Board edge at y=-16.5.
fp2('SO239_WireBraid','SO-239 on the rear plate: 12 or 14 AWG wire from the solder cup to pad 1, 1/4 in tinned braid from the two lower flange screws to the ground pads (pad 2). Board edge at y=-16.5',
   [('1',0,0,'circle',6,6,2.5)]+[('2',sx*9.1,-10.5,'rect',8,9,None) for sx in(-1,1)]+[('2',sx*9.1+k*3.55,-10.5+dy,'circle',.8,.8,.4) for sx in(-1,1) for k in(-1,1) for dy in(-3.6,-1.2,1.2,3.6)],
   [('c',0,0,3.4,'F.SilkS')]+panel(-16.5,13)+G(-12.7,-16.5,12.7,-6,'F.Fab'),'through_hole',(-13.5,-16.5,13.5,3.8),ref=(0,5),val=(0,-6),texts=(('BOARD EDGE',0,-15.6,'Dwgs.User',.8),('ANT',5.5,0,'F.SilkS',1.2),('BRAID',-9.1,-5.2,'F.SilkS',1),('BRAID',9.1,-5.2,'F.SilkS',1)))
_p='tv.pretty/SO239_WireBraid.kicad_mod'; _t=open(_p).read().replace('"F.Cu" "F.Paste" "F.Mask"','"F.Cu" "F.Mask"'); open(_p,'w').write(_t)

# TO-220 lying in a heatsink window (LM35, 85 C switch): KiCad's TabDown footprint without the screw hole,
# which would fall over the window. The tab is bolted to the heatsink through the window.
def strip_pad(t, start):
    i = t.index(start); depth = 0
    for j in range(i, len(t)):
        depth += {'(': 1, ')': -1}.get(t[j], 0)
        if depth == 0: return t[:i] + t[j + 1:]
LIB = os.environ.get('KICAD10_FOOTPRINT_DIR', '/usr/share/kicad/footprints')
for n, new in (('TO-220-3_Horizontal_TabDown', 'TO-220-3_InWindow'), ('TO-220-2_Horizontal_TabDown', 'TO-220-2_InWindow')):
    t = open(f'{LIB}/Package_TO_SOT_THT.pretty/{n}.kicad_mod').read()
    t = strip_pad(t, '(pad "" np_thru_hole').replace(f'(footprint "{n}"', f'(footprint "{new}"', 1)
    t = re.sub(r'\(descr "[^"]*"\)', f'(descr "{n} from the KiCad library without its screw hole: the part lies in a heatsink window, tab bolted to the heatsink")', t, 1)
    open(f'tv.pretty/{new}.kicad_mod', 'w').write(t)

T='(fp_lib_table\n  (version 7)\n  (lib (name "tv")(type "KiCad")(uri "${KIPRJMOD}/../tv.pretty")(options "")(descr "Transverter parts"))\n)\n'
for d in('transverter',):open(d+'/fp-lib-table','w').write(T)
from verify import parse
for f in os.listdir('tv.pretty'):parse(open('tv.pretty/'+f).read())
print(os.listdir('tv.pretty'),[round(x,1) for x in X])
