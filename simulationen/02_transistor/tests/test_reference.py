"""Independent branch enumeration using Kirchhoff equations and a linear solver."""
import pathlib,sys,itertools
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent))
from transistor import Parameters,model
# Unknowns: IB, IC, IE, UBE, UCE. R expressed in kΩ; currents mA.
def solve(p,u):
    # Shared constraints: input loop, collector loop, node B/C/E.
    rows=[[p.Rb,0,0,1,0],[0,p.Rc,0,0,1],[-1,-1,1,0,0]]
    rhs=[u,p.Ucc,0]
    # Identify the physically admissible linear branch, in increasing conduction order.
    candidates=[("Sperrbereich",[[1,0,0,0,0],[0,1,0,0,0]],[0,0]),
       ("Aktiver Bereich",[[0,0,0,1,0],[-p.beta,1,0,0,0]],[.7,0]),
       ("Sättigung",[[0,0,0,1,0],[0,0,0,0,1]],[.7,.2])]
    for label,extra,b in candidates:
        ib,ic,ie,ube,uce=np.linalg.solve(rows+extra,rhs+b)
        if label=="Sperrbereich" and u<=.7:return np.array([ib,ic,ie,ube,uce])
        if label=="Aktiver Bereich" and ib>=-1e-12 and uce>=.2-1e-11:return np.array([ib,ic,ie,ube,uce])
        if label=="Sättigung" and ib>=-1e-12 and p.beta*ib>=ic-1e-10:return np.array([ib,ic,ie,ube,uce])
    raise AssertionError((p,u))
count=0;worst=0
for Ucc,Rb,Rc,beta in itertools.product([2,5,15],[1,10,100],[.1,1,5],[20,100,300]):
    p=Parameters(0,Ucc,Rb,Rc,beta);sat=.7+Rb*(Ucc-.2)/(Rc*beta)
    for u in sorted(set(np.linspace(0,10,101).tolist()+[.7,max(0,sat-1e-7),sat,sat+1e-7])):
        if u>10:continue
        d=model(p,u);result=np.array([d.ib,d.ic,d.ie,d.ube,d.uce]);expected=solve(p,u)
        err=float(max(abs(result-expected)));worst=max(worst,err);count+=1
        assert np.allclose(result,expected,rtol=1e-10,atol=2e-10),(p,u,result,expected)
print("OK",count,"Betriebspunkte × 5 Größen; maximale absolute Abweichung",worst)

# Independent time-dependent quasistatic branch checks and exact clipping fractions.
from transistor import signal,clip_fractions,active_gain,swing_ratio
count2=0;worst2=0
for Ucc,Rb,Rc,beta,Uap,A in itertools.product([2,5,15],[1,10,100],[.1,1,5],[20,100,300],[0,.7,.94,2,10],[0,.1,1.5]):
 p=Parameters(Uap,Ucc,Rb,Rc,beta);t=np.linspace(0,1,25);u,out,ib,ic=signal(p,A,t)
 for j,x in enumerate(u):
    r=solve(p,x);err=max(abs(np.array([ib[j],ic[j],out[j]])-r[[0,1,4]]));worst2=max(worst2,err);count2+=1
    assert np.allclose([ib[j],ic[j],out[j]],r[[0,1,4]],rtol=1e-10,atol=2e-10)
 # dense independent phase count, tolerant to discrete samples at exact thresholds
 t=np.arange(4096)/4096;u2,_,_,_=signal(p,A,t);sat=.7+Rb*(Ucc-.2)/(Rc*beta)
 l,h=clip_fractions(p,A);assert abs(l-np.mean(u2<=.7))<.001 and abs(h-np.mean(u2>=sat))<.001
 if A:
    ratio=abs(solve(p,Uap+A)[4]-solve(p,Uap-A)[4])/(2*A)
    assert abs(ratio-swing_ratio(p,A))<1e-9
print("OK",count2,"sinusförmige Proben ×3 Größen; maximale absolute Abweichung",worst2)
p=Parameters(.94,5,10,1,100);t=np.linspace(0,1,101);u,out,*_=signal(p,.1,t)
assert np.allclose(out,2.6-10*(u-.94));assert abs(active_gain(p)+10)<1e-12
assert clip_fractions(p,.1)==(0.,0.)
lo,hi=clip_fractions(p,.5);assert abs(lo-hi)<1e-12
assert np.allclose(signal(p,.5,[.25,.75])[1],[.2,5])
print("OK Sollwerte: invertiert −10, Übersteuerung 0,2/5 V, symmetrisches Clipping")
print("FINAL 3/3 bestanden")
