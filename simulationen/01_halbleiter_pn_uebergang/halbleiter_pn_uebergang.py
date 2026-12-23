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
from functools import lru_cache as _lru_cache, cached_property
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
MODES=("Eigenleitung","n-Dotierung","p-Dotierung","pn-Übergang","Einweggleichrichter")
LIMITS={"temp":(250.,350.,1.),"doping":(.1,10.,.1),"voltage":(-5.,5.,.025),"resistance":(100.,10000.,10.),"amplitude":(0.,5.,.1),"progress":(0.,200.,.5),"tempo":(.25,2.,.05)}
IDEALITY=1.5
IS300=1e-10
DEPLETION_FORWARD_LIMIT=.25
def diode_current(Ud,vt,Is):
    """Shockley current, positive from p anode to n cathode."""
    return Is*np.expm1(np.asarray(Ud,dtype=float)/(IDEALITY*vt))
def diode_operating(Uq,R,vt,Is):
    """Monotone load-line intersection; scalar or NumPy-array supply."""
    u=np.asarray(Uq,dtype=float);lo=np.minimum(u,0.);hi=np.maximum(u,0.)
    for _ in range(60):
        m=(lo+hi)/2
        residual=m+R*diode_current(m,vt,Is)-u
        lo=np.where(residual<0,m,lo);hi=np.where(residual<0,hi,m)
    ud=(lo+hi)/2
    i=diode_current(ud,vt,Is)
    if np.ndim(u)==0:return float(ud),float(i)
    return ud,i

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
    mode:str=MODES[3]
    resistance:float=1000.
    amplitude:float=3.
    def __post_init__(self):
        for k in ("temp","doping","voltage","resistance","amplitude"):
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
    def Is(self):return IS300*(self.ni/NI300)**2/self.doping
    @cached_property
    def operating(self):return diode_operating(self.voltage,self.resistance,self.vt,self.Is)
    @property
    def diode_voltage(self):return self.operating[0]
    @property
    def current(self):return self.operating[1]
    @property
    def depletion_valid(self):return self.diode_voltage<=DEPLETION_FORWARD_LIMIT and self.vbi>self.diode_voltage
    @property
    def barrier(self):return self.vbi-self.diode_voltage if self.depletion_valid else math.nan
    @property
    def width(self):return math.sqrt(4*EPS*self.barrier/(Q*self.N*1e6)) if self.depletion_valid else math.nan
    @property
    def reverse_width(self):return math.sqrt(4*EPS*(self.vbi+5)/(Q*self.N*1e6))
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
        if not self.depletion_valid:raise ValueError("Raumladungsnäherung hier nicht quantitativ")
        x=np.asarray(x);half=self.width/2;rho=np.where((x>=-half)&(x<0),Q*self.N*1e6,np.where((x>=0)&(x<=half),-Q*self.N*1e6,0.))
        field=Q*self.N*1e6/EPS*np.maximum(0.,half-abs(x))
        return rho,field
    def potential_energy(self,x):
        """Electron potential-energy increase in eV relative to n region."""
        if not self.depletion_valid:raise ValueError("Raumladungsnäherung hier nicht quantitativ")
        x=np.asarray(x);h=self.width/2;k=Q*self.N*1e6/(2*EPS)
        return np.where(x<=-h,0.,np.where(x<0,k*(x+h)**2,np.where(x<h,self.barrier-k*(h-x)**2,self.barrier)))
    def rectifier(self,cycles):
        sn=np.sin(2*np.pi*np.asarray(cycles,dtype=float))
        uq=self.amplitude*np.where(np.abs(sn)<1e-14,0.,sn)
        ud,i=diode_operating(uq,self.resistance,self.vt,self.Is)
        return uq,ud,i,self.resistance*i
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
        self.root=root;setup_math_typography(root);self.p=DEFAULT;self.tempo=1.;self.phase=0.;self.progress=0.;self.running=False;self.last=time.monotonic();self.sync=False;self.job=None
        self.mode=tk.StringVar(value=self.p.mode);self.status=tk.StringVar(value="pn-Übergang: Diode mit Serienwiderstand.");self.run_text=tk.StringVar(value="Start");self.read=tk.StringVar();self.hint=tk.StringVar()
        self.vars={};self.scales={};self.entries={};self.parameter_widgets={};self.profile_view=tk.BooleanVar(value=False)
        root.title("01 – Exkurs: Halbleiter und pn-Übergang | Physik Kursstufe JG1/JG2");sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1330,sw-32)}x{min(722,sh-40)}+10+10");root.minsize(min(1000,sw-25),min(645,sh-40));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        st=ttk.Style(root);st.theme_use("clam");st.configure(".",font=(UI_FONT,10),foreground=INK);st.configure("TFrame",background=BG);st.configure("Card.TFrame",background=WHITE);st.configure("Card.TLabel",background=WHITE,foreground=INK);st.configure("TLabelframe",background=WHITE,foreground=INK);st.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground="#203248",background=WHITE);st.configure("TButton",background="#eef5fa",padding=3);st.configure("Primary.TButton",background=BLUE,foreground=WHITE);st.map("Primary.TButton",background=[("active","#124a8b")])
        head=tk.Frame(root,bg=BG,padx=12,pady=8);head.grid(row=0,column=0,sticky="ew")
        tk.Label(head,text="01 – Exkurs: Halbleiter und pn-Übergang",font=(UI_FONT,19,"bold"),bg=BG,fg="#203248",anchor="w").pack(fill="x")
        tk.Label(head,text="Kursstufe JG1/JG2 · Silizium, Ladungsträger, Diode",font=(UI_FONT,10),bg=BG,fg=MUTED,anchor="w").pack(fill="x")
        body=ttk.Frame(root,padding=(7,5));body.grid(row=1,column=0,sticky="nsew");body.rowconfigure(0,weight=1);body.columnconfigure(0,weight=0,minsize=315);body.columnconfigure(1,weight=1,minsize=540)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsew",padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        ctl=ttk.LabelFrame(left,text="Versuchseinstellungen",padding=6);ctl.grid(row=0,column=0,sticky="ew");ctl.columnconfigure(1,weight=1)
        ttk.Label(ctl,text="Darstellung",style="Card.TLabel").grid(row=0,column=0,sticky="w")
        self.mode_box=ttk.Combobox(ctl,textvariable=self.mode,values=MODES,state="readonly",width=18);self.mode_box.grid(row=0,column=1,columnspan=2,sticky="ew",pady=2);self.mode_box.bind("<<ComboboxSelected>>",self.selection)
        labels={"temp":r"$T$ / K","doping":r"$N$ / 10$^{15}$ cm$^{-3}$",
                "voltage":r"$U_\mathrm{q}$ / V","resistance":r"$R$ / Ω",
                "amplitude":r"$\hat U_\mathrm{q}$ / V","progress":"Zeit / %","tempo":"Tempo ×"}
        self.param_keys=("temp","doping","voltage","resistance","amplitude","progress","tempo")
        for i,k in enumerate(self.param_keys,1):
            lo,hi,_=LIMITS[k];v=self.tempo if k=="tempo" else self.progress if k=="progress" else getattr(self.p,k)
            lab=MathLabel(ctl,text=labels[k],style="Card.TLabel",size=10);lab.grid(row=i,column=0,sticky="w")
            self.vars[k]=tk.StringVar(value=fmt(v));log=k in ("doping","resistance")
            self.scales[k]=ttk.Scale(ctl,from_=math.log10(lo) if log else lo,to=math.log10(hi) if log else hi,value=math.log10(v) if log else v,command=lambda val,k=k:self.slider(k,val));self.scales[k].grid(row=i,column=1,sticky="ew",padx=4)
            self.entries[k]=ttk.Entry(ctl,textvariable=self.vars[k],justify="right",width=7);self.entries[k].grid(row=i,column=2,pady=2);self.entries[k].bind("<Return>",lambda ev,k=k:self.entry(k));self.entries[k].bind("<FocusOut>",lambda ev,k=k:self.entry(k))
            self.parameter_widgets[k]=(lab,self.scales[k],self.entries[k])
        self.presets=ttk.Frame(ctl,style="Card.TFrame");self.presets.grid(row=8,column=0,columnspan=3,sticky="ew");self.preset_buttons=[]
        for i,(v,s) in enumerate(((-3.,"Sperren"),(0.,"0 V"),(3.,"Leiten"))):
            self.presets.columnconfigure(i,weight=1);b=ttk.Button(self.presets,text=s,command=lambda v=v:self.set_parameter("voltage",v));b.grid(row=0,column=i,sticky="ew",padx=1,pady=2);self.preset_buttons.append(b)
        self.profile_box=ttk.Checkbutton(ctl,text="Raumladung/Feldprofile",variable=self.profile_view,command=self.draw);self.profile_box.grid(row=9,column=0,columnspan=3,sticky="w")
        row=ttk.Frame(ctl,style="Card.TFrame");row.grid(row=10,column=0,columnspan=3,sticky="ew")
        for i in range(3):row.columnconfigure(i,weight=1)
        self.btn_run=ttk.Button(row,textvariable=self.run_text,command=self.toggle,style="Primary.TButton");self.btn_run.grid(row=0,column=0,sticky="ew",padx=1)
        self.btn_begin=ttk.Button(row,text="Anfang",command=self.rewind);self.btn_begin.grid(row=0,column=1,sticky="ew",padx=1)
        self.btn_reset=ttk.Button(row,text="Startwerte",command=self.reset);self.btn_reset.grid(row=0,column=2,sticky="ew",padx=1)
        box=ttk.LabelFrame(left,text="Modellwerte",padding=5);box.grid(row=1,column=0,sticky="ew",pady=(5,0))
        self.read_label=MathLabel(box,textvariable=self.read,style="Card.TLabel",size=10,color=GREEN);self.read_label.pack(anchor="w")
        hintbox=ttk.LabelFrame(left,text="Interpretation",padding=5);hintbox.grid(row=2,column=0,sticky="nsew",pady=(5,0))
        self.hint_label=ttk.Label(hintbox,textvariable=self.hint,style="Card.TLabel",justify="left",wraplength=315,font=(UI_FONT,9));self.hint_label.pack(anchor="w",fill="x")
        panel=ttk.LabelFrame(body,text="Teilchenbild und Modell",padding=3);panel.grid(row=0,column=1,sticky="nsew");panel.columnconfigure(0,weight=1);panel.rowconfigure(0,weight=1)
        self.fig=Figure(figsize=(5.5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,height_ratios=(1.2,1.0));self.top=self.fig.add_subplot(gs[0,:]);self.lo=self.fig.add_subplot(gs[1,0]);self.ro=self.fig.add_subplot(gs[1,1]);self.fig.subplots_adjust(left=.11,right=.95,top=.94,bottom=.12,hspace=.55,wspace=.36)
        self.canvas=FigureCanvasTkAgg(self.fig,master=panel);self.canvas.get_tk_widget().configure(width=400,height=300);self.canvas.get_tk_widget().grid(row=0,column=0,sticky="nsew");self.canvas.get_tk_widget().bind("<Configure>",lambda e:self.root.after_idle(self.sync_canvas_size),add="+")
        ttk.Label(root,textvariable=self.status,background="#e6eef4",foreground=MUTED,padding=(8,4)).grid(row=2,column=0,sticky="ew")
        root.protocol("WM_DELETE_WINDOW",self.close);self.controls();self.draw();self.schedule()
    def sync_canvas_size(self):
        w=self.canvas.get_tk_widget().winfo_width();h=self.canvas.get_tk_widget().winfo_height()
        if w>30 and h>30 and (abs(self.fig.bbox.width-w)>1 or abs(self.fig.bbox.height-h)>1):
            self.fig.set_size_inches(w/self.fig.dpi,h/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def controls(self):
        pn=self.p.mode==MODES[3];ac=self.p.mode==MODES[4]
        visible={"temp","doping","tempo"}|({"voltage","resistance"} if pn else {"amplitude","resistance","progress"} if ac else set())
        for k,widgets in self.parameter_widgets.items():
            for widget in widgets:widget.grid() if k in visible else widget.grid_remove()
            if k in self.scales:
                state="disabled" if (k=="doping" and self.p.mode==MODES[0]) or k not in visible else "normal"
                self.scales[k].configure(state=state);self.entries[k].configure(state=state)
        if pn:self.presets.grid();self.profile_box.grid()
        else:self.presets.grid_remove();self.profile_box.grid_remove()
        for b in self.preset_buttons:b.configure(state="normal" if pn else "disabled")
    def selection(self,_=None):
        from dataclasses import replace
        self.p=replace(self.p,mode=self.mode.get());self.phase=0.;self.progress=0.;self.running=False;self.run_text.set("Start");self.sync_progress();self.controls();self.draw()
    def slider(self,k,val):
        if not self.sync:self.set_parameter(k,10**float(val) if k in ("doping","resistance") else float(val))
    def entry(self,k):
        if self.sync:return
        try:self.set_parameter(k,parse(self.vars[k].get()))
        except ValueError:
            self.sync=True;self.vars[k].set(fmt(self.tempo if k=="tempo" else self.progress if k=="progress" else getattr(self.p,k)));self.sync=False;self.status.set("Ungültige Eingabe: Bitte einen Wert im Reglerbereich wählen.")
    def set_parameter(self,k,value):
        lo,hi,step=LIMITS[k]
        if not lo-1e-10<=value<=hi+1e-10:raise ValueError()
        v=round(round(min(hi,max(lo,value))/step)*step,6);self.sync=True
        self.vars[k].set(fmt(v));self.scales[k].set(math.log10(v) if k in ("doping","resistance") else v);self.sync=False
        if k=="tempo":self.tempo=v;return
        if k=="progress":
            if abs(self.progress-v)<.051:return
            self.progress=v;self.running=False;self.run_text.set("Start");self.draw();return
        if getattr(self.p,k)==v:return
        from dataclasses import replace
        self.p=replace(self.p,**{k:v});self.draw()
    def sync_progress(self):
        self.sync=True;self.vars["progress"].set(fmt(self.progress,1));self.scales["progress"].set(self.progress);self.sync=False
    def toggle(self):
        if self.p.mode==MODES[4] and self.progress>=200:self.progress=0.;self.sync_progress()
        self.running=not self.running;self.run_text.set("Pause" if self.running else "Start");self.last=time.monotonic();self.draw()
    def rewind(self):
        self.running=False;self.phase=0.;self.progress=0.;self.sync_progress();self.run_text.set("Start");self.draw()
    def reset(self):
        self.running=False;self.phase=0.;self.progress=0.;self.p=DEFAULT;self.tempo=1.;self.mode.set(DEFAULT.mode);self.run_text.set("Start");self.profile_view.set(False);self.sync=True
        for k in self.vars:
            v=self.tempo if k=="tempo" else self.progress if k=="progress" else getattr(self.p,k);self.vars[k].set(fmt(v));self.scales[k].set(math.log10(v) if k in ("doping","resistance") else v)
        self.sync=False;self.controls();self.draw()
    def schedule(self):
        def tick():
            now=time.monotonic();dt=max(0.,now-self.last);self.last=now
            if self.running:
                self.phase+=2*dt*self.tempo
                if self.p.mode==MODES[4]:
                    self.progress=min(200.,self.progress+20*dt*self.tempo);self.sync_progress()
                    if self.progress>=200:self.running=False;self.run_text.set("Start")
                self.draw(immediate=True)
            self.job=self.root.after(85,tick)
        self.job=self.root.after(85,tick)
    def draw(self,immediate=False):
        self.sync_canvas_size()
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
        if p.mode in MODES[:3]:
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
        elif p.mode==MODES[3]:
            self.draw_pn(p,ax,b,d)
        else:
            self.draw_rectifier(p,ax,b,d)
        self.canvas.draw() if immediate else self.canvas.draw_idle()
    def clean_axes(self,a,xlabel,ylabel):
        a.set_axis_on();a.grid(color=GRID,lw=.7);a.set_axisbelow(True)
        a.set_xlabel(xlabel);a.set_ylabel(ylabel);a.xaxis.set_major_locator(MaxNLocator(nbins=5));a.yaxis.set_major_locator(MaxNLocator(nbins=4))
        for sp in ("left","bottom"):a.spines[sp].set_visible(True)
    def draw_pn(self,p,ax,b,d):
        ud,i=p.operating;ur=i*p.resistance
        self.clean_axes(ax,r"$U_\mathrm{D}$ / V",r"$I$ / mA")
        # Plot the exponential only to the current range of the bounded circuit.
        imax=5/p.resistance;umax=IDEALITY*p.vt*math.log1p(1.3*imax/p.Is)
        xmin=min(-.85,ud-.10);xmax=max(.5,umax+.045,ud+.045)
        x=np.linspace(xmin,xmax,801);y=diode_current(x,p.vt,p.Is)*1000
        ax.plot(x,y,color=BLUE,lw=2,label="Diodenkennlinie");ax.plot(x,(p.voltage-x)/p.resistance*1000,color=ORANGE,ls="--",lw=1.8,label="Arbeitsgerade")
        ax.axhline(0,color=MUTED,lw=.7);ax.axvline(0,color=MUTED,lw=.7)
        ax.scatter(ud,i*1000,c=GREEN,s=46,zorder=6,label="Arbeitspunkt")
        ax.set_xlim(xmin,xmax);ax.set_ylim(-.12*imax*1000,1.08*imax*1000);ax.set_title("Diodenkennlinie mit Arbeitspunkt",loc="left",fontsize=12)
        ax.legend(loc="upper left",fontsize=9,framealpha=.9)
        # Magnify the reverse current separately; main axis deliberately linear.
        # Place inset in region to the left of the steep forward curve.
        ins=ax.inset_axes([.43,.40,.30,.45]);ins.set_facecolor("#f8fbfd")
        rx=np.linspace(-5,0,180);factor=1e15 if p.Is<1e-12 else 1e12 if p.Is<1e-9 else 1e9 if p.Is<1e-6 else 1e6
        unit="fA" if factor==1e15 else "pA" if factor==1e12 else "nA" if factor==1e9 else "µA"
        ins.plot(rx,diode_current(rx,p.vt,p.Is)*factor,color=BLUE,lw=1.4)
        if ud<=0:ins.scatter(ud,i*factor,color=GREEN,s=25,zorder=5)
        ins.set(xlim=(-5,0),ylim=(-1.18*p.Is*factor,.12*p.Is*factor),title="Sperrstrom vergrößert")
        ins.title.set_fontsize(8);ins.set_ylabel(r"$I$ / "+unit,fontsize=8,labelpad=1);ins.set_xlabel(r"$U_\mathrm{D}$ / V",fontsize=8,labelpad=1)
        ins.xaxis.set_major_locator(MaxNLocator(3));ins.yaxis.set_major_locator(MaxNLocator(3));ins.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));ins.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));ins.tick_params(labelsize=7,pad=1);ins.grid(color=GRID,lw=.6)
        if self.profile_view.get():
            self.draw_profiles(p,b,d)
        else:
            self.draw_junction(p,b,ud,i,schematic=not p.depletion_valid)
            self.draw_barrier(p,d)
        curr=self.current_text(i)
        self.read.set(r"$U_\mathrm{D}$ = "+fmt(ud,3)+" V\n"+r"$I$ = "+curr+"\n"+r"$U_\mathrm{R}$ = "+self.voltage_text(ur)+"\n"+r"$U_\mathrm{bi}$ = "+fmt(p.vbi,3)+" V\n"+(r"$w$ = "+fmt(p.width*1e6,3)+" µm" if p.depletion_valid else "RLZ nur qualitativ"))
        self.hint.set(("Durchlass: großer Strom, kleine Barriere. Raumladungszone hier nur qualitativ." if not p.depletion_valid else
                       "Durchlass: Barriere sinkt. Mehrheitsträger werden injiziert." if i>0 else
                       "Sperren: Barriere größer, kleiner Minderheitsträgerstrom." if i<0 else
                       "Gleichgewicht: Drift und Diffusion gleichen sich aus. Nettostrom null."))
        self.status.set(p.bias+" · "+("Shockley-Modell mit Serienlast; kein Durchbruch." if p.depletion_valid else "Hohe Vorwärtspolarisation: Shockley-Modell; RLZ nur schematisch."))
    def voltage_text(self,v):
        if v==0:return "0 V"
        if abs(v)<.001:return sci(v)+" V"
        return fmt(v,3)+" V"
    def current_text(self,i):
        if i==0:return "0 A"
        if abs(i)>=1e-4:return fmt(i*1000,3)+" mA"
        if abs(i)>=1e-7:return fmt(i*1e6,3)+" µA"
        if abs(i)>=1e-10:return fmt(i*1e9,3)+" nA"
        return sci(i)+" A"
    def draw_junction(self,p,a,ud,i,schematic):
        a.set_axis_off();a.set_xlim(0,10);a.set_ylim(-.05,4.7);a.set_title("pn-Übergang"+(" · qualitativ" if schematic else ""),loc="left",fontsize=11)
        # retain n/p orientation, fixed ions, and mobile majority carriers
        if schematic:
            # fixed qualitative illustration, not extrapolated depletion widths
            half=.35
        else:half=max(.35,min(2.2,2.2*p.width/p.reverse_width))
        left=5-half;right=5+half
        a.add_patch(Rectangle((.2,1.1),4.8,2.65,fc="#eaf3ff",ec="#abc7e4"))
        a.add_patch(Rectangle((5,1.1),4.8,2.65,fc="#fcebed",ec="#dfb6bb"))
        a.add_patch(Rectangle((left,1.1),2*half,2.65,fc="#fff3d4",ec=ORANGE,lw=1.5,ls="--" if schematic else "-"))
        a.text(2.4,4.12,"n · Kathode",ha="center",color=BLUE,fontsize=9);a.text(7.6,4.12,"p · Anode",ha="center",color=RED,fontsize=9)
        # The donor and acceptor ions are lattice sites, never shifted by bias.
        for y in (1.55,2.40,3.25):
            for offset in (.25,1.10,1.86):
                for x,sgn,c in ((5-offset,"+",RED),(5+offset,"−",BLUE)):
                    col=c if left<=x<=right else "#8a9aaa"
                    a.add_patch(Polygon([(x,y+.16),(x+.12,y),(x,y-.16),(x-.12,y)],closed=True,fc=WHITE,ec=col,lw=1.2))
                    a.text(x,y,sgn,ha="center",va="center",color=col,fontsize=8)
        a.add_patch(FancyArrowPatch((left,3.82),(right,3.82),arrowstyle="-|>",mutation_scale=10,color=GREEN,lw=1.5))
        a.text(5,4.12,r"$\vec E_\mathrm{RLZ}$",ha="center",color=GREEN,fontsize=8)
        major,minor=number_counts(p);mn=max(3,min(7,round(major*.65)));mi=max(1,min(2,minor))
        regions=((.5,max(.65,left-.22),1.35,3.5),(min(9.35,right+.22),9.5,1.35,3.5))
        for side,region in enumerate(regions):
            for count,sgn,offset in ((mn,"−" if side==0 else "+",.12+.31*side),(mi,"+" if side==0 else "−",.57+.22*side)):
                for x,y in particle_positions(count,region,self.phase,offset):
                    color=BLUE if sgn=="−" else RED
                    a.add_patch(Circle((x,y),.13,fc=color if sgn=="−" else WHITE,ec=color))
                    a.text(x,y,sgn,ha="center",va="center",color="white" if sgn=="−" else color,fontsize=8)
        a.text(5,.92,"RLZ"+(" (schematisch)" if schematic else ""),ha="center",fontsize=9,color=ORANGE)
        if ud!=0:
            a.text(.35,.55,"−" if ud>0 else "+",ha="left",color=BLUE if ud>0 else RED,fontsize=14)
            a.text(9.65,.55,"+" if ud>0 else "−",ha="right",color=RED if ud>0 else BLUE,fontsize=14)
        if i!=0:
            x1,x2=(7.8,2.2) if i>0 else (2.2,7.8)
            a.add_patch(FancyArrowPatch((x1,.45),(x2,.45),arrowstyle="-|>",mutation_scale=12,color=GREEN,lw=2 if i>0 else 1.2,ls="-" if i>0 else "--"))
            if self.running:
                t=(self.phase*.31)%1.;xx=x1+(x2-x1)*t;a.scatter([xx],[.45],s=22,c=GREEN,zorder=5)
            a.text(5,.08,"Technischer Strom" if i>0 else "Kleiner Sperrstrom (vergrößert)",fontsize=8,ha="center",color=GREEN)
        else:a.text(5,.35,"Diffusion und Drift gleichen sich aus",color=GREEN,fontsize=9,ha="center")
    def draw_barrier(self,p,a):
        if p.depletion_valid:
            lim=p.reverse_width*1e6*.60;x=np.linspace(-lim,lim,401);V=p.potential_energy(x*1e-6)
            self.clean_axes(a,r"$x$ / µm",r"$E_\mathrm{pot}$ / eV")
            a.plot(x,V,color=ORANGE,lw=2);a.axvspan(-p.width*.5e6,p.width*.5e6,color="#fff0ca",alpha=.7)
            a.set_xlim(-lim,lim);a.set_ylim(-.06*(p.vbi+5),1.08*max(p.vbi,p.barrier));a.set_title("Elektronen-Potenzialbarriere",loc="left",fontsize=10)
            a.text(.03,.89,r"$\Delta E="+fmt(p.barrier,3).replace(",",r"{,}")+r"\ \mathrm{eV}$",transform=a.transAxes,color=ORANGE,ha="left",fontsize=9)
        else:
            # No quantitative extrapolation of depletion model into strong injection.
            a.set_axis_on();a.set_xticks([]);a.set_yticks([]);a.set_xlim(-1,1);a.set_ylim(0,1.05);a.set_xlabel("Ort (schematisch)");a.set_ylabel("Barriere (qualitativ)");a.set_title("Potenzialbarriere · schematisch",loc="left",fontsize=10)
            x=np.linspace(-1,1,201);y=(1+np.tanh(5*x))/2
            a.plot(x,.88*y,color=MUTED,ls="--",label="Gleichgewicht");a.plot(x,.22*y,color=ORANGE,lw=2,label="Durchlass")
            a.axvspan(-.15,.15,color="#fff0ca",alpha=.7);a.legend(loc="upper left",fontsize=8)
            a.text(.5,.10,"Keine quantitative RLZ-Berechnung",transform=a.transAxes,ha="center",fontsize=8,color=MUTED)
    def draw_profiles(self,p,b,d):
        if not p.depletion_valid:
            for a,title in ((b,"Raumladungsdichte"),(d,"Elektrisches Feld")):
                a.set_axis_off();a.set_title(title,loc="left",fontsize=11);a.text(.5,.5,"Bei hoher Vorwärtsspannung\nnicht quantitativ berechnet.",transform=a.transAxes,ha="center",va="center",color=MUTED,fontsize=10)
            return
        lim=p.reverse_width*1e6*.64;x=np.sort(np.r_[np.linspace(-lim,lim,401),-p.width*.5e6,0.,p.width*.5e6])
        rho,E=p.profiles(x*1e-6);rho0=Q*p.N*1e6
        self.clean_axes(b,r"$x$ / µm",r"$\rho$ / (C/m$^3$)")
        b.plot(x,rho,color=BLUE,lw=1.9,drawstyle="steps-post");b.fill_between(x,0,rho,where=rho>0,color="#dce9f8",step="post");b.fill_between(x,0,rho,where=rho<0,color="#f7dce0",step="post");b.set_ylim(-1.25*rho0,1.25*rho0);b.set_title("Raumladungsdichte",loc="left",fontsize=10)
        self.clean_axes(d,r"$x$ / µm",r"$E_x$ / (MV/m)")
        d.plot(x,E/1e6,color=GREEN,lw=2);d.fill_between(x,0,E/1e6,color="#d4eee5");emax=Q*p.N*1e6*p.reverse_width/(2*EPS)/1e6;d.set_ylim(0,emax*1.22);d.set_title("Elektrisches Feld",loc="left",fontsize=10)
        for a in (b,d):a.set_xlim(-lim,lim);a.axvline(0,color=MUTED,ls=":",lw=.8)
    def draw_rectifier(self,p,ax,b,d):
        t=np.linspace(0,2,401);uq,ud,i,ur=p.rectifier(t);c=self.progress/100.;uqc,udc,ic,urc=map(float,p.rectifier(c))
        self.clean_axes(ax,r"$t$ / s",r"$U$ / V")
        mask=t<=c+1e-12
        ax.plot(t[mask],uq[mask],color=BLUE,lw=2,label=r"Quelle $U_\mathrm{q}$");ax.plot(t[mask],ur[mask],color=GREEN,lw=2,label=r"Last $U_\mathrm{R}$")
        ax.axhline(0,color=MUTED,lw=.7);ax.axvline(c,color=ORANGE,ls=":",lw=1);ax.scatter([c,c],[uqc,urc],color=[BLUE,GREEN],s=26,zorder=5)
        ax.set_xlim(0,2);m=max(1.,p.amplitude*1.12);ax.set_ylim(-m,m);ax.legend(loc="upper right",fontsize=9);ax.set_title("Einweggleichrichtung · Quell- und Lastspannung (1 Hz)",loc="left",fontsize=11)
        b.set_axis_off();b.set_xlim(0,10);b.set_ylim(0,7);b.set_title("Reihenschaltung",loc="left",fontsize=11)
        # Standard diode symbol (anode left, cathode bar right) at the top.
        b.plot([1.5,1.5,4.0],[3.9,5.6,5.6],color=INK,lw=1.7)
        b.add_patch(Polygon([(4,5.02),(4,6.18),(5.15,5.6)],closed=True,fc=WHITE,ec=INK,lw=1.7))
        b.plot([5.15,5.15],[5.02,6.18],color=INK,lw=2.1);b.plot([5.15,8.5,8.5],[5.6,5.6,4.2],color=INK,lw=1.7)
        b.add_patch(Rectangle((8.08,2.4),.84,1.8,fc=WHITE,ec=INK,lw=1.7));b.plot([8.5,8.5,1.5,1.5],[2.4,1.0,1.0,2.2],color=INK,lw=1.7)
        b.add_patch(Circle((1.5,3.05),.85,fill=False,ec=INK,lw=1.7));t0=np.linspace(-math.pi,math.pi,60);b.plot(1.5+.55*t0/math.pi,3.05+.28*np.sin(t0),color=BLUE,lw=1.5)
        b.text(3,3.2,r"$U_\mathrm{q}$",color=BLUE,fontsize=10);b.text(7.1,3.3,r"$U_\mathrm{R}$",color=GREEN,fontsize=10);b.text(4.5,6.6,r"$U_\mathrm{D}$",ha="center",fontsize=10);b.text(9.6,3.3,r"$R$",ha="center",fontsize=10)
        if ic!=0:
            x1,x2=(6.1,8.1) if ic>0 else (8.1,6.1)
            b.add_patch(FancyArrowPatch((x1,6.2),(x2,6.2),arrowstyle="-|>",mutation_scale=12,lw=2 if ic>0 else 1.1,color=GREEN,ls="-" if ic>0 else "--"));b.text(7.1,6.6,r"$I$",color=GREEN,ha="center")
        d.set_axis_off();d.set_title("Momentanwerte",loc="left",fontsize=11)
        for j,(text,color) in enumerate(((r"$U_\mathrm{q}$ = "+fmt(uqc,3)+" V",BLUE),(r"$U_\mathrm{D}$ = "+fmt(udc,3)+" V",ORANGE),(r"$U_\mathrm{R}$ = "+self.voltage_text(urc),GREEN),(r"$I$ = "+self.current_text(ic),GREEN))):
            d.text(.02,.94-j*.18,text,transform=d.transAxes,color=color,fontsize=11,va="top")
        d.text(.02,.03,"Positive Halbwelle: Leitung.\nNegative: nur Sperrstrom.",transform=d.transAxes,color=MUTED,fontsize=8,va="bottom")
        self.read.set(r"$U_\mathrm{q}$ = "+fmt(uqc,3)+" V\n"+r"$U_\mathrm{D}$ = "+fmt(udc,3)+" V\n"+r"$U_\mathrm{R}$ = "+self.voltage_text(urc)+"\n"+r"$I$ = "+self.current_text(ic))
        self.hint.set("Einweggleichrichter ohne Glättung. Die Last erhält hauptsächlich positive Halbwellen; der kleine Sperrstrom wird nicht null gesetzt. Tempo 1: Periode in 5 s.")
        self.status.set("Einweggleichrichter · idealisiertes quasistatisches Modell, keine Sperrschichtkapazität/kein Durchbruch.")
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
        for a in ((0,1,0),(300,0,0),(300,1,6),(math.nan,1,0)):
            with self.assertRaises(ValueError):Params(*a)
        self.assertEqual(parse("0,25"),.25);self.assertIn("10^",sci(1e14))
    def test_operating_equilibrium(self):
        for T in (250,300,350):
            p=Params(T,1,0);self.assertEqual(p.operating,(0.,0.))
    def test_operating_reverse(self):
        p=Params(voltage=-3.);ud,i=p.operating
        self.assertAlmostEqual(i,-IS300,places=18);self.assertAlmostEqual(ud,-3+1000*IS300,places=12)
        self.assertTrue(p.depletion_valid)
    def test_operating_forward(self):
        p=Params(voltage=3.);ud,i=p.operating
        self.assertGreater(i,0.002);self.assertLess(i,0.003);self.assertGreater(ud,.60);self.assertLess(ud,.75)
        self.assertAlmostEqual(ud+p.resistance*i,3.,places=12);self.assertFalse(p.depletion_valid);self.assertTrue(math.isnan(p.width))
    def test_operating_limits(self):
        for T in (250,350):
            for N in (.1,10):
                for R in (100,10000):
                    for U in (-5,-.001,0,.001,5):
                        p=Params(T,N,U,resistance=R);ud,i=p.operating
                        self.assertTrue(math.isfinite(ud) and math.isfinite(i));self.assertAlmostEqual(ud+R*i,U,places=10)
                        self.assertLessEqual(abs(i),abs(U)/R+1e-12)
                        self.assertGreaterEqual(ud,min(U,0)-1e-12);self.assertLessEqual(ud,max(U,0)+1e-12)
    def test_current_increase_temperature(self):
        self.assertGreater(Params(350,1,1).current,Params(250,1,1).current)
        self.assertGreater(Params(voltage=3,resistance=100).current,Params(voltage=3,resistance=10000).current)
    def test_depletion_guard(self):
        p=Params(voltage=5)
        for f in (p.profiles,p.potential_energy):
            with self.assertRaises(ValueError):f(np.array([0]))
    def test_potential_matches_field(self):
        p=Params(voltage=-1.);x=np.linspace(-p.width*.55,p.width*.55,10001);v=p.potential_energy(x);rho,E=p.profiles(x)
        self.assertAlmostEqual(v[0],0);self.assertAlmostEqual(v[-1],p.barrier);self.assertLess(np.max(np.abs(np.gradient(v,x)-E))/p.peak_field,.001)
    def test_rectifier_phases(self):
        p=Params(mode=MODES[4],amplitude=3)
        u,d,i,r=p.rectifier(np.array([0,.25,.5,.75,1,1.25,1.5,1.75,2]))
        self.assertTrue(np.allclose(u,[0,3,0,-3,0,3,0,-3,0]));self.assertTrue(np.allclose(u,d+r))
        self.assertGreater(r[1],2);self.assertLess(r[3],0);self.assertAlmostEqual(r[3],-1e-7,places=13)
        self.assertTrue(np.all(r[[0,2,4,6,8]]==0))
    def test_rectifier_zero(self):
        p=Params(mode=MODES[4],amplitude=0);self.assertTrue(np.all(np.asarray(p.rectifier(np.linspace(0,2,401)))==0))
def main():
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));raise SystemExit(0 if r.wasSuccessful() else 1)
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
