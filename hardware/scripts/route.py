#!/usr/bin/env python3
"""Route the transverter board. Run from hardware/ after layout.py:

    python3 scripts/route.py [--no-autoroute]

1. Copper drawn here and locked: the shield-can fence, the 50 W path, the 15 A path, the INA226 Kelvin
   lines, and a via to the ground planes beside every surface-mount ground pad.
2. Freerouting (CLI, https://github.com/freerouting/freerouting) routes everything else on F.Cu and In2
   only. In1 and B.Cu stay solid ground. RF nets that stay on one side of the shield fence may use F.Cu only.
3. Ground pours on F.Cu and In2, stitching vias, zone fill, stackup.

FREEROUTING may point at the freerouting-cli binary (default ~/.local/share/freerouting-2.6.0/freerouting-cli).
Routing again starts from the placed board: run layout.py --force first.
"""
import math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
import layout as L

V, mm = L.V, L.mm
FR = os.environ.get('FREEROUTING', os.path.expanduser('~/.local/share/freerouting-2.6.0/freerouting-cli'))
TMP = os.environ.get('TMPDIR', '/tmp')
F, IN2 = pcbnew.F_Cu, pcbnew.In2_Cu

def pads_of(b):
    out = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            out.setdefault(f.GetReference(), {})[p.GetNumber()] = p
    return out

def xy(p):
    q = p.GetPosition(); return (pcbnew.ToMM(q.x) - L.ORIGIN[0], pcbnew.ToMM(q.y) - L.ORIGIN[1])

def trk(b, net, pts, w, layer=F):
    n = b.FindNet(net); assert n is not None, net
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer)
        t.SetNet(n); t.SetLocked(True); b.Add(t)

def via(b, net, x, y, d=0.6, h=0.3):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y))
    try: v.SetWidth(mm(d))
    except TypeError: v.SetWidth(F, mm(d))
    v.SetDrill(mm(h)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v); return v

# ---- hand-drawn copper ----------------------------------------------------------------------------
RFO, N2, N3, ANT, DCO = 'Net-(U7-RF_OUT)', 'Net-(C66-Pad1)', 'Net-(DC1-IN)', 'Net-(J7-In)', 'Net-(DC1-OUT)'

def rf50(b):
    """50 W path, 2.8 mm on F.Cu over the bottom-layer ground (inner layers cleared)."""
    XO, YC, ANTX, DCX = L.XO, L.YC, L.ANTX, L.DCX
    w = 2.8
    # off the module lead straight down (its ground leads are 1.4 mm either side), then 45 degrees
    trk(b, RFO, [(122.0, 68.0), (122.0, 72.5), (XO, 78.0), (XO, 81.15)], w)
    trk(b, RFO, [(XO - 2.2, 78.0), (XO + 2.2, 78.0)], w)                 # over C64 and C65
    trk(b, N2, [(XO, 90.15), (XO, 98.7)], w)
    trk(b, N2, [(XO - 2.2, 94.5), (XO, 94.5)], w)                       # C66
    trk(b, N2, [(XO, 92.7), (XO + 2.2, 92.7)], w); trk(b, N2, [(XO, 96.2), (XO + 2.2, 96.2)], w)  # C67, C68
    trk(b, N3, [(XO, 107.7), (XO, YC), (XO - 2.6, YC)], w)              # into the coupler's IN pad
    trk(b, N3, [(XO, 110.5), (XO + 2.2, 110.5)], w); trk(b, N3, [(XO, YC), (XO + 2.2, YC)], w)
    # coupler OUT pad lands on K1's NO contact; tune pad C73 beside it
    k14 = (DCX - 10.3, YC)
    trk(b, DCO, [k14, (k14[0] + 1.6, YC + 3.2), (DCX - 5.7, YC + 3.2)], 1.2)
    # K1 antenna contact straight down to the SO-239 wire, tune pad C74 and bleed resistor R26 beside it
    trk(b, ANT, [(ANTX, YC), (ANTX, 129.5)], w)
    trk(b, ANT, [(ANTX, 122.0), (ANTX + 2.8, 122.0)], 1.2); trk(b, ANT, [(ANTX, 122.0), (ANTX - 2.74, 122.0)], 1.0)

