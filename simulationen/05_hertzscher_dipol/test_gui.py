import os,sys,math,time,importlib.util,pathlib,json
import tkinter as tk
from PIL import ImageGrab
import numpy as np
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).parent.resolve()
spec=importlib.util.spec_from_file_location('ew05',d/'05_Hertzscher_Dipol.py');m=importlib.util.module_from_spec(spec);sys.modules['ew05']=m;spec.loader.exec_module(m)
out=[]
def check(name,good,details=''):
    out.append(dict(name=name,passed=bool(good),details=str(details)));print("OK" if good else "FAIL",name,details,flush=True)
def flush(r):r.update_idletasks();r.update();r.update_idletasks()
def shot(r,name):
    flush(r);time.sleep(.12);r.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();im.crop((x,y,x+w,y+h)).save(d/name);print("SCREEN",name,w,h,flush=True)
def setentry(a,key,v):
    e=a.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush(a.root)
def loop(r,duration):
    start=time.monotonic()
    while time.monotonic()-start<duration:flush(r);time.sleep(.02)
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root);root.geometry('1326x722+10+10');flush(root)
check('Tk-Start, alle Startparameter und Resonanz',a.p==m.Params() and a.p.eta==1 and a.clock.t==0)
check('Vier Diagramme und keine Zukunftskurven am Anfang',len(a.fig.axes)==4 and len(a.atI.lines[1].get_xdata())==1 and len(a.atQ.lines[1].get_xdata())==1)
check('Anfangsphase: Strombauch, Ladung null',abs(a.axI.lines[1].get_ydata()[200]-a.p.Ihat)<1e-10 and np.all(a.axQ.lines[1].get_ydata()==0))
shot(root,'EW05_Start_1366x768.png')
check('Vier Achsenbeschriftungen passen im Standardfenster',all(ax.xaxis.label.get_window_extent(a.g.get_renderer()).y0>=0 for ax in a.fig.axes))
for k,v in [('L','1,25'),('LR','0,9'),('Ihat','1,25'),('alpha','45'),('xi','−0,1')]:
    setentry(a,k,v);check('Zahleingabe '+k,abs(getattr(a.p,k)-float(v.replace(',','.').replace('−','-')))<1e-10)
