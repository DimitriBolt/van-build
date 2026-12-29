# Схема «что промерить для этажерки батарей» (2026-12-28) → docs/measure_battery_rack_2026-12-28.png
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as Re, Polygon
plt.rcParams["font.family"]="DejaVu Sans"; plt.rcParams["font.size"]=11
fig,(a,b)=plt.subplots(2,1,figsize=(15,17),gridspec_kw=dict(height_ratios=[2050,900],hspace=.12))
RED="#c62828"
def rect(ax,x0,x1,y0,y1,c,l=None,e="#444",z=2,al=1,fs=10):
    ax.add_patch(Re((x0,y0),x1-x0,y1-y0,fc=c,ec=e,lw=1,zorder=z,alpha=al))
    if l: ax.text((x0+x1)/2,(y0+y1)/2,l,ha="center",va="center",fontsize=fs,zorder=9)
def dim(ax,p,q,n,t,off=(0,0),ha="center"):
    ax.annotate("",p,q,arrowprops=dict(arrowstyle="<->",color=RED,lw=2.2),zorder=10)
    x,y=(p[0]+q[0])/2+off[0],(p[1]+q[1])/2+off[1]
    ax.text(x,y,"  %s   %s "%(n,t),color=RED,ha=ha,va="center",fontsize=11.5,fontweight="bold",zorder=12,bbox=dict(fc="white",ec=RED,boxstyle="round,pad=.3"))
# ── план (X вправо = вперёд, пассажирский борт внизу)
for s in (-1,1):
    ax=a
    pts=[(550,985),(620,750),(1380,750),(1450,985)]
    ax.add_patch(Polygon([(x,s*y) for x,y in pts],fc="#cfd8dc",ec="#444",zorder=1)); ax.text(1000,s*880,"арка + утеплитель",ha="center",va="center")
    ax.add_patch(Polygon([(x,s*y) for x,y in [(150,985),(289,985),(262,835),(150,835)]],fc="#b0bec5",ec="#444",zorder=2)); ax.text(212,s*915,"D-\nстойка",ha="center",va="center",fontsize=9)
    xf=1592 if s<0 else 1552
    for x,n in ((377,"задняя\nстойка"),(xf,"передняя\nстойка")):
        y0,y1=sorted((s*947,s*968)); rect(ax,x-21,x+21,y0,y1,"#37474f",z=6)
        ax.text(x,s*1022,n,ha="center",va="center",fontsize=9.5)
    ax.plot([0,2100],[s*985]*2,color="#444",lw=2)
rect(a,1818,2100,-1000,-970,"#90caf9","проём сдвижной двери",fs=9)
rect(a,95,147,-835,835,"#eeeeee",z=1); a.text(121,-100,"закрытая задняя дверь",rotation=90,ha="center",va="center",fontsize=10)
rect(a,275,1813,-947,-927,"#ffb74d",z=5); rect(a,160,1813,-765,-745,"#ffb74d",z=5)
a.text(1490,-740,"рейки этажерки",ha="center",va="bottom",fontsize=10,color="#e65100")
rect(a,859,879,-745,-725,"#6a1b9a",z=6); a.text(890,-700,"ножка верхнего ящика #2",fontsize=9.5,color="#6a1b9a",va="center")
dim(a,(420,-947),(420,947),"1","грань стойки ↔ грань стойки: в модели 1894",(330,430))
dim(a,(1250,-750),(1250,750),"2","арка ↔ арка у пола: в модели 1500",(0,120))
dim(a,(720,-947),(720,-750),"3","от плоскости стоек до арки: по фото 212, в модели 197",(150,480),"center")
a.plot([720,800],[-750,-420],color=RED,lw=1,zorder=8)
a.plot([330,2000],[-947]*2,color=RED,ls="--",lw=1.4,zorder=8); a.text(1340,-925,"пунктир — правило / палочка по граням стоек",color=RED,ha="center",va="bottom",fontsize=9.5)
dim(a,(1613,-890),(1818,-890),"4","от стойки до уплотнителя: в модели 205;\n  выступает ли там кузов за пунктир?",(20,290),"center")
a.plot([1715,1735],[-885,-640],color=RED,lw=1,zorder=8)
dim(a,(147,-690),(356,-690),"5","до закрытой двери:\n  по фото ≈210",(110,130),"center")
dim(a,(356,1110),(1531,1110),"7","шаг стоек, водительский борт: в модели 1174",(0,0))
dim(a,(356,-1110),(1571,-1110),"7","контроль: пассажирский борт — у меня с фото 1215",(0,0))
a.set_xlim(60,2120); a.set_ylim(-1160,1160); a.set_aspect("equal"); a.axis("off")
a.set_title("ВИД СВЕРХУ — перёд фургона справа, пассажирский борт внизу (мм)",fontsize=14,fontweight="bold")
# ── вид сбоку, пасс. борт из прохода
rect(b,60,2120,-20,0,"#d7b98e")
import numpy as np
t=np.linspace(0,1,60); xs=1000+450*np.cos(np.pi*t); ys=390*np.sin(np.pi*t)**.45
b.add_patch(Polygon(list(zip(xs,ys)),fc="#cfd8dc",ec="#444",zorder=1)); b.text(1000,150,"арка + утеплитель",ha="center")
for x in (377,1592): rect(b,x-21,x+21,1,800,"#78909c",z=3); [b.add_patch(Re((x-7,37+50.8*k-14),14,28,fc="white",ec="#333",zorder=4)) for k in range(15)]
rect(b,270,1840,438,458,"#a1887f",z=5); b.text(1860,448,"палочка\n20×20",ha="right",va="center",fontsize=10,color="#5d4037")
rect(b,275,1813,427,447,"none",e="#e65100",z=6); b.text(1400,418,"рейка: низ 427",ha="center",va="top",fontsize=10,color="#e65100")
rect(b,95,147,0,800,"#eeeeee"); b.text(121,600,"дверь",rotation=90,ha="center",va="center")
for x in (800,1000,1200): b.annotate("",(x,438),(x,385),arrowprops=dict(arrowstyle="<->",color=RED,lw=2.2),zorder=10)
b.text(1000,535,"  6   просвет от низа палочки до утеплителя арки в трёх точках: в модели 48 ",color=RED,ha="center",fontsize=11.5,fontweight="bold",bbox=dict(fc="white",ec=RED,boxstyle="round,pad=.3"),zorder=12)
b.annotate("",(147,435),(356,435),arrowprops=dict(arrowstyle="<->",color=RED,lw=2.2),zorder=10); b.annotate("",(147,700),(356,700),arrowprops=dict(arrowstyle="<->",color=RED,lw=2.2),zorder=10)
b.text(420,745,"  5   до двери: на высоте 430 и 700 ",color=RED,ha="right",fontsize=11.5,fontweight="bold",bbox=dict(fc="white",ec=RED,boxstyle="round,pad=.3"),zorder=12)
b.set_xlim(2120,60); b.set_ylim(-40,820); b.set_aspect("equal"); b.axis("off")
b.set_title("ВИД ИЗ ПРОХОДА НА ПАССАЖИРСКИЙ БОРТ — перёд слева, как на твоих фото (мм)",fontsize=14,fontweight="bold")
fig.savefig(__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/../../docs/measure_battery_rack_2026-12-28.png",dpi=95,bbox_inches="tight",facecolor="white")
