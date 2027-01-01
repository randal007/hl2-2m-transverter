#!/usr/bin/env python3
"""Builds everything needed to place the orders. Run from hardware/: python3 scripts/order.py (needs kicad-cli for the board files; --no-boards skips them).
Prices were read on 2026-12-31. DigiKey: digikey.ca, CA$. Mouser: from OEMsTrade's listing of Mouser stock, which shows a plain $, taken as US$.
Everything is per ONE finished transverter, with a few spares of the tiny parts."""
import csv, os, subprocess, sys, zipfile
FX, FXDAY = 1.4426, 'Bank of Canada, 2026-12-30'
O = 'order'; os.makedirs(O, exist_ok=True)
# value, references, needed, buy, maker's part | DigiKey: number, stock, price at 1, at 10 | Mouser: number, stock, price at 1, at 10 | note
# None = not sold or none in stock there
L = [
 ('8.2 pF C0G 0805', 'C1 C10 C16 C25 C36 C45 C91', 7, 10, 'C0805C829D5GACTU', ('399-C0805C829D5GACTUCT-ND', 27356, .50, .284), ('80-C0805C829D5G', 24994, .33, .189), ''),
 ('12 pF C0G 0805', 'C2 C8 C17 C23 C37 C43', 6, 10, 'C0805C120J5GACTU', ('399-C0805C120J5GACTUCT-ND', 116293, .26, .138), None, 'Mouser not checked'),
 ('15 pF C0G 0805', 'C5 C20 C40', 3, 5, 'C0805C150J5GACTU', ('399-C0805C150J5GACTUCT-ND', 22902, .24, .134), ('80-C0805C150J5GAC', 27343, .13, .072), ''),
 ('2.4 pF C0G 0805', 'C4 C7 C19 C22 C39 C42', 6, 10, '08051A2R4CAT2A', ('478-10821-1-ND', 7492, .39, .39), ('581-08051A2R4CAT2A', 8468, .26, .149), "DigiKey's price for 10 wasn't shown, so its price for 1 is used"),
 ('68 pF C0G 0805', 'C46 C47', 2, 3, 'C0805C680J5GACTU', ('399-C0805C680J5GACTUCT-ND', 10008, .29, .16), ('80-C0805C680J5G', 38451, .12, .071), ''),
 ('39 pF C0G 0805', 'C49', 1, 2, 'C0805C390J5GACTU', ('399-C0805C390J5GACTUCT-ND', 24894, .53, .303), ('80-C0805C390J5G', None, .12, .068), "Mouser's stock read as 7,507 once and 0 once"),
 ('18 pF C0G 0805', 'C92', 1, 2, 'C0805C180J5GACTU', ('399-C0805C180J5GACTUCT-ND', 65352, .24, .134), None, 'Read 2027-01-01. Mouser not checked. Price for 10 assumed'),
 ('1 nF X7R 0805', 'C99', 1, 2, 'C0805C102K5RACTU', ('399-C0805C102K5RACTUCT-ND', 729527, .24, .132), ('80-C0805C102K5R', 134233, .19, .109), 'Only for the drive test'),
 ('Trimmer 3-10 pF', 'C3 C6 C9 C18 C21 C24 C38 C41 C44', 9, 10, 'SGC3S100', ('2447-SGC3S100CT-ND', 8283, 2.78, 1.86), None, '10 cost less than 9'),
 ('10 pF 500 V high-Q 1111', 'C64 C65', 2, 3, 'GQM22M5C2H100JB01L', ('490-5508-1-ND', 2459, 1.97, 1.279), None, 'Mouser not checked'),
 ('15 pF 500 V high-Q 1111', 'C66 C67 C69 C70', 4, 5, 'GQM22M5C2H150JB01L', ('490-5510-1-ND', 47, 2.09, 1.356), None, 'Only 47 left at DigiKey'),
 ('18 pF 500 V high-Q 1111', 'C68', 1, 2, 'GQM22M5C2H180JB01L', ('490-5511-1-ND', 1581, 2.09, 1.356), ('81-GQM22M5C2H180JB1L', 703, 1.39, .901), ''),
 ('1000 uF 25 V', 'C54', 1, 1, 'EEU-FC1E102', ('P10278-ND', 7041, 2.24, 1.448), ('667-EEU-FC1E102', 9, 1.49, .943), 'Mouser had 9 left'),
 ('22 uF 35 V', 'C63', 1, 1, 'EEU-FC1V220', ('P11230-ND', 711, .62, .381), ('667-EEU-FC1V220', 6236, .39, .186), 'Leads 2.0 mm apart, holes 2.5 mm: spread them slightly'),
 ('47 uF 35 V', 'C82', 1, 1, 'EEU-FC1V470', ('P11232-ND', 5904, .74, .452), ('667-EEU-FC1V470', 4297, .48, .221), ''),
 ('470 nH 0805', 'L4 L8 L9', 3, 4, 'CW201212-R47J', ('CW201212-R47JCT-ND', 34423, .39, .324), ('652-CW201212-R47J', 7410, .26, .215), ''),
 ('330 nH 0805', 'L13 L22 L24', 3, 4, 'CW201212-R33J', ('CW201212-R33JCT-ND', 10055, .39, .324), ('652-CW201212-R33J', 7011, .26, .215), ''),
 ('100 nH 0805', 'L14 L15 L21', 3, 4, 'CW201212-R10J', ('CW201212-R10JCT-ND', 5555, .39, .324), ('652-CW201212-R10J', 1075, .26, .215), ''),
 ('68 nH 0805', 'L20', 1, 2, 'CW201212-68NJ', ('118-CW201212-68NJCT-ND', 5149, .39, .324), None, 'Read 2027-01-01 on the US site, US$0.26. The CA$ price is the one the rest of this series has'),
 ('10 uH 1210, 0.7 A', 'L18 L19 L23', 3, 3, 'LQH32PN100MN0L', ('490-5340-1-ND', 48985, .45, .372), ('81-LQH32PN100MN0L', 1272, .27, .219), 'Fan, ESP32 or U15 current only: under 0.4 A'),
 ('2 mOhm 1% 2512', 'R18', 1, 1, 'CSNL2512FT2L00', ('CSNL2512FT2L00CT-ND', 482, 1.08, .693), ('708-CSNL2512FT2L00', 529, .71, .45), ''),
 ('68 ohm 1% 0805', 'R10 R12', 2, 3, 'RC0805FR-0768RL', ('311-68.0CRCT-ND', None, .16, .061), None, 'Read 2027-01-01: DigiKey showed 20,430 in one place and none in another. If it has none, 68.1 ohm (RC0805FR-0768R1L) does the same job'),
 ('137 ohm 1% 0805', 'R22 R23', 2, 3, 'RC0805FR-07137RL', ('311-137CRCT-ND', 20262, .16, .061), ('603-RC0805FR-07137RL', 66189, .10, .018), ''),
 ('1.58 k 1% 0805', 'R39', 1, 2, 'RC0805FR-071K58L', ('311-1.58KCRCT-ND', 36479, .16, .061), ('603-RC0805FR-071K58L', 59476, .10, .018), ''),
 ('620 k 0805', 'R43 R45', 2, 3, 'RC0805FR-07620KL', ('311-620KCRCT-ND', 18778, .16, .061), ('603-RC0805FR-07620KL', 146745, .10, .018), ''),
 ('100 k 1206', 'R26', 1, 2, 'RC1206FR-07100KL', ('311-100KFRCT-ND', 170797, .18, .085), ('603-RC1206FR-07100KL', 792855, .10, .024), ''),
 ('Trimpot 1 k', 'RV1', 1, 1, '3296W-1-102LF', ('3296W-102LF-ND', 12139, 3.92, 3.261), ('652-3296W-1-102LF', 18087, 2.40, 2.01), ''),
 ('Trimpot 10 k', 'RV2', 1, 1, '3296W-1-103LF', ('3296W-103LF-ND', 25027, 4.06, 3.384), ('652-3296W-1-103LF', 17875, 2.43, 2.04), ''),
 ('BAT54 single SOT-23', 'D1 D2 D8 D10 D13', 5, 6, 'BAT54-TP / NSVBAT54LT1G', ('BAT54TPMSCT-ND', 32134, .21, .132), ('863-NSVBAT54LT1G', 93085, .34, .173), 'Check that it is the single diode: pin 1 anode, 3 cathode'),
 ('SMCJ16A clamp', 'D3', 1, 1, 'SMCJ16A', ('SMCJ16ABCT-ND', 3299, 1.40, .875), ('576-SMCJ16A', 11963, .90, .453), ''),
 ('1N5711W SOD-123', 'D6 D7', 2, 3, '1N5711W-7-F', ('1N5711W-FDICT-ND', 7, .39, .265), None, 'Only 7 left at DigiKey'),
 ('LED 3 mm green', 'D4', 1, 2, 'LTL-4231N', ('160-1142-ND', 73632, .30, .212), ('859-LTL-4231N', 29908, .19, .132), ''),
 ('LED 3 mm red', 'D5', 1, 2, 'LTL-4221N', ('160-1139-ND', 44703, .30, .212), ('859-LTL-4221N', 22876, .19, .132), ''),
 ('Fuse holder, ATO, 2 pins', 'F1', 1, 1, '178.6164.0001', ('F5195-ND', 974, 9.77, 7.482), ('576-178.6164.0001', 796, 4.64, 4.28), 'NOT 178.6165, which has 4 pins. Check it on a full-size print first: pins 9.2 mm apart'),
 ('Fuse, ATO, 15 A', 'F1 and the supply lead', 2, 4, '0287015.PXCN', ('F4200-ND', 52665, .68, .515), ('576-0287015.PXCN', 32567, .36, .333), ''),
 ('Fuse 2 A 1206', 'F2', 1, 2, '0466002.NRHF', ('F5696CT-ND', 9592, 1.88, 1.433), ('576-0466002.NRHF', 23844, 1.04, .85), ''),
 ('SMA jack, board edge', 'J1 J2 J3', 3, 3, '132289', ('ACX1426-ND', 9744, 13.71, 11.647), ('523-132289', 10155, 9.11, 7.74), 'Cheaper ones exist, see ORDER.md'),
 ('Powerpole housing, red', 'J4 and the supply lead', 2, 2, '1327', ('2243-1327-ND', 53379, 1.17, .995), ('879-1327', 38546, .73, .62), ''),
 ('Powerpole housing, black', 'J4 and the supply lead', 2, 2, '1327G6', ('2243-1327G6-ND', 93518, 1.17, .995), ('879-1327G6', 68912, .73, .62), ''),
 ('Powerpole board contact', 'J4', 2, 2, '1336G1', ('2243-1336G1-ND', 21005, 1.90, 1.605), ('879-1336G1', 24305, 1.26, 1.07), 'Board holes are a guess until a real one is measured'),
 ('RCA jack', 'J5', 1, 1, 'RCJ-011 / RCJ-013', ('CP-1400-ND', 2210, 4.00, 3.403), ('490-RCJ-013', 8194, 1.11, .946), 'Same jack, another colour. Mouser had no RCJ-011'),
 ('Header, 4 pins', 'J6', 1, 1, 'M20-9990445', ('952-2265-ND', 18569, .32, .272), ('855-M20-9990445', 11454, .21, .181), ''),
 ('Header, 2 pins', 'SW3', 1, 1, 'M20-9990245', ('952-2261-ND', 122422, .18, .157), ('855-M20-9990245', 135781, .12, .104), ''),
 ('Jumper', 'SW3', 1, 1, 'M7582-05', ('952-2881-ND', 75135, .24, .202), ('855-M7582-05', 99433, .16, .134), ''),
 ('SO-239 panel jack', 'J7', 1, 1, '83-1R', ('ARF1005-ND', 4589, 9.63, 8.191), ('523-83-1R', 1642, 10.03, 8.22), ''),
 ('Fan header, 3 pins', 'J8', 1, 1, '22-23-2031', ('WM4201-ND', 73831, .35, .291), ('538-22-23-2031', 102887, .23, .193), ''),
 ('U.FL socket', 'J9', 1, 1, 'U.FL-R-SMT-1(10)', ('H11891CT-ND', 410802, 2.51, 2.133), ('798-U.FL-R-SMT-110', 276724, 1.67, 1.42), 'Drive test only'),
 ('Antenna relay', 'K1', 1, 1, 'G2RL-2-DC12', ('Z2926-ND', 2271, 7.44, 6.624), ('653-G2RL-2-DC12', 6115, 4.34, 3.70), ''),
 ('Preamp relay', 'K2', 1, 1, 'G6K-2F-Y-DC12', ('Z129-ND', 33011, 7.60, 6.776), ('653-G6K-2F-Y-DC12', 23037, 4.77, 4.51), ''),
 ('Heat switch, OPENS at 85 C', 'SW2', 1, 1, 'F20A08505ACFA06E / 67L085', ('317-1003-ND', 4809, 7.93, 6.812), ('874-67L085', 669, 10.23, 7.18), 'Must be normally closed. F20B and 67F are the wrong type: they close when hot'),
 ('Regulator 5 V', 'U6 U14', 2, 2, 'L7805CV', ('497-1443-5-ND', 79585, 2.05, 1.478), ('511-L7805CV', 1332, 1.28, .921), ''),
 ('Amplifier', 'U2 U3 U4', 3, 3, 'PGA-103+', None, ('139-PGA-103', 11226, 3.28, 3.28), 'Not at DigiKey'),
 ('Receive amplifier, 28 MHz', 'U15', 1, 1, 'GVA-84+', ('3157-GVA-84+CT-ND', 2036, 4.83, 4.83), None, 'US$3.35 on DigiKey US 2027-01-01, converted. Same case as PGA-103+: keep them apart. LCSC C5445191 is the second choice'),
 ('Heat sensor, TO-220', 'U9', 1, 1, 'LM35DT', None, ('926-LM35DT', 4215, 7.42, 5.81), 'LM35DT/NOPB (lead-free) is out of stock at both; this is the same sensor with leaded finish'),
 ('Quad comparator', 'U10', 1, 1, 'LM2901DR', ('296-14593-1-ND', 8326, .69, .485), ('595-LM2901DR', 78129, .42, .288), ''),
 ('Current monitor', 'U11', 1, 1, 'INA226AIDGST', ('296-29100-1-ND', 277, 8.23, 8.23), None, 'The usual INA226AIDGSR is out of stock at both, but LCSC has it for US$0.67'),
 ('ESP32 board', 'U12', 1, 1, 'XIAO ESP32S3 (113991114)', ('1597-113991114-ND', 5013, 12.02, 12.02), ('713-113991114', 746, 7.49, 7.49), 'Comes with a small U.FL antenna'),
 ('Quad op amp', 'U13', 1, 1, 'MCP6004-I/SL', ('MCP6004-I/SL-ND', 2363, .85, .85), ('579-MCP6004-I/SL', 10441, .53, .53), ''),
]
# LCSC, US$, only for what DigiKey and Mouser lack or charge far more for
LCSC = [('C2942210', 'ADE-1+', 'U1 U5', 2, 6.36, 'Mixers. Not at DigiKey, not found at Mouser. Price read 2026-12-30'),
        ('C49851', 'INA226AIDGSR', 'U11', 1, .6709, 'Saves about CA$7 over DigiKey'),
        ('C32861', 'LM35DT/NOPB', 'U9', 1, 5.3969, 'Saves about CA$3 over Mouser'),
        ('C3008207', 'PGA-103+', 'U2 U3 U4', 3, 2.7039, 'Saves about CA$2.50 over Mouser')]
