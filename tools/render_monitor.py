# -*- coding: utf-8 -*-
"""Виды рамы монитора (сложена / открыта) из готового van_v1_rect_pan.FCStd → docs/renders/monitor_*.png.

    xvfb-run -a -s "-screen 0 1600x1000x24" freecad tools/render_monitor.py
Открытое положение — поворот подвижных деталей (vanmodel.monitor_mount.MOVING) на +90° вокруг оси петель (из анимации
animation/sequences/monitor.py). Файл модели не сохраняется.
"""
import ast
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

REPO = os.environ.get("VAN_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(globals().get("__file__", "tools/x"))))
OUT = os.path.join(REPO, "docs", "renders")
rc = 0
try:
    doc = App.openDocument(os.path.join(REPO, "van_v1_rect_pan.FCStd"))
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    view = Gui.ActiveDocument.ActiveView
    seq = ast.literal_eval(open(os.path.join(REPO, "animation", "sequences", "monitor.py"), encoding="utf-8").read()
                           .split("STEPS = ", 1)[1].split("\n# Объекты", 1)[0])
    parts = seq[0]["parts"]
    cx, cy, _ = parts[0]["rot_center"]
    # скрыть скан/обшивку, всё пассажирское (Y < −200) и потолочное — чтобы смотреть на водительский борт из салона
    for o in doc.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None or o.isDerivedFrom("App::DocumentObjectGroup"):
            continue
        hide = o.isDerivedFrom("Mesh::Feature")
        if not hide and hasattr(o, "Shape") and not o.Shape.isNull():
            b = o.Shape.BoundBox
            hide = b.YMax < -200 or b.ZMin > 1880 or (b.YMax - b.YMin) > 1500
        if hide:
            vo.Visibility = False
    near = [o for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and o.ViewObject and o.ViewObject.Visibility
            and o.Name.startswith(("Monitor", "GalleyPost", "Kitchen_Countertop", "Kitchen_UpperCabinet", "Kitchen_WallPanel"))]
    os.makedirs(OUT, exist_ok=True)

    # в кадре — только кухня, рама и стойка (всё вне X 2150..3300 и Y < 150 скрыто)
    for o in doc.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None or not vo.Visibility or not hasattr(o, "Shape") or o.Shape.isNull():
            continue
        b = o.Shape.BoundBox
        if b.XMin < 2240 or b.XMin > 3300 or b.YMax < 150 or b.ZMin > 1880:
            vo.Visibility = False

    def shoot(tag):
        for name, vd in (("front", (0, 1, 0)), ("iso", (-0.6, 1.0, -0.3))):
            view.setViewDirection(vd)
            view.fitAll()
            Gui.updateGui()
            f = os.path.join(OUT, "monitor_%s_%s.png" % (tag, name))
            view.saveImage(f, 1600, 1100, "White")

    shoot("folded")
    rot = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), seq[0]["revolutions"] * 360.0), App.Vector(cx, cy, 0))
    for p in parts:
        o = doc.getObject(p["name"])
        o.Placement = rot.multiply(o.Placement)
    doc.recompute()
    shoot("open")
except Exception:
    traceback.print_exc()
    rc = 1
os._exit(rc)
