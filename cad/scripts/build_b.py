import json
P='/home/claude/cad-11ae-b/project/'
R=lambda n,a,b:[f"{n}[{i}]" for i in range(a,b)]
def step(t,note,**k): return {"title":t,"note":note,**k}
def put(parts,on,frm="+z"): return {"add":parts,"on":on,"from":frm}
def scr(parts,on,frm="+z",tool="screwdriver"): return {"add":parts,"on":on,"by":"screw","from":frm,"with":tool}
def sol(parts,on): return {"parts":parts,"on":on}
old=json.load(open('/home/claude/cad-11ae/project/build_it.tab.txt'))
SB,PB="signal_board","power_board"
buy=[
 {"name":"Finned aluminum block","parts":["heatsink.part"],"note":"At least {heatsink.ysize as length} × {heatsink.long as length} × {heatsink.zsize as length}, with a plate {heatsink.plate_t as length} thick. Rated 0.65 °C/W or better with the fan"},
 {"name":"{material} filament","parts":["hood.part"],"note":"About {parts.mass as mass}. PLA softens at these temperatures","inputs":["material = ABS or ASA or PC"]},
 {"name":"Enamelled copper wire, 0.8 mm","note":"2 m winds all nine filter coils, with spare"},
 {"name":"Enamelled copper wire, 1.2 mm","note":"0.5 m winds both output coils, with spare"},
 {"name":"Bandpass capacitors, C0G, 1206","note":"For three filters: 6 × 15 pF, 3 × 18 pF, 6 × 2.4 pF, 6 × 8.2 pF"},
 {"name":"Output filter capacitors, high-Q RF, 500 V","note":"6 × 15 pF and 1 × 18 pF. Ordinary ceramic parts would overheat"},
 {"name":"Other capacitors, 1206, 25 V or more","note":"1 nF, 4.7 nF, 100 pF, 10 nF, 100 nF, 1 µF and 22 µF. Take counts from your schematic"},
 {"name":"Resistors, 1206, 1%","note":"Pads, splitter, bias, comparator and coupler values from your schematic"},
 {"name":"Chip inductors, 1206 or 0805","note":"470 nH amplifier feeds, plus splitter and receive filter values from your schematic"},
 {"name":"Small transistors and diodes, SOT-23","note":"Relay drivers, coil diodes and switches from your schematic"},
 {"name":"SMA cables, short","count":5,"note":"Two between the boards and three to the radio"},
 {"name":"N antenna cable, 50 Ω","count":1,"note":"Rated for 100 W or more at 146 MHz"},
 {"name":"Red and black wire, 2.5 mm² (14 AWG)","note":"For the 13.8 V, 10 A supply lead. Keep it under 1 m"},
 {"name":"Red, black and yellow wire, 0.5 mm²","note":"0.5 m of each, between the boards"},
 {"name":"In-line fuse holder with 15 A fuse","note":"Goes at the supply end of the red lead"},
 {"name":"{material} sheet, {insulator.thick as length} thick","parts":["insulator.part"],"note":"A piece about 110 × 110 mm"},
 {"name":"Thin double-sided tape, heat-rated","note":"Rated 100 °C or more, for the insulating sheet"},
 {"name":"Thermal paste","note":"A pea-sized amount"},
 {"name":"Leaded solder and flux","note":"0.5 mm solder for chips, 1 mm for connectors"}]
