"""Magnetic leak from the output coils back into the small-signal filters, with no shield fitted. Bare coils over the ground plane.
Needs board_rf.json (board_extract.py).  uv run --with 'numpy<2.3' --with scipy python leak.py"""
import numpy as np, board_rf as b, coils
w=2*np.pi*146e6; I=1.7*2**.5; GAIN={1:65,2:42.5}                    # coil current at 50 W, peak; gain from that filter to the antenna, dB
print('Worst output coil to each filter coil. Loop margin: how far the leak is below what would make it oscillate, without the shield')
for i in(1,2,3):
    r=b.F[i]['l'].split(); m=[]
    for c in r:
        for o in('L16','L17'): m.append((abs(coils.M(b.wire(o,coils.OC),b.wire(c,coils.FC))),o,c))
    M,o,c=max(m); V=w*M*I; R=w*39e-9/12; P=V*V/8/R; p=10*np.log10(P*1e3)
    print(f'  filter {i}: {o} to {c}: {M*1e12:.2f} pH, puts {p:.0f} dBm into it at 50 W'+(f'; margin {47-GAIN[i]-p:.0f} dB' if i in GAIN else ' (receive, off while sending; U5 and U4 see it)'))
