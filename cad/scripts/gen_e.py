# Split extruded case, one board. Heatsink underside is z = 0; board local: x = world x, y = -world y, rear at -y, parts face down.
import json,os,re
P='/home/claude/cad-11ae-e/project/'; C='/home/claude/cad-11ae-c/project/'
src=open('/home/claude/gen_b.py').read(); gd=open('/home/claude/gen_d.py').read()
KEEP=[k+'.part' for k in('amp','antenna_relay','big_cap','capacitor','chip','coil_filter','coil_output','fan','fan_rotor','fan_screw','fuse','guard','mixer','module','regulator','relay','rubber_foot','screw','signal_ic','small_nut','sma_jack','sma_nut','sot23','trimmer')]
for f in os.listdir(P): os.remove(P+f)
def w(n,s): open(P+n+'.txt','w').write('partdown 3\n'+s.strip()+'\n')
def rd(n): return open(P+n+'.txt').read()
def pts(l): return '['+', '.join('['+', '.join(f'{v:g} mm' if v else '0' for v in p)+']' for p in l)+']'
for k in KEEP: open(P+k+'.txt','w').write(open(C+k+'.txt').read())
for k in('manifest.txt','design.json'): open(P+k,'w').write(open(C+k).read())
exec(src[src.index('class Board:'):src.index('A=Board()')])
W,D=139,146; WALL,SLOT,TH=1.5,6,1.6; HC=54; BLK=4.5
MX,MY=30,22; SX,SY=30,36.5; TX=50; S=52.5
CS=[(-52.5,-52.5),(52.5,-52.5),(-52.5,52.5),(52.5,52.5)]          # the fan's screws, board coordinates
EB=[(-67.8,-4.3),(67.8,-4.3),(-67.8,-HC+4.3),(67.8,-HC+4.3)]
RS=dict(tx=-60,lo=-46,rx=-32,ptt=-14,dc=10,fan=30,ant=50); FS=dict(tx=20,on=34,sw=55)
AH=13.9; SQ=9.1      # SO-239 axis above the board; its hole spacing / 2
wy=lambda l:[(x,-y) for x,y in l]
holes=wy([(MX-30,MY),(MX+30,MY)]),wy([(SX,SY),(TX,SY)]),wy(CS)
w('heatsink.part',f'''part "Finned heatsink" {{
  material "6063-T5" (density: 2700 kg/m3)
  color "#c3c7cb"
  bought
  designation "AliExpress 150 x 150 x 25 mm extruded heatsink, 24 fins"
  // rough: base and fin sizes are read from the seller's photo. Measure the real one. Its five screw grooves aren't drawn.
  param base_t = 3 mm in 2.5..6 mm "Base thickness"
  param fin = 22 mm in 15..30 mm "Fin height"
  sketch plate_plan on xy {{ outline = rect(150 mm, 150 mm) }}
  plate = extrude(plate_plan, base_t)
  // why: fins run front to back, so the fan's air leaves at the front and rear.
  sketch fin_plan on xz {{ fins = repeat(rect(1.3 mm, fin + 0.5 mm, center: [0, base_t + fin / 2 - 0.25 mm]), at: row(from: [-74.35 mm, 0], to: [74.35 mm, 0], count: 24)) }}
  fins = extrude(fin_plan, 150 mm, both: true)
  // The fan's screws pass between fins and through the base, into nuts inside the case.
  fan_holes = hole(plate.top, at: grid(center: [0, 0], count: [2, 2], step: [105 mm, 105 mm]), d: 3.4 mm)
  // why: threaded right through, since 3 mm gives M3 enough thread for the module.
  module_taps = hole(plate.bottom, at: {pts(wy(holes[0]))}, thread: "M3")
  sensor_tap = hole(plate.bottom, at: {pts(wy(holes[1]))}, thread: "M3")
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame below = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
  frame fan_home = place(origin: [0, 0, base_t + fin], z: [0, 0, 1], x: [1, 0, 0])
}}''')
t=open(C+'fan_screw.part.txt').read()
for a,b in (('Fan screw M4 x 55','Fan screw M3 x 55'),('ISO 7045 M4 x 55','ISO 7045 M3 x 55, with a washer'),('circle(d: 8 mm)','circle(d: 7 mm)'),('rod = circle(d: 4 mm)','rod = circle(d: 3 mm)')):
  assert t.count(a)==1,a; t=t.replace(a,b)
