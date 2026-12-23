#!/usr/bin/env python3
"""Offline Chromium tests and exhaustive independent/Python phase parity."""
import argparse,importlib.util,sys,math,json,os,itertools
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument("--html",type=Path,default=here.parent/"simulation.html")
ap.add_argument("--python",type=Path,default=next((x for x in (here.parent/"vom_schwingkreis_zum_dipol.py",here.parent.parent/"04"/"04_Vom_Schwingkreis_zum_Dipol.py",here.parent/"04_Vom_Schwingkreis_zum_Dipol.py") if x.exists()),here.parent/"vom_schwingkreis_zum_dipol.py"))
ap.add_argument("--output",type=Path,default=here);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location("approved_ew04",args.python);py=importlib.util.module_from_spec(spec);sys.modules[spec.name]=py;spec.loader.exec_module(py)
checks=[]
def check(s,c):
    if not c:raise AssertionError(s)
    checks.append(s);print("OK",s,flush=True)
def near(a,b,tol=1e-8):return abs(a-b)<=tol
with sync_playwright() as pw:
    launch={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"]}
    if os.environ.get("CHROMIUM_EXECUTABLE"):launch["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=pw.chromium.launch(**launch);errors=[];remote=[]
    def newpage(w,h,dpr=1):
        ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,locale="de-DE",offline=True)
        page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda req:remote.append(req.url) if req.url.startswith(("http:","https:")) else None)
        page.goto(args.html.resolve().as_uri(),wait_until="load");page.wait_for_function("window.ew04!==undefined");page.wait_for_timeout(100)
        return ctx,page
    context,page=newpage(1366,768)
    def state(pg=page):return pg.evaluate("ew04.snapshot()")
    def field(name,v,pg=page):pg.locator("#"+name+"-field").fill(v);pg.locator("#"+name+"-field").press("Enter");pg.wait_for_timeout(35)
    def click(name,pg=page):pg.locator("#"+name).click();pg.wait_for_timeout(35)
    def choose(n,pg=page):pg.locator("#stage").select_option(str(n));pg.wait_for_timeout(35)
    def scrub(t,pg=page):
        # Actual range input events, analog to moving the slider to exact phase.
        pg.locator("#phase").evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",t);pg.wait_for_timeout(35)
    def shot(name,pg=page,full=False):pg.screenshot(path=str(args.output/name),full_page=full,animations="disabled")
    def fit(w,h,dpr,pg=page,scroll=False):
        r=pg.evaluate("""()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,dpr:devicePixelRatio,
        c:[...document.querySelectorAll('button,input,select')].filter(x=>x.getClientRects().length).map(x=>{let b=x.getBoundingClientRect();return [x.id,b.left,b.right,b.top,b.bottom]}),
        s:[...document.querySelectorAll('svg')].map(x=>[x.id,x.clientWidth,x.clientHeight]),footer:document.querySelector('footer').getBoundingClientRect().bottom,
        panels:[...document.querySelectorAll(".panel p,.panel output,.panel h2")].map(e=>{let b=e.getBoundingClientRect(),p=e.closest(".panel").getBoundingClientRect();return b.bottom<=p.bottom+1&&b.right<=p.right+1&&b.top>=p.top-1}),
        text:[...document.querySelectorAll('svg text')].map(e=>{let b=e.getBoundingClientRect(),s=e.ownerSVGElement.getBoundingClientRect();return [e.textContent,e.ownerSVGElement.id,b.left-s.left,b.right-s.right,b.top-s.top,b.bottom-s.bottom]})})""")
        check(f"Layout {w}×{h} DPR {dpr}: kein horizontaler Überlauf, Bedienelemente und SVGs vollständig",r["w"]<=w+1 and near(r["dpr"],dpr) and all(a[1]>=-1 and a[2]<=w+1 and a[4]>a[3] for a in r["c"]) and all(a[1]>100 and a[2]>=100 for a in r["s"]))
        check(f"Layout {w}×{h} DPR {dpr}: Hinweise/Messwerte innerhalb der Karten",all(r["panels"]))
        if not scroll:check(f"Layout {w}×{h} DPR {dpr}: alles ohne vertikales Scrollen",r["footer"]<=h+3 and all(a[3]>=0 and a[4]<=h+1 for a in r["c"]))
        bad=[x for x in r["text"] if x[2]<-1 or x[3]>1 or x[4]<-1 or x[5]>1]
        if bad:print("CLIP",bad,flush=True)
        check(f"Layout {w}×{h} DPR {dpr}: SVG-Beschriftungen vollständig",not bad)
    def geom(pg=page):
        return pg.evaluate("""()=>[...document.querySelectorAll(".b-symbol")].every(g=>{const out=g.dataset.direction==="out";return g.querySelectorAll("circle").length===(out?2:1)&&g.querySelectorAll("line").length===(out?0:2)&&g.querySelectorAll("text").length===0})&&!document.body.innerText.includes(String.fromCodePoint(0x2299))&&!document.body.innerText.includes(String.fromCodePoint(0x2297))""")
    check("Autonomer Start aus lokaler Datei bei Offline-Browser",page.url.startswith("file:") and page.title().startswith("04") and not remote)
    s=state();check("Startwerte und Anfangsphase",s["p"]["stage"]==0 and s["p"]["U"]==5 and s["tau"]==0 and s["local"]["q"]==1 and s["local"]["i"]==0 and s["local"]["el"]==1)
    check("Relevante Parameter im LC sichtbar",page.locator("#U-row").is_visible() and not page.locator("#ell-row").is_visible() and not page.locator("#r-row").is_visible() and page.locator("#farfields").is_disabled() and page.locator("#prev").is_disabled())
    fit(1366,768,1);shot("EW04_HTML_Start_1366x768.png")
    # Full independent Sollwerte and Python numerical parity in browser: all Python reference ranges.
    err_q=err_i=err_E=err_param=err_diff=err_phys=0.;n_lc=0;points_lc=0
    cases=[(stage,float(U)) for stage,U in itertools.product(range(3),np.linspace(1,10,19))]
    for block in range(0,len(cases),12):
        chunk=cases[block:block+12]
        js=json.loads(page.evaluate("""cases=>JSON.stringify(cases.map(([stage,U])=>{let p=ew04.params({stage,U,ell:1,r:3});let a=[];for(let j=0;j<=300;j++){let t=j/100,z=ew04.local(p,t),d=(ew04.local(p,t+1e-6).q-ew04.local(p,t-1e-6).q)/(2e-6*2*Math.PI);a.push([z.q,z.i,z.el,z.mag,d])}return {p,a}}))""",chunk))
        for (stage,U),z in zip(chunk,js):
            p=py.Params(stage=stage,U=U);tt=np.linspace(0,3,301);ref=py.local(p,tt);v=np.array(z["a"])
            err_q=max(err_q,float(np.max(abs(v[:,0]-ref["q"]))));err_i=max(err_i,float(np.max(abs(v[:,1]-ref["i"]))));err_E=max(err_E,float(np.max(abs(v[:,2]-ref["el"]))),float(np.max(abs(v[:,3]-ref["mag"]))))
            for key in ["freq","period","qhat","ihat","energy"]:err_param=max(err_param,abs(z["p"][key]/getattr(p,key)-1))
            L,C=p.lc;E=.5*C*(U*v[:,0])**2+.5*L*(p.ihat*v[:,1])**2
            err_diff=max(err_diff,float(np.max(abs(v[:,4]-v[:,1]))));err_phys=max(err_phys,float(np.max(abs(E/p.energy-1))))
            points_lc+=len(tt);n_lc+=1
    check("LC Python-Parität und unabhängige Ladungsableitung/Energiebilanz",max(err_q,err_i,err_E,err_param,err_phys)<1e-12 and err_diff<1e-8 and n_lc==57)
    print("LC "+json.dumps(dict(cases=n_lc,points=points_lc,q=err_q,i=err_i,energy=err_E,parameter=err_param,finite_diff=err_diff,energy_balance=err_phys)),flush=True)
    for n in (3,4,5):
        check("Verteilte Stufe "+str(n)+": keine künstlichen LC-Größen",page.evaluate("""n=>{let p=ew04.params({stage:n,U:5,ell:1,r:3});return p.lc===null&&p.qhat===null&&p.ihat===null&&p.energy===null&&ew04.local(p,.3).el===null&&(n===5?p.freq>0:p.freq===null)}""",n))
    cases=[(float(l),float(r),s) for l,r,s in itertools.product(np.linspace(.5,2,16),np.linspace(2,5,31),[-1,1])]
    err_far=err_far_ref=err_half=0.;points_far=0
    for block in range(0,len(cases),50):
        chunk=cases[block:block+50]
        js=json.loads(page.evaluate("""cases=>JSON.stringify(cases.map(([ell,r,side])=>{let p=ew04.params({stage:5,U:5,ell,r});return {freq:p.freq,period:p.period,a:Array.from({length:71},(_,i)=>ew04.far(i*3/70,r,side))}}))""",chunk))
        for (l,r,s),z in zip(chunk,js):
            p=py.Params(stage=5,ell=l,r=r);tt=np.arange(71)*3/70;ref=np.array(py.far(tt,r,s)).T;actual=np.array(z["a"])
            er=np.real(np.exp(2j*np.pi*p.freq*(tt*p.period-r*2*l/py.C0)));ind=np.stack([er,s*er,s*er**2],axis=1)
            err_far=max(err_far,float(np.max(abs(actual-ref))));err_far_ref=max(err_far_ref,float(np.max(abs(actual-ind))));err_half=max(err_half,abs(z["freq"]*2*l/py.C0-1),abs(z["period"]/p.period-1))
            assert np.all(actual[:,2]*s>=0);points_far+=71
    check("Fernfeld Python-Parität und unabhängige retardierte Referenz beider Ausbreitungsrichtungen",max(err_far,err_far_ref,err_half)<1e-12 and points_far==70432)
    print("FERNFELD "+json.dumps(dict(cases=len(cases),points=points_far,python=err_far,independent=err_far_ref,halfwave=err_half)),flush=True)
    field("U","6,3");check("Direkte LC-Spannung ohne Rundung erhalten",state()["p"]["U"]==6.3 and near(float(page.locator("#U-range").input_value()),6.3))
    field("U","11");check("Ungültige Eingabe abgefangen",state()["p"]["U"]==6.3 and "Ungültige" in page.locator("#status").text_content())
    q=page.locator("#U-range");q.focus();q.press("Home");check("LC-Regler Home",state()["p"]["U"]==1)
    q.press("ArrowRight");check("LC-Regler synchron",state()["p"]["U"]==1.5 and page.locator("#U-field").input_value()=="1,5")
    field("speed","1,5");check("Tempo direkt synchron",state()["speed"]==1.5)
    field("speed","0,25");click("play");page.wait_for_function("ew04.snapshot().tau > .12",timeout=12000);click("play");s=state();check("Tatsächliche Animation und progressiver Kurvenaufbau",not s["running"] and s["tau"]>.1 and near(float(page.locator("#phasePlot").get_attribute("data-last-time")),s["tau"]) and int(page.locator("#phasePlot").get_attribute("data-points"))>20)
    page.wait_for_timeout(200);check("Pause hält Phase",state()["tau"]==s["tau"])
    field("speed","0,5");check("Tempo ohne Phasenreset",state()["tau"]==s["tau"] and state()["speed"]==.5)
    click("play");page.wait_for_function("(t)=>ew04.snapshot().tau>t+.05",arg=s["tau"],timeout=12000);click("play");check("Fortsetzen",state()["tau"]>s["tau"])
    page.locator("#phase").focus();page.locator("#phase").press("Home");page.locator("#phase").press("ArrowRight");check("Tatsächlicher Phasenregler per Tastatur",near(state()["tau"],.01) and not state()["running"]);scrub(.125);check("Phasenregler: beide Felder gleichzeitig",near(state()["tau"],.125) and page.locator("#local .electric-arrow").count()==1 and page.locator("#local .magnetic-arrow").count()==1 and page.locator("#local .current-arrow").count()==1)
    shot("EW04_HTML_LC_Phase_1366x768.png")
    click("fields");check("Lokale Felder aus, Strom und Ladung bleiben",page.locator("#local .electric-arrow,#local .magnetic-arrow").count()==0 and page.locator("#local .current-arrow").count()==1 and page.locator("#local .charges").count()==1);click("fields")
    click("next");check("Stufe 1 über Nächste, Phasenreset",state()["p"]["stage"]==1 and state()["tau"]==0 and page.locator("#local .b-symbol").count()==0)
    scrub(.25);check("Stufe 1: geometrisches Punkt-Symbol, negatives I",state()["local"]["i"]<0 and page.locator("#local .b-symbol[data-direction=out]").count()==1 and geom())
    scrub(.75);check("Stufe 1: geometrisches Kreuz-Symbol, positives I",state()["local"]["i"]>0 and page.locator("#local .b-symbol[data-direction=in]").count()==1 and geom());shot("EW04_HTML_EineWindung_1366x768.png")
    click("next");check("Stufe 2 über Nächste",state()["p"]["stage"]==2 and state()["tau"]==0 and state()["p"]["freq"]>30e6);scrub(.375);shot("EW04_HTML_Plattenabstand_1366x768.png")
    click("next");check("Stufe 3: Parameter und Energie korrekt verborgen",state()["p"]["stage"]==3 and not page.locator("#U-row").is_visible() and not page.locator("#ell-row").is_visible() and page.locator("#energy").get_attribute("data-mode")=="distributed")
    scrub(.75);check("Offener Leiter: links Punkt, rechts Kreuz",page.locator("#local .b-symbol").count()==2 and page.locator("#local .b-symbol").nth(0).get_attribute("data-direction")=="out" and page.locator("#local .b-symbol").nth(1).get_attribute("data-direction")=="in" and geom());shot("EW04_HTML_AbstandMaximal_1366x768.png")
    click("next");check("Stufe 4 über Nächste",state()["p"]["stage"]==4 and state()["p"]["freq"] is None);scrub(.375);shot("EW04_HTML_KleinePlatten_1366x768.png")
    click("next");check("Stufe 5: Dipolparameter/Fernfeld aktiv",state()["p"]["stage"]==5 and page.locator("#next").is_disabled() and not page.locator("#farfields").is_disabled() and page.locator("#ell-row").is_visible() and page.locator("#r-row").is_visible() and page.locator("#energy").get_attribute("data-mode")=="radiation")
    field("ell","1,25");check("Dipollänge synchron, Wellenlänge und Frequenz",state()["p"]["ell"]==1.25 and near(state()["p"]["freq"],py.C0/2.5))
    scrub(.25);check("Dipol: lokale Punkt/Kreuz-Symbole, geometrische Fernfeldsymbole",page.locator("#local .b-symbol").count()==2 and geom() and page.locator("#far .b-symbol").count()<10)
    check("B-Beschriftung links neben Leiter und oberhalb der Symbole",page.locator("#local").evaluate("e=>{let b=e.querySelector('.local-b-label').getBoundingClientRect(),g=e.querySelector('.b-symbol').getBoundingClientRect(),s=e.getBoundingClientRect();return b.right<(s.left+s.right)/2&&b.bottom<g.top}"))
    scrub(0);check("Lokale B-Symbole bei Null verborgen",page.locator("#local .b-symbol").count()==0 and page.locator("#far .b-symbol").count()==10 and geom())
    scrub(.375);s=state();field("r","4,2");check("Messortänderung bewahrt Phase, Fernfeld retardiert",state()["tau"]==s["tau"] and near(float(page.locator("#far").get_attribute("data-meas-e")),math.cos(2*math.pi*(s["tau"]-4.2))))
    check("Geometrische Fernfeldzeichen in beiden Richtungen",page.locator("#far .b-symbol[data-direction=in]").count()>0 and page.locator("#far .b-symbol[data-direction=out]").count()>0 and geom())
    shot("EW04_HTML_Dipol_1366x768.png")
    click("farfields");check("Fernfeld ausblendbar, lokale Anzeige bleibt",page.locator("#far").get_attribute("data-enabled")=="false" and page.locator("#far .b-symbol").count()==0 and page.locator("#energy").get_attribute("data-mode")=="distributed" and page.locator("#local .b-symbol").count()==2);click("farfields")
    click("prev");check("Vorherige von Dipol",state()["p"]["stage"]==4 and state()["tau"]==0)
    choose(5);check("Stufenwahl direkt",state()["p"]["stage"]==5 and state()["tau"]==0)
    scrub(2.9);click("play");page.wait_for_function("!ew04.snapshot().running",timeout=12000);check("Automatisches Ende",state()["tau"]==3 and not state()["running"]);click("play");page.wait_for_timeout(150);click("play");check("Neustart nach Ende",state()["tau"]<3)
    click("rewind");check("Anfang behält Parameter",state()["tau"]==0 and state()["p"]["ell"]==1.25 and state()["p"]["r"]==4.2)
    click("reset");check("Vollständiger Startwerte-Reset",state()["p"]["stage"]==0 and state()["p"]["U"]==5 and state()["p"]["ell"]==1 and state()["p"]["r"]==3 and state()["speed"]==1 and state()["tau"]==0 and state()["fields"] and state()["farfields"])
    for w,h,dpr,filename,scroll in [
      (1024,768,1,"EW04_HTML_1024x768.png",False),
      (1366,768,1.25,"EW04_HTML_1366x768_DPR1_25.png",False),
      (1920,1080,1,"EW04_HTML_1920x1080.png",False),
      (1280,720,1.5,"EW04_HTML_1280x720_DPR1_5.png",False),
      (1024,768,2,"EW04_HTML_1024x768_DPR2.png",False),
      (390,844,2,"EW04_HTML_390x844_DPR2.png",True)]:
        ctx,pg=newpage(w,h,dpr);fit(w,h,dpr,pg,scroll);choose(5,pg);field("r","3,7",pg);scrub(.875,pg);fit(w,h,dpr,pg,scroll)
        check(f"Geometrische B-Symbole bei {w}×{h} DPR {dpr}",geom(pg) and pg.locator("#far .b-symbol").count()>0 and pg.locator("#local .b-symbol").count()==2)
        shot(filename,pg,scroll);ctx.close()
    check("Keine externen Ressourcen oder JavaScript-Fehler",not errors and not remote)
    browser.close()
print(f"RESULT {len(checks)}/{len(checks)}",flush=True)
