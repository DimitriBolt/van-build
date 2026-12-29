# -*- coding: utf-8 -*-
"""Габариты и подписи деталей прямо из .FCStd — без FreeCAD (разбор BREP: вершины с учётом Locations).

    from fcstd_bbox import read;  parts = read("van_v1_rect_pan.FCStd", ("Bank", "BedPost_nY"))
    parts["BankRail_Wall"] → dict(bb=(x0, y0, z0, x1, y1, z1), label="Rack rail (wall side)")

    python3 -I tools/fcstd_bbox.py van_v1_rect_pan.FCStd Bank Drawer_Leg     # печать таблицей

По вершинам: у круглых тел (винты, трубы) габарит занижен; для брусков, профилей и плит — точный."""
import sys
import xml.etree.ElementTree as ET
import zipfile

ONE = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0]]
TYPES = ("Ve", "Ed", "Wi", "Fa", "Sh", "So", "CS", "Co")


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) + (a[i][3] if j == 3 else 0.0) for j in range(4)] for i in range(3)]


def _inv(m):                                             # только сдвиг и поворот
    r = [[m[j][i] for j in range(3)] for i in range(3)]
    return [r[i] + [-sum(r[i][k] * m[k][3] for k in range(3))] for i in range(3)]


def _pow(m, p):
    base, r = (m if p > 0 else _inv(m)), ONE
    for _ in range(abs(p)):
        r = _mul(r, base)
    return r


def bbox(text):
    ln, i = text.splitlines(), 0
    while not ln[i].startswith("Locations"):
        i += 1
    n, i, loc = int(ln[i].split()[1]), i + 1, {0: ONE}
    for k in range(1, n + 1):
        t = ln[i].strip()
        i += 1
        if t == "1":
            loc[k] = [[float(x) for x in ln[i + r].split()] for r in range(3)]
            i += 3
            continue
        tk = t.split()[1:]
        while not tk or tk[-1] != "0":
            tk += ln[i].split()
            i += 1
        q, m = [int(x) for x in tk[:-1]], ONE
        for j in range(0, len(q), 2):                    # составная Location записана в обратном порядке
            m = _mul(_pow(loc[q[j]], q[j + 1]), m)
        loc[k] = m
    while not ln[i].startswith("TShapes"):
        i += 1
    total, i, shapes = int(ln[i].split()[1]), i + 1, []
    while len(shapes) < total:
        t = ln[i].strip()
        i += 1
        if t not in TYPES:
            continue
        pt = None
        if t == "Ve":
            pt = [float(x) for x in ln[i + 1].split()[:3]]
            i += 2
        while not (len(ln[i].strip()) == 7 and set(ln[i].strip()) <= set("01")):
            i += 1
        i, tk = i + 1, []
        while not tk or tk[-1] != "*":
            tk += ln[i].split()
            i += 1
        shapes.append((pt, [(int(tk[j][1:]), int(tk[j + 1])) for j in range(0, len(tk) - 1, 2)]))
    root = [w for w in (l.split() for l in ln[i:]) if len(w) == 2 and w[0][0] in "+-"][-1]
    stack, seen, pts = [(int(root[0][1:]), loc[int(root[1])])], set(), []
    while stack:
        idx, m = stack.pop()
        key = (idx, str(m))
        if key in seen:
            continue
        seen.add(key)
        pt, subs = shapes[total - idx]
        if pt:
            pts.append([sum(m[r][c] * pt[c] for c in range(3)) + m[r][3] for r in range(3)])
        stack += [(s, _mul(m, loc[l])) for s, l in subs]
    return tuple(min(p[a] for p in pts) for a in range(3)) + tuple(max(p[a] for p in pts) for a in range(3))


def read(path, prefixes=()):
    z = zipfile.ZipFile(path)
    labels = {}
    for o in ET.fromstring(z.read("Document.xml")).find("ObjectData").findall("Object"):
        for p in o.find("Properties").findall("Property"):
            if p.get("name") == "Label":
                labels[o.get("name")] = p.find("String").get("value")
    out = {}
    for f in sorted(z.namelist()):
        name = f[:-len(".Shape.brp")]
        if f.endswith(".Shape.brp") and (not prefixes or name.startswith(tuple(prefixes))):
            out[name] = dict(bb=bbox(z.read(f).decode("latin-1")), label=labels.get(name, name))
    return out


if __name__ == "__main__":
    for nm, d in read(sys.argv[1], sys.argv[2:]).items():
        b = d["bb"]
        print("%-26s %-28s %s   %.0f × %.0f × %.0f" % (nm, d["label"], " ".join("%8.1f" % v for v in b),
                                                     b[3] - b[0], b[4] - b[1], b[5] - b[2]))