tools=["Fine-tip and wide-tip soldering irons, 60 W or more","Tweezers and magnifier","5 mm and 6 mm drill bits, to wind coils on","6.5 mm drill bit","Utility knife, straightedge and cutting mat","2.5 mm drill bit and M3 tap","Screwdriver for M3 and M4 cross-head screws","5 mm and 7 mm wrenches","Plastic trimming tool","Multimeter with a temperature probe","NanoVNA","50 Ω dummy load, 100 W or more","RF power meter for 144 MHz","Spectrum analyzer and 50 dB of attenuators, the first rated 100 W","Current-limited 13.8 V supply, 15 A or more"]
mill=lambda t:{"tool":"mill","on":t}
making=[
 {"parts":["signal_board.part","power_board.part"],"inputs":["method = PCB fabrication"],"steps":[step("Order the circuit boards","Send the shop your finished board files, not this model.\nAsk for two layers, {signal_board.thick as length} FR-4. Use 2 oz copper on the power board, since it carries 10 A.",outsourced=True,do={"tool":"laptop","does":"PCB fabrication"})]},
 {"parts":["heatsink.part"],"steps":[
  step("Order the finned block","Ask for the top plate machined flat.",outsourced=True,do={"tool":"laptop","does":"extrude","on":"fins"}),
  step("Mill the shallow step","Have a shop do this if you don't own a mill.\nCut {heatsink.spacer - 1.5 mm as length} deep under the power board, including the narrow strip by the output coils. Leave the module's own strip untouched.",outsourced=True,do={"tool":"mill","on":"step"}),
  step("Drill the top's tapping holes","Clamp the block fins-down on wood.\nUse the bare boards, tray and module as templates. Drill 2.5 mm, about {heatsink.plate_t - 0.5 mm as length} deep from the uncut top, with tape as a stop.",do={"tool":"drill_press","on":"board_taps + module_taps + sensor_tap + tray_taps + hood_taps","in":"clamps"}),
  step("Drill three holes in each long edge","These hold the side guards. Mark them from a guard, held level with its lower edge 3 mm above the fins' ends.\nDrill 2.5 mm, 6 mm deep.",do={"tool":"drill","on":"guard_taps_front + guard_taps_back","in":"vise"}),
  step("Tap them M3","Use a drop of oil, and back up half a turn every turn.\nFile off any burr, since the module needs flat metal.",do={"tool":"tap","on":"board_taps + module_taps + sensor_tap + tray_taps + hood_taps + guard_taps_front + guard_taps_back","in":"clamps"})]},
 {"parts":["tray.part"],"steps":[
  step("Have the tray cut","Send the flat pattern from the Download menu.",outsourced=True,do={"tool":"laser_cutter","on":"all"}),
  step("Have both bends made","The leg folds down and the shield folds up.\nWear gloves when you unpack it, since cut edges can be sharp.",outsourced=True,do={"tool":"press_brake","on":"leg + shield"})]},
 {"parts":["side_guard.part"],"steps":[
  step("Have two side guards cut","Both use the same flat pattern.",outsourced=True,do={"tool":"laser_cutter","on":"all"}),
  step("Have them bent as a pair","One is folded each way, so they mirror each other.",outsourced=True,do={"tool":"press_brake","on":"lap"})]},
 {"parts":["cover.part"],"steps":[
  step("Have the cover cut","Order it bare. Anodizing or paint would insulate it from its screws, which ground it.",outsourced=True,do={"tool":"laser_cutter","on":"all"}),
  step("Have its four sides bent","Ask for the edges to be deburred.",outsourced=True,do={"tool":"press_brake","on":"front_wall + back_wall + left_wall + right_wall"}),
  step("Engrave the warning","A printed label works too.",outsourced=True,do={"tool":"laser_engraver","on":"words"})]},
 {"parts":["insulator.part"],"steps":[
  step("Cut the insulating sheet","Print the template and tape it on.\nCut with a sharp knife along a straightedge, in several light passes.",do=[{"tool":"template","on":"outline"},{"tool":"utility_knife","on":"outline","in":"mat"}]),
  step("Drill its four spacer holes","Back it with scrap wood, and drill 6.5 mm slowly.\nThe spacers must pass through, not sit on the sheet.",do={"tool":"drill","on":"spacer_holes","in":"scrap_board"})]},
 {"parts":["coil_filter.part"],"steps":[step("Wind nine filter coils","Wind 3 turns of 0.8 mm wire on a 5 mm drill bit.\nSpread them to {coil_filter.long as length} long.\nScrape both ends to bare copper, then tin them.",do={"tool":"round_pliers","does":"hand winding","on":"all"})]},
 {"parts":["coil_output.part"],"steps":[step("Wind two output coils","Wind 4 turns of 1.2 mm wire on a 6 mm drill bit.\nSpread them to {coil_output.long as length} long, and tin the ends.",do={"tool":"round_pliers","does":"hand winding","on":"all"})]}]
