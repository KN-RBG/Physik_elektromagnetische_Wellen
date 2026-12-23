#!/usr/bin/env python3
"""EW10 – RFID und NFC: educational inductive coupling, synthetic load modulation."""
from __future__ import annotations
import math,sys,time,unittest
from dataclasses import dataclass
import numpy as np
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle,Circle,FancyArrowPatch,Ellipse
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


BG="#f5f7fa"; WHITE="#ffffff"; INK="#253946"; BLUE="#1759a7"; RED="#b6383d"; GREEN="#16805d"; ORANGE="#b87520"; MUTED="#536477"; GRID="#dce4ec"; PURPLE="#805ca4"
F=13.56e6; W=2*math.pi*F; L1=L2=1e-6; R1=2.; R2=.8; I1RMS=.03; C1=1/(W*W*L1)
MODES=("Energieübertragung","Lastmodulation")
SEQUENCES=("101100","010011","110010")
WINDOW=4.; BIT_PERIODS=200; CYCLES_PER_SECOND=1.5
LIMITS={"distance":(0.,10.,.2),"angle":(0.,90.,5.),"f0":(10.,18.,.05),"load":(2.,20.,.5),"tempo":(.25,2.,.05)}
def fmt(v,d=3):
    if abs(v)<.5*10**(-d):v=0.
    return f"{v:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(v)).replace("-","−")
def sci(v,d=2):
    if v==0:return "0"
    exp=math.floor(math.log10(abs(v)));m=v/10**exp
    if round(abs(m),d)>=10:m/=10;exp+=1
    return fmt(m,d)+rf"$\cdot 10^{{{exp}}}$"
def parse(s):
    v=float(str(s).strip().replace(",",".").replace("−","-"))
    if not math.isfinite(v):raise ValueError("Keine endliche Zahl")
    return v

@dataclass(frozen=True)
class Params:
    distance:float=2.
    angle:float=0.
    f0:float=13.56
    load:float=6.
    mode:str=MODES[0]
    sequence:str=SEQUENCES[0]
    active:bool=True
    def __post_init__(self):
        for k in ("distance","angle","f0","load"):
            lo,hi,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Ungültiger Parameterbereich")
        if self.mode not in MODES or self.sequence not in SEQUENCES:raise ValueError("Ungültiger Modus")
    @property
    def k(self):
        if self.angle>=90:return 0.
        return .25*math.cos(math.radians(self.angle))/(1+(self.distance/3.)**2)**1.5
    @property
    def M(self):return self.k*math.sqrt(L1*L2)
    @property
    def c2(self):return 1/((2*math.pi*self.f0*1e6)**2*L2)
    @property
    def total_cycles(self):return WINDOW*(len(self.sequence) if self.mode==MODES[1] else 1)
DEFAULT=Params()
@dataclass(frozen=True)
class State:
    I1:complex; I2:complex; Uind:complex; U1:complex; UL:complex
    PL:float; P1:float; P2:float; Psource:float; Zref:complex; RL:float
def solve(p=DEFAULT,bit=0):
    """Steady-state RMS phasors with prescribed primary current, passive receiver."""
    RL=p.load*(2 if bit else 1);z2=R2+RL+1j*(W*L2-1/(W*p.c2));i1=complex(I1RMS if p.active else 0)
    uind=-1j*W*p.M*i1;i2=uind/z2;zref=(W*p.M)**2/z2
    u1=(R1+1j*(W*L1-1/(W*C1))+zref)*i1;ul=RL*i2
    return State(i1,i2,uind,u1,ul,abs(i2)**2*RL,abs(i1)**2*R1,abs(i2)**2*R2,float((u1*i1.conjugate()).real),zref,RL)
def wave(z,cycles):return math.sqrt(2)*np.real(z*np.exp(2j*math.pi*np.asarray(cycles)))
def sample_bits(p,count):
    """Abstract ideal readback by primary source active-power contrast."""
    a,b=solve(p,0).Psource,solve(p,1).Psource
    contrast=abs(a-b)
    bits=p.sequence[:count];vals=[solve(p,int(q)).Psource for q in bits]
    if not p.active or contrast<1e-12:read="–"*len(bits)
    else:read="".join("0" if abs(v-a)<abs(v-b) else "1" for v in vals)
    return vals,read,contrast
