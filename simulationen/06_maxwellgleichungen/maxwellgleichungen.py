#!/usr/bin/env python3
"""EW06 – Zeitlich veränderliche Felder und Maxwellgleichungen.
Eigenständig: Python 3, Tkinter, NumPy und Matplotlib. --test: numerische Modelltests.
Vier idealisierte Teilmodelle, kein vollständiger Maxwell-Feldlöser.
"""
import math
import sys
import time
import unittest
from dataclasses import dataclass
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator
import matplotlib
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans",
                           "font.size":10,"axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})

EPS0=8.8541878128e-12
MU0=4*math.pi*1e-7
BLUE="#246da3"; RED="#c83d42"; GREEN="#21815e"; INK="#253946"; GRAY="#6e8492"
NAVY="#16384d"; BG="#e8eff4"; LIGHT="#f1f6fa"; GRID="#d9e3eb"
MODES=("1 · Elektrische Quellen","2 · Magnetische Feldlinien","3 · Induktionsgesetz","4 · Verschiebungsstrom")
LAWS=(r"$\nabla\cdot\vec{E}=\rho/\varepsilon_0$",
      r"$\nabla\cdot\vec{B}=0$",
      r"$\nabla\times\vec{E}=-\partial\vec{B}/\partial t$",
      r"$\nabla\times\vec{B}=\mu_0\vec{j}+\mu_0\varepsilon_0\,\partial\vec{E}/\partial t$")
SIGNALS=("Sinus","Konstant","Lineare Rampe")
# label, symbol, unit, minimum, maximum, resolution, initial
PARAMS=(
 (("q","Ladung","q","nC",-20,20,.5,10),("r","Kugelradius","r","cm",2,28,.5,10)),
 (("b","Innenfeld","B₀","mT",-10,10,.5,5),("r","Kugelradius","r","cm",2,24,.5,12)),
 (("a","Feldamplitude","B₀","mT",0,100,1,50),("f","Frequenz","f","Hz",.1,3,.1,1),
  ("R","Feldradius","R","cm",3,15,.5,10),("r","Konturradius","r","cm",1,25,.5,12)),
 (("a","Feldamplitude","E₀","kV/m",0,200,2,100),("f","Frequenz","f","kHz",.1,20,.1,5),
  ("R","Plattenradius","R","cm",3,15,.5,10),("r","Konturradius","r","cm",1,25,.5,12))
)
def fmt(v,n=3):
    if not math.isfinite(float(v)): return "—"
    if abs(v)<5e-14: v=0
    return f"{v:.{n}f}".rstrip("0").rstrip(".").replace(".",",") or "0"
def tick(v,pos=None): return fmt(v,3)
def sci(v,n=3):
    """Mathtext with decimal comma and upright multiplication, no e notation."""
    if not math.isfinite(v): return r"\mathrm{undefiniert}"
    if v==0:return "0"
    exp=math.floor(math.log10(abs(v)))
    if -2<=exp<=3:return fmt(v,n).replace(",",r"{,}")
    return fmt(v/(10**exp),n).replace(",",r"{,}")+r"\cdot10^{"+str(exp)+"}"
def default_params(mode): return {x[0]:x[-1] for x in PARAMS[mode]}

def temporal(amplitude,f,cycles,signal):
    """cycles=t/T. Return signed field and physical time derivative."""
    c=np.asarray(cycles,dtype=float)
    if signal==0:
        sn=np.sin(2*np.pi*c);cs=np.cos(2*np.pi*c)
        return amplitude*np.where(abs(sn)<1e-14,0.,sn),amplitude*2*np.pi*f*np.where(abs(cs)<1e-14,0.,cs)
    if signal==1:return np.full_like(c,amplitude),np.zeros_like(c)
    # Right-hand derivative at start; post-ramp plateau at t=T, corner shown as convention.
    return amplitude*(2*np.clip(c,0,1)-1),np.where((c>=0)&(c<1),2*amplitude*f,0.)

def loop_area(r,R):return math.pi*min(r,R)**2
def loop_factor(r,R):
    if r<0 or R<=0:raise ValueError("radius")
    return 0. if r==0 else min(r,R)**2/(2*r)
def faraday(B0,f,r,R,cycles,signal):
    B,dB=temporal(B0,f,cycles,signal)
    E=-dB*loop_factor(r,R)
    return B,dB,E,-dB*loop_area(r,R)
def ampere(E0,f,r,R,cycles,signal):
    E,dE=temporal(E0,f,cycles,signal)
    ID=EPS0*dE*math.pi*R**2
    IDr=EPS0*dE*loop_area(r,R)
    B=MU0*EPS0*dE*loop_factor(r,R)
    return E,dE,B,ID,IDr
def gauss_charge(q,positions,cx,r):
    total=0.
    for x,qi in zip(positions,q):
        if qi==0:continue
        if math.isclose(abs(x-cx),r,abs_tol=1e-10,rel_tol=0.):return math.nan
        if abs(x-cx)<r:total+=qi
    return total
def electric_field(x,z,positions,charges):
    ex=np.zeros_like(x,dtype=float);ez=np.zeros_like(z,dtype=float)
    for xp,q in zip(positions,charges):
        dx=x-xp;rr=dx**2+z**2;rr=np.where(rr<1e-10,np.nan,rr)
        ex+=q/(4*math.pi*EPS0)*dx/rr**1.5;ez+=q/(4*math.pi*EPS0)*z/rr**1.5
    return ex,ez
