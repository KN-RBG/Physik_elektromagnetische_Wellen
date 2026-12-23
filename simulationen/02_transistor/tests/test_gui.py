import sys,pathlib,time,tkinter as tk,json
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
    px,py=ax.transData.transform((x,y));w=a.canvas.get_tk_widget();w.event_generate("<ButtonPress-1>",x=int(px),y=int(a.fig.bbox.height-py));w.event_generate("<ButtonRelease-1>",x=int(px),y=int(a.fig.bbox.height-py));flush()
def colors_arrows():return [p for p in a.circuit.patches if isinstance(p,m.FancyArrowPatch)]
def mode(name):
    a.modevar.set(name);a.modebox.event_generate("<<ComboboxSelected>>");flush()
def advance(t):
    a.tau=t;a.draw();flush()
root.geometry("1326x722+10+10");flush()
check("Startwerte Schalter: Lampe aus und Sperre",a.mode=="Schalter" and a.p==m.DEFAULT and a.region.get()=="Sperrbereich" and near(a.lamp.get_facecolor()[:3],[1,1,1]))
check("Nur Symbol- und Spannungspfeil bei Sperre",len(colors_arrows())==2)
shot("EW02_Sperre_1366x768.png")
enter("Uin","0,900");d=m.model(a.p);check("Aktiver Bereich mit teilweise leuchtender Lampe",d.region=="Aktiver Bereich" and near(d.ic,2) and near(d.uce,3) and a.lamp.get_facecolor()[2]<1)
check("Fünf Pfeile bei Leitung",len(colors_arrows())==5)
check("Stromrichtung B aufwärts, C und E abwärts",[tuple(x._posA_posB) for x in colors_arrows()[2:]]==[((1.13,3.15),(1.13,4.58)),((7.71,9.12),(7.71,7.80)),((7.30,3.12),(7.30,1.66))])
shot("EW02_Aktiv_1366x768.png")
a.flow.invoke();flush()
check("Elektronenfluss kehrt drei Strompfeile um",[tuple(x._posA_posB) for x in colors_arrows()[2:]]==[((1.13,4.58),(1.13,3.15)),((7.71,7.80),(7.71,9.12)),((7.30,1.66),(7.30,3.12))])
check("npn-Schaltsymbol und Spannungsrichtung unverändert",colors_arrows()[0]._posA_posB==[(6.12,4.25),(6.92,3.69)] and colors_arrows()[1]._posA_posB==[(8.1,7.42),(8.1,3.25)])
a.flow.invoke();flush();a.on.invoke();flush();d=m.model(a.p)
check("Schalten erreicht Sättigung und volle Lampenleistung",d.region=="Sättigung" and near(d.ic,4.8) and near(d.uce,.2) and near(a.lamp.get_facecolor()[2],.18))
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
a.reset_btn.invoke();flush();check("Vollständiger Reset Schalter",a.p==m.DEFAULT and not a.fullrange.get() and not a.electrons.get())
enter("Ucc","15");enter("Rb","100");enter("Rc","0,1");enter("beta","20");a.on.invoke();flush()
check("Sättigung außerhalb Eingabebereich klar ausgewiesen",a.p.Uin==10 and a.region.get()=="Aktiver Bereich" and "nicht erreichbar" in a.note.get())
a.reset_btn.invoke();flush();mode("Verstärker")
check("Verstärkermodus und mittiger Arbeitspunkt",a.mode=="Verstärker" and near(a.p.Uin,.94) and near(m.model(a.p).uce,2.6) and a.entries["amplitude"].winfo_ismapped())
check("Zeitdiagramme beginnen bei null",near(a.signal_data[0],[0,0]))
check("Sinusquelle als Schaltsymbol gezeichnet",sum(isinstance(x,m.Circle) for x in a.circuit.patches)==2)
advance(.75);t,u,out=a.signal_data
check("Sinusverstärkung invertiert −10, korrekt fortschreitend",near(out,2.6-10*(u-.94)) and near(t[-1],.75))
advance(2.3);shot("EW02_Verstaerker_1366x768.png")
enter("amplitude","0,5");advance(.75);t,u,out=a.signal_data
check("Übersteuerung oben/unten, harte Modellgrenzen",near(out.min(),.2,1e-3) and near(out.max(),5,1e-3))
check("Clipping-Zeitanteile angezeigt", "Sperre / Sättigung" in a.note.get() and near(m.clip_fractions(a.p,.5)[0],m.clip_fractions(a.p,.5)[1]))
advance(2.3);shot("EW02_Clipping_1366x768.png")
enter("Uin","0,8");check("Arbeitspunkt einstellbar",near(a.p.Uin,.8) and near(a.scales["Uin"].get(),.8))
a.amp.invoke();flush();check("Arbeitspunkt-Preset wieder mittig",near(a.p.Uin,.94))
enter("amplitude","0");advance(.4);check("Keine Wechselamplitude bei Null",near(a.signal_data[1],a.p.Uin) and near(a.signal_data[2],m.model(a.p).uce))
enter("amplitude","0,1");a.charcheck.invoke();flush();check("Statische Kennlinien im Verstärkermodus wieder verfügbar",a.characteristics.get() and len(a.graph_data)==4)
a.rangecheck.invoke();flush();scene_click(a.uax,.94,3);check("Arbeitspunkt über statische Kennlinie anklickbar",abs(a.p.Uin-.94)<.05)
a.charcheck.invoke();flush();check("Zurück zu Zeitdiagrammen",not a.characteristics.get())
a.phasescale.set(1.3);a.scrub("1.3");flush();check("Phasenregler",near(a.tau,1.3))
a.rewindbtn.invoke();flush();check("Anfang setzt Zeit auf null",a.tau==0)
enter("speed","0,5");a.playbtn.invoke();end=time.monotonic()+5
while time.monotonic()<end and a.tau<.18:root.update();time.sleep(.01)
if a.running:a.playbtn.invoke()
flush();check("Reale Animation und Pause",a.tau>0 and not a.running)
old=a.tau;time.sleep(.12);flush();check("Pause hält Zeit",a.tau==old)
a.playbtn.invoke();end=time.monotonic()+5
while time.monotonic()<end and a.tau<=old:root.update();time.sleep(.01)
if a.running:a.playbtn.invoke()
flush();check("Fortsetzen",a.tau>old)
advance(2.98);a.playbtn.invoke();end=time.monotonic()+5
while a.running and time.monotonic()<end:root.update();time.sleep(.01)
check("Automatisches Ende nach 3 Perioden",not a.running and a.tau==3)
a.playbtn.invoke();check("Neustart beginnt neu",a.tau<1);a.rewindbtn.invoke();flush()
def visible(w):
    x=w.winfo_rootx()-root.winfo_rootx();y=w.winfo_rooty()-root.winfo_rooty()
    return w.winfo_ismapped() and x>=0 and y>=0 and x+w.winfo_width()<=root.winfo_width() and y+w.winfo_height()<=root.winfo_height()-12
