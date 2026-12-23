#!/usr/bin/env python3
"""Actual offline Chromium, exact approved Python parity and independent Decimal reference."""
import pathlib,sys,importlib.util,os,math,json,time,hashlib
from decimal import Decimal as D, localcontext
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent
html=here.parent/'simulation.html'
expected_sha="7a6f875eec50d479b1bb536d463ab5b4c674dddb3f2b5f44733d659cd644fd86"
candidates=[here.parent/'halbleiter_pn_uebergang.py',here.parent/'01_Halbleiter_pn_Uebergang.py',here.parents[1]/'01'/'01_Halbleiter_pn_Uebergang.py']
if os.environ.get('EW01_PYTHON_REFERENCE'):candidates.insert(0,pathlib.Path(os.environ['EW01_PYTHON_REFERENCE']))
source=next(x for x in candidates if x.is_file() and hashlib.sha256(x.read_bytes()).hexdigest()==expected_sha)
spec=importlib.util.spec_from_file_location('ew01_approved',source);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
checks=[]; errors=[];external=[];details={};shots=[]
def check(name,condition,detail=None):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
    print("OK" if condition else "FAIL",name,detail if detail is not None else "",flush=True)
def same(a,b,abs_tol=1e-12,rtol=1e-10):return math.isclose(a,b,abs_tol=abs_tol,rel_tol=rtol)
def enter(page,k,val):
    f=page.locator('#'+k+'-field');f.fill(str(val));f.press('Enter');page.wait_for_timeout(30)
def state(page):return page.evaluate('EW01.readState()')
def choose(page,mode):page.select_option('#mode',mode);page.wait_for_timeout(50)
def shot(page,name):
    page.wait_for_timeout(150);page.screenshot(path=str(here/name),full_page=True);shots.append(name)
def layout(page,name):
    z=page.evaluate("""() => {
      const bad=[];const sw=document.documentElement.scrollWidth,sh=document.documentElement.scrollHeight;
      const vw=innerWidth,vh=innerHeight;
      for(const e of document.querySelectorAll('input,button,select,.panel,h2,.hint,.read,.info')){if(!e.getClientRects().length)continue;let r=e.getBoundingClientRect();if(r.x<-2||r.right>vw+2||r.y<-2||r.bottom>vh+2)bad.push([e.id||e.tagName,r.x,r.y,r.right,r.bottom]);}
      const svgs=[];
      for(const s of document.querySelectorAll('svg.graphic')){if(!s.getClientRects().length)continue;let box=s.getBoundingClientRect();svgs.push([s.id,box.width,box.height]);if(box.width<120||box.height<90)bad.push(['small '+s.id,box.width,box.height]);
      for(const t of s.querySelectorAll('text')){let b=t.getBoundingClientRect();if(b.left<box.left-2||b.right>box.right+2||b.top<box.top-2||b.bottom>box.bottom+2)bad.push([s.id,t.textContent,Math.round(b.left-box.left),Math.round(b.right-box.right),Math.round(b.top-box.top),Math.round(b.bottom-box.bottom)]);}}
      return {sw,sh,vw,vh,bad,svgs}
    }""")
    check(name+' vollständiges Fenster und SVG-Labels',z['sw']<=z['vw']+2 and z['sh']<=z['vh']+2 and not z['bad'],z)