MAGNET_RADIUS=.055
MAGNET_LINES=(.095,.145,.205,.27)
def magnetic_field(x,z,B0,a=MAGNET_RADIUS):
    """Uniformly magnetized sphere; B0 is the signed homogeneous interior B.
    The exterior point-dipole field is exact for this model. Normal B is
    continuous at the spherical boundary; the tangential jump is physical.
    """
    x,z=np.asarray(x,dtype=float),np.asarray(z,dtype=float)
    rr=x*x+z*z;inside=rr<=a*a
    den=np.where(inside,1.,rr**2.5)
    M=B0*a**3/2
    return np.where(inside,0.,3*M*x*z/den),np.where(inside,B0,M*(2*z*z-x*x)/den)
def magnetic_normal(theta,r,B0,a=MAGNET_RADIUS):
    return B0*(1. if r<=a else (a/r)**3)*np.cos(theta)
def magnetic_hemisphere_flux(r,B0,a=MAGNET_RADIUS):
    return math.pi*r*r*B0*(1. if r<=a else (a/r)**3)
def magnetic_closed_line(equator,a=MAGNET_RADIUS,n=241):
    """Return one analytic closed field line in the x>=0 meridional plane.

    Exterior: radius=equator*sin(theta)^2 (point dipole).
    Interior: straight line parallel to magnetization, exact uniform B.
    Sequence follows +B0 orientation. Reflection x->-x gives the other half.
    """
    if equator<=a:raise ValueError("exterior equatorial crossing must exceed magnet radius")
    theta0=math.asin(math.sqrt(a/equator))
    theta=np.linspace(theta0,math.pi-theta0,n)
    radial=equator*np.sin(theta)**2
    x=radial*np.sin(theta);z=radial*np.cos(theta)
    # Force exact intersection coordinates and exact closure at the spherical surface.
    xc=a*math.sin(theta0);zc=a*math.cos(theta0)
    x[0]=x[-1]=xc;z[0]=zc;z[-1]=-zc
    inner_z=np.linspace(-zc,zc,61)[1:]
    return np.concatenate([x,np.full_like(inner_z,xc)]),np.concatenate([z,inner_z]),n

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("06 – Zeitlich veränderliche Felder und Maxwellgleichungen");root.geometry("1280x800");root.minsize(890,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        style=ttk.Style(root);style.theme_use("clam")
        style.configure("TFrame",background=LIGHT);style.configure("TLabel",background=LIGHT,foreground=INK)
        style.configure("TLabelframe",background=LIGHT,foreground=INK);style.configure("TLabelframe.Label",background=LIGHT,foreground=INK)
        style.configure("TRadiobutton",background=LIGHT,foreground=INK)
        style.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19);style.configure("TButton",padding=(5,4));style.configure("Primary.TButton",background=BLUE,foreground="white")
        style.map("Primary.TButton",background=[("active",NAVY)])
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="06 – Zeitlich veränderliche Felder und Maxwellgleichungen",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Elektromagnetische Wellen · Vier idealisierte Feldmodelle",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=5,width=250);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8.5,6.6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.22,1],wspace=.04,hspace=.04)
        self.ax=[self.fig.add_subplot(gs[i,j]) for i in range(2) for j in range(2)]
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",self.resize_canvas,add="+")
        ttk.Label(self.left,text="Maxwellgleichung",font=("DejaVu Sans",11,"bold")).pack(anchor="w",pady=(0,4))
        self.mode_var=tk.StringVar(value=MODES[2]);self.mode=2
        self.mode_box=ttk.Combobox(self.left,textvariable=self.mode_var,values=MODES,state="readonly",width=25)
        self.mode_box.pack(fill="x");self.mode_box.bind("<<ComboboxSelected>>",lambda e:self.change_mode())
        self.param_frame=ttk.Frame(self.left);self.param_frame.pack(fill="x",pady=4)
        self.signal=0;self.dipole=False;self.cycles=0.;self.running=False;self.speed=1.;self.last=time.monotonic();self.syncing=False
        self.values={};self.fields={};self.sliders={};self.pending=None;self.p=default_params(self.mode)
        self.build_controls();self.draw()
        root.after(100,self.timer);root.protocol("WM_DELETE_WINDOW",self.close)
    def resize_canvas(self,event):
        if event.width>30 and event.height>30:
            # Synchronise figure to actual Tk canvas pixels; device scaling can
            # otherwise expand the renderer after the initial Configure event.
            self.root.after_idle(self.sync_canvas_size)
    def sync_canvas_size(self):
        widget=self.canvas.get_tk_widget();w,h=widget.winfo_width(),widget.winfo_height()
        if w>30 and h>30 and (abs(self.fig.bbox.width-w)>1 or abs(self.fig.bbox.height-h)>1):
            self.fig.set_size_inches(w/self.fig.dpi,h/self.fig.dpi,forward=False)
            self.canvas.draw_idle()
    def close(self):
        self.running=False;self.root.destroy()
    def change_mode(self):
        self.mode=MODES.index(self.mode_var.get());self.reset()
    def reset(self):
        self.running=False;self.cycles=0.;self.speed=1.;self.signal=0;self.dipole=False;self.p=default_params(self.mode)
        self.build_controls();self.request_draw()
    def rewind(self):
        self.running=False;self.cycles=0;self.sync_time();self.play.configure(text="Start");self.request_draw()
    def toggle(self):
        if self.cycles>=2:self.cycles=0.
        self.running=not self.running;self.last=time.monotonic();self.play.configure(text="Pause" if self.running else "Start");self.sync_time();self.request_draw()
    def build_controls(self):
        tk,ttk=self.tk,self.ttk
        for child in self.param_frame.winfo_children():child.destroy()
        self.values={};self.fields={};self.sliders={}
        outer=self.param_frame
        if self.mode==0:
            ttk.Label(outer,text="Anordnung",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
            self.arr=tk.StringVar(value="Dipol" if self.dipole else "Einzelladung")
            cb=ttk.Combobox(outer,values=("Einzelladung","Dipol"),textvariable=self.arr,state="readonly")
            cb.pack(fill="x",pady=(1,4));cb.bind("<<ComboboxSelected>>",lambda e:self.set_arr())
        elif self.mode>=2:
            ttk.Label(outer,text="Zeitlicher Verlauf",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
            self.signal_var=tk.StringVar(value=SIGNALS[self.signal]);cb=ttk.Combobox(outer,values=SIGNALS,textvariable=self.signal_var,state="readonly")
            cb.pack(fill="x",pady=(1,4));cb.bind("<<ComboboxSelected>>",lambda e:self.set_signal())
        ttk.Label(outer,text="Versuchsparameter",font=("DejaVu Sans",11,"bold")).pack(anchor="w")
        for spec in PARAMS[self.mode]:self.add_row(outer,*spec[:-1],self.p[spec[0]])
        if self.mode>=2:
            ttk.Label(outer,text="Animation",font=("DejaVu Sans",11,"bold")).pack(anchor="w",pady=(5,1))
            self.add_row(outer,"pos","Zeitfortschritt","","%",0,200,.5,self.cycles*100)
            self.add_row(outer,"speed","Wiedergabetempo","","×",.25,2,.25,self.speed)
            bar=ttk.Frame(outer);bar.pack(fill="x",pady=(4,4))
            self.play=ttk.Button(bar,text="Pause" if self.running else "Start",style="Primary.TButton",command=self.toggle,width=6);self.play.pack(side="left",fill="x",expand=True)
            ttk.Button(bar,text="Anfang",command=self.rewind,width=6).pack(side="left",padx=3,fill="x",expand=True)
            ttk.Button(bar,text="Startwerte",command=self.reset,width=9).pack(side="left",fill="x",expand=True)
            ttk.Label(outer,text="Tempo 1: 5 s je Periode.\n100 % entspricht einer Periode.",wraplength=230,justify="left",font=("DejaVu Sans",9)).pack(anchor="w",pady=(2,1))
        else:
            ttk.Button(outer,text="Startwerte",command=self.reset).pack(fill="x",pady=9)
        self.info=tk.StringVar();ttk.Label(outer,textvariable=self.info,wraplength=230,justify="left",foreground=GREEN,font=("DejaVu Sans",9)).pack(fill="x",anchor="w",pady=(4,0))
    def add_row(self,parent,key,description,symbol,unit,lo,hi,step,current):
        tk,ttk=self.tk,self.ttk;row=ttk.Frame(parent);row.pack(fill="x",pady=(2,0))
        label=ttk.Frame(row);label.pack(fill="x")
        ttk.Label(label,text=description).pack(side="left")
        if symbol:
            tk.Label(label,text="  "+symbol,font=("DejaVu Sans",10,"italic"),bg=LIGHT,fg=INK).pack(side="left")
        ttk.Label(label,text=" / "+unit).pack(side="left")
        ctr=ttk.Frame(row);ctr.pack(fill="x")
        v=tk.DoubleVar(value=current);sv=tk.StringVar(value=fmt(current));self.values[key]=v;self.fields[key]=sv
        slider=ttk.Scale(ctr,from_=lo,to=hi,variable=v,command=lambda raw,k=key,a=lo,b=hi,s=step:self.from_slider(k,float(raw),a,b,s))
        slider.pack(side="left",fill="x",expand=True,padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(ctr,textvariable=sv,width=8,justify="right");e.pack(side="left");e.bind("<Return>",lambda ev,k=key,a=lo,b=hi:self.from_entry(k,a,b));e.bind("<FocusOut>",lambda ev,k=key,a=lo,b=hi:self.from_entry(k,a,b))
    def from_slider(self,k,v,lo,hi,step):
        if self.syncing:return
        v=min(hi,max(lo,lo+round((v-lo)/step)*step));self.change_value(k,v)
    def from_entry(self,k,lo,hi):
        if k not in self.fields:return
        try:v=float(self.fields[k].get().strip().replace(",","."));assert math.isfinite(v)
        except (ValueError,AssertionError):self.fields[k].set(fmt(self.values[k].get()));self.info.set("Ungültige Eingabe – letzter gültiger Wert bleibt.");return
        v=min(hi,max(lo,v))
        if math.isclose(v,self.values[k].get(),rel_tol=0.,abs_tol=1e-12):
            self.fields[k].set(fmt(v));return
        self.change_value(k,v)
    def change_value(self,k,v):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(fmt(v));self.syncing=False
        if k=="pos":
            self.running=False;self.cycles=v/100.;self.play.configure(text="Start")
        elif k=="speed":self.speed=v
        else:self.p[k]=v
        self.request_draw()
    def sync_time(self):
        if self.mode<2:return
        self.syncing=True;self.values["pos"].set(self.cycles*100);self.fields["pos"].set(fmt(self.cycles*100,1));self.syncing=False
    def set_arr(self):self.dipole=self.arr.get()=="Dipol";self.request_draw()
    def set_signal(self):self.signal=SIGNALS.index(self.signal_var.get());self.rewind()
    def timer(self):
        now=time.monotonic()
        if self.running:
            self.cycles=min(2.,self.cycles+(now-self.last)*self.speed/5.)
            if self.cycles>=2:
                self.running=False;self.play.configure(text="Start")
            self.sync_time()
            if self.pending is not None:
                self.root.after_cancel(self.pending);self.pending=None
            self.draw(immediate=True)
        self.last=now;self.root.after(100,self.timer)
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for sp in ax.spines.values():sp.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(tick));ax.yaxis.set_major_formatter(FuncFormatter(tick))
        ax.xaxis.set_major_locator(MaxNLocator(6));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,linewidth=.7,alpha=.8)
    def draw(self,immediate=False):
        self.pending=None
        self.sync_canvas_size()
        if self.mode==0:self.draw_electric()
        elif self.mode==1:self.draw_magnetic()
        else:self.draw_temporal()
        self.canvas.draw() if immediate else self.canvas.draw_idle()
    def field_axes(self,ax,title,xlabel,ylabel):
        self.common(ax,xlabel,ylabel);ax.set_title(title,color=INK);ax.set_xlim(-28,28);ax.set_ylim(-28,28);ax.set_aspect("equal",adjustable="box")
    def text_panel(self,ax,lines):
        ax.clear();ax.axis("off");ax.set_title("Gesetz und Messwerte",color=INK,loc="left")
        ax.text(.01,.94,LAWS[self.mode],transform=ax.transAxes,va="top",fontsize=13,color=NAVY)
        for i,(s,c) in enumerate(lines):
            ax.text(.01,.72-i*.16,s,transform=ax.transAxes,va="top",fontsize=10,color=c)
    def draw_electric(self):
        a,b,c,d=self.ax;q=self.p["q"]*1e-9;r=self.p["r"]/100.;pos=[.08,-.08] if self.dipole else [0.];charge=[q,-q] if self.dipole else [q];cx=pos[0]
        self.field_axes(a,"E-Feld · Kugelschnitt",r"$x$ / cm",r"$z$ / cm")
        x,z=np.meshgrid(np.linspace(-.27,.27,15),np.linspace(-.27,.27,15));ex,ez=electric_field(x,z,pos,charge);m=np.hypot(ex,ez);scale=np.where(m>0,np.sqrt(np.minimum(m,30000)/30000),0)
        nx=np.divide(ex,m,out=np.zeros_like(m),where=m>0)*scale;nz=np.divide(ez,m,out=np.zeros_like(m),where=m>0)*scale
        a.quiver(x*100,z*100,nx,nz,color=RED,angles="xy",scale_units="xy",scale=.17,width=.004,alpha=.85)
        a.add_patch(Circle((cx*100,0),r*100,fill=False,lw=2,ls="--",ec=GREEN))
        for xp,qi in zip(pos,charge):
            a.scatter(xp*100,0,c=RED if qi>0 else BLUE if qi<0 else GRAY,s=100,zorder=4)
            a.text(xp*100,0,"+" if qi>0 else "−" if qi<0 else "0",color="white",ha="center",va="center",fontweight="bold",zorder=5)
        if self.dipole:a.set_xlim(-28,38)
        Q=gauss_charge(charge,pos,cx,r);flux=Q/EPS0
        self.text_panel(b,[(r"$\oint\vec{E}\cdot\mathrm{d}\vec{A}=Q_\mathrm{innen}/\varepsilon_0$",INK),
                           (r"$Q_\mathrm{innen}="+sci(Q*1e9)+r"\ \mathrm{nC}$",GREEN),
                           (r"$\Phi_E="+sci(flux)+r"\ \mathrm{N\,m^2/C}$",RED),
                           ("Grüne Kontur: Schnitt der Gauß-Kugel.\nPfeile: Richtung, Länge komprimiert.",GRAY)])
        self.common(c,r"$r$ / cm",r"$\Phi_E$ / (N m²/C)");rr=np.linspace(.001,.28,501);vals=np.array([gauss_charge(charge,pos,cx,v)/EPS0 for v in rr]);c.plot(rr*100,vals,color=RED,lw=2);c.axvline(r*100,color=GREEN,ls="--");c.set_xlim(0,28);c.set_ylim(-max(1.,abs(q/EPS0)*1.12),max(1.,abs(q/EPS0)*1.12));c.axhline(0,color=GRAY,lw=.7);c.set_title("Fluss durch Gauß-Kugel",color=INK)
        if math.isfinite(flux):c.scatter(r*100,flux,color=GREEN,zorder=4)
        d.clear();d.axis("off");d.set_title("Deutung",color=INK,loc="left")
        lines=["Feldlinien: aus positiven Ladungen,\nin negative Ladungen.",
               "Nettofluss: eingeschlossene Ladung,\nnicht lokale Feldstärke.",
               "Kugel um erste Ladung. Über 16 cm:\nbeide Ladungen innen, Fluss null." if self.dipole else "Einzelladung im Inneren:\nFluss unabhängig vom Kugelradius."]
        for i,s in enumerate(lines):d.text(.01,.90-i*.28,s,transform=d.transAxes,va="top",fontsize=10,color=INK)
        self.info.set("Ladung auf der Kugeloberfläche: Fluss im idealen Punktmodell nicht definiert." if not math.isfinite(Q) else "Statisches Modell · elektrischer Fluss ist vorzeichenbehaftet.")
    def draw_magnetic(self):
        a,b,c,d=self.ax;r=self.p["r"]/100;B0=self.p["b"]*1e-3
        self.field_axes(a,"B-Feld · Kugelmagnet",r"$x$ / cm",r"$z$ / cm")
        # Exact closed curves, not a numerically seeded streamplot. Every
        # exterior segment connects through an interior segment into one path.
        a.set_xlim(-28,28);a.set_ylim(-max(14.,r*100+2),max(14.,r*100+2))
        a.add_patch(Circle((0,0),MAGNET_RADIUS*100,facecolor="#e8edf0",edgecolor=GRAY,lw=1.4,zorder=1))
        if B0!=0:
            poles=("N","S") if B0>0 else ("S","N")
            for y,pol in zip((MAGNET_RADIUS*68,-MAGNET_RADIUS*68),poles):
                a.text(0,y,pol,ha="center",va="center",color=RED if pol=="N" else GREEN,fontweight="bold",fontsize=11,zorder=4)
            for i,L in enumerate(MAGNET_LINES):
                xx,zz,no=magnetic_closed_line(L)
                for side in (-1,1):
                    x=side*xx*100;z=zz*100
                    a.plot(x,z,color=BLUE,lw=1.35,zorder=2)
                    # At the outer equator the field points down for +B0.
                    # At the inner equator the field points up for +B0.
                    indices=[no//2]
                    if i==len(MAGNET_LINES)-1:indices.append(no+(len(x)-no)//2)
                    for mid in indices:
                        j,k=mid-4,mid+4
                        if B0<0:j,k=k,j
                        a.add_patch(FancyArrowPatch((x[j],z[j]),(x[k],z[k]),arrowstyle="-|>",mutation_scale=12,color=BLUE,lw=1.4,zorder=3))
        else:
            a.text(0,0,r"$B_0=0$",ha="center",va="center",color=GRAY,zorder=4)
        a.add_patch(Circle((0,0),r*100,fill=False,lw=1.8,ls="--",ec=GREEN,zorder=5))
        phi=magnetic_hemisphere_flux(r,B0)
        self.text_panel(b,[(r"$\oint\vec{B}\cdot\mathrm{d}\vec{A}=0$",INK),(r"$\Phi_\mathrm{oben}="+sci(phi*1e6)+r"\ \mathrm{\mu Wb}$",BLUE),(r"$\Phi_\mathrm{unten}="+sci(-phi*1e6)+r"\ \mathrm{\mu Wb}$",BLUE),("Summe: 0 · kein magnetischer Monopol.\nMagnetisierte Kugel: innen homogen.",GREEN)])
        self.common(c,r"$\theta$ / Grad",r"$B_\mathrm{n}$ / mT")
        th=np.linspace(0,math.pi,301);bn=magnetic_normal(th,r,B0)*1e3
        c.plot(th*180/math.pi,bn,color=BLUE,lw=2);c.fill_between(th*180/math.pi,0,bn,where=bn>=0,color=BLUE,alpha=.18);c.fill_between(th*180/math.pi,0,bn,where=bn<=0,color=RED,alpha=.18);c.set_xlim(0,180);c.axhline(0,color=GRAY,lw=.8);c.set_title("Normalkomponente",color=INK)
        d.clear();d.axis("off");d.set_title("Deutung",color=INK,loc="left")
        for i,s in enumerate(["Grau: Kugelmagnet (Radius 5,5 cm).\nGestrichelt: Gauß-Kugel.",
                              "Magnetische Feldlinien schließen sich.\nKeine Quellen oder Senken.",
                              "Oberer und unterer Halbkugelfluss:\ngleich groß, entgegengesetzt.",
                              "Nettofluss null, nicht überall Feld null."]):
            d.text(.01,.93-i*.23,s,transform=d.transAxes,va="top",fontsize=10,color=INK)
        self.info.set("Statisches Modell · homogen magnetisierte Kugel. Feldlinien schließen sich durch den Magneten.")
    def axial_marker(self,ax,x,y,rad,sign,color,transform=None,zorder=3):
        """Geometric circle with dot or cross; no Unicode/font dependence."""
        tr=ax.transData if transform is None else transform
        ax.add_patch(Circle((x,y),rad,fill=False,edgecolor=color,lw=1.05,transform=tr,zorder=zorder))
        if sign>0:
            ax.add_patch(Circle((x,y),rad*.25,facecolor=color,edgecolor="none",transform=tr,zorder=zorder+1))
        else:
            d=rad*.56
            for sign2 in (-1,1):
                ax.plot([x-d,x+d],[y-sign2*d,y+sign2*d],color=color,lw=1.05,transform=tr,zorder=zorder+1,solid_capstyle="round")
    def plot_circles(self,ax,axial,circ,R,r,ampere_mode):
        ac=RED if ampere_mode else BLUE;cc=BLUE if ampere_mode else RED
        self.field_axes(ax,"Querschnitt · Blick aus positiver z-Richtung",r"$x$ / cm",r"$y$ / cm")
        ax.add_patch(Circle((0,0),R,facecolor=ac,edgecolor=ac,alpha=.11,lw=1.4));ax.add_patch(Circle((0,0),R,fill=False,ec=ac,lw=1.5))
        if abs(axial)>1e-14:
            count=1 if R<5 else (3 if R<8 else 5)
            mr=max(.90,min(1.15,R*.105))
            coords=[0.] if count==1 else np.linspace(-R*.75,R*.75,count)
            for x in coords:
                for y in coords:
                    if math.hypot(x,y)+mr<R:self.axial_marker(ax,x,y,mr,np.sign(axial),ac)
        sign=np.sign(circ)
        for rad in sorted({max(2.,R*.5),R*1.35,r}):
            if rad>27:continue
            if sign:
                ax.add_patch(Circle((0,0),rad,fill=False,ec=cc,lw=1.3,alpha=.86))
                for angle in (.55,2.1,3.55,5.1):
                    end=angle+sign*.17
                    ax.add_patch(FancyArrowPatch((rad*math.cos(angle),rad*math.sin(angle)),(rad*math.cos(end),rad*math.sin(end)),arrowstyle="-|>",mutation_scale=12,color=cc,lw=1.5))
        ax.add_patch(Circle((0,0),r,fill=False,ls="--",ec=GREEN,lw=1.6))
        # Leave space in the middle so the large green test contour is not occluded.
        for left in (.015,.64):
            ax.add_patch(Rectangle((left,.012),.345,.062,transform=ax.transAxes,facecolor="white",edgecolor="none",alpha=.93,zorder=6))
        self.axial_marker(ax,.045,.043,.015,1,GRAY,ax.transAxes,zorder=7)
        self.axial_marker(ax,.67,.043,.015,-1,GRAY,ax.transAxes,zorder=7)
        ax.text(.07,.043,"aus Ebene",transform=ax.transAxes,fontsize=8,color=GRAY,va="center",zorder=8)
        ax.text(.695,.043,"in Ebene",transform=ax.transAxes,fontsize=8,color=GRAY,va="center",zorder=8)
    def trace(self,ax,t,vals,current,curval,color,label,yl,title):
        self.common(ax,r"$t$ / "+("ms" if self.mode==3 else "s"),yl)
        mx=max(np.max(np.abs(vals))*1.12,abs(curval)*1.12,1e-12);mx=max(mx,0.02 if self.mode==2 else .001)
        ax.set_ylim(-mx,mx);ax.set_xlim(t[0],t[-1]);mask=t<=current+1e-12
        if np.any(mask):ax.plot(t[mask],vals[mask],color=color,lw=2,label=label)
        ax.scatter([current],[curval],color=color,s=28,zorder=4);ax.axvline(current,color=GREEN,ls="--",lw=1);ax.axhline(0,color=GRAY,lw=.7)
        ax.set_title(title,color=INK);ax.legend(loc="upper right",fontsize=9,framealpha=.85)
    def draw_temporal(self):
        a,b,c,d=self.ax;p=self.p;ampere_mode=self.mode==3
        f=p["f"]*(1000 if ampere_mode else 1);ampl=p["a"]*(1000 if ampere_mode else .001);R=p["R"]/100.;r=p["r"]/100.
        cyc=np.linspace(0,2,401);t=cyc/f*(1000 if ampere_mode else 1);curt=self.cycles/f*(1000 if ampere_mode else 1)
        if ampere_mode:
            E,dE,B,ID,IDr=ampere(ampl,f,r,R,cyc,self.signal);e,de,bv,ii,iir=map(float,ampere(ampl,f,r,R,self.cycles,self.signal));ac=RED;cc=BLUE
            self.plot_circles(a,e,bv,p["R"],p["r"],True)
            b.clear();b.axis("off");b.set_title("Kondensator · Achsschnitt",color=INK,loc="left")
            b.text(.01,.98,LAWS[3],transform=b.transAxes,va="top",fontsize=12,color=NAVY)
            b.set_xlim(-1,1);b.set_ylim(-1,1)
            b.text(.01,.80,r"$\oint\vec{B}\cdot\mathrm{d}\vec{l}=\mu_0 I_\mathrm{D}(r)$",transform=b.transAxes,fontsize=10,color=INK)
            for y in (-.39,.10):
                b.plot([-.50,.50],[y,y],color=GRAY if abs(e)<1e-12 else RED if ((y<0)==(e>0)) else BLUE,lw=6,solid_capstyle="round")
                if abs(e)>1e-12:b.text(.55,y,"+" if ((y<0)==(e>0)) else "−",color=RED if ((y<0)==(e>0)) else BLUE,va="center",fontsize=13)
            for y1,y2 in [(-.39,-.61),(.10,.32)]:
                b.plot([0,0],[y1,y2],color=INK,lw=2)
                if abs(ii)>1e-14:
                    ymid=(y1+y2)/2.;b.annotate("",xy=(0,ymid+.09*np.sign(ii)),xytext=(0,ymid-.09*np.sign(ii)),arrowprops=dict(arrowstyle="-|>",color=BLUE,lw=2))
            if abs(e)>1e-12:
                for x in (-.38,-.20,.20,.38):
                    b.annotate("",xy=(x,-.145+.17*np.sign(e)),xytext=(x,-.145-.17*np.sign(e)),arrowprops=dict(arrowstyle="-|>",color=RED,lw=1.5))
            b.text(.02,.74,r"$I_\mathrm{L}=I_\mathrm{D,gesamt}="+sci(ii*1e3)+r"\ \mathrm{mA}$",transform=b.transAxes,fontsize=10,color=BLUE)
            b.text(.02,.12,r"$I_\mathrm{D}(r)="+sci(iir*1e3)+r"\ \mathrm{mA}$",transform=b.transAxes,fontsize=10,color=BLUE)
            b.text(.02,.04,r"$\mathrm{d}E_z/\mathrm{d}t="+sci(de)+r"\ \mathrm{V/(m\,s)}$",transform=b.transAxes,fontsize=10,color=RED)
            self.trace(c,t,E/1000,curt,e/1000,ac,r"$E_z$",r"$E_z$ / (kV/m)","E-Feld im Plattenspalt")
            self.trace(d,t,B*1e9,curt,bv*1e9,cc,r"$B_\varphi$",r"$B_\varphi$ / nT","Magnetisches Wirbelfeld")
            self.info.set("Leitungsstrom in Zuleitungen, Verschiebungsstrom im Spalt. Gesamter Strom bei Kontur außerhalb der Platten.")
        else:
            B,dB,E,U=faraday(ampl,f,r,R,cyc,self.signal);bv,db,e,uu=map(float,faraday(ampl,f,r,R,self.cycles,self.signal));ac=BLUE;cc=RED
            self.plot_circles(a,bv,e,p["R"],p["r"],False)
            self.text_panel(b,[(r"$\oint\vec{E}\cdot\mathrm{d}\vec{l}=-\mathrm{d}\Phi_B/\mathrm{d}t$",INK),
                               (r"$\mathrm{d}B_z/\mathrm{d}t="+sci(db*1e3)+r"\ \mathrm{mT/s}$",BLUE),
                               (r"$U_\mathrm{ind}="+sci(uu*1000)+r"\ \mathrm{mV}$",RED),
                               (r"$E_\varphi="+sci(e*1000)+r"\ \mathrm{mV/m}$",RED),("Grüne Kontur: Messradius.",GREEN)])
            self.trace(c,t,B*1e3,curt,bv*1e3,ac,r"$B_z$",r"$B_z$ / mT","Magnetfeld im Zylinder")
            self.trace(d,t,E*1000,curt,e*1000,cc,r"$E_\varphi$",r"$E_\varphi$ / (mV/m)","Elektrisches Wirbelfeld")
            self.info.set("Positiver Umlauf: gegen Uhrzeigersinn. Minuszeichen: Lenz'sche Regel.")
        if self.signal==2:self.info.set(self.info.get()+" Rampe: ab 100 % konstant (rechtsseitige Ableitung).")
        elif self.signal==1:self.info.set(self.info.get()+" Konstantes Feld: Ableitungsterm null.")
        # Meaning of a constant field is limited to the respective derivative contribution.
        a.set_title("Querschnitt · "+(r"$E_z$ und $B_\varphi$" if ampere_mode else r"$B_z$ und $E_\varphi$"),color=INK)
        a.text(.99,.97,r"Blau: $B$ · Rot: $E$",transform=a.transAxes,ha="right",va="top",color=INK,fontsize=8,bbox=dict(fc="white",ec="none",alpha=.85))

class ModelTests(unittest.TestCase):
    def assertClose(self,a,b):self.assertTrue(np.allclose(a,b,rtol=1e-10,atol=1e-18),(a,b))
    def test_sin_zero(self):
        v,d=temporal(.2,2.,0,0);self.assertClose(v,0);self.assertClose(d,.8*math.pi)
    def test_sin_quarter(self):
        v,d=temporal(.2,2.,.25,0);self.assertClose(v,.2);self.assertLess(abs(d),1e-14)
    def test_constant(self):
        for c in (0,.4,1.,2.):
            for fn in (faraday,ampere):
                self.assertClose(fn(1,2,.1,.2,c,1)[1:],np.zeros(len(fn(1,2,.1,.2,c,1))-1))
    def test_ramp(self):
        self.assertClose(temporal(2,3,np.array([0,.5,1,2]),2)[0],[-2,0,2,2])
        self.assertClose(temporal(2,3,np.array([0,.5,1,2]),2)[1],[12,12,0,0])
    def test_faraday_inside(self):
        _,db,E,U=faraday(.05,1,.04,.1,0,0);self.assertClose(E,-.02*db);self.assertClose(U,2*math.pi*.04*E)
    def test_faraday_outside(self):
        _,db,E,U=faraday(.05,1,.2,.1,0,0);self.assertClose(E,-db*.01/.4);self.assertClose(U,-math.pi*.01*db)
    def test_faraday_reversal(self):
        self.assertLess(faraday(.05,1,.1,.1,0,0)[2],0);self.assertGreater(faraday(.05,1,.1,.1,.5,0)[2],0)
    def test_faraday_boundary(self):
        self.assertClose(loop_factor(.1,.1),.05);self.assertClose(loop_factor(0,.1),0)
    def test_ampere_inside(self):
        _,dE,B,I,Ir=ampere(1e5,5000,.05,.1,0,0);self.assertClose(I,EPS0*dE*math.pi*.01);self.assertClose(Ir,I/4);self.assertClose(2*math.pi*.05*B,MU0*Ir)
    def test_ampere_outside(self):
        _,_,B,I,Ir=ampere(1e5,5000,.2,.1,0,0);self.assertClose(I,Ir);self.assertClose(B,MU0*I/(2*math.pi*.2))
    def test_ampere_reversal(self):
        self.assertGreater(ampere(1e5,5000,.1,.1,0,0)[2],0);self.assertLess(ampere(1e5,5000,.1,.1,.5,0)[2],0)
    def test_ampere_boundary(self):
        self.assertClose(ampere(1e5,5000,0,.1,0,0)[2],0);self.assertClose(ampere(1e5,5000,.1,.1,0,0)[3],ampere(1e5,5000,.1,.1,0,0)[4])
    def test_duality_sign(self):
        self.assertLess(faraday(1,1,.1,.1,0,0)[2],0);self.assertGreater(ampere(1,1,.1,.1,0,0)[2],0)
    def test_gauss_point(self):
        for radius in (.02,.1,.28):self.assertClose(gauss_charge([1e-9],[0],0,radius),1e-9)
    def test_gauss_dipole(self):
        self.assertClose(gauss_charge([1e-9,-1e-9],[.08,-.08],.08,.12),1e-9);self.assertClose(gauss_charge([1e-9,-1e-9],[.08,-.08],.08,.20),0);self.assertTrue(math.isnan(gauss_charge([1e-9,-1e-9],[.08,-.08],.08,.16)))
    def test_gauss_zero_boundary(self):
        self.assertClose(gauss_charge([0.,0.],[.08,-.08],.08,.16),0.)
    def test_temporal_cardinal_exact(self):
        self.assertEqual(float(temporal(1e5,5000,.5,0)[0]),0.)
        self.assertEqual(float(temporal(1e5,5000,.25,0)[1]),0.)
    def test_gauss_sign(self):
        self.assertClose(gauss_charge([-2e-9],[0],0,.1),-2e-9)
    def test_electric_radial(self):
        x,z=np.array([.1,0]),np.array([0,.2]);ex,ez=electric_field(x,z,[0],[1e-9]);self.assertClose(ex,[1e-9/(4*math.pi*EPS0*.01),0]);self.assertClose(ez,[0,1e-9/(4*math.pi*EPS0*.04)])
    def test_magnetic_center(self):
        bx,bz=magnetic_field(np.array([0.]),np.array([0.]),.005);self.assertClose(bx,[0]);self.assertClose(bz,[.005])
    def test_magnetic_normal(self):
        th=np.linspace(0,math.pi,51);r=.1;x=r*np.sin(th);z=r*np.cos(th);bx,bz=magnetic_field(x,z,.005);self.assertClose(bx*np.sin(th)+bz*np.cos(th),magnetic_normal(th,r,.005))
    def test_magnetic_flux(self):
        trapezoid=getattr(np,"trapezoid",None) or np.trapz;th=np.linspace(0,math.pi,10001);r=.12;B0=.005;bn=magnetic_normal(th,r,B0);integrand=bn*2*math.pi*r*r*np.sin(th);self.assertLess(abs(trapezoid(integrand,th)),1e-17);self.assertAlmostEqual(trapezoid(integrand[:5001],th[:5001]),magnetic_hemisphere_flux(r,B0),places=11)
    def test_magnetic_divergence(self):
        # in cylindrical coordinates, away from axis
        x=.07;z=.11;h=1e-6;f=lambda x,z:magnetic_field(x,z,.005)
        div=( (x+h)*f(x+h,z)[0]-(x-h)*f(x-h,z)[0])/(2*h*x)+(f(x,z+h)[1]-f(x,z-h)[1])/(2*h)
        self.assertLess(abs(div),1e-9)
    def test_magnetic_inside_outside(self):
        a=MAGNET_RADIUS;B0=.005
        bx,bz=magnetic_field(np.array([0.,a/3,0.,2*a]),np.array([0.,a/2,2*a,0.]),B0)
        self.assertClose(bx,[0,0,0,0]);self.assertClose(bz,[B0,B0,B0/8,-B0/16])
    def test_magnetic_boundary_normal(self):
        a=MAGNET_RADIUS;theta=np.linspace(0,math.pi,15)
        self.assertClose(magnetic_normal(theta,a,.005),.005*np.cos(theta))
        self.assertClose(magnetic_normal(theta,a*(1+1e-12),.005),.005*np.cos(theta))
    def test_magnetic_lines_closed(self):
        for L in MAGNET_LINES:
            x,z,n=magnetic_closed_line(L)
            self.assertClose([x[0],z[0]],[x[-1],z[-1]])
            self.assertClose(np.hypot(x[[0,n-1]],z[[0,n-1]]),[MAGNET_RADIUS]*2)
            self.assertClose(x[n:],np.full(len(x)-n,x[0]))
            self.assertTrue(np.all(np.hypot(x[1:n-1],z[1:n-1])>MAGNET_RADIUS))
            self.assertTrue(np.all(np.hypot(x[n:-1],z[n:-1])<MAGNET_RADIUS))
    def test_magnetic_lines_field_tangent(self):
        for L in MAGNET_LINES:
            x,z,n=magnetic_closed_line(L)
            for side in (-1,1):
                X=side*x
                for k in (n//4,n//2,3*n//4,n+15,n+30):
                    dx=X[k+1]-X[k-1];dz=z[k+1]-z[k-1]
                    bx,bz=magnetic_field(X[k],z[k],.005)
                    self.assertGreater((dx*bx+dz*bz)/(math.hypot(dx,dz)*math.hypot(bx,bz)),.9999)
                    bx2,bz2=magnetic_field(X[k],z[k],-.005)
                    self.assertClose([bx2,bz2],[-bx,-bz])
    def test_magnetic_flux_inside(self):
        r=.02;B0=.005
        self.assertClose(magnetic_hemisphere_flux(r,B0),math.pi*r*r*B0)
        self.assertClose(magnetic_hemisphere_flux(r,-B0),-math.pi*r*r*B0)
    def test_param_extremes(self):
        for fn,amp,f in ((faraday,.1,3),(ampere,2e5,2e4)):
            for R in (.03,.15):
                for r in (.01,.25):
                    for mode in range(3):self.assertTrue(np.isfinite(fn(amp,f,r,R,np.linspace(0,2,401),mode)).all())
    def test_decimal(self):self.assertEqual(fmt(1.25,3),"1,25");self.assertNotIn("e",sci(2.5e-8));self.assertIn("10^{",sci(2.5e-8))

if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
