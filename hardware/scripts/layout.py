"""Build or update the four-layer board, transverter/transverter.kicad_pcb.

    python3 layout.py            # new board from the schematic: outline, layers, rules, RF-path placement
    python3 layout.py --outline  # existing board: redraw the outline and windows, move the edge parts only

Run from hardware/, with KiCad's Python (pcbnew). The outline is not final: change the numbers in BOARD
once the case is measured, then run with --outline. Everything else on the board is left alone.

Coordinates below are board coordinates in mm: x from the left edge, y from the FRONT edge (front plate
at y=0, rear plate at y=BOARD['l']), looking at the top (component) side. Parts on the end plates are
placed from the edge they sit on, so they follow the edge when the outline changes.
"""
import json, os, re, subprocess, sys
import pcbnew

# ---- outline: adjust after measuring the case -------------------------------------------------
BOARD = dict(
    w=139.0,          # across the case (x). Case inside width minus the slot clearance.
    l=146.0,          # front plate to rear plate (y). Case length minus the end-plate gaps.
    corner=1.0,       # corner radius
    panel_gap=2.0,    # board edge to the inside face of each end plate (3D model: 2.0)
    plate=1.6,        # end-plate thickness (a 1.6 mm circuit board)
    # windows for parts that stand on the heatsink below the board: (x centre, y centre, width, height)
    module_window=(99.9, 51.25, 69.6, 22.5),    # left edge 0.9 mm off the module's flange, to leave room for the shield strip
    # (3D model: 20.4 mm tall, which ran 1 mm into the module window; shortened to leave a 1.5 mm web)
    # Front row, left to right: LM35, 85 C switch, U14 (XIAO's 7805), 1.75 mm webs between them.
    sensor_window=(99.5, 29.55, 12.6, 17.9),
    switch_window=(113.85, 29.55, 12.6, 17.9),
    reg5x_window=(128.2, 29.55, 12.6, 17.9),
    # U6 (main 7805) lies on its side at the rear right, tab to the left: the case screw's head at (122, 125.5)
    # takes up the space between the case wall and the board, so the tab and its block must stay below y 128.8.
    reg5_window=(121.25, 134.0, 17.9, 12.6),
)
WINDOWS = [k for k in BOARD if k.endswith('_window')]
FAN_NUTS = [(17.0, 20.5), (122.0, 20.5), (17.0, 125.5), (122.0, 125.5)]   # under the board: heads of the four screws that hold the case to the heatsink, 105 mm apart (the 140 mm fan's own screws stop in the heatsink)
ORIGIN = (50.0, 50.0)     # where the board's front-left corner sits on the KiCad sheet

# ---- stackup (JLCPCB JLC04161H-7628, 1.6 mm) and rules ----------------------------------------
# signal / solid ground / slow signals and power / ground. 0.21 mm prepreg under the top layer gives
# 50 ohm at about 0.35 mm; the 50 W lines (2.8 mm) clear both inner layers and use the bottom layer.
NETCLASSES = {
    # name: (track width, clearance, via diameter, via drill)
    'Default': (0.25, 0.15, 0.6, 0.3),
    'RF_mW':   (0.35, 0.3, 0.6, 0.3),    # 50 ohm microstrip over In1 ground
    'RF_50W':  (2.8, 1.0, 0.8, 0.4),     # 50 ohm over the bottom layer, inner layers cleared
    'Power':   (1.5, 0.2, 0.8, 0.4),
    'Power15A':(5.0, 0.2, 1.0, 0.5),     # 0.2 clearance so the INA226 (MSOP, 0.5 mm pitch) can sit on it     # supply to the module: also poured on outer layers
}
RF_mW = ['/LO_TX', '/LO_RX', '/RX_IN', '/RX_K2', '/TX_A', '/TX_DRV', 'Net-(C1-Pad2)', 'Net-(C4-Pad2)', 'Net-(C10-Pad1)',
         'Net-(C10-Pad2)', 'Net-(C16-Pad2)', 'Net-(C22-Pad2)', 'Net-(C25-Pad2)', 'Net-(C26-Pad1)', 'Net-(C30-Pad2)',
         'Net-(C35-Pad2)', 'Net-(C36-Pad2)', 'Net-(C42-Pad2)', '/RX_IF', 'Net-(C46-Pad1)', 'Net-(C100-Pad1)', 'Net-(C101-Pad1)', 'Net-(C105-Pad2)', 'Net-(U15-OUT{slash}5V)', 'Net-(C48-Pad2)', 'Net-(J1-In)',
         'Net-(J2-In)', 'Net-(J3-In)', 'Net-(K2-NO_A)', 'Net-(U1-IF)', 'Net-(U1-RF)', 'Net-(U2-IN)', 'Net-(U3-IN)',
         'Net-(U4-IN)', 'Net-(U5-IF)', 'Net-(U5-RF)', 'Net-(U7-RF_IN)', 'Net-(J9-In)', 'Net-(U2-OUT{slash}5V)', 'Net-(U3-OUT{slash}5V)',
         'Net-(U4-OUT{slash}5V)', '/RX_RF']
