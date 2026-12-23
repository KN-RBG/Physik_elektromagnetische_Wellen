import os,sys,time,pathlib,importlib.util
import tkinter as tk
import numpy as np
from PIL import ImageGrab
p=pathlib.Path(__file__).parent
source=next(x for x in [p/'09_Polarisation.py',p.parent/'polarisation.py'] if x.exists())
spec=importlib.util.spec_from_file_location('ew09',source);m=importlib.util.module_from_spec(spec);sys.modules['ew09']=m;spec.loader.exec_module(m)
results=[]
def check(name,condition,detail=''):
    results.append(bool(condition));print('OK' if condition else 'FAIL',name,detail,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def change(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,v);e.event_generate('<Return>');flush()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/name);print('SCREEN',name,w,h,flush=True)
def advance(f):
    app.tau=f;app.render();flush()
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
app=m.App(root);root.geometry('1326x722+10+10');flush()
check('Anfangswerte und Startphase',app.p==m.DEFAULT and app.tau==0)
check('Schrägansicht als Startansicht',app.aScene.get_visible() and not app.aG1.get_visible() and not app.front.get())
check('Ein Gitter: Winkel 2 ausgeblendet',not app.entries['beta2'].winfo_ismapped())
check('Start nur Zeitpunkte statt Zukunftskurven',all(np.max(x.get_xdata())==0 for x in app.lines.values()))
check('45°: 50 % T und R, grafische Intensität',np.allclose([b.get_height() for b in app.bars],[50,50]))
check('Alle Vektoren r, t, ein sichtbar',all(app.g1[k].get_visible() for k in ['inc','t','r','par','B']))
shot('EW09_Start_1366x768.png')
# Real Tk mouse press, drag and release through Matplotlib's canvas event handling.
def drag_grid(k,angle):
    a=app.aScene;xc=0 if k=='beta1' else m.GRID2
    px,py=a.transData.transform(app.gridhandles[k]);w=app.canvas.get_tk_widget();h=app.fig.bbox.height
    w.event_generate('<ButtonPress-1>',x=round(px),y=round(h-py));flush();print('DRAG press',k,app.drag_grid,getattr(app.p,k), 'pixel',px,py,'height',h,flush=True)
    v=m.vec(angle);x,y=m.project(xc,.88*v[0],.88*v[1]);px,py=a.transData.transform((x,y))
    h=app.fig.bbox.height;w.event_generate('<B1-Motion>',x=round(px),y=round(h-py));flush();print('DRAG move',k,app.drag_grid,getattr(app.p,k),'target',angle,'pixel',px,py,'height',h,flush=True)
    w.event_generate('<ButtonRelease-1>',x=round(px),y=round(h-py));flush()
drag_grid('beta1',70);check('Mausdrag Gitter 1 synchronisiert Winkel und Regler',abs(app.p.beta1-70)<3 and abs(app.scales['beta1'].get()-app.p.beta1)<1e-9 and float(app.vars['beta1'].get())==app.p.beta1)
app.frontcheck.invoke();flush();check('Frontalansicht bleibt separat verfügbar',app.aG1.get_visible() and not app.aScene.get_visible())
def drag_front(angle):
    w=app.canvas.get_tk_widget();v=m.vec(app.p.beta1);x,y=app.aG1.transData.transform((.88*v[1],.88*v[0]));h=app.fig.bbox.height
    w.event_generate('<ButtonPress-1>',x=round(x),y=round(h-y));flush()
    v=m.vec(angle);x,y=app.aG1.transData.transform((.88*v[1],.88*v[0]));h=app.fig.bbox.height
    w.event_generate('<B1-Motion>',x=round(x),y=round(h-y));flush();w.event_generate('<ButtonRelease-1>',x=round(x),y=round(h-y));flush()
drag_front(25);check('Mausdrag auch in der Frontalansicht',abs(app.p.beta1-25)<3);shot('EW09_Frontal_1366x768.png');app.frontcheck.invoke();flush()
app.rcheck.invoke();flush();check('Reflexion ausblendbar, Transmission unverändert', 'r1' not in app.scene_curves and 't1' in app.scene_curves);app.rcheck.invoke();flush()
for k,v,val in [('alpha','32,5',32.5),('beta1','75,5',75.5),('E','7,5',7.5),('speed','0,5',.5)]:
    change(k,v);check(k+' synchronisierte Eingabe',np.isclose(app.scales[k].get(),val) and np.isclose(app.speed if k=='speed' else getattr(app.p,k),val))
for k,v in [('alpha','NaN'),('beta1','181'),('E','0')]:
    old=app.p;change(k,v);check(k+' ungültig verworfen',app.p==old)
