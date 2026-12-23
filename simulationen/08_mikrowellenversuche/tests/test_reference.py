"""Independent boundary linear system, time quadrature and vector Snell comparisons."""
from pathlib import Path
import math,random,importlib.util,sys
import numpy as np
here=Path(__file__).parent
src=here/'08_Mikrowellenversuche.py'
if not src.exists():src=here.parent/'mikrowellenversuche.py'
spec=importlib.util.spec_from_file_location('ew08',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
rng=random.Random(818)
ef=ep=eg=ed=0.;tir_count=0
for j in range(750):
    n=rng.uniform(1,4);f=rng.uniform(2,12);p=m.Params(n=n,f=f);v=m.fresnel(n)
    # Tangential E and H impose r-t=-1, -r-nt=-1; solve separate linear system.
    r,t=np.linalg.solve([[1,-1],[-1,-n]],[-1,-1])
    ef=max(ef,abs(r-v["r"]),abs(t-v["t"]),abs(v["R"]+v["T"]-1))
    # Time-average of the two traveling waves with PEC coefficient -1.
    d=rng.uniform(0,p.limit);k=2*math.pi/p.lam;w=np.linspace(0,2*math.pi,1001)
    E=np.cos(-k*d-w)-np.cos(-k*d+w);mean=np.trapezoid(E**2,w)/(4*math.pi)
    ed=max(ed,abs(mean-float(m.standing(p,d,0)[1])))
    # Vector tangential wavevector continuity via projection parallel to both interfaces.
    alpha=rng.uniform(0,70);A=rng.uniform(20,65);q=m.prism_geometry(n,alpha,A)
    cross=lambda v,w:float(v[0]*w[1]-v[1]*w[0])
    tangent=np.array([-q["normal"][1],q["normal"][0]])
    ep=max(ep,abs(q["inc"][1]-n*q["inside"][1]))
    if q["tir"]:
        tir_count+=1
        ep=max(ep,abs(np.dot(q["inside"],tangent)-np.dot(q["outdir"],tangent)),abs(np.dot(q["inside"],q["normal"])+np.dot(q["outdir"],q["normal"])))
    else:ep=max(ep,abs(n*np.dot(q["inside"],tangent)-np.dot(q["outdir"],tangent)))
    # Boundary incidence is in segment and all directions normalized.
    eg=max(eg,abs(np.dot(q["normal"],q["exit"]-q["tri"][0])),abs(np.linalg.norm(q["outdir"])-1))
    assert q["exit"][0]>=0 and -3-1e-10<=q["exit"][1]<=3+1e-10
    if q["tir"]:assert abs(q["end"][0])<1e-8 or abs(q["end"][1]+3)<1e-8
print(f'750 unabhängige Fresnel-Systeme, 750 zeitgemittelte Detektorwerte (je 1001 Phasen), 750 vektorielle Prismafälle ({tir_count} Totalreflexionen).')
print(f'Maximale Abweichungen: Fresnel {ef:.3g}, Detektor {ed:.3g}, Snell/Reflexionsvektor {ep:.3g}, Geometrie {eg:.3g}.')
assert max(ef,ed,ep,eg)<1e-10
