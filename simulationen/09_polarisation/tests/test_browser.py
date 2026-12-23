"""Offline Chromium, actual pointer events, independent Malus and spatial model checks."""
import math,sys,os,itertools,importlib.util
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
src=base.parent/'09'/'09_Polarisation.py'
if not src.exists():src=base/'polarisation.py'
spec=importlib.util.spec_from_file_location('ew09',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
def ok(c,label):
 global checks
 assert c,label
 checks+=1;print('OK',label,flush=True)
with sync_playwright() as pw:
 kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True)
 page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_timeout(200)
 state=lambda:page.evaluate('EW09.state()');ok(state()['p']==m.DEFAULT.__dict__ and state()['tau']==0,'Offline-Startwerte')
 cases=[dict(alpha=a,beta1=b,beta2=c,E=E,second=second) for a,b,c,E,second in itertools.product(range(0,181,15),range(0,181,15),range(0,181,30),[1.,5.,10.],[False,True])]
 result=page.evaluate('ps=>ps.map(EW09.model)',cases);err=vecerr=bal=0
 for p,r in zip(cases,result):
  q=m.model(m.Params(**p));assert all(np.allclose(q[k],r[k],atol=1e-12,rtol=0) for k in q);a,b,c,E,second=p['alpha'],p['beta1'],p['beta2'],p['E'],p['second'];t1=math.sin(math.radians(a-b))**2;t2=t1*math.cos(math.radians(b-c))**2 if second else t1
  err=max(err,abs(r['T1']-t1),abs(r['R1']-(1-t1)),abs(r['T2']-t2),abs(r['R2']-(t1-t2)));bal=max(bal,abs(r['R1']+r['R2']+r['T2']-1))
  w=np.exp(1j*math.radians(b));refl=-E*math.cos(math.radians(a-b))*w;trans=1j*w*E*math.sin(math.radians(a-b));vecerr=max(vecerr,abs(complex(*r['r1'])-refl),abs(complex(*r['t1'])-trans))
 ok(max(err,vecerr,bal)<1e-12,f'{len(cases)} Malus-/Vektor-/Python-Fälle: max Fehler {err:.4g}, Vektor {vecerr:.4g} V/m, Bilanz {bal:.4g}')
 pp=[dict(alpha=a,beta1=b,beta2=c,E=5,second=True) for a,b,c in itertools.product([0,31,90,135,180],[0,45,82,90,180],[0,45,90,105,180])]
 times=np.linspace(0,3,121);ret=page.evaluate('([ps,ts])=>ps.map(p=>ts.map(t=>EW09.phase(p,t)))',[pp,times.tolist()])
 for p,r in zip(pp,ret):
  q=m.phase(m.Params(**p),times);assert all(np.allclose([x[k] for x in r],v,atol=1e-12,rtol=0) for k,v in q.items())
  assert np.allclose([x['r1'] for x in r],-p['E']*math.cos(math.radians(p['alpha']-p['beta1']))*np.cos(2*np.pi*times),atol=1e-12)
 ok(True,f'{len(pp)} Phasenfälle ×121 Zeitpunkte; Reflexionsumkehr')
 pp=[dict(alpha=a,beta1=b,beta2=c,E=E,second=True) for a,b,c,E in itertools.product([0,31,90,175],[0,45,90,133],[0,45,90,131],[1,5,10])]
 bs=[('inc',-.37,1),('t1',.85,1),('t2',2.45,1),('r1',-.63,-1),('r2',1.72,-1)];ts=times[::10]
 ret=page.evaluate('([ps,bs,ts])=>ps.map(p=>bs.map(([k,x])=>ts.map(t=>EW09.waveField(p,k,x,t))))',[pp,bs,ts.tolist()])
 for p,rs in zip(pp,ret):
  py=m.Params(**p)
  for (k,x,side),r in zip(bs,rs):
   e,b=m.wave_field(py,k,x,ts);r=np.array(r);assert np.allclose(r[:,0],e,atol=1e-12,rtol=0) and np.allclose(r[:,1],b,atol=1e-12,rtol=0);assert np.allclose(r[:,1,0],-side*r[:,0,1],atol=1e-12);assert np.allclose(r[:,1,1],side*r[:,0,0],atol=1e-12)
 ok(True,f'{len(pp)} räumliche Fälle × 5 Zweige × {len(ts)} Zeitpunkte, E- und cB-Parität, Laufrichtung')
 ret=page.evaluate('ps=>ps.map(p=>[0,.25,.5,.75,1].every(t=>[[0,"inc","r1","t1"],[2,"t1","r2","t2"]].every(([x,i,r,o])=>{let a=EW09.waveField(p,i,x,t)[0],b=EW09.waveField(p,r,x,t)[0],c=EW09.waveField(p,o,x,t)[0];return a.every((v,j)=>Math.abs(v+b[j]-c[j])<1e-12)})))',pp);ok(all(ret),'Tangentiale Feldkontinuität an beiden Gitterebenen')
 ret=page.evaluate('()=>Array.from({length:360},(_,i)=>{let a=i/2,d=EW09.vec(a),q=EW09.project(0,...d);return [EW09.angleAt(...q),EW09.wireSegments(a)]})')
 for i,(angle,wires) in enumerate(ret):
  assert abs(angle-i/2)<1e-10
  for v,w in wires:assert np.max(np.abs([v,w]))<=1+1e-10 and abs(np.linalg.det(np.stack([np.array(v)-w,m.vec(i/2)])))<1e-10
 ok(True,'360 Winkel: inverse Projektion und korrekte Gitterstäbe')
 shot=lambda name:page.screenshot(path=str(base/'tests'/name),full_page=True)
 def num(k,v):
  el=page.locator('#value-'+k);el.fill(str(v).replace('.',','));el.press('Enter');page.wait_for_timeout(40)
 def scrub(v):page.locator('#phase').fill(str(v));page.wait_for_timeout(50)
 def drag_to(key,angle,front):
  box=page.locator('#scene').bounding_box();W,H=box['width'],box['height'];h=next(x for x in page.evaluate('EW09.handles()') if x['key']==key);sx,sy=h['handle']
  y,z=.84*np.array(m.vec(angle))
  if front:
   scl=min((H-48)/2.75,(W/2-26)/2.55);x=W*(.75 if key=='beta2' else .25)+z*scl;yy=H/2+3-y*scl
  else:
   xmax=4.24 if state()['p']['second'] else 2.67;xp,yp=m.project(2 if key=='beta2' else 0,y,z);x=15+(xp+2.2)*(W-30)/(xmax+2.2);yy=12+(1.6-yp)*(H-24)/3.2
  page.mouse.move(box['x']+sx,box['y']+sy);page.mouse.down();page.mouse.move(box['x']+x,box['y']+yy,steps=6);page.mouse.up();page.wait_for_timeout(60)
  v=state()['p'][key];ok(abs(v-angle)<=2 and abs(float(page.locator('#slider-'+key).input_value())-v)<1e-9 and float(page.locator('#value-'+key).input_value().replace(',','.'))==v,f'Reale Mausdrehung {key} {angle}° '+('frontal' if front else 'räumlich'))
 shot('EW09_HTML_Start_1366x768.png')
 ok(not page.locator('#row-beta2').is_visible(),'Zweites Gitter anfangs ausgeblendet')
 page.locator('#parallel').click();ok(state()['p']['beta1']==0 and '0 %' in page.locator('#readout').inner_text() and page.locator('#scene [data-branch=t1]').count()==0,'Parallel: vollständige Reflexion')
 page.locator('#perpendicular').click();ok(state()['p']['beta1']==90 and page.locator('#scene [data-branch=r1]').count()==0,'Senkrecht: vollständige Transmission')
 num('beta1',33.5);ok(state()['p']['beta1']==33.5 and float(page.locator('#slider-beta1').input_value())==33.5,'Beliebiger Direktwinkel ohne Rundung')
 scrub(.25);drag_to('beta1',68,False);ok(state()['tau']==.25,'Winkeldrehung erhält Phase')
 page.locator('#second').check();ok(page.locator('#row-beta2').is_visible() and state()['p']['second'],'Analysator zuschalten')
 drag_to('beta2',28,False);scrub(2.12);shot('EW09_HTML_ZweiGitter_1366x768.png');ok(page.locator('#time [data-branch=inc]').get_attribute('points').count(' ')>400,'Fortschreitender zeitlicher Kurvenaufbau mit mehr als zwei Perioden')
 page.locator('#showR').uncheck();ok(page.locator('#scene [data-branch=r1],#scene [data-branch=r2]').count()==0 and page.locator('#time [data-branch=r1]').count()==1,'Reflexion aus der räumlichen Darstellung; Zeitkurven erhalten (Python)')
 page.locator('#showR').check();page.locator('#showB').uncheck();ok(page.locator('#scene [marker-end="url(#arrow-navy)"]').count()==0,'Magnetfeld ausblenden')
 page.locator('#showB').check();page.locator('#front').check();scrub(.12);drag_to('beta1',43,True);drag_to('beta2',112,True);shot('EW09_HTML_Frontal_1366x768.png')
 num('E',7.2);num('alpha',21.5);num('speed',.5);ok(state()['p']['E']==7.2 and state()['p']['alpha']==21.5 and state()['speed']==.5 and state()['tau']==.12,'Direkte E-, Winkel- und Tempoeingaben')
 num('E','NaN');ok(state()['p']['E']==7.2 and 'Ungültige' in page.locator('#status').inner_text(),'Ungültige Eingabe')
 for k,v in [('alpha',30),('beta1',60),('beta2',90),('E',8),('speed',2)]:
  page.locator('#slider-'+k).fill(str(v));ok((state()['speed'] if k=='speed' else state()['p'][k])==v,'Regler '+k)
 page.locator('#play').click();page.wait_for_timeout(180);ok(state()['running'] and state()['tau']>.12,'Start und progressiver Kurvenaufbau')
 page.locator('#play').click();t=state()['tau'];page.wait_for_timeout(100);ok(not state()['running'] and state()['tau']==t,'Pause')
 scrub(2.95);page.locator('#play').click();page.wait_for_timeout(200);ok(state()['tau']==3 and not state()['running'],'Endstopp')
 page.locator('#play').click();page.wait_for_timeout(120);ok(state()['running'] and state()['tau']<1,'Neustart am Ende')
 page.locator('#rewind').click();ok(state()['tau']==0 and not state()['running'],'Anfang')
 page.locator('#reset').click();ok(state()['p']==m.DEFAULT.__dict__ and state()['tau']==0 and state()['speed']==1 and state()['showB'] and state()['showR'] and not state()['front'],'Vollständige Rücksetzung')
 for w,h in ((1024,768),(1920,1080)):
  page.set_viewport_size({'width':w,'height':h});page.locator('#second').check();scrub(.13)
  shot(f'EW09_HTML_ZweiGitter_{w}x{h}.png');ok(page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'),f'Layout {w}×{h} ohne Seiten-Scrollen')
  page.locator('#front').check();shot(f'EW09_HTML_Frontal_{w}x{h}.png');page.locator('#front').uncheck();page.locator('#second').uncheck()
 ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True);p2=ctx2.new_page();p2.goto((base/'simulation.html').as_uri());p2.wait_for_timeout(180);p2.screenshot(path=str(base/'tests/EW09_HTML_DPR2.png'));ok(p2.evaluate('devicePixelRatio===2 && document.querySelectorAll("svg polyline").length>3'),'DPR 2')
 ok(not errors,'Keine JS-Fehler '+str(errors));ok(all(r.startswith('file:') for r in requests),'Offline: keine externen Ressourcenabrufe');browser.close()
print(f'FINAL {checks}/{checks} bestanden')