fc=R("s_chip_x",0,6); rest=R("s_chip_x",6,26)
def pt(p,x,y,z): return [p]+[f"{v} mm" for v in(x,y,z)]
steps=[
 step("Solder the filter chips","Build the three filters on the signal board first, while nothing else connects to them.\nEach outer spot takes 15 pF, and the middle one 18 pF. Join the coils with 2.4 pF, and use 8.2 pF at both ends.\nThe model shows fewer chips than you'll fit, so follow your schematic.",moves=[put(fc,SB)],solder=sol(fc,SB)),
 step("Add filter coils and trimmers","Three coils and three trimmers to each filter.\nKeep the coils' legs short.",moves=[put("s_trimmer",SB),put("s_coil",SB)],solder=sol(["s_trimmer","s_coil"],SB)),
 step("Tune all three filters","Solder short coax stubs to a filter's ends, and connect the NanoVNA.\nUse a plastic trimming tool, as metal shifts the tuning. Set a flat 144–148 MHz with 2–3 dB loss.\nAt 116 MHz it should be down about 46 dB. Then remove the stubs.",show=["s_coil","s_trimmer"],do={"tool":"trim_tool","on":"s_trimmer.slot"}),
 step("Solder the other signal chips","Tack one end, straighten it, then do the other.\nCheck each value against your schematic as you go.",moves=[put(rest+["s_chip_y","s_sot"],SB)],solder=sol(["s_chip_x","s_chip_y","s_sot"],SB)),
 step("Solder the mixers and amplifiers","Touch grounded metal first, since static can kill the amplifiers.\nMatch each mixer's pin 1 dot to the board.\nFlood each amplifier's tab with solder, as it carries the heat.",moves=[put("s_mixer",SB),put("s_amp",SB)],solder=sol(["s_mixer","s_amp"],SB)),
 step("Add its regulator and connectors","Check the capacitor's stripe.\nHeat the SMA legs well, on both sides of the board.",moves=[put("s_regulator",SB),put("s_capacitor",SB),put("s_terminal",SB),put("s_sma",SB,"-y")],solder=sol(["s_regulator","s_capacitor","s_terminal","s_sma"],SB)),
 step("Test the signal board alone","Limit the supply to 0.5 A. Expect 5 V from the regulator.\nFeed 116 MHz in, connect RX OUT, and listen on 2 m.\nThen ground PTT with a 50 Ω load on TX OUT. Expect about +17 dBm. The module's limit is +20 dBm, so fix anything higher now.",show=["s_terminal","s_sma"],do={"tool":"laptop"}),
 step("Solder the comparator and tab parts","Check the pin 1 mark on the LM2901.\nHeat the two tabs well, as the larger one carries 10 A.",moves=[put(["p_ic","p_protect","p_reg"],PB)],solder=sol(["p_protect","p_reg"],PB),do={"tool":"soldering_iron","on":"p_ic.leads"}),
 step("Solder the power board's chips","Fit the output filter's capacitors flat, with plenty of solder.",moves=[put(["p_chip_x","p_chip_y","p_sot"],PB)],solder=sol(["p_chip_x","p_chip_y","p_sot"],PB)),
 step("Add relays, coils and tall parts","Check the stripe on both round capacitors.\nTurn the blue bias trimmer until its wiper reads 0 Ω to ground.\nHold the fan resistor 3 mm off the board, since it gets hot.",moves=[put(["p_bias_pot","p_preamp_relay","p_capacitor","p_fan_resistor","p_header"],PB),put(["p_coil","p_antenna_relay","p_big_cap","p_fuse"],PB)],solder=sol(["p_bias_pot","p_preamp_relay","p_capacitor","p_fan_resistor","p_header","p_coil","p_antenna_relay","p_big_cap","p_fuse"],PB)),
 step("Solder the power board's connectors","Use the wide iron tip on the N connector, on both sides.",moves=[put(["p_supply","p_control"],PB),put(["p_sma","p_antenna"],PB,"-y")],solder=sol(["p_supply","p_control","p_sma","p_antenna"],PB)),
 step("Press the four nuts into the tray","Many sheet metal shops do this too, so ask when you order.\nCheck the nut maker's hole size, and press from inside the leg.",moves=[{"add":"press_nuts","on":"tray","from":"+x","by":"press"}]),
 step("Bolt the tray to the heatsink","Three M3 × 6 screws. The leg should reach the bench.",moves=[put("tray","heatsink"),scr("tray_screws","tray")]),
 step("Mount the signal board","Fix the four standoffs from below, then the board on top.\nUse M3 × 4 screws only. Longer ones meet in the middle and won't tighten.",moves=[put("standoffs","tray"),scr("tray_bolts","tray","-z"),put(SB,"standoffs"),scr("signal_screws",SB)]),
 step("Bolt the fan to its hood","The arrow on the fan must point away from the hood, so it pulls air through the fins.\nThe guard is meant to keep fingers off the blades, so don't leave it off.",moves=[put("fan_rotor","fan","-x"),put("fan","hood","+x"),put("guard","fan","+x"),scr("fan_screws","guard","+x"),{"add":"nuts","on":"hood","by":"screw","from":"-x","with":"wrench"}]),
 step("Fix the hood with the cover posts","The two brass posts replace screws. Tighten them gently, since the hood is plastic.",moves=[put("hood","heatsink","+x"),scr("cover_posts","hood",tool="wrench")]),
 step("Lay the insulating sheet","Clean every metal chip off the heatsink first.\nStick the sheet down in the step with thin heat-rated double-sided tape.",moves=[put("insulator","heatsink")]),
 step("Mount the power board","Stand a {spacer.tall as length} spacer in each hole of the sheet, then add the board and M3 × 10 screws.\nTrim every joint underneath to 2 mm first. Then check with a meter that only ground touches the metal.",moves=[put("spacers","heatsink"),put(PB,"spacers"),scr("power_screws",PB)]),
 step("Bolt down the temperature sensor","Use a dab of thermal paste under the ring, and an M3 × 8 screw.\nCrimp the thermistor in the ring with a sleeve on both legs, so neither touches metal.",moves=[put("sensor","heatsink"),scr("clamp_screws[2]","sensor")]),
 step("Plug in the fan and sensor","TEMP is by the sensor, and FAN is at the back right corner.",wires=[
   {"color":["white","white"],"d":"1 mm","ends":["attached","plug"],"from":[pt("sensor",-0.8,11.5,2),pt("sensor",0.8,11.5,2)],"to":[pt("p_header[1]",-1.27,0,11),pt("p_header[1]",1.27,0,11)]},
   {"color":["red","black"],"d":"1.2 mm","ends":["attached","plug"],"from":pt("fan",12,30,52),"to":[pt("p_header[0]",-1.27,0,11),pt("p_header[0]",1.27,0,11)]}]),
 step("Test the fan and heat cutoff","Do this before you fit the module, since the cutoff is meant to save it.\nWarm the sensor with a hair dryer, with your meter's probe beside it. The fan should start slowly near 40 °C and reach full speed near 52 °C.\nNear 75 °C, or with the sensor unplugged, the bias voltage should drop to 0.",show=["sensor","fan","p_ic"],do={"tool":"heat_gun","does":"nothing","on":"sensor"}),
 step("Bolt down the power module","Disconnect the power first.\nSpread a thin film of thermal paste. Start both M3 × 8 screws, then tighten each a little at a time, since a bent base can crack it.\nTrim the four leads to 7 mm and solder them last.",moves=[put("power_module","heatsink"),scr(["clamp_screws[0]","clamp_screws[1]"],"power_module")],do={"tool":"soldering_iron","on":"power_module.leads"}),
 step("Wire the two boards together","Red is 12 V, black is ground and yellow is PTT. Match the labels at both ends.\nRun them inside, over the shield wall, and tape them down so the cover doesn't pinch them.\nOne short SMA cable joins TX OUT to DRIVE IN, and the other joins RX to RX IN.",wires=[
   {"color":["red","black","yellow"],"d":"1.6 mm","ends":["screw","screw"],"from":[pt("s_terminal",-3.5,3.5,2.8),pt("s_terminal",3.5,3.5,2.8)],"to":[pt("p_control",3.5,3.5,2.8),pt("p_control",-3.5,3.5,2.8)]},
   {"color":"black","d":"3 mm","ends":["plug","plug"],"from":pt("s_sma[4]",0,-11.5,-0.8),"to":pt("p_sma[0]",0,-11.5,-0.8)},
   {"color":"black","d":"3 mm","ends":["plug","plug"],"from":pt("s_sma[3]",0,-11.5,-0.8),"to":pt("p_sma[1]",0,-11.5,-0.8)}]),
 step("Attach the supply and PTT leads","Their screws are under the cover, so fit both leads now, with the far ends unplugged.\nRed is +13.8 V. Add the 15 A fuse at the supply end.\nThe PTT lead shares the signal board's PTT screw and leaves through the back notch.",wires=[
   {"color":["red","black"],"d":"3 mm","ends":["screw","attached"],"from":[pt("p_supply",-3.81,-5.5,5),pt("p_supply",3.81,-5.5,5)],"to":[["-4 mm","-150 mm","4 mm"],["10 mm","-150 mm","4 mm"]]}]),
 step("Fit both side guards","These are meant to keep hands off the hot fins and to let air in at the left.\nPut a nylon spacer behind each long screw, then add the short screw at the leg.",moves=[put(R("guard_spacers",0,3),"heatsink","-y"),put("guard_front","heatsink","-y"),scr(R("guard_screws",0,3),"guard_front","-y"),scr("lap_screws[0]","guard_front","-x"),put(R("guard_spacers",3,6),"heatsink","+y"),put("guard_back","heatsink","+y"),scr(R("guard_screws",3,6),"guard_back","+y"),scr("lap_screws[1]","guard_back","-x")]),
 step("Set the bias and power","50 W can burn skin and nerves, so never touch the output side or lean over it while keyed. The cover has to be off for this step only.\nPut a 100 W dummy load on the N connector, with no drive. Key PTT, and raise the bias trimmer slowly until the current starts to climb. Keep the gate under 5 V.\nThen raise the drive slowly and stop at 50 W, which should draw about 10 A. Never go above 17 V on the supply.\nThe heatsink can reach 75 °C, so don't touch it.",show=["power_module","p_bias_pot"],do={"tool":"trim_tool","on":"p_bias_pot.slot"}),
 step("Fit the cover","Unplug the supply and let it cool first.\nLower it over the connectors, with the wires in their notches, and add all four M3 × 6 screws. They ground it.\nCheck with a meter for under 1 Ω from the cover to the N connector's shell.\nDon't transmit with it off after this.",moves=[put("cover","tray"),scr(R("cover_screws",0,2),"cover"),scr(R("cover_screws",2,4),"cover","-x")]),
 step("Check the signal before any antenna","Go through at least 50 dB of attenuation rated for the power.\nLook from 50 to 600 MHz, most of all at 116, 172, 288 and 432 MHz.\nEverything should be at least 60 dB below the carrier. If it isn't, don't connect an antenna.",show=["p_antenna"],do={"tool":"laptop"}),
 step("Connect the radio and antenna","Turn off the HL2's 5 W amplifier and its T/R switch first. Otherwise 5 W will destroy the receive mixer.\nTX IN goes to RF1, RX OUT to ANT, and 116 MHz to CL2. EXTTR joins the PTT lead.\nKeep people away from the antenna.",show=["p_supply","p_antenna"],do={"tool":"laptop"}),
]
tab={"title":"Build it","about":"Build and test each board, then bolt them to the heatsink","show":"build","format":"4.162",
"before":[
 step("Draw the real circuit boards first","This model shows where parts go. Its copper lines aren't a finished circuit.\nDraw both boards in KiCad, using each maker's drawing for its pads.\nKeep the undersides solid ground, with ground vias beside every signal line.\nHave another builder check them before you pay for boards.",do={"tool":"laptop"}),
 step("Get the metal and parts in hand","Lay the real parts on a full-size paper print of each board.\nMost connectors, relays and terminals here are typical sizes, so expect to adjust some pads and holes.",do={"tool":"paper_printer"})],
"buy":buy,"tools":tools,
"inputs":["heatsink.plate_t = 8 mm","heatsink.long = 120 mm","50 mm <= heatsink.fin <= 60 mm","spacer.tall = 4 mm","heatsink.spacer = 4 mm","signal_board.thick = 1.6 mm","power_board.thick = 1.6 mm","coil_filter.inside = 5 mm","coil_filter.long = 5 mm","coil_output.inside = 6 mm","coil_output.long = 9 mm","tray.t = 1.5 mm","cover.inside = 35 mm","insulator.thick = 0.5 mm"],
"ownTools":old["ownTools"],"making":making,"steps":steps}
json.dump(tab,open(P+'build_it.tab.txt','w'),ensure_ascii=False,indent=1)