"""Actual Tk interactions and screenshots on virtual or physical desktop."""
import time,importlib.util,sys
from pathlib import Path
import tkinter as tk
import numpy as np
from matplotlib.patches import Polygon
from PIL import ImageGrab
here=Path(__file__).parent
src=next(x for x in (here/'01_Halbleiter_pn_Uebergang.py',here.parent/'halbleiter_pn_uebergang.py',here.parent/'01_Halbleiter_pn_Uebergang.py',here/'halbleiter_pn_uebergang.py') if x.exists())
spec=importlib.util.spec_from_file_location('ew01_gui',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
r=tk.Tk();errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(r)
checks=[]
def check(s,c):
    checks.append(bool(c));print("OK" if c else "FAIL",s,flush=True)
def flush(n=3):
    for _ in range(n):r.update();time.sleep(.035)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name);print("SCREEN",name,w,h,flush=True)
def pump(t):
    r.after(round(1000*t),r.quit);r.mainloop()
def enter(k,v):
    a.entries[k].focus_force();a.entries[k].delete(0,'end');a.entries[k].insert(0,v);a.entries[k].event_generate('<Return>');flush()
def choose(v):
    a.mode_box.set(v);a.mode_box.event_generate("<<ComboboxSelected>>");flush()
def descendants(w):
    yield w
    for ch in w.winfo_children():yield from descendants(ch)
def ioncoords(ax):
    return [p.get_xy().copy() for p in ax.patches if isinstance(p,Polygon)]
def disabled(w):return 'disabled' in str(w.cget('state'))
def fit():
    widgets=[a.btn_run,a.btn_reset,a.btn_begin,a.mode_box,*a.preset_buttons,*a.entries.values(),*a.scales.values()]
    check("Bedienelemente vollständig sichtbar",all(w.winfo_rootx()+w.winfo_width()<=r.winfo_rootx()+r.winfo_width() and w.winfo_rooty()+w.winfo_height()<=r.winfo_rooty()+r.winfo_height() for w in widgets if w.winfo_ismapped()))
    check("MathText-Labels vollständig sichtbar",all(w._math_image.width()<=w.winfo_width()+2 for w in descendants(r) if isinstance(w,m.MathLabel) and w.winfo_ismapped()))
    rr=a.canvas.get_renderer();cw=a.canvas.get_tk_widget()
    check("Diagrammfläche vollständig im Fenster und pixelgenau",cw.winfo_rootx()+cw.winfo_width()<=r.winfo_rootx()+r.winfo_width() and cw.winfo_rooty()+cw.winfo_height()<=r.winfo_rooty()+r.winfo_height() and abs(a.fig.bbox.width-cw.winfo_width())<1 and abs(a.fig.bbox.height-cw.winfo_height())<1)
    check("Diagramm- und Achsenbeschriftungen vollständig",all(ax.get_tightbbox(rr).x0>=-1 and ax.get_tightbbox(rr).x1<=a.fig.bbox.width+1 and ax.get_tightbbox(rr).y0>=-1 and ax.get_tightbbox(rr).y1<=a.fig.bbox.height+1 for ax in (a.top,a.lo,a.ro)))
    check("Interpretation vollständig",a.hint_label.winfo_height()>=a.hint_label.winfo_reqheight() and a.hint_label.winfo_rooty()+a.hint_label.winfo_height()<=r.winfo_rooty()+r.winfo_height())
