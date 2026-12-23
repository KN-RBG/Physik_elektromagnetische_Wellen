"""Tk/X11 regression and actual window captures."""
from pathlib import Path
import importlib.util,sys,time,os,tkinter as tk,math
from PIL import ImageGrab
import numpy as np
here=Path(__file__).parent
src=here/'03_Rueckkopplung.py'
if not src.exists():src=here.parent/'rueckkopplung.py'
spec=importlib.util.spec_from_file_location('ew03',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val))
app=m.App(root);root.update()
checks=[]
def check(name,condition):
    checks.append((name,bool(condition)));print('OK' if condition else 'FAIL',name,flush=True)
def pump(sec=.08):
    stop=time.monotonic()+sec
    while time.monotonic()<stop:root.update();time.sleep(.01)
    root.update()
def shot(name):
    pump(.25);check('Diagramm vollständig im Fenster: '+name, abs(app.figure.bbox.width-app.canvas.get_tk_widget().winfo_width())<1.1 and app.axi.bbox.x1<app.canvas.get_tk_widget().winfo_width());im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def ent(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(v));root.update();e.event_generate('<Return>');root.update()
def tm(t):app.timescale.set(t);pump()
def widgets(w):
    for x in w.winfo_children():yield x;yield from widgets(x)
check('Start und Defaultwerte',app.p==m.Params() and app.t==0)
check('MathText-Labels und gemeinsame UI-Schrift',all(w._math_image.width()>0 for w in widgets(root) if isinstance(w,m.MathLabel)) and all(m.UI_FONT in str(w.cget('font')) for w in app.entries.values()))
check('Zeitkurven starten beim ersten Datenpunkt',all(len(l.get_xdata())==1 for l in app.lines.values()))
check('Anfangsphase: positive Induktion, Transistor leitend',app.gatepath.get_alpha()>0 and app.gatetext.get_text()=="Transistor leitet")
shot('EW03_Start_1320x716.png')
for key,v,target in (('L','30',30),('C','0,75',.75),('R','25',25),('gain','1,8',1.8),('tempo','1,3',1.3)):
    ent(key,v);check('Zahleingabe synchron: '+key,math.isclose(getattr(app.p,key),target) and math.isclose(app.vars[key].get(),target))
for key,v in (('L',20.),('C',.5),('R',20.),('gain',2.5),('tempo',1.)):
    app.scales[key].set(v);pump(.035);check('Schieberegler synchron: '+key,math.isclose(getattr(app.p,key),v) and math.isclose(m.parse(app.entries[key].get()),v))
ent('C','0');check('Ungültiger Wert bleibt unverändert',app.p.C==.5 and bool(app.status.cget('text')))
ent('C','nan');check('NaN abgewiesen',app.p.C==.5 and bool(app.status.cget('text')))
app.resetbut.invoke();pump()
app.play.invoke();pump(.2);check('Start und echter Fortschritt',app.running and app.t>0)
check('Nur bis aktuelle Zeit aufgebaut',all(len(l.get_xdata())==int(round(app.t*m.NS))+1 for l in app.lines.values()))
app.play.invoke();t=app.t;pump(.12);check('Pause hält Zeit',not app.running and app.t==t)
tm(13.0);check('Zeitregler und gespeicherte Energie',app.t==13 and abs(app.lines['e'].get_ydata()[-1]-app.s['e'][13*m.NS])<1e-12)
check('Alle Leistungs- und Arbeitswerte sichtbar',all(k in app.readvar.get() for k in ('P_R','W_R',r'P_\mathrm{zu}',r'W_\mathrm{ab}',r'I_\mathrm{zu}')))
shot('EW03_Mitkopplung_1320x716.png')
app.zoombut.invoke();pump();check('Phasenansicht zeigt die letzten zwei idealen Perioden',near:=abs(np.diff(app.axu.get_xlim())[0]-2*app.p.period*1000)<1e-8 and app.axu.get_xlim()==app.axe.get_xlim())
shot('EW03_Phase_1320x716.png');app.zoombut.invoke()
old=app.t;ent('tempo','0,5');check('Tempoänderung lässt Phase unverändert',app.p.tempo==.5 and app.t==old)
app.modebuttons['tap'].invoke();pump();check('Dreipunkt-Prinzipschaltbild und Phase bleiben',app.p.mode=='tap' and app.t==old and 'Dreipunkt' in app.circuit.get_title(loc='left'))
shot('EW03_Dreipunkt_1320x716.png')
app.polbuttons[0].invoke();pump();check('Ohne Rückkopplung startet bei null und schaltet Speisestrom ab',app.p.polarity==0 and app.t==0 and np.all(app.s['ifb']==0))
tm(10);shot('EW03_Ohne_Rueckkopplung_1320x716.png')
app.polbuttons[-1].invoke();pump();check('Gegenkopplung startet bei null und ist netto dämpfend',app.p.polarity==-1 and app.t==0 and app.s['wout'][-1]>app.s['win'][-1])
tm(10);shot('EW03_Gegenkopplung_1320x716.png')
root.geometry('1800x950');pump(.2);app.resetbut.invoke();tm(13.25);shot('EW03_Mitkopplung_1800x950.png')
tm(m.CYCLES-.04);ent('tempo','2');app.play.invoke();pump(.2);check('Automatisches Ende',not app.running and app.t==m.CYCLES)
app.play.invoke();pump(.12);check('Start am Ende beginnt erneut',app.running and app.t<m.CYCLES/2)
app.begin.invoke();check('Anfang stoppt und setzt Zeit 0',not app.running and app.t==0)
app.modebuttons['tap'].invoke();app.polbuttons[-1].invoke();app.resetbut.invoke();pump();check('Reset vollständig',app.p==m.Params() and app.t==0 and app.polvar.get()==1 and app.modevar.get()=="meissner" and not app.zoom.get())
root.geometry('1000x645');pump(.2);tm(13.25);shot('EW03_Kompakt_1000x645.png')
check('Kompakt: alle Eingabefelder und Schalter sichtbar',all(w.winfo_viewable() for w in list(app.entries.values())+list(app.polbuttons.values())+list(app.modebuttons.values())+[app.resetbut]))
check('Keine Callback-Ausnahmen',not errors)
root.destroy();print('FINAL',sum(a[1] for a in checks),'/',len(checks));assert all(a[1] for a in checks)
