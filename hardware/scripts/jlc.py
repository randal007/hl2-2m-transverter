#!/usr/bin/env python3
"""JLCPCB assembly files from the finished board. Run from hardware/: python3 scripts/jlc.py
Writes fab/jlcpcb_bom.csv and fab/jlcpcb_cpl.csv (JLCPCB fits only its no-fee 'Basic' surface-mount
parts, all on the top side) and fab/hand_parts.csv (everything the owner solders: through-hole parts, and every part that isn't
a confirmed Basic one, since each of those costs a feeder fee of about US$3). Owner's choice, 2026-12-30. LCSC numbers were read
from JLCPCB/LCSC pages that day."""
import collections, csv, os, re
def parse(t):
    st = [[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m[2] == '(': st.append([])
        elif m[2] == ')': x = st.pop(); st[-1].append(x)
        else: st[-1].append(m[1] if m[1] is not None else m[3])
    return st[0][0]
get = lambda n, k: [x for x in n if isinstance(x, list) and x and x[0] == k]
R = {'51': 'C17738', '51R 1%': 'C17738', '510': 'C17734', '100': 'C17408', '470': 'C17710', '10': 'C17415', '300': 'C17617', '20': 'C17544', '150': 'C17471',
     '100k': 'C149504', '10k': 'C17414', '10k 1%': 'C17414', '1k': 'C17513', '1k 1%': 'C17513', '47k': 'C17713', '2.2k': 'C17520',
     '49.9': 'C17720', '68k': 'C17801', '27k': 'C17593', '2k': 'C17604', '4.7k': 'C17673'}
C = {'1n': 'C46653', '100p': 'C1790', '20p': 'C1798', '22p': 'C1804', '10n': 'C1710', '4.7n': 'C1744', '1u': 'C28323', '100n': 'C28233', '10u': 'C15850'}
OTHER = {'10u 25V': ('C13585', 'Basic'), '22u 16V': ('C12891', 'Basic'), '2N7002': ('C8545', 'Basic'), 'AO3400A': ('C20917', 'Basic'),
         'AO3401A': ('C15127', 'Basic'), 'SS14': ('C2480', 'Basic'), 'LM393': ('C7955', 'Basic'), '15p': ('C107110', 'Extended'),
         'BAT54': ('C22466368', 'Extended'), 'PGA-103+': ('C3008207', 'Extended'), 'ADE-1+': ('C2942210', 'Extended')}
# Surface-mount, but fitted by hand: not in JLCPCB's stock as far as checked, or better fitted while tuning.
HAND = ('C_Trimmer', 'C_1111', 'SMA_', 'XIAO', 'SO239', 'Coupler')
def lcsc(v, fp):
    if '0805' in fp and fp.startswith('R_') and v in R: return R[v], 'Basic'
    if '0805' in fp and fp.startswith('C_') and v in C: return C[v], 'Basic'
    return OTHER.get(v, ('', 'pick'))
b = parse(open('transverter/transverter.kicad_pcb').read()); smd = collections.defaultdict(list); hand = collections.defaultdict(list); pos = []
for f in get(b, 'footprint'):
    p = {x[1]: x[2] for x in get(f, 'property')}; ref, v, fp = p['Reference'], p['Value'], f[1].split(':')[1]
    if fp.startswith(('Coupler', 'TestPoint')): continue      # copper only, nothing to buy
    if any('dnp' in x for x in get(f, 'attr')): hand[(v, fp, 'only if needed')].append(ref); continue   # tune parts, C99
    at = get(f, 'at')[0]; pads = get(f, 'pad')
    if any(q[2] != 'smd' for q in pads) or fp.startswith(HAND) or lcsc(v, fp)[1] != 'Basic': hand[(v, fp, 'through-hole' if any(q[2] != 'smd' for q in pads) else 'surface-mount')].append(ref); continue
    smd[(v, fp)].append(ref); pos.append((ref, float(at[1]), -float(at[2]), float(at[3]) if len(at) > 3 else 0.0))
# JLCPCB draws these two packages turned from KiCad's (seen in its placement preview, 2026-12-31). Without this U8 sits a quarter turn off and every SOT-23 a half turn.
TURN = {'SOT-23': 180, 'SOIC-8_3.9x4.9mm_P1.27mm': 270}
turn = {r: TURN[fp] for (v, fp), rs in smd.items() if fp in TURN for r in rs}
key = lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0)); os.makedirs('fab', exist_ok=True)
def out(name, head, rows):
    with open(f'fab/{name}', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
# One line per JLCPCB part: if two lines share a number (10k and 10k 1%), its site unticks both and leaves them off the board.
bom = {}
for (v, fp), r in smd.items():
    m = bom.setdefault((lcsc(v, fp), fp), [set(), []]); m[0].add(v); m[1].extend(r)
out('jlcpcb_bom.csv', ['Comment', 'Designator', 'Footprint', 'JLCPCB Part #', 'Type', 'Qty'],
    [[max(v, key=len), ','.join(sorted(r, key=key)), fp, *n, len(r)] for (n, fp), (v, r) in sorted(bom.items(), key=lambda i: key(min(i[1][1], key=key)))])
out('jlcpcb_cpl.csv', ['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'],
    [[r, f'{x:.3f}mm', f'{y:.3f}mm', 'Top', f'{(a + turn.get(r, 0)) % 360:g}'] for r, x, y, a in sorted(pos, key=lambda q: key(q[0]))])
out('hand_parts.csv', ['Value', 'References', 'Footprint', 'Mounting', 'LCSC # if known', 'Qty'],
    [[v, ' '.join(sorted(r, key=key)), fp, m, lcsc(v, fp)[0], len(r)] for (v, fp, m), r in sorted(hand.items(), key=lambda i: key(min(i[1], key=key)))])
print(len(pos), 'parts for JLCPCB in', len(smd), 'types;', sum(map(len, hand.values())), 'by hand')
