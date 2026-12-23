"""Street machine gun, "Rush Hour". A motorcycle V-twin drives a rotary gun by chain. The V opens to the back, so it has no top. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Street"
PAINTS = {
    "Primary": "#5b1fb4",
    "Secondary": "#d21f6a",
    "Accent": "#ffc21a",
    "Hardware": "#131418",
    "Detail": "#d5d9de",
    "Copper": "#d8a24a",
    "Red": "#e0201a",
    "Gold": "#f2bd2c",
    "Ivory": "#efeadc",
    "Foam": "#24252b",
}
MESHES = {
    "Detail.HaloA": [("drum", ("Accent", "Copper", "Detail", "Gold", "Hardware", "Primary", "Red", "Secondary"))],
    "Detail.HaloB": [("rotor", ("Accent", "Detail", "Gold", "Hardware", "Primary", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Hardware", "Primary", "Secondary"))],
    "Accent": [("*", ("Accent", "Gold", "Red", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad4a77"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "link0": ((2.2, -2.45, 0.0), (-1.4922, -0.0, 0.0)),
    "link1": ((2.2, -2.336, -0.534), (-1.1781, -0.0, 0.0)),
    "link2": ((2.2, -2.023, -0.981), (-0.7068, -0.0, 0.0)),
    "link3": ((2.2, -1.558, -1.267), (-0.3927, -0.0, 0.0)),
    "link4": ((2.2, -1.018, -1.344), (0.0786, -0.0, 0.0)),
    "link5": ((2.2, -0.47, -1.293), (0.0957, -0.0, 0.0)),
    "link6": ((2.2, 0.077, -1.241), (0.0957, -0.0, 0.0)),
    "link7": ((2.2, 0.625, -1.188), (0.0957, -0.0, 0.0)),
    "link8": ((2.2, 1.173, -1.135), (0.0957, -0.0, 0.0)),
    "link9": ((2.2, 1.72, -1.083), (0.0957, -0.0, 0.0)),
    "link10": ((2.2, 2.268, -1.03), (0.0957, -0.0, 0.0)),
    "link11": ((2.2, 2.816, -0.978), (0.0957, -0.0, 0.0)),
    "link12": ((2.2, 3.363, -0.925), (0.0957, -0.0, 0.0)),
    "link13": ((2.2, 3.905, -0.845), (0.3927, -0.0, 0.0)),
    "link14": ((2.2, 4.336, -0.516), (1.021, -0.0, 0.0)),
    "link15": ((2.2, 4.5, 0.0), (1.4922, -0.0, 0.0)),
    "link16": ((2.2, 4.336, 0.516), (2.1206, -0.0, 0.0)),
    "link17": ((2.2, 3.905, 0.845), (2.7489, -0.0, 0.0)),
    "link18": ((2.2, 3.363, 0.925), (3.0458, -0.0, 0.0)),
    "link19": ((2.2, 2.816, 0.978), (3.0458, -0.0, 0.0)),
    "link20": ((2.2, 2.268, 1.03), (3.0458, -0.0, 0.0)),
    "link21": ((2.2, 1.72, 1.083), (3.0458, -0.0, 0.0)),
    "link22": ((2.2, 1.173, 1.135), (3.0458, -0.0, 0.0)),
    "link23": ((2.2, 0.625, 1.188), (3.0458, -0.0, 0.0)),
    "link24": ((2.2, 0.077, 1.241), (3.0458, -0.0, 0.0)),
    "link25": ((2.2, -0.47, 1.293), (3.0458, -0.0, 0.0)),
    "link26": ((2.2, -1.018, 1.344), (3.063, -0.0, 0.0)),
    "link27": ((2.2, -1.558, 1.267), (-2.7489, -0.0, 0.0)),
    "link28": ((2.2, -2.023, 0.981), (-2.4348, -0.0, 0.0)),
    "link29": ((2.2, -2.336, 0.534), (-1.9635, -0.0, 0.0)),
    "pipeA": ((0.0, 0.0, -0.164), None),
    "pipeB": ((0.0, 0.0, 0.164), None),
    "rotor": ((0.0, -0.05, 0.0), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (3.124, 14.004, 4.119)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("StreetMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def xf(x, y, z, s=1):
        return frame((x, y, z), (0, s, 0), (0, 0, 1))

    def ring_bolts(q, y, r, n, size=0.14, a0=0.0, d=1):
        for i in range(n):
            e, t = E2(TAU * i / n + a0)
            q.bolt(face(e * r + yv(y), e.cross(yv(d)), e, yv(d)), 0, 0, 0, size)

    def disc(q, ch, x0, x1, y, z, r, sides=36, ch_=None):
        spun(q, ch, (x0, y, z), (x1, y, z), [(0, r * 0.92), (0.25, r), (0.75, r), (1, r * 0.92)], sides)

    def xbolts(q, x, y, z, r, n, size=0.16, a0=0.0):
        for i in range(n):
            a = TAU * i / n + a0
            q.bolt(face((x, y + math.cos(a) * r, z + math.sin(a) * r), Y, Z, X), 0, 0, 0, size)

    # ---- the crankcase: the heart of the engine, with a chrome cam cover to the outside
    CY = -1.6
    H = math.radians(38)
    lug(p, (-4, CY, 0), (-2.3, CY, 0), 2.1)
    spun(p, "Hardware", (-2.5, CY, 0), (-1.2, CY, 0), [(0, 1.7), (1, 2.0)], 32)
    disc(p, "Detail", -1.5, 1.1, CY, 0, 2.45, 44)
    disc(p, "Hardware", -0.3, 0.1, CY, 0, 2.6, 44)
    xbolts(p, 1.1, CY, 0, 2.15, 10, 0.17, 0.2)
    p.slab("Primary", frame((-0.8, CY + 1.4, 0), Z, X), box(-1.8, -0.9, 1.8, 1.7, 0.6), 2.3, 0.2)  # the gearbox that reaches to the rotor
    for s in (1, -1):
        p.slab(
            "Hardware",
            frame((-0.55, CY + 2.2, s * 1.8), X, Y if s > 0 else -Vector(Y)) if False else xf(1.3, CY + 2.2, s * 1.45),
            box(-0.9, -0.3, 0.9, 0.3, 0.12),
            0.25,
            0.06,
        )
    # ---- two cylinders in a V: black barrels with bright fins, light between the fins, chrome heads, pushrods and plugs
    for s, nm in ((1, "A"), (-1, "B")):
        d = Vector((0, -math.cos(H), s * math.sin(H)))
        f = Vector((0, math.sin(H), s * math.cos(H)))
        C0 = Vector((0, CY, 0))
        at = lambda k: C0 + d * k

        def oval(q, ch, k0, k1, rx, rf, c=0.1):
            rings = []
            for k, g_ in ((k0, -c), (k0 + c * 0.6, 0), (k1 - c * 0.6, 0), (k1, -c)):
                rings.append(
                    [tuple(at(k) + Vector((math.cos(a) * (rx + g_), 0, 0)) + f * (math.sin(a) * (rf + g_))) for a in [TAU * i / 36 for i in range(36)]]
                )
            q.loft(ch, F, rings)

        oval(p, "Primary", 1.9, 2.45, 1.35, 1.25)
        oval(p, "Hardware", 2.4, 4.3, 0.7, 0.65, 0.02)
        gl = b.node("fire" + nm, (0, 0, 0), None, 0)
        oval(gl, "Glow", 2.5, 4.25, 1.3, 1.1, 0.02)
        for i in range(5):
            k = 2.5 + i * 0.39
            oval(p, "Hardware", k, k + 0.13, 1.56, 1.3, 0.03)
            oval(p, "Detail", k + 0.035, k + 0.095, 1.68, 1.4, 0.01)
        oval(p, "Primary", 4.32, 4.75, 1.45, 1.25)
        oval(p, "Detail", 4.72, 5.0, 1.2, 1.0)
        oval(p, "Accent", 4.98, 5.12, 0.7, 0.6)
        for sx in (1, -1):
            for sf in (1, -1):
                p.bolt(face(at(5.02) + Vector((sx * 0.82, 0, 0)) + f * (sf * 0.55), X, d.cross(X_(1)), d), 0, 0, 0, 0.17)
        # two chrome pushrod tubes on the outer side and the plug with its red wire
        for k_ in (-0.55, 0.55):
            a_ = at(1.5) + Vector((1.62, 0, 0)) + f * (k_ * 1.3)
            b_ = at(4.6) + Vector((1.62, 0, 0)) + f * (k_ * 0.7)
            spun(p, "Detail", a_, b_, [(0, 0.2), (1, 0.2)], 12)
            spun(p, "Gold", a_, a_.lerp(b_, 0.14), [(0, 0.3), (1, 0.3)], 8)
            spun(p, "Gold", a_.lerp(b_, 0.88), b_, [(0, 0.3), (1, 0.3)], 8)
        pl = at(4.55) - f * 1.2 + Vector((0.8, 0, 0))
        spun(p, "Ivory", pl, pl - f * 0.45 + Vector((0.3, 0, 0)), [(0, 0.24), (0.6, 0.2), (1, 0.14)], 10)
        braid(
            p,
            [
                pl - f * 0.45 + Vector((0.3, 0, 0)),
                pl - f * 0.7 + Vector((1.0, 0, 0)) - d * 0.6,
                at(2.6) - f * 1.5 + Vector((1.2, 0, 0)),
                Vector((1.3, CY - 1.0, s * 0.5)),
            ],
            0.12,
            "Red",
        )
        # the exhaust: out of the head to the front, around, and back past the drum to a slash-cut muffler
        port = at(4.2) + f * 1.1
        pts = [
            port,
            port + f * 0.4 + Vector((-0.9, 0, 0)),
            Vector((-1.5, -4.6, s * 3.5)),
            Vector((-1.0, -6.3, s * 3.55)),
            Vector((1.2, -7.4, s * 3.1)),
            Vector((2.3, -8.7, s * 2.95)),
        ]
        spun(p, "Detail", port - f * 0.2, port + f * 0.2, [(0, 0.7), (1, 0.6)], 8)
        ex = b.node("pipe" + nm, (0, 0, 0), None, 0)
        pipe(ex, "Glow", pts, 0.4, 16, 8)
        pipe(p, "Detail", pts, 0.35, 12, 8)
        for y in (-8.45,):
            tube(p, "Hardware", [(y - 0.14, 0.42), (y - 0.14, 0.54), (y + 0.14, 0.54), (y + 0.14, 0.42)], 20, Matrix.Translation((2.3, 0, s * 2.95)))
        spun(
            p,
            "Detail",
            (2.3, -8.5, s * 2.95),
            (2.3, -13.3, s * 2.95),
            [(0, 0.42), (0.06, 0.66), (0.8, 0.7), (0.94, 0.78), (1, 0.7), (1, 0.5), (0.95, 0.45)],
            24,
        )
        for y in (-9.6, -12.2):
            tube(
                p,
                "Accent" if y < -10 else "Hardware",
                [(y - 0.14, 0.68), (y - 0.14, 0.82), (y + 0.14, 0.82), (y + 0.14, 0.68)],
                24,
                Matrix.Translation((2.3, 0, s * 2.95)),
            )
        for i in range(4):
            p.slab("Hardware", frame((2.97, -11.6 + i * 0.45, s * 2.95 - 0.28), Y, Z), box(0, 0, 0.22, 0.56, 0.08), 0.07, 0.02)
        q = b.node("tip" + nm, (2.3, -13.25, s * 2.95), None, 0)
        tube(q, "Glow", [(-0.02, 0.2), (-0.02, 0.46), (-0.08, 0.46), (-0.08, 0.2)], 20)
    # between the cylinders: the air cleaner, a chrome drum with a purple lid
    spun(p, "Detail", (0.2, -4.5, 0), (2.3, -4.5, 0), [(0, 0.9), (0.2, 1.25), (0.85, 1.25), (1, 1.0)], 32)
    p.slab("Primary", xf(2.3, -4.5, 0), box(-0.75, -0.75, 0.75, 0.75, 0.32), 0.2, 0.05)
    for i in range(3):
        p.slab("Accent", xf(2.48, -4.5, -0.36 + i * 0.36), box(-0.5, -0.09, 0.5, 0.09, 0.04), 0.08, 0.02)
    xbolts(p, 2.33, -4.5, 0, 1.05, 6, 0.13)
    pipe(p, "Gold", [(0.6, -4.6, 0), (0.8, -3.4, -0.6), (1.0, -2.8, -1.4)], 0.2, 10, 4)

    # ---- the drum magazine in the mouth of the V: an open pan of brass rounds, like a wheel
    DY = -9.3
    p.slab("Primary", frame((-1.0, DY, 0), Y, Z), box(-2.4, -2.0, 2.6, 2.0, 1.1), 0.8, 0.2)
    disc(p, "Hardware", -0.3, 0.2, DY, 0, 2.3, 44)
    p.slab("Detail", frame((-1.0, DY, 0), Z, Y) if False else xf(-1.02, DY, 0, -1), box(-1.7, -1.5, 1.7, 1.5, 0.6), 0.16, 0.05)
    for i in range(4):
        p.slab("Hardware", xf(-1.18, DY, -0.9 + i * 0.6, -1), box(-1.2, -0.14, 1.2, 0.14, 0.06), 0.1, 0.02)
    for sy in (1, -1):
        for sz in (1, -1):
            p.bolt(xf(-1.18, DY, 0, -1), sy * 1.45, sz * 1.2, 0, 0.2)
    stripes(p, xf(-1.0, DY - 2.05, 0, -1), 0.7, 2.6, 2, "Accent", "Hardware")
    p.slab("Hardware", frame((0, -6.2, 0), Z, X), box(-0.9, -0.9, 0.9, 0.5, 0.3), 2.2, 0.15)
    q = b.node("drum", (0, DY, 0), None, 0.02)
    disc(q, "Hardware", 0.2, 0.55, 0, 0, 2.18, 44)
    tube_ = [(0.55, 2.0), (1.5, 2.0)]
    pipe(q, "Primary", [(1.55, math.cos(TAU * i / 44) * 2.24, math.sin(TAU * i / 44) * 2.24) for i in range(45)], 0.17, 10, 1)
    for i in range(12):
        a = TAU * i / 12
        e = Vector((0, math.cos(a), math.sin(a)))
        o = Vector((1.05, 0, 0))
        spun(q, "Gold", o + e * 0.62, o + e * 1.5, [(0, 0.26), (0.08, 0.3), (0.12, 0.2), (0.2, 0.27), (1, 0.27)], 14)
        spun(q, "Gold", o + e * 1.5, o + e * 1.64, [(0, 0.27), (1, 0.17)], 14)
        spun(q, "Detail", o + e * 1.6, o + e * 1.75, [(0, 0.18), (1, 0.18)], 14)
        spun(q, "Red" if i % 3 == 0 else "Copper", o + e * 1.73, o + e * 2.1, [(0, 0.18), (0.35, 0.17), (0.75, 0.1), (1, 0.02)], 14)
        t = Vector((0, -math.sin(a), math.cos(a)))
        a2 = a + TAU / 24
        e2 = Vector((0, math.cos(a2), math.sin(a2)))
        q.bent("Secondary", [Vector((0.62, 0, 0)) + e2 * 0.55, Vector((0.62, 0, 0)) + e2 * 2.1], [0.07, 0.12], 0.2, X, 0.02)
    spun(q, "Detail", (0.5, 0, 0), (1.55, 0, 0), [(0, 0.7), (0.6, 0.66), (1, 0.45)], 24)
    spun(q, "Accent", (1.5, 0, 0), (1.85, 0, 0), [(0, 0.32), (1, 0.24)], 6)
    for i in range(3):
        a = TAU * i / 3
        q.slab("Detail", frame((1.5, 0, 0), Y, Z) @ Matrix.Rotation(a, 4, "Z"), [(0.15, -0.12), (0.85, -0.2), (0.95, 0), (0.85, 0.2), (0.15, 0.12)], 0.16, 0.04)
    # the tail: a fender that carries the lamp
    for s in (1, -1):
        p.bent("Primary", [Vector((0, DY - 0.4, s * 2.35)), Vector((0, -11.4, s * 1.9)), Vector((0, -12.9, s * 0.85))], [2.0, 1.8, 1.3], 0.26, X, 0.09)
        p.bent("Accent", [Vector((0, DY - 0.4, s * 2.52)), Vector((0, -11.4, s * 2.06)), Vector((0, -12.95, s * 0.98))], [0.4, 0.36, 0.26], 0.12, X, 0.03)
    p.slab("Detail", frame((0, -12.3, 0), Z, X), box(-0.95, -1.3, 0.95, 1.3, 0.5), 0.8, 0.14)
    spun(p, "Hardware", yv(-12.9), yv(-13.35), [(0, 1.0), (1, 1.05)], 24)
    hoop(p, "Detail", -13.6, -13.3, 0.72, 1.08, 0.08, 28)
    tl = b.node("tail", (0, -13.3, 0), None, 0)
    spun(tl, "Glow", yv(0), yv(-0.65), [(0, 0.74), (0.4, 0.7), (0.75, 0.5), (1, 0.12)], 24)

    # ---- the chain drive on the outer side: big sprocket on the crank, small one on the rotor
    XS = 2.2
    A_ = (CY + 0.5, 0, 1.3)
    B_ = (3.6, 0, 0.85)
    for k, (y, z, r) in enumerate((A_, B_)):
        w = b.node(f"sprocket{k}", (XS, y, z), None, 0.02)
        n = 16 if k == 0 else 10
        for i in range(n):
            a = TAU * i / n
            w.slab(
                "Detail",
                frame((-0.09, 0, 0), Y, Z),
                [
                    (math.cos(a + g) * rr, math.sin(a + g) * rr)
                    for g, rr in ((-1.9 / n, r * 0.86), (-0.9 / n, r * 1.13), (0.9 / n, r * 1.13), (1.9 / n, r * 0.86))
                ],
                0.18,
                0.02,
            )
        pipe(w, "Detail", [(0, math.cos(TAU * i / 36) * r * 0.84, math.sin(TAU * i / 36) * r * 0.84) for i in range(37)], r * 0.12, 8, 1)
        for i in range(5):
            a = TAU * i / 5
            w.bent("Accent", [Vector((0, 0, 0)), Vector((0, math.cos(a) * r * 0.82, math.sin(a) * r * 0.82))], [r * 0.26, r * 0.16], 0.14, X, 0.03)
        spun(w, "Secondary", (0.02, 0, 0), (0.36, 0, 0), [(0, r * 0.36), (0.7, r * 0.34), (1, r * 0.22)], 20)
        w.bolt(face((0.36, 0, 0), Y, Z, X), 0, 0, 0, r * 0.17)
        spun(p, "Hardware", (0.9, y, z), (XS - 0.1, y, z), [(0, 0.45), (1, 0.4)], 16)

    def hull(circles, n=40):
        pts = sorted((c[0] + math.cos(TAU * i / n) * (c[2] + 0.05), c[1] + math.sin(TAU * i / n) * (c[2] + 0.05)) for c in circles for i in range(n))
        cr = lambda o, a, c: (a[0] - o[0]) * (c[1] - o[1]) - (a[1] - o[1]) * (c[0] - o[0])

        def half(P_):
            H_ = []
            for q_ in P_:
                while len(H_) > 1 and cr(H_[-2], H_[-1], q_) <= 0:
                    H_.pop()
                H_.append(q_)
            return H_[:-1]

        return half(pts) + half(pts[::-1])

    b.spots["loop"] = [[XS, a, c] for a, c in hull((A_, B_))]
    b.spots["spr"] = [A_[2], B_[2]]
    for i in range(30):
        q = b.node(f"link{i}", (0, 0, 0), None, 0.01)
        q.slab("Hardware" if i % 2 else "Gold", frame((-0.2, 0, 0), Y, Z), box(-0.3, -0.15, 0.3, 0.15, 0.13), 0.4, 0.03)
        for y in (-0.17, 0.17):
            spun(q, "Detail", (-0.26, y, 0), (0.26, y, 0), [(0, 0.09), (1, 0.09)], 6)

    # ---- the rotary gun: a purple rotor housing with chrome bands, and six thin barrels
    spun(p, "Primary", yv(1.6), yv(5.0), [(0, 1.6), (0.08, 2.0), (0.85, 2.0), (1, 1.75)], 40)
    for y in (1.9, 4.5):
        hoop(p, "Detail", y, y + 0.3, 1.9, 2.14, 0.06, 40)
        ring_bolts(p, y + 0.3, 1.75, 10, 0.12)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = E2(a)
        p.slab("Hardware", face(e * 1.98 + yv(3.35), t, yv(1), e), box(-0.3, -0.8, 0.3, 0.8, 0.28), 0.1, 0.03)
        for k in range(3):
            p.slab("Accent" if i % 2 else "Detail", face(e * 2.06 + yv(2.9 + k * 0.45), t, yv(1), e), box(-0.22, -0.09, 0.22, 0.09, 0.04), 0.07, 0.02)
    spun(p, "Hardware", yv(5.0), yv(5.5), [(0, 1.75), (0.5, 1.8), (1, 1.6)], 40)
    r_ = b.node("rotor", (0, 0, 0), None, 0.02)
    spun(r_, "Hardware", yv(5.4), yv(13.0), [(0, 0.42), (1, 0.36)], 16)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        o = e * 1.12
        spun(r_, "Hardware", o + yv(5.4), o + yv(13.5), [(0, 0.34), (0.3, 0.34), (0.31, 0.3), (1, 0.3)], 20)
        spun(r_, "Hardware", o + yv(13.3), o + yv(14.05), [(0, 0.32), (0.15, 0.42), (0.85, 0.42), (1, 0.36), (1, 0.22), (0.7, 0.2)], 20)
        spun(r_, "Gold", o + yv(13.55), o + yv(13.7), [(0, 0.4), (0.5, 0.46), (1, 0.4)], 20)
        for y in (7.3, 10.6):
            spun(r_, "Detail", o + yv(y), o + yv(y + 0.35), [(0, 0.34), (0.5, 0.4), (1, 0.34)], 16)
        spun(r_, "Gold", o + yv(12.55), o + yv(12.85), [(0, 0.34), (0.5, 0.39), (1, 0.34)], 16)
    for y, ch in ((5.6, "Detail"), (8.7, "Primary"), (12.0, "Secondary")):
        hoop(r_, ch, y, y + 0.55, 0.9, 1.62, 0.14, 36)
        hoop(r_, "Detail", y + 0.18, y + 0.37, 1.5, 1.72, 0.04, 36)
        ring_bolts(r_, y + 0.55, 1.12 + 0.0, 1, 0.01)
        for i in range(6):
            e, t = E2(TAU * (i + 0.5) / 6)
            r_.bolt(face(e * 1.1 + yv(y + 0.55), e.cross(yv(1)), e, yv(1)), 0, 0, 0, 0.18)
    spun(r_, "Accent", yv(12.9), yv(13.5), [(0, 0.55), (0.5, 0.5), (1, 0.2)], 6)
    # the steady bar from the housing to the muzzle end is left out, so the six barrels read; a chrome strut reaches to the crankcase
    for s in (1, -1):
        spun(p, "Detail", (0, CY + 0.6, s * 2.45), (0, 2.6, s * 2.05), [(0, 0.2), (1, 0.2)], 10)
        p.slab("Hardware", xf(-0.3, CY + 0.6, s * 2.4), box(-0.4, -0.3, 0.4, 0.3, 0.1), 0.6, 0.05)

    b.shine = dict(
        Primary=(0.65, 0.24),
        Secondary=(0.55, 0.28),
        Accent=(0.3, 0.35),
        Detail=(0.95, 0.16),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.35),
        Gold=(0.85, 0.28),
        Ivory=(0.05, 0.5),
        Foam=(0.3, 0.7),
        Hardware=(0.65, 0.34),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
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
