#!/usr/bin/env python3
"""EW01 – Exkurs Halbleiter und pn-Übergang (Silizium)."""
from __future__ import annotations
import math,sys,time,unittest
from dataclasses import dataclass
import numpy as np
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle,Circle,FancyArrowPatch,Polygon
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


BG="#f5f7fa"; WHITE="#ffffff"; INK="#253946"; BLUE="#1759a7"; RED="#b6383d"; GREEN="#16805d"; ORANGE="#b87520"; MUTED="#536477"; GRID="#dce4ec"
Q=1.602176634e-19; KB=1.380649e-23; KBEV=KB/Q; EPS=11.7*8.8541878128e-12; EG=1.12; NI300=1.0e10
MODES=("Eigenleitung","n-Dotierung","p-Dotierung","pn-Übergang")
LIMITS={"temp":(250.,350.,1.),"doping":(.1,10.,.1),"voltage":(-1.,.25,.025),"tempo":(.25,2.,.05)}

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
    temp:float=300.
    doping:float=1.
    voltage:float=0.
    mode:str=MODES[0]
    def __post_init__(self):
        for k in ("temp","doping","voltage"):
            lo,hi,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Ungültiger Parameterbereich")
        if self.mode not in MODES:raise ValueError("Ungültige Darstellung")
    @property
    def N(self):return self.doping*1e15
    @property
    def vt(self):return KBEV*self.temp
    @property
    def ni(self):return NI300*(self.temp/300)**1.5*math.exp(-EG/(2*KBEV)*(1/self.temp-1/300))
    @property
    def major(self):return .5*(self.N+math.hypot(self.N,2*self.ni))
    @property
    def minor(self):return self.ni**2/self.major
    @property
    def vbi(self):return 2*self.vt*math.log(self.N/self.ni)
    @property
    def barrier(self):return self.vbi-self.voltage
    @property
    def width(self):return math.sqrt(4*EPS*self.barrier/(Q*self.N*1e6))
    @property
    def reverse_width(self):return math.sqrt(4*EPS*(self.vbi+1)/(Q*self.N*1e6))
    @property
    def peak_field(self):return Q*self.N*1e6*self.width/(2*EPS)
    @property
    def bias(self):return "Durchlassrichtung" if self.voltage>0 else "Sperrrichtung" if self.voltage<0 else "Gleichgewicht"
    def carriers(self):
        if self.mode==MODES[0]:return self.ni,self.ni
        if self.mode==MODES[1]:return self.major,self.minor
        if self.mode==MODES[2]:return self.minor,self.major
        return self.major,self.minor
    def profiles(self,x):
        x=np.asarray(x);half=self.width/2;rho=np.where((x>=-half)&(x<0),Q*self.N*1e6,np.where((x>=0)&(x<=half),-Q*self.N*1e6,0.))
        field=Q*self.N*1e6/EPS*np.maximum(0.,half-abs(x))
        return rho,field
DEFAULT=Params()