p0=a.p;setentry(a,'L','0');check('Ungültiger Wert abgelehnt',a.p==p0)
setentry(a,'Ihat','NaN');check('NaN abgelehnt',a.p==p0)
a.scales['L'].set(1.5);flush(root);check('Längenregler synchron',a.p.L==1.5 and a.vars['L'].get()=='1,5')
a.scales['xi'].set(.2);flush(root);check('Messpunktregler synchron',a.p.xi==.2 and a.vars['xi'].get()=='0,2')
a.tune.invoke();flush(root);check('Exaktes Abstimmen des Empfängers',abs(a.p.f-a.p.fR)<1e-7 and a.p.LR==a.p.L/a.p.n and abs(a.p.eta-.5)<1e-12)
a.rotate.invoke();flush(root);check('90°: Polarisationsfaktor null',a.p.alpha==90 and a.p.eta==0)
a.rotate.invoke();flush(root);check('0°: volle Helligkeit bei Resonanz',a.p.alpha==0 and a.p.eta==1)
a.phase_btn[0].invoke();flush(root);check('Viertelperiode: Ladungsbäuche, Strom null',a.clock.t==.5 and np.all(a.axI.lines[1].get_ydata()==0) and abs(a.axQ.lines[1].get_ydata()[-1]-a.p.density_hat*1e9)<1e-10)
shot(root,'EW05_Ladungsbauch_1366x768.png')
a.phase_btn[1].invoke();flush(root);check('Halbe Periode: umgekehrter Strom',a.clock.t==1 and abs(a.axI.lines[1].get_ydata()[200]+a.p.Ihat)<1e-10)
a.phase_btn[2].invoke();flush(root);check('Dreiviertelperiode: umgekehrte Ladung',a.clock.t==1.5 and a.axQ.lines[1].get_ydata()[-1]<0)
a.env_check.invoke();flush(root);check('Amplitudenhülle ausgeblendet',not a.envelope.get() and not any(l.get_label()=='Amplitudenhülle' for l in a.axQ.lines))
a.env_check.invoke();flush(root);check('Hüllen wieder sichtbar',a.envelope.get() and any(l.get_label()=='Amplitudenhülle' for l in a.axQ.lines))
x,y=a.axI.transData.transform((0,0));MouseEvent('button_press_event',a.g,x,y,button=1)._process();flush(root);check('Klick im Ortsdiagramm wählt Messpunkt in Mitte',abs(a.p.xi)<.01)
t0=a.clock.t;setentry(a,'LR','0,4');check('Empfängeränderung erhält Senderphase',a.clock.t==t0 and a.p.eta<.1)
setentry(a,'xi','0,5');check('Messpunkt am Ende, Stromknoten und Ladungsbauch',a.clock.t==t0 and m.indicators(a.p)==(0.,1.))
a.win.set('4 Perioden');a.win.event_generate('<<ComboboxSelected>>');flush(root);check('Zeitfenster geändert',abs(a.atI.get_xlim()[1]-4/a.p.f*1e9)<1e-9)
a.reset_button.invoke();flush(root);a.modebox.set('3 – 3. Harmonische');a.modebox.event_generate('<<ComboboxSelected>>');flush(root);check('Dritte Mode – Frequenz verdreifacht, Stromknoten Enden',a.p.n==3 and abs(a.p.f/ m.Params().f-3)<1e-12 and abs(a.axI.lines[1].get_ydata()[0])<1e-12)
a.tune.invoke();flush(root);check('Empfänger auch bei dritter Mode abgestimmt',abs(a.p.LR-a.p.L/3)<1e-12 and a.p.eta==1)
a.phase_btn[0].invoke();flush(root);shot(root,'EW05_Dritte_Mode_1366x768.png')
a.modebox.set('5 – 5. Harmonische');a.modebox.event_generate('<<ComboboxSelected>>');flush(root);check('Fünfte Mode anwählbar',a.p.n==5 and abs(a.p.f/m.Params().f-5)<1e-12)
a.tune.invoke();flush(root);check('Resonanz bei sehr kurzer Empfängerlänge',abs(a.p.LR-.2)<1e-12 and a.p.eta==1)
a.rotate.invoke();flush(root);shot(root,'EW05_Empfaenger_90Grad_1366x768.png')
a.reset_button.invoke();flush(root);check('Vollständiger Reset',a.p==m.Params() and a.clock.t==0 and a.clock.speed==1 and a.window.get()=='2 Perioden' and a.envelope.get())
a.play.invoke();loop(root,.65);a.play.invoke();flush(root);check('Echter Start/Pause, progressive Kurve',a.clock.t>.2 and not a.clock.running and len(a.atI.lines[1].get_xdata())>1)
t=a.clock.t;loop(root,.15);check('Pause hält Zeit',a.clock.t==t)
a.begin.invoke();flush(root);check('Anfang setzt Zeit zurück',a.clock.t==0 and len(a.atI.lines[1].get_xdata())==1)
a.speedscale.set(.5);flush(root);a.play.invoke();loop(root,.6);a.play.invoke();flush(root);check('Tempo 0,5 angewandt',a.clock.speed==.5 and a.clock.t>.15)
a.reset_button.invoke();flush(root)
for w,h,nm in [(1000,690,'EW05_Kompakt_1000x690.png'),(1880,1020,'EW05_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush(root);a.phase_btn[0].invoke();flush(root);shot(root,nm)
 widgets=[a.play,a.begin,a.reset_button,a.modebox,a.tune,a.rotate,a.env_check,a.g.get_tk_widget(),a.c,*a.entries.values(),*a.phase_btn]
 ok=all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets)
 check(f'Alle Hauptbedienelemente in {w}×{h} sichtbar',ok)
 check(f'Achsenbeschriftungen in {w}×{h} innerhalb des Diagramms',all(ax.xaxis.label.get_window_extent(a.g.get_renderer()).y0>=0 for ax in a.fig.axes))
check('Keine Tk-Callback-Ausnahme',not errors,errors)
a.close();print(f"FINAL {sum(x['passed'] for x in out)} / {len(out)}",flush=True);(d/'gui-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in out) else 1)
