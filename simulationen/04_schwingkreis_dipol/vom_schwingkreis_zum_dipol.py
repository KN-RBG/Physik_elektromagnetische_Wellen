#!/usr/bin/env python3
"""04 – Vom geschlossenen Schwingkreis zum Dipol | JG1/JG2.
Eigenständig, Python 3, NumPy, Matplotlib, Tkinter, Pillow.
Schematischer Übergang: konzentrierter LC-Kreis -> verteilter Halbwellendipol.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math,sys,time,unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import FancyArrowPatch,Circle
from matplotlib.offsetbox import AnnotationBbox,DrawingArea
from matplotlib.lines import Line2D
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


INK="#253946";NAVY="#203248";RED="#b6383d";BLUE="#1759a7";GREEN="#16805d";PURPLE="#805ca4";ORANGE="#b56c18";MUTED="#536477";GRID="#dce4ec";BG="#f5f7fa";WHITE="#ffffff"
C0=299792458.
STAGES=("0 – Klassischer LC-Kreis","1 – Spule: eine Windung","2 – Größerer Plattenabstand","3 – Maximaler Plattenabstand","4 – Kleinere Platten","5 – Offener Stabdipol")
NOTES=("Konzentrierter LC-Kreis, idealisiert.","Weniger Windungen: L kleiner.","Größerer Plattenabstand: C kleiner.","Übergang zum verteilten System.","Weitere Öffnung: keine LC-Zahlen.","Idealer dünner Halbwellendipol.")
# Illustrative lumped values, not calculated from the sketches.
LC=((1e-6,100e-12),(.25e-6,100e-12),(.25e-6,25e-12))
LIMITS={"U":(1.,10.,.5),"ell":(.5,2.,.05),"r":(2.,5.,.1),"speed":(.25,3.,.25)}
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
@dataclass(frozen=True)
class Params:
    stage:int=0
    U:float=5.
    ell:float=1.
    r:float=3.
    def __post_init__(self):
        if self.stage not in range(6):raise ValueError("Stufe")
        for k in ("U","ell","r"):
            a,b,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not a<=v<=b:raise ValueError(k)
    @property
    def lumped(self):return self.stage<3
    @property
    def dipole(self):return self.stage==5
    @property
    def lc(self):return LC[self.stage] if self.lumped else None
    @property
    def freq(self):
        if self.lumped:
            L,C=self.lc;return 1/(2*math.pi*math.sqrt(L*C))
        if self.dipole:return C0/(2*self.ell)
        return None
    @property
    def period(self):return 1/self.freq if self.freq else None
    @property
    def qhat(self):return self.lc[1]*self.U if self.lumped else None
    @property
    def ihat(self):return 2*math.pi*self.freq*self.qhat if self.lumped else None
    @property
    def energy(self):return .5*self.lc[1]*self.U**2 if self.lumped else None
DEFAULT=Params()
def local(p,tau):
    """Normalized phase: tau=t/T. Q>0 on upper plate; I positive into it.
    Only for lumped stages physical energies are defined.
    For opened stages q/i are phase markers of end charge and central current.
    """
    a=2*np.pi*np.asarray(tau,float);q=np.cos(a);i=-np.sin(a)
    return dict(q=q,i=i,el=q*q if p.lumped else None,mag=i*i if p.lumped else None)
def far(tau,r,side=1):
    """Illustrative transverse, monochromatic radiation in steady state,
    normalized by local amplitude. Retarded phase 2*pi*(tau-r/lambda).
    E along +y, cB along +z for outgoing +x; B sign reverses on left.
    Not a quantitative radiation-pattern or near-field computation.
    """
    q=np.cos(2*np.pi*(np.asarray(tau,float)-np.asarray(r,float)))
    return q,side*q,side*q*q
class BFieldSymbol:
    """Geometric circle + dot (out) / diagonal cross (in), in display points.
    A DrawingArea preserves a true circle when the plot aspect or window changes.
    No font glyph is involved; exactly zero field has no direction marker.
    """
    def __init__(self,ax,x,y,size=15):
        area=DrawingArea(size,size,0,0)
        mid=size/2;radius=size*.43
        self.ring=Circle((mid,mid),radius,fill=False,edgecolor=BLUE,linewidth=1.35)
        self.dot=Circle((mid,mid),size*.105,facecolor=BLUE,edgecolor=BLUE,linewidth=.3)
        v=size*.235
        self.cross=(Line2D([mid-v,mid+v],[mid-v,mid+v],color=BLUE,lw=1.25,solid_capstyle="round"),
                    Line2D([mid-v,mid+v],[mid+v,mid-v],color=BLUE,lw=1.25,solid_capstyle="round"))
        for artist in (self.ring,self.dot,*self.cross):area.add_artist(artist)
        self.area=area
        self.annotation=AnnotationBbox(area,(x,y),frameon=False,pad=0,box_alignment=(.5,.5),annotation_clip=False,zorder=6)
        ax.add_artist(self.annotation)
        self.direction=None
        self.set_state(True,0,False)
    def set_state(self,out,magnitude,visible=True):
        magnitude=max(0.,min(1.,float(magnitude)))
        active=bool(visible and magnitude>0.)
        self.direction=("out" if out else "in") if active else None
        self.annotation.set_visible(active)
        self.ring.set_visible(active);self.dot.set_visible(active and out)
        for line in self.cross:line.set_visible(active and not out)
        for artist in (self.ring,self.dot,*self.cross):artist.set_alpha(magnitude)
    def get_visible(self):return self.annotation.get_visible()

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root)
        root.title("04 – Vom geschlossenen Schwingkreis zum Dipol")
        root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        style=ttk.Style(root);style.theme_use("clam");style.configure(".",font=(UI_FONT,10),foreground=INK)
        style.configure("TFrame",background=BG);style.configure("TLabelframe",background=BG)
        style.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG)
        style.configure("TLabel",background=BG);style.configure("TCheckbutton",background=BG)
        style.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        self.p=DEFAULT;self.speed=1.;self.tau=0.;self.running=False;self.busy=False;self.job=None;self.last=0.;self.vars={};self.scales={};self.entries={};self.labels={}
        ttk.Label(root,text="04 – Vom geschlossenen Schwingkreis zum Dipol",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        ttk.Label(root,text="Kursstufe JG1/JG2 · Nahfeld, Energiewechsel und Ausbreitung der elektromagnetischen Welle",style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar(value="Bereit");ttk.Label(root,textvariable=self.status,style="Sub.TLabel",anchor="w").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);body.columnconfigure(1,weight=1);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsw",padx=(0,7))
        mode=ttk.LabelFrame(left,text="Öffnung des Schwingkreises",padding=5);mode.pack(fill="x")
        self.stagevar=tk.StringVar(value=STAGES[0]);self.stagebox=ttk.Combobox(mode,values=STAGES,state="readonly",textvariable=self.stagevar,width=29);self.stagebox.pack(fill="x");self.stagebox.bind("<<ComboboxSelected>>",self.select_stage)
        buttons=ttk.Frame(mode);buttons.pack(fill="x",pady=3)
        self.prev=ttk.Button(buttons,text="← Vorherige",command=lambda:self.set_stage(self.p.stage-1));self.prev.pack(side="left",expand=True,fill="x")
        self.next=ttk.Button(buttons,text="Nächste →",command=lambda:self.set_stage(self.p.stage+1));self.next.pack(side="left",expand=True,fill="x",padx=(3,0))
        self.note=tk.StringVar(value="");ttk.Label(mode,textvariable=self.note,wraplength=310,style="Sub.TLabel").pack(anchor="w")
        par=ttk.LabelFrame(left,text="Versuchsparameter",padding=5);par.pack(fill="x");par.columnconfigure(1,weight=1)
        for i,(k,lbl) in enumerate([("U",r"$\hat U_\mathrm{C}$ / V"),("ell",r"Dipollänge $l$ / m"),("r",r"Messort $r/\lambda$"),("speed","Tempo / ×")]):
            lo,hi,step=LIMITS[k];self.labels[k]=MathLabel(par,text=lbl,size=10);self.labels[k].grid(row=i,column=0,sticky="w",pady=1)
            v=tk.StringVar(value=fmt(getattr(self.p,k) if k!="speed" else self.speed));self.vars[k]=v
            sc=ttk.Scale(par,from_=lo,to=hi,length=126,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3,pady=2);sc.set(float(v.get().replace(",",".")));self.scales[k]=sc
            e=ttk.Entry(par,width=7,justify="right",textvariable=v);e.grid(row=i,column=2,sticky="e",pady=2);e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k));self.entries[k]=e
        anim=ttk.LabelFrame(left,text="Animation",padding=5);anim.pack(fill="x")
        bar=ttk.Frame(anim);bar.pack(fill="x")
        self.playbtn=ttk.Button(bar,text="Start",command=self.play);self.playbtn.pack(side="left",expand=True,fill="x")
        self.rewindbtn=ttk.Button(bar,text="Anfang",command=self.rewind);self.rewindbtn.pack(side="left",expand=True,fill="x",padx=3)
        self.resetbtn=ttk.Button(bar,text="Startwerte",command=self.reset);self.resetbtn.pack(side="left",expand=True,fill="x")
        ttk.Label(anim,text="Zeitlupe: 1 s = 1 Periode bei Tempo 1",style="Sub.TLabel").pack(anchor="w")
        self.phasevar=tk.DoubleVar(value=0);self.phasescale=ttk.Scale(anim,from_=0,to=3,variable=self.phasevar,command=self.scrub);self.phasescale.pack(fill="x",pady=3)
        self.phase=tk.StringVar(value=" ");MathLabel(anim,textvariable=self.phase,size=9).pack(anchor="w")
        self.fields=tk.BooleanVar(value=True);self.fieldcheck=ttk.Checkbutton(anim,text="Lokale Feldpfeile",variable=self.fields,command=self.render);self.fieldcheck.pack(anchor="w")
        self.farfields=tk.BooleanVar(value=True);self.farcheck=ttk.Checkbutton(anim,text="Strahlungsfeld (Dipol, idealisiert)",variable=self.farfields,command=self.render);self.farcheck.pack(anchor="w")
        info=ttk.LabelFrame(left,text="Physikalische Größen",padding=5);info.pack(fill="x")
        self.read=tk.StringVar(value=" ");self.readlabel=MathLabel(info,textvariable=self.read,size=10);self.readlabel.pack(anchor="w")
        self.live=tk.StringVar(value=" ");self.livelabel=MathLabel(info,textvariable=self.live,size=9);self.livelabel.pack(anchor="w",pady=(4,0))
        graph=ttk.Frame(body);graph.grid(row=0,column=1,sticky="nsew")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor=WHITE);self.fig.subplots_adjust(left=.10,right=.93,top=.92,bottom=.12,hspace=.50,wspace=.31)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.15,1.]);self.aLocal=self.fig.add_subplot(gs[0,0]);self.aFar=self.fig.add_subplot(gs[0,1]);self.aPhase=self.fig.add_subplot(gs[1,0]);self.aEnergy=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=graph);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        root.protocol("WM_DELETE_WINDOW",self.close);self.sync();self.render()
    def sync(self):
        p=self.p;self.busy=True
        for k,v in self.vars.items():
            value=self.speed if k=="speed" else getattr(p,k);v.set(fmt(value));self.scales[k].set(value)
            enabled=k=="speed" or k=="U" and p.lumped or k in ("ell","r") and p.dipole
            for w in (self.scales[k],self.entries[k]):w.state(["!disabled"] if enabled else ["disabled"])
            for w in (self.labels[k],self.scales[k],self.entries[k]):
                if enabled:w.grid()
                else:w.grid_remove()
        self.stagevar.set(STAGES[p.stage]);self.note.set(NOTES[p.stage]);self.prev.state(["disabled"] if p.stage==0 else ["!disabled"]);self.next.state(["disabled"] if p.stage==5 else ["!disabled"]);self.farcheck.state(["!disabled"] if p.dipole else ["disabled"]);self.busy=False
    def slider(self,k,raw):
        if self.busy or k not in self.entries or self.entries[k].instate(["disabled"]):return
        lo,hi,step=LIMITS[k];self.set(k,min(hi,max(lo,lo+round((float(raw)-lo)/step)*step)))
    def commit(self,k):
        if self.busy or self.entries[k].instate(["disabled"]):return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi,_=LIMITS[k]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError
        except ValueError:
            self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def set(self,k,v):
        if k=="speed":self.speed=v;self.sync();return
        if v==getattr(self.p,k):self.sync();return
        self.p=replace(self.p,**{k:v})
        if k!="r":self.stop();self.tau=0.
        self.sync();self.render()
    def select_stage(self,*_):self.set_stage(STAGES.index(self.stagevar.get()))
    def set_stage(self,n):
        n=max(0,min(5,n))
        if n==self.p.stage:return
        self.p=replace(self.p,stage=n);self.stop();self.tau=0.;self.sync();self.render()
    def scrub(self,x):
        if self.busy:return
        self.stop();self.tau=float(x);self.render()
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        if self.tau>=3:self.tau=0.
        self.running=True;self.last=time.monotonic();self.playbtn.configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.tau=min(3,self.tau+(now-self.last)*self.speed);self.last=now;self.render(True)
        if self.tau>=3:self.stop()
        else:self.job=self.root.after(55,self.tick)
    def rewind(self):self.stop();self.tau=0.;self.render()
    def reset(self):
        self.stop();self.p=DEFAULT;self.tau=0.;self.speed=1.;self.fields.set(True);self.farfields.set(True);self.sync();self.render()
    def close(self):self.stop();self.root.destroy()
    def axis(self,a,title,xlabel,ylabel,xlim,ylim):
        a.clear();a.set_title(title,fontsize=10,color=NAVY,pad=3);a.set_xlim(xlim);a.set_ylim(ylim);a.set_xlabel(xlabel,fontsize=9,labelpad=1);a.set_ylabel(ylabel,fontsize=9,labelpad=2);a.grid(True,color=GRID,lw=.6)
        a.spines[['top','right']].set_visible(False);a.tick_params(labelsize=8,colors=INK,pad=2)
        for ax in [a.xaxis,a.yaxis]:ax.set_major_locator(MaxNLocator(5));ax.set_major_formatter(FuncFormatter(lambda v,pos:fmt(v,2)))
    def schem(self):
        p=self.p;a=self.aLocal;a.clear();a.set_xlim(-1.3,1.3);a.set_ylim(-1.2,1.2);a.axis("off");a.set_title("Lokaler Feldwechsel (schematisch)",fontsize=10,pad=3,color=NAVY)
        N=int(p.stage);lw=2.2
        if N==0:
            # Closed lumped circuit: capacitor on right and solenoid on left.
            x=.60;yt=.22;yb=-.22
            a.plot([x,x,-.60,-.60],[yt,.84,.84,.50],color=INK,lw=lw);a.plot([x,x,-.60,-.60],[yb,-.84,-.84,-.50],color=INK,lw=lw)
            u=np.linspace(0,1,160);a.plot(-.60-.13*np.abs(np.sin(8*np.pi*u)),.50-u,color=INK,lw=lw)
            a.plot([x-.25,x+.25],[yt,yt],color=INK,lw=3);a.plot([x-.25,x+.25],[yb,yb],color=INK,lw=3)
            a.text(.99,.0,r"$C$",ha="center",va="center",color=INK,fontsize=10);a.text(-.92,0,r"$L$",ha="center",va="center",color=INK,fontsize=10)
            qpos=(x,yt+.10);qneg=(x,yb-.10);epos=(x,yt-.04);eneg=(x,yb+.04);bpos=(-.39,.38);bneg=(-.39,-.38);ipos=(0,.84);ineg=(-.34,.84)
        elif N in (1,2):
            # One loop with capacitor plates at the ends; arc opens further.
            ang=.24 if N==1 else .82;th=np.linspace(ang,2*np.pi-ang,240);x=.83*np.cos(th);y=.83*np.sin(th);a.plot(x,y,color=INK,lw=lw)
            xx=.83*math.cos(ang);yy=.83*math.sin(ang);vx=math.cos(ang) if N==2 else 1.;vy=math.sin(ang) if N==2 else 0.
            a.plot([xx-.22*vx,xx+.22*vx],[yy-.22*vy,yy+.22*vy],color=INK,lw=3)
            a.plot([xx-.22*vx,xx+.22*vx],[-yy+.22*vy,-yy-.22*vy],color=INK,lw=3)
            qpos=(xx-.14,yy+.12);qneg=(xx-.14,-yy-.12);epos=(xx+.14,yy-.04);eneg=(xx+.14,-yy+.04);bpos=(0,.22);bneg=(0,-.22);ipos=(-.83,-.18);ineg=(-.83,.18)
        else:
            # Opening the loop to a straight conductor with progressively smaller terminal plates.
            x=0.;yt=.86;yb=-.86;a.plot([0,0],[yb,yt],color=INK,lw=3)
            w=.35 if N==3 else .13 if N==4 else .0
            if w:a.plot([-w,w],[yt,yt],color=INK,lw=3);a.plot([-w,w],[yb,yb],color=INK,lw=3)
            qpos=(.16,yt+.02);qneg=(.16,yb-.02);epos=(.48,.66);eneg=(.48,-.66);bpos=(-.38,.22);bneg=(-.38,-.22);ipos=(0,-.27);ineg=(0,.27)
        # Current convention: positive I enters upper charge reservoir.
        if N==0:ipos,ineg=ineg,ipos # positive along upper wire to right
        self.static_geom=(qpos,qneg,epos,eneg,bpos,bneg,ipos,ineg)
    def render(self,synchronous=False):
        p=self.p;z=local(p,self.tau);q=float(z["q"]);i=float(z["i"])
        key=(p,self.fields.get(),self.farfields.get())
        static=key!=getattr(self,"_key",None)
        if static:
            self._key=key;self.schem();a=self.aLocal
            qp,qn,ep,en,bp,bn,ip,jp=self.static_geom
            self.charges=[a.text(*xy,"",fontsize=15,ha="center",va="center",weight="bold") for xy in [qp,qn]]
            self.eArrow=FancyArrowPatch(ep,en,arrowstyle="-|>",mutation_scale=12,color=RED,lw=2);a.add_patch(self.eArrow)
            self.iArrow=FancyArrowPatch(ip,jp,arrowstyle="-|>",mutation_scale=12,color=PURPLE,lw=2.3);a.add_patch(self.iArrow)
            self.eLabel=a.text(ep[0]+.10,(ep[1]+en[1])/2,r"$\vec E$",color=RED,fontsize=11,va="center")
            self.iLabel=a.text(ip[0]+.12,(ip[1]+jp[1])/2+.12,r"$I$",color=PURPLE,fontsize=10)
            # B direction: solenoid axis convention up for I positive; planar loop
            # positive current enters top plate clockwise (B into page).
            self.bArrow=FancyArrowPatch(bn,bp,arrowstyle="-|>",mutation_scale=12,color=BLUE,lw=2);a.add_patch(self.bArrow)
            self.bGlyphs=[BFieldSymbol(a,x,y,17) for x,y in ([(-.30,0),(.30,0)] if p.stage>=3 else [(0,0)])]
            self.bLabel=a.text((bp[0] if p.stage==0 else -.10)+.1,bp[1]+.12,r"$\vec B$",color=BLUE,fontsize=11)
            a.text(0,-1.13,"Rot: E-Feld · Blau: B-Feld · Violett: Strom",ha="center",fontsize=8,color=MUTED)
            self.aFar.clear();self.aFar.axis("off");self.aFar.set_title("Fernfeld (normierte Phase)",fontsize=10,pad=3,color=NAVY)
            if p.dipole and self.farfields.get():
                self.aFar.set_xlim(1.55,5.3);self.aFar.set_ylim(-1.35,1.35)
                self.aFar.axhline(0,color=MUTED,lw=1);self.aFar.axvline(p.r,color=PURPLE,ls="--",lw=1)
                self.aFar.annotate("Ausbreitung",xy=(5.12,.98),xytext=(3.72,.98),arrowprops={"arrowstyle":"->","color":MUTED},fontsize=9,color=MUTED,va="center")
                self.aFar.text(3.5,-1.22,r"$r/\lambda$   •   $\vec S$ nach außen",ha="center",fontsize=9,color=MUTED)
                for x in [2,3,4,5]:self.aFar.text(x,-.97,str(x),ha="center",fontsize=8,color=MUTED)
                xs=np.linspace(2,5,220);self.farline,=self.aFar.plot(xs,np.zeros_like(xs),color=RED,lw=1.6);self.farxs=xs
                self.radArrows=[];self.radB=[]
                for x in np.linspace(2,5,10):
                    fa=FancyArrowPatch((x,0),(x,.3),arrowstyle="-|>",mutation_scale=10,color=RED,lw=1.3);self.aFar.add_patch(fa);self.radArrows.append((x,fa))
                    bt=BFieldSymbol(self.aFar,x,-.76,13);self.radB.append((x,bt))
                self.aFar.text(1.85,.64,r"$\vec E$",fontsize=10,color=RED);self.aFar.annotate(r"$\vec B$",xy=(2,-.76),xytext=(-10,0),textcoords="offset points",ha="right",va="center",fontsize=10,color=BLUE)
            else:
                self.aFar.text(.5,.57,"Fernfeld hier nicht berechnet" if not p.dipole else "Strahlungsfeld ausgeblendet",ha="center",va="center",color=MUTED,fontsize=11,transform=self.aFar.transAxes)
                self.aFar.text(.5,.39,"Beim Öffnen reicht das Feld weiter\nin den Außenraum.\nStrahlung ist auch vorher möglich." if not p.dipole else "Anzeige mit Checkbox aktivieren.",ha="center",va="center",color=MUTED,fontsize=9,transform=self.aFar.transAxes)
            self.axis(self.aPhase,"Lokale Ladungs-/Stromphase",r"$t/T$","Normierte Größen",(0,3),(-1.14,1.14))
            self.qline,=self.aPhase.plot([],[],color=RED,lw=2,label=r"$Q/\hat Q$" if p.lumped else "Endladung (Phase)")
            self.iline,=self.aPhase.plot([],[],color=PURPLE,lw=2,label=r"$I/\hat I$" if p.lumped else "Mittelstrom (Phase)")
            self.aPhase.legend(fontsize=8,loc="upper right");self.qdot,=self.aPhase.plot([],[],"o",color=RED,ms=4);self.idot,=self.aPhase.plot([],[],"o",color=PURPLE,ms=4)
            if p.lumped:
                self.axis(self.aEnergy,"Energiewechsel im idealen LC-Kreis",r"$t/T$",r"$E/E_0$",(0,3),(-.04,1.12))
                self.elline,=self.aEnergy.plot([],[],color=RED,lw=2,label=r"$E_\mathrm{el}/E_0$")
                self.magline,=self.aEnergy.plot([],[],color=BLUE,lw=2,label=r"$E_\mathrm{mag}/E_0$")
                self.sumline,=self.aEnergy.plot([],[],color=INK,ls="--",lw=1.1,label=r"$E_\mathrm{ges}/E_0$");self.aEnergy.legend(fontsize=8,loc="upper right")
                self.eldot,=self.aEnergy.plot([],[],"o",color=RED,ms=4);self.magdot,=self.aEnergy.plot([],[],"o",color=BLUE,ms=4)
            elif p.dipole and self.farfields.get():
                self.axis(self.aEnergy,"Fernfeld am Messort (gleiche Phase)",r"$t/T$","Normierte Felder",(0,3),(-1.14,1.14))
                self.eradline,=self.aEnergy.plot([],[],color=RED,lw=2,label=r"$E_y/\hat E$")
                self.bradline,=self.aEnergy.plot([],[],color=BLUE,lw=1.5,ls="--",label=r"$cB_z/\hat E$");self.aEnergy.legend(fontsize=8,loc="upper right")
                self.eraddot,=self.aEnergy.plot([],[],"o",color=RED,ms=4);self.braddot,=self.aEnergy.plot([],[],"o",color=BLUE,ms=3,mfc=WHITE)
            else:
                self.aEnergy.clear();self.aEnergy.axis("off");self.aEnergy.set_title("Verteiltes System",fontsize=10,color=NAVY)
                self.aEnergy.text(.5,.56,"Keine LC-Energiebilanz",ha="center",fontsize=10,color=MUTED,transform=self.aEnergy.transAxes)
                self.aEnergy.text(.5,.36,"Ladungs- und Stromphase\nnur schematisch." if not p.dipole else "Fernfelddarstellung ausgeblendet.",ha="center",fontsize=9,color=MUTED,transform=self.aEnergy.transAxes)
        qp,qn,ep,en,bp,bn,ip,jp=self.static_geom
        for obj,positive in zip(self.charges,[q>=0,q<0]):
            obj.set_text("+" if positive else "−");obj.set_color(RED if positive else BLUE);obj.set_alpha(abs(q));obj.set_visible(abs(q)>1e-6)
        self.eArrow.set_positions(ep if q>=0 else en,en if q>=0 else ep);self.eArrow.set_alpha(abs(q));self.eArrow.set_visible(self.fields.get() and abs(q)>1e-6)
        self.iArrow.set_positions(ip if i>=0 else jp,jp if i>=0 else ip);self.iArrow.set_alpha(abs(i));self.iArrow.set_visible(abs(i)>1e-6)
        self.iLabel.set_visible(abs(i)>1e-6);self.eLabel.set_visible(self.fields.get());self.bLabel.set_visible(self.fields.get())
        self.bArrow.set_positions(bn if i>=0 else bp,bp if i>=0 else bn);self.bArrow.set_alpha(abs(i));self.bArrow.set_visible(self.fields.get() and p.stage==0 and abs(i)>1e-6)
        for n,g in enumerate(self.bGlyphs):
            # Positive current clockwise around loop: B into plane. Straight
            # conductor upward: left B out of plane, right B into plane.
            out=(i<0) if p.stage<3 else ((i>0) if n==0 else (i<0))
            g.set_state(out,abs(i),self.fields.get() and p.stage!=0 and abs(i)>1e-6)
        if p.dipole and self.farfields.get():
            e,b,s=far(self.tau,self.farxs);self.farline.set_ydata(.55*e)
            for x,ar in self.radArrows:
                ev=float(far(self.tau,x)[0]);ar.set_positions((x,0),(x,.55*ev));ar.set_visible(abs(ev)>1e-5)
            for x,g in self.radB:
                bv=float(far(self.tau,x)[1]);g.set_state(bv>=0,abs(bv),abs(bv)>1e-5)
        T=np.linspace(0,self.tau,max(2,int(220*self.tau)+2));u=local(p,T)
        self.qline.set_data(T,u["q"]);self.iline.set_data(T,u["i"]);self.qdot.set_data([self.tau],[q]);self.idot.set_data([self.tau],[i])
        if p.lumped:
            self.elline.set_data(T,u["el"]);self.magline.set_data(T,u["mag"]);self.sumline.set_data(T,u["el"]+u["mag"])
            self.eldot.set_data([self.tau],[q*q]);self.magdot.set_data([self.tau],[i*i])
        elif p.dipole and self.farfields.get():
            ee,bb,ss=far(T,p.r);self.eradline.set_data(T,ee);self.bradline.set_data(T,bb)
            self.eraddot.set_data([self.tau],[ee[-1]]);self.braddot.set_data([self.tau],[bb[-1]])
        if p.lumped:
            L,C=p.lc;read=f"$L$ = {fmt(L*1e6)} μH  ·  $C$ = {fmt(C*1e12)} pF\n$f$ = {fmt(p.freq/1e6)} MHz\n$T$ = {fmt(p.period*1e9)} ns  ·  $E_0$ = {fmt(p.energy*1e9)} nJ\nBeispielwerte, nicht geometrisch berechnet."
            live=f"$Q$ = {fmt(q*p.qhat*1e9)} nC  ·  $I$ = {fmt(i*p.ihat*1e3)} mA\n$E_\\mathrm{{el}}$ = {fmt(q*q*p.energy*1e9)} nJ\n$E_\\mathrm{{mag}}$ = {fmt(i*i*p.energy*1e9)} nJ"
        elif p.dipole:
            read=f"$l$ = {fmt(p.ell)} m  ·  $\\lambda$ ≈ {fmt(2*p.ell)} m\n$f$ ≈ {fmt(p.freq/1e6)} MHz\n$T$ ≈ {fmt(p.period*1e9)} ns  ·  $r$ = {fmt(p.r*2*p.ell)} m"
            ee,bb,ss=far(self.tau,p.r);live=f"Endladung norm.: {fmt(q)}  ·  Strom norm.: {fmt(i)}\n$E_y/\\hat E$ = {fmt(ee)}  ·  $c B_z/\\hat E$ = {fmt(bb)}"
        else:
            read="Verteilte elektrische und magnetische Felder.\nKeine Thomson-Formel für diese Geometrie."
            live=f"Endladung / Maximum = {fmt(q)}\nMittelstrom / Maximum = {fmt(i)}"
        if self.read.get()!=read:self.read.set(read)
        self.live.set(live);self.phase.set(f"$t/T$ = {fmt(self.tau)}"+(f"  ·  $t$ = {fmt(self.tau*p.period*1e9)} ns" if p.period else "  ·  nur Phase"))
        self.busy=True;self.phasevar.set(self.tau);self.busy=False
        self.status.set("Fernfeld: E und B in Phase und senkrecht; Kreis mit Punkt: aus der Ebene, Kreuz: hinein; periodische Vorgeschichte." if p.dipole else "Lokale Feldstärken wechseln phasenversetzt. Beide Felder können zugleich ungleich null sein.")
        if synchronous:self.canvas.draw()
        else:self.canvas.draw_idle()

if __name__=="__main__":
    if "--test" in sys.argv:
        class Tests(unittest.TestCase):
            def test_lc(self):
                for n in range(3):
                    p=replace(DEFAULT,stage=n);L,C=p.lc;self.assertAlmostEqual((2*np.pi*p.freq)**2*L*C,1);self.assertAlmostEqual(.5*L*p.ihat**2,p.energy,places=18)
            def test_energy(self):
                z=local(DEFAULT,np.linspace(0,3,501));self.assertTrue(np.allclose(z["el"]+z["mag"],1))
            def test_charge_current(self):
                q=local(DEFAULT,0);a=local(DEFAULT,.25);self.assertAlmostEqual(q["q"],1);self.assertAlmostEqual(q["i"],0);self.assertAlmostEqual(a["i"],-1)
            def test_distributed(self):
                for n in (3,4,5):
                    p=replace(DEFAULT,stage=n);self.assertIsNone(p.lc);self.assertIsNone(local(p,0)["el"])
                self.assertIsNone(replace(DEFAULT,stage=4).freq)
            def test_halfwave(self):
                for l in (.5,1,2):
                    p=replace(DEFAULT,stage=5,ell=l);self.assertAlmostEqual(2*l*p.freq,C0)
            def test_retarded(self):
                tau=np.linspace(0,3,300);r=2.7;e,b,s=far(tau,r);self.assertTrue(np.allclose(e,b));self.assertTrue(np.all(s>=0));self.assertTrue(np.allclose(e,far(tau+.13,r+.13)[0]))
                el,bl,sl=far(tau,r,-1);self.assertTrue(np.allclose(el,-bl));self.assertTrue(np.all(sl<=0))
        unittest.main(argv=[sys.argv[0]])
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
