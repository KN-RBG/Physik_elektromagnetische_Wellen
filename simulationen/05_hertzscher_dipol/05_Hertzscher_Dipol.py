#!/usr/bin/env python3
"""05 – Hertzscher Dipol: Ladungs- und Stromverteilung, JG1/JG2.
Start: python 05_Hertzscher_Dipol.py
Python 3, Tkinter, NumPy, Matplotlib (Pillow).
--test: analytical model tests.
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

C0=299792458.;QR=8.
LIMITS={'L':(.3,3.,.05),'LR':(.06,3.,.01),'Ihat':(.1,2.,.05),'alpha':(0.,90.,1.),'xi':(-.5,.5,.01)}
@dataclass(frozen=True)
class Params:
    L:float=1.
    LR:float=1.
    Ihat:float=1.
    alpha:float=0.
    xi:float=.25
    n:int=1
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.n not in (1,3,5):raise ValueError("Nur ungerade zentrumsgekoppelte Moden 1, 3 und 5.")
    @property
    def k(self):return self.n*PI/self.L
    @property
    def omega(self):return C0*self.k
    @property
    def f(self):return self.omega/(2*PI)
    @property
    def fR(self):return C0/(2*self.LR)
    @property
    def wavelength(self):return 2*self.L/self.n
    @property
    def density_hat(self):return self.Ihat/C0
    @property
    def xp(self):return self.xi*self.L
    @property
    def eta(self):return 0. if self.alpha==90 else math.cos(self.alpha*PI/180)**2/(1+(2*QR*(self.f/self.fR-1))**2)

def distribution(p,x,t):
    """I in A; linear density of signed charge in C/m; x and t in SI.
    Current points toward +x when positive. No voltage is inferred from density."""
    x,t=np.asarray(x,float),np.asarray(t,float)
    def zero(a):return np.where(np.abs(a)<1e-14,0.,a)
    return p.Ihat*zero(np.cos(p.k*x))*zero(np.cos(p.omega*t)),p.density_hat*zero(np.sin(p.k*x))*zero(np.sin(p.omega*t))

def half_charge(p,t):
    """Charge integral on positive x half (C); negative half is opposite."""
    return p.Ihat/p.omega*np.sin(p.omega*np.asarray(t,float))

def indicators(p):
    """Normalized local amplitudes, illustrative detection only (not real lamp/circuit)."""
    i=math.cos(p.k*p.xp)**2;q=abs(math.sin(p.k*p.xp));return (0. if i<1e-14 else i),(0. if q<1e-14 else q)

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root
        self.p=Params();self.clock=Clock();self.updating=False;self.closed=False;self.last_draw=-1.
        self.mode=tk.StringVar(value='1 – Grundmode');self.window=tk.StringVar(value='2 Perioden');self.envelope=tk.BooleanVar(value=True)
        self.vars={};self.scales={};self.entries={}
        self.status=tk.StringVar(value='Grundmode: Strombauch in der Mitte, Ladungsbäuche an den Enden.')
        self.readout=tk.StringVar();self.live=tk.StringVar();self.receive=tk.StringVar();self.indicate=tk.StringVar();self.note=tk.StringVar()
        root.title('05 – Hertzscher Dipol: Ladungs- und Stromverteilung | JG1/JG2')
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10")
        root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew')
        tk.Label(h,text='05 – Hertzscher Dipol: Ladungs- und Stromverteilung',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(h,text='Kursstufe JG1/JG2 · Idealer linearer Drahtresonator und Empfängerdipol',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(0,weight=1,minsize=135)
        schema=ttk.LabelFrame(left,text='Sender und Teleskop-Empfänger (Schema)',padding=4);schema.grid(row=0,column=0,sticky='nsew',pady=(0,5));schema.columnconfigure(0,weight=1);schema.rowconfigure(0,weight=1)
        self.c=tk.Canvas(schema,bg=WHITE,highlightthickness=0,width=350,height=132);self.c.grid(row=0,column=0,sticky='nsew');self.c.bind('<Configure>',lambda _:self.draw_schema())
        MathLabel(schema,textvariable=self.receive,style='Small.TLabel',color=MUTED).grid(row=1,column=0,sticky='w')
        MathLabel(schema,text='Fernfeldmodell; Symbole ohne Ortsbezug.',style='Small.TLabel',color=MUTED).grid(row=2,column=0,sticky='w')
        par=ttk.LabelFrame(left,text='Versuchsparameter',padding=6);par.grid(row=1,column=0,sticky='ew');par.columnconfigure(1,weight=1)
        ttk.Label(par,text='Mode',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.modebox=ttk.Combobox(par,textvariable=self.mode,values=['1 – Grundmode','3 – 3. Harmonische','5 – 5. Harmonische'],state='readonly',width=22);self.modebox.grid(row=0,column=1,columnspan=2,sticky='ew');self.modebox.bind('<<ComboboxSelected>>',lambda _:self.change('n',int(self.mode.get().split()[0])))
        fields=[('L',r'$L$ / m'),('LR',r'$L_\mathrm{R}$ / m'),('Ihat',r'$\hat I$ / A'),('alpha',r'$\alpha$ / °'),('xi',r'$x_\mathrm{P}/L$')]
        for row,(k,label) in enumerate(fields,1):
            MathLabel(par,text=label,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=(0,5),pady=1)
            v=tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k]
            sc=ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3,pady=2);self.scales[k]=sc
            ent=ttk.Entry(par,width=9,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=(3,0));self.entries[k]=ent
            ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
        ttk.Label(par,text='Tempo',style='Card.TLabel').grid(row=6,column=0,sticky='w')
        self.speedvar=tk.StringVar();self.speedscale=ttk.Scale(par,from_=.1,to=2,command=self.change_speed)
        self.speedscale.grid(row=6,column=1,sticky='ew',padx=3);self.speedentry=ttk.Entry(par,width=9,textvariable=self.speedvar,justify='right');self.speedentry.grid(row=6,column=2,padx=(3,0));self.speedentry.bind('<Return>',lambda _:self.commit_speed());self.speedentry.bind('<FocusOut>',lambda _:self.commit_speed())
        presets=ttk.Frame(par,style='Card.TFrame');presets.grid(row=7,column=0,columnspan=3,sticky='ew',pady=3)
        for i in range(2):presets.columnconfigure(i,weight=1)
        self.tune=ttk.Button(presets,text='Empfänger abstimmen',command=self.tune_receiver);self.tune.grid(row=0,column=0,sticky='ew',padx=1)
        self.rotate=ttk.Button(presets,text='Parallel / senkrecht',command=lambda:self.change('alpha',0. if self.p.alpha==90 else 90.));self.rotate.grid(row=0,column=1,sticky='ew',padx=1)
        actions=ttk.Frame(par,style='Card.TFrame');actions.grid(row=8,column=0,columnspan=3,sticky='ew',pady=2)
        for i in range(3):actions.columnconfigure(i,weight=1)
        self.play=ttk.Button(actions,text='Start',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1)
        self.begin=ttk.Button(actions,text='Anfang',command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=1)
        self.reset_button=ttk.Button(actions,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        phases=ttk.Frame(par,style='Card.TFrame');phases.grid(row=9,column=0,columnspan=3,sticky='ew',pady=2)
        self.phase_btn=[];self._mathimages=[]
        for i,(label,v) in enumerate([(r'$T/4$',.25),(r'$T/2$',.5),(r'$3T/4$',.75)]):
            phases.columnconfigure(i,weight=1);im=math_photo(phases,label,10,INK);self._mathimages.append(im)
            b=ttk.Button(phases,image=im,command=lambda v=v:self.set_phase(v));b.grid(row=0,column=i,sticky='ew',padx=1);self.phase_btn.append(b)
        MathLabel(par,text=r'$I=\hat I\cos(kx)\cos(\omega t)$',style='Card.TLabel',color=NAVY).grid(row=10,column=0,columnspan=3,sticky='w')
        MathLabel(par,text=r'$\lambda_\mathrm{q}=(\hat I/c)\sin(kx)\sin(\omega t)$',style='Card.TLabel',color=NAVY).grid(row=11,column=0,columnspan=3,sticky='w')
        MathLabel(par,text=r'$\lambda_\mathrm{q}$: Ladung pro Länge, nicht Spannung.',style='Small.TLabel',color=MUTED).grid(row=12,column=0,columnspan=3,sticky='w')
        right=ttk.LabelFrame(body,text='Ortsabhängigkeit und zeitlicher Verlauf am Messpunkt',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(3,weight=1)
        toolbar=ttk.Frame(right,style='Card.TFrame');toolbar.grid(row=0,column=0,sticky='ew')
        ttk.Label(toolbar,text='Zeitfenster:',style='Card.TLabel').pack(side='left')
        self.win=ttk.Combobox(toolbar,state='readonly',values=['1 Periode','2 Perioden','4 Perioden'],textvariable=self.window,width=10);self.win.pack(side='left',padx=3);self.win.bind('<<ComboboxSelected>>',lambda _:self.draw())
        self.env_check=ttk.Checkbutton(toolbar,text='Amplitudenhüllen',variable=self.envelope,command=self.draw,style='Card.TCheckbutton');self.env_check.pack(side='right')
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=1,column=0,sticky='ew',padx=3,pady=1)
        MathLabel(right,textvariable=self.live,style='Small.TLabel',color=MUTED,anchor='w').grid(row=2,column=0,sticky='ew',padx=3,pady=1)
        self.fig=Figure(figsize=(5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.115,right=.935,bottom=.18,top=.93,wspace=.40,hspace=.67)
        self.axI=self.fig.add_subplot(gs[0,0]);self.axQ=self.fig.add_subplot(gs[0,1]);self.atI=self.fig.add_subplot(gs[1,0]);self.atQ=self.fig.add_subplot(gs[1,1])
        self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=3,column=0,sticky='nsew');self.g.mpl_connect('button_press_event',self.chart_click)
        MathLabel(right,textvariable=self.indicate,style='Small.TLabel',color=MUTED,anchor='w').grid(row=4,column=0,sticky='ew',padx=3)
        MathLabel(right,textvariable=self.note,style='Small.TLabel',color=MUTED,anchor='w').grid(row=5,column=0,sticky='ew',padx=3,pady=1)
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
            self.mode.set({1:'1 – Grundmode',3:'3 – 3. Harmonische',5:'5 – 5. Harmonische'}[self.p.n])
            for k in LIMITS:
                v=getattr(self.p,k);self.vars[k].set(entryfmt(v));self.scales[k].set(v)
            self.speedvar.set(fmt(self.clock.speed));self.speedscale.set(self.clock.speed)
        finally:self.updating=False
    def change(self,k,v):
        try:p=replace(self.p,**{k:v})
        except (ValueError,TypeError) as e:self.status.set(str(e));self.sync();return
        if p==self.p:self.sync();return
        self.p=p
        if k not in ('xi','LR','alpha'):self.clock.rewind()
        self.sync();self.update_play();self.draw()
        self.status.set('Messpunkt bzw. Empfänger geändert; Senderphase bleibt erhalten.' if k in ('xi','LR','alpha') else 'Senderparameter geändert – neuer Versuch ab Beginn.')
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def change_speed(self,x):
        if not self.updating:self.clock.set_speed(round(float(x)*20)/20);self.sync()
    def commit_speed(self):
        if self.updating:return
        try:self.clock.set_speed(parse_entry(self.speedvar.get()))
        except (ValueError,OverflowError):self.status.set('Tempo: gültige Zahl von 0,1 bis 2 eingeben.')
        self.sync()
    def tune_receiver(self):self.change('LR',self.p.wavelength/2)
    def set_phase(self,u):
        self.clock.rewind();self.clock.t=2*u;self.update_play();self.draw();self.status.set('Phasenmoment ausgewählt; Wiedergabe pausiert.')
    def chart_click(self,event):
        if event.inaxes in (self.axI,self.axQ) and event.xdata is not None and event.button==1 and abs(event.xdata)<=self.p.L/2:self.change('xi',max(-.5,min(.5,event.xdata/self.p.L)))
    def update_play(self):self.play.configure(text='Pause' if self.clock.running else 'Start')
    def toggle(self):self.clock.set_running(not self.clock.running);self.update_play();self.draw()
    def rewind(self):self.clock.rewind();self.update_play();self.draw();self.status.set('Anfangszustand mit aktuellen Parametern.')
    def reset(self):
        self.p=Params();self.clock.rewind();self.clock.set_speed(1.);self.window.set('2 Perioden');self.envelope.set(True);self.sync();self.update_play();self.draw();self.status.set('Alle Startwerte wiederhergestellt.')
    def axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=1,fontsize=10);ax.set_ylabel(ylabel,labelpad=2,fontsize=10);ax.tick_params(labelsize=9);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5));fo=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(fo);ax.yaxis.set_major_formatter(fo)
        for sp in ax.spines.values():sp.set_color(BORDER)
    def draw(self,render=True):
        if self.closed:return
        p=self.p;frac=self.clock.t/2;t=frac/p.f
        xs=np.linspace(-p.L/2,p.L/2,401);I,q=distribution(p,xs,t);ip,qp=distribution(p,p.xp,t);qh=half_charge(p,t)
        window=int(self.window.get().split()[0]);start=max(0.,frac-window);stop=start+window;us=np.linspace(start,frac,max(1,int((frac-start)*140)+1));tt=us/p.f;it,qt=distribution(p,p.xp,tt)
        for ax,xlabel,ylabel,title,xx,yy,lim,color in [
            (self.axI,r'$x$ / m',r'$I$ / A','Stromverteilung',xs,I,p.Ihat,BLUE),
            (self.axQ,r'$x$ / m',r'$\lambda_\mathrm{q}$ / nC/m','Ladungsdichte am Ort',xs,q*1e9,p.density_hat*1e9,RED),
            (self.atI,r'$t$ / ns',r'$I_\mathrm{P}$ / A',r'Zeitverlauf $I_\mathrm{P}$',tt*1e9,it,p.Ihat,BLUE),
            (self.atQ,r'$t$ / ns',r'$\lambda_{\mathrm{q},\mathrm{P}}$ / nC/m',r'Zeitverlauf $\lambda_{\mathrm{q},\mathrm{P}}$',tt*1e9,qt*1e9,p.density_hat*1e9,RED)]:
            ax.clear();self.axes(ax,xlabel,ylabel);ax.set_title(title,fontsize=11,color=NAVY,loc='left')
            ax.axhline(0,color=MUTED,lw=.8);ax.set_ylim(-lim*1.15,lim*1.15)
            ax.set_xlim((-p.L/2,p.L/2) if ax in (self.axI,self.axQ) else (start/p.f*1e9,stop/p.f*1e9))
            ax.plot(xx,yy,color=color,lw=1.9,label='Momentanwert')
            if ax in (self.axI,self.axQ):
                ax.axvline(p.xp,color=GREEN,ls=':',lw=1.3);ax.plot([p.xp],[float(ip if ax==self.axI else qp*1e9)],'o',color=GREEN,ms=5,zorder=6)
                if self.envelope.get():
                    amp=lim*np.abs(np.cos(p.k*xs) if ax==self.axI else np.sin(p.k*xs))
                    ax.plot(xs,amp,color=color,ls='--',lw=1,alpha=.55,label='Amplitudenhülle');ax.plot(xs,-amp,color=color,ls='--',lw=1,alpha=.55)
            else:ax.plot([t*1e9],[float(ip if ax==self.atI else qp*1e9)],'o',color=color,ms=4)
        self.readout.set(r'$f$ = '+mathnum(p.f/1e6,3)+r' MHz  |  $\lambda$ = '+mathnum(p.wavelength,3)+r' m  |  $T$ = '+mathnum(1e9/p.f,3)+r' ns  |  $n$ = '+str(p.n))
        self.live.set(r'$t$ = '+mathnum(t*1e9,2)+r' ns  |  $x_\mathrm{P}$ = '+mathnum(p.xp,3)+r' m  |  $I_\mathrm{P}$ = '+mathnum(ip,3)+r' A  |  $\lambda_{\mathrm{q},\mathrm{P}}$ = '+mathnum(qp*1e9,3)+' nC/m')
        a,b=indicators(p);self.indicate.set(r'$Q_\mathrm{rechts}$ = '+mathnum(qh*1e9,3)+r' nC  |  $Q_\mathrm{links}$ = '+mathnum(-qh*1e9,3)+r' nC'+'\n'+r'Messpunkt, normiert: $\hat I_\mathrm{P}^2$ '+mathnum(a*100,1)+r' %  |  $|\hat\lambda_{\mathrm{q},\mathrm{P}}|$ '+mathnum(b*100,1)+' %')
        self.receive.set(r'$f_\mathrm{R}$ = '+mathnum(p.fR/1e6,3)+r' MHz  |  relative Helligkeit = '+mathnum(p.eta*100,1)+' %')
        self.note.set('Grün: Messpunkt (Ortsdiagramm anklickbar).\nGestrichelt: Hülle. Tempo 1: eine Periode in 2 s.')
        self.draw_schema()
        if render:self.g.draw_idle()
        self.last_draw=t
    def draw_schema(self):
        c=self.c;c.delete('all');W=max(300,c.winfo_width());H=max(70,c.winfo_height());p=self.p;t=self.clock.t/(2*p.f)
        sx=W*.25;rx=W*.75;cy=H*.47;maxL=max(p.L,p.LR);sa0=abs(math.sin(p.alpha*PI/180));scale=min(W*.40/maxL,(H*.52)/(max(p.LR*sa0,1e-12)))
        def txt(x,y,text,col=INK):
            im=math_photo(c,text,9,col);self._schema_images.append(im);c.create_image(x,y,image=im)
        self._schema_images=[]
        txt(sx,9,'Sender',NAVY);txt(rx,9,'Empfänger',NAVY)
        x1=sx-p.L*scale/2;x2=sx+p.L*scale/2
        c.create_line(x1,cy,x2,cy,fill=INK,width=4);c.create_oval(sx-3,cy-3,sx+3,cy+3,fill=WHITE,outline=INK,width=1)
        for z in np.linspace(-p.L/2,p.L/2,max(13,9*p.n)):
            I,q=distribution(p,z,t);x=sx+z*scale;qq=float(q/p.density_hat);ii=float(I/p.Ihat)
            if abs(qq)>.06:
                rad=2+2.3*abs(qq);col=RED if qq>0 else BLUE;c.create_oval(x-rad,cy-14-rad,x+rad,cy-14+rad,fill=col,outline='')
            if abs(ii)>.08:
                dx=math.copysign(min(11,W*.027)*abs(ii),ii);c.create_line(x-dx/2,cy+13,x+dx/2,cy+13,fill=GREEN,width=1.4,arrow='last')
        xp=sx+p.xp*scale;c.create_line(xp,cy-25,xp,cy+25,fill=GREEN,dash=(2,2),width=1.3)
        ca=math.cos(p.alpha*PI/180);sa=math.sin(p.alpha*PI/180);l=p.LR*scale/2
        c.create_line(rx-l*ca,cy-l*sa,rx+l*ca,cy+l*sa,fill=INK,width=3)
        rho=9;eta=p.eta;v=int(110+145*eta);glow=f'#{v:02x}{int(110+100*eta):02x}{int(100-45*eta):02x}'
        if eta>.03:
            rr=10+8*eta;c.create_oval(rx-rr,cy-rr,rx+rr,cy+rr,fill='#fff3c4',outline='')
        c.create_oval(rx-rho,cy-rho,rx+rho,cy+rho,fill=glow,outline=INK,width=1.2);c.create_line(rx-5,cy-5,rx+5,cy+5,fill=INK,width=1);c.create_line(rx-5,cy+5,rx+5,cy-5,fill=INK,width=1)
        txt(sx,H-24,r'$L$ = '+mathnum(p.L,2)+' m');txt(rx,H-24,r'$L_\mathrm{R}$ = '+mathnum(p.LR,2)+r' m')
        txt(sx,H-8,'Rot + / blau −; Strom grün',MUTED);txt(rx,H-8,r'$\alpha$ = '+mathnum(p.alpha,1)+'°',MUTED)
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
    def assertClose(self,a,b,rtol=1e-10,atol=1e-12):np.testing.assert_allclose(a,b,rtol=rtol,atol=atol)
    def test_nodes(self):
        for n in (1,3,5):
            p=replace(Params(),n=n);x=np.array([-p.L/2,p.L/2])
            for t in (0.,.11/p.f,.25/p.f):self.assertClose(distribution(p,x,t)[0],0)
    def test_charge_antinodes(self):
        for n in (1,3,5):
            p=replace(Params(),n=n)
            self.assertClose(np.abs(distribution(p,[-p.L/2,p.L/2],.25/p.f)[1]),p.density_hat,atol=1e-16)
    def test_quadrature(self):
        p=Params();x=np.linspace(-.5,.5,20)
        self.assertClose(distribution(p,x,0)[1],0,atol=1e-16);self.assertClose(distribution(p,x,.25/p.f)[0],0)
        self.assertClose(distribution(p,x,.5/p.f)[0],-distribution(p,x,0)[0])
    def test_continuity_finite_difference(self):
        for L in (.3,1,3):
            for n in (1,3,5):
                p=replace(Params(),L=L,n=n);x=np.linspace(-L/2,L/2,71);t=.13/p.f;dt=1e-5/p.f;dx=1e-5*L
                dQ=(distribution(p,x,t+dt)[1]-distribution(p,x,t-dt)[1])/(2*dt);dI=(distribution(p,x+dx,t)[0]-distribution(p,x-dx,t)[0])/(2*dx)
                self.assertClose(dQ,-dI,rtol=1e-7,atol=1e-7)
    def test_integral_charge(self):
        for n in (1,3,5):
            p=replace(Params(),n=n);t=.18/p.f;xx=np.linspace(0,p.L/2,16001);integ=np.trapezoid(distribution(p,xx,t)[1],xx)
            self.assertClose(integ,half_charge(p,t),rtol=2e-7,atol=1e-17)
            self.assertClose(np.trapezoid(distribution(p,np.linspace(-p.L/2,p.L/2,16001),t)[1],np.linspace(-p.L/2,p.L/2,16001)),0,atol=1e-16)
    def test_half_charge_derivative(self):
        for n in (1,3,5):
            p=replace(Params(),n=n);t=.23/p.f;dt=1e-5/p.f
            self.assertClose((half_charge(p,t+dt)-half_charge(p,t-dt))/(2*dt),distribution(p,0,t)[0],rtol=1e-7)
    def test_resonance(self):
        for L in (.3,1,3):
            for n in (1,3,5):
                p=Params(L=L,n=n,LR=L/n);self.assertClose(p.f,p.fR);self.assertClose(p.eta,1);self.assertClose(p.wavelength,2*L/n)
    def test_receiver_polarization(self):
        p=Params();self.assertClose(replace(p,alpha=90).eta,0);self.assertClose(replace(p,alpha=45).eta,.5);self.assertLess(replace(p,LR=.7).eta,p.eta)
    def test_local_indicators(self):
        p=Params();self.assertClose(indicators(replace(p,xi=0)),[1,0]);self.assertClose(indicators(replace(p,xi=.5)),[0,1])
    def test_invalid(self):
        for key,v in [('L',0),('LR',0),('Ihat',0),('alpha',91),('xi',.6),('n',2),('L',float('nan'))]:
            with self.assertRaises(ValueError):replace(Params(),**{key:v})
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
