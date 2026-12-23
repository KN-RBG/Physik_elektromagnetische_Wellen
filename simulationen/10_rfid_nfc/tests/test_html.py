"""Actual offline local HTML browser test, approved Python parity and independent coupled-circuit matrix solution."""
import pathlib,sys,os,json,itertools,math,importlib.util
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
reference=here.parent/"rfid_nfc.py"
if not reference.exists():reference=here.parent.parent/"10"/"10_RFID_NFC.py"
spec=importlib.util.spec_from_file_location("ref10",reference);ref=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];warnings=[]
def check(name,passed,details=""):
    results.append(dict(name=name,passed=bool(passed),details=str(details)));print("OK" if passed else "FAIL",name,details,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
def state(page):return page.evaluate("EW10.snapshot()")
def field(page,k,s):
    e=page.locator("#"+k+"-field");e.fill(str(s));e.press("Enter")
def slider(page,k,value):
    page.locator("#"+k+"-range").evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",value)
def attach(page):
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:requests.append(r.url))
    page.on("console",lambda m:warnings.append(m.text) if m.type in ["error","warning"] else None)
    page.goto((here.parent/"simulation.html").as_uri());page.wait_for_timeout(120)
def shot(page,name):page.wait_for_timeout(80);page.screenshot(path=str(here/name),full_page=True)
def visible(page):
    return page.evaluate("""() => [...document.querySelectorAll('input,button,select,svg')].filter(e=>e.getClientRects().length).every(e=>{let r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth+.8&&r.top>=0&&r.bottom<=innerHeight+.8})""")
