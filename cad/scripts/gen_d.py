# Compact box: finned lid with a 120 mm fan, both boards hung under it. Heatsink underside is z = 0; u = x, v = -y.
import json,re,os
P='/home/claude/cad-11ae-c/project/'
src=open('/home/claude/gen_b.py').read()
def w(n,s): open(P+n+'.txt','w').write('partdown 3\n'+s.strip()+'\n')
def pts(l): return '['+', '.join('['+', '.join(f'{v:g} mm' if v else '0' for v in p)+']' for p in l)+']'
def rd(n): return open(P+n+'.txt').read()
for f in('cover_post','guard_spacer','hood','n_connector','nut','side_guard','sma','standoff','tray'):
  try: os.remove(P+f+'.part.txt')
  except FileNotFoundError: pass
exec(src[src.index('class Board:'):src.index('A=Board()')])
U1,V1=-55.5,-6      # signal board center
U2,V2=40.5,-14      # power board origin
H=49.6              # underside to the case's bottom edge
S=52.5              # fan screws
SM=[(-32.5,61.5),(32.5,61.5),(-32.5,-61.5),(32.5,-61.5)]
PM=[(-46,-53),(-46,8),(46.6,20),(47.2,-24),(46.5,-53)]
def on(u,v,z=0): return f'place(origin: [{u:g} mm, {-v:g} mm, {-z:g} mm], z: [0, 0, -1], x: [1, 0, 0])'
FR=[-70,-8,80]       # screws that hold each panel to the heatsink
w('heatsink.part',f'''part "Finned heatsink" {{
  material "6063-T5" (density: 2700 kg/m3)
  color "#c3c7cb"
  made by "extrude" then machine
  or made by machine, material "6061-T6"
  param fin = 22 mm in 15..30 mm "Fin height"
  param plate_t = 8 mm in 8..12 mm "Plate thickness"
  // The lid of the box. Its flat underside, at z = 0, carries both boards and the amplifier module.
  sketch plate_plan on xy {{ outline = rect(190.5 mm, 165.1 mm) }}
  plate = extrude(plate_plan, plate_t)
  // why: fins run front to back, so the fan's air leaves at the front and rear. Fan screws pass through the gaps 52.5 mm from the middle.
  sketch fin_plan on xz {{ fins = repeat(rect(2 mm, fin + 1 mm, center: [0, plate_t + fin / 2 - 0.5 mm]), at: row(from: [-93.75 mm, 0], to: [93.75 mm, 0], count: 26)) }}
  fins = extrude(fin_plan, 165.1 mm, both: true)
  // Tapped holes for the fan's long screws, between fins.
  fan_taps = hole(plate.top, at: grid(center: [0, 0], count: [2, 2], step: [{2*S} mm, {2*S} mm]), thread: "M4", depth: 7 mm)
  // The fan's lead comes in here.
  lead_hole = hole(plate.bottom, at: [75 mm, 45 mm], d: 5 mm, depth: plate_t)
  // Tapped holes in the flat underside.
  signal_taps = hole(plate.bottom, at: {pts([(U1+x,V1+y) for x,y in SM])}, thread: "M3", depth: 7 mm)
  power_taps = hole(plate.bottom, at: {pts([(U2+x,V2+y) for x,y in PM])}, thread: "M3", depth: 7 mm)
  module_taps = hole(plate.bottom, at: [[7.5 mm, 22 mm], [67.5 mm, 22 mm]], thread: "M3", depth: 7 mm)
  sensor_tap = hole(plate.bottom, at: [-4.5 mm, 19 mm], thread: "M3", depth: 7 mm)
  shield_taps = hole(plate.bottom, at: [[-16 mm, -45 mm], [-16 mm, 0], [-16 mm, 45 mm]], thread: "M3", depth: 7 mm)
  panel_taps = hole(plate.bottom, at: {pts([(x,y) for y in(76,-76) for x in FR])}, thread: "M3", depth: 7 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame below = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
  frame signal_seats = axis(signal_taps, at: plate.bottom)
  frame power_seats = axis(power_taps, at: plate.bottom)
  // Boards hang on 4.5 mm spacers.
  frame signal_home = {on(U1,V1,4.5)}
  frame power_home = {on(U2,V2,4.5)}
  frame sheet_home = {on(U2,V2)}
  frame spreader_home = {on(37.5,22)}
  frame sensor_seat = {on(-4.5,19)}
  frame shield_home = {on(-14.5,0)}
  frame fan_home = place(origin: [0, 0, plate_t + fin], z: [0, 0, 1], x: [1, 0, 0])
}}''')
# ---- shell
panel_common=f'''  // Lips fold inward: the top one screws to the heatsink, and the others take the cover's screws.
  top_lip = flange(panel.top, 10 mm, angle: -90 deg, flush: true, width: 180 mm)
  bottom_lip = flange(panel.bottom, 10 mm, angle: -90 deg, flush: true, width: 178 mm)
  left_lip = flange(panel.left, 10 mm, angle: -90 deg, flush: true, relief: 1 mm, width: 38 mm)
  right_lip = flange(panel.right, 10 mm, angle: -90 deg, flush: true, relief: 1 mm, width: 38 mm)
'''
def panel(n,title,s,cut,words,frames,what):
  y=s*76
  w(n,f'''part "{title}" {{
  material "5052-H32" (density: 2680 kg/m3)
  color "#2b2e33"
  made by laser then bend then "powder coating" then engrave
  or made by shear then drill then bend then "powder coating" then engrave
  param t = 1.5 mm in 1.2..2 mm "Sheet thickness"
  // {what}
  sketch panel_plan on xz({-s*80.5:g} mm) {{
    slab = rect(186 mm, {H} mm, center: [0, {-H/2:g} mm], corner: [3 mm, 3 mm, 0.2 mm, 0.2 mm])
{cut}
  }}
  panel = extrude(panel_plan, t{', down: true' if s>0 else ''})
{panel_common}  // Screws to the heatsink, and notches below them for the screwdriver.
  sketch lip_plan on xy(-0.5 mm) {{ holes = repeat(circle(d: 3.4 mm), at: {pts([(x,y) for x in FR])}) }}
  lip_holes = cut(lip_plan, both: true, depth: 6 mm)
  sketch reach_plan on xy({-H+1:g} mm) {{ holes = repeat(slot(from: [0, 0], to: [0, {-s*8} mm], width: 6.6 mm), at: {pts([(x,y) for x in FR])}) + repeat(circle(d: 4.3 mm), at: {pts([(-35,y),(35,y)])}) }}
  reach_holes = cut(reach_plan, both: true, depth: 6 mm)
  sketch side_plan on yz {{ hole = circle(d: 4.3 mm, center: [{y} mm, -25 mm]) }}
  side_holes = cut(side_plan)
  sketch words_plan on panel.end {{
    {words}
  }}
  words = extrude(words_plan, 0.05 mm)
  color words "#eceee9"
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join(f'  frame lip_{i+1} = place(origin: [{x} mm, {y} mm, -t], z: [0, 0, -1])\n' for i,x in enumerate(FR))
  +f'''  frame nut_1 = place(origin: [-35 mm, {y} mm, {-H:g} mm + t], z: [0, 0, 1])
  frame nut_2 = place(origin: [35 mm, {y} mm, {-H:g} mm + t], z: [0, 0, 1])
  frame nut_3 = place(origin: [-93 mm + t, {y} mm, -25 mm], z: [1, 0, 0])
  frame nut_4 = place(origin: [93 mm - t, {y} mm, -25 mm], z: [-1, 0, 0])
{frames}}}''')
def txt(l): return '\n    '.join(f'w{i} = text("{a}", height: {h} mm, font: bold, at: [{x} mm, {z} mm], align: center)' for i,(a,x,z,h) in enumerate(l))
panel('front_panel.part','Front panel',-1,'    controls = circle(d: 12.2 mm, center: [60 mm, -27 mm]) + circle(d: 6.2 mm, center: [20 mm, -27 mm]) + circle(d: 6.2 mm, center: [36 mm, -27 mm])\n    outline = slab - controls',
 txt([('POWER',60,-16,3.2),('TX',20,-17,3.2),('ON',36,-17,3.2),('144 MHz TRANSVERTER',-39,-25,5.6),('28 MHz IN AND OUT   50 W',-39,-33.5,3)]),
 '  frame power_switch = place(origin: [60 mm, -80.5 mm - t, -27 mm], z: [0, -1, 0], x: [1, 0, 0])\n  frame light_tx = place(origin: [20 mm, -80.5 mm - t, -27 mm], z: [0, -1, 0], x: [1, 0, 0])\n  frame light_on = place(origin: [36 mm, -80.5 mm - t, -27 mm], z: [0, -1, 0], x: [1, 0, 0])\n','Switch and two lights. The circuit has no power meter, so neither has the panel.')
SX=[-78,-60,-42]; ZC=-32
panel('rear_panel.part','Rear panel',1,f'    jacks = repeat(circle(d: 6.5 mm), at: {pts([(x,ZC) for x in SX])}) + circle(d: 6.5 mm, center: [-23 mm, {ZC} mm])\n    antenna = circle(d: 16.3 mm, center: [64 mm, -30 mm]) + repeat(circle(d: 3.3 mm), at: {pts([(64+a,-30+b) for a in(-9.1,9.1) for b in(-9.1,9.1)])})\n    supply = rect(16.4 mm, 8.4 mm, center: [14 mm, {ZC} mm]) + circle(d: 3.3 mm, center: [0.5 mm, {ZC} mm]) + circle(d: 3.3 mm, center: [27.5 mm, {ZC} mm])\n    outline = slab - jacks - antenna - supply',
 txt([('TX IF',78,-23.5,3),('116 MHz',60,-23.5,3),('RX IF',42,-23.5,3),('PTT',23,-23.5,3),('13.8 V  15 A FUSE',-14,-20.5,2.8),('ANTENNA',-64,-12.4,3)]),
 ''.join(f'  frame jack_{i+1} = place(origin: [{x} mm, 80.5 mm + t, {ZC} mm], z: [0, 1, 0], x: [-1, 0, 0])\n' for i,x in enumerate(SX+[-23]))+f'  frame antenna = place(origin: [64 mm, 80.5 mm + t, -30 mm], z: [0, 1, 0], x: [-1, 0, 0])\n  frame supply = place(origin: [14 mm, 80.5 mm + t, {ZC} mm], z: [0, 1, 0], x: [-1, 0, 0])\n','All the cables go in here.')
w('cover.part',f'''part "Bottom cover" {{
  material "5052-H32" (density: 2680 kg/m3)
  color "#2b2e33"
  made by laser then bend then "powder coating"
  or made by shear then drill then bend then "powder coating"
  param t = 1.5 mm in 1.2..2 mm "Sheet thickness"
  // The bottom and both sides in one bent sheet. With it off, every part inside can be reached.
  sketch floor_plan on xy({-H} mm) {{ floor = rect(189 mm, 164 mm) }}
  floor = extrude(floor_plan, t, down: true)
  left_side = flange(floor.left, {H-0.6:g} mm + t, angle: -90 deg, flush: true)
  right_side = flange(floor.right, {H-0.6:g} mm + t, angle: -90 deg, flush: true)
  floor_holes = hole(floor.bottom, at: [[-35 mm, -76 mm], [35 mm, -76 mm], [-35 mm, 76 mm], [35 mm, 76 mm]], d: 3.4 mm)
  sketch side_plan on yz {{ holes = repeat(circle(d: 3.4 mm), at: [[-76 mm, -25 mm], [76 mm, -25 mm]]) }}
  side_holes = cut(side_plan)
  frame home = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
'''+''.join(f'  frame screw_{i+1} = place(origin: [{x} mm, {y} mm, {-H} mm - t], z: [0, 0, -1])\n' for i,(x,y) in enumerate([(-35,-76),(35,-76),(-35,76),(35,76)]))
+''.join(f'  frame screw_{i+5} = place(origin: [{x} mm, {y} mm, -25 mm], z: [{d}, 0, 0])\n' for i,(x,y,d) in enumerate([(-94.5,-76,-1),(-94.5,76,-1),(94.5,-76,1),(94.5,76,1)]))
+''.join(f'  frame foot_{i+1} = place(origin: [{x} mm, {y} mm, {-H} mm - t], z: [0, 0, -1])\n' for i,(x,y) in enumerate([(-80,-65),(80,-65),(-80,65),(80,65)]))+'}')
w('rubber_foot.part','''part "Rubber foot" {
  material "Rubber" (density: 1150 kg/m3)
  color "#17181a"
  bought
  designation "Stick-on rubber foot, 12 mm x 4 mm"
  sketch disc_plan on xy { disc = circle(d: 12 mm) }
  disc = extrude(disc_plan, 4 mm, draft: 6 deg)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w('shield.part','''part "Shield wall" {
  material "5052-H32" (density: 2680 kg/m3)
  color "#b9bec4"
  made by laser then bend
  or made by shear then drill then bend
  param t = 1.2 mm in 1..1.5 mm "Sheet thickness"
  param tall = 36 mm in 28..38 mm "Height"
  // Stands between the boards, screwed to the heatsink. Cables pass below its free edge.
  sketch foot_plan on xy { foot = rect(9 mm, 138 mm, center: [-0.5 mm, 0]) }
  foot = extrude(foot_plan, t)
  wall = flange(foot.right, tall, flush: true)
  screws = hole(foot.top, at: [[-1.5 mm, -45 mm], [-1.5 mm, 0], [-1.5 mm, 45 mm]], d: 3.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_seats = axis(screws, at: foot.top)
}''')
w('spreader.part','''part "Copper spreader plate" {
  material "C110 copper" (density: 8940 kg/m3)
  color "#c77b4a"
  made by saw then drill
  or made by machine
  param thick = 3 mm in 3..3.2 mm "Thickness"
  // why: it lifts the module by 3 mm, so its leads lie flat on the board with no milled step and no bending. It also spreads the heat.
  sketch plan on xy { plate = rect(72 mm, 26 mm, center: [0, 2 mm]) }
  plate = extrude(plan, thick)
  screws = hole(plate.top, at: [[-30 mm, 0], [30 mm, 0]], d: 3.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame module_seat = place(origin: [0, 0, thick], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('insulator.part',f'''part "Insulating sheet" {{
  material "Polycarbonate" (density: 1200 kg/m3)
  color "#e8c24a"
  made by cut then drill
  or made by laser, material "FR-4" (density: 1850 kg/m3)
  param thick = 0.5 mm in 0.25..0.8 mm "Thickness"
  // why: solder joints and terminal pins behind the power board carry 13.8 V and RF, and the metal there is grounded.
  sketch plan on xy {{
    main = rect(98.6 mm, 79 mm, center: [0, -17 mm])
    ear = rect(12.6 mm, 28 mm, center: [43 mm, 35 mm])
    sheet = main + ear
  }}
  sheet = extrude(plan, thick)
  // Clears the spacers, which ground the board.
  spacer_holes = hole(sheet.top, at: {pts(PM)}, d: 10.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
t=rd('spacer.part').replace('tall = 4 mm','tall = 4.5 mm'); open(P+'spacer.part.txt','w').write(t)
t=rd('screw.part').replace('in 4..12 mm','in 4..16 mm'); open(P+'screw.part.txt','w').write(t)
# ---- fan
C=f'grid(center: [0, 0], count: [2, 2], step: [{2*S} mm, {2*S} mm])'
w('fan.part',f'''part "120 mm fan, 12 V" {{
  material "PBT" (density: 650 kg/m3)
  color "#2c2f34"
  bought
  designation "120 x 120 x 25 mm, 12 V, 2-wire, ball bearing, 70 CFM or more, 0.3 A or less"
  sketch frame_plan on xy {{ ring = rect(120 mm, 120 mm, corner: 5 mm) - circle(d: 115 mm) - repeat(circle(d: 4.4 mm), at: {C}) }}
  ring = extrude(frame_plan, 25 mm)
  // Motor mount on four struts, on the side where the air leaves.
  sketch strut_plan on xy {{ struts = spin(rect(4 mm, 58 mm, center: [0, 29 mm]), count: 4) + circle(d: 38 mm) }}
  struts = extrude(strut_plan, 3 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame spindle = place(origin: [0, 0, 3 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame guard_home = place(origin: [0, 0, 25 mm], z: [0, 0, 1], x: [1, 0, 0])
}}''')
w('fan_rotor.part','''part "Fan rotor" {
  material "PBT" (density: 900 kg/m3)
  color "#4a5058"
  bought
  designation ""
  // Comes inside the fan.
  sketch hub_plan on xy(0.5 mm) { hub = circle(d: 38 mm) }
  hub = extrude(hub_plan, 20 mm)
  // rough: seven curved blades drawn straight along the shaft, without their twist.
  sketch blade_plan on xy(2 mm) { blade = spin(stroke([[14 mm, 0], [34 mm, 5 mm], [55 mm, 16 mm]], width: 2 mm), count: 7) }
  blades = extrude(blade_plan, 17 mm)
  frame spindle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
rings=' + '.join(f'(circle(d: {d} mm) - circle(d: {d-3.2:g} mm))' for d in(114,99,84,69,54,39,24))
w('guard.part',f'''part "Finger guard" {{
  material "Chromed steel" (density: 7850 kg/m3)
  color "#d9dcdf"
  bought
  designation "120 mm wire finger guard, 105 mm hole spacing"
  // Gaps between the rings are under 6 mm, to keep fingers out of the blades.
  sketch wire_plan on xy {{
    rings = {rings}
    arms = stroke([[{-S} mm, {-S} mm], [{S} mm, {S} mm]], width: 2 mm) + stroke([[{-S} mm, {S} mm], [{S} mm, {-S} mm]], width: 2 mm)
    eyes = repeat(circle(d: 8 mm), at: {C})
    guard = rings + arms + eyes - repeat(circle(d: 4.4 mm), at: {C})
  }}
  guard = extrude(wire_plan, 1.6 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join(f'  frame screw_{i+1} = place(origin: [{x} mm, {y} mm, 1.6 mm], z: [0, 0, 1])\n' for i,(x,y) in enumerate([(-S,-S),(S,-S),(-S,S),(S,S)]))+'}')
t=open('/home/claude/cad-11ae-b/project/fan_screw.part.txt').read().replace('M4 x 35','M4 x 55').replace('35 mm)','55 mm)'); open(P+'fan_screw.part.txt','w').write(t)
t=open('/home/claude/cad-11ae-b/project/big_cap.part.txt').read().replace('470 uF','1000 uF').replace('10 x 16 mm','12.5 x 20 mm').replace('circle(d: 10 mm)','circle(d: 12.5 mm)').replace('can_plan, 16 mm','can_plan, 20 mm'); open(P+'big_cap.part.txt','w').write(t)
# ---- panel hardware: z points out of the panel, 0 at its outer face
w('sma_jack.part','''part "SMA panel jack" {
  material "360 brass"
  color "#d9b64a"
  bought
  designation "SMA female bulkhead jack for RG-316 cable"
  // rough: typical body; check the chosen part's drawing for its hole.
  sketch barrel_plan on xy(-9.5 mm) { barrel = circle(d: 6.2 mm) }
  barrel = extrude(barrel_plan, 20.5 mm)
  sketch flange_plan on xy(-1.5 mm) { flange = ngon(6, across: 8 mm) }
  flange = extrude(flange_plan, 2 mm, down: true)
  socket = hole(barrel.end, at: [0, 0], d: 4.6 mm, depth: 6 mm)
  sketch core_plan on socket.floor { ptfe = circle(d: 4.1 mm) - circle(d: 1.3 mm) }
  ptfe = extrude(core_plan, 4 mm)
  color ptfe "#f3f1ea"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('phono_jack.part','''part "Phono jack for PTT" {
  material "Nickel-plated brass" (density: 8000 kg/m3)
  color "#cfd2cf"
  bought
  designation "RCA phono panel jack, 6.35 mm hole"
  // rough: typical body; check the chosen part's drawing.
  sketch barrel_plan on xy(-9 mm) { barrel = circle(d: 6.2 mm) }
  barrel = extrude(barrel_plan, 10 mm)
  sketch face_plan on xy { face = circle(d: 8.3 mm) }
  face = extrude(face_plan, 9 mm)
  color face "#e8e9e4"
  socket = hole(face.end, at: [0, 0], d: 3.4 mm, depth: 8 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('n_jack.part','''part "N antenna jack" {
  material "Nickel-plated brass" (density: 8500 kg/m3)
  color "#cfd2cf"
  bought
  designation "N female, 4-hole panel mount, 25.4 mm flange, solder cup"
  // rough: typical body; check the chosen part's drawing.
  sketch flange_plan on xy { flange = rect(25.4 mm, 25.4 mm, corner: 1 mm) - repeat(circle(d: 3.3 mm), at: grid(center: [0, 0], count: [2, 2], step: [18.2 mm, 18.2 mm])) }
  flange = extrude(flange_plan, 2 mm)
  sketch neck_plan on flange.top { neck = circle(d: 15.7 mm) }
  neck = extrude(neck_plan, 17 mm)
  // rough: the 5/8-24 thread is shown as grooves.
  sketch groove_plan on xz { rings = repeat(rect(0.8 mm, 0.6 mm, center: [7.85 mm, 6 mm]), at: row(from: [0, 0], to: [0, 10.6 mm], count: 8)) }
  grooves = cut(groove_plan, axis: y)
  socket = hole(neck.end, at: [0, 0], d: 8.6 mm, depth: 12 mm)
  sketch core_plan on socket.floor { ptfe = circle(d: 6 mm) - circle(d: 1.7 mm) }
  ptfe = extrude(core_plan, 6 mm)
  color ptfe "#f3f1ea"
  // Inside the box.
  sketch rear_plan on xy { boss = circle(d: 15.8 mm) }
  boss = extrude(rear_plan, 6 mm, down: true)
  sketch cup_plan on xy { cup = circle(d: 3.4 mm) }
  cup = extrude(cup_plan, 10 mm, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''+''.join(f'  frame screw_{i+1} = place(origin: [{a} mm, {b} mm, 2 mm], z: [0, 0, 1])\n' for i,(a,b) in enumerate([(-9.1,-9.1),(9.1,-9.1),(-9.1,9.1),(9.1,9.1)]))+'}')
w('dc_jack.part','''part "13.8 V supply connector" {
  material "Polycarbonate" (density: 1300 kg/m3)
  color "#3a3e45"
  bought
  designation "Panel mount for one red and black 30 A power connector pair, with contacts"
  // rough: typical frame around two 7.9 mm housings; check the chosen part's drawing.
  sketch frame_plan on xy { frame_plate = rect(35 mm, 15 mm, corner: 2 mm) - rect(16 mm, 8 mm) - circle(d: 3.3 mm, center: [-13.5 mm, 0]) - circle(d: 3.3 mm, center: [13.5 mm, 0]) }
  plate = extrude(frame_plan, 2 mm)
  sketch black_plan on xy(-15 mm) { black = rect(7.9 mm, 8.1 mm, center: [-4 mm, 0]) - rect(5 mm, 4.4 mm, center: [-4 mm, 0]) }
  black = extrude(black_plan, 24.6 mm)
  color black "#17181a"
  sketch red_plan on xy(-15 mm) { red = rect(7.9 mm, 8.1 mm, center: [4 mm, 0]) - rect(5 mm, 4.4 mm, center: [4 mm, 0]) }
  red = extrude(red_plan, 24.6 mm)
  color red "#c9302c"
  // Contacts sit well back in the housings.
  sketch pin_plan on xy(-14.5 mm) { pins = repeat(rect(5.2 mm, 2.2 mm), at: [[-4 mm, 0], [4 mm, 0]]) }
  pins = extrude(pin_plan, 14 mm)
  color pins "#d2d5d8"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_1 = place(origin: [-13.5 mm, 0, 2 mm], z: [0, 0, 1])
  frame screw_2 = place(origin: [13.5 mm, 0, 2 mm], z: [0, 0, 1])
}''')
w('power_switch.part','''part "Power switch, 20 A" {
  material "Phenolic and steel" (density: 1700 kg/m3)
  color "#3a3e45"
  bought
  designation "SPST toggle switch, 20 A at 12 V DC or more, 12 mm bushing, screw or tab terminals"
  // rough: typical body; check the chosen part's drawing.
  sketch body_plan on xy(-1.5 mm) { body = rect(18 mm, 29 mm, corner: 1 mm) }
  body = extrude(body_plan, 19 mm, down: true)
  sketch bush_plan on xy(-3 mm) { bush = circle(d: 11.8 mm) }
  bush = extrude(bush_plan, 11 mm)
  color bush "#d2d5d8"
  // Lever, tilted up for on.
  sketch lever_plan on yz { lever = polygon([[-2.4 mm, 6 mm], [1.6 mm, 6 mm], [5.6 mm, 23.6 mm], [1.6 mm, 24.4 mm]], corner: 0.8 mm) }
  lever = extrude(lever_plan, 5 mm, both: true)
  color lever "#d2d5d8"
  sketch tab_plan on xy(-20 mm) { tabs = repeat(rect(6.3 mm, 0.8 mm), at: [[0, 9 mm], [0, -9 mm]]) }
  tabs = extrude(tab_plan, 8 mm, down: true)
  color tabs "#d8b45a"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w('light.part','''part "Panel light" {
  material "Plastic" (density: 1300 kg/m3)
  color "#2e3136"
  bought
  designation "3 mm green LED in a 6 mm panel holder"
  sketch bezel_plan on xy { bezel = circle(d: 8 mm) }
  bezel = extrude(bezel_plan, 1.6 mm)
  sketch body_plan on xy { body = circle(d: 6 mm) }
  body = extrude(body_plan, 11 mm, down: true)
  sketch lens_plan on bezel.top { lens = circle(d: 3 mm) }
  lens = extrude(lens_plan, 1.4 mm)
  color lens "#38c172"
  sketch leg_plan on body.end { legs = repeat(circle(d: 0.6 mm), at: [[-1.27 mm, 0], [1.27 mm, 0]]) }
  legs = extrude(leg_plan, 7 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
def ring(n,t,ac,b,h,col): w(n+'.part',f"""part "{t}" {{
  material "Nickel-plated brass" (density: 8300 kg/m3)
  color "{col}"
  bought
  designation ""
  // Comes with the connector or switch that it holds.
  sketch plan on xy {{ ring = ngon(6, across: {ac} mm) - circle(d: {b} mm) }}
  ring = extrude(plan, {h} mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
ring('switch_nut','Switch nut',15,11.8,2.5,'#d2d5d8'); ring('sma_nut','SMA nut',8,6.2,2.2,'#d9b64a'); ring('phono_nut','Phono jack nut',9,6.2,2,'#cfd2cf')
# ---- cables, in the box's own axes
CB={}
def cable(n,title,p,d,col,des,bend,mat='PTFE and copper',den=3000):
  CB[n]=p
  w(n+'.part',f'''part "{title}" {{
  material "{mat}" (density: {den} kg/m3)
  color "{col}"
  made by cut then solder
  designation "{des}"
  // rough: one tidy path; real cable will lie a little differently.
  run = tube(along: {pts(p)}, d: {d} mm, bend: {bend} mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
def sig(x): return U1+x
def pw(x): return U2+x
ZB=-7.5
JY=71
def pig(xs,xp): return [(xs,JY,ZC),(xs,61,ZC),(xp,50,-22),(xp,50,ZB),(xp,60,ZB)]
SP=dict(tx=-25,lo=-15,rx=-5,rin=12,tout=23)
g='RG-316 coax, cut to fit'
cable('coax_tx_if','TX IF cable',pig(SX[0],sig(SP['tx'])),2.5,'#a5713f',g,3)
cable('coax_lo','116 MHz cable',pig(SX[1],sig(SP['lo'])),2.5,'#a5713f',g,3)
cable('coax_rx_if','RX IF cable',pig(SX[2],sig(SP['rx'])),2.5,'#a5713f',g,3)
cable('coax_drive','Drive cable',[(sig(SP['tout']),60,ZB),(sig(SP['tout']),50,ZB),(sig(SP['tout']),50,-39),(pw(-14),50,-39),(pw(-14),50,ZB),(pw(-14),60,ZB)],2.5,'#a5713f',g,4)
cable('coax_receive','Receive cable',[(sig(SP['rin']),60,ZB),(sig(SP['rin']),45,ZB),(sig(SP['rin']),45,-42.5),(pw(14),45,-42.5),(pw(14),45,ZB),(pw(14),60,ZB)],2.5,'#a5713f',g,4)
cable('coax_antenna','Antenna cable',[(64,72,-30),(64,63.5,-30),(pw(37),63.5,-30),(pw(37),63.5,-6.4)],4.9,'#8a5a30','RG-400 coax, about 60 mm',5)
cable('wire_ground','Ground wire',[(18,66.5,ZC),(18,60.5,ZC),(18,60.5,-24.6),(12.31,71.4,-24.6),(12.31,71.4,-10.8),(12.31,58,-10.8)],3,'#1b1c1e','2.5 mm2 (14 AWG) wire, black',2.4,'PVC and copper',4500)
cable('wire_supply','Wire to the switch',[(10,66.5,ZC),(10,57,ZC),(10,57,-46.4),(79,57,-46.4),(79,-43,-46.4),(60,-43,-46.4),(60,-43,-36),(60,-53.9,-36)],3,'#c9302c','2.5 mm2 (14 AWG) wire, red',3,'PVC and copper',4500)
cable('wire_switched','Wire from the switch',[(60,-53.9,-18),(60,-46,-18),(48,-46,-18),(48,-46,-46.4),(-5,-46,-46.4),(-5,70.6,-46.4),(-5,70.6,-10.8),(4.69,71.4,-10.8),(4.69,58,-10.8)],3,'#c9302c','2.5 mm2 (14 AWG) wire, red',2.2,'PVC and copper',4500)
cable('fan_lead','Fan lead',[(61,-45,36),(75,-45,36),(75,-45,-22),(83.5,-32,-22),(83.5,-19,-22),(83.5,-19,-17.4)],3.2,'#26282c','Comes with the fan',2,'PVC and copper',2500)
t=rd('fan_lead.part').replace('  made by cut then solder\n  designation "Comes with the fan"','  bought\n  designation ""'); open(P+'fan_lead.part.txt','w').write(t)
# ---- signal board, 72 x 130
A=Board()
def land(b,x,y): b.pad(x,y,2,6); b.pad(x-3.2,y,2.2,6); b.pad(x+3.2,y,2.2,6)
for x in SP.values(): land(A,x,-59)
c1,t1=bpf(A,[-13,-3,7],42); c2,t2=bpf(A,[0,10,20],20); c3,t3=bpf(A,[-6,4,14],-22)
A.add('coil','coil_filter.part',c1+c2+c3); A.add('trimmer','trimmer.part',t1+t2+t3)
ms=[(-26,40),(-18,-24)]; am=[(20,43),(-14,20),(20,-36)]
for m in ms: mix(A,*m)
for m in am: amp(A,*m)
A.add('mixer','mixer.part',ms); A.add('amp','amp.part',am)
A.tr([(-25,-56),(-33,-46),(-33,22)],Wl); A.cy(-33,24); A.cx(-28.6,22.4); A.cx(-28.6,27); A.tr([(-33,26),(-33,34),(-28.5,37.4)],1)
A.cx(-18.4,45.2); A.tr([(-20,45.2),(-23.5,42.6)],1); A.cx(12.4,45.2); A.tr([(14,45.2),(18.5,40.6)],1); A.cx(26.2,37)
A.tr([(21.5,40.6),(30,38),(30,27)],1); A.cy(30,25); A.tr([(30,23),(25,23.2)],1); A.cx(-5.4,23.2); A.tr([(-7,23.2),(-12.5,17.6)],1)
A.tr([(-15.5,17.6),(-17,14),(-17,6)],1); A.cx(-14.4,6); A.tr([(-12,6),(26,6),(29.4,2),(29.4,-48),(23,-56)],Wl); A.cx(-14.4,10.4)
A.tr([(12,-56),(12,-44),(17,-39)],1); A.tr([(21.5,-38.4),(26,-34),(24,-18.8)],1); A.cx(19.4,-18.8)
A.cx(-11.4,-18.8); A.tr([(-13,-18.8),(-15.5,-21.4)],1)
A.tr([(-18,-26.6),(-18,-32)],1); A.cy(-18,-34); A.tr([(-18,-36),(-10,-42)],1); A.cx(-8.4,-42); A.tr([(-6.8,-42),(-5,-44),(-5,-56)],1); A.cx(-1,-38); A.cx(-9,-34.4)
A.tr([(-15,-56),(-15,-51),(-26.5,-42),(-26.5,-6)],Wl); A.cy(-26.5,-4); A.tr([(-26.5,-2),(-26.5,2)],1); A.cy(-26.5,4); A.tr([(-26.5,6),(-23.4,12),(-23.4,37.4)],1); A.cx(-22,-8); A.tr([(-20.4,-8),(-18,-12),(-18,-21.4)],1)
A.add('terminal','terminal.part',[(22,57)]); A.add('regulator','regulator.part',[(-14,50)]); A.add('capacitor','capacitor.part',[(4,56)])
A.add('sot','sot23.part',[(0,-3),(8,-3),(16,-3),(24,-3)])
for x in(18.5,22,25.5): A.T.append(f'circle(d: 2.8 mm, center: [{x} mm, 57 mm]) - circle(d: 1.4 mm, center: [{x} mm, 57 mm])')
for x in(-16.54,-14,-11.46): A.pad(x,52,1.6,1.6)
A.pad(4,56,3,9.6); A.tr([(17,55),(9,56)],1.6); A.tr([(-10,54),(-1,56)],1.6)
for x in(0,8,16,24): A.cx(x,-7.4)
for y in(-40,-24,-8,12,44): A.vias+=[(33.8,y)]
for x in(-20,-10,3.5,17.5,28.4): A.vias.append((x,-63.4))
for x in range(-8,24,8): A.vias.append((x,1.6))
SILK=[("TX IF",-25,-52.6,1.3),("116 MHz",-14,-54.4,1.1),("RX IF",-4.6,-52.6,1.3),("RX IN",12,-53.6,1.3),("TX OUT",22.6,-53.6,1.3),("TRANSMIT",6,29.4,1.6),("RECEIVE",4,-36.6,1.6),("SIGNAL BOARD",6,-47.6,2),("12V GND PTT",22,51.4,1.2)]
A.write('signal_board.part','Signal board',72,130,'    outline = slab + circle(d: 1 mm)',SM,SILK,'The milliwatt board: mixers, filters, preamp, driver and oscillator splitter.',[(18.5,57),(22,57),(25.5,57)])
# ---- power board: the earlier placement, on a slab 7 mm longer, with cable pads in place of edge connectors
b=src[src.index('B=Board()'):src.index("L=['  // Heatsink on the bench")]
b=b.replace('B=Board(); sma(B,[-14,14],-50)','B=Board(); land(B,-14,-52); land(B,14,-52)').replace("B.add('antenna','n_connector.part',[(37,-50)]); ",'').replace("[(1,-45)],'[-1, 0, 0]')","[(1,-45)])")
b=b.replace("B.pad(37,-46.6,2,6); B.tr([(37,-45.2),(37,-43)],3)","B.pad(37,-49.5,5,6); B.pad(32,-49.5,2.6,7); B.pad(42,-49.5,2.6,7); B.tr([(37,-47),(37,-43)],3)")
b=b.replace('Power board\',100,100,','Power board\',100,107,').replace('[(-46,-44),(-46,8),(46.6,20),(47.2,-24)]','PM').replace('for x in(-46,-22,-8,8.6,20,27,47): B.vias.append((x,-48))','for x in(-36,-24,-4,4,24,28): B.vias.append((x,-55))')
b=b.replace('("ANTENNA",22.6,-47.4,1.3)','("ANTENNA",37,-55.4,1.3)').replace('("RX",18.6,-44,1.3)','("RX",20.4,-48,1.3)').replace('("DRIVE IN",-7,-41,1.3)','("DRIVE",-14,-47.6,1.1)').replace('    module_gap','    module_gap').replace('B.write(','PB_write(')
def PB_write(*a):
  B.write(*a); t=rd('power_board.part'); assert 'slab = rect(100 mm, 107 mm, corner: 1.5 mm)' in t
  open(P+'power_board.part.txt','w').write(t.replace('slab = rect(100 mm, 107 mm, corner: 1.5 mm)','slab = rect(100 mm, 107 mm, center: [0, -3.5 mm], corner: 1.5 mm)'))
exec(b)
# ---- assembly
L=[]; fits=[]
def use(n,f,joints,k=1,opt='',c=None):
  if c: L.append('  // '+c)
  o=([f'copies: {k}'] if k>1 else [])+([opt] if opt else [])
  L.append(f'  use {n} = part("{f}.part"'+''.join(', '+q for q in o)+')')
  for i,(a,fr) in enumerate(joints):
    j=f'{n}_on' if len(joints)==1 else f'{n}_{i+1}_on'
    L.append(f'  joint {j} = fixed({a}, {n}'+(f'[{i}]' if k>1 and len(joints)>1 else '')+f'.{fr}, same_way: true)')
L+=[f'  // The box stands on its feet. The heatsink is its lid, {H+5.5:g} mm up.',f'  frame bench = place(origin: [0, 0, {H+5.5:g} mm], z: [0, 0, 1], x: [1, 0, 0])']
use('heatsink','heatsink',[('bench','foot')])
use('fan','fan',[('heatsink.fan_home','home')],c='The fan blows down into the fins.')
L+=['  use fan_rotor = part("fan_rotor.part")','  joint fan_spin = revolute(fan.spindle, fan_rotor.spindle, same_way: true)']
use('guard','guard',[('fan.guard_home','home')])
use('fan_screws','fan_screw',[(f'guard.screw_{i}','seat') for i in(1,2,3,4)],4)
use('spreader','spreader',[('heatsink.spreader_home','home')],c='The module bolts through a copper plate to bare metal.')
use('power_module','module',[('spreader.module_seat','seat')])
use('sensor','sensor',[('heatsink.sensor_seat','seat')])
use('clamp_screws','screw',[('power_module.screw_left','seat'),('power_module.screw_right','seat')],2,'length: 12 mm')
use('sensor_screw','screw',[('sensor.screw_seat','seat')],1,'length: 6 mm')
use('insulator','insulator',[('heatsink.sheet_home','home')],c='Power board on spacers, over an insulating sheet.')
use('power_spacers','spacer',[('heatsink.power_seats','foot')],5)
use('power_board','power_board',[('heatsink.power_home','home')])
use('power_screws','screw',[('power_board.screw_seats','seat')],5,'length: 12 mm')
use('signal_spacers','spacer',[('heatsink.signal_seats','foot')],4,c='Signal board, and the wall between the two.')
use('signal_board','signal_board',[('heatsink.signal_home','home')])
use('signal_screws','screw',[('signal_board.screw_seats','seat')],4,'length: 12 mm')
use('shield','shield',[('heatsink.shield_home','home')])
use('shield_screws','screw',[('shield.screw_seats','seat')],3,'length: 6 mm')
for q in('front','rear'):
  use(q+'_panel',q+'_panel',[('heatsink.foot','home')])
  use(q+'_screws','screw',[(f'{q}_panel.lip_{i}','seat') for i in(1,2,3)],3,'length: 6 mm')
  use(q+'_nuts','press_nut',[(f'{q}_panel.nut_{i}','seat') for i in(1,2,3,4)],4)
use('power_switch','power_switch',[('front_panel.power_switch','seat')],c='On the panels.')
use('switch_nut','switch_nut',[('front_panel.power_switch','seat')])
use('light_tx','light_red',[('front_panel.light_tx','seat')])
use('light_on','light',[('front_panel.light_on','seat')])
for i,n in enumerate(('jack_tx_if','jack_lo','jack_rx_if')): use(n,'sma_jack',[(f'rear_panel.jack_{i+1}','seat')])
use('jack_ptt','phono_jack',[('rear_panel.jack_4','seat')])
use('sma_nuts','sma_nut',[(f'rear_panel.jack_{i}','seat') for i in(1,2,3)],3)
use('ptt_nut','phono_nut',[('rear_panel.ptt_back','seat')])
use('jack_antenna','n_jack',[('rear_panel.antenna','seat')])
use('antenna_screws','screw',[(f'jack_antenna.screw_{i}','seat') for i in(1,2,3,4)],4,'length: 8 mm')
use('jack_supply','dc_jack',[('rear_panel.supply','seat')])
use('supply_screws','screw',[(f'jack_supply.screw_{i}','seat') for i in(1,2)],2,'length: 8 mm')
use('panel_nuts','small_nut',[(f'rear_panel.back_{i}','seat') for i in range(1,7)],6)
L.append('  // Cables inside the box.')
for n in CB: use(n,n,[('heatsink.foot','home')])
for bd,pre,nm in((A,'s','signal_board'),(B,'p','power_board')):
  L.append('  // Parts on the '+nm.replace('_',' ')+'.')
  for n,(f,l,xd,o) in bd.comp.items(): use(f'{pre}_{n}',f[:-5],[(f'{nm}.{n}_{i+1}_at','seat') for i in range(len(l))],len(l),o)
L+=['  // The cover drops straight off once its eight screws are out.','  use cover = part("cover.part")','  joint cover_drop = prismatic(heatsink.below, cover.home, limit: 0..150 mm, same_way: true)']
use('cover_screws','screw',[(f'cover.screw_{i}','seat') for i in range(1,9)],8,'length: 6 mm')
use('feet','rubber_foot',[(f'cover.foot_{i}','seat') for i in(1,2,3,4)],4)
L+=['  pose closed = [cover_drop: 0 mm]','  pose cover_off = [cover_drop: 150 mm]']
for i,(a,b_) in enumerate([('fan_screws','heatsink'),('clamp_screws','heatsink'),('sensor_screw','heatsink'),('power_screws','heatsink'),('signal_screws','heatsink'),('shield_screws','heatsink'),('front_screws','heatsink'),('rear_screws','heatsink'),('cover_screws','front_nuts'),('cover_screws','rear_nuts'),('antenna_screws','panel_nuts'),('supply_screws','panel_nuts')]): L.append(f'  fit t{i+1} = threaded({a}, {b_})')
L+=['  fit t20 = pressed(front_nuts, front_panel)','  fit t21 = pressed(rear_nuts, rear_panel)','  check no_collisions(sweep: [])']
w('main.asm','assembly "2 m transverter, 50 W" {\n'+'\n'.join(L)+'\n}')
# nuts behind the rear panel
t=rd('rear_panel.part'); pos=[(64-a,-30+b) for a,b in[(-9.1,-9.1),(9.1,-9.1),(-9.1,9.1),(9.1,9.1)]]+[(27.5,ZC),(0.5,ZC)]
t=t.rstrip()[:-1]+''.join(f'  frame back_{i+1} = place(origin: [{x:g} mm, 80.5 mm, {z:g} mm], z: [0, -1, 0])\n' for i,(x,z) in enumerate(pos))+f'  frame ptt_back = place(origin: [-23 mm, 80.5 mm, {ZC} mm], z: [0, -1, 0])\n}}\n'; open(P+'rear_panel.part.txt','w').write(t)
w('small_nut.part','''part "M3 nut" {
  material "304 stainless"
  color "#d5d8da"
  bought
  designation "ISO 4032 M3"
  sketch hex_plan on xy { hex = ngon(6, across: 5.5 mm) }
  hex = extrude(hex_plan, 2.4 mm)
  tap = hole(hex.top, at: [0, 0], thread: "M3")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
t=rd('light.part'); open(P+'light_red.part.txt','w').write(t.replace('"Panel light"','"Transmit light"').replace('green LED','red LED').replace('#38c172','#e5383b')); open(P+'light.part.txt','w').write(t.replace('"Panel light"','"Power light"'))
json.dump({"title":"Compact box, fan on top","reason":"A shack box of 190 x 165 x 114 mm, with controls in front and all cables at the rear."},open(P+'change.json','w'))
json.dump({"views":[{"name":"Outside, front","look":"home"},{"name":"Outside, rear","look":"back"},{"name":"Underside, see-through","look":"bottom","ghost":True}]},open(P+'saved-views.json','w'))
d=json.load(open(P+'design.json')); d['title']='2 m transverter, 50 W'; d['couldInjure']=True; d['risks']=['injury']
d['suggest']=[{"title":"Try it","about":"Key up and watch the signal path and fan"},{"title":"Build it","about":"Hang both boards under the lid, then close the box"},{"title":"Check heat","about":"Estimate the heatsink at 50 W"},{"title":"Trace signals","about":"Follow transmit and receive"}]
json.dump(d,open(P+'design.json','w'))
print(len(L),'lines',len(A.chX+A.chY),len(B.chX+B.chY))
