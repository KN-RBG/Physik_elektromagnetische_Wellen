#!/usr/bin/env python3
"""09 – Polarisation elektromagnetischer Wellen | JG1/JG2.
Idealisiertes, verlustfreies Drahtgitter; zwei Gitter optional als Einzeldurchgänge.
Python 3, NumPy, Matplotlib, Tkinter, Pillow. Kein Internet.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math,sys,time,unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import FancyArrowPatch,Rectangle,Polygon
# Embedded in each standalone simulation. Tk's Unicode mathematical alphabet
# falls back to another font on Windows, so draw math labels with MathText.
import tkinter as _tk
import tkinter.ttk as _ttk
import tkinter.font as _tkfont
import matplotlib as _mpl
from matplotlib import font_manager as _font_manager
from matplotlib.mathtext import MathTextParser as _MathTextParser
from PIL import Image as _Image, ImageTk as _ImageTk, ImageColor as _ImageColor
from functools import lru_cache as _lru_cache
import numpy as _np

UI_FONT = "DejaVu Sans"
_math_parser = _MathTextParser("agg")

def setup_math_typography(root):
    """Select a sans font available to both Tk and Matplotlib."""
    global UI_FONT
    available = {x.casefold():x for x in _tkfont.families(root)}
    for preferred in ("Arial","DejaVu Sans","Liberation Sans"):
        if preferred.casefold() not in available: continue
        try:
            _font_manager.findfont(_font_manager.FontProperties(family=[preferred]),fallback_to_default=False)
        except ValueError: continue
        UI_FONT = preferred
        break
    _mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":[UI_FONT,"DejaVu Sans"],
        "mathtext.fontset":"custom","mathtext.rm":UI_FONT,
        "mathtext.it":UI_FONT+":italic","mathtext.bf":UI_FONT+":bold",
        "mathtext.sf":UI_FONT,"mathtext.cal":UI_FONT+":italic",
        "mathtext.tt":UI_FONT,"mathtext.fallback":"stixsans","mathtext.default":"it"})
    _math_rgba.cache_clear()
    return UI_FONT

@_lru_cache(maxsize=256)
def _math_rgba(line, size, dpi, color, family):
    prop=_font_manager.FontProperties(family=[family],size=size,weight="normal")
    parsed=_math_parser.parse(line,dpi=dpi,prop=prop)
    alpha=_np.asarray(parsed.image,dtype=_np.uint8)
    rgba=_np.empty((alpha.shape[0],alpha.shape[1],4),dtype=_np.uint8)
    rgba[:,:,:3]=_ImageColor.getrgb(color)[:3];rgba[:,:,3]=alpha
    return _Image.fromarray(rgba,"RGBA")

def math_photo(master, text, size=10, color="#253946"):
    """Rendered, transparent mixed math/text; multiline values align left."""
    dpi=round(float(master.winfo_fpixels("1i")))
    content=str(text).splitlines() or [" "]
    imgs=[_math_rgba(line or " ",float(size),dpi,color,UI_FONT) for line in content]
    # Stable label height, enough space for descenders and subscripts.
    lineheight=max(round(size*dpi/72*1.35),max(im.height+3 for im in imgs))
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,lineheight*len(imgs)))
    for i,im in enumerate(imgs):canvas.alpha_composite(im,(1,i*lineheight+(lineheight-im.height)//2))
    return _ImageTk.PhotoImage(canvas,master=master)

class MathLabel(_ttk.Label):
    """MathText label with an optional StringVar; native Tk controls stay native."""
    def __init__(self,master,text="",textvariable=None,size=10,color="#253946",**kw):
        self._math_var=textvariable;self._math_text=text;self._math_size=size;self._math_color=color;self._math_last=None
        kw.pop("font",None);kw.pop("foreground",None)
        super().__init__(master,**kw)
        self._math_trace=None
        if textvariable is not None:self._math_trace=textvariable.trace_add("write",self._redraw_math)
        self._redraw_math()
        self.bind("<Destroy>",self._remove_math_trace,add="+")
    def _redraw_math(self,*_):
        new=str(self._math_var.get() if self._math_var is not None else self._math_text)
        if new==self._math_last:return
        self._math_last=new
        self._math_image=math_photo(self,new,self._math_size,self._math_color)
        self.configure(image=self._math_image)
    def _remove_math_trace(self,event):
        if event.widget is self and self._math_trace is not None:
            try:self._math_var.trace_remove("write",self._math_trace)
            except _tk.TclError:pass
            self._math_trace=None


INK="#253946";NAVY="#203248";RED="#b6383d";BLUE="#1759a7";GREEN="#16805d";ORANGE="#b56c18";PURPLE="#805ca4";MUTED="#536477";GRID="#dce4ec";BG="#f5f7fa";WHITE="#ffffff"
C0=299792458.; EPS0=8.8541878128e-12; FREQ=9.46e9
LIMITS={"alpha":(0,180,1),"beta1":(0,180,1),"beta2":(0,180,1),"E":(1.,10.,.1),"speed":(.25,3.,.25)}
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
@dataclass(frozen=True)
class Params:
    alpha:float=0.
    beta1:float=45.
    beta2:float=90.
    E:float=5.
    second:bool=False
    def __post_init__(self):
        for k in ("alpha","beta1","beta2","E"):
            lo,hi,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
DEFAULT=Params()
def vec(a):
    """Components (y,z); angles from +y towards +z in the transverse plane."""
    r=np.deg2rad(a);return np.array([np.cos(r),np.sin(r)])
def transverse(a):return np.array([-a[1],a[0]])
def split(e,beta):
    """Incident and transmitted travel +x; reflected travels -x.
    E_R = -E_parallel at the grid (ideal phase reversal), E_T = E_perp.
    """
    w=vec(beta);pass_axis=transverse(w)
    par=float(np.dot(e,w))*w;per=float(np.dot(e,pass_axis))*pass_axis
    return par,per,-par
def model(p):
    inc=p.E*vec(p.alpha);par1,t1,r1=split(inc,p.beta1);par2,t2,r2=split(t1,p.beta2) if p.second else (np.zeros(2),t1.copy(),np.zeros(2))
    norm=lambda e:float(np.dot(e,e))/p.E**2
    return dict(inc=inc,par1=par1,t1=t1,r1=r1,par2=par2,t2=t2,r2=r2,
                T1=norm(t1),R1=norm(r1),T2=norm(t2),R2=norm(r2),
                I0=.5*EPS0*C0*p.E**2)
def phase(p,tau):
    z=model(p);a=np.cos(2*np.pi*np.asarray(tau,float))
    # Signed amplitude along own named vector axis, not magnitude.
    # First input direction is alpha; parallel axis is beta, perpendicular is beta+90°.
    return dict(inc=p.E*a,t1=np.dot(z["t1"],transverse(vec(p.beta1)))*a,
                r1=np.dot(z["r1"],vec(p.beta1))*a,
                t2=np.dot(z["t2"],transverse(vec(p.beta2)))*a if p.second else np.dot(z["t1"],transverse(vec(p.beta1)))*a,
                r2=np.dot(z["r2"],vec(p.beta2))*a)
# Gitterpositionen in Einheiten der Wellenlänge: zwei volle Wellenlängen
# Abstand. Deshalb ist die lokale Zeitphase an beiden Gittern identisch.
GRID2=2.
def wave_field(p,branch,x,tau):
    """E-Vektor und cB-Vektor entlang x/lambda, ideale stationäre Einzelwellen.
    Rückreflexion vom zweiten Gitter endet an Gitter 1 (kein weiterer Durchgang).
    """
    z=model(p);back=branch in ("r1","r2");x=np.asarray(x,float)
    phase=2*np.pi*(np.asarray(tau,float)+x-(2*GRID2 if branch=="r2" else 0)) if back else 2*np.pi*(np.asarray(tau,float)-x)
    e=np.cos(phase)[...,None]*z[branch]
    cb=np.stack((-e[...,1],e[...,0]),axis=-1)*(-1 if back else 1)
    return e,cb
# Orthografische Schrägprojektion: x nach rechts, y nach oben,
# z nach rechts unten; Werte in normierten Darstellungskoordinaten.
ZDX=.30; ZDY=-.29
def project(x,y,z):
    return np.asarray(x)+ZDX*np.asarray(z),np.asarray(y)+ZDY*np.asarray(z)
def angle_at(dx,dy):
    z=dx/ZDX;y=dy-ZDY*z
    if math.hypot(y,z)<.06:return None
    return math.degrees(math.atan2(z,y))%180.
def wire_segments(beta):
    """Endpoints of equally spaced wires in square [-1,1]^2 (y,z)."""
    w=vec(beta);n=transverse(w);out=[]
    for d in np.linspace(-1.35,1.35,15):
        base=d*n;lo=-99.;hi=99.
        for b,v in zip(base,w):
            if abs(v)<1e-12:
                if abs(b)>1:lo,hi=1,0
            else:
                q0,q1=sorted(((-1-b)/v,(1-b)/v));lo=max(lo,q0);hi=min(hi,q1)
        if lo<=hi:out.append((base+lo*w,base+hi*w))
    return out

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root)
        root.title("09 – Polarisation elektromagnetischer Wellen")
        root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        style=ttk.Style(root);style.theme_use("clam");style.configure(".",font=(UI_FONT,10),foreground=INK)
        style.configure("TFrame",background=BG);style.configure("TLabelframe",background=BG);style.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG)
        style.configure("TLabel",background=BG);style.configure("TCheckbutton",background=BG);style.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        self.p=DEFAULT;self.speed=1.;self.tau=0.;self.running=False;self.busy=False;self.job=None;self.last=0.;self.vars={};self.scales={};self.entries={};self.labels={}
        ttk.Label(root,text="09 – Polarisation elektromagnetischer Wellen",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        ttk.Label(root,text="Kursstufe JG1/JG2 · Ideales Drahtgitter: reflektierte und durchgelassene Komponenten",style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar(value=" ");ttk.Label(root,textvariable=self.status,style="Sub.TLabel").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);body.columnconfigure(1,weight=1);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsw",padx=(0,7))
        mode=ttk.LabelFrame(left,text="Drahtgitter",padding=3);mode.pack(fill="x")
        self.second=tk.BooleanVar(value=False);self.secondcheck=ttk.Checkbutton(mode,text="Zweites Drahtgitter (Analysator)",variable=self.second,command=self.change_second);self.secondcheck.pack(anchor="w")
        btns=ttk.Frame(mode);btns.pack(fill="x",pady=3)
        self.parallel=ttk.Button(btns,text="Parallel (0°)",command=lambda:self.set("beta1",self.p.alpha%180));self.parallel.pack(side="left",expand=True,fill="x")
        self.perpendicular=ttk.Button(btns,text="Senkrecht (90°)",command=lambda:self.set("beta1",(self.p.alpha+90)%180));self.perpendicular.pack(side="left",expand=True,fill="x",padx=(3,0))
        MathLabel(mode,text=r"$\alpha$: $E$-Richtung; $\beta$: Draht; ab $+y$ nach $+z$",size=9).pack(anchor="w")
        par=ttk.LabelFrame(left,text="Versuchsparameter",padding=3);par.pack(fill="x");par.columnconfigure(1,weight=1)
        for i,(k,lbl) in enumerate([("alpha",r"$\alpha$ / °"),("beta1",r"$\beta_1$ / °"),("beta2",r"$\beta_2$ / °"),("E",r"$\hat E_\mathrm{ein}$ / (V/m)"),("speed","Tempo / ×")]):
            lo,hi,step=LIMITS[k];self.labels[k]=MathLabel(par,text=lbl,size=10);self.labels[k].grid(row=i,column=0,sticky="w",pady=0)
            v=tk.StringVar(value=fmt(getattr(self.p,k) if k!="speed" else self.speed));self.vars[k]=v
            sc=ttk.Scale(par,from_=lo,to=hi,length=138,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3,pady=0);sc.set(float(v.get().replace(",",".")));self.scales[k]=sc
            e=ttk.Entry(par,width=7,justify="right",textvariable=v);e.grid(row=i,column=2,sticky="e",pady=0);e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k));self.entries[k]=e
        anim=ttk.LabelFrame(left,text="Animation",padding=3);anim.pack(fill="x")
        bar=ttk.Frame(anim);bar.pack(fill="x")
        self.playbtn=ttk.Button(bar,text="Start",command=self.play);self.playbtn.pack(side="left",expand=True,fill="x")
        self.rewindbtn=ttk.Button(bar,text="Anfang",command=self.rewind);self.rewindbtn.pack(side="left",expand=True,fill="x",padx=3)
        self.resetbtn=ttk.Button(bar,text="Startwerte",command=self.reset);self.resetbtn.pack(side="left",expand=True,fill="x")
        ttk.Label(anim,text="Zeitlupe: 1 s = 1 Periode bei Tempo 1",style="Sub.TLabel").pack(anchor="w")
        phbar=ttk.Frame(anim);phbar.pack(fill="x",pady=2)
        self.phasevar=tk.DoubleVar(value=0);self.phasescale=ttk.Scale(phbar,from_=0,to=3,length=105,variable=self.phasevar,command=self.scrub);self.phasescale.pack(side="left",fill="x",expand=True)
        self.phase=tk.StringVar(value=" ");MathLabel(phbar,textvariable=self.phase,size=9).pack(side="right",padx=(4,0))
        views=ttk.Frame(anim);views.pack(fill="x")
        self.showB=tk.BooleanVar(value=True);self.bcheck=ttk.Checkbutton(views,text="Magnetfeld",variable=self.showB,command=self.render);self.bcheck.pack(side="left")
        self.front=tk.BooleanVar(value=False);self.frontcheck=ttk.Checkbutton(views,text="Frontalansicht",variable=self.front,command=self.render);self.frontcheck.pack(side="left",padx=4)
        self.showR=tk.BooleanVar(value=True);self.rcheck=ttk.Checkbutton(views,text="Reflexion",variable=self.showR,command=self.render);self.rcheck.pack(side="left")
        info=ttk.LabelFrame(left,text="Intensitäten (zeitlich gemittelt)",padding=3);info.pack(fill="x")
        self.read=tk.StringVar(value=" ");self.readlabel=MathLabel(info,textvariable=self.read,size=9);self.readlabel.pack(anchor="w")
        self.live=tk.StringVar(value=" ");self.livelabel=MathLabel(info,textvariable=self.live,size=9);self.livelabel.pack(anchor="w",pady=(1,0))
        graph=ttk.Frame(body);graph.grid(row=0,column=1,sticky="nsew")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor=WHITE);self.fig.subplots_adjust(left=.10,right=.93,top=.92,bottom=.12,hspace=.48,wspace=.31)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.10,1.]);self.aG1=self.fig.add_subplot(gs[0,0]);self.aG2=self.fig.add_subplot(gs[0,1]);self.aScene=self.fig.add_subplot(gs[0,:]);self.aTime=self.fig.add_subplot(gs[1,0]);self.aInt=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=graph);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.drag_grid=None
        self.canvas.mpl_connect("button_press_event",self.press_grid)
        self.canvas.mpl_connect("motion_notify_event",self.drag_motion)
        self.canvas.mpl_connect("button_release_event",self.release_grid)
        root.protocol("WM_DELETE_WINDOW",self.close);self.sync();self.render()
    def sync(self):
        p=self.p;self.busy=True
        for k,v in self.vars.items():
            value=self.speed if k=="speed" else getattr(p,k);v.set(fmt(value));self.scales[k].set(value)
            enabled=k!="beta2" or p.second
            for w in (self.scales[k],self.entries[k]):w.state(["!disabled"] if enabled else ["disabled"])
            for w in (self.labels[k],self.scales[k],self.entries[k]):
                if enabled:w.grid()
                else:w.grid_remove()
        self.second.set(p.second);self.busy=False
    def slider(self,k,raw):
        if self.busy or k not in self.entries or self.entries[k].instate(["disabled"]):return
        lo,hi,step=LIMITS[k];self.set(k,min(hi,max(lo,lo+round((float(raw)-lo)/step)*step)))
    def commit(self,k):
        if self.busy or self.entries[k].instate(["disabled"]):return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi,_=LIMITS[k]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError
        except ValueError:
            self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def set(self,k,v):
        if k=="speed":self.speed=v;self.sync();return
        if v==getattr(self.p,k):self.sync();return
        # Angle changes retain phase and animation, retrospectively re-evaluate
        # the stationary model at the new settings (not a transient experiment).
        self.p=replace(self.p,**{k:v});self.sync();self.render()
    def change_second(self):
        self.p=replace(self.p,second=self.second.get());self.sync();self.render()
    def scrub(self,x):
        if self.busy:return
        self.stop();self.tau=float(x);self.render()
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        if self.tau>=3:self.tau=0.
        self.running=True;self.last=time.monotonic();self.playbtn.configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.tau=min(3,self.tau+(now-self.last)*self.speed);self.last=now;self.render(True)
        if self.tau>=3:self.stop()
        else:self.job=self.root.after(55,self.tick)
    def rewind(self):self.stop();self.tau=0.;self.render()
    def reset(self):
        self.stop();self.p=DEFAULT;self.tau=0.;self.speed=1.;self.showB.set(True);self.front.set(False);self.showR.set(True);self.sync();self.render()
    def close(self):self.stop();self.root.destroy()
    def axis(self,a,title,xlabel,ylabel,xlim,ylim):
        a.clear();a.set_title(title,fontsize=10,color=NAVY,pad=3);a.set_xlim(xlim);a.set_ylim(ylim);a.set_xlabel(xlabel,fontsize=9,labelpad=1);a.set_ylabel(ylabel,fontsize=9,labelpad=2);a.grid(True,color=GRID,lw=.6)
        a.spines[['top','right']].set_visible(False);a.tick_params(labelsize=8,colors=INK,pad=2)
        for ax in [a.xaxis,a.yaxis]:ax.set_major_locator(MaxNLocator(5));ax.set_major_formatter(FuncFormatter(lambda v,pos:fmt(v,2)))
    def plane(self,a,beta=None,title=""):
        a.clear();a.set_aspect("equal",adjustable="box");a.set_xlim(-1.25,1.25);a.set_ylim(-1.55,1.25);a.axis("off");a.set_title(title,fontsize=10,color=NAVY,pad=3)
        if beta is not None:
            frame=Rectangle((-1,-1),2,2,facecolor="#f5f7fa",edgecolor=MUTED,lw=1.2);a.add_patch(frame)
            w=vec(beta);n=transverse(w)
            for d in np.linspace(-1.5,1.5,19):
                v0=d*n-3*w;v1=d*n+3*w;line,=a.plot([v0[1],v1[1]],[v0[0],v1[0]],color="#aebbc4",lw=1.25,zorder=1);line.set_clip_path(frame)
            # dashed transmission axis in the plane
            a.plot([-n[1],n[1]],[-n[0],n[0]],color=GREEN,lw=1.1,ls="--",alpha=.85,zorder=2)
        a.text(0,1.09,r"$+y$",color=MUTED,ha="center",fontsize=9)
        a.text(1.05,0,r"$+z$",color=MUTED,va="center",fontsize=9)
        if beta is not None:
            a.text(0,-1.18,r"Rot: ein · Grün: $T$ · Violett: $R$",ha="center",fontsize=8,color=MUTED)
            a.text(0,-1.38,r"Orange: parallel · Blau: $c\vec B$ (ein)",ha="center",fontsize=8,color=MUTED)
        else:
            a.text(0,-1.18,r"Grün: $\vec E$ ($T$) · Blau: $c\vec B$ ($T$)",ha="center",fontsize=8,color=MUTED)
            a.text(0,-1.38,"Ausbreitung: +x",ha="center",fontsize=8,color=MUTED)
        a.plot([0],[0],"o",color=INK,ms=3,zorder=8)
    def add_arrows(self,a,keys):
        arrows={}
        for k,col,ls,lw in keys:
            ar=FancyArrowPatch((0,0),(.1,.1),arrowstyle="-|>",mutation_scale=12,color=col,lw=lw,linestyle=ls,zorder={"inc":7,"t":6,"r":6,"par":4,"B":3}[k],shrinkA=0,shrinkB=0);a.add_patch(ar);arrows[k]=ar
        return arrows
    def update_arrow(self,ar,v):
        ar.set_positions((0,0),(v[1],v[0]));ar.set_visible(np.linalg.norm(v)>1e-8)
    def press_grid(self,event):
        if event.button!=1 or event.xdata is None:return
        if not self.front.get() and event.inaxes is self.aScene:
            # Hit region matches the projected wire-frame parallelogram.
            for k,xc in [("beta1",0.)]+([("beta2",GRID2)] if self.p.second else []):
                z=(event.xdata-xc)/ZDX;y=event.ydata-ZDY*z
                if abs(z)<=1.18 and abs(y)<=1.18:
                    self.drag_grid=(k,xc,"scene");self.drag_motion(event);return
        elif self.front.get():
            if event.inaxes is self.aG1:self.drag_grid=("beta1",0.,"front")
            elif event.inaxes is self.aG2 and self.p.second:self.drag_grid=("beta2",0.,"front")
            if self.drag_grid:self.drag_motion(event)
    def drag_motion(self,event):
        if self.drag_grid is None or event.xdata is None:return
        k,xc,view=self.drag_grid
        if view=="scene":
            if event.inaxes is not self.aScene:return
            a=angle_at(event.xdata-xc,event.ydata)
        else:
            if event.inaxes is not (self.aG1 if k=="beta1" else self.aG2):return
            a=math.degrees(math.atan2(event.xdata,event.ydata))%180. if math.hypot(event.xdata,event.ydata)>.06 else None
        if a is not None:self.set(k,float(round(a)%180))
    def release_grid(self,event):self.drag_grid=None
    def make_scene(self):
        p=self.p;a=self.aScene;a.clear();a.set_xlim(-2.20,4.24 if p.second else 2.67);a.set_ylim(-1.60,1.60);a.axis("off")
        a.set_title("Schrägansicht – Feldverlauf entlang der Ausbreitung",fontsize=10,color=NAVY,pad=3)
        a.plot([-2.08,4.08 if p.second else 2.46],[0,0],color=MUTED,lw=.9,zorder=1)
        # Coordinate triad and direction reference.
        x0=-1.98;y0=-1.02
        for dx,dy,lbl in [( .46,0,r"$+x$"),(0,.40,r"$+y$"),(.25,-.16,r"$+z$")]:
            a.annotate("",xy=(x0+dx,y0+dy),xytext=(x0,y0),arrowprops={"arrowstyle":"->","color":MUTED,"lw":.8})
            a.text(x0+dx+.03,y0+dy+.02,lbl,fontsize=8,color=MUTED)
        # Project the frame and rotate each conducting wire within its own plane.
        self.gridhandles={}
        for k,xc,j in [("beta1",0.,1)]+([("beta2",GRID2,2)] if p.second else []):
            beta=getattr(p,k)
            corner=np.array([project(xc,y,z) for y,z in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            a.add_patch(Polygon(corner,closed=True,facecolor="#f5f7fa",edgecolor=MUTED,alpha=.72,lw=1.3,zorder=2))
            for v,w in wire_segments(beta):
                xx,yy=project(xc,np.array([v[0],w[0]]),np.array([v[1],w[1]]));a.plot(xx,yy,color="#9baebd",lw=1.1,zorder=3)
            d=vec(beta);xx,yy=project(xc,np.array([-.96,.96])*d[0],np.array([-.96,.96])*d[1]);a.plot(xx,yy,color=INK,lw=2.1,zorder=4)
            self.gridhandles[k]=project(xc,.88*d[0],.88*d[1]);a.plot(*self.gridhandles[k],"o",ms=6,mfc=WHITE,mec=INK,mew=1.4,zorder=8)
            a.text(xc,1.42,f"Gitter {j} · {fmt(beta,1)}°",ha="center",fontsize=9,color=NAVY,weight="bold")
            a.text(xc,-1.43,"mit Maus drehen",ha="center",fontsize=8,color=MUTED)
        for x,label,col in [(-1.19,"Einfall 100 %",RED),(.93,f"Hinter 1: {fmt(100*model(p)['T1'],1)} %",GREEN)]+([(3.12,f"Hinter 2: {fmt(100*model(p)['T2'],1)} %",BLUE)] if p.second else []):
            a.text(x,1.18,label,ha="center",fontsize=9,color=col,weight="bold")
        self.scene_specs=[("inc",-2,0,RED,"-",2.1),("t1",0,GRID2 if p.second else 2.35,GREEN,"-",2.3)]
        if p.second:self.scene_specs.append(("t2",GRID2,4,BLUE,"-",2.3))
        if self.showR.get():
            self.scene_specs.append(("r1",-2,0,PURPLE,"--",1.5))
            if p.second:self.scene_specs.append(("r2",0,GRID2,ORANGE,"--",1.5))
        self.scene_curves={};self.scene_arrows={}
        for name,xl,xr,c,ls,lw in self.scene_specs:
            wave,=a.plot([],[],color=c,lw=lw,ls=ls,zorder=5);self.scene_curves[name]=wave
            # At selected x, draw the vector from the reference propagation axis.
            x=(xl+xr)/2
            ar=FancyArrowPatch((x,0),(x,.1),arrowstyle="-|>",mutation_scale=10,color=c,lw=lw,ls=ls,zorder=7,shrinkA=0,shrinkB=0);a.add_patch(ar)
            br=FancyArrowPatch((x,0),(x,.1),arrowstyle="-|>",mutation_scale=8,color=NAVY,lw=1.4,ls=":",zorder=6,shrinkA=0,shrinkB=0);a.add_patch(br)
            self.scene_arrows[name]=(x,ar,br)
        # Position scale and legend (normalized amplitude, real relative phase).
        for x in range(-2,5 if p.second else 3):
            if x not in (-2,0,2):a.text(x,-.93,str(x),fontsize=8,color=MUTED,ha="center")
        a.text(4.10 if p.second else 2.52,-.72,r"$x/\lambda$",fontsize=8,color=MUTED,ha="right")
        # Legend in axes-relative position to remain stable with one/two grids.
        from matplotlib.lines import Line2D
        handles=[Line2D([0],[0],color=RED,lw=2,label="Einfall (+x)"),Line2D([0],[0],color=GREEN,lw=2,label="Gitter 1: T")]
        if p.second:handles.append(Line2D([0],[0],color=BLUE,lw=2,label="Gitter 2: T"))
        if self.showR.get():handles.append(Line2D([0],[0],color=PURPLE,lw=1.5,ls="--",label="Gitter 1: R (−x)"))
        if p.second and self.showR.get():handles.append(Line2D([0],[0],color=ORANGE,lw=1.5,ls="--",label="Gitter 2: R (−x)"))
        if self.showB.get():handles.append(Line2D([0],[0],color=NAVY,lw=1.4,ls=":",label=r"$c\vec B$"))
        a.legend(handles=handles,loc="lower center",bbox_to_anchor=(.50,-.22),ncol=3,fontsize=8,frameon=False,columnspacing=.8,handlelength=1.5,labelspacing=.25)
    def update_scene(self):
        p=self.p;factor=.48/p.E
        for name,xl,xr,c,ls,lw in self.scene_specs:
            x=np.linspace(xl,xr,max(100,int(100*(xr-xl))));e,b=wave_field(p,name,x,self.tau)
            xx,yy=project(x,e[:,0]*factor,e[:,1]*factor);self.scene_curves[name].set_data(xx,yy)
            self.scene_curves[name].set_visible(np.linalg.norm(model(p)[name])>1e-8)
            x,ar,br=self.scene_arrows[name];ev,bv=wave_field(p,name,x,self.tau)
            for item,v,visible in [(ar,ev,True),(br,bv,self.showB.get())]:
                end=project(x,v[0]*factor,v[1]*factor);item.set_positions((x,0),end)
                item.set_visible(visible and np.linalg.norm(v)>1e-8)
    def render(self,synchronous=False):
        p=self.p;z=model(p);a=math.cos(2*math.pi*self.tau);key=(p,self.showB.get(),self.front.get(),self.showR.get())
        static=key!=getattr(self,"_key",None)
        if static:
            self._key=key
            self.aG1.set_visible(self.front.get());self.aG2.set_visible(self.front.get());self.aScene.set_visible(not self.front.get())
            self.make_scene()
            self.plane(self.aG1,p.beta1,"Gitter 1 – Feldzerlegung (normiert)")
            self.g1=self.add_arrows(self.aG1,[("inc",RED,"-",2.5),("par",ORANGE,"--",1.9),("t",GREEN,"-",2.5),("r",PURPLE,"-",2),("B",BLUE,":",1.8)])
            if p.second:
                self.plane(self.aG2,p.beta2,"Gitter 2 – Analysator (normiert)")
                self.g2=self.add_arrows(self.aG2,[("inc",RED,"-",2.5),("par",ORANGE,"--",1.9),("t",GREEN,"-",2.5),("r",PURPLE,"-",2),("B",BLUE,":",1.8)])
            else:
                self.plane(self.aG2,None,"Durchgelassene Welle (+x, normiert)")
                self.g2=self.add_arrows(self.aG2,[("t",GREEN,"-",2.5),("B",BLUE,":",2)])
            self.axis(self.aTime,"Feldstärken an Gitterebenen",r"$t/T$",r"$E$ / (V/m)",(0,3),(-1.16*p.E,1.16*p.E))
            colors={"inc":RED,"t1":GREEN,"r1":PURPLE,"t2":BLUE,"r2":ORANGE}
            names={"inc":r"$E_\mathrm{ein}$","t1":r"$E_{\mathrm{T},1}$ (⊥)","r1":r"$E_{\mathrm{R},1}$ (∥)","t2":r"$E_{\mathrm{T},2}$ (⊥)","r2":r"$E_{\mathrm{R},2}$ (∥)"}
            self.lines={};self.points={}
            for k in (["inc","t1","r1","t2","r2"] if p.second else ["inc","t1","r1"]):
                self.lines[k],=self.aTime.plot([],[],color=colors[k],lw=1.8,label=names[k],ls="--" if k in ["r1","r2"] else "-")
                self.points[k],=self.aTime.plot([],[],"o",color=colors[k],ms=3)
            self.aTime.legend(fontsize=8,ncol=2 if p.second else 1,loc="upper right",framealpha=.9)
            # Intensities are relative to the original input, not instantaneous amplitudes.
            self.aInt.clear();self.aInt.set_title("Intensitätsbilanz: Einzeldurchgänge",fontsize=10,color=NAVY,pad=3);self.aInt.set_ylim(0,110);self.aInt.set_ylabel(r"$I/I_0$ / %",fontsize=9)
            lab=[r"$R_1$",r"$T_1$"]+ ([r"$R_2$",r"$T_2$"] if p.second else [])
            vals=[100*z["R1"],100*z["T1"]]+([100*z["R2"],100*z["T2"]] if p.second else [])
            cols=[PURPLE,GREEN]+([ORANGE,BLUE] if p.second else [])
            self.bars=self.aInt.bar(range(len(vals)),vals,color=cols,width=.65);self.aInt.set_xticks(range(len(vals)),lab);self.aInt.tick_params(labelsize=8);self.aInt.grid(axis="y",color=GRID,lw=.6);self.aInt.set_axisbelow(True);self.aInt.spines[['top','right']].set_visible(False)
            for j,v in enumerate(vals):self.aInt.text(j,min(105,v+3),fmt(v,1)+" %",ha="center",fontsize=8,color=INK)
            self.aInt.text(.5,-.17,r"$T$: durchgelassen · $R$: reflektiert",ha="center",fontsize=8,color=MUTED,transform=self.aInt.transAxes)
            if p.second:self.aInt.text(.5,-.25,r"$R_1+R_2+T_2=100$ %",ha="center",fontsize=8,color=MUTED,transform=self.aInt.transAxes)
        self.update_scene()
        g1=self.g1;g2=self.g2;scale=a/p.E
        for k,v in [("inc",z["inc"]),("par",z["par1"]),("t",z["t1"]),("r",z["r1"]),("B",transverse(z["inc"]))]:
            self.update_arrow(g1[k],v*scale if (k!="B" or self.showB.get()) and (k!="r" or self.showR.get()) else np.zeros(2))
        if p.second:
            for k,v in [("inc",z["t1"]),("par",z["par2"]),("t",z["t2"]),("r",z["r2"]),("B",transverse(z["t1"]))]:
                self.update_arrow(g2[k],v*scale if (k!="B" or self.showB.get()) and (k!="r" or self.showR.get()) else np.zeros(2))
        else:
            self.update_arrow(g2["t"],z["t1"]*scale);self.update_arrow(g2["B"],transverse(z["t1"])*scale if self.showB.get() else np.zeros(2))
        T=np.linspace(0,self.tau,max(2,int(220*self.tau)+2));v=phase(p,T)
        for k,l in self.lines.items():l.set_data(T,v[k]);self.points[k].set_data([self.tau],[v[k][-1]])
        read=f"$T_1=\\sin^2(\\alpha-\\beta_1)$ = {fmt(100*z['T1'],1)} %"
        if p.second:
            read+=f"\n$T_2=T_1\\cos^2(\\beta_2-\\beta_1)$ = {fmt(100*z['T2'],1)} %\n$R_1$ = {fmt(100*z['R1'],1)} %  ·  $R_2$ = {fmt(100*z['R2'],1)} % "
        else:read+=f"\n$R_1=\\cos^2(\\alpha-\\beta_1)$ = {fmt(100*z['R1'],1)} %\n$T_1+R_1$ = 100 %"
        if self.read.get()!=read:self.read.set(read)
        live=f"$\\hat E_\\mathrm{{T,1}}$ = {fmt(np.linalg.norm(z['t1']))} V/m  ·  $\\hat E_\\mathrm{{R,1}}$ = {fmt(np.linalg.norm(z['r1']))} V/m"
        if p.second:live+=f"\n$\\hat E_\\mathrm{{T,2}}$ = {fmt(np.linalg.norm(z['t2']))} V/m  ·  $\\hat E_\\mathrm{{R,2}}$ = {fmt(np.linalg.norm(z['r2']))} V/m"
        if self.live.get()!=live:self.live.set(live)
        self.phase.set(f"$t/T$ = {fmt(self.tau)}  ·  $t$ = {fmt(self.tau/FREQ*1e9)} ns")
        self.busy=True;self.phasevar.set(self.tau);self.busy=False
        self.status.set("Zwei ideale Gitter: Einzelpass ohne Mehrfachreflexion. Gitter mit Maus ziehen; R nach −x, T nach +x." if p.second else "Ideales verlustfreies Gitter: R nach −x (Phasenumkehr π), T nach +x. Gitter mit Maus drehen.")
        if synchronous:self.canvas.draw()
        else:self.canvas.draw_idle()

if __name__=="__main__":
    if "--test" in sys.argv:
        class Tests(unittest.TestCase):
            def test_parallel(self):
                z=model(replace(DEFAULT,beta1=0));self.assertAlmostEqual(z["T1"],0);self.assertAlmostEqual(z["R1"],1);self.assertTrue(np.allclose(z["r1"],-z["inc"]))
            def test_perpendicular(self):
                z=model(replace(DEFAULT,beta1=90));self.assertAlmostEqual(z["T1"],1);self.assertAlmostEqual(z["R1"],0);self.assertTrue(np.allclose(z["t1"],z["inc"]))
            def test_split(self):
                z=model(DEFAULT);self.assertAlmostEqual(z["T1"],.5);self.assertTrue(np.allclose(z["t1"]+z["par1"],z["inc"]));self.assertAlmostEqual(float(np.dot(z["t1"],z["par1"])),0)
            def test_analyzer(self):
                for b in [0,45,90,135,180]:
                    p=replace(DEFAULT,second=True,beta2=b);z=model(p);self.assertAlmostEqual(z["T2"],z["T1"]*math.cos(math.radians(p.beta2-p.beta1))**2);self.assertAlmostEqual(z["R1"]+z["R2"]+z["T2"],1)
            def test_B(self):
                z=model(DEFAULT);self.assertAlmostEqual(float(np.dot(z["t1"],transverse(z["t1"]))),0)
            def test_phase(self):
                s=phase(DEFAULT,np.array([0,.25,.5]));self.assertTrue(np.allclose(s["inc"],[DEFAULT.E,0,-DEFAULT.E]))
        unittest.main(argv=[sys.argv[0]])
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
