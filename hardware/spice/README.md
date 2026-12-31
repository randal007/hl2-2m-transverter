# SPICE runs of the control circuits (2026-12-31)

`python3 control.py` reads `transverter.kicad_sch` and runs the sequencer, module bias, heat cutoff, SWR trip, fan and supplies in ngspice. `python3 control.py swr R31=150k` tries another part value. Full output: `results.txt` (the design now) and `old-values.txt` (before the four values below changed).

These are calculated results with simplified models built from typical datasheet limits. Nothing has been measured. The RF path, the board's copper and the ESP32 program are not included. The SWR runs assume that reflected power follows the bias voltage, and the reflected levels are examples.

## Worked as intended
- Switching on, fast or slow, with PTT released: the bias stays at 0 V. If SW1 closes onto a live supply the relay can click once, for about 15 ms, without any bias.
- The bias cut at 74 C (71 to 77 C with the 5 V rail from 4.8 to 5.2 V). Fan on at 46 C, off at 37 C.
- The bias goes to 0 V with the sensor missing, shorted to ground or shorted to 5 V, with the 85 C switch open, and with the ESP32's INHIBIT high.
- 5V TX and 5V RX were never on together, in 300 random patterns of fast or chattering keying.
- The build guide's readings for stages 5 and 6, with the temporary 2.2 k resistors.

## Problems found, and fixed the same day (owner, 2026-12-31)
1. **The SWR trip chatters.** The schematic said it shuts off and retries about 35 ms later. In the simulation U8 let go as soon as the bias dips, before C76 is empty, so the bias came back every 15 to 25 ms. With a bad antenna the module was biased 14 to 79 % of the time.
2. **The bias fades slowly.** C77 (22 uF) took 7 to 13 ms to fall below 3 V after any cutoff. With every part at its bad limit, on key-up the relay coil lets go up to 5 ms before the bias is off. The drive amplifiers are off by then (2.4 ms), so little or no RF is expected.
3. **The bias can come on early.** With every part at its bad limit it comes on 11 ms after the relay coil. K1 may take up to 15 ms to operate.

## The fix: four values, no change to the copper
R31 68k to 100k, C71 and C72 10 nF to 1 uF, C77 22 uF to 10 uF 25 V.

| | Before | Now |
|---|---|---|
| Bad antenna, typical parts: time biased | 14 to 79 % | 5 to 11 % |
| Bad antenna: bias under 3 V after | 7.5 to 13 ms | 3.6 to 6.3 ms |
| Key-up, bias off before the relay coil: typical / worst | 6 ms / 5 ms too late | 10 ms / 1.5 ms |
| Key-down, relay coil to bias: typical / worst | 31 ms / 11 ms | 44 ms / 17 ms |

The cost is about 12 ms more delay when keying. Don't hold PTT while a slowly rising supply is switched on: the bias can then come on before the relay has enough voltage, with either set of values.
