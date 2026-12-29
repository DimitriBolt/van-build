# -*- coding: utf-8 -*-
"""Макет этажерки батарей из деревянных реек 20×20 → docs/mockup_battery_rack.png

Все размеры и названия (Label) берутся из van_v1_rect_pan.FCStd: пересобрали модель после замеров — перерисовать:
    python3 tools/drawings/mockup_battery_rack.py
Стойки и ножки макета стоят прямо на фанере, без пластин → длиннее деталей модели на толщину пластины."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "tools"))
from fcstd_bbox import read  # noqa: E402

P = read(os.path.join(REPO, "van_v1_rect_pan.FCStd"),
         ("BankRail_", "BankPost_", "BankCross_", "Drawer_Leg_passenger", "BedPost_nY", "BedCross_", "BedSideRail_nY",
          "Battery_B", "Floor_Plywood", "WheelArch_nY", "DPillarFace_nY_ref"))
F = P["Floor_Plywood"]["bb"][5]                          # верх фанеры
bb = lambda n: P[n]["bb"]
# порядок сборки макета: номер, деталь, цвет
STEPS = [(1, "BankRail_Wall", "#e65100"), (2, "BankRail_Inner", "#1565c0"), (3, "BankPost_P3f", "#2e7d32"),
         (4, "BankPost_Front", "#2e7d32"), (5, "BankCross_Rear", "#6a1b9a"), (6, "BankCross_Front", "#6a1b9a"),
         (7, "Drawer_Leg_passenger_1", "#c62828"), (8, "Drawer_Leg_passenger_2", "#c62828")]


def length(n):
    b = bb(n)
    if n.startswith(("BankPost", "Drawer_Leg")):
        return b[5] - F                                  # от фанеры (без пластины)
    return max(b[3] - b[0], b[4] - b[1])


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(10, 14.9), dpi=110)
    a = fig.add_axes([0.02, 0.545, 0.96, 0.415])          # вид из прохода
    t = fig.add_axes([0.02, 0.335, 0.96, 0.165])         # вид сверху
    k = fig.add_axes([0.04, 0.01, 0.92, 0.30])           # список
    X0, X1 = 90.0, 1900.0

    def box(ax, x0, x1, y0, y1, fc, ec="#333", z=2, lw=1.2, alpha=1.0, ls="-"):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha, ls=ls))

    def badge(ax, x, y, n, c):
        ax.text(x, y, str(n), color="white", fontsize=17, fontweight="bold", ha="center", va="center", zorder=20,
                bbox=dict(boxstyle="circle,pad=0.25", fc=c, ec="white", lw=1.5))

    def dim(ax, p, q, txt, xy, ha="center"):
        ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", color="black", lw=1.8), zorder=15)
        ax.text(xy[0], xy[1], txt, fontsize=15, fontweight="bold", ha=ha, va="center", zorder=16,
                bbox=dict(fc="white", ec="none", pad=1.5))

    # ── вид из прохода на пассажирский борт: перёд фургона — слева
    box(a, X0, X1, -14, 0, "#d7b98e")
    w = bb("WheelArch_nY")
    cx, h, r = (w[0] + w[3]) / 2, w[5] - F, (w[3] - w[0]) / 2
    pts = []
    for i in range(81):
        u = -1 + 2 * i / 80.0
        pts.append((cx + r * u, h * (1 - abs(u) ** 3.4) ** (1 / 3.4)))
    a.add_patch(Polygon(pts, fc="#cfd8dc", ec="#607d8b", zorder=1))
    a.text(cx + 190, h * 0.45, "колёсная арка", fontsize=15, color="#455a64", ha="center")
    for n, l in (("BedPost_nY_rear", "Bed post\npassenger rear"), ("BedPost_nY_front", "Bed post\npassenger front")):
        b = bb(n)
        box(a, b[0], b[3], b[2] - F, 860, "#b0bec5", z=2)
        a.text((b[0] + b[3]) / 2, 905, l, fontsize=13.5, ha="center", va="center", color="#37474f")
    b = bb("BedSideRail_nY")
    box(a, b[0], b[3], b[2] - F, b[5] - F, "#dfe6e9", z=1)
    for i in (1, 2):
        b = bb("BedCross_%d" % i)
        box(a, b[0], b[3], b[2] - F, b[5] - F, "#90a4ae", z=6)
        a.text((b[0] + b[3]) / 2 + (150 if i == 1 else 0), b[5] - F + 22, "Bed crossbar #%d" % i, fontsize=12, ha="center", color="#37474f", zorder=9)
    for num, n, c in STEPS:
        b = bb(n)
        if n in ("BankCross_Rear", "BankCross_Front"):
            continue
        z0 = 0.0 if n.startswith(("BankPost", "Drawer_Leg")) else b[2] - F
        dashed = n == "BankRail_Wall"
        if dashed:                                       # из прохода её закрывает рейка прохода — контуром
            box(a, b[0], b[3], z0 - 5, b[5] - F + 5, "none", ec=c, z=7, lw=2.4, ls="--")
        else:
            box(a, b[0], b[3], z0, b[5] - F, c, z=5 if n.startswith("BankRail") else 4, alpha=0.9)
    rw, ri = bb("BankRail_Wall"), bb("BankRail_Inner")
    zr = ri[2] - F
    badge(a, rw[0] + 65, zr + 62, 1, STEPS[0][2])
    badge(a, 1240, zr + 62, 2, STEPS[1][2])
    for num, n, c in STEPS:
        b = bb(n)
        if n.startswith(("BankPost", "Drawer_Leg")):
            badge(a, (b[0] + b[3]) / 2, 170 if n.startswith("BankPost") else 610, num, c)
    dim(a, (1845, 0), (1845, zr), "%.0f" % zr, (1845, zr / 2))
    a.text(X1 - 5, 985, "← перёд", fontsize=16, fontweight="bold", ha="left", va="center")
    a.text(X0 + 5, 985, "зад →", fontsize=16, fontweight="bold", ha="right", va="center")
    a.set_xlim(X1, X0)
    a.set_ylim(-25, 1010)
    a.axis("off")
    a.set_title("Вид из прохода на пассажирский борт (мм, от фанеры)", fontsize=17, fontweight="bold", pad=6)

    # ── вид сверху: борт — вверху, проход — внизу, перёд — слева
    q = lambda b: (min(abs(b[1]), abs(b[4])), max(abs(b[1]), abs(b[4])))
    wall = q(w)[1]
    t.plot([X0, X1], [wall, wall], color="#333", lw=3)
    t.text(1000, wall + 22, "борт", fontsize=14, ha="center", va="center")
    t.add_patch(Polygon([(w[0], wall), (w[0] + 71, q(w)[0]), (w[3] - 71, q(w)[0]), (w[3], wall)], fc="#cfd8dc", ec="#607d8b"))
    d = bb("DPillarFace_nY_ref")
    t.add_patch(Polygon([(d[0], wall), (d[3], wall), (d[3] - 30, q(d)[0]), (d[0], q(d)[0])], fc="#eceff1", ec="#90a4ae"))
    for n in [n_ for n_ in ("BedPost_nY_rear", "BedPost_nY_rear_2", "BedPost_nY_front") if n_ in P]:
        b = bb(n)
        box(t, b[0], b[3], *q(b), fc="#90a4ae", z=4)
    for num, n, c in STEPS:
        b = bb(n)
        box(t, b[0], b[3], *q(b), fc=c, z=5 if n.startswith("BankRail") else 6, alpha=0.95)
    y_w, y_i = sum(q(rw)) / 2, sum(q(ri)) / 2
    badge(t, 1240, y_w, 1, STEPS[0][2])
    badge(t, 1240, y_i, 2, STEPS[1][2])
    for num, n, c in STEPS:
        b = bb(n)
        xc = (b[0] + b[3]) / 2
        if n.startswith("BankCross"):
            badge(t, xc, (y_w + y_i) / 2, num, c)
        elif n.startswith("BankPost"):
            badge(t, xc, y_i - 50, num, c)
        elif n.startswith("Drawer_Leg"):
            badge(t, xc, y_i - 62, num, c)
    dim(t, (1660, q(rw)[0]), (1660, q(ri)[1]), "%.0f" % (q(rw)[0] - q(ri)[1]), (1610, (y_w + y_i) / 2))
    t.set_xlim(X1, X0)
    t.set_ylim(660, wall + 45)
    t.axis("off")
    t.set_title("Вид сверху", fontsize=17, fontweight="bold", pad=4)

    # ── список деталей
    k.set_xlim(0, 100)
    k.set_ylim(0, 100)
    k.axis("off")
    k.text(0, 97, "Рейка 20×20 — название в 3D-модели", fontsize=16, fontweight="bold", va="center")
    k.text(100, 97, "длина, мм", fontsize=16, fontweight="bold", va="center", ha="right")
    for i, (num, n, c) in enumerate(STEPS):
        y = 86 - i * 11.2
        badge(k, 3, y, num, c)
        k.text(9, y, P[n]["label"], fontsize=18, va="center")
        k.text(100, y, "%.0f" % length(n), fontsize=19, fontweight="bold", va="center", ha="right")
        k.plot([0, 100], [y - 5.6] * 2, color="#cfd8dc", lw=1)
    fig.savefig(os.path.join(REPO, "docs", "mockup_battery_rack.png"), facecolor="white")
    for num, n, _ in STEPS:
        print("%d  %-26s %6.0f" % (num, P[n]["label"], length(n)))


if __name__ == "__main__":
    main()
