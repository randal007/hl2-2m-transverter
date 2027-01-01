# RF calculations

Calculated, not measured. Output of the 2026-12-31 runs (receive part 2027-01-01): `board-results.txt`.

- `board_extract.py` (KiCad's Python) writes `board_rf.json` from the board; `board_rf.py` then runs the bandpass and output filters with the real tracks, pads and coil positions. `coils.py`: coil inductance and coupling. `leak.py`: output coils back into the first filters. `levels.py`: drive into the module, receive performance. `output_filter_options.py`: values for the output filter.
- Assumed: 1.2 nH from each coil to ground, 0.35 pF inside each coil, coil Q 110, 0.6 nH in each capacitor. The bandpass result was repeated with 30 % less and 30 % more stray copper.

## Found and fixed 2026-12-31 (owner: "Yes")
- **Bandpass filters:** the board's own copper uses up the trimmers' range. With 39 nH coils they sit at minimum on 99 to 100 % of simulated boards, and the loss at the band edge is 2.2 to 7.3 dB instead of 1.9. Fixed: the 15 pF capacitors (C2, C8, C17, C23, C37, C43) are now 12 pF, and the 20 pF ones (C5, C20, C40) 15 pF. Now the loss is 1.8 to 2.0 dB, the trimmers average 5.5 pF, and about 5 % sit at minimum. With 30 % more stray copper than calculated about half would, and stretching the coils to 5.5 or 6 mm brings them back.
- **Output filter:** the module's output pad lies over the first inner ground and adds about 5 pF. With 15 pF there, the match was about 10 to 14 dB and the loss 0.5 to 0.8 dB. Fixed: C64 and C65 are 10 pF and the coils 60 nH (10 mm long instead of 9). Now the match is 22 to 29 dB, the loss 0.30 to 0.36, the 2nd harmonic 37 dB down and the 3rd 57.
- **Drive:** +15 dBm typical with the radio at +17, spread +13 to +17. The module's +20 limit isn't reached unless the radio gives well over +20.
- **Leak:** without the shield, the output coils' leak into filter 1 is only about 14 dB short of oscillation. The shield is needed.
- **Receive (revision 1.1):** about 23 dB gain. Total noise figure 3.2, 2.0, 1.8 and 1.7 dB with the HL2's LNA gain at 20, 25, 30 and 40. Revision 1 had 12 dB gain and 9.7, 5.2, 3.8 and 3.3 dB.

## Receive changes for revision 1.1 (2027-01-01)
`rx_options.py`, output in `rx-options.txt`. Calculated, not measured. The ideas came from Q5 Signal's L144-28M (manual with schematic: http://q5signal.com/image/catalog/L144-28Mr1A.pdf).
- **The 10 dB assumed for the radio before was too good.** IN3OTD's graph of an HL2 beta 2 near 30 MHz reads about 12 dB at LNA gain 40, 13 at 30, 15.5 at 25, 21.5 at 20. With that, revision 1 had 3.3, 3.8, 5.2 and 9.7 dB in total, not 2.7.
- **28 MHz amplifier, then 16 dB of attenuation.** U15 is a GVA-84+ (24.1 dB, 108 mA at 5 V). Input IP3 is -7.9 dBm against -6.4. The HL2 overloads about 11 dB sooner at the same LNA gain, so run its LNA gain at 20 to 25. A PHA-13LN+ would be 0.1 to 0.2 dB better and 1 dB stronger but cost CA$46.60. A second 144 MHz amplifier is worse: -13.
- **Q5's network after the mixer** (R59, L22, C100, L13, C101): the mixer sees a good match at 116 and 260 MHz, where the old filter reflected everything. Parts within 5 % change the loss to 0.42 dB at most.
- **Receive input:** U4 had only a low-pass ahead of it, and both relays connect it to the antenna when the power is off. 125 W on HF picked up 30 dB down put +21 dBm on it, its absolute maximum. Now C91 8.2 pF, L20 68 nH, C92 18 pF, L21 100 nH to ground and C31 22 pF take 15 dB off at 28 MHz and 38 at 7. That costs 0.13 dB of noise and keeps the Wi-Fi filtering. L21 also drains static.
- **On the real copper** (`board_extract.py`, `board_rf.py`): filters 1, 2, 3 and the output filter give the same numbers as before, so the new parts beside filter 3 don't disturb it.
- Rejected: Q5's SAW filters (TA147FD, no stock found, 6.5 dB loss) and its output filter (ours plus the module's -35 dBc is about 72 dB).
