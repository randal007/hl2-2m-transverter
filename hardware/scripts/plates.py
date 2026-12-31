#!/usr/bin/env python3
"""The two end plates as KiCad boards. Run from hardware/: python3 scripts/plates.py (needs KiCad's pcbnew module).
Writes end_plates/front_plate.kicad_pcb and rear_plate.kicad_pcb. 145 x 54 mm, two layers, 1.6 mm.
Shielding (owner, 2026-12-31): ground copper covers both faces, joined by vias. It is bare where it has to touch metal: a band round the inside
edge (the case's cut ends), the screw holes, the SMA nuts and the SO-239's flange. Everywhere else solder mask covers it, so nothing inside can short to it.
Numbers match cad/project front_plate.part and rear_plate.part: x from the middle, z down from the case's top (heatsink) face, seen from OUTSIDE.
On the rear plate, x here is the model's x with its sign changed. Change both places together."""
import math, os
import pcbnew as k
mm = k.FromMM; V = lambda x, z: k.VECTOR2I(mm(100 + x), mm(50 - z)); W, H = 145, 54
SCREW = [(-67.8, -4.3), (67.8, -4.3), (-67.8, -49.7), (67.8, -49.7)]
FRONT = dict(name='front_plate',
    # opening: (x, z, width, height, corner, copper kept back by). A round one has height 0.
    cuts=[(58.5, -14.9, 6.8, 0, 0, .6), (8.5, -11.9, 13, 7.5, 2.5, 1), (8, -39, 6.6, 0, 0, .4)],
    npth=[(45.23, -12.6, 3.4), (37.23, -12.6, 3.4)], gnd=[], ring=[(8, -39, 10)], flange=None,
    text=[('POWER', 58.5, -26.5, 3), ('TX', 45.23, -20.5, 3), ('ON', 37.23, -20.5, 3), ('2M TRANSVERTER', -32, -18, 5), ('28 MHz IN AND OUT   50 W', -30, -26, 2.8),
          ('USB', 8.5, -19.5, 2.6), ('WI-FI', 8, -47, 2.6), ('CAUTION: HOT FINS', -30, -38, 4)])
REAR = dict(name='rear_plate',
    cuts=[(60, -8.3, 6.8, 0, 0, .4), (46, -8.3, 6.8, 0, 0, .4), (32, -8.3, 6.8, 0, 0, .4), (17.5, -15.6, 8.9, 0, 0, .6), (-2.5, -13.65, 16.4, 8.5, .5, 2),
          # Fan lead: 7 mm past the plug's wire end (z -24), so the wires leave straight and turn once, gently (owner, 2026-12-31; it was at -19.5).
          (-62.4, -31, 11, 8, 1.5, 1.5), (-28.4, -23, 16, 0, 0, .5)],
    npth=[], gnd=[(-28.4 + a, -23 + b) for a in (-9.1, 9.1) for b in (-9.1, 9.1)], ring=[(60, -8.3, 10), (46, -8.3, 10), (32, -8.3, 10)], flange=(-28.4, -23, 25.4),
    text=[('TX IF', 60, -17.5, 2.3), ('RX IF', 46, -17.5, 2.3), ('116 MHz', 32, -17.5, 2.3), ('PTT', 17.5, -26, 2.8), ('+', 1.45, -21.5, 3), ('-', -6.45, -21.5, 3),
          ('13.8 V', -2.5, -26, 3), ('15 A FUSE', -2.5, -30.5, 2.2), ('FAN', -62.4, -39, 2.4), ('ANT', -28.4, -41, 3.6), ('50 W MAX', -28.4, -46.5, 2.4)])

def rrect(x, z, w, h, r, n=8):
    if not h: return [(x + w/2*math.cos(a), z + w/2*math.sin(a)) for a in (2*math.pi*i/72 for i in range(72))]
    out = []
    for cx, cz, a0 in ((w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180), (w/2 - r, -h/2 + r, 270)):
        out += [(x + cx + r*math.cos(math.radians(a0 + 90*i/n)), z + cz + r*math.sin(math.radians(a0 + 90*i/n))) for i in range(n + 1)]
    return out
