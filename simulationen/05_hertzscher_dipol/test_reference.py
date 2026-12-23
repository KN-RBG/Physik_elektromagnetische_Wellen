"""Independent finite differences, Gauss quadrature and receiver reference sweep."""
import importlib.util,sys,pathlib,math,random
import numpy as np
from dataclasses import replace
d=pathlib.Path(__file__).parent
sp=importlib.util.spec_from_file_location('ew05',d/'05_Hertzscher_Dipol.py');m=importlib.util.module_from_spec(sp);sys.modules['ew05']=m;sp.loader.exec_module(m)
rng=random.Random(505)
cases=[m.Params(L=L,LR=L/n,Ihat=I,n=n,alpha=a) for L in (.3,1,3) for n in (1,3,5) for I in (.1,1,2) for a in (0,45,90)]
cases.extend(m.Params(L=rng.uniform(.3,3),LR=rng.uniform(.06,3),Ihat=rng.uniform(.1,2),alpha=rng.uniform(0,90),xi=rng.uniform(-.5,.5),n=rng.choice([1,3,5])) for _ in range(250))
nodes,w=np.polynomial.legendre.leggauss(40)
max_cont=max_charge=max_recep=0
for p in cases:
 t=rng.random()*2/p.f;xx=np.linspace(-p.L/2,p.L/2,101);dx=1e-6*p.L;dt=1e-6/p.f
 # Independent central finite difference of each model output in SI.
 di=(m.distribution(p,xx+dx,t)[0]-m.distribution(p,xx-dx,t)[0])/(2*dx)
 dq=(m.distribution(p,xx,t+dt)[1]-m.distribution(p,xx,t-dt)[1])/(2*dt)
 max_cont=max(max_cont,float(np.max(np.abs(di+dq))));np.testing.assert_allclose(di,-dq,rtol=3e-7,atol=2e-7)
 # Gauss-Legendre spatial integral on left/right half and charge continuity via derivative.
 z=(nodes+1)*p.L/4
 intR=np.sum(w*m.distribution(p,z,t)[1])*p.L/4;intL=np.sum(w*m.distribution(p,-z,t)[1])*p.L/4
 actual=m.half_charge(p,t);max_charge=max(max_charge,abs(float(intR-actual)),abs(float(intL+actual)))
 np.testing.assert_allclose([intR,intL],[actual,-actual],rtol=1e-10,atol=1e-16)
 # Sender wavelength from travel time (n half waves); receiver detuning from geometric length ratio.
 ratio=p.n*p.LR/p.L;expected=(math.cos(math.radians(p.alpha))**2)/(1+(16*(ratio-1))**2);max_recep=max(max_recep,abs(p.eta-expected))
 np.testing.assert_allclose(p.eta,expected,rtol=1e-10,atol=1e-13)
print('FINAL',len(cases),'/',len(cases),'continuity residual A/m',max_cont,'charge error C',max_charge,'relative reception error',max_recep)
