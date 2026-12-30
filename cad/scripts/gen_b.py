import json,re,os
P='/home/claude/cad-11ae-b/project/'
def w(n,s): open(P+n+'.txt','w').write('partdown 3\n'+s.strip()+'\n')
def pts(l): return '['+', '.join('['+', '.join(f'{v:g} mm' if v else '0' for v in p)+']' for p in l)+']'
seat='  // Where it sits on the board.\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
for f in('base','board','shield','spacer','regulator','module','coil_output','screw_clamp','screw_board','diode'):
  try: os.remove(P+f+'.part.txt')
  except FileNotFoundError: pass
w('heatsink.part','''part "Finned heatsink" {
  material "6063-T5" (density: 2700 kg/m3)
  color "#c3c7cb"
  made by "extrude" then machine
  or made by machine, material "6061-T6"
  param long = 120 mm in 110..200 mm "Length"
  param fin = 52 mm in 30..60 mm "Fin height"
  param plate_t = 8 mm in 6..12 mm "Top plate thickness"
  let deck = fin + plate_t
  // The plate that the amplifier module bolts to.
  sketch plate_plan on xy(fin) { outline = rect(long, 100 mm) }
  plate = extrude(plate_plan, plate_t)
  // Fins run lengthwise, so the fan pulls air straight through.
  // why: 14 fins of 52 x 120 mm with the fan come out near 0.5 K/W by hand, against a target of 0.65.
  sketch fin_plan on yz { fins = repeat(rect(2 mm, fin + 1 mm, center: [0, fin / 2 + 0.5 mm]), at: row(from: [-48.75 mm, 0], to: [48.75 mm, 0], count: 14)) }
  fins = extrude(fin_plan, long, both: true)
  // Shallow step under the power board.
  // why: it lets the module's leads, 3.1 mm above its base, lie flat on the board with 3 mm of air under the solder joints.
  sketch step_plan on plate.top { step = rect(102 mm, 80 mm, center: [3.5 mm, -16.6 mm]) }
  step = cut(step_plan, depth: 1.5 mm)
  // Tapped holes for the power board.
  board_taps = hole(step.floor, at: %s, thread: "M3", depth: 6 mm)
  // Tapped holes that clamp the amplifier module.
  module_taps = hole(plate.top, at: [[-29 mm, 36 mm], [31 mm, 36 mm]], thread: "M3", depth: 7 mm)
  // Tapped hole for the temperature sensor, close to the module.
  sensor_tap = hole(plate.top, at: [-41 mm, 33 mm], thread: "M3", depth: 7.5 mm)
  // Tapped holes for the tray and the fan hood.
  tray_taps = hole(plate.top, at: [[-long / 2 + 5 mm, -38 mm], [-long / 2 + 5 mm, 0], [-long / 2 + 5 mm, 38 mm]], thread: "M3", depth: 6 mm)
  hood_taps = hole(plate.top, at: [[long / 2 - 3 mm, -20 mm], [long / 2 - 3 mm, 20 mm]], thread: "M3", depth: 6 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame spacer_seats = axis(board_taps, at: step.floor)
  // The power board rests on 3 mm spacers in the step.
  frame board_home = place(origin: [4 mm, 0, deck + 1.5 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame module_seat = place(origin: [1 mm, 36 mm, deck], z: [0, 0, 1], x: [1, 0, 0])
  frame sensor_seat = place(origin: [-41 mm, 33 mm, deck], z: [0, 0, 1], x: [1, 0, 0])
  frame tray_home = place(origin: [-long / 2, 0, deck], z: [0, 0, 1], x: [1, 0, 0])
  frame hood_home = place(origin: [long / 2, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}'''%pts([(-42,-44),(-42,8),(50.6,20),(51.2,-24)]))
