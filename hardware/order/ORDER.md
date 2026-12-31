# Placing the orders

For one transverter. Prices read 2026-12-31 (mixers 2026-12-30), before shipping and tax. US$ converted at 1.4426 (Bank of Canada, 2026-12-30). `scripts/order.py` makes every file here.

**Don't pay for the main board yet.** These come first:
1. Someone with RF power experience reviews the design.
2. Buy the case and measure its inside, slots and screw holes. Both end plates and the board's width depend on it.
3. Buy the Powerpole contacts (1336G1), the power switch and the fuse holder, and lay them on a full-size paper print. The Powerpole and switch holes on the board are still guesses.

Buying the parts in order 2 first is a good way to do step 3.

## 1. Circuit boards: JLCPCB
Three separate boards. Upload each zip on its own, never the whole order folder in one zip. For a quote you only need the zips; the two CSV files are asked for later, on the assembly page. A quote costs nothing.

| | Main board | Front plate | Rear plate |
|---|---|---|---|
| File | `jlcpcb_main_board.zip` | `jlcpcb_front_plate.zip` | `jlcpcb_rear_plate.zip` |
| Layers | 4 | 2 | 2 |
| Size | 139.1 x 146.1 mm | 145 x 54 mm | 145 x 54 mm |
| Quantity | 5 | 5 | 5 |
| Thickness | 1.6 mm | 1.6 mm | 1.6 mm |
| Color | Green | Black, white lettering | Black, white lettering |
| Finish | Lead-free HASL | Lead-free HASL | Lead-free HASL |
| Copper | 1 oz outside, 0.5 oz inside | 1 oz | 1 oz |
| Stackup | JLC04161H-7628 | - | - |
| Mark on PCB | Remove Mark | Remove Mark | Remove Mark |
| Assembly | Yes, see below | No | No |

Assembly of the main board:
1. Turn on PCB Assembly: **Economic**, **top side**, quantity **2** (the minimum). Turn on **Confirm Parts Placement** (US$0.45).
2. If it offers edge rails added by JLCPCB, take them. Q10, C85 and D12 sit 0.7 to 1.2 mm from the front edge.
3. Upload `jlcpcb_bom.csv` and `jlcpcb_cpl.csv`.
4. All 31 lines should be ticked and say Basic. (On 2026-12-31 an earlier list did. The board and the list both changed several times later that day, so start the quote again with the new `jlcpcb_main_board.zip`, `jlcpcb_bom.csv` and `jlcpcb_cpl.csv`. The end plates are unchanged.) An Extended one would add US$3.07.
5. In the preview, the pink pin 1 dot must sit beside the board's white triangle on every Q and on U8, and the minus end of D9, D11 and D12 on the pad marked by the closed end of the white outline. Checked and right on 2026-12-31, after `scripts/jlc.py` was changed to turn the Qs and U8 the way JLCPCB draws them.
6. If the quote switches to Standard assembly, stop. It costs far more.

Fixed assembly fees: US$8.18 setup and US$1.53 stencil, plus under US$1 of solder joints. 

JLCPCB's live quote, 2026-12-31, before shipping and tax:

| | Price |
|---|---|
| Main board, five bare | C$62.04 |
| Fitting the parts on two of them, parts included (quoted with 122, now 120) | C$22.17 |
| Front plate, five | C$13.10 |
| Rear plate, five | C$13.10 |
| **Boards and assembly** | **C$110.41** |

Shipping was estimated at C$36.76 for each quote on its own (UPS Worldwide Express).

## 2. DigiKey, CA$199.74
Upload `1_digikey.csv` to a list on digikey.ca (My Lists), and match the columns if it asks. 53 lines, in stock when checked. Low stock: 15 pF high-Q (47 left, you need 4), 1N5711W (7 left).

## 3. LCSC, about CA$38.81 (US$26.90)
Upload `2_lcsc.csv` to LCSC's BOM tool. Two ADE-1+ mixers, three PGA-103+, one INA226, one LM35DT. DigiKey doesn't have them, or charges far more.

## 4. Two single items, about CA$109.48
- **RA80H1415M1** module: RF Parts, US$69.91, in stock. Buy it last, after the board has passed its low-power tests.
- **NKK M2012SS1W30** power switch: out of stock at DigiKey, not found at Mouser. Powell Electronics listed 162 at US$5.98.

**Total for the electronics: about CA$348**, or about **CA$458** with the JLCPCB boards and assembly, before shipping and tax.

## 5. Not priced yet
Case 145 x 54 x 150 mm, heatsink 150 x 150 x 25 mm (AliExpress), aluminum bar 25 x 4.5 x 150 mm, blank copper-clad board 150 x 150 mm, 0.8 and 1.2 mm enamelled wire, 12 or 14 AWG copper, 1/4 in tinned braid, 0.3 mm copper sheet, U.FL to SMA lead and 2.4 GHz antenna, fan guard, screws and feet, thermal paste, supply wire with 30 A Powerpole contacts and an in-line fuse holder. You already have the 140 mm fan.

C73 and C74 (2.2 pF) are only for tuning and were out of stock everywhere. Leave them off.

## DigiKey or Mouser?
| | DigiKey | Mouser |
|---|---|---|
| The 48 lines both had | CA$162.02 | about CA$156.64 |
| Missing | PGA-103+, LM35DT, mixers, switch | Trimmers, 15 pF high-Q (12 pF and 10 pF high-Q not checked), 1N5711W, INA226, mixers, switch |

Mouser is 3 % cheaper but lacks the trimmers, so it would need a DigiKey order as well. Mouser's site couldn't be read directly: its prices come from OEMsTrade, which shows a plain $ taken here as US$. Every line is in `parts_to_buy.csv`, and both full carts are in the `compare_` files.

## Don't mix these up
- **SW2** must be normally closed and OPEN at 85 C: F20A08505ACFA06E or 67L085. The F20**B** and 67**F** types close when hot and would leave the backup heat cutoff useless.
- **F1** is 178.616**4**, two pins. 178.6165 has four and won't fit.

## Ways to bring it down
- **SMA jacks, about CA$29 off.** DigiKey has the RF Solutions CON-SMA-EDGE-S at about CA$4.14 instead of 13.71. Its legs may not reach the pads, and its drawing couldn't be opened. If they don't, wider pads would be a small change to the board.
- Nothing that was out of stock needed a costlier part, so no other redesign pays off.