def run_reference(page):
    combos=[dict(temp=T,doping=N,voltage=U,resistance=R,mode=m.MODES[3]) for T in (250,275,300,325,350) for N in (.1,.3,1,3,10) for U in (-5,-3,-1,-.01,0,.01,.25,1,3,5) for R in (100,1000,10000)]
    js=page.evaluate('(rows)=>rows.map(p=>EW01.model(p))',combos)
    maxima={k:0. for k in ('ud','i','KVL','ni','vbi','W','E','DecimalUd','DecimalI')};ok=True;valid_count=0
    with localcontext() as c:
        c.prec=50
        e=D('1.602176634e-19');kb=D('1.380649e-23');eps=D('11.7')*D('8.8541878128e-12')
        for q,j in zip(combos,js):
            py=m.Params(q['temp'],q['doping'],q['voltage'],q['mode'],resistance=q['resistance']);u,i=py.operating
            for key,act,ref,scale in [('ud',j['ud'],u,1),('i',j['i'],i,1e-12),('ni',j['ni'],py.ni,1),('vbi',j['vbi'],py.vbi,1)]:
                maxima[key]=max(maxima[key],abs(act-ref)/max(scale,abs(ref)))
            maxima['KVL']=max(maxima['KVL'],abs(j['ud']+q['resistance']*j['i']-q['voltage']))
            if j['valid']!=py.depletion_valid:ok=False
            if py.depletion_valid:
                valid_count+=1;maxima['W']=max(maxima['W'],abs(j['width']/py.width-1));maxima['E']=max(maxima['E'],abs(j['peakField']/py.peak_field-1))
            elif j['width'] is not None or j['barrier'] is not None:ok=False
            t=D(q['temp']);n=D(str(q['doping']));vt=kb*t/e;u0=D(str(q['voltage']));R=D(str(q['resistance']))
            ni=D('1e10')*((t/D(300)).ln()*D('1.5')-D('1.12')/(2*kb/e)*(1/t-1/D(300))).exp();Is=D('1e-10')*(ni/D('1e10'))**2/n
            lo=min(D(0),u0);hi=max(D(0),u0)
            for _ in range(175):
                md=(lo+hi)/2;ii=Is*((md/(D('1.5')*vt)).exp()-1)
                if md+R*ii<u0:lo=md
                else:hi=md
            ud=(lo+hi)/2;ii=Is*((ud/(D('1.5')*vt)).exp()-1)
            maxima['DecimalUd']=max(maxima['DecimalUd'],abs(j['ud']-float(ud))/max(1.,abs(float(ud))))
            maxima['DecimalI']=max(maxima['DecimalI'],abs(j['i']-float(ii))/max(1e-12,abs(float(ii))))
    check('750 Python-/unabhängige Decimal-Diodenlastfälle',ok and all(v<1e-8 for v in maxima.values()),dict(cases=len(combos),valid=valid_count,max=maxima))
    # 125 low-bias potential/field profile cases, 7 points per case plus center
    rows=[dict(temp=T,doping=N,voltage=U) for T in (250,275,300,325,350) for N in (.1,.3,1,3,10) for U in (-1,-.5,0,.1,.25)]
    actual=page.evaluate("""rows=>rows.map(q=>{let p=EW01.model(q),x=[-.8,-.5,-.25,0,.25,.5,.8].map(v=>v*p.width);return {x,r:x.map(v=>EW01.profiles(p,v)),pot:x.map(v=>EW01.potential(p,v))}})""",rows)
    ok=True
    for q,a in zip(rows,actual):
        py=m.Params(q['temp'],q['doping'],q['voltage']);x=np.array(a['x']);rho,E=py.profiles(x);pot=py.potential_energy(x)
        # At exact ideal discontinuities use each model's own W to define x;
        # floating representation can choose either side. Compare smooth E and
        # potential at all points, rho on either side away from discontinuity.
        ok&=np.allclose(E,np.array(a['r'])[:,1],rtol=1e-9,atol=1e-7) and np.allclose(pot,a['pot'],rtol=1e-9,atol=1e-11) and np.allclose(rho[[0,2,4,6]],np.array(a['r'])[[0,2,4,6],0],rtol=1e-10,atol=1e-10)
    check('125 RLZ-Fälle mit je sieben E-/Potenzial- und mehreren ρ-Vergleichen',bool(ok),len(rows))
    rectrows=[dict(temp=T,doping=N,resistance=R,amplitude=A) for T in (250,300,350) for N in (.1,1,10) for R in (100,1000,10000) for A in (0,1,3,5)]
    times=[0,.125,.25,.375,.5,.625,.75,.875,1,1.25,1.5,1.75,2]
    arr=page.evaluate('(arg)=>arg.rows.map(q=>{let p=EW01.model(q);return arg.times.map(t=>EW01.rectifier(p,t))})',dict(rows=rectrows,times=times))
    maxdiff=0.;ok=True
    for q,z in zip(rectrows,arr):
        py=m.Params(q['temp'],q['doping'],mode=m.MODES[4],resistance=q['resistance'],amplitude=q['amplitude'])
        for t,actual in zip(times,z):
            ref=py.rectifier(t);ok&=all(same(a,b,abs_tol=2e-12,rtol=1e-9) for a,b in zip(actual,ref));ok&=same(actual[0],actual[1]+actual[3],abs_tol=1e-10)
            maxdiff=max(maxdiff,max(abs(x-y) for x,y in zip(actual,ref)))
    check('108 Gleichrichterparameterfälle × 13 Zeitpunkte, Python-Parität',bool(ok),dict(cases=len(rectrows)*len(times),max=maxdiff))
    # exact qualitative guard
    check('Starke Vorwärtspolarisation verweigert Profile und Potential',page.evaluate("""()=>{let p=EW01.model({voltage:5});let n=0;for(let f of [EW01.profiles,EW01.potential])try{f(p,0)}catch(e){n++}return n===2&&p.width===null&&!p.valid}"""))
    # material-mode parity through full grid
    mats=[dict(temp=T,doping=N,mode=mode) for T in (250,300,350) for N in (.1,1,10) for mode in m.MODES[:3]]
    data=page.evaluate('(rows)=>rows.map(r=>{let p=EW01.model(r);return [p.carriers,EW01.symbolCounts(p)]})',mats)
    check('27 Materialmodi incl. Symbolzahl unverändert',all(np.allclose(z[0],m.Params(q['temp'],q['doping'],mode=q['mode']).carriers(),rtol=1e-10) and z[1]==list(m.number_counts(m.Params(q['temp'],q['doping'],mode=q['mode']))) for q,z in zip(mats,data)))
