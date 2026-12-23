"""Junk flak, "Bottle Rocket". Twin scaffold tubes with tin funnels, fed from a rack of big glass bottles with a rocket in each. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Junk"
PAINTS = {
    "Primary": "#11898a",
    "Secondary": "#f0e4bd",
    "Accent": "#f2b414",
    "Hardware": "#17181b",
    "Detail": "#b9c0c3",
    "Copper": "#d57c3c",
    "Red": "#d02a1e",
    "Gold": "#eebc22",
    "Ivory": "#eee8d4",
    "Foam": "#7a4a26",
}
MESHES = {
    "Accent.HaloA": [("crank", ("Gold", "Hardware", "Ivory", "Red"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Accent", "Gold", "Secondary"))],
    "Hardware": [("*", ("Hardware", "Foam", "Copper"))],
    "Primary": [("*", ("Red", "Primary", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8245"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.233, 15.313, 6.488)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("glassG0", "glassB1", "glassG2", "glassB3", "glassG4", "glassB5")


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Yellow hearts in orange flames.
    base = base * np.where((points[:, 0] > 2.0)[:, None], (1, 0.95, 0.75), (1, 1, 1))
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
    b = Remake("JunkFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(4)

    def T_(x, y, z):
        return Matrix.Translation((x, y, z))

    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=0.2, cut=0.15):  # a chamfered box from its corners
        q.slab(ch, frame((0, y0, 0), Z, X), box(z0, x0, z1, x1, cut), y1 - y0, min(c, (y1 - y0) * 0.4))

    def side(x, y, z):
        return face((x, y, z), Y, Z, X)  # a plane on the outer side: its x is forward, its y is up

    def bolts(q, pts, n=(1, 0, 0), s=0.16, ch="Detail"):
        n = Vector(n)
        for c in pts:
            u = Vector(Y) if abs(n.y) < 0.5 else Vector(X)
            q.bolt(face(c, u, n.cross(u), n), 0, 0, 0, s, ch)

    BZ, BX = 3.6, -0.7

    def clampc(q, y, z, w=0.7, ch="Hardware"):  # a scaffold coupler: a split ring with two ears and a swing bolt
        tube(q, ch, [(y, 0.62), (y, 0.98), (y + w, 0.98), (y + w, 0.62)], 20, T_(BX, 0, z))
        for s in (1, -1):
            bx(q, ch, BX + 0.75, BX + 1.45, y + 0.05, y + w - 0.05, z + s * 0.12, z + s * 0.42, 0.06, 0.06)
        spun(q, "Detail", (BX + 1.15, y + w / 2, z - 0.65), (BX + 1.15, y + w / 2, z + 0.65), [(0, 0.14), (1, 0.14)], 8)
        for s in (1, -1):
            spun(q, "Gold", (BX + 1.15, y + w / 2, z + s * 0.42), (BX + 1.15, y + w / 2, z + s * 0.66), [(0, 0.26), (1, 0.22)], 6)

    for s in (1, -1):
        z = s * BZ
        # the scaffold tube, galvanized, with painted bands and tape
        tube(p, "Detail", [(-3.6, 0.25), (-3.6, 0.66), (12.4, 0.66), (12.4, 0.5), (-3.5, 0.25)], 28, T_(BX, 0, z))
        for y, w, ch in ((2.0, 0.5, "Red"), (6.9, 0.25, "Accent"), (7.3, 0.25, "Accent"), (7.7, 0.25, "Accent"), (10.3, 0.6, "Red")):
            tube(p, ch, [(y, 0.6), (y, 0.72), (y + w, 0.72), (y + w, 0.6)], 28, T_(BX, 0, z))
        # recoil spring on the tube, between two washers
        coil(p, "Accent" if s > 0 else "Accent", (BX, 2.8, z), (BX, 6.2, z), 0.95, 7, 0.17, 7, 18)
        for y in (2.5, 6.2):
            tube(p, "Hardware", [(y, 0.6), (y, 1.15), (y + 0.12, 1.22), (y + 0.3, 1.15), (y + 0.3, 0.6)], 24, T_(BX, 0, z))
        clampc(p, 1.3, z, 0.75)
        clampc(p, 8.4, z, 0.9)
        clampc(p, 11.2, z, 0.6)
        # the flash cone: a tin funnel, red band, riveted seam, a patch
        tube(p, "Accent", [(11.6, 0.6), (11.6, 0.86), (12.5, 0.9), (14.55, 1.95), (14.55, 1.75), (12.7, 0.7), (11.7, 0.6)], 32, T_(BX, 0, z))
        tube(p, "Red", [(14.4, 1.82), (14.4, 2.12), (14.6, 2.2), (15.0, 2.14), (15.0, 1.78), (14.4, 1.7)], 32, T_(BX, 0, z))
        tube(p, "Hardware", [(13.1, 1.12), (13.1, 1.3), (13.4, 1.45), (13.4, 1.28)], 32, T_(BX, 0, z))
        for i in range(12):
            e, t = E2(TAU * (i + 0.5) / 12)
            spun(p, "Detail", Vector((BX, 14.75, z)) + e * 2.1, Vector((BX, 14.75, z)) + e * 2.34, [(0, 0.17), (1, 0.09)], 6)
        for i in range(3):
            e, t = E2(TAU * i / 3 + 0.5 + s)
            pipe(p, "Detail", [Vector((BX, 11.4, z)) + e * 0.9, Vector((BX, 13.0, z)) + e * 1.35, Vector((BX, 14.5, z)) + e * 2.14], 0.09, 6, 3)
        # the breech box of this tube
        z0, z1 = sorted((z - s * 1.35, z + s * 1.25))
        bx(p, "Primary", BX - 1.5, BX + 1.4, -3.4, 0.7, z0, z1, 0.25, 0.45)
        bx(p, "Hardware", BX - 1.62, BX + 1.52, -3.75, -3.2, z0 - 0.1, z1 + 0.1, 0.12, 0.4)
        bx(p, "Hardware", BX - 1.62, BX + 1.52, 0.55, 1.15, z0 - 0.1, z1 + 0.1, 0.12, 0.4)
        bolts(p, [(BX + 1.53, y, z + k * 0.85) for y in (-3.48, 0.85) for k in (1, -1)])
        # a hatch on the breech, with a cocking handle
        bx(p, "Secondary", BX + 1.38, BX + 1.6, -2.7, -0.2, z - 0.85, z + 0.85, 0.08, 0.1)
        bolts(p, [(BX + 1.6, y, z + k * 0.6) for y in (-2.4, -0.5) for k in (1, -1)], s=0.11)
        pipe(p, "Detail", [(BX + 1.55, -1.45, z), (BX + 2.3, -1.45, z), (BX + 2.45, -2.1, z + s * 0.3)], 0.16, 8, 3)
        p.ball("Red", (BX + 2.45, -2.25, z + s * 0.38), 0.36, 14)
        # the feed from above and below: a tin chute with little rockets that wait their turn
        zc = z + s * 1.75
        bx(p, "Hardware", -2.3, 1.2, -3.6, 0.9, min(zc, zc + s * 0.18) - s * 0.45, max(zc, zc + s * 0.18) - s * 0.45, 0.05, 0.05)
        for x in (-2.3, 1.05):
            bx(p, "Detail", x, x + 0.15, -3.6, 0.9, min(zc - s * 0.45, zc + s * 0.15), max(zc - s * 0.45, zc + s * 0.15), 0.05, 0.03)
        for i in range(4):
            y = -3.05 + i * 1.08
            c = zc + s * 0.05
            spun(p, "Red" if i % 2 == 0 else "Secondary", (-1.9, y, c), (0.55, y, c), [(0, 0.36), (0.05, 0.45), (0.95, 0.45), (1, 0.36)], 16)
            spun(p, "Accent" if i % 2 == 0 else "Red", (0.5, y, c), (1.55, y, c), [(0, 0.5), (0.15, 0.48), (0.7, 0.25), (1, 0.03)], 16)
            for x in (-1.3, -0.1):
                spun(p, "Gold", (x, y, c), (x + 0.18, y, c), [(0, 0.47), (1, 0.47)], 16)
            pipe(p, "Foam", [(-1.9, y, c), (-2.9, y - 0.1, c - s * 0.1), (-3.4, y - 0.5, c - s * 0.5)], 0.09, 6, 3)
        for y in (-3.6, 0.75):
            p.slab("Primary", side(1.15, y + 0.08, zc - s * 0.15), box(-0.18, -0.6, 0.18, 0.55, 0.05), 0.2, 0.04)
        # copper gas pipe from the rack to the breech
        pipe(
            p,
            "Copper",
            [(0.3, -4.6, s * 2.4), (1.0, -3.9, s * 2.7), (1.1, -2.6, s * 1.9), (1.0, -0.4, s * 1.6), (0.4, 0.9, s * 2.2), (-0.1, 1.7, z - s * 0.4)],
            0.17,
            8,
            5,
        )

    # the spine that holds both tubes: two short scaffold posts with couplers, and a cross brace
    for y in (1.75, 8.85):
        spun(p, "Detail", (BX, y, -BZ + 0.7), (BX, y, BZ - 0.7), [(0, 0.42), (1, 0.42)], 20)
        for z in (-2.4, 2.4):
            spun(p, "Hardware", (BX, y, z - 0.35), (BX, y, z + 0.35), [(0, 0.62), (1, 0.62)], 12)
        spun(p, "Gold", (BX, y, -0.3), (BX, y, 0.3), [(0, 0.6), (1, 0.6)], 6)
    # a tin ammo can with a drum of fuse cord sits between the barrels, short of the front post, so air stays clear ahead of it
    bx(p, "Secondary", BX - 0.7, BX + 0.7, 2.6, 4.9, -1.25, 1.25, 0.2, 0.3)
    bx(p, "Red", BX - 0.8, BX + 0.8, 2.5, 2.9, -1.35, 1.35, 0.08, 0.2)
    bx(p, "Red", BX - 0.8, BX + 0.8, 4.6, 5.0, -1.35, 1.35, 0.08, 0.2)
    for y in (2.7, 4.8):
        bolts(p, [(BX + 0.8, y, z) for z in (-0.9, 0.9)], s=0.13)
    stripes(p, side(BX + 0.72, 3.75, 0), 1.6, 0.7, 5, "Accent", "Hardware")
    # a tin can sight on a stalk, on the outer side
    pipe(p, "Detail", [(BX + 1.4, 0.2, 0.5), (2.2, 0.9, 0.4), (2.4, 2.2, 0.3)], 0.14, 8, 3)
    tube(p, "Red", [(1.9, 0.5), (1.9, 0.78), (3.6, 0.78), (3.6, 0.5), (1.9, 0.5)], 24, T_(2.4, 0, 0.3))
    for y in (2.0, 2.75, 3.45):
        tube(p, "Detail", [(y, 0.72), (y, 0.86), (y + 0.14, 0.86), (y + 0.14, 0.72)], 24, T_(2.4, 0, 0.3))

    # the middle wall between the breeches: the bearing, a gear case and the crank that pulls the next rocket in
    lug(p, (-6, -1.6, 0), (-3.4, -1.6, 0), 2.5)
    spun(p, "Hardware", (-3.6, -1.6, 0), (-2.0, -1.6, 0), [(0, 1.8), (1, 2.1)], 28)
    bx(p, "Secondary", BX - 1.6, BX + 1.2, -3.6, 0.9, -2.5, 2.5, 0.25, 0.6)
    bx(p, "Hardware", BX + 1.1, BX + 1.45, -3.0, 0.35, -1.9, 1.9, 0.1, 0.5)
    bolts(p, [(BX + 1.45, y, z) for y in (-2.6, -0.05) for z in (-1.5, 1.5)], s=0.19)
    for s in (1, -1):
        stripes(p, side(BX + 1.22, -1.35, s * 2.2), 3.6, 0.55, 8)
    q = b.node("crank", (1.45, -1.3, 0), None, 0.03)

    def yz(a, r, x=0):
        return Vector((x, math.cos(a) * r, math.sin(a) * r))

    pipe(q, "Red", [yz(TAU * i / 24, 1.55, 0.4) for i in range(25)], 0.2, 8, 1)
    for i in range(5):
        a = TAU * i / 5
        pipe(q, "Red", [yz(a, 0.3, 0.15), yz(a, 1.5, 0.4)], 0.14, 8, 1)
    spun(q, "Hardware", (-0.3, 0, 0), (0.55, 0, 0), [(0, 0.55), (0.6, 0.55), (1, 0.35)], 12)
    spun(q, "Gold", (0.5, 0, 0), (0.75, 0, 0), [(0, 0.25), (1, 0.18)], 6)
    spun(q, "Ivory", yz(0.6, 1.5, 0.5), yz(0.6, 1.5, 1.6), [(0, 0.18), (0.15, 0.3), (0.9, 0.3), (1, 0.2)], 14)

    # ---- the bottle rack at the back: a teal crate with slats, iron corners, and six big bottles leaning in wire cradles on the outer side
    X0, X1 = -2.6, 0.6
    bx(p, "Foam", X0, X1 - 0.35, -13.7, -4.4, -2.9, 2.9, 0.15, 0.2)
    for z in (-2.55, -0.95, 0.65, 2.25):  # the slats
        bx(p, "Primary", X1 - 0.45, X1, -14.0, -4.1, z - 0.65, z + 0.65, 0.1, 0.12)
        bolts(p, [(X1, y, z) for y in (-13.4, -4.7)], s=0.13)
    for z in (-2.5, -0.85, 0.8, 2.45):
        bx(p, "Primary", X0 - 0.35, X0 + 0.1, -14.0, -4.1, z - 0.6, z + 0.6, 0.1, 0.12)
    for s in (1, -1):  # lid and floor, with cross battens and iron corners
        bx(p, "Primary", X0 - 0.2, X1 - 0.1, -14.0, -4.1, min(s * 2.95, s * 3.35), max(s * 2.95, s * 3.35), 0.12, 0.15)
        for y in (-13.3, -9.05, -4.8):
            bx(p, "Accent", X0 - 0.45, X1 + 0.18, y - 0.28, y + 0.28, min(s * 3.3, s * 3.55), max(s * 3.3, s * 3.55), 0.07, 0.08)
            bolts(p, [(x, y, s * 3.55) for x in (X0, -1.0, 0.2)], (0, 0, s), 0.14)
        for y in (-13.85, -4.25):
            bx(p, "Red", X0 - 0.5, X1 + 0.22, y - 0.35, y + 0.35, min(s * 2.5, s * 3.65), max(s * 2.5, s * 3.65), 0.1, 0.2)
            bolts(p, [(X1 + 0.22, y, s * 3.05)], s=0.2)
    stripes(p, side(X1 + 0.02, -9.05, 0), 9.4, 0.9, 14, "Accent", "Hardware")
    bx(p, "Hardware", X0 - 0.1, X1 - 0.3, -15.0, -13.9, -2.6, 2.6, 0.25, 0.6)
    end = face((-1.0, -15.02, 0), X, Z, (0, -1, 0))
    p.slab("Secondary", end, box(-1.0, -2.1, 1.0, 2.1, 0.4), 0.1, 0.03)
    p.slab("Red", end @ Matrix.Translation((0, 0, 0.08)), [(-0.35, -1.0), (0.35, -1.0), (0.35, 0.6), (0, 1.45), (-0.35, 0.6)], 0.1, 0.03)
    for k in (1, -1):
        p.slab("Hardware", end @ Matrix.Translation((0, 0, 0.08)), [(k * 0.35, -1.0), (k * 0.8, -1.45), (k * 0.35, -0.3)], 0.08, 0.02)
    for x in (-0.75, 0.75):
        for z in (-1.75, 1.75):
            p.bolt(end, x, z, 0.1, 0.18)
    for z in (-2.35, 2.35):
        spun(p, "Gold", (-1.0, -14.75, z), (-1.0, -15.15, z), [(0, 0.35), (1, 0.3)], 8)
    pipe(p, "Detail", [(X0, -13.6, 3.5), (X0, -13.6, 4.4), (X0, -4.6, 4.4), (X0, -4.6, 3.5)], 0.2, 8, 1)
    pipe(p, "Detail", [(X0, -13.6, -3.5), (X0, -13.6, -4.4), (X0, -4.6, -4.4), (X0, -4.6, -3.5)], 0.2, 8, 1)

    R = 1.3
    fuses = []
    necks = []
    n = 0
    for s in (1, -1):
        for i, y in enumerate((-12.35, -9.15, -5.95)):
            base = Vector((2.35, y - 0.35, s * 0.45))
            d = Vector((0.16, 0.12, s)).normalized()
            f = along(base, base + d)
            at = lambda h: base + d * h
            prof = [(0, R * 0.7), (0.25, R), (2.7, R), (3.35, 0.8), (3.7, 0.5), (4.5, 0.48), (4.55, 0.62), (4.8, 0.62), (4.82, 0.45)]
            g = b.node(f"glass{'G' if (i + (s < 0)) % 2 == 0 else 'B'}{n}", (0, 0, 0), None, 0)
            g.turned("Glow", at(0), at(4.82), [(h / 4.82, r) for h, r in prof], 28)
            # base cup, a wire cradle and a neck ring: these hold the bottle and draw it in the outline
            spun(p, "Hardware", at(-0.3), at(0.3), [(0, R * 0.7), (0.2, R * 1.08), (1, R * 1.1), (0.9, R * 0.98)], 28)
            for h in (0.95, 2.55):
                pipe(p, "Detail", [f @ Vector((math.cos(TAU * k / 20) * (R + 0.08), math.sin(TAU * k / 20) * (R + 0.08), h)) for k in range(21)], 0.1, 6, 1)
                pipe(p, "Detail", [at(h) - Vector((R, 0, 0)), Vector((X1 - 0.1, at(h).y, at(h).z))], 0.14, 6, 1)
            for k in range(3):
                a = TAU * k / 3 + 0.9
                o = Vector((math.cos(a) * (R + 0.1), math.sin(a) * (R + 0.1), 0))
                pipe(p, "Detail", [f @ (o + Vector((0, 0, h))) for h in (0.2, 2.55)], 0.07, 6, 1)
            spun(p, "Copper", at(3.75), at(4.1), [(0, 0.62), (1, 0.6)], 20)
            # the rocket inside: a paper tube with bands and fins, its nose out of the neck
            ch = ("Red", "Secondary", "Accent")[(i + (s < 0) * 2) % 3]
            spun(p, ch, at(0.95), at(3.0), [(0, 0.42), (0.06, 0.55), (0.96, 0.55), (1, 0.46)], 18)
            for h in (1.3, 2.6):
                spun(p, "Gold", at(h), at(h + 0.22), [(0, 0.58), (1, 0.58)], 18)
            for k in range(4):
                a = TAU * k / 4 + 0.4
                e = f.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))
                p.slab("Hardware" if ch == "Accent" else "Accent", frame(at(0.9) + e * 0.45, e, d), [(0, 0), (0.5, -0.3), (0.45, 0.25), (0, 1.0)], 0.1, 0.02)
            spun(p, "Ivory", at(2.9), at(5.0), [(0, 0.14), (1, 0.14)], 8)
            spun(p, "Red" if ch != "Red" else "Accent", at(4.95), at(6.15), [(0, 0.34), (0.08, 0.52), (0.35, 0.45), (0.8, 0.2), (1, 0.02)], 18)
            spun(p, "Hardware", at(4.9), at(5.05), [(0, 0.4), (1, 0.4)], 18)
            fuses.append(list(at(0.62)))
            necks.append(list(at(4.9)))
            n += 1
        bx(p, "Hardware", X1 - 0.1, 1.35, -13.9, -4.2, min(s * 0.1, s * 0.55), max(s * 0.1, s * 0.55), 0.1, 0.1)
    # the slow match: a cord that runs from fuse to fuse along the middle of the rack
    pipe(
        p,
        "Ivory",
        [
            (3.6, -13.9, 0.0),
            (3.7, -12.4, 0.25),
            (3.55, -10.8, -0.2),
            (3.7, -9.2, 0.2),
            (3.55, -7.6, -0.2),
            (3.7, -5.9, 0.2),
            (2.9, -4.4, 0.1),
            (1.4, -3.9, 0.0),
        ],
        0.13,
        8,
        6,
    )
    for y in (-13.9, -10.8, -7.6, -4.4):
        p.ball("Red", (3.6 if y < -5 else 2.9, y, 0.0), 0.25, 10)
    gauge(p, side(1.3, 0.0, 0) @ Matrix.Translation((2.3, 0, 0)), 0.55) if False else None
    # on the lid and floor: a coil of spare slow match, two spare rockets lashed down and a tin of matches
    for s in (1, -1):
        c = Vector((-1.2, -11.2, s * 3.65))
        for k, r_ in enumerate((1.15, 0.8, 0.48)):
            pipe(p, "Ivory", [c + Vector((math.cos(TAU * i / 20) * r_, math.sin(TAU * i / 20) * r_, s * 0.12 * k)) for i in range(21)], 0.14, 6, 1)
        for x in (-1.9, -0.5):
            z = s * 3.95
            spun(p, "Red" if x < -1 else "Secondary", (x, -8.4, z), (x, -5.5, z), [(0, 0.3), (0.06, 0.42), (0.95, 0.42), (1, 0.34)], 16)
            spun(p, "Accent", (x, -5.55, z), (x, -4.3, z), [(0, 0.48), (0.2, 0.44), (0.75, 0.22), (1, 0.02)], 16)
            for y in (-7.9, -6.1):
                spun(p, "Gold", (x, y, z), (x, y + 0.2, z), [(0, 0.45), (1, 0.45)], 16)
        for y in (-7.4, -6.6):
            pipe(p, "Hardware", [(-2.6, y, s * 3.5), (-1.9, y, s * 4.45), (-0.5, y, s * 4.45), (0.3, y, s * 3.5)], 0.11, 6, 1)
        # the drive chain of the crank, from the gear case up to the chute
        for dx in (0, 0.5):
            pipe(p, "Hardware", [(0.75 + dx * 0.0, -2.9 + dx * 3.2, s * 1.9), (0.75, -2.9 + dx * 3.2, s * 4.4)], 0.1, 6, 1)
        for i in range(8):
            z = s * (2.2 + i * 0.3)
            for y in (-2.9, -1.3):
                spun(p, "Detail", (0.6, y, z), (1.0, y, z), [(0, 0.15), (1, 0.15)], 8)
    b.spots["fuses"] = fuses
    b.spots["necks"] = necks
    chips(p, 30, 5, "Primary", 0.9)
    b.shine = dict(
        Primary=(0.2, 0.55),
        Secondary=(0.15, 0.55),
        Accent=(0.3, 0.42),
        Detail=(0.85, 0.32),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.42),
        Gold=(0.6, 0.35),
        Ivory=(0.1, 0.6),
        Foam=(0.05, 0.7),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *(at, turn)) for n, q, at, turn in b.nodes if n not in GONE]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The bottles, which the browser draws as thin glass: a solid neck and shoulder, rims and a few bright ribs, so the rocket inside still shows.
    gl, fire = b.node("bglass", (0, 0, 0), None, 0), b.node("fire", (0, 0, 0), None, 0)
    n = 0
    for s in (1, -1):
        for i, y in enumerate((-12.35, -9.15, -5.95)):
            base = Vector((2.35, y - 0.35, s * 0.45))
            d = Vector((0.16, 0.12, s)).normalized()
            f = along(base, base + d)
            ch = "Primary" if (i + (s < 0)) % 2 == 0 else "Foam"
            gl.turned(ch, base + d * 3.0, base + d * 3.75, [(0, 1.2), (0.45, 0.82), (1, 0.5)], 20)
            for h, r in ((0.34, 1.36), (2.75, 1.34)):
                pipe(gl, ch, [f @ Vector((math.cos(TAU * k / 20) * r, math.sin(TAU * k / 20) * r, h)) for k in range(21)], 0.13, 6, 1)
            for k in range(3):
                a = TAU * k / 3 + 0.9 + TAU / 6
                pipe(gl, ch, [f @ Vector((math.cos(a) * r, math.sin(a) * r, h)) for h, r in ((0.3, 1.3), (2.75, 1.3), (3.1, 1.18))], 0.09, 5, 1)
            fire.turned("Glow", base + d * 0.12, base + d * 1.15, [(0, 0.4), (0.3, 0.9), (0.6, 0.72), (1, 0.1)], 12)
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
