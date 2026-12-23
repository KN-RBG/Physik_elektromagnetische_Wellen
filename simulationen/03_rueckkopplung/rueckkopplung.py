#!/usr/bin/env python3
"""EW03 – Elektromagnetische Schwingungen durch Rückkopplung.
Python 3, NumPy, Matplotlib, Tkinter. --test: Modelltests ohne GUI.
Idealisiertes autarkes LC-Rückkopplungsmodell mit induktiver Phasensteuerung.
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
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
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
CYCLES=16; NS=256; U_SEED=.08; U_SAT=1.
@dataclass(frozen=True)
class Params:
    L:float=20. # mH
    C:float=.5  # µF
    R:float=20. # Ohm
    gain:float=2.5 # dimensionless small-amplitude feedback
    tempo:float=1.
    polarity:int=1 # 0 disconnected, +1 positive, -1 reverse
    mode:str="meissner"
    def __post_init__(self):
        for k,lo,hi in (("L",10,100),("C",.1,1),("R",5,35),("gain",0,3),("tempo",.1,2)):
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError("Außerhalb des Bereichs.")
        if self.polarity not in (-1,0,1) or self.mode not in ("meissner","tap"):raise ValueError("Ungültige Betriebsart.")
    @property
    def l(self):return self.L*1e-3
    @property
    def c(self):return self.C*1e-6
    @property
    def z(self):return math.sqrt(self.l/self.c)
    @property
    def scale(self):return math.sqrt(self.l*self.c)
    @property
    def period(self):return 2*math.pi*self.scale
    @property
    def r(self):return self.R/self.z

def feedback(p,u,j):
    """u [V], j = Z0 I [V]; normalized induction signal g = L dI/dt [V].
    Positive charging current jfb=Z0 Ifb [V], controlled only by resonator state."""
    g=u-p.r*j
    e=.5*(u*u+j*j)
    gate=np.minimum(np.maximum(0.,p.polarity*g),np.maximum(0.,p.polarity*u))
    jfb=2*p.r*p.gain*gate/(1.+2*e/U_SAT**2)
    return g,jfb

def rhs(p,y):
    # Dimensionless time τ=t/√LC; work accumulators in C·V².
    u,j=y[:2];g,jfb=feedback(p,u,j);power=u*jfb
    return np.array([-j+jfb,g,p.r*j*j,max(power,0.),max(-power,0.)])

def solution(p):
    """Fixed-step RK4, 256 integration steps per ideal period; no external oscillator."""
    dt=2*math.pi/NS; n=CYCLES*NS
    a=np.empty((n+1,5));a[0]=[U_SEED,0.,0.,0.,0.]
    for k in range(n):
        y=a[k];k1=rhs(p,y);k2=rhs(p,y+.5*dt*k1);k3=rhs(p,y+.5*dt*k2);k4=rhs(p,y+dt*k3)
        a[k+1]=y+dt*(k1+2*k2+2*k3+k4)/6.
    return a

def signals(p,a):
    u,j=a[...,0],a[...,1];g,jfb=feedback(p,u,j)
    # Display units V, mA, µJ, mW. Work accumulators split active supply/absorption.
    return dict(u=u,i=j/p.z*1000,g=p.polarity*g,ifb=jfb/p.z*1000,ec=.5*p.C*u*u,el=.5*p.C*j*j,
        e=.5*p.C*(u*u+j*j),wr=p.C*a[...,2],win=p.C*a[...,3],wout=p.C*a[...,4],
        pr=p.R*(j/p.z)**2*1000,pfb=u*jfb/p.z*1000)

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
    specs=(("L",r"Induktivität $L$ / mH",10,100,1,0),("C",r"Kapazität $C$ / µF",.1,1,.05,2),("R",r"Widerstand $R$ / Ω",5,35,1,0),("gain","Rückkopplungsstärke",0,3,.1,1),("tempo","Tempo ×",.1,2,.1,1))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.t=0.;self.running=False;self.last=time.monotonic();self.sync=False
        root.title("EW03 – Elektromagnetische Schwingungen durch Rückkopplung");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure("TFrame",background=BG);sty.configure("TLabel",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TButton",font=(UI_FONT,10));sty.configure("TCheckbutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TRadiobutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TEntry",font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="EW03  Elektromagnetische Schwingungen durch Rückkopplung",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=8,anchor="w").pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            ctl.columnconfigure(i,weight=1);f=ttk.Frame(ctl,padding=(4,0));f.grid(row=0,column=i,sticky="ew");f.columnconfigure(0,weight=1)
            MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v
            sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=3);self.scales[k]=sc
            e=ttk.Entry(f,width=6,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e
            e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        modebar=ttk.Frame(root,padding=(10,2));self.modevar=tk.StringVar(value=self.p.mode);self.modebuttons={}
        for label,k in (("Meißner","meissner"),("Dreipunktschaltung","tap")):
            b=ttk.Radiobutton(modebar,text=label,value=k,variable=self.modevar,command=lambda:self.change("mode",self.modevar.get()));b.pack(side="left",padx=4);self.modebuttons[k]=b
        ttk.Separator(modebar,orient="vertical").pack(side="left",fill="y",padx=6)
        self.polvar=tk.IntVar(value=1);self.polbuttons={}
        for label,k in (("Ohne Rückkopplung",0),("Mitkopplung",1),("Gegenkopplung",-1)):
            b=ttk.Radiobutton(modebar,text=label,value=k,variable=self.polvar,command=lambda:self.change("polarity",self.polvar.get()));b.pack(side="left",padx=4);self.polbuttons[k]=b
        self.zoom=tk.BooleanVar(value=False);self.zoombut=ttk.Checkbutton(modebar,text="Phasenansicht",variable=self.zoom,command=self.update);self.zoombut.pack(side="left",padx=4)
        self.status=ttk.Label(modebar,text="",foreground=RED);self.status.pack(side="right",padx=4)
        bar=ttk.Frame(root,padding=(10,3));self.play=ttk.Button(bar,text="Start",command=self.toggle,width=9);self.play.pack(side="left",padx=(4,5))
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=5)
        self.resetbut=ttk.Button(bar,text="Zurücksetzen",command=self.reset,width=14);self.resetbut.pack(side="left",padx=5)
        self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=CYCLES,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8)
        self.time_text=tk.StringVar(value=r"$t$ = 0 ms");time_box=ttk.Frame(bar,width=145,height=24);time_box.pack(side="right",fill="y");time_box.pack_propagate(False);MathLabel(time_box,textvariable=self.time_text,size=10,color=INK).pack(side="left")
        self.readvar=tk.StringVar();read=ttk.Frame(root,padding=(12,3));MathLabel(read,textvariable=self.readvar,size=10,color=INK).pack(side="left")
        bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");modebar.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(2,2,width_ratios=(.9,1.3),left=.045,right=.91,bottom=.12,top=.88,wspace=.31,hspace=.57)
        self.circuit=self.figure.add_subplot(gs[:,0]);self.axu=self.figure.add_subplot(gs[0,1]);self.axe=self.figure.add_subplot(gs[1,1]);self.axi=self.axu.twinx()
        self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(side="top",fill="both",expand=True,padx=8,pady=(5,2))
        self.compute();self.build_plots();self.update();root.after(35,self.tick)
    def fit_canvas(self):
        from types import SimpleNamespace
        w=self.canvas.get_tk_widget().winfo_width();h=self.canvas.get_tk_widget().winfo_height()
        if w>100 and h>80 and (abs(self.figure.bbox.width-w)>1.1 or abs(self.figure.bbox.height-h)>1.1):self.canvas.resize(SimpleNamespace(width=w,height=h))
    def compute(self):
        self.a=solution(self.p);self.s=signals(self.p,self.a);self.ts=np.arange(len(self.a))/NS*self.p.period*1000
    def axes(self,ax,title,xlabel,ylabel):
        ax.set_title(title,loc="left",fontweight="bold",fontsize=11,color=INK,pad=21);ax.set_xlabel(xlabel,fontsize=9,color=INK);ax.set_ylabel(ylabel,fontsize=9,color=INK)
        ax.spines["top"].set_visible(False);ax.grid(color=GRID,linewidth=.7);ax.tick_params(labelsize=8);ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(4))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_math(x,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt_math(y,3)))
    def build_plots(self):
        ax=self.axu;ax.clear();self.axi.clear();self.axe.clear();self.axes(ax,"Spannung, Schwingkreisstrom und Speisestrom",r"$t$ / ms",r"$U$ / V");self.axes(self.axe,"Gespeicherte Energie",r"$t$ / ms",r"$E$ / µJ")
        self.axi.set_ylabel(r"$I$ / mA",fontsize=9,color=INK);self.axi.yaxis.set_label_position("right");self.axi.yaxis.tick_right();self.axu.xaxis.set_label_coords(.91,-.14);self.axi.tick_params(labelsize=8,colors=INK);self.axi.spines["top"].set_visible(False);self.axi.yaxis.set_major_locator(MaxNLocator(4));self.axi.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt_math(y,3)))
        self.lines={};self.dots={}
        for key,a,c,ls,label in (("u",ax,BLUE,"-",r"$U_\mathrm{C}$"),("g",ax,PURPLE,"--",r"$U_\mathrm{ind}$ (norm.)"),("i",self.axi,RED,"-",r"$I$"),("ifb",self.axi,GREEN,"-",r"$I_\mathrm{zu}$"),("ec",self.axe,BLUE,"-",r"$E_\mathrm{el}$"),("el",self.axe,RED,"-",r"$E_\mathrm{mag}$"),("e",self.axe,INK,"--",r"$E_\mathrm{ges}$")):
            self.lines[key],=a.plot([],[],color=c,linestyle=ls,lw=1.6,label=label);self.dots[key],=a.plot([],[],"o",color=c,ms=3)
        ax.legend(handles=[self.lines[k] for k in ("u","g","i","ifb")],loc="lower center",bbox_to_anchor=(.5,1.0),ncol=4,fontsize=8,frameon=False,borderaxespad=0.)
        self.axe.legend(handles=[self.lines[k] for k in ("ec","el","e")],loc="lower center",bbox_to_anchor=(.5,1.0),ncol=3,fontsize=8,frameon=False,borderaxespad=0.)
        self.m1=ax.axvline(0,color=GREY,ls=":",lw=1);self.m2=self.axe.axvline(0,color=GREY,ls=":",lw=1);self.configure_axes();self.draw_circuit()
    def configure_axes(self):
        p=self.p;s=self.s;um=max(.1,np.max(np.abs(s["u"])),np.max(np.abs(s["g"])))*1.12;im=max(.1,np.max(np.abs(s["i"])),np.max(s["ifb"]))*1.12;em=max(.002,np.max(s["e"]))*1.15
        self.axu.set(xlim=(0,self.ts[-1]),ylim=(-um,um));self.axi.set(ylim=(-im,im));self.axe.set(xlim=(0,self.ts[-1]),ylim=(0,em))
    def draw_circuit(self):
        a=self.circuit;a.clear();a.set_xlim(0,10);a.set_ylim(0,10);a.axis("off")
        a.set_title("Prinzip: "+("Meißner-Rückkopplung" if self.p.mode=="meissner" else "Dreipunktschaltung"),loc="left",fontsize=11,fontweight="bold",color=INK,pad=5)
        def wire(xs,ys,cl=INK,lw=1.4,ls="-"):a.plot(xs,ys,color=cl,lw=lw,ls=ls,solid_capstyle="round")
        def txt(x,y,s,ha="center",c=INK,sz=9):a.text(x,y,s,ha=ha,va="center",color=c,fontsize=sz)
        def node(x,y):a.plot(x,y,"o",color=INK,ms=3)
        def resistor(x,y1,y2):
            a.add_patch(Rectangle((x-.22,y1),.44,y2-y1,fill=False,edgecolor=INK,lw=1.3))
        def cap(x,y):wire([x-.38,x+.38],[y+.1,y+.1]);wire([x-.38,x+.38],[y-.1,y-.1])
        def coil(x,top,bottom,n=5):
            phi=np.linspace(0,2*np.pi*n,200);wire(x+.22*np.sin(phi),np.linspace(top,bottom,200))
        def arrow(x1,y1,x2,y2,c=INK):
            a.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=12,color=c,lw=1.3))
        # Supply rails and actual NPN symbol. The bias divider is not part of the numeric LC model.
        wire([1,1],[9,8.35]);wire([1,1],[7.95,1]);wire([.73,1.27],[8.35,8.35]);wire([.84,1.16],[7.95,7.95]);txt(.45,8.15,r"$U_0$");txt(1.45,8.6,"+")
        wire([1,9],[9,9]);wire([1,7],[1,1]);node(2.4,9);node(2.4,1)
        wire([2.4,2.4],[9,7.25]);resistor(2.4,6.45,7.25);wire([2.4,2.4],[6.45,5.75]);resistor(2.4,4.75,5.75);wire([2.4,2.4],[4.75,1]);txt(1.75,5.2,"Bias",c=GREY);arrow(3.2,5.25,2.65,5.25,GREY)
        # transistor at (7,2.9), collector upper, emitter lower, base left.
        a.add_patch(Circle((7,2.9),.67,fill=False,edgecolor=INK,lw=1.3));wire([6.7,6.7],[2.5,3.3]);wire([6.7,7],[3.1,3.55]);arrow(6.7,2.7,7.32,2.28);wire([7.32,7.32],[2.28,1]);wire([7,7.32],[1,1]);wire([5.4,6.7],[2.9,2.9]);txt(6.1,3.15,"B",c=GREY);txt(7.5,3.6,"C",c=GREY);txt(7.72,2.2,"E",c=GREY)
        # Tank: L in one branch, C (with effective loss R) in the other.
        wire([6.3,8.7],[8.1,8.1]);wire([6.3,8.7],[4.05,4.05]);wire([7,7],[4.05,3.55]);node(7,4.05);wire([8.7,8.7],[8.1,7.75]);resistor(8.7,6.95,7.75);wire([8.7,8.7],[6.95,6.1]);cap(8.7,6);wire([8.7,8.7],[5.9,4.05]);txt(9.25,7.35,r"$R$");txt(9.25,6,r"$C$");txt(9.25,6.45,"+",c=BLUE);txt(9.25,5.55,"−",c=BLUE)
        if self.p.mode=="meissner":
            wire([6.3,6.3],[9,7.2]);node(6.3,9);coil(6.3,7.2,5.1);wire([6.3,6.3],[5.1,4.05]);txt(6.7,6.15,r"$L$")
            wire([3.2,3.5,3.5,4.6,4.6],[5.25,5.25,7.65,7.65,7.2]);coil(4.6,7.2,5.1);wire([4.6,4.6],[5.1,2.9]);wire([4.6,5.4],[2.9,2.9])
            txt(4.05,6.25,r"$L'$");wire([5.3,5.3],[5.25,7.05],GREY,.8,":");wire([5.55,5.55],[5.25,7.05],GREY,.8,":")
            node(6.65,7.25);node(4.95,5.08 if self.p.polarity>=0 else 7.25)
            txt(5.45,7.95,"induktiv",c=PURPLE,sz=8)
        else:
            wire([6.3,6.3],[8.1,7.5]);coil(6.3,7.5,6.25,3);node(6.3,6.25);coil(6.3,6.25,5.0,3);wire([6.3,6.3],[5,4.05]);txt(6.75,7,r"$L$")
            wire([6.3,7.7,7.7],[6.25,6.25,9]);node(7.7,9);txt(7.5,6.48,"3",c=PURPLE);txt(6.0,8.38,"1",c=PURPLE);txt(6.0,3.85,"2",c=PURPLE)
            wire([6.3,4.5,4.5],[8.1,8.1,6.8]);cap(4.5,6.7);wire([4.5,4.5],[6.6,2.9]);wire([4.5,5.4],[2.9,2.9]);wire([3.2,4.5],[5.25,5.25]);node(4.5,5.25);txt(3.95,6.7,r"$C'$");txt(5.1,8.45,"AC",c=PURPLE,sz=8)
        # colored channel overlay: gate follows induction, not a periodic oscillator
        self.gatepath,=a.plot([7,7.32],[3.55,2.28],color=GREEN,lw=3,alpha=.0,zorder=1)
        self.gatetext=a.text(5.05,1.62,"",ha="center",va="center",fontsize=9,color=GREEN)
        a.text(5,.69,r"$U_\mathrm{ind}$ (norm.) = "+("0 (aus)" if self.p.polarity==0 else ("" if self.p.polarity>0 else "−")+r"$(U_\mathrm{C}-RI)$"),ha="center",va="center",fontsize=8,color=PURPLE)
        if self.p.polarity==0:
            txt(4.6,3.8,"×",c=GREY,sz=13)
        elif self.p.mode=="tap" and self.p.polarity==-1:
            txt(5.2,7.7,"Polung −",c=PURPLE,sz=8)
        self.desc=a.text(5,.25,"Prinzipbild – kein Transistor-Ersatzschaltbild",ha="center",va="center",fontsize=8,color=GREY)
    def update(self,draw=True):
        self.fit_canvas();p=self.p;k=min(len(self.a)-1,max(0,int(round(self.t*NS))));q={n:v[k] for n,v in self.s.items()};time_ms=self.ts[k]
        for n,line in self.lines.items():line.set_data(self.ts[:k+1],self.s[n][:k+1]);self.dots[n].set_data([time_ms],[q[n]])
        self.m1.set_xdata([time_ms,time_ms]);self.m2.set_xdata([time_ms,time_ms])
        if self.zoom.get():
            hi=min(CYCLES,max(2.,self.t));lo=max(0.,hi-2.)
            self.axu.set_xlim(lo*p.period*1000,hi*p.period*1000);self.axe.set_xlim(lo*p.period*1000,hi*p.period*1000)
        else:
            self.axu.set_xlim(0,self.ts[-1]);self.axe.set_xlim(0,self.ts[-1])
        active=q["ifb"]>1e-9;self.gatepath.set_alpha(.75 if active else 0)
        self.gatetext.set_text("Transistor leitet" if active else ("Rückkopplung aus" if p.polarity==0 or p.gain==0 else ("Kein Speiseimpuls" if q["g"]>0 else "Transistor sperrt")))
        self.gatetext.set_color(GREEN if active else GREY)
        self.readvar.set(r"$T_0$ = "+fmt_math(p.period*1000)+r" ms    $U_\mathrm{C}$ = "+fmt_math(q["u"])+r" V    $I$ = "+fmt_math(q["i"])+r" mA    $U_\mathrm{ind}$ (norm.) = "+fmt_math(q["g"])+r" V    $I_\mathrm{zu}$ = "+fmt_math(q["ifb"])+r" mA"+"\n"+r"$P_\mathrm{zu}$ = "+fmt_math(q["pfb"])+r" mW    $P_R$ = "+fmt_math(q["pr"])+r" mW    $W_\mathrm{zu}$ = "+fmt_math(q["win"])+r" µJ    $W_\mathrm{ab}$ = "+fmt_math(q["wout"])+r" µJ    $W_R$ = "+fmt_math(q["wr"])+r" µJ")
        self.sync=True;self.timevar.set(self.t);self.time_text.set(r"$t$ = "+fmt_math(time_ms)+" ms");self.sync=False
        if draw:self.canvas.draw_idle()
    def fill_entry(self,key):
        d=next(x[-1] for x in self.specs if x[0]==key);e=self.entries[key];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,key),d))
    def change(self,key,val):
        new=replace(self.p,**{key:val})
        if new==self.p:return
        if key not in ("tempo","mode"):self.stop();self.t=0.
        self.p=new;self.sync=True
        if key in self.vars:self.vars[key].set(getattr(new,key));self.fill_entry(key)
        self.sync=False
        if key not in ("tempo","mode"):self.compute();self.configure_axes()
        if key in ("mode","polarity"):self.draw_circuit()
        self.update()
    def slider(self,key,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==key);v=min(hi,max(lo,round(round((float(val)-lo)/step)*step+lo,5)))
        self.change(key,v);self.fill_entry(key);self.status.configure(text="")
    def commit(self,key):
        try:
            v=parse(self.entries[key].get());_,_,lo,hi,step,d=next(x for x in self.specs if x[0]==key)
            if not lo<=v<=hi:raise ValueError("Außerhalb des Bereichs.")
            self.change(key,round(round((v-lo)/step)*step+lo,5));self.status.configure(text="")
        except (ValueError,TypeError):self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill_entry(key)
    def scrub(self,val):
        if self.sync:return
        self.stop();self.t=min(CYCLES,max(0.,float(val)));self.update()
    def toggle(self):
        if self.running:self.stop();return
        if self.t>=CYCLES-1e-9:self.t=0.
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):self.running=False;self.play.configure(text="Start")
    def rewind(self):self.stop();self.t=0.;self.update()
    def reset(self):
        self.stop();self.p=Params();self.t=0.;self.sync=True
        for k,*_ in self.specs:self.vars[k].set(getattr(self.p,k));self.fill_entry(k)
        self.modevar.set(self.p.mode);self.polvar.set(self.p.polarity);self.zoom.set(False);self.sync=False;self.status.configure(text="");self.compute();self.configure_axes();self.draw_circuit();self.update()
    def tick(self):
        self.fit_canvas();now=time.monotonic();dt=max(0.,now-self.last);self.last=now
        if self.running:
            self.t=min(CYCLES,self.t+dt*self.p.tempo)
            if self.t>=CYCLES:self.stop()
            self.update(draw=False);self.canvas.draw()
        self.root.after(40,self.tick)

class ModelTests(unittest.TestCase):
    def test_seed(self):
        p=Params();s=signals(p,solution(p));self.assertAlmostEqual(s["u"][0],U_SEED);self.assertEqual(s["i"][0],0);self.assertAlmostEqual(s["e"][0],.5*p.C*U_SEED**2)
    def test_phase(self):
        p=Params();g,j=feedback(p,1.,0.);self.assertEqual(g,1.);self.assertGreater(j,0.);self.assertEqual(feedback(p,-1.,0.)[1],0.)
        self.assertEqual(feedback(p,0.,1.)[1],0.);self.assertEqual(feedback(p,0.,-1.)[1],0.)
        self.assertEqual(feedback(replace(p,polarity=-1),1.,0.)[1],0.);self.assertGreater(feedback(replace(p,polarity=-1),-1.,0.)[1],0.)
    def test_no_external_source(self):
        p=Params();np.testing.assert_array_equal(rhs(p,np.zeros(5)),np.zeros(5))
    def test_energy_balance(self):
        for pol in (-1,0,1):
            p=Params(polarity=pol);s=signals(p,solution(p));np.testing.assert_allclose(s["e"],s["e"][0]+s["win"]-s["wout"]-s["wr"],atol=2e-6,rtol=2e-6);self.assertTrue(np.all(np.diff(s["wr"])>=0))
    def test_damping(self):
        p=Params(polarity=0);s=signals(p,solution(p));self.assertLess(s["e"][-1],s["e"][0]*.01);self.assertTrue(np.max(np.diff(s["e"]))<1e-10);self.assertTrue(np.all(s["ifb"]==0))
    def test_wrong_polarity(self):
        p=Params(polarity=-1);s=signals(p,solution(p));self.assertLess(s["e"][-1],s["e"][0]*.001);self.assertGreater(s["wout"][-1],s["win"][-1]);self.assertEqual(s["win"][-1],0.)
    def test_growth(self):
        p=Params();s=signals(p,solution(p));self.assertGreater(s["e"][-1],s["e"][0]*20);self.assertLess(s["e"][-1],p.C*2);self.assertLess(abs(s["e"][-1]-s["e"][-NS-1]),.02);self.assertEqual(s["wout"][-1],0.)
    def test_low_gain(self):
        p=Params(gain=.5);s=signals(p,solution(p));self.assertLess(s["e"][-1],s["e"][0])
    def test_period_limit(self):
        p=Params(L=100,C=.1,R=5,polarity=0);a=solution(p);u=a[:,0];idx=np.where((u[:-1]>0)&(u[1:]<=0))[0];self.assertAlmostEqual(np.mean(np.diff(idx))/NS,1.,places=2)
    def test_topology_equivalence(self):
        p=Params();np.testing.assert_array_equal(solution(p),solution(replace(p,mode="tap")))
    def test_bounds(self):
        for kw in (dict(L=0),dict(C=0),dict(R=0),dict(gain=4),dict(polarity=2),dict(mode="bad"),dict(tempo=float("nan"))):
            with self.assertRaises(ValueError):Params(**kw)
        self.assertEqual(parse("0,5"),.5)
        with self.assertRaises(ValueError):parse("nan")

def main():
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
