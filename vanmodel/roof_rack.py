# -*- coding: utf-8 -*-
"""Багажник на крыше из профиля 2020 и солнечные панели (2026-11-20, Dimitri).

  • Опоры — 6 заводских штырей крыши (3 пары, Y = ±740): таблица Ram «2014 ProMaster Design Recommendations», L2H2
    (ANCHORS["roof_pins"]). На каждый штырь — кронштейн BSWAN (седло в углублении + Z-кронштейн, высота 58 мм).
  • Продольные рейки — 2 × 2020 друг на друге над линией штырей; палки 2440 мм, стык каждого яруса — в своём месте
    (нижний ярус — короткий кусок сзади, верхний — спереди), стык перекрыт целым соседним ярусом и 2 стяжными пластинами.
  • Поперечины 2020 — на рейках, ровно под отверстиями рам панелей (у каждой панели 2 поперечины); крепление поперечины
    к рейке — 2 литых уголка 2020 (по обе стороны поперечины, полка уголка — в верхнем пазу рейки).
  • Панели Rvpozwer 100W (1010.7 × 460 × 30) — 3 поперёк × 3 по длине, длинной стороной вдоль фургона; рама панели
    прикручена M5 через свои отверстия к T-гайке в верхнем пазу поперечины.
  • Дымоход нагревателя (Shower_FlueCap) — в разрыве между рядами панелей: ряды ставятся так, чтобы колпак был
    в ROOF_RACK["flue_clear"] от краёв панелей (если дымохода нет — ряды подряд от rear_limit).
Расчёт реек (неразрезная балка на 3 опорах), нагрузки на штыри, раскрой палок 2440 и спецификация крепежа — в сводке.
"""

import FreeCAD as App
import Part

from .anchors import ANCHORS
from .common import add_shape
from .params import ROOF_RACK
from .vslot import vslot_x, vslot_y, stack_x

V = App.Vector
COL_ALU = (0.80, 0.81, 0.83)       # профиль 2020 (серебристый)
COL_STEEL = (0.62, 0.64, 0.68)     # нержавейка кронштейнов
COL_RUBBER = (0.08, 0.08, 0.08)
COL_PIN = (1.00, 0.85, 0.10)       # заводской штырь — жёлтый
COL_PANEL = (0.06, 0.09, 0.20)     # стекло/элементы панели
COL_PFRAME = (0.12, 0.12, 0.13)    # рама панели (чёрная анодированная)
COL_ZINC = (0.70, 0.72, 0.60)      # оцинкованные уголки/пластины


