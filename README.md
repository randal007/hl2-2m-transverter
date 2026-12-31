# 2 m transverter for the Hermes Lite 2

Puts a [Hermes Lite 2](https://github.com/softerhardware/Hermes-Lite2) on the 2 m band. It turns the radio's 28 MHz signal into 144 MHz at about 50 W, and turns what it hears on 2 m back into 28 MHz. Everything sits on one circuit board in an extruded aluminum case, with hardware protection for heat and high SWR, and a small Wi-Fi monitor.

[![The transverter closed, with its fan on top, and opened to show the circuit board](docs/img/hero.jpg)](https://randal007.github.io/hl2-2m-transverter/model.html)

<p align="center">
<b><a href="https://randal007.github.io/hl2-2m-transverter/model.html">Turn it around in 3D</a></b> &nbsp;·&nbsp;
<b><a href="https://randal007.github.io/hl2-2m-transverter/antenna-jack.html">Antenna jack in 3D</a></b> &nbsp;·&nbsp;
<b><a href="https://randal007.github.io/hl2-2m-transverter/build-guide.html">Build guide</a></b> &nbsp;·&nbsp;
<b><a href="docs/schematic.pdf">Schematic</a></b> &nbsp;·&nbsp;
<b><a href="docs/rf.md">RF notes</a></b> &nbsp;·&nbsp;
<b><a href="hardware/order/ORDER.md">Parts and prices</a></b>
</p>

> [!WARNING]
> **This is a paper design. Nobody has built or measured one yet.** The board is laid out and passes KiCad's checks, but it still needs a review by someone with RF power experience. Please don't order boards from it yet.

## Build guide

How the circuit works, in plain words, and how to build it in small stages with a measurement at the end of each one. You don't need an RF background. Pick a section to jump straight to it.

| Learn | Build | Test and tune |
|---|---|---|
| [Start here](https://randal007.github.io/hl2-2m-transverter/build-guide.html#start) | [Test equipment](https://randal007.github.io/hl2-2m-transverter/build-guide.html#gear) | [Test points](https://randal007.github.io/hl2-2m-transverter/build-guide.html#points) |
| [Stay safe](https://randal007.github.io/hl2-2m-transverter/build-guide.html#safety) | [Build order at a glance](https://randal007.github.io/hl2-2m-transverter/build-guide.html#order) | [Tuning guide](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tuning) |
| [What this box does](https://randal007.github.io/hl2-2m-transverter/build-guide.html#big) | [All 18 build stages](https://randal007.github.io/hl2-2m-transverter/build-guide.html#build) | [When something's wrong](https://randal007.github.io/hl2-2m-transverter/build-guide.html#faults) |
| [RF in ten minutes](https://randal007.github.io/hl2-2m-transverter/build-guide.html#basics) | | [Your settings](https://randal007.github.io/hl2-2m-transverter/build-guide.html#record) |
| [The circuit, area by area](https://randal007.github.io/hl2-2m-transverter/build-guide.html#areas) | | |

<details>
<summary><b>The 18 build stages</b></summary>
<br>

| No power | Low power | In the case | Full power |
|---|---|---|---|
| 0. [Before you spend money](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s0)<br>1. [Look over the board as it arrives](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s1)<br>2. [Solder the small RF parts and the coils](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s2)<br>3. [Check the passive parts with the NanoVNA](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s3)<br>4. [Tune the three filters](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s4) | 5. [Power and control circuits](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s5)<br>6. [Prove the safety circuits](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s6)<br>7. [Output filter, SWR pickup and relays](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s7)<br>8. [Fit the three amplifiers](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s8)<br>9. [Fit the mixers and hear the band](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s9)<br>10. [Fit the monitor](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s10) | 11. [Shield walls, case and heatsink](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s11)<br>12. [Heat test, with real heat](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s12)<br>13. [Shield lid](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s13) | 14. [Power module and bias](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s14)<br>15. [High-SWR cutoff, at real power](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s15)<br>16. [Close it and check for harmonics](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s16)<br>17. [On the air](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s17) |

</details>

<details>
<summary><b>The 22 areas of the circuit</b></summary>
<br>

| | |
|---|---|
| 1. [Supply](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-power) | 13. [Antenna and receive relays](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-relays) |
| 2. [PTT input](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-ptt) | 14. [Receive input filter and amplifier](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-rxamp) |
| 3. [5 V transmit and receive switching](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-switch5) | 15. [Filter 3 (receive)](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-bpf3) |
| 4. [116 MHz splitter](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-lo) | 16. [Receive mixer and 28 MHz output](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-rxmix) |
| 5. [Transmit input and mixer](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-txmix) | 17. [Sequencer](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-seq) |
| 6. [Filter 1 (transmit)](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-bpf1) | 18. [Module bias](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-bias) |
| 7. [Transmit amplifier 1](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-amp1) | 19. [High-SWR cutoff](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-swr) |
| 8. [Filter 2 and its attenuator](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-bpf2) | 20. [Temperature sensor and cutoffs](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-temp) |
| 9. [Driver amplifier and test socket](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-driver) | 21. [Fan drive](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-fan) |
| 10. [Power module](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-pa) | 22. [Monitor](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-mon) |
| 11. [Output filter](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-lpf) | [The shield](https://randal007.github.io/hl2-2m-transverter/build-guide.html#shield) |
| 12. [SWR pickup](https://randal007.github.io/hl2-2m-transverter/build-guide.html#a-coupler) |  |

</details>

<details>
<summary><b>Tuning, one adjustment at a time</b></summary>
<br>

- [The three band-pass filters](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tune-bpf)
- [Output filter and relay](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tune-lpf)
- [Bias and output power (RV1)](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tune-bias)
- [High-SWR cutoff (RV2)](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tune-swr)
- [Drive level from the radio](https://randal007.github.io/hl2-2m-transverter/build-guide.html#tune-drive)

</details>

## The design

![Block diagram: transmit runs left to right through the mixer, filters and amplifiers to the antenna, receive comes back right to left](docs/img/signal-path.jpg)

| | |
|---|---|
| **Bands** | 28 MHz in and out, 144 to 148 MHz at the antenna |
| **Oscillator** | 116 MHz from the Hermes Lite 2 |
| **Power** | About 50 W, from a Mitsubishi RA80H1415M1 module rated for 80 W |
| **Supply** | 13.8 V on Anderson Powerpoles, 15 A fuse at the supply end |
| **Board** | Four layers, 139 x 146 mm, 1.6 mm thick |
| **Case** | Split extruded aluminum, 145 x 54 x 150 mm, with a 150 x 150 mm heatsink and a 140 mm fan |
| **Protection** | Bias cut at 75 °C, a separate 85 °C switch, and a high-SWR cutoff. All three are hardware |
| **Monitor** | XIAO ESP32S3: power, SWR, temperature, voltage and current over Wi-Fi. It can stop a transmission but can't start one. Firmware isn't written yet |

<table>
<tr>
<td width="50%"><a href="https://randal007.github.io/hl2-2m-transverter/model.html#board"><img src="docs/img/board.jpg" alt="The circuit board, with the copper shield walls round the small-signal side and the power module beside them"></a></td>
<td width="50%"><a href="https://randal007.github.io/hl2-2m-transverter/model.html#rear"><img src="docs/img/rear.jpg" alt="Rear of the case: antenna jack, 13.8 V, PTT and three SMA jacks"></a></td>
</tr>
<tr>
<td align="center">The board. The mixers and filters sit inside the copper shield.</td>
<td align="center">The rear: antenna, power, PTT and the three cables to the radio.</td>
</tr>
</table>

<p align="center"><a href="https://randal007.github.io/hl2-2m-transverter/antenna-jack.html"><img src="docs/img/antenna-jack.jpg" width="620" alt="Close-up of the SO-239 antenna jack, wired to the board with a short copper wire and two ground braids"></a><br>
<sub>How the antenna jack is wired. Click it to turn it around.</sub></p>

<p align="center"><img src="docs/img/end-plates.jpg" width="620" alt="Front plate outside, rear plate outside, and rear plate inside with its bare copper edge"><br>
<sub>The end plates are circuit boards with ground copper on both faces, so they shield the box: front, rear, and the rear one's inside.</sub></p>

<p align="center"><a href="https://randal007.github.io/hl2-2m-transverter/model.html#apart"><img src="docs/img/apart.jpg" width="620" alt="The transverter pulled apart into its layers: case, shield lid, board, end plates, heatsink, fan and guard"></a><br>
How it goes together, shown upside down, the way it sits on the bench while you work on it.</p>

The pictures are renders of the CAD model. The case, heatsink and some connectors are still typical sizes, to be checked against real parts.

## What's left

- [x] Choose and price the hand-soldered parts ([order sheet](hardware/order/ORDER.md))
- [ ] Measure the real case, Powerpole and power switch
- [ ] Prove the Hermes Lite 2's 116 MHz output ([stage 0](https://randal007.github.io/hl2-2m-transverter/build-guide.html#s0))
- [ ] Review by someone with RF power experience
- [ ] Order boards, then build and measure the first one
- [ ] Monitor firmware

If you know RF power design and see something wrong, please [open an issue](https://github.com/randal007/hl2-2m-transverter/issues).

## What's in here

| Folder | What it holds |
|---|---|
| [`hardware/`](hardware/README.md) | KiCad 10 project, footprints, factory files and the scripts that made them |
| [`docs/`](docs) | Build guide, 3D model, schematic, [RF notes](docs/rf.md) and [board review](docs/pcb-review-2026-12-30.md) |
| [`cad/`](cad) | Source of the 3D model and a viewer for the routed board |
| [`rf/`](rf) | Filter, coupler and power calculations |
| [`CLAUDE.md`](CLAUDE.md) | Project state and the decisions behind it |

Designed with help from [Claude Code](https://claude.com/claude-code).

## Before you build or transmit

50 W at 144 MHz can burn you, and the power switch doesn't disconnect the amplifier. Read [Stay safe](https://randal007.github.io/hl2-2m-transverter/build-guide.html#safety) first. You need an amateur licence to transmit, and in some countries a higher class to build your own transmitter.

## Licence

Copyright © 2026 Randal Warren, VE7NHW. Licensed under the [CERN Open Hardware Licence v2, Strongly Reciprocal](LICENSE) (CERN-OHL-S-2.0).

In short: you may build it, change it, share it and sell it. If you share a changed version, or pass on hardware made from one, keep the credit and the notices, say what you changed, and share your complete changed files under this same licence. The [NOTICE](NOTICE) and [LICENSE](LICENSE) files are what counts, not this summary.
