import numpy as np
from fs import cmat
from scipy.linalg import expm
w,g,ws,h=2.8,1.2,.8,1.5
def run(l,R,f=146e6,er=4.4,g=g,ZL=50.,mats={}):
    k=(er,g)
    if k not in mats: mats[k]=cmat([(-w/2,w/2),(w/2+g,w/2+g+ws)],h,er,W=24,top=9,d=.05 if er==4.4 and g==1.2 else .1)
    C,L=mats[k];o=2*np.pi*f;Z=np.zeros((2,2));A=np.block([[Z,-1j*o*L],[-1j*o*C,Z]]);T=expm(A*l*1e-3)
    # unknown V(0),I(0); source: V1=100-50I1 ; sense ends R; load ZL
    M=np.zeros((4,4),complex);b=np.zeros(4,complex)
    M[0,0]=1;M[0,2]=50;b[0]=100.;M[1,1]=1;M[1,3]=R
    M[2]=T[0]-ZL*T[2];M[3]=T[1]-R*T[3]
    x=np.linalg.solve(M,b);y=T@x;return abs(x[1]),abs(y[1]),abs(x[0]),abs(1/(x[0]/x[2]/50) )
dB=lambda a:20*np.log10(a)
for R in(49.9,130,133,137,140,143,147,150):
    n,f_,v,_=run(22,R);print(R,'forward %.1f dB, wrong-way pickup %.1f dB, directivity %.1f dB'%(dB(n/50),dB(f_/50),dB(n/f_)))
R=float(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 137
print('R =',R)
for nm,k in(('144',dict(f=144e6)),('148',dict(f=148e6)),('er 4.1',dict(er=4.1)),('er 4.7',dict(er=4.7)),('gap 1.1',dict(g=1.1)),('gap 1.3',dict(g=1.3))):
    a=run(22,R,**k);print(nm,'forward %.1f dB, directivity %.1f dB'%(dB(a[0]/50),dB(a[0]/a[1])))
print('at 50 W forward, reflected-port peak volts and implied SWR (diode drop ignored)')
for rr in(49.9,R):
  for s in(1,1.5,2,3,1e3):
    G=(s-1)/(s+1);ex=[]
    for ph in np.linspace(0,2*np.pi,24,endpoint=False):
        z=G*np.exp(1j*ph);ZL=50*(1+z)/(1-z) if abs(1-z)>1e-6 else 1e9;a=run(22,rr,ZL=ZL);q=min(a[1]/a[0],.9999);ex.append(((1+q)/(1-q),a[1]*np.sqrt(2)))
    ex=np.array(ex);print(f'  R {rr}: true SWR {s:.1f} reads {ex[:,0].min():.2f} to {ex[:,0].max():.2f}; VREF peak {ex[:,1].min():.2f}-{ex[:,1].max():.2f} V')
# relay K1 as series inductance, with shunt caps either side
o=2*np.pi*146e6
for Ls in(10e-9,15e-9,20e-9):
    r=[]
    for c in(0,2.2e-12,3.3e-12,4.7e-12):
        y=1j*o*c;Zi=1/(1/50+y)+1j*o*Ls;Zi=1/(1/Zi+y);G=abs((Zi-50)/(Zi+50));r.append(f'{c*1e12:.1f}p SWR {(1+G)/(1-G):.2f}')
    print('relay',Ls*1e9,'nH:',', '.join(r))