def power15(b):
    """Powerpole -> F1 -> VIN_F -> shunt R18 -> VMOD -> module VDD lead. 1 oz outer copper only:
    7 mm carries about 10 A for a 20 C rise. Wide runs stop short of the shunt so the Kelvin pick-off
    points are at the pads, not in the current path."""
    trk(b, 'Net-(J4-+)', [(68.05, 121.0), (68.5, 111.8)], 5.0)
    trk(b, '/VIN_F', [(68.5, 101.0), (68.5, 80.5), (92.7, 80.5)], 7.0)     # clear of F1's locating peg
    trk(b, '/VIN_F', [(92.7, 80.5), (97.04, 80.5)], 3.2)
    trk(b, '/VIN_F', [(80.6, 83.0), (80.6, 88.2)], 2.5)                  # TVS D3
    trk(b, '/VIN_F', [(91.0, 83.0), (91.0, 87.25)], 0.8)                 # C55
    trk(b, '/VIN_F', [(96.5, 83.0), (96.5, 92.5)], 2.5)                  # C54
    trk(b, '/VMOD', [(102.96, 80.5), (107.0, 80.5)], 3.2)
    trk(b, '/VMOD', [(110.0, 69.0), (110.0, 82.0)], 6.0)
    trk(b, '/VMOD', [(110.0, 82.0), (110.0, 85.8)], 1.2)                 # F2 to the power switch
    for y in (71.9, 74.2): trk(b, '/VMOD', [(112.5, y), (114.55, y)], 0.8)   # C61, C62
    trk(b, '/VMOD', [(112.5, 79.6), (115.0, 79.6)], 1.0)                 # C63
    # Kelvin lines to the INA226 (U11 pin 10 IN+, pins 9/8 IN-/VBUS)
    trk(b, '/VIN_F', [(97.6, 79.6), (97.6, 75.2), (97.9, 75.2)], 0.25)
    trk(b, '/VMOD', [(102.4, 79.6), (102.4, 77.6)], 0.25); via(b, '/VMOD', 102.4, 77.6)
    trk(b, '/VMOD', [(102.4, 77.6), (96.0, 77.6)], 0.25, IN2); via(b, '/VMOD', 96.0, 77.6)
    trk(b, '/VMOD', [(96.0, 77.6), (96.0, 74.45), (97.3, 74.45)], 0.25)
    trk(b, '/VMOD', [(97.3, 74.2), (97.3, 74.7)], 0.25)

def reg5(b):
    """U6's 5 V output pin to its capacitor C56 and down to In2: the pocket beside the window is too tight for Freerouting."""
    x, y, _ = L.P['U6']; cx, cy, _ = L.P['C56']; o = (x, y - 5.08); c = (cx - 0.95, cy); v = (cx - 2.6, cy - 1.2)
    trk(b, '/+5V', [o, (c[0], o[1] - 1.0), c], 0.8); trk(b, '/+5V', [c, v], 0.8); via(b, '/+5V', *v, 0.8, 0.4)

def fence(b):
    """Shield walls: a 4 mm ground ring (blank copper-clad board soldered both sides) on F.Cu, bare of solder mask, with vias every 3 mm. Nets that
    cross it go under on In2."""
    x1, y1, x2, y2 = L.SHIELD
    pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
    trk(b, 'GND', pts, L.SHIELD_STRIP)
    L.rrect(b, x1, y1, x2, y2, 0, pcbnew.F_Mask, L.SHIELD_STRIP)
    out = []
    for a, c in zip(pts, pts[1:]):
        n = int(math.hypot(c[0] - a[0], c[1] - a[1]) // 3)
        out += [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n)]
    return out

def xiao_strip(b):
    """Ground strip round the XIAO for an optional shield can: left, back and right sides (the front is the board
    edge, where the USB plug goes). Same as the main fence: 1.2 mm, bare of solder mask, vias every 3 mm."""
    x1, y1, x2, y2 = L.XIAO_STRIP
    pts = [(x1, y1), (x1, y2), (x2, y2), (x2, y1)]
    trk(b, 'GND', pts, 1.2)
    for a, c in zip(pts, pts[1:]):
        s_ = pcbnew.PCB_SHAPE(b); s_.SetShape(pcbnew.SHAPE_T_SEGMENT); s_.SetLayer(pcbnew.F_Mask); s_.SetWidth(mm(1.2))
        s_.SetStart(L.V(*a)); s_.SetEnd(L.V(*c)); b.Add(s_)
    out = []
    for a, c in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) // 3))
        out += [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n + 1)]
    return out