for w,h in [(1000,690),(1000,660),(1600,900),(1920,1080)]:
    root.geometry(f"{w}x{h}+0+0");flush(4);advance(.8)
    check(f"Verstärker Steuerelemente sichtbar {w}×{h}",all(visible(wid) for wid in [*a.entries.values(),*a.scales.values(),a.amp,a.reset_btn,a.flow,a.charcheck,a.readlabel,a.notelabel]))
    check(f"Livewerte vollständig {w}×{h}",all(x.winfo_height()>=x._math_image.height() and x.winfo_width()>=x._math_image.width() for x in [a.readlabel,a.notelabel]))
    shot(f"EW02_Verstaerker_{w}x{h}.png")
    if (w,h) in [(1000,660),(1920,1080)]:shot(f"EW02_{w}x{h}.png")
root.geometry("1000x690+10+10");mode("Schalter");a.on.invoke();flush();shot("EW02_Schalter_1000x690.png")
check("Schalter kompakt alle sichtbaren Steuerelemente",all(visible(wid) for wid in [a.off,a.on,a.reset_btn,a.flow,a.rangecheck,a.readlabel,a.notelabel]))
a.reset_btn.invoke();flush();mode("Verstärker");enter("Ucc","2");enter("Rb","1");enter("Rc","5");enter("beta","300");a.amp.invoke();flush();a.charcheck.invoke();flush();check("Schmaler aktiver Bereich wird weiterhin automatisch gezoomt",m.model(a.p).region=="Aktiver Bereich" and a.iax.get_xlim()[1]-a.iax.get_xlim()[0]<.02,a.iax.get_xlim())
a.reset_btn.invoke();flush();check("Vollständiger Reset aller Einstellungen",a.p==m.DEFAULT and a.mode=="Schalter" and not a.electrons.get() and not a.characteristics.get() and a.amplitude==.1 and a.speed==1 and a.tau==0)
check("Keine Callbackfehler",not errors,errors)
a.close();(here/"gui-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True);assert all(r["passed"] for r in results)
