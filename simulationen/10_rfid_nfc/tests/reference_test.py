"""Independent coupled-circuit matrix solution and time-domain power quadrature."""
import importlib.util,sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
here=Path(__file__).parent
src=next(x for x in (here/'10_RFID_NFC.py',here.parent/'rfid_nfc.py',here.parent/'10_RFID_NFC.py',here/'rfid_nfc.py') if x.exists())
spec=importlib.util.spec_from_file_location('ew10_reference',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
err={k:0. for k in ('I2','U1','Uind','PL','Psource','energy')};cases=0
for dist in (0.,2.,10.):
 for theta in (0.,45.,90.):
  for f0 in (10.,13.56,18.):
   for RL0 in (2.,6.,20.):
    for bit in (0,1):
     p=m.Params(dist,theta,f0,RL0);s=m.solve(p,bit);omega=2*np.pi*13.56e6
     # Independent matrix formulation with unknown source voltage and receiver current.
     k=0.25*np.cos(np.deg2rad(theta))/(1+(dist/3)**2)**1.5 if theta<90 else 0
     mutual=k*1e-6;RL=RL0*(1+bit);z2=.8+RL+1j*(omega*1e-6-(2*np.pi*f0*1e6)**2*1e-6/omega)
     mat=np.array([[1,-1j*omega*mutual],[0,z2]],complex);rhs=np.array([2*.03,-1j*omega*mutual*.03],complex)
     u1,i2=np.linalg.solve(mat,rhs);uind=-1j*omega*mutual*.03
     # Quadrature over real waveform cycle instead of RMS power formula.
     w=lambda z,phase:np.sqrt(2)*np.real(z*np.exp(1j*phase))
     psource=quad(lambda x:w(u1,x)*w(.03,x),0,2*np.pi,epsabs=1e-12)[0]/(2*np.pi)
     pl=quad(lambda x:w(RL*i2,x)*w(i2,x),0,2*np.pi,epsabs=1e-12)[0]/(2*np.pi)
     for key,val,ref in (('I2',s.I2,i2),('U1',s.U1,u1),('Uind',s.Uind,uind),('PL',s.PL,pl),('Psource',s.Psource,psource),('energy',s.Psource,s.P1+s.P2+s.PL)):
      err[key]=max(err[key],abs(val-ref))
     assert abs(mutual)<=1e-6 and pl>=-1e-12
     cases+=1
assert all(v<1e-10 for v in err.values()),err
print(f"Unabhängige komplexe Matrixlösung und HF-Quadratur: {cases} Parameter-/Bitkombinationen. Max. absolute Abweichungen (SI-Einheiten): {err}")
