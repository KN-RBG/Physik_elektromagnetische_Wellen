"""Independent high-precision reference for charge neutrality, silicon parameters, Poisson field."""
import importlib.util,sys
from pathlib import Path
from decimal import Decimal as D, localcontext
import numpy as np
from scipy.integrate import quad
here=Path(__file__).parent
src=next(x for x in (here/'01_Halbleiter_pn_Uebergang.py',here.parent/'halbleiter_pn_uebergang.py',here.parent/'01_Halbleiter_pn_Uebergang.py',here/'halbleiter_pn_uebergang.py') if x.exists())
spec=importlib.util.spec_from_file_location('ew01_reference',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
err={k:0. for k in ('ni','major','minor','vbi','W','E','integral','Gauss')};cases=0
with localcontext() as c:
 c.prec=50
 e=D('1.602176634e-19');kb=D('1.380649e-23');eps=D('11.7')*D('8.8541878128e-12')
 for T in (250,275,300,325,350):
  for N in (.1,.3,1,3,10):
   t=D(T);n=D(str(N))*D('1e15');vt=kb*t/e
   ni=D('1e10')*((t/D(300)).ln()*D('1.5')-D('1.12')/(2*kb/e)*(1/t-1/D(300))).exp()
   # Stable independent solution of neutrality quadratic and mass action.
   minority=2*ni*ni/((n*n+4*ni*ni).sqrt()+n);major=n+minority
   vbi=vt*(n*n/(ni*ni)).ln()
   for U in (-1.,-.5,0,.1,.25):
    p=m.Params(T,N,U,m.MODES[3]);Udec=D(str(U));W=(D(4)*eps*(vbi-Udec)/(e*n*D('1e6'))).sqrt();E=2*(vbi-Udec)/W
    for k,actual,ref in (('ni',p.ni,ni),('major',p.major,major),('minor',p.minor,minority),('vbi',p.vbi,vbi),('W',p.width,W),('E',p.peak_field,E)):
     err[k]=max(err[k],abs(actual/float(ref)-1))
    # Independent quadrature of field and space charge, Poisson slope.
    half=p.width/2
    field=lambda x:float(p.profiles(x)[1])
    rho=lambda x:float(p.profiles(x)[0])
    area=quad(field,-half,half,points=[0.],epsabs=1e-12)[0]
    net=quad(rho,-half,half,points=[0.],epsabs=1e-12)[0]
    assert abs(net)<1e-10
    err['integral']=max(err['integral'],abs(area/float(vbi-Udec)-1))
    dx=half*1e-5
    for x in (-half/2,half/2):
     grad=(field(x+dx)-field(x-dx))/(2*dx)
     err['Gauss']=max(err['Gauss'],abs(grad/(rho(x)/float(eps))-1))
    cases+=1
assert all(v<1e-9 for v in err.values()),err
print(f"Unabhängige 50-stellige Dezimalreferenz und Quadratur: {cases} Parameterkombinationen. Maximal relative Abweichungen: {err}")