open(P+'fan_screw.part.txt','w').write(t)
def half(n,title,top):
  s=1 if top else -1; z0=0 if top else -HC
  Z=lambda d:f'{z0-s*d:g} mm'; q='-' if top else '+'
  prof=f'''    outer = rect(145 mm, 27 mm, center: [0, {Z(13.5)}], corner: {'[0.2 mm, 0.2 mm, 2 mm, 2 mm]' if top else '[2 mm, 2 mm, 0.2 mm, 0.2 mm]'})
    inner = rect(145 mm - 2 * wall, 27 mm, center: [0, {z0:g} mm {q} wall {q} 13.5 mm])
    ribs = '''+' + '.join(f'rect(4.5 mm, 1.2 mm, center: [{x} mm, {z0:g} mm {q} wall {q} slot_gap {o}])' for x in(-68.75,68.75) for o in(('+ 0.8 mm','- 2.4 mm') if top else ('- 0.8 mm','+ 2.4 mm')))+'''
    channels = '''+' + '.join(f'circle(d: 6 mm, center: [{x} mm, {Z(4.3)}])' for x in(-67.8,67.8))+(''if top else '''
    tongues = rect(1.1 mm, 4 mm, center: [-70.45 mm, -27 mm]) + rect(1.1 mm, 4 mm, center: [70.45 mm, -27 mm])''')+f'''
    bores = '''+' + '.join(f'circle(d: 2.6 mm, center: [{x} mm, {Z(4.3)}])' for x in(-67.8,67.8))+f'''
    profile = outer - inner + ribs + channels{'' if top else ' + tongues'} - bores'''
  extra=(f'''
  // Drilled through the flat wall, so the module and sensor bolt to the heatsink, and the fan's screws reach their nuts.
  module_holes = hole(body.top, at: {pts(holes[0])}, d: 3.4 mm)
  sensor_hole = hole(body.top, at: {pts(holes[1])}, d: 3.4 mm)
  case_holes = hole(body.top, at: {pts(holes[2])}, d: 3.4 mm)
  frame block_home = place(origin: [{MX} mm, {-MY} mm, -wall], z: [0, 0, -1], x: [1, 0, 0])
  frame sensor_block_home = place(origin: [{SX} mm, {-SY} mm, -wall], z: [0, 0, -1], x: [1, 0, 0])
  frame switch_block_home = place(origin: [{TX} mm, {-SY} mm, -wall], z: [0, 0, -1], x: [1, 0, 0])
  frame board_home = place(origin: [0, 0, -wall - slot_gap], z: [0, 0, -1], x: [1, 0, 0])
'''+''.join(f'  frame case_screw_{i+1} = place(origin: [{x} mm, {y} mm, -wall], z: [0, 0, -1])\n' for i,(x,y) in enumerate(holes[2])) if top else '\n'+''.join(f'  frame foot_{i+1} = place(origin: [{x} mm, {y} mm, {-HC} mm], z: [0, 0, -1])\n' for i,(x,y) in enumerate([(-58,-60),(58,-60),(-58,60),(58,60)]))
   +''.join(f'  frame end_{i+1} = place(origin: [{x} mm, {y*76.65:g} mm, {-HC+4.3:g} mm], z: [0, {y}, 0])\n' for i,(x,y) in enumerate([(-67.8,1),(67.8,1),(-67.8,-1),(67.8,-1)])))
  w(n,f'''part "{title}" {{
  material "6063-T5" (density: 2700 kg/m3)
  color "{'#3a3f46' if top else '#30353b'}"
{"""  made by "extrude" then drill
  or made by machine""" if top else """  bought
  designation 'Half of a split case'""".replace("'",'"')}
  // rough: typical inside profile. Sellers don't publish it, so measure the real case before ordering the board.
  param wall = 1.5 mm in 1.2..2.5 mm "Wall thickness"
  param slot_gap = 6 mm in 4..9 mm "Flat wall to the board, in the slot used"
  sketch profile_plan on xz {{
{prof}
  }}
  body = extrude(profile_plan, 150 mm, both: true)
  frame home = place(origin: [0, 0, 0], z: [0, 0, {'1' if top else '-1'}], x: [1, 0, 0])
{extra}}}''')
half('case_top.part','Case half with the module',True); half('case_bottom.part','Case half with the feet',False)
def block(n,t,what,plan,screws):
  w(n,f'''part "{t}" {{
  material "6061-T6" (density: 2700 kg/m3)
  color "#b9c4cf"
  made by saw then drill
  or made by machine
  param thick = {BLK} mm in 2.5..8 mm "Thickness"
  // why: {what} Its thickness is the board slot's height plus the board, less 3.1 mm.
  sketch plan on xy {{ plate = {plan} }}
  plate = extrude(plan, thick)
  screws = hole(plate.top, at: {pts(screws)}, d: 3.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
block('block.part','Module block','it lifts the module so its leads lie flat on the board, and carries its heat to the case wall.','rect(68 mm, 21 mm)',[(-30,0),(30,0)])
block('sensor_block.part','Sensor block','it lifts the sensor to the same height as the module.','rect(11.6 mm, 15 mm, center: [0, 4.3 mm])',[(0,0)])
w('sensor.part','''part "Temperature sensor" {
  material "Copper and epoxy" (density: 3500 kg/m3)
  color "#2e3136"
  bought
  designation "Texas Instruments LM35DT/NOPB, TO-220"
  // The metal tab is ground, so it bolts straight to metal. The origin is at the screw hole.
  sketch tab_plan on xy { tab = rect(10.16 mm, 14.99 mm, center: [0, 4.69 mm]) - circle(d: 3.8 mm) }
  tab = extrude(tab_plan, 1.3 mm)
  color tab "#d2d5d8"
  sketch body_plan on tab.top { body = rect(10 mm, 8.7 mm, center: [0, 7.8 mm]) }
  body = extrude(body_plan, 3.2 mm)
  sketch mark_plan on body.top { name = text("LM35DT", height: 1.7 mm, font: bold, at: [0, 7.2 mm], align: center) }
  mark = extrude(mark_plan, 0.05 mm)
  color mark "#e9ebe6"
  // rough: leads formed up a little and trimmed to 7 mm.
  sketch lead_plan on yz(-2.94 mm) { lead = stroke([[12 mm, 2.6 mm], [14 mm, 2.6 mm], [15.2 mm, 3.5 mm], [19 mm, 3.5 mm]], width: 0.5 mm) }
  lead = extrude(lead_plan, 0.8 mm)
  leads = repeat(lead, at: [[-2.54 mm, 0, 0], [0, 0, 0], [2.54 mm, 0, 0]])
  color lead + leads "#dfe2e4"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_seat = place(origin: [0, 0, 1.3 mm], z: [0, 0, 1])
}''')
t=rd('sensor.part')
for a,b in(('"Temperature sensor"','"Backup heat switch"'),('Texas Instruments LM35DT/NOPB, TO-220','Thermal switch, TO-220 style, opens at 85 °C, normally closed'),('text("LM35DT", height: 1.7 mm','text("85 °C", height: 2 mm'),('[[-2.54 mm, 0, 0], [0, 0, 0], [2.54 mm, 0, 0]]','[[-2.54 mm, 0, 0], [2.54 mm, 0, 0]]'),('  // The metal tab is ground, so it bolts straight to metal. The origin is at the screw hole.','  // rough: typical body. why: it opens the module\'s bias line by itself, with no other electronics. The origin is at the screw hole.')):
  assert t.count(a)==1,a; t=t.replace(a,b)
t=t.replace('  lead = extrude(lead_plan, 0.8 mm)\n','  lead = extrude(lead_plan, 0.8 mm)\n')
open(P+'heat_switch.part.txt','w').write(t)
# ---- board-edge connectors: origin on the board's face at its edge, pointing out along -y. End plate spans y -2..-3.6
def con(n,t,mat,den,col,des,body): w(n,f'''part "{t}" {{
  material "{mat}" (density: {den} kg/m3)
  color "{col}"
  bought
  designation "{des}"
  // rough: typical body; check the chosen part's drawing before you order the end plates.
{body}
  // Where it sits on the board.
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
con('sma_edge.part','SMA board-edge jack','360 brass',8500,'#d9b64a','Amphenol RF 132289, SMA jack, edge mount, 1.6 mm board','''  sketch flange_plan on xz(0) { flange = rect(9.5 mm, 7.9 mm, center: [0, -0.8 mm]) }
  flange = extrude(flange_plan, 1.7 mm)
  sketch barrel_plan on xz(1.7 mm) { barrel = circle(d: 6.2 mm, center: [0, -0.8 mm]) }
  barrel = extrude(barrel_plan, 9.7 mm)
  sketch socket_plan on barrel.end { bore = circle(d: 4.6 mm, center: [0, -0.8 mm]) - circle(d: 1.3 mm, center: [0, -0.8 mm]) }
  socket = cut(socket_plan, depth: 4 mm)
  // Legs grip both faces of the board.
  sketch leg_plan on xz(0) { legs = repeat(rect(1.2 mm, 0.9 mm), at: [[-4.1 mm, 0.6 mm], [4.1 mm, 0.6 mm], [-4.1 mm, -2.1 mm], [4.1 mm, -2.1 mm]]) + rect(0.9 mm, 0.4 mm, center: [0, 0.35 mm]) }
  legs = extrude(leg_plan, 4 mm, down: true)''')
con('dc_edge.part','13.8 V Powerpole connector','Polycarbonate',1200,'#26282c','Anderson Powerpole PP15-45, one red and one black housing, on 25 A right-angle PCB contacts','''  // rough: catalog size is about 7.9 x 7.9 x 24.6 mm each. Check the contact's drawing for its legs before you order the board.
  // why: ham standard. With the board flat and the tongues down, red is on the left as you look into the contacts.
  sketch red_plan on xz(-11 mm) { red = rect(7.8 mm, 7.9 mm, center: [-3.95 mm, 4.55 mm]) }
  red = extrude(red_plan, 24.6 mm)
  color red "#c62f2a"
  sketch black_plan on xz(-11 mm) { black = rect(7.8 mm, 7.9 mm, center: [3.95 mm, 4.55 mm]) }
  black = extrude(black_plan, 24.6 mm)
  // Open mouths, with the contacts set back inside.
  sketch mouth_1_plan on red.end { mouth_1 = rect(5.6 mm, 5.4 mm, center: [-3.95 mm, 4.9 mm]) }
  mouth_1 = cut(mouth_1_plan, depth: 9 mm)
  sketch mouth_2_plan on black.end { mouth_2 = rect(5.6 mm, 5.4 mm, center: [3.95 mm, 4.9 mm]) }
  mouth_2 = cut(mouth_2_plan, depth: 9 mm)
  sketch blade_plan on xz(6 mm) { blades = repeat(rect(4.6 mm, 1.4 mm), at: [[-3.95 mm, 3.4 mm], [3.95 mm, 3.4 mm]]) }
  blades = extrude(blade_plan, 5 mm)
  color blades "#c9ccd0"
  sketch leg_plan on xy(0.1 mm) { legs = repeat(rect(4 mm, 3 mm), at: [[-3.95 mm, 11.5 mm], [3.95 mm, 11.5 mm]]) }
  legs = extrude(leg_plan, 3 mm)
  color legs "#c9ccd0"''')
con('ptt_edge.part','PTT jack','PBT',1500,'#26282c','RCA phono jack, right angle, board mount','''  sketch body_plan on xy(0.1 mm) { body = rect(10 mm, 13.8 mm, center: [0, 5 mm]) }
  body = extrude(body_plan, 11.5 mm)
  sketch barrel_plan on xz(1.9 mm) { barrel = circle(d: 8.3 mm, center: [0, 6.5 mm]) }
  barrel = extrude(barrel_plan, 10.5 mm)
  color barrel "#e8e9e4"
  socket = hole(barrel.end, at: [0, 6.5 mm], d: 3.4 mm, depth: 8 mm)''')
con('fan_edge.part','Fan socket','PA66',1300,'#f1f1ec','2-way shrouded locking header, right angle, 2.5 mm pitch','''  sketch body_plan on xz(-6 mm) { body = rect(7.4 mm, 5.8 mm, center: [0, 3.1 mm]) }
  body = extrude(body_plan, 9.2 mm)
  // Its pins sit back inside the shroud.
  sketch mouth_plan on body.end { mouth = rect(5.8 mm, 4.2 mm, center: [0, 3.1 mm]) }
  mouth = cut(mouth_plan, depth: 7 mm)''')
con('switch_edge.part','Power switch','PBT and steel',2200,'#27466e','Miniature toggle, right angle, board mount, SPDT, 3 A at 28 V DC or more','''  sketch body_plan on xy(0.1 mm) { body = rect(13 mm, 10 mm, center: [0, 4 mm]) }
  body = extrude(body_plan, 11 mm)
  sketch bush_plan on xz(1 mm) { bush = circle(d: 6.2 mm, center: [0, 5.8 mm]) }
  bush = extrude(bush_plan, 9.5 mm)
  color bush "#d2d5d8"
  // Lever, tilted for on.
  sketch lever_plan on yz { lever = polygon([[-8.4 mm, 4.9 mm], [-8.4 mm, 6.7 mm], [-19 mm, 4.8 mm], [-18.8 mm, 2.8 mm]], corner: 0.4 mm) }
  lever = extrude(lever_plan, 2.4 mm, both: true)
  color lever "#d2d5d8"''')
for n,t,c,q in(('led_on.part','Power light','#38c172','green'),('led_tx.part','Transmit light','#e5383b','red')):
  con(n,t,'Plastic',1300,'#26282c',f'3 mm {q} LED in a right-angle board-mount holder','''  sketch body_plan on xy(0.1 mm) { body = rect(4.6 mm, 6 mm, center: [0, 1.4 mm]) }
  body = extrude(body_plan, 6.6 mm)
  sketch lens_plan on xz(1.6 mm) { lens = circle(d: 3 mm, center: [0, 4 mm]) }
  lens = extrude(lens_plan, 6 mm)
  color lens "'''+c+'"')
# ---- SO-239: z points out of the rear plate, 0 at its outer face
w('so239.part',f'''part "SO-239 antenna jack" {{
  material "Nickel-plated brass" (density: 8500 kg/m3)
  color "#cfd2cf"
  bought
  designation "UHF female (SO-239), 4-hole panel mount, 25.4 mm flange, holes on 18.2 mm centers, PTFE, solder cup"
  // rough: typical body; check the chosen part's drawing. It takes a PL-259 plug.
  sketch flange_plan on xy {{ flange = rect(25.4 mm, 25.4 mm, corner: 1 mm) - repeat(circle(d: 3.3 mm), at: grid(center: [0, 0], count: [2, 2], step: [18.2 mm, 18.2 mm])) }}
  flange = extrude(flange_plan, 1.8 mm)
  sketch neck_plan on flange.top {{ neck = circle(d: 15.9 mm) }}
  neck = extrude(neck_plan, 17 mm)
  // rough: the 5/8-24 thread is shown as grooves.
  sketch groove_plan on xz {{ rings = repeat(rect(0.8 mm, 0.6 mm, center: [7.9 mm, 5.6 mm]), at: row(from: [0, 0], to: [0, 12 mm], count: 9)) }}
  grooves = cut(groove_plan, axis: y)
  sketch core_plan on neck.end {{ ring = circle(d: 12.4 mm) - circle(d: 6 mm) }}
  recess = cut(core_plan, depth: 9 mm)
  socket = hole(neck.end, at: [0, 0], d: 4 mm, depth: 14 mm)
  // Behind the plate.
  sketch rear_plan on xy {{ boss = circle(d: 15.6 mm) }}
  boss = extrude(rear_plan, 4 mm, down: true)
  color boss "#f3f1ea"
  sketch cup_plan on xy(-4 mm) {{ cup = circle(d: 4 mm) }}
  cup = extrude(cup_plan, 6 mm, down: true)
  color cup "#dcb13c"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join(f'  frame screw_{i+1} = place(origin: [{a} mm, {b} mm, 1.8 mm], z: [0, 0, 1])\n' for i,(a,b) in enumerate([(-SQ,SQ),(SQ,SQ),(-SQ,-SQ),(SQ,-SQ)]))+'}')
# straps in board coordinates: origin on the board face, at its edge, under the jack
w('antenna_strap.part',f'''part "Antenna strap" {{
  material "C110 copper" (density: 8940 kg/m3)
  color "#c77b4a"
  made by shear then drill then bend
  or made by laser then bend
  // Soldered under the jack's cup, and held to the board by one screw, so it unscrews for service.
  sketch side_plan on yz(-2.5 mm) {{ strap = stroke([[4 mm, {AH-2.4:g} mm], [9.6 mm, {AH-2.4:g} mm], [11.6 mm, 0.5 mm], [20 mm, 0.5 mm]], width: 0.8 mm) }}
  strap = extrude(side_plan, 5 mm)
  sketch hole_plan on xy {{ hole = circle(d: 3.3 mm, center: [0, 16.5 mm]) }}
  screw_hole = cut(hole_plan, both: true, depth: 4 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_seat = place(origin: [0, 16.5 mm, 0.9 mm], z: [0, 0, 1])
}}''')
w('ground_bracket.part',f'''part "Antenna ground bracket" {{
  material "C110 copper" (density: 8940 kg/m3)
  color "#c77b4a"
  made by laser then bend
  or made by shear then drill then bend
  // why: a wide, short ground from the jack's flange screws to the board, right beside the antenna strap.
  sketch wall_plan on xz(2 mm) {{ wall = rect(25 mm, {AH-4.1:g} mm, center: [0, {(AH-4.1)/2+.1:g} mm]) - circle(d: 17 mm, center: [0, {AH} mm]) - repeat(circle(d: 3.4 mm), at: [[{-SQ} mm, {AH-SQ:g} mm], [{SQ} mm, {AH-SQ:g} mm]]) }}
  wall = extrude(wall_plan, 1 mm, down: true)
  sketch foot_plan on xy(0.1 mm) {{ foot = rect(25 mm, 10.4 mm, center: [0, 3.2 mm]) - circle(d: 3.3 mm, center: [-9.6 mm, 5 mm]) - circle(d: 3.3 mm, center: [9.6 mm, 5 mm]) }}
  foot = extrude(foot_plan, 1 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_1 = place(origin: [-9.6 mm, 5 mm, 1.1 mm], z: [0, 0, 1])
  frame screw_2 = place(origin: [9.6 mm, 5 mm, 1.1 mm], z: [0, 0, 1])
}}''')
# ---- end plates. zc: face of the board that carries parts
zc=-(WALL+SLOT+TH); ZA=zc-AH
def plate(n,title,s,cut,words,frames,what):
  w(n,f'''part "{title}" {{
  material "FR-4" (density: 1850 kg/m3)
  color "#17191c"
  made by "PCB fabrication"
  or made by mill then drill
  param t = 1.6 mm in 1.2..2 mm "Board thickness"
  // {what}
  sketch plan on xz({-s*75} mm) {{
    slab = rect(145 mm, {HC} mm, center: [0, {-HC/2:g} mm], corner: 2 mm) - repeat(circle(d: 3.3 mm), at: {pts(EB)})
{cut}
  }}
  plate = extrude(plan, t{', down: true' if s>0 else ''})
  // why: the inside is one sheet of bare ground copper, so it touches the case's cut ends and closes the shield.
  sketch copper_plan on plate.end {{ rings = repeat(circle(d: 7.6 mm) - circle(d: 3.3 mm), at: {pts([((-s)*x,z) for x,z in EB])}) }}
  copper = extrude(copper_plan, 0.05 mm)
  color copper "#dcb13c"
  sketch words_plan on plate.end {{
    {words}
  }}
  words = extrude(words_plan, 0.05 mm)
  color words "#f1f2ee"
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join(f'  frame screw_{i+1} = place(origin: [{x} mm, {s*75} mm {"+" if s>0 else "-"} t {"+" if s>0 else "-"} 0.05 mm, {z:g} mm], z: [0, {s}, 0])\n' for i,(x,z) in enumerate(EB))+frames+'}')
def txt(l): return '\n    '.join(f'w{i} = text("{a}", height: {h} mm, font: bold, at: [{x} mm, {z:g} mm], align: center)' for i,(a,x,z,h) in enumerate(l))
r=RS
sqs=[(r['ant']+a,ZA+b) for a,b in((SQ,SQ),(-SQ,SQ),(SQ,-SQ),(-SQ,-SQ))]
plate('rear_plate.part','Rear end plate',1,
f'''    signals = repeat(circle(d: 6.8 mm), at: {pts([(r[k],zc+0.8) for k in('tx','lo','rx')])}) + circle(d: 8.9 mm, center: [{r['ptt']} mm, {zc-6.5:g} mm])
    power = rect(16.4 mm, 8.5 mm, center: [{r['dc']} mm, {zc-4.55:g} mm]) + rect(8 mm, 6.4 mm, center: [{r['fan']} mm, {zc-3.1:g} mm])
    antenna = circle(d: 16 mm, center: [{r['ant']} mm, {ZA:g} mm]) + repeat(circle(d: 3.3 mm), at: {pts(sqs)})
    wifi = circle(d: 6.6 mm, center: [-10 mm, -39 mm])
    outline = slab - signals - power - antenna - wifi''',
 txt([('TX IF',-r['tx'],-17.5,2.6),('116 MHz',-r['lo'],-17.5,2.6),('RX IF',-r['rx'],-17.5,2.6),('PTT',-r['ptt'],-26,2.8),('WI-FI',10,-49,2.6),('+',-r['dc']+3.95,-21.5,3),('-',-r['dc']-3.95,-21.5,3),('13.8 V',-r['dc'],-26,3),('15 A FUSE',-r['dc'],-30.5,2.2),('FAN',-r['fan'],-21,2.4),('ANT',-r['ant'],-41,3.6),('50 W MAX',-r['ant'],-46.5,2.4)]),
 f"  frame antenna = place(origin: [{r['ant']} mm, 75 mm + t, {ZA:g} mm], z: [0, 1, 0], x: [-1, 0, 0])\n"+''.join(f"  frame nut_{i+1} = place(origin: [{x:g} mm, {74 if i<2 else 75} mm, {z:g} mm], z: [0, -1, 0])\n" for i,(x,z) in enumerate(sqs))+'  frame wifi = place(origin: [-10 mm, 75 mm + t - 0.1 mm, -39 mm], z: [0, 1, 0], x: [-1, 0, 0])\n  frame wifi_nut = place(origin: [-10 mm, 75 mm + t + 0.05 mm, -39 mm], z: [0, 1, 0], x: [-1, 0, 0])\n','Every cable goes in here. All but the antenna jack are soldered to the main board and poke through.')
f=FS
plate('front_plate.part','Front end plate',-1,
f'''    controls = circle(d: 6.8 mm, center: [{f['sw']} mm, {zc-5.8:g} mm]) + repeat(circle(d: 3.4 mm), at: {pts([(f[k],zc-4) for k in('tx','on')])})
    outline = slab - controls''',
 txt([('POWER',f['sw'],-26.5,3),('TX',f['tx'],-20.5,3),('ON',f['on'],-20.5,3),('2 m TRANSVERTER',-30,-18,5),('28 MHz IN AND OUT   50 W',-30,-26,2.8),('CAUTION: HOT FINS',-30,-38,4)]),
 '','Switch and two lights, soldered to the main board. The circuit has no power meter, so neither has the plate.')
# ---- one board
B=Board()
k=.84; X0=-35.5
def f_(p): return (round(p[0]*k+X0,2),p[1])
class TA:
  def tr(s,p,wd): B.tr([f_(q) for q in p],wd)
  def cx(s,x,y): B.cx(*f_((x,y)))
  def cy(s,x,y): B.cy(*f_((x,y)))
A=TA()
def bp(xs,y): return bpf(B,[f_((x,0))[0] for x in xs],y)
c1,t1=bp([-13,-3,7],42); c2,t2=bp([0,10,20],20); c3,t3=bp([-6,4,14],-22)
ms=[f_(q) for q in((-26,40),(-18,-24))]; am=[f_(q) for q in((20,43),(-14,20),(20,-36))]
for m in ms: mix(B,*m)
for m in am: amp(B,*m)
B.add('filter_coil','coil_filter.part',c1+c2+c3); B.add('trimmer','trimmer.part',t1+t2+t3); B.add('mixer','mixer.part',ms); B.add('amp','amp.part',am)
A.tr([(-25,-56),(-33,-46),(-33,22)],Wl); A.cy(-33,24); A.cx(-28.6,22.4); A.cx(-28.6,27); A.tr([(-33,26),(-33,34),(-28.5,37.4)],1)
A.cx(-18.2,45.2); A.tr([(-20,45.2),(-23.5,42.6)],1); A.cx(12.6,45.2); A.tr([(14,45.2),(18.5,40.6)],1); A.cx(26.4,36.4)
A.tr([(21.5,40.6),(30,38),(30,27)],1); A.cy(30,25); A.tr([(30,23),(25,23.2)],1); A.cx(-5.8,23.2); A.tr([(-7,23.2),(-12.5,17.6)],1)
A.tr([(-15.5,17.6),(-17,14),(-17,6)],1); A.cx(-14.4,6); A.tr([(-12,6),(26,6),(29.4,2),(29.4,-48)],Wl); A.cx(-14.4,10.4)
A.tr([(12,-54),(12,-44),(17,-39)],1); A.tr([(21.5,-38.4),(26,-34),(24,-18.8)],1); A.cx(19.8,-18.8)
A.cx(-11.8,-18.8); A.tr([(-13,-18.8),(-15.5,-21.4)],1)
A.tr([(-18,-26.6),(-18,-32)],1); A.cy(-18,-34); A.tr([(-18,-36),(-10,-42)],1); A.cx(-8.4,-42); A.tr([(-6.8,-42),(-5,-44),(-5,-56)],1); A.cx(-1,-38); A.cx(-9,-34.4)
A.tr([(-15,-56),(-15,-51),(-26.5,-42),(-26.5,-6)],Wl); A.cy(-26.5,-4); A.tr([(-26.5,-2),(-26.5,2)],1); A.cy(-26.5,4); A.tr([(-26.5,6),(-23.4,12),(-23.4,37.4)],1); A.cx(-21.6,-8); A.tr([(-20.4,-8),(-18,-12),(-18,-21.4)],1)
for a,b in((r['tx'],-25),(r['lo'],-15),(r['rx'],-5)): B.tr([(a,-72.6),(a,-66),(f_((b,0))[0],-56)],Wl)
for x in(r['tx'],r['lo'],r['rx']):
  for s in(-1,1): B.pad(x+s*4.1,-70.6,2.2,4.6)
dx=f_((29.4,0))[0]
B.tr([(dx,-48),(-4.5,-53),(-1,-50),(-1,-12),(9,-5)],Wl); B.cy(9,-2.4); B.tr([(9,-0.8),(9,4)],Wl)
B.vias+=[f_((12,-55.5)),(27,-33.3)]; B.pad(*f_((12,-55)),2.4,2.6)
for d in(-21,-16.5,10.5,22.5): B.pad(MX+d,MY-15.4,1.8 if d<0 else 3,5.4)
# output filter, coupler, relay
B.tr([(52.5,4.6),(57,1),(62,-1)],3); L1,L2=(62,-7.4),(62,-24)
for q in(L1,L2): B.pad(q[0],q[1]+5,3,2.4); B.pad(q[0],q[1]-5,3,2.4)
B.tr([(62,-12.4),(62,-19)],3.2); B.tr([(62,-29),(62,-49),(57,-51.6),(51,-46)],2.8); B.tr([(59.2,-34),(59.2,-46)],.8)
for q in((55.8,-4.2),(55.6,-13.6),(55.6,-17.8),(56,-1)): B.cx(*q)
B.tr([(48,-49),(49.4,-53.6)],3); B.T.append('rect(6 mm, 7.4 mm, center: [50 mm, -57 mm]) - circle(d: 3.4 mm, center: [50 mm, -56.5 mm])'); B.T.append('rect(25 mm, 6.8 mm, center: [50 mm, -69.4 mm]) - circle(d: 3.4 mm, center: [40.4 mm, -68 mm]) - circle(d: 3.4 mm, center: [59.6 mm, -68 mm])')
B.add('output_coil','coil_output.part',[L1,L2]); B.add('antenna_relay','antenna_relay.part',[(48.4,-36)]); B.add('preamp_relay','relay.part',[(32,-29)])
for i in range(4):
  for sx in(-1,1): B.pad(32+sx*3.6,-29+(i-1.5)*2.2,1.6,1)
B.tr([(35.8,-32.3),(42,-34)],1.4)
# supply
B.tr([(6.4,-66),(6.4,-60),(10,-55)],4.4); B.pad(13.6,-66,4.4,4); B.tr([(10,-37),(10,-28),(26,-14),(37,-6),(40.5,-1),(40.5,5)],4.6)
B.add('fuse','fuse.part',[(10,-46)],'[0, 1, 0]'); B.add('big_cap','big_cap.part',[(24,-45)]); B.add('clamp','clamp_diode.part',[(24.4,-58)])
B.add('small_cap','capacitor.part',[(30,-3),(-6,67)])
for q in((22,-1),(22,-4.4),(31,-18.4),(34,-14.6)): B.cx(*q)
# bias, sequencer, thermal, fan: front half
B.add('trim_pot','bias_pot.part',[(8,38),(8,45)]); B.add('ic','signal_ic.part',[(7.5,56.5),(47,-6)]); B.add('monitor','monitor.part',[(7.5,60)])
for cx_,cy_ in((7.5,56.5),(47,-6)):
  for i in range(7):
    for s in(-1,1): B.pad(cx_+s*2.7,cy_+(i-3)*1.27,1.5,0.7)
for d in(-2.54,0,2.54): B.pad(SX+d,54.7,1.4,4)
for d in(-2.54,2.54): B.pad(TX+d,54.7,1.4,4)
B.add('sot','sot23.part',[(42,37),(43,-14.5),(49,-14.5),(60,37),(42,43),(-60,56),(-34,56),(-14,67)])
B.add('regulator','regulator.part',[(-48,54),(-22,54)])
for q in((18,37),(18,40.4),(18,43.8),(18,47.2),(42,48),(42,51.4),(60,42),(60,45.4),(3.7,64),(3.7,67.2),(60,49),(60,52.4),(42,55),(42,58.4),(47,1.5),(62,56),(11.2,64),(11.2,67.2),(-34,62),(-34,65.4),(-60,62),(-60,65.4)): B.cx(*q)
for q in((23,56),(37,54),(37,60)): B.cy(*q)
B.tr([(13.5,4),(13.5,-2),(17,-6)],.9)
E=-D/2
B.add('sma','sma_edge.part',[(r[q],E) for q in('tx','lo','rx')]); B.add('jack_ptt','ptt_edge.part',[(r['ptt'],E)]); B.add('jack_supply','dc_edge.part',[(r['dc'],E)]); B.add('jack_fan','fan_edge.part',[(r['fan'],E)])
B.add('antenna_strap','antenna_strap.part',[(r['ant'],E)]); B.add('ground_bracket','ground_bracket.part',[(r['ant'],E)])
for n,q,g in(('switch','switch_edge.part','sw'),('light_tx','led_tx.part','tx'),('light_on','led_on.part','on')): B.add(n,q,[(f[g],-E)],'[-1, 0, 0]')
STR=[(r['ant'],E+16.5),(r['ant']-9.6,E+5),(r['ant']+9.6,E+5)]
# shield over the milliwatt side
CX,CY,CW,CD,CHH=-35.5,-4.2,58,112,15
gx=[f_((q,0))[0] for q in(-25,-15,-5)]
B.T.append(f'rect({CW+.8} mm, {CD+.8} mm, center: [{CX} mm, {CY} mm]) - rect({CW-1.4} mm, {CD-1.4} mm, center: [{CX} mm, {CY} mm])'+''.join(f' - rect(3.6 mm, 6 mm, center: [{x} mm, {CY-CD/2} mm])' for x in gx)+f' - rect(6 mm, 5 mm, center: [{CX+CW/2} mm, -51.6 mm])')
w('shield_cover.part',f'''part "Tin shield cover" {{
  material "Tinned steel" (density: 7850 kg/m3)
  color "#c9ced2"
  made by laser then bend
  or made by shear then drill then bend
  param t = 0.3 mm in 0.2..0.5 mm "Sheet thickness"
  // why: keeps the 50 W side out of the receiver. Tacked to the ground track at eight points, so it can come off again.
  sketch lid_plan on xy({CHH} mm) {{ lid = rect({CW} mm, {CD} mm) - repeat(circle(d: 5 mm), at: {pts([(round(x-CX,2),round(y-CY,2)) for x,y in t1+t2+t3])}) }}
  lid = extrude(lid_plan, t)
  left_wall = flange(lid.left, {CHH-.1:g} mm + t, angle: -90 deg, flush: true, relief: 0.3 mm, width: {CD-1.6} mm)
  right_wall = flange(lid.right, {CHH-.1:g} mm + t, angle: -90 deg, flush: true, relief: 0.3 mm, width: {CD-1.6} mm)
  back_wall = flange(lid.back, {CHH-.1:g} mm + t, angle: -90 deg, flush: true, relief: 0.3 mm, width: {CW-4} mm)
  front_wall = flange(lid.front, {CHH-.1:g} mm + t, angle: -90 deg, flush: true, relief: 0.3 mm, width: {CW-4} mm)
  // Gaps where the signal tracks pass under.
  sketch gap_plan on xy(-1 mm) {{ gaps = repeat(rect(3.4 mm, 3 mm), at: {pts([(round(x-CX,2),-CD/2) for x in gx])}) + rect(3 mm, 6 mm, center: [{CW/2} mm, {-51.6-CY:g} mm]) }}
  gaps = cut(gap_plan, both: true, depth: 6 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
B.add('shield_cover','shield_cover.part',[(CX,CY)])
for x in range(-60,-8,10): B.vias.append((x,CY+CD/2))
for y in range(-20,8,6): B.vias.append((67,y))
SILK=[('BIAS',-1.6,37.4,1.5),('SWR',-1.6,44.4,1.5),('50 W SIDE',20,-32,1.6),('LOW PASS',50.4,-20,1.1),('MAIN BOARD',-26,70.6,1.8),('SENSOR',30,58.4,1.1),('D1',24.4,-53.6,1.1),('ANT',43,-57,1.4)]
B.add('chip_x','chip.part',B.chX); B.add('chip_y','chip.part',B.chY,'[0, 1, 0]')
T='\n    '.join(f't{i} = {t}' for i,t in enumerate(B.T))
Sk='\n    '.join(f'w{i} = text("{a}", height: {h} mm, font: bold, at: [{x} mm, {y} mm], align: center)' for i,(a,x,y,h) in enumerate(SILK))
fr=''
for n,(q,l,xd,o) in B.comp.items():
  for i,(x,y) in enumerate(l): fr+=f'  frame {n}_{i+1}_at = place(origin: [{x:g} mm, {y:g} mm, thick], z: [0, 0, 1], x: {xd})\n'
WIN=(MX-35.2,MX+35.2,MY-12,MY+11); EXT=(SX-6.3,SX+6.3,MY+10,52.4); EX2=(TX-6.3,TX+6.3,MY+10,52.4)
wr=lambda q:f'rect({q[1]-q[0]:g} mm, {q[3]-q[2]:g} mm, center: [{(q[0]+q[1])/2:g} mm, {(q[2]+q[3])/2:g} mm], corner: 0.8 mm)'
w('main_board.part',f'''part "Main circuit board" {{
  material "FR-4" (density: 1850 kg/m3)
  color "#1f6a45"
  made by "PCB fabrication"
  or made by mill then drill
  param thick = 1.6 mm in 1.4..1.8 mm "Board thickness"
  // One board for everything. It slides into the case's slots, with milliwatt parts on one side and the 50 W side on the other.
  sketch plan on xy {{
    slab = rect({W} mm, {D} mm, corner: 1 mm)
    module_window = {wr(WIN)}
    sensor_window = {wr(EXT)}
    switch_window = {wr(EX2)}
    outline = slab - module_window - sensor_window - switch_window
  }}
  board = extrude(plan, thick)
  // For the antenna strap and ground bracket. Nuts are soldered behind them.
  strap_holes = hole(board.top, at: {pts(STR)}, d: 3.2 mm)
  // Vias tie the top ground to the solid ground plane below.
  vias = hole(board.top, at: {pts(B.vias)}, d: 0.6 mm)
  // rough: pads and lines show placement and signal flow only, drawn thicker than real copper. They aren't a routed layout.
  sketch copper_plan on xy(thick) {{
    {T}
  }}
  copper = extrude(copper_plan, 0.1 mm)
  sketch silk_plan on xy(thick) {{
    {Sk}
  }}
  silk = extrude(silk_plan, 0.05 mm)
  color copper "#dcb13c"
  color silk "#f4f4ef"
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame strap_nuts = axis(strap_holes, at: board.bottom)
  // The module and sensor stand on their blocks, just below this board, and are soldered to it.
  frame module_at = place(origin: [{MX} mm, {MY} mm, {BLK-SLOT} mm], z: [0, 0, 1], x: [1, 0, 0])
  frame sensor_at = place(origin: [{SX} mm, {SY} mm, {BLK-SLOT} mm], z: [0, 0, 1], x: [1, 0, 0])
  frame switch_at = place(origin: [{TX} mm, {SY} mm, {BLK-SLOT} mm], z: [0, 0, 1], x: [1, 0, 0])
{fr}}}''')
w('clamp_diode.part','''part "Supply clamp diode D1" {
  material "Epoxy" (density: 2000 kg/m3)
  color "#26282c"
  bought
  designation "SMCJ16A, SMC"
  sketch body_plan on xy(0.1 mm) { body = rect(6.9 mm, 5.9 mm) }
  body = extrude(body_plan, 2.3 mm)
  sketch lead_plan on xy(0.1 mm) { leads = rect(7.9 mm, 3 mm) }
  leads = extrude(lead_plan, 0.3 mm)
  color leads "#d2d5d8"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('bias_pot.part','''part "Trimmer" {
  material "Plastic" (density: 1500 kg/m3)
  color "#2f62b0"
  bought
  designation "Bourns 3296W, multi-turn: 1 kohm for bias, 10 kohm for SWR"
  sketch body_plan on xy(0.1 mm) { body = rect(9.5 mm, 4.8 mm) }
  body = extrude(body_plan, 10 mm)
  sketch screw_plan on body.top { screw = circle(d: 2.2 mm, center: [3.4 mm, 1 mm]) }
  screw = extrude(screw_plan, 1.5 mm)
  color screw "#d8b45a"
  sketch slot_plan on screw.top { slot = rect(2 mm, 0.5 mm, center: [3.4 mm, 1 mm]) }
  slot = cut(slot_plan, depth: 0.6 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
zf=zc-3.1
w('fan_lead.part',f'''part "Fan lead and plug" {{
  material "PVC and copper" (density: 2500 kg/m3)
  color "#26282c"
  bought
  designation ""
  // Comes with the fan. rough: one tidy path outside the case.
  run = tube(along: {pts([(r['fan'],60.2,34),(r['fan'],88,34),(r['fan'],88,zf),(r['fan'],80.9,zf)])}, d: 3.2 mm, bend: 5 mm)
  sketch plug_plan on xz(-81 mm) {{ plug = rect(5.6 mm, 4 mm, center: [{r['fan']} mm, {zf:g} mm]) }}
  plug = extrude(plug_plan, 7.6 mm)
  color plug "#f1f1ec"
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
w('monitor.part',"""part "ESP32 monitor module" {
  material "FR-4" (density: 1850 kg/m3)
  color "#22262b"
  bought
  designation "Seeed Studio XIAO ESP32S3, on two 7-pin sockets"
  // rough: typical body. It unplugs, so the small parts under it stay reachable.
  sketch socket_plan on xy(0.1 mm) { sockets = repeat(rect(2.5 mm, 17.8 mm), at: [[-7.62 mm, 0], [7.62 mm, 0]]) }
  sockets = extrude(socket_plan, 10.9 mm)
  color sockets "#17191b"
  sketch board_plan on xy(11 mm) { board = rect(17.8 mm, 21 mm, corner: 1.5 mm) }
  board = extrude(board_plan, 1.2 mm)
  sketch can_plan on xy(12.2 mm) { can = rect(12 mm, 10.5 mm, center: [0, 2.6 mm], corner: 0.5 mm) }
  can = extrude(can_plan, 2 mm)
  color can "#c9ced2"
  sketch plug_plan on xy(12.2 mm) { ufl = circle(d: 2.6 mm, center: [4 mm, -7.5 mm]) }
  ufl = extrude(plug_plan, 1 mm)
  color ufl "#dcb13c"
  sketch mark_plan on can.top { name = text("ESP32-S3", height: 1.7 mm, font: bold, at: [0, 2 mm], align: center) }
  mark = extrude(mark_plan, 0.05 mm)
  color mark "#1b1d20"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
w('wifi_lead.part',"""part "Wi-Fi antenna lead" {
  material "PVC and copper" (density: 2500 kg/m3)
  color "#2a2d31"
  bought
  designation "U.FL to SMA bulkhead lead, 150 mm"
  // rough: one tidy path. Tie it clear of the coils.
  run = tube(along: [[11.5 mm, -52.5 mm, -22.5 mm], [11.5 mm, -52.5 mm, -39 mm], [-10 mm, -20 mm, -39 mm], [-10 mm, 66.8 mm, -39 mm]], d: 1.4 mm, bend: 4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
# ---- assembly
L=[]
exec(gd[gd.index('def use('):gd.index("L+=[f'  // The box stands")])
L+=['  // The case stands on its feet, with the heatsink and fan on top.',f'  frame bench = place(origin: [0, 0, {HC+4} mm], z: [0, 0, 1], x: [1, 0, 0])']
use('heatsink','heatsink',[('bench','foot')])
use('fan','fan',[('heatsink.fan_home','home')],c='The fan blows down into the fins.')
L+=['  use fan_rotor = part("fan_rotor.part")','  joint fan_spin = revolute(fan.spindle, fan_rotor.spindle, same_way: true)']
use('guard','guard',[('fan.guard_home','home')]); use('fan_screws','fan_screw',[(f'guard.screw_{i}','seat') for i in(1,2,3,4)],4)
use('case_top','case_top',[('heatsink.foot','home')],c='This half of the case sits flat on the heatsink, held by the fan\'s screws.')
use('fan_nuts','small_nut',[(f'case_top.case_screw_{i}','seat') for i in(1,2,3,4)],4)
use('module_block','block',[('case_top.block_home','home')]); use('sensor_block','sensor_block',[('case_top.sensor_block_home','home')]); use('switch_block','sensor_block',[('case_top.switch_block_home','home')])
use('main_board','main_board',[('case_top.board_home','home')],c='One board, in the slots. The module and sensor are soldered to it.')
use('power_module','module',[('main_board.module_at','seat')]); use('sensor','sensor',[('main_board.sensor_at','seat')]); use('heat_switch','heat_switch',[('main_board.switch_at','seat')])
use('module_screws','screw',[('power_module.screw_left','seat'),('power_module.screw_right','seat')],2,'length: 12 mm')
use('sensor_screw','screw',[('sensor.screw_seat','seat')],1,'length: 10 mm'); use('heat_switch_screw','screw',[('heat_switch.screw_seat','seat')],1,'length: 10 mm')
L.append('  // Parts on the board.')
for n,(q,l,xd,o) in B.comp.items(): use(n,q[:-5],[(f'main_board.{n}_{i+1}_at','seat') for i in range(len(l))],len(l),o)
use('strap_nuts','small_nut',[('main_board.strap_nuts','seat')],3)
use('strap_screws','screw',[('antenna_strap.screw_seat','seat'),('ground_bracket.screw_1','seat'),('ground_bracket.screw_2','seat')],3,'length: 6 mm')
L.append('  // End plates.')
for q in('rear','front'):
  use(q+'_plate',q+'_plate',[('case_top.home','home')])
  use(q+'_screws','screw',[(f'{q}_plate.screw_{i}','seat') for i in(1,2)],2,'length: 8 mm')
use('jack_antenna','so239',[('rear_plate.antenna','seat')])
use('jack_wifi','sma_jack',[('rear_plate.wifi','seat')]); use('wifi_nut','sma_nut',[('rear_plate.wifi_nut','seat')]); use('wifi_lead','wifi_lead',[('heatsink.foot','home')])
use('antenna_screws','screw',[(f'jack_antenna.screw_{i}','seat') for i in(1,2,3,4)],4,'length: 8 mm')
use('antenna_nuts','small_nut',[(f'rear_plate.nut_{i}','seat') for i in(1,2,3,4)],4)
L+=['  // With its four end screws out, the lower half drops straight off.','  use case_bottom = part("case_bottom.part")','  joint bottom_drop = prismatic(heatsink.below, case_bottom.home, limit: 0..150 mm, same_way: true)']
use('lower_screws','screw',[(f'case_bottom.end_{i}','seat') for i in(1,2,3,4)],4,'length: 8 mm')
use('feet','rubber_foot',[(f'case_bottom.foot_{i}','seat') for i in(1,2,3,4)],4)
use('fan_lead','fan_lead',[('heatsink.foot','home')])
L+=['  pose closed = [bottom_drop: 0 mm]','  pose opened = [bottom_drop: 120 mm]']
for i,(a,b) in enumerate([('fan_screws','fan_nuts'),('module_screws','heatsink'),('sensor_screw','heatsink'),('heat_switch_screw','heatsink'),('rear_screws','case_top'),('front_screws','case_top'),('lower_screws','case_bottom'),('antenna_screws','antenna_nuts'),('strap_screws','strap_nuts')]): L.append(f'  fit t{i+1} = threaded({a}, {b})')
L.append('  check no_collisions(sweep: [])')
w('main.asm','assembly "2 m transverter, one board" {\n'+'\n'.join(L)+'\n}')
json.dump({"title":"One board in a ready-made case","reason":"A split extruded aluminum case with one circuit board, plug-through connectors and no coax inside."},open(P+'change.json','w'))
json.dump({"views":[{"name":"Outside, front","look":"home"},{"name":"Outside, rear","look":"back"},{"name":"From below, see-through","look":"bottom","ghost":True}]},open(P+'saved-views.json','w'))
d=json.load(open(P+'design.json')); d.pop('safetyCheck',None); d['title']='2 m transverter, one board'; d['couldInjure']=True; d['risks']=['injury']
d['suggest']=[{"title":"Try it","about":"Key up and watch the signal path and fan"},{"title":"Build it","about":"Solder one board, slide it in, then close the case"},{"title":"Check heat","about":"Estimate the heatsink at 50 W"},{"title":"Trace signals","about":"Follow transmit and receive"}]
json.dump(d,open(P+'design.json','w')); json.dump(dict(comp=B.comp,win=WIN,ext=EXT,strap=STR),open('/home/claude/e/board.json','w'))
print(len(L),len(B.chX),len(B.chY),WIN,EXT)