with sync_playwright() as pw:
    executable=os.environ.get("CHROMIUM_PATH",str(here.parent.parent.parent/"release-tools"/"chromium"))
    b=pw.chromium.launch(executable_path=executable,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"])
    ctx=b.new_context(viewport={"width":1366,"height":768},offline=True)
    page=ctx.new_page();attach(page);s=state(page)
    check("Eigenständiger Offline-Start und Startwerte",s==dict(p=dict(distance=2,angle=0,f0=13.56,load=6,mode=ref.MODES[0],sequence=ref.SEQUENCES[0],active=True),cycles=0,tempo=1,running=False,paused=False))
    check("Standardansicht: Lastmodulation und Beispielfolge vollständig ausgeblendet",not page.locator("#modulate").is_checked() and not page.locator("#seqRow").is_visible() and not page.locator("#noteMod").is_visible() and not page.locator("#decoded").is_visible() and not page.locator("#modLegend").is_visible() and page.locator("#powerLegend").is_visible() and page.locator("#low [data-power]").count()==4)
    check("Geschlossener Senderschaltkreis (Quellenanschlüsse)",page.locator("#circuit [data-source-connect]").count()==2)
    check("Keine zukünftigen HF-Kurven",page.evaluate("""()=>{let g=EW10.geometry("currents"),d=document.querySelector('[data-curve="I1"]').getAttribute("d");return Math.abs(+d.match(/L([0-9.]+) /)[1]-g.X(0))<.02}"""))
    check("Grafische Leistungsbilanz: Quelle und gestapelte Abgabe gleich lang",page.evaluate("""()=>{const v=k=>+document.querySelector('[data-power="'+k+'"]').getAttribute("width");return Math.abs(v("source")-v("P1")-v("P2")-v("PL"))<1e-7}"""))
    shot(page,"EW10_HTML_Start_1366x768_dpr1.png")
    # 3^4 × two load states × active/off = 324 configurations; independent linear system and time quadrature.
    cases=[]
    for dist,angle,f0,load,bit,active in itertools.product([0,2,10],[0,45,90],[10,13.56,18],[2,6,20],[0,1],[True,False]):
        p=ref.Params(dist,angle,f0,load,ref.MODES[1],ref.SEQUENCES[0],active);cases.append([vars(p),bit])
    observed=page.evaluate("""cs=>cs.map(([p,bit])=>{let m=EW10.model,s=m.solve(p,bit),i=m.info(p);return {s,i,w:[0,.125,.25,.5,.75,1,2.1,4].map(t=>[m.wave(s.I1,t),m.wave(s.I2,t),m.wave(s.Uind,t),m.wave(s.UL,t)])}})""",cases)
    maxpy=0;maxind=0;maxpower=0;maxwave=0
    for (p0,bit),got in zip(cases,observed):
        p=ref.Params(**p0);py=ref.solve(p,bit);s=got["s"];inf=got["i"]
        for key in ["I1","I2","Uind","U1","UL","Zref"]:
            v=complex(*s[key]);err=abs(v-getattr(py,key));maxpy=max(maxpy,err)
        for key in ["PL","P1","P2","Psource","RL"]:maxpy=max(maxpy,abs(s[key]-getattr(py,key)))
        maxpy=max(maxpy,abs(inf["k"]-p.k),abs(inf["M"]-p.M),abs(inf["c2"]-p.c2),abs(inf["totalCycles"]-p.total_cycles))
        omega=2*np.pi*13.56e6;k=.25*np.cos(np.deg2rad(p.angle))/(1+(p.distance/3)**2)**1.5 if p.angle<90 else 0
        mutual=k*1e-6;RL=p.load*(1+bit);z2=.8+RL+1j*(omega*1e-6-(2*np.pi*p.f0*1e6)**2*1e-6/omega);i1=.03 if p.active else 0.
        mat=np.array([[1,-1j*omega*mutual],[0,z2]],complex);rhs=np.array([2*i1,-1j*omega*mutual*i1],complex)
        u1,i2=np.linalg.solve(mat,rhs);uind=-1j*omega*mutual*i1;ul=RL*i2
        maxind=max(maxind,abs(complex(*s["I2"])-i2),abs(complex(*s["U1"])-u1),abs(complex(*s["Uind"])-uind),abs(complex(*s["UL"])-ul))
        phase=np.arange(1024)/1024*2*np.pi;wav=lambda v:np.sqrt(2)*np.real(v*np.exp(1j*phase))
        pl=float(np.mean(wav(ul)*wav(i2)));ps=float(np.mean(wav(u1)*wav(i1)))
        maxpower=max(maxpower,abs(s["PL"]-pl),abs(s["Psource"]-ps),abs(s["Psource"]-s["P1"]-s["P2"]-s["PL"]))
        for t,ww in zip([0,.125,.25,.5,.75,1,2.1,4],got["w"]):
            ee=[np.sqrt(2)*np.real(z*np.exp(2j*np.pi*t)) for z in [i1,i2,uind,ul]];maxwave=max(maxwave,float(max(abs(np.array(ww)-ee))))
    check(f"Python-Parität {len(cases)} Kombinationen × 11 Ergebnisgrößen plus 4 Parameterwerte",maxpy<1e-10,maxpy)
    check(f"Unabhängige gekoppelte Kirchhoff-Matrix {len(cases)} Kombinationen",maxind<1e-10,maxind)
    check(f"Numerische HF-Wirkleistungsquadratur und Bilanz {len(cases)} Kombinationen",maxpower<1e-10,maxpower)
    check(f"HF-Rekonstruktion {len(cases)*8*4} Momentanwerte",maxwave<1e-10,maxwave)
    testbits=page.evaluate("""cs=>cs.map(([p])=>[0,1,3,6].map(n=>EW10.model.samples(p,n)))""",cases)
    check("Ideal erkannte Beispielfolge und Kontrast gegen Python",all(near(r["vals"],v[0]) and r["read"]==v[1] and near(r["contrast"],v[2]) for (p0,_),obs in zip(cases,testbits) for n,r in zip([0,1,3,6],obs) for v in [ref.sample_bits(ref.Params(**p0),n)]))
    clocks=[0,.5,3.999,4,4.2,12,23.99,24]
    cs=page.evaluate("""([p,cs])=>cs.map(c=>EW10.model.local(p,c))""",[cases[0][0],clocks]);clock=ref.Clock();good=True
    for v,z in zip(clocks,cs):
        clock.cycles=v;pp=ref.Params(**cases[0][0]);good=good and near(clock.local(pp),[z["j"],z["t"]]) and clock.completed(pp)==z["completed"]
    check("Zeitbasis an Bitgrenzen gegen Python",good)
    field(page,"distance","4,2");check("Abstand direkt synchron",state(page)["p"]["distance"]==4.2 and page.locator("#distance-range").input_value()=="4.2")
    field(page,"angle","45");check("Winkel direkt synchron",state(page)["p"]["angle"]==45)
    field(page,"f0","15,5");check("Abstimmung direkt synchron",state(page)["p"]["f0"]==15.5)
    field(page,"load","8,5");check("Last direkt synchron",state(page)["p"]["load"]==8.5)
    field(page,"tempo","1,5");check("Tempo direkt synchron",state(page)["tempo"]==1.5)
    field(page,"angle","120");check("Ungültige Eingabe abgefangen",state(page)["p"]["angle"]==45 and "Ungültige" in page.locator("#status").inner_text())
    for k,v in [("distance",2),("angle",0),("f0",13),("load",6),("tempo",2)]:
        slider(page,k,v);check("Regler "+k+" synchron",near(float(page.locator("#"+k+"-field").input_value().replace(",",".")),v))
    page.locator("#resonance").click();check("Exakt 13,56 MHz",state(page)["p"]["f0"]==13.56 and page.locator("#f0-range").input_value()=="13.56" and page.locator("#f0-field").input_value()=="13,56")
    page.locator("#play").click();page.wait_for_timeout(500);page.locator("#play").click();old=state(page)["cycles"]
    check("Reale HF-Animation und progressive Kurven",old>0 and not state(page)["running"] and page.evaluate("""()=>{let g=EW10.geometry("currents"),d=document.querySelector('[data-curve="I1"]').getAttribute("d");return Math.abs(+d.match(/L([0-9.]+) [0-9.]+$/)[1]-g.X(EW10.current().t/13.56e6*1e9))<.02}"""))
    page.wait_for_timeout(180);check("Pause hält die Zeit",state(page)["cycles"]==old)
    field(page,"tempo","1");check("Tempoänderung lässt Zeit unverändert",state(page)["cycles"]==old)
    page.locator("#play").click();page.wait_for_timeout(300);page.locator("#play").click();check("Fortsetzen",state(page)["cycles"]>old)
    shot(page,"EW10_HTML_Energie_1366x768_dpr1.png")
    page.locator("#active").uncheck();check("Sender aus: Lastleistung null und Neustart",not state(page)["p"]["active"] and state(page)["cycles"]==0 and page.locator("[data-led]").get_attribute("data-led")=="0")
    page.locator("#active").check();check("Sender wieder ein",state(page)["p"]["active"])
    field(page,"angle","90");check("Orthogonale Spulen: keine Kopplung",page.evaluate("EW10.model.info(EW10.snapshot().p).k===0") and page.locator("[data-led]").get_attribute("data-led")=="0")
    shot(page,"EW10_HTML_Entkoppelt_1366x768_dpr1.png")
    field(page,"angle","0");field(page,"f0","18");check("Verstimmung reduziert Lastleistung",page.evaluate("""()=>{let p=EW10.snapshot().p;return EW10.model.solve(p).PL<EW10.model.solve({...p,f0:13.56}).PL}"""))
    page.locator("#resonance").click();page.locator("#rewind").click();check("Zum Anfang behält Parameter",state(page)["p"]["f0"]==13.56 and state(page)["cycles"]==0)
    page.locator("#modulate").check();check("Optionaler Lastmodulationsbereich sichtbar",state(page)["p"]["mode"]==ref.MODES[1] and page.locator("#seqRow").is_visible() and page.locator("#noteMod").is_visible() and page.locator("#decoded").is_visible() and page.locator("#modLegend").is_visible() and not page.locator("#powerLegend").is_visible())
    check("Verständliche Erklärung: frei erfundene Bits, beide Lasten, Rückinformation, kein Protokoll",all(x in page.locator("#noteMod").inner_text() for x in ["Frei erfundene Bits","0 = Grundlast","1 = doppelte Last","Sender erkennt","Kein echtes RFID-/NFC-Protokoll"]))
    check("Tatsächlich gezeichnete Last1",page.evaluate("EW10.current().bit===1") and "+2" in page.locator("#circuit").text_content() and page.locator("#low [data-level]").count()==2)
    shot(page,"EW10_HTML_Lastmodulation_Start_1366x768_dpr1.png")
    page.locator("#sequence").select_option(ref.SEQUENCES[1]);check("Beispielfolge gewählt und Last0",state(page)["p"]["sequence"]==ref.SEQUENCES[1] and state(page)["cycles"]==0 and page.evaluate("EW10.current().bit===0") and "+2" not in page.locator("#circuit").text_content())
    field(page,"tempo","2");page.locator("#play").click();page.wait_for_function("EW10.current().completed>=1",timeout=18000);check("Echter Ablauf über Bitgrenze",page.locator("#low [data-bit]").count()>=1)
    page.wait_for_function("!EW10.snapshot().running && EW10.current().completed===6",timeout=45000);check("Beispielfolge vollständig erkannt, Versuch stoppt",page.locator("#decoded").inner_text()=="Erkannt: "+ref.SEQUENCES[1] and page.locator("#low [data-bit]").count()==6 and not state(page)["running"])
    shot(page,"EW10_HTML_Lastmodulation_1366x768_dpr1.png")
    field(page,"angle","90");check("Kein Leistungskontrast bei entkoppelten Spulen",page.evaluate("EW10.model.samples(EW10.snapshot().p,6).read==='––––––'") and "Kein unterscheidbares Signal" in page.locator("#noteMod").inner_text())
    field(page,"angle","0");page.locator("#modulate").uncheck();check("Abwählen blendet Zusatzbereich und Beispielfolge aus, stellt Leistungsbilanz her",state(page)["p"]["mode"]==ref.MODES[0] and not page.locator("#seqRow").is_visible() and not page.locator("#noteMod").is_visible() and page.locator("#low [data-power]").count()==4 and state(page)["p"]["sequence"]==ref.SEQUENCES[1])
    page.locator("#play").click();page.wait_for_function("!EW10.snapshot().running&&EW10.snapshot().cycles===4",timeout=18000);check("Versuchsende stoppt",state(page)["cycles"]==4 and "beendet" in page.locator("#status").inner_text())
    page.locator("#play").click();restart=state(page);page.locator("#play").click();check("Start nach Ende beginnt neu",restart["cycles"]<4 and not state(page)["running"])
    page.locator("#modulate").check();page.locator("#reset").click();check("Vollständiger Reset, Zusatz ausgeblendet",state(page)==dict(p=dict(distance=2,angle=0,f0=13.56,load=6,mode=ref.MODES[0],sequence=ref.SEQUENCES[0],active=True),cycles=0,tempo=1,running=False,paused=False) and not page.locator("#seqRow").is_visible())
    ctx.close()
    for w,h in [(1920,1080),(1366,768),(1024,768),(1000,660),(390,844)]:
        for dpr in [1,1.25,1.5,2]:
            c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
            pg=c.new_page();attach(pg)
            def layout():
                ok=pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('svg')].every(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0)")
                ok=ok and pg.evaluate("()=>[...document.querySelectorAll('[data-axis-x]')].every(e=>{let b=e.getBBox(),v=e.ownerSVGElement.viewBox.baseVal;return b.y>=0&&b.y+b.height<=v.height+.5})")
                if w>=881:ok=ok and visible(pg) and pg.evaluate("()=>document.documentElement.scrollHeight<=innerHeight+2&&document.querySelector('.right').getBoundingClientRect().bottom<=document.querySelector('footer').getBoundingClientRect().top")
                return ok
            check(f"Layout Energie {w}×{h} DPR {dpr}",layout())
            if (w,h,dpr) in [(1920,1080,1),(1024,768,1.5),(1000,660,2)]:shot(pg,f"EW10_HTML_Energie_{w}x{h}_dpr{dpr}.png")
            pg.locator("#modulate").check();check(f"Layout Lastmodulation {w}×{h} DPR {dpr}",layout())
            if (w,h,dpr) in [(1920,1080,1),(1366,768,1.25),(1024,768,1.5),(1000,660,2),(390,844,2)]:shot(pg,f"EW10_HTML_Lastmodulation_{w}x{h}_dpr{dpr}.png")
            c.close()
    b.close()
check("Keine JavaScript-/Konsolenfehler",not errors and not warnings,[errors,warnings])
check("Keine Netzwerkzugriffe",all(x.startswith("file:") for x in requests),set(requests))
(here/"html-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True);assert all(r["passed"] for r in results)
