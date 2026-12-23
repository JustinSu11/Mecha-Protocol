"""Military blade, "Bayonet": a sword bayonet that rides on a recoil slide. A thermite cell behind the guard keeps its edge hot

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Military"
PAINTS = {
    "Primary": "#596d2c",
    "Secondary": "#3c434b",
    "Accent": "#e4611b",
    "Hardware": "#16181a",
    "Detail": "#cfd4d8",
    "Copper": "#d27c3c",
    "Red": "#b8261c",
    "Gold": "#e0ae3c",
    "Ivory": "#e8e2cc",
}
MESHES = {
    "Secondary.HaloA": [("slide", ("Copper", "Detail", "Gold", "Hardware", "Ivory", "Secondary"))],
    "Primary.HaloA": [("clamps", ("Accent", "Primary"))],
    "Glow.HaloA": [("line", ("Glow",)), ("hot", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Detail", "Accent", "Copper", "Red", "Ivory"))],
    "Primary": [("*", ("Gold", "Hardware", "Secondary", "Primary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.085, 22.006, 6.148)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.2, 0.105, 0.1), (0.42, 0.13, 0.105), (0.72, 0.22, 0.11), (1, 0.45, 0.15), (1, 0.75, 0.5)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # Molten thermite in the cell: white seams between a dark crust. The heat in the groove runs in bright stretches.
    wob = np.sin(y * 1.7 + np.sin(z * 2.3) * 1.5) + np.sin(z * 2.9 + np.sin(x * 2.1 + y) * 1.6) + np.sin(x * 3.1 - y * 1.1)
    crust = np.clip(1 - abs(wob) * 1.25, 0, 1) * 0.75 + np.interp(wob, [-3, 0, 3], [0.15, 0.3, 0.55])
    run = 0.66 + 0.2 * np.sin(y * 0.85) + 0.16 * np.sin(y * 2.2 + 1.0)
    base = pick_(np.clip(np.where((y < -10.0)[:], crust, run), 0, 1))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    b = Remake("MilitaryBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def yz(y, z, x=0):
        return Vector((x, y, z))

    def plate(q, ch, pts, x0, x1, c=0.1):
        q.slab(ch, frame((x0, 0, 0), Y, Z), pts, x1 - x0, c, both=True)

    def sides(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def on(s, x, y, z):
        return frame((s * x, y, z), Y, Z) if s > 0 else frame((-x, y, z), (0, -1, 0), Z)

    def bolts(q, x, pts, r=0.2, ch="Detail"):
        for s in (1, -1):
            for y, z in pts:
                q.bolt(on(s, x, y, z), 0, 0, 0, r, ch)

    def edge(q, outer, inner, t, ch="Detail"):
        """A ground edge: thick at the inner line, a thin bright line at the outer."""
        q.loft(ch, F, [[(-t, i[0], i[1]), (-0.05, o[0], o[1]), (0.05, o[0], o[1]), (t, i[0], i[1])] for o, i in zip(outer, inner)])

    def rod(q, ch, a, b_, r, n=20):
        spun(q, ch, a, b_, [(0, r * 0.85), (0.02, r), (0.98, r), (1, r * 0.85)], n)

    def collar(q, ch, at, d, r, h, n=20):
        at, d = Vector(at), Vector(d)
        spun(q, ch, at - d * h / 2, at + d * h / 2, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], n)

    # ---- the mount and the frame of the slide
    lug(p, (0, -21.55, 0), (0, -19.7, 0), 1.95)

    def endplate(y0, y1, half, ch="Primary"):
        p.slab(
            ch,
            frame((0, y1, 0), X, Z),
            [(-1.5, -half), (1.5, -half), (1.9, -half + 0.7), (1.9, half - 0.7), (1.5, half), (-1.5, half), (-1.9, half - 0.7), (-1.9, -half + 0.7)],
            y1 - y0,
            0.18,
            both=True,
        )

    endplate(-19.6, -18.5, 5.3)
    endplate(-9.4, -8.5, 5.0)
    for y, s in ((-19.6, -1), (-8.5, 1)):
        for x in (-1.35, 1.35):
            for z in (-4.2, -2.4, 2.4, 4.2):
                p.bolt(frame((x, y if s > 0 else -18.5, z), Z, X), 0, 0, 0, 0.2)
    for z in (1, -1):
        rod(p, "Detail", yz(-19.2, z * 4.05), yz(-7.6, z * 4.05), 0.46)  # guide rod
        coil(p, "Gold" if z > 0 else "Gold", yz(-18.4, z * 4.05), yz(-9.6, z * 4.05), 0.82, 11, 0.17, 7, 18)  # recoil spring
        for y in (-18.3, -9.6):
            collar(p, "Hardware", yz(y, z * 4.05), Y, 1.08, 0.5)
        collar(p, "Accent", yz(-7.75, z * 4.05), Y, 0.66, 0.45)
        spun(p, "Detail", yz(-7.6, z * 4.05), yz(-7.15, z * 4.05), [(0, 0.42), (0.6, 0.42), (1, 0.22)], 6)
    # the hood over the top spring: sloped, with slots and cooling ribs
    for s in (1, -1):
        x0, x1 = (0.55, 1.5) if s > 0 else (-1.5, -0.55)
        plate(p, "Primary", [(-18.6, 4.9), (-9.2, 4.9), (-9.8, 5.7), (-11.0, 5.95), (-14.6, 5.95), (-18.6, 5.05)], x0, x1, 0.14)
        for k in range(4):
            y = -15.6 + k * 1.45
            plate(p, "Hardware", [(y, 5.1), (y + 0.55, 5.1), (y + 1.0, 5.65), (y + 0.45, 5.65)], 1.45 * s - 0.08, 1.45 * s + 0.08, 0.02)
        bolts(p, 1.5, [(-17.9, 5.1), (-10.0, 5.3)], 0.18)
    # the rack of spare thermite charges under the frame: brass rounds lying crosswise, held by two straps
    for k in range(6):
        y = -17.3 + k * 1.38
        z = -5.32
        spun(p, "Gold", (-1.6, y, z), (1.6, y, z), [(0, 0.45), (0.05, 0.6), (0.09, 0.5), (0.13, 0.58), (0.87, 0.58), (0.91, 0.5), (0.95, 0.6), (1, 0.45)], 20)
        for s in (1, -1):
            spun(p, "Red", (s * 1.55, y, z), (s * 1.9, y, z), [(0, 0.42), (0.6, 0.42), (1, 0.24)], 14)
            spun(p, "Detail", (s * 1.85, y, z), (s * 2.0, y, z), [(0, 0.15), (1, 0.1)], 8)
    for x in (-0.85, 0.85):
        p.slab("Hardware", frame((x - 0.2, 0, 0), Y, Z), [(-18.6, -4.85), (-9.3, -4.85), (-9.3, -4.55), (-18.6, -4.55)], 0.4, 0.06)
        p.slab("Hardware", frame((x - 0.2, 0, 0), Y, Z), [(-18.6, -6.05), (-9.4, -6.05), (-9.4, -5.82), (-18.6, -5.82)], 0.4, 0.05)

    # ---- the thermite cell: the heart, a fat cartridge in a cage
    C0, C1 = -17.5, -10.6
    g = b.node("cell", (0, 0, 0), None, 0)
    spun(g, "Glow", yz(C0 + 0.9, 0), yz(C1 - 0.9, 0), [(0, 1.75), (1, 1.75)], 36)
    for y, d in ((C0, 1), (C1, -1)):
        spun(p, "Secondary", yz(y, 0), yz(y + d * 1.25, 0), [(0, 1.7), (0.12, 2.0), (0.5, 2.0), (0.6, 1.82), (0.8, 2.05), (1, 1.95), (1, 1.5)], 36)
        hoop(p, "Gold", min(y + d * 1.0, y + d * 1.35), max(y + d * 1.0, y + d * 1.35), 1.6, 2.05, 0.08, 36)
        for i in range(12):
            a = TAU * i / 12
            p.bolt(frame((math.cos(a) * 1.62, y + d * 1.3 - d * 0.05, math.sin(a) * 1.62), Z if d > 0 else X, X if d > 0 else Z), 0, 0, 0, 0.14)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e = Vector((math.cos(a), 0, math.sin(a)))
        pipe(p, "Hardware", [e * 2.0 + Vector((0, C0 + 1, 0)), e * 1.95 + Vector((0, C1 - 1, 0))], 0.19, 8, 1)
    for y in (-14.05,):
        tube(p, "Hardware", [(y - 0.2, 1.7), (y - 0.2, 2.1), (y + 0.2, 2.1), (y + 0.2, 1.7)], 36)
        hoop(p, "Accent", y - 0.06, y + 0.06, 2.0, 2.19, 0.03, 36)
    rod(p, "Detail", yz(-18.6, 0), yz(C0 + 0.1, 0), 0.9)
    rod(p, "Detail", yz(C1 - 0.1, 0), yz(-9.3, 0), 0.9)
    # breech lever and gauge on the cell, filler cap
    for s in (1, -1):
        pipe(p, "Detail", [(s * 1.3, -17.1, 1.2), (s * 1.62, -17.0, 2.3), (s * 1.62, -15.8, 3.0)], 0.15, 8, 4)
        spun(p, "Red", (s * 1.62, -15.9, 2.95), (s * 1.62, -15.1, 3.3), [(0, 0.2), (0.3, 0.34), (0.8, 0.34), (1, 0.18)], 12)
        gauge(p, on(s, 1.55, -9.0, -2.3), 0.62)
        stripes(p, on(s, 1.85, -19.05, 0), 0.9, 3.0, 3, "Gold", "Hardware")
    # copper heat pipes from the cell into the blade's groove
    for s in (1, -1):
        for z, zz in ((-1.5, -0.35), (1.5, 0.45)):
            braid_ = pipe(
                p, "Copper", [(s * 1.0, -10.9, z), (s * 1.6, -9.8, z * 1.15), (s * 1.75, -8.0, z * 0.9), (s * 1.35, -6.4, zz), (s * 0.8, -5.2, zz)], 0.24, 10, 6
            )
            fitting(p, (s * 1.0, -10.9, z), (s * 0.5, 1, z * 0.2), 0.2, "Gold")

    # ---- the slide: guard and blade move together
    q = b.node("slide", (0, 0, 0))
    # crossguard
    plate(q, "Hardware", [(-7.6, -4.9), (-6.5, -5.1), (-6.0, -3.0), (-5.6, 0), (-6.0, 2.6), (-6.3, 3.6), (-7.6, 3.6)], -1.45, 1.45, 0.22)
    sides(q, "Primary", [(-7.3, -4.4), (-6.7, -4.5), (-6.2, -2.8), (-5.95, 0), (-6.3, 2.4), (-6.5, 3.2), (-7.3, 3.2)], 1.35, 1.72, 0.08)
    bolts(q, 1.72, [(-6.8, -3.6), (-6.75, -1.4), (-6.75, 1.0), (-6.9, 2.6)], 0.24)
    # the muzzle ring on top
    tube(q, "Hardware", [(-7.7, 0.85), (-7.7, 1.38), (-7.5, 1.5), (-6.4, 1.5), (-6.2, 1.38), (-6.2, 0.85)], 36, Matrix.Translation((0, 0, 4.45)))
    tube(q, "Gold", [(-6.25, 0.86), (-6.25, 1.14), (-6.05, 1.14), (-6.05, 0.86)], 36, Matrix.Translation((0, 0, 4.45)))
    plate(q, "Hardware", [(-7.6, 2.9), (-6.3, 2.9), (-6.3, 3.4), (-7.6, 3.4)], -0.9, 0.9, 0.1)
    # the lower quillon curls forward
    pipe(q, "Hardware", [(0, -7.0, -4.6), (0, -6.4, -5.4), (0, -5.2, -5.65), (0, -4.0, -5.35)], lambda t: 0.62 - 0.2 * t, 12, 6)
    spun(q, "Gold", (0, -4.15, -5.4), (0, -3.5, -5.0), [(0, 0.45), (0.4, 0.52), (1, 0.2)], 14)
    # spine: a heavy dark back with a sawback, then the clip point
    plate(q, "Secondary", [(-6.0, 1.05), (13.0, 1.05), (21.3, 0.35), (22.0, 0.45), (15.4, 2.75), (12.6, 2.45), (-6.0, 2.45)], -0.72, 0.72, 0.16)
    for k in range(11):
        y = -3.6 + k * 0.95
        plate(q, "Detail", [(y, 2.35), (y + 0.9, 2.35), (y + 0.22, 3.45)], -0.34, 0.34, 0.05)
    plate(q, "Secondary", [(-5.4, 2.3), (-3.8, 2.3), (-4.3, 3.35), (-5.4, 3.35)], -0.6, 0.6, 0.1)
    edge(q, [(12.6, 2.55), (15.5, 3.05), (18.8, 1.95), (22.0, 0.42)], [(12.6, 2.2), (15.2, 2.1), (18.2, 1.25), (21.4, 0.38)], 0.5)  # ground false edge
    # lower blade body and the true edge
    low = [(-6.0, -0.85), (13.6, -0.85), (20.6, -0.05), (22.0, 0.42), (20.0, -0.9), (17.0, -2.05), (14.0, -2.35), (8.0, -2.0), (-6.0, -2.1)]
    plate(q, "Secondary", low, -0.66, 0.66, 0.16)
    inn = [(-5.7, -2.0), (-1.0, -1.95), (3.0, -1.9), (8.0, -1.9), (11.0, -2.05), (14.0, -2.25), (17.0, -1.95), (19.2, -1.2), (20.6, -0.45), (22.0, 0.42)]
    out = [(-5.0, -3.1), (-1.0, -3.3), (3.0, -3.1), (8.0, -2.95), (11.0, -3.25), (14.0, -3.55), (17.0, -3.05), (19.2, -2.05), (20.6, -1.05), (22.0, 0.42)]
    edge(q, out, inn, 0.6)
    # the groove: a thin dark web, the hot line in it, and bridges across
    plate(q, "Hardware", [(-6.0, -0.95), (14.6, -0.95), (21.0, 0.15), (13.0, 1.15), (-6.0, 1.15)], -0.22, 0.22, 0.04)
    h = b.node("line", (0, 0, 0), None, 0)
    sides(h, "Glow", [(-5.2, -0.22), (13.6, -0.22), (19.4, 0.24), (13.2, 0.48), (-5.2, 0.48)], 0.2, 0.34, 0.02)
    h2 = b.node("hot", (0, 0, 0), None, 0)
    sides(
        h2,
        "Glow",
        [
            (-4.6, -1.98),
            (3.0, -1.82),
            (8.0, -1.84),
            (11.0, -2.0),
            (14.0, -2.2),
            (17.0, -1.9),
            (19.2, -1.16),
            (20.6, -0.42),
            (19.2, -1.32),
            (17.0, -2.1),
            (14.0, -2.42),
            (11.0, -2.2),
            (8.0, -2.04),
            (3.0, -2.04),
            (-4.6, -2.18),
        ],
        0.6,
        0.7,
        0.02,
    )
    for y, w in ((-4.9, 1.5), (1.4, 1.25), (7.6, 1.25)):  # olive clamps that hold spine and edge together
        o = [(y, -2.0), (y + w, -2.0), (y + w + 0.55, -0.5), (y + w + 0.3, 2.2), (y - 0.1, 2.2), (y + 0.35, -0.3)]
        sides(q, "Primary", o, 0.55, 1.12, 0.1)
        sides(q, "Accent", [(y + 0.5, 0.75), (y + w + 0.2, 0.75), (y + w + 0.24, 1.1), (y + 0.55, 1.1)], 1.08, 1.22, 0.03)
        bolts(q, 1.12, [(y + 0.5, -1.45), (y + w - 0.1, -1.45), (y + 0.55, 1.65), (y + w - 0.15, 1.65)], 0.2)
        plate(q, "Primary", [(y - 0.1, 2.1), (y + w + 0.3, 2.1), (y + w + 0.1, 2.75), (y + 0.1, 2.75)], -1.0, 1.0, 0.1)
    # copper heat rail above the edge, held by saddles, and vent ports in the lower body
    for s in (1, -1):
        pipe(
            q,
            "Copper",
            [(s * 0.8, -3.6, -1.35), (s * 0.8, 3.0, -1.3), (s * 0.8, 9.0, -1.35), (s * 0.8, 13.6, -1.6), (s * 0.75, 17.0, -1.25), (s * 0.55, 19.4, -0.5)],
            0.2,
            10,
            6,
        )
        for y in (-2.4, -0.4, 4.2, 6.2, 10.2, 12.4, 14.6):
            zz = -1.35 if y < 13 else -1.6
            plate(
                q,
                "Hardware",
                [(y, zz - 0.4), (y + 0.45, zz - 0.4), (y + 0.45, zz + 0.4), (y, zz + 0.4)],
                s * 0.6 if s > 0 else -1.08,
                1.08 if s > 0 else -0.6,
                0.06,
            )
            q.bolt(on(s, 1.08, y + 0.22, zz), 0, 0, 0, 0.12)
        for k in range(6):  # slanted vent slots in the back plate near the point
            y = 9.6 + k * 1.05
            plate(q, "Hardware", [(y, 1.3), (y + 0.4, 1.3), (y + 0.85, 2.1), (y + 0.45, 2.1)], s * 0.68 if s > 0 else -0.8, 0.8 if s > 0 else -0.68, 0.02)
        label(q, on(s, 0.72, -1.9, 1.75), 2.0, 0.85, "Ivory", 3, 4)
        for k in range(5):
            q.rivet(on(s, 0.72, 0.4 + k * 0.2, 1.75), 0, 0, 0, 0.06)
        for y in (4.0, 4.8, 5.6):
            q.bolt(on(s, 0.72, y, 1.75), 0, 0, 0, 0.18)
        for y in (10.6, 12.2, 13.8, 15.4, 17.0):
            q.rivet(on(s, 0.68, y, -0.55 - 0.0 * y), 0, 0, 0, 0.14, 0.08)
    for y in (-2.0, 0.0, 4.5, 6.2, 10.8, 13.0):
        plate(q, "Gold", [(y, -0.95), (y + 0.4, -0.95), (y + 0.75, 1.15), (y + 0.35, 1.15)], -0.5, 0.5, 0.06)
    b.spots["edge"] = [list(o) for o in out]
    # keep inside the block's width
    for _n, _p, _at, _t in b.nodes:
        _at.x *= 0.9500
        for _bm in _p.mesh.values():
            for _v in _bm.verts:
                _v.co.x *= 0.9500
    b.shine = dict(
        Primary=(0.25, 0.5),
        Secondary=(0.7, 0.38),
        Accent=(0.3, 0.4),
        Detail=(0.95, 0.2),
        Copper=(0.95, 0.25),
        Gold=(0.85, 0.3),
        Red=(0.2, 0.4),
        Ivory=(0.1, 0.5),
    )

    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The olive clamps of the slide get a mesh of their own, so that their paint stays apart from the blade's.
    slide = next(q for n, q, _, _ in b.nodes if n == "slide")
    clamps = b.node("clamps", (0, 0, 0))
    for color in ("Primary", "Accent"):
        clamps.mesh[color], slide.mesh[color] = slide.mesh[color], clamps.mesh[color]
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