w('tray.part','''part "Signal board tray" {
  material "304 stainless"
  color "#b9bec4"
  made by laser then bend
  or made by shear then drill then bend
  param t = 1.5 mm in 1..2 mm "Sheet thickness"
  param wall_h = 28 mm in 15..40 mm "Shield wall height"
  // One bent sheet: a leg at the left, the deck, and a wall between the boards.
  // why: stainless carries little heat, so the filters stay cooler than on aluminum.
  sketch sheet_plan on xy { sheet = rect(115 mm, 96 mm, center: [-45.5 mm, 0]) }
  sheet = extrude(sheet_plan, t)
  leg = flange(sheet.left, 60 mm + t, angle: -90 deg, flush: true)
  shield = flange(sheet.right, wall_h, flush: true)
  // Screws into the heatsink.
  laps = hole(sheet.top, at: [[5 mm, -38 mm], [5 mm, 0], [5 mm, 38 mm]], d: 3.4 mm)
  // Holes for the signal board's standoffs.
  posts = hole(sheet.top, at: %s, d: 3.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame lap_seats = axis(laps, at: sheet.top)
  frame post_seats = axis(posts, at: sheet.top)
  frame post_under = axis(posts, at: sheet.bottom)
  frame board_home = place(origin: [-52 mm, 0, t + 6 mm], z: [0, 0, 1], x: [1, 0, 0])
}'''%pts([(-96.5,41.5),(-7.5,41.5),(-80.5,-39),(-23.5,-39)]))
w('standoff.part','''part "Threaded standoff" {
  material "360 brass"
  color "#d8b45a"
  bought
  designation "Hex standoff, M3 x 6 mm, female-female"
  sketch hex_plan on xy { hex = ngon(6, across: 5.5 mm) }
  hex = extrude(hex_plan, 6 mm)
  tap = hole(hex.top, at: [0, 0], thread: "M3")
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w('spacer.part','''part "Board spacer" {
  material "360 brass"
  color "#d8b45a"
  bought
  designation "Round spacer, 3.2 mm bore x 6 mm OD x 3 mm"
  param tall = 3 mm in 2..6 mm "Height"
  // Holds the solder side clear of the metal.
  sketch ring_plan on xy { ring = circle(d: 6 mm) - circle(d: 3.2 mm) }
  ring = extrude(ring_plan, tall)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w('screw.part','''part "M3 pan screw" {
  material "304 stainless"
  color "#d5d8da"
  bought
  designation "ISO 7045 M3 x {length:mm}"
  param length = 8 mm in 4..12 mm "Length"
  sketch head_plan on xy { disc = circle(d: 5.6 mm) }
  head = extrude(head_plan, 2.2 mm)
  crown = fillet(edges(head.top, head.sides), 1 mm)
  sketch shank_plan on head.bottom { rod = circle(d: 3 mm) }
  shank = extrude(shank_plan, length)
  // Cross recess for the driver.
  sketch cross_plan on head.top { cross = rect(3 mm, 0.7 mm) + rect(0.7 mm, 3 mm) }
  cross = cut(cross_plan, depth: 1.2 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
F4='[[-25 mm, 5 mm], [25 mm, 5 mm], [-25 mm, 55 mm], [25 mm, 55 mm]]'
w('hood.part',f'''part "Fan hood" {{
  material "ABS"
  color "#3c424a"
  made by print(walls: 4, infill: 30)
  or made by laser then bend, material "5052-H32"
  param deep = 12 mm in 8..25 mm "Depth"
  // A shallow box that gathers air from all the fins into the fan.
  sketch box_plan on yz {{ box = rect(100 mm, 61.5 mm, center: [0, 30.75 mm]) - rect(97 mm, 58.5 mm, center: [0, 30.75 mm]) }}
  box = extrude(box_plan, deep)
  sketch face_plan on yz(deep - 1.5 mm) {{
    round_hole = circle(d: 57 mm, center: [0, 30 mm])
    screws = repeat(circle(d: 4.4 mm), at: {F4})
    face = rect(99 mm, 60.5 mm, center: [0, 30.75 mm]) - round_hole - screws
  }}
  face = extrude(face_plan, 1.5 mm)
  // Tongue that screws onto the heatsink.
  sketch tongue_plan on xy(60 mm) {{ tongue = rect(6 mm, 60 mm, center: [-2.5 mm, 0]) }}
  tongue = extrude(tongue_plan, 1.5 mm)
  laps = hole(tongue.top, at: [[-3 mm, -20 mm], [-3 mm, 20 mm]], d: 3.4 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(face.end, at: [0, 0])
  frame lap_seats = axis(laps, at: tongue.top)
  frame fan_home = place(origin: [deep, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame nut_1 = place(origin: [deep - 1.5 mm, -25 mm, 5 mm], z: [-1, 0, 0])
  frame nut_2 = place(origin: [deep - 1.5 mm, 25 mm, 5 mm], z: [-1, 0, 0])
  frame nut_3 = place(origin: [deep - 1.5 mm, -25 mm, 55 mm], z: [-1, 0, 0])
  frame nut_4 = place(origin: [deep - 1.5 mm, 25 mm, 55 mm], z: [-1, 0, 0])
}}''')
w('fan.part',f'''part "60 mm fan, 12 V" {{
  material "PBT" (density: 700 kg/m3)
  color "#2c2f34"
  bought
  designation "60 x 60 x 25 mm, 12 V, 2-wire, about 20 CFM"
  sketch frame_plan on yz {{
    corners = repeat(circle(d: 4.4 mm), at: {F4})
    ring = rect(60 mm, 60 mm, center: [0, 30 mm], corner: 3 mm) - circle(d: 57 mm, center: [0, 30 mm]) - corners
  }}
  ring = extrude(frame_plan, 25 mm)
  // Motor mount, held by three struts at the outlet side.
  sketch strut_plan on yz(22 mm) {{ struts = move(spin(rect(3 mm, 29 mm, center: [0, 14.5 mm]), count: 3), by: [0, 30 mm]) + circle(d: 25 mm, center: [0, 30 mm]) }}
  struts = extrude(strut_plan, 2.5 mm)
  frame spindle = place(origin: [0, 0, 30 mm], z: [1, 0, 0], x: [0, 1, 0])
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame guard_home = place(origin: [25 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}''')
w('guard.part',f'''part "Finger guard" {{
  material "Chromed steel" (density: 7850 kg/m3)
  color "#d9dcdf"
  bought
  designation "60 mm wire finger guard, 50 mm hole spacing"
  // Rings close enough together to keep fingers out of the blades.
  sketch wire_plan on yz {{
    rings = move((circle(d: 56 mm) - circle(d: 53 mm)) + (circle(d: 44 mm) - circle(d: 41 mm)) + (circle(d: 32 mm) - circle(d: 29 mm)) + (circle(d: 20 mm) - circle(d: 17 mm)), by: [0, 30 mm])
    arms = stroke([[-25 mm, 5 mm], [25 mm, 55 mm]], width: 1.6 mm) + stroke([[-25 mm, 55 mm], [25 mm, 5 mm]], width: 1.6 mm)
    eyes = repeat(circle(d: 7.5 mm), at: {F4})
    bores = repeat(circle(d: 4.4 mm), at: {F4})
    guard = rings + arms + eyes - bores
  }}
  guard = extrude(wire_plan, 1.6 mm)
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_1 = place(origin: [1.6 mm, -25 mm, 5 mm], z: [1, 0, 0])
  frame screw_2 = place(origin: [1.6 mm, 25 mm, 5 mm], z: [1, 0, 0])
  frame screw_3 = place(origin: [1.6 mm, -25 mm, 55 mm], z: [1, 0, 0])
  frame screw_4 = place(origin: [1.6 mm, 25 mm, 55 mm], z: [1, 0, 0])
}}''')
w('fan_screw.part','''part "Fan screw M4 x 35" {
  material "304 stainless"
  color "#d5d8da"
  bought
  designation "ISO 7045 M4 x 35"
  sketch head_plan on xy { disc = circle(d: 8 mm) }
  head = extrude(head_plan, 2.6 mm)
  crown = fillet(edges(head.top, head.sides), 1.2 mm)
  sketch cross_plan on head.top { cross = rect(4 mm, 0.9 mm) + rect(0.9 mm, 4 mm) }
  cross = cut(cross_plan, depth: 1.4 mm)
  sketch shank_plan on head.bottom { rod = circle(d: 4 mm) }
  shank = extrude(shank_plan, 35 mm)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w('nut.part','''part "M4 lock nut" {
  material "304 stainless"
  color "#d5d8da"
  bought
  designation "ISO 10511 M4"
  sketch hex_plan on xy { hex = ngon(6, across: 7 mm) }
  hex = extrude(hex_plan, 4 mm)
  tap = hole(hex.top, at: [0, 0], thread: "M4")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w('module.part','''part "RA80H1415M1 power module" {
  material "Copper and epoxy" (density: 3600 kg/m3)
  color "#c9a27a"
  bought
  designation "Mitsubishi RA80H1415M1"
  // Sizes from the maker's outline drawing. The origin is midway between the two slots.
  sketch fin_plan on xy {
    plate = rect(67 mm, 18 mm)
    slots = repeat(circle(d: 4 mm), at: [[-30 mm, 0], [30 mm, 0]]) + rect(5 mm, 4 mm, center: [-32.5 mm, 0]) + rect(5 mm, 4 mm, center: [32.5 mm, 0])
    fin = plate - slots
  }
  fin = extrude(fin_plan, 2.6 mm)
  // Metal lid; its lead edge is 10.7 mm in front of the slots.
  sketch lid_plan on fin.top { lid = rect(49.8 mm, 19.4 mm, center: [0, -1 mm], corner: 0.8 mm) }
  lid = extrude(lid_plan, 7.3 mm)
  color lid "#d3d7da"
  sketch mark_plan on lid.top {
    maker = text("RA80H1415M1", height: 3.2 mm, font: bold, at: [0, 0.4 mm], align: center)
    band = text("144-148 MHz  80 W", height: 2 mm, font: bold, at: [0, -4.6 mm], align: center)
  }
  mark = extrude(mark_plan, 0.05 mm)
  color mark "#2c2f34"
  // Leads 3.1 mm above the base, lying on the board.
  // rough: they come 15 mm long and are shown trimmed to 7 mm.
  sketch lead_plan on yz(-21.3 mm) { lead = stroke([[-9 mm, 3.2 mm], [-11.2 mm, 3.2 mm], [-12.4 mm, 3.35 mm], [-17.7 mm, 3.35 mm]], width: 0.25 mm) }
  lead = extrude(lead_plan, 0.6 mm)
  leads = repeat(lead, at: [[-21 mm, 0, 0], [-16.5 mm, 0, 0], [10.5 mm, 0, 0], [22.5 mm, 0, 0]])
  color lead + leads "#dfe2e4"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_left = place(origin: [-30 mm, 0, 2.6 mm], z: [0, 0, 1])
  frame screw_right = place(origin: [30 mm, 0, 2.6 mm], z: [0, 0, 1])
}''')
w('sensor.part','''part "Heatsink temperature sensor" {
  material "Tinned copper" (density: 8500 kg/m3)
  color "#d2d5d8"
  bought
  designation "10k NTC, B3950, in an M3 ring lug"
  // Ring under the screw.
  sketch lug_plan on xy { lug = circle(d: 7 mm) + rect(3.4 mm, 8 mm, center: [0, 5 mm]) - circle(d: 3.3 mm) }
  lug = extrude(lug_plan, 0.8 mm)
  // Barrel that holds the bead.
  sketch bead_plan on xz(-6 mm) { bead = circle(d: 3.8 mm, center: [0, 1.95 mm]) }
  bead = extrude(bead_plan, 5.5 mm, down: true)
  color bead "#b5322b"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame screw_seat = place(origin: [0, 0, 0.8 mm], z: [0, 0, 1])
}''')
w('coil_output.part','''part "Output coil, 68 nH" {
  material "Enamelled copper" (density: 8900 kg/m3)
  color "#c0662c"
  made by "hand winding"
  designation "4 turns 1.2 mm wire, 6 mm inside, 9 mm long"
  param inside = 6 mm in 5..7 mm "Inside diameter"
  param long = 9 mm in 7..12 mm "Length"
  let wire = 1.2 mm
  let rise = inside / 2 + wire * 1.5 + 0.1 mm
  // Air-wound turns; stretch them to tune.
  winding = tube(along: helix(d: inside + wire, pitch: (long - wire) / 4, turns: 4, about: place(origin: [0, -(long - wire) / 2, rise], z: [0, 1, 0], x: [0, 0, -1])), d: wire)
  sketch leg_plan on xy(0.1 mm) { legs = repeat(circle(d: wire), at: [[0, -(long - wire) / 2 - 0.1 mm], [0, (long - wire) / 2 + 0.1 mm]]) }
  legs = extrude(leg_plan, wire)
  // Feet lie on the pads.
  sketch foot_plan on xy(0.1 mm) { feet = slot(from: [0, (long - wire) / 2], to: [0, (long - wire) / 2 + 1.2 mm], width: wire) + slot(from: [0, -(long - wire) / 2], to: [0, -(long - wire) / 2 - 1.2 mm], width: wire) }
  feet = extrude(foot_plan, wire)
'''+seat+'}')
def boxpart(n,t,mat,dens,col,des,a,b,h,z=0.1,extra='',rough=True):
  w(n,f'''part "{t}" {{
  material "{mat}" (density: {dens} kg/m3)
  color "{col}"
  bought
  designation "{des}"
'''+('  // rough: typical body size; check the chosen part\'s drawing.\n' if rough else '')+f'''  sketch body_plan on xy({z} mm) {{ body = rect({a} mm, {b} mm, corner: 0.4 mm) }}
  body = extrude(body_plan, {h} mm)
'''+extra+seat+'}')
def mark(face,lines,col='#22262b',turn=None):
  t='\n    '.join(f'm{i} = '+(f'turn(text("{a}", height: {h} mm, font: bold, at: [{x} mm, {y} mm], align: center), {turn} deg)' if turn else f'text("{a}", height: {h} mm, font: bold, at: [{x} mm, {y} mm], align: center)') for i,(a,x,y,h) in enumerate(lines))
  return f'  sketch mark_plan on {face} {{\n    {t}\n  }}\n  mark = extrude(mark_plan, 0.05 mm)\n  color mark "{col}"\n'
boxpart('antenna_relay.part','Antenna relay','Plastic and copper',2000,'#e9b83a','Omron G2RL-2 DC12, 12 V two-pole',12.7,29,15.7,0.3,mark('body.top',[("G2RL-2",0,1.6,2.6),("12 V DC",0,-3.4,2)],'#22262b',90))
boxpart('signal_ic.part','LM2901 comparator','Epoxy',1900,'#2e3136','LM2901, SOIC-14',3.9,8.7,1.45,0.2,'''  // Gull-wing leads.
  sketch lead_plan on xy(0.1 mm) { leads = repeat(rect(6 mm, 0.42 mm), at: row(from: [0, -3.81 mm], to: [0, 3.81 mm], count: 7)) }
  leads = extrude(lead_plan, 0.25 mm)
  color leads "#d2d5d8"
'''+mark('body.top',[("LM2901",0,-0.5,1.1)],'#e9ebe6',90),False)
boxpart('sot23.part','Small transistor or diode','Epoxy',1900,'#2e3136','SOT-23, type as in the parts list',2.9,1.3,1,0.15,'''  sketch lead_plan on xy(0.1 mm) { leads = rect(0.42 mm, 1.6 mm, center: [-0.95 mm, -0.6 mm]) + rect(0.42 mm, 1.6 mm, center: [0.95 mm, -0.6 mm]) + rect(0.42 mm, 1.6 mm, center: [0, 0.6 mm]) }
  leads = extrude(lead_plan, 0.2 mm)
  color leads "#d2d5d8"
''',False)
w('tab_pack.part','''part "Tab package" {
  material "Copper and epoxy" (density: 3500 kg/m3)
  color "#2e3136"
  bought
  designation "D2PAK reverse-protection MOSFET or DPAK 5 V regulator, as in the schematic"
  param wide = 10 mm in 6..11 mm "Body width"
  let k = wide / 10 mm
  sketch body_plan on xy(0.2 mm) { body = rect(wide, k * 8.8 mm) }
  body = extrude(body_plan, k * 4.3 mm)
  // Solder tab and leads.
  sketch tab_plan on xy(0.1 mm) { tab = rect(wide * 0.94, k * 3 mm, center: [0, k * 5.4 mm]) + rect(k * 1 mm, k * 5 mm, center: [k * -2.54 mm, k * -6.2 mm]) + rect(k * 1 mm, k * 5 mm, center: [k * 2.54 mm, k * -6.2 mm]) }
  tab = extrude(tab_plan, 1 mm)
  color tab "#d2d5d8"
'''+seat+'}')
w('big_cap.part','''part "470 uF supply capacitor" {
  material "Aluminum can" (density: 1700 kg/m3)
  color "#2b3a55"
  bought
  designation "470 uF 25 V radial, 10 x 16 mm"
  sketch can_plan on xy(0.1 mm) { can = circle(d: 10 mm) }
  can = extrude(can_plan, 16 mm)
  rim = fillet(edges(can.top, can.sides), 0.8 mm)
  sketch vent_plan on can.top { vent = rect(6 mm, 0.4 mm) + rect(0.4 mm, 6 mm) }
  vent = cut(vent_plan, depth: 0.2 mm)
  color can.top "#d2d5d8"
'''+seat+'}')
w('fuse.part','''part "15 A blade fuse" {
  material "Plastic" (density: 1300 kg/m3)
  color "#30343a"
  bought
  designation "ATO 15 A fuse in a board-mount holder"
  // rough: typical holder; check the chosen part's drawing.
  sketch holder_plan on xy(0.1 mm) { holder = rect(21 mm, 7.6 mm, corner: 0.6 mm) }
  holder = extrude(holder_plan, 9 mm)
  // The fuse body, blue for 15 A.
  sketch blade_plan on holder.top { blade = rect(19 mm, 4.6 mm, corner: 0.8 mm) }
  blade = extrude(blade_plan, 8 mm)
  color blade "#2d7fc4"
  sketch mark_plan on blade.top { amps = text("15", height: 3 mm, font: bold, at: [0, -1.5 mm], align: center) }
  mark = extrude(mark_plan, 0.05 mm)
  color mark "#f4f4ef"
'''+seat+'}')
w('power_terminal.part','''part "15 A supply terminal" {
  material "PA66" (density: 1300 kg/m3)
  color "#2e7d4f"
  bought
  designation "2-way screw terminal, 7.62 mm pitch, 20 A or more"
  // rough: typical body; check the chosen part's drawing.
  sketch body_plan on xy(0.1 mm) { body = rect(15.6 mm, 11 mm) }
  body = extrude(body_plan, 14 mm)
  ledge = chamfer(edges(body.top, body.front), 3 mm)
  // Wire entries face the front edge.
  sketch entry_plan on body.front { entries = repeat(rect(4.6 mm, 5 mm, center: [0, 4.6 mm]), at: [[-3.81 mm, 0], [3.81 mm, 0]]) }
  entries = cut(entry_plan, depth: 6 mm)
  wells = hole(body.top, at: [[-3.81 mm, 0.8 mm], [3.81 mm, 0.8 mm]], d: 4.4 mm, depth: 2 mm)
  color wells.floor "#cfd3d6"
'''+seat+'}')
boxpart('header.part','2-pin locking header','PA66',1300,'#f1f1ec','2.54 mm locking header, 2-way',5.1,6.4,3.2,0.1,'''  sketch latch_plan on xy(0.1 mm) { latch = rect(5.1 mm, 1 mm, center: [0, 2.7 mm]) }
  latch = extrude(latch_plan, 9 mm)
  sketch pin_plan on xy(0.1 mm) { pins = repeat(rect(0.64 mm, 0.64 mm), at: [[-1.27 mm, 0], [1.27 mm, 0]]) }
  pins = extrude(pin_plan, 11 mm)
  color pins "#dcb13c"
''')
w('power_resistor.part','''part "Fan speed resistor, 47 ohm" {
  material "Ceramic" (density: 2400 kg/m3)
  color "#8fb7c9"
  bought
  designation "47 ohm 2 W axial"
  let lift = 2.4 mm
  sketch rod_plan on yz { rod = circle(d: 3.6 mm, center: [0, lift]) }
  rod = extrude(rod_plan, 10 mm, both: true)
  leads = tube(along: [[-7.6 mm, 0, 0.1 mm], [-7.6 mm, 0, lift], [7.6 mm, 0, lift], [7.6 mm, 0, 0.1 mm]], d: 0.8 mm, bend: 1 mm)
  color leads "#d2d5d8"
'''+seat+'}')
w('regulator.part','''part "L7805 regulator with heatsink" {
  material "Aluminum and epoxy" (density: 2700 kg/m3)
  color "#8e959c"
  bought
  designation "L7805CV, TO-220, with a clip-on heatsink of about 20 K/W"
  // rough: typical clip-on sink; the regulator stands upright on the board.
  sketch sink_plan on xy(3 mm) { sink = rect(20 mm, 1.6 mm, center: [0, 5.2 mm]) + repeat(rect(1.4 mm, 8 mm, center: [0, 8.8 mm]), at: [[-9.3 mm, 0], [-4.7 mm, 0], [4.7 mm, 0], [9.3 mm, 0]]) }
  sink = extrude(sink_plan, 20 mm)
  sketch body_plan on xy(4 mm) { body = rect(10 mm, 4.5 mm, center: [0, 2.3 mm]) }
  body = extrude(body_plan, 9.2 mm)
  color body "#2e3136"
  sketch tab_plan on xy(13.2 mm) { tab = rect(10 mm, 1.3 mm, center: [0, 3.85 mm]) }
  tab = extrude(tab_plan, 6 mm)
  color tab "#d2d5d8"
  sketch leg_plan on xy(0.1 mm) { legs = repeat(rect(0.9 mm, 0.5 mm, center: [0, 2 mm]), at: [[-2.54 mm, 0], [0, 0], [2.54 mm, 0]]) }
  legs = extrude(leg_plan, 4.2 mm)
  color legs "#dfe2e4"
  sketch mark_plan on body.front { name = text("L7805", height: 1.8 mm, font: bold, at: [0, 7.6 mm], align: center) }
  mark = extrude(mark_plan, 0.05 mm)
  color mark "#e9ebe6"
'''+seat+'}')
w('n_connector.part','''part "N antenna connector" {
  material "Nickel-plated brass" (density: 8500 kg/m3)
  color "#cfd2cf"
  bought
  designation "N female, end launch for a 1.6 mm board"
  // rough: typical end-launch body; check the chosen part's drawing.
  sketch flange_plan on xz { flange = rect(16 mm, 16 mm, center: [0, -0.8 mm], corner: 0.6 mm) }
  flange = extrude(flange_plan, 4 mm)
  sketch neck_plan on flange.front { neck = circle(d: 15.7 mm, center: [0, -0.8 mm]) }
  neck = extrude(neck_plan, 17 mm)
  // rough: the 5/8-24 thread is shown as grooves.
  sketch groove_plan on yz { rings = repeat(rect(0.6 mm, 0.8 mm, center: [-9 mm, 7.05 mm]), at: row(from: [0, 0], to: [-10.6 mm, 0], count: 9)) }
  grooves = cut(groove_plan, axis: x, at: -0.8 mm)
  socket = hole(neck.end, at: [0, -0.8 mm], d: 8.6 mm, depth: 16 mm)
  sketch core_plan on socket.floor { ptfe = circle(d: 6 mm, center: [0, -0.8 mm]) - circle(d: 1.7 mm, center: [0, -0.8 mm]) }
  ptfe = extrude(core_plan, 6 mm)
  color ptfe "#f3f1ea"
  // Legs straddle the board; the pin lies on its pad.
  sketch leg_plan on xz { legs = repeat(rect(2.4 mm, 1.2 mm), at: [[-6 mm, 0.7 mm], [6 mm, 0.7 mm], [-6 mm, -2.3 mm], [6 mm, -2.3 mm]]) }
  legs = extrude(leg_plan, 5 mm, down: true)
  sketch pin_plan on xz { pin = rect(1.6 mm, 0.7 mm, center: [0, 0.45 mm]) }
  pin = extrude(pin_plan, 4.5 mm, down: true)
'''+seat+'}')
w('fan_rotor.part','''part "Fan rotor" {
  material "PBT" (density: 1100 kg/m3)
  color "#4a5058"
  bought
  designation ""
  // Comes inside the fan. Drawn about its own shaft, along z.
  sketch hub_plan on xy(3 mm) { hub = circle(d: 25 mm) }
  hub = extrude(hub_plan, 18.7 mm)
  // rough: seven curved blades drawn straight along the shaft, without their twist.
  sketch blade_plan on xy(4 mm) { blade = spin(stroke([[8 mm, 0], [18 mm, 3 mm], [27 mm, 8 mm]], width: 1.6 mm), count: 7) }
  blades = extrude(blade_plan, 15 mm)
  frame spindle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
class Board:
  def __init__(s): s.T=[];s.comp={};s.vias=[];s.chX=[];s.chY=[]
  def tr(s,p,wd): s.T.append(f'stroke({pts(p)}, width: {wd} mm)')
  def pad(s,x,y,a,b): s.T.append(f'rect({a} mm, {b} mm, center: [{x:g} mm, {y:g} mm])')
  def cx(s,x,y): s.chX.append((x,y)); s.pad(x-1.6,y,1.3,1.8); s.pad(x+1.6,y,1.3,1.8)
  def cy(s,x,y): s.chY.append((x,y)); s.pad(x,y-1.6,1.8,1.3); s.pad(x,y+1.6,1.8,1.3)
  def add(s,n,f,l,xd='[1, 0, 0]',opt=''): s.comp[n]=(f,l,xd,opt)
  def write(s,file,title,W,D,cutouts,mounts,silk,what,pins):
    s.add('chip_x','chip.part',s.chX); s.add('chip_y','chip.part',s.chY,'[0, 1, 0]')
    T='\n    '.join(f't{i} = {t}' for i,t in enumerate(s.T))
    S='\n    '.join(f'w{i} = text("{a}", height: {h} mm, font: bold, at: [{x} mm, {y} mm], align: center)' for i,(a,x,y,h) in enumerate(silk))
    fr=''
    for n,(f,l,xd,o) in s.comp.items():
      for i,(x,y) in enumerate(l): fr+=f'  frame {n}_{i+1}_at = place(origin: [{x:g} mm, {y:g} mm, thick], z: [0, 0, 1], x: {xd})\n'
    w(file,f'''part "{title}" {{
  material "FR-4" (density: 1850 kg/m3)
  color "#1f6a45"
  made by "PCB fabrication"
  or made by mill then drill
  param thick = 1.6 mm in 0.8..1.6 mm "Board thickness"
  // {what}
  sketch plan on xy {{
    slab = rect({W} mm, {D} mm, corner: 1.5 mm)
{cutouts}
  }}
  board = extrude(plan, thick)
  // Mounting holes.
  mounts = hole(board.top, at: {pts(mounts)}, d: 3.2 mm)
  // Holes for the small terminal's three pins.
  pins = hole(board.top, at: {pts(pins)}, d: 1.4 mm)
  // Vias tie the top ground to the solid ground plane below.
  vias = hole(board.top, at: {pts(s.vias)}, d: 0.6 mm)
  // rough: pads and lines show placement and signal flow only, drawn thicker than real copper. They aren't a routed layout.
  sketch copper_plan on xy(thick) {{
    {T}
  }}
  copper = extrude(copper_plan, 0.1 mm)
  // Printed labels.
  sketch silk_plan on xy(thick) {{
    {S}
  }}
  silk = extrude(silk_plan, 0.05 mm)
  color copper "#dcb13c"
  color silk "#f4f4ef"
  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame spacer_seats = axis(mounts, at: board.bottom)
  frame screw_seats = axis(mounts, at: board.top)
{fr}}}''')
Wl=1.8
def sma(b,xs,e):
  for x in xs: b.pad(x,e+2.4,1.8,4.8)
  b.add('sma','sma.part',[(x,e) for x in xs])
def bpf(b,xs,y):
  for x in xs:
    b.pad(x,y+3.2,2.2,1.6); b.pad(x,y-3.2,2.2,1.6); b.pad(x,y-4.6,1.6,2); b.pad(x,y-9.4,1.8,1.4)
  for a,c in zip(xs,xs[1:]): b.cx((a+c)/2,y+3.2)
  return [(x,y) for x in xs],[(x,y-7) for x in xs]
def amp(b,x,y):
  b.pad(x,y+0.6,2,3)
  for d in(-1.5,0,1.5): b.pad(x+d,y-2.4,0.9,1.4)
def mix(b,x,y):
  for i in(-1,0,1):
    for s in(-1,1): b.pad(x+i*2.54,y+s*2.6,1,1.8)
A=Board(); sma(A,[-38,-20,0,18,38],-45)
c1,t1=bpf(A,[-26,-16,-6],28); c2,t2=bpf(A,[15,25,35],28); c3,t3=bpf(A,[11,1,-9],0)
A.add('coil','coil_filter.part',c1+c2+c3); A.add('trimmer','trimmer.part',t1+t2+t3)
ms=[(-38,26),(-23,-1)]; am=[(4.5,27),(41,12),(24,-14)]
for m in ms: mix(A,*m)
for m in am: amp(A,*m)
A.add('mixer','mixer.part',ms); A.add('amp','amp.part',am)
A.tr([(-38,-41),(-38,-37)],Wl); A.cy(-38,-34); A.cx(-41.4,-38.6); A.cx(-41.4,-30.2)
A.tr([(-38,-32),(-44.6,-25),(-44.6,20),(-40.5,23.4)],Wl)
A.cx(-31.4,31.2); A.tr([(-33,31.2),(-35.5,28.6)],1); A.cx(-1.4,31.2); A.tr([(0.4,31.2),(3,24.6)],1)
A.cx(10.2,31.2); A.tr([(8.6,31.2),(6,24.6)],1); A.cy(40.4,29.6); A.tr([(36,31.2),(40.4,31.2)],1); A.tr([(40.4,28),(40.4,22)],1); A.cy(40.4,20.2); A.cx(44,16.6)
A.tr([(42.5,9.6),(42.5,2),(38,-3)],Wl); A.cy(38,-5.4); A.cx(42.4,-1); A.cx(42.4,-10); A.tr([(38,-7.4),(38,-41)],Wl)
A.tr([(18,-41),(18,-26)],Wl); A.cy(18,-23.6); A.tr([(18,-21.6),(22.5,-16.4)],1); A.cx(17.4,3.2); A.tr([(19,3.2),(25.5,-7),(25.5,-16.4)],1)
A.cx(-14.6,3.2); A.tr([(-16.4,3.2),(-20.5,1.6)],1)
A.tr([(-23,-3.6),(-23,-7)],1); A.cy(-23,-9); A.tr([(-23,-11),(-23,-13),(-18,-18)],1); A.cx(-15.8,-18); A.tr([(-14,-18),(-6,-18),(0,-24)],1); A.cy(0,-26.4); A.tr([(0,-28.4),(0,-41)],Wl); A.cx(-4.4,-30.6); A.cx(-4.6,-22.4); A.cx(-9.6,-20.6)
A.tr([(-20,-41),(-20,-30),(-33,-17),(-33,4)],Wl); A.cy(-33,6); A.tr([(-33,8),(-33,12),(-38,12)],1); A.cy(-38,14); A.tr([(-38,16),(-38,23)],1); A.tr([(-33,10),(-30,10)],1); A.cx(-28,10); A.tr([(-26,10),(-23,6),(-23,2)],1); A.cx(-37.4,8)
for x in(-3.5,0,3.5): A.T.append(f'circle(d: 2.8 mm, center: [{-30+x} mm, 40.5 mm]) - circle(d: 1.4 mm, center: [{-30+x} mm, 40.5 mm])')
A.add('terminal','terminal.part',[(-30,40.5)]); A.add('regulator','regulator.part',[(-12,34.4)])
A.add('capacitor','capacitor.part',[(5,40)]); A.add('sot','sot23.part',[(16,40),(22,40),(28,40),(34,40)])
for x in(-14.54,-12,-9.46): A.pad(x,36.4,1.6,1.6)
A.pad(5,40,3,9.6); A.tr([(-24.6,39.6),(-22,38)],1.6); A.tr([(-9,38.4),(0,39)],1.6); A.tr([(10,38),(36,38)],1.2)
for x in(16,22,28,34): A.cx(x,36)
for y in(-36,-24,-15,24): A.vias+=[(46.6,y)]
for y in(-20,0): A.vias+=[(-47,y)]
for x in(-32,-14,-6,6,12,24,32): A.vias.append((x,-43.4))
for x in range(-20,40,7): A.vias.append((x,14))
A.write('signal_board.part','Signal board',96,90,'    outline = slab + circle(d: 1 mm)',[(-44.5,41.5),(44.5,41.5),(-28.5,-39),(28.5,-39)],
 [("TX IN",-32.2,-35,1.3),("116 MHz",-13.6,-36.4,1.3),("RX OUT",6,-36.4,1.3),("RX IN",13,-32,1.3),("TX OUT",32.4,-32,1.3),("TRANSMIT",4.5,20,1.5),("RECEIVE",0,-14.6,1.5),("SIGNAL BOARD",10,-40.4,2),("12V GND PTT",-30,34.4,1.2)],'The milliwatt board: mixers, filters, preamp, driver and oscillator splitter.',[(-33.5,40.5),(-30,40.5),(-26.5,40.5)])
B=Board(); sma(B,[-14,14],-50)
px=[-24,-19.5,7.5,19.5]
for x in px: B.pad(x,20.6,1.8 if x<0 else 3,5.4)
B.tr([(-14,-46),(-14,-38),(-24,-28),(-24,8)],Wl); B.cy(-24,10); B.tr([(-24,12),(-24,18)],Wl)
B.tr([(19.5,18.6),(25,16),(30,20.6),(40,20.6),(40,19)],3)
for y in(14,-3): B.pad(40,y+5,3,2.4); B.pad(40,y-5,3,2.4)
for p in((34.6,22.4),(34.6,18.2),(35.2,6.8),(44.8,6.8),(44.8,4.4),(35.2,-10.8),(44.8,-10.8)): B.cx(*p)
B.tr([(40,9),(40,2)],3.2)
B.tr([(40,-8),(40,-12.8),(20,-12.8),(20,-20),(30,-20)],3); B.tr([(22,-10.2),(32,-10.2)],0.8); B.cx(20.6,-7.4); B.cx(28,-7.4)
B.tr([(30,-20),(32.6,-20)],3); B.pad(37,-46.6,2,6); B.tr([(37,-45.2),(37,-43)],3)
B.tr([(14,-46),(14,-38),(18.4,-35.2)],Wl); B.tr([(25.6,-30.8),(30.8,-28)],Wl)
for i in range(4):
  for sx in(-1,1): B.pad(22+sx*3.6,-33+(i-1.5)*2.2,1.6,1)
B.add('coil','coil_output.part',[(40,14),(40,-3)]); B.add('antenna_relay','antenna_relay.part',[(37,-30)]); B.add('preamp_relay','relay.part',[(22,-33)])
B.add('antenna','n_connector.part',[(37,-50)]); B.add('supply','power_terminal.part',[(-32,-43.6)]); B.add('control','terminal.part',[(1,-45)],'[-1, 0, 0]')
B.add('fuse','fuse.part',[(-37,-27)]); B.add('big_cap','big_cap.part',[(11,9)]); B.add('capacitor','capacitor.part',[(-9,12)]); B.add('bias_pot','bias_pot.part',[(-17,7)])
B.add('protect','tab_pack.part',[(-38,-9)]); B.add('reg','tab_pack.part',[(0,12)],'[1, 0, 0]','wide: 6.6 mm')
B.add('ic','signal_ic.part',[(-9,-11)]); B.add('sot','sot23.part',[(4,-13),(4,-19),(10,-13),(10,-19)]); B.add('fan_resistor','power_resistor.part',[(5,-27)]); B.add('header','header.part',[(43,33),(-37,17)])
B.tr([(-35.8,-37),(-46,-33),(-46,-27)],3.4); B.tr([(-28,-27),(-28,-22),(-38,-17)],3.4); B.pad(-38,-3.6,10,5.4)
B.tr([(-34,-3),(-34,3),(-30,5)],3.4); B.tr([(-13,3),(4,3),(7.5,6),(7.5,18)],3.4)
B.tr([(-19.5,18),(-17,11)],0.9); B.pad(-17,7,2,6); B.pad(-9,12,3,9.6)
for i in range(7):
  for s in(-1,1): B.pad(-9+s*2.7,-11+(i-3)*1.27,1.5,0.7)
for p in((-16.4,-4),(-16.4,-8),(-16.4,-12),(-16.4,-16),(-9,-3.4),(-9,-19),(-3,-22.4),(-16.4,-20)): B.cx(*p)
for p in((-1.6,-6),(-1.6,-12),(-1.6,-18),(16,-6),(7,-8)): B.cy(*p)
B.tr([(-38,14),(-38,8),(-41,4)],0.6); B.tr([(43,29),(41,26.5),(38.5,26.5)],0.8)
for x in(-46,-22,-8,8.6,20,27,47): B.vias.append((x,-48))
for y in(-12,-4,4,12,30,38): B.vias.append((48.8,y))
for y in(-38,-20,0,-10): B.vias.append((-48.6,y))
for x in range(-12,8,5): B.vias.append((x,-33))
B.write('power_board.part','Power board',100,100,'    module_gap = rect(90 mm, 30 mm, center: [-9 mm, 39 mm], corner: 1 mm)\n    outline = slab - module_gap',[(-46,-44),(-46,8),(46.6,20),(47.2,-24)],
 [("12 V 15 A",-33,-35,1.5),("DRIVE IN",-7,-41,1.3),("TO SIGNAL BD",1,-39.6,1.1),("RX",18.6,-44,1.3),("ANTENNA",22.6,-47.4,1.3),("LOW PASS",30.4,2,1.2),("COUPLER",27,-16.4,1.1),("FAN",42.6,39,1.4),("TEMP",-31,17,1.3),("BIAS",-17,3.3,1.1),("FAN AND HEAT CUTOFF",2,-37,1.3),("50 W POWER BOARD",-2,-31.4,1.7)],'The 50 W board, notched at the back so the module and sensor reach bare metal.',[(-2.5,-45),(1,-45),(4.5,-45)])
L=['  // Heatsink on the bench, with the fan at its right end and the tray at its left.',
'  frame bench = place(origin: [32 mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])','  use heatsink = part("heatsink.part")','  joint heatsink_on = fixed(bench, heatsink.foot, same_way: true)',
'  use tray = part("tray.part")','  joint tray_on = fixed(heatsink.tray_home, tray.home, same_way: true)','  use tray_screws = part("screw.part", copies: 3, length: 6 mm)','  joint tray_screws_in = fixed(tray.lap_seats, tray_screws.seat, same_way: true)',
'  use hood = part("hood.part")','  joint hood_on = fixed(heatsink.hood_home, hood.home, same_way: true)','  use hood_screws = part("screw.part", copies: 2, length: 6 mm)','  joint hood_screws_in = fixed(hood.lap_seats, hood_screws.seat, same_way: true)',
'  use fan = part("fan.part")','  joint fan_on = fixed(hood.fan_home, fan.home, same_way: true)','  use fan_rotor = part("fan_rotor.part")','  // The fan turns freely.','  joint fan_spin = revolute(fan.spindle, fan_rotor.spindle, same_way: true)','  use guard = part("guard.part")','  joint guard_on = fixed(fan.guard_home, guard.home, same_way: true)',
'  use fan_screws = part("fan_screw.part", copies: 4)','  use nuts = part("nut.part", copies: 4)']
for i in range(4): L+=[f'  joint fan_screw_{i+1} = fixed(guard.screw_{i+1}, fan_screws[{i}].seat, same_way: true)',f'  joint nut_{i+1} = fixed(hood.nut_{i+1}, nuts[{i}].seat, same_way: true)']
L+=['  // Power board, 3 mm above the step in the metal.','  use spacers = part("spacer.part", copies: 4)','  joint spacers_on = fixed(heatsink.spacer_seats, spacers.foot, same_way: true)','  use power_board = part("power_board.part")','  joint power_board_on = fixed(heatsink.board_home, power_board.home, same_way: true)','  use power_screws = part("screw.part", copies: 4, length: 10 mm)','  joint power_screws_in = fixed(power_board.screw_seats, power_screws.seat, same_way: true)',
'  // Signal board on standoffs over the cooler tray.','  use standoffs = part("standoff.part", copies: 4)','  joint standoffs_on = fixed(tray.post_seats, standoffs.foot, same_way: true)','  use signal_board = part("signal_board.part")','  joint signal_board_on = fixed(tray.board_home, signal_board.home, same_way: true)','  use signal_screws = part("screw.part", copies: 4, length: 4 mm)','  joint signal_screws_in = fixed(signal_board.screw_seats, signal_screws.seat, same_way: true)','  use tray_bolts = part("screw.part", copies: 4, length: 4 mm)','  joint tray_bolts_in = fixed(tray.post_under, tray_bolts.seat, same_way: true)',
'  // The hot parts bolt straight to the metal.','  use power_module = part("module.part")','  joint module_on = fixed(heatsink.module_seat, power_module.seat, same_way: true)','  use sensor = part("sensor.part")','  joint sensor_on = fixed(heatsink.sensor_seat, sensor.seat, same_way: true)','  use clamp_screws = part("screw.part", copies: 3, length: 8 mm)','  joint clamp_1 = fixed(power_module.screw_left, clamp_screws[0].seat, same_way: true)','  joint clamp_2 = fixed(power_module.screw_right, clamp_screws[1].seat, same_way: true)','  joint clamp_3 = fixed(sensor.screw_seat, clamp_screws[2].seat, same_way: true)']
for b,pre in((A,'s'),(B,'p')):
  L.append('  // Parts on the '+('signal' if pre=='s' else 'power')+' board.'); bd={'s':'signal_board','p':'power_board'}[pre]
  for n,(f,l,xd,o) in b.comp.items():
    c=[f'copies: {len(l)}'] if len(l)>1 else []; c+=[o] if o else []
    L.append(f'  use {pre}_{n} = part("{f}"'+''.join(', '+q for q in c)+')')
    for i in range(len(l)): L.append(f'  joint {pre}_{n}_{i+1}_on = fixed({bd}.{n}_{i+1}_at, {pre}_{n}'+(f'[{i}]' if len(l)>1 else '')+'.seat, same_way: true)')
L+=['  fit t1 = threaded(power_screws, heatsink)','  fit t2 = threaded(clamp_screws, heatsink)','  fit t3 = threaded(tray_screws, heatsink)','  fit t4 = threaded(hood_screws, heatsink)','  fit t5 = threaded(signal_screws, standoffs)','  fit t6 = threaded(tray_bolts, standoffs)','  fit t7 = threaded(fan_screws, nuts)','  check no_collisions(sweep: [])']
w('main.asm','assembly "2 m transverter, 50 W" {\n'+'\n'.join(L)+'\n}')
json.dump({"title":"Redesign for 50 W","reason":"The larger amplifier module needs a real heatsink, a fan and its own board."},open(P+'change.json','w'))
d=json.load(open(P+'design.json')); d['title']='2 m transverter board'; d['suggest']=[{"title":"Try it","about":"Key up and watch the fan start"},{"title":"Build it","about":"Bolt up the metal, then add both boards"},{"title":"Check heat","about":"Estimate the heatsink at 50 W"},{"title":"Trace signals","about":"Follow transmit and receive"}]; json.dump(d,open(P+'design.json','w'))
for f,a,b in(('relay.part','"Antenna relay"','"Preamp guard relay"'),('terminal.part','"Power terminal"','"Board-to-board terminal"'),('chip.part','as in the parts list','as in the schematic')):
  t=open(P+f+'.txt').read().replace(a,b); open(P+f+'.txt','w').write(t)
print(len(A.chX+A.chY),len(B.chX+B.chY))