# ---- simple clearance model for placing vias -------------------------------------------------------
class Obstacles:
    def __init__(s, b):
        s.items = []                      # (kind, net, geometry)
        for f in b.GetFootprints():
            for p in f.Pads():
                if not (p.IsOnLayer(F) or p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH):
                    continue
                bb = p.GetBoundingBox()
                kind = 'hole' if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) else 'box'
                s.items.append((kind, p.GetNetname(), (pcbnew.ToMM(bb.GetLeft()) - 50, pcbnew.ToMM(bb.GetTop()) - 50,
                                                        pcbnew.ToMM(bb.GetRight()) - 50, pcbnew.ToMM(bb.GetBottom()) - 50)))
            for g in f.GraphicalItems():          # copper drawn in footprints (the printed coupler)
                if g.GetLayer() == F:
                    bb = g.GetBoundingBox()
                    s.items.append(('box', '', (pcbnew.ToMM(bb.GetLeft()) - 50, pcbnew.ToMM(bb.GetTop()) - 50,
                                                pcbnew.ToMM(bb.GetRight()) - 50, pcbnew.ToMM(bb.GetBottom()) - 50)))
        s.items.append(('box', '', L.XIAO_NOVIA))      # no vias under the XIAO
        for t in b.GetTracks():
            s.add_track(t)
        W, Lb = L.BOARD['w'], L.BOARD['l']
        s.cut = [(0, 0, W, Lb)]
        s.holes = [(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for k in L.WINDOWS
                   for x, y, w, h in [L.BOARD[k]]]
    def add_track(s, t):
        a, c = t.GetStart(), t.GetEnd()
        w = t.GetWidth(F) if t.GetClass() == 'PCB_VIA' else t.GetWidth()
        g = (pcbnew.ToMM(a.x) - 50, pcbnew.ToMM(a.y) - 50, pcbnew.ToMM(c.x) - 50, pcbnew.ToMM(c.y) - 50, pcbnew.ToMM(w) / 2)
        s.items.append(('seg' if t.GetClass() != 'PCB_VIA' else 'via', t.GetNetname(), g))
    @staticmethod
    def dbox(x, y, g):
        dx = max(g[0] - x, 0, x - g[2]); dy = max(g[1] - y, 0, y - g[3]); return math.hypot(dx, dy)
    @staticmethod
    def dseg(x, y, g):
        ax, ay, cx, cy, r = g; vx, vy = cx - ax, cy - ay; L2 = vx * vx + vy * vy
        u = 0 if L2 == 0 else max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / L2))
        return math.hypot(x - ax - u * vx, y - ay - u * vy) - r
    def ok(s, x, y, r, net, clear=0.25, same_gap=0.25):
        W, Lb = L.BOARD['w'], L.BOARD['l']
        if not (r + 0.6 <= x <= W - r - 0.6 and r + 0.6 <= y <= Lb - r - 0.6): return False
        for h in s.holes:
            if s.dbox(x, y, (h[0] - 0.6 - r, h[1] - 0.6 - r, h[2] + 0.6 + r, h[3] + 0.6 + r)) == 0: return False
        for kind, n, g in s.items:
            d = s.dbox(x, y, g) if kind in ('box', 'hole') else s.dseg(x, y, g)
            need = clear if n != net else (same_gap if kind == 'via' else 0.4 if kind == 'hole' else -1e9)
            if n in L.RF_50W and n != net: need = 1.0
            if d - r < need: return False
        return True

