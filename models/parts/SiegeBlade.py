"""Siege blade: one thick iron blade with a slab back and a bright edge below, held in a huge keyed clamp at the root

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_siege import LOOK, V, absorber, buttress, hugerivet, keyblock, scars, stack

GRADE = "Siege"
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#d0d3d2"}
MESHES = {
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.404, 22.004, 6.344)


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
    b = Remake("SiegeBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0

    def side(sx, x, y=0, z=0):
        return face((sx * x, y, z), Y, Z, (sx, 0, 0))

    kept = b.node("keep")
    kept.bevel = 0

    def lowdome(at, out, r):
        at, n = Vector(at), Vector(out).normalized()
        spun(kept, "Accent", at - n * 0.05, at + n * r * 0.6, [(0, r), (1, r * 0.55)], 8)

    # ---- the blade body
    p.slab("Primary", frame((-0.7, 0, 0), Y, Z), [(-12.5, -3.2), (12.0, -3.2), (16.2, -2.6), (19.2, -1.0), (22.0, 1.5), (19.6, 3.4), (-12.5, 3.4)], 1.4, 0.2)
    # ---- the edge: one long ground steel wedge, curving up into the point
    st = [
        (-11.0, -5.2, -2.9),
        (-10.0, -5.85, -2.9),
        (-2.0, -5.9, -2.9),
        (6.0, -5.9, -2.9),
        (12.0, -5.75, -2.9),
        (15.0, -5.1, -2.55),
        (17.6, -3.9, -1.75),
        (19.8, -2.1, -0.5),
        (21.2, -0.4, 0.7),
        (21.98, 1.35, 1.6),
    ]
    p.loft(
        "Detail",
        F,
        [[(-0.86, y, hi), (-0.5, y, hi - (hi - lo) * 0.42), (-0.05, y, lo), (0.05, y, lo), (0.5, y, hi - (hi - lo) * 0.42), (0.86, y, hi)] for y, lo, hi in st],
    )
    pipe(p, "Secondary", [(0, y, hi) for y, lo, hi in st[1:-1]], 0.3, 6, 2)
    for sx in (-1, 1):
        pipe(p, "Hardware", [(sx * 0.9, y, hi + 0.25) for y, lo, hi in st[1:-1]], 0.2, 6, 2)
    # ---- the thick back: stepped slabs, each keyed to the next, with huge rivets
    for i, (y0, y1, zt) in enumerate(((-12.6, -4.4, 4.55), (-4.0, 4.4, 4.3), (4.8, 12.6, 4.05), (13.0, 19.4, 3.75))):
        o = [(y0, 2.5), (y1, 2.5), (y1, zt - 0.7), (y1 - 0.7, zt), (y0 + 0.7, zt), (y0, zt - 0.7)]
        p.slab("Secondary", frame((-1.15, 0, 0), Y, Z), o, 2.3, 0.26)
        for sx in (-1, 1):
            for k in (0.13, 0.32, 0.5, 0.68, 0.87):
                hugerivet(p, (sx * 1.14, y0 + (y1 - y0) * k, 3.3), (sx, 0, 0), 0.34)
            scars(p, side(sx, 1.15, (y0 + y1) / 2 + 0.6, 2.75), 1, 1.6, 0.15, 0, 40 + i * 2 + sx)
        buttress(p, (0, y0 + 0.8, zt - 0.1), (0, y1 - 0.6, zt - 0.1), (0, 0, 1), 1.5 - i * 0.14, 1.2, "Primary")
    # ---- both flats: outer slabs between thick bands, buttress ribs down to the edge
    for sx in (-1, 1):
        for i, (y0, y1) in enumerate(((-11.0, -4.9), (-3.1, 4.0), (5.8, 11.6), (13.4, 16.8))):
            if i == 3:
                continue
            top = 2.3
            bot = -2.6 if i < 3 else -1.6
            fr = side(sx, 0.68, (y0 + y1) / 2, 0)
            w = (y1 - y0) / 2
            o = box(-w, bot, w, top, 0.8)
            z = stack(p, fr, o, ("Primary", "Secondary"), 0.34, 0.42, 0)
            n = fr.to_3x3() @ V(0, 0, 1)
            for u in (-w + 1.0, w - 1.0):
                for v in (bot + 0.95, top - 0.95):
                    hugerivet(p, fr @ V(u, v, z), n, 0.34, "Detail" if i % 2 else "Accent")
            if i == 1:
                p.slab("Hardware", fr @ Matrix.Translation((0, -0.15, z - 0.05)), box(-w * 0.32, -1.0, w * 0.32, 1.0, 0.25), 0.1, 0.03)
                for v in (-0.55, 0.1, 0.75):
                    p.slab("Primary", fr @ Matrix.Translation((0, v - 0.15, z)), box(-w * 0.26, -0.17, w * 0.26, 0.17, 0.08), 0.2, 0.05)
            scars(p, fr, 3, w * 0.7, 1.6, z, 7 + i * 3 + sx)
    for y in (-4.0, 4.9, 12.5):
        p.slab("Primary", frame((-1.45, y - 0.75, -3.0), X, Y), box(0, 0, 2.9, 1.5, 0.4), 0.7, 0.14)
        p.slab("Accent", frame((-1.5, y - 0.22, -2.5), X, Y), box(0, 0, 3.0, 0.44, 0.1), 5.0, 0.08)
        for sx in (-1, 1):
            p.slab("Primary", side(sx, 0.7, y, -0.1), box(-0.75, -2.9, 0.75, 2.9, 0.3), 0.72, 0.14)
            keyblock(p, side(sx, 1.4, y, 1.5), 1.3, 1.1, 0.3, "Secondary")
            keyblock(p, side(sx, 1.4, y, -1.3), 1.3, 1.1, 0.3, "Secondary")
            hugerivet(p, (sx * 1.42, y, 0.1), (sx, 0, 0), 0.42)
    for sx in (-1, 1):
        for v in (-1.0, 1.1):
            absorber(p, (sx * 1.72, -11.0, v), (sx * 1.72, -5.0, v), 0.4)
        p.slab("Secondary", frame((sx * 0.82 - 0.12, 0, 0), Y, Z), box(-11.0, -3.35, 13.5, -2.45, 0.3), 0.24, 0.07)
        for j in range(12):
            lowdome((sx * 0.93, -10.2 + j * 2.09, -2.9), (sx, 0, 0), 0.4)
    for sx in (-1, 1):
        # third segment: one big ram between riveted shoes; hydraulic lines run from the clamp along the back
        absorber(p, (sx * 1.5, 5.9, 0.1), (sx * 1.5, 11.6, 0.1), 0.52)
        for v in (-1.25, 1.35):
            braid(
                p,
                [
                    (sx * 1.5, -11.2, v * 2.1),
                    (sx * 1.85, -8.0, v * 1.5),
                    (sx * 1.85, -4.0, v * 1.35),
                    (sx * 1.85, 0.5, v * 0.95),
                    (sx * 1.5, 4.0, v * 0.9),
                    (sx * 1.6, 5.9, v * 0.7),
                ],
                0.17,
                "Accent",
                "Hardware",
            )
        # the point: a thick shoe over the tip
        z = stack(
            p,
            side(sx, 0.68, 0, 0),
            (
                [(13.6, -1.9), (17.0, -1.6), (20.4, 1.4), (19.0, 2.4), (13.6, 2.4)]
                if sx > 0
                else [(-13.6, 2.4), (-19.0, 2.4), (-20.4, 1.4), (-17.0, -1.6), (-13.6, -1.9)]
            ),
            ("Secondary", "Primary"),
            0.26,
            0.38,
            0,
        )
        for u, v in ((17.4, -0.3), (18.5, 0.8), (16.6, 1.7), (14.5, 1.7), (14.4, -1.0), (15.9, -0.85)):
            lowdome(side(sx, 0.68, 0, 0) @ V(sx * u, v, z), (sx, 0, 0), 0.34)
    # rivet rows on the shoulders of the back, a seam of bolts behind the edge
    for y0, zt in ((-12.6, 4.55), (-4.0, 4.3), (4.8, 4.05), (13.0, 3.75)):
        for x in (-0.85, 0.85):
            for k in range(5):
                hugerivet(p, (x, y0 + 1.3 + k * (1.45 if y0 < 13 else 1.05), zt), (0, 0, 1), 0.22, "Detail" if k % 2 else "Accent")
    for i in range(8):
        a = TAU * i / 8 + 0.4
        hugerivet(p, (math.cos(a) * 1.75, -21.2, math.sin(a) * 1.75), (math.cos(a), 0, math.sin(a)), 0.2, "Detail")
    # ---- the root clamp: two thick jaws, keyed and riveted, with a ram along the back
    p.slab("Hardware", frame((-0.95, 0, 0), Y, Z), box(-20.8, -4.6, -11.0, 4.6, 0.8), 1.9, 0.2)
    jaw = [(-4.6, -5.1), (2.6, -5.1), (5.0, -2.9), (5.0, 3.4), (3.2, 5.2), (-4.6, 5.2)]
    for sx in (-1, 1):
        fr = side(sx, 0.8, -15.8, 0)
        o = jaw if sx > 0 else [(-u, v) for u, v in reversed(jaw)]
        z = stack(
            p,
            fr,
            o,
            ("Primary", "Secondary"),
            0.42,
            0.46,
            0.34,
            [(sx * u, v) for u, v in ((-3.3, -3.8), (-0.5, -3.8), (2.0, -3.8), (-3.3, 3.9), (-0.5, 3.9), (2.4, 3.9), (3.6, 1.4), (3.6, -1.4), (-3.3, 0))],
        )
        p.slab("Accent", side(sx, 0.8 + z - 0.05, -16.0, 0), box(-2.2, -2.4, 2.2, 2.4, 0.7), 0.14, 0.04)
        p.slab("Primary", side(sx, 0.8 + z, -16.0, 0), box(-1.9, -2.1, 1.9, 2.1, 0.6), 0.24, 0.08)
        for u in (-1.0, 1.0):
            for v in (-1.2, 1.2):
                hugerivet(p, (sx * (1.04 + z), -16.0 + u, v), (sx, 0, 0), 0.4, "Detail")
        for v in (-2.6, 2.6):
            pipe(p, "Hardware", [(sx * 1.1, -20.6, v), (sx * 1.75, -19.0, v * 1.05), (sx * 1.75, -13.0, v * 1.05), (sx * 1.0, -11.2, v * 0.8)], 0.24, 8, 3)
    for y in (-19.3, -12.8):
        for z in (-5.0, 5.0):
            p.slab("Secondary", frame((-1.5, y - 0.6, z - 0.35), X, Y), box(0, 0, 3.0, 1.2, 0.3), 0.7, 0.14)
            for sx in (-1, 1):
                hugerivet(p, (sx * 1.5, y, z), (sx, 0, 0), 0.3)
    for y in (-17.6, -14.4):
        p.slab("Primary", frame((-0.9, y - 0.9, 4.7), X, Y), box(0, 0, 1.8, 1.8, 0.4), 0.7, 0.14)
        for x in (-0.45, 0.45):
            hugerivet(p, (x, y, 5.4), (0, 0, 1), 0.34)
    # ---- the round bearing behind
    spun(p, "Hardware", (0, -22.0, 0), (0, -20.6, 0), [(0, 1.7), (0.2, 2.0), (1, 2.0)], 36)
    p.slab("Primary", face((0, -20.6, 0), X, Z, (0, -1, 0)), box(-1.8, -4.2, 1.8, 4.2, 0.7), 0.5, 0.16)
    for z in (-3.1, 3.1):
        for x in (-0.9, 0.9):
            hugerivet(p, (x, -21.1, z), (0, -1, 0), 0.4)
    chips(p, 16, 8, "Secondary", 0.5)
    chips(p, 12, 5, "Primary", 0.5)
    b.shine = dict(**dict(LOOK, Detail=(0.55, 0.24)))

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
