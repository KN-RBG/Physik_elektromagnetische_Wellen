"""Actual offline Chromium, Python parity and interactions for EW02."""
import hashlib,importlib.util,sys,pathlib,random,math,json,os,itertools
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root.parent/'simulation.html'
source=next(x for x in [root.parent/'transistor.py',root.parent.parent/'02/transistor.py'] if x.exists())
assert hashlib.sha256(source.read_bytes()).hexdigest()=="32ce776909524acabc08534598fcb1a2e8c641d7f24d9240c5c0d9957b5b73b1"
spec=importlib.util.spec_from_file_location('reference02',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference02']=ref;spec.loader.exec_module(ref)
def solve(p,u):
    rows=[[p.Rb,0,0,1,0],[0,p.Rc,0,0,1],[-1,-1,1,0,0]];rhs=[u,p.Ucc,0]
    for label,extra,b in [("Sperrbereich",[[1,0,0,0,0],[0,1,0,0,0]],[0,0]),("Aktiver Bereich",[[0,0,0,1,0],[-p.beta,1,0,0,0]],[.7,0]),("Sättigung",[[0,0,0,1,0],[0,0,0,0,1]],[.7,.2])]:
        ib,ic,ie,ube,uce=np.linalg.solve(rows+extra,rhs+b)
        if label=="Sperrbereich" and u<=.7 or label=="Aktiver Bereich" and ib>=-1e-12 and uce>=.2-1e-11 or label=="Sättigung" and ib>=-1e-12 and p.beta*ib>=ic-1e-10:return np.array([ib,ic,ie,ube,uce])
    raise AssertionError((p,u))
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-10):return np.allclose(a,b,rtol=tol,atol=tol)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 def page(w=1366,h=768,dpr=1):
  ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
  pg.goto(html.as_uri());pg.wait_for_timeout(120);return ctx,pg
 ctx,pg=page()
 def state():return pg.evaluate('({p,mode,tau,running,vis})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def advance(x):pg.evaluate('x=>{stop();tau=x;draw()}',x)
 def shot(name):pg.screenshot(path=str(root/name),full_page=True)
 def curves(svg,k):return pg.locator('#'+svg+' [data-curve="'+k+'"]').count()
 def counts(svg,k):return pg.locator('#'+svg+' [data-'+k+']').count()
 def text(id):return pg.locator('#'+id).inner_text()
 def bounds():
  return pg.evaluate('''()=>({page:[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight],body:document.querySelector("main").getBoundingClientRect().bottom,svgs:[...document.querySelectorAll("svg")].map(s=>({w:s.clientWidth,h:s.clientHeight,overflow:[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM();let q=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];let r=s.getBoundingClientRect();return q.some(p=>p.x< -1.5||p.x>r.width+1.5||p.y< -1.5||p.y>r.height+1.5)}).map(e=>e.textContent)}))})''')
 check('Offline-Start, drei Grafiken',pg.url.startswith('file:') and pg.locator('svg').count()==3)
 check('Defaultparameter, Schalter und Lampe aus',state()=={'p':{'Uin':0,'Ucc':5,'Rb':10,'Rc':1,'beta':100,'amplitude':.1,'speed':1},'mode':'Schalter','tau':0,'running':False,'vis':{'electrons':False,'chars':False,'fullrange':False}} and pg.locator('[data-lamp]').get_attribute('data-power')=='0')
 check('Sperre: nur unveränderte Symbol-/Spannungspfeile',counts('circuit','arrow')==2 and text('region')=='Sperrbereich')
 check('Modusabhängige Steuerung',not pg.locator('#amplitude-row').is_visible() and not pg.locator('#ampControls').is_visible() and pg.locator('#rangeLabel').is_visible())
 shot('EW02_HTML_Sperre_1366x768.png')
 # Numeric parity and independent branch solver
 cases=[]
 for Ucc,Rb,Rc,beta in itertools.product([2,5,15],[1,10,100],[.1,1,5],[20,100,300]):
  q=ref.Parameters(0,Ucc,Rb,Rc,beta);sat=ref.threshold(q)
  for u in sorted(set(np.linspace(0,10,101).tolist()+[.7,max(0,sat-1e-7),sat,sat+1e-7])):
   if u<=10:cases.append((q,u))
 maxerr=0;maxind=0
 actual=pg.evaluate('''data=>data.map(([q,u])=>model(q,u))''',[[vars(q),u] for q,u in cases])
 for (q,u),a in zip(cases,actual):
  target=ref.model(q,u);keys=['ib','ic','ie','ube','uce','urc','urb','power'];v=np.array([a[k] for k in keys]);e=np.array([getattr(target,k) for k in keys]);maxerr=max(maxerr,np.max(abs(v-e)))
  maxind=max(maxind,np.max(abs(v[:5]-solve(q,u))))
  assert near(v,e) and a['region']==target.region and near(v[:5],solve(q,u))
 check(f'Python-Parität: {len(cases)} statische Fälle ×8 Größen, Region und unabhängige Kirchhoff-Zweiglösung',True,f'max. abs. Python {maxerr:.3g}; unabhängig {maxind:.3g}')
 sc=[]
 for Ucc,Rb,Rc,beta,Uap,A in itertools.product([2,5,15],[1,10,100],[.1,1,5],[20,100,300],[0,.7,.94,2,10],[0,.1,1.5]):
  q=ref.Parameters(Uap,Ucc,Rb,Rc,beta);sc.append((q,A))
 tt=np.linspace(0,1,25);actual=pg.evaluate('''([data,ts])=>data.map(([q,a])=>[ts.map(t=>signal(q,a,t)),clipFractions(q,a),activeGain(q),swingRatio(q,a)])''',[[[vars(q),a] for q,a in sc],tt.tolist()])
 err=0;ind=0;ce=0
 for (q,A),a in zip(sc,actual):
  y=np.array(a[0]);expected=np.column_stack(ref.signal(q,A,tt));err=max(err,np.max(abs(y-expected)))
  for row in y:ind=max(ind,np.max(abs(row[[2,3,1]]-solve(q,row[0])[[0,1,4]])))
  ce=max(ce,np.max(abs(np.array(a[1])-ref.clip_fractions(q,A))))
  assert near(y,expected) and near(a[1],ref.clip_fractions(q,A)) and near(a[2],ref.active_gain(q)) and (a[3] is None if A==0 else near(a[3],ref.swing_ratio(q,A)))
 check(f'Python-Parität: {len(sc)*len(tt)} Sinusproben ×4 Werte, {len(sc)} Clipping-/Verstärkungsfälle',ind<2e-10,f'max. abs. Python {err:.3g}; unabhängig {ind:.3g}; Clipping {ce:.3g}')
 for k,x in [('Uin','0,900'),('Ucc','8,0'),('Rb','20,0'),('Rc','2,0'),('beta','200')]:
  val(k,x);exp=float(x.replace(',','.'));check('Direkte Eingabe '+k,near(state()['p'][k],exp) and near(float(pg.locator('#'+k+'-range').input_value()),exp))
 for k,x in [('Ucc','NaN'),('Rc','-5'),('beta','5000')]:
  prev=state()['p'];val(k,x);check('Ungültig oder Begrenzung '+k,state()['p'][k]==({'Rc':.1,'beta':300}.get(k,prev[k])))
 for k,x in [('Uin',.95),('Ucc',6),('Rb',15),('Rc',1.5),('beta',150)]:
  slid(k,x);check('Regler synchronisiert '+k,near(state()['p'][k],x) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),x))
 pg.locator('#Uin-range').press('ArrowRight');check('Tastaturschritt Eingang 1 mV',near(state()['p']['Uin'],.951))
 pg.locator('#resetSwitch').click();val('Uin','0,9');check('Aktiver Bereich und Teilleistung der Lampe',text('region')=='Aktiver Bereich' and 0<float(pg.locator('[data-lamp]').get_attribute('data-power'))<1 and counts('circuit','arrow')==5)
 shot('EW02_HTML_Aktiv_1366x768.png')
 a=pg.locator('[data-arrow=IB]').get_attribute('data-y1');b1=pg.locator('[data-arrow=IB]').get_attribute('data-y2');sym=pg.locator('[data-arrow=symbol]').get_attribute('data-y1')
 pg.locator('#electrons').check();check('Elektronenfluss kehrt Stromrichtung um, Symbol bleibt',pg.locator('[data-arrow=IB]').get_attribute('data-y1')==b1 and pg.locator('[data-arrow=IB]').get_attribute('data-y2')==a and pg.locator('[data-arrow=symbol]').get_attribute('data-y1')==sym)
 pg.locator('#electrons').uncheck();pg.locator('#on').click();check('Sättigung und volle Lampenleistung',text('region')=='Sättigung' and near(float(pg.locator('[data-lamp]').get_attribute('data-power')),1));shot('EW02_HTML_Saettigung_1366x768.png')
 pg.locator('#off').click();check('Sperren schaltet Lampe aus',text('region')=='Sperrbereich')
 pg.locator('#fullrange').check();check('Volle Kennlinie 0–10 V',pg.evaluate('chartMap.graphA.xlo===0&&chartMap.graphA.xhi===10'))
 # Real click on SVG operating point
 pg.locator('#graphA').click(position=pg.evaluate("()=>({x:chartMap.graphA.X(1.5),y:chartMap.graphA.Y(2)})"))
 check('Stromkennlinie anklickbar',abs(state()['p']['Uin']-1.5)<.05)
 pg.locator('#graphB').click(position=pg.evaluate("()=>({x:chartMap.graphB.X(3),y:chartMap.graphB.Y(2)})"))
 check('Spannungskennlinie anklickbar',abs(state()['p']['Uin']-3)<.05)
 pg.locator('#resetSwitch').click();val('Ucc',15);val('Rb',100);val('Rc','0,1');val('beta',20);pg.locator('#on').click();check('Unerreichbare Sättigung kenntlich',state()['p']['Uin']==10 and 'nicht erreichbar' in text('note'))
 pg.locator('#resetSwitch').click();pg.locator('#mode').select_option('Verstärker')
 check('Verstärkermodus, mittiger Arbeitspunkt, Sinusquelle',state()['mode']=='Verstärker' and near(state()['p']['Uin'],.94) and pg.locator('[data-source=sinus]').count()==1 and pg.locator('#amplitude-row').is_visible())
 check('Zeitdiagramme starten nur mit Punkt',all(curves(i,'signal')==0 and counts(i,'point')==1 for i in ('graphA','graphB')))
 advance(2.3);check('Invertierter Signalverlauf, Verstärkung −10',pg.evaluate('()=>{let [u,out]=signal(p,p.amplitude,.25);return Math.abs(u-1.04)<1e-10&&Math.abs(out-1.6)<1e-10&&activeGain(p)===-10}') and '-10' in text('note').replace('−','-'))
 check('Zeitkurve endet bei aktueller Zeit, nicht Zukunft',pg.evaluate("()=>{let e=document.querySelector('#graphA [data-curve=signal]');return Math.abs(e.points.getItem(e.points.numberOfItems-1).x-chartMap.graphA.X(tau))<.002}"))
 shot('EW02_HTML_Verstaerker_1366x768.png')
 val('amplitude','0,5');check('Wechselamplitude synchron',near(state()['p']['amplitude'],.5) and near(float(pg.locator('#amplitude-range').input_value()),.5))
 check('Clipping beide Betriebsgrenzen grafisch markiert',pg.locator('#graphB [data-region=cutoff]').count()>0 and pg.locator('#graphB [data-region=saturation]').count()>0 and near(pg.evaluate('signal(p,.5,.25)[1]'),.2) and near(pg.evaluate('signal(p,.5,.75)[1]'),5))
 shot('EW02_HTML_Clipping_1366x768.png')
 val('Uin','0,8');check('Arbeitspunkt einstellbar',near(state()['p']['Uin'],.8));pg.locator('#middle').click();check('Mittiger Arbeitspunkt wieder erreichbar',near(state()['p']['Uin'],.94))
 val('amplitude',0);check('Nullamplitude ohne Wechselanteil', 'kein Wechselanteil' in text('note') and near(pg.evaluate('signal(p,0,.25)[1]'),pg.evaluate('signal(p,0,.75)[1]')))
 val('amplitude','0,1');pg.locator('#chars').check();check('Kennlinien im Verstärkermodus verfügbar',curves('graphA','static')==1 and pg.locator('#rangeLabel').is_visible())
 pg.locator('#fullrange').check();pg.locator('#graphB').click(position=pg.evaluate("()=>({x:chartMap.graphB.X(.94),y:chartMap.graphB.Y(3)})"))
 check('DC-Arbeitspunkt in gesetzter Kennlinie anklickbar',abs(state()['p']['Uin']-.94)<.05)
 pg.locator('#chars').uncheck();check('Zurück zu Zeitdiagrammen',curves('graphA','signal')==1 and not pg.locator('#rangeLabel').is_visible())
 pg.locator('#phase').evaluate("e=>{e.value='1.3';e.dispatchEvent(new Event('input',{bubbles:true}))}");check('Phasenschieberegler',near(state()['tau'],1.3))
 pg.locator('#rewind').click();check('Anfang setzt Zeit auf null',state()['tau']==0)
 val('speed','0,25');check('Tempo synchronisiert',near(state()['p']['speed'],.25))
 pg.locator('#play').click();pg.wait_for_timeout(270);pg.locator('#play').click();ts=state()['tau'];check('Realer Start und Pause',ts>0 and not state()['running'])
 pg.wait_for_timeout(150);check('Pause hält Zeit',state()['tau']==ts)
 pg.locator('#play').click();pg.wait_for_timeout(180);pg.locator('#play').click();check('Fortsetzen',state()['tau']>ts)
 pg.locator('#rewind').click();pg.locator('#play').click();pg.wait_for_timeout(70);val('speed','0,5');check('Tempoänderung bewahrt Laufzustand',state()['running'] and state()['tau']>0 and near(state()['p']['speed'],.5))
 pg.locator('#play').click();advance(2.94);pg.locator('#play').click();pg.wait_for_timeout(350);check('Automatisches Ende nach 3 Perioden',not state()['running'] and near(state()['tau'],3))
 pg.locator('#play').evaluate("e=>e.addEventListener('click',()=>window.restartState={tau,running},{once:true})");pg.locator('#play').click();check('Neustart nach Ende',pg.evaluate('restartState.running&&restartState.tau===0'));pg.locator('#play').click()
 pg.locator('#resetAmp').click();check('Vollständiger Reset',state()['mode']=='Schalter' and state()['p']['amplitude']==.1 and state()['p']['speed']==1 and state()['tau']==0 and state()['vis']=={'electrons':False,'chars':False,'fullrange':False})
 pg.locator('#mode').select_option('Verstärker');val('Ucc',2);val('Rb',1);val('Rc',5);val('beta',300);pg.locator('#middle').click();pg.locator('#chars').check();check('Schmaler aktiver Bereich wird automatisch gezoomt',pg.evaluate('chartMap.graphA.xhi-chartMap.graphA.xlo<.02'))
 ctx.close()
 # 8 viewport/DPR sets and boundary cases, actual screenshots in both modes.
 for w,h,dpr in [(1024,768,1),(1024,768,2),(1366,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1),(390,844,2)]:
  ctx,pg=page(w,h,dpr);suff=f'{w}x{h}_DPR{str(dpr).replace(".","_")}'
  pg.locator('#on').click();shot('EW02_HTML_Schalter_'+suff+'.png');z=bounds();check(suff+' Schalter vollständig',z['page'][0]==w and (w<881 or z['page'][2]<=h) and all(not x['overflow'] for x in z['svgs']),z)
  pg.locator('#mode').select_option('Verstärker');val('amplitude','0,5');advance(2.3);shot('EW02_HTML_Verstaerker_'+suff+'.png');z=bounds();check(suff+' Verstärker vollständig',z['page'][0]==w and (w<881 or z['page'][2]<=h) and all(not x['overflow'] for x in z['svgs']),z)
  bad=[]
  for Ucc,Rb,Rc,beta,Uin,A,mm in [(2,1,5,300,.701,.01,'Verstärker'),(15,100,.1,20,10,1.5,'Verstärker'),(2,1,.1,20,0,0,'Verstärker'),(15,100,5,300,0,1.5,'Verstärker'),(15,1,.1,300,10,1.5,'Schalter'),(2,100,5,20,10,1.,'Schalter'),(15,100,.1,20,10,1.5,'Schalter'),(2,1,5,300,.701,0,'Schalter')]:
   pg.evaluate("([Ucc,Rb,Rc,beta,Uin,A,mm])=>{p={...p,Ucc,Rb,Rc,beta,Uin,amplitude:A};mode=mm;vis.chars=false;stop();tau=2.3;sync();draw()}",[Ucc,Rb,Rc,beta,Uin,A,mm])
   z=bounds()
   if z['page'][0]!=w or (w>=881 and z['page'][2]>h) or any(x['overflow'] for x in z['svgs']):bad.append(z)
  check(suff+' 8 Randfälle ohne Abschneiden',not bad,bad)
  ctx.close()
 check('Keine externen Ressourcenabrufe',all(x.startswith('file:') for x in requests),requests)
 check('Keine JS-Fehler, Konsolenwarnungen/-fehler',not errors and not console,(errors,console))
 b.close()
(root/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(f'FINAL {sum(x["passed"] for x in results)} / {len(results)}',flush=True)
assert all(x['passed'] for x in results)
