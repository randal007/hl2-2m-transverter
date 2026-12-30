# 2 m transverter: one-board KiCad schematic, revision D

Paper design. Nothing here has been built, and the files have not been opened in KiCad yet.
This version replaces the two separate boards of revision A.

- `transverter/`: the whole transverter on one board, with a parts list (`_bom.csv`)
- `tv.pretty/`: footprints drawn for this project (module, coils, RF capacitor)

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

## Checked without KiCad
A separate script read the finished file back: no unconnected pins, missing junctions, undriven inputs or supplies, or clashing outputs. Filters were simulated from the values in the file.
Fan circuit, simulated: fan on at 45 C, off at 36. Bias cut 75 C, back on 66. The 5 V regulator's tolerance moves the cut between about 72 and 78 C, and the sensor can add 2 C either way. An open or shorted sensor lead cuts the bias.
Below about 3 C at the heatsink the circuit reads the sensor as failed and won't transmit.

## Still open
1. Footprints to draw from the makers' drawings: DC1 printed coupler, Anderson Powerpole PCB contacts, SO-239, RCA jack, power switch, ESP32 sockets.
2. Board layout.
3. KiCad's own rule checks. Expect a warning that symbol library `tv` isn't found, since the symbols are embedded.
4. Check transistor, diode and regulator pin numbers again, and whether RF near the module upsets the LM35.
5. A review by a second person before ordering.

## Settings on first power-up
- RV1 sets the module's gate voltage. Start at zero. About 4.4 V gives about 50 W with 50 mW drive. Never exceed 5 V.
- RV2 sets the high-SWR trip. Start at about 0.8 V for 3:1 at 50 W, then test it.
