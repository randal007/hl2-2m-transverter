# SPICE runs of the control circuits (2026-12-31)

`python3 control.py` reads `transverter.kicad_sch` and runs the sequencer, module bias, heat cutoff, SWR trip, fan and supplies in ngspice. `python3 control.py swr R31=150k` tries another part value. Full output: `results.txt` (the design now) and `old-values.txt` (before the four values below changed).

These are calculated results with simplified models built from typical datasheet limits. Nothing has been measured. Rerun on 2027-01-01 for revision 1.1, whose receive amplifier U15 adds 108 mA to 5V RX: times moved by about 0.1 ms, and nothing behaves differently. The RF path, the board's copper and the ESP32 program are not included. The SWR runs assume that reflected power follows the bias voltage, and the reflected levels are examples.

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
R31 68k to 100k, C71 and C72 10 nF to 1 uF, C77 22 uF to 10 uF 25 V. The "Now" column also has R58 (added later, see the fault sweep), which makes the bias fall a little faster.

| | Before | Now |
|---|---|---|
| Bad antenna, typical parts: time biased | 14 to 79 % | 5 to 12 % |
| Bad antenna: bias under 3 V after | 7.5 to 13 ms | 2.9 to 6.4 ms |
| Key-up, bias off before the relay coil: typical / worst | 6 ms / 5 ms too late | 11 ms / 2.4 ms |
| Key-down, relay coil to bias: typical / worst | 31 ms / 11 ms | 44 ms / 17 ms |

The cost is about 12 ms more delay when keying. Don't hold PTT while a slowly rising supply is switched on: the bias can then come on before the relay has enough voltage, with either set of values.

## The PTT line shared with the HL2 (2026-12-31)
The HL2's EXTTR jack is an open-drain transistor with no pull-up of its own, and the IO board watches the same line through a Schottky diode and 10k to 3.3 V (read from both projects' schematics; DL1BZ's XPA125B controller for the same Pico shows the same diode and 10k from EXTTR). `python3 control.py line` puts that circuit on J5.

| Transverter | IO board sees, without D13 | with D13 |
|---|---|---|
| plugged in, SW1 off | 0.95 V: neither on nor off | 3.30 V, listening |
| plugged in, no supply | 0.91 V: neither on nor off | 3.30 V, listening |
| on, listening | 3.30 V | 3.30 V |
| sending | 0.23 V | 0.22 V, sending |

So D13, a BAT54, sits in the PTT line (owner, 2026-12-31). The keyed PTT pad now reads about 0.77 V instead of 0.52, and the bias and relay timing moves by 0.1 ms or so. 5V RX returns about 6 ms sooner.

## Fault sweep and power input (2026-12-31)

`python3 faults.py` fails every part one at a time (309 faults in revision 1.1: open, shorted, stuck, neighbouring pins bridged), with a normal key press, one that overheats and one into a bad antenna. Output: `faults.txt` (add `-v` to list the harmless ones too). `python3 power_in.py`: plugging in, bounce, reversed leads. Output: `power_in.txt`.

- 256 faults are harmless or just stop it working.
- **RV1's ground end going open** was the only fault found that leaves the bias on with neither heat cutoff able to remove it. Fixed the same day (owner: "Yes"): R58, 4.7k from VGG to ground, sits right at the module. With RV1's ground end open the bias now goes off after all, but about 7 ms after the relay lets go, and the drive is already off by then. R58 itself missing or open brings the old risk back, so the build guide checks it in stage 1.
- Q6, Q8 or R32 failing leaves the module biased with the key up. There is no drive then, and the 85 C switch still cuts it. The guide's stage 14 current check would show it.
- A 5 V regulator shorted from input to output, or U10 pins 3 and 4 bridged, puts about 12 V on the module's gate (its limit is 5.5 V). Nothing on the board stops that.
- The antenna relay not pulling in is caught by the SWR trip in about 21 ms.
- C71, C98 or R24 shorted, R33 shorted, RV2's ground end open or U8 dead quietly disables the SWR trip. Lines that say "SWR TRIP LOST ... no drive" are not real losses: with no drive there is nothing to trip on.
- Plugging into a live supply peaks at 13.8 to 16.4 V at the module (limit 17 V). The worst case tried, a car at 14.8 V with 5 m of lead, reaches 17.9 V. Connect with the supply off.
- Reversed leads: a supply that can't give well over 15 A won't blow the fuse, and D3 then heats up at 9 to 14 W.
