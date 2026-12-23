"""Street cannon: one polished barrel in a striped cobalt shroud, two coil-over recoil dampers, a hopped-up receiver with headers and side pipes

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from kit.tier_street import V, anline, coilover, drilled, header, look3, pipetip, skin, twin, vband

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {
    "Primary": "#1f4fc4",
    "Secondary": "#eceef0",
    "Accent": "#c2c8d0",
    "Hardware": "#141519",
    "Detail": "#c2c8d0",
    "Copper": "#a8743e",
    "Red": "#c32a22",
    "Foam": "#5a3fa8",
    "Ivory": "#eceef0",
}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Ivory",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Copper",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    F = FLAT
    b = Remake("StreetCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    # the game has five paint meshes: stripes share the springs' white, chrome and steel are one, the red and violet fittings are bronze
    import bmesh

    MERGE = (("Secondary", "Ivory"), ("Accent", "Detail"), ("Foam", "Copper"), ("Red", "Copper"))
    for src, dst in MERGE:
        p.mesh[src] = p.mesh[dst]

    def prism(ch, outline, y0, y1, c=0.0):
        p.loft(ch, F, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]], True)

    def octo(w, h, c):
        return [(-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c)]

    def vent(q, f, w, h, n):
        q.slab("Primary", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.24, 0.07)
        step = (h - 0.7) / n
        x = w / 2 - 0.6
        for i in range(n):
            y = -h / 2 + 0.35 + step * (i + 0.5)
            q.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.12, 0.2)), box(-x, -step * 0.3, x, step * 0.25, step * 0.2), 0.09, 0.02)
            q.slab(
                "Primary",
                f @ Matrix.Translation((0, y + step * 0.14, 0.2)) @ Matrix.Rotation(math.radians(24), 4, "X"),
                box(-x - 0.1, -step * 0.28, x + 0.1, step * 0.24, step * 0.2),
                0.14,
                0,
            )
        nn = (f.to_3x3() @ V(0, 0, 1)).normalized()
        for i in (-1, 1):
            for j in (-1, 1):
                dot(q, f @ V(i * (w / 2 - 0.34), j * (h / 2 - 0.34), 0.24), nn)

    def dot(q, at, out, r=0.17):
        at, n_ = Vector(at), Vector(out).normalized()
        spun(q, "Detail", at - n_ * 0.08, at + n_ * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 8)
        spun(q, "Hardware", at + n_ * 0.05, at + n_ * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)

    # ---- the one barrel: chrome, thick, stepped
    spun(p, "Accent", (0, -3.0, 0), (0, 15.0, 0), [(0, 1.75), (0.3, 1.75), (0.31, 1.55), (1, 1.45)], 36)
    # breech collar where the barrel leaves the receiver
    spun(p, "Hardware", (0, -3.2, 0), (0, -0.6, 0), [(0, 3.0), (0.6, 3.0), (0.75, 2.45), (1, 2.2)], 32)
    vband(p, (0, -0.9, 0), (0, 1, 0), 2.45, 0.8)
    # cobalt heat shroud: two curved covers above and below, one on each flank, dark gaps between them
    SH = [(0.4, 2.05), (1.2, 2.45), (7.6, 2.45), (8.6, 2.05)]
    for mid, half in ((90, 40), (270, 40), (0, 30), (180, 30)):
        skin(p, "Primary", SH, mid - half, mid + half, 0.3, 0, seg=8)
        for d in (-half + 6, half - 6):
            a = math.radians(mid + d)
            n = V(math.cos(a), 0, math.sin(a))
            for y in (1.6, 7.3):
                dot(p, n * 2.75 + V(0, y, 0), n, 0.18)
    for mid in (90, 270):
        twin(p, SH, mid, 0.3, y0=0.45, y1=8.55, w=13)
    for s in (0, 180):
        for k in range(3):
            y = 2.8 + k * 1.6
            skin(p, "Hardware", SH, s - 20, s + 20, 0.06, 0.3, y0=y, y1=y + 0.55, seg=5)
            skin(p, "Accent", SH, s - 22, s + 22, 0.08, 0.36, y0=y + 0.55, y1=y + 0.72, seg=5)
    hoop(p, "Detail", 0.1, 0.6, 1.5, 2.3, 0.1, 36)
    vband(p, (0, 8.9, 0), (0, 1, 0), 2.0, 0.9)
    # front half: a striped cobalt sleeve and a finned cooler
    SL = [(9.4, 1.85), (9.8, 2.05), (12.6, 2.05), (13.0, 1.85)]
    spun(p, "Primary", (0, 9.4, 0), (0, 13.0, 0), [(0, 1.85), (0.12, 2.05), (0.88, 2.05), (1, 1.85)], 36)
    for mid in (90, 270, 0, 180):
        twin(p, SL, mid, 0, y0=9.8, y1=12.6, w=15)
    vband(p, (0, 13.4, 0), (0, 1, 0), 1.55, 0.8)
    # ---- muzzle brake: cobalt ring with stripe, open side ports, heat tint at the mouth
    spun(p, "Hardware", (0, 14.2, 0), (0, 17.5, 0), [(0, 1.7), (1, 1.7)], 32)
    for y0, y1, ch, r in (
        (14.0, 14.7, "Accent", 2.45),
        (15.35, 16.0, "Primary", 2.75),
        (16.65, 17.05, "Copper", 2.6),
        (17.05, 17.35, "Foam", 2.6),
        (17.35, 17.95, "Accent", 2.6),
    ):
        hoop(p, ch, y0, y1, 1.2, r, 0.16, 36)
    hoop(p, "Secondary", 15.57, 15.8, 2.6, 2.83, 0.05, 36)
    for a in (90, 270, 30, 150, 210, 330):
        t = math.radians(a)
        n = V(math.cos(t), 0, math.sin(t))
        pipe(p, "Accent", [n * 2.1 + V(0, 14.4, 0), n * 2.3 + V(0, 17.5, 0)], 0.3, 14, 1)
        dot(p, n * 2.75 + V(0, 15.68, 0), n, 0.2)
    # ---- two recoil dampers above and below, coil-over style, with yokes on the barrel
    for s in (1, -1):
        coilover(p, (0, -2.6, s * 4.6), (0, 8.4, s * 3.7), 0.85)
        p.slab("Hardware", frame((-0.55, 8.0, 0), Y, Z), [(0, s * 1.6), (0.9, s * 1.6), (1.0, s * 4.0), (-0.1, s * 4.0)][::s], 1.1, 0.14)
        p.slab("Primary", frame((-1.0, -3.4, 0), Y, Z), [(0, s * 2.4), (1.9, s * 2.4), (1.6, s * 5.3), (0.1, s * 5.3)][::s], 2.0, 0.2)
        for x in (-1.0, 1.0):
            dot(p, (x, -2.5, s * 3.2), (x, 0, 0), 0.24)
            dot(p, (x * 0.55, 8.45, s * 2.4), (x, 0, 0), 0.18)
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        n = V(math.cos(a), 0, math.sin(a))
        dot(p, n * 2.7 + V(0, -0.55, 0), (0, 1, 0), 0.2)
        dot(p, n * 2.1 + V(0, 17.86, 0), (0, 1, 0), 0.17)
    # ---- receiver: dark engine block with end frames
    prism("Hardware", octo(3.0, 3.4, 1.1), -15.4, -3.0)
    for y0, y1 in ((-15.8, -14.8), (-10.0, -9.3), (-4.1, -3.2)):
        prism("Hardware", octo(3.35, 3.8, 1.25), y0, y1)
    for y in (-15.3, -9.65, -3.65):
        for s in (1, -1):
            for x in (-1.8, 1.8):
                dot(p, (x, y, s * 3.82), (0, 0, s), 0.22)
    # top and bottom: louvred cobalt covers with the twin stripe
    for s in (1, -1):
        for y in (-12.4, -6.7):
            f = frame((0, y, s * 3.45), Y, (-s, 0, 0))
            vent(p, f, 4.6, 4.4, 3)
            for x in (0.5, -0.5):
                p.slab("Secondary", frame((x, y, s * 3.98), Y, (-s, 0, 0)), box(-2.0, -0.26, 2.0, 0.26, 0.1), 0.16, 0.04)
    # chrome rails on the four corners
    for sx in (1, -1):
        for sz in (1, -1):
            pipe(p, "Accent", [(sx * 2.6, -16.2, sz * 3.2), (sx * 2.75, -3.6, sz * 3.25), (sx * 1.9, -1.4, sz * 2.3)], 0.32, 14, 2)
            for y in (-9.6,):
                spun(p, "Detail", (sx * 2.7, y - 0.3, sz * 3.23), (sx * 2.7, y + 0.3, sz * 3.23), [(0, 0.4), (0.2, 0.52), (0.8, 0.52), (1, 0.4)], 14)
    # +x side: four headers into a fat side pipe, a drilled cam cover above
    drilled(p, frame((3.05, -9.6, 1.35), Y, Z), box(-4.9, -1.5, 4.9, 1.5, 0.7), [(-3.2, 0), (-1.6, 0), (0, 0), (1.6, 0), (3.2, 0)], 0.42)
    for y in (-13.7, -5.5):
        for z in (0.45, 2.25):
            dot(p, (3.37, y, z), (1, 0, 0), 0.2)
    header(p, [((3.0, y, -0.3), (4.6, y - 0.3, -0.7), (4.75, y - 1.5, -2.2)) for y in (-3.9, -5.5, -7.1, -8.7)], [None] * 4, 0.42)
    spun(p, "Accent", (4.75, -4.6, -2.4), (4.75, -13.6, -2.4), [(0, 0.25), (0.05, 0.75), (0.18, 1.0), (1, 1.02)], 28)
    vband(p, (4.75, -13.2, -2.4), (0, -1, 0), 1.0)
    pipetip(p, (4.75, -13.6, -2.4), (0, -1, 0), 4.0, 1.0)
    for y in (-6.4, -11.4):
        p.slab("Hardware", frame((2.9, y - 0.35, -2.9), X, Z), box(0, 0, 1.6, 0.8, 0.16), 0.7, 0.08)
        spun(p, "Detail", (4.75, y - 0.3, -2.4), (4.75, y + 0.2, -2.4), ring(0.96, 1.16, 0.5, 0.1), 28)
    anline(p, [(3.1, -13.6, -0.2), (4.6, -13.0, 0.2), (4.4, -11.2, -0.6), (3.1, -10.6, -0.8)], 0.26)
    # -x side: the round black bearing on a cobalt flange, a louvred cover, a braided line
    spun(p, "Primary", (-3.0, -9.6, 0), (-4.0, -9.6, 0), [(0, 3.1), (0.7, 3.1), (1, 2.8)], 36)
    spun(p, "Hardware", (-3.9, -9.6, 0), (-6.0, -9.6, 0), [(0, 2.2), (0.2, 1.9), (0.55, 1.9), (0.65, 2.6), (0.95, 2.6), (1, 2.35)], 36)
    vband(p, (-4.6, -9.6, 0), (-1, 0, 0), 1.95, 0.7)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        dot(p, (-4.02, -9.6 + math.cos(a) * 2.6, math.sin(a) * 2.6), (-1, 0, 0), 0.2)
    vent(p, frame((-3.05, -5.0, 0), (0, -1, 0), Z), 2.8, 4.4, 3)
    vent(p, frame((-3.05, -13.8, 0), (0, -1, 0), Z), 2.4, 4.4, 3)
    anline(p, [(-3.2, -3.8, 2.4), (-4.8, -4.4, 3.2), (-4.6, -8.0, 3.8), (-3.0, -9.0, 3.2)], 0.26)
    # ---- the back: a drilled cobalt breech door in a chrome frame, stripe, hub, two small tips
    prism("Accent", octo(3.6, 4.1, 1.4), -16.3, -15.8)
    BP = [(-3.2, -2.3), (-1.8, -3.7), (1.8, -3.7), (3.2, -2.3), (3.2, 2.3), (1.8, 3.7), (-1.8, 3.7), (-3.2, 2.3)]
    drilled(p, frame((0, -16.25, 0), X, Z), BP, [(x, z) for x in (-2.2, 2.2) for z in (-1.2, 1.2)], 0.5, "Primary", 0.5)
    for x in (-0.5, 0.5):
        for s in (1, -1):
            p.slab("Secondary", frame((x, -16.72, s * 2.75), X, Z), box(-0.28, -0.8, 0.28, 0.8, 0.08), 0.14, 0.03)
    spun(p, "Hardware", (0, -16.7, 0), (0, -17.4, 0), [(0, 1.75), (1, 1.55)], 32)
    vband(p, (0, -17.0, 0), (0, -1, 0), 1.6, 0.7)
    spun(p, "Accent", (0, -17.3, 0), (0, -17.95, 0), [(0, 1.1), (0.6, 0.9), (1, 0.3)], 24)
    spun(p, "Red", (0, -17.6, 0), (0, -18.0, 0), [(0, 0.45), (1, 0.4)], 8)
    for s in (1, -1):
        coilover(p, (s * 2.4, -16.9, -3.4), (s * 2.4, -16.9, 3.4), 0.42)
        anline(p, [(s * 1.4, -16.8, s * 1.4), (s * 0.6, -17.3, s * 2.8), (-s * 1.2, -17.0, s * 3.1), (-s * 2.0, -16.4, s * 2.7)], 0.22)
    for x, z in ((-1.5, -3.2), (1.5, 3.2)):
        dot(p, (x, -16.75, z), (0, -1, 0), 0.2)
    chips(p, 6, 3, "Primary", 0.6)
    for src, dst in MERGE:
        p.mesh[src] = bmesh.new()
    look3(b)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
