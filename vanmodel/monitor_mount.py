# -*- coding: utf-8 -*-
"""Поворотная рама монитора 24″ на стойке у кухни — вариант van_v1_rect_pan (2026-11-26, Dimitri).

Стойка GalleyPost_Front (strut 1-5/8 × 13/16″, уже стоит, как стойки кровати) — у водительского борта перед кухней, сразу
за водительским сиденьем. Dimitri: в фургоне «обшивка → утеплитель → декоративная панель → стойки»; вешать можно ТОЛЬКО на
стойки. Поэтому на спинку стойки — два косяка 2020 друг перед другом (болты M8 насквозь в овалы, как у реек этажерки):
передний косяк выносит ось петель на 40 мм от спинки, чтобы сложенная рама не упиралась вверху в завал борта.

Рама (V-Slot 2020): стойка у петель + дальняя стойка + нижняя перекладина (ниже монитора) + 2 перекладины VESA (100 мм по
центрам; монитор — 4 винта M4 сзади сквозь них прямо в его гнёзда VESA, без пластины), уголки 2020 во внутренних углах. 2 цинковые петли 2020
(BLCCLOY B0F957JTDV) — на лицевых гранях косяка и стойки рамы, ось над стыком. Поворот +90° вокруг +Z:
  • сложено — рама вдоль борта (назад от стойки), над столешницей и ниже подвесного шкафчика, экран → в салон (−Y);
  • открыто — рама поперёк кухни, экран → вперёд (+X), на развёрнутые сиденья; в проход не выходит (вся над столешницей).
Фиксация (Dimitri: «надёжно и удобно, по возможности готовая фурнитура для 2020»; 2026-11-26 — открытое положение на магнитах):
  • сложено (в дороге) — дальний конец рамы лежит на неподвижной задней рейке 2020 (вторая точка опоры) и притянут
    к ней защёлкой-лягушкой (draw latch); нижняя перекладина — на резиновой ленте по рейке;
  • открыто — нижняя перекладина прилипает к магниту-чашке ⌀20×6 на коротком упоре 2020 (магнит — он же упор).
Защёлка — у нижней перекладины, ниже монитора: до неё достаёт рука (126 мм до столешницы).
"""
import math

import FreeCAD as App
import Part

from .anchors import ANCHORS
from .params import BED
from .params_rect import MONITOR_MOUNT
from .common import add_shape, add_box, COL_STRUT, COL_BOLT
from .strut import STRUT_HOLE0, STRUT
from .scan import y_at_z
from .vslot import vslot_2020, vslot_x, vslot_y

V = App.Vector
PROF = (0.78, 0.80, 0.84)
ZINC = (0.62, 0.63, 0.66)
STEEL = (0.30, 0.30, 0.32)
RUBBER = (0.10, 0.10, 0.10)
SCREEN = (0.08, 0.09, 0.11)

# что поворачивается вместе с рамой (для анимации monitor.py и проверок)
MOVING = ["MonitorFrame_HingeStile", "MonitorFrame_FarStile", "MonitorFrame_ArmBottom", "MonitorFrame_ArmVesaBottom",
          "MonitorFrame_ArmVesaTop"] + ["MonitorFrame_Bracket_%d" % i for i in range(1, 7)] + [
          "MonitorVesaScrew_%d" % i for i in range(1, 5)] + [
          "MonitorHingeLeaf_1", "MonitorHingeLeaf_2", "Monitor_24",
          "MonitorLatchFolded", "MonitorMagnetStrike_Open"]


def _lbr(x0, z0, sx, sz, y0, leg=20.0, t=3.0, w=20.0):
    """Уголок 2020 (L 20×20) в плоскости XZ: угол (x0, z0), полки — в сторону sx (±1) по X и sz (±1) по Z; ширина w по Y от y0."""
    a = Part.makeBox(leg, w, t, V(x0 if sx > 0 else x0 - leg, y0, z0 if sz > 0 else z0 - t))
    b = Part.makeBox(t, w, leg, V(x0 if sx > 0 else x0 - t, y0, z0 if sz > 0 else z0 - leg))
    return a.fuse(b).removeSplitter()


