"""Tier 4 Riot flak gun: twin short barrels with flash cones, shell clips under mesh cages above and below, shield plates, ram bar frame

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_riot import LOOK, V3, cage, clampblock, rambar, shield

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.224, 15.004, 6.824)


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
    b = Remake("RiotFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    kp = b.node("keep")

    def block(ch, x0, x1, z0, z1, y0, y1, c=0.4):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    # ---- two thick barrels, side by side, one a little higher
    for bx, bz in ((-2.65, -1.15), (2.65, 1.15)):
        m = Matrix.Translation((bx, 0, bz))
        tube(p, "Hardware", [(-1.0, 0.55), (-1.0, 1.25), (13.0, 1.25), (13.0, 0.55)], 20, m)
        hoop(p, "Primary", 0.8, 2.0, 1.1, 1.95, 0.2, 20, m)
        hoop(p, "Detail", 1.95, 2.3, 1.1, 1.75, 0.08, 20, m)
        coil(p, "Detail", (bx, 2.2, bz), (bx, 7.0, bz), 1.6, 6, 0.23, 5, 14)
        hoop(p, "Primary", 6.9, 8.0, 1.1, 1.95, 0.2, 20, m)
        hoop(p, "Secondary", 8.0, 10.3, 1.1, 1.62, 0.15, 20, m)
        hoop(p, "Accent", 8.7, 9.3, 1.3, 1.72, 0.08, 20, m)
        hoop(p, "Detail", 10.3, 10.9, 1.1, 1.78, 0.12, 20, m)
        # wide flash cone
        tube(p, "Primary", [(10.9, 1.0), (10.9, 1.55), (11.5, 1.55), (14.45, 2.4), (14.45, 2.05), (11.8, 1.0)], 22, m)
        hoop(kp, "Accent", 14.25, 15.0, 2.02, 2.48, 0.14, 20, m)
        hoop(p, "Hardware", 12.5, 13.0, 1.7, 2.08, 0.1, 22, m)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            e = V3(math.cos(a), 0, math.sin(a))
            o = V3(bx, 0, bz)
            pipe(p, "Detail", [o + e * 1.68 + V3(0, 11.0, 0), o + e * 2.33 + V3(0, 13.6, 0)], 0.14, 6, 1)
            p.bolt(face(o + e * 1.93 + V3(0, 7.45, 0), Y, e.cross(V3(0, 1, 0)), e), 0, 0, 0, 0.25, "Detail")
    # ---- short heavy cradle: dark core with armor frames
    block("Hardware", -4.3, 4.3, -2.8, 2.8, -11.4, 0.4, 1.0)
    for y in (-11.2, -5.6, -0.3):
        block("Primary", -4.7, 4.7, -3.15, 3.15, y - 0.45, y + 0.45, 1.1)
    for bx, bz in ((-2.65, -1.15), (2.65, 1.15)):
        m = Matrix.Translation((bx, 0, bz))
        hoop(p, "Detail", 0.3, 1.0, 1.2, 2.2, 0.15, 20, m)
        boltring(p, (bx, 1.0, bz), X, Z, 1.95, 8, 0.2)
    # breech tubes and feed gears between the clips
    for s in (-1, 1):
        for x in (-2.7, 0, 2.7):
            spun(p, "Detail", (x, -9.8, s * 2.9), (x, -1.6, s * 2.9), [(0, 0.4), (0.05, 0.6), (0.95, 0.6), (1, 0.4)], 10)
            for y in (-8.4, -3.4):
                spun(p, "Accent", (x, y, s * 2.9), (x, y + 0.5, s * 2.9), [(0, 0.65), (0.2, 0.76), (0.8, 0.76), (1, 0.65)], 10)
    # ---- clips of big shells above and below
    for s in (-1, 1):
        zc = s * 4.45
        for i in range(5):
            x = -3.4 + i * 1.7
            spun(p, "Detail", (x, -10.2, zc), (x, -4.6, zc), [(0, 0.55), (0.02, 0.8), (0.07, 0.8), (0.09, 0.62), (0.13, 0.76), (1, 0.74)], 12)
            spun(p, "Accent", (x, -4.6, zc), (x, -3.9, zc), [(0, 0.78), (1, 0.76)], 12)
            spun(p, "Secondary", (x, -3.9, zc), (x, -1.6, zc), [(0, 0.72), (0.4, 0.66), (0.8, 0.42), (1, 0.1)], 12)
        for y in (-8.6, -5.6):
            block("Hardware", -4.55, 4.55, zc - s * 0.95 - 0.25, zc - s * 0.95 + 0.25, y - 0.4, y + 0.4, 0.12)
            pipe(
                p,
                "Primary",
                [(-4.45, y, s * 2.8), (-4.45, y, s * 5.2), (-3.9, y, s * 5.55), (3.9, y, s * 5.55), (4.45, y, s * 5.2), (4.45, y, s * 2.8)],
                0.27,
                8,
                1,
            )
        cage(p, face((0, -6.0, s * 5.4), V3(s, 0, 0), Y, (0, 0, s)), 8.6, 8.4, 1.1, 1.25, 0.11, 0.27)
    # ---- side shields: white hinged plates on brackets, one each side
    for s in (1, -1):
        for y in (-9.0, -2.6):
            pipe(p, "Hardware", [(s * 4.2, y, 0), (s * 5.15, y, 0)], 0.55, 8, 1)
        shield(p, face((s * 5.05, -5.7, 0.0), V3(0, s, 0), Z, (s, 0, 0)), 9.6 if s > 0 else 8.4, 5.2, "Secondary", "Primary", 0.42, True, True)
    cage(p, face((5.62, -5.7, 0.5), Y, Z, X), 5.0, 1.7, 0.28, 1.25, 0.15, 0.18)
    # the hazard strips of the side shields again, as whole yellow plates that the plain model keeps
    for s, w in ((1, 9.6), (-1, 8.4)):
        g = face((s * 5.05, -5.7, 0.0), V3(0, s, 0), Z, (s, 0, 0)) @ Matrix.Translation((0, -2.04, 0.6))
        kp.slab("Accent", g, box(-w / 2 + 0.05, -0.55, w / 2 - 0.05, 0.55), 0.14, 0.02)
        for i in range(5):
            x = -w / 2 + 0.5 + (w - 1.6) / 4 * i
            kp.slab("Primary", g @ Matrix.Translation((0, 0, 0.12)), [(x - 0.45, -0.5), (x + 0.15, -0.5), (x + 0.6, 0.5), (x, 0.5)], 0.07, 0.01)
    # ---- slanted front shields above and below the barrel roots
    for s in (-1, 1):
        a = math.radians(38)
        f = face((0, 1.35, s * 3.85), V3(-s, 0, 0), (0, -math.sin(a), s * math.cos(a)), (0, math.cos(a), s * math.sin(a)))
        shield(p, f, 8.6, 2.7, "Secondary", "Primary", 0.4, False, True)
        for x in (-3.2, 3.2):
            pipe(p, "Hardware", [(x, -0.3, s * 2.9), (x, 1.2, s * 3.7)], 0.4, 8, 1)
    # ---- ram bar frame guarding the barrels
    for s in (-1, 1):
        for x in (-1, 1):
            rambar(p, [(x * 4.4, -0.3, s * 2.7), (x * 5.45, 2.6, s * 3.9), (x * 5.45, 9.4, s * 3.9)], 0.42, (1,))
        rambar(p, [(-5.45, 9.4, s * 3.9), (5.45, 9.4, s * 3.9)], 0.42, (0,))
    for x in (-1, 1):
        pipe(p, "Hardware", [(x * 5.45, 9.4, -3.9), (x * 5.45, 9.4, 3.9)], 0.42, 12, 1)
        for s in (-1, 1):
            spun(p, "Detail", (x * 5.45, 9.4, s * 3.9 - 0.6), (x * 5.45, 9.4, s * 3.9 + 0.6), [(0, 0.45), (0.2, 0.65), (0.8, 0.65), (1, 0.45)], 10)
        clampblock(p, (x * 5.45, 9.4, 0), Z, 0.42)
    # ---- back: shield plate, warning edge, caged recoil buffers
    fr = face((0, -11.9, 0), X, Z, (0, -1, 0))
    shield(p, fr, 8.4, 5.6, "Secondary", "Primary", 0.5, False, True)
    for x in (-2.2, 2.2):
        spun(p, "Detail", (x, -12.4, 0.7), (x, -14.0, 0.7), [(0, 0.9), (0.6, 0.9), (0.65, 0.65), (1, 0.6)], 18)
        spun(p, "Accent", (x, -13.0, 0.7), (x, -13.45, 0.7), [(0, 0.9), (0.2, 1.02), (0.8, 1.02), (1, 0.9)], 18)
    cage(p, fr @ Matrix.Translation((0, 0.7, 0.55)), 7.0, 2.6, 1.9, 0.9, 0.1, 0.24)
    # hoses from the cradle to the barrel roots
    for s in (-1, 1):
        pipe(p, "Accent", [(-4.1, -10.6, s * 2.4), (-5.2, -9.0, s * 3.6), (-5.2, -2.0, s * 3.8), (-4.0, 0.2, s * 3.0)], 0.28, 8, 5)
    # ---- bearing on the mech side
    lug(p, (-5.65, -5.5, 0), (-4.4, -5.5, 0), 2.9)
    chips(p, 16, 4, "Secondary", 0.4)
    b.shine = dict(**LOOK)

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
