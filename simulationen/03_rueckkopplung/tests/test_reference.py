"""Independent adaptive SciPy DOP853 comparison in physical SI units."""
import math,sys,importlib.util
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
here=Path(__file__).parent
src=here/'03_Rueckkopplung.py'
if not src.exists():src=here.parent/'rueckkopplung.py'
spec=importlib.util.spec_from_file_location('ew03',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
cases=0;worst=[0.,0.,0.];balance=0.
for L,C,R,gain in ((20,.5,20,2.5),(10,1,35,3),(100,.1,5,1.5),(35,.75,25,.5)):
 for polarity in (-1,0,1):
    p=m.Params(L=L,C=C,R=R,gain=gain,polarity=polarity);a=m.solution(p);t=np.arange(len(a))/m.NS*p.period
    Lsi=L*1e-3;Csi=C*1e-6;z=math.sqrt(Lsi/Csi)
    def f(t,y):
        U,I,Wr,Wi,Wo=y
        uL=U-R*I
        e=.5*Csi*U**2+.5*Lsi*I**2
        g=max(0.,min(polarity*uL,polarity*U))
        feed=2*R*gain*g/(z*z*(1+e/(.5*Csi*m.U_SAT**2)))
        pf=U*feed
        return [(feed-I)/Csi,uL/Lsi,R*I**2,max(pf,0),max(-pf,0)]
    sol=solve_ivp(f,[0,t[-1]],[m.U_SEED,0,0,0,0],method='DOP853',rtol=1e-10,atol=[1e-12,1e-14,1e-16,1e-16,1e-16],t_eval=t,max_step=p.period/90)
    assert sol.success
    r=sol.y.T;expected=np.column_stack([r[:,0],r[:,1]*z,r[:,2:]/Csi]);d=np.max(np.abs(a-expected),axis=0)
    worst[0]=max(worst[0],d[0]);worst[1]=max(worst[1],d[1]/z*1000);worst[2]=max(worst[2],max(d[2:])*C)
    s=m.signals(p,a);balance=max(balance,float(np.max(np.abs(s["e"]-s["e"][0]-s["win"]+s["wout"]+s["wr"]))));cases+=1
    print(f'L={L} mH C={C} µF R={R} Ω G={gain} polarity={polarity}: {len(a)} Zeitpunkte')
print(f'{cases} unabhängige DOP853-Fälle, {cases*len(a)} Zeitpunkte; max |ΔU|={worst[0]:.4g} V, |ΔI|={worst[1]:.4g} mA, |ΔW|={worst[2]:.4g} µJ; max Bilanzrest {balance:.4g} µJ')
assert worst[0]<.002 and worst[1]<.02 and worst[2]<.002 and balance<.0001
