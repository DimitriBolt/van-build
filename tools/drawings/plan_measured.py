# -*- coding: utf-8 -*-
"""План задней части по модели van_v1_rect_pan после замеров 2026-12-29: стойки, этажерка, ящик, бак, локер, поддон, закрытая
задняя дверь и два места, где нужно решение Dimitri.   python3 tools/drawings/plan_measured.py → docs/plan_measured_2026-12-29.png
Габариты читаются прямо из van_v1_rect_pan.FCStd (FreeCAD не нужен)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from fcstd_bbox import read                                              # noqa: E402

P = read(os.path.join(ROOT, "van_v1_rect_pan.FCStd"), (
    "BedPost_", "BankRail_", "BankPost_", "BankCross_", "Battery_B", "Drawer_Lower", "Drawer_Leg", "WaterTank_", "Propane_Locker",
    "Shower_PanRect", "Shower_Door", "WheelArch_", "DPillarFace", "BedDeck", "Drawer_Upper", "CabPass_5", "Drawer_Slide", "Kitchen_Carcass",
    "Floor_Plywood", "Opening_SlidingDoor"))


def bb(n):
    """(x0, x1, y0, y1) детали."""
    x0, y0, _, x1, y1, _ = P[n]["bb"]
    return x0, x1, y0, y1


sys.path.insert(0, ROOT)
src = open(os.path.join(ROOT, "vanmodel", "anchors.py"), encoding="utf-8").read()
ns = {}
exec(compile(src, "anchors.py", "exec"), ns)
RD = ns["ANCHORS"]["rear_door"]
fig, a = plt.subplots(figsize=(17, 11), dpi=110)


def box(n, fc, ec="#37474f", al=0.9, z=2, ls="-", lw=1.0):
    b = bb(n)
    a.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=fc, ec=ec, alpha=al, zorder=z, ls=ls, lw=lw))
    return b


def txt(x, y, s, c="#212121", fs=10, **k):
    a.text(x, y, s, color=c, fontsize=fs, ha=k.pop("ha", "center"), va=k.pop("va", "center"), zorder=20, **k)


box("Floor_Plywood", "#fbf6ea", "#c8b88a", 1, 0)
for s in ("pY", "nY"):
    b = box("WheelArch_" + s, "#e0e0e0", "#9e9e9e", 1, 1)
    if s == "pY":
        txt((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, "колёсная арка", "#757575", 9)
    box("DPillarFace_%s_ref" % s, "#cfd8dc", "#90a4ae", 1, 1)
b = box("BedDeck", "none", "#8d6e63", 1, 9, (0, (6, 4)), 1.3)
txt(b[1] + 34, 60, "край щита кровати  X %.0f" % b[1], "#8d6e63", 10, rotation=90, ha="left")
b = box("Shower_PanRect", "#e3f2fd", "#64b5f6"); txt((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, "поддон душа", "#1565c0", 11)
b = box("Kitchen_Carcass", "#ffe0b2", "#ffb74d"); txt(2370, 600, "кухня", "#e65100", 11)
b = box("Propane_Locker", "#ffccbc", "#ff8a65"); txt((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, "локер\nбаллона", "#bf360c", 10)
b = box("WaterTank_Rect", "#b3e5fc", "#0288d1")
txt((b[0] + b[1]) / 2 + 40, (b[2] + b[3]) / 2, "бак T-3300, 33 gal", "#01579b", 10)
for i in range(1, 5):
    box("WaterTank_Fitting_%d" % i, "#212121")
b = box("Drawer_Lower", "#f3e5c3", "#a1887f", 0.75)
txt((b[0] + b[1]) / 2 - 190, -190, "нижний ящик  %.0f × %.0f мм" % (b[1] - b[0], b[3] - b[2]), "#5d4037", 11)
for n in ("B2", "B3", "B4"):
    b = box("Battery_" + n, "#ffab73", "#e65100", 0.9, 3)
    txt((b[0] + b[1]) / 2 - (42 if n == "B2" else 0), (b[2] + b[3]) / 2, "B2,\nпод ней B1" if n == "B2" else n, "#7f2a00", 9 if n == "B2" else 10)
for n in ("BankRail_Wall", "BankRail_Inner", "BankCross_Rear", "BankCross_Front"):
    box(n, "#78909c", "#37474f", 1, 5)
for n in P:
    if n.startswith("BedPost_"):
        box(n, "#d32f2f" if n.endswith("_2") else "#455a64", "#212121", 1, 8)
    if n.startswith("Drawer_Leg"):
        box(n, "#90a4ae", "#37474f", 1, 6)
w, i_ = bb("BankRail_Wall"), bb("BankRail_Inner")
a.annotate("рейка у борта %.0f" % (w[1] - w[0]), (w[1], (w[2] + w[3]) / 2), (1990, -860), fontsize=11, va="center", ha="left",
           arrowprops=dict(arrowstyle="->"))
a.annotate("рейка прохода %.0f" % (i_[1] - i_[0]), (i_[1], (i_[2] + i_[3]) / 2), (1990, -700), fontsize=11, va="center", ha="left",
           arrowprops=dict(arrowstyle="->"))
xd = (RD["low"][1], RD["high"][1])
a.fill_betweenx([-930, 930], xd[0], xd[1], color="#ef9a9a", alpha=0.45, zorder=7)
txt(xd[0] - 12, -330, "закрытая задняя дверь  X %.0f…%.0f" % xd, "#c62828", 10, rotation=90, ha="right")
# 1 — бак и дверь
f = min(bb("WaterTank_Fitting_%d" % k)[0] for k in range(1, 5))
a.annotate("1  бак со штуцерами заходит\n    за дверь на %.0f мм" % (xd[0] - f), (f, 480), (-490, 760), fontsize=11, color="#c62828",
           weight="bold", arrowprops=dict(arrowstyle="->", color="#c62828", lw=1.8), zorder=30, va="center")
# 2 — дверь душа и шкафчик
c = bb("CabPass_5"); d = bb("Shower_Door")
a.add_patch(Rectangle((c[0], c[2]), c[1] - c[0], c[3] - c[2], fc="none", ec="#6a1b9a", ls=(0, (3, 3)), lw=1.4, zorder=9))
txt((c[0] + c[1]) / 2 - 8, c[3] - 38, "шкафчик №5", "#6a1b9a", 10); txt((c[0] + c[1]) / 2 - 8, c[3] - 80, "(под потолком)", "#6a1b9a", 9)
hx, L = d[0] - 3, d[1] - d[0] + 3
box("Shower_Door", "#4fc3f7", "#0277bd", 1, 9)
a.plot([hx, hx], [d[2], d[2] - L], color="#0277bd", lw=2.5, ls=(0, (4, 2)), zorder=10)
a.annotate("2  дверь душа открывается только на 76°:\n    упирается в шкафчик №5", (hx + 4, d[2] - L + 25), (1760, -330), fontsize=12, color="#c62828",
           weight="bold", arrowprops=dict(arrowstyle="->", color="#c62828", lw=1.8), zorder=30, va="center")
# размеры
r, fr = bb("BedPost_nY_rear"), bb("BedPost_nY_front")
y0 = -1010
a.annotate("", ((r[0] + r[1]) / 2, y0), ((fr[0] + fr[1]) / 2, y0), arrowprops=dict(arrowstyle="<->", color="#333"))
txt(990, y0 - 28, "шаг стоек %.0f" % ((fr[0] + fr[1] - r[0] - r[1]) / 2), fs=11)
a.annotate("вторая половинка\nзадней стойки", (bb("BedPost_nY_rear_2")[0] + 4, -900), (-300, -900), fontsize=11, color="#d32f2f",
           arrowprops=dict(arrowstyle="->", color="#d32f2f"), va="center", ha="center", zorder=30)
a.annotate("полный профиль", (fr[1], -915), (1990, -960), fontsize=11, color="#263238", arrowprops=dict(arrowstyle="->"), va="center", ha="left")
pf, nf = bb("BedPost_pY_front")[2], fr[3]
a.annotate("", (1597, pf), (1597, nf), arrowprops=dict(arrowstyle="<->", color="#333"), zorder=12)
txt(1612, -60, "между стойками %.0f" % (pf - nf), fs=11, rotation=90, ha="left")
ap, an = bb("WheelArch_pY")[2], bb("WheelArch_nY")[3]
a.annotate("", (965, ap), (965, an), arrowprops=dict(arrowstyle="<->", color="#333"), zorder=12)
txt(980, 60, "между арками %.0f" % (ap - an), fs=11, rotation=90, ha="left")
txt(2480, 985, "борт водителя", "#616161", 11); txt(2480, -1050, "борт пассажира", "#616161", 11); txt(2560, 0, "к кабине →", "#616161", 11)
a.set_xlim(-500, 2700); a.set_ylim(-1090, 1040); a.set_aspect("equal"); a.axis("off")
a.set_title("План задней части после замеров 29.12.2026 (вид сверху, мм, по модели)", fontsize=15)
out = os.path.join(ROOT, "docs", "plan_measured_2026-12-29.png")
fig.savefig(out, bbox_inches="tight", facecolor="white")
print(out)
