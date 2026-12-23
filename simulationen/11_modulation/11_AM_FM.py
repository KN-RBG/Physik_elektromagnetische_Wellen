#!/usr/bin/env python3
"""11 – Amplituden- und Frequenzmodulation, Kursstufe JG1/JG2.
Start: python 11_AM_FM.py
Python 3, Tkinter, NumPy, Matplotlib (Pillow).
--test: analytical and spectrum checks.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, FixedLocator
import re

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



INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
PI=math.pi
def fmt(x,digits=3,scientific=True):
    x=float(x)
    if math.isnan(x): return "—"
    if math.isinf(x): return "∞" if x>0 else "−∞"
    if scientific and x and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    return f"{x:.{digits}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if digits else str(round(x)).replace("-","−")

def parse_entry(text):
    text=text.strip().replace(",",".").replace("−","-").replace(" ","")
    if "·10" in text:
        mant,exponent=text.split("·10",1)
        normal=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
        e=int(exponent.translate(normal))
        if abs(e)>300:raise ValueError('Exponent außerhalb des zulässigen Bereichs.')
        return float(mant)*10.**e
    return float(text)

def mathnum(x,digits=3):
    text=fmt(x,digits)
    if " · 10" in text:
        mant,e=text.split(" · 10",1)
        e=e.translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789"))
        mant=mant.replace(",", "{,}").replace("−","-")
        return r"$"+mant+r"\cdot 10^{"+e+"}$"
    return text

def math_wrap(text, max_chars):
    """Wrap plain words while preserving each complete MathText span."""
    chunks=re.findall(r"\$[^$]*\$|[^$\s]+|\s+",text)
    lines=[];line="";width=0
    for part in chunks:
        estimate=(len(re.sub(r"\\(?:mathrm|varphi|pi|Delta|hat|zeta)|[{}_^\$]","",part))+1
                  if part.startswith("$") else len(part))
        if not part.isspace() and width+estimate>max_chars and line.strip():
            lines.append(line.rstrip());line="";width=0
        if not line and part.isspace():continue
        line+=part;width+=estimate
    if line:lines.append(line.rstrip())
    return "\n".join(lines)

def entryfmt(value):
    return fmt(value,4,True)

class Clock:
    def __init__(self):self.t=0.;self.running=False;self.speed=1.;self.last=time.monotonic()
    def advance(self,now=None):
        now=time.monotonic() if now is None else now
        dt=max(0.,now-self.last);self.last=max(now,self.last)
        if self.running:self.t+=dt*self.speed
        return self.t
    def set_running(self,on):self.advance();self.running=bool(on)
    def rewind(self):self.advance();self.running=False;self.t=0.
    def set_speed(self,n):
        if not math.isfinite(n) or not .1<=n<=2:raise ValueError("Tempo: 0,1 bis 2 ×.")
        self.advance();self.speed=n

MODES=('AM mit Träger','AM-Produkt (DSB-SC)','FM')
LIMITS={'fm':(1.,8.,.25),'ratio':(6.,30.,1.),'Ac':(.5,3.,.1),'m':(0.,1.,.05),'beta':(0.,5.,.1)}
NFFT=16384;PERIODS=8
@dataclass(frozen=True)
class Params:
    fm:float=2.
    ratio:float=12.
    Ac:float=1.
    m:float=.7
    beta:float=2.
    mode:int=0
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.ratio!=round(self.ratio):raise ValueError('Frequenzverhältnis muss ganzzahlig sein (kohärente FFT).')
        if self.mode not in range(3):raise ValueError('Ungültiger Modulationsmodus.')
    @property
    def fc(self):return self.ratio*self.fm
    @property
    def df(self):return self.beta*self.fm
    @property
    def duration(self):return PERIODS/self.fm
    @property
    def fs(self):return NFFT/self.duration

def signals(p,t):
    """Normalized message, carrier V, modulated signal V, envelope magnitude V,
    signed amplitude factor V or instantaneous frequency Hz (diagnostic)."""
    t=np.asarray(t,float);msg=np.cos(2*PI*p.fm*t);carrier=p.Ac*np.cos(2*PI*p.fc*t)
    if p.mode==0:
        factor=p.Ac*(1+p.m*msg);return msg,carrier,factor*np.cos(2*PI*p.fc*t),np.abs(factor),factor
    if p.mode==1:
        factor=p.Ac*p.m*msg;return msg,carrier,factor*np.cos(2*PI*p.fc*t),np.abs(factor),factor
    phase=2*PI*p.fc*t+p.beta*np.sin(2*PI*p.fm*t)
    return msg,carrier,p.Ac*np.cos(phase),np.full_like(t,p.Ac),p.fc+p.df*msg

def spectrum(p):
    """Coherent rectangular window of 8 complete message periods.
    Endpoint excluded, one-sided linear amplitude (not PSD). DC and Nyquist
    are not doubled. Carrier/message frequencies are integer bin multiples."""
    t=np.arange(NFFT)/p.fs;sig=signals(p,t)[2]
    amp=np.abs(np.fft.rfft(sig))/NFFT;amp[1:-1]*=2
    return np.fft.rfftfreq(NFFT,d=1/p.fs),amp

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root
        self.p=Params();self.clock=Clock();self.updating=False;self.closed=False;self.last_draw=-1.
        self.mode=tk.StringVar(value=MODES[0]);self.window=tk.StringVar(value='2 Perioden');self.env=tk.BooleanVar(value=True);self.compare=tk.BooleanVar(value=False);self.fm_seen=False
        self.vars={};self.scales={};self.entries={};self.fieldlabels={}
        self.status=tk.StringVar(value='AM mit Träger: Modulationsgrad und Trägerfrequenz variieren.')
        self.readout=tk.StringVar();self.note=tk.StringVar();self.formula=tk.StringVar();self.example=tk.StringVar();self.real_base=tk.StringVar()
        root.title('11 – Amplituden- und Frequenzmodulation | JG1/JG2')
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10")
        root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew')
        tk.Label(h,text='11 – Amplituden- und Frequenzmodulation',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(h,text='Kursstufe JG1/JG2 · Analoge Signalübertragung, bewusst verkleinertes Frequenzverhältnis',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='Versuchsparameter (Lehrmodell)',padding=6);par.grid(row=0,column=0,sticky='ew',pady=(0,5));par.columnconfigure(1,weight=1)
        ttk.Label(par,text='Modus',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.modebox=ttk.Combobox(par,textvariable=self.mode,values=MODES,state='readonly',width=22);self.modebox.grid(row=0,column=1,columnspan=2,sticky='ew');self.modebox.bind('<<ComboboxSelected>>',lambda _:self.change('mode',MODES.index(self.mode.get())))
        fields=[('fm',r'$f_\mathrm{N}$ / Hz'),('ratio',r'$f_\mathrm{T}/f_\mathrm{N}$'),('Ac',r'$\hat U_\mathrm{T}$ / V'),('m',r'$m$'),('beta',r'$\beta$')]
        for row,(k,label) in enumerate(fields,1):
            lab=MathLabel(par,text=label,style='Card.TLabel');lab.grid(row=row,column=0,sticky='w',padx=(0,5),pady=1);self.fieldlabels[k]=lab
            v=tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k]
            sc=ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3,pady=2);self.scales[k]=sc
            ent=ttk.Entry(par,width=9,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=(3,0));self.entries[k]=ent
            ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
        ttk.Label(par,text='Tempo',style='Card.TLabel').grid(row=6,column=0,sticky='w')
        self.speedvar=tk.StringVar();self.speedscale=ttk.Scale(par,from_=.1,to=2,command=self.change_speed)
        self.speedscale.grid(row=6,column=1,sticky='ew',padx=3);self.speedentry=ttk.Entry(par,width=9,textvariable=self.speedvar,justify='right');self.speedentry.grid(row=6,column=2,padx=(3,0));self.speedentry.bind('<Return>',lambda _:self.commit_speed());self.speedentry.bind('<FocusOut>',lambda _:self.commit_speed())
        actions=ttk.Frame(par,style='Card.TFrame');actions.grid(row=7,column=0,columnspan=3,sticky='ew',pady=3)
        for i in range(3):actions.columnconfigure(i,weight=1)
        self.play=ttk.Button(actions,text='Start',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1)
        self.begin=ttk.Button(actions,text='Anfang',command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=1)
        self.reset_button=ttk.Button(actions,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        self.fill=ttk.Button(par,text='Ganzes Zeitfenster zeigen',command=self.fill_window);self.fill.grid(row=8,column=0,columnspan=3,sticky='ew',pady=2)
        MathLabel(par,textvariable=self.formula,style='Card.TLabel',color=NAVY).grid(row=9,column=0,columnspan=3,sticky='w',pady=2)
        real=ttk.LabelFrame(left,text='Reales Zahlenbeispiel (separat)',padding=6);real.grid(row=1,column=0,sticky='ew',pady=(0,5));real.columnconfigure(0,weight=1)
        MathLabel(real,textvariable=self.real_base,style='Card.TLabel').grid(row=0,column=0,sticky='w')
        MathLabel(real,textvariable=self.example,style='Small.TLabel',color=MUTED).grid(row=1,column=0,sticky='w')
        MathLabel(real,text='Nicht in der Grafik zeitlich abgetastet.',style='Small.TLabel',color=MUTED).grid(row=2,column=0,sticky='w')
        expl=ttk.LabelFrame(left,text='Darstellung und Messung',padding=6);expl.grid(row=2,column=0,sticky='nsew');expl.columnconfigure(0,weight=1)
        MathLabel(expl,text='Nutzsignal normiert; Tempo 1: Periode in 2 s.\nFFT: 8 Perioden, 16384 Werte, einseitig.\nKohärent, unabhängig vom Zeitbild.',style='Small.TLabel',color=MUTED).grid(row=0,column=0,sticky='w')
        right=ttk.LabelFrame(body,text='Zeitbilder und Frequenzspektrum',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(2,weight=1)
        toolbar=ttk.Frame(right,style='Card.TFrame');toolbar.grid(row=0,column=0,sticky='ew')
        ttk.Label(toolbar,text='Zeitfenster:',style='Card.TLabel').pack(side='left')
        self.win=ttk.Combobox(toolbar,state='readonly',values=['1 Periode','2 Perioden','4 Perioden'],textvariable=self.window,width=10);self.win.pack(side='left',padx=3);self.win.bind('<<ComboboxSelected>>',lambda _:self.draw())
        self.fm_demo=ttk.Button(toolbar,text='FM-Beispiel',command=self.fm_preset);self.compare_check=ttk.Checkbutton(toolbar,text='Träger dazu',variable=self.compare,command=self.draw,style='Card.TCheckbutton')
        self.env_check=ttk.Checkbutton(toolbar,text='Amplitudenhülle',variable=self.env,command=self.draw,style='Card.TCheckbutton');self.env_check.pack(side='right')
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=1,column=0,sticky='ew',padx=3,pady=1)
        self.fig=Figure(figsize=(5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(3,2,left=.115,right=.945,bottom=.15,top=.93,wspace=.31,hspace=.78,height_ratios=(1.,1.15,1.))
        self.axN=self.fig.add_subplot(gs[0,0]);self.axT=self.fig.add_subplot(gs[0,1]);self.axM=self.fig.add_subplot(gs[1,:]);self.axS=self.fig.add_subplot(gs[2,0]);self.axD=self.fig.add_subplot(gs[2,1])
        self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=2,column=0,sticky='nsew')
        MathLabel(right,textvariable=self.note,style='Small.TLabel',color=MUTED,anchor='w').grid(row=3,column=0,sticky='ew',padx=3,pady=1)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(90,self.tick)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam')
        s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK)
        s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK)
        s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED)
        s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1)
        s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12))
        s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')])
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')]);s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def sync(self):
        self.updating=True
        try:
            self.mode.set(MODES[self.p.mode])
            if self.p.mode==2:
                if not self.fm_demo.winfo_manager():self.fm_demo.pack(side='left',padx=3)
                if not self.compare_check.winfo_manager():self.compare_check.pack(side='left',padx=2)
            else:
                self.fm_demo.pack_forget();self.compare_check.pack_forget()
            for k in LIMITS:
                self.entries[k].state(['!disabled']);self.scales[k].state(['!disabled'])
                v=getattr(self.p,k);self.vars[k].set(entryfmt(v));self.scales[k].set(v)
                if (k=='m' and self.p.mode==2) or (k=='beta' and self.p.mode!=2):self.entries[k].state(['disabled']);self.scales[k].state(['disabled'])
            for k in ('m','beta'):
                hidden=(k=='m' and self.p.mode==2) or (k=='beta' and self.p.mode!=2)
                for w in (self.fieldlabels[k],self.entries[k],self.scales[k]):w.grid_remove() if hidden else w.grid()
            self.speedvar.set(fmt(self.clock.speed));self.speedscale.set(self.clock.speed)
        finally:self.updating=False
    def change(self,k,v):
        try:p=replace(self.p,**{k:v})
        except (ValueError,TypeError) as e:self.status.set(str(e));self.sync();return
        if p==self.p:self.sync();return
        if k=='mode' and p.mode==2 and not self.fm_seen:
            self.fm_seen=True
            # First visit from an untouched carrier/modulation setting: a visible demonstration.
            # When switching from an explicitly changed ratio or beta, retain the chosen values.
            if p.ratio==Params().ratio and p.beta==Params().beta:
                self.p=p;self.fm_preset();return
        self.p=p;self.clock.rewind();self.sync();self.update_play();self.draw();self.status.set('Parameter geändert – neues Zeitbild ab Beginn.')
    def fm_preset(self):
        if self.p.mode!=2:return
        self.p=replace(self.p,ratio=6.,beta=4.)
        self.clock.rewind();self.window.set('1 Periode');self.clock.t=2.
        self.compare.set(False);self.sync();self.update_play();self.draw()
        self.status.set('FM-Demonstration: Frequenzverhältnis 6, β = 4, eine Nutzperiode. Wiedergabe pausiert.')
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.entries[k].instate(['disabled']) or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def change_speed(self,x):
        if not self.updating:self.clock.set_speed(round(float(x)*20)/20);self.sync()
    def commit_speed(self):
        if self.updating:return
        try:self.clock.set_speed(parse_entry(self.speedvar.get()))
        except (ValueError,OverflowError):self.status.set('Tempo: gültige Zahl 0,1 bis 2 eingeben.')
        self.sync()
    def fill_window(self):
        self.clock.rewind();self.clock.t=2*int(self.window.get().split()[0]);self.update_play();self.draw();self.status.set('Vollständiges Zeitfenster, Wiedergabe pausiert.')
    def update_play(self):self.play.configure(text='Pause' if self.clock.running else 'Start')
    def toggle(self):self.clock.set_running(not self.clock.running);self.update_play();self.draw()
    def rewind(self):self.clock.rewind();self.update_play();self.draw();self.status.set('Anfangszustand mit aktuellen Parametern.')
    def reset(self):
        self.p=Params();self.clock.rewind();self.clock.set_speed(1.);self.window.set('2 Perioden');self.env.set(True);self.compare.set(False);self.fm_seen=False;self.sync();self.update_play();self.draw();self.status.set('Alle Startwerte wiederhergestellt.')
    def axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=1,fontsize=9);ax.set_ylabel(ylabel,labelpad=2,fontsize=9);ax.tick_params(labelsize=8);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(4));fo=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(fo);ax.yaxis.set_major_formatter(fo)
        for sp in ax.spines.values():sp.set_color(BORDER)
    def draw(self,render=True):
        if self.closed:return
        p=self.p;frac=self.clock.t/2;t=frac/p.fm;window=int(self.window.get().split()[0]);start=max(0.,frac-window);stop=start+window
        ts=np.linspace(start/p.fm,t,max(1,int((frac-start)*p.ratio*70)+1));msg,carrier,s,env,d=signals(p,ts)
        diagnostic=(r'Momentanfrequenz $f_\mathrm{i}$' if p.mode==2 else 'Amplitudenfaktor')
        for ax,xlabel,ylabel,title,y,color,lim in [
            (self.axN,r'$t$ / s',r'$u_\mathrm{N}/\hat u_\mathrm{N}$','Nutzsignal (normiert)',msg,GREEN,1.),
            (self.axT,r'$t$ / s',r'$u_\mathrm{T}$ / V','Träger',carrier,BLUE,p.Ac),
            (self.axM,r'$t$ / s',r'$u$ / V','Moduliertes Signal',s,PURPLE,p.Ac*(1+p.m) if p.mode==0 else p.Ac)]:
            ax.clear();self.axes(ax,xlabel,ylabel);ax.set_title(title,fontsize=10,color=NAVY,loc='left')
            ax.axhline(0,color=MUTED,lw=.7);ax.set_xlim(start/p.fm,stop/p.fm);ax.set_ylim(-1.12*lim,1.12*lim)
            ax.plot(ts,y,color=color,lw=1.5);ax.plot([t],[y[-1]],'o',color=color,ms=3)
            if ax==self.axM and p.mode==2:
                # The exact sign of cos(ω_N t) delimits the regions of greater/lower frequency.
                # Shade only the elapsed segment; no artificial distortion or rescaled cycles.
                if p.beta>0 and t>start/p.fm:
                    boundaries=[start/p.fm]+[(k+.25)/p.fm for k in range(math.floor(start)-1,math.ceil(frac)+1) if start<k+.25<frac]+[(k+.75)/p.fm for k in range(math.floor(start)-1,math.ceil(frac)+1) if start<k+.75<frac]+[t]
                    boundaries.sort()
                    for a,b in zip(boundaries,boundaries[1:]):
                        high=math.cos(2*PI*p.fm*(a+b)/2)>0
                        ax.axvspan(a,b,color='#d5ecdf' if high else '#f7e2ca',alpha=.68,zorder=-1,linewidth=0)
                if self.compare.get():ax.plot(ts,carrier,color='#66798e',lw=.95,ls=':',label='Unmodulierter Träger',alpha=.85)
                if self.compare.get():ax.legend(loc='upper right',fontsize=8,framealpha=.9)
            if ax==self.axM and self.env.get():
                for sign in (-1,1):ax.plot(ts,sign*env,ls='--',color=RED,lw=1.05)
        ax=self.axD;ax.clear();self.axes(ax,r'$t$ / s',r'$f_\mathrm{i}$ / Hz' if p.mode==2 else r'$A(t)$ / V');ax.set_title(diagnostic,fontsize=10,color=NAVY,loc='left')
        ax.set_xlim(start/p.fm,stop/p.fm)
        if p.mode==2:
            ax.set_ylim(p.fc-max(p.df*1.12,1),p.fc+max(p.df*1.12,1));ax.axhline(p.fc,color=MUTED,lw=.8,ls=':')
        else:
            lim=max(.1,p.Ac*(1+p.m) if p.mode==0 else p.Ac);ax.set_ylim(-1.12*lim,1.12*lim);ax.axhline(0,color=MUTED,lw=.7)
        ax.plot(ts,d,color=GREEN,lw=1.6);ax.plot([t],[d[-1]],'o',color=GREEN,ms=3)
        ax=self.axS;ax.clear();self.axes(ax,r'$f$ / Hz',r'$\hat U$ / V');ax.set_title('FFT (8 Perioden)',fontsize=10,color=NAVY,loc='left')
        f,a=spectrum(p);hi=p.fc+(max(5,p.beta+5) if p.mode==2 else 4)*p.fm;mask=(f<=hi)&(a>=1e-5)
        ax.vlines(f[mask],0,a[mask],color=PURPLE,lw=1.5);ax.plot(f[mask],a[mask],'o',color=PURPLE,ms=2.7);ax.set_xlim(0,hi);ax.set_ylim(0,max(.1,p.Ac*1.13,float(np.max(a))*1.13));ax.axvline(p.fc,color=MUTED,ls=':',lw=.8)
        self.readout.set(r'$f_\mathrm{N}$ = '+mathnum(p.fm,2)+r' Hz  |  $f_\mathrm{T}$ = '+mathnum(p.fc,2)+r' Hz  |  $\Delta f$ = '+(mathnum(p.df,2)+' Hz' if p.mode==2 else '—')+r'  |  $t$ = '+mathnum(t,3)+' s')
        if p.mode==0:
            self.formula.set(r'$u=\hat U_\mathrm{T}[1+m\cos(\omega_\mathrm{N}t)]\cos(\omega_\mathrm{T}t)$'+'\n'+r'$0\leq m\leq1$; Träger und zwei Seitenbänder.')
            self.real_base.set(r'$f_\mathrm{T}=1$ MHz, $f_\mathrm{N}=440$ Hz');self.example.set(r'AM: Seitenbänder bei $f_\mathrm{T}\pm f_\mathrm{N}$.'+'\n999 560 Hz und 1 000 440 Hz.')
            self.note.set(r'Rot gestrichelt: Betragshülle. FFT: Träger und Seitenbänder $f_\mathrm{T}\pm f_\mathrm{N}$.' if self.env.get() else r'FFT: Träger und Seitenbänder $f_\mathrm{T}\pm f_\mathrm{N}$.')
        elif p.mode==1:
            self.formula.set(r'$u=\hat U_\mathrm{T}m\cos(\omega_\mathrm{N}t)\cos(\omega_\mathrm{T}t)$'+'\nProdukt wie im Skript: Träger unterdrückt.')
            self.real_base.set(r'$f_\mathrm{T}=1$ MHz, $f_\mathrm{N}=440$ Hz');self.example.set(r'DSB-SC: zwei Seitenbänder bei $f_\mathrm{T}\pm f_\mathrm{N}$.'+'\nTräger unterdrückt; keine gewöhnliche AM.')
            self.note.set('DSB-SC: Betragshülle, kein Vorzeichen.\nPhasenumkehr des Trägers am Nulldurchgang.')
        else:
            self.formula.set(r'$u=\hat U_\mathrm{T}\cos(\omega_\mathrm{T}t+\beta\sin(\omega_\mathrm{N}t))$'+'\n'+r'$f_\mathrm{i}=f_\mathrm{T}+\Delta f\cos(\omega_\mathrm{N}t)$'+'\n'+r'$\beta=\Delta f/f_\mathrm{N}$')
            self.real_base.set(r'$f_\mathrm{T}=100$ MHz, $f_\mathrm{N}=440$ Hz');self.example.set(r'Leiser Ton: $\Delta f=10$ kHz (99,99–100,01 MHz).'+'\n'+r'Lauter Ton: $\Delta f=100$ kHz (99,9–100,1 MHz).')
            self.note.set(r'Grün: $f_\mathrm{i}>f_\mathrm{T}$ (dicht), Orange: $f_\mathrm{i}<f_\mathrm{T}$ (weit).' if p.beta>0 else 'FM ohne Hub: Frequenz und Amplitude konstant.')
            self.note.set(self.note.get()+'\n'+r'$f_\mathrm{min}$ = '+mathnum(p.fc-p.df,2)+' Hz  |  '+r'$f_\mathrm{max}$ = '+mathnum(p.fc+p.df,2)+' Hz · FFT: Seitenbänder.')
        if render:self.g.draw_idle()
        self.last_draw=t
    def tick(self):
        if self.closed:return
        self.clock.advance()
        if self.clock.running:self.draw(render=False);self.g.draw()
        self.after_id=self.root.after(120,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:
            try:self.root.after_cancel(self.after_id)
            except Exception:pass
        self.root.destroy()

class ModelTests(unittest.TestCase):
    def assertClose(self,a,b,rtol=1e-10,atol=1e-11):np.testing.assert_allclose(a,b,rtol=rtol,atol=atol)
    def test_am_envelope(self):
        p=Params();t=np.linspace(0,1,1000);n,c,s,env,d=signals(p,t)
        self.assertClose(s,env*np.cos(2*PI*p.fc*t));self.assertClose(env,p.Ac*(1+p.m*n));self.assertGreaterEqual(float(env.min()),0)
    def test_am_sidebands(self):
        p=Params();f,a=spectrum(p);expected={int(p.fc/(p.fm/PERIODS)):p.Ac,int((p.fc-p.fm)/(p.fm/PERIODS)):p.Ac*p.m/2,int((p.fc+p.fm)/(p.fm/PERIODS)):p.Ac*p.m/2}
        for k,v in expected.items():self.assertClose(a[k],v)
        self.assertLess(float(np.max(np.delete(a,list(expected)))),1e-10)
    def test_dsb(self):
        p=replace(Params(),mode=1);f,a=spectrum(p)
        self.assertClose(a[int(p.fc/(p.fm/PERIODS))],0);self.assertClose(a[int((p.fc+p.fm)/(p.fm/PERIODS))],p.Ac*p.m/2)
        self.assertClose(a[int((p.fc-p.fm)/(p.fm/PERIODS))],p.Ac*p.m/2)
    def test_fm_frequency(self):
        p=replace(Params(),mode=2);t=np.linspace(0,1,801)
        n,c,s,env,d=signals(p,t);self.assertClose(d,p.fc+p.df*np.cos(2*PI*p.fm*t));self.assertClose(env,p.Ac)
        dt=1e-7/p.fm;phase=lambda x:2*PI*p.fc*x+p.beta*np.sin(2*PI*p.fm*x)
        self.assertClose((phase(t+dt)-phase(t-dt))/(4*PI*dt),d,rtol=1e-7,atol=1e-7)
    def test_zero_modulation(self):
        t=np.linspace(0,1,100)
        for mode in (0,1,2):
            p=replace(Params(),mode=mode,m=0,beta=0);n,c,s,env,d=signals(p,t);self.assertClose(s,0 if mode==1 else c)
    def test_sampling(self):
        for ratio in (6,12,30):
            p=replace(Params(),ratio=ratio,mode=2,beta=5)
            self.assertGreater(p.fs/2,p.fc+p.df+5*p.fm);self.assertGreater(p.fc-p.df,0)
    def test_invalid(self):
        for k,v in [('m',1.1),('beta',-1),('ratio',6.5),('Ac',0),('fm',0),('mode',4)]:
            with self.assertRaises(ValueError):replace(Params(),**{k:v})
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
