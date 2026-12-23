"""Military flak gun: two short thick barrels side by side with wide flash cones, shell clips above and below. Mech at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_military import FR, V, chevrons, eye, flush, latch, ribbed, row, stencil

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.354, 15.004, 6.726)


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
    b = Remake("MilitaryFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    BX = (-2.1, 3.1)
    MID = 0.5
    BZ = (0.8, -0.8)

    def lathe(ch, x, z, prof, sides=28):
        p.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def beam(ch, y0, y1, x0, x1, z0, z1, c=0.25):
        p.loft(
            ch, F, [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, 0.14), (y0 + 0.14, 0), (y1 - 0.14, 0), (y1, 0.14))], True
        )

    E = lambda a: V(math.cos(a), 0, math.sin(a))
    # ---- the two barrels
    for x, bz in zip(BX, BZ):
        lathe("Hardware", x, bz, [(-3.0, 1.55), (6.0, 1.55)], 20)
        lathe("Secondary", x, bz, [(3.9, 1.6), (4.1, 1.85), (5.5, 1.85), (5.7, 1.6)])
        lathe("Detail", x, bz, [(5.7, 1.15), (11.2, 1.05)], 24)
        for y in (6.3, 7.0, 7.7, 8.4):
            lathe("Primary", x, bz, [(y, 1.2), (y + 0.1, 1.7), (y + 0.32, 1.7), (y + 0.42, 1.2)], 28)
        lathe("Secondary", x, bz, [(9.3, 1.1), (9.45, 1.5), (10.5, 1.5), (10.7, 1.15)])
        lathe("Hardware", x, bz, [(10.6, 1.35), (11.5, 1.45), (11.6, 1.2)])
        # the flash cone: an open funnel with a lip, dark inside
        p.loft(
            "Primary",
            F,
            [
                [(x + math.cos(TAU * i / 32) * r, y, bz + math.sin(TAU * i / 32) * r) for i in range(32)]
                for y, r in ((11.1, 1.25), (14.3, 2.3), (14.45, 2.45), (14.95, 2.45), (15.0, 2.3), (15.0, 2.05), (14.4, 1.95), (11.6, 0.85), (11.1, 1.25))
            ],
            False,
        )
        p.loft(
            "Hardware",
            F,
            [
                [(x + math.cos(TAU * i / 32) * r, y, bz + math.sin(TAU * i / 32) * r) for i in range(32)]
                for y, r in ((11.55, 0.9), (14.3, 1.97), (14.45, 1.9), (11.7, 0.78), (11.55, 0.9))
            ],
            False,
        )
        lathe("Hardware", x, bz, [(11.3, 0.95), (11.75, 0.9)], 24)
        p.loft(
            "Accent",
            F,
            [
                [(x + math.cos(TAU * i / 32) * r, y, bz + math.sin(TAU * i / 32) * r) for i in range(32)]
                for y, r in ((13.5, 2.0), (13.55, 2.16), (14.1, 2.35), (14.25, 2.26), (13.5, 2.0))
            ],
            False,
        )
        for i in range(8):
            e = E(TAU * (i + 0.5) / 8)
            flush(p, FR(V(x, 14.72, bz) + e * 2.43, e, Y), 0, 0, 0, 0.14)
        spring(p, (x, -0.6, bz), (x, 3.8, bz), 1.85, 6, 0.24, "Detail", None)
    # one yoke ties both barrels, with a lifting eye
    for ch, y0, y1, d, h in (("Secondary", 4.3, 5.3, 0, 0.8), ("Primary", 4.1, 5.5, 0.8, 1.15)):
        u = V(BX[1] - BX[0], 0, BZ[1] - BZ[0]).normalized()
        c0, c1 = V(BX[0], 0, BZ[0]) + u * d, V(BX[1], 0, BZ[1]) - u * d
        n = V(-u.z, 0, u.x) * h
        p.loft(ch, F, [[tuple(c + V(0, y, 0)) for c in (c0 - n, c1 - n, c1 + n, c0 + n)] for y in (y0, y1)], True)
    for s in (-1, 1):
        row(p, FR((MID, 4.8, s * 1.15), (0, 0, s), Y), (-1.2, 0), (1.2, 0), 0, 3, 0.17)
    # recoil cylinders over and under, between the barrels
    for s in (-1, 1):
        z = s * 2.25
        lathe("Primary", MID, z, [(-2.4, 0.6), (-2.2, 0.78), (2.0, 0.78), (2.2, 0.6)], 20)
        lathe("Hardware", MID, z, [(2.15, 0.5), (2.7, 0.5)], 14)
        lathe("Detail", MID, z, [(2.6, 0.34), (4.6, 0.34)], 12)
        lathe("Hardware", MID, z, [(4.3, 0.55), (5.1, 0.55)], 12)
        p.loft("Secondary", F, [[(MID + u, y, z - s * d) for u, d in ((-0.5, 0), (0.5, 0), (0.5, 1.5), (-0.5, 1.5))] for y in (4.35, 5.05)], True)
        for y in (-1.6, 1.2):
            lathe("Accent" if y > 0 else "Hardware", MID, z, [(y, 0.8), (y + 0.06, 0.9), (y + 0.34, 0.9), (y + 0.4, 0.8)], 20)
    # ---- the short heavy cradle: olive cheeks on both sides, a trunnion, pistons
    beam("Hardware", -4.4, 1.0, -3.9, 4.9, -2.4, 2.4, 0.5)
    for s, x in ((1, 4.9), (-1, -3.9)):
        f = FR((x, -1.6, 0), (s, 0, 0), Z)
        p.slab(
            "Primary",
            f,
            [(-2.9, -2.9), (1.6, -2.9), (3.0, -1.2), (3.0, 1.2), (1.6, 2.9), (-2.9, 2.9)]
            if s > 0
            else [(-3.0, -1.2), (-1.6, -2.9), (2.9, -2.9), (2.9, 2.9), (-1.6, 2.9), (-3.0, 1.2)],
            0.5,
            0.16,
        )
        for v in (-2.5, 2.5):
            row(p, f, (-2.4, v), (1.0, v), 0.5, 4, 0.17)
        o = V(x + s * 0.5, -1.6, 0)
        spun(p, "Hardware", o, o + V(s * 0.35, 0, 0), [(0, 1.9), (0.7, 1.9), (1, 1.7)], 24)
        spun(p, "Secondary", o + V(s * 0.3, 0, 0), o + V(s * 0.75, 0, 0), [(0, 1.45), (0.7, 1.45), (1, 1.15)], 8)
        boltring(p, o + V(s * 0.34, 0, 0), Y, Z, 1.68, 10, 0.14)
        spun(p, "Detail", o + V(s * 0.7, 0, 0), o + V(s * 0.95, 0, 0), [(0, 0.6), (1, 0.45)], 6)
    for s in (-1, 1):
        for x in (-2.9, 3.9):
            p.piston((x, -4.2, s * 2.7), (x, 0.4, s * 2.0), 0.42, 0.5)
    # ---- the receiver: wide, armored, dark machinery between the plates
    beam("Hardware", -13.6, -4.2, -3.3, 4.4, -3.0, 3.0, 0.8)
    for s, x in ((1, 4.4), (-1, -3.3)):
        y0, y1 = -13.2, -4.9
        ribbed(p, FR((x, (y0 + y1) / 2, 0), (s, 0, 0), Z), y1 - y0, 4.3, "Primary", 0.55, 4)
        for y in (-11.6, -6.5):
            latch(p, FR((x + s * 0.55, y, 1.85), (s, 0, 0), Z), 0.6)
    p.slab("Hardware", FR((5.0, -9.0, -0.25), X, Z), box(-2.3, -1.15, 2.3, 1.15, 0.3), 0.42, 0.06)
    stencil(p, FR((5.43, -9.0, -0.25), X, Z), "5-23", 1.45)
    p.slab("Accent", FR((5.0, -9.0, -1.75), X, Z), box(-2.0, -0.22, 2.0, 0.22, 0.1), 0.32, 0.06)
    chevrons(p, FR((5.36, -2.6, -2.1), X, Z), 2, 0.7, 0.1)
    # the back: a faceted breech plate, two breech caps, hoses
    BK = FR((MID, -13.6, 0), (0, -1, 0), Z)
    p.slab("Secondary", BK, box(-4.3, -3.4, 4.3, 3.4, 1.2), 0.5, 0.14)
    for u in (-2.2, 2.2):
        o = V(MID + u, -14.05, 0.2)
        spun(p, "Hardware", o, o + V(0, -0.35, 0), [(0, 1.65), (1, 1.55)], 24)
        spun(p, "Primary", o + V(0, -0.3, 0), o + V(0, -0.75, 0), [(0, 1.35), (0.6, 1.35), (1, 1.05)], 8)
        boltring(p, o + V(0, -0.34, 0), X, Z, 1.48, 8, 0.13)
        p.slab("Accent", FR(o + V(0, -0.8, 0), (0, -1, 0), Z), box(-0.22, -0.95, 0.22, 0.95, 0.1), 0.14, 0.04)
    for s in (-1, 1):
        row(p, BK, (-3.0, s * 2.85), (3.0, s * 2.85), 0.5, 6, 0.18)
        row(p, BK, (s * 3.85, -1.9), (s * 3.85, 1.9), 0.5, 4, 0.18)
    for z in (-2.2, 2.2):
        braid(p, [(3.6, -13.9, z * 0.7), (5.0, -14.3, z), (5.35, -12.6, z * 1.2), (4.6, -11.0, z * 1.25)], 0.24, "Hardware")
    # cooling fins between receiver and cradle
    for y in (-4.6, -4.15, -3.7):
        beam("Detail", y, y + 0.18, -3.6, 4.6, -2.7, 2.7, 0.7)

    # ---- a clip of big shells above and below: guide rails, end stops, straps
    def shell5(x, z):
        lathe("Hardware", x, z, [(-12.7, 0.6), (-12.45, 0.86), (-12.2, 0.86), (-12.15, 0.62)], 16)
        lathe("Detail", x, z, [(-12.15, 0.8), (-8.0, 0.8), (-7.3, 0.66), (-6.6, 0.66)], 16)
        lathe("Hardware", x, z, [(-6.65, 0.72), (-6.3, 0.72)], 16)
        lathe("Accent", x, z, [(-6.3, 0.68), (-5.4, 0.66), (-4.4, 0.42), (-3.8, 0.16)], 16)

    for s in (-1, 1):
        z = s * 4.35
        for i in range(3):
            shell5(MID + (i - 1) * 2.0, z)
        beam("Hardware", -12.6, -5.0, -2.9, 3.9, min(s * 3.0, s * 3.55), max(s * 3.0, s * 3.55), 0.2)
        for x0 in (-3.45, 3.85):
            beam("Primary", -12.9, -7.2, x0, x0 + 0.6, min(s * 3.0, s * 5.0), max(s * 3.0, s * 5.0), 0.18)
            side = 1 if x0 > 0 else -1
            f = FR((x0 + (0.6 if side > 0 else 0), -10.05, s * 4.0), (side, 0, 0), Z)
            row(p, f, (-2.4, 0), (2.4, 0), 0, 5, 0.17)
        for y in (-11.0, -8.1):
            p.loft(
                "Secondary",
                F,
                [
                    [
                        (x, yy, s * zz)
                        for x, zz in (
                            (-3.45, 3.3),
                            (-3.45, 5.1),
                            (-2.6, 5.55),
                            (3.6, 5.55),
                            (4.45, 5.1),
                            (4.45, 3.3),
                            (3.85, 3.3),
                            (3.85, 4.9),
                            (3.4, 5.15),
                            (-2.4, 5.15),
                            (-2.85, 4.9),
                            (-2.85, 3.3),
                        )
                    ]
                    for yy in (y - 0.42, y + 0.42)
                ],
                True,
            )
            for x in (-1.5, 0.5, 2.5):
                flush(p, FR((x, y, s * 5.55), (0, 0, s), Y), 0, 0, 0, 0.16)
        eye(p, (MID, -11.0, s * 5.5), (0, 0, s), 0.75, X)
        latch(p, FR((MID, -8.1, s * 5.55), (0, 0, s), Y), 0.55)
    # ---- the bearing on the mech side
    spun(p, "Secondary", (-4.0, -5.5, 0), (-4.7, -5.5, 0), [(0, 2.9), (0.25, 3.2), (0.75, 3.2), (1, 2.9)], 8)
    boltring(p, (-4.72, -5.5, 0), Z, Y, 2.8, 8, 0.2, TAU / 16)
    spun(p, "Hardware", (-4.6, -5.5, 0), (-6.0, -5.5, 0), [(0, 2.3), (0.3, 2.0), (0.7, 2.0), (1, 2.45)], 20)
    for r0, r1, x1, ch in ((2.45, 1.75, -6.05, "Detail"), (1.0, 0.6, -6.12, "Secondary")):
        spun(p, ch, (-5.9, -5.5, 0), (x1, -5.5, 0), [(0, r0), (1, r1)], 8)
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))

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
