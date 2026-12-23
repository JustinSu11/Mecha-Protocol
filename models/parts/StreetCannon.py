"""Street cannon, "Block Party". A hot rod gun: a supercharged V8 is the breech, its chrome headers run along the barrel. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Street"
PAINTS = {
    "Primary": "#5b1aa0",
    "Secondary": "#33323c",
    "Accent": "#f4580c",
    "Hardware": "#17171a",
    "Detail": "#d3d7dc",
    "Copper": "#d9893c",
    "Red": "#d21f26",
    "Gold": "#ffc013",
    "Ivory": "#eee8d6",
}
MESHES = {
    "Detail.HaloA": [("rotA", ("Gold", "Hardware", "Secondary"))],
    "Detail.HaloB": [("rotB", ("Gold", "Hardware", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Hardware", "Primary", "Secondary"))],
    "Accent": [("*", ("Gold", "Accent", "Ivory", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad6bad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.933, 18.004, 5.785)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The neon tubes are violet, and the rest is fire.
    tube_ = abs(points[:, 2]) > 3.3
    base = base * np.where(tube_[:, None], (0.75, 0.35, 1), (1, 0.55, 0.08))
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
    b = Remake("StreetCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    P = lambda a, r, y: E2(a)[0] * r + yv(y)  # a: 0 = +x, pi/2 = +z

    def plate(q, ch, c, u, v, n, outline, depth=0.2, ch_=0.05):
        q.slab(ch, face(Vector(c), Vector(u), Vector(v), Vector(n)), outline, depth, ch_)

    def disc(q, ch, at, y0, y1, r0, r1, c=0.15, s=40):
        tube(q, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], s, Matrix.Translation(at))

    VY0, VY1 = -13.4, -3.4
    BANK = math.radians(60)
    # ---------- the mount: a chrome engine stand bolted to the mech
    lug(p, (-5.7, -8.4, 0), (-2.9, -8.4, 0), 2.9)
    plate(p, "Hardware", (-3.2, -8.4, 0), yv(1), Z, X, box(-3.8, -2.2, 3.8, 2.2, 0.9), 0.8, 0.2)
    # ---------- the crankcase and the two banks of the V
    disc(p, "Secondary", (0, 0, 0), VY0, VY1, 1.2, 2.55, 0.3, 8)
    disc(p, "Hardware", (0, 0, 0), VY0 - 0.5, VY0 + 0.1, 1.2, 2.85, 0.12)
    disc(p, "Hardware", (0, 0, 0), VY1 - 0.1, VY1 + 0.4, 1.2, 2.85, 0.12)
    for s in (1, -1):
        a = s * BANK
        e, t = E2(a)
        Ln = VY1 - VY0
        mid = (VY0 + VY1) / 2
        fr = lambda r: e * r + yv(mid)

        def block(ch, r0, r1, half, y_in=0.0, cut=0.4, ch_=0.14):  # a box along the bank axis: half wide across, from r0 to r1
            plate(p, ch, fr(r0), yv(1), t, e, box(-Ln / 2 + y_in, -half, Ln / 2 - y_in, half, cut), r1 - r0, ch_)

        block("Secondary", 1.4, 3.3, 1.85)
        block("Hardware", 3.3, 3.55, 2.0, -0.1, 0.3, 0.06)
        block("Hardware", 3.55, 4.35, 1.8, 0.1, 0.35)
        block("Hardware", 4.35, 4.55, 1.85, 0.2, 0.3, 0.05)
        block("Primary", 4.55, 5.35, 1.55, 0.45, 0.7, 0.3)
        for k in (-0.8, 0, 0.8):
            plate(p, "Detail", fr(5.3) + t * k, yv(1), t, e, box(-Ln / 2 + 1.0, -0.16, Ln / 2 - 1.0, 0.16, 0.1), 0.34, 0.08)
        for i in range(5):
            y = VY0 + 1.0 + i * (Ln - 2.0) / 4
            for k in (-1.3, 1.3):
                p.bolt(face(e * 5.33 + yv(y) + t * k, t, yv(1), e), 0, 0, 0, 0.2)
        for i in range(4):  # head fins and plug wires on both sides of the head
            y = VY0 + 1.35 + i * (Ln - 2.7) / 3
            for d in (1, -1):
                for r in (3.8, 4.1):
                    plate(p, "Detail", e * r + yv(y) + t * d * 1.78, yv(1), e, t * d, box(-0.85, -0.07, 0.85, 0.07, 0.03), 0.14, 0.02)
                spun(
                    p, "Ivory", e * 3.0 + yv(y + 0.5) + t * d * 1.8, e * 3.0 + yv(y + 0.5) + t * d * 2.35, [(0, 0.26), (0.6, 0.26), (0.65, 0.18), (1, 0.16)], 8
                )
        pipe(p, "Red", [e * 5.65 + yv(VY0 + 0.6) - t * s * 0.7, e * 5.65 + yv(VY1 - 1.2) - t * s * 0.7], 0.13, 8, 1)
        for y in (VY0, VY1):
            plate(p, "Accent", e * 2.0 + yv(y + (-0.25 if y == VY0 else 0.05)), t, e, (0, 1, 0), box(-1.4, 0, 1.4, 1.5, 0.4), 0.2, 0.05)
    # ---------- the blower in the valley: a case with a window, two lobed rotors turning in it, a finned manifold under it
    BY0, BY1 = -12.6, -4.6
    plate(p, "Secondary", (2.2, -8.6, 0), yv(1), Z, X, box(-4.2, -2.1, 4.2, 2.1, 0.5), 0.75, 0.15)
    for z in (-1.55, -0.55, 0.55, 1.55):
        plate(p, "Detail", (2.45, -8.6, z * 1.25), yv(1), Z, X, box(-4.0, -0.14, 4.0, 0.14, 0.08), 0.35, 0.05)
    plate(p, "Detail", (2.9, -8.6, 0), yv(1), Z, X, box(-4.0, -2.15, 4.0, 2.15, 0.5), 0.4, 0.1)
    for z in (1, -1):
        plate(p, "Hardware", (4.15, -8.6, z * 2.0), yv(1), X, Z * 1 if False else (0, 0, z), box(-4.0, -1.0, 4.0, 1.25, 0.35), 0.55, 0.18)
        for k in range(7):
            plate(p, "Detail", (4.25, -11.5 + k * 0.97, z * 2.55), X, yv(1), (0, 0, z), box(-0.85, -0.16, 0.95, 0.16, 0.08), 0.18, 0.04)
    for y in (BY0, BY1):
        d = 1 if y == BY1 else -1
        plate(
            p,
            "Hardware",
            (4.05, y - d * 0.5, 0),
            X,
            Z,
            (0, d, 0),
            [(-1.15, -2.55), (0.9, -2.55), (1.65, -1.6), (1.65, 1.6), (0.9, 2.55), (-1.15, 2.55)],
            0.75,
            0.2,
        )
        for x, z in ((3.2, -1.9), (3.2, 1.9), (5.2, -1.3), (5.2, 1.3), (4.6, -2.0), (4.6, 2.0)):
            p.bolt(face(Vector((x, y + d * 0.26, z)), X, Z, (0, d, 0)), 0, 0, 0, 0.2)
    # window frame in gold, with two slim bars
    for z in (1.78, -1.78):
        plate(p, "Gold", (5.45, -8.6, z), yv(1), Z, X, box(-3.6, -0.28, 3.6, 0.28, 0.1), 0.3, 0.08)
    for y in (-12.0, -8.6, -5.2):
        plate(p, "Gold", (5.45, y, 0), yv(1), Z, X, box(-0.24, -1.7, 0.24, 1.7, 0.08), 0.28, 0.07)
    for y in (-12.0, -10.3, -8.6, -6.9, -5.2):
        for z in (1.78, -1.78):
            p.bolt(face(Vector((5.75, y, z)), yv(1), Z, X), 0, 0, 0, 0.17)
    gl = b.node("intake")
    plate(gl, "Glow", (3.32, -8.6, 0), yv(1), Z, X, box(-3.55, -1.65, 3.55, 1.65, 0.4), 0.08, 0.02)
    for k, (name, z) in enumerate((("rotA", 0.82), ("rotB", -0.82))):
        q = b.node(name, (4.3, -8.6, z))
        for j in range(8):  # a twisted three lobe rotor, cut in slices
            y0, y1 = -3.45 + j * 0.86, -3.45 + (j + 1) * 0.86
            rings = []
            for y, tw in ((y0 + 0.03, j * 0.22), (y1 - 0.03, (j + 1) * 0.22)):
                rings.append(
                    [
                        (
                            math.cos(a) * (0.2 + 0.42 * max(0, math.cos(3 * (a - tw * (1 if k == 0 else -1) - k * 1.05))) ** 1.3),
                            y,
                            math.sin(a) * (0.2 + 0.42 * max(0, math.cos(3 * (a - tw * (1 if k == 0 else -1) - k * 1.05))) ** 1.3),
                        )
                        for a in [TAU * i / 30 for i in range(30)]
                    ]
                )
            q.loft("Secondary" if j % 2 else "Hardware", F, rings)
        spun(q, "Gold", yv(-3.75), yv(3.75), [(0, 0.22), (1, 0.22)], 10)
    # three butterfly stacks on the front of the blower, above and below the pulley
    for z in (1.75, -1.75):
        for x in (3.3, 4.6):
            spun(p, "Detail", (x, BY1 + 0.4, z), (x, BY1 + 1.5, z * 1.1), [(0, 0.45), (0.6, 0.5), (1, 0.72), (1, 0.58), (0.6, 0.36)], 24)
            spun(p, "Gold", (x, BY1 + 0.9, z * 1.04), (x, BY1 + 1.1, z * 1.06), [(0, 0.6), (1, 0.6)], 16)
    fy_ = b.node("flaps")
    for z in (1.75, -1.75):
        for x in (3.3, 4.6):
            spun(fy_, "Glow", (x, BY1 + 1.2, z * 1.07), (x, BY1 + 1.28, z * 1.08), [(0, 0.46), (1, 0.44)], 20)
    # ---------- the belt drive on the face of the engine
    PY = -3.2
    pa = b.node("pulA", (0, PY, 0))
    pb = b.node("pulB", (4.35, PY, 0))

    def pulley(q, r, n, ch):
        q.loop("Detail", [(math.cos(TAU * i / 40) * r, -0.42, math.sin(TAU * i / 40) * r) for i in range(40)], 0.12, 8)
        q.loop("Detail", [(math.cos(TAU * i / 40) * r, 0.42, math.sin(TAU * i / 40) * r) for i in range(40)], 0.12, 8)
        tube(q, ch, [(-0.4, r - 0.45), (-0.4, r - 0.05), (0.4, r - 0.05), (0.4, r - 0.45)], 40)
        for i in range(n):
            a = TAU * i / n
            e, t = E2(a)
            plate(q, ch, (0, -0.15, 0), t, e, Y, box(-0.2, 0.3, 0.2, r - 0.35, 0.05), 0.4, 0.05)
        spun(q, "Gold", yv(-0.45), yv(0.65), [(0, 0.55), (0.5, 0.55), (0.55, 0.4), (1, 0.25)], 6)

    pulley(pb, 1.3, 5, "Gold")
    spun(p, "Hardware", (4.35, BY1, 0), (4.35, PY, 0), [(0, 0.6), (1, 0.5)], 16)
    tube(pa, "Secondary", [(-0.4, 2.0), (-0.4, 2.45), (0.4, 2.45), (0.4, 2.0)], 40)
    for y in (-0.45, 0.45):
        pa.loop("Detail", [(math.cos(TAU * i / 48) * 2.5, y, math.sin(TAU * i / 48) * 2.5) for i in range(48)], 0.12, 8)
    for i in range(8):
        a = TAU * i / 8
        pa.bolt(face(P(a, 2.22, 0.42), E2(a)[1], E2(a)[0], Y), 0, 0, 0, 0.2)
    # ---------- the barrel: candy purple, chrome bands, flames painted on it in raised metal
    tube(p, "Secondary", [(-3.0, 1.0), (-3.0, 2.15), (-1.6, 2.15), (-1.6, 1.0)], 32)
    tube(p, "Primary", [(-2.0, 1.2), (-2.0, 2.3), (6.8, 2.2), (7.2, 1.9), (13.8, 1.75), (13.8, 1.2)], 48)
    for y, r in ((-1.2, 2.5), (6.9, 2.5), (11.2, 2.15), (13.6, 2.2)):
        hoop(p, "Detail", y - 0.3, y + 0.3, 1.6, r, 0.12, 48)
    for y, r in ((7.55, 2.2), (10.6, 2.05)):
        hoop(p, "Hardware", y - 0.15, y + 0.15, 1.5, r, 0.05, 40)

    def flame(y0, a, L, r0, w, ch, out, wig):
        pts, ws, wd = [], [], []
        for k in range(11):
            u = k / 10
            an = a + wig * math.sin(u * 5.2) * u
            e, t = E2(an)
            y = y0 + L * u
            rr = (2.3 - 0.1 * (y + 2) / 8.8 if y < 6.8 else 1.85 - 0.1 * (y - 7) / 6.8) + out
            pts.append(e * rr + yv(y))
            ws.append(w * (1 - u) ** 0.8 + 0.06)
            wd.append(t)
        p.bent(ch, pts, ws, 0.14, wd, 0.04)

    for i in range(10):
        a = TAU * i / 10 + 0.1
        L = 7.6 if i % 2 == 0 else 4.6
        flame(-0.9, a, L, 2.3, 1.45, "Accent", 0.03, 0.22 * (1 if i % 2 else -1))
        flame(-0.9, a, L * 0.62, 2.3, 0.8, "Gold", 0.1, 0.2 * (1 if i % 2 else -1))
    for i in range(8):  # flames lick back from the front band too
        a = TAU * i / 8
        flame(7.3, a, 2.9 if i % 2 else 1.8, 1.9, 0.9, "Gold" if i % 2 else "Accent", 0.05, 0.15)
    for i in range(16):
        a = TAU * i / 16
        p.rivet(face(P(a, 2.48, 6.9), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.16)
        p.rivet(face(P(a, 2.48, -1.2), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.16)
    # the muzzle: a fat chrome exhaust tip with slots, rolled lip and a black bore
    tube(
        p,
        "Detail",
        [(13.7, 1.2), (13.7, 1.95), (14.6, 2.0), (15.2, 2.9), (17.2, 3.15), (17.6, 3.35), (18.0, 3.1), (18.0, 2.6), (17.4, 2.45), (15.4, 2.2), (15.2, 1.2)],
        48,
    )
    tube(p, "Hardware", [(9.0, 0.2), (9.0, 1.15), (15.3, 1.25), (16.8, 2.35), (16.8, 2.1), (15.6, 1.0), (9.4, 1.0), (9.4, 0.2)], 36)
    for i in range(10):
        a = TAU * i / 10
        e, t = E2(a)
        plate(p, "Hardware", e * 2.93 + yv(16.25), t, yv(1), e, box(-0.3, -0.75, 0.3, 0.75, 0.28), 0.22, 0.05)
        plate(p, "Accent", e * 3.0 + yv(15.45), t, yv(1), e, box(-0.55, -0.15, 0.55, 0.15, 0.1), 0.2, 0.04)
    for y in (15.25, 17.15):
        hoop(p, "Primary", y - 0.2, y + 0.2, 2.7, 3.3 if y > 16 else 3.15, 0.08, 48)
    # ---------- the headers: four chrome pipes from each bank, forward along the barrel, their ends flared out
    tips = []
    for s in (1, -1):
        for i, (ang, y_end) in enumerate(((132, 2.0), (108, 5.0), (84, 8.0), (60, 11.0))):
            a = math.radians(ang) * s
            y_start = VY0 + 1.5 + (3 - i) * 2.45
            e1 = E2(s * BANK)[0]
            t1 = E2(s * BANK)[1] * s
            start = e1 * 3.6 + t1 * 1.8 + yv(y_start)
            mid = P(a, 4.45 if i < 3 else 5.0, y_start + 1.6)
            run = P(a, 3.55 + 0.12 * i, min(-0.4, y_start + 4.5) if i < 3 else -2.6)
            pts = [start, start + t1 * 0.9 + e1 * 0.2 + yv(0.5), mid]
            if i == 3:
                pts += [P(a, 5.2, -5.0), P(a, 4.9, -2.0), P(a, 4.0, 1.5)]
            else:
                pts += [P(a, 4.0, y_start + 4.2)] if y_start + 4.2 < -1 else []
            pts += [P(a, 3.5, max(y_start + 5.5, y_end - 4.0)), P(a, 3.75, y_end - 2.0), P(a, 4.55, y_end - 0.5), P(a, 5.25, y_end)]
            path = pipe(p, "Detail", pts, 0.52, 14, 6)
            d = (path[-1] - path[-4]).normalized()
            c = path[-1]
            spun(p, "Detail", c - d * 0.5, c + d * 0.25, [(0, 0.55), (0.5, 0.68), (0.9, 0.74), (1, 0.7), (1, 0.5), (0.5, 0.45)], 20)
            spun(p, "Hardware", c - d * 0.1, c + d * 0.1, [(0, 0.5), (1, 0.49)], 16)
            tips.append([list(c + d * 0.2), list(d)])
            spun(p, "Gold", start - t1 * 0.2, start + t1 * 0.45, [(0, 0.75), (0.7, 0.75), (1, 0.6)], 6)
        for y in (-0.2,):  # the clamp that holds the pipes to the barrel
            for ang in (108, 84):
                a = math.radians(ang) * s
                pipe(p, "Secondary", [P(a, 2.2, y), P(a, 3.3, y)], 0.22, 8, 1)
            arc_pts = [P(math.radians(ang) * s, 3.45, y) for ang in (140, 128, 116, 104, 92, 80, 68, 56)]
            pipe(p, "Hardware", arc_pts, 0.2, 8, 2)
    # ---------- the back end: bell housing, ring gear, a shifter with a ball, tail lights
    spun(p, "Detail", yv(VY0 - 0.4), yv(-15.8), [(0, 3.0), (0.3, 3.0), (0.55, 2.4), (1, 1.9)], 40)
    for i in range(8):
        a = TAU * i / 8 + 0.4
        p.bolt(face(P(a, 2.55, VY0 - 0.55), E2(a)[1], E2(a)[0], -Vector(Y)), 0, 0, 0, 0.25)
    rg = b.node("gear", (0, -16.2, 0))
    tube(rg, "Secondary", [(-0.35, 1.5), (-0.35, 2.75), (0.35, 2.75), (0.35, 1.5)], 40)
    for i in range(30):
        a = TAU * i / 30
        e, t = E2(a)
        plate(rg, "Gold", e * 2.7 - yv(0.3), t, yv(1), e, box(-0.16, 0, 0.16, 0.6, 0.05), 0.4, 0.05)
    for i in range(6):
        a = TAU * i / 6
        e, t = E2(a)
        spun(rg, "Hardware", e * 2.1 + yv(-0.45), e * 2.1 - yv(0.3), [(0, 0.36), (1, 0.36)], 12)
    spun(p, "Primary", yv(-16.5), yv(-17.6), [(0, 1.75), (0.5, 1.75), (0.8, 1.35), (1, 0.7)], 32)
    spun(p, "Gold", yv(-17.5), yv(-18.0), [(0, 0.6), (0.6, 0.55), (1, 0.3)], 6)
    p.horn("Detail", [(1.3, -15.3, 0), (2.9, -15.6, 0), (4.0, -16.6, 0), (4.7, -17.0, 0)], [0.34, 0.3, 0.26, 0.24], 10)
    spun(p, "Hardware", (2.0, -15.3, 0), (2.9, -15.7, 0), [(0, 0.7), (0.5, 0.55), (1, 0.35)], 16)
    spun(p, "Ivory", (4.4, -16.9, 0), (5.7, -17.3, 0), [(0, 0.35), (0.2, 0.72), (0.45, 0.85), (0.75, 0.72), (1, 0.25)], 24)
    for s in (1, -1):
        for x in (-0.0,):
            spun(p, "Detail", (x, -15.6, s * 2.45), (x, -16.5, s * 2.75), [(0, 0.55), (0.6, 0.8), (1, 0.8), (1, 0.66)], 20)
    tl = b.node("tail")
    for s in (1, -1):
        spun(tl, "Glow", (0, -16.42, s * 2.72), (0, -16.68, s * 2.8), [(0, 0.66), (0.6, 0.55), (1, 0.2)], 20)
    # neon tubes along the edges of both valve covers
    ne = b.node("neon")
    for s_ in (1, -1):
        e, t = E2(s_ * BANK)
        for d in (1, -1):
            c = e * 5.3 + t * d * 1.72
            pipe(ne, "Glow", [c + yv(VY0 + 0.9), c + yv(VY1 - 0.9)], 0.17, 10, 1)
            for y in (VY0 + 0.8, VY1 - 0.8):
                spun(p, "Hardware", c + yv(y - 0.22), c + yv(y + 0.22), [(0, 0.28), (1, 0.28)], 10)
    b.spots["tips"] = tips
    b.spots["belt"] = [[0, PY, 0, 2.65], [4.35, PY, 0, 1.48]]
    chips(p, 18, 3, "Primary", 0.7)
    b.shine = dict(
        Primary=(0.55, 0.22),
        Secondary=(0.6, 0.4),
        Accent=(0.35, 0.3),
        Detail=(0.96, 0.16),
        Copper=(0.95, 0.24),
        Red=(0.2, 0.35),
        Gold=(0.7, 0.24),
        Ivory=(0.1, 0.25),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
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