RF_50W = ['Net-(U7-RF_OUT)', 'Net-(C66-Pad1)', 'Net-(DC1-IN)', 'Net-(DC1-OUT)', 'Net-(J7-In)']
POWER15 = ['/VIN_F', '/VMOD', 'Net-(F1-Pad1)', 'Net-(J4-+)']
POWER = ['/+12V', '/+5V', '/5V_TX', '/5V_RX', '/5V_X', '/COIL_N', '/FAN_N',
         'Net-(F2-Pad2)', 'Net-(D11-K)', 'Net-(D12-A)', 'Net-(L19-Pad1)', 'Net-(U14-IN)']   # supply lines: 2 A fuse, fan, XIAO

# ---- edge parts: (ref, edge, x, setback, rotation) ---------------------------------------------
# setback = how far the footprint origin sits inside the board edge. Rotation turns each footprint
# so its panel side faces the edge: tv: footprints face -y; the SMA faces +x; the LEDs face +y.
# SMA: flange 0.1 mm inside the edge, so its pads (which reach the flange) clear the edge line.
EDGE = [
    ('J1', 'rear', 9.5, 2.64, 270),    # TX IN (HL2 RF1). SMA flange at the board edge.
    ('J2', 'rear', 23.5, 2.64, 270),   # RX OUT (HL2 IO board J9)
    ('J3', 'rear', 37.5, 2.64, 270),   # 116 MHz LO (HL2 CL2)
    ('J5', 'rear', 52.0, 2.6, 180),    # PTT RCA
    ('J4', 'rear', 72.0, None, 180),   # Powerpole: mating face at the outside of the plate (set below)
    ('J7', 'rear', None, 16.5, 180),   # SO-239: wire hole and braid pads, right under relay K1's antenna contact
    ('J8', 'rear', 129.4, 3.3, 0),     # 3-pin PC fan header, pin 1 here; centred on x 131.9, clear of the case slot
    ('SW1', 'front', 128.0, 14.6, 0),  # flange 0.8 mm inside the edge; use the 8.9 mm bushing
    ('D4', 'front', 108.0, 4.9, 180),  # ON (green): lens tip at the edge
    ('D5', 'front', 116.0, 4.9, 180),  # TX (red)
]

# ---- RF path placement: ref -> (x, y, rotation) ----------------------------------------------
# Shield can (58 x 112 mm) over x 5..63, y 21.2..133.2. First TX filter at the front-left, farthest from
# the output filter and antenna. LO_TX and LO_RX leave the splitter on In2 as striplines (In1 and the
# bottom layer are both ground), so they never cross the IF lines on the top layer.
# Walls are strips of blank copper-clad board, so the ground strip is 4 mm wide: a 1.6 mm wall plus 1.2 mm each side to solder.
SHIELD = (5.2, 21.2, 62.6, 134.2)          # centre of the walls: 57.4 x 113 mm
SHIELD_STRIP = 4.0
# Ground strip round the XIAO for an optional shield can: left, back and right; the front is the board edge.
# 1.2 mm wide, bare of solder mask, vias every 3 mm (route.py). No vias under the XIAO itself.
XIAO_STRIP = (64.9, 1.3, 91.1, 22.2)
XIAO_NOVIA = (69.2, 0.0, 86.8, 21.0)
P = {}
def put(ref, x, y, rot=0): P[ref] = (round(x, 3), round(y, 3), rot)

def bandpass(nodes, Y, caps, coils, trims, couples, first_side=1):
    """Top-coupled bandpass with its resonator nodes on a line at y=Y. Coils alternate below and above
    the line, which doubles the distance between neighbours and cuts their mutual coupling. Each trimmer
    sits opposite its coil, with the fixed capacitor beside the trimmer. couples: (ref, x) in signal order."""
    ltr = nodes[-1] > nodes[0]
    side = first_side
    for xn, c, l, t in zip(nodes, caps, coils, trims):
        put(l, xn, Y + side * 4.6, 270 if side > 0 else 90)          # pad 1 at the line, pad 2 to ground
        put(t, xn, Y - side * 4.1, 90 if side > 0 else 270)
        put(c, xn + 3.6, Y - side * 2.9, 90 if side > 0 else 270)
        side = -side
    for ref, x in couples: put(ref, x, Y, 0 if ltr else 180)

def amp_down(u, x, ytop, l, caps, cin, cout, cin_at=None):
    """PGA-103+ turned so the signal runs down x: IN at (x, ytop), OUT at (x, ytop+3). The bias choke
    goes left from the output node, its decoupling capacitors beyond it; DC block below."""
    put(u, x + 1.95, ytop + 1.5, 0)
    if cin_at: put(cin, *cin_at)
    put(l, x - 2.9, ytop + 3.0, 0)                                   # pad 2 at the output node
    for k, c in enumerate(caps): put(c, x - 6.2 - 2.5 * k, ytop + 5.8, 90)
    put(cout, x, ytop + 5.8, 270)                                    # pad 1 at the top

