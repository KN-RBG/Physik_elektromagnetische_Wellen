"""Actual offline local HTML browser test, Python/model parity and independent plane-wave reference."""
import pathlib,sys,os,json,itertools,math
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
reference=here.parent/"ausbreitung.py"
if not reference.exists():reference=here.parent.parent/"07"/"ausbreitung.py"
sys.path.insert(0,str(reference.parent))
import ausbreitung as ref
results=[];errors=[];requests=[];warnings=[]
def check(name,passed,details=""):
    results.append(dict(name=name,passed=bool(passed),details=str(details)));print("OK" if passed else "FAIL",name,details,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
def state(page):return page.evaluate("EW07.snapshot()")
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
def click_coord(page,id,x):
    geo=page.evaluate("(args)=>{let g=EW07.geometry(args[0]);return {x:g.X(args[1]),y:g.top+g.gh/2}}",[id,x])
    page.locator("#"+id).click(position=geo)
def visible(page):
    return page.evaluate("""() => [...document.querySelectorAll('input,button,svg')].every(e=>{let r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth+.8&&r.top>=0&&r.bottom<=innerHeight+.8})""")
with sync_playwright() as pw:
    executable=os.environ.get("CHROMIUM_PATH","/tmp/ew04-chromium")
    b=pw.chromium.launch(executable_path=executable,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"])
    ctx=b.new_context(viewport={"width":1366,"height":768},offline=True)
    page=ctx.new_page();attach(page);s=state(page)
    check("Eigenständiger Offline-Start und Startwerte",s==dict(p=dict(f=434.48,er=1,mr=1,E0=100),u=0,probe=.25,speed=.5,running=False,yaw=35,elev=28))
    check("Dynamische 3D-Feldkurven und Poynting-Pfeil",page.locator("#wave3 [data-field]").count()==2 and page.locator("#wave3 [data-poynting]").count()==1)
    check("E und B am negativen Start-Messort korrekt",page.evaluate("""()=>{let m=EW07.model,s=EW07.snapshot(),z=m.info(s.p),d=m.model(s.p,s.probe*z.lam,s.u*z.T);return d.E<0&&d.B<0&&d.S>0}"""))
    check("Tatsächlich gezeichnete 3D-Projektion der negativen Feldvektoren und S nach +x",page.evaluate("""()=>{let g=EW07.geometry("wave3"),p=g.P,s=EW07.snapshot(),x=s.probe;let same=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])))<1e-8;let endpoints=e=>[["x1","y1"],["x2","y2"]].map(ks=>ks.map(k=>+e.getAttribute(k)));let [a,b]=endpoints(document.querySelector('[data-probe-field="E"]')),[c,d]=endpoints(document.querySelector('[data-probe-field="B"]')),[e,f]=endpoints(document.querySelector('[data-poynting]'));return same(a,p([x,0,0]))&&same(b,p([x,-1,0]))&&same(c,p([x,0,0]))&&same(d,p([x,0,-1]))&&same(e,p([x,0,0]))&&same(f,p([x+.25,0,0]))}"""))
    check("Startzeit keine zukünftigen Zeitkurven",page.evaluate("""()=>{let g=EW07.geometry("temporal"),d=document.querySelector('#temporal [data-curve="E"]').getAttribute("d");return Math.abs(+d.match(/L([0-9.]+) /)[1]-g.X(0))<.02}"""))
    shot(page,"EW07_HTML_Start_1366x768_dpr1.png")
    # 81 parameter sets ×13 positions ×17 times =17,901, Python and independent complex-reference parity.
    maxpar=0;maxind=0;total=0;ok=True
    for f,er,mr,E0 in itertools.product([100,434.48,1000],[1,4,81],[1,2.5,5],[1,100,1000]):
        p=ref.Parameters(f,er,mr,E0);z=vars(p)
        omega=2*np.pi*f*1e6;eps=ref.EPS0*er;mu=ref.MU0*mr;c=1/math.sqrt(eps*mu);k=omega/c
        X,T=np.meshgrid(np.arange(13)*2*np.pi/(6*k),np.arange(17)*2*np.pi/(8*omega));xx=X.ravel();tt=T.ravel()
        E=np.imag(E0*np.exp(1j*omega*tt)*np.exp(-1j*k*xx));B=E*math.sqrt(eps*mu)
        independent=np.column_stack([E/E0,E,B,.5*eps*E**2,.5*B**2/mu,E*B/mu])
        py=ref.model(p,xx,tt);expect=np.column_stack([py[k] for k in ("q","E","B","ue","ub","S")])
        observed=page.evaluate("""([p,x,t])=>x.map((v,i)=>{let a=EW07.model.model(p,v,t[i]);return [a.q,a.E,a.B,a.ue,a.ub,a.S]})""",[z,xx.tolist(),tt.tolist()])
        observed=np.array(observed);scale=np.maximum(np.max(abs(expect),axis=0),1e-15)
        maxpar=max(maxpar,float(np.max(abs(observed-expect)/scale)));maxind=max(maxind,float(np.max(abs(observed-independent)/scale)));total+=len(xx)
        zi=page.evaluate("p=>EW07.model.info(p)",z)
        ok=ok and near([zi[k] for k in ["c","T","lam0","lam","B0","u0"]],[p.c,p.T,p.lam0,p.lam,p.B0,p.u0])
    check(f"Python-Parität {total} Raumzeitpunkte ×6 Werte plus 81 Parameter-Sätze",maxpar<1e-12 and ok,maxpar)
    check(f"Unabhängige komplexe Referenz {total} Punkte ×6 Werte",maxind<1e-12,maxind)
    field(page,"u","0,25");check("Zeitsprung und Nullpunkt",near(state(page)["u"],.25) and page.locator("#wave3 [data-poynting]").count()==0)
    field(page,"u","0,50");check("Positiver Messwert und Poynting",near(state(page)["u"],.5) and page.locator("#wave3 [data-poynting]").count()==1)
    check("Zeitkurve endet bei tatsächlichem Zeitpunkt",page.evaluate("""()=>{let g=EW07.geometry("temporal"),d=document.querySelector('#temporal [data-curve="E"]').getAttribute("d"),s=EW07.snapshot(),z=EW07.model.info(s.p);return Math.abs(+d.match(/L([0-9.]+) [0-9.]+$/)[1]-g.X(s.u*z.T*1e9))<.02 && d===document.querySelector('#temporal [data-curve="B"]').getAttribute("d")}"""))
    field(page,"f","500,00");check("Frequenz-Regler und Phase erhalten",state(page)["p"]["f"]==500 and page.locator("#f-range").input_value()=="500" and near(state(page)["u"],.5))
    field(page,"er","4,0");check("Permittivität",state(page)["p"]["er"]==4)
    slider(page,"mr",2);check("Permeabilitäts-Regler synchron",state(page)["p"]["mr"]==2 and page.locator("#mr-field").input_value()=="2,00")
    field(page,"E0","200");check("Amplitude",state(page)["p"]["E0"]==200)
    field(page,"E0","nan");check("Ungültige Eingabe verworfen",state(page)["p"]["E0"]==200 and page.locator("#E0-field").input_value()=="200")
    field(page,"E0","9999");check("Obergrenze",state(page)["p"]["E0"]==1000)
    page.locator("#water").click();s=state(page);check("Wasser-Modell, f gleich, λ/λ0=1/9",s["p"]["er"]==81 and s["p"]["mr"]==1 and s["p"]["f"]==500 and "0,111" in page.locator("#derived").inner_text())
    check("Vakuum und Medium unterschiedlich",page.locator("#compare [data-curve=vac]").get_attribute("d")!=page.locator("#compare [data-curve=medium]").get_attribute("d"))
    shot(page,"EW07_HTML_Wasser_1366x768_dpr1.png")
    field(page,"probe","1,50");check("Messort verschoben",near(state(page)["probe"],1.5))
    click_coord(page,"space",100*ref.Parameters(**state(page)["p"]).lam*.7);check("Messort per Diagrammklick",abs(state(page)["probe"]-.7)<.03)
    click_coord(page,"temporal",1.25*ref.Parameters(**state(page)["p"]).T*1e9);check("Zeitsprung per Diagrammklick",abs(state(page)["u"]-1.25)<.03)
    field(page,"probe","2");field(page,"u","1,25");check("Poynting am rechten Messort",page.locator("#wave3 [data-poynting]").count()==1)
    field(page,"speed","1,50");check("Tempo synchron",near(state(page)["speed"],1.5) and page.locator("#speed-range").input_value()=="1.5")
    page.locator("#rewind").click();check("Anfang behält Einstellungen",state(page)["u"]==0 and state(page)["p"]["er"]==81 and state(page)["probe"]==2)
    page.locator("#play").click();start=page.evaluate("EW07.clock()");page.wait_for_timeout(500);page.locator("#play").click();end=page.evaluate("EW07.clock()");old=state(page)["u"];check("Echte Wiedergabe mit Zeitlupe",not state(page)["running"] and old>.1 and near(old-start["u"],min(3-start["u"],(end["last"]-start["last"])/1000*1.5),.03),(start,end))
    page.wait_for_timeout(120);check("Pause hält die Zeit",near(state(page)["u"],old))
    field(page,"u","99");check("Endbegrenzung",state(page)["u"]==3)
    page.locator("#play").click();restart=state(page);page.wait_for_timeout(80);page.locator("#play").click();check("Wiederanlauf am Ende",restart["u"]<3 and not state(page)["running"])
    box=page.locator("#wave3").bounding_box();old=state(page);oldpath=page.locator("#wave3 [data-field=E]").get_attribute("d");x=box["x"]+box["width"]/2;y=box["y"]+box["height"]/2
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+55,y+25,steps=6);page.mouse.up()
    after=state(page);check("Tatsächliche Mausrotation",not near((old["yaw"],old["elev"]),(after["yaw"],after["elev"])) and oldpath!=page.locator("#wave3 [data-field=E]").get_attribute("d"))
    shot(page,"EW07_HTML_Rotation_1366x768_dpr1.png")
    field(page,"u","1,0");check("3D-Drehung bleibt bei Aktualisierung erhalten",near((state(page)["yaw"],state(page)["elev"]),(after["yaw"],after["elev"])))
    page.locator("#wave3").press("ArrowLeft");check("Tastaturrotation",not near(state(page)["yaw"],after["yaw"]))
    page.locator("#viewReset").click();check("Ansicht zurücksetzen",state(page)["yaw"]==35 and state(page)["elev"]==28)
    page.locator("#vac").click();check("Vakuum-Preset",state(page)["p"]["er"]==state(page)["p"]["mr"]==1)
    page.locator("#reset").click();check("Vollständiger Reset",state(page)==dict(p=dict(f=434.48,er=1,mr=1,E0=100),u=0,probe=.25,speed=.5,running=False,yaw=35,elev=28))
    ctx.close()
    for w,h in [(1920,1080),(1366,768),(1024,768),(1000,660),(390,844)]:
        for dpr in [1,1.25,1.5,2]:
            c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
            pg=c.new_page();attach(pg);field(pg,"u","0,50")
            ok=pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('svg')].every(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0)")
            if w>=881:ok=ok and visible(pg) and pg.evaluate("()=>document.documentElement.scrollHeight<=innerHeight+2&&document.querySelector('.right').getBoundingClientRect().bottom<=document.querySelector('footer').getBoundingClientRect().top")
            check(f"Layout {w}×{h} DPR {dpr}",ok)
            if (w,h,dpr) in [(1920,1080,1),(1366,768,1.25),(1024,768,1.5),(1000,660,2),(390,844,2)]:shot(pg,f"EW07_HTML_Layout_{w}x{h}_dpr{dpr}.png")
            c.close()
    b.close()
check("Keine JavaScript-/Konsolenfehler",not errors and not warnings,[errors,warnings])
check("Keine Netzwerkzugriffe",all(x.startswith("file:") for x in requests),set(requests))
(here/"html-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True);assert all(r["passed"] for r in results)
