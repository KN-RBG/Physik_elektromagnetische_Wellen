"""Actual Tk/X11 interaction regression and screenshots."""
from pathlib import Path
import importlib.util,sys,time,os,tkinter as tk,math
from PIL import ImageGrab
import numpy as np
here=Path(__file__).parent
src=here/'08_Mikrowellenversuche.py'
if not src.exists():src=here.parent/'mikrowellenversuche.py'
spec=importlib.util.spec_from_file_location('ew08',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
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
    pump(.25);check('Diagramm vollständig im Fenster: '+name, abs(app.figure.bbox.width-app.canvas.get_tk_widget().winfo_width())<1.1 and app.ax.bbox.x1<app.canvas.get_tk_widget().winfo_width());im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def ent(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(v));root.update();e.event_generate('<Return>');root.update()
def tm(t):app.timescale.set(t);pump()
def widgets(w):
    for x in w.winfo_children():yield x;yield from widgets(x)
check('Start und Defaultwerte',app.p==m.Params() and app.phase==0)
check('MathText-Labels und gemeinsame UI-Schrift',all(w._math_image.width()>0 for w in widgets(root) if isinstance(w,m.MathLabel) and w.winfo_viewable()) and all(m.UI_FONT in str(w.cget('font')) for w in app.entries.values()))
check('Wellenkurven und Grenzfläche korrekt',all(np.allclose(app.lines[k].get_ydata(),m.interface(app.p,app.x,0)[k],equal_nan=True) for k in app.lines))
shot('EW08_Grenzflaeche_1320x716.png')
for key,v,target in (('f','7,35',7.35),('n','2,25',2.25),('tempo','1,3',1.3)):
    ent(key,v);check('Zahleingabe synchron: '+key,math.isclose(getattr(app.p,key),target) and math.isclose(app.vars[key].get(),target))
for key,v in (('f',9.46),('n',1.5),('tempo',1.)):
    app.scales[key].set(v);pump(.035);check('Schieberegler synchron: '+key,math.isclose(getattr(app.p,key),v) and math.isclose(m.parse(app.entries[key].get()),v))
ent('n','0');check('Ungültiger Wert bleibt unverändert',app.p.n==1.5 and bool(app.status.cget('text')))
ent('f','nan');check('NaN abgewiesen',app.p.f==9.46 and bool(app.status.cget('text')))
app.play.invoke();pump(.2);check('Start und echter Fortschritt',app.running and app.phase>0)
check('Kurven folgen der Phase',all(np.allclose(app.lines[k].get_ydata(),m.interface(app.p,app.x,app.phase)[k],equal_nan=True) for k in app.lines))
app.play.invoke();t=app.phase;pump(.12);check('Pause hält Phase',not app.running and app.phase==t)
tm(.25);check('Zeitregler synchron',abs(app.phase-.25)<1e-8)
old=app.phase;ent('tempo','0,5');check('Tempoänderung lässt Phase unverändert',app.p.tempo==.5 and app.phase==old)
app.matbuttons['metal'].invoke();pump();check('Metall: Transmission verschwindet und n-Regler verborgen',app.p.material=='metal' and not app.lines['transmitted'].get_visible() and not app.entries['n'].winfo_viewable())
tm(.25);check('Metall: tangentiales Feld an Grenzfläche Null',abs(app.lines['total'].get_ydata()[1200])<1e-12)
shot('EW08_Metall_1320x716.png')
app.modebuttons['standing'].invoke();pump();check('Stehende Welle: zwei Diagramme und Detektorregler',app.p.mode=='standing' and len(app.figure.axes)==2 and app.entries['detector'].winfo_viewable())
ent('detector',str(round(app.p.lam/4,2)));check('Detektor am ersten Maximum',m.standing(app.p,app.p.detector,0)[1]>.99)
app.markbuttons[0].invoke();ent('detector',str(round(3*app.p.lam/4,2)));app.markbuttons[1].invoke();check('Benachbarte Maxima gemerkt und Lichtgeschwindigkeit bestimmt',app.marks[0] is not None and app.marks[1] is not None and 'benachbarte Maxima' in app.readvar.get())
tm(.25);shot('EW08_Stehwelle_Messung_1320x716.png')
from matplotlib.backend_bases import MouseEvent
x,y=app.ax2.transData.transform((app.p.lam,0.2));event=MouseEvent('button_press_event',app.canvas,x,y,button=1);app.canvas.callbacks.process('button_press_event',event);pump(.04);check('Klick im Diagramm verschiebt Detektor',abs(app.p.detector-app.p.lam)<.02)
app.clearbut.invoke();check('Messwerte löschbar',app.marks==[None,None])
app.markbuttons[0].invoke();ent('f','12');check('Frequenzänderung passt λ an und löscht Messwerte',app.marks==[None,None] and app.p.f==12 and app.phase==0)
app.scales['detector'].set(app.p.limit);pump();check('Detektorbereich bleibt physikalisch gültig',app.p.detector<=app.p.limit and abs(app.p.detector-app.p.limit)<.02)
app.modebuttons['prism'].invoke();pump();check('Prisma: Strahlenmodell und statische Bedienung',app.p.mode=='prism' and 'disabled' in app.play.state() and app.entries['alpha'].winfo_viewable())
ent('n','1,5');ent('alpha','30');ent('apex','40');check('Normale Brechung beider Flächen',not m.prism_geometry(app.p.n,app.p.alpha,app.p.apex)['tir'] and r'\beta_2' in app.readvar.get())
shot('EW08_Prisma_1320x716.png')
ent('alpha','0');ent('apex','65');ent('n','2');check('Totalreflexion an zweiter Fläche',m.prism_geometry(app.p.n,app.p.alpha,app.p.apex)['tir'] and 'Totalreflexion' in app.readvar.get())
shot('EW08_Totalreflexion_1320x716.png')
root.geometry('1800x950');pump(.2);shot('EW08_Prisma_1800x950.png')
app.resetbut.invoke();pump();check('Reset vollständig',app.p==m.Params() and app.phase==0 and app.marks==[None,None] and app.modevar.get()=="wave")
root.geometry('1000x645');pump(.2);tm(.25);shot('EW08_Kompakt_1000x645.png')
check('Kompakt: relevante Eingabefelder und Schalter sichtbar',all(w.winfo_viewable() for w in [app.entries['f'],app.entries['n'],app.entries['tempo'],app.resetbut,*app.modebuttons.values()]))
app.modebuttons['standing'].invoke();pump();tm(.25);shot('EW08_Stehwelle_1000x645.png')
app.modebuttons['prism'].invoke();pump();shot('EW08_Prisma_1000x645.png')
check('Keine Callback-Ausnahmen',not errors)
root.destroy();print('FINAL',sum(a[1] for a in checks),'/',len(checks));assert all(a[1] for a in checks)