# TX row 1, line at y=34, left to right: mixer U1, filter 1, then down through amplifier U2.
Y1 = 34.0
put('U1', 14.0, Y1 - 2.54, 90)            # RF out bottom right (16.54, Y1), IF bottom centre, LO top left
put('R3', 11.0, Y1 + 2.8, 180); put('R2', 14.0, Y1 + 5.2, 90); put('R1', 11.0, Y1 + 7.6, 180)
put('C1', 20.4, Y1, 0)
bandpass([24.5, 33.5, 42.5], Y1, ['C2', 'C5', 'C8'], ['L1', 'L2', 'L3'], ['C3', 'C6', 'C9'],
         [('C4', 29.0), ('C7', 38.0), ('C10', 46.9)], first_side=-1)
amp_down('U2', 50.6, Y1 + 5.4, 'L4', ['C12', 'C13', 'C14'], 'C11', 'C15', cin_at=(50.6, Y1 + 2.6, 270))
# TX_A runs back left at about y=48 to the start of row 2.
# TX row 2, line at y=60, left to right: filter 2, pad, then down through amplifier U3, pad, and out of
# the shield at y=74 to the module input, which is reached from the rear side between its ground leads.
Y2 = 60.0
put('C16', 11.6, Y2, 0)
bandpass([16.0, 25.0, 34.0], Y2, ['C17', 'C20', 'C23'], ['L5', 'L6', 'L7'], ['C18', 'C21', 'C24'],
         [('C19', 20.5), ('C22', 29.5), ('C25', 38.4)], first_side=-1)
put('R4', 41.4, Y2 + 2.0, 90); put('R5', 44.2, Y2, 0); put('R6', 47.0, Y2 + 2.0, 90)
put('C26', 50.0, Y2, 0)
amp_down('U3', 54.0, Y2 + 2.6, 'L8', ['C27', 'C28', 'C29'], 'C26', 'C30')
put('R7', 57.0, Y2 + 10.6, 0); put('R8', 54.0, Y2 + 12.2, 270); put('R9', 57.0, Y2 + 13.8, 0)
put('C59', 78.5, 73.5, 90)                # DC block right under the module's RF input lead (x=78.5)
# RX: in through the shield wall at y=91, down through amplifier U4, then the line at y=108 runs right to
# left through filter 3 to mixer U5; the IF low-pass and pad go down to J2.
put('C31', 60.0, 91.0, 180)
amp_down('U4', 56.0, 93.0, 'L9', [], 'C31', 'C35')
for k, c in enumerate(['C32', 'C33', 'C34']): put(c, 49.6, 96.0 - 2.4 * k, 0)
Y4 = 108.0
put('C36', 52.4, Y4, 180)
bandpass([48.0, 39.0, 30.0], Y4, ['C37', 'C40', 'C43'], ['L10', 'L11', 'L12'], ['C38', 'C41', 'C44'],
         [('C39', 43.5), ('C42', 34.5), ('C45', 25.6)], first_side=1)
put('U5', 19.3, Y4 - 2.54, 90)            # RF in bottom right (21.84, Y4), IF bottom centre, LO top left
# revision 1.1: mixer network, 28 MHz amplifier, 16 dB pad and low-pass. Its tracks were drawn by hand, none of them are in route.py
put('L13', 19.3, Y4 + 7.6, 270)
put('R59', 22.2, 113.0, 0); put('L22', 23.6, 110.7, 180); put('C100', 25.4, 113.3, 270); put('C101', 18.7, 119.4, 270)
put('U15', 22.2, 121.4, 90); put('C105', 24.9, 126.64, 270); put('L23', 28.25, 124.8, 180); put('C102', 27.78, 121.52, 90)
put('C103', 25.7, 121.52, 90); put('C104', 23.6, 117.3, 180); put('R10', 24.9, 130.2, 270); put('R11', 22.2, 129.29, 180)
put('R12', 19.55, 130.2, 270); put('C46', 17.6, 130.2, 270); put('L24', 14.7, 129.25, 180); put('C47', 11.9, 130.2, 270)
# LO splitter just inside the rear wall above J3 (x=37.5); both outputs drop to In2.
put('C48', 37.5, 130.4, 90)               # from J3 up to the node at y=128.5
put('C49', 37.5, 126.0, 90)                # node shunt
put('L14', 34.7, 128.5, 180); put('C50', 31.6, 125.6, 90)      # to LO_TX
put('L15', 40.3, 128.5, 0); put('C51', 43.4, 125.6, 90)        # to LO_RX
put('R13', 37.5, 123.0, 0)

