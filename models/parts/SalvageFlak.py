"""Salvage flak, "Fireworks Stand". Four painted carnival mortars on a diamond, a carousel drive with a striped canopy, a Catherine wheel on the outer side and a drum of roman candles. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Salvage"
PAINTS = {
    "Primary": "#d81b70",
    "Secondary": "#f6ead0",
    "Accent": "#12a8c2",
    "Hardware": "#17161a",
    "Detail": "#c3c8cc",
    "Copper": "#d88543",
    "Red": "#c8201c",
    "Gold": "#f4bd24",
    "Ivory": "#efe9d8",
    "Foam": "#5b2a86",
}
MESHES = {
    "Detail.HaloA": [("wheel", ("Accent", "Detail", "Gold", "Hardware", "Primary", "Red", "Secondary"))],
    "Glow.HaloA": [("wheel", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Detail", "Primary", "Foam", "Copper", "Red"))],
    "Hardware": [("*", ("Gold", "Ivory"))],
    "Accent": [("*", ("Hardware", "Secondary", "Accent"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"drum": ((0.0, -12.08, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (5.006, 15.004, 6.855)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The bulbs run in three colors, and the fire of the wheel is gold with pink ends.
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    rim = np.where(x > 3.0, np.round(np.arctan2(z, y + 6.9) / (2 * np.pi / 20)) % 20, np.round(np.arctan2(z, x) / (2 * np.pi / 16) - 0.5) % 16)
    base = np.array([(1, 0.16, 0.55), (1, 0.72, 0.1), (0.1, 0.8, 1)])[(rim.astype(int) % 3)]
    flame = (x > 3.0) & (np.hypot(y + 6.9, z) < 3.6)
    hue = np.round((np.arctan2(z, y + 6.9) - 0.6) / (2 * np.pi / 6)).astype(int) % 2
    base = np.where(flame[:, None], np.array([(1, 0.62, 0.08), (1, 0.12, 0.5)])[hue], base)
    return base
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
    E2 = across
    F = FLAT
    b = Remake("SalvageFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main

    def T_(x, y, z):
        return Matrix.Translation((x, y, z))

    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=0.2, cut=0.15):
        q.slab(ch, frame((0, y0, 0), Z, X), box(z0, x0, z1, x1, cut), y1 - y0, min(c, (y1 - y0) * 0.4))

    def side(x, y, z):
        return face((x, y, z), Y, Z, X)

    POS = [(-0.2, 5.1), (2.6, 1.72), (-2.6, -1.72), (0.2, -5.1)]
    END = [12.6, 15.0, 15.0, 12.6]
    mouths = []
    for i, ((x, z), end) in enumerate(zip(POS, END)):
        A = T_(x, 0, z)
        paint = "Primary" if i in (0, 3) else "Accent"
        other = "Accent" if paint == "Primary" else "Primary"
        tube(p, paint, [(1.0, 0.2), (1.0, 0.66), (end - 2.6, 0.6), (end - 2.6, 0.42), (1.2, 0.2)], 28, A)
        # a spiral of cream paint winds up every tube
        pipe(
            p,
            "Secondary",
            [Vector((x + math.cos(k * 0.55) * 0.66, 5.9 + k * 0.085, z + math.sin(k * 0.55) * 0.66)) for k in range(int((end - 9.0) / 0.085) + 1)],
            0.13,
            5,
            1,
        )
        # recoil spring between two gold washers
        coil(p, "Detail", (x, 2.2, z), (x, 5.2, z), 0.92, 6, 0.16, 7, 18)
        for y in (1.7, 5.2):
            tube(p, "Gold", [(y, 0.6), (y, 1.05), (y + 0.12, 1.16), (y + 0.42, 1.05), (y + 0.42, 0.6)], 24, A)
        for y in (5.75, end - 3.05):
            tube(p, "Hardware", [(y, 0.6), (y, 0.86), (y + 0.3, 0.86), (y + 0.3, 0.6)], 24, A)

        # the flash cone is a painted trumpet with eight scallops
        def ring_(y, r, s):
            return [
                (x + math.cos(a) * r * (1 + s * abs(math.sin(4 * a))), y + s * 1.6 * abs(math.sin(4 * a)), z + math.sin(a) * r * (1 + s * abs(math.sin(4 * a))))
                for a in (TAU * k / 48 for k in range(48))
            ]

        rows = [
            (end - 2.7, 0.6, 0),
            (end - 2.7, 0.82, 0),
            (end - 1.8, 0.86, 0),
            (end - 0.9, 1.22, 0.02),
            (end - 0.3, 1.64, 0.08),
            (end - 0.25, 1.46, 0.08),
            (end - 0.9, 0.98, 0),
            (end - 2.5, 0.55, 0),
        ]
        p.loft(other, F, [ring_(*q) for q in rows], False)
        pipe(p, "Gold", [Vector(v) for v in ring_(end - 0.28, 1.6, 0.08) + ring_(end - 0.28, 1.6, 0.08)[:1]], 0.1, 6, 1)
        tube(p, "Gold", [(end - 1.85, 0.82), (end - 1.85, 1.02), (end - 1.55, 1.04), (end - 1.55, 0.82)], 28, A)
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            e = Vector((math.cos(a), 0, math.sin(a)))
            spun(p, "Secondary", Vector((x, end - 0.9, z)) + e * 0.98, Vector((x, end - 0.9, z)) + e * 1.26, [(0, 0.17), (1, 0.1)], 8)
        mouths.append([x, end - 0.4, z])
        # the breech: a stubby socket with a touch hole and its fuse
        spun(p, "Hardware", (x, -0.9, z), (x, 1.7, z), [(0, 0.5), (0.1, 0.95), (0.9, 1.02), (1, 0.8)], 24)
        spun(p, "Gold", (x, 0.0, z), (x, 0.35, z), [(0, 1.1), (1, 1.1)], 24)
        for k in range(6):
            a = TAU * k / 6 + 0.2
            e = Vector((math.cos(a), 0, math.sin(a)))
            spun(p, "Detail", Vector((x, 0.35, z)) + e * 0.85, Vector((x, 0.55, z)) + e * 0.85, [(0, 0.13), (1, 0.1)], 6)

    # the clamp yokes that carry the four mortars: two flat stars of plate
    def spoke(q, ch, y0, y1, a, c, w):
        a, c = Vector((a[0], 0, a[1])), Vector((c[0], 0, c[1]))
        d = (c - a).normalized()
        n = Vector((-d.z, 0, d.x))
        q.loft(ch, F, [[tuple(a + n * w + yv(y)), tuple(c + n * w + yv(y)), tuple(c - n * w + yv(y)), tuple(a - n * w + yv(y))] for y in (y0, y1)])

    for y0, y1 in ((5.95, 6.35),):
        for i in range(3):
            spoke(p, "Hardware", y0, y1, POS[i], POS[i + 1], 0.24)
        for x, z in POS:
            tube(p, "Secondary", [(y0 - 0.06, 0.62), (y0 - 0.06, 0.98), (y1 + 0.06, 0.98), (y1 + 0.06, 0.62)], 24, T_(x, 0, z))

    # ---- the carousel: a striped canopy over the breeches with a scalloped valance and bulbs, and a toothed ring behind it
    def fan(q, ch, a0, a1, rows, n=4):  # one stripe of a cone around the y axis: rows of (y, radius)
        out = [[(math.cos(a0 + (a1 - a0) * k / n) * r, y, math.sin(a0 + (a1 - a0) * k / n) * r) for k in range(n + 1)] for y, r in rows]
        q.loft(ch, F, [o + [(v[0] * 0.9, v[1], v[2] * 0.9) for v in o[::-1]] for o in out])

    N = 16
    for i in range(N):
        a0, a1 = TAU * i / N, TAU * (i + 1) / N
        fan(p, "Primary" if i % 2 == 0 else "Secondary", a0, a1, [(-3.3, 2.5), (-2.0, 3.55), (-1.0, 4.3), (-0.55, 4.75)])
        e, t = E2((a0 + a1) / 2)
        r = 4.72
        w = math.sin((a1 - a0) / 2) * r
        fr = face(e * r + yv(-0.55), t, yv(1), e)
        p.slab("Accent" if i % 2 == 0 else "Gold", fr, [(-w, 0), (w, 0), (w, 0.4), (w * 0.6, 0.85), (0, 1.02), (-w * 0.6, 0.85), (-w, 0.4)], 0.18, 0.05)
        p.ball("Gold", e * (r + 0.2) + yv(-0.1), 0.16, 8)
    tube(p, "Gold", [(-0.75, 4.5), (-0.75, 4.98), (-0.45, 5.0), (-0.45, 4.5)], 48)
    bulbs = []
    for i in range(16):
        e, t = E2(TAU * (i + 0.5) / 16)
        c = e * 4.72 + yv(-1.05)
        spun(p, "Hardware", c - e * 0.45, c - e * 0.05, [(0, 0.24), (1, 0.3)], 10)
        bulbs.append((c + e * 0.12, i))
    tube(p, "Hardware", [(-4.3, 1.6), (-4.3, 3.0), (-3.3, 3.0), (-3.3, 1.6), (-4.3, 1.6)], 48)
    for i in range(28):
        e, t = E2(TAU * i / 28)
        p.slab("Gold", face(e * 2.95 + yv(-4.15), yv(1), e.cross(yv(1)), e), box(0, -0.19, 0.7, 0.19, 0.05), 0.42, 0.05)
    spun(p, "Gold", yv(-3.4), yv(1.0), [(0, 1.2), (1, 0.7)], 20)
    for y in (-0.3, 0.6):
        spun(p, "Accent", yv(y), yv(y + 0.35), [(0, 1.0), (0.5, 1.25), (1, 1.0)], 20)

    # ---- the body: a purple trunk from the drum to the carousel, with the mech's bearing
    bx(p, "Foam", -2.4, 1.5, -10.0, -3.9, -2.4, 2.4, 0.35, 0.9)
    for y in (-9.9, -4.5):
        bx(p, "Gold", -2.55, 1.65, y, y + 0.45, -2.55, 2.55, 0.1, 0.95)
    lug(p, (-6, -6.3, 0), (-3.4, -6.3, 0), 2.6)
    spun(p, "Hardware", (-3.6, -6.3, 0), (-2.3, -6.3, 0), [(0, 1.8), (1, 2.1)], 28)
    for s in (1, -1):
        stripes(p, face((-0.45, -7.2, s * 2.4), Y, X, (0, 0, s)), 4.2, 2.2, 7, "Secondary", "Primary")
        for x in (-1.8, 0.8):
            pipe(p, "Copper", [(x, -10.3, s * 2.0), (x, -9.8, s * 3.1), (x, -5.4, s * 3.1), (x * 0.7, -4.2, s * 2.6), (x * 0.5, -2.6, s * 2.6)], 0.19, 8, 4)
            for y in (-8.9, -6.0):
                spun(p, "Hardware", (x, y, s * 3.1), (x, y + 0.35, s * 3.1), [(0, 0.32), (1, 0.32)], 8)
        spun(p, "Accent", (-0.45, -9.2, s * 3.75), (-0.45, -5.6, s * 3.75), [(0, 0.3), (0.06, 0.72), (0.94, 0.72), (1, 0.3)], 20)
        for y in (-8.6, -6.4):
            tube(p, "Gold", [(y, 0.7), (y, 0.84), (y + 0.25, 0.84), (y + 0.25, 0.7)], 24, T_(-0.45, 0, s * 3.75))
        spun(p, "Red", (-0.45, -5.6, s * 3.75), (-0.45, -4.9, s * 3.75), [(0, 0.25), (0.6, 0.2), (1, 0.1)], 10)
        pipe(p, "Red", [(-0.45, -9.2, s * 3.75), (-0.6, -9.7, s * 3.2), (-0.8, -10.4, s * 2.4)], 0.13, 8, 4)

    # ---- the Catherine wheel on the outer side: a marquee drum with a ring of bulbs, and a wheel of paper rockets that turns in it
    CY, CX = -6.9, 2.6

    def W(a, r, x):
        return Vector((x, CY + math.cos(a) * r, math.sin(a) * r))

    def ringx(q, ch, x0, x1, r0, r1, c=0.12, n=56):
        q.loft(
            ch,
            F,
            [
                [tuple(W(TAU * i / n, r, x)) for i in range(n)]
                for x, r in ((x0, r0), (x0, r1 - c), (x0 + c, r1), (x1 - c, r1), (x1, r1 - c), (x1, r0), (x0, r0))
            ],
            False,
        )

    spun(p, "Hardware", (1.4, CY, 0), (CX, CY, 0), [(0, 2.0), (0.6, 3.0), (1, 3.6)], 48)
    ringx(p, "Primary", 2.35, 3.55, 3.55, 4.75, 0.25)
    ringx(p, "Gold", 3.45, 3.8, 3.5, 3.85, 0.08)
    ringx(p, "Gold", 3.45, 3.75, 4.5, 4.8, 0.08)
    ringx(p, "Hardware", CX, CX + 0.15, 0.5, 3.6, 0.03)
    for r_, ch in ((1.3, "Gold"), (2.0, "Foam"), (3.3, "Foam")):
        pipe(p, ch, [W(TAU * i / 40, r_, CX + 0.18) for i in range(41)], 0.11, 6, 1)
    for i in range(12):
        a = TAU * i / 12
        pipe(p, "Foam", [W(a, 1.3, CX + 0.18), W(a, 3.4, CX + 0.18)], 0.09, 6, 1)
    for i in range(20):
        a = TAU * i / 20
        c = W(a, 4.18, 3.55)
        spun(p, "Hardware", c - Vector((0.1, 0, 0)), c + Vector((0.18, 0, 0)), [(0, 0.33), (1, 0.27)], 10)
        bulbs.append((c + Vector((0.34, 0, 0)), i))
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        p.bolt(face(W(a, 4.62, 3.5), Y, Z, X), 0, 0, 0, 0.16)
    q = b.node("wheel", (CX + 1.3, CY, 0), None, 0.03)

    def L(a, r, x=0):
        return Vector((x, math.cos(a) * r, math.sin(a) * r))

    spun(q, "Gold", (-1.3, 0, 0), (0.45, 0, 0), [(0, 0.5), (0.55, 0.55), (0.6, 1.15), (0.85, 1.1), (1, 0.7)], 20)
    spun(q, "Red", (0.4, 0, 0), (0.85, 0, 0), [(0, 0.55), (0.6, 0.42), (1, 0.1)], 16)
    for i in range(6):
        q.bolt(face((0.42, math.cos(TAU * i / 6) * 0.85, math.sin(TAU * i / 6) * 0.85), Y, Z, X), 0, 0, 0, 0.14)
    for i in range(6):
        a = TAU * i / 6
        ch = ("Accent", "Primary", "Gold")[i % 3]
        pipe(q, "Detail", [L(a, 0.9), L(a, 3.0)], 0.15, 8, 1)
        u = L(a + math.pi / 2, 1.0)
        c = L(a, 2.7, 0.1)
        spun(q, ch, c - u * 0.95, c + u * 0.8, [(0, 0.28), (0.05, 0.46), (0.93, 0.46), (1, 0.3)], 16)
        for k in (-0.55, 0.25):
            spun(q, "Secondary", c + u * k, c + u * (k + 0.22), [(0, 0.5), (1, 0.5)], 16)
        spun(q, "Hardware", c - u * 1.25, c - u * 0.9, [(0, 0.2), (1, 0.3)], 10)
        spun(q, "Hardware", c - u * 0.15 - Vector((0.15, 0, 0)), c + u * 0.15 - Vector((0.15, 0, 0)), [(0, 0.56), (1, 0.56)], 8)
    pipe(q, "Gold", [L(TAU * i / 36, 1.75) for i in range(37)], 0.1, 6, 1)
    b.spots["nozzle"] = [CX + 1.4, CY, 0]
    for k in range(3):
        g = b.node(f"bulbs{k}", (0, 0, 0), None, 0)
        for c, i in bulbs:
            if i % 3 == k:
                g.ball("Glow", c, 0.27, 10)

    # ---- the drum of roman candles at the back turns slowly
    spun(p, "Hardware", yv(-11.4), yv(-9.9), [(0, 1.5), (1, 2.1)], 24)
    d = b.node("drum", (0, -12.4, 0), None, 0.04)
    tips = []
    spun(d, "Hardware", yv(-0.6), yv(1.2), [(0, 0.9), (1, 0.9)], 16)
    for y, ch in ((-1.2, "Gold"), (1.0, "Gold")):
        tube(d, ch, [(y, 1.0), (y, 3.75), (y + 0.15, 3.95), (y + 0.45, 3.95), (y + 0.6, 3.75), (y + 0.6, 1.0), (y, 1.0)], 48)
    for i in range(8):
        e, t = E2(TAU * i / 8)
        c = e * 2.8
        ch = ("Primary", "Secondary", "Accent", "Secondary")[i % 4]
        band = "Primary" if ch == "Secondary" else "Secondary"
        spun(d, ch, c + yv(-2.3), c + yv(2.0), [(0, 0.66), (0.04, 0.78), (0.96, 0.78), (1, 0.62)], 18)
        for y in (-2.0, -0.3, 1.7):
            spun(d, band, c + yv(y - 0.0), c + yv(y + 0.22), [(0, 0.84), (1, 0.84)], 18)
        spun(d, "Gold", c + yv(-2.55), c + yv(-2.25), [(0, 0.55), (1, 0.8)], 16)
        pipe(d, "Ivory", [c + yv(-2.5), c * 1.04 + yv(-2.85), c * 1.13 + yv(-2.7)], 0.08, 6, 3)
        spun(d, "Red", c + yv(2.0), c + yv(2.45), [(0, 0.55), (0.5, 0.45), (1, 0.1)], 14)
        tips.append(list(c * 1.13 + Vector((0, -12.4 - 2.6, 0))))
        e2, t2 = E2(TAU * (i + 0.5) / 8)
        pipe(d, "Detail", [e2 * 3.6 + yv(-1.0), e2 * 3.6 + yv(1.2)], 0.17, 8, 1)
    b.spots["tips"] = tips
    b.spots["mouths"] = mouths
    for y in (-10.1,):
        stripes(p, side(1.7, -9.0, 0), 1.3, 3.0, 4, "Gold", "Hardware")
    chips(p, 24, 7, "Primary", 0.8)
    b.shine = dict(
        Primary=(0.25, 0.42),
        Secondary=(0.15, 0.48),
        Accent=(0.3, 0.38),
        Detail=(0.9, 0.28),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.42),
        Gold=(0.75, 0.3),
        Ivory=(0.1, 0.6),
        Foam=(0.3, 0.45),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The fire behind each paper rocket of the wheel.
    w = [q_ for name, q_, _, _ in b.nodes if name == "wheel"][0]
    for i in range(6):
        a = TAU * i / 6
        pipe(
            w,
            "Glow",
            [Vector((0.25, math.cos(a - t) * r, math.sin(a - t) * r)) for t, r in ((0.4, 2.7), (0.55, 2.85), (0.72, 2.95), (0.9, 3.0))],
            lambda t: 0.06 + 0.3 * (1 - t),
            7,
            3,
        )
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
