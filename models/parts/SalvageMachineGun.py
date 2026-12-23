"""Salvage machine gun, "Nail Gun". A giant gas nailer: a combustion chamber with a blue spark, two coils of nails, two driver noses. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Salvage"
PAINTS = {
    "Primary": "#f4b30d",
    "Secondary": "#1b62c9",
    "Accent": "#ee5a14",
    "Hardware": "#16171a",
    "Detail": "#c2c7ca",
    "Copper": "#d98945",
    "Red": "#cc2a1c",
    "Gold": "#f2c23a",
    "Ivory": "#e9e6da",
    "Foam": "#2b2d31",
}
MESHES = {
    "Detail.HaloA": [("fan", ("Copper", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary", "Accent", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Copper", "Red"))],
    "Secondary": [("*", ("Gold", "Secondary", "Foam"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"noseB": ((0.0, -0.28, 0.0), (0.0, -0.0, 0.0)), "noseA": ((0.0, -0.102, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (3.854, 14.006, 4.206)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("gas",)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))

    # The burning gas is white-hot in the middle of the window and deep blue at its edge.
    def shown(*c):
        s = np.array(c) / 255 / 2.6 + 55 / 255
        return ((s + 0.055) / 1.055) ** 2.4 / 0.4165

    far = np.hypot(points[:, 1] + 7.8, points[:, 2])
    stops = np.array([shown(255, 255, 255), shown(230, 248, 255), shown(70, 165, 255), shown(16, 64, 225), shown(6, 22, 120)])
    return np.stack([np.interp(far, [0.3, 0.5, 0.85, 1.4, 2.0], stops[:, i]) for i in range(3)], axis=1)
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
    b = Remake("SalvageMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    rr = random.Random(9)

    def xf(x, y, z, s=1):
        return frame((x, y, z), (0, s, 0), (0, 0, 1))

    def ring_bolts(q, y, r, n, size=0.14, a0=0.0, d=1):
        for i in range(n):
            e, t = E2(TAU * i / n + a0)
            q.bolt(face(e * r + yv(y), e.cross(yv(d)), e, yv(d)), 0, 0, 0, size)

    # ---- the combustion chamber: a fat glass drum between two finned heads, held by tie rods. y -11.4 .. -3.6
    G0, G1, R = -10.6, -5.0, 2.45

    def fins(y0, y1, n, r0, r1, ch="Detail"):
        spun(p, "Hardware", yv(y0), yv(y1), [(0, r0), (1, r0)], 36)
        for i in range(n):
            y = y0 + (i + 0.25) * (y1 - y0) / n
            hoop(p, ch, y, y + (y1 - y0) / n * 0.45, r0 - 0.1, r1, 0.06, 40)

    # rear head: fins, a cap with the fuel valve, orange end
    fins(-12.6, G0 - 0.5, 4, 1.7, 2.35)
    p.slab("Primary", frame((0, G0, 0), Z, X), box(-2.5, -2.5, 2.5, 2.5, 1.05), 0.6, 0.14)
    p.slab("Primary", frame((0, G1 + 0.6, 0), Z, X), box(-2.6, -2.6, 2.6, 2.6, 1.1), 0.6, 0.14)
    p.slab("Accent", frame((0, -12.55, 0), Z, X), box(-1.7, -1.7, 1.7, 1.7, 0.7), 0.5, 0.12)
    spun(p, "Hardware", yv(-12.9), yv(-13.5), [(0, 1.2), (0.6, 1.2), (1, 0.9)], 24)
    spun(p, "Detail", yv(-13.4), yv(-13.95), [(0, 0.5), (0.8, 0.5), (1, 0.3)], 8)
    for sx in (1, -1):
        for sz in (1, -1):
            p.bolt(face((sx * 1.15, -13.05, sz * 1.15), Z, X, (0, -1, 0)), 0, 0, 0, 0.22)
    for y, d in ((G0, -1), (G1 + 0.6, 1)):
        for sx in (1, -1):
            for sz in (1, -1):
                p.bolt(face((sx * 1.8, y if d < 0 else y, sz * 1.8), Z, X, (0, d, 0)), 0, 0, 0, 0.24)
    # glass rims and four tie rods, placed at the corners so the window stays open
    for y in (G0, G1 - 0.35):
        hoop(p, "Hardware", y, y + 0.35, R - 0.35, R + 0.2, 0.08, 48)
        hoop(p, "Gold", y + (0.35 if y == G0 else -0.1), y + (0.45 if y == G0 else 0), R - 0.2, R + 0.06, 0.02, 48)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e, t = E2(a)
        spun(p, "Detail", e * 2.8 + yv(G0 - 0.2), e * 2.8 + yv(G1 + 0.5), [(0, 0.2), (1, 0.2)], 12)
        for y in (G0 + 0.05, G1 + 0.15):
            spun(p, "Hardware", e * 2.8 + yv(y), e * 2.8 + yv(y + 0.4), [(0, 0.34), (1, 0.34)], 6)
        spun(
            p,
            "Blue" if False else "Secondary",
            e * 2.8 + yv((G0 + G1) / 2 - 0.9),
            e * 2.8 + yv((G0 + G1) / 2 + 0.9),
            [(0, 0.24), (0.08, 0.36), (0.92, 0.36), (1, 0.24)],
            12,
        )
    hoop(p, "Hardware", -7.95, -7.65, R - 0.02, R + 0.1, 0.03, 48)
    # a dark liner behind the glass, with copper ribs, so the flame has something to stand against
    arc(p, "Hardware", along(yv(G0 + 0.3), yv(G1 - 0.3)), R - 0.28, R - 0.05, -1.5, 1.5, 0, G1 - G0 - 0.6, 0.03, 30)
    for a in (-1.0, -0.35, 0.35, 1.0):
        pipe(p, "Copper", [Vector((-math.cos(a) * (R - 0.32), y, math.sin(a) * (R - 0.32))) for y in (G0 + 0.4, G1 - 0.4)], 0.1, 8, 1)
    # the outside of the liner, towards the mech: armor straps, a rating plate and vents
    for y in (-9.6, -6.0):
        arc(p, "Primary", along(yv(y), yv(y + 0.55)), R - 0.06, R + 0.12, -1.3, 1.3, 0, 0.55, 0.05, 20)
    label(p, face((-R - 0.02, -7.8, 0.0), (0, -1, 0), Z, (-1, 0, 0)), 1.9, 1.5, "Gold", 4, 6)
    for s in (1, -1):
        stripes(
            p, face((-R * 0.82, -7.8, s * R * 0.62), (0, -1, 0), Vector((s * 0.62, 0, 0.82)), Vector((-0.82, 0, s * 0.62))), 2.6, 0.8, 6, "Accent", "Hardware"
        )
    # inside the glass: the fan of a gas nailer, the piston face, and two spark plugs that meet in the middle
    f = b.node("fan", (0, G0 + 0.9, 0), None, 0.02)
    spun(f, "Copper", yv(-0.35), yv(0.35), [(0, 0.35), (0.5, 0.55), (1, 0.3)], 16)
    for i in range(5):
        a = TAU * i / 5
        e, t = E2(a)
        f.bent("Secondary", [e * 0.4, e * 1.25 + yv(0.12), e * 2.05 + yv(0.25)], [0.45, 0.95, 0.75], 0.09, t + yv(0.7), 0.02)
    spun(p, "Secondary", yv(G1 - 0.9), yv(G1 - 0.45), [(0, 1.7), (0.3, 2.0), (1, 2.0)], 36)
    hoop(p, "Hardware", G1 - 0.8, G1 - 0.65, 1.9, 2.1, 0.02, 36)
    for s in (1, -1):
        y = -7.8
        spun(p, "Hardware", (0, y, s * R), (0, y, s * 1.9), [(0, 0.6), (1, 0.5)], 6)
        spun(p, "Ivory", (0, y, s * 1.9), (0, y, s * 0.75), [(0, 0.38), (0.2, 0.45), (0.3, 0.32), (0.45, 0.42), (0.55, 0.3), (0.7, 0.38), (1, 0.18)], 16)
        spun(p, "Detail", (0, y, s * 0.75), (0, y, s * 0.28), [(0, 0.13), (1, 0.08)], 8)
        spun(p, "Gold", (0, y, s * R), (0, y, s * (R + 0.45)), [(0, 0.75), (0.6, 0.75), (1, 0.55)], 8)
        spun(p, "Hardware", (0, y, s * (R + 0.4)), (0, y, s * (R + 0.85)), [(0, 0.34), (1, 0.3)], 10)
        braid(p, [(0, y, s * (R + 0.8)), (0.5, y + 0.9, s * 3.6), (1.6, y + 2.6, s * 3.2), (1.5, y + 4.2, s * 2.0)], 0.14, "Red")
    g = b.node("gas", (0, 0, 0), None, 0)
    tube(g, "Glow", [(G0 + 0.4, R - 0.42), (G0 + 0.4, R - 0.4), (G1 - 0.4, R - 0.4), (G1 - 0.4, R - 0.42)], 56)
    k = b.node("spark", (0, -7.8, 0), None, 0)
    k.ball("Glow", (0, 0, 0), 0.34, 14)

    # ---- the driver housing: a yellow casting with the piston cylinder, the mech's bearing and an exhaust louvre
    lug(p, (-4, -2.6, 0), (-2.4, -2.6, 0), 2.1)
    spun(p, "Hardware", (-2.6, -2.6, 0), (-1.2, -2.6, 0), [(0, 1.6), (1, 1.8)], 32)

    def body(y, d, x0, x1, z, cut, ch, depth):
        p.slab(ch, frame((0, y, 0), Z, X), box(-z, x0, z, x1, cut), depth, 0.16)

    body(-4.4, 0, -1.9, 1.5, 2.3, 0.8, "Primary", 4.2)
    body(-4.5, 0, -2.05, 1.65, 2.45, 0.85, "Hardware", 0.45)
    body(-0.55, 0, -2.05, 1.65, 2.45, 0.85, "Hardware", 0.55)
    f_ = xf(1.45, -2.3, 0)
    p.slab("Hardware", f_, box(-1.55, -1.5, 1.55, 1.5, 0.4), 0.3, 0.08)
    for i in range(5):
        p.slab("Detail", f_ @ Matrix.Translation((0, -1.0 + i * 0.5, 0.28)), box(-1.25, -0.13, 1.25, 0.13, 0.05), 0.16, 0.04)
    for sy in (1, -1):
        for sz in (1, -1):
            p.bolt(f_, sy * 1.3, sz * 1.28, 0.3, 0.17)
    for s in (1, -1):
        stripes(p, frame((0.0, -2.4, s * 2.3), Y, X) if s < 0 else frame((-0.1, -2.4, s * 2.3), Y, -Vector(X)), 3.2, 1.6, 6, "Primary", "Hardware")
        spun(
            p, "Secondary", (-1.6, -4.2, s * 2.45), (-1.6, -0.2, s * 2.45), [(0, 0.45), (0.06, 0.7), (0.85, 0.72), (0.92, 0.5), (1, 0.3)], 20
        )  # fuel cells, one above and one below
        for y in (-3.4, -1.3):
            tube(p, "Hardware", [(y, 0.7), (y, 0.84), (y + 0.35, 0.84), (y + 0.35, 0.7)], 24, Matrix.Translation((-1.6, 0, s * 2.45)))
        tube(p, "Ivory", [(-2.75, 0.68), (-2.75, 0.76), (-1.85, 0.76), (-1.85, 0.68)], 24, Matrix.Translation((-1.6, 0, s * 2.45)))
        spun(p, "Red", (-1.6, -0.25, s * 2.45), (-1.6, 0.4, s * 2.45), [(0, 0.3), (0.6, 0.3), (1, 0.16)], 8)
        pipe(p, "Copper", [(-1.6, 0.35, s * 2.45), (-1.4, 1.0, s * 2.3), (-0.8, 1.2, s * 1.8), (-0.4, 0.9, s * 1.3)], 0.14, 8, 4)

    # ---- the two drivers: thin square noses, each fed by its own coil, with a sprung safety foot at the mouth
    body(-0.1, 0, -1.3, 1.3, 2.0, 0.6, "Detail", 0.7)
    for s in (1, -1):
        z = s * 1.05
        n = b.node(f"nose{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0.03)
        p.slab("Primary", frame((0, 0.5, z), Z, X), box(-0.9, -1.0, 0.9, 1.0, 0.35), 3.6, 0.12)
        p.slab("Hardware", frame((0, 4.0, z), Z, X), box(-0.98, -1.1, 0.98, 1.1, 0.4), 0.6, 0.1)
        p.slab("Hardware", frame((0, 4.6, z), Z, X), box(-0.56, -0.62, 0.56, 0.62, 0.2), 6.6, 0.08)
        for y in (5.3, 7.2, 9.1, 10.6):
            p.slab("Detail", frame((0, y, z), Z, X), box(-0.7, -0.78, 0.7, 0.78, 0.28), 0.42, 0.08)
            p.bolt(face((0.78, y + 0.21, z), Y, Z, X), 0, 0, 0, 0.15)
        p.slab("Accent", frame((0, 7.95, z), Z, X), box(-0.66, -0.74, 0.66, 0.74, 0.25), 0.8, 0.08)
        for i in range(5):
            p.slab("Foam", xf(0.6, 5.95 + i * 0.24, z), box(-0.07, -0.42, 0.07, 0.42), 0.07, 0.02)
        spring(p, (0, 4.7, z + s * 0.85), (0, 8.6, z + s * 0.85), 0.26, 10, 0.075, "Detail", "Hardware")
        # the foot moves on two rods
        for k_ in (1, -1):
            spun(n, "Detail", (k_ * 0.66, 8.6, z + s * 0.2), (k_ * 0.66, 12.6, z + s * 0.2), [(0, 0.13), (1, 0.13)], 10)
        n.slab("Primary", frame((0, 8.55, z + s * 0.85), Z, X), box(-0.3, -0.55, 0.3, 0.55, 0.12), 0.45, 0.06)
        spun(n, "Detail", (0, 8.7, z + s * 0.85), (0, 11.4, z + s * 0.85), [(0, 0.16), (1, 0.16)], 10)
        n.slab("Accent", frame((0, 11.3, z), Z, X), box(-0.82, -0.92, 0.82, 0.92, 0.3), 0.9, 0.1)
        n.slab("Hardware", frame((0, 12.2, z), Z, X), box(-0.62, -0.72, 0.62, 0.72, 0.22), 1.1, 0.08)
        spun(n, "Detail", (0, 13.3, z), (0, 13.75, z), [(0, 0.55), (0.3, 0.6), (1, 0.5), (1, 0.28), (0.4, 0.26)], 20)
        hoop(n, "Gold", 13.3, 13.45, 0.3, 0.68, 0.03, 20, Matrix.Translation((0, 0, z)))
        for i in range(8):
            e, t = E2(TAU * i / 8)
            c = e * 0.46 + Vector((0, 13.7, z))
            n.horn("Hardware", [c, c + yv(0.4) + e * 0.04], [0.11, 0.02], 6)
        for sx in (1, -1):
            n.bolt(face((sx * 0.82, 11.75, z), Y, Z, (sx, 0, 0)), 0, 0, 0, 0.2)
    # between the noses: a guide bar with lightening holes, and the air line
    p.slab("Secondary", xf(0.3, 6.2, 0), box(-2.3, -0.3, 2.3, 0.3, 0.1), 0.3, 0.06)
    for i in range(6):
        spun(p, "Hardware", (0.55, 4.4 + i * 0.7, 0), (0.66, 4.4 + i * 0.7, 0), [(0, 0.17), (1, 0.15)], 10)

    # ---- the two coils of nails, above and below, standing open on the outer side. Heads outward, collated on copper wires
    NC = []
    for s in (1, -1):
        cy, cz = 1.9, s * 2.1
        X0 = 1.35
        spun(p, "Hardware", (X0 - 0.55, cy, cz), (X0 - 0.2, cy, cz), [(0, 1.5), (0.5, 1.82), (1, 1.82)], 36)
        pipe(p, "Primary", [(X0 - 0.28, cy + math.cos(a) * 1.86, cz + math.sin(a) * 1.86) for a in [TAU * i / 40 for i in range(41)]], 0.13, 8, 1)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            p.bent(
                "Detail",
                [Vector((X0 - 0.14, cy + math.cos(a) * 0.5, cz + math.sin(a) * 0.5)), Vector((X0 - 0.14, cy + math.cos(a) * 1.7, cz + math.sin(a) * 1.7))],
                [0.34, 0.28],
                0.12,
                X,
                0.03,
            )
        spun(p, "Secondary", (-0.2, cy, cz), (X0, cy, cz), [(0, 0.75), (1, 0.75)], 20)
        q = b.node(f"coil{'A' if s > 0 else 'B'}", (0, cy, cz), None, 0.01)
        turns = 2.6
        N = 54
        spiral = []
        a = 0.0
        for i in range(N):
            u = a / (TAU * turns)
            r = 0.7 + 1.08 * u
            y, z = math.cos(a * s) * r, math.sin(a * s) * r
            spiral.append((y, z))
            L = 2.0
            spun(q, "Copper" if i % 9 else "Red", (X0, y, z), (X0 + L, y, z), [(0, 0.02), (0.12, 0.095), (1, 0.095)], 7)
            spun(
                q,
                "Red" if i % 7 == 3 else "Gold" if i % 7 == 5 else "Detail",
                (X0 + L - 0.02, y, z),
                (X0 + L + 0.16, y, z),
                [(0, 0.17), (0.7, 0.17), (1, 0.12)],
                10,
            )
            a += 0.3 / r
            if a > TAU * turns:
                break
        spun(q, "Detail", (X0 + 1.7, 0, 0), (X0 + 1.97, 0, 0), [(0, 1.86), (1, 1.86)], 32)
        for n_ in range(7):
            a_ = TAU * n_ / 7 + 0.4
            q.slab(
                "Red" if n_ % 3 else "Gold",
                frame((X0 + 1.97, 0, 0), Y, Z) @ Matrix.Rotation(a_, 4, "Z"),
                [(1.05, -0.34), (1.62, -0.34), (1.62, 0.34), (1.05, 0.34)],
                0.045,
                0.01,
            )
        for h in (0.55, 1.35):
            pipe(q, "Gold", [(X0 + h, y, z) for y, z in spiral], 0.045, 5, 2)
        spun(q, "Accent", (X0 - 0.05, 0, 0), (X0 + 2.25, 0, 0), [(0, 0.48), (0.85, 0.48), (1, 0.4)], 16)
        spun(q, "Hardware", (X0 + 2.2, 0, 0), (X0 + 2.5, 0, 0), [(0, 0.34), (1, 0.26)], 6)
        for k_ in (0, 1):
            a_ = k_ * math.pi
            q.slab(
                "Red",
                frame((X0 + 2.22, 0, 0), Y, Z) @ Matrix.Rotation(a_ + 0.5, 4, "Z"),
                [(0.2, -0.14), (0.85, -0.24), (0.95, 0), (0.85, 0.24), (0.2, 0.14)],
                0.2,
                0.05,
            )
        # the strip that leaves the coil and runs down into the driver
        for i in range(7):
            t = i / 6
            y = cy + 0.1 + 3.3 * t
            z = s * (cz * s - 1.72 + (1.05 + 0.1 - (cz * s - 1.72)) * min(1, t * 1.6))
            spun(p, "Copper", (X0 + 0.1, y, z), (X0 + 1.5 - 0.8 * t, y, z), [(0, 0.02), (0.12, 0.085), (1, 0.085)], 7)
            spun(p, "Detail", (X0 + 1.48 - 0.8 * t, y, z), (X0 + 1.64 - 0.8 * t, y, z), [(0, 0.15), (1, 0.11)], 10)
        for dx in (0.45, 0.95):
            pipe(
                p,
                "Gold",
                [(X0 + dx, cy + 0.1 + 3.3 * i / 6, s * (abs(cz) - 1.72 + (1.15 - (abs(cz) - 1.72)) * min(1, i / 6 * 1.6))) for i in range(7)],
                0.045,
                5,
                1,
            )
        # the back of the magazine, seen from the mech side: ribs, a hub and bolts
        for i in range(6):
            a = TAU * i / 6
            p.bent(
                "Secondary",
                [Vector((X0 - 0.62, cy + math.cos(a) * 0.45, cz + math.sin(a) * 0.45)), Vector((X0 - 0.62, cy + math.cos(a) * 1.55, cz + math.sin(a) * 1.55))],
                [0.3, 0.22],
                0.16,
                X,
                0.03,
            )
            p.bolt(face((X0 - 0.6, cy + math.cos(a + 0.5) * 1.3, cz + math.sin(a + 0.5) * 1.3), Z, Y, (-1, 0, 0)), 0, 0, 0, 0.18)
        spun(p, "Accent", (X0 - 0.55, cy, cz), (X0 - 0.95, cy, cz), [(0, 0.6), (0.6, 0.55), (1, 0.3)], 8)
        p.slab("Hardware", frame((X0 - 0.1, cy + 3.4, s * 1.15), Z, X), box(-0.55, -1.2, 0.55, 0.35, 0.15), 0.8, 0.1)
        NC.append([cy, cz])
        # a guard strap around the outer half of the coil
        A0 = math.atan2(s, 0)
        L_ = [Vector((X0 + 0.6, cy + math.cos(A0 + d_) * 1.9, cz + math.sin(A0 + d_) * 1.9)) for d_ in (-1.0, -0.5, 0, 0.5, 1.0)]
        p.bent("Hardware", L_, [0.6] * 5, 0.14, X, 0.04)
        for c in (L_[0], L_[2], L_[4]):
            p.bolt(face(c + Vector((0.3, 0, 0)), Y, Z, X), 0, 0, 0, 0.15)
        p.bent("Primary", [Vector((X0 - 0.3, L_[2].y, cz + s * 1.9)), Vector((X0 + 0.65, L_[2].y, cz + s * 1.9))], [1.0, 1.0], 0.12, Y, 0.04)

    b.shine = dict(
        Primary=(0.25, 0.42),
        Secondary=(0.45, 0.35),
        Accent=(0.25, 0.42),
        Detail=(0.88, 0.28),
        Copper=(0.9, 0.3),
        Red=(0.25, 0.4),
        Gold=(0.8, 0.3),
        Ivory=(0.05, 0.5),
        Foam=(0.3, 0.7),
        Hardware=(0.55, 0.45),
    )
    chips(p, 100, 3, "Primary", 0.9)

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes if n not in GONE]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The burning gas in the chamber, which the browser draws with a shader: a swirl around the spark.
    w = b.node("flames", (0, 0, 0), None, 0)
    for i in range(4):
        way = [
            Vector(
                (
                    1.0 - 0.6 * k / 10,
                    -7.8 + (0.2 + 1.8 * k / 10) * math.cos(TAU * i / 4 + 3.0 * k / 10),
                    (0.2 + 1.8 * k / 10) * math.sin(TAU * i / 4 + 3.0 * k / 10),
                )
            )
            for k in range(11)
        ]
        pipe(w, "Glow", way, lambda t: 0.05 + 0.23 * (1 - t) ** 0.8, 7, 2)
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