# Power module and the 50 W path. The output lead (x=122) jogs right to a low-pass column at x=126, which
# turns left at y=114 into the coupler. The coupler is set 4 mm off the column so its forward sense pad
# stays clear of the 2.8 mm line, and its output pad lands on relay K1's NO contact. The antenna contact
# drops straight to the SO-239 wire.
put('U7', 99.5, BOARD['l'] / 2 - 11.3, 0)  # lead edge of the module; body in the window toward the front
XO, YC = 127.5, 114.0
DCX = XO - 14.3                            # coupler centre: IN pad at XO-4, OUT pad at XO-24.6
K1X = DCX - 10.3 - 25.0                    # K1 rotated 90: NO A at K1X+25, COM A at K1X+20, NC A at K1X+15
ANTX = K1X + 20.0
# The line drops straight off the module's output lead (ground leads 1.4 mm either side), then turns 45
# degrees into the column. The inner shunt capacitors sit 5 mm off the column so the turn clears them. C67 and C68
# sit in the gap between the two coils, so neither coil's body hangs over a capacitor.
put('C64', XO - 5.0, 78.0, 180); put('C65', XO + 4.0, 78.0, 0)
put('L16', XO, 85.65, 270)
put('C66', XO - 5.0, 94.5, 180); put('C67', XO + 4.0, 92.7, 0); put('C68', XO + 4.0, 96.2, 0)
put('L17', XO, 103.2, 270)
put('C69', XO + 4.0, 110.5, 0); put('C70', XO + 4.0, 114.0, 0)
put('DC1', DCX, YC, 180)                   # IN at the right end, sense line 3 mm toward the front
put('K1', K1X, YC, 90)
put('C73', DCX - 5.7, YC + 4.6, 270)       # tune pads: fit only after measuring
put('C74', ANTX + 4.2, 122.0, 0); put('R26', ANTX - 4.2, 122.0, 180)
put('D7', DCX + 6.8, YC - 6.2, 0); put('R22', DCX + 10.6, YC - 6.2, 90)      # forward detector and 137 ohm
put('D6', DCX - 3.4, YC - 6.2, 180); put('R23', DCX - 7.2, YC - 6.2, 90)     # reflected
put('K2', 84.0, 97.0, 270)                # top row: NO A, COM A (RX_IN), NC A (RX_RF), coil
put('R27', 76.6, 93.5, 180)
# XIAO ESP32S3 monitor: front centre, USB toward the front plate. About 40 mm from the 50 W column and
# 110 mm from the antenna wire; the shield can stands between it and the TX filter and IF lines. Its
# 3.3 V buck runs near 4 MHz (7th harmonic = 28 MHz, the IF), so keep it away from the IF paths.
put('U12', 78.0, 10.5, 0)          # soldered flat, USB end on the front edge (USB-C through the front plate)
# module supply decoupling at the VDD (x=110) and VGG (x=83) leads
put('C61', 108.6, 73.0, 270); put('C62', 111.4, 73.0, 270); put('C63', 108.8, 80.0, 0)
put('C60', 83.0, 73.5, 270); put('R58', 85.0, 74.0, 270)

# ---- Power, control and monitor ----------------------------------------------------------------
# The module window splits the board into a front half and a rear half. Slow signals cross on In2 under
# the right-hand side of the shield can (x 55 to 63). The region behind the module (x 64 to 118, y 74 to
# 104) is boxed in by the module, the 50 W column, the coupler and K1, so it holds only the 15 A path and
# the parts that must sit on it. Everything else is at the front, away from the 50 W path.
def grid(refs, x0, y0, dx=0.0, dy=0.0, rot=0):
    for k, r in enumerate(refs): put(r, x0 + dx * k, y0 + dy * k, rot)

# RX input: K2 lies with its contacts toward K1; the 300 MHz low-pass sits inside the shield before U4.
put('K2', 84.0, 97.0, 90)                  # bottom row: A1, NO A (49.9 ohm), COM A (to the low-pass), NC A (RX_RF)
put('R27', 90.6, 101.4, 90); put('D9', 76.8, 97.0, 90)        # 49.9 ohm load; coil flyback diode
put('C31', 55.86, 89.9, 270)                # DC block into U4
put('C92', 56.4, 86.9, 0); put('L20', 58.62, 89.2, 0); put('C91', 59.45, 86.4, 90)
put('L21', 52.5, 86.9, 180)               # to ground: keeps HF and static out of U4 (revision 1.1)
# 15 A path: Powerpole J4 -> fuse F1 (in the gap between the shield and K1) -> VIN_F along y 77 to 84 ->
# shunt R18 -> VMOD -> module VDD lead (x 110). The INA226 reads the shunt over two thin Kelvin lines.
put('F1', 68.5, 111.8, 90)
put('D3', 84.0, 88.2, 0); put('C55', 91.0, 88.2, 270); put('C54', 96.5, 92.5, 0)
put('R18', 100.0, 80.5, 0)
put('U11', 100.0, 74.2, 180); put('C84', 95.0, 72.4, 180)   # INA226 right at the shunt: Kelvin lines a few mm long
put('C61', 115.5, 71.9, 0); put('C62', 115.5, 74.2, 0); put('C63', 115.0, 79.6, 0)
put('F2', 110.0, 87.2, 270)                # 2 A to the power switch at the front
put('J6', 114.0, 89.0, 0)                  # test header: FWD, REF, 5V, GND
put('R24', 106.5, 101.0, 0); put('C71', 106.5, 103.5, 0)       # reflected detector load
put('R25', 117.0, 101.0, 0); put('C72', 117.0, 103.5, 0)       # forward detector load
# Heatsink windows: the LM35 and the 85 C switch lie in them, tab down on the heatsink, leads at the front edge.
put('U9', 102.04, 18.6, 180); put('SW2', 116.39, 18.6, 180)
# Front strip, ahead of the shield. Sequencer and TX/RX switching (left), SWR trip, buffers, INA226 (right).
grid(['R28', 'Q4', 'R29', 'D8', 'C75', 'R30', 'Q5', 'D10', 'R31', 'C76'], 3.0, 3.5)
# The left parts start 3.5 mm in: the case's slot rails rub on the outer 3.4 mm of both side edges.
for r, x in zip(['R28', 'Q4', 'R29', 'D8', 'C75', 'R30', 'Q5', 'D10', 'R31', 'C76'],
                [4.5, 7.45, 10.4, 13.8, 17.4, 20.2, 23.8, 27.8, 31.4, 34.2]):
    put(r, x, 3.5, 90 if r[0] in 'RC' else 0)
