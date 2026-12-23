#!/usr/bin/env python3
"""EW08 – Mikrowellenversuche: Reflexion, Transmission und Brechung.
Python 3, NumPy, Matplotlib, Tkinter. --test: Modelltests ohne GUI.
Idealisierte verlustfreie Medien, idealer Leiter und geometrische Optik.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, Arc
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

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


INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
C0=299792458.; LAMBDA_GHZ_CM=C0*1e-7
@dataclass(frozen=True)
class Params:
    f:float=9.46 # GHz
    n:float=1.5
    alpha:float=30. # degrees
    apex:float=40.
    tempo:float=1.
    detector:float=2.38 # cm; adjusted to domain at frequency change
    material:str="diel"
    mode:str="wave"
    def __post_init__(self):
        for k,lo,hi in (("f",2,12),("n",1,4),("alpha",0,70),("apex",20,65),("tempo",.1,2),("detector",0,60)):
            v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Außerhalb des Bereichs.")
        if self.material not in ("diel","metal") or self.mode not in ("wave","standing","prism"):raise ValueError("Ungültige Betriebsart.")
    @property
    def lam(self):return LAMBDA_GHZ_CM/self.f
    @property
    def limit(self):return 4*self.lam

def fresnel(n,material="diel"):
    """E amplitude coefficients and power fractions at normal incidence."""
    if material=="metal":return dict(r=-1.,t=0.,R=1.,T=0.)
    r=(1-n)/(1+n);t=2/(1+n)
    return dict(r=r,t=t,R=r*r,T=n*t*t)

def interface(p,x,phase):
    """x in cm, E/E0, phase in periods. E tangential; incidence from vacuum."""
    x=np.asarray(x,float);k=2*np.pi/p.lam;w=2*np.pi*phase
    co=fresnel(p.n,p.material)
    i=np.cos(k*x-w);r=co["r"]*np.cos(k*x+w);tr=co["t"]*np.cos(k*p.n*x-w)
    return dict(incident=np.where(x<=0,i,np.nan),reflected=np.where(x<=0,r,np.nan),transmitted=np.where(x>=0,tr,np.nan),
        total=np.where(x<=0,i+r,tr))

def standing(p,d,phase):
    # d >=0 is distance to PEC, x=-d. E incident+reflected.
    d=np.asarray(d,float);k=2*np.pi/p.lam;w=2*np.pi*phase
    E=-2*np.sin(k*d)*np.sin(w);response=np.sin(k*d)**2
    return E,response

def prism_geometry(n,alpha,apex):
    """Triangle: entry x=0, outward exit normal at +apex to +x.
    Source ray angle alpha to first inward normal. Rays exact at both faces."""
    a,A=map(math.radians,(alpha,apex))
    b=math.asin(math.sin(a)/n); normal=np.array([math.cos(A),math.sin(A)])
    ent=np.array([0.,0.]);inside=np.array([math.cos(b),math.sin(b)])
    tri=np.array([[0.,3.],[6*math.tan(A),-3.],[0.,-3.]])
    out=inside*(3*math.sin(A)/np.dot(normal,inside));i2=b-A;arg=n*math.sin(i2)
    tir=abs(arg)>1+1e-12
    if not tir:
        e=math.asin(max(-1.,min(1.,arg)));direction=np.array([math.cos(A+e),math.sin(A+e)])
        nextpt=out+3.0*direction
    else:
        e=None;direction=inside-2*np.dot(inside,normal)*normal
        candidates=[]
        if direction[0]<-1e-12:
            t=-out[0]/direction[0];hit=out+t*direction
            if t>1e-10 and -3-1e-9<=hit[1]<=3+1e-9:candidates.append((t,hit))
        if direction[1]<-1e-12:
            t=(-3-out[1])/direction[1];hit=out+t*direction
            if t>1e-10 and -1e-9<=hit[0]<=tri[1,0]+1e-9:candidates.append((t,hit))
        if not candidates:raise ValueError("Kein weiterer Schnittpunkt im Prisma.")
        nextpt=min(candidates,key=lambda v:v[0])[1]
    incoming=np.array([math.cos(a),math.sin(a)])
    return dict(tri=tri,entry=ent,exit=out,inc=incoming,inside=inside,normal=normal,outdir=direction,end=nextpt,
        alpha1=alpha,beta1=math.degrees(b),alpha2=math.degrees(abs(i2)),beta2=None if e is None else math.degrees(abs(e)),signed_i2=i2,signed_e=e,tir=tir)

def fmt(x,d=3):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,d)+" · 10"+str(e).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}").replace(".",",").replace("-","−")
def fmt_math(x,d=3):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)));return fmt(x/10**e,d)+r" $\cdot 10^{"+str(e)+"}$"
    return fmt(x,d)
def parse(s):
    v=float(str(s).replace("−","-").replace(",",".").strip())
    if not math.isfinite(v):raise ValueError("Nur endliche Zahlen erlaubt.")
    return v

class App:
    specs=(("f",r"Frequenz $f$ / GHz",2,12,.01,2),("n",r"Brechzahl $n$",1,4,.05,2),("alpha",r"Einfallswinkel $\alpha_1$ / °",0,70,1,0),("apex",r"Prismenwinkel $\gamma$ / °",20,65,1,0),("detector",r"Detektorabstand $d$ / cm",0,60,.01,2),("tempo","Tempo ×",.1,2,.1,1))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.phase=0.;self.running=False;self.last=time.monotonic();self.sync=False;self.marks=[None,None]
        root.title("EW08 – Mikrowellenversuche: Reflexion, Transmission und Brechung");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure("TFrame",background=BG);sty.configure("TLabel",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TButton",font=(UI_FONT,10));sty.configure("TCheckbutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TRadiobutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TEntry",font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="EW08  Mikrowellenversuche: Reflexion, Transmission und Brechung",fg="#203248",bg="#f5f7fa",font=(UI_FONT,16,"bold"),padx=10,pady=8,anchor="w").pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        self.modetab=ttk.Frame(root,padding=(10,2));self.modevar=tk.StringVar(value=self.p.mode);self.modebuttons={}
        for label,k in (("Reflexion und Transmission","wave"),("Stehende Mikrowellen","standing"),("Brechung am Prisma","prism")):
            b=ttk.Radiobutton(self.modetab,text=label,value=k,variable=self.modevar,command=lambda:self.set_mode(self.modevar.get()));b.pack(side="left",padx=8);self.modebuttons[k]=b
        self.modetab.pack(side="top",fill="x")
        ctl=ttk.Frame(root,padding=(10,3));self.ctl=ctl; self.vars={};self.entries={};self.scales={};self.groups={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));self.groups[k]=f;f.columnconfigure(0,weight=1)
            MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v
            sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=3);self.scales[k]=sc
            e=ttk.Entry(f,width=7,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e
            e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));self.options=options;self.matvar=tk.StringVar(value=self.p.material);self.matbuttons={}
        self.waveopts=ttk.Frame(options)
        for label,k in (("Verlustfreies Dielektrikum","diel"),("Ideales Metall","metal")):
            b=ttk.Radiobutton(self.waveopts,text=label,value=k,variable=self.matvar,command=lambda:self.change("material",self.matvar.get()));b.pack(side="left",padx=4);self.matbuttons[k]=b
        self.standopts=ttk.Frame(options);self.markbuttons=[]
        for i in range(2):
            b=ttk.Button(self.standopts,text=f"Position {'AB'[i]} merken",command=lambda j=i:self.mark(j));b.pack(side="left",padx=4);self.markbuttons.append(b)
        self.clearbut=ttk.Button(self.standopts,text="Messung löschen",command=self.clear);self.clearbut.pack(side="left",padx=4)
        self.status=ttk.Label(options,text="",foreground=RED);self.status.pack(side="right",padx=4)
        bar=ttk.Frame(root,padding=(10,3));self.play=ttk.Button(bar,text="Start",command=self.toggle,width=9);self.play.pack(side="left",padx=(4,5))
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=5)
        self.resetbut=ttk.Button(bar,text="Zurücksetzen",command=self.reset,width=14);self.resetbut.pack(side="left",padx=5)
        self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=1,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8)
        self.time_text=tk.StringVar(value=r"$t/T_0$ = 0");time_box=ttk.Frame(bar,width=155,height=24);time_box.pack(side="right",fill="y");time_box.pack_propagate(False);MathLabel(time_box,textvariable=self.time_text,size=10,color=INK).pack(side="left")
        self.readvar=tk.StringVar();read=ttk.Frame(root,padding=(12,3));MathLabel(read,textvariable=self.readvar,size=10,color=INK).pack(side="left")
        bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(side="top",fill="both",expand=True,padx=8,pady=(5,2))
        self.canvas.mpl_connect("button_press_event",self.plot_click);self.controls();self.build();self.update();root.after(35,self.tick)
    def fit_canvas(self):
        from types import SimpleNamespace
        w=self.canvas.get_tk_widget().winfo_width();h=self.canvas.get_tk_widget().winfo_height()
        if w>100 and h>80 and (abs(self.figure.bbox.width-w)>1.1 or abs(self.figure.bbox.height-h)>1.1):self.canvas.resize(SimpleNamespace(width=w,height=h))
    def controls(self):
        self.sync=True
        for g in self.groups.values():g.grid_forget()
        for i in range(6):self.ctl.columnconfigure(i,weight=0)
        keys={"wave":["f","n","tempo"],"standing":["f","detector","tempo"],"prism":["f","n","alpha","apex"]}[self.p.mode]
        if self.p.mode=="wave" and self.p.material=="metal":keys=["f","tempo"]
        for i,k in enumerate(keys):self.ctl.columnconfigure(i,weight=1);self.groups[k].grid(row=0,column=i,sticky="ew")
        self.waveopts.pack_forget();self.standopts.pack_forget()
        if self.p.mode=="wave":self.waveopts.pack(side="left")
        if self.p.mode=="standing":self.standopts.pack(side="left")
        self.scales["detector"].configure(to=self.p.limit)
        for b in (self.play,self.begin,self.timescale):
            b.state(["disabled"] if self.p.mode=="prism" else ["!disabled"])
        self.sync=False
    def set_mode(self,mode):
        if mode==self.p.mode:return
        self.stop();self.phase=0.;self.p=replace(self.p,mode=mode);self.controls();self.build();self.update()
    def axes(self,a,title,xlabel,ylabel):
        a.set_title(title,loc="left",fontweight="bold",fontsize=11,color=INK,pad=8);a.set_xlabel(xlabel,fontsize=10,color=INK);a.set_ylabel(ylabel,fontsize=10,color=INK)
        a.spines[["top","right"]].set_visible(False);a.grid(color=GRID,linewidth=.7);a.tick_params(labelsize=9);a.xaxis.set_major_locator(MaxNLocator(9));a.yaxis.set_major_locator(MaxNLocator(5))
        a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_math(x,2)));a.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt_math(y,2)))
    def build(self):
        self.figure.clear();p=self.p
        if p.mode=="wave":
            self.ax=self.figure.add_subplot(111);self.figure.subplots_adjust(left=.085,right=.97,bottom=.15,top=.79)
            a=self.ax;self.axes(a,"Tangentiales elektrisches Feld bei senkrechtem Einfall",r"Ort $x$ / cm",r"$E/E_0$");a.set_title("Tangentiales elektrisches Feld bei senkrechtem Einfall",loc="left",fontweight="bold",fontsize=11,color=INK,pad=30)
            self.x=np.linspace(-p.limit,p.limit,2401);a.set(xlim=(-p.limit,p.limit),ylim=(-2.6,2.6))
            a.axvspan(0,p.limit,color="#dce8f1" if p.material=="diel" else "#e2e4e6",alpha=.7);a.axvline(0,color=GREY,lw=1.4);a.axhline(0,color=GREY,lw=.8)
            a.text(.03,.94,"Vakuum / Luft (ideal)",transform=a.transAxes,color=INK,fontsize=10);a.text(.68,.94,"Dielektrikum (ideal)" if p.material=="diel" else "Idealer Leiter",transform=a.transAxes,color=INK,fontsize=10)
            self.lines={}
            for k,c,ls,w,label in (("incident",BLUE,"--",1.3,"Einfallend →"),("reflected",RED,"--",1.3,"Reflektiert ←"),("transmitted",PURPLE,"--",1.3,"Transmittiert →"),("total",GREEN,"-",2.3,"Resultierendes Feld")):
                self.lines[k],=a.plot([],[],color=c,linestyle=ls,lw=w,label=label,zorder=3 if k=="total" else 4)
            self.lines["transmitted"].set_visible(p.material=="diel")
            a.legend(handles=[l for l in self.lines.values() if l.get_visible()],loc="lower center",bbox_to_anchor=(.5,1.005),ncol=4,fontsize=9,frameon=False,borderaxespad=0.)
        elif p.mode=="standing":
            gs=self.figure.add_gridspec(2,1,left=.085,right=.97,bottom=.12,top=.91,hspace=.53);self.ax=self.figure.add_subplot(gs[0]);self.ax2=self.figure.add_subplot(gs[1]);self.x=np.linspace(0,p.limit,2401)
            self.axes(self.ax,"Stehende Mikrowelle am idealen Metall",r"Abstand $d$ / cm",r"$E/E_0$");self.axes(self.ax2,"Relativer Detektorausschlag (zeitlich gemittelt)",r"Abstand $d$ / cm",r"$\langle E^2\rangle/\langle E^2\rangle_\mathrm{max}$")
            self.ax.xaxis.set_label_coords(.91,-.20);self.ax.set(xlim=(0,p.limit),ylim=(-2.15,2.15));self.ax2.set(xlim=(0,p.limit),ylim=(-.05,1.12));self.ax.axvline(0,color=GREY,lw=3);self.ax2.axvline(0,color=GREY,lw=3);self.ax.axhline(0,color=GREY,lw=.8)
            self.line,=self.ax.plot([],[],color=BLUE,lw=2);self.response,=self.ax2.plot(self.x,standing(p,self.x,0)[1],color=GREEN,lw=2)
            self.det1=self.ax.axvline(p.detector,color=PURPLE,ls=":",lw=1.5);self.det2=self.ax2.axvline(p.detector,color=PURPLE,ls=":",lw=1.5);self.dot1,=self.ax.plot([],[],"o",color=PURPLE,ms=5);self.dot2,=self.ax2.plot([],[],"o",color=PURPLE,ms=5)
            self.marklines=[self.ax2.axvline(0,color=c,ls="--",lw=1.3,visible=False) for c in (RED,BLUE)]
            self.marktexts=[self.ax2.text(0,1.075,l,color=c,ha="center",va="bottom",visible=False) for l,c in zip(("A","B"),(RED,BLUE))]
        else:
            self.ax=self.figure.add_subplot(111);self.figure.subplots_adjust(left=.075,right=.97,bottom=.08,top=.9);self.draw_prism()
    def draw_prism(self):
        a=self.ax;a.clear();q=prism_geometry(self.p.n,self.p.alpha,self.p.apex);a.set_aspect("equal",adjustable="box");a.axis("off")
        a.set_title("Strahlenmodell: Brechung an beiden Prismenflächen",loc="left",fontsize=12,fontweight="bold",color=INK,pad=5)
        a.add_patch(Polygon(q["tri"],closed=True,facecolor="#dce8f1",edgecolor=INK,lw=1.8))
        def segment(v,w,c,lw=2):
            a.add_patch(FancyArrowPatch(v,w,arrowstyle="-|>",mutation_scale=12,color=c,lw=lw,shrinkA=0,shrinkB=0))
        start=q["entry"]-3*q["inc"];segment(start,q["entry"],BLUE);segment(q["entry"],q["exit"],GREEN);segment(q["exit"],q["end"],RED if q["tir"] else PURPLE)
        for pt,n in ((q["entry"],np.array([1.,0.])),(q["exit"],q["normal"])):
            v=pt-1.6*n;w=pt+1.6*n;a.plot([v[0],w[0]],[v[1],w[1]],color=GREY,ls="--",lw=1.2)
            a.plot(pt[0],pt[1],"o",color=INK,ms=4)
        # Angles are always measured from the normal, not the interface.
        def arc(pt,v,w,r,c,name):
            a0=math.atan2(v[1],v[0]);a1=math.atan2(w[1],w[0]);delta=(a1-a0+math.pi)%(2*math.pi)-math.pi
            t=np.linspace(a0,a0+delta,40);a.plot(pt[0]+r*np.cos(t),pt[1]+r*np.sin(t),color=c,lw=1)
            if abs(delta)>.14 and name:
                mid=a0+delta/2;pos=pt+(r+.26)*np.array([np.cos(mid),np.sin(mid)]);a.text(*pos,name,ha="center",va="center",color=c,fontsize=8)
        distance=float(np.linalg.norm(q["exit"]-q["entry"]));ri=min(.75,distance*.25)
        arc(q["entry"],[-1,0],-q["inc"],.7,BLUE,r"$\alpha_1$");arc(q["entry"],[1,0],q["inside"],ri,GREEN,r"$\beta_1$" if distance>1.8 else "")
        arc(q["exit"],-q["normal"],-q["inside"],ri,GREEN,r"$\alpha_2$" if distance>1.8 else "")
        arc(q["exit"],-q["normal"] if q["tir"] else q["normal"],q["outdir"],.95,RED if q["tir"] else PURPLE,r"$\alpha_2'$" if q["tir"] else r"$\beta_2$")
        a.text(start[0],start[1]-.32,"Sender",ha="center",color=BLUE,fontsize=9)
        v=q["outdir"];pos=(q["exit"]+q["end"])/2+.43*np.array([v[1],-v[0]])
        a.text(*pos,"Totalreflexion" if q["tir"] else "Austretend",ha="center",color=RED if q["tir"] else PURPLE,fontsize=9)
        a.text(q["tri"][:,0].mean(),-2.2,r"Prisma   $n$ = "+fmt(self.p.n,2),ha="center",color=INK,fontsize=11)
        a.text(q["entry"][0]-.38,q["entry"][1]+.3,"1",ha="right",color=INK,fontsize=10);a.text(q["exit"][0]+.25,q["exit"][1]+.25,"2",ha="left",color=INK,fontsize=10)
        a.text(.02,.07,"Gestrichelt: Flächennormalen. Winkel zur Normalen.",transform=a.transAxes,fontsize=9,color=GREY)
        allp=np.vstack([q["tri"],start,q["end"],q["exit"]+1.6*q["normal"],q["entry"]-np.array([1.6,0])])
        a.set_xlim(allp[:,0].min()-1.6,allp[:,0].max()+1.8);a.set_ylim(allp[:,1].min()-1.,allp[:,1].max()+1.)
    def update(self,draw=True):
        self.fit_canvas();p=self.p
        if p.mode=="wave":
            q=interface(p,self.x,self.phase);co=fresnel(p.n,p.material)
            for k,line in self.lines.items():line.set_data(self.x,q[k])
            note="Ideal: keine Absorption. Reale Stoffe können teilweise absorbieren." if p.material=="diel" else "Idealer Leiter: tangentiales Feld an der Oberfläche null; reale Metalle können Verluste haben."
            self.readvar.set(r"$\lambda_0$ = "+fmt_math(p.lam)+r" cm    $r_E$ = "+fmt_math(co["r"])+r"    $t_E$ = "+fmt_math(co["t"])+r"    $R$ = "+fmt_math(100*co["R"],2)+r" %    $T$ = "+fmt_math(100*co["T"],2)+r" %    $R+T$ = 100 %" +"\n"+(("Im Dielektrikum: "+r"$\lambda$ = "+fmt_math(p.lam/p.n)+r" cm, $f$ unverändert.   ") if p.material=="diel" else "")+note)
        elif p.mode=="standing":
            E,D=standing(p,self.x,self.phase);self.line.set_data(self.x,E)
            d=p.detector;e,h=standing(p,d,self.phase);self.det1.set_xdata([d,d]);self.det2.set_xdata([d,d]);self.dot1.set_data([d],[e]);self.dot2.set_data([d],[h])
            for i,pos in enumerate(self.marks):
                self.marklines[i].set_visible(pos is not None);self.marktexts[i].set_visible(pos is not None)
                if pos is not None:self.marklines[i].set_xdata([pos,pos]);self.marktexts[i].set_x(pos)
            a,b=self.marks;line=r"$\lambda_0$ = "+fmt_math(p.lam)+r" cm    $d$ = "+fmt_math(d,2)+r" cm    Detektorausschlag = "+fmt_math(float(h),3)
            if a is not None and b is not None:
                dist=abs(a-b);cv=2*dist/100*p.f*1e9
                good=abs(dist-p.lam/2)<.1*p.lam and standing(p,a,0)[1]>.8 and standing(p,b,0)[1]>.8
                line2=r"$d_A$ = "+fmt_math(a,2)+r" cm    $d_B$ = "+fmt_math(b,2)+r" cm    $\Delta d$ = "+fmt_math(dist,2)+r" cm    $c_\mathrm{mess}=2\Delta d f$ = "+fmt_math(cv,3)+" m/s"+(" (benachbarte Maxima)" if good else " – nur für benachbarte Maxima gültig!")
            else:line2="Virtuelle Messung: zwei benachbarte Maxima anfahren und Positionen A/B merken. Kein Netto-Energiefluss der ideal stehenden Welle."
            self.readvar.set(line+"\n"+line2)
        else:
            q=prism_geometry(p.n,p.alpha,p.apex)
            line=r"$\alpha_1$ = "+fmt_math(q["alpha1"],2)+r"°    $\beta_1$ = "+fmt_math(q["beta1"],2)+r"°    $\alpha_2$ = "+fmt_math(q["alpha2"],2)+r"°    "+("Totalreflexion an Fläche 2; weiterer Verlauf nicht verfolgt" if q["tir"] else r"$\beta_2$ = "+fmt_math(q["beta2"],2)+"°")
            line2=r"$\lambda_0$ = "+fmt_math(p.lam)+r" cm    $\lambda$ im Prisma = "+fmt_math(p.lam/p.n)+r" cm    $f$ bleibt unverändert.  Strahlenbild ohne Welleninterferenz."
            self.readvar.set(line+"\n"+line2)
        self.sync=True;self.timevar.set(self.phase);self.time_text.set("Strahlenmodell" if p.mode=="prism" else r"$t/T_0$ = "+fmt_math(self.phase,2)+r"   (Zeitlupe)");self.sync=False
        if draw:self.canvas.draw_idle()
    def plot_click(self,e):
        if self.p.mode=="standing" and e.button==1 and e.inaxes in (self.ax,self.ax2) and e.xdata is not None:self.slider("detector",e.xdata)
    def mark(self,i):self.marks[i]=self.p.detector;self.update()
    def clear(self):self.marks=[None,None];self.update()
    def fill_entry(self,key):
        d=next(x[-1] for x in self.specs if x[0]==key);e=self.entries[key];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,key),d))
    def change(self,key,val):
        new=replace(self.p,**{key:val})
        if new==self.p:return
        if key=="f":new=replace(new,detector=min(new.detector,new.limit));self.marks=[None,None]
        if key not in ("tempo","detector"):self.stop();self.phase=0.
        self.p=new;self.sync=True
        if key in self.vars:self.vars[key].set(getattr(new,key));self.fill_entry(key)
        if key=="f":self.vars["detector"].set(new.detector);self.fill_entry("detector")
        self.sync=False
        if key not in ("tempo","detector"):self.controls();self.build()
        self.update()
    def limits(self,key):
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==key)
        if key=="detector":hi=self.p.limit
        return lo,hi,step,d
    def slider(self,key,val):
        if self.sync:return
        lo,hi,step,d=self.limits(key);v=min(hi,max(lo,round(round((float(val)-lo)/step)*step+lo,5)))
        self.change(key,v);self.fill_entry(key);self.status.configure(text="")
    def commit(self,key):
        try:
            v=parse(self.entries[key].get());lo,hi,step,d=self.limits(key)
            if not lo<=v<=hi+(0.005 if key=="detector" else 0.):raise ValueError("Außerhalb des Bereichs.")
            self.change(key,min(hi,max(lo,round(round((v-lo)/step)*step+lo,5))));self.status.configure(text="")
        except (ValueError,TypeError):self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill_entry(key)
    def scrub(self,val):
        if self.sync or self.p.mode=="prism":return
        self.stop();self.phase=min(1.,max(0.,float(val)));self.update()
    def toggle(self):
        if self.p.mode=="prism":return
        if self.running:self.stop();return
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):self.running=False;self.play.configure(text="Start")
    def rewind(self):self.stop();self.phase=0.;self.update()
    def reset(self):
        self.stop();self.p=Params();self.phase=0.;self.marks=[None,None];self.sync=True
        for k,*_ in self.specs:self.vars[k].set(getattr(self.p,k));self.fill_entry(k)
        self.modevar.set(self.p.mode);self.matvar.set(self.p.material);self.sync=False;self.status.configure(text="");self.controls();self.build();self.update()
    def tick(self):
        self.fit_canvas();now=time.monotonic();dt=max(0.,now-self.last);self.last=now
        if self.running:
            self.phase=(self.phase+dt*self.p.tempo)%1.;self.update(draw=False);self.canvas.draw()
        self.root.after(40,self.tick)

class ModelTests(unittest.TestCase):
    def test_fresnel(self):
        for n in (1,1.2,1.5,2,4):
            q=fresnel(n);self.assertAlmostEqual(q["R"]+q["T"],1.);self.assertAlmostEqual(1+q["r"],q["t"]);self.assertAlmostEqual(1-q["r"],n*q["t"])
        self.assertAlmostEqual(fresnel(1.5)["R"],.04)
    def test_metal(self):
        p=Params(material="metal")
        self.assertEqual(fresnel(p.n,p.material),dict(r=-1.,t=0.,R=1.,T=0.))
        for phase in np.linspace(0,1,41):self.assertAlmostEqual(float(interface(p,0,phase)["total"]),0.);self.assertAlmostEqual(float(interface(p,1,phase)["total"]),0.)
    def test_continuity(self):
        p=Params(n=3)
        for phase in np.linspace(0,1,41):
            q=interface(p,0,phase);self.assertAlmostEqual(float(q["incident"]+q["reflected"]),float(q["transmitted"]))
    def test_wavelength(self):
        p=Params(n=2.5);a=interface(p,np.array([.3,.3+p.lam/p.n]),.12)["transmitted"];np.testing.assert_allclose(a[0],a[1],atol=1e-12)
    def test_standing(self):
        p=Params();nodes=np.arange(9)*p.lam/2;anti=(np.arange(8)+.5)*p.lam/2
        np.testing.assert_allclose(standing(p,nodes,.25)[1],0,atol=1e-14);np.testing.assert_allclose(standing(p,anti,.25)[1],1)
        self.assertAlmostEqual(2*(anti[1]-anti[0])/100*p.f*1e9,C0)
    def test_mean(self):
        p=Params();d=p.lam/7;ph=np.arange(1024)/1024
        E,_=standing(p,d,ph);self.assertAlmostEqual(np.mean(E*E)/2,float(standing(p,d,0)[1]))
    def test_snell(self):
        for n in (1,1.5,2,4):
            for a in (0,20,45,70):
                for A in (20,40,65):
                    q=prism_geometry(n,a,A);self.assertAlmostEqual(math.sin(math.radians(a)),n*math.sin(math.radians(q["beta1"])))
                    if q["tir"]:self.assertGreater(n*math.sin(math.radians(q["alpha2"])),1-1e-12);self.assertAlmostEqual(np.dot(q["outdir"],q["normal"]),-np.dot(q["inside"],q["normal"]))
                    else:self.assertAlmostEqual(n*math.sin(math.radians(q["alpha2"])),math.sin(math.radians(q["beta2"])))
    def test_geometry(self):
        for n in (1,1.3,2,4):
            for a in (0,20,45,70):
                for A in (20,40,65):
                    q=prism_geometry(n,a,A);self.assertAlmostEqual(np.dot(q["normal"],q["exit"]),3*math.sin(math.radians(A)));self.assertGreaterEqual(q["exit"][1],-3);self.assertLessEqual(q["exit"][1],3)
                    if q["tir"]:self.assertTrue(abs(q["end"][0])<1e-8 or abs(q["end"][1]+3)<1e-8)
                    else:self.assertGreaterEqual(np.dot(q["outdir"],q["normal"]),-1e-12)
    def test_n_equal(self):
        q=prism_geometry(1,45,40);np.testing.assert_allclose(q["inc"],q["inside"]);np.testing.assert_allclose(q["inc"],q["outdir"])
    def test_bounds(self):
        for kw in (dict(f=0),dict(n=.9),dict(alpha=90),dict(apex=0),dict(tempo=float("nan")),dict(detector=100),dict(mode="bad")):
            with self.assertRaises(ValueError):Params(**kw)
        self.assertEqual(parse("9,46"),9.46)
        with self.assertRaises(ValueError):parse("nan")

def main():
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
