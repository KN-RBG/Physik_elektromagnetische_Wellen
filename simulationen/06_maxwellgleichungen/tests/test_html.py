#!/usr/bin/env python3
"""Offline Chromium tests and independent Python/HTML model reference checks."""
import argparse,importlib.util,sys,math,json,os,itertools
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument("--html",type=Path,default=here.parent/"simulation.html")
ap.add_argument("--python",type=Path,default=next((x for x in (here.parent/"maxwellgleichungen.py",here.parent.parent/"06"/"maxwellgleichungen.py") if x.exists()),here.parent/"maxwellgleichungen.py"))
ap.add_argument("--output",type=Path,default=here);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location("approved_ew06",args.python);py=importlib.util.module_from_spec(spec);sys.modules[spec.name]=py;spec.loader.exec_module(py)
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
        page.goto(args.html.resolve().as_uri(),wait_until="load");page.wait_for_function("window.ew06!==undefined");page.wait_for_timeout(100)
        return ctx,page
    context,page=newpage(1366,768)
    def state(pg=page):return pg.evaluate("ew06.snapshot()")
    def field(name,v,pg=page):pg.locator("#"+name+"-field").fill(v);pg.locator("#"+name+"-field").press("Enter");pg.wait_for_timeout(35)
    def click(name,pg=page):pg.locator("#"+name).click();pg.wait_for_timeout(35)
    def choose(n,pg=page):pg.locator("#mode").select_option(str(n));pg.wait_for_timeout(35)
    def signal(n,pg=page):pg.locator("#signal").select_option(label=py.SIGNALS[n]);pg.wait_for_timeout(35)
    def shot(name,pg=page,full=False):pg.screenshot(path=str(args.output/name),full_page=full,animations="disabled")
    def fit(w,h,dpr,pg=page,scroll=False):
        r=pg.evaluate("""()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,dpr:devicePixelRatio,
        c:[...document.querySelectorAll('button,input,select')].filter(x=>x.getClientRects().length).map(x=>{let b=x.getBoundingClientRect();return [x.id,b.left,b.right,b.top,b.bottom]}),
        s:[...document.querySelectorAll('svg')].filter(x=>x.getClientRects().length).map(x=>[x.id,x.clientWidth,x.clientHeight]),footer:document.querySelector('footer').getBoundingClientRect().bottom,
        panels:[...document.querySelectorAll(".panel p,.panel h2,.panel label")].filter(x=>x.getClientRects().length).map(e=>{let b=e.getBoundingClientRect(),p=e.closest(".panel").getBoundingClientRect();return b.bottom<=p.bottom+1&&b.right<=p.right+1&&b.top>=p.top-1}),
        text:[...document.querySelectorAll('svg text')].filter(x=>x.getClientRects().length).map(e=>{let b=e.getBoundingClientRect(),s=e.ownerSVGElement.getBoundingClientRect();return [e.textContent,e.ownerSVGElement.id,b.left-s.left,b.right-s.right,b.top-s.top,b.bottom-s.bottom]})})""")
        check(f"Layout {w}×{h} DPR {dpr}: kein horizontaler Überlauf, Bedienelemente und SVGs vollständig",r["w"]<=w+1 and near(r["dpr"],dpr) and all(a[1]>=-1 and a[2]<=w+1 and a[4]>a[3] for a in r["c"]) and all(a[1]>100 and a[2]>=100 for a in r["s"]))
        check(f"Layout {w}×{h} DPR {dpr}: Hinweise/Messwerte innerhalb der Karten",all(r["panels"]))
        if not scroll:check(f"Layout {w}×{h} DPR {dpr}: alles ohne vertikales Scrollen",r["footer"]<=h+3 and all(a[3]>=0 and a[4]<=h+1 for a in r["c"]))
        bad=[x for x in r["text"] if x[2]<-1 or x[3]>1 or x[4]<-1 or x[5]>1]
        if bad:print("CLIP",bad,flush=True)
        check(f"Layout {w}×{h} DPR {dpr}: SVG-Beschriftungen vollständig",not bad)
    def geom(pg=page):
        return pg.evaluate("""()=>[...document.querySelectorAll(".axial-marker")].every(g=>{const out=g.dataset.direction==="out";return g.querySelectorAll("circle").length===(out?2:1)&&g.querySelectorAll("line").length===(out?0:2)&&g.querySelectorAll("text").length===0})&&!document.body.innerText.includes(String.fromCodePoint(0x2299))&&!document.body.innerText.includes(String.fromCodePoint(0x2297))""")
    check("Autonomer Start aus lokaler Datei bei Offline-Browser",page.url.startswith("file:") and page.title().startswith("06") and not remote)
    s=state();check("Startwerte Faraday",s["mode"]==2 and s["signal"]==0 and s["cycles"]==0 and s["p"]==py.default_params(2) and s["speed"]==1)
    check("Beide Zeitdiagramme sichtbar",page.locator("#plotC").is_visible() and page.locator("#plotD").is_visible());fit(1366,768,1);shot("EW06_HTML_Faraday_1366x768.png")
    # Independent reference, including boundaries not present in the UI.
    cases=[]
    for mode in (2,3):
     amps=(0,.05,.1) if mode==2 else (0,1e5,2e5);fs=(.1,1,3) if mode==2 else (100,5000,20000)
     for a,f,R,s in itertools.product(amps,fs,(.03,.1,.15),range(3)):
      for r in (0,R/2,R,1.5*R):
       for c in (0,.125,.25,.5,.75,.999999,1,1.25,1.5,1.75,2):cases.append((mode,a,f,r,R,c,s))
    max_py=max_ind=max_loop=0.;count=0
    for off in range(0,len(cases),500):
        ch=cases[off:off+500]
        js=json.loads(page.evaluate("""cases=>JSON.stringify(cases.map(([m,a,f,r,R,c,s])=>(m===2?ew06.faraday:ew06.ampere)(a,f,r,R,c,s)))""",ch))
        for (m,a,f,r,R,c,s),z in zip(ch,js):
            ref=(py.faraday if m==2 else py.ampere)(a,f,r,R,c,s)
            # Analytical reference direct integral, with exact cardinal phases.
            if s==0:
                u=math.sin(2*math.pi*c);du=math.cos(2*math.pi*c);val=a*(0 if abs(u)<1e-14 else u);der=2*math.pi*f*a*(0 if abs(du)<1e-14 else du)
            elif s==1:val=a;der=0
            else:val=a*(2*min(1,max(0,c))-1);der=2*a*f if 0<=c<1 else 0
            area=math.pi*min(r,R)**2;flux=area*der
            if m==2:
                ind=[val,der, -flux/(2*math.pi*r) if r else 0,-flux]
                if r:max_loop=max(max_loop,abs(2*math.pi*r*z[2]-z[3])/max(1,abs(z[3])))
            else:
                ir=py.EPS0*flux;I=py.EPS0*math.pi*R*R*der;ind=[val,der,py.MU0*ir/(2*math.pi*r) if r else 0,I,ir]
                if r:max_loop=max(max_loop,abs(2*math.pi*r*z[2]-py.MU0*z[4])/max(1,abs(py.MU0*z[4])))
            v=np.asarray(z);ref=np.asarray(ref);ind=np.asarray(ind)
            max_py=max(max_py,float(np.max(abs(v-ref)/np.maximum(1,abs(ref)))));max_ind=max(max_ind,float(np.max(abs(v-ind)/np.maximum(1,abs(ind)))));count+=1
    check("Faraday/Ampère Python-Parität, unabhängige Integrale, Achse, Rand, Signale",max(max_py,max_ind,max_loop)<1e-10 and count==7128)
    print("TEMPORAL "+json.dumps(dict(cases=count,python=max_py,independent=max_ind,loop=max_loop)),flush=True)
    # Static Gauss cases including undefined flux at boundary and zero charge.
    cases=[(q,d,r) for q,d,r in itertools.product((-20e-9,0,10e-9,20e-9),(False,True),(.02,.1,.159,.16,.161,.28))]
    z=page.evaluate("""cs=>cs.map(([q,d,r])=>{let qq=d?[q,-q]:[q],p=d?[.08,-.08]:[0],Q=ew06.gaussCharge(qq,p,p[0],r);return Number.isNaN(Q)?null:Q})""",cases)
    for (q,d,r),v in zip(cases,z):
        ref=py.gauss_charge([q,-q] if d else [q],[.08,-.08] if d else [0],.08 if d else 0,r)
        expected=(None if d and q!=0 and r==.16 else (0 if d and r>.16 else q))
        assert (v is None and np.isnan(ref) and expected is None) or (v is not None and near(v,ref,1e-24) and near(v,expected,1e-24))
    check("Elektrischer Gauß-Fluss einschließlich Singularität und Null-Ladung",len(cases)==48)
    efcases=[(q,d,float(x),float(z)) for q,d,x,z in itertools.product((-20e-9,0,10e-9),(False,True),np.linspace(-.27,.27,15),np.linspace(-.27,.27,15))]
    ejs=page.evaluate("""cs=>cs.map(([q,d,x,z])=>ew06.electricField(x,z,d?[.08,-.08]:[0],d?[q,-q]:[q]).map(v=>Number.isNaN(v)?null:v))""",efcases)
    errE=0
    for (q,d,x,z),v in zip(efcases,ejs):
        with np.errstate(invalid="ignore",divide="ignore"):ref=py.electric_field(np.array(x),np.array(z),[.08,-.08] if d else [0],[q,-q] if d else [q])
        if v[0] is None:assert np.isnan(ref[0]);continue
        errE=max(errE,float(np.max(abs(np.array(v)-np.asarray(ref))/np.maximum(1,abs(np.asarray(ref))))))
    check("Coulomb-Feld Python-Parität und Singularität",errE<1e-10)
    print("ELEKTRISCH "+json.dumps(dict(flux_cases=len(cases),field_cases=len(efcases),relative=errE)),flush=True)
    # Magnetic model: interior/exterior, surface normals/flux, exact closure and field tangency.
    a=py.MAGNET_RADIUS
    mf=[(B,float(x),float(z)) for B,x,z in itertools.product((-.01,0,.005,.01),np.linspace(-.28,.28,17),np.linspace(-.28,.28,17))]
    mf.extend([(B,x,z) for B in (-.01,0,.005,.01) for x,z in [(0,a),(a,0),(0,0),(a*.3,a*.5)]])
    j=page.evaluate("cs=>cs.map(([B,x,z])=>ew06.magneticField(x,z,B))",mf);errB=0
    for (B,x,z),v in zip(mf,j):
        ref=py.magnetic_field(x,z,B);M=B*a**3/2;rr=x*x+z*z;ind=[0,B] if rr<=a*a else [3*M*x*z/rr**2.5,M*(2*z*z-x*x)/rr**2.5]
        errB=max(errB,float(np.max(abs(np.array(v)-ref))),float(np.max(abs(np.array(v)-ind))))
    check("Kugelmagnet exaktes Innen-/Außenfeld, Umpolung und Nullfeld",errB<1e-14)
    normals=[(B,r,float(t)) for B,r,t in itertools.product((-.01,0,.005,.01),(.02,a,a*(1+1e-12),.12,.24),np.linspace(0,np.pi,301))]
    js=page.evaluate("cs=>cs.map(([B,r,t])=>[ew06.magneticNormal(t,r,B),ew06.magneticHemisphereFlux(r,B)])",normals);errN=errPhi=0.
    for (B,r,t),(n,phi) in zip(normals,js):
        errN=max(errN,abs(n-py.magnetic_normal(t,r,B)));errPhi=max(errPhi,abs(phi-py.magnetic_hemisphere_flux(r,B)))
        # independent normal and analytic half-sphere integral
        ind=B*(1 if r<=a else (a/r)**3)*math.cos(t);h=math.pi*r*r*B*(1 if r<=a else (a/r)**3)
        assert abs(n-ind)<1e-14 and abs(phi-h)<1e-14
    check("Magnetische Normalkomponente und Halbkugelfluss Python-Parität",max(errN,errPhi)<1e-14)
    integ_err=0.;integ_net=0.
    for block in range(0,len(normals),301):
        B,r,_=normals[block];theta=np.array([v[2] for v in normals[block:block+301]])
        bn=np.array([v[0] for v in js[block:block+301]]);integrand=bn*2*np.pi*r*r*np.sin(theta)
        trap=getattr(np,"trapezoid",None) or np.trapz
        net=trap(integrand,theta);half=trap(integrand[:151],theta[:151]);expected=js[block][1]
        integ_net=max(integ_net,abs(net))
        if expected:integ_err=max(integ_err,abs(half/expected-1))
    check("Unabhängige numerische Integration der Browser-Normalkomponente: Nettokugelfluss null, Halbkugelfluss",integ_net<1e-17 and integ_err<1e-4)
    print("INTEGRAL "+json.dumps(dict(cases=len(normals)//301,net_Wb=integ_net,half_relative=integ_err)),flush=True)
    lines=page.evaluate("ls=>ls.map(L=>ew06.magneticClosedLine(L))",list(py.MAGNET_LINES));errLine=0;minTan=1.
    for L,(x,z,n) in zip(py.MAGNET_LINES,lines):
        xx,zz,no=py.magnetic_closed_line(L);x=np.array(x);z=np.array(z)
        errLine=max(errLine,float(np.max(abs(x-xx))),float(np.max(abs(z-zz))))
        assert n==no and np.allclose([x[0],z[0]],[x[-1],z[-1]],atol=1e-15) and np.all(np.hypot(x[1:n-1],z[1:n-1])>a) and np.all(np.hypot(x[n:-1],z[n:-1])<a)
        for side in (-1,1):
            X=side*x
            for k in (n//4,n//2,3*n//4,n+15,n+30):
                dx=X[k+1]-X[k-1];dz=z[k+1]-z[k-1];bx,bz=py.magnetic_field(X[k],z[k],.005);minTan=min(minTan,(dx*bx+dz*bz)/(math.hypot(dx,dz)*math.hypot(bx,bz)))
    check("Vier analytische Pfade geschlossen, gespiegelt acht; Feldtangenten und Geometrie",errLine<1e-14 and minTan>.9999)
    print("MAGNETISCH "+json.dumps(dict(field_cases=len(mf),normal_flux_cases=len(normals),field_error_T=errB,normal_error_T=errN,flux_error_Wb=errPhi,line_error_m=errLine,min_tangent=minTan)),flush=True)
    # Actual interactions.
    field("a","62,5");check("Direkte Feldamplitude ohne Quantisierung",state()["p"]["a"]==62.5 and near(float(page.locator("#a-range").input_value()),62.5))
    field("r","99");check("Bereichsbegrenzung statt Absturz",state()["p"]["r"]==25)
    field("r","unsinnig");check("Ungültige Eingabe abgefangen",state()["p"]["r"]==25 and "Ungültige" in page.locator("#info").text_content())
    q=page.locator("#r-range");q.focus();q.press("Home");check("Konturradius-Regler Home",state()["p"]["r"]==1);q.press("ArrowRight");check("Konturradius-Regler synchron",state()["p"]["r"]==1.5 and page.locator("#r-field").input_value()=="1,5")
    field("R","10");field("r","12");field("pos","25");check("Faraday Viertelperiode: Punktzeichen und kein Wirbelfeld",state()["cycles"]==.25 and page.locator("#field .axial-marker[data-kind=field][data-direction=out]").count()>0 and page.locator("#field .circulation-arrow").count()==0 and geom())
    shot("EW06_HTML_Faraday_Punkt_1366x768.png")
    field("pos","75");check("Faraday Dreiviertelperiode: Kreuzzeichen und kein Wirbelfeld",page.locator("#field .axial-marker[data-kind=field][data-direction=in]").count()>0 and page.locator("#field .circulation-arrow").count()==0 and geom());shot("EW06_HTML_Faraday_Kreuz_1366x768.png")
    field("pos","0");check("Faraday Nulldurchgang: axial null, Wirbel im Uhrzeigersinn",page.locator("#field .axial-marker[data-kind=field]").count()==0 and page.locator("#field .circulation-arrow[data-direction=cw]").count()>0)
    field("pos","50");check("Faraday halbe Periode: Wirbel gegen Uhrzeigersinn",page.locator("#field .circulation-arrow[data-direction=ccw]").count()>0)
    old=state()["cycles"];field("f","2,1");check("Frequenzänderung erhält normierte Phase",state()["cycles"]==old and state()["p"]["f"]==2.1)
    signal(1);check("Konstantes B-Feld: kein elektrisches Wirbelfeld",state()["cycles"]==0 and page.locator("#field .circulation-arrow").count()==0 and page.locator("#field .axial-marker[data-kind=field]").count()>0)
    signal(2);field("pos","50");check("Rampe: Feld null, Änderung vorhanden",float(page.locator("#field").get_attribute("data-axial"))==0 and float(page.locator("#field").get_attribute("data-circ"))<0)
    field("pos","100");check("Rampe am Knick: rechtsseitige Ableitung null",float(page.locator("#field").get_attribute("data-circ"))==0 and state()["cycles"]==1)
    signal(0);field("speed","2");click("play");page.wait_for_function("ew06.snapshot().cycles>.08",timeout=12000);click("play");s=state();check("Reale Animation und progressiver Kurvenaufbau",not s["running"] and s["cycles"]>.08 and int(page.locator("#plotC").get_attribute("data-points"))>4)
    page.wait_for_timeout(200);check("Pause hält Phase",state()["cycles"]==s["cycles"])
    field("speed","1,5");check("Tempoänderung bewahrt Phase",state()["cycles"]==s["cycles"] and state()["speed"]==1.5)
    click("rewind");check("Anfang behält Einstellungen",state()["cycles"]==0 and state()["p"]["f"]==2.1)
    field("pos","198");click("play");page.wait_for_function("!ew06.snapshot().running",timeout=12000);check("Automatisches Ende",state()["cycles"]==2)
    click("reset");check("Startwerte Faraday",state()["p"]==py.default_params(2) and state()["cycles"]==0 and state()["speed"]==1 and state()["signal"]==0)
    choose(3);check("Ampère-Modus, richtige Anfangswerte und Achsschnitt",state()["p"]==py.default_params(3) and page.locator("#capacitor").is_visible() and "I" in page.locator("#measure").text_content())
    field("r","5");field("pos","25");check("Ampère positives E: untere Platte positiv, B-Wirbel null",page.locator("#capacitor").get_attribute("data-plates")=="bottom-positive" and page.locator("#field .circulation-arrow").count()==0 and geom())
    field("pos","75");check("Ampère negatives E: obere Platte positiv",page.locator("#capacitor").get_attribute("data-plates")=="top-positive" and page.locator("#field .axial-marker[data-kind=field][data-direction=in]").count()>0)
    field("pos","0");check("Ampère Start: Spaltenfeld null, positiver Verschiebungsstrom",float(page.locator("#capacitor").get_attribute("data-id"))>0 and page.locator("#capacitor").get_attribute("data-plates")=="zero" and page.locator("#field .circulation-arrow[data-direction=ccw]").count()>0);shot("EW06_HTML_Ampere_1366x768.png")
    signal(1);check("Konstantes E: kein Verschiebungsstrom, B-Wirbel null",float(page.locator("#capacitor").get_attribute("data-id"))==0 and page.locator("#field .circulation-arrow").count()==0);shot("EW06_HTML_Ampere_Konstant.png")
    choose(0);check("Elektrischer Modus: statische Controls",state()["p"]==py.default_params(0) and page.locator("#arr").is_visible() and not page.locator("#animation").is_visible())
    page.locator("#arr").select_option(label="Dipol");field("r","16");check("Dipol-Singularität angezeigt",page.locator("#field").get_attribute("data-flux")=="NaN" and "nicht definiert" in page.locator("#info").text_content())
    field("r","20");check("Dipol beide Ladungen: Fluss null",float(page.locator("#field").get_attribute("data-flux"))==0);shot("EW06_HTML_Dipol_1366x768.png")
    field("r","10");field("q","−12,5");check("Dipol negativer Fluss",float(page.locator("#field").get_attribute("data-flux"))<0)
    click("staticReset");check("Statischer Reset",not state()["dipole"] and state()["p"]==py.default_params(0));shot("EW06_HTML_Elektrisch_1366x768.png")
    choose(1);check("Magnetmodus: acht geschlossene Pfade und N oben",page.locator("#field .closed-line").count()==8 and page.locator("#field [data-pole=top]").text_content()=="N")
    check("Alle acht Pfade schließen geometrisch",page.locator("#field .closed-line path").evaluate_all("""ps=>ps.every(p=>{let d=p.getAttribute('d'),a=d.slice(1,-2).split('L');return d.endsWith(" Z")&&a[0].trim()===a.at(-1).trim()})"""))
    shot("EW06_HTML_Magnetisch_1366x768.png")
    field("r","2");check("Innenfluss bei kleiner Gauß-Kugel",near(float(page.locator("#plotC").get_attribute("data-phi")),math.pi*.02**2*.005,1e-15));shot("EW06_HTML_Magnetisch_Innen_1366x768.png")
    signs=page.locator("#field .field-arrow").evaluate_all("a=>a.map(e=>Number(e.dataset.dy))");field("b","-5");sign2=page.locator("#field .field-arrow").evaluate_all("a=>a.map(e=>Number(e.dataset.dy))")
    check("Magnetumpolung kehrt alle Pfeile und Pole um",all(near(x,-y,1e-14) for x,y in zip(signs,sign2)) and page.locator("#field [data-pole=top]").text_content()=="S" and float(page.locator("#plotC").get_attribute("data-phi"))<0);shot("EW06_HTML_Magnetisch_Umpolung_1366x768.png")
    field("b","0");check("Magnetisches Nullfeld ohne Linien und Pole",page.locator("#field .closed-line").count()==0 and page.locator("#field [data-pole]").count()==0)
    click("staticReset");check("Magnetischer Reset",state()["p"]==py.default_params(1) and page.locator("#field .closed-line").count()==8)
    # Every mode at PC sizes; high-DPR and mobile selected modes.
    for w,h,dpr,modes,scroll in [(1024,768,1,[0,1,2,3],False),(1920,1080,1,[0,1,2,3],False),(1366,768,1.25,[1,3],False),(1280,720,1.5,[1,2],False),(1024,768,2,[1,3],False),(390,844,2,[2,3],True)]:
        ctx,pg=newpage(w,h,dpr)
        for m in modes:
            choose(m,pg)
            if m>=2:field("pos","12,5",pg)
            fit(w,h,dpr,pg,scroll)
            check(f"Darstellung/Geometrie Modus {m+1} {w}×{h} DPR {dpr}",state(pg)["mode"]==m and geom(pg) and (m!=1 or pg.locator("#field .closed-line").count()==8))
            shot(f"EW06_HTML_Modus{m+1}_{w}x{h}_DPR{str(dpr).replace('.','_')}.png",pg,scroll)
        ctx.close()
    check("Keine externen Ressourcen oder JavaScript-Fehler",not errors and not remote)
    browser.close()
print(f"RESULT {len(checks)}/{len(checks)}",flush=True)
