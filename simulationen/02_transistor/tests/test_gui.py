import sys,pathlib,time,tkinter as tk,_tkinter,json
import numpy as np
from PIL import ImageGrab
here=pathlib.Path(__file__).parent;sys.path.insert(0,str(here.parent))
import transistor as m
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(root)
def flush(n=2):
    for _ in range(n):root.update();time.sleep(.02)
results=[]
def check(name,ok,details=""):
    results.append(dict(name=name,passed=bool(ok),details=str(details)));print("OK" if ok else "FAIL",name,details,flush=True)
def enter(k,value):
    e=a.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(value));e.event_generate("<Return>");flush()
def near(x,y,tol=1e-8):return bool(np.allclose(x,y,atol=tol,rtol=tol))
def shot(name):
    flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def scene_click(ax,x,y):
    px,py=ax.transData.transform((x,y));w=a.canvas.get_tk_widget();w.event_generate("<ButtonPress-1>",x=int(px),y=int(w.winfo_height()-py));w.event_generate("<ButtonRelease-1>",x=int(px),y=int(w.winfo_height()-py));flush()
def colors_arrows():
    return [p for p in a.circuit.patches if isinstance(p,m.FancyArrowPatch)]
flush()
check("Startwerte und Sperrbereich",a.p==m.DEFAULT and a.region.get()=="Sperrbereich")
check("Nur Symbol- und Spannungspfeil bei Sperre",len(colors_arrows())==2)
a.canvas.draw();check("Grafik nach Initialisierung innerhalb Canvas",a.iax.bbox.x1<a.canvas.get_tk_widget().winfo_width() and a.uax.bbox.x1<a.canvas.get_tk_widget().winfo_width(),(a.iax.bbox.x1,a.canvas.get_tk_widget().winfo_width()));shot("EW02_Sperre_1366x768.png")
a.amp.invoke();flush();d=m.model(a.p)
check("Verstärker-Arbeitspunkt aktiv",d.region=="Aktiver Bereich" and near(d.ic,2.4) and near(d.uce,2.6))
check("Fünf Pfeile bei Leitung",len(colors_arrows())==5)
check("Stromrichtung B aufwärts, C und E abwärts",[tuple(x._posA_posB) for x in colors_arrows()[2:]]==[((1.13,3.15),(1.13,4.58)),((7.71,9.12),(7.71,7.80)),((7.30,3.12),(7.30,1.66))])
shot("EW02_Aktiv_1366x768.png")
a.flow.invoke();flush()
check("Elektronenfluss kehrt drei Strompfeile um",[tuple(x._posA_posB) for x in colors_arrows()[2:]]==[((1.13,4.58),(1.13,3.15)),((7.71,7.80),(7.71,9.12)),((7.30,1.66),(7.30,3.12))])
check("npn-Schaltsymbol und Spannungsrichtung unverändert",colors_arrows()[0]._posA_posB==[(6.12,4.25),(6.92,3.69)] and colors_arrows()[1]._posA_posB==[(8.1,7.42),(8.1,3.25)])
a.flow.invoke();flush();a.on.invoke();flush();d=m.model(a.p)
check("Schalten erreicht Sättigung",d.region=="Sättigung" and near(d.ic,4.8) and near(d.uce,.2))
shot("EW02_Saettigung_1366x768.png")
a.off.invoke();flush();check("Sperren schaltet Strom aus",a.p.Uin==0 and m.model(a.p).ic==0)
enter("Uin","0,900");check("Eingang Dezimalkomma und Regler",near(a.p.Uin,.9) and near(a.scales["Uin"].get(),.9))
enter("Rb","20,0");check("Basiswiderstand Eingabe",near(a.p.Rb,20) and near(m.model(a.p).ib,.01))
a.scales["Rc"].set(2);flush();check("Lastregler synchron",near(a.p.Rc,2) and a.vars["Rc"].get()=="2,00")
enter("beta","200");check("Stromverstärkung Eingabe",a.p.beta==200)
enter("Ucc","8,0");check("Versorgung",a.p.Ucc==8)
enter("Ucc","nan");check("Ungültige Eingabe verworfen",a.p.Ucc==8)
enter("Rc","-5");check("Untergrenze",a.p.Rc==.1)
enter("beta","5000");check("Obergrenze",a.p.beta==300)
a.rangecheck.invoke();flush();check("Kennlinie über 0–10 V",near(a.iax.get_xlim(),[0,10]) and near(a.uax.get_xlim(),[0,10]))
scene_click(a.iax,1.5,2);check("Stromkennlinie anklickbar",abs(a.p.Uin-1.5)<.05)
scene_click(a.uax,3.0,2);check("Spannungskennlinie anklickbar",abs(a.p.Uin-3)<.05)
a.reset_btn.invoke();flush();check("Vollständiger Reset",a.p==m.DEFAULT and not a.fullrange.get() and not a.electrons.get())
enter("Ucc","15");enter("Rb","100");enter("Rc","0,1");enter("beta","20");a.on.invoke();flush()
check("Sättigung außerhalb Eingabebereich klar ausgewiesen",a.p.Uin==10 and a.region.get()=="Aktiver Bereich" and "nicht erreichbar" in a.note.get())
a.reset_btn.invoke();flush();enter("Ucc","2");enter("Rb","1");enter("Rc","5");enter("beta","300");a.amp.invoke();flush()
check("Schmaler aktiver Bereich wird automatisch gezoomt",a.region.get()=="Aktiver Bereich" and a.iax.get_xlim()[1]-a.iax.get_xlim()[0]<.02,a.iax.get_xlim())
a.reset_btn.invoke();flush();a.amp.invoke();flush()
def visible(w):
    x=w.winfo_rootx()-root.winfo_rootx();y=w.winfo_rooty()-root.winfo_rooty()
    return w.winfo_ismapped() and x>=0 and y>=0 and x+w.winfo_width()<=root.winfo_width() and y+w.winfo_height()<=root.winfo_height()
for w,h in [(1000,660),(1920,1080)]:
    root.geometry(f"{w}x{h}+0+0");flush(4)
    check(f"Bedienelemente sichtbar {w}×{h}",all(visible(wid) for wid in [*a.entries.values(),*a.scales.values(),a.off,a.on,a.amp,a.reset_btn,a.flow,a.rangecheck]))
    a.canvas.draw();rr=a.fig.canvas.get_renderer();check(f"Legende ohne Überlappung {w}×{h}",not a.iax.get_legend().get_window_extent(rr).overlaps(a.iax.xaxis.label.get_window_extent(rr)) and not a.iax.get_legend().get_window_extent(rr).overlaps(a.uax._left_title.get_window_extent(rr)))
    shot(f"EW02_{w}x{h}.png")
root.geometry("1000x660+0+0");flush(4);enter("Ucc","15");enter("Rb","100");enter("Rc","0,1");enter("beta","20");a.on.invoke();flush();check("Auch bei unerreichbarer Sättigung alle Bedienelemente sichtbar",all(visible(wid) for wid in [*a.entries.values(),*a.scales.values(),a.off,a.on,a.amp,a.reset_btn,a.flow,a.rangecheck]))
check("Keine Callbackfehler",not errors,errors)
a.close();(here/"gui-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True);assert all(r["passed"] for r in results)
