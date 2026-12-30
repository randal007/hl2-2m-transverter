#!/usr/bin/env python3
"""Pass or fail the KiCad checks from their JSON reports: gate.py OUT_DIR
Fails on any ERC error, any missing footprint, any board DRC error, and any schematic/board mismatch.
Fails on unrouted connections too, now that the board is routed.
Warnings (mostly silkscreen) are counted, not failed."""
import json, os, sys, collections
ROUTED = True
out = sys.argv[1]; bad = []
erc = json.load(open(f'{out}/erc.json'))
ev = [v for s in erc.get('sheets', []) for v in s.get('violations', [])]
e = collections.Counter((v['severity'], v['type']) for v in ev)
print('ERC:', dict(e) or 'clean')
bad += [f'ERC {t} x{n}' for (sev, t), n in e.items() if sev == 'error']
miss = [l.strip() for l in open(f'{out}/footprints.txt') if l.startswith('MISSING')]
bad += miss
if os.path.exists(f'{out}/drc.json'):
    d = json.load(open(f'{out}/drc.json'))
    v = collections.Counter((x['severity'], x['type']) for x in d['violations'])
    print('DRC:', dict(v) or 'clean')
    print('unrouted connections:', len(d['unconnected_items']))
    print('schematic parity issues:', len(d.get('schematic_parity', [])))
    bad += [f'DRC {t} x{n}' for (sev, t), n in v.items() if sev == 'error']
    bad += [f"parity: {x['description']}" for x in d.get('schematic_parity', [])]
    if ROUTED and d['unconnected_items']: bad.append(f"{len(d['unconnected_items'])} unrouted connections")
# The autorouter sometimes thins supply tracks to the 0.15 mm minimum, which DRC allows. Short necks at pins are fine.
import math, re
SUPPLY = {'/+12V', '/+5V', '/5V_TX', '/5V_RX', '/5V_X', '/COIL_N', '/FAN_N', 'Net-(F2-Pad2)', 'Net-(D11-K)', 'Net-(D12-A)', 'Net-(L19-Pad1)', 'Net-(U14-IN)'}
pcb = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../transverter/transverter.kicad_pcb')
if os.path.exists(pcb):
    thin = collections.defaultdict(float)
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)(.*?)\(net (?:\d+ )?"([^"]*)"\)', open(pcb).read(), re.S):
        x1, y1, x2, y2, w = map(float, m.groups()[:5])
        if m[7] in SUPPLY and w < 0.55: thin[m[7]] += math.hypot(x2 - x1, y2 - y1)
    print('supply tracks under 0.55 mm:', {k: f'{v:.1f} mm' for k, v in thin.items()} or 'none')
    bad += [f'thin supply track {k}: {v:.1f} mm long' for k, v in thin.items() if v > 3]
for b in bad: print('FAIL', b)
sys.exit(1 if bad else 0)
