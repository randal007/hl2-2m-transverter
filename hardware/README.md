# 2 m transverter: one-board KiCad project, revision 1.1

Paper design. Nothing here has been built, and nobody has reviewed it yet.
Revision 1 was the first finished layout (owner, 2026-12-31), and was never ordered. Revision 1.1 (owner, 2027-01-01) changes the receive side only: see below. The drafts before them were lettered A to E. "VE7NHW" and "REV 1.1" are printed between the drive test socket and D3: change the number there and in both title blocks (`gen.py` writes the schematic's) for the next board.
This version replaces the two separate boards of revision A.

- `transverter/`: the whole transverter on one board, with a parts list (`_bom.csv`)
- `tv.pretty/`: footprints drawn for this project (module, coils, RF capacitor, connectors, switch, ESP32 sockets)
- `transverter/transverter.kicad_pcb`: the board, placed and routed. It passes KiCad's design rules, but nobody has reviewed or built it.

## What changed in revision 1.1 (2027-01-01)
Ideas from Q5 Signal's transverters, simulated first (`../rf/README.md`). Calculated, not measured.
- **Receive input:** L21 (100 nH to ground) with C91 8.2 pF, L20 68 nH, C92 18 pF and C31 22 pF. It still stops Wi-Fi, and now also takes HF down by about 15 dB at 28 MHz and 38 dB at 7 MHz, and drains static. Cost: about 0.13 dB.
- **After the receive mixer:** R59, L22 and C100 give the mixer 50 ohms at the frequencies it throws away, and L13 and C101 pass 28 MHz. Then U15, a GVA-84+ amplifier (L23 and C102 to C105 feed it), a 16 dB pad (R10 to R12) and the low-pass C46, L24, C47.
- Result: about 23 dB of receive gain instead of 12. Total noise figure 2.0 dB instead of 5.2 with the HL2's LNA gain at 25. Strong signals overload the radio about 11 dB sooner at the same LNA gain, so run it at 20 to 25.
- U15 takes 108 mA from 5V_RX, so U6 now makes about 2 W in receive as well as on transmit.
- On the board, only C46, C47 and R10 to R12 moved. Twelve parts were added, and the tracks between the receive mixer and RX OUT were redrawn by hand. Running `route.py` would lose them.

## What changed from revision A
- One board. The two cables between the boards are now traces (TX_DRV and RX_IN).
- Temperature sensor is an LM35DT/NOPB in a TO-220 package, bolted to the heatsink. Its tab is ground.
- The power switch carries only the low-power rail, behind its own 2 A fuse. The module stays connected to 13.8 V with its gate at zero.
- Two 7805s, U6 (main 5 V, about 2 W) and U14 (the XIAO's, about 1 W), both bolted to the main heatsink through windows (owner, 2026-12-30: no clip-on heatsinks). Their tabs are ground, so no insulator is needed. The heatsink's 75 C cutoff leaves them far below their own 125 C limit.
- Front lights added. PTT input filtered.
- R58, 4.7k from VGG to ground at the module's gate pin (owner, 2026-12-31): holds the bias off if RV1's ground end or its track opens. Don't leave it out.
- D13, a BAT54 in the PTT line (owner, 2026-12-31): the radio can pull the line down, but a switched-off transverter can't. The HL2's IO board watches the same line.
- RV2 now spans 0 to about 1.35 V, so no setting is above the roughly 1.9 V that total reflection gives at 50 W.
- The fan is any 12 V PC fan with a 3-pin plug (owner, 2026-12-30: plenty on hand), switched on and off, with a filter on its supply. There is no fan resistor. J8 is a 3-pin Molex KK 254 friction-lock header (22-23-2031), the kind motherboards use: pin 1 ground (the switched side), 2 +12 V, 3 tach, left unconnected. The fan is switched on its ground side, so the tach couldn't be read safely while it's off anyway.
- SW2 is a backup 85 C thermal switch (normally closed) in the bias line. It works without the 5 V rail or the comparators.
- R25 drains static from the antenna.
- Antenna jack is an SO-239.
- Added for the layout: a low-pass (C91, L20, C92) in front of the RX amplifier U4, which works to 4 GHz, to keep 2.4 GHz Wi-Fi out of it; and 100 pF (C93 to C97) at the XIAO pins that reach the protection circuits.

## Monitor
- U12 is a Seeed XIAO ESP32S3, soldered flat by its edge pads (footprint `tv:XIAO_ESP32S3_SMD`, pads from Seeed's library) with its USB end on the board's front edge. Its USB-C socket overhangs 1.55 mm, to 0.45 mm from the front plate, which has a 13 x 7.5 mm cutout so a standard plug seats. Its lead goes to a Wi-Fi antenna on the front plate, away from the SO-239 and the RX amplifier. Power it down by pulling jumper SW3.
- Plugging USB in with the transverter on is fine: the XIAO's 7805 feeds it through D12, so neither supply can push into the other. Clip a ferrite on the cable if it stays plugged in while transmitting.
- A 1.2 mm ground strip, bare of solder mask with vias every 3 mm, runs round three sides of the XIAO (the fourth is the board edge), for a shield can if Wi-Fi ever bothers the receiver. Its 100 pF bypass caps sit between each pin and the strip. No vias under the XIAO: its underside pads (not used) sit on the board.
- It reads forward and reflected power, temperature, supply voltage and current (INA226 on R18, a 2 milliohm shunt), and whether transmit, the sequencer or the bias is on.
- Buffers U13 and the 2N7002 gates keep it from loading the protection circuits, even when it has no power.
- It can only stop transmit (INHIBIT) or force the fan on (FAN_FORCE). It can't key the amplifier, turn the fan off or override a cutoff.
- No firmware is written yet. Check the module's pin order against Seeed's drawing before layout.

## Checks
KiCad 10's electrical rules check runs on every push. A separate script also read the finished file back: no unconnected pins, missing junctions, undriven inputs or supplies, or clashing outputs. Filters were simulated from the values in the file, and again with the board's real copper (`../rf/README.md`), which led to the 12 and 15 pF bandpass capacitors, 10 pF at C64 and C65 and 60 nH output coils.
Fan circuit, simulated: fan on at 45 C, off at 36. Bias cut 75 C, back on 66. The 5 V regulator's tolerance moves the cut between about 72 and 78 C, and the sensor can add 2 C either way. An open or shorted sensor lead cuts the bias.
Control circuits in SPICE: `spice/README.md` (2026-12-31; led to new values for R31, C71, C72 and C77). Heat: `heat/README.md` (the module runs about 20 C hotter than the sensor). None of it is measured.
Below about 3 C at the heatsink the circuit reads the sensor as failed and won't transmit.

## Board layout
`scripts/layout.py` places the parts; `scripts/route.py` routes the board (run it after `layout.py --force`). Change `BOARD` (size, windows, plate gap) at the top once the case is measured, then run `python3 scripts/layout.py --outline`: it redraws the outline and windows and moves the edge parts, and keeps everything else. `--force` starts the board again from nothing and loses any routing.
- Design rules and net classes are in `transverter.kicad_pro`. `transverter.kicad_dru` lets the edge-mount SMA pads reach the board edge, and the INA226 pins sit 0.195 mm apart.
- Routing: the 50 W path, the 15 A path, the INA226 Kelvin lines, the shield-can fence and a ground via at every surface-mount ground pad are drawn by `route.py` and locked. Freerouting (https://github.com/freerouting/freerouting, CLI 2.6.0, point `FREEROUTING` at it) routes the rest on F.Cu and In2 only; In1 and B.Cu stay solid ground. RF nets that stay on one side of the fence may use F.Cu only. Then ground pours on F.Cu and In2 and stitching vias (every 4 mm, every 2 mm beside the 50 W line).
- The LM35 and the 85 C switch use KiCad's TO-220 TabDown footprints without the screw hole (`tv:TO-220-*_InWindow`), since the hole would fall over the window. Each tab is bolted to the heatsink through its window.
- U6 and U14 lie in windows the same way. U6 is turned sideways because the rear-right screw that holds the case to the heatsink (board x 122, y 125.5) sits between the board and the case wall. Its heatsink block must be no more than 10.2 mm wide on that side. Trim U14's leads flush: its output lead is about 3 mm from the front-right case screw's head.
- Heatsink holes to tap M3, from the board's front-left corner: LM35 (99.5, 35.3), switch (113.85, 35.3), U14 (128.2, 35.3), U6 (115.5, 134.0).
- Trimmers: EW Electronics SGC3S100 (or Knowles JZ100). Chamfered end on pad 1 (signal), square end on pad 2 (ground). The pads stick out 1.25 mm past the part: heat the pad, not the part, and keep flux out of it.
- Shield: walls and lid cut from blank double-sided copper-clad board. The ground strip is 4 mm wide, so a 1.6 mm wall gets about 1.2 mm to solder on each side. Wall centre line 57.4 x 113 mm, 15 mm tall. Holes in the lid over the nine trimmers.
- **Module ground strips (don't leave them out):** the module's metal base is its only ground. Two flat copper strips, 8 x 21.5 mm, 0.2 to 0.5 mm thick, each go from under a module screw to the bare ground pad in front of it (board x 71.5 and x 128.5). Tighten the screws first, then solder. Drawing: `ground_strip` in `cad/project`.
- Test pads, all on the top: +12V, +5V, 5V TX, 5V RX, 3V3, VGG, TEMP (10 mV per C), I+ and I- (across the 2 milliohm shunt, 1 mV is 0.5 A), PTT, TX ON, SEQ, BIAS EN, COIL, and four GND pads for a scope's short ground spring. Leads on the slow-signal pads are for a meter or scope, not for RF.
- DRIVE TEST socket J9 (U.FL) reads the module's drive into 50 ohms before the module is fitted. Fit C99 (1 nF, normally left off) for the test, and take it off before the module goes in. To use it with the module in place, take C59 off first. Never feed both at once.
- Assembly (owner, 2026-12-30): JLCPCB fits only its no-fee Basic parts; everything else is soldered by hand. `scripts/jlc.py` writes `fab/jlcpcb_bom.csv`, `fab/jlcpcb_cpl.csv` and `fab/hand_parts.csv`. `scripts/order.py` turns those into carts and board zips: see [order/ORDER.md](order/ORDER.md).
- End plates: `end_plates/`, made by `scripts/plates.py`.
- `.github/workflows/route.yml` places, routes and commits the board when a commit message contains `[route]`.
- The autorouted slow-signal tracks work but aren't pretty. Tidy them in KiCad before ordering if you like; keep the locked copper as it is.
- CI fails on any ERC error, missing footprint, DRC error or schematic/board mismatch (`scripts/gate.py`). Unrouted connections are allowed until the board is routed. Silkscreen warnings are counted, not failed.

### Footprints drawn for the edge parts
- Powerpole PP15/45 with 1336G1 right-angle contacts: **provisional**. Anderson's PCB hole drawing is behind a login, so the pole pitch (7.9 mm) and tail position (28.6 mm behind the mating face) come from the DS-PP1545 sheet. Anderson rates these PCB contacts for boards 2.3 to 3.8 mm thick; this board is 1.6 mm. The owner chose to keep them on 1.6 mm (they don't take much force to unplug), so the board stays 1.6 mm.
- SO-239 on the rear plate: 12 or 14 AWG copper wire from its solder cup to J7's centre hole, and a 1/4 in tinned ground braid from each of the two flange screws nearest the board to the ground pads beside it. No strap, bracket or board bolts.
- RCA jack: Same Sky RCJ-011 drawing.
- Power switch: NKK M2012 right angle (terminal code 30), from the Series M catalogue. The catalogue gives no hole sizes, so the 1.7 mm holes are my choice.
- XIAO ESP32S3 on two 7-pin sockets, from Seeed's KiCad library.
- Relay symbols now use Omron's terminal numbers (11/12/14, 21/22/24, A1/A2). The old 1 to 8 numbers didn't match the footprints.

## Still open
1. Measure the case and heatsink, then set `BOARD` and run `--outline`.
2. Check the provisional Powerpole and switch footprints against real parts.
3. Place the power, protection and monitor circuits, then route.
4. Check transistor, diode and regulator pin numbers again, and whether RF near the module upsets the LM35.
5. A review by a second person before ordering.

## Settings on first power-up
- RV1 sets the module's gate voltage. Start at zero. About 4.4 V gives about 50 W with 50 mW drive. Never exceed 5 V.
- RV2 sets the high-SWR trip. Start at about 0.8 V for 3:1 at 50 W, then test it.
