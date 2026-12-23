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
def signal(p,amplitude,tau):
    """Quasistatic emitter amplifier with sinusoidal drive. V, mA."""
    t=np.asarray(tau,float);u=p.Uin+amplitude*np.sin(2*np.pi*t)
    ib=np.maximum(0,(u-UBE_ON)/p.Rb);ic=np.minimum(p.beta*ib,(p.Ucc-UCE_SAT)/p.Rc)
    out=p.Ucc-p.Rc*ic
    return u,out,ib,ic
def clip_fractions(p,amplitude):
    if amplitude<=0:return (float(p.Uin<=UBE_ON),float(p.Uin>=threshold(p)))
    cdf=lambda x:.5+math.asin(max(-1,min(1,x)))/math.pi
    return cdf((UBE_ON-p.Uin)/amplitude),1-cdf((threshold(p)-p.Uin)/amplitude)
def active_gain(p):return -p.beta*p.Rc/p.Rb
def swing_ratio(p,amplitude):
    if amplitude<=0:return None
    return abs(model(p,p.Uin+amplitude).uce-model(p,p.Uin-amplitude).uce)/(2*amplitude)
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
        self.root=root;self.p=DEFAULT;self._sync=False;self._programmed={};self.mode="Schalter";self.amplitude=.10;self.speed=1.;self.tau=0.;self.running=False;self.job=None;self.last=0.
        root.title("02 – Exkurs: Der Transistor als Schalter und Verstärker");root.geometry("1326x722");root.minsize(1000,660);root.configure(bg=BG);root.protocol("WM_DELETE_WINDOW",self.close)
        font=setup_math_typography(root);st=_ttk.Style(root);st.theme_use("clam");st.configure(".",font=(font,10),foreground=INK);st.configure("TFrame",background=BG);st.configure("TLabel",background=BG,foreground=INK);st.configure("TCheckbutton",background=BG);st.configure("TLabelframe",background=BG);st.configure("TLabelframe.Label",font=(font,12,"bold"),foreground=NAVY,background=BG)
        _ttk.Label(root,text="02 – Exkurs: Der Transistor als Schalter und Verstärker",font=(font,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        MathLabel(root,text=r"NPN-Emitterschaltung · $U_\mathrm{BE}$ ≈ 0,70 V bei Leitung; $U_\mathrm{CE,sat}$ ≈ 0,20 V.",size=10).pack(anchor="w",padx=12,pady=(0,5))
        self.status=_tk.StringVar(value="");_ttk.Label(root,textvariable=self.status,foreground=MUTED).pack(side="bottom",fill="x",padx=10,pady=2)
        body=_ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);body.columnconfigure(1,weight=1);body.rowconfigure(0,weight=1)
        side=_ttk.Frame(body);side.grid(row=0,column=0,sticky="nsw",padx=(0,7));self.side=side
        plot=_ttk.Frame(body);plot.grid(row=0,column=1,sticky="nsew")
        self.entries={};self.scales={};self.vars={};self.labels={}
        modebox=_ttk.LabelFrame(side,text="Versuch",padding=2);modebox.pack(fill="x")
        self.modevar=_tk.StringVar(value="Schalter");self.modebox=_ttk.Combobox(modebox,values=["Schalter","Verstärker"],state="readonly",textvariable=self.modevar,width=24);self.modebox.pack(fill="x");self.modebox.bind("<<ComboboxSelected>>",self.select_mode)
        self.presetbar=_ttk.Frame(modebox);self.presetbar.pack(fill="x",pady=2)
        self.off=_ttk.Button(self.presetbar,text="Sperren / Aus",command=lambda:self.set_u(0));self.off.pack(side="left",expand=True,fill="x")
        self.on=_ttk.Button(self.presetbar,text="Schalten / Ein",command=lambda:self.set_u(min(10,max(3.,threshold(self.p)+.2))));self.on.pack(side="left",expand=True,fill="x",padx=3)
        self.amp=_ttk.Button(self.presetbar,text="Arbeitspunkt mittig",command=self.middle);self.amp.pack(side="left",expand=True,fill="x")
        self.params=_ttk.LabelFrame(side,text="Schaltungsparameter",padding=2);self.params.pack(fill="x");self.params.columnconfigure(1,weight=1)
        self.limits={**LIMITS,"amplitude":(0,1.5,.005),"speed":(.25,3,.25)}
        self.labels_text={**LABELS,"amplitude":r"$\hat u_\mathrm{ein}$ / V","speed":"Tempo / ×"}
        for r,k in enumerate(self.limits):self.addinput(self.params,r,k,self.limits[k],getattr(self.p,k) if k in LIMITS else getattr(self,k))
        self.anim=_ttk.LabelFrame(side,text="Steuerung",padding=2);self.anim.pack(fill="x")
        bar=_ttk.Frame(self.anim);bar.pack(fill="x")
        self.playbtn=_ttk.Button(bar,text="Start",command=self.play);self.playbtn.pack(side="left",expand=True,fill="x")
        self.rewindbtn=_ttk.Button(bar,text="Anfang",command=self.rewind);self.rewindbtn.pack(side="left",expand=True,fill="x",padx=3)
        self.reset_btn=_ttk.Button(bar,text="Startwerte",command=self.reset);self.reset_btn.pack(side="left",expand=True,fill="x")
        self.phasevar=_tk.DoubleVar(value=0.);phbar=_ttk.Frame(self.anim);phbar.pack(fill="x")
        self.phasescale=_ttk.Scale(phbar,from_=0,to=3,length=110,variable=self.phasevar,command=self.scrub);self.phasescale.pack(side="left",fill="x",expand=True)
        self.phaseval=_tk.StringVar(value=" ");MathLabel(phbar,textvariable=self.phaseval,size=9).pack(side="right",padx=(4,0))
        self.electrons=_tk.BooleanVar(value=False);self.fullrange=_tk.BooleanVar(value=False);self.characteristics=_tk.BooleanVar(value=False)
        self.options=_ttk.LabelFrame(side,text="Darstellung",padding=2);self.options.pack(fill="x")
        self.optrow=_ttk.Frame(self.options);self.optrow.pack(fill="x");self.flow=_ttk.Checkbutton(self.optrow,text="Elektronenfluss",variable=self.electrons,command=self.draw);self.flow.pack(side="left")
        self.charcheck=_ttk.Checkbutton(self.optrow,text="Kennlinien",variable=self.characteristics,command=lambda:(self.synchronize(),self.draw()));self.charcheck.pack(side="left",padx=4)
        self.rangecheck=_ttk.Checkbutton(self.options,text="Kennlinie: ganze 0–10 V",variable=self.fullrange,command=self.draw);self.rangecheck.pack(anchor="w")
        info=_ttk.LabelFrame(side,text="Betriebszustand",padding=2);info.pack(fill="x")
        self.region=_tk.StringVar();self.regionlab=_ttk.Label(info,textvariable=self.region,font=(font,10,"bold"));self.regionlab.pack(anchor="w")
        self.readout=_tk.StringVar(value=" ");self.readlabel=MathLabel(info,textvariable=self.readout,size=9);self.readlabel.pack(anchor="w")
        self.note=_tk.StringVar(value=" ");self.notelabel=MathLabel(info,textvariable=self.note,size=9,color=MUTED);self.notelabel.pack(anchor="w",pady=(2,0))
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,width_ratios=[1,1.10],left=.025,right=.93,top=.90,bottom=.15,wspace=.31,hspace=.62)
        self.circuit=self.fig.add_subplot(gs[:,0]);self.iax=self.fig.add_subplot(gs[0,1]);self.uax=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=plot);self.canvas.get_tk_widget().pack(fill="both",expand=True);self.canvas.mpl_connect("button_press_event",self.click)
        self.synchronize();self.draw()
    def addinput(self,side,row,k,limits,value):
        lo,hi,step=limits;self.labels[k]=MathLabel(side,text=self.labels_text[k],size=10);self.labels[k].grid(row=row,column=0,sticky="w",padx=(0,4))
        scale=_tk.Scale(side,from_=lo,to=hi,resolution=step,orient="horizontal",showvalue=False,length=120,width=12,borderwidth=0,highlightthickness=0,bg=BG,troughcolor="#dce4ec",activebackground=BLUE,command=lambda value,k=k:self.slider(k,value))
        scale.set(value);scale.grid(row=row,column=1,sticky="ew")
        v=_tk.StringVar(value=fmt(value));e=_ttk.Entry(side,textvariable=v,width=7,justify="right");e.grid(row=row,column=2,sticky="e",padx=(4,0));e.bind("<Return>",lambda ev,k=k:self.change(k,self.vars[k].get()));e.bind("<FocusOut>",lambda ev,k=k:self.change(k,self.vars[k].get()))
        self.vars[k]=v;self.entries[k]=e;self.scales[k]=scale
    def synchronize(self):
        self._sync=True;isamp=self.mode=="Verstärker"
        for k in self.vars:
            val=getattr(self.p,k) if k in LIMITS else getattr(self,k);self.vars[k].set(fmt(val,0 if k=="beta" else 3 if k in ("Uin","amplitude") else 2));self.scales[k].set(val);self._programmed[k]=float(self.scales[k].get())
            for w in (self.labels[k],self.entries[k],self.scales[k]):
                if k not in ("amplitude","speed") or isamp:w.grid()
                else:w.grid_remove()
        self.labels["Uin"]._math_text=r"$U_\mathrm{AP}$ / V" if isamp else LABELS["Uin"];self.labels["Uin"]._redraw_math()
        self.labels["Rc"]._math_text=r"$R_\mathrm{C}$ / k$\Omega$" if isamp else r"$R_\mathrm{L}$ / k$\Omega$";self.labels["Rc"]._redraw_math()
        if isamp:
            self.modebox.pack_forget();self.presetbar.pack_forget();self.modebox.configure(width=13);self.modebox.pack(side="left",fill="x",expand=True);self.presetbar.pack(side="left",fill="x",expand=True,padx=(3,0))
            self.off.pack_forget();self.on.pack_forget();self.amp.pack(side="left",expand=True,fill="x")
            self.reset_btn.pack_forget();self.playbtn.pack(side="left",expand=True,fill="x");self.rewindbtn.pack(side="left",expand=True,fill="x",padx=3);self.reset_btn.pack(side="left",expand=True,fill="x");self.phasescale.master.pack(fill="x");self.charcheck.pack(side="left",padx=4)
        else:
            self.modebox.pack_forget();self.presetbar.pack_forget();self.modebox.configure(width=24);self.modebox.pack(fill="x");self.presetbar.pack(fill="x",pady=2)
            self.amp.pack_forget();self.off.pack(side="left",expand=True,fill="x");self.on.pack(side="left",expand=True,fill="x",padx=3)
            self.playbtn.pack_forget();self.rewindbtn.pack_forget();self.phasescale.master.pack_forget();self.charcheck.pack_forget()
        if not isamp or self.characteristics.get():self.rangecheck.pack(anchor="w");self.rangecheck.state(["!disabled"])
        else:self.rangecheck.pack_forget();self.rangecheck.state(["disabled"])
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
        lo,hi,step=self.limits[k];val=round(max(lo,min(hi,lo+round((val-lo)/step)*step)),3)
        if k in LIMITS:self.p=replace(self.p,**{k:val})
        else:setattr(self,k,val)
        self.synchronize();self.draw()
    def select_mode(self,*_):
        new=self.modevar.get()
        if new==self.mode:return
        self.stop();self.tau=0.;self.mode=new;self.characteristics.set(False)
        if new=="Verstärker":self.p=replace(self.p,Uin=min(10,(UBE_ON+threshold(self.p))/2))
        else:self.p=replace(self.p,Uin=0.)
        self.synchronize();self.draw()
    def set_u(self,value):
        self.p=replace(self.p,Uin=round(max(0,min(10,float(value))),3));self.synchronize();self.draw()
    def middle(self):self.set_u(min(10,(UBE_ON+threshold(self.p))/2))
    def reset(self):
        self.stop();self.p=DEFAULT;self.mode="Schalter";self.modevar.set(self.mode);self.amplitude=.1;self.speed=1.;self.tau=0.;self.electrons.set(False);self.fullrange.set(False);self.characteristics.set(False);self.synchronize();self.draw()
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.mode!="Verstärker":return
        if self.running:self.stop();return
        if self.tau>=3:self.tau=0.
        self.running=True;self.last=time.monotonic();self.playbtn.configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.tau=min(3,self.tau+(now-self.last)*self.speed);self.last=now;self.draw(True)
        if self.tau>=3:self.stop()
        else:self.job=self.root.after(55,self.tick)
    def scrub(self,x):
        if self._sync:return
        self.stop();self.tau=float(x);self.draw()
    def rewind(self):self.stop();self.tau=0.;self.draw()
    def click(self,event):
        if (self.mode=="Schalter" or self.characteristics.get()) and event.inaxes in (self.iax,self.uax) and event.xdata is not None:self.set_u(event.xdata)
    def close(self):self.stop();self.root.destroy()
    def draw(self,synchronous=False):
        p=self.p;isamp=self.mode=="Verstärker";u=p.Uin+self.amplitude*math.sin(2*math.pi*self.tau) if isamp else p.Uin;d=model(p,u);self.region.set(d.region);self.regionlab.configure(foreground=REGIONINK[d.region])
        self.readout.set(r"$U_\mathrm{ein}$ = "+fmt(u,3)+r" V  ·  $U_\mathrm{BE}$ = "+fmt(d.ube)+r" V"+"\n"+r"$I_\mathrm{B}$ = "+fval(d.ib)+r" mA  ·  $I_\mathrm{C}$ = "+fval(d.ic)+r" mA" + "\n" +
            r"$I_\mathrm{E}$ = "+fval(d.ie)+r" mA  ·  $U_\mathrm{CE}$ = "+fmt(d.uce)+r" V")
        icmax=(p.Ucc-UCE_SAT)/p.Rc
        self.on.configure(text="Schalten / Ein" if threshold(p)<=10 else "Max. Eingang")
        if isamp:
            low,high=clip_fractions(p,self.amplitude);g=swing_ratio(p,self.amplitude)
            self.note.set(r"$v_{\mathrm{u,aktiv}}$ = "+fval(active_gain(p),2)+("  ·  Hubverhältnis "+fmt(g,2) if g is not None else "  ·  kein Wechselanteil")+"\n"+f"Sperre / Sättigung: {fmt(low*100,1)} / {fmt(high*100,1)} %")
            self.status.set("Kennlinien: DC-Arbeitspunkt anklicken; Schaltung zeigt jeweiligen Sinuszustand." if self.characteristics.get() else "Zeitlupe: 1 s = 1 Periode bei Tempo 1. Ausgang invertiert; blau/orange = Sperre/Sättigung.")
        else:
            self.note.set(r"$P_\mathrm{L}$ = "+fval(d.power,2)+" mW  ·  Lastleistung "+fmt(100*(d.ic/icmax)**2,0)+" %\n"+r"$U_{\mathrm{ein,sat}}$ = "+fval(threshold(p),3)+" V"+(" (bei 10 V nicht erreichbar)" if threshold(p)>10 else ""))
            self.status.set("Lampe als ohmsche Ersatzlast: Helligkeit symbolisch über Leistung. NPN-Schaltsymbol bleibt unverändert.")
        self.draw_circuit(p,d)
        if isamp and not self.characteristics.get():self.draw_signal(p,d)
        else:self.draw_plots(p,model(p))
        self.phaseval.set(f"$t/T$ = {fmt(self.tau,2)}");self._sync=True;self.phasevar.set(self.tau);self._sync=False
        if synchronous:self.canvas.draw()
        else:self.canvas.draw_idle()
    def draw_signal(self,p,d):
        t=np.linspace(0,self.tau,max(2,int(220*self.tau)+2));u,out,ib,ic=signal(p,self.amplitude,t)
        self.signal_data=(t,u,out);margin=max(.04,.18*self.amplitude);lo=p.Uin-self.amplitude-margin;hi=p.Uin+self.amplitude+margin
        for ax,vals,title,lab,color,ylim in [(self.iax,u,"Sinusförmiger Eingang",r"$U_\mathrm{ein}$ / V",BLUE,(lo,hi)),(self.uax,out,"Ausgang (Kollektor – Emitter)",r"$U_\mathrm{CE}$ / V",PURPLE,(min(0,.2),p.Ucc*1.12))]:
            ax.clear();ax.set_title(title,fontsize=11,color=NAVY,pad=4);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
            ax.set_xlim(0,3);ax.set_ylim(*ylim);ax.set_xlabel(r"$t/T$",fontsize=9);ax.set_ylabel(lab,fontsize=9);ax.plot(t,vals,color=color,lw=2);ax.plot([self.tau],[vals[-1]],"o",color=color,ms=4)
            ax.tick_params(labelsize=8,colors=INK);ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
            # Highlight intervals actually reached; no future curve.
            ax.fill_between(t,0,1,where=u<=UBE_ON,color=BLUE,alpha=.12,transform=ax.get_xaxis_transform())
            ax.fill_between(t,0,1,where=u>=threshold(p),color=ORANGE,alpha=.20,transform=ax.get_xaxis_transform())
        self.iax.axhline(p.Uin,color=MUTED,lw=.9,ls="--",label="Arbeitspunkt")
        self.iax.axhline(UBE_ON,color=BLUE,lw=.8,ls=":");self.iax.axhline(threshold(p),color=ORANGE,lw=.8,ls=":")
        self.uax.axhline(.2,color=ORANGE,lw=.8,ls=":");self.uax.axhline(p.Ucc,color=BLUE,lw=.8,ls=":")
        lin=model(p).uce+active_gain(p)*(u-p.Uin)
        self.uax.plot(t,lin,color=MUTED,lw=1,ls="--",label="Linear (nur aktiv)") if model(p).region=="Aktiver Bereich" else None
        self.uax.set_ylim(0,p.Ucc*1.12);self.iax.set_ylim(lo,hi)
        self.iax.legend(fontsize=8,loc="upper right");handles=[Rectangle((0,0),1,1,color=BLUE,alpha=.12,label="Sperre"),Rectangle((0,0),1,1,color=ORANGE,alpha=.20,label="Sättigung")]
        if model(p).region=="Aktiver Bereich":handles.append(Line2D([0],[0],color=MUTED,ls="--",label="Linear (nur aktiv)"))
        self.uax.legend(handles=handles,fontsize=8,loc="upper right",ncol=2)
    def draw_circuit(self,p,d):
        ax=self.circuit;ax.clear();ax.set_aspect("equal",adjustable="box");ax.set_xlim(-.15,10.8);ax.set_ylim(-.9,10.7);ax.axis("off")
        ax.set_title("Schalter mit Lampe" if self.mode=="Schalter" else "Emitterschaltung (NPN)",loc="left",fontsize=12,color=NAVY,pad=6)
        def wire(xs,ys,c=INK,lw=1.6):ax.plot(xs,ys,color=c,lw=lw,solid_capstyle="round")
        def text(x,y,s,c=INK,size=10,ha="center",va="center"):ax.text(x,y,s,color=c,fontsize=size,ha=ha,va=va)
        def node(x,y):ax.scatter([x],[y],s=18,color=INK,zorder=3)
        def resistor(x1,y1,x2,y2):
            ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,lw=1.6,edgecolor=INK))
        # Base source: left rail is a complete loop through R_B, B-E and common ground.
        wire([1,1,2.4],[2.56 if self.mode=="Verstärker" else 2.25,5.25,5.25]);resistor(2.4,4.96,4.12,5.54);wire([4.12,5.45],[5.25,5.25])
        if self.mode=="Verstärker":
            # Signal source with AC plus DC bias, voltage defined toward common ground.
            ax.add_patch(Circle((1,2.04),.52,facecolor=WHITE,lw=1.5,edgecolor=INK))
            u=np.linspace(0,2*np.pi,80);wire(.67+.66*u/(2*np.pi),2.04+.18*np.sin(u),BLUE,1.4);wire([1,1],[1.52,1.42])
            text(1.13,2.78,r"$U_\mathrm{ein}(t)$",BLUE,9,ha="left")
        else:
            wire([1,1],[1.75,1.42]);wire([.52,1.48],[2.25,2.25]);wire([.7,1.3],[1.75,1.75])
            text(.25,2.25,"+",size=11);text(.25,1.75,"−",size=11);text(.83,3.8,r"$U_{\mathrm{ein}}$",BLUE,10,ha="right")
        text(3.25,5.85,r"$R_{\mathrm{B}}$",BLUE)
        # transistor symbol: base bar, collector and emitter. Arrow on emitter is fixed symbol.
        ax.add_patch(Circle((6.3,5.25),1.48,fill=False,lw=1.2,edgecolor=MUTED))
        wire([5.45,5.45],[4.32,6.18],lw=2.2);wire([5.45,7.15],[5.77,6.98]);wire([5.45,7.15],[4.73,3.52])
        ax.add_patch(FancyArrowPatch((6.12,4.25),(6.92,3.69),arrowstyle="-|>",mutation_scale=15,color=INK,lw=1.6))
        text(5.1,5.85,"B",size=11);text(7.46,7.06,"C",size=11);text(7.45,3.65,"E",size=11)
        # Collector resistor and independent DC supply, with common return.
        wire([7.15,7.15],[6.98,7.72])
        if self.mode=="Schalter":
            ratio=(d.ic/((p.Ucc-UCE_SAT)/p.Rc))**2;fill=(1.,1.-.10*ratio,1.-.82*ratio)
            self.lamp=Circle((7.15,8.46),.74,facecolor=fill,edgecolor=INK,lw=1.6);ax.add_patch(self.lamp)
            wire([6.63,7.67],[7.94,8.98]);wire([6.63,7.67],[8.98,7.94])
            if ratio>.02:
                for th in [0,.45,math.pi-.45,math.pi]:wire([7.15+.84*math.cos(th),7.15+.99*math.cos(th)],[8.46+.84*math.sin(th),8.46+.99*math.sin(th)],ORANGE,1.7)
        else:resistor(6.86,7.72,7.44,9.20)
        wire([7.15,7.15,9.65,9.65],[9.20,9.73,9.73,2.25])
        wire([9.65,9.65],[1.75,1.42]);wire([9.17,10.13],[2.25,2.25]);wire([9.35,9.95],[1.75,1.75])
        text(10.47,2.25,"+",size=11);text(10.47,1.75,"−",size=11);text(9.98,3.8,r"$U_0$",RED,10,ha="left");text(6.18,8.48,r"$R_\mathrm{L}$" if self.mode=="Schalter" else r"$R_\mathrm{C}$",RED,10,ha="right")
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
        if self.mode=="Schalter":z=z*z
        ax.add_patch(Rectangle((.6,8.10),3.7,.35,facecolor=BG,edgecolor=BORDER,lw=1))
        if z>0:ax.add_patch(Rectangle((.6,8.10),3.7*z,.35,facecolor=RED,edgecolor="none",alpha=.85))
        text(.6,8.77,"Lampenleistung" if self.mode=="Schalter" else "Laststrom",RED,9,ha="left")
        text(.6,7.70,fmt(100*z,0)+(r" % von $P_\mathrm{L,max}$" if self.mode=="Schalter" else r" % von $I_{\mathrm{C,max}}$"),MUTED,9,ha="left")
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
    def test_sine_gain(self):
        p=Parameters(.94,5,10,1,100);u,v,*_=signal(p,.1,np.linspace(0,1,121));self.assertTrue(np.allclose(v,2.6-10*(u-.94)));self.assertEqual(clip_fractions(p,.1),(0.,0.))
    def test_sine_clipping(self):
        p=Parameters(.94,5,10,1,100);self.assertTrue(np.allclose(signal(p,.5,[.25,.75])[1],[.2,5.]));self.assertAlmostEqual(swing_ratio(p,.5),4.8)
        l,h=clip_fractions(p,.5);self.assertAlmostEqual(l,h);self.assertGreater(l,0)
    def test_dc_and_zero_amplitude(self):
        p=Parameters(.94,5,10,1,100);u,v,*_=signal(p,0,[0,.25,.5]);self.assertTrue(np.allclose(u,.94));self.assertTrue(np.allclose(v,2.6));self.assertIsNone(swing_ratio(p,0))
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=_tk.Tk();App(root);root.mainloop()
