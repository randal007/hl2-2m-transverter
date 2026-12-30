#!/usr/bin/env python3
"""Pass or fail the KiCad checks from their JSON reports: gate.py OUT_DIR
Fails on any ERC error, any missing footprint, any board DRC error, and any schematic/board mismatch.
Unrouted connections are counted but allowed until the board is routed (set ROUTED = True then).
Warnings (mostly silkscreen) are counted, not failed."""
import json, os, sys, collections
ROUTED = False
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
for b in bad: print('FAIL', b)
sys.exit(1 if bad else 0)
