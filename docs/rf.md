# RF review, one-board version

Calculated, not measured. Scripts are in `rf/`.

## Board
Four layers, 1.6 mm FR-4: signal, solid ground, slow signals and power, ground.
- Milliwatt lines: about 0.35 mm wide over the ground 0.2 mm below.
- 50 W lines: 2.8 mm wide, with the two inner layers cleared underneath so the bottom layer is their ground (about 1.5 mm). Fence with vias.
- Also clear the inner layers under the output-filter coils and capacitors, and under the bandpass resonators. A 3 x 3 mm pad only 0.2 mm above ground adds roughly 1.7 pF.

## Coupler DC1 (`tv:Coupler_30dB`)
22 mm long, 1.2 mm gap, 0.8 mm sense line beside the 2.8 mm main line.
- Terminate both sense ends in **137 ohm**, not 49.9. With 49.9 ohm the directivity is only about 7 dB and a perfect load reads about 2.75:1.
- With 137 ohm: about -30 dB, directivity about 31 dB (27 to 31 dB over the board and etching tolerances tried).
- True 1.5:1 reads 1.4 to 1.6. True 3:1 reads 2.8 to 3.3. Diode error makes low SWR readings less exact than this.

## Antenna relay K1
A G2RL-2 isn't an RF relay. If its contacts look like 10 to 20 nH, SWR through it is 1.2 to 1.44. About 2.2 to 3.3 pF each side brings that to about 1.1. C73 and C74 are pads for this. Leave them empty, measure, then fit.

## Isolation
Net gain at 144 MHz from the first filter to the antenna is about 65 dB. Keep the first filter and amplifier under the shield, at the far end from the output filter, with an unbroken ground between.

## Mixer spur
With a 116 MHz oscillator, 2LO-3IF and 5IF both cross the wanted signal at 145.000 MHz (IF 29.000). At 144.2 MHz the 2LO-3IF product lands at 147.4 MHz, inside the filters. Measure these. If they are too strong, lower the drive into the TX mixer.

## Placement (started, branch `board-layout`)
Made by `hardware/scripts/layout.py`. Coordinates are mm from the left edge (x) and the front edge (y).
- Stackup: JLCPCB JLC04161H-7628, 1.6 mm. F.Cu 1 oz, prepreg 0.21 mm (er 4.4), In1 0.5 oz, core 1.065 mm, In2 0.5 oz, prepreg, B.Cu 1 oz. In1 is ground, In2 slow signals and power.
- Inner copper is only 0.5 oz, so the 15 A path stays on the outer layers.
- Shield can 58 x 112 mm at the left (x 5 to 63, y 21 to 133). TX filter 1 and the TX mixer are at its front end, farthest from the output filter and antenna. RX filter 3 is at its rear end.
- Each bandpass filter has its coils alternately above and below the signal line, with the trimmer opposite each coil. This doubles the spacing between neighbouring coils and cuts their coupling.
- LO_TX and LO_RX leave the splitter (just inside the shield, over J3) as In2 striplines, between the In1 and bottom-layer grounds, so they never cross the IF lines on top.
- Rear edge, left to right: TX IN (J1), RX OUT (J2), LO (J3), PTT, Powerpole, antenna, fan. The antenna strap sits right under relay K1's antenna contact.
- K1 lies on its side (rotated 90). That is the only way round where the antenna, TX and RX lines don't cross.
- The 50 W path: module output, low-pass column at the right edge (x 126), coupler DC1, K1's NO contact. Inner layers are cleared under all of it (rule areas `rf-clear ...`) and under the three bandpass filters.
- TX_DRV reaches module pin 1 from the rear side: there are ground pins on both sides of it.
- The sensor and switch windows are 2.5 mm shorter than in the 3D model, which ran them into the module window.
- Not placed yet: the power, protection and monitor circuits. They wait to the right of the board.

## ESP32 near the RF (research notes)
- The XIAO ESP32S3 makes its 3.3 V with an SGM6029 buck running near 4 MHz (1.5 MHz in power-save). Its 7th harmonic is about 28 MHz, right on the IF. It is placed at the front centre (U12 at x 78, y 15), outside the shield and about 40 mm from the 50 W column. Keep its supply and signal lines away from the IF and LO lines, and filter them where they leave it.
- The RX amplifier U4 (PGA-103+) works up to 4 GHz and has no filter in front of it. A Wi-Fi antenna on the rear plate, next to the SO-239, could feed 2.4 GHz into it. Suggest putting the Wi-Fi antenna on the front plate, and adding a small low-pass (about 300 MHz) in front of U4. These are schematic changes for the owner to decide.
- Suggest 100 pF to ground at each XIAO pin that runs to the protection circuits, to keep RF out of them.
- Espressif's ESP32-S3 layout guide: keep every layer clear of copper under the antenna connector. The XIAO's U.FL is near the board's bottom-left corner. Route its lead away from the coils.
- A via fence every 1/20 wavelength is about 55 mm at 144 MHz, so it is loose there. Space the vias about 5 mm along the 50 W line anyway, for the harmonics.

## Still to do
Place the remaining circuits, route, fence the 50 W line, and a review by someone with RF experience.
