"""Siege cannon: one very thick barrel with keyed bands and a heavy brake, a receiver in layers of slab. Mech at -x, muzzle at +y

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
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Detail": [("*", ("Detail",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.004, 18.1, 5.743)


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
    b = Remake("SiegeCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0

    def lathe(ch, prof, sides=36):
        tube(p, ch, prof, sides)

    def band(y, w, r, ch="Accent", ri=1.9):
        hoop(p, ch, y, y + w, ri, r, 0.1, 36)

    def octa(w, h, c):
        return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]

    def plate(ch, y, t, w, h, c, ch_=0.22):
        p.slab(ch, face((0, y, 0), X, Z, Y), octa(w, h, c), t, ch_)

    SIDES = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))

    def onface(e, y, off):
        e = Vector(e)
        s = Vector(Z) if abs(e.x) > 0.5 else Vector(X)
        return face(e * off + yv(y), Y, s, e)

    # ---- the barrel: thick, in three steps
    lathe("Primary", [(-2.0, 3.0), (3.6, 3.0), (4.0, 2.6), (13.4, 2.5)])
    lathe("Hardware", [(13.0, 2.1), (16.8, 2.1)], 28)
    for y, w, r, ch in ((5.6, 0.3, 2.85, "Accent"), (11.8, 1.0, 3.1, "Secondary"), (11.2, 0.3, 2.75, "Accent")):
        band(y, w, r, ch)
    keyring(p, (0, 4.0, 0), Y, 3.55, 0.95, 1.1, 8, "Secondary", TAU / 16)
    keyring(p, (0, 8.9, 0), Y, 3.45, 1.1, 1.1, 8, "Primary", 0)
    # armor shells on the barrel root: four slabs in two layers, gaps at the corners
    for e in SIDES:
        fr = onface(e, 0.9, 2.65)
        o = [(-2.3, -1.85), (1.6, -1.85), (2.4, -1.15), (2.4, 1.15), (1.6, 1.85), (-2.3, 1.85)]
        z = stack(p, fr, o, ("Primary", "Secondary"), 0.55, 0.42, 0.46, [(-1.3, -0.85), (-1.3, 0.85), (0.95, -0.8), (0.95, 0.8)])
        scars(p, fr, 1, 0.5, 0.5, z, int(5 + e[0] * 2 + e[2]))
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        buttress(p, e * 2.75 + yv(-1.4), e * 2.75 + yv(4.6), e, 1.9, 0.7)
    # ---- the muzzle brake: three thick octagon baffles, open ports between them, iron bridges above and below
    plate("Secondary", 13.4, 1.0, 4.0, 4.0, 1.5)
    plate("Primary", 15.2, 0.8, 3.7, 3.7, 1.4)
    plate("Secondary", 16.7, 0.75, 4.4, 4.4, 1.6)
    plate("Primary", 17.35, 0.3, 3.5, 3.5, 1.3, 0.1)
    lathe("Primary", [(17.55, 2.75), (18.0, 2.6), (18.0, 1.9), (17.55, 1.75)])
    lathe("Accent", [(17.6, 2.95), (17.85, 2.95), (17.85, 2.72), (17.6, 2.72)])
    spun(p, "Hardware", yv(17.5), yv(17.7), [(0, 1.85), (1, 1.8)], 32)
    for e in SIDES:
        e = Vector(e)
        fr = onface(e, 15.5, 3.3)
        if abs(e.z) > 0.5:
            p.slab("Primary", fr, box(-2.3, -1.25, 1.6, 1.25, 0.35), 0.8, 0.18)
            p.slab("Secondary", fr @ Matrix.Translation((-0.35, 0, 0.78)), box(-1.5, -0.7, 1.5, 0.7, 0.25), 0.4, 0.12)
            for u in (-1.2, 0.5):
                hugerivet(p, fr @ V(u, 0, 1.15), e, 0.34)
        else:
            for v in (-2.2, 2.2):
                p.slab("Primary", fr @ Matrix.Translation((-0.3, v, 0)), box(-2.0, -0.4, 2.0, 0.4, 0.15), 0.65, 0.14)
            spun(p, "Detail", yv(13.9) + e * 2.6, yv(16.9) + e * 2.6, [(0, 0.5), (1, 0.5)], 10)
    for x in (-1, 1):
        for z in (-1, 1):
            hugerivet(p, (x * 2.9, 17.45, z * 2.9), (0, 1, 0), 0.48)
            hugerivet(p, (x * 2.7, 13.4, z * 2.7), (0, -1, 0), 0.36)
    # ---- the two recoil cylinders beside the barrel, clamped to the barrel
    for s in (-1, 1):
        x = s * 4.6
        cz = -2.3
        spun(p, "Primary", (x, -3.4, cz), (x, 2.4, cz), [(0, 0.8), (0.04, 1.2), (0.9, 1.2), (0.91, 1.38), (1, 1.38)], 18)
        for y in (-2.4, -0.6, 1.2):
            spun(p, "Secondary", (x, y, cz), (x, y + 0.8, cz), [(0, 1.22), (0.15, 1.4), (0.85, 1.4), (1, 1.22)], 18)
        spun(p, "Accent", (x, 2.4, cz), (x, 2.75, cz), [(0, 1.2), (1, 1.2)], 18)
        spun(p, "Detail", (x, 2.7, cz), (x, 9.0, cz), [(0, 0.6), (1, 0.6)], 14)
        spun(p, "Hardware", (x, 8.1, cz), (x, 9.8, cz), [(0, 0.75), (0.15, 1.0), (0.85, 1.0), (1, 0.6)], 16)
        p.slab(
            "Primary",
            frame((0, 10.9, -0.75), X, Y) if False else face((s * 3.4, 8.9, cz), X, Y, Z) @ Matrix.Translation((0, 0, -0.6)),
            box(-0.9, -0.55, 0.9, 0.55, 0.2),
            1.2,
            0.16,
        )
        hugerivet(p, (s * 5.55, 8.9, cz), (s, 0, 0), 0.42)
        coil(p, "Secondary", (x, 2.9, cz), (x, 8.0, cz), 0.92, 7, 0.19, 6, 12)
        p.slab("Primary", face((s * 3.6, -2.9, cz), X, Y, Z) @ Matrix.Translation((0, 0, -0.7)), box(-0.9, -0.55, 0.9, 0.55, 0.2), 1.4, 0.16)
    # ---- the receiver: dark machinery inside
    p.slab("Hardware", face((0, -15.0, 0), X, Z, Y), octa(3.5, 3.6, 1.1), 12.6, 0.3)
    for y in (-12.9, -12.2, -11.5, -7.3, -6.6, -5.9):
        p.slab("Detail", face((0, y, 0), X, Z, Y), octa(3.95, 4.05, 1.4), 0.3, 0.08)
    # front face of the receiver: a thick collar plate the barrel comes out of
    plate("Primary", -2.9, 1.0, 4.4, 4.5, 1.6)
    plate("Secondary", -1.95, 0.55, 3.8, 3.9, 1.5)
    keyring(p, (0, -1.05, 0), Y, 3.45, 0.75, 0.9, 10, "Primary", TAU / 20)
    for x in (-1, 1):
        for z in (-1, 1):
            hugerivet(p, (x * 2.95, -1.4, z * 3.0), (0, 1, 0), 0.46)
    # +x side: two thick stepped slabs with a gap of machinery, locked by key blocks
    for y0, y1, sd in ((-16.0, -10.0, 3), (-8.2, -2.6, 7)):
        yc = (y0 + y1) / 2
        L = (y1 - y0) / 2
        fr = onface((1, 0, 0), yc, 3.6)
        o = [(-L, -2.9), (-L + 0.9, -3.8), (L - 0.9, -3.8), (L, -2.9), (L, 2.9), (L - 0.9, 3.8), (-L + 0.9, 3.8), (-L, 2.9)]
        z = stack(p, fr, o, ("Primary", "Secondary"), 0.65, 0.48, 0)
        for u in (-L + 1.15, L - 1.15):
            for v in (-2.55, 0, 2.55):
                hugerivet(p, fr @ V(u, v, z), X, 0.4)
        stack(p, fr @ Matrix.Translation((0, 0, z - 0.05)), box(-L + 1.9, -1.9, L - 1.9, 1.9, 0.55), ("Primary",), 0.45, 0.3, 0)
        for v in (-1.2, 1.2):
            hugerivet(p, fr @ V(0, v, z + 0.4), X, 0.34)
        scars(p, fr @ Matrix.Translation((0, 0, 0)), 3, 0.5, 3.0, z, sd)
    for zz in (-1.9, 1.9):
        keyblock(p, face((4.6, -9.1, zz), Y, Z, X), 2.6, 1.5, 0.85)
    for zz in (-0.6, 0.6):
        pipe(p, "Detail", [(3.7, -10.4, zz), (4.15, -9.6, zz), (4.15, -8.5, zz), (3.7, -7.8, zz)], 0.3, 8, 2)
    # -x side: one slab frame around the bearing
    for y0, y1 in ((-16.0, -10.6), (-7.6, -2.6)):
        stack(p, onface((-1, 0, 0), (y0 + y1) / 2, 3.6), box(-(y1 - y0) / 2, -3.6, (y1 - y0) / 2, 3.6, 0.9), ("Primary", "Secondary"), 0.45, 0.42, 0.34)
    # above and below: the same armor, three slabs each, with shock absorbers in the gap along them
    for e in ((0, 0, 1), (0, 0, -1)):
        k = e[2]
        for y0, y1, sd in ((-15.8, -11.0, 11), (-7.6, -2.8, 13)):
            yc = (y0 + y1) / 2
            L = (y1 - y0) / 2
            fr = onface(e, yc, 4.15)
            z = stack(p, fr, octa(L, 3.3, 1.0), ("Primary", "Secondary"), 0.55, 0.45, 0.36)
            scars(p, fr, 2, L - 1.1, 1.6, z, sd + k)
        for x in (-1.5, 1.5):
            absorber(p, (x, -12.2, k * 5.05), (x, -6.4, k * 5.05), 0.58)
        for y in (-12.4, -6.2):
            p.slab("Primary", onface(e, y, 3.7), box(-0.65, -2.5, 0.65, 2.5, 0.25), 1.1, 0.18)
    # long iron rails at the corners of the receiver
    for x in (-1, 1):
        for z in (-1, 1):
            pipe(p, "Primary", [(x * 3.7, -16.0, z * 3.75), (x * 3.7, -2.4, z * 3.75)], 0.72, 8, 1)
            for y in (-14.6, -9.2, -3.9):
                spun(p, "Secondary", (x * 3.7, y - 0.45, z * 3.75), (x * 3.7, y + 0.45, z * 3.75), [(0, 0.8), (0.2, 1.0), (0.8, 1.0), (1, 0.8)], 14)
                hugerivet(p, (x * 4.4, y, z * 4.45), (x, 0, z), 0.3)
    # ---- the breech at the back: a thick wedge block in three layers and two buffers
    plate("Primary", -16.3, 1.4, 4.6, 4.7, 1.6)
    bk = face((0, -16.25, 0), X, Z, (0, -1, 0))
    z = stack(p, bk, octa(4.1, 4.2, 1.5), ("Secondary",), 0.5, 0.4, 0)
    for x in (-1, 1):
        for v in (-1, 1):
            hugerivet(p, (x * 3.05, -16.7, v * 3.15), (0, -1, 0), 0.5)
    for x in (-3.3, 3.3):
        hugerivet(p, (x, -16.75, 0), (0, -1, 0), 0.4)
    for v in (-3.4, 3.4):
        hugerivet(p, (0, -16.75, v), (0, -1, 0), 0.4)
    keyring(p, (0, -17.0, 0), Y, 2.55, 0.7, 0.9, 8, "Primary", TAU / 16)
    p.slab("Primary", face((0, -16.7, 0), X, Z, (0, -1, 0)), box(-1.35, -1.35, 1.35, 1.35, 0.35), 0.75, 0.2)
    p.slab("Secondary", face((0, -17.4, 0), X, Z, (0, -1, 0)), box(-0.55, -1.9, 0.55, 1.9, 0.3), 0.55, 0.14)
    for v in (-1.3, 0, 1.3):
        hugerivet(p, (0, -17.93 + 0.1, v), (0, -1, 0), 0.28, "Detail")
    # ---- the bearing to the mech
    spun(p, "Hardware", (-6.0, -9.1, 0), (-4.0, -9.1, 0), [(0, 2.7), (0.08, 3.0), (0.75, 3.0), (1, 2.6)], 36)
    keyring(p, (-4.75, -9.1, 0), X, 3.55, 0.7, 0.7, 8, "Primary")
    for i in range(8):
        a = TAU * i / 8
        hugerivet(p, (-6.0 + 0.15, -9.1 + math.cos(a) * 1.9, math.sin(a) * 1.9), (-1, 0, 0), 0.26, "Detail")
    chips(p, 26, 6, "Secondary", 0.8)
    chips(p, 14, 3, "Primary", 0.6)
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