def mount(S):
    doc = S.doc
    M = MONITOR_MOUNT
    S.monitor_summary = None
    if not M.get("enable") or doc.getObject("BedPost_pY_front") is None:
        S.put(locals(), "monitor_summary")
        return
    ft = S.floor_top
    sw, sd = BED["strut_w"], BED["strut_d"]
    px, py, pt = BED["plate"]
    AP, AG = ANCHORS["bed_posts"], ANCHORS["galley_post"]
    g = doc.addObject("App::DocumentObjectGroup", "MonitorMount")
    g.Label = "Поворотная рама монитора 24″ на стойке у кухни (V-Slot 2020, петли BLCCLOY) — проект 2026-11-26"
    parts = {}

    def put(name, label, shape, color, tr=None):
        add_shape(doc, name, label, shape, color=color, transparency=tr, group=g)
        parts[name] = shape
        return shape

    # ═══════ стойка у кухни (уже стоит) — как стойки кровати ═══════
    bp = doc.getObject("BedPost_pY_front").Shape.BoundBox
    xp = bp.XMin + AG["front_face_from_bed_post_rear"] - sw / 2.0          # центр стойки по X
    y_out = bp.YMax                                                        # грань к борту (как у стоек кровати: 8 мм до ребра)
    ys = y_out - sd                                                        # спинка с овалами — в салон
    zp0 = ft + pt
    add_box(doc, "GalleyPostPlate_Front", "Пластина под стойкой у кухни (как у стоек кровати, шурупы в фанеру пола)",
            (px, py, pt), (xp - px / 2.0, y_out - py, ft), color=COL_STRUT, group=g)
    add_box(doc, "GalleyPost_Front", "Стойка у кухни (strut 1-5/8 × 13/16″, L=%.0f, уже стоит; X=%.0f по рулетке 2026-11-25) — "
            "на ней висит рама монитора" % (BED["post_len"], xp), (sw, sd, BED["post_len"]), (xp - sw / 2.0, ys, zp0),
            color=COL_STRUT, group=g)
    STRUT_HOLE0["GalleyPost_Front"] = AG.get("hole0_z", AP["hole0_z"]) - pt
    post = Part.makeBox(sw, sd, BED["post_len"], V(xp - sw / 2.0, ys, zp0))

    # ═══════ косяки: задний — на спинке стойки, передний — перед ним; 2 болта M8 насквозь в овалы ═══════
    z0, z1 = ft + M["z_frame"][0], ft + M["z_frame"][1]
    xj0 = xp - 10.0                                                        # стык петель = грань косяков к раме (X)
    yf = ys - 40.0                                                         # лицевая грань переднего косяка и рамы (сложенной)
    ko = M["knuckle_off"]
    ax, ay = xj0, yf - ko                                                  # ось петель
    hole0 = zp0 + STRUT_HOLE0["GalleyPost_Front"]
    bolt_z = [hole0 + STRUT["pitch"] * k for k in M["bolt_ovals"]]
    drill = Part.makeCompound([Part.makeCylinder(4.25, 60.0, V(xp, yf - 10.0, zb), V(0, 1, 0)) for zb in bolt_z])
    put("MonitorJamb_Rear", "Задний косяк: V-Slot 2020 L=%.0f на спинке стойки у кухни, сквозь него — 2 болта M8 в овалы стойки"
        % (z1 - z0), vslot_2020(xj0, ys - 20.0, z0, z1).cut(drill), PROF)
    put("MonitorJamb_Front", "Передний косяк: V-Slot 2020 L=%.0f перед задним (выносит ось петель на 40 мм от стойки — сложенная "
        "рама не упирается вверху в завал борта); на лицевой грани — 2 петли и упор" % (z1 - z0),
        vslot_2020(xj0, yf, z0, z1).cut(drill), PROF)
    for i, zb in enumerate(bolt_z, 1):
        b = Part.makeCylinder(4.0, (ys + sd - 3.0) - yf, V(xp, yf, zb), V(0, 1, 0)).fuse(
            Part.makeCylinder(6.5, 5.0, V(xp, yf - 5.0, zb), V(0, 1, 0))).fuse(
            Part.makeCylinder(7.5, 6.5, V(xp, ys + 2.0, zb), V(0, 1, 0)))
        put("MonitorJambBolt_%d" % i, "Болт M8×50 (класс 8.8, оцинк.) через оба косяка (сверлить ⌀8.5 поперёк профиля) и овал №%d "
            "стойки, Z=%.0f над полом; шайба + гайка внутри канала strut — как болты реек этажерки" % (M["bolt_ovals"][i - 1], zb - ft),
            b, COL_BOLT)

    # ═══════ петли (2 шт.) ═══════
    for i, zc in enumerate(M["hinge_z"], 1):
        zc += ft
        fixed = Part.makeBox(19.0 - 4.5, 2.0, 30.0, V(ax + 4.5, yf - 2.0, zc - 15.0)).fuse(
            Part.makeCylinder(3.4, 30.0, V(ax, ay, zc - 15.0)))          # ⌀8 у продавца; в модели ⌀6.8 — не касаться граней профилей
        put("MonitorHinge_%d" % i, "Петля 2020 №%d (цинк, 38×30 мм, ось ⌀4): неподвижная половина на переднем косяке, Z=%.0f; "
            "винты M4 потай + Т-гайки M4 (в комплекте BLCCLOY)" % (i, zc - ft), fixed, ZINC)
        put("MonitorHingeLeaf_%d" % i, "Петля №%d: подвижная половина — на стойке рамы" % i,
            Part.makeBox(19.0 - 4.5, 2.0, 30.0, V(ax - 19.0, yf - 2.0, zc - 15.0)), ZINC)

    # ═══════ рама (сложена — вдоль борта, назад от стойки) ═══════
    # 2026-11-26 (Dimitri): VESA — это 4 резьбовых отверстия M4 В САМОМ МОНИТОРЕ (квадрат 100×100). Поэтому без пластины VESA:
    # две перекладины рамы стоят точно на высоте отверстий (100 мм по центрам), винты M4 проходят сквозь перекладины
    # (сверлить ⌀4.5 поперёк профиля, по центру) прямо в монитор, головки — сзади. Нижняя перекладина — ниже монитора:
    # на её дальнем конце защёлка (рука достаёт), у петель — упор с магнитом; дальняя стойка замыкает прямоугольник.
    MO = M["monitor"]
    mz0 = ft + M["z_monitor"]
    mzc = mz0 + MO["H"] / 2.0 + M.get("vesa_dz", 0.0)                       # центр VESA по высоте (по умолчанию — центр экрана)
    vx = M["vesa_x"]                                                       # центр VESA — от оси петель вдоль рамы
    xv0 = ax - M["frame_len"]                                              # дальняя стойка: X xv0..xv0+20
    xh0 = ax - 20.0                                                        # стойка у петель: X xh0..ax
    zr = [mzc - 50.0, mzc + 50.0]                                          # центры перекладин VESA
    put("MonitorFrame_HingeStile", "Стойка рамы у петель: V-Slot 2020 L=%.0f" % (z1 - z0), vslot_2020(xh0, yf, z0, z1), PROF)
    put("MonitorFrame_FarStile", "Дальняя стойка рамы: V-Slot 2020 L=%.0f (за отверстиями VESA); снизу на ней защёлка №1"
        % (zr[1] + 10.0 - z0), vslot_2020(xv0, yf, z0, zr[1] + 10.0), PROF)
    la = xh0 - (xv0 + 20.0)
    put("MonitorFrame_ArmBottom", "Нижняя перекладина рамы (ниже монитора): V-Slot 2020 L=%.0f; сложенная — лежит на задней рейке "
        "(резиновая лента), у петель — касается магнита упора" % la, vslot_x(xv0 + 20.0, xh0, yf, z0), PROF)
    xs = [ax - vx - 50.0, ax - vx + 50.0]                                  # отверстия VESA по X
    holes = Part.makeCompound([Part.makeCylinder(2.25, 30.0, V(x_, yf - 5.0, z_), V(0, 1, 0)) for x_ in xs for z_ in zr])
    for nm, zc_, t_ in (("MonitorFrame_ArmVesaBottom", zr[0], "нижние"), ("MonitorFrame_ArmVesaTop", zr[1], "верхние")):
        put(nm, "Перекладина VESA (%s отверстия монитора): V-Slot 2020 L=%.0f, Z центра %.1f над полом; 2 отверстия ⌀4.5 поперёк "
            "профиля через 100 мм (в %.0f и %.0f мм от оси петель), винты M4 сзади прямо в монитор" % (t_, la, zc_ - ft, vx - 50, vx + 50),
            vslot_x(xv0 + 20.0, xh0, yf, zc_ - 10.0).cut(holes), PROF)
    br = []
    for zc_ in (z0 + 20.0,):
        br += [(xv0 + 20.0, zc_, 1, 1), (xh0, zc_, -1, 1)]
    for zc_ in zr:                                                         # под перекладинами VESA — уголки снизу
        br += [(xv0 + 20.0, zc_ - 10.0, 1, -1), (xh0, zc_ - 10.0, -1, -1)]
    for i, (xc, zc, sx, sz) in enumerate(br, 1):
        put("MonitorFrame_Bracket_%d" % i, "Уголок 2020 (20×20) во внутреннем углу рамы №%d, винты M5 + Т-гайки" % i,
            _lbr(xc, zc, sx, sz, yf), PROF)

    # ═══════ монитор — винтами M4 прямо в перекладины ═══════
    xc_v = ax - vx
    mon = Part.makeBox(MO["W"], MO["T"], MO["H"], V(xc_v - MO["W"] / 2.0, yf - MO["T"], mz0))
    put("Monitor_24", MO["title"] + "; задней стенкой прямо на перекладинах VESA; сложено — экран в салон (к сдвижной двери), "
        "открыто — вперёд (к лобовому)", mon, SCREEN)
    for k, (x_, z_) in enumerate([(x_, z_) for z_ in zr for x_ in xs], 1):
        put("MonitorVesaScrew_%d" % k, "Винт M4×30 (VESA) №%d: сзади сквозь перекладину в резьбу монитора; если гнёзда VESA в "
            "углублении корпуса — проставки и винт длиннее (вкручивать ≥ 8 мм)" % k,
            Part.makeCylinder(2.0, 30.0, V(x_, yf + 20.0, z_), V(0, -1, 0)).fuse(
                Part.makeCylinder(3.5, 3.0, V(x_, yf + 20.0, z_), V(0, 1, 0))), STEEL)

    # ═══════ сложено: вторая стойка у кухни (задняя) + защёлка ═══════
    # 2026-11-26 (Dimitri): вместо консольной задней рейки — вторая стойка, прикрученная к кузову, как Bed post body bolt
    # passenger rear (новая резьба/гайка изнутри горизонтальной балки кузова). Из V-Slot 2020 (strut больше не покупаем);
    # лицевая грань — в плоскости тыльной грани сложенной рамы: дальняя стойка рамы ложится на неё по всей высоте
    # (резиновая лента 1–2 мм), защёлка №1 притягивает их снизу. Потом станет частью каркаса кухни (кухня — из 2020).
    zb_ = ft + BED["body_bolt_h"]
    y_body = y_out + ANCHORS["bed_posts"]["wall_gap"]["pY"] / 2.0         # ребро кузова — как у болтов стоек кровати
    rp = vslot_2020(xv0, ys - 20.0, ft, z1)
    rp_drill = Part.makeCylinder(4.25, 30.0, V(xv0 + 10.0, ys - 25.0, zb_), V(0, 1, 0))
    put("GalleyPost_Rear", "Вторая стойка у кухни (задняя): V-Slot 2020 L=%.0f, от пола до верха рамы монитора, X %.0f..%.0f; "
        "на неё ложится сложенная рама (резиновая лента), защёлка №1; позже — часть каркаса кухни из 2020" % (z1 - ft, xv0, xv0 + 20.0),
        rp.cut(rp_drill), PROF)
    put("GalleyPostBolt_Rear", "Крепление второй стойки к кузову: болт M8 сквозь стойку (сверлить ⌀8.5 поперёк профиля) + "
        "дистанционная втулка до балки кузова; новая резьба M8 или гайка изнутри горизонтальной балки — как Bed post body bolt "
        "passenger rear; Z=%.0f над полом (~30″)" % BED["body_bolt_h"],
        Part.makeCylinder(4.0, y_body - (ys - 25.0), V(xv0 + 10.0, ys - 25.0, zb_), V(0, 1, 0)).fuse(
            Part.makeCylinder(6.5, 5.0, V(xv0 + 10.0, ys - 25.0, zb_), V(0, 1, 0))).fuse(
            Part.makeCylinder(7.0, y_body - ys, V(xv0 + 10.0, ys, zb_), V(0, 1, 0))), COL_BOLT)
    for i, sx in enumerate((-1, 1), 1):
        put("GalleyPostFoot_Rear_%d" % i, "Уголок 2020 внизу второй стойки №%d — шурупами в фанеру пола" % i,
            _lbr(xv0 + (0.0 if sx < 0 else 20.0), ft, sx, 1, ys - 20.0), PROF)
    put("MonitorLatchFolded", "Защёлка-лягушка (draw latch) №1 — на торце дальней стойки рамы (снизу, под монитором): "
        "притягивает сложенную раму ко второй стойке; закрывать перед поездкой",
        Part.makeBox(8.0, 22.0, 16.0, V(xv0 - 8.0, yf, z0 + 2.0)), STEEL)
    put("MonitorLatchFolded_Keeper", "Ответная скоба защёлки №1 — на боку второй стойки (винт M5 + Т-гайка)",
        Part.makeBox(6.0, 14.0, 12.0, V(xv0 - 6.0, ys - 17.0, z0 + 4.0)), STEEL)
    rp_env = Part.makeBox(22.0, 22.0 + 30.0, z1 - ft, V(xv0 - 1.0, ys - 21.0, ft))
    for kn in ("Kitchen_Carcass", "Kitchen_WallPanel"):                    # каркас кухни будет из 2020 — стойка войдёт в него
        ko_ = doc.getObject(kn)
        if ko_ is not None and ko_.Shape.common(rp_env).Volume > 1e-3:
            ko_.Shape = ko_.Shape.cut(rp_env)

    # ═══════ открыто: упор + магнит (2026-11-26, Dimitri: вместо защёлки №2 и резинового упора — магниты) ═══════
    # Магнит-чашка ⌀20×6 с потайным отверстием — на боку упора (винт M4 потай + Т-гайка M4). Ответная сталь — стальная
    # Т-гайка/пластинка в лицевом пазу нижней перекладины (заподлицо с гранью). Ось петли — 4 мм перед гранями, магнит 6 мм:
    # он и есть упор — рама останавливается чуть раньше 90° (угол считается ниже, по касанию).
    sl = M["stop_len"]
    md, mt = M["magnet"]
    put("MonitorStop", "Упор открытого положения: V-Slot 2020 L=%.0f поперёк, от лицевой грани переднего косяка в салон "
        "(на уровне нижней перекладины, ниже монитора); на его боку — магнит" % sl, vslot_y(ax, yf - sl, yf, z0), PROF)
    put("MonitorStopBracket", "Уголок 2020: упор ↔ передний косяк (сверху упора)",
        Part.makeBox(20.0, 20.0, 3.0, V(ax, yf - 20.0, z0 + 20.0)).fuse(Part.makeBox(20.0, 3.0, 20.0, V(ax, yf - 3.0, z0 + 20.0))), PROF)
    my_c = yf - sl + 20.0                                                  # центр магнита по Y (у дальнего конца упора)
    put("MonitorMagnet_Open", "Магнит-чашка ⌀%.0f×%.0f (неодим, потайное отверстие) на боку упора — держит открытую раму и сам "
        "служит упором; винт M4 потай + Т-гайка M4 в пазу упора" % (md, mt),
        Part.makeCylinder(md / 2.0, mt, V(ax, my_c, z0 + 10.0), V(-1, 0, 0)), STEEL)
    r_c = ay - my_c                                                        # радиус центра магнита от оси
    put("MonitorMagnetStrike_Open", "Ответная сталь магнита: стальная Т-гайка/пластинка в лицевом пазу нижней перекладины "
        "(заподлицо с гранью), в %.0f мм от оси петель" % r_c,
        Part.makeBox(20.0, 1.5, 6.0, V(ax - r_c - 10.0, yf, z0 + 7.0)), STEEL)

    # ═══════ декоративная панель кухни — вырез вокруг стойки и всего, что на ней (панель ЗА стойками) ═══════
    wp = doc.getObject("Kitchen_WallPanel")
    if wp is not None:
        env = Part.makeBox(sw + 4.0, 82.0, max(BED["post_len"], z1 - zp0) + 2.0, V(xp - sw / 2.0 - 2.0, ys - 42.0, zp0))
        wp.Shape = wp.Shape.cut(env)

    # ═══════ открытое положение (для проверок): поворот +90° вокруг оси петель ═══════
    def rot(sh, ang):
        c = sh.copy()
        c.rotate(V(ax, ay, 0), V(0, 0, 1), ang)
        return c

    # угол открытия — до касания перекладины магнитом (бисекция)
    arm_ = parts["MonitorFrame_ArmBottom"].fuse(parts["MonitorMagnetStrike_Open"])
    mag_ = parts["MonitorMagnet_Open"]
    lo, hi = 60.0, 95.0
    for _ in range(30):
        mid = (lo + hi) / 2.0
        if rot(arm_, mid).distToShape(mag_)[0] > 1e-3:
            lo = mid
        else:
            hi = mid
    open_deg = lo

    def opened(sh):
        return rot(sh, open_deg)

    def dist(a, b):
        try:
            return a.distToShape(b)[0]
        except Exception:
            return 999.0

    obj = lambda n: doc.getObject(n).Shape if doc.getObject(n) is not None else None
    frame_n = [n for n in MOVING if n not in ("Monitor_24",)]
    fixed_n = ["MonitorJamb_Rear", "MonitorJamb_Front", "MonitorStop", "MonitorStopBracket",
               "GalleyPost_Rear", "GalleyPostBolt_Rear", "MonitorLatchFolded_Keeper",
               "MonitorHinge_1", "MonitorHinge_2", "MonitorJambBolt_1", "MonitorJambBolt_2"]
    kitchen = {n: obj(n) for n in ("Kitchen_WallPanel", "Kitchen_Countertop", "Kitchen_UpperCabinet", "Kitchen_Faucet",
                                   "Kitchen_Kettle", "Kitchen_Outlet", "Kitchen_Flap") if obj(n) is not None}
    checks = []
    for pos, f in (("сложено", lambda s: s), ("открыто", opened)):
        movs = {n: f(parts[n]) for n in MOVING}
        for kn, ks in kitchen.items():
            v_, n_ = min((dist(m_, ks), n) for n, m_ in movs.items())
            checks.append(("%s: рама/монитор ↔ %s (ближе всего %s)" % (pos, kn, n_), v_))
        if pos == "открыто":
            v_, n_ = min((dist(movs[n], parts[k]), "%s ↔ %s" % (n, k)) for n in MOVING for k in fixed_n
                         if not (n.startswith("MonitorHingeLeaf") and k.startswith("MonitorHinge_")))
            checks.append(("открыто: подвижное ↔ неподвижное (%s)" % n_, v_))
            checks.append(("открыто: нижняя перекладина ↔ магнит (касание — так задумано, 0)",
                           dist(movs["MonitorFrame_ArmBottom"], parts["MonitorMagnet_Open"])))
    # радиус поворота: самая дальняя точка монитора от оси; кран — ближайшая точка
    r_mon = max(math.hypot(v.X - ax, v.Y - ay) for v in mon.Vertexes)
    fa = obj("Kitchen_Faucet")
    r_faucet = min(math.hypot(v.X - ax, v.Y - ay) for v in fa.Vertexes) if fa is not None else None
    if fa is not None:                                                     # точнее — по поверхности, на высоте монитора
        r_faucet = min(r_faucet, min(math.hypot(p.x - ax, p.y - ay) for e in fa.Edges for p in e.discretize(24)))
    mo_open = opened(mon).BoundBox
    ct = obj("Kitchen_Countertop")
    S.monitor_summary = dict(
        post_x=xp, post_y=(ys, y_out), axis=(ax, ay), z_frame=(z0 - ft, z1 - ft), frame_len=xh0 + 20.0 - xv0,
        mon=(MO["W"], MO["H"], MO["T"]), mon_z=(mz0 - ft, mz0 + MO["H"] - ft),
        mon_folded=(mon.BoundBox.XMin, mon.BoundBox.XMax, mon.BoundBox.YMin, mon.BoundBox.YMax),
        mon_open=(mo_open.XMin, mo_open.XMax, mo_open.YMin, mo_open.YMax),
        aisle=(min(opened(parts[n]).BoundBox.YMin for n in MOVING) - ct.BoundBox.YMin) if ct is not None else None,
        r_mon=r_mon, r_faucet=r_faucet, open_deg=open_deg, bolt_z=[b - ft for b in bolt_z], hinge_z=list(M["hinge_z"]),
        cabinet_gap=(obj("Kitchen_UpperCabinet").BoundBox.ZMin - (mz0 + MO["H"])) if obj("Kitchen_UpperCabinet") else None,
        counter_gap=(z0 - ct.BoundBox.ZMax) if ct is not None else None, checks=checks,
        cut=[("V-Slot 2020: косяки 2 × %.0f, стойка у петель %.0f, дальняя стойка %.0f, перекладины 3 × %.0f, вторая стойка %.0f, "
              "упор %.0f" % (z1 - z0, z1 - z0, zr[1] + 10.0 - z0, la, z1 - ft, sl),
              3 * (z1 - z0) + (zr[1] + 10.0 - z0) + 3 * la + (z1 - ft) + sl)])
    S.put(locals(), "monitor_summary")