def colour(path):
    # Black solder mask, white lettering, so KiCad's 3D view and the maker's notes agree
    s = open(path).read(); mask = lambda side: f'(layer "{side}.SilkS" (type "{"Top" if side == "F" else "Bottom"} Silk Screen") (color "White")) (layer "{side}.Mask" (type "{"Top" if side == "F" else "Bottom"} Solder Mask") (color "Black") (thickness 0.01))'
    stack = f'(stackup {mask("F")} (layer "F.Cu" (type "copper") (thickness 0.035)) (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)) (layer "B.Cu" (type "copper") (thickness 0.035)) {mask("B")} (copper_finish "HAL lead-free") (dielectric_constraints no))'
    if '(stackup' not in s: open(path, 'w').write(s.replace('(setup', '(setup ' + stack, 1))
def make(p):
    os.makedirs('end_plates', exist_ok=True); path = f"end_plates/{p['name']}.kicad_pcb"
    b = k.NewBoard(path); b.SetCopperLayerCount(2); ds = b.GetDesignSettings(); ds.SetBoardThickness(mm(1.6)); ds.m_CopperEdgeClearance = mm(.3)
    t = b.GetTitleBlock(); t.SetTitle(f"2 m transverter, {p['name'].replace('_', ' ')}"); t.SetRevision('1'); t.SetCompany('Randal Warren, VE7NHW'); t.SetComment(0, 'CERN-OHL-S v2'); b.SetTitleBlock(t)
    net = k.NETINFO_ITEM(b, 'GND'); b.Add(net)
    def seg(a, c, layer, w=.1):
        s = k.PCB_SHAPE(b, k.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
    def arc(c, r, a0):
        q = lambda a: V(c[0] + r*math.cos(math.radians(a)), c[1] + r*math.sin(math.radians(a)))
        s = k.PCB_SHAPE(b, k.SHAPE_T_ARC); s.SetArcGeometry(q(a0), q(a0 + 45), q(a0 + 90)); s.SetLayer(k.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    def edge(x, z, w, h, r):
        if not h:
            s = k.PCB_SHAPE(b, k.SHAPE_T_CIRCLE); s.SetCenter(V(x, z)); s.SetEnd(V(x + w/2, z)); s.SetLayer(k.Edge_Cuts); s.SetWidth(mm(.1)); return b.Add(s)
        l, rr, u, d = x - w/2, x + w/2, z + h/2, z - h/2
        for a, c in (((l + r, u), (rr - r, u)), ((rr, u - r), (rr, d + r)), ((rr - r, d), (l + r, d)), ((l, d + r), (l, u - r))): seg(a, c, k.Edge_Cuts)
        for c, a in (((rr - r, u - r), 0), ((l + r, u - r), 90), ((l + r, d + r), 180), ((rr - r, d + r), 270)): arc(c, r, a)
    edge(0, -H/2, W, H, 2)
    for x, z, w, h, r, _ in p['cuts']: edge(x, z, w, h, r)
    def poly(pts, layer, holes=()):
        s = k.PCB_SHAPE(b, k.SHAPE_T_POLY); q = k.SHAPE_POLY_SET(); q.NewOutline()
        for a in pts: q.Append(V(*a))
        for ho in holes:
            q.NewHole()
            for a in ho: q.Append(V(*a), -1, -1) if False else q.Hole(0, q.HoleCount(0) - 1).Append(V(*a))
        q.Fracture(); s.SetPolyShape(q); s.SetFilled(True); s.SetWidth(0); s.SetLayer(layer); b.Add(s)
    # Bare copper
    poly(rrect(0, -H/2, W, H, 2), k.B_Mask, [rrect(0, -H/2, W - 6, H - 6, 1)])
    opening = {(c[0], c[1]): c[2] for c in p['cuts']}
    for x, z, d in p['ring']:
        for l in (k.F_Mask, k.B_Mask): poly(rrect(x, z, d, 0, 0), l, [rrect(x, z, opening[(x, z)] + .4, 0, 0)])
    if p['flange']: x, z, w = p['flange']; poly(rrect(x, z, w, w, 1), k.F_Mask, [rrect(x, z, 16.4, 0, 0)])
    def hole(ref, x, z, drill, pad):
        f = k.FOOTPRINT(b); f.SetReference(ref); f.SetValue('hole'); f.SetPosition(V(x, z)); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetAttributes(k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES | k.FP_BOARD_ONLY)
        q = k.PAD(f); q.SetShape(k.PAD_SHAPE_CIRCLE); q.SetDrillSize(k.VECTOR2I(mm(drill), mm(drill))); q.SetSize(k.VECTOR2I(mm(pad or drill), mm(pad or drill)))
        if pad: q.SetAttribute(k.PAD_ATTRIB_PTH); q.SetLayerSet(q.PTHMask()); q.SetNumber('1'); q.SetLocalZoneConnection(k.ZONE_CONNECTION_FULL)
        else: q.SetAttribute(k.PAD_ATTRIB_NPTH); q.SetLayerSet(q.UnplatedHoleMask())
        f.Add(q); q.SetPosition(V(x, z)); b.Add(f)
        if pad: q.SetNet(net)
    n = 0
    for x, z in SCREW + p['gnd']: n += 1; hole(f'H{n}', x, z, 3.3, 7.6 if (x, z) in SCREW else 6.5)
    for x, z, d in p['npth']: n += 1; hole(f'H{n}', x, z, d, 0)
    # Ground copper, both faces
    for layer in (k.F_Cu, k.B_Cu):
        z = k.ZONE(b); z.SetLayer(layer); z.SetNet(net); z.SetLocalClearance(mm(.3)); z.SetMinThickness(mm(.25)); z.SetPadConnection(k.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_NEVER)
        o = z.Outline(); o.NewOutline()
        for a in rrect(0, -H/2, W - .8, H - .8, 1.6): o.Append(V(*a))
        b.Add(z)
    keep = [(c[0], c[1], c[2] + 2*c[5], c[3] and c[3] + 2*c[5], c[4] + c[5]) for c in p['cuts']] + [(x, z, d + 2, 0, 0) for x, z, d in p['npth']]
    for x, z, w, h, r in keep:
        a = k.ZONE(b); a.SetIsRuleArea(True); a.SetDoNotAllowZoneFills(True); a.SetDoNotAllowTracks(True); a.SetDoNotAllowVias(True); a.SetDoNotAllowPads(False); a.SetDoNotAllowFootprints(False)
        a.SetLayerSet(k.LSET.AllCuMask(2)); o = a.Outline(); o.NewOutline()
        for q in rrect(x, z, w, h, r): o.Append(V(*q))
        b.Add(a)
    # Lettering
    def text(s, x, z, h, layer, bold=True):
        q = k.PCB_TEXT(b); q.SetText(s); q.SetLayer(layer); q.SetTextSize(k.VECTOR2I(mm(h), mm(h))); q.SetTextThickness(mm(h*(.18 if bold else .13))); q.SetPosition(V(x, z)); q.SetMirrored(layer == k.B_SilkS); b.Add(q); return q
    boxes = [text(s, x, z, h, k.F_SilkS).GetBoundingBox() for s, x, z, h in p['text']]
    text(f"{p['name'].replace('_', ' ').upper()}, INSIDE   VE7NHW   REV 1", -30, -44, 1.5, k.B_SilkS, False)
    text('JLCJLCJLCJLC', 38, -44, 1.2, k.B_SilkS, False)      # JLCPCB prints its order number over this
    # Vias joining the two faces: every 10 mm round the edge, 15 mm in the middle
    bare = [(x, z, d/2) for x, z, d in p['ring']] + [(x, z, 3.8) for x, z in SCREW + p['gnd']] + ([(p['flange'][0], p['flange'][1], 18.5)] if p['flange'] else [])
    def ok(x, z):
        q = V(x, z)
        if any(math.hypot(x - a, z - c) < r + .8 for a, c, r in bare): return False
        for a, c, w, h, _ in keep:
            if (math.hypot(x - a, z - c) < w/2 + .7) if not h else (abs(x - a) < w/2 + .7 and abs(z - c) < h/2 + .7): return False
        return not any(e.GetInflated(mm(.6)) .Contains(q) if hasattr(e, 'GetInflated') else (e.GetLeft() - mm(.6) < q.x < e.GetRight() + mm(.6) and e.GetTop() - mm(.6) < q.y < e.GetBottom() + mm(.6)) for e in boxes)
    spots = [(-65 + 10*i, z) for i in range(14) for z in (-4, -50)] + [(s*68.5, -13 - 9.3*i) for s in (-1, 1) for i in range(4)] + [(-60 + 15*i, -15 - 12*j) for i in range(9) for j in range(3)]; c = 0
    for x, z in spots:
        if ok(x, z):
            v = k.PCB_VIA(b); v.SetPosition(V(x, z)); v.SetDrill(mm(.3)); v.SetWidth(mm(.6)); v.SetNet(net); b.Add(v); c += 1
    k.ZONE_FILLER(b).Fill(b.Zones()); k.SaveBoard(path, b); colour(path); print(path, n, 'holes', len(p['cuts']), 'openings', c, 'vias')
if __name__ == '__main__':
    for p in (FRONT, REAR): make(p)
