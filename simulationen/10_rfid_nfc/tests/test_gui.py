"""Actual Tk interactions and screenshots (Windows or Xvfb)."""
import time,importlib.util,sys
from pathlib import Path
import tkinter as tk
import numpy as np
from PIL import ImageGrab
here=Path(__file__).parent
src=next(x for x in (here/'10_RFID_NFC.py',here.parent/'rfid_nfc.py',here.parent/'10_RFID_NFC.py',here/'rfid_nfc.py') if x.exists())
spec=importlib.util.spec_from_file_location('ew10_gui',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
r=tk.Tk();errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(r)
checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def flush(n=4):
    for _ in range(n):r.update();time.sleep(.025)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def pump(t):
    r.after(round(1000*t),r.quit);r.mainloop()
def enter(k,v):
    a.entries[k].focus_force();a.entries[k].delete(0,'end');a.entries[k].insert(0,v);a.entries[k].event_generate('<Return>');flush()
def choose(box,v):
    box.set(v);box.event_generate("<<ComboboxSelected>>");flush()
def descendants(w):
    yield w
    for ch in w.winfo_children():yield from descendants(ch)
def fit():
    widgets=[a.btn_run,a.btn_rewind,a.btn_reset,a.btn_resonance,a.mod_check,a.on_check,*a.entries.values(),*a.scales.values()]
    if a.modulate.get():widgets.extend([a.seq_label,a.seq_box])
    check("Bedienelemente vollständig sichtbar",all(w.winfo_ismapped() and w.winfo_rootx()+w.winfo_width()<=r.winfo_rootx()+r.winfo_width() and w.winfo_rooty()+w.winfo_height()<=r.winfo_rooty()+r.winfo_height() for w in widgets))
    check("MathText-Labels vollständig sichtbar",all(w._math_image.width()<=w.winfo_width()+2 for w in descendants(r) if isinstance(w,m.MathLabel)))
    rr=a.canvas.get_renderer()
    check("Diagrammfläche vollständig im Fenster",a.canvas.get_tk_widget().winfo_rootx()+a.canvas.get_tk_widget().winfo_width()<=r.winfo_rootx()+r.winfo_width() and a.canvas.get_tk_widget().winfo_rooty()+a.canvas.get_tk_widget().winfo_height()<=r.winfo_rooty()+r.winfo_height())
    check("Achsenbeschriftungen und Legenden vollständig",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 and (ax.get_legend() is None or ax.get_legend().get_window_extent(rr).x1<=a.fig.bbox.width+1) for ax in (a.curI,a.curU,a.low)))
    check("Interpretation vollständig",a.note_label.winfo_height()>=a.note_label.winfo_reqheight() and a.note_label.winfo_rooty()+a.note_label.winfo_height()<=r.winfo_rooty()+r.winfo_height())
    coil=next(x for x in a.top.texts if x.get_text()==r"$L_2$");load=next(x for x in a.top.texts if "R_2+" in x.get_text());check("Spulen- und Lastbeschriftung ohne Überlappung",not coil.get_window_extent(rr).overlaps(load.get_window_extent(rr)))
def set_cycles(c):
    a.clock.running=False;a.clock.cycles=c;a.draw();flush()
r.geometry("1366x768+10+10");flush();check("Startfenster",r.winfo_width()==1366 and r.winfo_height()==768)
check("Startwerte und Anfangskurve",a.p==m.DEFAULT and a.clock.cycles==0 and max(a.curI.lines[0].get_xdata())==0 and not a.modulate.get() and not a.seq_box.winfo_ismapped() and not a.seq_label.winfo_ismapped())
check("Keine Bit-Komponenten oder Bit-Hinweise in Standardansicht",not a.modulate.get() and "Leistungsbilanz" in a.panel.cget("text") and "Leistungsbilanz" in a.low._left_title.get_text() and "Bit" not in a.note.get());fit();shot("EW10_Start_1366x768.png")
enter("distance","4,2");check("Abstand direkt synchron",a.p.distance==4.2 and abs(a.scales["distance"].get()-4.2)<1e-8)
enter("angle","45");check("Winkel direkt synchron",a.p.angle==45 and a.scales["angle"].get()==45)
enter("f0","15,5");check("Abstimmung direkt synchron",a.p.f0==15.5 and a.scales["f0"].get()==15.5)
enter("load","8,5");check("Last direkt synchron",a.p.load==8.5 and a.scales["load"].get()==8.5)
enter("tempo","1,5");check("Tempo direkt synchron",a.tempo==1.5)
enter("angle","120");check("Ungültige Eingabe abgefangen",a.p.angle==45 and "Ungültige" in a.status.get())
for k,v in (("distance",2),("angle",0),("f0",13),("load",6),("tempo",2)):
    a.scales[k].set(v);flush();check("Regler "+k+" synchron",abs(float(a.vars[k].get().replace(",","."))-v)<1e-8)
