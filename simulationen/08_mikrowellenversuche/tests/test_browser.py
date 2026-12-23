"""Standalone browser integration and Python model parity. CHROMIUM_PATH optional."""
import os, math, sys, importlib.util
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
src=base.parent/'08'/'08_Mikrowellenversuche.py'
if not src.exists():src=base/'mikrowellenversuche.py'
spec=importlib.util.spec_from_file_location('ew08',src)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
def ok(c,label):
 global checks
 assert c,label
 checks+=1;print('OK',label,flush=True)
def close(a,b,tol=2e-10):return abs(a-b)<tol
def eq(a,b):return all(close(x,y) for x,y in zip(a,b))
with sync_playwright() as pw:
 kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True)
 page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 page.goto((base/'simulation.html').as_uri());page.wait_for_timeout(200)
 state=lambda:page.evaluate('EW08.state()')
 ok(state()['p']['f']==9.46 and state()['p']['mode']=='wave','Startwerte und Offline-Dateiaufruf')
 def num(k,v):
  el=page.locator('#value-'+k);el.fill(str(v).replace('.',','));el.press('Enter');page.wait_for_timeout(40)
 def mode(m):page.locator('#mode-'+m).click();page.wait_for_timeout(100)
 def shot(name):page.screenshot(path=str(base/'tests'/name),full_page=True)
 for n in (1,1.2,1.5,2,4):
  for mat in ('diel','metal'):
   py=m.fresnel(n,mat);js=page.evaluate('([n,m])=>EW08.fresnel(n,m)',[n,mat]);assert all(close(py[k],js[k]) for k in py);assert close(js['R']+js['T'],1);assert close(1+js['r'],js['t'])
 ok(True,'Fresnel: zehn unabhängige Sollbedingungen, Python-Parität, Energieerhaltung und tangentiale E-Kontinuität')
 cases=[]
 for f in (2,9.46,12):
  for n in (1,1.5,4):
   for mat in ('diel','metal'):
    for xrel in (-4,-.3,0,.2,4):
     for t in (0,.125,.25,.6,1):cases.append([f,n,mat,xrel,t])
 result=page.evaluate('cs=>cs.map(([f,n,material,x,t])=>{let p={f,n,material};return EW08.interfaceField(p,x*EW08.lam(p),t)})',cases)
 for c,r in zip(cases,result):
  f,n,mat,x,t=c;p=m.Params(f=f,n=n,material=mat);ref=m.interface(p,x*p.lam,t)
  for k,v in ref.items():
   assert (r[k] is None if math.isnan(float(v)) else close(float(v),r[k]))
 ok(True,f'Grenzfläche: {len(cases)} Python-HTML-Vergleiche aller vier Felder')
 cases=[[f,d,t] for f in (2,9.46,12) for d in (0,.25,.5,.75,1,1.25,4) for t in (0,.125,.25,.6,1)]
 result=page.evaluate('cs=>cs.map(([f,d,t])=>EW08.standing({f},d*EW08.lam({f}),t))',cases)
 for (f,d,t),r in zip(cases,result):
  py=m.Params(f=f);ref=m.standing(py,d*py.lam,t);assert eq(ref,r);assert close(r[1],math.sin(2*math.pi*d)**2);assert close(r[0],-2*math.sin(2*math.pi*d)*math.sin(2*math.pi*t))
 ok(True,f'Stehwelle: {len(cases)} Python-HTML-Paare und analytische Knoten/Maxima')
 cases=[[n,a,A] for n in (1,1.3,1.5,2,3,4) for a in range(0,71,5) for A in range(20,66,5)]
 result=page.evaluate('cs=>cs.map(c=>EW08.prism(...c))',cases)
 tir=0
 for (n,a,A),r in zip(cases,result):
  q=m.prism_geometry(n,a,A);assert r['tir']==q['tir'];tir+=r['tir']
  for k in ('entry','exit','inc','inside','normal','outdir','end'):assert eq(q[k],r[k])
  for k in ('alpha1','beta1','alpha2','signed_i2'):assert close(q[k],r[k])
  assert close(math.sin(a*math.pi/180),n*math.sin(r['beta1']*math.pi/180))
  if r['tir']:assert n*math.sin(r['alpha2']*math.pi/180)>1-1e-12
  else:assert close(n*math.sin(r['alpha2']*math.pi/180),math.sin(r['beta2']*math.pi/180))
 ok(True,f'Prisma: {len(cases)} Vergleiche, davon {tir} Totalreflexionen, Geometrie und Snellius an beiden Flächen')
 shot('EW08_HTML_Grenzflaeche_1366x768.png')
 num('n',2);ok(close(state()['p']['n'],2) and '11,11 %' in page.locator('#readout').inner_text(),'Direkte Brechzahl, synchronisierter Regler und Energieanzeige')
 page.locator('#slider-f').fill('8');ok(close(state()['p']['f'],8) and page.locator('#value-f').input_value()=='8','Frequenz-Regler synchron')
 num('f','NaN');ok(state()['p']['f']==8 and 'Ungültiger' in page.locator('#status').inner_text(),'Ungültige Eingabe')
 page.locator('#play').click();page.wait_for_timeout(180);ok(state()['running'] and state()['phase']>0,'Start und zeitlicher Verlauf')
 page.locator('#play').click();ph=state()['phase'];page.wait_for_timeout(120);ok(not state()['running'] and close(ph,state()['phase']),'Pause')
 page.locator('#phase').fill('0.25');ok(close(state()['phase'],.25),'Phase direkt')
 num('tempo',.5);ok(close(state()['phase'],.25) and state()['p']['tempo']==.5,'Tempo ohne Phasenverlust')
 page.locator('#rewind').click();ok(state()['phase']==0,'Anfang')
 page.locator('input[value=metal]').check();ok(state()['p']['material']=='metal' and not page.locator('#row-n').is_visible() and '100 %' in page.locator('#readout').inner_text(),'Metall: ideales Modell, kein n-Regler')
 page.locator('#phase').fill('0.25');shot('EW08_HTML_Metall_1366x768.png')
 mode('standing');ok(page.locator('#row-detector').is_visible() and state()['phase']==0,'Moduswechsel Stehwelle')
 num('f',9.46);p=m.Params();num('detector',p.lam/4);page.locator('#markA').click();num('detector',3*p.lam/4);page.locator('#markB').click();ok(all(x is not None for x in state()['marks']) and 'benachbarte Maxima' in page.locator('#note').inner_text(),'Virtuelle Messung benachbarter Maxima')
 page.locator('#phase').fill('0.25');shot('EW08_HTML_Stehwelle_1366x768.png')
 box=page.locator('#plot').bounding_box();page.mouse.click(box['x']+box['width']*.50,box['y']+box['height']*.2);ok(abs(state()['p']['detector']-p.limit*.5)<.2*p.limit,'Detektor durch Diagrammklick')
 page.locator('#clear').click();ok(state()['marks']==[None,None],'Messung löschen')
 num('f',2);num('detector',59);page.locator('#markA').click();num('f',12);ok(state()['marks']==[None,None] and close(state()['p']['detector'],4*m.Params(f=12).lam),'Frequenzänderung begrenzt Detektor und löscht Messung')
 mode('prism');ok(page.locator('#phase').is_disabled() and page.locator('#play').is_disabled() and page.locator('#rewind').is_disabled(),'Statisches Strahlenmodell: Animation deaktiviert')
 num('n',1.5);num('alpha',30);num('apex',40);shot('EW08_HTML_Prisma_1366x768.png');ok('β' in page.locator('#readout').inner_text(),'Brechung bei beiden Grenzflächen')
 num('n',4);num('alpha',0);num('apex',65);ok('Totalreflexion' in page.locator('#readout').inner_text(),'Totalreflexion durch unabhängige Regler');shot('EW08_HTML_Totalreflexion_1366x768.png')
 page.locator('#reset').click();ok(state()['p']==m.Params().__dict__ and state()['marks']==[None,None] and state()['phase']==0,'Vollständiges Zurücksetzen')
 for w,h in ((1024,768),(1920,1080)):
  page.set_viewport_size({'width':w,'height':h})
  for md in ('wave','standing','prism'):
   mode(md);page.wait_for_timeout(60);shot(f'EW08_HTML_{md}_{w}x{h}.png')
   ok(page.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight+2'),f'{md}: keine Scrollgrenzen {w}×{h}')
 ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True);p2=ctx2.new_page();p2.goto((base/'simulation.html').as_uri());p2.wait_for_timeout(150);p2.screenshot(path=str(base/'tests/EW08_HTML_DPR2.png'));ok(p2.evaluate('devicePixelRatio===2 && document.querySelectorAll("svg polyline").length===4'),'DPR 2, SVG-Darstellung')
 ok(not errors,'Keine JavaScript-Laufzeitfehler: '+str(errors))
 ok(all(x.startswith('file:') for x in requests),'Offline: keine externen Ressourcenabrufe')
 browser.close()
print(f'FINAL {checks}/{checks} bestanden')
