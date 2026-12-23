"""Offline Chromium: numerical Python parity, independent real Fourier coefficients and all controls."""
import pathlib,sys,importlib.util,math,random,json,hashlib,os
import numpy as np
from scipy.special import jv
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1]
src=base.parent/'11/11_AM_FM.py'
if not src.exists():src=base/'am_fm.py'
if not src.exists():src=base/'11_AM_FM.py'
spec=importlib.util.spec_from_file_location('reference11',src);ref=importlib.util.module_from_spec(spec);sys.modules['reference11']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(name,good,detail=''):
 results.append({'name':name,'passed':bool(good),'detail':str(detail)});print('OK' if good else 'FAIL',name,detail,flush=True)
def near(a,b,rtol=1e-9,atol=2e-10):return np.allclose(a,b,rtol=rtol,atol=atol)
def newpage(b,w,h,dpr):
 ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(120);return ctx,pg
def state(pg):return pg.evaluate('({p,phase,running,windowN,showEnv,compare,fmSeen})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter')
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(pg,name):pg.wait_for_timeout(120);pg.screenshot(path=str(base/name),full_page=True,scale='css')
def mod(pg,m):pg.locator('#mode').select_option(str(m))
def default():return dict(p=dict(fm=2,ratio=12,Ac=1,m=.7,beta=2,mode=0,speed=1),phase=0,running=False,windowN=2,showEnv=True,compare=False,fmSeen=False)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx,pg=newpage(b,1366,768,1)
 check('Freigegebene Python-SHA-256',hashlib.sha256(src.read_bytes()).hexdigest()=='48f459a94d9a856b134bf388ef1f85727c1a6d32a9846632f30d006343b1dbd7')
 check('Offline-Start, fünf Diagramme',pg.locator('svg').count()==5 and pg.url.startswith('file:'))
 check('Startwerte und Anfangszustand',state(pg)==default())
 check('Noch kein zukünftiger Zeitverlauf',pg.locator('#M path[data-role=signal]').get_attribute('d').count('L')==0)
 pg.locator('#fill').click();check('Vollständiges Zeitfenster und Hülle',state(pg)['phase']==2 and pg.locator('#M path[data-role=envelope]').count()==2)
 shot(pg,'HTML11_AM_1366x768.png')
 for k,v,w in [('fm','2,5',2.5),('ratio','15',15),('Ac','1,25',1.25),('m','0,9',.9),('speed','0,5',.5)]:
  field(pg,k,v);check('Zahleingabe '+k,near(state(pg)['p'][k],w))
 old=state(pg)
 for k,v in [('ratio','12,5'),('m','1,1'),('fm','NaN')]:
  field(pg,k,v);check('Ungültiger Wert abgelehnt '+k,state(pg)==old)
 for k,v in [('fm',3),('ratio',20),('Ac',1.5),('m',.8),('speed',1.5)]:
  slider(pg,k,v);check('Range '+k,near(state(pg)['p'][k],v))
 pg.locator('#fill').click()
 check('AM: drei Spektrallinien',pg.locator('#S [data-role=stem]').count()==3)
 pg.locator('#envelope').uncheck();check('Hüllen aus',pg.locator('#M path[data-role=envelope]').count()==0)
 pg.locator('#envelope').check();check('Hüllen wieder ein',pg.locator('#M path[data-role=envelope]').count()==2)
 field(pg,'m','0');pg.locator('#fill').click();check('AM m=0 reiner Träger',pg.locator('#S [data-role=stem]').count()==1)
 mod(pg,1);field(pg,'m','0,9');pg.locator('#fill').click();check('DSB-SC: zwei Nebenlinien ohne Träger',pg.locator('#S [data-role=stem]').count()==2 and 'unterdrückt' in pg.locator('#formula').inner_text())
 shot(pg,'HTML11_DSB_SC_1366x768.png')
 field(pg,'m','0');pg.locator('#fill').click();check('DSB-SC m=0: kein Signal',pg.locator('#S [data-role=stem]').count()==0)
 mod(pg,2);check('FM: gewählte Werte erhalten, m verborgen, beta aktiv',state(pg)['p']['ratio']==20 and state(pg)['phase']==0 and pg.locator('#m-field').is_hidden() and pg.locator('#beta-field').is_enabled())
 field(pg,'beta','3,5');check('β-Eingabe',near(state(pg)['p']['beta'],3.5))
 slider(pg,'beta',4);check('β-Slider synchron',state(pg)['p']['beta']==4)
 pg.locator('#fill').click();check('FM-Spektrum mehrere Bänder, korrekte Regionen',pg.locator('#S [data-role=stem]').count()>3 and pg.locator('#M [data-role=region]').count()==5)
 shot(pg,'HTML11_FM_1366x768.png')
 field(pg,'beta','0');pg.locator('#fill').click();check('FM Nullhub: eine Linie, keine Markierung',pg.locator('#S [data-role=stem]').count()==1 and pg.locator('#M [data-role=region]').count()==0)
 pg.locator('#window').select_option('4');pg.locator('#fill').click();check('Vier Perioden',state(pg)['windowN']==4 and state(pg)['phase']==4)
 pg.locator('#reset').click();check('Vollständiger Reset',state(pg)==default())
 mod(pg,2);check('Erstwechsel aus Standardwerten: FM-Beispiel',state(pg)['p']['ratio']==6 and state(pg)['p']['beta']==4 and state(pg)['phase']==1 and state(pg)['windowN']==1 and not state(pg)['running'])
 check('Drei Regionen grün/orange/grün und Frequenzgrenzen 4/20 Hz',pg.locator('#M [data-role=region]').count()==3 and pg.locator('#M [data-role=region]').evaluate_all('(a)=>a.map(e=>e.dataset.high)')==['true','false','true'] and '4 Hz' in pg.locator('#note').inner_text() and '20 Hz' in pg.locator('#note').inner_text())
 shot(pg,'HTML11_FM_Demo_1366x768.png')
 pg.locator('#compare').check();check('Optionaler Referenzträger sichtbar',pg.locator('#M [data-role=comparison]').count()==1 and state(pg)['compare'])
 shot(pg,'HTML11_FM_Vergleich_1366x768.png')
 pg.locator('#compare').uncheck();check('Referenz abwählbar',pg.locator('#M [data-role=comparison]').count()==0)
 field(pg,'ratio','25');pg.locator('#demo').click();check('FM-Beispiel erneut aufrufbar',state(pg)['p']['ratio']==6 and state(pg)['phase']==1)
 pg.locator('#begin').click();check('Anfang erhält Parameter',state(pg)['p']['ratio']==6 and state(pg)['phase']==0)
 pg.locator('#play').click();pg.wait_for_timeout(500);pg.locator('#play').click();a=state(pg);check('Tatsächliche Animation und Pause',a['phase']>0 and not a['running'] and pg.locator('#M path[data-role=signal]').get_attribute('d').count('L')>0)
 pg.wait_for_timeout(200);check('Pause hält Zeit',state(pg)['phase']==a['phase'])
 mod(pg,0);check('FM-Hilfen in AM ausgeblendet',pg.locator('#demo').is_hidden() and pg.locator('#compareWrap').is_hidden())
 pg.locator('#reset').click();check('Rücksetzen nach FM',state(pg)==default())
 rng=random.Random(1111)
 cases=[ref.Params(fm=f,ratio=r,Ac=a,m=depth,beta=b,mode=mode) for f in (1,2,8) for r in (6,12,30) for a in (.5,3) for depth,b in ((0,0),(.7,2),(1,5)) for mode in (0,1,2)]
 cases.extend(ref.Params(fm=rng.uniform(1,8),ratio=rng.randint(6,30),Ac=rng.uniform(.5,3),m=rng.random(),beta=rng.uniform(0,5),mode=rng.randrange(3)) for _ in range(120))
 inp=[{k:getattr(x,k) for k in ('fm','ratio','Ac','m','beta','mode')} for x in cases]
 parity=ind=0;max_fft=max_bessel=max_signal=max_df=0.
 for j in range(0,len(inp),12):
  batch=pg.evaluate('''arr=>arr.map(q=>{let sp=fft(q),d=derive(q),t=Array.from({length:101},(_,i)=>i/50/q.fm);return {a:sp.a,f:sp.f,s:t.map(x=>signals(q,x)),df:t.map(x=>{let dt=1e-6/q.fm,phi=t=>2*Math.PI*d.fc*t+q.beta*Math.sin(2*Math.PI*q.fm*t);return (phi(x+dt)-phi(x-dt))/(4*Math.PI*dt)})}})''',inp[j:j+12])
  for q,a in zip(cases[j:j+12],batch):
   f,amp=ref.spectrum(q);t=np.linspace(0,2/q.fm,101);s=np.array(ref.signals(q,t)).T;actual=np.array(a['s']);af=np.array(a['a']);max_fft=max(max_fft,float(np.max(abs(af-amp))));max_signal=max(max_signal,float(np.max(abs(actual-s))))
   parity+=int(near(f,a['f']) and near(amp,af) and near(actual,s))
   R=int(q.ratio);k=np.arange(len(af));h=k//ref.PERIODS;mask=k%ref.PERIODS==0;exp=np.zeros_like(af)
   if q.mode in (0,1):
    if q.mode==0:exp[R*ref.PERIODS]=q.Ac
    exp[(R-1)*ref.PERIODS]=exp[(R+1)*ref.PERIODS]=q.Ac*q.m/2
    independent=near(actual[:,3],abs(q.Ac*((1 if q.mode==0 else 0)+q.m*np.cos(2*np.pi*q.fm*t))))
   else:
    hh=h[mask];exp[mask]=q.Ac*abs(jv(hh-R,q.beta)+jv(-hh-R,q.beta));exp[0]=q.Ac*abs(jv(-R,q.beta));exp[-1]/=2
    want=q.fc+q.beta*q.fm*np.cos(2*np.pi*q.fm*t);max_df=max(max_df,float(np.max(abs(np.array(a['df'])-want))));independent=near(a['df'],want,rtol=1e-7,atol=2e-7) and near(actual[:,3],q.Ac)
   max_bessel=max(max_bessel,float(np.max(abs(af-exp))));ind+=int(independent and near(af,exp))
 check(f'Python-Parität {parity}/{len(cases)}',parity==len(cases),f'FFT max {max_fft:g} V; Signal max {max_signal:g}')
 check(f'Unabhängige AM/DSB/Bessel/Frequenzfälle {ind}/{len(cases)}',ind==len(cases),f'FFT max {max_bessel:g} V; FM-Ableitung max {max_df:g} Hz')
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1),(390,844,2)]:
  c,q=newpage(b,w,h,dpr);mod(q,2);q.locator('#compare').check()
  dim=q.evaluate('()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,ss:[...document.querySelectorAll("svg")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.viewBox.baseVal.width,x.viewBox.baseVal.height]})})')
  check(f'Layout {w}×{h} DPR {dpr}: SVG stabil und kein Horizontaloverflow',dim['sw']<=w+1 and all(r[0]>100 and r[1]>70 and abs(r[0]-r[2])<1.5 and abs(r[1]-r[3])<1.5 for r in dim['ss']),dim)
  if w>860:check(f'PC {w}×{h} DPR {dpr}: vollständige Höhe',dim['sh']<=h+1,dim['sh'])
  check(f'FM-Regionen und Referenz {w}×{h} DPR {dpr}',q.locator('#M [data-role=region]').count()==3 and q.locator('#M [data-role=comparison]').count()==1)
  shot(q,f'HTML11_{w}x{h}_DPR{str(dpr).replace(".","")}.png');c.close()
 pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(120);check('Live-Resize: Diagramme skalieren ohne Zustandsverlust',state(pg)==default() and pg.evaluate('()=>[...document.querySelectorAll("svg")].every(s=>Math.abs(s.getBoundingClientRect().width-s.viewBox.baseVal.width)<1.5)'))
 check('Keine JavaScript-Laufzeitfehler',not errors,errors)
 check('Offline: keine externen Ressourcen',all(x.startswith('file:') for x in requests),requests)
 ctx.close();b.close()
(base/'tests/html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results),flush=True);sys.exit(0 if all(r['passed'] for r in results) else 1)