OTHER = [('RF module RA80H1415M1', 'U7', 1, 69.91, 'RF Parts (rfparts.com), in stock. The biggest single cost. Beware of cheap copies'),
         ('Power switch NKK M2012SS1W30', 'SW1', 1, 5.98, 'Out of stock at DigiKey, not found at Mouser. Powell Electronics had 162. Measure it before the board is ordered')]
unit = lambda x, n: x[3] if n >= 10 else x[2]
cad = lambda us: round(us*FX, 2)
def lines():
    for v, refs, need, buy, pn, d, m, note in L:
        yield v, refs, need, buy, pn, d, m, note, round(unit(d, buy)*buy, 2) if d else None, round(unit(m, buy)*buy, 2) if m else None
def out(name, head, rows):
    with open(f'{O}/{name}', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
def check():      # every hand-soldered part in the board's own list must be covered
    have = ' '.join(r[1] for r in L) + ' ' + ' '.join(r[2] for r in LCSC) + ' ' + ' '.join(r[1] for r in OTHER); have = set(have.split()); miss = {}
    for r in csv.DictReader(open('fab/hand_parts.csv')):
        for x in r['References'].split():
            if x not in have: miss.setdefault(r['Value'], []).append(x)
    print('not in any cart:', miss)
def boards():
    for name, src, layers in (('main_board', 'transverter/transverter.kicad_pcb', 'F.Cu,In1.Cu,In2.Cu,B.Cu,'), ('front_plate', 'end_plates/front_plate.kicad_pcb', 'F.Cu,B.Cu,'), ('rear_plate', 'end_plates/rear_plate.kicad_pcb', 'F.Cu,B.Cu,')):
        t = f'{O}/tmp_{name}/'; os.makedirs(t, exist_ok=True); q = dict(check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(['kicad-cli', 'pcb', 'export', 'gerbers', '--layers', layers + 'F.Paste,B.Paste,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts', '--subtract-soldermask', '-o', t, src], **q)
        subprocess.run(['kicad-cli', 'pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th', '--excellon-oval-format', 'alternate', '-o', t, src], **q)
        with zipfile.ZipFile(f'{O}/jlcpcb_{name}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(t)): z.write(t + f, f)
        n = sorted(os.listdir(t)); [os.remove(t + f) for f in n]; os.rmdir(t); print(name, len(n), 'files')
if __name__ == '__main__':
    R = list(lines()); check()
    out('parts_to_buy.csv', ['Part', 'References', 'Needed', 'Buy', "Maker's part number", 'DigiKey number', 'DigiKey stock', 'DigiKey each CA$', 'DigiKey total CA$', 'Mouser number', 'Mouser stock', 'Mouser each US$', 'Mouser total US$', 'Mouser total CA$ (converted)', 'Cheaper at', 'Note'],
        [[v, refs, need, buy, pn, d[0] if d else '', ('check' if d[1] is None else d[1]) if d else 'none', f'{unit(d, buy):.3f}' if d else '', f'{td:.2f}' if d else '', m[0] if m else '', ('check' if m[1] is None else m[1]) if m else 'none', f'{unit(m, buy):.3f}' if m else '', f'{tm:.2f}' if m else '', f'{cad(tm):.2f}' if m else '',
          'DigiKey' if not m or (d and td <= cad(tm)) else 'Mouser', note] for v, refs, need, buy, pn, d, m, note, td, tm in R])
    out('compare_digikey_all.csv', ['Digi-Key Part Number', 'Manufacturer Part Number', 'Customer Reference', 'Quantity'], [[r[5][0], r[4].split(' / ')[0], r[1], r[3]] for r in R if r[5]])
    out('compare_mouser_all.csv', ['Mouser Part Number', 'Manufacturer Part Number', 'Customer Reference', 'Quantity'], [[r[6][0], r[4].split(' / ')[-1], r[1], r[3]] for r in R if r[6]])
    lc = {'U9', 'U2 U3 U4', 'U11'}      # these three come from LCSC in the main plan
    out('1_digikey.csv', ['Digi-Key Part Number', 'Manufacturer Part Number', 'Customer Reference', 'Quantity'], [[r[5][0], r[4].split(' / ')[0], r[1], r[3]] for r in R if r[5] and r[1] not in lc])
    out('2_lcsc.csv', ['LCSC Part Number', 'Manufacturer Part Number', 'Customer Reference', 'Quantity'], [[c, p, r, n] for c, p, r, n, _, _ in LCSC])
    both = [r for r in R if r[5] and r[6]]; S = lambda q: round(sum(q), 2)
    t = dict(dk_all=S(r[8] for r in R if r[5]), dk_n=sum(1 for r in R if r[5]), mo_all_us=S(r[9] for r in R if r[6]), mo_n=sum(1 for r in R if r[6]),
             both=len(both), dk_both=S(r[8] for r in both), mo_both=cad(S(r[9] for r in both)), best_split=S(min(r[8] if r[5] else 9e9, cad(r[9]) if r[6] else 9e9) for r in R),
             plan_dk=S(r[8] for r in R if r[5] and r[1] not in lc),
             plan_lcsc=cad(S(n*p for *_, n, p, _ in LCSC)), dk_gap=[r[0] for r in R if not r[5]], mo_gap=[r[0] for r in R if not r[6]], others=cad(S(n*p for _, _, n, p, _ in OTHER)))
    for k, v in t.items(): print(k, v)
    if '--no-boards' not in sys.argv: boards()
