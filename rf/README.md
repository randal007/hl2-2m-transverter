# RF calculations

Calculated, not measured. Output of the 2026-12-31 runs: `board-results.txt`.

- `board_extract.py` (KiCad's Python) writes `board_rf.json` from the board; `board_rf.py` then runs the bandpass and output filters with the real tracks, pads and coil positions. `coils.py`: coil inductance and coupling. `leak.py`: output coils back into the first filters. `levels.py`: drive into the module, receive performance. `output_filter_options.py`: values for the output filter.
- Assumed: 1.2 nH from each coil to ground, 0.35 pF inside each coil, coil Q 110, 0.6 nH in each capacitor. The bandpass result was repeated with 30 % less and 30 % more stray copper.

## Found 2026-12-31, nothing changed yet
- **Bandpass filters:** the board's own copper uses up the trimmers' range. With 39 nH coils they sit at minimum on 99 to 100 % of simulated boards, and the loss at the band edge is 2.2 to 7.3 dB instead of 1.9. Either stretch the coils to about 33 to 35 nH (6.5 to 7 mm long), or change the 15 pF capacitors to 12 and the 20 pF ones to 15.
- **Output filter:** the module's output pad lies over the first inner ground and adds about 5 pF. As drawn, the match is about 10 to 14 dB and the loss 0.5 to 0.8 dB (ideal: 20 dB or better and 0.3). C64 and C65 at 10 pF with 60 nH coils (10 mm long) gives 23 to 29 dB.
- **Drive:** +15 dBm typical with the radio at +17, spread +13 to +17. The module's +20 limit isn't reached unless the radio gives well over +20.
- **Leak:** without the shield, the output coils' leak into filter 1 is only about 14 dB short of oscillation. The shield is needed.
- **Receive:** about 12 dB gain, 2.7 dB total noise figure with a radio of 10 dB.
