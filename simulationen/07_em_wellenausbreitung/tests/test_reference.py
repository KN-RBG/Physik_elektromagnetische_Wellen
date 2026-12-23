"""Independent plane-wave reference and numerical Maxwell residuals."""
import pathlib,sys,itertools,math
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent))
from ausbreitung import Parameters,model,C0,EPS0,MU0
maxerr=0.;maxfar=0.;maxamp=0.;N=0
for f,er,mr,E0 in itertools.product([100,434.48,1000],[1,4,81],[1,2.5,5],[1,100,1000]):
    p=Parameters(f,er,mr,E0)
    eps=EPS0*er;mu=MU0*mr;c=1/math.sqrt(eps*mu);omega=2*np.pi*f*1e6;k=omega/c
    assert np.isclose(p.c,c,rtol=1e-14)
    x=np.arange(13)*2*np.pi/(6*k);t=np.arange(17)*2*np.pi/(8*omega)
    x,t=np.meshgrid(x,t)
    E=np.imag(E0*np.exp(1j*omega*t)*np.exp(-1j*k*x));B=E*math.sqrt(eps*mu)
    uE=eps*np.square(E)/2;uB=np.square(B)/(2*mu)
    S=np.cross(np.stack([np.zeros_like(E),E,np.zeros_like(E)],axis=-1),np.stack([np.zeros_like(B),np.zeros_like(B),B/mu],axis=-1))[...,0]
    d=model(p,x,t)
    for key,exp in (("E",E),("B",B),("ue",uE),("ub",uB),("S",S)):
        scale=max(np.max(abs(exp)),1e-15);err=np.max(abs(d[key]-exp))/scale;maxerr=max(maxerr,float(err));assert err<1e-12
    h=2*np.pi/k*1e-5;dt=2*np.pi/omega*1e-5
    Ex=(model(p,x+h,t)["E"]-model(p,x-h,t)["E"])/(2*h)
    Bt=(model(p,x,t+dt)["B"]-model(p,x,t-dt)["B"])/(2*dt)
    Bx=(model(p,x+h,t)["B"]-model(p,x-h,t)["B"])/(2*h)
    Et=(model(p,x,t+dt)["E"]-model(p,x,t-dt)["E"])/(2*dt)
    far=np.max(abs(Ex+Bt))/(E0*k);amp=np.max(abs(Bx+eps*mu*Et))/(E0*k/c)
    maxfar=max(maxfar,float(far));maxamp=max(maxamp,float(amp))
    assert far<1e-8 and amp<1e-8
    N+=x.size
print("OK",N,"Raumzeitpunkte × 5 Feld-/Energiegrößen; max relativer skalenbezogener Fehler",maxerr)
print("OK Maxwell-Residuen normiert (Faraday, Ampère-Maxwell)",maxfar,maxamp)
