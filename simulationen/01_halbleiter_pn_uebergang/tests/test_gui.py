"""Actual Tk interactions and screenshots (Windows or Xvfb)."""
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
    assert c,s;checks.append(s);print("OK",s,flush=True)
def flush(n=4):
    for _ in range(n):r.update();time.sleep(.025)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def pump(t):
    r.after(round(1000*t),r.quit);r.mainloop()
def enter(k,v):
    a.entries[k].focus_force();a.entries[k].delete(0,'end');a.entries[k].insert(0,v);a.entries[k].event_generate('<Return>');flush()
def choose(v):
    a.mode_box.set(v);a.mode_box.event_generate("<<ComboboxSelected>>");flush()
def descendants(w):
    yield w
    for ch in w.winfo_children():yield from descendants(ch)
def ioncoords():
    return [p.get_xy().copy() for p in a.top.patches if isinstance(p,Polygon)]
def disabled(w):return 'disabled' in str(w.cget('state'))
def fit():
    widgets=[a.btn_run,a.btn_reset,a.mode_box,*a.preset_buttons,*a.entries.values(),*a.scales.values()]
    check("Bedienelemente vollständig sichtbar",all(w.winfo_ismapped() and w.winfo_rootx()+w.winfo_width()<=r.winfo_rootx()+r.winfo_width() and w.winfo_rooty()+w.winfo_height()<=r.winfo_rooty()+r.winfo_height() for w in widgets))
    check("MathText-Labels vollständig sichtbar",all(w._math_image.width()<=w.winfo_width()+2 for w in descendants(r) if isinstance(w,m.MathLabel)))
    rr=a.canvas.get_renderer()
    check("Diagrammfläche vollständig im Fenster",a.canvas.get_tk_widget().winfo_rootx()+a.canvas.get_tk_widget().winfo_width()<=r.winfo_rootx()+r.winfo_width() and a.canvas.get_tk_widget().winfo_rooty()+a.canvas.get_tk_widget().winfo_height()<=r.winfo_rooty()+r.winfo_height())
    check("Achsenbeschriftungen vollständig",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.lo,a.ro)))
    check("Diagrammtitel und Schaubildbeschriftungen vollständig",all(t.get_window_extent(rr).x0>=0 and t.get_window_extent(rr).x1<=a.fig.bbox.width+1 and t.get_window_extent(rr).y0>=0 and t.get_window_extent(rr).y1<=a.fig.bbox.height+1 for t in a.top.texts+[a.lo._left_title,a.ro._left_title]))
    check("Interpretation vollständig",a.hint_label.winfo_height()>=a.hint_label.winfo_reqheight() and a.hint_label.winfo_rooty()+a.hint_label.winfo_height()<=r.winfo_rooty()+r.winfo_height())