flush();check("Startfenster",r.winfo_width()>=1300 and r.winfo_height()>=700)
check("pn als Hauptansicht, Anfangswerte und Nullstrom",a.p==m.DEFAULT and a.p.mode==m.MODES[3] and a.p.current==0)
check("Hauptdiagramm und Sperrstrom-Vergrößerung",len(a.top.lines)>=2 and len(a.top.child_axes)==1 and "kennlinie" in a.top.lines[0].get_label().lower())
check("Feld-/Potentialmodell gleichzeitig sichtbar",any("Kathode" in t.get_text() for t in a.lo.texts) and "Potenzialbarriere" in a.ro.get_title(loc="left") and a.p.depletion_valid)
fit();shot("EW01_pn_Gleichgewicht_1366x768.png")
# Preflight the smallest reverse panel before sustained tests.
r.geometry("1000x660+10+10");a.preset_buttons[0].invoke();flush()
check("Kompakter Sperrtext vor Haupttest",a.hint_label.winfo_height()>=a.hint_label.winfo_reqheight())
if not checks[-1]:raise AssertionError((a.hint_label.winfo_height(),a.hint_label.winfo_reqheight()))
r.geometry("1330x722+10+10");a.preset_buttons[1].invoke();flush()
w0=a.p.width;fixed=ioncoords(a.lo)
a.preset_buttons[0].invoke();flush();wr=a.p.width
check("Sperrrichtung: breitere Zone, negativer Sperrstrom",a.p.voltage==-3 and wr>w0 and a.p.current<0 and "Minderheit" in a.hint.get())
check("Ionen bei Sperrspannung ortsfest",len(fixed)==len(ioncoords(a.lo)) and all(np.array_equal(x,y) for x,y in zip(fixed,ioncoords(a.lo))))
check("Nichtnulliger Spannungsabfall im Sperrfall sichtbar","10^" in a.voltage_text(a.p.current*a.p.resistance) and a.voltage_text(a.p.current*a.p.resistance)!="0 V")
check("Negativer Arbeitspunkt und vergrößerter Sperrstrom",a.top.collections[0].get_offsets()[0,0]<0 and a.top.child_axes[0].collections[0].get_offsets()[0,1]<0)
shot("EW01_pn_Sperrrichtung_1366x768.png")
a.preset_buttons[2].invoke();flush()
check("Durchlassrichtung: mA-Strom und begrenzte Last",a.p.voltage==3 and .002<a.p.current<.003 and abs(a.p.diode_voltage+a.p.current*a.p.resistance-3)<1e-10)
check("Keine quantitative RLZ bei hoher Vorwärtsspannung",not a.p.depletion_valid and "qualitativ" in a.read.get() and "schematisch" in a.ro.get_title(loc="left"))
check("Ionen bei Durchlassspannung ortsfest",all(np.array_equal(x,y) for x,y in zip(fixed,ioncoords(a.lo))))
check("Kein Inset-Leck nach mehreren Aktualisierungen",len(a.top.child_axes)==1)
shot("EW01_pn_Durchlass_1366x768.png")
enter("voltage","0,25");check("Kleine Durchlassspannung und gültige quantitative Zone",a.p.voltage==.25 and a.p.depletion_valid and a.p.width<w0)
a.profile_view.set(True);a.profile_box.invoke();flush()
# invoke toggles previous value to False; click again to enable
if not a.profile_view.get():a.profile_box.invoke();flush()
check("Ursprüngliche Ladungs- und Feldprofile erhalten",a.profile_view.get() and "Raumladungsdichte" in a.lo.get_title(loc="left") and len(a.lo.lines)>0 and "Elektrisches Feld" in a.ro.get_title(loc="left"))
shot("EW01_Feldprofile_1366x768.png")
a.preset_buttons[2].invoke();flush();check("Profile bei hoher Vorwärtsspannung unterdrückt",not a.lo.axison and not a.ro.axison and any("nicht quantitativ" in t.get_text() for t in a.lo.texts))
a.profile_box.invoke();flush();check("Hauptansicht zurück",not a.profile_view.get() and "Potenzialbarriere" in a.ro.get_title(loc="left"))
enter("voltage","−0,5");check("Spannung direkt synchron",a.p.voltage==-.5 and abs(a.scales["voltage"].get()+.5)<1e-10)
enter("voltage","6");check("Ungültige Spannung abgefangen",a.p.voltage==-.5 and "Ungültige" in a.status.get())
a.scales["voltage"].set(.1);flush();check("Spannungsregler synchron",a.p.voltage==.1 and a.vars["voltage"].get()=="0,1")
enter("resistance","2200");check("Lastregler und Zahl synchron",a.p.resistance==2200 and abs(10**a.scales["resistance"].get()-2200)<1e-8)
a.scales["resistance"].set(3);flush();check("Logarithmischer Lastregler",a.p.resistance==1000)
a.preset_buttons[2].invoke();flush();i1=a.p.current
enter("resistance","100");check("Kleinere Last, größerer Strom",a.p.current>i1)
a.preset_buttons[1].invoke();flush();check("Preset 0 V",a.p.voltage==0 and a.p.current==0)
enter("temp","250");enter("doping","10");a.preset_buttons[0].invoke();flush()
check("Kalter Sperrstrom in fA sichtbar",a.top.child_axes[0].get_ylabel().endswith("fA") and a.p.current<0)
shot("EW01_Sperrstrom_fA_1366x768.png")
enter("temp","300");enter("doping","1");a.preset_buttons[1].invoke();flush()
choose(m.MODES[0]);check("Eigenleitung und Anfangsdichte",a.p.mode==m.MODES[0] and a.p.carriers()==(1e10,1e10))
check("Nur relevante Regler aktiv",disabled(a.entries["doping"]) and disabled(a.entries["voltage"]) and not disabled(a.entries["temp"]))
fit();shot("EW01_Eigenleitung_1366x768.png")
enter("temp","350");check("Temperatur direkt synchron und zunehmende Eigendichte",a.p.temp==350 and a.scales["temp"].get()==350 and a.p.ni>m.DEFAULT.ni)
enter("temp","0");check("Ungültige Temperatur abgefangen",a.p.temp==350 and "Ungültige" in a.status.get())
a.scales["temp"].set(300);flush();check("Temperaturregler synchron",a.p.temp==300 and a.vars["temp"].get()=="300")
choose(m.MODES[1]);check("n-Dotierung aktiviert, Donator-Ionen, Mehrheitselektronen",a.p.mode==m.MODES[1] and not disabled(a.entries["doping"]) and disabled(a.entries["voltage"]) and a.p.carriers()[0]>a.p.carriers()[1] and len(ioncoords(a.top))>=3)
enter("doping","2,5");check("Dotierstoffdichte direkt synchron",a.p.doping==2.5 and abs(10**a.scales["doping"].get()-2.5)<1e-10)
a.scales["doping"].set(0);flush();check("Logarithmischer Regler synchron",a.p.doping==1 and a.vars["doping"].get()=="1")
coords=ioncoords(a.top);a.btn_run.invoke();pump(.6);a.btn_run.invoke();flush()
check("Animation läuft und ortsfeste Ionen unverändert",a.phase>0 and not a.running and all(np.array_equal(x,y) for x,y in zip(coords,ioncoords(a.top))))
phase=a.phase;pump(.25);check("Pause hält Animation an",a.phase==phase)
enter("tempo","1,5");check("Tempo direkt synchron",a.tempo==1.5)
a.scales["tempo"].set(1);flush();check("Temposchieberegler synchron",a.tempo==1 and a.vars["tempo"].get()=="1")
shot("EW01_n_Dotierung_1366x768.png")
choose(m.MODES[2]);check("p-Dotierung aktiviert, Mehrheitlöcher",a.p.mode==m.MODES[2] and a.p.carriers()[1]>a.p.carriers()[0] and len(ioncoords(a.top))>=3)
shot("EW01_p_Dotierung_1366x768.png")
choose(m.MODES[4]);check("Gleichrichter: neue Regler und Startzeit",a.p.mode==m.MODES[4] and a.progress==0 and a.entries["amplitude"].winfo_ismapped() and a.entries["progress"].winfo_ismapped() and not a.entries["voltage"].winfo_ismapped())
check("Progressiver Beginn",len(a.top.lines[0].get_xdata())==1)
enter("amplitude","3,5");check("Amplitude synchron",a.p.amplitude==3.5 and a.scales["amplitude"].get()==3.5)
enter("resistance","1000");enter("progress","25");check("Positive Halbwelle",a.progress==25 and a.top.lines[1].get_ydata()[-1]>2)
shot("EW01_Gleichrichter_Positiv_1366x768.png")
enter("progress","75");check("Negative Halbwelle nur Sperrstrom",a.progress==75 and a.top.lines[0].get_ydata()[-1]<-3 and abs(a.top.lines[1].get_ydata()[-1])<1e-5)
shot("EW01_Gleichrichter_Negativ_1366x768.png")
a.btn_run.invoke();pump(.7);a.btn_run.invoke();flush();check("Gleichrichter Animation und Pause",a.progress>75 and not a.running)
a.btn_begin.invoke();flush();check("Gleichrichter Anfang",a.progress==0 and not a.running and len(a.top.lines[0].get_xdata())==1)
enter("progress","199");a.btn_run.invoke();pump(.7);flush();check("Gleichrichter stoppt am Ende",a.progress==200 and not a.running)
enter("amplitude","0");check("Nullamplitude ergibt Nullausgang",np.all(a.top.lines[1].get_ydata()==0))
enter("amplitude","3");enter("progress","175")
fit();shot("EW01_Gleichrichter_1366x768.png")
r.geometry("1000x660+10+10");flush();fit();shot("EW01_Gleichrichter_1000x660.png")
for mode,name in ((m.MODES[0],"Eigenleitung"),(m.MODES[1],"n_Dotierung"),(m.MODES[2],"p_Dotierung")):
    choose(mode);fit();shot("EW01_"+name+"_1000x660.png")
choose(m.MODES[3]);a.preset_buttons[1].invoke();flush();fit();shot("EW01_pn_Gleichgewicht_1000x660.png")
a.preset_buttons[2].invoke();flush();fit();shot("EW01_pn_Durchlass_1000x660.png")
a.preset_buttons[0].invoke();flush();fit();shot("EW01_pn_Sperrrichtung_1000x660.png")
r.geometry("1600x900+10+10");a.preset_buttons[2].invoke();flush();fit();shot("EW01_pn_Durchlass_1600x900.png")
choose(m.MODES[4]);enter("progress","175");fit();shot("EW01_Gleichrichter_1600x900.png")
a.btn_reset.invoke();flush();check("Vollständiger Startwerte-Reset",a.p==m.DEFAULT and a.tempo==1 and a.phase==0 and a.progress==0 and not a.running and not disabled(a.entries["voltage"]))
check("Keine GUI Callback-Ausnahmen",not errors);print("ERRORS",errors,flush=True)
print(f"RESULT {sum(checks)}/{len(checks)}",flush=True);a.close()
assert all(checks)