for r, x in zip(['Q1', 'R14', 'D1', 'C52', 'R15', 'Q2'], [5.45, 8.43, 11.41, 14.8, 17.6, 21.2]):
    put(r, x, 9.5, 90 if r[0] in 'RC' else 0)
for r, x in zip(['R16', 'R17', 'D2', 'C53', 'Q3'], [4.5, 6.5, 9.45, 13.0, 16.6]):
    put(r, x, 15.5, 90 if r[0] in 'RC' else 0)
put('U8', 30.0, 10.5, 0); put('R33', 36.0, 10.5, 90); put('C78', 39.0, 10.5, 90)
put('RV2', 38.0, 16.5, 0)
put('U13', 51.0, 10.0, 0); put('C88', 51.0, 3.5, 0)
grid(['R50', 'R51', 'R52'], 60.2, 4.0, dy=2.5)
grid(['C85', 'C86', 'C87', 'R48', 'R49'], 63.0, 2.8, dy=3.5, rot=90)
# 100 pF at the XIAO pins, between each pin and the ground strip (FAN_FORCE on pin 3; MON_TX, MON_SEQ, INHIBIT, MON_BIAS on 11..8)
put('C94', 78.0 - 11.35, 10.5 - 2.54, 180)
# Beside the XIAO's right-hand pins: status inputs and the INHIBIT gate, 100 pF at each pin.
grid(['Q10', 'R53', 'Q11', 'R54'], 94.0, 2.4, dy=3.05)
grid(['C95', 'C96', 'C93', 'C97'], 78.0 + 11.35, 10.5, dy=2.54)        # MON_TX, MON_SEQ, INHIBIT, MON_BIAS
grid(['Q12', 'R55', 'Q13', 'R56'], 90.3, 28.5, dy=3.05)
# Between the XIAO and the sensor window: fan and over-temperature comparators.
put('U10', 75.1, 33.0, 0)
grid(['R36', 'R37', 'R38', 'R39', 'R40'], 66.3, 27.6, dy=2.4)
grid(['R41', 'R42', 'R43', 'R44', 'R45'], 69.7, 27.6, dy=2.4)
grid(['R46', 'R47', 'C81'], 80.55, 27.6, dy=2.4)
# LM35 support and front lights
put('R34', 97.0, 15.3, 0); put('R35', 100.6, 15.3, 0); put('C80', 104.2, 15.3, 0); put('C79', 97.5, 13.2, 0)
put('R20', 102.2, 6.2, 0); put('R21', 110.7, 5.0, 90)
# Bias enable and RV1 (gate voltage), in the strip between the front lights and the windows.
put('RV1', 118.18, 10.0, 0); put('C77', 106.9, 11.9, 0); put('Q7', 106.6, 7.9, 0); put('R32', 109.65, 8.9, 90)
put('Q6', 108.6, 15.2, 0); put('Q8', 112.8, 15.2, 0)
# XIAO supply: jumper and filter, then U14 bolted to the heatsink through its window; its capacitors sit by its leads.
put('SW3', 102.75, 8.95, 0); put('L19', 98.45, 9.4, 0); put('U14', 130.74, 18.6, 180)
put('C90', 116.6, 15.0, 90); put('C89', 119.35, 15.0, 90); put('D12', 99.5, 3.0, 0)
# Rear right: main 7805 U6 on the heatsink through its window (leads at the right, tab to the left), and the fan driver.
put('U6', 132.2, 136.54, 90); put('C57', 134.65, 135.97, 90); put('C56', 132.2, 127.7, 0)
put('C82', 130.2, 122.8, 0); put('L18', 125.0, 119.2, 0); put('C83', 125.0, 122.2, 0); put('D11', 124.0, 125.3, 0)
put('Q14', 113.0, 119.6, 0); put('Q9', 118.0, 119.6, 0); put('R57', 113.0, 123.2, 0)
# PTT input filter beside the RCA jack
put('R19', 60.5, 138.5, 90); put('C58', 60.5, 142.4, 90)
put('D13', 9.6, 120.0, 0)  # keeps a switched-off transverter from pulling the shared PTT line down
# Added after the board review (2026-12-30). C81 sits 0.5 mm further right, so its +12V via fits between it and U10.
put('C81', 81.05, 32.4, 0)
put('C98', 24.75, 11.3, 270)                 # 1 nF right at U8's SWR input
put('C99', 75.3, 74.45, 180); put('J9', 70.9, 74.45, 180)     # drive test socket, left of C59
for r, x, y in [('TP1', 73.0, 90.5), ('TP2', 85.0, 24.9), ('TP3', 17.0, 12.5), ('TP4', 21.5, 6.5), ('TP5', 93.5, 17.5), ('TP6', 85.0, 71.0),
                ('TP7', 81.5, 35.5), ('TP8', 97.5, 77.25), ('TP9', 104.3, 77.2), ('TP10', 10.5, 12.5), ('TP11', 31.5, 6.5), ('TP12', 28.0, 6.5),
                ('TP13', 85.0, 30.5), ('TP14', 24.5, 6.5), ('TP15', 13.8, 12.5), ('TP16', 38.6, 4.6), ('TP17', 85.0, 27.7), ('TP18', 87.7, 71.4)]: put(r, x, y)