flush();check("Startfenster",r.winfo_width()>=1300 and r.winfo_height()>=700)
check("Eigenleitung und Anfangswerte",a.p==m.DEFAULT and a.p.carriers()==(1e10,1e10))
check("Nur relevante Regler aktiv",disabled(a.entries["doping"]) and disabled(a.entries["voltage"]) and not disabled(a.entries["temp"]))
fit();shot("EW01_Eigenleitung_1366x768.png")
enter("temp","350");check("Temperatur direkt synchron und zunehmende Eigendichte",a.p.temp==350 and a.scales["temp"].get()==350 and a.p.ni>m.DEFAULT.ni)
enter("temp","0");check("Ungültige Temperatur abgefangen",a.p.temp==350 and "Ungültige" in a.status.get())
a.scales["temp"].set(300);flush();check("Temperaturregler synchron",a.p.temp==300 and a.vars["temp"].get()=="300")
choose(m.MODES[1]);check("n-Dotierung aktiviert, Donator-Ionen, Mehrheitselektronen",a.p.mode==m.MODES[1] and not disabled(a.entries["doping"]) and disabled(a.entries["voltage"]) and a.p.carriers()[0]>a.p.carriers()[1] and len(ioncoords())>=3)
enter("doping","2,5");check("Dotierstoffdichte direkt synchron",a.p.doping==2.5 and abs(10**a.scales["doping"].get()-2.5)<1e-10)
a.scales["doping"].set(0);flush();check("Logarithmischer Regler synchron",a.p.doping==1 and a.vars["doping"].get()=="1")
coords=ioncoords();a.btn_run.invoke();pump(.45);a.btn_run.invoke();flush()
check("Animation läuft und ortsfeste Ionen unverändert",a.phase>0 and not a.running and all(np.array_equal(x,y) for x,y in zip(coords,ioncoords())))
phase=a.phase;pump(.25);check("Pause hält Animation an",a.phase==phase)
enter("tempo","1,5");check("Tempo direkt synchron",a.tempo==1.5)
a.scales["tempo"].set(1);flush();check("Temposchieberegler synchron",a.tempo==1 and a.vars["tempo"].get()=="1")
shot("EW01_n_Dotierung_1366x768.png")
choose(m.MODES[2]);check("p-Dotierung aktiviert, Mehrheitlöcher",a.p.mode==m.MODES[2] and a.p.carriers()[1]>a.p.carriers()[0] and len(ioncoords())>=3)
shot("EW01_p_Dotierung_1366x768.png")
choose(m.MODES[3]);check("pn-Übergang: Spannung und Presets aktiviert",a.p.mode==m.MODES[3] and not disabled(a.entries["voltage"]) and all(not disabled(b) for b in a.preset_buttons))
check("Gleichgewicht: n links, p rechts, I=0 und Gegenfeld",a.p.voltage==0 and any("n-dotiert" in t.get_text() and t.get_position()[0]<5 for t in a.top.texts) and any("p-dotiert" in t.get_text() and t.get_position()[0]>5 for t in a.top.texts) and any("I=0" in t.get_text() for t in a.top.texts))
w0=a.p.width;fixed=ioncoords();shot("EW01_pn_Gleichgewicht_1366x768.png")
a.preset_buttons[0].invoke();flush();wr=a.p.width
check("Sperrrichtung: breitere Zone, korrekte Polarität, Minderheitsträger",a.p.voltage==-1 and wr>w0 and "Minderheit" in a.hint.get() and a.vars["voltage"].get()=="−1")
check("Ionen bei Sperrspannung ortsfest",len(fixed)==len(ioncoords()) and all(np.array_equal(x,y) for x,y in zip(fixed,ioncoords())))
shot("EW01_pn_Sperrrichtung_1366x768.png")
a.preset_buttons[2].invoke();flush();wf=a.p.width
check("Durchlassrichtung: kleinere Zone und korrekte technische Richtung",a.p.voltage==.25 and wf<w0 and "von p nach n" in a.hint.get())
check("Ionen bei Durchlassspannung ortsfest",all(np.array_equal(x,y) for x,y in zip(fixed,ioncoords())))
shot("EW01_pn_Durchlass_1366x768.png")
enter("voltage","−0,5");check("Spannung direkt synchron",a.p.voltage==-.5 and abs(a.scales["voltage"].get()+.5)<1e-10)
enter("voltage","2");check("Ungültige Spannung abgefangen",a.p.voltage==-.5 and "Ungültige" in a.status.get())
a.scales["voltage"].set(.1);flush();check("Spannungsregler synchron",a.p.voltage==.1 and a.vars["voltage"].get()=="0,1")
a.preset_buttons[1].invoke();flush();check("Preset 0 V",a.p.voltage==0)
r.geometry("1000x660+10+10");flush();fit();shot("EW01_pn_Gleichgewicht_1000x660.png")
choose(m.MODES[1]);fit();shot("EW01_n_Dotierung_1000x660.png")
choose(m.MODES[2]);fit();shot("EW01_p_Dotierung_1000x660.png")
choose(m.MODES[3]);a.preset_buttons[2].invoke();flush();fit();shot("EW01_pn_Durchlass_1000x660.png")
a.preset_buttons[0].invoke();flush();fit();shot("EW01_pn_Sperrrichtung_1000x660.png")
choose(m.MODES[0]);fit();shot("EW01_Eigenleitung_1000x660.png")
a.btn_reset.invoke();flush();check("Vollständiger Startwerte-Reset",a.p==m.DEFAULT and a.tempo==1 and a.phase==0 and not a.running and disabled(a.entries["voltage"]))
check("Keine GUI Callback-Ausnahmen",not errors)
print(f"RESULT {len(checks)}/{len(checks)}",flush=True);a.close()