# ───────────── неразрезная балка (МКЭ, Эйлер–Бернулли): прогиб, моменты, реакции опор ─────────────
def _beam(xs_extra, supports, loads, EI, q):
    import numpy as np
    xs = np.array(sorted(set([round(x, 3) for x in list(xs_extra) + list(supports) + [x for x, _ in loads]])))
    n = len(xs)
    K = np.zeros((2 * n, 2 * n))
    F = np.zeros(2 * n)

    def ke(L):
        return EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                       [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    for i in range(n - 1):
        L = xs[i + 1] - xs[i]
        idx = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        K[np.ix_(idx, idx)] += ke(L)
        F[idx] += -q * L / 2.0 * np.array([1, L / 6.0, 1, -L / 6.0])
    ix = lambda x: int(np.argmin(abs(xs - x)))
    for x, P in loads:
        F[2 * ix(x)] += -P
    fixed = [2 * ix(s) for s in supports]
    free = [d for d in range(2 * n) if d not in fixed]
    u = np.zeros(2 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    R = K @ u - F
    m = 0.0
    for i in range(n - 1):
        L = xs[i + 1] - xs[i]
        idx = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        fe = ke(L) @ u[idx] + q * L / 2.0 * np.array([1, L / 6.0, 1, -L / 6.0])
        m = max(m, abs(fe[1]), abs(fe[3]))
    return float(abs(u[0::2]).max()), m, [float(R[2 * ix(s)]) for s in supports]


def _pack(pieces, stock, kerf):
    """Раскрой: куски (имя, длина) по палкам stock (first-fit decreasing). → [[(имя, длина), …], …]"""
    sticks = []
    for name, L in sorted(pieces, key=lambda p: -p[1]):
        for s in sticks:
            used = sum(l for _, l in s) + kerf * len(s)
            if used + L <= stock + 1e-6:
                s.append((name, L))
                break
        else:
            sticks.append([(name, L)])
    return sticks


def roof_rack(S):
    """Багажник 2020 на 6 заводских штырях + 9 солнечных панелей (дымоход — в разрыве рядов)."""
    doc, half = S.doc, S.half
    R = ROOF_RACK
    roof_summary = None
    if not R.get("enable"):
        S.put(locals(), "roof_summary")
        return
    A = ANCHORS["roof_pins"]
    crown = half[-1][1]                                   # верх крыши (наружный) в СК модели
    z_pin = crown - A["z_pocket"]                         # дно углубления со штырём
    p1, p2, p3 = A["pitch"]
    if A.get("x_rear_pin") is not None:                   # промерено от порога — от него
        xr = float(A["x_rear_pin"])
        pins_x = [xr + p2 + p3, xr + p3, xr]
    else:
        xf = A["x_front_axle"]
        pins_x = [xf - p1, xf - p1 - p2, xf - p1 - p2 - p3]
    pins_x = sorted(pins_x)                               # сзади → вперёд
    yh = A["y_half"]
    MT = R["mount"]
    sx, sy, sz = MT["saddle"]
    t = MT["t"]
    z_mt = z_pin + sz + MT["bracket_h"]                   # верх кронштейна
    side_in = MT.get("side_mount") == "in"                # 3-я итерация: рейка — сбоку к стенке кронштейна, внутри от штыря
    yr = (yh - sy / 2.0 - t - 10.0) if side_in else yh    # |Y| оси рейки
    z_m1 = (z_pin + MT["web_hole_z"] - 10.0) if side_in else z_mt   # низ рейки
    p2040 = R.get("rail_profile") == "2040"               # 4-я итерация (2026-11-29): рейка — один профиль 2040 на ребро
    nL = 1 if p2040 else R["rail_layers"]
    rail_h = 40.0 if p2040 else 20.0 * nL
    z_r1 = z_m1 + rail_h                                  # верх рейки
    low = R.get("cross_level", "top") == "lower"          # поперечины между нижними ярусами (2-я итерация)
    z_c0 = z_m1 if low else z_r1                          # низ поперечины
    z_c1 = z_c0 + 20.0                                    # верх поперечины = низ панели
    PN = R["panel"]
    PL, PW, PH = PN["L"], PN["W"], PN["H"]
    z_p1 = z_c1 + PH

    g = doc.addObject("App::DocumentObjectGroup", "RoofRack")
    g.Label = "Багажник на крыше 2020 + 9 солнечных панелей Rvpozwer 100W (проект 2026-11-20)"
    parts = {}

    def put(name, label, shape, color, tr=0):
        add_shape(doc, name, label, shape, color=color, transparency=tr, group=g)
        parts[name] = shape
        return shape

    # ── дымоход: где колпак ──
    cap = doc.getObject("Shower_FlueCap")
    flue = None
    if cap is not None:
        cb = cap.Shape.BoundBox
        flue = dict(x=(cb.XMin + cb.XMax) / 2.0, y=(cb.YMin + cb.YMax) / 2.0, r=(cb.XMax - cb.XMin) / 2.0,
                    z0=cb.ZMin, z1=cb.ZMax, bb=cb)

    # ── ряды панелей вдоль X ──
    nr, nc = R["rows"], R["cols"]
    gx, gy = R["gap_x"], R["gap_y"]
    em = R["end_margin"]
    rows = None
    gap_after = None
    FB = R.get("flue_board")
    if FB:                                                # дымоход — сквозь вставку на месте панели: ряды подряд
        rows = [R.get("x_start", R["rear_limit"] + em) + i * (PL + gx) for i in range(nr)]
    elif flue is not None:
        best = None
        for k in range(1, nr):                            # разрыв после k-го ряда (считая сзади)
            a = flue["x"] - flue["r"] - R["flue_clear"]   # конец k-го ряда
            b = flue["x"] + flue["r"] + R["flue_clear"]   # начало (k+1)-го
            s0 = a - k * PL - (k - 1) * gx
            st = [s0 + i * (PL + gx) for i in range(k)] + [b + i * (PL + gx) for i in range(nr - k)]
            x0, x1 = st[0] - em, st[-1] + PL + em
            if x0 < R["rear_limit"] or x1 > R["front_limit"]:
                continue
            over = max(pins_x[0] - x0, x1 - pins_x[-1])   # самый длинный свес за штыри
            if best is None or over < best[0]:
                best = (over, k, st)
        if best is not None:
            _, gap_after, rows = best
    if rows is None:                                      # без дымохода (или не влез) — подряд от заднего края
        rows = [R["rear_limit"] + em + i * (PL + gx) for i in range(nr)]
    x0, x1 = rows[0] - em, rows[-1] + PL + em
    if R.get("rail_x0") is not None:                      # задний конец реек — вровень с задним краем фургона (Dimitri, 29.11)
        x0 = min(x0, float(R["rail_x0"]))
    field_w = nc * PW + (nc - 1) * gy
    cols = [-field_w / 2.0 + i * (PW + gy) for i in range(nc)]   # Y начала колонок

    # ── заводские штыри (маркер): ножка ⌀6.5, шляпка ⌀20 (форум: 0.255″ и 0.78″) ──
    for i, x in enumerate(pins_x):
        for side, ys in (("pY", 1), ("nY", -1)):
            pin = Part.makeCylinder(3.25, 3.2, V(x, ys * yh, z_pin)).fuse(Part.makeCylinder(10.0, 4.5, V(x, ys * yh, z_pin + 3.2)))
            put("RoofPin_%s_%d" % (side, i + 1),
                "Заводской штырь крыши %s #%d (X %.0f, Y %+.0f) — L2H2: от оси перед. колеса %s мм; ⌀ шляпки 0.78″, лимит 25 кг"
                % ({"pY": "водит.", "nY": "пасс."}[side], i + 1, x, ys * yh,
                   ("1392.8", "1392.8+1414.7", "1392.8+1414.7+1193.5")[2 - i]), pin, COL_PIN)

    # ── кронштейны BSWAN на штырях ──
    fw = MT["flange_w"]
    for i, x in enumerate(pins_x):
        for side, ys in (("pY", 1), ("nY", -1)):
            yc = ys * yh
            sad = Part.makeBox(sx, sy, sz - 6.0, V(x - sx / 2, yc - sy / 2, z_pin + 6.0)).cut(
                Part.makeBox(sx + 2, sy - 2 * t, sz - 6.0 - t, V(x - sx / 2 - 1, yc - sy / 2 + t, z_pin + 6.0)))
            rub = Part.makeBox(sx, sy + 4.0, 6.0, V(x - sx / 2, yc - sy / 2 - 2.0, z_pin))
            # Z-кронштейн: нижняя полка на седле (2 шпильки), стенка 30 мм с внешней стороны, верхняя полка под рейкой
            # стенка — у наружной грани седла (рейка сверху) или, развернув кронштейн на 180°, у внутренней (рейка сбоку)
            yo = (-ys if side_in else ys) * (sy / 2.0)
            wy0 = yc + yo if (yo > 0) else yc + yo - t    # стенка — снаружи от грани седла, толщина t
            lowf = Part.makeBox(sx, sy + 12.0, t, V(x - sx / 2, yc - (sy + 12.0) / 2, z_pin + sz))
            web = Part.makeBox(sx, t, MT["bracket_h"], V(x - sx / 2, wy0, z_pin + sz))
            top = Part.makeBox(sx, fw, t, V(x - sx / 2, yc - fw / 2, z_mt - t))
            put("RoofMount_%s_%d" % (side, i + 1),
                ("Кронштейн BSWAN на штырь (нерж. 304, 2 мм), развёрнут на 180°: стенка к салону; рейка — СБОКУ к стенке, 2 × M5×10 "
                 "через штатные отверстия стенки в T-гайки бокового паза нижнего яруса (центр отв. ~%.0f мм над дном углубления — "
                 "оценка по фото, промерить)" % MT["web_hole_z"]) if side_in else
                ("Кронштейн BSWAN на штырь (нерж. 304, 2 мм): седло 70×28.5×28 + Z 30 мм, верх Z %.0f; к рейке — M5 + T-гайка в "
                 "нижнем пазу" % z_mt), Part.makeCompound([sad, lowf, web, top]), COL_STEEL)
            if side_in:
                for k_, dxh in enumerate(MT["web_holes_dx"]):
                    yb = wy0 + t if ys > 0 else wy0       # со стороны седла (головка) → в рейку
                    b_ = Part.makeCylinder(2.5, t + 8.0, V(x + dxh, yb, z_pin + MT["web_hole_z"]), V(0, -ys, 0)).fuse(
                        Part.makeCylinder(4.25, 3.0, V(x + dxh, yb, z_pin + MT["web_hole_z"]), V(0, ys, 0)))
                    put("RoofMountBolt_%s_%d%s" % (side, i + 1, "ab"[k_]),
                        "Винт M5×10 + T-гайка: стенка кронштейна BSWAN → боковой паз нижнего яруса рейки %s" % side, b_, COL_STEEL)
            put("RoofMountRubber_%s_%d" % (side, i + 1), "Резиновый U-профиль седла BSWAN (по углублению крыши)", rub, COL_RUBBER)

    hf = PN["hole_from_end"]
    cross_x = []
    for s_ in rows:
        cross_x += [s_ + hf, s_ + PL - hf]
    # ── продольные рейки: nL ярусов, палки stock; стык нижнего яруса — сзади, верхнего — спереди ──
    Lr = x1 - x0
    stock = R["rail_stock"] if p2040 else R["stock"]
    short = max(0.0, Lr - stock)
    rail_pieces = []
    splices = []
    splice_m = None
    if p2040:
        # 1 профиль 2040 на ребро; палка stock + остаток. Стык — где изгибающий момент меньше (оба варианта считаются по
        # реакциям неразрезной балки на 3 штырях при нагрузке от панелей и собственном весе)
        kg_m0 = R.get("rail_kg_m", 0.79)
        P0 = (nc * PN["kg"] / 2.0 + 2 * yr / 1000.0 * 0.45) * 9.81 / 2.0
        q0 = kg_m0 * 9.81 / 1000.0
        loads0 = [(x, P0) for x in cross_x]
        _w, _m, reac0 = _beam([x0, x1], pins_x, loads0, 1.0e9, q0)

        def m_at(xq):                                      # момент слева от сечения xq
            m = -q0 * (xq - x0) ** 2 / 2.0
            m -= sum(P * (xq - x) for x, P in loads0 if x < xq)
            m += sum(Rr * (xq - x) for x, Rr in zip(pins_x, reac0) if x < xq)
            return m
        if short <= 0:
            segs = [(x0, x1)]
        else:
            cand = [x0 + stock, x1 - stock]
            xs_ = min(cand, key=lambda c: abs(m_at(c)))
            splice_m = (xs_, m_at(xs_), [(c, m_at(c)) for c in cand])
            segs = [(x0, xs_), (xs_, x1)]
        for side, ys in (("pY", 1), ("nY", -1)):
            y0 = ys * yr - 10.0
            for j, (a, b) in enumerate(segs):
                nm = "RoofRail_%s_%s" % (side, "ab"[j]) if len(segs) > 1 else "RoofRail_%s" % side
                sh = stack_x(a, b, y0, z_m1, n=2)
                put(nm, "Рейка багажника %s, кусок %d: X %.0f…%.0f = %.0f мм (2040 V-slot на ребро, 40 мм вверх; палка %.0f)"
                    % ({"pY": "водит.", "nY": "пасс."}[side], j + 1, a, b, b - a, stock), sh, COL_ALU)
                rail_pieces.append((nm, b - a))
            if len(segs) > 1:
                xs_ = segs[0][1]
                splices.append((side, 1, xs_))
                for f, yy in (("o", ys * yr + ys * 10.0 - ys * 5.0), ("i", ys * yr - ys * 10.0 + ys * 5.0)):
                    for lv in (0, 1):
                        put("RoofSplice_%s_%s%d" % (side, f, lv + 1),
                            "Стык рейки 2040 %s (X %.0f): внутренний соединитель BLCCLOY 100×10×5 мм в %s боковом пазу (%s), 4 × M5×6"
                            % (side, xs_, ("наружном", "внутреннем")[f == "i"], ("нижний", "верхний")[lv]),
                            Part.makeBox(100.0, 5.0, 10.0, V(xs_ - 50.0, yy - 2.5, z_m1 + 5.0 + 20.0 * lv)), COL_ZINC)
                # снаружи — 2 прямые планки 4 отв. 80×20×4 по пазам (нижнему и верхнему)
                yo_ = ys * (yr + 10.0)
                for lv in (0, 1):
                    put("RoofSplicePlate_%s_%d" % (side, lv + 1),
                        "Стык рейки 2040 %s (X %.0f): прямая планка 2020, 4 отв., 80×20×4, на наружной грани (%s паз); 4 × M5×8 + T-гайки"
                        % (side, xs_, ("нижний", "верхний")[lv]),
                        Part.makeBox(80.0, 4.0, 20.0, V(xs_ - 40.0, yo_ if ys > 0 else yo_ - 4.0, z_m1 + 20.0 * lv)), COL_ZINC)
    for side, ys in (("pY", 1), ("nY", -1)) if not p2040 else ():
        y0 = ys * yr - 10.0
        for k in range(nL):
            zk = z_m1 + 20.0 * k
            if short <= 0:
                segs = [(x0, x1)]
            elif k % 2 == 0:
                segs = [(x0, x0 + short), (x0 + short, x1)]
            else:
                segs = [(x0, x1 - short), (x1 - short, x1)]
            for j, (a, b) in enumerate(segs):
                nm = "RoofRail_%s_L%d%s" % (side, k + 1, "ab"[j] if len(segs) > 1 else "")
                put(nm, "Рейка багажника %s, ярус %d (снизу), кусок %d: X %.0f…%.0f = %.0f мм (2020, палка %.0f)"
                    % ({"pY": "водит.", "nY": "пасс."}[side], k + 1, j + 1, a, b, b - a, stock), vslot_x(a, b, y0, zk), COL_ALU)
                rail_pieces.append((nm, b - a))
            if len(segs) > 1:
                xs_ = segs[0][1]
                splices.append((side, k + 1, xs_))
                # 2 внутренних соединителя BLCCLOY 100 мм — в боковых пазах (наружном и внутреннем)
                for f, yy in (("o", ys * yr + ys * 10.0 - ys * 5.0), ("i", ys * yr - ys * 10.0 + ys * 5.0)):
                    put("RoofSplice_%s_L%d_%s" % (side, k + 1, f),
                        "Стык рейки %s ярус %d (X %.0f): внутренний соединитель BLCCLOY 100×10×5 мм в боковом пазу, 4 установочных M5×6"
                        % (side, k + 1, xs_), Part.makeBox(100.0, 5.0, 10.0, V(xs_ - 50.0, yy - 2.5, zk + 5.0)), COL_ZINC)

    # ── стяжные пластины между ярусами (2-hole, шаг 20; 40×18×4) ──
    plates = []
    if nL >= 2:
        stations = []
        x = x0 + 60.0
        flip = 0
        while x < x1 - 60.0:
            stations.append((x, flip))
            x += R["plate_pitch"]
            flip ^= 1
        for side, k, xs_ in splices:                       # у стыков — по 2 с обеих сторон
            for dx in (-80.0, 80.0):
                stations += [(xs_ + dx, 0), (xs_ + dx, 1)]
        stations = [(x, f) for x, f in stations if min(abs(x - p) for p in pins_x) > sx / 2 + 25.0]
        n_pl = 0
        for side, ys in (("pY", 1), ("nY", -1)):
            for x, f in sorted(set(stations)):
                if low and f == 1 and min(abs(x - c) for c in cross_x) < 45.0:
                    f = 0                                  # у поперечины внутренняя грань занята торцом и уголком — пластина снаружи
                yface = ys * yr + (ys * 10.0 if f == 0 else -ys * 10.0)       # 0 — наружная грань, 1 — внутренняя
                ypl = yface if (ys * (1 if f == 0 else -1)) > 0 else yface - 4.0
                n_pl += 1
                plates.append("RoofTiePlate_%s_%02d" % (side, n_pl))
                put(plates[-1], "Стяжная пластина 2020, 2 отв. (шаг 20): ярусы рейки %s, X %.0f, %s грань; 2 × M5×8 + T-гайки"
                    % (side, x, ("наружная", "внутренняя")[f]), Part.makeBox(18.0, 4.0, 40.0, V(x - 9.0, ypl, z_m1)), COL_ZINC)

    # ── поперечины: под отверстиями рам (у каждого ряда 2) ──
    yc0, yc1 = (-(yr - 10.0), yr - 10.0) if low else (-(yh + 10.0), yh + 10.0)
    n_br = 0
    n_bolt = 0
    n_bolt_web = 0
    xe = R.get("end_cross_rear")
    cross_all = ([x0 + float(xe)] if xe else []) + cross_x     # торцевая поперечина сзади (без панелей) — RoofCross_0
    for i_, cx in enumerate(cross_all):
        i = i_ - (1 if xe else 0)
        put("RoofCross_%d" % (i + 1), (("Поперечина 2020 #0 — торцевая сзади (без панелей, связывает концы реек): X %.0f, "
                                        "Y %.0f…%.0f = %.0f мм" % (cx, yc0, yc1, yc1 - yc0)) if i < 0 else
                                       ("Поперечина 2020 #%d: X %.0f (под отверстиями рам ряда %d), Y %.0f…%.0f = %.0f мм"
                                        % (i + 1, cx, i // 2 + 1, yc0, yc1, yc1 - yc0)))
            + ("; между рейками на уровне их низа, в торцах резьба M5 (центр. отверстие ⌀4.2)" if low else ""),
            vslot_y(cx - 10.0, yc0, yc1, z_c0), COL_ALU)
        if low:
            for side, ys in (("pY", 1), ("nY", -1)):
                # болт M5×35 ISO 7380 снаружи сквозь нижний ярус рейки в торец поперечины (головка — на наружной грани рейки)
                thru_web = side_in and min(abs(cx - p) for p in pins_x) < sx / 2.0 + 5.0   # торец — напротив стенки кронштейна
                y_out = ys * (yr + 10.0 + (t if thru_web else 0.0))
                bl = 40.0 if thru_web else 35.0
                bolt = Part.makeCylinder(2.5, bl, V(cx, y_out, z_m1 + 10.0), V(0, -ys, 0)).fuse(
                    Part.makeCylinder(4.75, 2.75, V(cx, y_out, z_m1 + 10.0), V(0, ys, 0)))
                n_bolt += 1
                n_bolt_web += 1 if thru_web else 0
                put("RoofCrossBolt_%d_%s" % (i + 1, side),
                    ("Болт M5×40 ISO 7380 + шайба: сквозь СТЕНКУ кронштейна BSWAN (досверлить ⌀5.5) и нижний ярус рейки %s в резьбу "
                     "M5 торца поперечины #%d; синий фиксатор" if thru_web else
                     "Болт M5×35 ISO 7380 + шайба: сквозь нижний ярус рейки %s (отв. ⌀5.5 поперёк, по оси) в резьбу M5 торца "
                     "поперечины #%d; синий фиксатор") % (side, i + 1), bolt, COL_STEEL)
                # уголок сверху: полка на поперечине, стенка — на внутренней грани верхнего яруса
                lg, tb_ = 28.0, 4.0
                y_in = ys * (yr - 10.0)                   # внутренняя грань рейки
                if side_in:                               # уголок в плане (вровень с поперечиной): торец поперечины ↔ внутр. грань
                    # нижнего яруса — сверху ничего, под панелями свободно
                    a_ = Part.makeBox(lg, tb_, 20.0, V(cx + 10.0, y_in - (tb_ if ys > 0 else 0.0), z_c0))
                    b_ = Part.makeBox(tb_, lg, 20.0, V(cx + 10.0, y_in - (lg if ys > 0 else 0.0), z_c0))
                    where = "сбоку (в плане), к внутренней грани нижнего яруса рейки"
                else:
                    a_ = Part.makeBox(20.0, lg, tb_, V(cx - 10.0, y_in - (lg if ys > 0 else 0.0), z_c1))
                    b_ = Part.makeBox(20.0, tb_, lg, V(cx - 10.0, y_in - (tb_ if ys > 0 else 0.0), z_c1))
                    where = "сверху, к внутренней грани верхнего яруса рейки"
                n_br += 1
                put("RoofCrossBracket_%d_%s" % (i + 1, side),
                    "Уголок 2020 (литой 20×28×28): поперечина #%d ↔ рейка %s, %s; 2 × M5×8 + T-гайки (держит поперечину от проворота "
                    "вокруг болта)" % (i + 1, side, where), a_.fuse(b_), COL_ZINC)
            continue
        for side, ys in (("pY", 1), ("nY", -1)):
            for f, dx in (("r", -1), ("f", 1)):
                lg, tb_ = 28.0, 4.0                      # стандартный литой уголок 2020: 20 × 28 × 28, стенка ~4
                xa = cx + dx * 10.0 + (0.0 if dx > 0 else -lg)
                hor = Part.makeBox(lg, 20.0, tb_, V(xa, ys * yh - 10.0, z_r1))
                ver = Part.makeBox(tb_, 20.0, lg, V(cx + dx * 10.0 - (tb_ if dx < 0 else 0.0), ys * yh - 10.0, z_r1))
                n_br += 1
                put("RoofCrossBracket_%d_%s_%s" % (i + 1, side, f),
                    "Уголок 2020 (литой 20×28×28): поперечина #%d ↔ верхний паз рейки %s, %s; 2 × M5×8 + T-гайки"
                    % (i + 1, side, {"r": "сзади", "f": "спереди"}[f]), hor.fuse(ver), COL_ZINC)

    # ── панели ──
    panels = []
    fwp = PN["frame_w"]
    board = None
    for r_, s in enumerate(rows):
        for c_, y0 in enumerate(cols):
            slot = "R%dC%d" % (r_ + 1, c_ + 1)
            if FB and slot == FB["slot"]:                  # вместо панели — фанерная вставка с отверстием под дымоход
                bt = FB["t"]
                b_ = Part.makeBox(PL, PW, bt, V(s, y0, z_c1))
                hole_r = None
                if flue is not None:
                    fl_ = doc.getObject("Shower_Flue")
                    fr_ = ((fl_.Shape.BoundBox.XMax - fl_.Shape.BoundBox.XMin) / 2.0) if fl_ is not None else 38.0
                    hole_r = fr_ + FB["hole_clear"]
                    b_ = b_.cut(Part.makeCylinder(hole_r, bt + 2.0, V(flue["x"], flue["y"], z_c1 - 1.0)))
                put("RoofFlueBoard", "Вставка на месте панели %s: %s, %.0f × %.0f × %.0f мм; отверстие ⌀%.0f под дымоход (зазор %.0f мм "
                    "до трубы — не горючее касание; кромку отверстия обшить жестью/алюминием); 4 × M5 к поперечинам, как панель"
                    % (slot, FB["title"], PL, PW, bt, 2 * hole_r if hole_r else 0, FB["hole_clear"]), b_, (0.72, 0.55, 0.33))
                board = dict(slot=slot, x=(s, s + PL), y=(y0, y0 + PW), z=(z_c1, z_c1 + bt), hole_r=hole_r)
                continue
            outer = Part.makeBox(PL, PW, PH, V(s, y0, z_c1))
            frame = outer.cut(Part.makeBox(PL - 2 * fwp, PW - 2 * fwp, PH + 2, V(s + fwp, y0 + fwp, z_c1 - 1)))
            glass = Part.makeBox(PL - 2 * fwp + 2.0, PW - 2 * fwp + 2.0, 4.0, V(s + fwp - 1.0, y0 + fwp - 1.0, z_p1 - 5.0))
            nm = "SolarPanel_R%dC%d" % (r_ + 1, c_ + 1)
            put(nm + "_Frame", "Рама панели %s (анод. алюминий, 30 мм); 4 отверстия крепления — %.0f мм от торцов" % (nm, hf),
                frame, COL_PFRAME)
            put(nm, "Солнечная панель %s — %s, 100 W; X %.0f…%.0f, Y %.0f…%.0f" % (nm, PN["title"], s, s + PL, y0, y0 + PW),
                glass, COL_PANEL)
            panels.append(nm)

    # ── проверки ──
    import math
    chk = []
    if flue is not None and board is not None and board["hole_r"]:
        hx0, hx1 = flue["x"] - board["hole_r"], flue["x"] + board["hole_r"]
        hy0, hy1 = flue["y"] - board["hole_r"], flue["y"] + board["hole_r"]
        chk.append(("отверстие вставки ↔ край вставки (мин.)", min(hx0 - board["x"][0], board["x"][1] - hx1,
                                                                  hy0 - board["y"][0], board["y"][1] - hy1)))
        chk.append(("низ колпака над верхом панелей", flue["z0"] - z_p1))
        others = [n_ for n_ in parts if n_.startswith("SolarPanel") and not n_.endswith("_Frame")]
        chk.append(("колпак ↔ ближайшая панель (3D)", min(cap.Shape.distToShape(parts[n_])[0] for n_ in others)))
        chk.append(("дымоход ↔ ближайшая поперечина (3D)",
                    min(doc.getObject("Shower_Flue").Shape.distToShape(parts[n_])[0] for n_ in parts if n_.startswith("RoofCross_"))))
    elif flue is not None:
        dx_ = min([abs(flue["x"] - (s + PL)) for s in rows] + [abs(s - flue["x"]) for s in rows])
        chk.append(("колпак дымохода ↔ край панели по X (до центра − r)", dx_ - flue["r"]))
        chk.append(("колпак дымохода ↔ рейка (по Y)", (yr - 10.0) - (abs(flue["y"]) + flue["r"])))
        chk.append(("низ колпака над верхом панелей", flue["z0"] - z_p1))
        sh_cap = cap.Shape
        chk.append(("колпак ↔ ближайшая деталь багажника (3D)",
                    min(sh_cap.distToShape(p)[0] for n_, p in parts.items() if not n_.startswith("RoofPin"))))
    chk.append(("поле панелей ↔ внутренняя грань рейки (по Y)", (yr - 10.0) - field_w / 2.0))
    chk.append(("низ рейки над дном углубления штыря", z_m1 - z_pin))
    # роль скана: высота крыши под передним/задним концом рейки
    roof_z = {}
    try:
        from .scan import scan_points
        import numpy as np
        P = scan_points()
        for nm_, xq in (("зад", x0), ("перед", x1)):
            m = (abs(P[:, 0] - xq) < 80) & (abs(P[:, 1]) < 600)
            roof_z[nm_] = float(P[m, 2].max()) if m.any() else float("nan")
    except Exception:
        pass

    # ── расчёт рейки ──
    E = 69000.0
    I1, A1 = 6982.0, 158.0                                # 2020: Ix ≈ 0.70 см⁴, площадь ≈ 1.58 см²
    I40 = 46000.0                                         # 2040 на ребро: I ≈ 4.6 см⁴ (TNUTZ EXM-2040 4.62; 80/20 20-2040 4.54)
    kg_m = 0.45
    kg_m40 = R.get("rail_kg_m", 0.79)
    gg = 9.81
    P_cb = (nc * PN["kg"] / 2.0 + (yc1 - yc0) / 1000.0 * kg_m) * gg / 2.0   # на одну рейку от одной поперечины, Н
    q = (kg_m40 if p2040 else nL * kg_m) * gg / 1000.0
    xs_extra = [x0 + i * (x1 - x0) / 60.0 for i in range(61)]
    loads = [(x, P_cb) for x in cross_x]
    res = {}
    for nm_, EI in (("1 × 2020", E * I1), ("2 × 2020 без связи", 2 * E * I1),
                    ("2 × 2020 стянуты (оценка 0.9·составного)", E * (2 * I1 + 2 * A1 * 10.0 ** 2) * 0.9),
                    ("1 × 2040 на ребро", E * I40)):
        w1, m1, r1 = _beam(xs_extra, pins_x, loads, EI, q)
        w3, m3, r3 = _beam(xs_extra, pins_x, [(x, 3 * P) for x, P in loads], EI, 3 * q)
        res[nm_] = (w1, w3, m3)
    w1, m1, reac = _beam(xs_extra, pins_x, loads, E * I1, q)
    W1 = I1 / 10.0
    Wc = (2 * I1 + 2 * A1 * 100.0) / 20.0
    m_cap1, m_capc = 110.0 * W1 / 1000.0, 110.0 * Wc / 1000.0       # Н·м при σ = 110 МПа (6063-T5, с запасом от σт ≈ 145)
    m_cap40 = 110.0 * (I40 / 20.0) / 1000.0
    mass_alu = (sum(l for _, l in rail_pieces) * (kg_m40 if p2040 else kg_m) + len(cross_all) * (yc1 - yc0) * kg_m) / 1000.0
    mass_mounts = 6 * 0.35
    mass_pan = len(panels) * PN["kg"]
    mass_small = (n_br * 0.025 + len(plates) * 0.02 + 0.6)
    mass_total = mass_alu + mass_mounts + mass_pan + mass_small

    # ── раскрой и спецификация ──
    cross_pieces = [("RoofCross_%d" % (i - (1 if xe else 0) + 1), yc1 - yc0) for i in range(len(cross_all))]
    if p2040:
        sticks = _pack(rail_pieces, stock, R["kerf"])                     # 2040 — палки rail_stock
        sticks20 = _pack(cross_pieces, R["stock"], R["kerf"])             # 2020 — палки stock (2440)
    else:
        sticks = _pack(rail_pieces + cross_pieces, stock, R["kerf"])
        sticks20 = []
    n_cross = len(cross_x)
    tn_brackets = n_br * 2
    n_pan_bolts = (len(panels) + (1 if board else 0)) * 4
    n_splice_pl = 2 * len(splices) if p2040 else 0          # планки 4 отв. снаружи стыка 2040
    tn_plates = len(plates) * 2 + n_splice_pl * 4
    tn_panels = n_pan_bolts
    tn_mounts = 12                                        # по 2 на кронштейн
    bom = ([
        ("Профиль 2040 V-slot %.0f мм — рейки (CtopoGo B0CLH49RGM, 4 шт. в упаковке)" % stock, "%d палки" % len(sticks)),
        ("Профиль 2020 V-slot %.0f мм — поперечины (SeekLiny B0F83QJV1M)" % R["stock"], "%d палок" % len(sticks20)),
    ] if p2040 else [
        ("Профиль 2020 V-slot 2440 мм (SeekLiny B0F83QJV1M, 10 шт.)", "%d палок" % len(sticks))]) + [
        ("Кронштейны BSWAN на штыри (B0D9VN67HN, 6 шт.)", "6"),
        ("Внутренний прямой соединитель 2020, 100 мм (BLCCLOY B0CFVB9266, 10 шт. + винты M5×6)",
         "%d" % ((4 if p2040 else 2) * len(splices))),
        ("Уголок 2020 литой 20×28×28 (поперечина ↔ рейка)", "%d" % n_br),
    ] + ([("Болт M5×35 ISO 7380 + шайба M5 (сквозь нижний ярус рейки в торец поперечины; метчик M5 в торец)",
           "%d" % (n_bolt - n_bolt_web))] if n_bolt else []) + (
        [("Болт M5×40 ISO 7380 + шайба M5 (то же, но ещё сквозь стенку кронштейна — досверлить в ней ⌀5.5)", "%d" % n_bolt_web)]
        if n_bolt_web else []) + ([("Фанера 3/4″ exterior/marine под вставку 1011 × 460 (+ лак/краска, жесть на кромку отверстия)", "1")]
                              if board else []) + [
    ] + ([("Пластина 2020 прямая 2 отв. 40×18×4, шаг 20 (ярусы реек)", "%d" % len(plates))] if plates else []) + (
        [("Планка 2020 прямая 4 отв. 80×20×4 (стык рейки 2040 снаружи)", "%d" % n_splice_pl)] if n_splice_pl else []) + [
        ("T-гайка M5 под паз 6 мм (hammer-head / drop-in — ставится сбоку в собранный профиль)",
         "%d (уголки %d + пластины %d + панели %d + кронштейны %d)" % (tn_brackets + tn_plates + tn_panels + tn_mounts,
                                                                     tn_brackets, tn_plates, tn_panels, tn_mounts)),
        ("Винт M5×8 (уголки, пластины)", "%d" % (tn_brackets + tn_plates)),
        ("Болт M5×12 + шайба M5 (рама панели → поперечина)", "%d" % (len(panels) * 4)),
    ] + ([("Болт M5×30 + шайба M5 (вставка → поперечина)", "4")] if board else []) + [
        (("Винт M5×10 + T-гайка (стенка кронштейна → боковой паз нижнего яруса рейки, штатные 2 отв.)" if side_in else
          "Болт M5×12 + кузовная шайба M5×20 (кронштейн → нижний паз рейки)"), "%d" % tn_mounts),
        (("Заглушка торца 2040" if p2040 else "Заглушка торца 2020"), "%d" % (4 if p2040 else 2 * 2 * nL + (0 if low else 2 * n_cross))),
        ("Синий фиксатор резьбы (есть)", "на все M5"),
    ]
    roof_summary = dict(pins_x=pins_x, yh=yh, z=(z_pin, z_m1, z_r1, z_c1, z_p1), rows=rows, cols=cols, gap_after=gap_after,
                        field=(rows[0], rows[-1] + PL, field_w), rack=(x0, x1, -max(yr + 10.0, yh + sy / 2.0 + 2.0), max(yr + 10.0, yh + sy / 2.0 + 2.0)), z_mt=z_mt, side_in=side_in, yr=yr, cross_x=cross_x, splices=splices,
                        flue=flue, chk=chk, roof_z=roof_z, res=res, reac=reac, m_cap=(m_cap1, m_capc),
                        mass=(mass_alu, mass_mounts, mass_pan, mass_small, mass_total), sticks=sticks, bom=bom,
                        n_panels=len(panels), short=short, n_plates=len(plates), n_br=n_br, board=board, low=low, p2040=p2040,
                        sticks20=sticks20, splice_m=splice_m, m_cap40=m_cap40, stock=stock,
                        cross_end=(cross_all[0] if xe else None))
    S.put(locals(), "roof_summary")


def report(S):
    """Сводка: багажник на крыше и панели."""
    r = S.roof_summary
    if not r or not isinstance(r, dict):
        return
    print("=" * 70)
    print("[БАГАЖНИК НА КРЫШЕ] " + ("рейки 2040 + поперечины 2020" if r.get("p2040") else "2020") + " на 6 заводских штырях + %d панелей Rvpozwer 100W (%d W)%s" % (
        r["n_panels"], 100 * r["n_panels"], ("; вместо %s — фанерная вставка с отверстием под дымоход" % r["board"]["slot"]) if r["board"] else ""))
    px = r["pins_x"]
    print("  Штыри (таблица Ram L2H2): X %s (шаг %.1f и %.1f), Y ±%.0f (между 1480); X от порога — оценка ±25 мм"
          % (", ".join("%.0f" % x for x in px), px[1] - px[0], px[2] - px[1], r["yh"]))
    zp, zm, zr, zc, zt = r["z"]
    print("  Поперечины: %s" % ((("между рейками, на уровне их низа" if r.get("p2040") else "между нижними ярусами реек") + " (болт M5 в торец + уголок %s)" % ("сбоку, в плане" if r.get("side_in") else "сверху"))
                                if r["low"] else "сверху реек (2 уголка)"))
    if r.get("side_in"):
        print("  Рейки%s: сбоку к стенке кронштейна (кронштейн развёрнут на 180°, стенка к салону), ось рейки |Y| %.1f; верх кронштейна %.0f"
              % (" 2040 на ребро" if r.get("p2040") else "", r["yr"], r["z_mt"]))
    print("  Высоты: дно углубления %.0f; низ реек %.0f; верх реек %.0f; верх поперечин %.0f; верх панелей %.0f "
          "(над крышей +%.0f мм)" % (zp, zm, zr, zc, zt, zt - (zp + ANCHORS["roof_pins"]["z_pocket"])))
    x0, x1, y0, y1 = r["rack"]
    print("  Багажник: X %.0f…%.0f (%.0f мм), ширина %.0f мм (Y ±%.0f); свес за штыри: сзади %.0f, спереди %.0f"
          % (x0, x1, x1 - x0, y1 - y0, y1, px[0] - x0, x1 - px[-1]))
    import math
    for k_, v_ in r["roof_z"].items():
        if not math.isnan(v_) and v_ < zp:
            print("  Крыша (скан, грубо) под %s концом реек: Z≈%.0f — под рейкой ~%.0f мм (там крыша уже скругляется %s)"
                  % ({"зад": "задним", "перед": "передним"}[k_], v_, zm - v_, {"зад": "к задним дверям", "перед": "к кабине"}[k_]))
    print("  Ряды панелей (X начала): %s; колонки (Y начала): %s; поле %.0f × %.0f мм%s"
          % (", ".join("%.0f" % s for s in r["rows"]), ", ".join("%.0f" % c for c in r["cols"]),
             r["field"][1] - r["field"][0], r["field"][2],
             ("; разрыв под дымоход — после ряда %d" % r["gap_after"]) if r["gap_after"] else ""))
    print("  Поперечины X: %s%s" % (", ".join("%.0f" % x for x in r["cross_x"]),
                                   ("; торцевая сзади (#0, без панелей) — X %.0f" % r["cross_end"]) if r.get("cross_end") else ""))
    if r["splices"]:
        print("  Стыки реек: %s" % "; ".join(("%s — X %.0f" % (s[0], s[2])) if r.get("p2040") else ("%s ярус %d — X %.0f" % s)
                                              for s in r["splices"]))
    if r["flue"]:
        f = r["flue"]
        print("  Дымоход: колпак ⌀%.0f в X %.0f, Y %+.0f, Z %.0f…%.0f" % (2 * f["r"], f["x"], f["y"], f["z0"], f["z1"]))
    print("  Зазоры: " + "; ".join("%s %.0f" % c for c in r["chk"]))
    print("  Рейка (неразрезная, 3 опоры), прогиб макс 1g / 3g, момент 3g:")
    for k, (w1, w3, m3) in r["res"].items():
        print("     %-40s %.1f / %.1f мм, %.0f Н·м" % (k, w1, w3, m3 / 1000.0))
    print("     допустимый момент (σ 110 МПа): 1 × 2020 — %.0f Н·м, 2 × 2020 стянуты — %.0f Н·м, 2040 на ребро — %.0f Н·м"
          % (r["m_cap"] + (r.get("m_cap40", 0.0),)))
    if r.get("splice_m"):
        xs_, m_, cand = r["splice_m"]
        print("  Стык рейки 2040: X %.0f (момент 1g %.1f Н·м; варианты: %s)"
              % (xs_, m_ / 1000.0, ", ".join("X %.0f → %.1f Н·м" % (c, m / 1000.0) for c, m in cand)))
    print("  Нагрузка на штырь (1g, одна сторона): сзади→вперёд %s Н (лимит Ram 245 Н = 25 кг)"
          % ", ".join("%.0f" % v for v in r["reac"]))
    ma, mm, mp, ms, mt = r["mass"]
    print("  Масса: профиль %.1f + кронштейны %.1f + панели %.0f + мелочь %.1f = %.0f кг (лимит Ram 150 кг)" % (ma, mm, mp, ms, mt))
    for title_, st_, L_ in ((("2040", r["sticks"], r["stock"]), ("2020", r["sticks20"], ROOF_RACK["stock"])) if r.get("p2040")
                            else (("2020", r["sticks"], ROOF_RACK["stock"]),)):
        print("  Раскрой %s, палки %.0f (пропил %.1f): %d шт." % (title_, L_, ROOF_RACK["kerf"], len(st_)))
        for i, s in enumerate(st_):
            used = sum(l for _, l in s) + ROOF_RACK["kerf"] * len(s)
            whole = len(s) == 1 and abs(s[0][1] - L_) < 1.0
            print("     палка %2d: %s → %s" % (i + 1, " + ".join("%s %.0f" % (n, l) for n, l in s),
                                              "целиком, без реза" if whole else "остаток %.0f" % max(0.0, L_ - used)))
    print("  Спецификация:")
    for n, q in r["bom"]:
        print("     • %s — %s" % (n, q))
    print("=" * 70)
