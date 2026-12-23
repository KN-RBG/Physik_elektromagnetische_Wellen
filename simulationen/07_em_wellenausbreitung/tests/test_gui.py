import sys,pathlib,time,tkinter as tk,_tkinter,json
import numpy as np
from PIL import ImageGrab
here=pathlib.Path(__file__).parent;sys.path.insert(0,str(here.parent))
import ausbreitung as m
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(root)
def flush(n=2):
    for _ in range(n):root.update();time.sleep(.02)
def pump(t):
    until=time.monotonic()+t
    while time.monotonic()<until:
        root.tk.dooneevent(_tkinter.ALL_EVENTS | _tkinter.DONT_WAIT);time.sleep(.004)
results=[]
def check(name,ok,details=""):
    results.append(dict(name=name,passed=bool(ok),details=str(details)));print("OK" if ok else "FAIL",name,details,flush=True)
def enter(k,value):
    e=a.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(value));e.event_generate("<Return>");flush()
def near(x,y,tol=1e-8):return bool(np.allclose(x,y,atol=tol,rtol=tol))
def shot(name):
    flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def scene_click(ax,x,y):
    px,py=ax.transData.transform((x,y));w=a.canvas.get_tk_widget();w.event_generate("<ButtonPress-1>",x=int(px),y=int(w.winfo_height()-py));w.event_generate("<ButtonRelease-1>",x=int(px),y=int(w.winfo_height()-py));flush()
