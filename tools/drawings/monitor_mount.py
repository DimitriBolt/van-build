# -*- coding: utf-8 -*-
"""Чертёж рамы монитора: план (сложена / открыта, дуга поворота) и вид из салона.
Данные — docs/monitor_mount_data.json (габариты деталей из van_v1_rect_pan.FCStd). Результат — docs/monitor_mount_drawing.png."""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Arc, Circle

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
D = json.load(open(os.path.join(R, "docs", "monitor_mount_data.json"), encoding="utf-8"))
ax0, ay0 = D["_axis"]; ft = D["_floor"]; OD = math.radians(D.get("_open_deg", 90.0))
MOV = ["MonitorFrame_HingeStile", "MonitorFrame_FarStile", "MonitorFrame_ArmBottom", "Monitor_24",
       "MonitorLatchFolded", "MonitorMagnetStrike_Open", "MonitorHingeLeaf_1"]
FIX = ["GalleyPost_Front", "MonitorJamb_Rear", "MonitorJamb_Front", "GalleyPost_Rear", "MonitorStop", "MonitorMagnet_Open",
       "MonitorLatchFolded_Keeper", "MonitorHinge_1"]
COL = {"Monitor_24": "#222831", "MonitorMagnet_Open": "#c0c4c8", "GalleyPost_Front": "#8d99a6"}


def rect_xy(n, rot=False, **kw):
    x0, x1, y0, y1 = D[n][0], D[n][1], D[n][2], D[n][3]
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if rot:
        pts = [(ax0 + (x - ax0) * math.cos(OD) - (y - ay0) * math.sin(OD), ay0 + (x - ax0) * math.sin(OD) + (y - ay0) * math.cos(OD)) for x, y in pts]
    return Polygon(pts, closed=True, **kw)


fig, (p1, p2) = plt.subplots(1, 2, figsize=(17, 8.5), gridspec_kw={"width_ratios": [1.15, 1]})
# ── план ──
c = D["Kitchen_Countertop"]
p1.add_patch(Rectangle((c[0], c[2]), c[1] - c[0], c[3] - c[2], fc="#e9d8c0", ec="#8a6d4a", lw=1))
w = D["Kitchen_WallPanel"]
p1.add_patch(Rectangle((w[0], 960), w[1] - w[0], 8, fc="#cfcfcf", ec="#888"))
p1.text(2260, 975, "декоративная панель (за стойками)", fontsize=8, color="#666")
s = D["Kitchen_Sink"]; p1.add_patch(Rectangle((s[0], s[2]), s[1] - s[0], s[3] - s[2], fc="#d0d4d8", ec="#666"))
f = D["Kitchen_Faucet"]; p1.add_patch(Circle(((f[0] + f[1]) / 2, f[3] - 12), 12, fc="#9aa", ec="k"))
p1.plot([(f[0] + f[1]) / 2] * 2, [f[2], f[3] - 12], color="#9aa", lw=4)
p1.text(f[0] - 40, f[2] - 40, "кран (сдвинут к душу)", fontsize=8)
o = D["Kitchen_Outlet"]; p1.add_patch(Rectangle((o[0], o[2]), o[1] - o[0], o[3] - o[2], fc="w", ec="k"))
for n in FIX:
    p1.add_patch(rect_xy(n, fc=COL.get(n, "#b9c2cc"), ec="k", lw=0.8))
for n in MOV:
    p1.add_patch(rect_xy(n, fc=COL.get(n, "#9ec5e8"), ec="k", lw=0.8, alpha=0.9))
    p1.add_patch(rect_xy(n, rot=True, fc="none", ec="#d0453a", lw=1.2, ls="--"))
rm = max(math.hypot(x - ax0, y - ay0) for x in D["Monitor_24"][0:2] for y in D["Monitor_24"][2:4])
p1.add_patch(Arc((ax0, ay0), 2 * rm, 2 * rm, theta1=180, theta2=180 + math.degrees(OD), color="#d0453a", lw=1, ls=":"))
p1.plot([ax0], [ay0], "ko", ms=4)
p1.annotate("ось петель", (ax0, ay0), (ax0 + 40, ay0 - 140), fontsize=9, arrowprops=dict(arrowstyle="->"))
p1.text(2560, 820, "СЛОЖЕНО: экран → в салон (−Y)", fontsize=10, color="#1f5f99", weight="bold")
p1.text(3030, 520, "ОТКРЫТО (88°)\nэкран → вперёд (+X)", fontsize=10, color="#d0453a", weight="bold")
p1.text(2420, 380, "R %.0f — монитор\nкран: %.0f от оси" % (rm, math.hypot((f[0] + f[1]) / 2 - ax0, f[3] - 12 - ay0) - 12),
        fontsize=8, color="#d0453a")