def ground_vias(b, ob, extra=()):
    """A via beside every surface-mount ground pad on F.Cu (more along long pads), joined by a short track."""
    n_added = 0
    for x, y in extra:                     # fence
        if ob.ok(x, y, 0.3, 'GND'):
            v = via(b, 'GND', x, y); ob.add_track(v); n_added += 1
    for f in b.GetFootprints():
        c = f.GetPosition(); cx, cy = pcbnew.ToMM(c.x) - 50, pcbnew.ToMM(c.y) - 50
        for p in f.Pads():
            if p.GetNetname() != 'GND' or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not p.IsOnLayer(F): continue
            bb = p.GetBoundingBox()
            x1, y1, x2, y2 = (pcbnew.ToMM(bb.GetLeft()) - 50, pcbnew.ToMM(bb.GetTop()) - 50,
                              pcbnew.ToMM(bb.GetRight()) - 50, pcbnew.ToMM(bb.GetBottom()) - 50)
            px, py = (x1 + x2) / 2, (y1 + y2) / 2
            want = 1 + int(max(x2 - x1, y2 - y1) / 3.0)
            ux, uy = px - cx, py - cy
            sides = sorted([(1, 0), (-1, 0), (0, 1), (0, -1)], key=lambda d: -(d[0] * ux + d[1] * uy))
            got = []
            for dx, dy in sides:
                if len(got) >= want: break
                if dx:   # left or right side
                    xs = x2 + 0.6 if dx > 0 else x1 - 0.6; span = (y1 + 0.3, y2 - 0.3); cands = [(xs, t) for t in frange(*span)]
                else:
                    ys = y2 + 0.6 if dy > 0 else y1 - 0.6; span = (x1 + 0.3, x2 - 0.3); cands = [(t, ys) for t in frange(*span)]
                for vx, vy in cands:
                    if len(got) >= want: break
                    if any(math.hypot(vx - gx, vy - gy) < 1.2 for gx, gy in got): continue
                    if ob.ok(vx, vy, 0.3, 'GND'):
                        v = via(b, 'GND', vx, vy); ob.add_track(v)
                        ex = min(max(vx, x1), x2); ey = min(max(vy, y1), y2)
                        trk(b, 'GND', [(vx, vy), (ex, ey)], min(0.5, 0.6 * min(x2 - x1, y2 - y1)))
                        got.append((vx, vy)); n_added += 1
    return n_added

def frange(a, b_, step=0.6):
    """Points from the middle of [a, b] outward."""
    if b_ < a: return [(a + b_) / 2]
    m = (a + b_) / 2; out = [m]; k = 1
    while m - k * step >= a - 1e-9 or m + k * step <= b_ + 1e-9:
        if m + k * step <= b_ + 1e-9: out.append(m + k * step)
        if m - k * step >= a - 1e-9: out.append(m - k * step)
        k += 1
    return out

# ---- Freerouting -------------------------------------------------------------------------------------
def classes(b):
    """Freerouting net classes: layer limits and widths for the nets still to be routed."""
    inside = lambda x, y: L.SHIELD[0] < x < L.SHIELD[2] and L.SHIELD[1] < y < L.SHIELD[3]
    side = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            n = p.GetNetname()
            if n: side.setdefault(n, set()).add(inside(*xy(p)))
    done = set(L.RF_50W) | set(L.POWER15) | {'GND', ''}
    rf_one, rf_cross, power, rest = [], [], [], []
    for n in sorted(side):
        if n in done or n.startswith('unconnected'): continue
        if n in L.RF_mW: (rf_one if len(side[n]) == 1 else rf_cross).append(n)
        elif n in L.POWER: power.append(n)
        else: rest.append(n)
    q = lambda ns: ' '.join(f'"{n}"' if re.search(r'[^A-Za-z0-9_/+.-]', n) else n for n in ns)
    blk = lambda name, ns, w, c, layers, v='Via[0-3]_600:300_um': (
        f'    (class {name} {q(ns)}\n      (circuit (use_via "{v}") (use_layer {layers}))\n'
        f'      (rule (width {w}) (clearance {c}))\n    )\n') if ns else ''
    lay2 = 'F.Cu In2.Slow'
    # nets already drawn by hand, listed so Freerouting keeps their clearances
    fixed = blk('rf_50w', [n for n in L.RF_50W if n in side], 2800, 1000, 'F.Cu', 'Via[0-3]_800:400_um') + \
            blk('power_15a', [n for n in L.POWER15 if n in side], 3000, 300, 'F.Cu', 'Via[0-3]_1000:500_um')
    return (fixed + blk('rf_one_side', rf_one, 350, 300, 'F.Cu') + blk('rf_crossing', rf_cross, 350, 300, lay2) +
            blk('power', power, 800, 250, lay2, 'Via[0-3]_800:400_um') + blk('kicad_default', rest, 250, 200, lay2))