app.scales['beta1'].set(60);app.slider('beta1','60');flush();check('Regler aktualisiert Eingabe',app.vars['beta1'].get()=='60')
app.parallel.invoke();flush();check('Parallel-Preset: vollständige Reflexion',np.allclose([b.get_height() for b in app.bars],[100,0]) and not app.g1['t'].get_visible())
check('Reflexion gegen parallele Komponente',np.allclose(app.g1['r']._posA_posB[1],-np.array(app.g1['par']._posA_posB[1])))
shot('EW09_Parallel_1366x768.png')
app.perpendicular.invoke();flush();check('Senkrecht-Preset: vollständige Transmission',np.allclose([b.get_height() for b in app.bars],[0,100]) and not app.g1['r'].get_visible())
shot('EW09_Senkrecht_1366x768.png')
app.resetbtn.invoke();flush();advance(.25);check('Viertelperiode: alle momentanen E-/B-Pfeile null',not any(g.get_visible() for g in app.g1.values()))
check('Intensitäten zeitgemittelt unverändert',np.allclose([b.get_height() for b in app.bars],[50,50]))
advance(.5);check('Halbe Periode: E-Richtung kehrt um',app.g1['inc']._posA_posB[1][1]<0)
check('B senkrecht zu E der transmittierten Welle',abs(np.dot(app.g2['t']._posA_posB[1],app.g2['B']._posA_posB[1]))<1e-10)
check('Fortschreitende Kurven enden synchron',all(np.isclose(x.get_xdata()[-1],app.tau) for x in app.lines.values()))
old=app.tau;change('beta1','45,5');check('Winkeländerung bewahrt Phase',app.tau==old)
app.secondcheck.invoke();flush();check('Zweites Gitter aktiv und Winkel angezeigt',app.p.second and app.entries['beta2'].winfo_ismapped() and app.tau==old)
drag_grid('beta2',126);check('Mausdrag Gitter 2 unabhängig',abs(app.p.beta2-126)<3 and abs(app.p.beta1-45)<1 and abs(app.scales['beta2'].get()-app.p.beta2)<1e-9)
change('beta2','90');change('beta1','45');check('Zweites Gitter: Malus und Bilanz',np.allclose([b.get_height() for b in app.bars],[50,50,25,25]))
advance(.13);shot('EW09_ZweiGitter_1366x768.png')
change('beta2','135');check('Gekreuzte Gitter: T2 null',np.isclose(app.bars[3].get_height(),0) and not app.g2['t'].get_visible())
change('beta2','45');check('Parallele Gitter: T2=T1',np.isclose(app.bars[3].get_height(),app.bars[1].get_height()))
app.bcheck.invoke();flush();check('B-Feld unabhängig ausblendbar',not app.g1['B'].get_visible() and app.g1['inc'].get_visible())
app.bcheck.invoke();flush();check('B-Feld wieder sichtbar',app.g1['B'].get_visible())
app.phasescale.set(1.3);app.scrub('1.3');flush();check('Phasenschieberegler',np.isclose(app.tau,1.3))
app.rewindbtn.invoke();flush();check('Anfang',app.tau==0)
change('speed','0,5');app.playbtn.invoke();end=time.monotonic()+5
while time.monotonic()<end and app.tau<.18:root.update();time.sleep(.01)
if app.running:app.playbtn.invoke()
flush();check('Reale Animation und Pause',app.tau>0 and not app.running)
old=app.tau;time.sleep(.12);flush();check('Pause hält Zeit',app.tau==old)
app.playbtn.invoke();end=time.monotonic()+5
while time.monotonic()<end and app.tau<=old:root.update();time.sleep(.01)
if app.running:app.playbtn.invoke()
flush();check('Fortsetzen',app.tau>old)
advance(2.98);app.playbtn.invoke();end=time.monotonic()+5
while app.running and time.monotonic()<end:root.update();time.sleep(.01)
check('Automatisches Ende nach 3 Perioden',not app.running and app.tau==3)
app.playbtn.invoke();check('Neustart beginnt neu',app.tau<1);app.rewindbtn.invoke();flush()
root.geometry('1000x690+10+10');change('beta2','90');advance(.13);shot('EW09_ZweiGitter_1000x690.png')
check('Kompakt: relevante Steuerelemente und Daten sichtbar',all(w.winfo_ismapped() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height()-15 for w in [app.entries['beta2'],app.playbtn,app.livelabel,app.readlabel]))
check('Kompakt: MathText vollständig',all(w.winfo_width()>=w._math_image.width() and w.winfo_height()>=w._math_image.height() for w in [app.readlabel,app.livelabel]))
drag_grid('beta2',15);check('Mausdrag auch im kompakten Fenster',abs(app.p.beta2-15)<4)
check('Kompakt: Diagrammbeschriftungen vollständig',all(a.get_tightbbox(app.canvas.get_renderer()).x1<=app.fig.bbox.width+1 and a.get_tightbbox(app.canvas.get_renderer()).y0>=-1 for a in [app.aTime,app.aInt]))
app.resetbtn.invoke();flush();check('Vollständiger Reset',app.p==m.DEFAULT and app.speed==1 and app.tau==0 and app.showB.get() and app.showR.get() and not app.front.get())
advance(.13);shot('EW09_EinGitter_1000x690.png')
root.geometry('1600x900+10+10');app.secondcheck.invoke();flush();advance(.6);shot('EW09_ZweiGitter_1600x900.png')
check('Keine Tk-Callbackfehler',not errors,errors)
app.close();print(f'FINAL {sum(results)}/{len(results)} bestanden');sys.exit(not all(results))
