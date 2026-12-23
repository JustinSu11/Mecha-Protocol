"""Thunderhead: six thin barrels run through a long glass drum with a storm in it. Refs: Hotchkiss revolving cannon (barrel discs), Tesla coil (copper coils and toroids)

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Colossus"
PAINTS = {
    "Primary": "#1c2f5e",
    "Secondary": "#3d4a66",
    "Accent": "#c9773c",
    "Hardware": "#14161b",
    "Detail": "#aeb6c2",
    "Copper": "#d8854a",
    "Ivory": "#e8e4d8",
    "Gold": "#e0a840",
    "Red": "#ffffff",
}
MESHES = {
    "Detail.HaloA": [("spin", ("Accent", "Copper", "Detail", "Hardware", "Primary", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Copper",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Hardware", "Primary", "Gold"))],
    "Accent": [("*", ("Accent", "Ivory", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#7f91ad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.096, 14.204, 3.754)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("glass",)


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
    b = Remake("ColossusMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def ring_(q, ch, y0, y1, r0, r1, c=0.12, sides=40):
        hoop(q, ch, y0, y1, r0, r1, c, sides)

    def fr_out(o, e, t, ahead=(0, 1, 0)):  # a plane on a surface: third axis looks along e
        return face(o, t, ahead, e)

    def cartridge(q, c, L=2.2, r=0.3, tip="Detail"):
        c = Vector(c)
        spun(q, "Gold", c + yv(-L / 2), c + yv(L * 0.18), [(0, r * 0.9), (0.06, r), (0.09, r * 0.78), (0.13, r), (0.9, r), (1, r * 0.7)], 12)
        spun(q, tip, c + yv(L * 0.18), c + yv(L / 2), [(0, r * 0.72), (0.35, r * 0.66), (0.75, r * 0.36), (1, 0.04)], 12)

    # mount: bearing on the mech side
    lug(p, (-4, -8.4, 0), (-2.2, -8.4, 0), 2.0)
    spun(p, "Copper", (-2.5, -8.4, 0), (-1.7, -8.4, 0), [(0, 1.55), (1, 1.7)], 32)
    # ---- receiver: an octagonal breech block with armored plates, y -12.6 to -5.6
    oct_ = lambda a, c: box(-a, -a, a, a, c)
    p.slab("Hardware", frame((0, -5.6, 0), Z, X), oct_(1.95, 0.75), 0.01, 0.0) if False else None
    tube(p, "Hardware", [(-12.4, 0.5), (-12.4, 1.75), (-5.4, 1.75), (-5.4, 0.5)], 32)
    for i in range(4):
        e, t = E2(TAU * i / 4)
        if i == 2:
            continue
        fr = fr_out(e * 1.55 + yv(-9.0), e, t)
        p.slab("Primary", fr, box(-1.2, -3.0, 1.2, 3.0, 0.45), 0.65, 0.16)
        p.slab("Accent", fr @ Matrix.Translation((0, 0, 0.5)), box(-0.85, -2.5, 0.85, 2.5, 0.3), 0.24, 0.06)
        p.slab("Primary", fr @ Matrix.Translation((0, 0, 0.66)), box(-0.68, -2.32, 0.68, 2.32, 0.24), 0.24, 0.07)
        for x in (-1.0, 1.0):
            for y in (-2.6, -0.9, 0.9, 2.6):
                p.rivet(fr, x, y, 0.66, 0.11)
        for y in (-1.5, -0.9, -0.3, 0.3):
            p.slab("Hardware", fr @ Matrix.Translation((0, y, 0.86)), box(-0.45, 0, 0.45, 0.28, 0.05), 0.09, 0.02)
        gauge(p, fr @ Matrix.Translation((0, 1.45, 0.95)), 0.48, "Accent", "Ivory", 0.4 + i)
    # four copper capacitors lie in the corners of the breech
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        c = e * 2.25
        if e.x < -0.5 and False:
            continue
        spun(p, "Hardware", c + yv(-12.2), c + yv(-6.0), [(0, 0.28), (0.02, 0.42), (0.98, 0.42), (1, 0.28)], 14)
        for k in range(9):
            spun(p, "Copper", c + yv(-11.6 + k * 0.58), c + yv(-11.25 + k * 0.58), [(0, 0.42), (0.25, 0.66), (0.75, 0.66), (1, 0.42)], 18)
        for y in (-12.3, -6.4):
            spun(p, "Detail", c + yv(y), c + yv(y + 0.5), [(0, 0.4), (0.3, 0.56), (0.8, 0.56), (1, 0.3)], 14)
        pipe(p, "Accent", [c + yv(-6.0), c + yv(-5.3) + e * 0.15, e * 2.95 + yv(-4.6)], 0.14, 8, 4)
    # rear: end plate, buffer spring and a spade grip ring
    ring_(p, "Accent", -12.9, -12.3, 0.6, 2.1)
    ring_(p, "Primary", -13.3, -12.8, 0.6, 1.8)
    spring(p, (0, -14.0, 0), (0, -13.2, 0), 0.8, 3, 0.17, "Copper")
    spun(p, "Hardware", yv(-14.2), yv(-13.9), [(0, 0.8), (0.3, 1.15), (1, 1.15)], 24)
    boltring(p, (0, -13.3, 0), X, Z, 1.4, 8, 0.17)
    for z in (1, -1):
        pipe(p, "Detail", [(1.0, -12.6, z * 1.7), (1.0, -13.9, z * 2.0), (-1.0, -13.9, z * 2.0), (-1.0, -12.6, z * 1.7)], 0.16, 8, 1)
    # ---- the belt: two copper belts come from a box above and one below into the port on +x
    p.slab("Hardware", frame((1.6, -8.6, 0), Y, Z), box(-1.6, -0.95, 1.6, 0.95, 0.3), 0.9, 0.15)
    p.band("Accent", frame((2.45, -8.6, 0), Y, Z), box(-1.6, -0.95, 1.6, 0.95, 0.3), 0, 0.22, 0, 0.2)
    for z in (1, -1):
        p.slab("Primary", frame((1.3, -13.0, z * 2.9 - 0.75), X, Y), box(0, 0, 2.2, 3.0, 0.35), 1.5, 0.2)
        p.slab("Accent", frame((1.2, -12.5, z * 2.9 - 0.85), X, Y), box(0, 0, 2.42, 0.4, 0.08), 1.7, 0.06)
        p.slab("Accent", frame((1.2, -10.9, z * 2.9 - 0.85), X, Y), box(0, 0, 2.42, 0.4, 0.08), 1.7, 0.06)
        label(p, face((3.52, -11.5, z * 2.9), Y, Z, X), 1.0, 1.0, "Gold", 3, 2 + z)
        C = _c = None
        pts = [
            Vector((2.9, -10.3, z * 3.0)),
            Vector((3.45, -9.6, z * 2.6)),
            Vector((3.75, -9.0, z * 1.6)),
            Vector((3.3, -8.6, z * 0.65)),
            Vector((2.75, -8.6, z * 0.35)),
        ]
        from kit.kit import _curve

        C = _curve(pts, 10)
        L = [0]
        for a, c in zip(C, C[1:]):
            L.append(L[-1] + (c - a).length)
        n = 7
        for k in range(n):
            s = L[-1] * (k + 0.35) / n
            i = next(i for i in range(len(L) - 1) if L[i + 1] >= s)
            c = C[i].lerp(C[i + 1], (s - L[i]) / (L[i + 1] - L[i] + 1e-6))
            cartridge(p, c + yv(-0.1), 2.3, 0.27, "Copper")
            for y in (-0.75, 0.2):
                spun(p, "Detail", c + yv(y), c + yv(y + 0.24), [(0, 0.3), (0.3, 0.36), (0.7, 0.36), (1, 0.3)], 10)
    # ---- the two collars of the glass drum
    for y0, y1, R in ((-6.2, -4.8, 3.3), (3.8, 5.1, 3.15)):
        tube(p, "Primary", [(y0, 1.6), (y0, R - 0.25), (y0 + 0.3, R), (y1 - 0.3, R), (y1, R - 0.25), (y1, 1.6)], 48)
        ring_(p, "Accent", y0 - 0.12, y0 + 0.28, R - 0.5, R + 0.16, 0.1, 48)
        ring_(p, "Accent", y1 - 0.28, y1 + 0.12, R - 0.5, R + 0.16, 0.1, 48)
        for i in range(16):
            e, t = E2(TAU * (i + 0.5) / 16)
            p.bolt(fr_out(e * R + yv((y0 + y1) / 2), e, t), 0, 0, 0, 0.19)
        for i in range(8):
            e, t = E2(TAU * i / 8)
            p.slab("Hardware", fr_out(e * (R - 0.05) + yv((y0 + y1) / 2), e, t), box(-0.18, -0.35, 0.18, 0.35, 0.06), 0.14, 0.03)
    # ---- glass: the storm lives here (drawn in the effect)
    g_ = b.node("glass", (0, 0, 0), None, 0)
    tube(g_, "Glow", [(-4.7, 2.80), (-4.7, 2.86), (3.7, 2.86), (3.7, 2.80)], 56)
    for y in (-4.75, 3.75):
        ring_(p, "Copper", y - 0.15, y + 0.15, 2.75, 3.02, 0.08, 56)
    ring_(p, "Copper", -0.65, -0.37, 2.86, 3.04, 0.07, 56)
    # four armored ribs bowed over the glass, at the corners, so the side stays open
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        L = [e * 3.1 + yv(-5.5), e * 3.6 + yv(-3.0), e * 3.6 + yv(1.8), e * 3.0 + yv(4.5)]
        shell(p, "Primary", L, [(0.62, 0.45), (0.9, 0.65), (0.8, 0.6), (0.5, 0.4)], e, 0, 0.47, t, KEEL)
        shell(p, "Primary", L, [(0.62, 0.45), (0.9, 0.65), (0.8, 0.6), (0.5, 0.4)], e, 0.53, 1, t, KEEL)
        shell(p, "Accent", [c - e * 0.2 for c in L], [(0.75, 0.35), (1.05, 0.5), (0.95, 0.46), (0.62, 0.32)], e, 0.02, 0.98, t, SQUARE)
        for y in (-3.4, 2.2):  # porcelain insulators with a copper ball: where the lightning starts
            o = e * 3.95 + yv(y)
            spun(p, "Ivory", o, o + e * 0.7, [(0, 0.34), (0.15, 0.46), (0.3, 0.26), (0.45, 0.42), (0.6, 0.24), (0.75, 0.36), (1, 0.2)], 14)
            p.ball("Copper", o + e * 0.9, 0.28, 14)
        for y in (-2.0, -0.6, 0.8):
            p.bolt(fr_out(e * 4.05 + yv(y), e, t), 0, 0, 0, 0.17)
        pipe(p, "Copper", [e * 4.0 + yv(-3.4), e * 4.35 + yv(-2.0) + t * 0.25, e * 4.35 + yv(0.8) - t * 0.25, e * 4.0 + yv(2.2)], 0.1, 8, 6)
    # front: electrode throat behind the muzzles, copper coil and toroid
    ring_(p, "Hardware", 5.0, 5.8, 1.0, 2.6, 0.2, 40)
    # ---- the spinning cluster: six thin barrels and their spindle
    q = b.node("spin", (0, 0, 0), None, 0.03)
    spun(q, "Hardware", yv(-5.4), yv(13.0), [(0, 0.45), (1, 0.4)], 16)
    coil(q, "Copper", (0, -4.4, 0), (0, 3.4, 0), 0.56, 17, 0.11, 6, 14)
    for y in (-2.4, -0.2, 2.2):
        ring_(q, "Detail", y, y + 0.25, 0.3, 0.78, 0.06, 24)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        c = e * 1.55
        spun(q, "Secondary", c + yv(-5.4), c + yv(13.3), [(0, 0.33), (0.45, 0.33), (0.46, 0.28), (1, 0.27)], 14)
        spun(q, "Detail", c + yv(12.9), c + yv(14.0), [(0, 0.3), (0.2, 0.4), (0.45, 0.34), (0.8, 0.42), (1, 0.3)], 14)
        spun(q, "Copper", c + yv(13.55), c + yv(13.75), [(0, 0.42), (0.3, 0.47), (0.7, 0.47), (1, 0.42)], 14)
        spun(q, "Copper", c + yv(7.6), c + yv(8.0), [(0, 0.3), (0.2, 0.4), (0.8, 0.4), (1, 0.3)], 14)
        spun(q, "Hardware", e * 0.9 + yv(-5.2), e * 0.9 + yv(-4.2), [(0, 0.2), (1, 0.2)], 8)
    for y, ch in ((-4.5, "Detail"), (3.4, "Detail"), (6.4, "Primary"), (9.2, "Primary"), (12.0, "Primary")):
        tube(q, "Hardware", [(y, 0.4), (y, 1.75), (y + 0.4, 1.75), (y + 0.4, 0.4)], 36)
        for i in range(6):
            e, t = E2(TAU * i / 6)
            spun(q, ch, e * 1.55 + yv(y - 0.1), e * 1.55 + yv(y + 0.5), [(0, 0.44), (0.2, 0.56), (0.8, 0.56), (1, 0.44)], 18)
            e2, t2 = E2(TAU * (i + 0.5) / 6)
            q.bolt(frame(e2 * 1.3 + yv(y + 0.4), Z, X), 0, 0, 0, 0.18)
        if y > 5:
            ring_(q, "Accent", y + 0.08, y + 0.32, 1.6, 2.02, 0.07, 36)
    ring_(q, "Copper", 13.0, 13.4, 1.15, 1.75, 0.16, 36)
    for i in range(6):
        e, t = E2(TAU * (i + 0.5) / 6)
        pipe(q, "Accent", [e * 1.8 + yv(6.6), e * 1.95 + yv(8), e * 1.8 + yv(9.3)], 0.1, 8, 3)
    # rods that hold the muzzle electrode, standing still
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        p.horn("Copper", [e * 2.5 + yv(5.4), e * 2.9 + yv(6.8), e * 2.75 + yv(8.0)], [0.22, 0.18, 0.14], 8)
        p.ball("Ivory", e * 2.75 + yv(8.2), 0.3, 14)
    chips(p, 30, 3, "Primary", 0.7)
    b.shine = dict(
        Primary=(0.45, 0.42), Secondary=(0.85, 0.34), Accent=(0.85, 0.3), Detail=(0.9, 0.26), Copper=(0.95, 0.24), Gold=(0.9, 0.28), Ivory=(0.05, 0.3)
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *(at, turn)) for n, q, at, turn in b.nodes if n not in GONE]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Thin branching lightning in the drum. The cloud around it and the flicker are up to the scene of the game.
    w, dice = b.node("bolts", (0, 0, 0), None, 0), random.Random(8)
    for i in range(5):
        a, r, way = TAU * i / 5 + 0.3, 2.45, []
        for k in range(15):
            a += dice.uniform(-0.17, 0.2)
            r = min(2.65, max(1.7, r + dice.uniform(-0.4, 0.4)))
            way.append(across(a)[0] * r + yv(-4.5 + 8.0 * k / 14 + dice.uniform(-0.2, 0.2)))
        pipe(w, "Glow", way, lambda t: 0.03 + 0.035 * math.sin(math.pi * t), 4, 1)
        for k in (3, 7, 11):
            fork, turn = [way[k]], dice.choice((-1, 1))
            for j in range(1, 5):
                out = across(a + turn * 0.13 * j)[0] * (way[k].xz.length + dice.uniform(-0.3, 0.3))
                fork.append(out + yv(way[k].y + 0.3 * j + dice.uniform(-0.25, 0.25)))
            pipe(w, "Glow", fork, lambda t: 0.035 * (1 - 0.5 * t), 3, 1)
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
