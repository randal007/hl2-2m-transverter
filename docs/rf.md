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

## Still to do
Placement, routing, KiCad DRC, and a review by someone with RF experience.
