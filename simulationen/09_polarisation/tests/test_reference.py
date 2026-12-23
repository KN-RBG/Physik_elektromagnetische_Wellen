"""Independent scalar Malus law and vector geometry checks."""
import pathlib,importlib.util,sys,numpy as np,math,itertools
p=pathlib.Path(__file__).parent
source=next(x for x in [p/'09_Polarisation.py',p.parent/'polarisation.py'] if x.exists())
spec=importlib.util.spec_from_file_location('ew09',source);m=importlib.util.module_from_spec(spec);sys.modules['ew09']=m;spec.loader.exec_module(m)
err=0;conserve=0;cnt=0;vectorerr=0
for a,b,c,E,second in itertools.product(range(0,181,15),range(0,181,15),range(0,181,30),[1.,5.,10.],[False,True]):
 p=m.Params(alpha=a,beta1=b,beta2=c,E=E,second=second);z=m.model(p)
 t1=math.sin(math.radians(a-b))**2;r1=1-t1
 t2=t1*math.cos(math.radians(b-c))**2 if second else t1;r2=t1-t2
 err=max(err,abs(z['T1']-t1),abs(z['R1']-r1),abs(z['T2']-t2),abs(z['R2']-r2))
 conserve=max(conserve,abs(z['R1']+z['R2']+z['T2']-1))
 # independent component formulas from angle differences (complex-plane vector)
 e=E*np.exp(1j*math.radians(a));w=np.exp(1j*math.radians(b))
 refl=-E*math.cos(math.radians(a-b))*w
 trans=1j*w*E*math.sin(math.radians(a-b))
 vec=lambda u:complex(*u)
 vectorerr=max(vectorerr,abs(vec(z['r1'])-refl),abs(vec(z['t1'])-trans),abs(vec(z['t1'])-vec(z['r1'])-e))
 if second:
    w2=np.exp(1j*math.radians(c));trans2=1j*w2*(trans*np.conj(1j*w2)).real;refl2=-w2*(trans*np.conj(w2)).real
    vectorerr=max(vectorerr,abs(vec(z['t2'])-trans2),abs(vec(z['r2'])-refl2),abs(vec(z['t2'])-vec(z['r2'])-trans))
 cnt+=1
assert err<1e-12 and conserve<1e-12 and vectorerr<1e-12
print(f'OK {cnt} Malus- und Vektorfälle: max. Verhältnisabweichung {err:.3g}, Vektorabweichung {vectorerr:.3g} V/m, Bilanz {conserve:.3g}')
cnt=0;errphase=0
for a,b,b2 in itertools.product([0,31,90,135,180],[0,45,82,90,180],[0,45,90,105,180]):
 p=m.Params(alpha=a,beta1=b,beta2=b2,second=True);z=m.model(p);tau=np.linspace(0,3,121);s=m.phase(p,tau)
 wave=np.real(np.exp(2j*np.pi*tau))
 errphase=max(errphase,np.max(abs(s['inc']-p.E*wave)),np.max(abs(s['r1']+p.E*np.cos(np.deg2rad(a-b))*wave)),np.max(abs(s['t1']-p.E*np.sin(np.deg2rad(a-b))*wave)))
 assert abs(np.dot(z['inc'],m.transverse(z['inc'])))<1e-12
 cnt+=1
assert errphase<1e-12
print(f'OK {cnt} Phasenfälle ×121 Zeitpunkte; max. abs. Abweichung {errphase:.3g} V/m; B senkrecht zu E')
print('FINAL 2/2 bestanden')
# Spatial wave fields, continuity and B direction at the actual grid locations.
cnt=0;worst=0
for a,b,c,E in itertools.product([0,31,90,175],[0,45,90,133],[0,45,90,131],[1,5,10]):
 p=m.Params(alpha=a,beta1=b,beta2=c,E=E,second=True);z=m.model(p)
 t=np.linspace(0,3,121)
 for name,x,side in [('inc',-.37,1),('t1',.85,1),('t2',2.45,1),('r1',-.63,-1),('r2',1.72,-1)]:
    Evec,Bvec=m.wave_field(p,name,x,t);shift=x if side==1 else -x+(2*m.GRID2 if name=='r2' else 0)
    expected=np.real(np.exp(2j*np.pi*(t-shift)))[:,None]*z[name]
    worst=max(worst,np.max(abs(Evec-expected)),np.max(abs(Bvec[:,0]+side*Evec[:,1])),np.max(abs(Bvec[:,1]-side*Evec[:,0])))
 for x,n1,n2,n3 in [(0,'inc','r1','t1'),(m.GRID2,'t1','r2','t2')]:
    E1=m.wave_field(p,n1,x,t)[0];E2=m.wave_field(p,n2,x,t)[0];E3=m.wave_field(p,n3,x,t)[0]
    assert np.allclose(E1+E2,E3,atol=1e-12)
 cnt+=1
assert worst<1e-12
print(f'OK {cnt} räumliche Feldfälle ×121 Zeitpunkte; Phasenfortschritt, tangentiale Kontinuität an beiden Gittern, B-Richtung, max. abs. Abweichung {worst:.3g}')
for angle in np.linspace(0,179.5,360):
 y,z=m.vec(angle);dx,dy=m.project(0,y,z);assert abs(m.angle_at(dx,dy)-angle)<1e-10
 for v,w in m.wire_segments(angle):
    assert np.max(np.abs([v,w]))<=1+1e-10
    assert abs(np.linalg.det(np.stack([v-w,m.vec(angle)])))<1e-10
print('OK 360 Winkel: inverse Mausprojektion und parallele Drahtgeometrie')
print('GESAMT FINAL 4/4 bestanden')
