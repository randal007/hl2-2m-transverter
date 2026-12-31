"""Coil inductance and coil-to-coil coupling from the real shapes and places (Neumann's integral over the wires,
with the ground plane under the board as a mirror).  uv run --with numpy python coils.py"""
import numpy as np
MU=4e-7*np.pi
FC=dict(d=5.,w=.8,n=3,l=5.); OC=dict(d=6.,w=1.2,n=4,l=10.)         # filter coil, output coil: inside dia, wire, turns, length, mm
GND=-1.5                                                          # ground plane below the board's top, mm
def path(c,x=0,y=0,rot=0,seg=36):
    """wire centre line from pad 1 to pad 2, mm. Coil axis runs from pad 1 to pad 2, along +x at rotation 0"""
    r=(c['d']+c['w'])/2; z0=c['d']/2+1.5*c['w']+.1; L=c['l']-c['w']; a=np.linspace(0,2*np.pi*c['n'],seg*c['n']+1)
    p=np.c_[-L/2+L*a/a[-1],r*np.sin(a),z0-r*np.cos(a)]; p=np.r_[[[-c['l']/2,0,0]],p,[[c['l']/2,0,0]]]
    t=np.radians(rot); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); p[:,:2]=p[:,:2]@R.T+[x,y]; return p   # KiCad: y down, angles counter-clockwise on screen
def cut(p,k):                                                     # splits every piece in k
    q=[p[:-1]+(p[1:]-p[:-1])*i/k for i in range(k)]; return np.r_[np.stack(q,1).reshape(-1,3),p[-1:]]
def mutual(p,q,rad=0.):
    a,b=np.diff(p,axis=0),np.diff(q,axis=0); m,n=(p[1:]+p[:-1])/2,(q[1:]+q[:-1])/2
    return MU/4/np.pi*1e-3*((a@b.T)/np.sqrt(((m[:,None]-n[None])**2).sum(-1)+rad**2)).sum()
def image(p): q=p[::-1].copy(); q[:,2]=2*GND-q[:,2]; return q
def M(p,q,rad=0.,gnd=True): return mutual(p,q,rad)+(mutual(p,image(q)) if gnd else 0)
def L(c,gnd=True): p=cut(path(c),4); return M(p,p,c['w']/2,gnd)      # at 144 MHz the current runs in the wire's skin
if __name__=='__main__':
    for nm,c in(('filter coil',FC),('output coil',OC)):
        r=(c['d']+c['w'])/25.4; w=r*r*c['n']**2/(18*r+40*c['l']/25.4)*1000
        print(f'{nm}: Wheeler {w:.1f} nH; full shape with legs {L(c,False)*1e9:.1f} nH; over the ground plane {L(c)*1e9:.1f} nH')
        for s in(.8,.9,1.1,1.2): print(f'   at {c["l"]*s:.1f} mm long: {L({**c,"l":c["l"]*s})*1e9:.1f} nH over ground')