flush()
check("Startwerte und Vakuum",a.p==m.DEFAULT and a.u==0 and a.probe==.25 and a.speed==.5)
check("E- und B-Kurven synchron und orthogonal",near(a.waveE.get_data_3d()[1],a.waveB.get_data_3d()[2]) and near(a.waveE.get_data_3d()[2],0) and near(a.waveB.get_data_3d()[1],0))
check("Startzeit Kurven noch ohne Zukunft",near(a.time_E.get_xdata(),0))
check("Poynting-Pfeil bei negativen Feldwerten +x",len(a.sarrow._segments3d)==3 and a.sarrow._segments3d[0][1][0]>a.sarrow._segments3d[0][0][0])
shot("EW07_Start_1366x768.png")
enter("u","0,25");check("Zeitsprung und Nullpunkt am Messort",near(a.u,.25) and near(a.tdot.get_offsets()[0,1],0) and not a.sarrow._segments3d)
enter("u","0,50");check("Positive Feldprojektionen am Messort",near(a.tdot.get_offsets()[0,1],1) and near(a.sdot.get_offsets()[0,1],1))
check("Zeitkurve endet bei tatsächlicher Zeit",near(a.time_E.get_xdata()[-1],a.u*a.p.T*1e9) and near(a.time_B.get_ydata(),a.time_E.get_ydata()))
enter("f","500,00");check("Frequenz-Regler synchron und normierte Phase erhalten",a.p.f==500 and near(a.scales["f"].get(),500) and near(a.u,.5))
enter("er","4,0");check("Permittivität und Geschwindigkeit",a.p.er==4 and near(a.p.c,m.C0/2))
a.scales["mr"].set(2);flush();check("Permeabilitäts-Regler synchron",a.p.mr==2 and a.vars["mr"].get()=="2,00" and near(a.p.c,m.C0/np.sqrt(8)))
enter("E0","200");check("Amplitude",a.p.E0==200)
enter("E0","nan");check("Ungültige Eingabe verworfen",a.p.E0==200)
enter("E0","9999");check("Obergrenze",a.p.E0==1000)
a.water.invoke();flush();check("Wasser-Modell, Frequenz gleich, λ/λ0=1/9",a.p.er==81 and a.p.mr==1 and a.p.f==500 and near(a.p.lam/a.p.lam0,1/9))
check("Vakuum- und Mediumkurven separat",not near(a.vacline.get_ydata(),a.medline.get_ydata()) and near(a.vacline.get_xdata(),a.medline.get_xdata()))
shot("EW07_Wasser_1366x768.png")
enter("probe","1,50");check("Messort verschoben",near(a.probe,1.5) and near(a.xcursor.get_xdata()[0],150*a.p.lam))
scene_click(a.space,100*a.p.lam*.7,0);check("Messort per Diagrammklick",abs(a.probe-.7)<.03)
scene_click(a.temporal,1.25*a.p.T*1e9,0);check("Zeitsprung per Diagrammklick",abs(a.u-1.25)<.03)
enter("probe","2");enter("u","1,25");check("Poynting auch am rechten Messort",len(a.sarrow._segments3d)==3 and a.sarrow._segments3d[0][1][0]>a.sarrow._segments3d[0][0][0])
enter("speed","1,5");check("Tempo synchron",near(a.speed,1.5))
a.rewind.invoke();flush();check("Anfang behält Einstellungen",a.u==0 and a.p.er==81 and a.probe==2)
a.play.invoke();start=a.last;pump(.6);a.play.invoke();end=a.last;flush();check("Echte Wiedergabe mit Zeitlupe",not a.running and a.u>.1 and near(a.u,min(3,(end-start)*1.5),.03),(a.u,(end-start)*1.5))
old=a.u;pump(.2);check("Pause hält die Zeit",near(a.u,old))
enter("u","99");check("Zeitfenster drei Perioden",near(a.u,3))
a.play.invoke();pump(.12);a.play.invoke();flush();check("Wiederanlauf am Ende",a.u<3)
a.canvas.draw();bbox=a.wave.bbox;w=a.canvas.get_tk_widget();cx=int((bbox.x0+bbox.x1)/2);cy=int(w.winfo_height()-(bbox.y0+bbox.y1)/2);old=(a.wave.elev,a.wave.azim);w.event_generate("<ButtonPress-1>",x=cx,y=cy);w.event_generate("<B1-Motion>",x=cx+35,y=cy+20);w.event_generate("<ButtonRelease-1>",x=cx+35,y=cy+20);flush();check("3D-Mausrotation tatsächlich bedienbar",not near((a.wave.elev,a.wave.azim),old));rot=(a.wave.elev,a.wave.azim);enter("u","1");check("3D-Drehung bleibt bei Aktualisierung erhalten",near((a.wave.elev,a.wave.azim),rot))
a.view_btn.invoke();flush();check("3D-Ansicht zurücksetzen",a.wave.elev==28 and a.wave.azim==-55)
a.vac.invoke();flush();check("Vakuum-Preset",a.p.er==a.p.mr==1)
a.reset_btn.invoke();flush();check("Vollständiger Reset",a.p==m.DEFAULT and a.u==0 and a.probe==.25 and a.speed==.5)
enter("u","0,5")
def visible(w):
    x=w.winfo_rootx()-root.winfo_rootx();y=w.winfo_rooty()-root.winfo_rooty()
    return w.winfo_ismapped() and x>=0 and y>=0 and x+w.winfo_width()<=root.winfo_width() and y+w.winfo_height()<=root.winfo_height()
for w,h in [(1000,660),(1920,1080)]:
    root.geometry(f"{w}x{h}+0+0");flush(4)
    check(f"Bedienelemente sichtbar {w}×{h}",all(visible(wid) for wid in [*a.entries.values(),*a.scales.values(),a.vac,a.water,a.play,a.rewind,a.reset_btn,a.view_btn]))
    a.canvas.draw();rr=a.fig.canvas.get_renderer();check(f"Legenden ohne Achsenüberlappung {w}×{h}",all(not ax.get_legend().get_window_extent(rr).overlaps(ax.xaxis.label.get_window_extent(rr)) for ax in (a.space,a.compare)));shot(f"EW07_{w}x{h}.png")
check("Keine Callbackfehler",not errors,errors)
a.close();(here/"gui-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True);assert all(r["passed"] for r in results)