STAGE = (BOARD['w'] + 15, 0)               # parts not placed yet wait to the right of the board

# ---- helpers ------------------------------------------------------------------------------------
mm = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(mm(ORIGIN[0] + x), mm(ORIGIN[1] + y))

def parse(t):
    st = [[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m[2] == '(': st.append([])
        elif m[2] == ')': x = st.pop(); st[-1].append(x)
        else: st[-1].append(m[1] if m[1] is not None else m[3])
    return st[0][0]
get = lambda n, k: [x for x in n if isinstance(x, list) and x and x[0] == k]

def netlist(sch):
    out = '/tmp/transverter_layout.net' if not os.environ.get('TMPDIR') else os.path.join(os.environ['TMPDIR'], 'transverter_layout.net')
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '-o', out, sch], check=True, capture_output=True)
    s = parse(open(out).read())
    comps = {}
    for c in get(get(s, 'components')[0], 'comp'):
        ref = get(c, 'ref')[0][1]
        props = {get(p, 'name')[0][1]: (get(p, 'value')[0][1] if get(p, 'value') else '') for p in get(c, 'property')}
        comps[ref] = dict(value=get(c, 'value')[0][1], fp=get(c, 'footprint')[0][1], uuid=get(c, 'tstamps')[0][1],
                          dnp='dnp' in props)
    nets = {}
    for n in get(get(s, 'nets')[0], 'net'):
        nets[get(n, 'name')[0][1]] = [(get(x, 'ref')[0][1], get(x, 'pin')[0][1]) for x in get(n, 'node')]
    return comps, nets

def lib_path(lib):
    return os.path.abspath('tv.pretty') if lib == 'tv' else f'/usr/share/kicad/footprints/{lib}.pretty'

def rrect(b, x1, y1, x2, y2, r, layer=pcbnew.Edge_Cuts, w=0.1):
    """Rounded rectangle from four lines and four quarter arcs (start, middle, end points)."""
    def seg(a, c):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c))
        s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
    seg((x1 + r, y1), (x2 - r, y1)); seg((x2, y1 + r), (x2, y2 - r)); seg((x2 - r, y2), (x1 + r, y2)); seg((x1, y2 - r), (x1, y1 + r))
    if r <= 0: return
    k = r * (1 - 0.7071067811865476)
    for st, md, en in (((x1, y1 + r), (x1 + k, y1 + k), (x1 + r, y1)), ((x2 - r, y1), (x2 - k, y1 + k), (x2, y1 + r)),
                       ((x2, y2 - r), (x2 - k, y2 - k), (x2 - r, y2)), ((x1 + r, y2), (x1 + k, y2 - k), (x1, y2 - r))):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(*st), V(*md), V(*en))
        s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)

def outline(b):
    for d in list(b.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts or (d.GetLayer() == pcbnew.Dwgs_User and isinstance(d, pcbnew.PCB_SHAPE)):
            b.Delete(d)
    W, L = BOARD['w'], BOARD['l']
    rrect(b, 0, 0, W, L, BOARD['corner'])
    for k in WINDOWS:
        x, y, w, h = BOARD[k]; rrect(b, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 0.8)
    # end plates, for reference only
    g = BOARD['panel_gap']
    for y in (-g, L + g): rrect(b, -3, min(y, y - BOARD['plate'] if y < 0 else y), W + 3, max(y, y + BOARD['plate'] if y > 0 else y), 0, pcbnew.Dwgs_User, 0.15)
    x1, y1, x2, y2 = SHIELD; rrect(b, x1, y1, x2, y2, 0, pcbnew.Dwgs_User, 0.3)

def place_edges(b):
    W, L = BOARD['w'], BOARD['l']
    fps = {f.GetReference(): f for f in b.GetFootprints()}   # FindFootprintByReference returns a bare SWIG pointer
    for ref, edge, x, setback, rot in EDGE:
        fp = fps.get(ref)
        if fp is None: continue
        if ref == 'J7': x = ANTX
        if ref == 'J4':  # mating face 28.6 mm ahead of the tails, flush with the outside of the rear plate
            setback = 28.6 - BOARD['panel_gap'] - BOARD['plate']
        y = setback if edge == 'front' else L - setback
        fp.SetOrientationDegrees(rot); fp.SetPosition(V(x, y))

def stackup_and_rules(b):
    b.SetCopperLayerCount(4)
    b.SetLayerName(pcbnew.In1_Cu, 'In1.GND'); b.SetLayerName(pcbnew.In2_Cu, 'In2.Slow')
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(0.15); ds.m_MinClearance = mm(0.15); ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3); ds.m_HoleToHoleMin = mm(0.25); ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_SolderMaskMinWidth = mm(0.1)

