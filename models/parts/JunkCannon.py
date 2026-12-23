"""JunkCannon

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_junk import V, flat_, junk_look, patch, rust, strap, torn, weld, wire

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.932, 18.154, 5.777)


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
    b = Remake("JunkCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    BX, BZ = 0.5, 0.3
    ax = lambda y: V((BX, y, BZ))
    ev = lambda d: V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))
    pt = lambda d, y, r: ax(y) + ev(d) * r

    def curved(a0, a1, y0, y1, r0, r1, wob=0.05):
        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            r = r0 + (r1 - r0) * v + wob * math.sin(u * 8 + v * 7)
            return (BX + math.cos(a) * r, y0 + (y1 - y0) * v, BZ + math.sin(a) * r)

        return P

    def outw(d, y, r):
        return face(pt(d, y, r), (0, 1, 0), pt(d + 90, y, r) - pt(d, y, r) + ev(d + 90), ev(d))

    def side(x, y, z, s=1):
        return face((x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))

    def nut(x, y, z, s=1, r=0.3):
        p.bolt(side(x, y, z, s), 0, 0, 0, r, "Detail")

    # ---- the one barrel: three odd lengths of pipe, sleeved into each other
    spun(p, "Hardware", ax(-5), ax(16), [(0, 1.7), (1, 1.6)], 24)
    spun(p, "Primary", ax(-5), ax(3.2), [(0, 2.45), (0.04, 2.6), (0.3, 2.55), (0.33, 2.3), (0.93, 2.3), (0.95, 2.55), (1, 2.45)], 24)
    spun(p, "Secondary", ax(3.0), ax(10.4), [(0, 1.9), (0.03, 2.15), (0.9, 2.1), (0.93, 2.3), (1, 2.3)], 24)
    spun(p, "Red", ax(10.3), ax(15.2), [(0, 1.8), (0.06, 1.95), (1, 1.85)], 24)
    # couplings, welded
    for y, r in ((-4.6, 2.62), (3.1, 2.35), (10.4, 2.25)):
        weld(p, [pt(d, y + 0.18 * math.sin(d / 29), r) for d in range(0, 361, 24)], 0.24)
    # torn heat sheet over the back half of the barrel, held by wire
    torn(p, "Accent", curved(20, 165, -4.0, 2.4, 2.95, 2.85), 14, 8, 0.3, holes=[(0.35, 0.55, 0.12), (0.72, 0.3, 0.09)], jag=0.55, seed=4)
    torn(p, "Secondary", curved(205, 320, -3.6, 1.2, 2.85, 2.9), 10, 6, 0.3, holes=[(0.5, 0.5, 0.14)], jag=0.55, seed=9)
    for y in (-2.8, 0.9):
        wire(p, pt(0, y, 0), pt(0, y + 0.8, 0), 3.2, 3.5, 0.13)
    torn(p, "Primary", curved(-20, 100, 5.0, 8.6, 2.45, 2.4), 10, 4, 0.26, jag=0.55, seed=11)
    for y in (5.5, 8.0):
        torn(p, "Hardware", curved(0, 360, y - 0.35, y + 0.35, 2.68, 2.68, 0.03), 30, 1, 0.26, jag=0.12, seed=int(y * 3))
    for y in (5.5, 8.0):
        for d in (35, 140, 250):
            spun(p, "Detail", pt(d, y, 2.6), pt(d, y, 3.15), [(0, 0.3), (0.7, 0.3), (1, 0.2)], 6)
    patch(p, "Accent", outw(215, 7.0, 2.3), 2.6, 1.9, 13, 0.25)
    wire(p, ax(11.2), ax(13.4), 2.05, 6, 0.13)

    # muzzle brake: two thick rings and crooked bars, open between them
    def collar(y0, y1, r, ri, ch):
        tube(p, ch, [(y0, ri), (y0, r - 0.3), (y0 + 0.3, r), (y1 - 0.3, r), (y1, r - 0.3), (y1, ri), (y0, ri)], 20, Matrix.Translation((BX, 0, BZ)))

    spun(p, "Hardware", ax(14.6), ax(15.6), [(0, 1.9), (1, 1.9)], 20)
    collar(14.4, 15.5, 3.05, 1.6, "Primary")
    collar(16.9, 17.9, 3.1, 1.45, "Red")
    tube(p, "Hardware", [(16.4, 1.2), (17.95, 1.3), (17.95, 1.75), (16.4, 1.8), (16.4, 1.2)], 24, Matrix.Translation((BX, 0, BZ)))

    def mouth(u, v):
        a = u * TAU
        r = 1.85 + 1.4 * v
        return (BX + math.cos(a) * r, 17.85 + 0.06 * math.sin(a * 3), BZ + math.sin(a) * r)

    torn(p, "Accent", lambda u, v: mouth(0.06 + 0.42 * u, v), 9, 3, 0.2, jag=0.5, seed=71)
    torn(p, "Secondary", lambda u, v: mouth(0.6 + 0.2 * u, v), 5, 3, 0.2, jag=0.6, seed=72)
    for d in (38, 100, 158, 250, 345):
        spun(p, "Detail", pt(d, 17.5, 2.4), pt(d, 18.15, 2.4), [(0, 0.3), (0.65, 0.3), (1, 0.18)], 6)
    weld(p, [pt(d, 17.9, 2.35 + 0.2 * math.sin(d / 20)) for d in range(180, 331, 25)], 0.18)
    for d, ch, t in ((40, "Red", 0.0), (135, "Secondary", 0.35), (228, "Primary", -0.3), (318, "Hardware", 0.2)):
        p.bent(ch, [pt(d, 14.9, 2.55), pt(d + 12 * t, 16.2, 2.95), pt(d, 17.5, 2.65)], [1.3, 1.1, 1.35], 0.42, ev(d + 90))
        spun(p, "Detail", pt(d, 17.45, 3.0), pt(d, 17.45, 3.55), [(0, 0.3), (0.7, 0.3), (1, 0.18)], 6)
    weld(p, [pt(d, 15.55, 2.5) for d in range(0, 361, 36)], 0.2)
    torn(p, "Secondary", curved(55, 125, 14.0, 17.6, 3.3, 3.35), 7, 6, 0.24, holes=[(0.6, 0.5, 0.16)], jag=0.6, seed=21)
    wire(p, pt(75, 14.3, 3.2), pt(105, 14.4, 3.2), 0.55, 3, 0.12)
    for k, (d, y) in enumerate(((0, 15.0), (185, 14.9), (90, 17.4), (260, 17.4))):
        rust(p, curved(d - 30, d + 30, y - 0.5, y + 0.5, 3.1, 3.1, 0), 0.5, 0.5, 0.3, 0.4, 80 + k, lift=0.14)

    # ---- two recoil cylinders that do not match
    for d, ch, y1, seed in ((-22, "Secondary", 3.6, 1), (202, "Accent", 2.4, 2)):
        a, e = pt(d, -6.4, 3.75), pt(d, y1, 3.75)
        spun(p, ch, a, e, [(0, 0.8), (0.03, 1.1), (0.12, 1.1), (0.13, 0.95), (0.82, 0.95), (0.83, 1.15), (0.95, 1.15), (1, 0.7)], 18)
        spun(p, "Detail", e, pt(d, 9.0, 3.6), [(0, 0.48), (0.9, 0.48), (1, 0.4)], 12)
        spun(p, "Hardware", pt(d, 8.5, 3.55), pt(d, 9.6, 3.55), [(0, 0.5), (0.2, 0.8), (0.8, 0.8), (1, 0.5)], 10)
        wire(p, pt(d, y1 - 4.0, 3.75), pt(d, y1 - 2.4, 3.75), 1.1, 5, 0.12)
        for y in (-4.4, 0.2):
            spun(p, "Hardware", pt(d, y, 3.75), pt(d, y + 0.5, 3.75), ring(0.9, 1.22, 0.5, 0.1), 16)
    # front yoke that holds barrel and rods, a bent scrap plate with bolts
    for y, ch in ((8.6, "Hardware"),):
        spun(p, ch, ax(y - 0.5), ax(y + 0.5), ring(2.05, 2.85, 1.0, 0.15), 20)
        for d in (-22, 202):
            p.bent("Red", [pt(d + 14, y, 2.5), pt(d, y, 3.6), pt(d - 16, y, 2.5)], [1.0, 1.3, 1.0], 0.4, (0, 1, 0))
    # braces from the cradle under the barrel
    for x, ch in ((-1.9, "Primary"), (2.9, "Secondary")):
        p.bent(ch, [(x, -5.5, -5.0), (x, 0.5, -4.2), (BX + (x - BX) * 0.45, 5.6, -1.9)], [1.0, 0.9, 0.8], 0.45, (1, 0, 0))
        nut(x + 0.3 * (1 if x > 0 else -1), -4.6, -4.85, 1 if x > 0 else -1)
    spun(p, "Hardware", (-2.2, 0.5, -4.2), (3.2, 0.5, -4.2), [(0, 0.45), (0.05, 0.6), (0.95, 0.6), (1, 0.45)], 10)
    braid(p, [(3.2, -6.0, -4.6), (4.6, -2.0, -5.0), (3.6, 1.5, -3.8), (2.2, 3.4, -2.3)], 0.3)

    # ---- receiver: a dark breech block with plates of other things welded round it
    p.slab("Hardware", frame((-2.9, -11, 0), (0, 1, 0), (0, 0, 1)), box(-5.8, -3.9, 5.6, 3.9, 1.3), 6.4, 0.5)
    spun(p, "Hardware", ax(-6.0), ax(-4.6), [(0, 3.2), (0.5, 3.4), (1, 2.8)], 24)
    for d in range(10, 360, 45):
        p.bolt(face(pt(d, -4.6, 2.95), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, 0.28, "Detail")
    # outer side: front plate, a rear plate, and between them the plate that is gone
    torn(p, "Primary", flat_(side(4.2, -7.8, 0.1), 5.0, 8.2), 10, 14, 0.42, holes=[(0.55, 0.8, 0.1)], jag=0.4, seed=31)
    torn(p, "Secondary", flat_(side(4.15, -15.0, -0.3), 4.4, 7.6), 9, 13, 0.42, holes=[(0.4, 0.25, 0.11)], jag=0.45, seed=32)
    for y in (-12.6, -10.4):
        p.slab("Hardware", side(3.4, y, 0), box(-0.25, -3.9, 0.25, 3.9, 0.1), 0.7, 0.1)
    for z, ch in ((2.3, "Detail"), (-2.6, "Red")):
        spun(p, ch, (3.9, -13.2, z), (3.9, -9.8, z), [(0, 0.5), (0.1, 0.62), (0.9, 0.62), (1, 0.5)], 14)
        for y in (-12.6, -10.6):
            spun(p, "Hardware", (3.9, y, z), (3.9, y + 0.35, z), ring(0.55, 0.82, 0.35, 0.08), 14)
    coil(p, "Accent", (4.2, -13.0, 0.7), (4.2, -10.0, 0.7), 0.65, 6, 0.17)
    spun(p, "Detail", (4.2, -13.3, 0.7), (4.2, -9.7, 0.7), [(0, 0.3), (1, 0.3)], 10)
    coil(p, "Detail", (4.1, -13.0, -0.9), (4.1, -10.0, -1.2), 0.4, 9, 0.11)
    braid(p, [(4.0, -13.0, -3.6), (5.0, -11.5, -2.0), (4.4, -10.0, -3.9), (4.2, -8.0, -4.7)], 0.24)
    pipe(p, "Red", [(4.0, -13.0, 3.4), (4.8, -11.0, 3.8), (4.5, -9.0, 4.6), (2.5, -7.0, 4.5)], 0.34, 8)
    patch(p, "Accent", side(4.55, -7.4, -1.4), 3.4, 2.7, 33, 0.2)
    patch(p, "Secondary", side(4.6, -7.9, 2.3), 2.3, 1.8, 34, -0.3)
    patch(p, "Primary", side(4.55, -15.2, 1.4), 2.8, 2.3, 35, 0.28)
    weld(p, [(4.45, -5.6, z) for z in (-3.6, -1.2, 1.2, 3.6)], 0.24)
    for y, z in ((-9.6, 3.4), (-9.6, -3.4), (-6.0, 3.2), (-13.4, 2.8), (-16.4, -3.2), (-16.4, 2.6)):
        nut(4.45, y, z)
    strap(p, [(4.3, -16.6, -1.8), (5.1, -13.6, -1.9), (5.15, -10.0, -1.7), (4.4, -5.6, -2.9)], 0.7, (0, 0, 1), "Hardware", 0.3)
    # mount side
    torn(p, "Secondary", flat_(side(-3.3, -10.8, 0.1, -1), 11.0, 8.0), 20, 12, 0.42, holes=[(0.15, 0.75, 0.08)], jag=0.4, seed=36)
    patch(p, "Primary", side(-3.65, -15.0, -1.8, -1), 3.0, 2.4, 37, 0.2)
    patch(p, "Accent", side(-3.65, -6.6, 2.0, -1), 2.6, 2.2, 38, -0.25)
    for y, z in ((-15.8, 3.2), (-12, 3.4), (-6, -3.4), (-8.4, -3.3)):
        nut(-3.55, y, z, -1)
    lug(p, (-6, -10.8, 0), (-3.4, -10.8, 0), 3.0)

    # top and bottom: torn covers, ribs, a crooked patch, the breech lever
    def lid(z, x, y, w, h, ch, seed, s, holes=()):
        torn(p, ch, flat_(face((x, y, z), (0, 1, 0), (-s, 0, 0), (0, 0, s)), w, h), 12, 9, 0.42, holes=holes, jag=0.42, seed=seed)

    lid(4.2, 0.2, -13.8, 6.2, 6.6, "Primary", 41, 1, [(0.45, 0.7, 0.12)])
    lid(4.35, 0.6, -7.8, 4.8, 5.8, "Accent", 42, 1)
    lid(-4.2, 0.1, -13.6, 6.6, 6.2, "Accent", 43, -1)
    lid(-4.35, 0.4, -7.6, 5.0, 6.4, "Primary", 44, -1, [(0.6, 0.35, 0.11)])
    for s in (1, -1):
        patch(p, "Secondary", face((1.4, -12.2 if s > 0 else -9.0, s * 4.55), (0, 1, 0), (-s, 0, 0), (0, 0, s)), 2.8, 2.4, 45 + s, 0.3 * s)
        spun(p, "Detail", (-2.4, -16.0, s * 4.5), (-2.4, -5.6, s * 4.5), [(0, 0.42), (1, 0.42)], 10)
        for y in (-15.2, -10.8, -6.4):
            spun(p, "Hardware", (-2.4, y, s * 4.5), (-2.4, y + 0.6, s * 4.5), [(0, 0.5), (0.2, 0.66), (0.8, 0.66), (1, 0.5)], 8)
        for x, y in ((2.4, -16.0), (2.5, -5.8), (-0.8, -10.6)):
            p.bolt(face((x, y, s * 4.45), (1, 0, 0), (0, s, 0), (0, 0, s)), 0, 0, 0, 0.3, "Detail")
    strap(p, [(1.0, -16.4, 4.4), (1.1, -14.8, 5.55), (1.0, -10.8, 5.6), (1.2, -9.2, 4.5)], 0.8, (1, 0, 0), "Hardware", 0.35)
    pipe(p, "Detail", [(3.6, -6.4, 2.0), (5.0, -6.6, 3.0), (5.3, -8.6, 4.2)], 0.3, 8)
    spun(p, "Hardware", (5.25, -8.4, 4.05), (5.35, -9.8, 4.9), [(0, 0.35), (0.3, 0.6), (0.8, 0.6), (1, 0.3)], 10)
    # back: a breech door on a hinge, two stubby buffers, one wound with wire
    p.slab("Red", face((0.2, -16.4, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-2.9, -3.6, 3.6, 3.6, 1.2), 0.6, 0.2)
    bk = face((0.4, -17.0, 0.2), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    spun(p, "Secondary", (0.4, -16.8, 0.2), (0.4, -17.5, 0.2), [(0, 2.5), (0.6, 2.35), (1, 1.7)], 20)
    for i, d in enumerate(range(20, 360, 45)):
        if i != 3:
            p.bolt(bk, math.cos(math.radians(d)) * 1.95, math.sin(math.radians(d)) * 1.95, 0.45, 0.28, "Detail")
    p.bent("Accent", [(-2.4, -17.45, -0.6), (0.4, -17.75, 0.2), (3.0, -17.45, 0.9)], [0.9, 1.0, 0.8], 0.38, (0, 0, 1))
    for z in (3.0, -3.0):
        spun(p, "Hardware", (-1.8, -16.6, z), (-1.8, -18.0, z), [(0, 0.7), (0.7, 0.7), (0.75, 1.0), (1, 0.9)], 12)
        spring(p, (2.6, -16.6, z), (2.6, -17.9, z), 0.6, 3, 0.16)
    weld(p, [(x, -16.9, -3.7) for x in (-2.0, 0, 2.0, 3.4)], 0.22)
    # rust and chips
    for k, (y, z, x) in enumerate(((-7.0, 3.2, 4.45), (-8.8, -3.0, 4.45), (-15.8, -2.0, 4.42), (-13.8, 3.0, 4.42))):
        rust(p, flat_(side(x, y, z), 2.4, 2.2), 0.5, 0.5, 0.3, 0.28, k + 2, lift=0.12)
    for k, (d, y, r) in enumerate(
        (
            (60, -0.6, 3.0),
            (130, -2.4, 3.05),
            (250, -1.4, 2.95),
            (70, 6.8, 2.2),
            (170, 9.4, 2.15),
            (300, 6.6, 2.2),
            (100, 12.6, 1.98),
            (10, -3.4, 2.98),
            (340, 13.8, 1.96),
        )
    ):
        rust(p, curved(d - 25, d + 25, y - 1.2, y + 1.2, r, r, 0), 0.5, 0.5, 0.27, 0.3, k + 10, lift=0.14)
    for k, (x, y, z) in enumerate(((0, -14, 4.45), (1.5, -7, 4.6), (-0.5, -12, -4.45), (1.2, -6.8, -4.6))):
        s = 1 if z > 0 else -1
        rust(p, flat_(face((x, y, z), (0, 1, 0), (-s, 0, 0), (0, 0, s)), 2.6, 2.4), 0.5, 0.5, 0.3, 0.26, 60 + k, lift=0.1)
    chips(p, 40, 3, "Primary", 0.9)
    chips(p, 30, 5, "Secondary", 0.9)
    chips(p, 16, 6, "Accent", 0.8)
    # the game holds five paints: deep rust goes into the rust paint
    red_mesh = bpy.data.meshes.new("rust")
    p.mesh["Red"].to_mesh(red_mesh)
    p.mesh["Primary"].from_mesh(red_mesh)
    p.mesh["Red"].clear()
    junk_look(b)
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