class Clock:
    def __init__(self):self.cycles=0.;self.running=False
    def advance(self,dt,p,tempo):self.cycles=min(p.total_cycles,self.cycles+max(0.,dt)*tempo*CYCLES_PER_SECOND) if self.running else self.cycles
    def local(self,p):
        if p.mode==MODES[0]:return 0,min(WINDOW,self.cycles)
        index=min(len(p.sequence)-1,int(self.cycles//WINDOW));return index,min(WINDOW,max(0.,self.cycles-index*WINDOW))
    def completed(self,p):
        return min(len(p.sequence),int((self.cycles+1e-10)//WINDOW)) if p.mode==MODES[1] else 0
class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);self.p=DEFAULT;self.clock=Clock();self.tempo=1.;self.last=time.monotonic();self.sync=False;self.job=None
        self.modulate=tk.BooleanVar(value=False);self.seq=tk.StringVar(value=self.p.sequence);self.active=tk.BooleanVar(value=True);self.run=tk.StringVar(value="Start");self.status=tk.StringVar(value="Bereit. Start: Zeitlupe der HF-Schwingung.");self.read=tk.StringVar();self.note=tk.StringVar()
        self.vars={};self.scales={};self.entries={}
        root.title("10 – RFID und NFC | Physik Kursstufe JG1/JG2");sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1330,sw-32)}x{min(722,sh-40)}+10+10");root.minsize(min(1000,sw-25),min(645,sh-40));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        st=ttk.Style(root);st.theme_use("clam");st.configure(".",font=(UI_FONT,10),foreground=INK);st.configure("TFrame",background=BG);st.configure("Card.TFrame",background=WHITE);st.configure("Card.TLabel",background=WHITE,foreground=INK);st.configure("Card.TCheckbutton",background=WHITE);st.configure("TLabelframe",background=WHITE,foreground=INK);st.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground="#203248",background=WHITE);st.configure("TButton",background="#eef5fa",padding=3);st.configure("Primary.TButton",background=BLUE,foreground=WHITE);st.map("Primary.TButton",background=[("active","#124a8b")])
        head=tk.Frame(root,bg=BG,padx=12,pady=8);head.grid(row=0,column=0,sticky="ew")
        tk.Label(head,text="10 – RFID und NFC",font=(UI_FONT,19,"bold"),bg=BG,fg="#203248",anchor="w").pack(fill="x")
        tk.Label(head,text="Kursstufe JG1/JG2 · Magnetische Kopplung und Resonanz",font=(UI_FONT,10),bg=BG,fg=MUTED,anchor="w").pack(fill="x")
        body=ttk.Frame(root,padding=(7,5));body.grid(row=1,column=0,sticky="nsew");body.rowconfigure(0,weight=1);body.columnconfigure(0,weight=0,minsize=340);body.columnconfigure(1,weight=1,minsize=550)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsew",padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        ctl=ttk.LabelFrame(left,text="Versuchseinstellungen",padding=5);ctl.grid(row=0,column=0,sticky="ew");ctl.columnconfigure(1,weight=1)
        self.mod_check=ttk.Checkbutton(ctl,text="Lastmodulation anzeigen (Zusatz)",variable=self.modulate,command=self.selection,style="Card.TCheckbutton");self.mod_check.grid(row=0,column=0,columnspan=3,sticky="w",pady=(0,2))
        for i,k in enumerate(("distance","angle","f0","load","tempo"),1):
            lo,hi,_=LIMITS[k];v=self.tempo if k=="tempo" else getattr(self.p,k)
            MathLabel(ctl,text={"distance":r"$d$ / cm (Modell)","angle":r"$\theta$ / °","f0":r"$f_{0,2}$ / MHz","load":r"$R_\mathrm{L}$ / Ω","tempo":"Tempo ×"}[k],style="Card.TLabel").grid(row=i,column=0,sticky="w")
            self.vars[k]=tk.StringVar(value=fmt(v));self.scales[k]=ttk.Scale(ctl,from_=lo,to=hi,value=v,command=lambda val,k=k:self.slider(k,val));self.scales[k].grid(row=i,column=1,sticky="ew",padx=4);self.entries[k]=ttk.Entry(ctl,textvariable=self.vars[k],justify="right",width=7);self.entries[k].grid(row=i,column=2,pady=1);self.entries[k].bind("<Return>",lambda ev,k=k:self.entry(k));self.entries[k].bind("<FocusOut>",lambda ev,k=k:self.entry(k))
        self.seq_label=ttk.Label(ctl,text="Beispielfolge",style="Card.TLabel");self.seq_label.grid(row=6,column=0,sticky="w");self.seq_box=ttk.Combobox(ctl,textvariable=self.seq,values=SEQUENCES,state="readonly",width=14);self.seq_box.grid(row=6,column=1,columnspan=2,sticky="ew",pady=1);self.seq_box.bind("<<ComboboxSelected>>",self.selection);self.seq_label.grid_remove();self.seq_box.grid_remove()
        flags=ttk.Frame(ctl,style="Card.TFrame");flags.grid(row=7,column=0,columnspan=3,sticky="ew")
        self.on_check=ttk.Checkbutton(flags,text="Sender aktiv",variable=self.active,command=self.selection,style="Card.TCheckbutton");self.on_check.pack(side="left")
        self.btn_resonance=ttk.Button(flags,text="Abstimmen",command=lambda:self.set_parameter("f0",13.56));self.btn_resonance.pack(side="right",padx=1)
        row=ttk.Frame(ctl,style="Card.TFrame");row.grid(row=8,column=0,columnspan=3,sticky="ew",pady=1)
        for i in range(3):row.columnconfigure(i,weight=1)
        self.btn_run=ttk.Button(row,textvariable=self.run,command=self.toggle,style="Primary.TButton");self.btn_run.grid(row=0,column=0,sticky="ew",padx=1);self.btn_rewind=ttk.Button(row,text="Zum Anfang",command=self.rewind);self.btn_rewind.grid(row=0,column=1,sticky="ew",padx=1);self.btn_reset=ttk.Button(row,text="Startwerte",command=self.reset);self.btn_reset.grid(row=0,column=2,sticky="ew",padx=1)
        box=ttk.LabelFrame(left,text="Modellwerte · reale HF-Größen",padding=5);box.grid(row=1,column=0,sticky="ew",pady=(5,0));self.read_label=MathLabel(box,textvariable=self.read,style="Card.TLabel",size=10,color=GREEN);self.read_label.pack(anchor="w")
        hint=ttk.LabelFrame(left,text="Interpretation",padding=5);hint.grid(row=2,column=0,sticky="nsew",pady=(5,0));self.note_label=ttk.Label(hint,textvariable=self.note,style="Card.TLabel",justify="left",wraplength=310);self.note_label.pack(anchor="w",fill="x")
        panel=ttk.LabelFrame(body,text="Kopplung · HF-Zeitverlauf · Leistungsbilanz",padding=3);self.panel=panel;panel.grid(row=0,column=1,sticky="nsew");panel.columnconfigure(0,weight=1);panel.rowconfigure(0,weight=1)
        self.fig=Figure(figsize=(5.5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(3,2,height_ratios=(1.03,1.,.82));self.top=self.fig.add_subplot(gs[0,:]);self.curI=self.fig.add_subplot(gs[1,0]);self.curU=self.fig.add_subplot(gs[1,1]);self.low=self.fig.add_subplot(gs[2,:]);self.fig.subplots_adjust(left=.15,right=.94,top=.96,bottom=.135,hspace=.78,wspace=.55)
        self.canvas=FigureCanvasTkAgg(self.fig,master=panel);self.canvas.get_tk_widget().configure(width=400,height=300);self.canvas.get_tk_widget().grid(row=0,column=0,sticky="nsew")
        ttk.Label(root,textvariable=self.status,background="#e6eef4",foreground=MUTED,padding=(8,4)).grid(row=2,column=0,sticky="ew")
        root.protocol("WM_DELETE_WINDOW",self.close);self.draw();self.schedule()
    def selection(self,_=None):
        self.p=Params(self.p.distance,self.p.angle,self.p.f0,self.p.load,MODES[1] if self.modulate.get() else MODES[0],self.seq.get(),self.active.get());self.update_optional();self.rewind()
    def update_optional(self):
        if self.modulate.get():
            self.seq_label.grid();self.seq_box.grid();self.panel.configure(text="Kopplung · HF-Zeitverlauf · Lastmodulation (Zusatz)")
        else:
            self.seq_label.grid_remove();self.seq_box.grid_remove();self.panel.configure(text="Kopplung · HF-Zeitverlauf · Leistungsbilanz")
    def slider(self,k,val):
        if not self.sync:self.set_parameter(k,float(val))
    def entry(self,k):
        if self.sync:return
        try:self.set_parameter(k,parse(self.vars[k].get()))
        except ValueError:
            self.sync=True;self.vars[k].set(fmt(self.tempo if k=="tempo" else getattr(self.p,k)));self.sync=False;self.status.set("Ungültige Eingabe: Bitte einen Wert im Reglerbereich wählen.")
    def set_parameter(self,k,value):
        lo,hi,step=LIMITS[k]
        if not lo<=value<=hi:raise ValueError()
        # Resonance setting can differ from nominal 0.05 MHz slider steps.
        v=13.56 if k=="f0" and abs(value-13.56)<1e-9 else round(round(value/step)*step,6)
        self.sync=True;self.vars[k].set(fmt(v));self.scales[k].set(v);self.sync=False
        if k=="tempo":self.tempo=v;return
        d={a:getattr(self.p,a) for a in ("distance","angle","f0","load","mode","sequence","active")};d[k]=v;p=Params(**d)
        if p!=self.p:self.p=p;self.rewind()
    def toggle(self):
        if self.clock.cycles>=self.p.total_cycles:self.rewind()
        self.clock.running=not self.clock.running;self.run.set("Pause" if self.clock.running else "Weiter");self.last=time.monotonic();self.status.set("HF-Zeitlupe läuft." if self.clock.running else "Simulation pausiert.")
    def rewind(self):
        self.clock=Clock();self.run.set("Start");self.last=time.monotonic();self.status.set("Bereit. Start: Zeitlupe der HF-Schwingung.");self.draw()
    def reset(self):
        self.p=DEFAULT;self.tempo=1.;self.modulate.set(False);self.seq.set(DEFAULT.sequence);self.active.set(True);self.update_optional();self.sync=True
        for k in self.vars:
            v=self.tempo if k=="tempo" else getattr(self.p,k);self.vars[k].set(fmt(v));self.scales[k].set(v)
        self.sync=False;self.rewind()
    def schedule(self):
        def tick():
            now=time.monotonic();dt=min(.2,max(0.,now-self.last));self.last=now
            if self.clock.running:
                self.clock.advance(dt,self.p,self.tempo);self.draw()
                if self.clock.cycles>=self.p.total_cycles:self.clock.running=False;self.run.set("Start");self.status.set("Versuch beendet. Start wiederholt den Versuch.")
            self.job=self.root.after(70,tick)
        self.job=self.root.after(70,tick)
    def draw(self):
        p=self.p;j,t=self.clock.local(p);bit=int(p.sequence[j]) if p.mode==MODES[1] else 0;s=solve(p,bit);a,b,c,d=self.top,self.curI,self.curU,self.low
        for ax in (a,b,c,d):
            ax.clear();ax.tick_params(labelsize=9,colors=MUTED,pad=1)
            for k in ("top","right"):ax.spines[k].set_visible(False)
            for k in ("left","bottom"):ax.spines[k].set_color("#a7b6c3")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt(y,2)))
        a.set_xlim(0,12);a.set_ylim(0,4.2);a.axis("off")
        def txt(x,y,v,col=INK,size=10,ha="center"):a.text(x,y,v,color=col,ha=ha,va="center",fontsize=size)
        def line(x,y,X,Y,col=INK,lw=1.5,ls="-"):a.plot([x,X],[y,Y],color=col,lw=lw,ls=ls,solid_capstyle="round")
        def arrow(x,y,X,Y,col=BLUE,lw=1.5):a.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle="-|>",mutation_scale=12,color=col,lw=lw))
        # Two closed series resonant circuits, mutual flux only (no electrical connection).
        lx=3.0;rx=7.7+.18*p.distance
        for x,side in ((lx,-1),(rx,1)):
            outer=x+2.25*side;lo=min(x,outer);hi=max(x,outer);line(x,3.0,x,2.7);line(x,1.3,x,.92);line(x,.92,(x+outer)/2-.13*side,.92);line((x+outer)/2+.13*side,.92,outer,.92);line((x+outer)/2-.13,.72,(x+outer)/2-.13,1.12);line((x+outer)/2+.13,.72,(x+outer)/2+.13,1.12);
            if side<0:
                mid=(x+outer)/2;line(outer,3.,mid-.34,3.);line(mid+.34,3.,x,3.);a.add_patch(Rectangle((mid-.34,2.88),.68,.24,fc=WHITE,ec=INK,lw=1.3));txt(mid,2.63,r"$R_1$",MUTED,9)
            else:line(outer,3.,x,3.)
            yy=np.linspace(2.7,1.3,100);a.plot(x+.13*np.sin(np.linspace(0,8*math.pi,100)),yy,color=INK,lw=1.6);line(outer,.92,outer,1.55);line(outer,2.35,outer,3.0)
            txt((x+outer)/2,.5,r"$C_1$" if side<0 else r"$C_2$")
            txt(x+.28*side,2. if side<0 else 1.58,r"$L_1$" if side<0 else r"$L_2$",INK,10,ha="right" if side<0 else "left")
            if side<0:
                a.add_patch(Circle((outer,1.95),.39,fc=WHITE,ec=INK,lw=1.4));xx=np.linspace(outer-.25,outer+.25,70);a.plot(xx,1.95+.10*np.sin((xx-outer)*math.pi/.25),color=BLUE,lw=1.2);txt((x+outer)/2,3.42,"Sender (aktiv)" if p.active else "Sender aus",BLUE,11);txt(outer+.47,1.95,r"$I_1$",BLUE,10,ha="left")
            else:
                a.add_patch(Rectangle((outer-.17,1.55),.34,.80,fc=WHITE,ec=INK,lw=1.5));txt(outer-.27,2.63,r"$R_2+2R_\mathrm{L}$" if bit else r"$R_2+R_\mathrm{L}$",INK,9,ha="right");txt((x+outer)/2,3.42,"Passiver Empfänger",GREEN,11)
        # Field arrow and stylized orientation normals. Distance is illustrative, not hardware geometry.
        col=BLUE if p.active and p.k>0 else "#aab9c4"
        arrow(lx+.35,2.28,rx-.35,2.28,col,1.8);txt((lx+rx)/2,2.63,r"$M$ · induktive Kopplung",col,10)
        txt((lx+rx)/2,1.82,r"$d$ = "+fmt(p.distance,1)+" cm",MUTED,9)
        cx=(lx+rx)/2;theta=math.radians(p.angle);arrow(cx-.75,1.17,cx+.02,1.17,MUTED,1.2);arrow(cx-.75,1.17,cx-.75+.77*math.cos(theta),1.17+.77*math.sin(theta),GREEN,1.4);txt(cx+.24,1.02,r"$\theta$ = "+fmt(p.angle,0)+"°",MUTED,9,ha="left")
        brightness=min(1.,math.sqrt(s.PL/.105));led=(1.,.95-.68*brightness,.91-.68*brightness)
        a.add_patch(Circle((rx+2.03,.42),.30,fc=led,ec=RED,lw=1.3));txt(rx+2.03,.42,"LED",INK,8)
        # Fixed RF scales, physically timed nanoseconds; reconstruction from RMS phasors.
        xx=np.linspace(0,t,max(2,int(t*100)+1));ns=xx/F*1e9;full=WINDOW/F*1e9
        b.plot(ns,wave(s.I1,xx)*1e3,color=BLUE,lw=1.8,label=r"$I_1$");b.plot(ns,wave(s.I2,xx)*1e3,color=GREEN,lw=1.8,label=r"$I_2$")
        imax=max(I1RMS,abs(s.I2))*math.sqrt(2)*1e3*1.15
        b.set(xlim=(0,full),ylim=(-imax,imax),xlabel=r"$t_\mathrm{HF}$ / ns",ylabel=r"$I$ / mA");b.legend(loc="upper right",fontsize=8,ncol=2,framealpha=.9)
        c.plot(ns,wave(s.Uind,xx),color=PURPLE,lw=1.8,label=r"$U_\mathrm{ind}$");c.plot(ns,wave(s.UL,xx),color=ORANGE,lw=1.8,label=r"$U_\mathrm{L}$");umax=max(.05,abs(s.Uind),abs(s.UL))*math.sqrt(2)*1.15;c.set(xlim=(0,full),ylim=(-umax,umax),xlabel=r"$t_\mathrm{HF}$ / ns",ylabel=r"$U$ / V");c.legend(loc="upper right",fontsize=8,ncol=2,framealpha=.9)
        for ax in (b,c):ax.grid(color=GRID,lw=.7);ax.xaxis.set_major_locator(MaxNLocator(nbins=5));ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        if p.mode==MODES[0]:
            vals=np.array([s.P1,s.P2,s.PL])*1e3
            # One stacked destination bar compared to the same source power.
            d.barh([1],s.Psource*1e3,height=.32,color=BLUE,label="_nolegend_");left=0
            for value,col,label in zip(vals,[MUTED,PURPLE,GREEN],["Senderverlust","Empfängerverlust","Nutzlast"]):
                d.barh([0],value,left=left,height=.32,color=col,label=label);left+=value
            d.set_yticks([0,1],["Abgabe","Quelle"]);d.set_xlim(0,max(2.5,s.Psource*1e3*1.12));d.set_xlabel(r"$P$ / mW");d.set_title("Leistungsbilanz · Mittelwerte",fontsize=10,loc="left");d.legend(loc="center",fontsize=8,ncol=3,framealpha=.92);d.grid(axis="x",color=GRID,lw=.7)
            self.note.set("Induktives Nahfeld, kein Fernfeldmodell. Idealer Senderstrom, stationäre HF. LED: relative Lastleistung. Resonanz bei 13,56 MHz.")
        else:
            count=self.clock.completed(p);vals,read,contrast=sample_bits(p,count);all0=solve(p,0).Psource*1e3;all1=solve(p,1).Psource*1e3
            span=max(.005,abs(all0-all1));lo=min(all0,all1)-.2*span;hi=max(all0,all1)+.6*span
            d.axhline(all0,color=MUTED,lw=1,ls="--");d.axhline(all1,color=GREEN,lw=1,ls="--")
            if contrast>=1e-12 and p.active:
                d.text(len(p.sequence)-.04,all0,"0",color=MUTED,ha="right",va="bottom",fontsize=8,bbox=dict(facecolor=WHITE,edgecolor="none",pad=.2));d.text(len(p.sequence)-.04,all1,"1",color=GREEN,ha="right",va="bottom",fontsize=8,bbox=dict(facecolor=WHITE,edgecolor="none",pad=.2))
            for i,v in enumerate(vals):
                d.plot([i+.12,i+.88],[v*1e3,v*1e3],color=BLUE,lw=2.5)
                d.text(i+.5,hi-.08*(hi-lo),read[i],color=GREEN if read[i]!="–" else MUTED,ha="center",va="top",fontsize=10)
            d.axvspan(j,j+1,color="#eaf2fa",alpha=.7,zorder=0);d.set_xlim(0,len(p.sequence));d.set_ylim(lo,hi);d.set_xticks(np.arange(len(p.sequence))+.5,[str(i+1) for i in range(len(p.sequence))]);d.set_ylabel(r"$P_\mathrm{Quelle}$ / mW");d.set_xlabel("Abschnitt der Beispielfolge")
            d.set_title("Lastmodulation · Rücksignal",loc="left",fontsize=10);d.set_title("Erkannt: "+(read if read else "–"),loc="right",fontsize=10,color=GREEN)
            d.yaxis.set_major_locator(MaxNLocator(nbins=3));d.grid(axis="y",color=GRID,lw=.7)
            # The known, illustrative message changes the passive electrical load;
            # the reader sees two levels of stationary input power, or no signal.
            self.note.set("Frei erfundene Bits: 0 = Grundlast, 1 = doppelte Last. "+("Kein unterscheidbares Signal am Sender. " if not p.active or contrast<1e-12 else "Empfänger schaltet; Sender erkennt die Leistungsänderung. ")+"Kein echtes RFID-/NFC-Protokoll.")
        self.read.set(r"$f$ = 13,56 MHz   $k$ = "+fmt(p.k)+"\n"+r"$M$ = "+fmt(p.M*1e6)+" µH\n"+r"$U_{\mathrm{ind,eff}}$ = "+fmt(abs(s.Uind))+" V\n"+r"$I_{2,\mathrm{eff}}$ = "+fmt(abs(s.I2)*1e3)+" mA\n"+r"$P_\mathrm{L}$ = "+fmt(s.PL*1e3)+" mW   "+r"$P_\mathrm{Quelle}$ = "+fmt(s.Psource*1e3)+" mW")
        self.canvas.draw_idle()
    def close(self):
        if self.job is not None:self.root.after_cancel(self.job)
        self.root.destroy()

