"""Independent exact Fourier coefficients via Bessel series and phase differentiation."""
import importlib.util,sys,pathlib,math,random
import numpy as np
from scipy.special import jv
from dataclasses import replace
d=pathlib.Path(__file__).parent
sp=importlib.util.spec_from_file_location('ew11',d/'11_AM_FM.py');m=importlib.util.module_from_spec(sp);sys.modules['ew11']=m;sp.loader.exec_module(m)
rng=random.Random(1111)
cases=[m.Params(fm=f,ratio=r,Ac=a,m=depth,beta=b,mode=mode) for f in (1,2,8) for r in (6,12,30) for a in (.5,3) for depth,b in ((0,0),(.7,2),(1,5)) for mode in (0,1,2)]
cases.extend(m.Params(fm=rng.uniform(1,8),ratio=rng.randint(6,30),Ac=rng.uniform(.5,3),m=rng.random(),beta=rng.uniform(0,5),mode=rng.randrange(3)) for _ in range(120))
max_fft=max_deriv=max_env=0.
for p in cases:
 f,a=m.spectrum(p);R=int(p.ratio);k=np.arange(len(a));bidx=k//m.PERIODS;harmonic=k%m.PERIODS==0;expected=np.zeros_like(a)
 if p.mode in (0,1):
  if p.mode==0:expected[R*m.PERIODS]=p.Ac
  expected[(R-1)*m.PERIODS]=expected[(R+1)*m.PERIODS]=p.Ac*p.m/2
 else:
  # For real cos(Rθ + β sin θ), both positive and negative complex exponentials
  # contribute to a positive-frequency harmonic. This also handles low carrier
  # ratio and overlap of high-order negative-frequency Bessel sidebands.
  h=bidx[harmonic];expected[harmonic]=p.Ac*np.abs(jv(h-R,p.beta)+jv(-h-R,p.beta));expected[0]=p.Ac*abs(jv(-R,p.beta));expected[-1]/=2
 err=float(np.max(np.abs(a-expected)));max_fft=max(max_fft,err);np.testing.assert_allclose(a,expected,rtol=1e-8,atol=2e-10)
 tt=np.linspace(0,2/p.fm,401);n,c,s,env,d=m.signals(p,tt)
 if p.mode==2:
  dt=1e-6/p.fm;phase=lambda t:2*math.pi*p.fc*t+p.beta*np.sin(2*math.pi*p.fm*t)
  fd=(phase(tt+dt)-phase(tt-dt))/(4*math.pi*dt);max_deriv=max(max_deriv,np.max(np.abs(fd-d)));np.testing.assert_allclose(fd,d,rtol=1e-7,atol=2e-7)
 else:
  if p.mode==0:expected_env=p.Ac*(1+p.m*np.cos(2*np.pi*p.fm*tt))
  else:expected_env=p.Ac*p.m*np.abs(np.cos(2*np.pi*p.fm*tt))
  max_env=max(max_env,float(np.max(np.abs(env-expected_env))));np.testing.assert_allclose(env,expected_env)
print('FINAL',len(cases),'/',len(cases),'max FFT V',max_fft,'max derivative Hz',max_deriv,'max envelope V',max_env)