STACKUP = """(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "HAL lead-free")
			(dielectric_constraints no)
		)
		"""
def add_stackup(pcb):
    """pcbnew's Python doesn't reach the stackup, so write it into (setup ...). JLC04161H-7628: inner copper
    is 0.5 oz, so heavy current stays on the outer layers."""
    t = open(pcb).read()
    if '(stackup' in t: t = re.sub(r'\(stackup.*?\(dielectric_constraints no\)\s*\)\s*', '', t, flags=re.S)
    t = t.replace('(setup\n\t\t', '(setup\n\t\t' + STACKUP, 1)
    assert '(stackup' in t, 'stackup not written'
    open(pcb, 'w').write(t)

RULES = dict(min_clearance=0.15, min_track_width=0.15, min_via_diameter=0.5, min_via_annular_width=0.1,
             min_through_hole_diameter=0.3, min_hole_to_hole=0.25, min_hole_clearance=0.25,
             min_copper_edge_clearance=0.5, solder_mask_to_copper_clearance=0.0, min_silk_clearance=0.0,
             min_text_height=0.8, min_text_thickness=0.12, use_height_for_length_calcs=True, allow_blind_buried_vias=False,
             allow_microvias=False, min_microvia_diameter=0.2, min_microvia_drill=0.1, min_resolved_spokes=2,
             max_error=0.005, min_groove_width=0.0)

def project_settings(pro):
    p = json.load(open(pro)) if os.path.exists(pro) else {}
    bd = p.setdefault('board', {}).setdefault('design_settings', {})
    bd.setdefault('rules', {}).update(RULES)
    bd.setdefault('defaults', {}).update(board_outline_line_width=0.1, copper_line_width=0.2, silk_line_width=0.12,
                                         silk_text_size_h=1.0, silk_text_size_v=1.0, silk_text_thickness=0.15)
    ns = p.setdefault('net_settings', {})
    ns['classes'] = [dict(name=n, track_width=t, clearance=c, via_diameter=vd, via_drill=vh, microvia_diameter=0.3,
                          microvia_drill=0.1, diff_pair_width=0.2, diff_pair_gap=0.25, diff_pair_via_gap=0.25,
                          wire_width=6, bus_width=12, line_style=0, pcb_color='rgba(0, 0, 0, 0.000)',
                          schematic_color='rgba(0, 0, 0, 0.000)', priority=0 if n == 'Default' else 10 - i)
                     for i, (n, (t, c, vd, vh)) in enumerate(NETCLASSES.items())]
    ns['meta'] = {'version': 4}
    ns['netclass_patterns'] = ([dict(netclass='RF_mW', pattern=n) for n in RF_mW] + [dict(netclass='RF_50W', pattern=n) for n in RF_50W] +
                               [dict(netclass='Power15A', pattern=n) for n in POWER15] + [dict(netclass='Power', pattern=n) for n in POWER])
    json.dump(p, open(pro, 'w'), indent=2)