def keepouts():
    """Areas Freerouting can't see: the board-edge and window clearances, and the printed coupler (copper
    drawn in its footprint)."""
    D = lambda x, y: f'{(x + L.ORIGIN[0]) * 1000:.0f} {-(y + L.ORIGIN[1]) * 1000:.0f}'
    def rect(layer, x1, y1, x2, y2):
        return f'    (keepout "" (polygon {layer} 0  {D(x1, y1)}  {D(x2, y1)}  {D(x2, y2)}  {D(x1, y2)}  {D(x1, y1)}))\n'
    W, Lb, e = L.BOARD['w'], L.BOARD['l'], 0.6
    out = rect('signal', 0, 0, W, e) + rect('signal', 0, Lb - e, W, Lb) + rect('signal', 0, 0, e, Lb) + rect('signal', W - e, 0, W, Lb)
    for k in L.WINDOWS:
        x, y, w, h = L.BOARD[k]; out += rect('signal', x - w / 2 - e, y - h / 2 - e, x + w / 2 + e, y + h / 2 + e)
    x1, y1, x2, y2 = L.XIAO_NOVIA
    out += f'    (via_keepout "" (polygon signal 0  {D(x1, y1)}  {D(x2, y1)}  {D(x2, y2)}  {D(x1, y2)}  {D(x1, y1)}))\n'
    out += rect('F.Cu', L.DCX - 10.0, L.YC - 3.8, L.DCX + 10.0, L.YC + 2.4)       # between the sense pads
    out += rect('F.Cu', L.DCX - 11.6, L.YC - 2.4, L.DCX + 11.6, L.YC + 2.4)       # main line and its end pads
    return out

def autoroute(pcb):
    b = pcbnew.LoadBoard(pcb)
    dsn, ses = os.path.join(TMP, 'transverter.dsn'), os.path.join(TMP, 'transverter.ses')
    assert pcbnew.ExportSpecctraDSN(b, dsn)
    t = open(dsn).read()
    for layer in ('In1.GND', 'B.Cu'):        # solid ground: never route signals here
        t = t.replace(f'(layer {layer}\n      (type signal)', f'(layer {layer}\n      (type power)')
    a = t.index('    (class '); z = t.index('  )\n  (wiring')
    t = t[:a] + classes(b) + t[z:]
    k = t.index('    (via "')
    t = t[:k] + keepouts() + t[k:]
    open(dsn, 'w').write(t)
    r = subprocess.run([FR, '-de', dsn, '-do', ses, '-mp', '40', '-mt', '16'], capture_output=True, text=True, timeout=3600)
    open(os.path.join(TMP, 'freerouting.log'), 'w').write(r.stdout + r.stderr)
    assert os.path.exists(ses), 'freerouting wrote no session: see freerouting.log'
    b = pcbnew.LoadBoard(pcb)
    assert pcbnew.ImportSpecctraSES(b, ses)
    pcbnew.SaveBoard(pcb, b)

