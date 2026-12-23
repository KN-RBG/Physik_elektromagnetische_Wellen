#!/usr/bin/env python3
"""02 – Exkurs: Der Transistor als Schalter und Verstärker.
Python 3 mit NumPy, Matplotlib, Tkinter und Pillow.
Start: python transistor.py; Modelltests: --test.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math, sys, time, unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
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
    heights=[max(round(size*dpi/72*1.18),im.height+2) for im in imgs]
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,sum(heights)))
    y=0
    for im,h in zip(imgs,heights):
        canvas.alpha_composite(im,(1,y+(h-im.height)//2));y+=h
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


# V, kOhm, mA: V/kOhm=mA, mA*kOhm=V.
UBE_ON=.7
UCE_SAT=.2
@dataclass(frozen=True)
class Parameters:
    Uin:float=0.
    Ucc:float=5.
    Rb:float=10.
    Rc:float=1.
    beta:float=100.
DEFAULT=Parameters()
LIMITS={"Uin":(0,10,.001),"Ucc":(2,15,.1),"Rb":(1,100,.5),"Rc":(.1,5,.05),"beta":(20,300,5)}
LABELS={"Uin":r"$U_{\mathrm{ein}}$ / V","Ucc":r"$U_0$ / V","Rb":r"$R_{\mathrm{B}}$ / k$\Omega$","Rc":r"$R_{\mathrm{C}}$ / k$\Omega$","beta":r"$\beta$"}
@dataclass(frozen=True)
class State:
    ib:float;ic:float;ie:float;ube:float;uce:float;urc:float;urb:float;power:float;region:str
def threshold(p):
    return UBE_ON+p.Rb*(p.Ucc-UCE_SAT)/(p.Rc*p.beta)
def model(p,u=None):
    if u is None:u=p.Uin
    ib=max(0.,(u-UBE_ON)/p.Rb)
    icmax=(p.Ucc-UCE_SAT)/p.Rc
    ic=min(p.beta*ib,icmax)
    uce=p.Ucc-p.Rc*ic
    region="Sperrbereich" if u<=UBE_ON else "Sättigung" if p.beta*ib>=icmax-1e-12 else "Aktiver Bereich"
    return State(ib,ic,ib+ic,min(u,UBE_ON),uce,p.Rc*ic,p.Rb*ib,p.Rc*ic**2,region)
def fmt(x,n=2):
    if abs(x)<.5*10**(-n):x=0
    return f"{x:.{n}f}".replace(".",",").replace("-","−")
def fval(x,n=3):
    if 0<abs(x)<.001:
        e=math.floor(math.log10(abs(x)))
        return "$"+fmt(x/10**e,2)+r"\cdot10^{"+str(e)+"}$"
    return fmt(x,n)
ORANGE="#bc801e"
REGIONCOL={"Sperrbereich":"#e7edf4","Aktiver Bereich":"#e1f3ea","Sättigung":"#fff0d6"}
REGIONINK={"Sperrbereich":MUTED,"Aktiver Bereich":GREEN,"Sättigung":ORANGE}

class App:
    def __init__(self,root):
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.p=DEFAULT;self._sync=False;self._programmed={}
        root.title("02 – Exkurs: Der Transistor als Schalter und Verstärker");root.geometry("1366x768+0+0");root.minsize(1000,660);root.configure(bg=BG);root.protocol("WM_DELETE_WINDOW",self.close)
        font=setup_math_typography(root);root.option_add("*Font",(font,10))
        st=_ttk.Style(root);st.theme_use("clam");st.configure("TFrame",background=BG);st.configure("TLabel",background=BG,foreground=INK);st.configure("TButton",padding=(5,4));st.configure("TCheckbutton",background=BG);st.configure("TRadiobutton",background=BG)
        top=_ttk.Frame(root,padding=(12,7));top.pack(fill="x")
        _ttk.Label(top,text="Exkurs – Der Transistor als Schalter und Verstärker",font=(font,15,"bold"),foreground=NAVY).pack(anchor="w")
        MathLabel(top,text=r"npn-Transistor · Vereinfachtes Modell: $U_{\mathrm{BE}}$ ≈ 0,70 V bei Leitung; $U_{\mathrm{CE,sat}}$ ≈ 0,20 V.",size=10).pack(anchor="w")
        body=_ttk.Frame(root,padding=(8,0,8,7));body.pack(fill="both",expand=True)
        side=_ttk.Frame(body,padding=(5,4));side.pack(side="left",fill="y");self.side=side
        plot=_ttk.Frame(body);plot.pack(side="left",fill="both",expand=True)
        self.entries={};self.scales={};self.vars={}
        _ttk.Label(side,text="Schaltungsparameter",font=(font,11,"bold")).grid(row=0,column=0,columnspan=3,sticky="w")
        for r,k in enumerate(LIMITS,1):self.addinput(side,r,k,LIMITS[k],getattr(self.p,k))
        _ttk.Separator(side).grid(row=6,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Label(side,text="Betriebszustand",font=(font,11,"bold")).grid(row=7,column=0,columnspan=3,sticky="w")
        self.region=_tk.StringVar();self.regionlab=_ttk.Label(side,textvariable=self.region,font=(font,11,"bold"));self.regionlab.grid(row=8,column=0,columnspan=3,sticky="w",pady=(1,3))
        self.readout=_tk.StringVar();MathLabel(side,textvariable=self.readout,size=10).grid(row=9,column=0,columnspan=3,sticky="w")
        self.note=_tk.StringVar();MathLabel(side,textvariable=self.note,size=9,color=MUTED).grid(row=10,column=0,columnspan=3,sticky="w",pady=(3,3))
        _ttk.Separator(side).grid(row=11,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Label(side,text="Betriebspunkte",font=(font,11,"bold")).grid(row=12,column=0,columnspan=3,sticky="w")
        self.off=_ttk.Button(side,text="Sperren",command=lambda:self.set_u(0));self.off.grid(row=13,column=0,columnspan=2,sticky="ew",pady=3)
        self.on=_ttk.Button(side,text="Schalten",command=lambda:self.set_u(min(10,max(3.,threshold(self.p)+.2))));self.on.grid(row=13,column=2,sticky="ew",pady=3)
        self.amp=_ttk.Button(side,text="Verstärker-Arbeitspunkt",command=lambda:self.set_u(min(10,(UBE_ON+threshold(self.p))/2)));self.amp.grid(row=14,column=0,columnspan=3,sticky="ew")
        self.reset_btn=_ttk.Button(side,text="Startwerte",command=self.reset);self.reset_btn.grid(row=15,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Separator(side).grid(row=16,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Label(side,text="Stromrichtung und Kennlinie",font=(font,11,"bold")).grid(row=17,column=0,columnspan=3,sticky="w")
        self.electrons=_tk.BooleanVar(value=False);self.fullrange=_tk.BooleanVar(value=False)
        self.flow=_ttk.Checkbutton(side,text="Elektronenfluss (statt techn. Strom)",variable=self.electrons,command=self.draw);self.flow.grid(row=18,column=0,columnspan=3,sticky="w")
        self.rangecheck=_ttk.Checkbutton(side,text="Kennlinie: ganze 0–10 V",variable=self.fullrange,command=self.draw);self.rangecheck.grid(row=19,column=0,columnspan=3,sticky="w")
        self.fig=Figure(dpi=100,facecolor=WHITE)
        gs=self.fig.add_gridspec(2,2,width_ratios=[1,1.05],left=.025,right=.97,top=.92,bottom=.15,wspace=.31,hspace=.62)
        self.circuit=self.fig.add_subplot(gs[:,0]);self.iax=self.fig.add_subplot(gs[0,1]);self.uax=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=plot);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.canvas.mpl_connect("button_press_event",self.click)
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.fit_canvas),add="+")
        self.synchronize();self.draw();root.after(80,self.fit_canvas)
    def fit_canvas(self):
        w=self.canvas.get_tk_widget();width,height=w.winfo_width(),w.winfo_height()
        if width>10 and height>10 and (abs(self.fig.bbox.width-width)>1 or abs(self.fig.bbox.height-height)>1):
            self.fig.set_size_inches(width/self.fig.dpi,height/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def addinput(self,side,row,k,limits,value):
        lo,hi,step=limits
        MathLabel(side,text=LABELS[k],size=10).grid(row=row,column=0,sticky="w",padx=(0,5),pady=2)
        scale=_tk.Scale(side,from_=lo,to=hi,resolution=step,orient="horizontal",showvalue=False,length=100,highlightthickness=0,bg=BG,troughcolor="#dce4ec",activebackground=BLUE,command=lambda value,k=k:self.slider(k,value))
        scale.set(value);scale.grid(row=row,column=1,sticky="ew")
        v=_tk.StringVar(value=fmt(value));e=_ttk.Entry(side,textvariable=v,width=7,justify="right");e.grid(row=row,column=2,sticky="e",padx=(4,0));e.bind("<Return>",lambda ev,k=k:self.change(k,self.vars[k].get()));e.bind("<FocusOut>",lambda ev,k=k:self.change(k,self.vars[k].get()))
        self.vars[k]=v;self.entries[k]=e;self.scales[k]=scale
    def synchronize(self):
        self._sync=True
        for k in self.vars:
            val=getattr(self.p,k);self.vars[k].set(fmt(val,0 if k=="beta" else 3 if k=="Uin" else 2));self.scales[k].set(val);self._programmed[k]=float(self.scales[k].get())
        self._sync=False
    def slider(self,k,raw):
        if self._sync or k not in self.vars or abs(float(raw)-self._programmed.get(k,float("inf")))<1e-8:return
        self.change(k,raw)
    def change(self,k,raw):
        if self._sync or k not in self.vars:return
        try:
            val=float(str(raw).replace(",",".").replace("−","-"))
            if not math.isfinite(val):raise ValueError
        except ValueError:
            self.synchronize();return
        lo,hi,step=LIMITS[k];val=round(max(lo,min(hi,lo+round((val-lo)/step)*step)),3)
        self.p=replace(self.p,**{k:val});self.synchronize();self.draw()
    def set_u(self,value):
        self.p=replace(self.p,Uin=round(max(0,min(10,float(value))),3));self.synchronize();self.draw()
    def reset(self):
        self.p=DEFAULT;self.electrons.set(False);self.fullrange.set(False);self.synchronize();self.draw()
    def click(self,event):
        if event.inaxes in (self.iax,self.uax) and event.xdata is not None:self.set_u(event.xdata)
    def close(self):self.root.destroy()
    def draw(self):
        p=self.p;d=model(p);self.region.set(d.region);self.regionlab.configure(foreground=REGIONINK[d.region])
        self.readout.set(r"$I_{\mathrm{B}}$ = "+fval(d.ib)+r" mA     $U_{\mathrm{BE}}$ = "+fmt(d.ube)+r" V" + "\n" +
            r"$I_{\mathrm{C}}$ = "+fval(d.ic)+r" mA     $U_{\mathrm{CE}}$ = "+fmt(d.uce)+r" V"+"\n"+
            r"$I_{\mathrm{E}}$ = "+fval(d.ie)+r" mA     $P_{R_{\mathrm{C}}}$ = "+fval(d.power,2)+" mW")
        icmax=(p.Ucc-UCE_SAT)/p.Rc
        self.on.configure(text="Schalten" if threshold(p)<=10 else "Max. Eingang")
        self.note.set(r"$I_{\mathrm{E}}=I_{\mathrm{B}}+I_{\mathrm{C}}$"+"\n"+
            r"$I_{\mathrm{C},max}$ = "+fval(icmax,2)+" mA"+"\n"+
            r"$U_{\mathrm{ein,sat}}$ = "+fval(threshold(p),3)+" V"+("\nSättigung bei 10 V nicht erreichbar." if threshold(p)>10 else ""))
        self.draw_circuit(p,d);self.draw_plots(p,d);self.root.update_idletasks();self.fit_canvas();self.canvas.draw_idle()
    def draw_circuit(self,p,d):
        ax=self.circuit;ax.clear();ax.set_aspect("equal",adjustable="box");ax.set_xlim(-.15,10.8);ax.set_ylim(-.9,10.7);ax.axis("off")
        ax.set_title("Emitterschaltung (npn)",loc="left",fontsize=12,color=NAVY,pad=6)
        def wire(xs,ys,c=INK,lw=1.6):ax.plot(xs,ys,color=c,lw=lw,solid_capstyle="round")
        def text(x,y,s,c=INK,size=10,ha="center",va="center"):ax.text(x,y,s,color=c,fontsize=size,ha=ha,va=va)
        def node(x,y):ax.scatter([x],[y],s=18,color=INK,zorder=3)
        def resistor(x1,y1,x2,y2):
            ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,lw=1.6,edgecolor=INK))
        # Base source: left rail is a complete loop through R_B, B-E and common ground.
        wire([1,1,2.4],[2.25,5.25,5.25]);resistor(2.4,4.96,4.12,5.54);wire([4.12,5.45],[5.25,5.25])
        # input voltage source symbol: long (+) top, short (-) bottom
        wire([1,1],[1.75,1.42]);wire([.52,1.48],[2.25,2.25]);wire([.7,1.3],[1.75,1.75])
        text(.25,2.25,"+",size=11);text(.25,1.75,"−",size=11);text(.83,3.8,r"$U_{\mathrm{ein}}$",BLUE,10,ha="right");text(3.25,5.85,r"$R_{\mathrm{B}}$",BLUE)
        # transistor symbol: base bar, collector and emitter. Arrow on emitter is fixed symbol.
        ax.add_patch(Circle((6.3,5.25),1.48,fill=False,lw=1.2,edgecolor=MUTED))
        wire([5.45,5.45],[4.32,6.18],lw=2.2);wire([5.45,7.15],[5.77,6.98]);wire([5.45,7.15],[4.73,3.52])
        ax.add_patch(FancyArrowPatch((6.12,4.25),(6.92,3.69),arrowstyle="-|>",mutation_scale=15,color=INK,lw=1.6))
        text(5.1,5.85,"B",size=11);text(7.46,7.06,"C",size=11);text(7.45,3.65,"E",size=11)
        # Collector resistor and independent DC supply, with common return.
        wire([7.15,7.15],[6.98,7.72]);resistor(6.86,7.72,7.44,9.20);wire([7.15,7.15,9.65,9.65],[9.20,9.73,9.73,2.25])
        wire([9.65,9.65],[1.75,1.42]);wire([9.17,10.13],[2.25,2.25]);wire([9.35,9.95],[1.75,1.75])
        text(10.47,2.25,"+",size=11);text(10.47,1.75,"−",size=11);text(9.98,3.8,r"$U_0$",RED,10,ha="left");text(6.58,8.48,r"$R_{\mathrm{C}}$",RED,10,ha="right")
        wire([1,9.65],[1.42,1.42]);wire([7.15,7.15],[3.52,1.42]);node(7.15,1.42)
        wire([7.15,7.15],[1.42,.97]);wire([6.73,7.57],[.97,.97]);wire([6.87,7.43],[.78,.78]);wire([7.02,7.28],[.59,.59])
        # Voltage output is collector relative to emitter/ground.
        node(7.15,7.45);wire([7.15,8.1],[7.45,7.45],MUTED,1);wire([7.15,8.1],[3.22,3.22],MUTED,1);node(7.15,3.22)
        ax.add_patch(FancyArrowPatch((8.1,7.42),(8.1,3.25),arrowstyle="-|>",mutation_scale=12,color=PURPLE,lw=1.4))
        text(8.35,5.35,r"$U_{\mathrm{CE}}$",PURPLE,10,ha="left")
        # Current arrows, separate from the permanent NPN emitter arrow.
        def flow(a,b,c,lab,val,lx,ly):
            if self.electrons.get():a,b=b,a
            if val>1e-12:ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=14,color=c,lw=2.1))
            text(lx,ly,lab,c)
        flow((1.13,3.15),(1.13,4.58),BLUE,r"$I_{\mathrm{B}}$",d.ib,1.68,3.87)
        flow((7.71,9.12),(7.71,7.80),RED,r"$I_{\mathrm{C}}$",d.ic,8.24,8.55)
        flow((7.30,3.12),(7.30,1.66),GREEN,r"$I_{\mathrm{E}}$",d.ie,7.91,2.46)
        self.flow_note="Elektronenfluss" if self.electrons.get() else "Technische Stromrichtung"
        text(5.3,.16,self.flow_note,MUTED,9)
        text(5.3,-.48,"Schaltsymbol-Pfeil bleibt unverändert.",MUTED,8)
        # Load bar is a schematic relative load display, not an actual LED.
        z=d.ic/((p.Ucc-UCE_SAT)/p.Rc)
        ax.add_patch(Rectangle((.6,8.10),3.7,.35,facecolor=BG,edgecolor=BORDER,lw=1))
        if z>0:ax.add_patch(Rectangle((.6,8.10),3.7*z,.35,facecolor=RED,edgecolor="none",alpha=.85))
        text(.6,8.77,"Laststrom",RED,9,ha="left")
        text(.6,7.70,fmt(100*z,0)+r" % von $I_{\mathrm{C,max}}$",MUTED,9,ha="left")
    def draw_plots(self,p,d):
        sat=threshold(p);xmax=10 if self.fullrange.get() else min(10,max(1.3,p.Uin*1.12,sat*1.2));xmin=0.
        gap=sat-UBE_ON
        if not self.fullrange.get() and gap<.15 and UBE_ON-gap<=p.Uin<=sat+gap:
            xmin=max(0,min(p.Uin,UBE_ON)-gap*.4);xmax=min(10,max(p.Uin,sat)+gap*.4)
        u=np.linspace(0,xmax,601);u=np.unique(np.append(u,[min(UBE_ON,xmax),min(sat,xmax)]))
        ib=np.maximum(0,(u-UBE_ON)/p.Rb);ic=np.minimum(p.beta*ib,(p.Ucc-UCE_SAT)/p.Rc);uce=p.Ucc-p.Rc*ic
        self.graph_data=(u,ib,ic,uce)
        for ax,y,cur,unit,title,lab,color in [(self.iax,ic,d.ic,"mA","Stromübertragung",r"$I_{\mathrm{C}}$",RED),(self.uax,uce,d.uce,"V","Spannungsübertragung (invertiert)",r"$U_{\mathrm{CE}}$",PURPLE)]:
            ax.clear();ax.set_title(title,loc="left",fontsize=11,color=NAVY,pad=5)
            ax.axvspan(0,min(UBE_ON,xmax),color=REGIONCOL["Sperrbereich"],zorder=0)
            if xmax>UBE_ON:ax.axvspan(UBE_ON,min(sat,xmax),color=REGIONCOL["Aktiver Bereich"],zorder=0)
            if sat<xmax:ax.axvspan(sat,xmax,color=REGIONCOL["Sättigung"],zorder=0)
            ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
            ax.plot(u,y,color=color,lw=2,label=lab);ax.axvline(p.Uin,color=MUTED,lw=1,ls="--")
            ax.scatter([p.Uin],[cur],s=45,color=color,edgecolor=WHITE,zorder=5)
            ax.set_xlim(xmin,xmax);ax.set_ylim(0,1.13*(p.Ucc if unit=="V" else (p.Ucc-UCE_SAT)/p.Rc))
            ax.set_xlabel(r"$U_{\mathrm{ein}}$ / V",fontsize=10,labelpad=2);ax.set_ylabel(lab+" / "+unit,fontsize=10,labelpad=2)
            ax.tick_params(labelsize=9,colors=INK);ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,4 if xmax-xmin<.02 else 3 if xmax-xmin<.2 else 2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
            for sp in ax.spines.values():sp.set_color(BORDER)
        # Labels above regions, with compact colored legend below current graph.
        handles=[Rectangle((0,0),1,1,facecolor=REGIONCOL[k],edgecolor=BORDER,label=k) for k in REGIONCOL]
        self.iax.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,-.45),ncol=3,fontsize=8,frameon=False,handlelength=1,handletextpad=.3,columnspacing=.8)
        self.uax.text(.01,-.30,r"Nur aktiv: $I_{\mathrm{C}}=\beta I_{\mathrm{B}}$; $\Delta U_{\mathrm{CE}}/\Delta U_{\mathrm{ein}}=-\beta R_{\mathrm{C}}/R_{\mathrm{B}}$",transform=self.uax.transAxes,fontsize=8,color=MUTED,ha="left",clip_on=False)

class ModelTests(unittest.TestCase):
    def test_cutoff(self):
        for u in (0,.2,.7):
            d=model(DEFAULT,u);self.assertEqual(d.region,"Sperrbereich");self.assertEqual((d.ib,d.ic,d.ie),(0,0,0));self.assertEqual(d.uce,5)
    def test_active(self):
        d=model(DEFAULT,.9);self.assertEqual(d.region,"Aktiver Bereich");self.assertAlmostEqual(d.ib,.02);self.assertAlmostEqual(d.ic,2);self.assertAlmostEqual(d.ie,2.02);self.assertAlmostEqual(d.uce,3)
    def test_saturated(self):
        d=model(DEFAULT,5);self.assertEqual(d.region,"Sättigung");self.assertAlmostEqual(d.ib,.43);self.assertAlmostEqual(d.ic,4.8);self.assertAlmostEqual(d.uce,.2);self.assertAlmostEqual(d.ie,5.23)
    def test_boundary(self):
        p=DEFAULT;s=threshold(p);self.assertEqual(model(p,s).region,"Sättigung");self.assertEqual(model(p,s-1e-6).region,"Aktiver Bereich");self.assertAlmostEqual(model(p,s).ic,model(p,s+1e-7).ic)
    def test_conservation(self):
        for p in (DEFAULT,Parameters(10,2,1,.1,300),Parameters(0,15,100,5,20),Parameters(5,15,1,.1,20)):
            for u in np.linspace(0,10,101):
                d=model(p,u);self.assertAlmostEqual(d.ie,d.ib+d.ic);self.assertAlmostEqual(d.ube+d.urb,u);self.assertAlmostEqual(d.uce+d.urc,p.Ucc);self.assertGreaterEqual(d.uce,.2-1e-10);self.assertGreaterEqual(d.ic,0);self.assertAlmostEqual(d.power,d.ic*d.urc)
    def test_gain(self):
        p=DEFAULT;a,b=model(p,.9),model(p,1.0);self.assertAlmostEqual((b.ic-a.ic)/(b.ib-a.ib),p.beta);self.assertAlmostEqual((b.uce-a.uce)/.1,-p.beta*p.Rc/p.Rb)
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=_tk.Tk();App(root);root.mainloop()
