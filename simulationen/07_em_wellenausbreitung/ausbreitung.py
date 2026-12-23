#!/usr/bin/env python3
"""07 – Ausbreitung elektromagnetischer Wellen.
Python 3 mit NumPy, Matplotlib, Tkinter und Pillow.
Start: python ausbreitung.py; Modelltests: --test.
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


from mpl_toolkits.mplot3d.art3d import Line3DCollection
C0=299792458.0
MU0=1.25663706212e-6
EPS0=1/(MU0*C0*C0)
@dataclass(frozen=True)
class Parameters:
    f:float=434.48 # MHz
    er:float=1.
    mr:float=1.
    E0:float=100. # V/m
    @property
    def eps(self):return EPS0*self.er
    @property
    def mu(self):return MU0*self.mr
    @property
    def c(self):return C0/math.sqrt(self.er*self.mr)
    @property
    def T(self):return 1/(self.f*1e6)
    @property
    def lam0(self):return C0*self.T
    @property
    def lam(self):return self.c*self.T
    @property
    def B0(self):return self.E0/self.c
    @property
    def u0(self):return .5*self.eps*self.E0**2
DEFAULT=Parameters()
def model(p,x,t):
    """SI x [m], t [s]. E along +y, B along +z; signed fields."""
    a=2*np.pi*(np.asarray(t)/p.T-np.asarray(x)/p.lam)
    q=np.sin(a);E=p.E0*q;B=p.B0*q
    ue=.5*p.eps*E*E;ub=.5*B*B/p.mu;S=E*B/p.mu
    return dict(q=q,E=E,B=B,ue=ue,ub=ub,S=S)
def fmt(x,n=2):
    if abs(x)<.5*10**(-n):x=0
    return f"{x:.{n}f}".replace(".",",").replace("-","−")
def sci(x,n=2):
    if x==0:return "0"
    if abs(x)>=1e5 or abs(x)<.001:
        e=math.floor(math.log10(abs(x)))
        return "$"+fmt(x/10**e,n)+r"\cdot10^{"+str(e)+"}$"
    return fmt(x,n)
LIMITS={"f":(100,1000,.01),"er":(1,81,.1),"mr":(1,5,.05),"E0":(1,1000,1),"probe":(0,2,.01),"u":(0,3,.01),"speed":(.1,2,.05)}
LABELS={"f":r"$f$ / MHz","er":r"$\varepsilon_{\mathrm r}$","mr":r"$\mu_{\mathrm r}$","E0":r"$\hat E$ / (V/m)","probe":r"$x/\lambda$","u":r"$t/T$","speed":r"Tempo / $(T$/s)"}
# Fix MathText shorthand for indices.
LABELS["er"]=r"$\varepsilon_{\mathrm{r}}$";LABELS["mr"]=r"$\mu_{\mathrm{r}}$";LABELS["speed"]="Perioden/s"
class App:
    def __init__(self,root):
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.p=DEFAULT;self.u=0.;self.probe=.25;self.speed=.5;self.running=False;self.last=time.monotonic();self._sync=False;self._programmed={};self._plot_key=None
        root.title("07 – Ausbreitung elektromagnetischer Wellen");root.geometry("1366x768+0+0");root.minsize(1000,660);root.configure(bg=BG);root.protocol("WM_DELETE_WINDOW",self.close)
        font=setup_math_typography(root);root.option_add("*Font",(font,10))
        st=_ttk.Style(root);st.theme_use("clam");st.configure("TFrame",background=BG);st.configure("TLabel",background=BG,foreground=INK);st.configure("TButton",padding=(4,3))
        top=_ttk.Frame(root,padding=(12,7));top.pack(fill="x")
        _ttk.Label(top,text="Ausbreitung elektromagnetischer Wellen",font=(font,15,"bold"),foreground=NAVY).pack(anchor="w")
        MathLabel(top,text=r"Ebene Welle, homogenes Medium: $c=1/\sqrt{\varepsilon_0\varepsilon_{\mathrm{r}}\mu_0\mu_{\mathrm{r}}}$; $E=cB$; $\varrho_{\mathrm{el}}=\varrho_{\mathrm{magn}}$.",size=10).pack(anchor="w")
        body=_ttk.Frame(root,padding=(8,0,8,7));body.pack(fill="both",expand=True)
        side=_ttk.Frame(body,padding=(5,4));side.pack(side="left",fill="y");self.side=side
        plot=_ttk.Frame(body);plot.pack(side="left",fill="both",expand=True)
        self.entries={};self.scales={};self.vars={}
        _ttk.Label(side,text="Medium und Welle",font=(font,11,"bold")).grid(row=0,column=0,columnspan=3,sticky="w")
        for r,k in enumerate(("f","er","mr","E0"),1):self.addinput(side,r,k,LIMITS[k],getattr(self.p,k))
        self.vac=_ttk.Button(side,text="Vakuum",command=lambda:self.medium(1));self.vac.grid(row=5,column=0,columnspan=2,sticky="ew",pady=2)
        self.water=_ttk.Button(side,text="Wasser-Modell",command=lambda:self.medium(81));self.water.grid(row=5,column=2,sticky="ew",pady=2)
        _ttk.Label(side,text="Wasser: statischer Modellwert, idealisiert",foreground=MUTED,font=(font,9)).grid(row=6,column=0,columnspan=3,sticky="w")
        self.info=_tk.StringVar();MathLabel(side,textvariable=self.info,size=9).grid(row=7,column=0,columnspan=3,sticky="w",pady=2)
        _ttk.Separator(side).grid(row=8,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Label(side,text="Messort und Zeitlupe",font=(font,11,"bold")).grid(row=9,column=0,columnspan=3,sticky="w")
        self.addinput(side,10,"probe",LIMITS["probe"],self.probe)
        self.addinput(side,11,"u",LIMITS["u"],self.u)
        self.addinput(side,12,"speed",LIMITS["speed"],self.speed)
        self.play=_ttk.Button(side,text="Start",command=self.toggle);self.play.grid(row=13,column=0,columnspan=2,sticky="ew",pady=2)
        self.rewind=_ttk.Button(side,text="Anfang",command=lambda:self.seek(0));self.rewind.grid(row=13,column=2,sticky="ew",pady=2)
        self.reset_btn=_ttk.Button(side,text="Startwerte",command=self.reset);self.reset_btn.grid(row=14,column=0,columnspan=3,sticky="ew",pady=2)
        self.view_btn=_ttk.Button(side,text="3D-Ansicht zurücksetzen",command=self.reset_view);self.view_btn.grid(row=15,column=0,columnspan=3,sticky="ew",pady=2)
        _ttk.Separator(side).grid(row=16,column=0,columnspan=3,sticky="ew",pady=3)
        _ttk.Label(side,text="Momentanwerte am Messort",font=(font,11,"bold")).grid(row=17,column=0,columnspan=3,sticky="w")
        self.readout=_tk.StringVar();MathLabel(side,textvariable=self.readout,size=9).grid(row=18,column=0,columnspan=3,sticky="w")
        self.fig=Figure(dpi=100,facecolor=WHITE)
        gs=self.fig.add_gridspec(2,2,width_ratios=[1.05,1],height_ratios=[1.18,1],left=.07,right=.97,top=.93,bottom=.12,wspace=.40,hspace=.50)
        self.wave=self.fig.add_subplot(gs[0,0],projection="3d");self.compare=self.fig.add_subplot(gs[1,0])
        self.space=self.fig.add_subplot(gs[0,1]);self.temporal=self.fig.add_subplot(gs[1,1])
        self.wave.view_init(elev=28,azim=-55)
        self.canvas=FigureCanvasTkAgg(self.fig,master=plot);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.canvas.mpl_connect("button_press_event",self.click)
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.fit_canvas),add="+")
        self.synchronize();self.draw();root.after(80,self.fit_canvas);root.after(40,self.tick)
    def fit_canvas(self):
        w=self.canvas.get_tk_widget();width,height=w.winfo_width(),w.winfo_height()
        if width>10 and height>10 and (abs(self.fig.bbox.width-width)>1 or abs(self.fig.bbox.height-height)>1):
            self.fig.set_size_inches(width/self.fig.dpi,height/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def addinput(self,side,row,k,limits,value):
        lo,hi,step=limits
        MathLabel(side,text=LABELS[k],size=10).grid(row=row,column=0,sticky="w",padx=(0,4),pady=1)
        scale=_tk.Scale(side,from_=lo,to=hi,resolution=step,orient="horizontal",showvalue=False,length=89,highlightthickness=0,bg=BG,troughcolor="#dce4ec",activebackground=BLUE,command=lambda value,k=k:self.slider(k,value))
        scale.set(value);scale.grid(row=row,column=1,sticky="ew")
        v=_tk.StringVar(value=fmt(value));e=_ttk.Entry(side,textvariable=v,width=7,justify="right");e.grid(row=row,column=2,sticky="e",padx=(3,0));e.bind("<Return>",lambda ev,k=k:self.change(k,self.vars[k].get()));e.bind("<FocusOut>",lambda ev,k=k:self.change(k,self.vars[k].get()))
        self.vars[k]=v;self.entries[k]=e;self.scales[k]=scale
    def synchronize(self):
        self._sync=True
        for k in self.vars:
            val=getattr(self.p,k) if k in ("f","er","mr","E0") else getattr(self,k)
            if self.root.focus_get() is not self.entries[k] or not self.running:self.vars[k].set(fmt(val,0 if k=="E0" else 2))
            self.scales[k].set(val);self._programmed[k]=float(self.scales[k].get())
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
        if k=="u":self.seek(val);return
        if k=="speed":
            if self.running:self.advance()
            self.speed=val
        elif k=="probe":self.probe=val
        else:self.pause();self.p=replace(self.p,**{k:val})
        self.synchronize();self.draw()
    def medium(self,er):
        self.pause();self.p=replace(self.p,er=er,mr=1.);self.synchronize();self.draw()
    def reset_view(self):
        self.wave.view_init(elev=28,azim=-55);self.canvas.draw_idle()
    def pause(self):
        self.running=False;self.play.configure(text="Start")
    def seek(self,u):
        self.pause();self.u=max(0,min(3,float(u)));self.synchronize();self.draw()
    def reset(self):
        self.pause();self.p=DEFAULT;self.u=0;self.probe=.25;self.speed=.5;self.reset_view();self.synchronize();self.draw()
    def advance(self):
        now=time.monotonic();self.u=min(3,self.u+(now-self.last)*self.speed);self.last=now
        if self.u>=3:self.pause()
    def toggle(self):
        if self.running:self.advance();self.pause();self.synchronize();self.draw()
        else:
            if self.u>=3-1e-8:self.u=0
            self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def tick(self):
        if self.running:self.advance();self.synchronize();self.draw()
        self.root.after(65,self.tick)
    def click(self,event):
        if event.xdata is None:return
        if event.inaxes is self.space:self.probe=max(0,min(2,event.xdata/(100*self.p.lam)));self.synchronize();self.draw()
        elif event.inaxes is self.temporal:self.seek(event.xdata/(1e9*self.p.T))
    def close(self):self.root.destroy()
    def read(self):
        p=self.p;d=model(p,self.probe*p.lam,self.u*p.T);self.info.set(r"$c$ = "+sci(p.c)+" m/s"+ "\n"+ r"$\lambda$ = "+fmt(100*p.lam)+r" cm     $\lambda/\lambda_0$ = "+fmt(p.lam/p.lam0,3)+"\n"+r"$T$ = "+fmt(1e9*p.T)+r" ns     $\hat B$ = "+fmt(p.B0*1e6,3)+" µT")
        self.readout.set(r"$x$ = "+fmt(100*self.probe*p.lam)+" cm     $t$ = "+fmt(1e9*self.u*p.T)+" ns\n"+
            r"$E_y$ = "+fmt(float(d["E"]),2)+" V/m     $B_z$ = "+fmt(float(d["B"])*1e6,3)+" µT\n"+
            r"$\varrho_{\mathrm{el}}$ = "+sci(float(d["ue"])*1e6)+" µJ/m³\n"+
            r"$\varrho_{\mathrm{magn}}$ = "+sci(float(d["ub"])*1e6)+" µJ/m³\n"+
            r"$S_x$ = "+sci(float(d["S"]))+" W/m²")
    def axes(self,ax,xlabel,title,xmax):
        ax.clear();ax.set_title(title,loc="left",fontsize=11,color=NAVY,pad=4)
        ax.set_xlim(0,xmax);ax.set_ylim(-1.22,1.22);ax.set_yticks([-1,0,1])
        ax.set_xlabel(xlabel,fontsize=9,labelpad=2);ax.set_ylabel(r"$E_y/\hat E,\ B_z/\hat B$" if ax is not self.compare else r"$E_y/\hat E$",fontsize=9,labelpad=3)
        ax.grid(True,color=GRID,lw=.7);ax.axhline(0,color=MUTED,lw=.8);ax.set_axisbelow(True)
        ax.tick_params(labelsize=8,colors=INK);ax.xaxis.set_major_locator(MaxNLocator(5));ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,0)))
        for sp in ax.spines.values():sp.set_color(BORDER)
    def build(self):
        p=self.p
        self.axes(self.space,r"$x$ / cm",r"Momentaufnahme: $E(x)$ und $B(x)$",200*p.lam)
        self.axes(self.temporal,r"$t$ / ns",r"Am Messort: $E(t)$ und $B(t)$",3e9*p.T)
        self.axes(self.compare,r"$x$ / cm","Vakuum und Medium (kein Übergang)",100*p.lam0)
        self.space_E,=self.space.plot([],[],color=BLUE,lw=2,label=r"$E/\hat E$")
        self.space_B,=self.space.plot([],[],color=RED,lw=1.6,ls=(0,(4,3)),label=r"$B/\hat B$")
        self.time_E,=self.temporal.plot([],[],color=BLUE,lw=2)
        self.time_B,=self.temporal.plot([],[],color=RED,lw=1.6,ls=(0,(4,3)))
        self.xcursor=self.space.axvline(0,color=GREEN,ls="--",lw=1);self.tcursor=self.temporal.axvline(0,color=GREEN,ls="--",lw=1)
        self.sdot=self.space.scatter([],[],s=30,color=GREEN,zorder=5);self.tdot=self.temporal.scatter([],[],s=30,color=GREEN,zorder=5)
        self.vacline,=self.compare.plot([],[],color=MUTED,lw=1.4,label="Vakuum")
        self.medline,=self.compare.plot([],[],color=GREEN,lw=1.3,ls=(0,(4,2)),label="Medium")
        # Use compact legends above axes, below heading.
        self.space.legend(loc="lower center",bbox_to_anchor=(.5,-.42),ncol=2,fontsize=8,frameon=False)
        self.compare.legend(loc="lower center",bbox_to_anchor=(.5,-.42),ncol=2,fontsize=8,frameon=False)
        
        # Actual rotatable 3D axis, spatial coordinate in cm and transverse components separately normalized.
        ax=self.wave;el,az=ax.elev,ax.azim;ax.clear();ax.view_init(elev=el,azim=az);ax.set_title("Räumliche Feldvektoren (3D)",loc="left",fontsize=11,color=NAVY,pad=2)
        ax.set_xlim(0,225*p.lam);ax.set_ylim(-1.1,1.1);ax.set_zlim(-1.1,1.1);ax.set_box_aspect((3.1,1.35,1.15),zoom=.94)
        ax.set_xlabel(r"$x$ / cm",fontsize=9,labelpad=1);ax.set_ylabel(r"$E_y/\hat E$",fontsize=9,labelpad=0,color=BLUE);ax.set_zlabel(r"$B_z/\hat B$",fontsize=9,labelpad=0,color=RED)
        ax.set_xticks(np.linspace(0,200*p.lam,3));ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)));ax.set_yticks([-1,0,1]);ax.set_zticks([-1,0,1]);ax.tick_params(labelsize=7,pad=0)
        ax.xaxis.pane.set_alpha(.08);ax.yaxis.pane.set_alpha(.08);ax.zaxis.pane.set_alpha(.08)
        self.waveE,=ax.plot([],[],[],color=BLUE,lw=1.9);self.waveB,=ax.plot([],[],[],color=RED,lw=1.9)
        ax.plot([0,200*p.lam],[0,0],[0,0],color=MUTED,lw=1)
        self.fieldE=Line3DCollection([[(0,0,0),(0,0,0)]],colors=BLUE,linewidths=.9);self.fieldB=Line3DCollection([[(0,0,0),(0,0,0)]],colors=RED,linewidths=.9);ax.add_collection3d(self.fieldE);ax.add_collection3d(self.fieldB)
        self.probeE=Line3DCollection([[(0,0,0),(0,0,0)]],colors=BLUE,linewidths=2.6);self.probeB=Line3DCollection([[(0,0,0),(0,0,0)]],colors=RED,linewidths=2.6);ax.add_collection3d(self.probeE);ax.add_collection3d(self.probeB)
        self.sarrow=Line3DCollection([[(0,0,0),(0,0,0)]],colors=GREEN,linewidths=3.0,zorder=10);ax.add_collection3d(self.sarrow)
        self.probemarker,=ax.plot([],[],[],marker="o",color=GREEN,ls="",markersize=4)
        self.wavekey=ax.text2D(.0,-.07,r"Blau: $\vec E$   Rot: $\vec B$   Grün: $\vec S$ nach $+x$",transform=ax.transAxes,color=INK,fontsize=8)
        self._plot_key=p
    def vector_segments(self,x,q,axis):
        # Arrowheads are scaled in their own normalized transverse coordinates, not in SI lengths.
        if abs(q)<1e-10:return []
        tip=np.array([x,q,0] if axis=="E" else [x,0,q],dtype=float);base=np.array([x,0,0],dtype=float)
        head=min(.15,abs(q)*.35);sgn=math.copysign(1,q);dx=.025*100*self.p.lam
        if axis=="E":a=tip+[-dx,-sgn*head,0];b=tip+[dx,-sgn*head,0]
        else:a=tip+[-dx,0,-sgn*head];b=tip+[dx,0,-sgn*head]
        return [[base,tip],[tip,a],[tip,b]]
    def draw(self):
        p=self.p;self.read()
        if self._plot_key!=p:self.build()
        x=np.linspace(0,2*p.lam,301);q=model(p,x,self.u*p.T)["q"];xc=x*100
        self.waveE.set_data_3d(xc,q,np.zeros_like(q));self.waveB.set_data_3d(xc,np.zeros_like(q),q)
        es=[];bs=[]
        for xi in np.linspace(0,2*p.lam,21):
            v=float(model(p,xi,self.u*p.T)["q"]);es+=self.vector_segments(xi*100,v,"E");bs+=self.vector_segments(xi*100,v,"B")
        self.fieldE.set_segments(es);self.fieldB.set_segments(bs)
        xp=self.probe*p.lam;d=model(p,xp,self.u*p.T);v=float(d["q"]);xx=xp*100
        self.probeE.set_segments(self.vector_segments(xx,v,"E"));self.probeB.set_segments(self.vector_segments(xx,v,"B"))
        self.probemarker.set_data_3d([xx],[0],[0])
        # Instantaneous Poynting direction always +x; arrow length proportional to normalized S.
        ll=.25*100*p.lam*v*v
        if ll>1e-10:
            tip=xx+ll;h=min(ll*.32,.05*100*p.lam);self.sarrow.set_segments([[(xx,0,0),(tip,0,0)],[(tip,0,0),(tip-h,.10,0)],[(tip,0,0),(tip-h,-.10,0)]])
        else:self.sarrow.set_segments([])
        self.space_E.set_data(xc,q);self.space_B.set_data(xc,q);self.xcursor.set_xdata([xx,xx]);self.sdot.set_offsets([[xx,v]])
        tt=np.linspace(0,self.u*p.T,max(2,int(120*self.u)+1));qt=model(p,xp,tt)["q"]
        self.time_E.set_data(tt*1e9,qt);self.time_B.set_data(tt*1e9,qt);self.tcursor.set_xdata([self.u*p.T*1e9]*2);self.tdot.set_offsets([[self.u*p.T*1e9,v]])
        xx0=np.linspace(0,p.lam0,max(401,int(80*p.lam0/p.lam)));vac=np.sin(2*np.pi*(self.u-xx0/p.lam0));med=model(p,xx0,self.u*p.T)["q"]
        self.vacline.set_data(xx0*100,vac);self.medline.set_data(xx0*100,med)
        self.fit_canvas();self.canvas.draw_idle()

class ModelTests(unittest.TestCase):
    def test_vacuum(self):
        p=DEFAULT;self.assertEqual(p.c,C0);self.assertAlmostEqual(p.lam,.69,places=3);self.assertAlmostEqual(p.c*p.B0,p.E0)
    def test_water(self):
        p=replace(DEFAULT,er=81);self.assertAlmostEqual(p.c/C0,1/9);self.assertAlmostEqual(p.lam/p.lam0,1/9)
    def test_phase(self):
        p=DEFAULT;self.assertAlmostEqual(float(model(p,0,p.T/4)["E"]),p.E0);self.assertAlmostEqual(float(model(p,p.lam/4,0)["E"]),-p.E0)
    def test_energy(self):
        for p in (DEFAULT,Parameters(100,81,5,1000),Parameters(1000,1,1,1)):
            for x in np.linspace(0,2*p.lam,21):
                for t in np.linspace(0,3*p.T,31):
                    s=model(p,x,t);self.assertAlmostEqual(float(s["ue"]),float(s["ub"]),places=12);self.assertAlmostEqual(float(s["S"]),float(p.c*(s["ue"]+s["ub"])),places=7);self.assertGreaterEqual(float(s["S"]),0)
    def test_orthogonality(self):
        d=model(DEFAULT,0,DEFAULT.T*.75);E=np.array([0,d["E"],0]);B=np.array([0,0,d["B"]]);self.assertEqual(np.dot(E,B),0);self.assertGreater(np.cross(E,B)[0],0)
    def test_periods(self):
        p=DEFAULT;s=model(p,.3*p.lam,.7*p.T);self.assertAlmostEqual(s["E"],model(p,1.3*p.lam,.7*p.T)["E"]);self.assertAlmostEqual(s["B"],model(p,.3*p.lam,1.7*p.T)["B"])
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=_tk.Tk();App(root);root.mainloop()
