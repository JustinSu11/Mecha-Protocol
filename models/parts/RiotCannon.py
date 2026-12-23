"""Tier 4 Riot cannon: one white-sleeved barrel with a box muzzle brake, a black receiver under hinged shield plates, caged machinery, ram bars, black and yellow edge

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_riot import LOOK, V3, cage, edge, hexrow, hinge, rambar, shield

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4"}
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
OVER = (5.354, 18.054, 5.817)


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
    b = Remake("RiotCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main

    def beam(ch, x0, x1, z0, z1, y0, y1, c=0.3):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    def lathe(ch, y0, y1, r, c=0.12, sides=32):
        spun(p, ch, (0, y0, 0), (0, y1, 0), [(0, r - c), (c / (y1 - y0), r), (1 - c / (y1 - y0), r), (1, r - c)], sides)

    def bolts_round(y, r, n, size=0.26, turn=0.0):
        for i in range(n):
            a = TAU * i / n + turn
            e = V3(math.cos(a), 0, math.sin(a))
            at = V3(0, y, 0) + e * (r - 0.05)
            spun(p, "Detail", at, at + e * 0.3, [(0, size), (0.7, size), (1, size * 0.65)], 6)

    # ---- receiver: black, two steel seams, dark belly between
    beam("Primary", -3.3, 2.5, -3.3, 3.3, -15.4, -3.6, 0.9)
    for y in (-15.2, -10.2, -4.4):
        beam("Hardware", -3.55, 2.75, -3.55, 3.55, y - 0.35, y + 0.35, 1.0)
    # breech end: stepped, with a round buffer and a back shield
    beam("Hardware", -2.8, 2.3, -2.8, 2.8, -16.4, -15.3, 0.8)
    lathe("Detail", -17.3, -16.3, 1.7)
    lathe("Accent", -16.9, -16.5, 1.86, 0.06)
    lathe("Hardware", -18.0, -17.2, 1.15)
    back = face((-0.25, -16.45, 0), X, Z, (0, -1, 0))
    for s in (-1, 1):
        fr = face((-0.25 + s * 3.0, -16.0, 0), X, Z, (s * 0.35, -1, 0))
        shield(p, fr, 2.2, 6.6, "Secondary", "Primary", 0.4, False, True)
        pipe(p, "Hardware", [(-0.25 + s * 1.8, -15.8, 2.2), (-0.25 + s * 2.8, -15.7, 2.2)], 0.35, 8, 1)
        pipe(p, "Hardware", [(-0.25 + s * 1.8, -15.8, -2.2), (-0.25 + s * 2.8, -15.7, -2.2)], 0.35, 8, 1)
    for z in (-4.1, 4.1):
        rambar(p, [(-2.8, -15.6, z * 0.7), (-2.8, -17.4, z), (2.3, -17.4, z), (2.3, -15.6, z * 0.7)], 0.38)

    # ---- outer side (+x): a machinery bay with cylinders, a drive drum and hoses behind a mesh cage
    beam("Hardware", 2.4, 3.0, -2.7, 2.7, -14.4, -5.2, 0.25)
    for z in (-1.9, 1.9):
        spun(p, "Detail", (3.25, -13.6, z), (3.25, -8.6, z), [(0, 0.35), (0.06, 0.62), (0.94, 0.62), (1, 0.35)], 16)
        for y in (-13.0, -10.9, -9.2):
            spun(p, "Accent", (3.25, y, z), (3.25, y + 0.35, z), [(0, 0.62), (0.2, 0.74), (0.8, 0.74), (1, 0.62)], 16)
    spun(p, "Detail", (2.9, -7.0, 0), (3.85, -7.0, 0), [(0, 1.5), (0.6, 1.5), (0.75, 1.2), (1, 1.1)], 28)
    boltring(p, (3.82, -7.0, 0), Y, Z, 0.8, 6, 0.2)
    for k in range(5):
        beam("Detail", 3.0, 3.55, -1.0, 1.0, -13.2 + k * 0.8, -12.82 + k * 0.8, 0.12)
    braid(p, [(3.2, -9.2, 0.5), (3.7, -8.8, 0.9), (3.4, -8.0, 0.3)], 0.2, "Accent")
    braid(p, [(3.2, -9.2, -0.5), (3.7, -8.8, -1.0), (3.4, -8.0, -0.4)], 0.2, "Accent")
    cage(p, face((3.0, -9.8, 0), Y, Z, X), 8.8, 5.0, 1.15, 1.15, 0.1, 0.25)
    # ---- hinged white shields over the top and bottom edges, slanted, outer and mech side
    for s in (-1, 1):
        n = V3(0.62, 0, 0.78 * s).normalized()
        up = V3(-0.78, 0, 0.62 * s).normalized()
        fr = face(V3(2.55, -9.8, 3.45 * s), Y, up, n)
        shield(p, fr, 9.6, 2.7, "Secondary", "Primary", 0.45, True, True)
        n2 = V3(-0.62, 0, 0.78 * s).normalized()
        up2 = V3(0.78, 0, 0.62 * s).normalized()
        shield(p, face(V3(-3.2, -9.8, 3.5 * s), Y, up2, n2), 9.6, 2.5, "Secondary", "Primary", 0.45, False, False)
        # top and bottom deck: hatch, caged dial, lifting rail
        deck = face((-0.35, -9.8, 3.55 * s), Y, X, (0, 0, s))
        p.slab("Primary", deck, box(-4.6, -1.7, 4.6, 1.7, 0.5), 0.45, 0.1)
        cage(p, deck @ Matrix.Translation((-1.6, 0, 0.4)), 4.4, 2.5, 0.6, 0.8, 0.08, 0.18)
        for k in range(4):
            p.slab("Hardware", deck @ Matrix.Translation((1.6 + k * 0.65, 0, 0.42)), box(-0.18, -1.1, 0.18, 1.1, 0.08), 0.25, 0.04)
        hexrow(p, deck, (-4.2, -1.3), (4.2, -1.3), 7, 0.46)
        hexrow(p, deck, (-4.2, 1.3), (4.2, 1.3), 7, 0.46)
    # ---- mech side: round black bearing
    lug(p, (-6.0, -9.8, 0), (-3.4, -9.8, 0), 2.9)
    spun(p, "Hardware", (-4.0, -9.8, 0), (-3.1, -9.8, 0), [(0, 3.2), (0.5, 3.35), (1, 3.35)], 8)
    boltring(p, (-4.05, -9.8, 0), Y, Z, 3.05, 8, 0.24)

    # ---- gun shield at the receiver front: two slanted white plates round the barrel, hinged, warning edge
    beam("Hardware", -3.6, 3.0, -3.6, 3.6, -3.9, -3.0, 0.9)
    for s in (-1, 1):
        fr = face((0, -2.7, 3.5 * s), X, (0, -0.32, s), (0, 1, 0.32 * s))
        shield(p, fr @ Matrix.Translation((-0.15, 0, 0)), 8.6, 3.2, "Secondary", "Primary", 0.45, False, False)
        edge(p, fr @ Matrix.Translation((-0.15, 0.95, 0.72)), 7.2, 0.9)
        hinge(p, fr, -2.4, 1.95, 1.6, 0.38, 0.25)
        hinge(p, fr, 2.1, 1.95, 1.6, 0.38, 0.25)

    # ---- the barrel: one thick tube standing clear, long white sleeve, black clamps, two yellow bands
    lathe("Hardware", -3.2, -0.6, 3.0, 0.25)
    bolts_round(-1.9, 3.0, 10, 0.3)
    lathe("Secondary", -0.6, 6.0, 2.6)
    lathe("Accent", 0.1, 0.9, 2.74, 0.08)
    lathe("Hardware", 6.0, 7.4, 2.9, 0.2)
    bolts_round(6.7, 2.9, 10, 0.3, 0.3)
    lathe("Secondary", 7.4, 11.8, 2.4)
    lathe("Accent", 10.6, 11.2, 2.54, 0.08)
    lathe("Hardware", 11.8, 13.4, 1.75)
    for y in (12.1, 12.7):
        lathe("Detail", y, y + 0.25, 2.0, 0.05)
    for y0 in (2.0, 8.4):
        for i in range(8):
            a = TAU * i / 8 + 0.4
            R = 2.6 if y0 < 6 else 2.4
            fr = face((math.cos(a) * (R - 0.06), y0 + 1.0, math.sin(a) * (R - 0.06)), Y, (-math.sin(a), 0, math.cos(a)), (math.cos(a), 0, math.sin(a)))
            p.slab("Hardware", fr, box(-1.1, -0.22, 1.1, 0.22, 0.2), 0.12, 0.03)
    # ---- muzzle brake: collar, open chambers with side baffles, warning edge
    lathe("Hardware", 13.2, 14.1, 2.8, 0.2)
    bolts_round(13.65, 2.8, 8, 0.28)
    lathe("Hardware", 14.0, 17.4, 1.5)
    for y0, y1 in ((14.1, 14.9), (15.55, 16.35), (17.0, 18.0)):
        beam("Primary", -3.3, 3.3, -2.8, 2.8, y0, y1, 0.9)
    for s in (-1, 1):
        beam("Secondary", -2.2, 2.2, min(s * 2.7, s * 3.25), max(s * 2.7, s * 3.25), 14.0, 17.9, 0.2)
        edge(p, face((0, 15.95, 3.27 * s), Y, X, (0, 0, s)), 3.7, 1.4, 0.02)
        for y in (14.5, 15.95, 17.45):
            spun(p, "Detail", (s * 3.2, y, 0), (s * 3.6, y, 0), [(0, 0.45), (0.7, 0.45), (1, 0.3)], 6)
    spun(p, "Hardware", (0, 17.6, 0), (0, 18.02, 0), [(0, 1.5), (0.99, 1.5), (1, 0.9)], 24)
    hoop(p, "Detail", 17.8, 18.05, 1.1, 1.75, 0.08, 28)

    # ---- two short recoil cylinders beside the barrel, high and low on the outer side, chrome rods to lugs on the middle clamp
    for s in (-1, 1):
        x, z = 1.8, 3.6 * s
        spun(p, "Hardware", (x, -3.4, z), (x, 2.4, z), [(0, 0.7), (0.05, 0.98), (0.95, 0.98), (1, 0.75)], 20)
        for y, ch in ((-2.0, "Accent"), (1.0, "Secondary")):
            spun(p, ch, (x, y, z), (x, y + 0.6, z), [(0, 0.98), (0.15, 1.13), (0.85, 1.13), (1, 0.98)], 20)
        spun(p, "Detail", (x, 2.4, z), (x, 6.7, z), [(0, 0.42), (1, 0.42)], 14)
        spun(p, "Hardware", (x, 2.3, z), (x, 2.9, z), [(0, 0.85), (0.8, 0.8), (1, 0.55)], 14)
        spun(p, "Detail", (x, 6.3, z), (x, 7.2, z), [(0, 0.5), (0.2, 0.68), (0.8, 0.68), (1, 0.45)], 6)
        pipe(p, "Hardware", [(1.1, 6.7, 2.5 * s), (x, 6.7, z)], 0.6, 10, 1)
        pipe(p, "Hardware", [(x, -1.0, z), (1.0, -1.0, 2.2 * s)], 0.55, 8, 1)
        braid(p, [(0.3, -3.0, 3.9 * s), (-1.0, -1.8, 4.1 * s), (-1.4, -0.4, 3.3 * s), (-1.2, 0.6, 2.3 * s)], 0.26, "Accent")

    # ---- ram bars framing the machinery cage on the outer side
    rambar(p, [(3.0, -15.0, 3.0), (4.9, -14.0, 3.0), (4.9, -5.6, 3.0), (3.0, -4.6, 3.0)], 0.36, (1,))
    rambar(p, [(3.0, -15.0, -3.0), (4.9, -14.0, -3.0), (4.9, -5.6, -3.0), (3.0, -4.6, -3.0)], 0.36, (1,))
    # mech side: a hatch plate and a warning edge behind and ahead of the bearing
    for y, w in ((-14.1, 1.9), (-5.3, 1.9)):
        fr = face((-3.32, y, 0), Y, Z, (-1, 0, 0))
        p.slab("Secondary", fr, box(-w / 2, -2.2, w / 2, 2.2, 0.35), 0.35, 0.09)
        edge(p, fr @ Matrix.Translation((0, -1.5, 0.36)), w - 0.2, 0.8)
        hexrow(p, fr, (-w / 2 + 0.35, 1.75), (w / 2 - 0.35, 1.75), 2, 0.36)
        for k in range(3):
            p.slab("Hardware", fr @ Matrix.Translation((0, -0.35 + k * 0.55, 0.32)), box(-w * 0.32, -0.13, w * 0.32, 0.13, 0.06), 0.12, 0.03)
    chips(p, 14, 7, "Secondary", 0.45)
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