def number_counts(p):
    """Symbol counts: intentionally logarithmic schematic sampling, never exact density."""
    base=int(np.clip(round(2+1.6*math.log10(p.ni/1e8)),2,9))
    major=int(np.clip(round(8+3*math.log10(p.doping)),5,11))
    if p.mode==MODES[0]:return base,base
    if p.mode==MODES[1]:return major,max(1,base//3)
    if p.mode==MODES[2]:return max(1,base//3),major
    return major,max(1,base//3)

def schematic_sites():
    return [(x,y) for y in (1.25,2.1,2.95,3.8) for x in np.linspace(.65,9.35,12)]
def particle_positions(count,area,phase,offset=0):
    """Schematic mobile symbols jitter in their region, not physical trajectories."""
    xmin,xmax,ymin,ymax=area
    pts=[]
    for j in range(count):
        x=xmin+(xmax-xmin)*(((j*0.61803398875+.19+offset)%1)*.84+.08)
        y=ymin+(ymax-ymin)*(((j*.38196601125+.41+offset)%1)*.84+.08)
        x+=min(.13,(xmax-xmin)*.06)*math.sin(phase*1.7+j*2.9+offset)
        y+=min(.13,(ymax-ymin)*.08)*math.cos(phase*1.2+j*1.7+offset)
        pts.append((min(xmax,max(xmin,x)),min(ymax,max(ymin,y))))
    return pts

class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);self.p=DEFAULT;self.tempo=1.;self.phase=0.;self.running=False;self.last=time.monotonic();self.sync=False;self.job=None
        self.mode=tk.StringVar(value=self.p.mode);self.status=tk.StringVar(value="Eigenleitung: thermische Elektron-Loch-Paare.");self.run_text=tk.StringVar(value="Animation starten");self.read=tk.StringVar();self.hint=tk.StringVar()
        self.vars={};self.scales={};self.entries={}
        root.title("01 – Exkurs: Halbleiter und pn-Übergang | Physik Kursstufe JG1/JG2");sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1330,sw-32)}x{min(722,sh-40)}+10+10");root.minsize(min(1000,sw-25),min(645,sh-40));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        st=ttk.Style(root);st.theme_use("clam");st.configure(".",font=(UI_FONT,10),foreground=INK);st.configure("TFrame",background=BG);st.configure("Card.TFrame",background=WHITE);st.configure("Card.TLabel",background=WHITE,foreground=INK);st.configure("TLabelframe",background=WHITE,foreground=INK);st.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground="#203248",background=WHITE);st.configure("TButton",background="#eef5fa",padding=3);st.configure("Primary.TButton",background=BLUE,foreground=WHITE);st.map("Primary.TButton",background=[("active","#124a8b")])
        head=tk.Frame(root,bg=BG,padx=12,pady=8);head.grid(row=0,column=0,sticky="ew")
        tk.Label(head,text="01 – Exkurs: Halbleiter und pn-Übergang",font=(UI_FONT,19,"bold"),bg=BG,fg="#203248",anchor="w").pack(fill="x")
        tk.Label(head,text="Kursstufe JG1/JG2 · Silizium, Ladungsträger, Diode",font=(UI_FONT,10),bg=BG,fg=MUTED,anchor="w").pack(fill="x")
        body=ttk.Frame(root,padding=(7,5));body.grid(row=1,column=0,sticky="nsew");body.rowconfigure(0,weight=1);body.columnconfigure(0,weight=0,minsize=340);body.columnconfigure(1,weight=1,minsize=540)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsew",padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        ctl=ttk.LabelFrame(left,text="Versuchseinstellungen",padding=6);ctl.grid(row=0,column=0,sticky="ew");ctl.columnconfigure(1,weight=1)
        ttk.Label(ctl,text="Darstellung",style="Card.TLabel").grid(row=0,column=0,sticky="w")
        self.mode_box=ttk.Combobox(ctl,textvariable=self.mode,values=MODES,state="readonly",width=18);self.mode_box.grid(row=0,column=1,columnspan=2,sticky="ew",pady=2);self.mode_box.bind("<<ComboboxSelected>>",self.selection)
        for i,k in enumerate(("temp","doping","voltage","tempo"),1):
            lo,hi,_=LIMITS[k];v=self.tempo if k=="tempo" else getattr(self.p,k)
            MathLabel(ctl,text={"temp":r"$T$ / K","doping":r"$N$ / 10$^{15}$ cm$^{-3}$","voltage":r"$U_{\mathrm{pn}}$ / V","tempo":"Tempo ×"}[k],style="Card.TLabel",size=10).grid(row=i,column=0,sticky="w")
            self.vars[k]=tk.StringVar(value=fmt(v));self.scales[k]=ttk.Scale(ctl,from_=math.log10(lo) if k=="doping" else lo,to=math.log10(hi) if k=="doping" else hi,value=math.log10(v) if k=="doping" else v,command=lambda val,k=k:self.slider(k,val));self.scales[k].grid(row=i,column=1,sticky="ew",padx=4)
            self.entries[k]=ttk.Entry(ctl,textvariable=self.vars[k],justify="right",width=7);self.entries[k].grid(row=i,column=2,pady=2);self.entries[k].bind("<Return>",lambda ev,k=k:self.entry(k));self.entries[k].bind("<FocusOut>",lambda ev,k=k:self.entry(k))
        presets=ttk.Frame(ctl,style="Card.TFrame");presets.grid(row=5,column=0,columnspan=3,sticky="ew");self.preset_buttons=[]
        for i,(v,s) in enumerate(((-1.,"Sperren"),(0.,"0 V"),(.25,"Leiten"))):
            presets.columnconfigure(i,weight=1);b=ttk.Button(presets,text=s,command=lambda v=v:self.set_parameter("voltage",v));b.grid(row=0,column=i,sticky="ew",padx=1,pady=2);self.preset_buttons.append(b)
        row=ttk.Frame(ctl,style="Card.TFrame");row.grid(row=6,column=0,columnspan=3,sticky="ew");row.columnconfigure(0,weight=1);row.columnconfigure(1,weight=1)
        self.btn_run=ttk.Button(row,textvariable=self.run_text,command=self.toggle,style="Primary.TButton");self.btn_run.grid(row=0,column=0,sticky="ew",padx=1);self.btn_reset=ttk.Button(row,text="Startwerte",command=self.reset);self.btn_reset.grid(row=0,column=1,sticky="ew",padx=1)
        box=ttk.LabelFrame(left,text="Modellwerte",padding=5);box.grid(row=1,column=0,sticky="ew",pady=(5,0))
        self.read_label=MathLabel(box,textvariable=self.read,style="Card.TLabel",size=10,color=GREEN);self.read_label.pack(anchor="w")
        hintbox=ttk.LabelFrame(left,text="Interpretation",padding=5);hintbox.grid(row=2,column=0,sticky="nsew",pady=(5,0))
        self.hint_label=ttk.Label(hintbox,textvariable=self.hint,style="Card.TLabel",justify="left",wraplength=318);self.hint_label.pack(anchor="w",fill="x")
        panel=ttk.LabelFrame(body,text="Teilchenbild und Modell",padding=3);panel.grid(row=0,column=1,sticky="nsew");panel.columnconfigure(0,weight=1);panel.rowconfigure(0,weight=1)
        self.fig=Figure(figsize=(5.5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,height_ratios=(1.2,1.0));self.top=self.fig.add_subplot(gs[0,:]);self.lo=self.fig.add_subplot(gs[1,0]);self.ro=self.fig.add_subplot(gs[1,1]);self.fig.subplots_adjust(left=.15,right=.94,top=.94,bottom=.145,hspace=.50,wspace=.62)
        self.canvas=FigureCanvasTkAgg(self.fig,master=panel);self.canvas.get_tk_widget().configure(width=400,height=300);self.canvas.get_tk_widget().grid(row=0,column=0,sticky="nsew")
        ttk.Label(root,textvariable=self.status,background="#e6eef4",foreground=MUTED,padding=(8,4)).grid(row=2,column=0,sticky="ew")
        root.protocol("WM_DELETE_WINDOW",self.close);self.controls();self.draw();self.schedule()
    def controls(self):
        for k,on in (("doping",self.p.mode!=MODES[0]),("voltage",self.p.mode==MODES[3])):
            self.scales[k].configure(state="normal" if on else "disabled");self.entries[k].configure(state="normal" if on else "disabled")
        for b in self.preset_buttons:b.configure(state="normal" if self.p.mode==MODES[3] else "disabled")
    def selection(self,_=None):
        self.p=Params(self.p.temp,self.p.doping,self.p.voltage,self.mode.get());self.phase=0.;self.controls();self.draw()
    def slider(self,k,val):
        if not self.sync:self.set_parameter(k,10**float(val) if k=="doping" else float(val))
    def entry(self,k):
        if self.sync:return
        try:self.set_parameter(k,parse(self.vars[k].get()))
        except ValueError:
            self.sync=True;self.vars[k].set(fmt(self.tempo if k=="tempo" else getattr(self.p,k)));self.sync=False;self.status.set("Ungültige Eingabe: Bitte einen Wert im Reglerbereich wählen.")
    def set_parameter(self,k,value):
        lo,hi,step=LIMITS[k]
        if not lo-1e-10<=value<=hi+1e-10:raise ValueError()
        v=round(round(min(hi,max(lo,value))/step)*step,6);self.sync=True
        self.vars[k].set(fmt(v));self.scales[k].set(math.log10(v) if k=="doping" else v);self.sync=False
        if k=="tempo":self.tempo=v;return
        d={a:getattr(self.p,a) for a in ("temp","doping","voltage","mode")};d[k]=v;self.p=Params(**d);self.draw()
    def toggle(self):
        self.running=not self.running;self.run_text.set("Animation pausieren" if self.running else "Animation starten");self.last=time.monotonic();self.draw()
    def reset(self):
        self.running=False;self.phase=0.;self.p=DEFAULT;self.tempo=1.;self.mode.set(DEFAULT.mode);self.run_text.set("Animation starten");self.sync=True
        for k in self.vars:
            v=self.tempo if k=="tempo" else getattr(self.p,k);self.vars[k].set(fmt(v));self.scales[k].set(math.log10(v) if k=="doping" else v)
        self.sync=False;self.controls();self.draw()
    def schedule(self):
        def tick():
            now=time.monotonic();dt=min(.2,max(0.,now-self.last));self.last=now
            if self.running:self.phase+=2*dt*self.tempo;self.draw()
            self.job=self.root.after(85,tick)
        self.job=self.root.after(85,tick)
    def draw(self):
        p=self.p;ax=self.top;b=self.lo;d=self.ro
        for a in (ax,b,d):
            a.clear();a.tick_params(labelsize=9,colors=MUTED,pad=2)
            for s in ("top","right"):a.spines[s].set_visible(False)
            for s in ("left","bottom"):a.spines[s].set_color("#a7b6c3")
            a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt(y,2)))
        ax.set_xlim(0,10);ax.set_ylim(-.35,5.25);ax.axis("off")
        def txt(x,y,s,c=INK,size=10,ha="center",**kw):ax.text(x,y,s,color=c,fontsize=size,ha=ha,va="center",**kw)
        def arr(x,y,X,Y,c=INK,width=1.7):ax.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle="-|>",mutation_scale=12,color=c,lw=width,zorder=6))
        def atom(x,y):ax.add_patch(Circle((x,y),.075,fc="#e8eef3",ec="#aab9c4",lw=.8,zorder=2))
        def ion(x,y,sgn,exposed=True):
            c=RED if sgn=="+" else BLUE; c=c if exposed else "#8a9aaa";ax.add_patch(Polygon([(x,y+.19),(x+.15,y),(x,y-.19),(x-.15,y)],closed=True,fc=WHITE,ec=c,lw=1.4,zorder=4));txt(x,y,sgn,c,10,zorder=5)
        def mobile(x,y,sgn):
            c=BLUE if sgn=="−" else RED;ax.add_patch(Circle((x,y),.135,fc=c if sgn=="−" else WHITE,ec=c,lw=1.3,zorder=5));txt(x,y,sgn,WHITE if sgn=="−" else c,9,zorder=6)
        sites=schematic_sites()
        if p.mode!=MODES[3]:
            # Crystal-lattice sketch. The geometry is fixed; only carriers move schematically.
            for x,y in sites:
                if x<9:ax.plot([x,x+.790909],[y,y],color=GRID,lw=1,zorder=1)
                if y<3.79:ax.plot([x,x],[y,y+.85],color=GRID,lw=1,zorder=1)
                atom(x,y)
            n,h=number_counts(p)
            if p.mode!=MODES[0]:
                sgn="+" if p.mode==MODES[1] else "−"
                for j in (2,7,14,20,28,33,39,45,5,25,11,37)[:abs(n-h)]:
                    ion(*sites[j],sgn)
            for x,y in particle_positions(n,(.55,9.45,1.1,4.0),self.phase,.12):mobile(x,y,"−")
            for x,y in particle_positions(h,(.55,9.45,1.1,4.0),self.phase,.53):mobile(x,y,"+")
            titles={MODES[0]:"Eigenleitung: thermisch erzeugte Elektron-Loch-Paare",MODES[1]:"n-Dotierung: Donatoren liefern zusätzliche Elektronen",MODES[2]:"p-Dotierung: Akzeptoren ermöglichen zusätzliche Löcher"}
            txt(5,4.75,{MODES[0]:"Eigenleitung: Elektron-Loch-Paare",MODES[1]:"n-Dotierung: Donatoren und Elektronen",MODES[2]:"p-Dotierung: Akzeptoren und Löcher"}[p.mode],INK,12)
            mobile(.42,.55,"−");txt(.62,.55,"Elektron",BLUE,9,ha="left");mobile(2.5,.55,"+");txt(2.7,.55,"Loch",RED,9,ha="left")
            if p.mode!=MODES[0]:ion(4.2,.55,"+" if p.mode==MODES[1] else "−");txt(4.42,.55,"ortsfestes Ion",MUTED,9,ha="left")
            txt(9.7,.15,"Anzahl/Bewegung schematisch",MUTED,9,ha="right")
            # Bands: explicit thermal excitation and donor/acceptor level.
            b.set(xlim=(0,1),ylim=(-.24,1.39),ylabel=r"$E$ / eV");b.set_xticks([]);b.set_yticks([0,EG]);b.grid(axis="y",color=GRID,lw=.7)
            b.add_patch(Rectangle((.12,-.20),.76,.20,fc="#f4dce0",ec=RED,alpha=.85));b.add_patch(Rectangle((.12,EG),.76,.20,fc="#dce9f8",ec=BLUE,alpha=.9))
            b.text(.5,EG+.1,"Leitungsband",ha="center",fontsize=9,color=BLUE);b.text(.5,-.1,"Valenzband",ha="center",fontsize=9,color=RED)
            b.annotate("",xy=(.35,EG+.015),xytext=(.35,.025),arrowprops={"arrowstyle":"->","color":ORANGE,"lw":1.8});b.text(.42,.52,r"$E_\mathrm{g}$",color=ORANGE,fontsize=10)
            if p.mode==MODES[1]:
                b.axhline(EG-.045,xmin=.1,xmax=.85,color=GREEN,ls="--");b.text(.53,.87,"Donatorniveau",color=GREEN,ha="center",fontsize=8)
            elif p.mode==MODES[2]:
                b.axhline(.045,xmin=.1,xmax=.85,color=GREEN,ls="--");b.text(.55,.20,"Akzeptorniveau",color=GREEN,ha="center",fontsize=8)
            b.set_title("Bändermodell · Silizium",loc="left",fontsize=10)
            n,h=p.carriers()
            vals=[math.log10(n),math.log10(h)];bottom=min(0,math.floor(min(vals))-1)
            d.bar([0,1],np.asarray(vals)-bottom,bottom=bottom,color=[BLUE,RED],width=.48)
            # Use explicit base-10 exponents rather than a misleading linear bar axis.
            d.set_ylim(bottom,max(17,math.ceil(max(vals))+1));d.set_xticks([0,1],[r"Elektronen $n$",r"Löcher $p$"],fontsize=9)
            d.set_ylabel(r"$\log_{10}(n,p\, /\, \mathrm{cm}^{-3})$")
            d.yaxis.set_major_locator(MaxNLocator(integer=True,nbins=5));d.grid(axis="y",color=GRID,lw=.7);d.set_axisbelow(True);d.set_title("Ladungsträgerdichten",loc="left",fontsize=10)
            self.read.set(r"$n_i$ = "+sci(p.ni)+" cm$^{-3}$\n"+r"$n$ = "+sci(n)+" cm$^{-3}$\n"+r"$p$ = "+sci(h)+" cm$^{-3}$\n"+r"$E_\mathrm{g}$ = 1,12 eV")
            self.hint.set({MODES[0]:"Wärme erzeugt Elektronen und Löcher paarweise. Bei endlicher Temperatur sind beide vorhanden. Die Symbolbewegung ist qualitativ.",MODES[1]:"Donatoren (z. B. As) geben ein Elektron ab. Zurück bleibt ein ortsfestes positives Ion. Elektronen sind die Mehrheitsträger.",MODES[2]:"Akzeptoren (z. B. Ga) nehmen ein Elektron auf. Zurück bleibt ein ortsfestes negatives Ion. Löcher sind die Mehrheitsträger."}[p.mode])
            self.status.set(titles[p.mode]+(" · Animation läuft." if self.running else "."))
        else:
            ratio=p.width/p.reverse_width;half=2.1*ratio;left=5-half;right=5+half
            ax.add_patch(Rectangle((.25,1.0),4.75,3.1,fc="#eaf3ff",ec="#abc7e4",lw=1));ax.add_patch(Rectangle((5,1.0),4.75,3.1,fc="#fcebed",ec="#dfb6bb",lw=1));ax.add_patch(Rectangle((left,1.0),2*half,3.1,fc="#fff3d4",ec=ORANGE,alpha=.78,lw=1.5));ax.axvline(5,ymin=.19,ymax=.78,color=MUTED,ls=":",lw=1)
            txt(2.4,4.65,"n-dotiert",BLUE,12);txt(7.6,4.65,"p-dotiert",RED,12)
            txt(5,4.32,"Raumladungszone",ORANGE,10)
            # All ion coordinates remain fixed. Highlight uncompensated ions within depletion.
            for x,y in sites:atom(x,y)
            n,h=number_counts(p);left_ions=[sites[j] for j in (5,16,2,36,25,13,39,3,28,17,1,40)[:n-h]]
            for x,y in left_ions:
                ion(x,y,"+",left<=x<=right);ion(10-x,y,"−",left<=10-x<=right)
            n_neutral=sum(x<left for x,y in left_ions)+h
            ln=(.40,max(.43,left-.10),1.1,4.0);rn=(min(9.56,right+.10),9.60,1.1,4.0)
            for x,y in particle_positions(n_neutral,ln,self.phase,.12):mobile(x,y,"−")
            for x,y in particle_positions(h,ln,self.phase,.54):mobile(x,y,"+")
            for x,y in particle_positions(n_neutral,rn,self.phase,.51):mobile(x,y,"+")
            for x,y in particle_positions(h,rn,self.phase,.15):mobile(x,y,"−")
            # Built-in electric field points n -> p, at every applied voltage in this approximation.
            arr(left,3.98,right,3.98,GREEN,2);txt(5,3.64,r"$\vec E_\mathrm{RLZ}$",GREEN,10)
            if p.voltage==0:
                arr(3.35,.60,6.65,.60,BLUE);txt(5,.80,"Elektronen: Diffusion",BLUE,9)
                arr(6.65,.14,3.35,.14,GREEN);txt(5,-.05,"Elektronen: Drift",GREEN,9)
                txt(.35,.52,r"$U_\mathrm{pn}=0$ V",INK,10,ha="left");txt(9.7,.52,r"$I=0$ A",INK,10,ha="right")
            elif p.voltage>0:
                arr(3.1,.60,6.9,.60,BLUE);txt(5,.80,"Elektronen (mehrheitlich)",BLUE,9)
                arr(6.9,.14,3.1,.14,RED);txt(5,-.05,"technische Stromrichtung",RED,9)
                txt(.35,.48,"−",BLUE,16,ha="left");txt(9.7,.48,"+",RED,16,ha="right")
            else:
                arr(6.9,.60,3.1,.60,BLUE);txt(5,.80,"Elektronen (Minderheit)",BLUE,9)
                arr(3.1,.14,6.9,.14,RED);txt(5,-.05,"technische Stromrichtung",RED,9)
                txt(.35,.48,"+",RED,16,ha="left");txt(9.7,.48,"−",BLUE,16,ha="right")
            lim=p.reverse_width*1e6*.64;x=np.sort(np.r_[np.linspace(-lim,lim,401),-p.width*.5e6,0.,p.width*.5e6])
            rho,E=p.profiles(x*1e-6);rho0=Q*p.N*1e6
            b.plot(x,rho,color=BLUE,lw=1.9,drawstyle="steps-post");b.fill_between(x,0,rho,where=rho>0,color="#dce9f8",step="post");b.fill_between(x,0,rho,where=rho<0,color="#f7dce0",step="post");b.set_ylim(-1.25*rho0,1.25*rho0);b.set_ylabel(r"$\rho$ / C/m$^3$");b.set_title("Raumladungsdichte",loc="left",fontsize=10)
            d.plot(x,E/1e6,color=GREEN,lw=2);d.fill_between(x,0,E/1e6,color="#d4eee5");emax=Q*p.N*1e6*p.reverse_width/(2*EPS)/1e6;d.set_ylim(0,emax*1.22);d.set_ylabel(r"$E_x$ / MV/m");d.set_title("Elektrisches Feld",loc="left",fontsize=10)
            for a in (b,d):a.set_xlim(-lim,lim);a.set_xlabel(r"$x$ / µm");a.grid(color=GRID,lw=.7);a.axvline(0,color=MUTED,ls=":",lw=.8);a.xaxis.set_major_locator(MaxNLocator(nbins=5));a.yaxis.set_major_locator(MaxNLocator(nbins=4))
            self.read.set(r"$U_\mathrm{bi}$ = "+fmt(p.vbi)+" V\n"+r"$U_\mathrm{RLZ}$ = "+fmt(p.barrier)+" V\n"+r"$w$ = "+fmt(p.width*1e6)+" µm\n"+r"$E_\mathrm{max}$ = "+fmt(p.peak_field/1e6)+" MV/m")
            self.hint.set("Gleichgewicht: Diffusion und Drift gleichen sich aus (Löcher umgekehrt). In der Raumladungszone werden mobile Träger vernachlässigt." if p.voltage==0 else "Durchlass: kleinere Barriere. Mehrheitsträger werden injiziert; Löcher und technischer Strom von p nach n." if p.voltage>0 else "Sperren: breitere Raumladungszone. Minderheitsträger bewirken kleinen Sperrstrom; nicht exakt null.")
            self.status.set(p.bias+(" · Animation läuft." if self.running else "."))
        self.canvas.draw_idle()
    def close(self):
        if self.job is not None:self.root.after_cancel(self.job)
        self.root.destroy()

