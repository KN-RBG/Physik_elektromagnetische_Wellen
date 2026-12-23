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
