"""Siege flak: two short thick barrels with wide flash cones, a clip of four big shells above and below, a short heavy cradle

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_siege import LOOK, V, absorber, buttress, hugerivet, keyblock, keyring, scars, stack

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.237, 15.037, 6.472)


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
    b = Remake("SiegeFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    BX = 2.7

    def along_x(sx):
        return Matrix.Translation((sx * BX, 0, 0))

    # ---- the cradle: dark machinery core, layered slabs on both sides, back plate
    p.slab("Hardware", frame((0, 0, -2.9), X, Y), box(-3.9, -12.8, 3.9, -2.4, 0.6), 5.8, 0.2)
    for sx in (-1, 1):
        fr = face((sx * 3.85, -7.6, 0), Y, Z, (sx, 0, 0))
        z = stack(p, fr, box(-5.3, -3.35, 5.3, 3.35, 1.1), ("Primary", "Secondary"), 0.6, 0.46, 0)
        for u in (-3.9, 0, 3.9):
            for v in (-2.05, 2.05):
                if u or sx > 0:
                    hugerivet(p, fr @ V(u, v, z), (sx, 0, 0), 0.36)
        scars(p, fr @ Matrix.Translation((-2.4, 0, 0)), 3, 0.9, 1.0, z, 11 + sx)
        scars(p, fr @ Matrix.Translation((2.4, 0, 0)), 3, 0.9, 1.0, z, 23 + sx)
    # +x side: a thick keyed hatch over the breech
    fr = face((5.05, -7.6, 0), Y, Z, (1, 0, 0))
    p.slab("Accent", fr, box(-1.55, -2.75, 1.55, 2.75, 0.5), 0.22, 0.06)
    stack(p, fr @ Matrix.Translation((0, 0, 0.15)), box(-1.3, -2.5, 1.3, 2.5, 0.5), ("Primary",), 0.4, 0, 0)
    for u in (-0.7, 0.7):
        for v in (-1.8, 1.8):
            hugerivet(p, fr @ V(u, v, 0.55), (1, 0, 0), 0.34, "Detail")
    for v in (-0.6, 0.15, 0.9):
        p.slab("Hardware", fr @ Matrix.Translation((0, v, 0.5)), box(-0.9, -0.17, 0.9, 0.17, 0.1), 0.12, 0.03)
    # ---- the round bearing on the mech side
    spun(p, "Hardware", (-6, -7.6, 0), (-4.9, -7.6, 0), [(0, 2.3), (0.2, 2.95), (0.8, 2.95), (1, 2.6)], 36)
    spun(p, "Primary", (-5.6, -7.6, 0), (-4.7, -7.6, 0), [(0, 3.15), (0.2, 3.35), (1, 3.35)], 36)
    for i in range(8):
        a = TAU * i / 8
        hugerivet(p, (-5.62, -7.6 + math.cos(a) * 2.75, math.sin(a) * 2.75), (-1, 0, 0), 0.25)
    # ---- back plate with its own two recoil stops
    fr = face((0, -12.6, 0), X, Z, (0, -1, 0))
    z = stack(p, fr, box(-5.0, -3.5, 5.0, 3.5, 1.2), ("Primary", "Secondary"), 0.6, 0.45, 0)
    for u in (-3.6, 3.6):
        for v in (-2.2, 2.2):
            hugerivet(p, fr @ V(u, v, z), (0, -1, 0), 0.42)
    for sx in (-1, 1):
        spun(p, "Primary", (sx * 1.7, -13.7, 0), (sx * 1.7, -14.5, 0), [(0, 1.3), (0.7, 1.3), (1, 1.05)], 20)
        spun(p, "Accent", (sx * 1.7, -14.1, 0), (sx * 1.7, -14.35, 0), [(0, 1.42), (1, 1.42)], 20)
        spun(p, "Detail", (sx * 1.7, -14.4, 0), (sx * 1.7, -14.95, 0), [(0, 0.7), (0.6, 0.7), (1, 0.4)], 14)
        braid(p, [(sx * 0.35, -13.8, 2.1), (sx * 0.5, -14.6, 1.2), (sx * 0.5, -14.6, -1.2), (sx * 0.35, -13.8, -2.1)], 0.24, "Accent", "Hardware")
    # ---- the front shield the barrels come out of
    fr = face((0, -2.7, 0), X, Z, (0, 1, 0))
    z = stack(p, fr, box(-5.5, -3.4, 5.5, 3.4, 1.2), ("Primary", "Secondary"), 0.65, 0.42, 0)
    for u in (-4.6, 4.6):
        for v in (-2.0, 0, 2.0):
            hugerivet(p, fr @ V(u, v, z), (0, 1, 0), 0.34)
    # rivets that must survive the plain model: one low red dome each, no washer
    kp = b.node("keep")
    kp.bevel = 0

    def dome(at, out, r):
        at, n = Vector(at), Vector(out).normalized()
        spun(kp, "Accent", at - n * 0.05, at + n * r * 0.8, [(0, r * 1.15), (0.6, r * 0.85), (1, r * 0.3)], 8)

    # ---- the two barrels
    for sx in (-1, 1):
        x = sx * BX
        spun(p, "Primary", (x, -1.4, 0), (x, 3.6, 0), [(0, 2.05), (0.06, 2.2), (0.2, 2.2), (0.24, 1.92), (0.94, 1.92), (1, 1.6)], 28)
        keyring(p, (x, 0.5, 0), Y, 2.25, 1.1, 0.5, 6, "Secondary", TAU / 12, 32)
        spun(p, "Hardware", (x, 3.5, 0), (x, 11.2, 0), [(0, 1.25), (1, 1.25)], 24)
        spun(p, "Secondary", (x, 3.5, 0), (x, 5.4, 0), [(0, 1.62), (0.85, 1.62), (1, 1.35)], 24)
        for y in (6.0, 6.85, 7.7):
            hoop(p, "Primary", y, y + 0.55, 1.2, 1.8, 0.14, 28, along_x(sx))
        spun(p, "Secondary", (x, 8.4, 0), (x, 11.2, 0), [(0, 1.3), (0.1, 1.55), (1, 1.55)], 24)
        spun(p, "Accent", (x, 9.1, 0), (x, 9.55, 0), [(0, 1.68), (1, 1.68)], 24)
        for i in range(8):
            a = TAU * i / 8 + 0.4
            n = V(math.cos(a), 0, math.sin(a))
            hugerivet(p, V(x, 10.3, 0) + n * 1.52, n, 0.24, "Detail")
        # the flash cone: thick, stepped, dark inside
        tube(
            p,
            "Primary",
            [(10.7, 1.2), (10.7, 1.85), (11.5, 1.95), (11.6, 1.8), (14.1, 2.35), (14.2, 2.55), (14.9, 2.55), (15, 2.4), (15, 1.95), (11.8, 1.25)],
            36,
            along_x(sx),
        )
        tube(p, "Hardware", [(11.3, 0.7), (11.3, 1.2), (14.97, 1.93), (14.97, 1.78), (11.8, 0.95)], 28, along_x(sx))
        keyring(p, (x, 11.3, 0), Y, 2.0, 0.8, 0.4, 6, "Secondary", TAU / 12, 32)
        for i in range(5):
            a = TAU * i / 5 + math.pi / 2
            n = V(math.cos(a), 0, math.sin(a))
            dome(V(x, 14.55, 0) + n * 2.5, n, 0.42)
        # buttress ribs over and under each jacket
        for sz in (-1, 1):
            buttress(p, (x, -1.7, sz * 1.9), (x, 5.2, sz * 1.5), (0, 0, sz), 1.55, 0.7, "Secondary")
    # ---- between the barrels: two shock absorbers and their yoke
    for sz in (-1, 1):
        absorber(p, (0, -1.6, sz * 1.35), (0, 7.3, sz * 1.35), 0.62)
    p.slab("Primary", frame((0, 7.0, -2.2), X, Y), box(-1.65, 0, 1.65, 0.95, 0.25), 0.65, 0.14)
    p.slab("Primary", frame((0, 7.0, 1.55), X, Y), box(-1.65, 0, 1.65, 0.95, 0.25), 0.65, 0.14)
    p.slab("Hardware", frame((0, 7.15, -1.6), X, Y), box(-1.2, 0, 1.2, 0.6, 0.1), 3.2, 0.1)
    # ---- the two clips of big shells, above and below
    for sz in (-1, 1):
        zc = sz * 4.75
        fr = frame((0, 0, sz * 3.3 - 0.25), X, Y)
        p.slab("Primary", fr, box(-4.5, -12.4, 4.5, -2.9, 0.7), 0.55, 0.14)
        for k, x in enumerate((-3.15, -1.05, 1.05, 3.15)):
            y = -12.6 + (0.25 if k % 2 else 0)
            spun(
                p,
                "Secondary",
                (x, y, zc),
                (x, y + 8.1, zc),
                [(0, 0.9), (0.03, 1.0), (0.07, 1.0), (0.08, 0.76), (0.11, 0.76), (0.12, 0.95), (0.82, 0.93), (0.92, 0.76), (1, 0.76)],
                20,
            )
            spun(p, "Primary", (x, y + 8.0, zc), (x, y + 11.6, zc), [(0, 0.84), (0.3, 0.84), (0.6, 0.66), (0.85, 0.38), (1, 0.1)], 20)
            spun(p, "Accent", (x, y + 8.45, zc), (x, y + 9.0, zc), [(0, 0.9), (1, 0.9)], 20)
        for y in (-10.0, -5.6):
            top = sz * 5.45
            p.slab("Primary", frame((0, y, min(top, top + sz * 0.65)), X, Y), box(-4.5, -0.7, 4.5, 0.7, 0.3), 0.65, 0.16)
            for x in (-4.45, -2.1, 0, 2.1, 4.45):
                p.slab("Secondary", frame((x, y, min(sz * 3.4, sz * 5.6)), X, Y), box(-0.28, -0.55, 0.28, 0.55, 0.12), 2.2, 0.07)
            for x in (-3.15, -1.05, 1.05, 3.15):
                dome((x, y, sz * 6.1), (0, 0, sz), 0.46)
    # ---- the mech-side hub: a stepped boss with a ring of key blocks
    spun(p, "Secondary", (-5.9, -7.6, 0), (-5.6, -7.6, 0), [(0, 1.5), (0.2, 1.7), (1, 1.7)], 28)
    spun(p, "Primary", (-6.0, -7.6, 0), (-5.8, -7.6, 0), [(0, 0.8), (1, 1.0)], 20)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        hugerivet(p, (-5.82, -7.6 + math.cos(a) * 1.25, math.sin(a) * 1.25), (-1, 0, 0), 0.2, "Detail")
    # ---- side buttress ribs outside the jackets, and an oxblood band with key blocks over the breech
    for sx in (-1, 1):
        buttress(p, (sx * 4.45, -1.7, 0), (sx * 4.45, 5.0, 0), (sx, 0, 0), 1.35, 1.45, "Primary")
        braid(p, [(sx * 3.6, -2.4, 3.3), (sx * 4.5, 0.2, 3.0), (sx * 3.9, 3.0, 2.0)], 0.28, "Accent", "Hardware")
        braid(p, [(sx * 3.6, -2.4, -3.3), (sx * 4.5, 0.2, -3.0), (sx * 3.9, 3.0, -2.0)], 0.28, "Accent", "Hardware")
        for y in (-11.4, -3.8):
            for sz in (-1, 1):
                keyblock(p, face((sx * 5.05, y, sz * 2.75), Y, Z, (sx, 0, 0)), 1.1, 1.0, 0.4, "Secondary")
    # ---- oxblood bands around the barrels' roots and huge rivets on the back of the front shield
    for sx in (-1, 1):
        hoop(p, "Accent", -1.45, -0.9, 2.0, 2.4, 0.12, 32, along_x(sx))
        for sz in (-1, 1):
            for x in (4.3, 5.0):
                hugerivet(p, (sx * x, -2.75, sz * 2.0), (0, -1, 0), 0.28)
        for y in (-8.9, -6.3):
            p.slab("Accent", frame((sx * 4.4 - 0.25, y, -3.55), X, Y), box(0, 0, 0.5, 0.8, 0.12), 7.1, 0.1)
    chips(p, 20, 8, "Secondary", 0.6)
    chips(p, 16, 5, "Primary", 0.6)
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
