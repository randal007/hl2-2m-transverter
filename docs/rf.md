# RF review, one-board version

Calculated, not measured. Scripts are in `rf/`.

## Board
Four layers, 1.6 mm FR-4: signal, solid ground, slow signals and power, ground.
- Milliwatt lines: about 0.35 mm wide over the ground 0.2 mm below.
- 50 W lines: 2.8 mm wide, with the two inner layers cleared underneath so the bottom layer is their ground (about 1.5 mm). Fence with vias.
- Also clear the inner layers under the output-filter coils and capacitors, and under the bandpass resonators. A 3 x 3 mm pad only 0.2 mm above ground adds roughly 1.7 pF.
- The filter capacitors allow for the board's own copper (2026-12-31): 12, 15 and 12 pF in each bandpass filter with 39 nH coils, and 10 pF at the module's end of the output filter, where the module's pad adds about 5 pF. If those tracks or pads change, run `rf/board_extract.py` and `rf/board_rf.py` again. Results: `rf/README.md`.

## Coupler DC1 (`tv:Coupler_30dB`)
22 mm long, 1.2 mm gap, 0.8 mm sense line beside the 2.8 mm main line.
- Terminate both sense ends in **137 ohm**, not 49.9. With 49.9 ohm the directivity is only about 7 dB and a perfect load reads about 2.75:1.
- With 137 ohm: about -30 dB, directivity about 31 dB (27 to 31 dB over the board and etching tolerances tried).
- True 1.5:1 reads 1.4 to 1.6. True 3:1 reads 2.8 to 3.3. Diode error makes low SWR readings less exact than this.

## Antenna relay K1
A G2RL-2 isn't an RF relay. If its contacts look like 10 to 20 nH, SWR through it is 1.2 to 1.44. About 2.2 to 3.3 pF each side brings that to about 1.1. C73 and C74 are pads for this. Leave them empty, measure, then fit.

## Isolation
Net gain at 144 MHz from the first filter to the antenna is about 65 dB. Keep the first filter and amplifier under the shield, at the far end from the output filter, with an unbroken ground between.

## Receive path, revision 1.1 (2027-01-01)
Calculated. Details and the options compared: `rf/README.md`, `rf/rx_options.py`.
- Input: L21 100 nH to ground, C91 8.2 pF, L20 68 nH, C92 18 pF, then C31 22 pF into U4. About -15 dB at 28 MHz and -38 dB at 7 MHz, so an HF transmitter nearby can't overdrive U4, and the antenna has a DC path to ground in receive.
- After the mixer U5: R59 (51 ohm) in series with L22 and C100 to ground soaks up 116 MHz and the sum frequency. L13 and C101 in series pass 28 MHz to U15.
- U15 (GVA-84+, 24 dB) works to 7 GHz. Keep its two ground pins and tab on the top ground with vias close by, and C105 and the pad right at its output. C105 sits over the LO_TX stripline, with unbroken ground between them.
- R10 to R12 (16 dB) give U15 and the radio a steady 50 ohms. U15 can give the radio at most about +6 dBm.
- Gain 23 dB, input IP3 about -8 dBm.

## Mixer spur
With a 116 MHz oscillator, 2LO-3IF and 5IF both cross the wanted signal at 145.000 MHz (IF 29.000). At 144.2 MHz the 2LO-3IF product lands at 147.4 MHz, inside the filters. Measure these. If they are too strong, lower the drive into the TX mixer.

