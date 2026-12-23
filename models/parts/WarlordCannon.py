"""Warcry: a war gun whose muzzle is the head of a beast, built from armor plates, jaws and teeth around the real mouth of the barrel

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Warlord"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {
    "Primary": "#8c0b12",
    "Secondary": "#2b2326",
    "Accent": "#c08a36",
    "Hardware": "#141214",
    "Detail": "#a9a39c",
    "Copper": "#c96a36",
    "Red": "#b5121b",
    "Gold": "#e6b23a",
    "Ivory": "#eadfc2",
}
MESHES = {
    "Primary.HaloA": [("jaw", ("Accent", "Gold", "Ivory", "Primary", "Red", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Primary", "Ivory", "Red"))],
    "Secondary": [("*", ("Hardware", "Secondary", "Detail", "Copper"))],
    "Hardware": [("*", ("Gold",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad3f49"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"jaw": ((0.0, 8.4, 0.099), None), "upper": ((0.0, 0.0, -0.099), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (6.004, 18.204, 6.003)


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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("WarlordCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    from kit import remake

    _tube, _hoop, _pipe = remake.tube, remake.hoop, remake.pipe

    def tube(q, ch, prof, sides=32, axis=None):
        _tube(q, ch, prof, sides, axis)

    def hoop(q, ch, y0, y1, r0, r1, c=0.16, sides=32, axis=None):
        _hoop(q, ch, y0, y1, r0, r1, c, sides, axis)

    def E2(a):
        return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))

    def yv(y):
        return Vector((0, y, 0))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def around(a, r, y):
        e, t = E2(a)
        return face(e * r + yv(y), t, Y, e)

    for _n, _p, _at, _t in b.nodes:
        _p.bevel = 0
    _mk = b.node

    def _sharp(*a, **k):
        q = _mk(*a, **k)
        q.bevel = 0
        return q

    b.node = _sharp  # every plate here has its own chamfer

    def studs(y, r, n, size=0.22, off=0.0, ch="Gold"):
        for i in range(n):
            e, t = E2(TAU * (i + off) / n)
            spun(p, ch, e * (r - 0.08) + yv(y), e * (r + size * 1.1) + yv(y), [(0, size * 1.1), (0.5, size * 0.9), (1, size * 0.2)], 6)

    def chain(q, pts, r=0.42, th=0.11, ch="Detail"):
        from kit.kit import _curve

        P = _curve([Vector(x) for x in pts], 10)
        d = 0
        last = P[0]
        k = 0
        for c in P[1:]:
            if (c - last).length < r * 1.35:
                continue
            t = (c - last).normalized()
            u = t.orthogonal().normalized()
            v = t.cross(u)
            w_ = u if k % 2 else v
            m = (c + last) / 2
            k += 1
            last = c
            pipe(q, ch, [m + t * math.cos(TAU * i / 8) * r + w_ * math.sin(TAU * i / 8) * r * 0.62 for i in range(7)], th, 4, 1)

    # ---- the mount
    lug(p, (-6, -7.0, 0), (-3.6, -7.0, 0), 3.0)
    spun(p, "Secondary", (-3.8, -7.0, 0), (-2.0, -7.0, 0), [(0, 2.3), (1, 3.0)], 32)
    tr = b.node("trim", (0, 0, 0), None, 0)
    # ---- the breech: a fat bottle of black iron, armored in red plates, with a bronze knob
    spun(p, "Secondary", yv(-16.6), yv(-7.6), [(0, 1.6), (0.04, 2.7), (0.14, 3.35), (0.5, 3.55), (0.86, 3.3), (0.93, 2.7), (1, 2.3)], 40)
    spun(p, "Accent", yv(-18.2), yv(-16.5), [(0, 0.25), (0.08, 0.8), (0.28, 1.15), (0.45, 0.9), (0.55, 0.6), (0.68, 1.5), (0.85, 2.0), (1, 1.8)], 32)
    boltring(p, yv(-16.75), X, Z, 1.55, 8, 0.17, 0, "Gold")
    for i in range(8):
        a = TAU * i / 8
        e, t = E2(a)
        L = [e * 3.0 + yv(-15.6), e * 3.6 + yv(-12.6), e * 3.45 + yv(-9.2)]
        shell(p, "Primary", L, [(0.85, 0.45), (1.28, 0.6), (1.1, 0.5)], e, 0, 1, t, KEEL)
        shell(tr, "Accent", [c - e * 0.14 for c in L], [(1.02, 0.36), (1.45, 0.5), (1.27, 0.4)], e, 0, 1, t, KEEL)
        f = around(a, 4.02, -12.4)
        p.slab("Secondary", f, [(0, -1.2), (0.55, 0), (0, 1.2), (-0.55, 0)], 0.2, 0.05)
        spun(p, "Gold", e * 4.15 + yv(-12.4), e * 4.55 + yv(-12.4), [(0, 0.34), (0.5, 0.28), (1, 0.06)], 8)
    for y, r in ((-16.0, 3.15), (-8.7, 3.55)):
        hoop(p, "Accent", y - 0.45, y + 0.45, 2.4, r + 0.35, 0.2)
        studs(y, r + 0.33, 18, 0.2)
    hoop(p, "Hardware", -7.8, -6.8, 2.0, 3.0, 0.2)
    # ---- the barrel: black cast iron with bronze rings, red veins of light in slots, raised blades of ornament
    tube(p, "Secondary", [(-7.0, 1.6), (-7.0, 2.45), (2.0, 2.3), (2.0, 1.6)])
    for y in (-6.3, -2.2, 1.6):
        hoop(p, "Accent", y - 0.35, y + 0.35, 2.0, 2.78 if y < 0 else 2.7, 0.14)
        studs(y, 2.72 if y < 0 else 2.65, 16, 0.16, 0.5)
    for y in (-5.6, -2.9, -1.5, 0.9):
        hoop(p, "Hardware", y - 0.14, y + 0.14, 2.0, 2.58, 0.06)
    v = b.node("veins", (0, 0, 0), None, 0)
    for i in range(8):
        a = TAU * i / 8
        e, t = E2(a)
        for y0, y1 in ((-5.35, -3.15), (-1.3, 0.7)):
            ym = (y0 + y1) / 2
            v.slab("Glow", around(a, 2.3, ym), [(0, -(y1 - y0) / 2), (0.26, -0.3), (0.12, 0.3), (0, (y1 - y0) / 2), (-0.26, 0.3), (-0.12, -0.3)], 0.14, 0.01)
            for s in (1, -1):
                pipe(p, "Accent", [e * 2.4 + t * s * 0.14 + yv(y0 - 0.1), e * 2.45 + t * s * 0.48 + yv(ym), e * 2.4 + t * s * 0.14 + yv(y1 + 0.1)], 0.11, 6, 4)
        a2 = a + TAU / 16
        e2, t2 = E2(a2)
        p.slab(
            "Primary",
            around(a2, 2.35, -2.2),
            [(-0.42, -3.6), (0.42, -3.6), (0.3, -1.4), (0.5, 0), (0.3, 1.4), (0.42, 3.4), (0, 4.0), (-0.42, 3.4), (-0.3, 1.4), (-0.5, 0), (-0.3, -1.4)],
            0.32,
            0.08,
        )
        for y in (-4.4, -2.2, 0.2):
            p.bolt(around(a2, 2.66, y), 0, 0, 0, 0.17, "Gold")
    # trunnion cheeks: the red saddle with a bronze wheel, on both flanks above and below
    for z in (1, -1):
        for x in (-1, 1):
            a = math.atan2(z, x * 0.9)
            e, t = E2(a)
            L = [e * 3.0 + yv(-7.6), e * 3.55 + yv(-4.4), e * 2.9 + yv(-1.0)]
            shell(p, "Primary", L, [(0.8, 0.5), (1.05, 0.65), (0.45, 0.35)], e, 0, 1, t, KEEL)
            shell(tr, "Accent", [c - e * 0.15 for c in L], [(1.0, 0.4), (1.25, 0.5), (0.6, 0.28)], e, 0, 1, t, KEEL)
            spun(p, "Gold", e * 3.9 + yv(-4.6), e * 4.45 + yv(-4.6), [(0, 0.6), (0.4, 0.55), (0.55, 0.34), (1, 0.18)], 16)
        pipe(p, "Copper", [(2.2, -8.6, z * 3.0), (3.6, -6.0, z * 1.5), (3.3, -2.0, z * 1.2), (2.9, 2.0, z * 1.6), (2.9, 5.6, z * 1.5)], 0.26, 8, 5)
        for y in (-3.6, -0.2, 3.2):
            spun(p, "Accent", (3.2, y - 0.25, z * 1.3), (3.2, y + 0.25, z * 1.3), [(0, 0.42), (0.5, 0.5), (1, 0.42)], 10)
    # the war drum of the gun: a heavy bronze boss on the outer side with the set's blood glass
    G = Vector((3.4, -12.4, 0))
    spun(p, "Secondary", (3.0, -12.4, 0), (4.6, -12.4, 0), [(0, 2.45), (0.7, 2.4), (1, 2.1)], 32)
    spun(p, "Accent", (4.3, -12.4, 0), (4.95, -12.4, 0), [(0, 2.15), (0.5, 2.2), (0.8, 1.95), (1, 1.7)], 32)
    boltring(p, (4.9, -12.4, 0), Y, Z, 1.93, 10, 0.16, 0, "Gold")
    bl = b.node("blood", (0, 0, 0), None, 0)
    spun(bl, "Glow", (4.9, -12.4, 0), (5.45, -12.4, 0), [(0, 1.65), (0.5, 1.5), (1, 0.7)], 32)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        u = Vector((0, math.cos(a), math.sin(a)))
        p.horn("Accent", [Vector((4.9, -12.4, 0)) + u * 2.0, Vector((5.65, -12.4, 0)) + u * 1.2, Vector((5.75, -12.4, 0)) + u * 0.1], [0.34, 0.24, 0.1], 6)
    spun(p, "Gold", (5.6, -12.4, 0), (6.0, -12.4, 0), [(0, 0.45), (0.6, 0.34), (1, 0.1)], 12)

    # ---- the neck: a mane of overlapping red scales that point back
    def mane(y, r, n, w, h, off, lift, ch="Primary"):
        for i in range(n):
            a = TAU * (i + off) / n
            e, t = E2(a)
            d = (-yv(1) + e * lift).normalized()
            o = e * r + yv(y)
            nn = t.cross(d)
            nn = nn if nn.dot(e) > 0 else -nn
            f = face(o, t, d, nn)
            scale(p, ch, f, w, h, 0.34, None)
            tr.slab(
                "Accent",
                f @ Matrix.Translation((0, 0, -0.05)),
                [(x * w * 1.13, y_ * h) for x, y_ in ((-0.5, 0), (0.5, 0), (0.56, 0.57), (0.29, 0.86), (0, 1.07), (-0.29, 0.86), (-0.56, 0.57))],
                0.27,
                0.04,
            )

    tube(p, "Secondary", [(2.0, 1.8), (2.0, 2.9), (7.6, 3.4), (7.6, 1.8)])
    mane(4.0, 2.75, 11, 1.75, 2.7, 0, 0.22)
    mane(5.7, 3.05, 11, 1.95, 3.0, 0.5, 0.24, "Secondary")
    mane(7.6, 3.4, 11, 2.15, 3.1, 0, 0.2)
    hoop(p, "Accent", 1.9, 2.6, 2.0, 3.15, 0.2)
    studs(2.25, 3.1, 16, 0.2)
    # ---- the real muzzle: black iron with bronze rings, its mouth deep in the beast's throat
    tube(p, "Secondary", [(7.0, 1.7), (7.0, 2.5), (8.4, 2.25), (11.6, 2.05), (11.6, 1.7)])
    for y in (8.7, 9.9):
        hoop(p, "Accent", y, y + 0.45, 1.7, 2.42, 0.14)
        studs(y + 0.22, 2.34, 12, 0.14, 0.5)
    tube(p, "Hardware", [(11.4, 1.6), (11.4, 2.3), (11.9, 2.55), (12.9, 2.6), (13.2, 2.35), (13.2, 1.75)])
    tube(p, "Hardware", [(13.1, 1.7), (13.1, 2.45), (13.5, 2.55), (13.85, 2.3), (13.8, 1.7)])
    hoop(p, "Accent", 13.3, 13.5, 2.3, 2.66, 0.06)
    hoop(p, "Accent", 12.0, 12.35, 2.3, 2.75, 0.1)
    boltring(p, yv(13.82), X, Z, 2.05, 10, 0.13, 0, "Gold")
    th = b.node("throat", (0, 0, 0), None, 0)
    tube(th, "Glow", [(13.5, 1.78), (13.4, 1.68), (7.4, 1.35), (7.3, 1.55)], 36)
    spun(th, "Glow", yv(7.3), yv(7.45), [(0, 1.4), (1, 0.2)], 24)
    # the back of the throat: ribs of the gullet around the barrel, with light between them
    tube(th, "Glow", [(8.0, 2.5), (8.0, 2.7), (8.3, 2.6), (8.3, 2.45)], 32)
    for i in range(12):
        e, t = E2(TAU * (i + 0.5) / 12)
        p.horn("Red", [e * 3.25 + yv(7.7), e * 3.05 + yv(9.2), e * 2.4 + yv(10.4)], [0.34, 0.24, 0.06], 5)
    # ---- the head
    H = Vector((0, 8.4, 0))  # the hinge of the jaw

    def jaw(q, s, o, reach):
        P = lambda x, y, z: Vector((x, y, z * s)) - o
        Zs = Vector((0, 0, s))

        def plates(ch, pts, sizes, a=0, c=1, sec=KEEL):
            shell(q, ch, [P(*v) for v in pts], sizes, Zs, a, c, X, sec)

        top = [(0, 7.2, 3.9), (0, 10.2, 4.45), (0, 13.6, 3.5), (0, reach, 2.95)]
        wid = [(3.2, 0.9), (3.0, 1.0), (2.0, 0.85), (1.65, 0.8)]
        for a, c in ((0, 0.31), (0.34, 0.64), (0.67, 1)):
            plates("Primary", top, wid, a, c)
        plates("Accent", [(0, y, z - 0.28) for _, y, z in top], [(w + 0.2, h * 0.72) for w, h in wid])
        # the roof of the mouth: dark ribs
        for k in range(6):
            y = 10.6 + k * (reach - 11.2) / 5.4
            wz = 2.6 - 0.2 * k
            w_ = 2.45 - 0.2 * k
            q.horn("Red", [P(-w_, y, wz - 0.55), P(0, y + 0.25, wz + 0.15), P(w_, y, wz - 0.55)], [0.22, 0.3, 0.22], 6)
        # the ridge: bronze blades that lie back along the snout
        for k, (y, z) in enumerate(((8.6, 5.0), (10.4, 5.25), (12.2, 4.75), (14.0, 4.15))):
            q.horn("Accent", [P(0, y + 0.9, z - 0.35), P(0, y, z + 0.12), P(0, y - 1.15, z + 0.42 - 0.08 * k)], [0.46, 0.32, 0.05], 4, 0.5, X)
        for x in (1, -1):
            # lip: a thick rim along the jaw, and cheek plates above it
            lip = [(x * 3.25, 8.0, 2.1), (x * 3.0, 10.8, 2.45), (x * 2.15, 13.8, 2.0), (x * 1.6, reach - 0.1, 2.05)]
            q.horn("Secondary", [P(*v) for v in lip], [0.6, 0.55, 0.45, 0.42], 8, 0.8, Zs)
            q.horn("Accent", [P(v[0] * 1.09, v[1], v[2] + 0.38) for v in lip], [0.22, 0.22, 0.18, 0.16], 6)
            cheek = [(x * 3.0, 7.0, 3.1), (x * 3.05, 10.0, 3.45), (x * 2.1, 13.0, 2.95)]
            shell(q, "Primary", [P(*v) for v in cheek], [(1.0, 0.55), (0.9, 0.55), (0.45, 0.35)], Vector((x, 0, s * 0.45)), 0, 1, Vector((0, 0, 1)), KEEL)
            for y in (8.4, 10.0, 11.6):
                spun(q, "Gold", P(x * 3.5, y, 3.3 - 0.06 * y + 0.6), P(x * 3.95, y, 3.35 - 0.06 * y + 0.62), [(0, 0.28), (0.5, 0.23), (1, 0.05)], 8)
            # teeth: a great fang near the tip, then smaller ones back to the hinge
            for y, xx, L, r in (
                (reach - 1.0, 1.65, 2.9, 0.5),
                (reach - 2.35, 1.95, 1.35, 0.3),
                (13.2, 2.3, 1.85, 0.38),
                (11.9, 2.65, 1.1, 0.27),
                (10.8, 2.95, 1.4, 0.3),
                (9.7, 3.1, 0.85, 0.22),
            ):
                z0 = 2.15
                q.horn("Ivory", [P(x * xx, y, z0 + 0.1), P(x * (xx + 0.12), y + 0.1, z0 - L * 0.55), P(x * (xx - 0.2), y - 0.3, z0 - L)], [r, r * 0.7, 0.03], 8)
                spun(q, "Accent", P(x * xx, y, z0 + 0.25), P(x * (xx + 0.03), y, z0 - 0.22), [(0, r * 1.25), (0.6, r * 1.3), (1, r * 1.05)], 10)
        for xx in (-0.95, -0.32, 0.32, 0.95):
            q.horn("Ivory", [P(xx, reach - 0.15, 2.2), P(xx, reach + 0.1, 1.55), P(xx * 0.95, reach - 0.1, 1.0 + 0.12 * abs(xx))], [0.27, 0.2, 0.03], 6)
        q.horn("Secondary", [P(-1.65, reach - 0.1, 2.1), P(0, reach + 0.25, 2.35), P(1.65, reach - 0.1, 2.1)], [0.45, 0.5, 0.45], 8)

    up = b.node("upper", (0, 0, 0), None, 0.05)
    jaw(up, 1, Vector((0, 0, 0)), 16.9)
    lo = b.node("jaw", H, None, 0.05)
    jaw(lo, -1, H, 16.0)
    # brow, eyes, nostrils: only the upper jaw has them
    q = up
    for x in (1, -1):
        # a slit eye under a heavy brow
        fe = face((x * 3.62, 9.7, 3.85), (0, 1, -0.22), (0, 0.22, 1), (x, 0, 0))
        q.slab("Hardware", fe, [(-1.15, 0.05), (-0.3, -0.55), (1.2, -0.45), (1.0, 0.2), (-0.4, 0.55)], 0.3, 0.06)
        e_ = b.node(f"eye{'R' if x > 0 else 'L'}", (0, 0, 0), None, 0)
        e_.slab(
            "Glow", face((x * 3.94, 9.7, 3.82), (0, 1, -0.22), (0, 0.22, 1), (x, 0, 0)), [(-0.75, -0.02), (-0.1, -0.3), (0.9, -0.28), (0.2, 0.1)], 0.07, 0.01
        )
        q.horn("Primary", [(x * 3.0, 11.8, 3.9), (x * 3.85, 10.3, 4.45), (x * 3.95, 8.6, 4.75), (x * 3.4, 7.2, 4.7)], [0.3, 0.55, 0.55, 0.4], 6)
        q.horn("Accent", [(x * 3.3, 11.7, 4.15), (x * 4.15, 10.2, 4.8), (x * 4.2, 8.6, 5.1)], [0.14, 0.2, 0.2], 6)
        q.horn("Primary", [(x * 0.75, 14.4, 3.85), (x * 1.15, 15.7, 4.1), (x * 1.45, 16.5, 3.85)], [0.25, 0.62, 0.42], 6)
        q.horn("Accent", [(x * 0.95, 15.3, 4.45), (x * 1.6, 16.3, 4.45), (x * 1.85, 16.55, 3.75)], [0.1, 0.17, 0.08], 6)
        q.slab("Hardware", face((x * 1.55, 16.6, 3.85), (1, -0.3 * x, 0), (0, -0.2, 1), (x * 0.3, 1, 0)), box(-0.28, -0.18, 0.28, 0.18, 0.12), 0.18, 0.03)
    # ---- horns that sweep back from the brow, and their twins under the chin, ringed with bronze
    from kit.kit import _curve

    for s, q in ((1, up), (-1, lo)):
        o = Vector((0, 0, 0)) if s > 0 else H
        for x in (1, -1):
            L = [
                Vector((x * 2.9, 8.6, s * 4.3)),
                Vector((x * 4.1, 6.0, s * 5.2)),
                Vector((x * 4.7, 2.8, s * 5.45)),
                Vector((x * 4.9, -0.2, s * 4.9)),
                Vector((x * 4.6, -2.2, s * 5.5)),
            ]
            q.horn("Ivory", [v - o for v in L], [0.85, 0.72, 0.52, 0.3, 0.04], 8)
            C = _curve(L, 8)
            for k in (0.06, 0.18, 0.31, 0.44, 0.57):
                i = int(k * (len(C) - 1))
                d = (C[i + 1] - C[i]).normalized()
                r = 0.86 - 0.68 * k
                spun(q, "Accent", C[i] - o - d * 0.22, C[i] - o + d * 0.22, [(0, r * 0.95), (0.3, r * 1.14), (0.7, r * 1.14), (1, r * 0.95)], 12)
    # ---- the hinge: a great bronze wheel on each side, and pistons that hold the jaws open
    for x in (1, -1):
        c = Vector((x * 3.0, 8.4, 0))
        spun(p, "Secondary", c, c + X_(x * 1.1), [(0, 2.0), (0.6, 1.95), (1, 1.7)], 32)
        spun(p, "Accent", c + X_(x * 0.95), c + X_(x * 1.45), [(0, 1.75), (0.6, 1.7), (1, 1.4)], 32)
        spun(p, "Primary", c + X_(x * 1.4), c + X_(x * 1.7), [(0, 1.15), (0.6, 1.05), (1, 0.8)], 24)
        spun(p, "Gold", c + X_(x * 1.65), c + X_(x * 2.05), [(0, 0.6), (0.4, 0.55), (1, 0.2)], 6)
        boltring(p, c + X_(x * 1.45), Y, Z, 1.45, 8, 0.15, 0.3, "Gold")
        for s in (1, -1):
            p.piston((x * 3.9, 5.2, s * 1.0), (x * 3.55, 10.4, s * 2.7), 0.36)
            spun(p, "Accent", (x * 3.2, 5.2, s * 1.0), (x * 4.4, 5.2, s * 1.0), [(0, 0.5), (1, 0.5)], 10)
    # chains that hang from the breech band to the neck, above and below
    for z in (1, -1):
        chain(p, [(3.0, -8.7, z * 2.8), (4.1, -5.4, z * 2.1), (4.3, -2.0, z * 1.95), (3.9, 1.0, z * 2.3), (2.9, 2.3, z * 2.2)])
    b.spots["hinge"] = list(H)
    chips(p, 14, 11, "Primary", 0.9)
    b.shine = dict(
        Primary=(0.35, 0.34),
        Secondary=(0.7, 0.4),
        Accent=(0.85, 0.34),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.5),
        Gold=(0.92, 0.26),
        Ivory=(0.1, 0.45),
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