def keepouts(b):
    """No copper on In1/In2 under the 50 W path, the coupler, the output-filter parts and the bandpass
    resonators (docs/rf.md): the bottom layer is their ground. The antenna area stops 1 mm behind J7's pad, so
    +12V and FAN_FORCE can cross there on In2, between solid ground on the top layer, In1 and the bottom."""
    for z in list(b.Zones()):
        if z.GetIsRuleArea() and (z.GetZoneName().startswith("rf-clear") or z.GetZoneName() == 'no vias under the XIAO'): b.Delete(z)
    areas = [(XO - 6, 71, XO + 6, YC + 2.5, 'output filter'), (DCX - 12, YC - 4.5, XO + 2, YC + 2.5, 'coupler'),
             (K1X + 13, YC - 2.5, K1X + 28, 133.6, 'relay and antenna'), (19, Y1 - 9, 47, Y1 + 9, 'filter 1'),
             (11, Y2 - 9, 39, Y2 + 9, 'filter 2'), (25, Y4 - 9, 52, Y4 + 9, 'filter 3')]
    for x1, y1, x2, y2, name in areas:
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName('rf-clear ' + name)
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu); z.SetLayerSet(ls)
        z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        o = z.Outline(); o.NewOutline()
        for px, py in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)): o.Append(V(px, py))
        b.Add(z)

    # The case's slot rails rub on both side edges. The .kicad_dru rule 'case rails' allows only ground there, on both faces.
    for z in list(b.Zones()):
        if z.GetIsRuleArea() and z.GetZoneName().startswith('case rail'): b.Delete(z)
    for name, x1, x2 in (('case rail left', 0, 3.4), ('case rail right', BOARD['w'] - 3.4, BOARD['w'])):
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName(name)
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
        for allow in (z.SetDoNotAllowZoneFills, z.SetDoNotAllowTracks, z.SetDoNotAllowVias, z.SetDoNotAllowPads, z.SetDoNotAllowFootprints): allow(False)
        o = z.Outline(); o.NewOutline()
        for px, py in ((x1, 0), (x2, 0), (x2, BOARD['l']), (x1, BOARD['l'])): o.Append(V(px, py))
        b.Add(z)

    # the XIAO's underside pads sit on the board: no vias under it (tracks are fine, they're under solder mask)
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName('no vias under the XIAO'); z.SetLayerSet(pcbnew.LSET.AllCuMask())
    z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline(); x1, y1, x2, y2 = XIAO_NOVIA
    for px, py in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)): o.Append(V(px, py))
    b.Add(z)

def ground_planes(b, gnd, fill=True):
    for z in list(b.Zones()):
        if not z.GetIsRuleArea() and z.GetZoneName().startswith("gnd-"): b.Delete(z)
    for layer, name in ((pcbnew.In1_Cu, 'gnd-in1'), (pcbnew.B_Cu, 'gnd-bottom')):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); z.SetZoneName(name)
        z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        o = z.Outline(); o.NewOutline()
        for px, py in ((0, 0), (BOARD['w'], 0), (BOARD['w'], BOARD['l']), (0, BOARD['l'])): o.Append(V(px, py))
        b.Add(z)
    if fill: pcbnew.ZONE_FILLER(b).Fill(b.Zones())

def new_board(pcb, sch, pro):
    comps, nets = netlist(sch)
    b = pcbnew.BOARD()
    stackup_and_rules(b)
    netinfo = {}
    for n in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); netinfo[n] = ni
    padnet = {(r, p): n for n, nodes in nets.items() for r, p in nodes}
    stage = 0
    for ref in sorted(comps, key=lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))):
        c = comps[ref]; lib, name = c['fp'].split(':')
        fp = pcbnew.FootprintLoad(lib_path(lib), name)
        if fp is None: sys.exit(f'footprint {c["fp"]} for {ref} not found')
        fp.SetFPIDAsString(c['fp']); fp.SetReference(ref); fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid'])); fp.SetSheetname('Root'); fp.SetSheetfile('transverter.kicad_sch')
        if c['dnp']: fp.SetDNP(True)
        for pad in fp.Pads():
            n = padnet.get((ref, pad.GetNumber()))
            if n: pad.SetNet(netinfo[n])
        b.Add(fp)
        if ref in P:
            x, y, rot = P[ref]; fp.SetOrientationDegrees(rot); fp.SetPosition(V(x, y))
        else:
            fp.SetPosition(V(STAGE[0] + 24 * (stage % 8), STAGE[1] + 25 * (stage // 8))); stage += 1
    outline(b); place_edges(b); keepouts(b); ground_planes(b, netinfo['GND'], fill=False)
    if stage:
        t = pcbnew.PCB_TEXT(b); t.SetText('Parts to the right of the board are not placed yet'); t.SetLayer(pcbnew.Cmts_User)
        t.SetPosition(V(STAGE[0], -6)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); b.Add(t)
    pcbnew.SaveBoard(pcb, b)
    project_settings(pro); refill(pcb)

def refill(pcb):
    """Fill the ground planes with the net-class clearances from the project file."""
    # pcbnew's Python filler ignores the net-class clearances, so let kicad-cli's DRC engine fill and save.
    add_stackup(pcb)
    out = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'transverter_fill.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--refill-zones', '--save-board', '--format', 'json', '-o', out, pcb],
                   check=True, capture_output=True)
    assert '(stackup' in open(pcb).read()

def update_outline(pcb, pro):
    b = pcbnew.LoadBoard(pcb)
    outline(b); place_edges(b); keepouts(b)
    gnd = b.FindNet('GND'); ground_planes(b, gnd, fill=False)
    pcbnew.SaveBoard(pcb, b)
    project_settings(pro); refill(pcb)

if __name__ == '__main__':
    d = 'transverter'
    pcb, sch, pro = f'{d}/{d}.kicad_pcb', f'{d}/{d}.kicad_sch', f'{d}/{d}.kicad_pro'
    if '--outline' in sys.argv: update_outline(pcb, pro)
    elif os.path.exists(pcb) and '--force' not in sys.argv:
        sys.exit(f'{pcb} exists. Use --outline to change only the outline and edge parts, or --force to start again (loses routing).')
    else: new_board(pcb, sch, pro)
    print('written', pcb)
