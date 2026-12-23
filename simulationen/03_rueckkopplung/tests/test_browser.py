"""Actual offline Chromium, model parity, independent SI DOP853."""
import os,sys,importlib.util,math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
src=base.parent/'03'/'03_Rueckkopplung.py'
if not src.exists():src=base/'rueckkopplung.py'
spec=importlib.util.spec_from_file_location('ew03',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=0
def ok(c,label):
 global checks
 assert c,label
 checks+=1;print('OK',label,flush=True)
with sync_playwright() as pw:
 kw={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**kw);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True)
 page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 page.goto((base/'simulation.html').as_uri());page.wait_for_timeout(200)
 state=lambda:page.evaluate('EW03.state()')
 ok(state()['p']==m.Params().__dict__ and state()['t']==0,'Offline-Einstieg und Startwerte')
 worst=np.zeros(3);balance=0.;par=0.;case=0
 for L,C,R,gain in ((20,.5,20,2.5),(10,1,35,3),(100,.1,5,1.5),(35,.75,25,.5)):
  for polarity in (-1,0,1):
   p=m.Params(L=L,C=C,R=R,gain=gain,polarity=polarity)
   a=np.array(page.evaluate('p=>EW03.solution(p)',p.__dict__));py=m.solution(p);par=max(par,float(np.max(np.abs(a-py))));assert np.allclose(a,py,atol=2e-12,rtol=2e-12)
   Lsi=L*1e-3;Csi=C*1e-6;z=math.sqrt(Lsi/Csi);tt=np.arange(len(a))/m.NS*p.period
   def f(t,y):
    U,I,Wr,Wi,Wo=y;uL=U-R*I;e=.5*Csi*U**2+.5*Lsi*I**2;g=max(0.,min(polarity*uL,polarity*U));feed=2*R*gain*g/(z*z*(1+e/(.5*Csi*m.U_SAT**2)));pf=U*feed
    return [(feed-I)/Csi,uL/Lsi,R*I**2,max(pf,0),max(-pf,0)]
   sol=solve_ivp(f,[0,tt[-1]],[m.U_SEED,0,0,0,0],method='DOP853',rtol=1e-10,atol=[1e-12,1e-14,1e-16,1e-16,1e-16],t_eval=tt,max_step=p.period/90);assert sol.success
   r=sol.y.T;expected=np.column_stack([r[:,0],r[:,1]*z,r[:,2:]/Csi]);d=np.max(np.abs(a-expected),axis=0);worst=np.maximum(worst,[d[0],d[1]/z*1000,max(d[2:])*C])
   js=page.evaluate('([p,a])=>a.map(y=>EW03.signals(p,y))',[p.__dict__,a[::64].tolist()]);ref=m.signals(p,a[::64]);assert all(np.allclose([q[k] for q in js],v,atol=2e-12,rtol=2e-12) for k,v in ref.items())
   en=.5*C*(a[:,0]**2+a[:,1]**2);balance=max(balance,float(np.max(np.abs(en-en[0]-C*a[:,3]+C*a[:,4]+C*a[:,2]))));case+=1
 ok(True,f'{case} Python-HTML-RK4-Fälle, {case*len(a)} Zeitpunkte, maximale Abweichung {par:.4g}; {case*len(js)} Signalausgaben')
 ok(worst[0]<.002 and worst[1]<.02 and worst[2]<.002 and balance<.0001,f'SI-DOP853: ΔU {worst[0]:.4g} V, ΔI {worst[1]:.4g} mA, ΔW {worst[2]:.4g} µJ; Bilanzrest {balance:.4g} µJ')
 p=m.Params().__dict__;ok(page.evaluate('p=>EW03.rhs(p,[0,0,0,0,0]).every(x=>x===0)',p),'Nullzustand ohne periodische Fremdkraft')
 ok(page.evaluate('p=>EW03.feedback(p,1,0)[1]>0 && EW03.feedback(p,-1,0)[1]===0 && EW03.feedback({...p,polarity:-1},-1,0)[1]>0 && EW03.feedback(p,0,1)[1]===0',p),'Rückkopplung phasenrichtig; Gegenpolung und Nullimpuls')
 fin=page.evaluate('p=>[-1,0,1].map(polarity=>{let q={...p,polarity};return EW03.signals(q,EW03.solution(q).at(-1))})',p)
 e0=.5*p['C']*.08**2;ok(fin[0]['e']<e0*.001 and fin[0]['win']==0 and fin[0]['wout']>0 and fin[1]['e']<e0*.01 and fin[2]['e']>20*e0 and fin[2]['wout']==0,'Gegenkopplung absorbiert, ohne Kopplung gedämpft, Mitkopplung verstärkt')
 shot=lambda name:page.screenshot(path=str(base/'tests'/name),full_page=True)
 def num(k,v):
  el=page.locator('#value-'+k);el.fill(str(v).replace('.',','));el.press('Enter');page.wait_for_timeout(40)
 def scrub(v):page.locator('#phase').fill(str(v));page.wait_for_timeout(50)
 shot('EW03_HTML_Start_1366x768.png')
 page.locator('#play').click();page.wait_for_timeout(200);ok(state()['running'] and state()['t']>0,'Start und progressiver Kurvenaufbau')
 page.locator('#play').click();t=state()['t'];page.wait_for_timeout(120);ok(not state()['running'] and state()['t']==t,'Pause')
 scrub(12);ok(state()['t']==12 and state()['q']['win']>0,'Zeitschieber und Arbeitsbilanz');shot('EW03_HTML_Mitkopplung_1366x768.png')
 page.locator('#zoom').check();ok(state()['zoom'] and state()['t']==12,'Phasenansicht bei gleicher Zeit');shot('EW03_HTML_Phase_1366x768.png')
 page.locator('input[value=tap]').check();ok(state()['p']['mode']=='tap' and state()['t']==12 and 'Dreipunkt' in page.locator('#cTitle').inner_text(),'Dreipunktschaltung bei gleicher Zeit');shot('EW03_HTML_Dreipunkt_1366x768.png')
 num('tempo',.5);ok(state()['p']['tempo']==.5 and state()['t']==12,'Tempo ohne Phasenverlust')
 page.locator('#zoom').uncheck();page.locator('input[name=polarity][value="-1"]').check();ok(state()['p']['polarity']==-1 and state()['t']==0,'Gegenkopplung, Zeitneustart');scrub(16);shot('EW03_HTML_Gegenkopplung_1366x768.png')
 page.locator('input[name=polarity][value="0"]').check();scrub(16);ok(state()['q']['ifb']==0,'Ohne Rückkopplung');shot('EW03_HTML_OhneRueckkopplung_1366x768.png')
 for k,v in [('L',55),('C',.75),('R',30),('gain',1.8)]:
  num(k,v);ok(abs(state()['p'][k]-v)<1e-12 and abs(float(page.locator('#slider-'+k).input_value())-v)<1e-12 and state()['t']==0,'Direkteingabe und synchroner Regler '+k)
 for k,v in [('L',40),('C',.2),('R',10),('gain',3),('tempo',2)]:
  page.locator('#slider-'+k).fill(str(v));ok(abs(state()['p'][k]-v)<1e-12,'Regler '+k)
 num('L','NaN');ok(state()['p']['L']==40 and 'Ungültiger' in page.locator('#status').inner_text(),'Ungültige Eingabe')
 scrub(15.953125);page.locator('#play').click();page.wait_for_timeout(200);ok(state()['t']==16 and not state()['running'],'Automatischer Endstopp')
 page.locator('#play').click();page.wait_for_timeout(150);ok(state()['t']<1 and state()['running'],'Neustart am Ende')
 page.locator('#rewind').click();ok(state()['t']==0 and not state()['running'],'Anfang')
 page.locator('#reset').click();ok(state()['p']==m.Params().__dict__ and state()['t']==0 and not state()['zoom'],'Vollständige Rücksetzung')
 for w,h in ((1024,768),(1920,1080)):
  page.set_viewport_size({'width':w,'height':h});scrub(10)
  shot(f'EW03_HTML_{w}x{h}.png')
  ok(page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'),f'Layout {w}×{h} ohne Scrollbedarf')
  page.locator('input[value=tap]').check();shot(f'EW03_HTML_Dreipunkt_{w}x{h}.png');page.locator('input[value=meissner]').check()
 ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True);p2=ctx2.new_page();p2.goto((base/'simulation.html').as_uri());p2.wait_for_timeout(200);p2.screenshot(path=str(base/'tests/EW03_HTML_DPR2.png'));ok(p2.evaluate('devicePixelRatio===2 && document.querySelectorAll("svg polyline").length>8'),'DPR 2')
 ok(not errors,'Keine JS-Fehler '+str(errors));ok(all(r.startswith('file:') for r in requests),'Offline: keine externen Ressourcenabrufe');browser.close()
print(f'FINAL {checks}/{checks} bestanden')
