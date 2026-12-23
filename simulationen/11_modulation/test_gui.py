import os,sys,math,time,importlib.util,pathlib,json
import tkinter as tk
from PIL import ImageGrab
import numpy as np
d=pathlib.Path(__file__).parent.resolve()
spec=importlib.util.spec_from_file_location('ew11',d/'11_AM_FM.py');m=importlib.util.module_from_spec(spec);sys.modules['ew11']=m;spec.loader.exec_module(m)
out=[]
def check(name,good,details=''):
    out.append(dict(name=name,passed=bool(good),details=str(details)));print("OK" if good else "FAIL",name,details,flush=True)
def flush(r):r.update_idletasks();r.update();r.update_idletasks()
def shot(r,name):
    flush(r);time.sleep(.12);r.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();im.crop((x,y,x+w,y+h)).save(d/name);print("SCREEN",name,w,h,flush=True)
def setentry(a,key,v):
    e=a.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush(a.root)
def mode(a,k):
    a.modebox.set(m.MODES[k]);a.modebox.event_generate('<<ComboboxSelected>>');flush(a.root)
def loop(r,duration):
    start=time.monotonic()
    while time.monotonic()-start<duration:flush(r);time.sleep(.02)
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root);root.geometry('1326x722+10+10');flush(root)
check('Tk-Start, alle Startparameter und AM-Modus',a.p==m.Params() and a.clock.t==0 and a.entries['beta'].instate(['disabled']))
check('Fünf Diagramme und keine Zukunftskurven am Anfang',len(a.fig.axes)==5 and len(a.axM.lines[1].get_xdata())==1 and len(a.axD.lines[1].get_xdata())==1)
a.fill.invoke();flush(root);check('Vollständiges Zeitfenster und Hülle',a.clock.t==4 and len(a.axM.lines)==5 and abs(a.axM.lines[1].get_xdata()[-1]-1)<1e-10)
shot(root,'EW11_AM_1366x768.png')
check('Achsentexte im Standardfenster innerhalb der Figur',all(ax.xaxis.label.get_window_extent(a.g.get_renderer()).y0>=0 for ax in a.fig.axes))
for k,v in [('fm','2,5'),('ratio','15'),('Ac','1,25'),('m','0,8')]:
    setentry(a,k,v);check('Zahleingabe '+k,abs(getattr(a.p,k)-float(v.replace(',','.')))<1e-10)
p0=a.p;setentry(a,'ratio','12,5');check('Nichtganzzahliges Verhältnis abgelehnt',a.p==p0)
setentry(a,'m','1,1');check('Übermodulation abgelehnt',a.p==p0)
setentry(a,'fm','NaN');check('NaN abgelehnt',a.p==p0)
a.scales['ratio'].set(20);flush(root);check('Trägerverhältnis-Regler synchron',a.p.ratio==20 and a.vars['ratio'].get()=='20')
a.scales['m'].set(.5);flush(root);check('AM-Regler synchron',a.p.m==.5 and a.vars['m'].get()=='0,5')
a.fill.invoke();flush(root)
check('AM-Hüllen exakt und Seitenbänder in FFT',np.allclose(a.axM.lines[3].get_ydata(),-m.signals(a.p,a.axM.lines[1].get_xdata())[3]) and len(a.axS.collections)>=1)
a.env_check.invoke();flush(root);check('Hüllen abwählbar, Modulationssignal bleibt',not a.env.get() and len(a.axM.lines)==3)
a.env_check.invoke();flush(root);check('Hüllen wieder sichtbar',len(a.axM.lines)==5)
setentry(a,'m','0');a.fill.invoke();flush(root);check('AM m=0: reiner Träger',np.allclose(a.axM.lines[1].get_ydata(),a.axT.lines[1].get_ydata()))
mode(a,1);setentry(a,'m','0,9');a.fill.invoke();flush(root);check('DSB-SC: Trägerunterdrückung und signierter Faktor',a.p.mode==1 and 'unterdrückt' in a.formula.get() and float(np.min(a.axD.lines[1].get_ydata()))<0 and float(np.max(a.axD.lines[1].get_ydata()))>0)
shot(root,'EW11_DSB_SC_1366x768.png')
setentry(a,'m','0');a.fill.invoke();flush(root);check('DSB m=0: kein Signal',np.all(a.axM.lines[1].get_ydata()==0))
mode(a,2);check('FM: β aktiv, m gesperrt',a.entries['m'].instate(['disabled']) and a.entries['beta'].instate(['!disabled']))
setentry(a,'beta','3,5');check('β direkt übernommen',a.p.beta==3.5)
a.scales['beta'].set(4);flush(root);check('β Regler synchron',a.p.beta==4 and a.vars['beta'].get()=='4')
a.fill.invoke();flush(root);check('FM: konstante Amplitude und Momentanfrequenz',np.allclose(a.axM.lines[3].get_ydata(),-a.p.Ac) and np.allclose(a.axD.lines[1].get_ydata(),a.p.fc+a.p.df*np.cos(2*np.pi*a.p.fm*a.axD.lines[1].get_xdata())))
shot(root,'EW11_FM_1366x768.png')
setentry(a,'beta','0');a.fill.invoke();flush(root);check('FM β=0: reiner Träger und konstante Frequenz',np.allclose(a.axM.lines[1].get_ydata(),a.axT.lines[1].get_ydata()) and np.allclose(a.axD.lines[1].get_ydata(),a.p.fc))
a.win.set('4 Perioden');a.win.event_generate('<<ComboboxSelected>>');flush(root);a.fill.invoke();flush(root);check('Zeitfenster geändert, Füllen passt sich an',a.clock.t==8 and abs(a.axM.get_xlim()[1]-4/a.p.fm)<1e-12)
a.reset_button.invoke();flush(root);check('Vollständiger Reset',a.p==m.Params() and a.clock.t==0 and a.clock.speed==1 and a.window.get()=='2 Perioden' and a.env.get())
a.play.invoke();loop(root,.65);a.play.invoke();flush(root);check('Echter Start/Pause, progressive Kurve',a.clock.t>.2 and not a.clock.running and len(a.axM.lines[1].get_xdata())>1)
t=a.clock.t;loop(root,.15);check('Pause hält Zeit',a.clock.t==t)
a.begin.invoke();flush(root);check('Anfang setzt Zeit zurück',a.clock.t==0 and len(a.axM.lines[1].get_xdata())==1)
a.speedscale.set(.5);flush(root);a.play.invoke();loop(root,.6);a.play.invoke();flush(root);check('Tempo 0,5 angewandt',a.clock.speed==.5 and a.clock.t>.15)
a.reset_button.invoke();flush(root)
for w,h,nm in [(1000,690,'EW11_Kompakt_1000x690.png'),(1880,1020,'EW11_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush(root);mode(a,2);a.fill.invoke();flush(root);shot(root,nm)
 widgets=[a.play,a.begin,a.reset_button,a.modebox,a.fill,a.env_check,a.g.get_tk_widget(),*[v for k,v in a.entries.items() if k!='m']]
 ok=all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets)
 check(f'Alle Hauptbedienelemente in {w}×{h} sichtbar',ok)
 check(f'Achsenbeschriftungen in {w}×{h} innerhalb des Diagramms',all(ax.xaxis.label.get_window_extent(a.g.get_renderer()).y0>=0 for ax in a.fig.axes))
check('Keine Tk-Callback-Ausnahme',not errors,errors)
a.close();print(f"FINAL {sum(x['passed'] for x in out)} / {len(out)}",flush=True);(d/'gui-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in out) else 1)
