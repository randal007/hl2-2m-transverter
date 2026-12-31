# Board review, 2026-12-30

A desk review of the board file, schematic and factory files. Nothing has been built or measured. It doesn't replace the review by someone with RF power experience.

## Done since (2026-12-30, owner approved)
- **1:** the two copper strips are in the 3D model, its build steps and `hardware/README.md`. They are parts to fit, not board copper, so nothing on the board stops you forgetting them.
- **2:** all 62 vias moved out of machine-fitted pads. A re-check of the finished board found none left.
- **5:** GATE_FAN now runs mostly on In2 and round the right side. Its top-layer pieces stay at least 3.3 mm from the 50 W copper. On In2 it still crosses under the module's output, with the In1 ground between.
- **6:** C98, 1 nF, sits at U8 pin 2.
- **7:** labels moved so none overlap, and plain names added. Q10, C79, C86, C93, C96, C97, R20 and Q6 have no printed label, for lack of room: JLCPCB fits all eight. R36 to R40 and R41 to R45 are two columns with only the ends labelled. The 64 silkscreen warnings left are footprint outlines, not text.
- **Test points:** 18 pads (TP1 to TP18) and the DRIVE TEST socket J9 are on the board.
- **Still for you to do:** 3 and 4 when ordering, 8 and 9 when building.

## Fix before ordering or building

**1. The amplifier module has no short ground path to the board.**
Mitsubishi's datasheet (June 2019) lists pin 5 as "FIN (GND)": the metal base is the module's only ground. The board has four bare ground pads beside the leads (U7 pad 5), but nothing in the design connects the base to them. As drawn, about 10 A of supply current and the 144 MHz return go through the case, the end plate and the antenna braids, or through the thin ground legs of the 7805s. Expect low power, wrong SWR readings or oscillation. The datasheet's first check for oscillation is whether the decoupling capacitors have a low-inductance path to the module's case.
- Fix: two flat copper strips, about 8 mm wide and 20 mm long. One end goes under each module screw, the other is soldered to the ground pad in front of it (x 71.5 and x 128.5). The base's top is about 0.5 mm below the board's top, so they lie almost flat. No board change is needed.
- Order: screws first, then solder (the datasheet says so for the leads too).

**2. 62 signal vias sit inside solder pads of 53 machine-fitted parts.**
Freerouting put them there. Each 0.3 mm hole holds about 0.11 mm3, and an 0805 pad gets roughly 0.09 mm3 of solder, so a hole can drain the joint. JLCPCB says a via inside a pad needs epoxy filling and capping, which costs extra. Moving the vias just outside the pads costs nothing. The 34 on hand-soldered parts don't matter.

**3. Part rotations for JLCPCB.**
`jlcpcb_cpl.csv` has KiCad's own angles. A community correction table turns every SOT-23 by -90 and every SOIC by 270 degrees. It isn't JLCPCB's own, so nothing was changed: check pin 1 of each Q and of U8 in JLCPCB's preview.

**4. Parts too close to the front edge for JLCPCB.**
They ask for 2.5 mm from part to edge. Q10 is 0.7 mm, C85 1.1, D12 1.2, and several are about 1.8. Order with edge rails added by JLCPCB, and break them off before soldering the connectors. Ceramic capacitors that close can crack when the rail snaps off.

## Worth improving

**5. The fan transistor's gate track (GATE_FAN) runs 21 mm beside the 50 W copper on the top layer**, 1.0 mm away at the closest (x 104.5, y 118.9). It could pick up RF and switch the fan. Better on In2.

**6. The SWR trip's input is far from its detector.** VREF's only capacitor is 120 mm from U8 pin 2. Add 1 nF at U8, so RF picked up on the way can't cause or mask a trip.

**7. Labels.** 38 warnings are labels cut off by, or too close to, an edge, and many others overlap (D5/RV1, U11/R18, Q14/Q9). J1 to J3, J6, D4, D5 and SW3 have no plain-language names.

**8. The module can be overdriven.** Its limit is 100 mW (+20 dBm). The design gives +17 dBm, but the last amplifier can probably give more if the Hermes Lite 2 is turned up. Check with it at full output before fitting the module.

**9. The clamp D3 doesn't protect the module from a high supply.** The module's limit is 17 V; an SMCJ16A only starts to conduct near 18 V. It handles reversed leads and spikes. Keep the supply at 13.8 V, never above 15 V.

## Checked, no fault found
- Pin numbers of every chip, transistor, diode and relay in the netlist, against the standard pinouts. Module pins and spacing against Mitsubishi's drawing.
- Logic: SWR trip, 75 C cutoff, sensor-open and sensor-short cutoff, 85 C switch, relay and bias order. The ESP32 can only stop transmit or turn the fan on.
- 15 A path: 7 mm of 1 oz copper, about 19 C rise at 13 A (IPC-2221). The other supply tracks are fine at their expected currents.
- Impedances: milliwatt lines about 54 ohm, 50 W lines about 46 to 50 ohm. The In2 parts of the RF lines are about 37 ohm, but they are short compared with a wavelength.
- The top, first inner and bottom grounds are in one piece where tracks cross under the module's output and the antenna wire.
- Filters recalculated from the values in the schematic file (ideal layout): bandpass loss about 1.8 dB, output filter 0.4 dB with the 2nd harmonic 36 dB down and the 3rd 56 dB.

## Couldn't check
The real case, Powerpole and power switch. How the coils couple to each other. Whether the RF field upsets the LM35 or the comparators. JLCPCB's current list of Basic parts.

## Test points (on the board since 2026-12-30)

**Meter:** small bare round pads, labelled, each on a track that already exists. They cost nothing. +12V, +5V, 5V_TX, 5V_RX, 3V3, VGG, SENSE (10 mV per C), and the two sides of the shunt R18, where 1 mV is 0.5 A.

**Scope:** the same kind of pad with a ground pad beside it for the probe's short ground spring. PTT, TX_ON, SEQ, BIAS_EN, VGG, COIL. These show the order that matters: relays first, bias about 35 ms later, bias off first. A normal scope isn't a good way to measure 144 MHz; use it for these slow signals.

**NanoVNA:** no connectors needed for the filters. Tune them before U1 to U5 are fitted, with two short coax pigtails soldered to the empty chip pads, where ground pads sit right beside:
| Filter | From | To |
|---|---|---|
| 1, transmit | U1 pad 3 | U2 pad 1 |
| 2, transmit (with its 100/100/100 pad, so about 13 dB total) | U2 pad 3 | U3 pad 1 |
| 3, receive | U4 pad 3 | U5 pad 3 |
| Output filter and relay, module not fitted, relay energised | U7 pad 4 | antenna jack |

**RF tap:** one U.FL socket, J9, at the module's input, fed through C99 (1 nF, normally left off). Before the module goes in, fit C99 and check the drive there into 50 ohms; C59 can stay on. Take C99 off before fitting the module. To test with the module in place, take C59 off first. An SMA there would need a cable through the box or a hole in the shield.

**No tap on the 50 W line.** It would be a second way out for the transmitter's power and would disturb the line. Use the antenna jack with a 50 W dummy load and an external 40 dB tap or attenuator. Never connect a NanoVNA, TinySA or scope straight to it while transmitting. The built-in coupler already gives forward and reflected readings on J6.
