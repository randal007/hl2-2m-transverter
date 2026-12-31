# Heat model (2026-12-31)

`uv run --with numpy --with scipy python heat.py`. Module, 4.5 mm block, 1.5 mm case wall, 3 mm heatsink base, 24 fins and the 140 mm fan, with sizes from `cad/project`. Output: `results.txt`. Calculated, not measured: the case and heatsink are typical sizes, and airflow and paste thickness are assumptions.

Mitsubishi's limits for the module: case 100 C at most, under 90 C for long life, output transistor 175 C at most.

- 50 W, key held down, 25 C room: module 77 C, sensor 57 C, output transistor about 111 C. At 35 C: 87, 67 and 121 C.
- FT8 at 50 W, 25 C: module 64 C at most.
- **The module runs about 20 C hotter than the sensor.** With a dead fan the 74 C cutoff acts after about 4 minutes, with the module at 93 C. If only the 85 C switch works, the module reaches 104 C.
- **Paste matters most.** With three times the paste resistance the module is about 38 C hotter than the sensor, and reaches 110 C before the cutoff. The cutoff can't see that, so stage 14 of the build guide compares the module's base with TEMP: about 12 C is expected, 29 C with bad paste, redo it over 18 C.
- A 5 mm heatsink base would only save about 3 C.

`rf/stress.py`: with the worst antenna fault and no SWR trip, the output filter sees at most 195 V peak at 50 W and 246 V at 80 W. The capacitors are rated 500 V.
