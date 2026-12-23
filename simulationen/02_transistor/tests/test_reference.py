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
