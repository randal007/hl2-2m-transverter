"""Voltage, current and heat in the 50 W output filter, for a good load and for any bad antenna.
C64+C65 (plus about 5 pF of the module's output pad) | L16 | C66+C67+C68 | L17 | C69+C70, values from the schematic. Coil Q 180, capacitor Q 600.
The module is taken as a 50 ohm source set for the forward power; the SWR trip is ignored.  uv run --with numpy python stress.py"""
import numpy as np
f=146e6; w=2*np.pi*f; C=[25e-12,48e-12,30e-12]; L=60e-9; ns=(2,3,2)
yc=[1j*w*c+w*c/600 for c in C]; zl=1j*w*L+w*L/180
def run(P,G):
    Zl=50*(1+G)/(1-G) if abs(1-G)>1e-6 else 1e9; E=2*np.sqrt(P*50); Yl=1/Zl
    Y=np.array([[1/50+yc[0]+1/zl,-1/zl,0],[-1/zl,yc[1]+2/zl,-1/zl],[0,-1/zl,yc[2]+1/zl+Yl]]); V=np.linalg.solve(Y,[E/50,0,0]); I=[(V[0]-V[1])/zl,(V[1]-V[2])/zl]
    return abs(V),abs(np.array(I)),[abs(V[i])*w*C[i]/ns[i] for i in range(3)],[abs(i)**2*zl.real for i in I],[abs(V[i])**2*yc[i].real/ns[i] for i in range(3)]
for P in(50,80):
    for nm,mag in(('SWR 1',0.),('SWR 3, worst phase',.5),('open or short, worst phase',.999)):
        R=[run(P,mag*np.exp(1j*a)) for a in np.linspace(0,2*np.pi,181)]; m=lambda k:max(max(r[k]) for r in R)
        print(f'{P} W, {nm:27s} highest voltage {m(0)*2**.5:4.0f} V peak, coil {m(1):.1f} A rms, one capacitor {m(2):.2f} A rms; heat: coil {m(3):.2f} W, capacitor {m(4):.2f} W')
