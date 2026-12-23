"""Junk blade, "Sawmill": a chainsaw for whole trees with an open two-stroke engine. y forward, z up, x sideways. Mount at y = -22

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Junk"
PAINTS = {
    "Primary": "#c4271c",
    "Secondary": "#e9ddb8",
    "Accent": "#12877f",
    "Hardware": "#17191b",
    "Detail": "#c3c9cc",
    "Copper": "#d8783a",
    "Red": "#e03524",
    "Gold": "#f2b51d",
    "Ivory": "#efe9d6",
}
MESHES = {
    "Detail.HaloA": [("flyR", ("Detail", "Gold", "Hardware")), ("flyL", ("Detail", "Gold", "Hardware"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Secondary": [("*", ("Hardware", "Gold", "Secondary"))],
    "Accent": [("*", ("Accent", "Red", "Ivory"))],
    "Primary": [("*", ("Primary", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"nose": ((0.0, 18.345, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.144, 22.004, 6.41)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.2, 0.105, 0.1), (0.42, 0.13, 0.105), (0.72, 0.22, 0.11), (1, 0.45, 0.15), (1, 0.75, 0.5)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # Tongues of fire in the open cylinder, hottest at its floor, and a hot middle behind the grate of each port.
    tongue = np.sin(y * 2.6 + np.sin(z * 1.9) * 1.8) * 0.5 + np.sin(y * 4.3 - z * 2.4) * 0.25
    heat = np.interp(z, [0.9, 1.8, 3.2, 5.0], [1.0, 0.82, 0.52, 0.22]) + 0.3 * tongue
    out = np.hypot(y + 11.6, z - 3.05)
    port = np.interp(out, [0, 0.55, 1.25, 1.98], [1.0, 0.82, 0.55, 0.18]) + 0.14 * tongue
    # The plain model has points only at the rims, so it gets one even heat there.
    port = port if len(points) > 1 else np.full(1, 0.6)
    base = pick_(np.clip(np.where(abs(x) > 1.4, port, heat), 0, 1))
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
    b = Remake("JunkBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def ccw(pts):
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        return pts if a > 0 else pts[::-1]

    def plate(q, ch, pts, x0, x1, c=0.12):
        q.slab(ch, frame((x0, 0, 0), Y, Z), ccw(pts), x1 - x0, min(c, (x1 - x0) * 0.4), both=True)

    def pair(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def bolt(q, y, z, x, r=0.2, ch="Detail"):
        for s in (1, -1):
            q.bolt(face((s * x, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, r, ch)

    def rivet(q, y, z, x, r=0.13):
        for s in (1, -1):
            q.rivet(face((s * x, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, r)

    def disc(q, ch, y, z, x0, x1, prof, n=32):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def mdisc(q, ch, y, z, x0, x1, prof, n=32):
        disc(q, ch, y, z, x0, x1, prof, n)
        disc(q, ch, y, z, -x0, -x1, prof, n)

    def circ(y, z, r, n=20, a0=0.0):
        return [(y + math.cos(TAU * i / n + a0) * r, z + math.sin(TAU * i / n + a0) * r) for i in range(n)]

    # ---- the bearing on the mech, and the bulkhead plate that carries the engine
    spun(p, "Hardware", (0, -22, 0), (0, -20.9, 0), [(0, 1.6), (0.15, 2.05), (0.8, 2.05), (1, 1.7)], 32)
    spun(p, "Detail", (0, -21.0, 0), (0, -20.6, 0), [(0, 1.75), (0.6, 1.75), (1, 1.5)], 32)
    boltring(p, (0, -20.6, 0), (1, 0, 0), (0, 0, 1), 1.25, 8, 0.2)
    plate(p, "Hardware", [(-20.9, -4.6), (-19.9, -4.6), (-19.9, 3.6), (-20.9, 3.0)], -1.5, 1.5, 0.2)

    for z in (-3.6, -2.2, -0.8, 0.6, 2.0):
        plate(p, "Detail", [(-20.75, z), (-20.05, z), (-20.05, z + 0.45), (-20.75, z + 0.45)], -1.68, 1.68, 0.08)
    for z in (-2.9, -0.1, 2.6):
        bolt(p, -20.4, z, 1.5, 0.2, "Gold")
    # ---- crankcase: a red split casting with a dark seam and bolts
    plate(p, "Primary", [(-20.0, -4.3), (-10.6, -4.3), (-8.4, -3.2), (-8.4, 0.2), (-10.0, 0.9), (-19.0, 0.9), (-20.0, 0.0)], -1.3, 1.3, 0.35)
    plate(p, "Hardware", [(-19.9, -2.25), (-8.3, -2.25), (-8.3, -1.95), (-19.9, -1.95)], -1.36, 1.36, 0.05)
    for y in (-19.3, -13.2, -10.6, -9.0):
        bolt(p, y, -1.6 if y > -11 else -0.4, 1.32, 0.2)
    # skid rail and cooling ribs under the case
    plate(p, "Hardware", [(-19.6, -5.4), (-10.8, -5.4), (-10.0, -4.2), (-19.6, -4.2)], -1.1, 1.1, 0.2)
    for i in range(7):
        y = -18.6 + i * 1.15
        plate(p, "Detail", [(y, -5.15), (y + 0.45, -5.15), (y + 0.75, -4.35), (y + 0.3, -4.35)], -1.45, 1.45, 0.06)

    # ---- flywheel on both sides: a teal shroud ring, and behind its spokes the fan that turns
    FY_, FZ_ = -16.0, -2.1
    for s in (1, -1):
        tube_ax = Matrix.Translation((0, FY_, FZ_))
        disc(p, "Hardware", FY_, FZ_, s * 1.2, s * 1.38, [(0, 2.45), (1, 2.45)])
        spun(p, "Accent", (s * 1.3, FY_, FZ_), (s * 1.95, FY_, FZ_), [(0, 2.75), (0.7, 2.75), (1, 2.55), (1, 2.15), (0.6, 2.05), (0, 2.05), (0, 2.75)], 40)
        boltring(p, (s * 1.95, FY_, FZ_), (0, 1, 0) if s > 0 else (0, -1, 0), (0, 0, 1), 2.4, 8, 0.17)
        q = b.node("fly" + ("R" if s > 0 else "L"), (s * 1.45, FY_, FZ_), None, 0.02)
        spun(q, "Gold", (0, 0, 0), (s * 0.28, 0, 0), [(0, 0.75), (0.7, 0.72), (1, 0.45)], 20)
        spun(q, "Hardware", (s * 0.2, 0, 0), (s * 0.5, 0, 0), [(0, 0.3), (1, 0.25)], 6)
        for i in range(9):
            a = TAU * i / 9
            e, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            q.bent(
                "Detail",
                [e * 0.6 + Vector((s * 0.08, 0, 0)), e * 1.3 + t * 0.18 + Vector((s * 0.08, 0, 0)), e * 1.95 + t * 0.52 + Vector((s * 0.08, 0, 0))],
                [0.45, 0.6, 0.7],
                0.14,
                t,
                0.04,
            )
        for a in (0.4, 2.5, 4.6):
            e = Vector((0, math.cos(a), math.sin(a)))
            pipe(p, "Hardware", [Vector((s * 1.95, FY_, FZ_)) + e * 2.4, Vector((s * 2.0, FY_, FZ_)) + e * 0.45], 0.12, 6, 1)
        disc(p, "Accent", FY_, FZ_, s * 1.93, s * 2.1, [(0, 0.5), (1, 0.4)], 16)

    # ---- the open cylinder: thin cooling fins with fire between them, and it is the biggest thing on the saw
    core = b.node("core", (0, 0, 0), None, 0)
    plate(core, "Glow", [(-15.6, 0.9), (-8.4, 0.9), (-8.4, 5.0), (-15.6, 5.0)], -1.2, 1.2, 0.1)
    plate(p, "Hardware", [(-16.4, 0.55), (-7.8, 0.55), (-7.8, 1.0), (-16.4, 1.0)], -1.6, 1.6, 0.08)
    for i in range(6):
        z = 1.3 + i * 0.72
        w = 1.74 if i < 4 else 1.56
        d = 0.3 * (i > 3)
        p.slab(
            "Detail",
            frame((0, 0, z), X, Y),
            ccw(
                [
                    (-w, -16.4 + d),
                    (-w + 0.5, -16.8 + d),
                    (w - 0.5, -16.8 + d),
                    (w, -16.4 + d),
                    (w, -8.0 - d),
                    (w - 0.5, -7.6 - d),
                    (-w + 0.5, -7.6 - d),
                    (-w, -8.0 - d),
                ]
            ),
            0.24,
            0.07,
            both=True,
        )
    for y in (-16.0, -8.4):
        for x in (-1.5, 1.5):
            spun(p, "Hardware", (x, y, 0.8), (x, y, 5.7), [(0, 0.2), (1, 0.2)], 10)
            spun(p, "Gold", (x, y, 5.25), (x, y, 5.75), [(0, 0.32), (1, 0.26)], 6)
    # head cap with ribs, spark plug and its red lead
    plate(p, "Primary", [(-15.8, 5.15), (-8.6, 5.15), (-9.4, 5.75), (-15.0, 5.75)], -1.35, 1.35, 0.2)
    for k in range(5):
        y = -14.4 + k * 1.2
        plate(p, "Hardware", [(y, 5.7), (y + 0.4, 5.7), (y + 0.3, 5.98), (y + 0.1, 5.98)], -1.1, 1.1, 0.04)
    spun(p, "Ivory", (0, -15.2, 5.55), (0, -15.2, 6.2), [(0, 0.4), (0.3, 0.32), (0.45, 0.4), (0.6, 0.3), (0.75, 0.38), (1, 0.25)], 16)
    spun(p, "Detail", (0, -15.2, 5.5), (0, -15.2, 5.8), [(0, 0.52), (1, 0.52)], 6)
    braid(p, [(0, -15.2, 6.1), (0.6, -16.6, 5.9), (1.4, -17.6, 4.4), (1.75, -18.0, 2.4), (1.5, -18.6, 0.9)], 0.17, "Hardware", "Red")
    # the exhaust port on both sides: a heavy flange round a mouth of fire with a grate
    PY, PZ = -11.6, 3.05
    for s in (1, -1):
        spun(p, "Hardware", (s * 1.45, PY, PZ), (s * 1.9, PY, PZ), [(0, 2.6), (0.6, 2.6), (1, 2.36), (1, 1.98), (0.5, 1.86), (0, 1.86), (0, 2.6)], 40)
        spun(p, "Copper", (s * 1.86, PY, PZ), (s * 1.98, PY, PZ), [(0, 2.32), (1, 2.22), (1, 2.0), (0, 2.0), (0, 2.32)], 40)
        boltring(p, (s * 1.93, PY, PZ), (0, 1, 0) if s > 0 else (0, -1, 0), (0, 0, 1), 2.45, 10, 0.17, 0.3)
        g = b.node("port" + ("R" if s > 0 else "L"), (0, 0, 0), None, 0)
        spun(g, "Glow", (s * 1.6, PY, PZ), (s * 1.74, PY, PZ), [(0, 1.98), (1, 1.95)], 36)
        for dy in (-0.78, 0.78):
            pipe(p, "Hardware", [(s * 1.84, PY + dy, PZ - 1.85), (s * 1.9, PY + dy * 0.6, PZ), (s * 1.84, PY + dy, PZ + 1.85)], 0.13, 6, 6)
        pipe(p, "Hardware", [(s * 1.86, PY - 1.9, PZ - 0.55), (s * 1.88, PY, PZ - 0.7), (s * 1.86, PY + 1.9, PZ - 0.55)], 0.13, 6, 6)
    b.spots["port"] = [1.9, PY, PZ, 1.9]
    # exhaust stacks: copper pipes from the back of the cylinder up to two ragged mouths
    for s in (1, -1):
        path = [(s * 0.9, -15.4, 2.0), (s * 1.3, -17.0, 2.1), (s * 1.4, -18.3, 3.0), (s * 1.4, -19.0, 4.4), (s * 1.4, -19.9, 5.4)]
        pipe(p, "Copper", path, 0.52, 16, 6)
        spun(
            p,
            "Hardware",
            (s * 1.4, -19.5, 5.05),
            (s * 1.4, -20.5, 5.95),
            [(0, 0.55), (0.2, 0.68), (0.45, 0.6), (0.55, 0.72), (0.85, 0.74), (1, 0.62), (1, 0.42), (0.7, 0.36)],
            22,
        )
        for c, d in (((s * 1.3, -17.0, 2.15), (0, -1, 0.35)), ((s * 1.4, -18.85, 4.1), (0, -0.45, 1))):
            d = Vector(d).normalized()
            spun(p, "Gold", Vector(c) - d * 0.2, Vector(c) + d * 0.2, [(0, 0.64), (1, 0.64)], 16)
    b.spots["stack"] = [1.4, -20.4, 5.85]
    # ---- yellow fuel tank at the back with straps and a screw cap
    plate(p, "Gold", [(-20.6, 0.9), (-17.0, 0.9), (-16.7, 1.6), (-17.6, 3.1), (-20.0, 3.3), (-20.6, 2.8)], -0.85, 0.85, 0.3)
    for y in (-19.7, -18.1):
        plate(p, "Hardware", [(y, 0.75), (y + 0.42, 0.75), (y + 0.42, 3.35), (y, 3.35)], -0.93, 0.93, 0.08)
    spun(p, "Red", (0, -18.85, 3.1), (0, -18.85, 3.95), [(0, 0.35), (0.5, 0.35), (0.55, 0.6), (1, 0.55)], 8)
    for s in (1, -1):
        pipe(p, "Copper", [(s * 0.8, -17.2, 1.3), (s * 1.5, -15.4, 0.9), (s * 1.6, -12.6, 0.0), (s * 1.4, -11.0, -0.9)], 0.14, 8, 6)
        fitting(p, (s * 1.35, -11.0, -0.9), (0, 0.4, -0.6), 0.12, "Gold")
    # a drain cock and a bolted sump under the case
    plate(p, "Accent", [(-17.6, -5.9), (-13.4, -5.9), (-12.8, -5.3), (-18.2, -5.3)], -1.3, 1.3, 0.15)
    for y in (-17.0, -15.5, -14.0):
        bolt(p, y, -5.6, 1.3, 0.16)
    # ---- clutch cover and tensioner where the bar leaves the engine; felling spikes
    pair(p, "Accent", [(-12.4, -4.3), (-8.6, -4.3), (-6.4, -2.6), (-5.8, 0.4), (-7.2, 1.0), (-10.4, 0.4), (-12.4, -1.4)], 0.75, 1.72, 0.28)
    pair(p, "Secondary", [(-11.3, -3.5), (-8.9, -3.5), (-7.2, -2.2), (-6.9, 0.6), (-8.6, 0.5), (-11.3, -1.6)], 1.66, 1.86, 0.06)
    for y, z in ((-10.9, -3.2), (-8.4, -3.1), (-7.4, -1.7), (-7.5, 0.1)):
        bolt(p, y, z, 1.86, 0.18, "Hardware")
    for k in range(4):
        z = -3.0 + k * 0.72
        pair(p, "Hardware", [(-10.6 + k * 0.2, z), (-8.4 + k * 0.2, z), (-8.2 + k * 0.2, z + 0.3), (-10.4 + k * 0.2, z + 0.3)], 1.84, 1.95, 0.03)
    for s in (1, -1):
        x = s * 1.0
        plate(
            p, "Detail", [(-9.2, -3.6), (-7.6, -3.6), (-6.3, -4.4), (-6.9, -5.3), (-7.2, -4.6), (-9.2, -4.6)], min(x, x + s * 0.28), max(x, x + s * 0.28), 0.05
        )
        for z in (1.6, 2.6):
            plate(
                p,
                "Detail",
                [(-8.6, z - 0.1), (-7.9, z - 0.1), (-7.9, z + 0.3), (-6.6, z + 0.75), (-8.6, z + 0.75)],
                min(x, x + s * 0.25),
                max(x, x + s * 0.25),
                0.04,
            )
    plate(p, "Hardware", [(-9.2, 0.6), (-7.6, 0.6), (-7.6, 3.3), (-9.0, 3.3)], -0.72, 0.72, 0.15)

    # ---- the guide bar: two rails, a spine and ribs with openings between them; red bolted plates with cream trim
    def zt(y):
        return 3.0 - 0.5 * (y + 7.6) / 26.1

    def strip(q, ch, y0, y1, f0, f1, x0, x1, c=0.08):
        plate(q, ch, [(y0, f0(y0)), (y1, f0(y1)), (y1, f1(y1)), (y0, f1(y0))], x0, x1, c)

    strip(p, "Hardware", -8.0, 18.4, lambda y: zt(y) - 0.75, lambda y: zt(y) + 0.06, -0.42, 0.42)
    strip(p, "Hardware", -8.0, 18.4, lambda y: -zt(y) - 0.06, lambda y: -zt(y) + 0.75, -0.42, 0.42)
    strip(p, "Primary", -8.0, 18.4, lambda y: -0.55, lambda y: 0.55, -0.36, 0.36)
    plate(p, "Hardware", circ(18.5, 0, 2.5, 28), -0.3, 0.3, 0.06)
    plate(p, "Primary", circ(18.5, 0, 1.9, 28), -0.45, 0.45, 0.12)
    spun(p, "Detail", (-0.75, 18.5, 0), (0.75, 18.5, 0), [(0, 0.6), (0.15, 0.85), (0.85, 0.85), (1, 0.6)], 20)
    bolt(p, 18.5, 0, 0.75, 0.38, "Gold")
    for i in range(5):
        y, z = 18.5 + math.cos(TAU * i / 5) * 1.35, math.sin(TAU * i / 5) * 1.35
        mdisc(p, "Hardware", y, z, 0.4, 0.5, [(0, 0.3), (1, 0.26)], 14)
    for k in range(8):
        y = -5.6 + k * 3.0
        if y > 16.5:
            break
        plate(p, "Primary", [(y - 0.35, -zt(y) + 0.65), (y + 0.35, -zt(y) + 0.65), (y + 1.55, -0.45), (y + 0.85, -0.45)], -0.34, 0.34, 0.06)
        plate(p, "Primary", [(y - 0.35, zt(y) - 0.65), (y + 0.35, zt(y) - 0.65), (y + 1.55, 0.45), (y + 0.85, 0.45)], -0.34, 0.34, 0.06)
        rivet(p, y + 1.2, 0, 0.36, 0.18)
    for y0, y1 in ((-6.6, -1.2), (6.2, 11.0)):
        h = lambda y: zt(y) - 0.55
        pair(
            p,
            "Primary",
            [
                (y0, -h(y0) + 0.5),
                (y0 + 0.6, -h(y0)),
                (y1 - 1.6, -h(y1)),
                (y1, -0.4),
                (y1, h(y1) - 0.5),
                (y1 - 0.6, h(y1)),
                (y0 + 0.6, h(y0)),
                (y0, h(y0) - 0.5),
            ],
            0.4,
            0.62,
            0.09,
        )
        pair(p, "Secondary", [(y0 + 0.5, -0.75), (y1 - 1.0, -0.75), (y1 - 0.4, -0.15), (y1 - 0.4, 0.75), (y0 + 0.5, 0.75)], 0.6, 0.72, 0.04)
        pair(p, "Accent", [(y0 + 0.9, -0.2), (y1 - 1.3, -0.2), (y1 - 1.0, 0.2), (y0 + 0.9, 0.2)], 0.7, 0.8, 0.03)
        for y in (y0 + 0.55, y1 - 0.9):
            for z in (-h(y) + 0.5, h(y) - 0.5):
                bolt(p, y, z, 0.62, 0.22)
        for i in range(4):
            pair(
                p,
                "Hardware",
                [(y0 + 1.2 + i * 0.65, 1.1), (y0 + 1.5 + i * 0.65, 1.1), (y0 + 2.0 + i * 0.65, 1.75), (y0 + 1.7 + i * 0.65, 1.75)],
                0.6,
                0.68,
                0.02,
            )
    for s in (1, -1):
        pair(p, "Accent", [(12.2, -1.5), (14.6, -1.2), (15.2, 0.2), (14.4, 1.35), (12.6, 1.1), (11.8, -0.2)], 0.42, 0.64, 0.08)
    for s in (1, -1):
        bead(
            p,
            [
                (s * 0.66, 12.2, -1.5),
                (s * 0.66, 14.6, -1.2),
                (s * 0.66, 15.2, 0.2),
                (s * 0.66, 14.4, 1.35),
                (s * 0.66, 12.6, 1.1),
                (s * 0.66, 11.8, -0.2),
                (s * 0.66, 12.2, -1.5),
            ],
            0.1,
            "Detail",
            1,
        )
    bolt(p, 12.9, -0.4, 0.66, 0.24, "Gold")
    bolt(p, 14.3, 0.4, 0.66, 0.24, "Gold")
    # hazard block on the middle of the bar and an oil pump line that feeds the chain
    pair(p, "Gold", [(1.4, -1.6), (4.6, -1.6), (5.2, -0.9), (5.2, 1.6), (2.0, 1.6), (1.4, 0.9)], 0.38, 0.6, 0.08)
    for i in range(3):
        pair(p, "Hardware", [(2.0 + i * 1.0, -1.4), (2.5 + i * 1.0, -1.4), (3.3 + i * 1.0, 1.4), (2.8 + i * 1.0, 1.4)], 0.58, 0.66, 0.02)
    for s in (1, -1):
        pipe(
            p,
            "Copper",
            [
                (s * 1.5, -8.0, 1.8),
                (s * 1.0, -5.0, 2.0),
                (s * 0.8, -1.5, 1.95),
                (s * 0.72, 3.0, 2.0),
                (s * 0.72, 9.0, 1.8),
                (s * 0.6, 13.5, 1.3),
                (s * 0.55, 15.8, 0.2),
            ],
            0.13,
            8,
            5,
        )
        for y in (-3.0, 4.0, 12.2):
            plate(p, "Detail", [(y, 1.4), (y + 0.35, 1.4), (y + 0.35, 2.3), (y, 2.3)], min(s * 0.4, s * 0.95), max(s * 0.4, s * 0.95), 0.05)
        spun(p, "Hardware", (s * 0.4, 15.8, 0.2), (s * 0.85, 15.8, 0.2), [(0, 0.42), (1, 0.34)], 12)

    # ---- the chain: identical links every `pitch`, on two straight runs and round the nose, so it can creep for ever
    NR = 2.5
    PITCH = math.pi * NR / 5

    def link(q, o, t, n):
        """o on the chain line, t the way it runs, n outwards."""
        o, t, n = Vector(o), Vector(t).normalized(), Vector(n).normalized()
        f = face(o, t, n, (1, 0, 0))
        sgn = 1 if (f.to_3x3() @ Vector((0, 1, 0))).dot(n) > 0 else -1
        sx = 1 if (f.to_3x3() @ Vector((1, 0, 0))).dot(t) > 0 else -1

        def put(ch, pts, x0, x1, c=0.06):
            ff = frame(o + Vector((x0, 0, 0)), t, n)
            if t.cross(n).x < 0:
                ff = frame(o + Vector((x1, 0, 0)), t, n)
            q.slab(ch, ff, ccw(pts), x1 - x0, c, both=True)

        put("Hardware", [(-0.82, 0), (0.82, 0), (0.72, 0.42), (-0.72, 0.42)], -0.56, 0.56, 0.08)
        put("Detail", [(-0.62, 0.3), (0.5, 0.3), (0.62, 0.62), (0.82, 1.02), (0.36, 0.98), (-0.55, 0.62)], -0.68, 0.68, 0.09)
        put("Ivory", [(0.3, 0.93), (0.82, 1.03), (0.78, 1.09), (0.3, 1.02)], -0.62, 0.62, 0.02)
        put("Gold", [(-0.74, 0.36), (-0.46, 0.36), (-0.48, 0.7), (-0.66, 0.72)], -0.5, 0.5, 0.04)
        for x in (-0.6, 0.6):
            q.turned("Red", o + n * 0.2 + Vector((x * 0.9, 0, 0)), o + n * 0.2 + Vector((x * 1.2, 0, 0)), [(0, 0.16), (1, 0.12)], 8)

    top0, top1 = Vector((0, -7.6, 3.0)), Vector((0, 18.5, 2.5))
    bot0, bot1 = Vector((0, 18.5, -2.5)), Vector((0, -7.6, -3.0))

    def run(name, a, bb, up, count, start):
        d = (bb - a).normalized()
        n = Vector((0, -d.z, d.y))
        n = n if n.z * up > 0 else -n
        q = b.node(name, (0, 0, 0), None, 0.0)
        for i in range(count):
            link(q, a + d * (start + i * PITCH), d, n)
        return list(d)

    L = (top1 - top0).length
    n = int(L / PITCH)
    b.spots["top"] = run("chainTop", top1 - (top1 - top0).normalized() * (n * PITCH), top1, 1, n, 0.0)
    b.spots["bot"] = run("chainBot", bot0, bot1, -1, int((bot1 - bot0).length / PITCH), 0.0)
    q = b.node("nose", (0, 18.5, 0), None, 0.0)
    for i in range(5):
        a = math.pi / 2 - math.pi * i / 5
        link(q, (0, math.cos(a) * NR, math.sin(a) * NR), (0, math.sin(a), -math.cos(a)), (0, math.cos(a), math.sin(a)))
    b.spots["pitch"] = PITCH
    b.spots["nr"] = NR
    chips(p, 18, 4, "Primary", 0.7)
    chips(p, 8, 9, "Accent", 0.7)
    b.shine = dict(
        Primary=(0.25, 0.45),
        Secondary=(0.2, 0.55),
        Accent=(0.3, 0.42),
        Detail=(0.92, 0.26),
        Hardware=(0.6, 0.45),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.4),
        Gold=(0.3, 0.42),
        Ivory=(0.5, 0.25),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The flywheel fans turn, so they have to stay round.
    b.round = (1, 2)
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