class Tests(unittest.TestCase):
    def test_intrinsic(self):
        self.assertAlmostEqual(DEFAULT.ni,1e10);self.assertLess(Params(250).ni,DEFAULT.ni);self.assertGreater(Params(350).ni,DEFAULT.ni);self.assertGreater(Params(250).ni,0)
    def test_neutrality_mass_action(self):
        for T in (250,300,350):
            for N in (.1,1,10):
                p=Params(T,N)
                self.assertAlmostEqual((p.major-p.minor)/p.N,1,places=13);self.assertAlmostEqual(p.major*p.minor/p.ni**2,1,places=13)
                n,h=Params(T,N,mode=MODES[1]).carriers();self.assertGreater(n,h);n,h=Params(T,N,mode=MODES[2]).carriers();self.assertGreater(h,n)
    def test_width_bias(self):
        for T in (250,300,350):
            for N in (.1,1,10):
                ps=[Params(T,N,U,MODES[3]) for U in (-1,0,.25)]
                self.assertGreater(ps[0].width,ps[1].width);self.assertGreater(ps[1].width,ps[2].width);self.assertGreater(ps[2].barrier,0)
    def test_field_and_charge(self):
        for p in (Params(250,.1,-1,MODES[3]),Params(350,10,.25,MODES[3]),Params(300,1,0,MODES[3])):
            x=np.linspace(-p.width,p.width,40001);rho,E=p.profiles(x)
            self.assertGreater(rho[15000],0);self.assertLess(rho[25000],0);self.assertTrue(np.all(E>=0))
            self.assertAlmostEqual(E.max()/p.peak_field,1,places=12);self.assertAlmostEqual(np.trapezoid(E,x)/p.barrier if hasattr(np,"trapezoid") else np.trapz(E,x)/p.barrier,1,places=8)
    def test_ions_static(self):
        self.assertEqual(schematic_sites(),schematic_sites());p=Params(mode=MODES[1]);n,h=number_counts(p);self.assertGreater(n,h);self.assertEqual(len(particle_positions(n,(0,1,0,1),0)),n)
        self.assertNotEqual(particle_positions(n,(0,1,0,1),0),particle_positions(n,(0,1,0,1),1))
    def test_validation(self):
        for a in ((0,1,0),(300,0,0),(300,1,1),(math.nan,1,0)):
            with self.assertRaises(ValueError):Params(*a)
        self.assertEqual(parse("0,25"),.25);self.assertIn("10^",sci(1e14))
def main():
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));raise SystemExit(0 if r.wasSuccessful() else 1)
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