def report(S):
    k = S.monitor_summary
    if not k:
        return
    print("=" * 70)
    print("[Поворотная рама монитора 24″ на стойке у кухни — 2026-11-26]")
    print("  Стойка у кухни: X центр %.1f (по рулетке), спинка Y %.1f; ось петель X %.1f, Y %.1f" % (
        k["post_x"], k["post_y"][0], k["axis"][0], k["axis"][1]))
    print("  Рама 2020: %.0f × %.0f мм, Z %.0f..%.0f над полом (столешница → %.0f мм, низ монитора → шкафчик %.0f мм)" % (
        k["frame_len"], k["z_frame"][1] - k["z_frame"][0], k["z_frame"][0], k["z_frame"][1], k["counter_gap"] or 0, k["cabinet_gap"] or 0))
    print("  Монитор %.0f × %.0f × %.0f: Z %.0f..%.0f; сложен X %.0f..%.0f, Y %.0f..%.0f; открыт X %.0f..%.0f, Y %.0f..%.0f" % (
        k["mon"][0], k["mon"][1], k["mon"][2], k["mon_z"][0], k["mon_z"][1], *k["mon_folded"], *k["mon_open"]))
    print("  Угол открытия (до касания магнита): %.2f° — revolutions в animation/sequences/monitor.py = %.5f" % (
        k["open_deg"], k["open_deg"] / 360.0))
    print("  Открытая рама: монитор не доходит до края столешницы (в проход не выступает) на %.0f мм" % (k["aisle"] or 0))
    print("  Радиус поворота монитора %.0f мм; кран мойки — в %.0f мм от оси (запас %.0f)" % (
        k["r_mon"], k["r_faucet"] or 0, (k["r_faucet"] or 0) - k["r_mon"]))
    print("  Болты косяков M8: Z %s; петли: Z %s" % (", ".join("%.0f" % z for z in k["bolt_z"]), ", ".join("%.0f" % z for z in k["hinge_z"])))
    for t, L in k["cut"]:
        print("  Раскрой: %s — всего %.0f мм (палки 2440: %d)" % (t, L, -(-L // 2420)))
    bad = [(n, v) for n, v in k["checks"] if v < 0.5 and "так задумано" not in n]
    print("  Зазоры (мм): " + "; ".join("%s %.1f" % (n, v) for n, v in k["checks"]))
    print("  ⚠ пересечения: " + ("; ".join("%s %.1f" % (n, v) for n, v in bad) if bad else "нет"))
    print("=" * 70)
