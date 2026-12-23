import os,sys,time,pathlib,math
from PIL import ImageGrab
import tkinter as tk
import numpy as np
from maxwellgleichungen import App,MODES,SIGNALS,default_params
p=pathlib.Path(__file__).parent
root=tk.Tk(); errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
app=App(root);root.geometry('1336x738+10+10')
res=[]
def check(name,v):res.append(bool(v));print('OK' if v else 'FAIL',name,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def choose_mode(i):app.mode_var.set(MODES[i]);app.mode_box.event_generate('<<ComboboxSelected>>');flush()
def choose_signal(i):
    app.signal_var.set(SIGNALS[i])
    cb=next(w for w in app.param_frame.winfo_children() if isinstance(w,app.ttk.Combobox))
    cb.event_generate('<<ComboboxSelected>>');flush()
def entry(k,v):
    # Actual Tk event, not direct model setter
    entries=[x for w in app.param_frame.winfo_children() for y in w.winfo_children() for x in y.winfo_children() if isinstance(x,app.ttk.Entry)]
    varname=str(app.fields[k]);e=next(x for x in entries if x.cget('textvariable')==varname);e.focus_force();e.delete(0,'end');e.insert(0,v);e.event_generate('<Return>');flush()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/name);print('SCREEN',name,w,h,flush=True)
def bounds():
    rend=app.canvas.get_renderer();w,h=app.fig.bbox.width,app.fig.bbox.height
    cw=app.canvas.get_tk_widget();print('GEOM',root.winfo_width(),root.winfo_height(),cw.winfo_width(),cw.winfo_height(),w,h,cw.winfo_rootx()-root.winfo_rootx(),cw.winfo_rooty()-root.winfo_rooty(),flush=True)
    return abs(w-cw.winfo_width())<=1 and abs(h-cw.winfo_height())<=1 and all(a.get_tightbbox(rend).x0>=-1 and a.get_tightbbox(rend).x1<=w+1 and a.get_tightbbox(rend).y0>=-1 and a.get_tightbbox(rend).y1<=h+1 for a in app.ax)
flush();check('Faraday initial',app.mode==2 and app.p==default_params(2) and app.cycles==0 and not app.running)
check('Axes fit standard',bounds());shot('EW06_Faraday_1336x738.png')
check('Progressive at t0',len(app.ax[2].lines[0].get_xdata())==1)
for k,v,val in [('a','32,5',32.5),('f','1,25',1.25),('R','8,5',8.5),('r','20,5',20.5),('speed','0,75',.75),('pos','50',50)]:
    entry(k,v);check('entry '+k,math.isclose(app.values[k].get(),val) and (k in ('speed','pos') or math.isclose(app.p[k],val)))
