"""Siege machine gun: six thick-walled barrels in two keyed discs, a slim receiver in layered slabs, a heavy drum below with a belt up the +x side

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_siege import LOOK, V, absorber, hugerivet, keyblock, keyring, scars, stack

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"keep": ((0.0, 0.0, -0.088), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (3.913, 14.004, 4.24)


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
    b = Remake("SiegeMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    BZ = 1.15
    BA = V(0, 0, BZ)

    def lift(y, z=BZ):
        return Matrix.Translation((0, y, z))

    def octa(w, h, c):
        return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]

    def plate(ch, y, t, w, h, c, z=BZ, ch_=0.16):
        p.slab(ch, face((0, y, z), X, Z, Y), octa(w, h, c), t, ch_)

    def onface(e, y, off, z=BZ):
        e = Vector(e)
        s = Vector(Z) if abs(e.x) > 0.5 else Vector(X)
        return face(e * off + V(0, y, z), Y, s, e)

    kept = b.node("keep")
    kept.bevel = 0

    def lowdome(at, out, r):
        at, n = Vector(at), Vector(out).normalized()
        spun(kept, "Accent", at - n * 0.05, at + n * r * (0.3 if n.z > 0.5 else 0.6), [(0, r), (1, r * 0.55)], 8)

    # ---- the barrels: six, thick at the root, each with a collar muzzle
    for i in range(6):
        e, t = E2(TAU * i / 6)
        o = BA + e * 1.5
        spun(p, "Primary", o + yv(-1.6), o + yv(3.0), [(0, 0.56), (1, 0.56)], 18)
        spun(p, "Detail", o + yv(2.9), o + yv(13.3), [(0, 0.4), (1, 0.4)], 16)
        spun(p, "Secondary", o + yv(12.7), o + yv(13.95), [(0, 0.44), (0.15, 0.62), (0.9, 0.62), (1, 0.5)], 18)
        spun(p, "Hardware", o + yv(13.9), o + yv(14.0), [(0, 0.34), (1, 0.3)], 10)
        for y in (7.4, 10.2):
            spun(p, "Primary", o + yv(y), o + yv(y + 0.4), [(0, 0.45), (0.2, 0.54), (0.8, 0.54), (1, 0.45)], 12)
    spun(p, "Hardware", BA + yv(-1.5), BA + yv(12.6), [(0, 0.6), (1, 0.6)], 16)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        o = BA + e * 1.5
        for y in (0.3, 1.3, 2.3):
            spun(p, "Secondary", o + yv(y), o + yv(y + 0.35), [(0, 0.57), (0.2, 0.66), (0.8, 0.66), (1, 0.57)], 14)
    coil(p, "Detail", BA + yv(5.6), BA + yv(10.4), 0.78, 8, 0.16, 6, 12)
    # ---- two holding discs, thick and keyed
    for y, w, r in ((4.6, 1.3, 2.55), (11.3, 1.15, 2.45)):
        keyring(p, (0, y, BZ), Y, r, w, r - 0.9, 6, "Primary", 0, 36)
        spun(p, "Secondary", BA + yv(y - w * 0.5 - 0.12), BA + yv(y + w * 0.5 + 0.12), [(0, 1.0), (0.15, 1.2), (0.85, 1.2), (1, 1.0)], 20)
        for i in range(6):
            e, t = E2(TAU * (i + 0.5) / 6)
            for k in (-1, 1):
                hugerivet(p, BA + e * 1.95 + yv(y + k * w / 2), (0, k, 0), 0.3)
    for i in (1, 3, 5):
        e, t = E2(TAU * i / 6 + TAU / 12)
        pipe(p, "Primary", [BA + e * 2.05 + yv(-1.2), BA + e * 2.05 + yv(11.3)], 0.26, 8, 1)
    # ---- barrel root: stepped collar plates
    plate("Secondary", -2.35, 0.7, 2.75, 2.75, 1.0)
    plate("Primary", -1.7, 0.5, 2.4, 2.4, 0.9)
    keyring(p, (0, -0.85, BZ), Y, 2.3, 0.7, 0.8, 6, "Primary", TAU / 12, 32)
    for x in (-1, 1):
        for z in (-1, 1):
            hugerivet(p, (x * 1.95, -1.2, BZ + z * 1.95), (0, 1, 0), 0.34)
    # ---- the receiver: slim, dark inside, slabs in two layers, gap in the middle
    p.slab("Hardware", face((0, -12.0, BZ), X, Z, Y), octa(1.75, 2.05, 0.6), 9.7, 0.2)
    for y in (-7.9, -7.35, -6.8):
        plate("Detail", y, 0.26, 2.05, 2.3, 0.75, ch_=0.07)

    def wall(e, y0, y1, off, hw, sd):
        yc = (y0 + y1) / 2
        L = (y1 - y0) / 2
        fr = onface(e, yc, off)
        o = octa(L, hw, 0.6)
        z = stack(p, fr, o, ("Primary", "Secondary"), 0.42, 0.32, 0)
        for u, v in ((-L + 0.65, -hw + 0.65), (-L + 0.65, hw - 0.65), (L - 0.65, -hw + 0.65), (L - 0.65, hw - 0.65)):
            lowdome(fr @ V(u, v, z), e, 0.36)
        scars(p, fr, 2, max(0.2, L - 1.0), hw - 0.9, z, sd)

    for e, off, hw in (((0, 0, 1), 1.85, 1.7), ((-1, 0, 0), 1.55, 1.9)):
        wall(e, -11.8, -8.2, off, hw, 3)
        wall(e, -6.4, -2.6, off, hw, 5)
    # +x side: the feed port between two slabs
    wall((1, 0, 0), -11.8, -8.2, 1.55, 1.9, 7)
    wall((1, 0, 0), -3.7, -2.4, 1.55, 1.9, 9)
    p.slab("Primary", onface((1, 0, 0), -5.9, 1.55) @ Matrix.Translation((0, 1.45, 0)), box(-2.3, -0.45, 2.3, 0.45, 0.2), 1.35, 0.15)
    for u in (-1.6, 0, 1.6):
        lowdome(onface((1, 0, 0), -5.9, 2.9) @ V(u, 1.45, 0), X, 0.36)
    for y in (-7.3, -2.9):
        keyblock(p, face((2.75, y, BZ - 1.0), Y, Z, X), 1.1, 0.9, 0.45)
    # corner rails and top carry bar
    for x in (-1, 1):
        for z in (-1, 1):
            pipe(p, "Primary", [(x * 1.85, -12.0, BZ + z * 2.05), (x * 1.85, -2.2, BZ + z * 2.05)], 0.4, 8, 1)
            for y in (-11.2, -7.3, -3.0):
                spun(
                    p, "Accent", (x * 1.85, y - 0.22, BZ + z * 2.05), (x * 1.85, y + 0.22, BZ + z * 2.05), [(0, 0.42), (0.2, 0.54), (0.8, 0.54), (1, 0.42)], 12
                )
    for x in (-1.0, 1.0):
        absorber(p, (x, -10.6, BZ + 2.45), (x, -3.6, BZ + 2.45), 0.34)
    for y in (-10.9, -3.4):
        p.slab("Primary", onface((0, 0, 1), y, 1.85), box(-0.45, -1.55, 0.45, 1.55, 0.2), 0.7, 0.14)
    for z in (-1.0, 1.0):
        absorber(p, (-2.55, -11.6, BZ + z * 1.25), (-2.55, -7.4, BZ + z * 1.25), 0.36)
    for k in (-0.35, 0.45):
        braid(p, [(-1.6, -10.4, -1.0), (-2.9, -9.8 + k, -1.9), (-3.2, -8.2 + k, -2.6), (-2.2, -7.6 + k, -2.6)], 0.24, "Accent")
        braid(p, [(-1.5, -4.2, -0.6 + k), (-2.6, -3.2, -0.9 + k), (-2.5, -1.9, -0.2 + k), (-1.7, -1.3, 0.1 + k)], 0.24, "Accent")
    # ---- the back: blast plate, buffer ring and two grips
    plate("Primary", -12.9, 1.0, 2.6, 2.8, 0.9)
    bk = face((0, -12.85, BZ), X, Z, (0, -1, 0))
    stack(p, bk, octa(2.3, 2.5, 0.8), ("Secondary",), 0.4, 0.3, 0)
    for x in (-1, 1):
        for z in (-1, 1):
            hugerivet(p, (x * 1.6, -13.25, BZ + z * 1.75), (0, -1, 0), 0.36)
    keyring(p, (0, -13.5, BZ), Y, 1.25, 0.5, 0.6, 6, "Primary", 0, 28)
    hugerivet(p, (0, -13.45, BZ), (0, -1, 0), 0.55, "Detail")
    # ---- the drum: thick, keyed, below the receiver, its faces to the sides
    DY, DZ = -7.2, -1.95

    def side(x0, x1, prof, ch, n=32):
        spun(p, ch, (x0, DY, DZ), (x1, DY, DZ), prof, n)

    side(-2.5, 3.0, [(0, 1.65), (0.03, 1.8), (0.97, 1.8), (1, 1.65)], "Primary")
    for x in (-2.55, -0.2, 2.2):
        side(x, x + 0.85, [(0, 1.8), (0.15, 2.15), (0.85, 2.15), (1, 1.8)], "Secondary")
    for x in (-1.25, 1.3):
        for i in range(10):
            a = TAU * i / 10
            n = V(0, math.cos(a), math.sin(a))
            hugerivet(p, V(x, DY, DZ) + n * 1.77, n, 0.24)
    for s, xx in ((-1, 2.75), (1, 3.3)):
        keyring(p, (s * xx, DY, DZ), X, 1.92, 0.55, 0.55, 8, "Primary", TAU / 12, 28)
        side(s * (xx - 0.4), s * (xx - 0.05), [(0, 1.35), (1, 1.3)], "Hardware", 24)
        for i in range(6):
            a = TAU * i / 6
            hugerivet(p, (s * (xx - 0.05), DY + math.cos(a) * 0.9, DZ + math.sin(a) * 0.9), (s, 0, 0), 0.22, "Detail")
        hugerivet(p, (s * (xx - 0.05), DY, DZ), (s, 0, 0), 0.5)
    # drum cradle: two straps and buttresses
    for y in (-9.6, -4.8):
        p.slab("Primary", frame((0, y, -1.2), X, Y), box(-1.7, -0.35, 1.7, 0.35, 0.15), 0.7, 0.14)
        for x in (-1.3, 1.3):
            hugerivet(p, (x, y + (-0.35 if y < DY else 0.35), -0.85), (0, -1 if y < DY else 1, 0), 0.24)
    for y0, y1 in ((-11.9, -9.8), (-4.55, -2.4)):
        yc = (y0 + y1) / 2
        L = (y1 - y0) / 2
        stack(
            p,
            onface((0, 0, -1), yc, 1.85),
            octa(L, 1.75, 0.45),
            ("Primary", "Secondary"),
            0.4,
            0.3,
            0.26,
            [(-L + 0.5, -1.15), (-L + 0.5, 1.15), (L - 0.5, -1.15), (L - 0.5, 1.15)],
        )
    # ---- the belt: thick shells from the drum up into the feed port on +x
    path = [Vector(v) for v in ((2.2, 0, -0.35), (3.1, 0, -0.25), (3.4, 0, -0.1), (3.55, 0, 0.8), (3.25, 0, 1.6), (2.6, 0, 1.9), (1.9, 0, 1.9))]
    seg = [(path[i + 1] - path[i]).length for i in range(len(path) - 1)]
    total = sum(seg)

    def atlen(d):
        for i, L in enumerate(seg):
            if d <= L:
                return path[i].lerp(path[i + 1], d / L)
            d -= L
        return path[-1]

    for k in range(7):
        c = atlen(total * k / 6) + yv(-5.9)
        spun(p, "Detail", c + yv(-1.45), c + yv(0.35), [(0, 0.3), (0.05, 0.38), (0.1, 0.3), (0.14, 0.37), (0.8, 0.37), (1, 0.3)], 14)
        spun(p, "Hardware", c + yv(0.33), c + yv(0.6), [(0, 0.31), (1, 0.31)], 12)
        spun(p, "Accent", c + yv(0.58), c + yv(1.75), [(0, 0.3), (0.35, 0.29), (0.75, 0.18), (1, 0.04)], 12)
    for off in (-1.05, -0.05):
        pipe(p, "Primary", [v + yv(-5.9 + off) for v in path], 0.2, 6, 3)
    # the drum mouth the belt leaves from
    p.slab("Primary", frame((2.1, -5.9, -0.85), X, Y), box(-0.6, -1.6, 0.6, 1.6, 0.25), 0.65, 0.15)
    # ---- the bearing to the mech
    spun(p, "Hardware", (-4.0, -5.0, BZ), (-2.3, -5.0, BZ), [(0, 1.75), (0.1, 2.0), (0.75, 2.0), (1, 1.7)], 32)
    keyring(p, (-2.8, -5.0, BZ), X, 2.4, 0.55, 0.55, 6, "Primary", 0, 32)
    for i in range(6):
        a = TAU * i / 6
        hugerivet(p, (-3.9, -5.0 + math.cos(a) * 1.2, BZ + math.sin(a) * 1.2), (-1, 0, 0), 0.22, "Detail")
    chips(p, 16, 6, "Secondary", 0.6)
    chips(p, 10, 3, "Primary", 0.45)
    b.shine = dict(**LOOK)

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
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