p1.text(3010, 990, "стойка у кухни\n(strut, уже стоит)", fontsize=8)
p1.text(2680, 950, "вторая стойка 2020 + защёлка №1", fontsize=8)
p1.text(3000, 815, "упор 2020 +\nмагнит ⌀20×6", fontsize=8)
p1.axvline(3150, color="#8a6d4a", lw=0.8); p1.text(3155, 340, "торец кухни\n(сиденья → 3190)", fontsize=8, color="#8a6d4a")
p1.text(2260, 300, "край столешницы (проход ↓)", fontsize=8, color="#8a6d4a")
p1.set_xlim(2240, 3260); p1.set_ylim(250, 1010); p1.set_aspect("equal")
p1.set_title("План сверху (X — к кабине →, Y — к водительскому борту ↑), мм", fontsize=11)
p1.grid(alpha=0.2)
# ── вид из салона ──
for n, fc in (("Kitchen_UpperCabinet", "#c79f6e"),):
    b = D[n]; p2.add_patch(Rectangle((b[0], b[4] - ft), b[1] - b[0], 120, fc=fc, ec="k")); p2.text(b[0] + 10, b[4] - ft + 40, "подвесной шкафчик", fontsize=8)
p2.add_patch(Rectangle((c[0], c[4] - ft), c[1] - c[0], c[5] - c[4], fc="#8a6d4a", ec="k")); p2.text(c[0] + 10, c[4] - ft - 30, "столешница 914", fontsize=8)
order = ["GalleyPost_Front", "MonitorJamb_Rear", "GalleyPost_Rear", "MonitorFrame_HingeStile", "MonitorFrame_FarStile",
         "MonitorFrame_ArmBottom", "MonitorFrame_ArmVesaBottom", "MonitorFrame_ArmVesaTop", "MonitorJamb_Front", "MonitorStop", "MonitorHinge_1", "MonitorHinge_2",
         "MonitorHingeLeaf_1", "MonitorHingeLeaf_2", "MonitorJambBolt_1", "MonitorJambBolt_2", "MonitorLatchFolded"]
for n in order:
    b = D[n]
    p2.add_patch(Rectangle((b[0], b[4] - ft), b[1] - b[0], b[5] - b[4], fc=COL.get(n, "#b9c2cc"), ec="k", lw=0.7,
                           zorder=3 if "Hinge" in n or "Bolt" in n or "Latch" in n else 2))
for k in range(1, 5):
    b = D["MonitorVesaScrew_%d" % k]
    p2.add_patch(Circle(((b[0] + b[1]) / 2, (b[4] + b[5]) / 2 - ft), 5, fc="#d0453a", ec="k", zorder=5))
b = D["MonitorVesaScrew_4"]
p2.annotate("4 винта M4 — сквозь перекладины\nв гнёзда VESA монитора (квадрат 100×100)", ((b[0] + b[1]) / 2, (b[4] + b[5]) / 2 - ft),
            (2250, 1378), fontsize=8, color="#d0453a", arrowprops=dict(arrowstyle="->", color="#d0453a"))
m = D["Monitor_24"]
p2.add_patch(Rectangle((m[0], m[4] - ft), m[1] - m[0], m[5] - m[4], fc="none", ec="#222", lw=1.5, ls="--", zorder=4))
p2.text(m[0] + 10, m[5] - ft - 30, "монитор 24″ (контур, перед рамой)", fontsize=8)
for n, t in (("MonitorHinge_1", "петля 1"), ("MonitorHinge_2", "петля 2"), ("MonitorJambBolt_1", "болт M8"), ("MonitorJambBolt_2", "болт M8")):
    b = D[n]; p2.text(b[1] + 18, (b[4] + b[5]) / 2 - ft - 6, t, fontsize=8)
b = D["MonitorLatchFolded"]; p2.annotate("защёлка №1", (b[0], b[4] - ft), (b[0] - 60, b[4] - ft - 70), fontsize=8, arrowprops=dict(arrowstyle="->"))
b = D["MonitorStop"]; p2.annotate("упор с магнитом\n(торцом к нам)", (b[0], b[4] - ft), (b[0] - 40, b[4] - ft - 100), fontsize=8, arrowprops=dict(arrowstyle="->"))
p2.set_xlim(2240, 3200); p2.set_ylim(700, 1650)
p2.text(2260, 1110, "перекладины VESA:\n100 мм по центрам\n\nвторая стойка 2020 —\nза дальней стойкой рамы", fontsize=8); p2.set_aspect("equal")
p2.set_title("Вид из салона на водительский борт (рама сложена), Z над полом, мм", fontsize=11)
p2.grid(alpha=0.2)
fig.suptitle("Поворотная рама монитора 24″ на двух стойках у кухни (V-Slot 2020, петли BLCCLOY B0F957JTDV)\nмонитор — 4 винта M4 прямо через перекладины VESA; открытое положение — на магните (2026-11-26)", fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(R, "docs", "monitor_mount_drawing.png"), dpi=110)
print("ok")