a.btn_resonance.invoke();flush();check("Abstimmen stellt 13,56 MHz ein",a.p.f0==13.56 and a.vars["f0"].get()=="13,56")
a.btn_run.invoke();pump(.65);a.btn_run.invoke();flush();t=a.clock.cycles
check("Reale HF-Animation und progressive Kurven",t>0 and not a.clock.running and max(a.curI.lines[0].get_xdata())>0 and len(a.curI.lines[0].get_xdata())>20)
pump(.25);check("Pause hält Zeit",a.clock.cycles==t)
enter("tempo","1");check("Tempoänderung lässt Zeit unverändert",a.clock.cycles==t)
a.btn_run.invoke();pump(.4);a.btn_run.invoke();flush();check("Fortsetzen",a.clock.cycles>t)
set_cycles(3.5);shot("EW10_Energie_1366x768.png")
a.on_check.invoke();flush();check("Sender aus, keine Lastleistung",not a.p.active and m.solve(a.p).PL==0 and a.clock.cycles==0)
a.on_check.invoke();flush();check("Sender ein",a.p.active)
enter("angle","90");check("Orthogonale Modellspulen: keine Kopplung",a.p.k==0 and m.solve(a.p).PL==0)
set_cycles(3.5);shot("EW10_Entkoppelt_1366x768.png")
enter("angle","0");enter("f0","18");check("Verstimmung reduziert Lastleistung",m.solve(a.p).PL<m.solve(m.Params(a.p.distance,a.p.angle,13.56,a.p.load)).PL)
a.btn_resonance.invoke();flush();a.btn_rewind.invoke();flush();check("Zum Anfang behält Parameter",a.p.f0==13.56 and a.clock.cycles==0)
a.mod_check.invoke();flush();check("Optionaler Lastmodulationsbereich aktiviert",a.p.mode==m.MODES[1] and a.modulate.get() and a.seq_box.winfo_ismapped() and a.seq_label.winfo_ismapped() and str(a.seq_box.cget("state"))=="readonly" and "Lastmodulation" in a.panel.cget("text"))
check("Erklärung benennt frei erfundene Bits, beide Lasten, Rückinformation und kein Protokoll",all(x in a.note.get() for x in ["Frei erfundene Bits","0 = Grundlast","1 = doppelte Last","Sender erkennt","Kein echtes RFID-/NFC-Protokoll"]))
check("Erste Last1 tatsächlich angezeigt",m.solve(a.p,int(a.p.sequence[0])).RL==2*a.p.load and any("2R_" in tx.get_text() for tx in a.top.texts));shot("EW10_Lastmodulation_Start_1366x768.png")
choose(a.seq_box,m.SEQUENCES[1]);check("Beispielfolge gewählt",a.p.sequence==m.SEQUENCES[1] and a.clock.cycles==0)
check("Erste Last0 tatsächlich angezeigt",m.solve(a.p,0).RL==a.p.load and not any("2R_" in tx.get_text() for tx in a.top.texts))
enter("tempo","2");a.btn_run.invoke();pump(4.5);a.btn_run.invoke();flush();check("Realer Ablauf über Bitgrenze",a.clock.completed(a.p)>=1 and not a.clock.running)
set_cycles(a.p.total_cycles);check("Modellfolge vollständig gelesen",m.sample_bits(a.p,6)[1]==a.p.sequence and a.low._right_title.get_text().find(a.p.sequence)>=0)
shot("EW10_Lastmodulation_1366x768.png")
if r.winfo_screenwidth()>=1600 and r.winfo_screenheight()>=900:
    r.geometry("1600x900+10+10");flush();fit();shot("EW10_Lastmodulation_1600x900.png")
    r.geometry("1366x768+10+10");flush()
enter("angle","90");set_cycles(a.p.total_cycles);check("Kein Kontrast bei M=0",m.sample_bits(a.p,6)[1]=="–"*6 and "–"*6 in a.low._right_title.get_text() and "Kein unterscheidbares Signal" in a.note.get())
r.geometry("1000x660+10+10");flush();fit();check("Kompaktes Fenster auch ohne Rücksignal vollständig",not a.p.k and "Kein unterscheidbares Signal" in a.note.get())
enter("angle","0");set_cycles(a.p.total_cycles);fit();shot("EW10_Lastmodulation_1000x660.png")
a.mod_check.invoke();flush();check("Abwählen blendet Zusatzbereich und Beispielfolge aus, stellt Leistungsbilanz her",not a.modulate.get() and not a.seq_box.winfo_ismapped() and not a.seq_label.winfo_ismapped() and a.p.mode==m.MODES[0] and "Leistungsbilanz" in a.low._left_title.get_text() and "Bit" not in a.note.get() and a.p.sequence==m.SEQUENCES[1]);set_cycles(3.5);fit();shot("EW10_Energie_1000x660.png")
if r.winfo_screenwidth()>=1600 and r.winfo_screenheight()>=900:
    r.geometry("1600x900+10+10");flush();fit();shot("EW10_Energie_1600x900.png")
set_cycles(a.p.total_cycles-.2);a.btn_run.invoke();pump(.5);flush();check("Versuchsende stoppt automatisch",not a.clock.running and a.clock.cycles==a.p.total_cycles and "beendet" in a.status.get())
a.btn_run.invoke();pump(.2);a.btn_run.invoke();flush();check("Start nach Ende beginnt neu",a.clock.cycles<a.p.total_cycles)
a.btn_reset.invoke();flush();check("Vollständiger Startwerte-Reset",a.p==m.DEFAULT and a.tempo==1 and a.clock.cycles==0 and not a.clock.running and not a.modulate.get() and not a.seq_box.winfo_ismapped() and not a.seq_label.winfo_ismapped())
check("Keine GUI Callback-Ausnahmen",not errors)
print(f"RESULT {len(checks)}/{len(checks)}",flush=True);a.close()
