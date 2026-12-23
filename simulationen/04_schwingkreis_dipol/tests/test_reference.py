"""Independent finite differences and phase/energy checks."""
import pathlib,importlib.util,sys,numpy as np,math,itertools
p=pathlib.Path(__file__).parent
source=next(x for x in [p/'04_Vom_Schwingkreis_zum_Dipol.py',p.parent/'vom_schwingkreis_zum_dipol.py'] if x.exists())
spec=importlib.util.spec_from_file_location('ew04',source);m=importlib.util.module_from_spec(spec);sys.modules['ew04']=m;spec.loader.exec_module(m)
maxerr=0;energy=0;cnt=0
for n,U in itertools.product(range(3),np.linspace(1,10,19)):
 q=m.Params(stage=n,U=U);T=q.period;L,C=q.lc;t=np.linspace(0,3*T,301);tau=t/T;z=m.local(q,tau)
 dt=T*1e-6
 # Independently differentiate charge in physical time.
 dq=(m.local(q,(t+dt)/T)['q']-m.local(q,(t-dt)/T)['q'])*q.qhat/(2*dt)
 maxerr=max(maxerr,np.max(abs(dq-z['i']*q.ihat))/q.ihat)
 Uc=q.U*z['q'];I=z['i']*q.ihat
 energy=max(energy,np.max(abs(.5*C*Uc**2+.5*L*I**2-q.energy))/q.energy)
 assert math.isclose(1/q.period,1/(2*math.pi*math.sqrt(L*C)),rel_tol=1e-13)
 cnt+=1
assert maxerr<1e-8 and energy<1e-13
print(f'OK {cnt} LC-Parameterkombinationen ×301 Zeitpunkte; norm. I=dQ/dt Abweichung {maxerr:.3g}, Energiebilanz {energy:.3g}')
cnt=0;err=0
for l,r,side in itertools.product(np.linspace(.5,2,16),np.linspace(2,5,31),[-1,1]):
 p=m.Params(stage=5,ell=l,r=r);lam=2*l;distance=r*lam
 t=np.linspace(0,3*p.period,71);tr=t-distance/m.C0
 # wave travelling at c, physical time/distance; E_y and B_z components
 Er=np.real(np.exp(2j*np.pi*p.freq*tr))
 e,b,s=m.far(t/p.period,r,side)
 err=max(err,np.max(abs(e-Er)),np.max(abs(b-side*Er)),np.max(abs(s-side*Er**2)))
 assert np.all(s*side>=0)
 cnt+=1
assert err<1e-12
print(f'OK {cnt} Fernfeldkombinationen ×71 Zeitpunkte; retardierte Referenz, Phasengleichheit, Poynting-Vorzeichen, max. abs. Abweichung {err:.3g}')
print('FINAL 2/2 bestanden')