class Tests(unittest.TestCase):
    def test_limit(self):
        for d in (0,2,10):
            for t in (0,45,90):
                p=Params(d,t);self.assertLessEqual(abs(p.M),math.sqrt(L1*L2));self.assertGreaterEqual(p.k,0)
        self.assertEqual(Params(angle=90).M,0);self.assertEqual(solve(Params(angle=90)).PL,0);self.assertEqual(solve(Params(active=False)).Psource,0)
        self.assertGreater(Params(distance=0).M,Params(distance=10).M)
    def test_energy(self):
        for d in (0,2,10):
            for t in (0,45,90):
                for f in (10,13.56,18):
                    for r in (2,6,20):
                        for bit in (0,1):
                            s=solve(Params(d,t,f,r),bit);self.assertAlmostEqual(s.Psource,s.P1+s.P2+s.PL,places=13);self.assertGreaterEqual(s.PL,0)
    def test_resonance(self):
        p=DEFAULT;s=solve(p);self.assertGreater(s.PL,solve(Params(f0=10)).PL);self.assertGreater(s.PL,solve(Params(f0=18)).PL)
        self.assertAlmostEqual(abs(s.I2),W*p.M*I1RMS/(R2+p.load),places=13)
    def test_phasors(self):
        p=Params(f0=15);s=solve(p);z2=R2+p.load+1j*(W*L2-1/(W*p.c2));self.assertAlmostEqual(abs(z2*s.I2+1j*W*p.M*s.I1),0,places=13)
        T=np.arange(4096)/4096;self.assertAlmostEqual(np.mean(wave(s.UL,T)*wave(s.I2,T)),s.PL,places=13);self.assertAlmostEqual(np.mean(wave(s.U1,T)*wave(s.I1,T)),s.Psource,places=13)
    def test_bits(self):
        p=Params(mode=MODES[1]);vals,read,contrast=sample_bits(p,6);self.assertEqual(read,p.sequence);self.assertGreater(contrast,0);self.assertEqual(sample_bits(Params(angle=90,mode=MODES[1]),6)[1],"–"*6)
    def test_clock(self):
        c=Clock();p=Params(mode=MODES[1]);c.advance(1,p,1);self.assertEqual(c.cycles,0);c.running=True;c.advance(4,p,1);self.assertEqual(c.local(p),(1,2.));self.assertEqual(c.completed(p),1);c.advance(100,p,2);self.assertEqual(c.local(p),(5,4.));self.assertEqual(c.completed(p),6)
def main():
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));raise SystemExit(0 if r.wasSuccessful() else 1)
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