def pours_and_stitching(pcb):
    b = pcbnew.LoadBoard(pcb)
    gnd = b.FindNet('GND'); W, Lb = L.BOARD['w'], L.BOARD['l']
    for layer, name, clear in ((F, 'gnd-top', 0.3), (IN2, 'gnd-in2', 0.5)):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); z.SetZoneName(name); z.SetLocalClearance(mm(clear))
        z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL); z.SetAssignedPriority(0)
        o = z.Outline(); o.NewOutline()
        for px, py in ((0, 0), (W, 0), (W, Lb), (0, Lb)): o.Append(V(px, py))
        b.Add(z)
    for z in b.Zones():                      # hand soldering: thermal spokes on through-hole ground pins
        if not z.GetIsRuleArea(): z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    # stitching: a ground via every 4 mm wherever one fits, tighter (2 mm) beside the 50 W line
    ob = Obstacles(b); n = 0
    for gx in [2 + 4 * i for i in range(int(W // 4))]:
        for gy in [2 + 4 * j for j in range(int(Lb // 4))]:
            if ob.ok(gx, gy, 0.3, 'GND', clear=0.35, same_gap=1.5):
                v = via(b, 'GND', gx, gy); ob.add_track(v); n += 1
    for t in list(b.GetTracks()):
        if t.GetNetname() in L.RF_50W and t.GetClass() == 'PCB_TRACK' and pcbnew.ToMM(t.GetWidth()) > 2:
            a, c = t.GetStart(), t.GetEnd(); ax, ay, cx, cy = [pcbnew.ToMM(v) - 50 for v in (a.x, a.y, c.x, c.y)]
            ln = math.hypot(cx - ax, cy - ay)
            if ln < 1: continue
            nx, ny = -(cy - ay) / ln, (cx - ax) / ln
            for k in range(int(ln // 2) + 1):
                px, py = ax + (cx - ax) * k * 2 / ln, ay + (cy - ay) * k * 2 / ln
                for sgn in (1, -1):
                    vx, vy = px + sgn * nx * 3.0, py + sgn * ny * 3.0
                    if ob.ok(vx, vy, 0.3, 'GND', clear=0.35, same_gap=0.9):
                        v = via(b, 'GND', vx, vy); ob.add_track(v); n += 1
    pcbnew.SaveBoard(pcb, b)
    return n

def drop_dangling(pcb):
    """Stitching vias that landed where no pour reaches on a second layer are removed, and so are autorouter stubs.
    A ground pad left with too few thermal spokes gets a solid connection."""
    import json
    out = os.path.join(TMP, 'dangling.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-all', '-o', out, pcb], capture_output=True)
    vio = json.load(open(out))['violations']
    key = lambda q: (round(pcbnew.ToMM(q.x), 2), round(pcbnew.ToMM(q.y), 2))
    vias = {(round(i['pos']['x'], 2), round(i['pos']['y'], 2)) for v in vio if v['type'] == 'via_dangling' for i in v['items']}
    stubs = {(round(i['pos']['x'], 2), round(i['pos']['y'], 2)) for v in vio if v['type'] == 'track_dangling' for i in v['items']}
    b = pcbnew.LoadBoard(pcb); n = 0
    for t in list(b.GetTracks()):
        if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND' and key(t.GetPosition()) in vias: b.Delete(t); n += 1
        elif t.GetClass() == 'PCB_TRACK' and not t.IsLocked() and (key(t.GetStart()) in stubs or key(t.GetEnd()) in stubs
                                                                    or key(t.GetPosition()) in stubs):
            b.Delete(t); n += 1
    starved = {m.groups() for v in vio if v['type'] == 'starved_thermal' for i in v['items']
               for m in [re.search(r'pad (\S+) \[GND\] of (\S+)', i['description'])] if m}
    for f in b.GetFootprints():
        for pad in f.Pads():
            if (pad.GetNumber(), f.GetReference()) in starved:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL); n += 1
    pcbnew.SaveBoard(pcb, b)
    return n

def solid_window_pads(b):
    """The LM35's ground pin sits at the window edge, with no room for thermal spokes.
    J7: the antenna's ground braids carry the full RF return, so their pads join the pour all round."""
    for f in b.GetFootprints():
        if f.GetReference() in ('U9', 'SW2', 'D4', 'D5', 'U12', 'U14', 'U6', 'J7'):
            for p in f.Pads(): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if __name__ == '__main__':
    d = 'transverter'; pcb, pro = f'{d}/{d}.kicad_pcb', f'{d}/{d}.kicad_pro'
    b = pcbnew.LoadBoard(pcb)
    if any(t.IsLocked() for t in b.GetTracks()):
        sys.exit('the board already has routing: run layout.py --force first')
    rf50(b); power15(b); reg5(b); ring = fence(b) + xiao_strip(b); solid_window_pads(b)
    ob = Obstacles(b); nv = ground_vias(b, ob, ring)
    pcbnew.SaveBoard(pcb, b); print('hand copper done,', nv, 'ground vias')
    if '--no-autoroute' not in sys.argv:
        autoroute(pcb); print('autorouted')
    print('stitching vias:', pours_and_stitching(pcb))
    L.refill(pcb); print('removed dangling vias and track stubs, solid ground pads where spokes were starved:', drop_dangling(pcb)); L.refill(pcb)
    print('written', pcb)
