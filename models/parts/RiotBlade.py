"""Tier 4 Riot blade: one long ground edge, a ram bar as its back, shield plates on both flats, a caged clamp at the root

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_riot import LOOK, V3, cage, clampblock, edge, hexrow, hinge, rambar, shield

GRADE = "Riot"
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.124, 22.424, 6.129)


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
    b = Remake("RiotBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    # stations: y, cutting edge z, back z
    ST = [
        (-16.0, -3.3, 2.5),
        (-11.0, -4.3, 2.7),
        (-2.0, -4.7, 2.7),
        (8.0, -5.4, 2.8),
        (12.5, -5.9, 4.3),
        (15.0, -5.3, 2.6),
        (18.5, -3.2, 1.8),
        (22.0, 0.5, 1.0),
    ]

    def at_y(y, k):
        for i in range(len(ST) - 1):
            a, c = ST[i], ST[i + 1]
            if a[0] <= y <= c[0]:
                return a[k] + (c[k] - a[k]) * (y - a[0]) / (c[0] - a[0])
        return ST[-1][k]

    def grind(y, ze, zb):
        return ze + min(2.9, (zb - ze) * 0.65)

    body, lip = [], []
    for y, ze, zb in ST:
        g = grind(y, ze, zb)
        t = 0.7 if y < 21 else 0.2
        body.append([(-t, y, g), (-t, y, zb - 0.2), (-t * 0.6, y, zb), (t * 0.6, y, zb), (t, y, zb - 0.2), (t, y, g)])
        lip.append([(-t - 0.04, y, g + 0.06), (-0.07, y, ze), (0.07, y, ze), (t + 0.04, y, g + 0.06)])
    p.loft("Primary", F, body, True)
    p.loft("Detail", F, lip, True)
    for s in (-1, 1):
        pipe(p, "Hardware", [(s * 0.74, y, grind(y, ze, zb) + 0.12) for y, ze, zb in ST[:-1]], 0.17, 6, 1)
    # ---- thick back: a black rail on the spine and a ram bar over it
    pipe(p, "Hardware", [(0, y, zb + 0.1) for y, ze, zb in ST[:-2]], 0.8, 10, 1)
    rambar(p, [(0, -15.6, 3.6), (0, -11.5, 4.9), (0, -1.5, 4.9), (0, 8.5, 4.9), (0, 11.5, 5.1), (0, 14.6, 3.2)], 0.58, (1, 3))
    for y, z in ((-11.5, 4.9), (-1.5, 4.9), (8.5, 4.9), (11.5, 5.1)):
        clampblock(p, (0, y, z), Y, 0.58)
        for s in (-1, 1):
            p.slab("Detail", face((s * 0.85, y, at_y(y, 2) + 0.5), V3(0, s, 0), Z, (s, 0, 0)), box(-0.6, -1.3, 0.6, 1.3, 0.25), 0.25, 0.07)
            for dz in (-0.7, 0.5):
                p.bolt(face((s * 1.1, y, at_y(y, 2) + 0.5), V3(0, s, 0), Z, (s, 0, 0)), 0, dz, 0, 0.28, "Hardware")
    # ---- both flats: shield plates, warning edge, bolts, ties
    for s in (-1, 1):
        out = (s, 0, 0)
        ax = V3(0, s, 0)
        for y, w, h, z, ch, inner, lean in (
            (-8.6, 7.6, 3.9, 0.7, "Secondary", "Primary", 0.08),
            (0.6, 7.8, 3.4, 0.5, "Secondary", "Primary", 0.08),
            (9.0, 6.6, 3.0, 0.15, "Secondary", "Primary", 0.08),
        ):
            f = face((s * 0.72, y, z), ax, Z, out) @ Matrix.Rotation(lean * s if False else lean, 4, "Z")
            shield(p, f, w, h, ch, inner, 0.4, False, True)
            for k in (-1, 1):
                hinge(p, f @ Matrix.Translation((0, 0, 0.18)), k * w * 0.24, h / 2 + 0.3, 1.6, 0.32, 0.25)
        for y in (-4.1, 5.1):
            fr = face((s * 0.72, y, -0.1), ax, Z, out)
            p.slab("Hardware", fr, box(-0.55, -2.6, 0.55, 2.6, 0.25), 0.65, 0.12)
            hexrow(p, fr, (0, -2.0), (0, 2.0), 4, 0.65, 0.3)
        # steel rivets along the ground edge and the point guard
        fr = face((s * 0.72, 0, 0), ax, Z, out)
        for i in range(16):
            y = -13.0 + i * 1.9
            p.bolt(fr, s * y, grind(y, at_y(y, 1), at_y(y, 2)) + 0.65, 0, 0.24, "Detail")
        fr = face((s * 0.72, 15.4, -0.7), ax, Z, out)
        shield(p, fr, 3.0, 2.8, "Primary", "Secondary", 0.35, False, False)
        edge(p, face((s * 1.25, 15.4, -1.7), ax, Z, out), 2.4, 0.55, 0.0)

    # ---- root: clamp that holds the blade
    def block(ch, x0, x1, z0, z1, y0, y1, c=0.35):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    block("Hardware", -1.25, 1.25, -4.0, 4.0, -20.2, -14.4)
    block("Primary", -1.75, 1.75, -4.6, 4.6, -20.6, -19.5, 0.5)
    block("Secondary", -1.7, 1.7, 2.4, 4.7, -15.6, -13.9, 0.4)
    block("Secondary", -1.7, 1.7, -4.6, -2.4, -15.6, -13.9, 0.4)
    block("Accent", -1.55, 1.55, -2.5, 2.5, -15.0, -14.3, 0.3)
    for s in (-1, 1):
        out = (s, 0, 0)
        ax = V3(0, s, 0)
        for z in (-3.5, 3.55):
            fr = face((s * 1.7, -14.75, z), ax, Z, out)
            p.bolt(fr, -0.35, 0, 0, 0.34, "Detail")
            p.bolt(fr, 0.35, 0, 0, 0.34, "Detail")
        fr = face((s * 1.75, -20.05, 0), ax, Z, out)
        hexrow(p, fr, (0, -3.6), (0, 3.6), 6, 0, 0.28)
        # hydraulics under a mesh cage
        for z in (-1.4, 1.4):
            spun(p, "Detail", (s * 1.05, -19.4, z), (s * 1.05, -15.8, z), [(0, 0.3), (0.08, 0.55), (0.6, 0.55), (0.64, 0.32), (1, 0.3)], 14)
            spun(p, "Accent", (s * 1.05, -18.4, z), (s * 1.05, -17.9, z), [(0, 0.58), (0.2, 0.66), (0.8, 0.66), (1, 0.58)], 14)
        cage(p, face((s * 1.35, -17.4, 0), ax, Z, out), 3.6, 6.0, 0.45, 0.85, 0.09, 0.2)
    # ---- guard bar under the root, mount and bearing
    rambar(p, [(0, -20.0, -4.2), (0, -18.4, -5.6), (0, -14.6, -5.6), (0, -12.2, -4.2)], 0.42, (1,))
    rambar(p, [(0, -20.0, 4.2), (0, -18.4, 5.5), (0, -15.6, 4.6)], 0.42, ())
    lug(p, (0, -22.0, 0), (0, -20.4, 0), 2.0)
    chips(p, 16, 4, "Secondary", 0.35)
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