check('Progressive to 50%',math.isclose(app.cycles,.5) and 90<len(app.ax[2].lines[0].get_xdata())<120)
entry('f','NaN');check('Invalid input retained',app.p['f']==1.25)
entry('r','999');check('Clamped input to max',app.p['r']==25)
app.sliders['R'].set(3.43);flush();check('Slider synchronizes rounded input',app.p['R']==3.5 and app.fields['R'].get()=='3,5')
entry('pos','25')
dots=lambda:[p for p in app.ax[0].patches if hasattr(p,'radius') and p.get_zorder()==4 and p.get_facecolor()[-1]>0]
check('Axial smallest radius single readable dot',len(dots())==1 and dots()[0].radius>=.225-1e-10)
entry('R','10');entry('r','12');entry('pos','25')
check('Axial positive geometric markers',len(dots())>10 and not any('⊙' in t.get_text() or '⊗' in t.get_text() for t in app.ax[0].texts))
shot('EW06_Faraday_Punkt_1336x738.png')
entry('pos','75');check('Axial negative geometric crosses',len(app.ax[0].lines)>20 and len(dots())==0 and not any('⊙' in t.get_text() or '⊗' in t.get_text() for t in app.ax[0].texts));shot('EW06_Faraday_Kreuz_1336x738.png')
choose_signal(1);check('Constant mode and rewind' ,app.signal==1 and app.cycles==0 and np.allclose(app.ax[3].lines[0].get_ydata(),0))
choose_signal(2);entry('pos','150');check('Ramp plateau',app.signal==2 and app.cycles==1.5 and abs(app.ax[3].collections[0].get_offsets()[0,1])<1e-12)
app.play.invoke();flush();start=app.cycles;end=time.monotonic()+.7
while time.monotonic()<end:root.update();time.sleep(.01)
print('ANIM',start,app.cycles,app.running,flush=True);check('Animation advances', app.cycles>start or (app.cycles==2 and start>1.5));app.play.invoke();flush();check('Pause',not app.running)
app.reset();flush();check('Reset all Faraday',app.p==default_params(2) and app.cycles==0 and app.signal==0 and app.speed==1.)
choose_mode(3);check('Ampère initial',app.mode==3 and app.p==default_params(3))
entry('pos','25');check('Quarter cycle real derivative near zero',abs(app.ax[3].collections[0].get_offsets()[0,1])<1e-8)
entry('pos','50');check('Half cycle magnetic reversal',app.ax[3].collections[0].get_offsets()[0,1]<0)
entry('r','5');check('Inside capacitor radius',app.p['r']==5)
shot('EW06_Ampere_1336x738.png');check('Ampère axes fit',bounds())
choose_signal(1);check('DC field zero displacement contribution',app.ax[3].lines[0].get_ydata()[0]==0);shot('EW06_Ampere_Konstant.png')
choose_mode(0);check('Gauss electric default',app.mode==0 and not app.dipole)
app.arr.set('Dipol');cb=next(w for w in app.param_frame.winfo_children() if isinstance(w,app.ttk.Combobox));cb.event_generate('<<ComboboxSelected>>');flush();check('Dipole selected',app.dipole)
entry('r','20');check('Both charges enclosed',app.ax[2].collections[0].get_offsets()[0,1]==0);shot('EW06_Dipol_1336x738.png')
entry('r','16');check('Charge on surface warning','nicht definiert' in app.info.get());entry('r','10');check('One charge flux positive',app.ax[2].collections[0].get_offsets()[0,1]>0)
entry('q','-10');check('Charge reversal flux negative',app.ax[2].collections[0].get_offsets()[0,1]<0)
choose_mode(1);check('Magnetic mode',app.mode==1)
curves=app.ax[0].lines;check('Magnetic 8 geometric closed curves',len(curves)==8 and all(np.allclose([l.get_xdata()[0],l.get_ydata()[0]],[l.get_xdata()[-1],l.get_ydata()[-1]]) for l in curves))
check('Magnetic north above south',[(t.get_text(),t.get_position()[1]>0) for t in app.ax[0].texts]==[('N',True),('S',False)])
shot('EW06_Magnetisch_1336x738.png')
entry('b','-5');check('Magnetic reversal',app.ax[2].lines[0].get_ydata()[0]<0)
check('Pole labels reverse',[(t.get_text(),t.get_position()[1]>0) for t in app.ax[0].texts]==[('S',True),('N',False)])
shot('EW06_Magnetisch_Umpolung_1336x738.png')
entry('r','2,5');check('Gauss sphere inside magnet',math.isclose(app.ax[2].lines[0].get_ydata()[0],-5))
shot('EW06_Magnetisch_Innen_1336x738.png')
entry('b','0');check('Zero field',np.allclose(app.ax[2].lines[0].get_ydata(),0) and len(app.ax[0].lines)==0)
root.geometry('1000x690+10+10');flush()
for i,n in ((0,'Elektrisch'),(1,'Magnetisch'),(2,'Faraday'),(3,'Ampere')):
    choose_mode(i);check(n+' compact axes',bounds());check(n+' compact settings fit',all(w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() for w in app.param_frame.winfo_children()));shot('EW06_'+n+'_1000x690.png')
root.geometry('1600x900+10+10');choose_mode(1);check('Magnetic wide axes',bounds());shot('EW06_Magnetisch_1600x900.png');choose_mode(2);entry('pos','75');check('Wide axes',bounds());shot('EW06_Faraday_1600x900.png')
check('No Tk callback exceptions',not errors);print('ERRORS',errors);print('FINAL',sum(res),'/',len(res),flush=True);root.destroy()
assert all(res)
