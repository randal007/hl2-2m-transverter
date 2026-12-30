# 2 m transverter: one-board KiCad schematic, revision E

Paper design. Nothing here has been built, and nobody has reviewed it yet.
This version replaces the two separate boards of revision A.

- `transverter/`: the whole transverter on one board, with a parts list (`_bom.csv`)
- `tv.pretty/`: footprints drawn for this project (module, coils, RF capacitor, connectors, switch, ESP32 sockets)
- `transverter/transverter.kicad_pcb`: board layout, started. RF path placed, nothing routed yet.

## What changed from revision A
- One board. The two cables between the boards are now traces (TX_DRV and RX_IN).
- Temperature sensor is an LM35DT/NOPB in a TO-220 package, bolted to the heatsink. Its tab is ground.
- The power switch carries only the low-power rail, behind its own 2 A fuse. The module stays connected to 13.8 V with its gate at zero.
- One 5 V regulator, on a clip-on heatsink. It dissipates about 2 W on transmit.
- Front lights added. PTT input filtered.
- RV2 now spans 0 to about 1.35 V, so no setting is above the roughly 1.9 V that total reflection gives at 50 W.
- The fan is a plain 2-wire 12 V type, switched on and off, with a filter on its supply. There is no fan resistor.
- SW2 is a backup 85 C thermal switch (normally closed) in the bias line. It works without the 5 V rail or the comparators.
- R25 drains static from the antenna.
- Antenna jack is an SO-239.

## Monitor
- U12 is a plug-in Seeed XIAO ESP32S3. Its lead goes to a Wi-Fi antenna on the rear plate. Power it down by pulling jumper SW3.
- It reads forward and reflected power, temperature, supply voltage and current (INA226 on R18, a 2 milliohm shunt), and whether transmit, the sequencer or the bias is on.
- Buffers U13 and the 2N7002 gates keep it from loading the protection circuits, even when it has no power.
- It can only stop transmit (INHIBIT) or force the fan on (FAN_FORCE). It can't key the amplifier, turn the fan off or override a cutoff.
- No firmware is written yet. Check the module's pin order against Seeed's drawing before layout.

## Checks
KiCad 10's electrical rules check runs on every push. A separate script also read the finished file back: no unconnected pins, missing junctions, undriven inputs or supplies, or clashing outputs. Filters were simulated from the values in the file.
Fan circuit, simulated: fan on at 45 C, off at 36. Bias cut 75 C, back on 66. The 5 V regulator's tolerance moves the cut between about 72 and 78 C, and the sensor can add 2 C either way. An open or shorted sensor lead cuts the bias.
Below about 3 C at the heatsink the circuit reads the sensor as failed and won't transmit.

## Board layout
`scripts/layout.py` makes the board from the schematic. Change `BOARD` (size, windows, plate gap) at the top once the case is measured, then run `python3 scripts/layout.py --outline`: it redraws the outline and windows and moves the edge parts, and keeps everything else. `--force` starts the board again from nothing and loses any routing.
- Design rules and net classes are in `transverter.kicad_pro`. `transverter.kicad_dru` lets the edge-mount SMA pads reach the board edge, and the INA226 pins sit 0.195 mm apart.
- CI fails on any ERC error, missing footprint, DRC error or schematic/board mismatch (`scripts/gate.py`). Unrouted connections are allowed until the board is routed. Silkscreen warnings are counted, not failed.

### Footprints drawn for the edge parts
- Powerpole PP15/45 with 1336G1 right-angle contacts: **provisional**. Anderson's PCB hole drawing is behind a login, so the pole pitch (7.9 mm) and tail position (28.6 mm behind the mating face) come from the DS-PP1545 sheet. Anderson rates these PCB contacts for boards 2.3 to 3.8 mm thick; this board is 1.6 mm. The owner chose to keep them on 1.6 mm (they don't take much force to unplug), so the board stays 1.6 mm.
- SO-239 on a strap and bracket: the centre pin is wired to a pad, the bracket bolts to the board.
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