with sync_playwright() as pw:
    executable=pathlib.Path(os.environ.get('CHROMIUM_PATH','release-tools/chromium')).resolve()
    options={'executable_path':str(executable)} if executable.is_file() else {}
    browser=pw.chromium.launch(**options,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
    ctx=browser.new_context(viewport={"width":1366,"height":768},device_scale_factor=1,offline=True)
    page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None)
    page.goto(html.resolve().as_uri());page.wait_for_timeout(200)
    check('Datei offline geöffnet, Startansicht PN',state(page)['mode']==m.MODES[3] and page.locator('#main-title').inner_text()=='Diodenkennlinie mit Arbeitspunkt' and page.locator('#reverse-panel').is_visible())
    check('Startwerte, Ur 0 und I 0',state(page)['voltage']==0 and '0 A' in page.locator('#readout').inner_text())
    layout(page,'PN 1366×768');shot(page,'EW01_HTML_PN_1366x768.png')
    run_reference(page)
    fixed=page.locator('#left-svg polygon[data-site]').evaluate_all('(es)=>es.map(e=>e.dataset.site)');check('18 ortsfeste Ionen als Gitterpositionen',len(fixed)==18)
    page.click('#sperren');check('Sperrpreset −3 V und negativer Sperrstrom',state(page)['voltage']==-3 and float(page.locator('#main-svg').get_attribute('data-current'))<0)
    check('Kleiner Lastspannungsabfall nicht null', '10' in page.locator('#readout').inner_text())
    check('Ionen bei Sperrspannung fix',fixed==page.locator('#left-svg polygon[data-site]').evaluate_all('(es)=>es.map(e=>e.dataset.site)'))
    layout(page,'Sperren 1366×768');shot(page,'EW01_HTML_Sperren_1366x768.png')
    page.click('#leiten');check('Leitpreset +3V, 2,342mA',state(page)['voltage']==3 and abs(float(page.locator('#main-svg').get_attribute('data-current'))-.002342)<2e-6)
    check('Hohe Vorwärtsspannung RLZ/Barriere qualitativ',page.locator('#left-svg').get_attribute('data-qualitative')=='true' and page.locator('#right-svg').get_attribute('data-qualitative')=='true' and 'RLZ nur qualitativ' in page.locator('#readout').inner_text())
    check('Ionen bei Durchlassspannung fix',fixed==page.locator('#left-svg polygon[data-site]').evaluate_all('(es)=>es.map(e=>e.dataset.site)'))
    layout(page,'Durchlass 1366×768');shot(page,'EW01_HTML_Durchlass_1366x768.png')
    enter(page,'voltage','0,25');check('Kleine Vorwärtsspannung gültige RLZ',state(page)['voltage']==.25 and page.locator('#left-svg').get_attribute('data-qualitative')=='false')
    page.check('#profiles');check('Feldprofile optional erhalten',page.locator('#left-title').inner_text()=='Raumladungsdichte' and page.locator('#right-title').inner_text()=='Elektrisches Feld')
    shot(page,'EW01_HTML_Profile_1366x768.png')
    page.click('#leiten');check('Quantitative Profile verweigert bei hoher Vorwärtsspannung','nicht quantitativ berechnet' in page.locator('#left-svg').text_content())
    page.uncheck('#profiles');check('Zurück zur Barrierendarstellung','Potenzialbarriere' in page.locator('#right-title').inner_text())
    enter(page,'voltage','−0,5');check('Dezimalkomma und Minus synchron',state(page)['voltage']==-.5 and float(page.locator('#voltage-range').input_value())==-.5)
    enter(page,'voltage','6');check('Ungültige Eingabe außerhalb Bereich verworfen',state(page)['voltage']==-.5 and 'Ungültige' in page.locator('#status').inner_text())
    enter(page,'voltage','NaN');check('Ungültige Zahl verworfen',state(page)['voltage']==-.5)
    page.locator('#voltage-range').fill('0.1');check('Quellspannungsregler synchron',state(page)['voltage']==.1 and page.locator('#voltage-field').input_value()=='0,1')
    enter(page,'resistance','2200');check('Lastwert direkt und Log-Regler synchron',state(page)['resistance']==2200 and abs(10**float(page.locator('#resistance-range').input_value())-2200)<1e-7)
    page.locator('#resistance-range').fill('3');check('Log-Lastregler synchron',state(page)['resistance']==1000)
    page.click('#leiten');i1=float(page.locator('#main-svg').get_attribute('data-current'));enter(page,'resistance','100');check('Last kleiner, Strom größer',float(page.locator('#main-svg').get_attribute('data-current'))>i1)
    enter(page,'temp','250');enter(page,'doping','10');page.click('#sperren');check('Kalter Sperrstrom fA-Skala',page.locator('#reverse-svg').get_attribute('data-unit')=='fA')
    layout(page,'Kalter Sperrstrom');shot(page,'EW01_HTML_Sperr_fA.png')
    page.click('#reset');choose(page,m.MODES[0]);check('Eigenleitung mit passenden Reglern',page.locator('#doping-range').is_disabled() and not page.locator('#voltage-row').is_visible() and '1·10' in page.locator('#readout').inner_text())
    layout(page,'Eigenleitung 1366×768');shot(page,'EW01_HTML_Eigenleitung_1366x768.png')
    enter(page,'temp','350');check('Temperaturzahl synchron',state(page)['temp']==350)
    enter(page,'temp','0');check('Temperatur außerhalb Bereich verworfen',state(page)['temp']==350)
    page.locator('#temp-range').fill('300');check('Temperaturregler 300K',state(page)['temp']==300)
    choose(page,m.MODES[1]);check('n-Modus aktiv, Donatorniveau',not page.locator('#doping-range').is_disabled() and 'Donatorniveau' in page.locator('#left-svg').text_content())
    enter(page,'doping','2,5');check('Dotierung direkt mit logarithmischem Slider',state(page)['doping']==2.5 and abs(10**float(page.locator('#doping-range').input_value())-2.5)<1e-8)
    page.locator('#doping-range').fill('0');check('Dotierung Slider 1',state(page)['doping']==1)
    coords=page.locator('#main-svg polygon[fill="#ffffff"]').evaluate_all('(es)=>es.map(e=>e.getAttribute("points"))')
    page.click('#play');page.wait_for_timeout(300);page.click('#play');check('Animation läuft und Pausenstatus',state(page)['phase']>0 and not state(page)['running'])
    check('Dotierionen bei Animation unverändert',coords==page.locator('#main-svg polygon[fill="#ffffff"]').evaluate_all('(es)=>es.map(e=>e.getAttribute("points"))'))
    phase=state(page)['phase'];page.wait_for_timeout(200);check('Pause hält Zeit fest',phase==state(page)['phase'])
    enter(page,'tempo','1,5');check('Tempo direkt synchron',state(page)['tempo']==1.5)
    page.locator('#tempo-range').fill('1');check('Tempo Slider 1',state(page)['tempo']==1)
    layout(page,'n-Dotierung 1366×768');shot(page,'EW01_HTML_n_1366x768.png')
    choose(page,m.MODES[2]);check('p-Modus Akzeptorniveau','Akzeptorniveau' in page.locator('#left-svg').text_content());layout(page,'p-Dotierung 1366×768');shot(page,'EW01_HTML_p_1366x768.png')
    choose(page,m.MODES[4]);check('Kein altes Diagramm in Momentanwerten',not page.locator('#right-svg').is_visible() and page.locator('#moment-values').is_visible());check('Gleichrichter gesonderte Bedienung',page.locator('#progress-row').is_visible() and not page.locator('#voltage-row').is_visible() and page.locator('#main-svg').get_attribute('data-samples')=='1')
    enter(page,'amplitude','3,5');check('Amplitude synchron',state(page)['amplitude']==3.5)
    enter(page,'progress','25');check('Positive Halbwelle progressiv',state(page)['progress']==25 and int(page.locator('#main-svg').get_attribute('data-samples'))==51)
    layout(page,'Gleichrichter positiv 1366×768');shot(page,'EW01_HTML_AC_Positiv_1366x768.png')
    enter(page,'progress','75');check('Negative Halbwelle progressiv',state(page)['progress']==75 and int(page.locator('#main-svg').get_attribute('data-samples'))==151 and '10' in page.locator('#moment-values').inner_text())
    shot(page,'EW01_HTML_AC_Negativ_1366x768.png')
    page.click('#play');page.wait_for_timeout(400);page.click('#play');check('Gleichrichter läuft und pausiert',state(page)['progress']>75 and not state(page)['running'])
    page.click('#rewind');check('Anfang setzt Verlauf zurück',state(page)['progress']==0 and page.locator('#main-svg').get_attribute('data-samples')=='1')
    enter(page,'progress','199');page.click('#play');page.wait_for_timeout(350);check('Stopp am Ende',state(page)['progress']==200 and not state(page)['running'])
    enter(page,'amplitude','0');check('Nullamplitude zeigt Nullstrom','0 A' in page.locator('#readout').inner_text())
    enter(page,'amplitude','3');enter(page,'progress','175');shot(page,'EW01_HTML_AC_1366x768.png')
    for w,h in [(1024,768),(1920,1080)]:
        page.set_viewport_size({"width":w,"height":h});page.wait_for_timeout(100)
        layout(page,f'AC {w}×{h}');shot(page,f'EW01_HTML_AC_{w}x{h}.png')
        for mode,tag in [(m.MODES[0],'Eigenleitung'),(m.MODES[1],'n'),(m.MODES[2],'p'),(m.MODES[3],'PN')]:
            choose(page,mode);layout(page,f'{tag} {w}×{h}');shot(page,f'EW01_HTML_{tag}_{w}x{h}.png')
        page.click('#leiten');layout(page,f'Durchlass {w}×{h}');shot(page,f'EW01_HTML_Durchlass_{w}x{h}.png')
        page.click('#sperren');layout(page,f'Sperren {w}×{h}');shot(page,f'EW01_HTML_Sperren_{w}x{h}.png')
        choose(page,m.MODES[4]);enter(page,'progress','175')
    page.click('#reset');check('Vollständiger Startwerte-Reset',all(state(page)[k]==v for k,v in m.DEFAULT.__dict__.items() if k in ['temp','doping','voltage','mode','resistance','amplitude']) and state(page)['tempo']==1 and state(page)['progress']==0 and not state(page)['running'] and not state(page)['profiles'])
    check('Keine externen Ressourcen im Offline-Browser',not external,external);check('Keine Browserfehler',not errors,errors)
    ctx.close()
    ctx2=browser.new_context(viewport={'width':1366,'height':768},device_scale_factor=2,offline=True)
    p2=ctx2.new_page();p2.on('pageerror',lambda e:errors.append(str(e)));p2.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p2.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None);p2.goto(html.resolve().as_uri());p2.wait_for_timeout(200);check('DPR=2',p2.evaluate('devicePixelRatio')==2);layout(p2,'DPR 2 PN');shot(p2,'EW01_HTML_PN_DPR2.png');p2.click('#leiten');layout(p2,'DPR 2 Durchlass');shot(p2,'EW01_HTML_Durchlass_DPR2.png');choose(p2,m.MODES[4]);enter(p2,'progress','175');layout(p2,'DPR 2 AC');shot(p2,'EW01_HTML_AC_DPR2.png');check('Auch DPR2 ohne Browserfehler und Netzwerkanfragen',not errors and not external,{'errors':errors,'external':external});ctx2.close();browser.close()
result={'total':len(checks),'passed':sum(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'errors':errors,'external':external}
(here/'html-tests.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('RESULT',result['passed'],'/',result['total'],'screenshots',len(shots),flush=True)
assert all(x['passed'] for x in checks)
