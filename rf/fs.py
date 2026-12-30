import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as la
E0=8.854e-12;MU=4e-7*np.pi
def cmat(conds,h,er,W=30.,top=12.,d=.1,hole=None):
    """conds: [(x0,x1)] strips at y=h over ground y=0; per-metre C matrix. grid d mm"""
    nx=int(round(W/d))+1;ny=int(round((h+top)/d))+1;jh=int(round(h/d));x=np.arange(nx)*d-W/2
    N=nx*ny;idx=lambda i,j:j*nx+i
    fixed=np.full(N,-1);
    for i in range(nx): fixed[idx(i,0)]=0;fixed[idx(i,ny-1)]=0
    for j in range(ny): fixed[idx(0,j)]=0;fixed[idx(nx-1,j)]=0
    for k,(a,b) in enumerate(conds):
        for i in np.where((x>=a-1e-6)&(x<=b+1e-6))[0]: fixed[idx(i,jh)]=k+1
    out=[]
    for e in(er,1.):
        ec=np.ones(ny-1);ec[:jh]=e   # cell rows
        I=[];J=[];V=[]
        ey=np.repeat(ec[:,None],nx,1)         # vertical links j->j+1
        a=np.arange(N).reshape(ny,nx)
        def link(p,q,g): I.extend([p,q,p,q]);J.extend([p,q,q,p]);V.extend([g,g,-g,-g])
        g=ey.ravel();link(a[:-1].ravel(),a[1:].ravel(),g)
        eh=np.ones(ny);eh[1:-1]=(ec[:-1]+ec[1:])/2;eh[0]=ec[0]/2;eh[-1]=ec[-1]/2
        link(a[:,:-1].ravel(),a[:,1:].ravel(),np.repeat(eh[:,None],nx-1,1).ravel())
        A=sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),(N,N))
        fr=np.where(fixed<0)[0];n=len(conds);C=np.zeros((n,n));lu=la.splu(A[fr][:,fr].tocsc())
        for k in range(n):
            v=(fixed==k+1).astype(float);v[fr]=lu.solve(-(A[fr]@v));q=A@v
            for m in range(n):C[m,k]=q[fixed==m+1].sum()*E0
        out.append(C)
    C,Cv=out;return C,MU*E0*np.linalg.inv(Cv)
if __name__=='__main__':
    for h,d in((1.5,.1),(.2,.05)):
        for w in((2.4,2.6,2.8,3.0) if h>1 else(.3,.35,.4)):
            C,L=cmat([(-w/2,w/2)],h,4.4,W=30 if h>1 else 8,top=12 if h>1 else 3,d=d);print(f'h {h} w {w}: Z0 {np.sqrt(L[0,0]/C[0,0]):.1f}  eeff {C[0,0]*L[0,0]/(MU*E0):.2f}')
    w=2.8;om=2*np.pi*146e6
    print('coupler: gap, sense width, M nH/mm, Cm pF/mm, balance R, length for -30 dB')
    for g in(.8,1.2,1.6,2.0):
        for ws in(.4,.8):
            C,L=cmat([(-w/2,w/2),(w/2+g,w/2+g+ws)],1.5,4.4)
            M=L[0,1];Cm=-C[0,1];R=M/(Cm*50);l=.0316*50/(om*M);print(f'{g} {ws}  {M*1e6:.4f}  {Cm*1e9:.4f}  {R:.0f}  {l*1e3:.0f} mm  sense Z0 {np.sqrt(L[1,1]/C[1,1]):.0f}')
