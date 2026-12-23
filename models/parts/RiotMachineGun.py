"""Tier 4 Riot machine gun: six thin barrels in two white discs, black receiver with hinged white shields, a caged ammunition drum on the outer side and its belt

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_riot import LOOK, V3, cage, edge, hexrow, hinge, rambar, shield

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4"}
MESHES = {
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Primary",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.124, 14.004, 3.875)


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
    b = Remake("RiotMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def beam(ch, x0, x1, z0, z1, y0, y1, c=0.3):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    def lathe(ch, y0, y1, r, c=0.1, sides=32):
        spun(p, ch, (0, y0, 0), (0, y1, 0), [(0, r - c), (c / (y1 - y0), r), (1 - c / (y1 - y0), r), (1, r - c)], sides)

    def bolts_round(y, r, n, size=0.2, turn=0.0):
        for i in range(n):
            a = TAU * i / n + turn
            e = V3(math.cos(a), 0, math.sin(a))
            at = V3(0, y, 0) + e * (r - 0.04)
            spun(p, "Detail", at, at + e * 0.22, [(0, size), (0.7, size), (1, size * 0.65)], 6)

    # ---- slim receiver
    beam("Primary", -1.8, 1.5, -1.85, 1.85, -11.6, -2.4, 0.55)
    for y in (-11.4, -2.7):
        beam("Hardware", -2.0, 1.7, -2.05, 2.05, y - 0.3, y + 0.3, 0.65)
    # drive motor at the back, with cooling rings and a caged end
    lathe("Hardware", -13.2, -11.5, 1.55)
    for y in (-13.0, -12.55, -12.1):
        lathe("Detail", y, y + 0.2, 1.75, 0.05, 28)
    lathe("Accent", -13.45, -13.15, 1.6, 0.06)
    lathe("Primary", -13.95, -13.4, 1.1)
    for s in (-1, 1):
        rambar(p, [(-1.0, -11.6, 2.0 * s), (-1.0, -13.7, 2.7 * s), (1.0, -13.7, 2.7 * s), (1.0, -11.6, 2.0 * s)], 0.24, (1,))
        braid(p, [(0.3, -13.2, 1.3 * s), (1.9, -12.8, 1.9 * s), (1.9, -11.4, 1.6 * s), (1.2, -10.8, 1.9 * s)], 0.17, "Accent")

    # ---- hinged white shields slanted along the top and bottom edges of the mech side
    for s in (-1, 1):
        n = V3(-0.6, 0, 0.8 * s).normalized()
        up = V3(0.8, 0, 0.6 * s).normalized()
        shield(p, face(V3(-1.85, -7.0, 2.35 * s), Y, up, n), 8.0, 1.9, "Secondary", "Primary", 0.32, False, False)
        edge(p, face(V3(-1.85, -7.0, 2.35 * s) + n * 0.5, Y, up, n), 6.6, 0.55)
        for y in (-9.4, -4.6):
            hinge(p, face((-0.6, y, 2.0 * s), Y, X, (0, 0, s)), 0, 0.2, 1.1, 0.24, 0.14)
    # mech side: bearing
    lug(p, (-3.95, -7.6, 0), (-2.0, -7.6, 0), 1.75)
    spun(p, "Hardware", (-2.4, -7.6, 0), (-1.7, -7.6, 0), [(0, 1.95), (0.5, 2.05), (1, 2.05)], 8)
    # underside: a white deck plate with bolts and an ejection chute; a top cover over the feed
    for s in (-1, 1):
        deck = face((-0.15, -7.4, 1.85 * s), Y, X, (0, 0, s))
        p.slab("Secondary", deck, box(-3.4, -1.15, 3.4, 1.15, 0.3), 0.3, 0.08)
        hexrow(p, deck, (-3.0, -0.8), (3.0, -0.8), 5, 0.32, 0.17)
        hexrow(p, deck, (-3.0, 0.8), (3.0, 0.8), 5, 0.32, 0.17)
        if s < 0:
            for k in range(5):
                p.slab("Hardware", deck @ Matrix.Translation((-1.6 + k * 0.8, 0, 0.27)), box(-0.18, -0.6, 0.18, 0.6, 0.08), 0.14, 0.03)
    beam("Hardware", -0.3, 1.7, -3.1, -1.9, -5.2, -3.2, 0.3)
    beam("Accent", -0.45, 1.85, -3.3, -3.0, -5.35, -3.05, 0.12)
    beam("Hardware", -0.6, 1.7, 1.9, 2.75, -6.8, -3.0, 0.3)
    beam("Primary", -0.3, 1.4, 2.6, 3.0, -6.5, -3.3, 0.15)

    # ---- ammunition drum on the outer side, under a mesh cage
    DY, DZ, DR = -8.7, -0.55, 2.8

    def drum(ch, x0, x1, r, c=0.2, sides=36):
        spun(p, ch, (x0, DY, DZ), (x1, DY, DZ), [(0, r - c), (c / (x1 - x0), r), (1 - c / (x1 - x0), r), (1, r - c)], sides)

    drum("Hardware", 1.4, 1.9, 2.3)
    drum("Secondary", 1.85, 3.0, DR, 0.25)
    drum("Primary", 2.2, 2.65, DR + 0.14, 0.08)
    drum("Accent", 2.95, 3.2, 2.35, 0.06)
    drum("Primary", 3.15, 3.4, 1.9, 0.06)
    drum("Detail", 3.35, 3.7, 0.7, 0.1, 8)
    for i in range(8):
        a = TAU * i / 8
        p.slab(
            "Hardware",
            face((3.4, DY + math.cos(a) * 1.35, DZ + math.sin(a) * 1.35), Y, Z, X) @ Matrix.Rotation(a, 4, "Z"),
            box(-0.35, -0.2, 0.35, 0.2, 0.15),
            0.16,
            0.03,
        )
    cage(p, face((3.05, DY, DZ), Y, Z, X), 5.5, 4.7, 0.75, 1.0, 0.08, 0.2)

    # ---- belt: cartridges along an arc from the drum up and over into the feed
    def bez(P, t):
        return V3(*P[0]) * (1 - t) ** 3 + V3(*P[1]) * 3 * t * (1 - t) ** 2 + V3(*P[2]) * 3 * t * t * (1 - t) + V3(*P[3]) * t**3

    BP = [(2.9, -4.1, -1.9), (4.2, -4.1, 0.6), (3.9, -4.1, 4.5), (0.5, -4.1, 2.8)]
    for i in range(12):
        c = bez(BP, i / 11)
        y = c.y
        spun(p, "Accent", (c.x, y - 1.3, c.z), (c.x, y + 0.7, c.z), [(0, 0.25), (0.08, 0.3), (0.9, 0.3), (1, 0.24)], 10)
        spun(p, "Detail", (c.x, y + 0.7, c.z), (c.x, y + 1.6, c.z), [(0, 0.24), (0.5, 0.19), (1, 0.05)], 10)
        spun(p, "Hardware", (c.x, y - 0.6, c.z), (c.x, y - 0.2, c.z), [(0, 0.3), (0.2, 0.37), (0.8, 0.37), (1, 0.3)], 8)
    pipe(p, "Hardware", [bez(BP, i / 10) + V3(0, -0.8, 0) for i in range(11)], 0.13, 6, 1)
    beam("Primary", 1.3, 3.4, -2.8, -1.7, -6.6, -2.9, 0.3)
    beam("Hardware", 0.4, 2.0, 1.9, 2.6, -5.6, -2.6, 0.25)

    # ---- gun shield at the receiver front: a white plate with cut corners and a warning edge top and bottom
    beam("Hardware", -2.3, 2.0, -2.4, 2.4, -2.5, -1.7, 0.7)
    fr = face((0, -1.75, 0), X, Z, Y)
    p.slab("Secondary", fr, box(-3.3, -3.55, 3.3, 3.55, 1.5), 0.45, 0.12)
    for s in (-1, 1):
        edge(p, fr @ Matrix.Translation((0, s * 2.95, 0.48)), 3.3, 0.75)
        hexrow(p, fr, (s * 2.8, -1.7), (s * 2.8, 1.7), 4, 0.48, 0.2)
    # ---- the barrel bundle: six thin barrels, a spindle, two holding discs
    lathe("Hardware", -1.5, 0.1, 2.05, 0.2)
    bolts_round(-0.7, 2.05, 10)
    lathe("Hardware", 0, 12.6, 0.5, 0.05, 16)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        x, z = math.cos(a) * 1.45, math.sin(a) * 1.45
        spun(p, "Detail", (x, 0, z), (x, 13.5, z), [(0, 0.38), (1, 0.38)], 14)
        spun(p, "Hardware", (x, 0.1, z), (x, 2.6, z), [(0, 0.5), (0.05, 0.55), (0.95, 0.55), (1, 0.5)], 14)
        spun(p, "Hardware", (x, 12.9, z), (x, 14.0, z), [(0, 0.42), (0.12, 0.54), (0.9, 0.54), (0.99, 0.4), (1, 0.2), (0.9, 0.18)], 14)
    for y in (5.6, 11.6):
        lathe("Secondary", y, y + 0.8, 2.3, 0.14)
        lathe("Hardware", y - 0.2, y + 0.02, 2.05, 0.05)
        lathe("Hardware", y + 0.78, y + 1.0, 2.05, 0.05)
        lathe("Accent", y + 0.24, y + 0.56, 2.4, 0.05)
        bolts_round(y + 0.12, 2.3, 9, 0.15, 0.2)
        bolts_round(y + 0.68, 2.3, 9, 0.15, 0.55)
        for i in range(6):
            a = TAU * i / 6 + TAU / 12
            spun(
                p,
                "Primary",
                (math.cos(a) * 1.45, y - 0.4, math.sin(a) * 1.45),
                (math.cos(a) * 1.45, y + 1.2, math.sin(a) * 1.45),
                [(0, 0.42), (0.15, 0.5), (0.85, 0.5), (1, 0.42)],
                8,
            )
    # ---- a ram bar under and over the bundle, from the shield to the first disc
    for s in (-1, 1):
        rambar(p, [(1.2, -1.7, 2.8 * s), (1.2, 1.2, 3.55 * s), (1.2, 5.0, 3.0 * s), (1.0, 6.0, 2.0 * s)], 0.27, (1,))
    chips(p, 8, 5, "Secondary", 0.3)
    b.shine = dict(**LOOK)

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
