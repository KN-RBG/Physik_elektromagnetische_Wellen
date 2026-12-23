"""Actual offline Chromium, model parity with approved Python and independent physics."""
import pathlib,sys,importlib.util,math,random,json,hashlib,os
import numpy as np
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1]
src=base.parent/'05/05_Hertzscher_Dipol.py'
if not src.exists():src=base/'hertzscher_dipol.py'
if not src.exists():src=base/'05_Hertzscher_Dipol.py'
spec=importlib.util.spec_from_file_location('dipole',src);ref=importlib.util.module_from_spec(spec);sys.modules['dipole']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(name,good,detail=''):
 results.append({'name':name,'passed':bool(good),'detail':str(detail)});print('OK' if good else 'FAIL',name,detail,flush=True)
def near(a,b,rtol=1e-10,atol=1e-13): return np.allclose(a,b,rtol=rtol,atol=atol)
def newpage(b,w,h,dpr):
 ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(120);return ctx,pg
def state(pg):return pg.evaluate('({p,phase,running,windowN,showEnv})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter')
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(pg,name):pg.wait_for_timeout(150);pg.screenshot(path=str(base/name),full_page=True,scale='css')
def probe(pg,id,x):pg.locator('#'+id).click(position=pg.evaluate('([id,x])=>{let a=document.getElementById(id),c=a._coord;return {x:c.left+(x-c.x0)/(c.x1-c.x0)*(c.right-c.left),y:(c.top+c.bottom)/2}}',[id,x]))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx,pg=newpage(b,1366,768,1)
 check('Freigegebene Python-Quelle SHA-256',hashlib.sha256(src.read_bytes()).hexdigest()=='71c686463e166ebf6d315eff490bc59364995cc1103d1e3f90533865b0e2db45')
 check('Offline-Start, vier Diagramme und Schema',pg.locator('svg').count()==5 and pg.url.startswith('file:'))
 check('Startwerte und Anfangszustand',state(pg)==dict(p=dict(L=1,LR=1,Ihat=1,alpha=0,xi=.25,n=1,speed=1),phase=0,running=False,windowN=2,showEnv=True))
 check('Anfang: Zeitverlauf nur ein Messwert, Strom sichtbar, keine Ladungszeichen',pg.locator('#tmI path[data-role=signal]').get_attribute('d').count('L')==0 and pg.locator('#schema [data-role=current]').count()>0 and pg.locator('#schema [data-role=charge]').count()==0)
 shot(pg,'HTML05_Start_1366x768.png')
 for k,v,w in [('L','1,5',1.5),('LR','0,75',.75),('Ihat','1,25',1.25),('alpha','45',45),('xi','−0,3',-.3),('speed','0,5',.5)]:
  field(pg,k,v);check('Zahleingabe '+k,abs(state(pg)['p'][k]-w)<1e-12)
 prev=state(pg);field(pg,'L','NaN');check('Ungültige Eingabe verworfen',state(pg)==prev)
 field(pg,'alpha','91');check('Grenzwert verworfen',state(pg)==prev)
 for k,v in [('L',2),('LR',1),('Ihat',1.5),('alpha',30),('xi',.25),('speed',1.5)]:
  slider(pg,k,v);check('Range '+k,abs(state(pg)['p'][k]-v)<1e-12 and ',' not in pg.locator('#'+k+'-field').input_value() if v==int(v) else abs(state(pg)['p'][k]-v)<1e-12)
 pg.locator('#mode').select_option('3');check('Dritte Mode',state(pg)['p']['n']==3 and state(pg)['phase']==0)
 pg.locator('[data-phase=".25"]').click();check('Phase T/4: Ladungszeichen statt Strompfeile',state(pg)['phase']==.25 and pg.locator('#schema [data-role=current]').count()==0 and pg.locator('#schema [data-role=charge]').count()>0)
 shot(pg,'HTML05_Dritte_Mode_1366x768.png')
 pg.locator('#tune').click();check('Empfänger auf L/n abgestimmt ohne Phasenverlust',near(state(pg)['p']['LR'],2/3) and state(pg)['phase']==.25)
 pg.locator('#rotate').click();check('Senkrecht-Vorwahl',state(pg)['p']['alpha']==90 and float(pg.locator('[data-role=lamp]').get_attribute('data-eta'))==0)
 shot(pg,'HTML05_Empfaenger_90Grad_1366x768.png')
 pg.locator('#rotate').click();check('Senkrecht/parallel-Vorwahl zurück, maximale Helligkeit',state(pg)['p']['alpha']==0 and near(float(pg.locator('[data-role=lamp]').get_attribute('data-eta')),1))
 probe(pg,'spI',-.5);check('Messpunkt per Klick auf Stromdiagramm',near(state(pg)['p']['xi'],-.25,atol=.006) and state(pg)['phase']==.25)
 probe(pg,'spQ',.7);check('Messpunkt per Klick auf Ladungsdiagramm',near(state(pg)['p']['xi'],.35,atol=.006) and state(pg)['phase']==.25)
 pg.locator('#envelope').uncheck();check('Amplitudenhüllen aus',pg.locator('path[data-role=envelope]').count()==0)
 pg.locator('#envelope').check();check('Amplitudenhüllen ein',pg.locator('path[data-role=envelope]').count()==4)
 pg.locator('[data-phase=".5"]').click();check('Phase T/2',state(pg)['phase']==.5)
 pg.locator('[data-phase=".75"]').click();check('Phase 3T/4',state(pg)['phase']==.75)
 pg.locator('#window').select_option('4');check('Zeitfenster geändert',state(pg)['windowN']==4)
 field(pg,'LR','0,5');check('Empfängerparameter erhalten Phase',state(pg)['phase']==.75)
 field(pg,'L','1,25');check('Senderparameter setzen Zeit zurück',state(pg)['phase']==0 and not state(pg)['running'])
 pg.locator('#play').click();pg.wait_for_timeout(450);pg.locator('#play').click();v=state(pg);check('Echter Start/Pause, progressiver Zeitverlauf',v['phase']>0 and not v['running'] and pg.locator('#tmI path[data-role=signal]').get_attribute('d').count('L')>0)
 pg.wait_for_timeout(200);check('Pause hält Zeit',state(pg)['phase']==v['phase'])
 pg.locator('#begin').click();check('Anfang ohne Parameterverlust',state(pg)['phase']==0 and state(pg)['p']==v['p'])
 pg.locator('#reset').click();check('Vollständiger Reset',state(pg)==dict(p=dict(L=1,LR=1,Ihat=1,alpha=0,xi=.25,n=1,speed=1),phase=0,running=False,windowN=2,showEnv=True))
 rng=random.Random(501);cases=[]
 for n in (1,3,5):
  for L in (.3,1.,3.):
   for alpha in (0,45,90):
    for xi in (-.5,0,.25,.5):
     q=ref.Params(L=L,LR=L/n,Ihat=.1 if xi<0 else 2,alpha=alpha,xi=xi,n=n)
     for phase0 in (0,.25,.5,.75,1.3):cases.append((q,phase0))
 for _ in range(250):cases.append((ref.Params(L=rng.uniform(.3,3),LR=rng.uniform(.06,3),Ihat=rng.uniform(.1,2),alpha=rng.uniform(0,90),xi=rng.uniform(-.5,.5),n=rng.choice([1,3,5])),rng.uniform(0,8)))
 inp=[dict(q={k:getattr(q,k) for k in ('L','LR','Ihat','alpha','xi','n')},u=u) for q,u in cases]
 actual=pg.evaluate('''arr=>arr.map(({q,u})=>{let d=derive(q),t=u/d.f,xx=[-q.L/2,d.xp,0,q.L/2];return {d,vals:xx.map(x=>distribution(q,x,t)),Q:halfCharge(q,t),amp:indicators(q),cont:(()=>{let x=d.xp,dx=q.L*1e-6,dt=1e-6/d.f;let a=(distribution(q,x+dx,t)[0]-distribution(q,x-dx,t)[0])/(2*dx),b=(distribution(q,x,t+dt)[1]-distribution(q,x,t-dt)[1])/(2*dt);return (a+b)/(q.Ihat*d.k)})()}})''',inp)
 parity=0;independent=0;max_i=max_q=0.
 for (q,u),a in zip(cases,actual):
  t=u/q.f;xx=[-q.L/2,q.xp,0,q.L/2];iv,qv=ref.distribution(q,xx,t);v=np.array(a['vals']);max_i=max(max_i,float(np.max(abs(v[:,0]-iv))));max_q=max(max_q,float(np.max(abs(v[:,1]-qv))))
  dr={k:getattr(q,k) for k in ('k','omega','f','fR','wavelength','density_hat','xp','eta')}
  ok=all(near(a['d'][k],dr[k],atol=1e-16) for k in dr) and near(v[:,0],iv) and near(v[:,1],qv,atol=1e-19) and near(a['Q'],ref.half_charge(q,t),atol=1e-19) and near(a['amp'],ref.indicators(q));parity+=int(ok)
  # Independent charge integral and continuity from analytic phase relation, resonant receiver power.
  expected=(q.Ihat*q.L/(q.n*math.pi*ref.C0))*math.sin(2*math.pi*u)
  fnew=ref.C0*q.n/(2*q.L);fr=ref.C0/(2*q.LR);eta=math.cos(math.radians(q.alpha))**2/(1+(16*(fnew/fr-1))**2)
  independent+=int(near(a['d']['f'],fnew) and near(a['Q'],expected,atol=1e-19) and near(a['d']['eta'],eta) and near(v[0,0],0) and near(v[-1,0],0) and near(v[0,1],-v[-1,1],atol=1e-19) and abs(a['cont'])<1e-7)
 check('Python-Parität '+str(parity)+'/'+str(len(cases)),parity==len(cases),f'max I={max_i:g} A, max λ={max_q:g} C/m')
 check('Unabhängige Rand-/Resonanz-/Ladungsfälle '+str(independent)+'/'+str(len(cases)),independent==len(cases))
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1),(390,844,2)]:
  c,q=newpage(b,w,h,dpr);q.locator('#mode').select_option('5');q.locator('#tune').click();q.locator('[data-phase=".25"]').click()
  dim=q.evaluate('()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,ss:[...document.querySelectorAll("svg")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.viewBox.baseVal.width,x.viewBox.baseVal.height]})})')
  check(f'Layout {w}x{h} DPR {dpr}: kein horizontales Überlaufen, SVG stabil',dim['sw']<=w+1 and all(r[0]>100 and r[1]>100 and abs(r[0]-r[2])<1.5 and abs(r[1]-r[3])<1.5 for r in dim['ss']),dim)
  if w>860:check(f'PC {w}x{h} DPR {dpr}: alles in sichtbarer Höhe',dim['sh']<=h+1,dim['sh'])
  probe(q,'spI',.15);check(f'Probe-Klick {w}x{h} DPR {dpr}',near(state(q)['p']['xi'],.15,atol=.01))
  shot(q,f'HTML05_{w}x{h}_DPR{str(dpr).replace(".","")}.png');c.close()
 pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(150);check('Live-Resize: Diagramme skalieren ohne Zustandsverlust',state(pg)['p']['n']==1 and pg.evaluate('()=>[...document.querySelectorAll("svg")].every(s=>Math.abs(s.getBoundingClientRect().width-s.viewBox.baseVal.width)<1.5)'))
 check('Keine JavaScript-Laufzeitfehler',not errors,errors)
 check('Keine externen Ressourcen im Offlinebetrieb',all(x.startswith('file:') for x in requests),requests)
 ctx.close();b.close()
(base/'tests/html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results),flush=True);sys.exit(0 if all(r['passed'] for r in results) else 1)