## Placement (started, branch `board-layout`)
Made by `hardware/scripts/layout.py`. Coordinates are mm from the left edge (x) and the front edge (y).
- Stackup: JLCPCB JLC04161H-7628, 1.6 mm. F.Cu 1 oz, prepreg 0.21 mm (er 4.4), In1 0.5 oz, core 1.065 mm, In2 0.5 oz, prepreg, B.Cu 1 oz. In1 is ground, In2 slow signals and power.
- Inner copper is only 0.5 oz, so the 15 A path stays on the outer layers.
- Shield walls 57.4 x 113 mm at the left (x 5.2 to 62.6, y 21.2 to 134.2), cut from blank copper-clad board on a 4 mm ground strip. TX filter 1 and the TX mixer are at its front end, farthest from the output filter and antenna. RX filter 3 is at its rear end.
- Each bandpass filter has its coils alternately above and below the signal line, with the trimmer opposite each coil. This doubles the spacing between neighbouring coils and cuts their coupling.
- LO_TX and LO_RX leave the splitter (just inside the shield, over J3) as In2 striplines, between the In1 and bottom-layer grounds, so they never cross the IF lines on top.
- Rear edge, left to right: TX IN (J1), RX OUT (J2), LO (J3), PTT, Powerpole, antenna, fan. The antenna wire's hole is right beside relay K1's antenna contact.
- The antenna wire and its two ground braids (12 or 14 AWG, 1/4 in tinned) stay as short as the jack allows, about 20 mm. The braids solder straight to the top ground, with vias to the planes. +12 V, +5 V and FAN_FORCE cross under the wire on In2, just behind its pad. The top, In1 and bottom grounds are all unbroken there, so the wire never sees them.
- No tracks run under the output coils L16 and L17, only ground. The main 7805's +5 V goes behind the antenna pad and up the left of K1 on In2. F2's feed to the power switch crosses under the module's output lead on In2 (y 68.95), with In1 ground between them.
- The outer 3.4 mm of both side edges, where the case's slot rails rub, has only ground on the top and bottom (rule areas `case rail ...`, checked by the `.kicad_dru`). +12 V, FAN_N and F2's feed run there on In2 at the right. TX IN goes up the left inside the shield area on In2 (x 9.1), and PTT_N runs on In2 at x 2.2.
- K1 lies on its side (rotated 90). That is the only way round where the antenna, TX and RX lines don't cross.
- The 50 W path: module output, low-pass column at the right edge (x 126), coupler DC1, K1's NO contact. Inner layers are cleared under all of it (rule areas `rf-clear ...`) and under the three bandpass filters.
- TX_DRV reaches module pin 1 from the rear side: there are ground pins on both sides of it.
- The sensor and switch windows are 2.5 mm shorter than in the 3D model, which ran them into the module window.
- The module window splits the board in two. Slow signals cross on In2 under the right side of the shield can. Behind the module (x 64 to 118) is only the 15 A path and what sits on it: fuse F1 between the shield and K1, TVS D3, C54, shunt R18 with the INA226 right beside it, and the 2 A fuse F2 to the power switch.
- The rest is at the front, ahead of the shield: sequencer, TX/RX switching and the SWR trip at the left, buffers U13 next to the XIAO, the comparators U10 between the XIAO and the sensor window, the bias circuit and RV1 ahead of the windows, and the XIAO's own 7805 in the third window. The main 7805 (in its own window) and the fan driver are at the rear right.
- The output low-pass column is at x 127.5. The 50 W line drops straight off the module lead (ground leads 1.4 mm either side), then turns 45 degrees into the column.
- K2 lies with its contacts toward K1. The RX input filter sits inside the shield, just ahead of U4.

## Routing (`hardware/scripts/route.py`)
- Shield can: a 1.2 mm ground ring on F.Cu with no solder mask, vias every 3 mm. Every line that crosses it goes under on In2, so the can needs no notches.
- 50 W path 2.8 mm on F.Cu. The 15 A path is 7 mm (about 10 A for a 20 C rise on 1 oz), on F.Cu only. The wide runs stop short of the shunt so the Kelvin pick-offs are at the pads.
- A ground via beside every surface-mount ground pad; stitching vias every 4 mm, and every 2 mm along both sides of the 50 W line (the via fence).
- Freerouting does the rest on F.Cu and In2 only. Its output is correct but untidy, and it doesn't know RF. Check the RF lines inside the shield before ordering: they should be short and straight between the parts.

## ESP32 near the RF (research notes)
- The XIAO ESP32S3 makes its 3.3 V with an SGM6029 buck running near 4 MHz (1.5 MHz in power-save). Its 7th harmonic is about 28 MHz, right on the IF. It is placed at the front centre (U12 at x 78, y 15), outside the shield and about 40 mm from the 50 W column. Keep its supply and signal lines away from the IF and LO lines, and filter them where they leave it.
- The RX amplifier U4 (PGA-103+) works up to 4 GHz and had no filter in front of it. A Wi-Fi antenna on the rear plate, next to the SO-239, could have fed 2.4 GHz into it. Done (owner, 2026-12-30): the Wi-Fi jack is on the front plate, and a low-pass sits in front of U4. It was 10 pF, 56 nH, 10 pF; revision 1.1 changed it to the values under "Receive path". With ideal parts it is over 50 dB down at 2.44 GHz; real parts will give less, perhaps 30 to 40 dB.
- 100 pF to ground at each XIAO pin that runs to the protection circuits (INHIBIT, FAN_FORCE, MON_TX, MON_SEQ, MON_BIAS), right at the pins. Done: each cap sits between its pin and the ground strip round the XIAO, so its ground end is on the strip.
- The XIAO is soldered flat with a ground strip round three sides, ready for a shield can (owner, 2026-12-30). Its USB cable, if left plugged in, is an antenna into the box: use a clip-on ferrite.
- Espressif's ESP32-S3 layout guide: keep every layer clear of copper under the antenna connector. The XIAO's U.FL is near the board's bottom-left corner. Route its lead away from the coils.
- A via fence every 1/20 wavelength is about 55 mm at 144 MHz, so it is loose there. Space the vias about 5 mm along the 50 W line anyway, for the harmonics.

## Still to do
Tidy the autorouted tracks if wanted, set the outline from the real case, and a review by someone with RF experience.
