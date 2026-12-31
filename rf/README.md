# RF calculations

Calculated, not measured. Output of the 2026-12-31 runs: `board-results.txt`.

- `board_extract.py` (KiCad's Python) writes `board_rf.json` from the board; `board_rf.py` then runs the bandpass and output filters with the real tracks, pads and coil positions. `coils.py`: coil inductance and coupling. `leak.py`: output coils back into the first filters. `levels.py`: drive into the module, receive performance. `output_filter_options.py`: values for the output filter.
- Assumed: 1.2 nH from each coil to ground, 0.35 pF inside each coil, coil Q 110, 0.6 nH in each capacitor. The bandpass result was repeated with 30 % less and 30 % more stray copper.

## Found and fixed 2026-12-31 (owner: "Yes")
- **Bandpass filters:** the board's own copper uses up the trimmers' range. With 39 nH coils they sit at minimum on 99 to 100 % of simulated boards, and the loss at the band edge is 2.2 to 7.3 dB instead of 1.9. Fixed: the 15 pF capacitors (C2, C8, C17, C23, C37, C43) are now 12 pF, and the 20 pF ones (C5, C20, C40) 15 pF. Now the loss is 1.8 to 2.0 dB, the trimmers average 5.5 pF, and about 5 % sit at minimum. With 30 % more stray copper than calculated about half would, and stretching the coils to 5.5 or 6 mm brings them back.
- **Output filter:** the module's output pad lies over the first inner ground and adds about 5 pF. With 15 pF there, the match was about 10 to 14 dB and the loss 0.5 to 0.8 dB. Fixed: C64 and C65 are 10 pF and the coils 60 nH (10 mm long instead of 9). Now the match is 22 to 29 dB, the loss 0.30 to 0.36, the 2nd harmonic 37 dB down and the 3rd 57.
- **Drive:** +15 dBm typical with the radio at +17, spread +13 to +17. The module's +20 limit isn't reached unless the radio gives well over +20.
- **Leak:** without the shield, the output coils' leak into filter 1 is only about 14 dB short of oscillation. The shield is needed.
- **Receive:** about 12 dB gain, 2.7 dB total noise figure with a radio of 10 dB.
