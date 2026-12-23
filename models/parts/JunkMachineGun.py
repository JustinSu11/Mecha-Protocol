"""JunkMachineGun

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_junk import V, flat_, junk_look, patch, rust, strap, torn, weld, wire

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (3.764, 14.091, 4.214)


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
    b = Remake("JunkMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    BZ = 1.0
    ax = lambda y, x=0: V((x, y, BZ))
    ev = lambda d: V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))
    pt = lambda d, y, r: ax(y) + ev(d) * r

    def curved(a0, a1, y0, y1, r0, r1, cz=BZ, cx=0.0):
        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            r = r0 + (r1 - r0) * v + 0.04 * math.sin(u * 8 + v * 7)
            return (cx + math.cos(a) * r, y0 + (y1 - y0) * v, cz + math.sin(a) * r)

        return P

    def side(x, y, z, s=1):
        return face((x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))

    def nut(x, y, z, s=1, r=0.22):
        p.bolt(side(x, y, z, s), 0, 0, 0, r, "Detail")

    # ---- six thin barrels, no two alike, round one spindle
    spun(p, "Hardware", ax(-2), ax(12.2), [(0, 0.55), (1, 0.5)], 12)
    for k in range(6):
        d = k * 60 + 30
        y1 = (13.9, 13.2, 14.0, 13.6, 13.0, 13.8)[k]
        ch = ("Detail", "Primary", "Hardware", "Primary", "Secondary", "Detail")[k]
        a, e = pt(d, -2, 1.22), pt(d, y1 - 0.7, 1.22)
        spun(p, ch, a, e, [(0, 0.37), (1, 0.37)], 14)
        spun(p, "Hardware", pt(d, y1 - 0.75, 1.22), pt(d, y1 + 0.0, 1.22), ring(0.27, 0.5, 0.75, 0.08), 14)
    for d, y, ch in ((90, 7.2, "Accent"), (210, 2.2, "Secondary"), (330, 8.8, "Primary")):
        spun(p, ch, pt(d, y, 1.22), pt(d, y + 1.6, 1.22), [(0, 0.42), (0.1, 0.52), (0.9, 0.52), (1, 0.42)], 14)
        wire(p, pt(d, y + 0.2, 1.22), pt(d, y + 1.2, 1.22), 0.56, 3, 0.08)
    for k, (d, y) in enumerate(((30, 9.2), (330, 3.0), (90, 1.0), (30, 1.8), (330, 12.3), (150, 8.0))):
        spun(p, "Primary" if k % 2 else "Detail", pt(d, y, 1.22), pt(d, y + 0.7, 1.22), ring(0.34, 0.5, 0.7, 0.09), 14)
    # two holding discs: one a rusty plate, one a wheel of another colour, patched
    for y, ch, ro in ((5.0, "Secondary", 2.15), (11.3, "Accent", 2.05)):
        tube(
            p,
            ch,
            [(y - 0.35, 0.5), (y - 0.35, ro - 0.15), (y - 0.2, ro), (y + 0.2, ro), (y + 0.35, ro - 0.15), (y + 0.35, 0.5), (y - 0.35, 0.5)],
            18,
            Matrix.Translation((0, 0, BZ)),
        )
        for d in range(0, 360, 60):
            if not (y > 6 and d == 120):
                p.bolt(face(pt(d, y + 0.35, ro - 0.35), (1, 0, 0), (0, 0, -1), (0, 1, 0)), 0, 0, 0, 0.2, "Detail")
        weld(p, [pt(d, y - 0.4, 0.75) for d in range(0, 361, 45)], 0.14)
    torn(p, "Primary", curved(20, 130, 4.4, 5.7, 2.3, 2.3), 8, 2, 0.2, jag=0.5, seed=3)
    torn(p, "Hardware", curved(190, 340, 10.8, 11.9, 2.2, 2.2), 10, 2, 0.2, jag=0.45, seed=4)
    wire(p, ax(5.6), ax(6.8), 1.7, 3, 0.1)
    spun(p, "Detail", ax(12.0), ax(12.9), [(0, 0.9), (0.5, 0.75), (1, 0.3)], 10)

    # ---- slim receiver: dark block, torn plates, one gone on the outer side
    p.slab("Hardware", frame((-1.45, -7.2, BZ), (0, 1, 0), (0, 0, 1)), box(-5.6, -1.85, 5.4, 1.85, 0.7), 2.9, 0.3)
    spun(p, "Primary", ax(-2.6), ax(-0.6), [(0, 1.9), (0.15, 2.15), (0.8, 2.15), (1, 1.7)], 20)
    for y in (-2.55, -0.75):
        weld(p, [pt(d, y, 2.12) for d in range(0, 361, 36)], 0.16)
    for d in (10, 130, 250):
        spun(p, "Detail", pt(d, -1.6, 2.0), pt(d, -1.6, 2.5), [(0, 0.25), (0.7, 0.25), (1, 0.15)], 6)
    # outer side: front and back plate, between them springs and feed gear
    torn(p, "Secondary", flat_(side(2.0, -11.0, BZ), 4.2, 3.9), 9, 8, 0.3, holes=[(0.35, 0.6, 0.14)], jag=0.4, seed=11)
    torn(p, "Primary", flat_(side(2.0, -3.9, BZ + 0.3), 3.0, 3.3), 7, 7, 0.3, jag=0.45, seed=12)
    coil(p, "Accent", (2.0, -8.7, BZ + 0.8), (2.0, -5.7, BZ + 0.8), 0.45, 6, 0.12)
    spun(p, "Detail", (2.0, -9.0, BZ + 0.8), (2.0, -5.3, BZ + 0.8), [(0, 0.2), (1, 0.2)], 8)
    spun(p, "Detail", (1.3, -7.2, BZ - 0.6), (2.3, -7.2, BZ - 0.6), [(0, 0.75), (0.6, 0.75), (0.7, 0.55), (1, 0.5)], 10)
    for d in range(0, 360, 45):
        spun(
            p,
            "Detail",
            (1.95, -7.2 + 0.85 * math.cos(math.radians(d)), BZ - 0.6 + 0.85 * math.sin(math.radians(d))),
            (2.3, -7.2 + 0.85 * math.cos(math.radians(d)), BZ - 0.6 + 0.85 * math.sin(math.radians(d))),
            [(0, 0.16), (1, 0.12)],
            6,
        )
    patch(p, "Accent", side(2.3, -11.6, BZ - 0.7), 2.2, 1.7, 13, 0.22)
    patch(p, "Accent", side(2.3, -3.8, BZ + 1.1), 1.6, 1.3, 14, -0.3)
    braid(p, [(2.2, -12.4, BZ + 1.2), (3.0, -10.2, BZ + 2.0), (2.8, -7.6, BZ + 2.2), (1.6, -5.4, BZ + 2.0)], 0.17)
    for y, z in ((-12.6, 1.6), (-12.7, -1.4), (-9.4, -1.5), (-5.0, 1.6), (-2.9, -1.0)):
        nut(2.2, y, BZ + z)
    # mount side and lug
    torn(p, "Primary", flat_(side(-1.75, -7.3, BZ, -1), 10.0, 3.8), 18, 8, 0.3, holes=[(0.8, 0.7, 0.09)], jag=0.4, seed=15)
    patch(p, "Secondary", side(-2.05, -10.6, BZ - 0.5, -1), 2.4, 2.0, 16, 0.2)
    patch(p, "Accent", side(-2.05, -3.6, BZ + 0.4, -1), 2.0, 1.6, 17, -0.25)
    lug(p, (-4, -6.8, 0.4), (-1.9, -6.8, 0.4), 2.0)
    # top: torn lid, a bent handle strap, the cocking lever
    torn(p, "Accent", flat_(face((0, -10.2, BZ + 2.05), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), 5.4, 3.1), 10, 6, 0.3, holes=[(0.3, 0.5, 0.13)], jag=0.45, seed=18)
    torn(p, "Secondary", flat_(face((0, -4.8, BZ + 2.15), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), 5.0, 2.8), 10, 6, 0.3, jag=0.45, seed=19)
    patch(p, "Primary", face((0.1, -5.6, BZ + 2.4), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), 2.2, 1.9, 20, 0.3)
    strap(p, [(0.2, -12.4, BZ + 2.0), (0.3, -11.0, 3.75), (0.2, -7.4, 3.8), (0.4, -6.0, BZ + 2.2)], 0.6, (1, 0, 0), "Hardware", 0.25)
    pipe(p, "Detail", [(1.4, -9.0, BZ + 1.7), (3.0, -9.2, BZ + 2.0), (3.3, -10.4, BZ + 2.3)], 0.2, 8)
    spun(p, "Hardware", (3.3, -10.2, BZ + 2.25), (3.35, -11.3, BZ + 2.65), [(0, 0.22), (0.3, 0.42), (0.8, 0.42), (1, 0.2)], 10)
    # back: a welded plate, two spade grips bent from pipe, one wound with wire
    p.slab("Red", face((0, -12.7, BZ), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-1.8, -2.0, 1.9, 2.0, 0.6), 0.45, 0.14)
    bk = face((0, -13.15, BZ), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    spun(p, "Secondary", (0, -13.0, BZ), (0, -13.55, BZ), [(0, 1.15), (0.6, 1.05), (1, 0.7)], 16)
    for x, y in ((-1.35, 1.5), (1.4, 1.5), (-1.35, -1.5)):
        p.bolt(bk, x, y, 0.05, 0.22, "Detail")
    p.bolt(bk, 0, 0, 0.4, 0.4, "Detail")
    for s, ch in ((1, "Hardware"), (-1, "Primary")):
        pipe(p, ch, [(s * 1.2, -12.8, BZ + 1.3), (s * 2.1, -13.6, BZ + 1.1), (s * 2.2, -13.7, BZ - 1.0), (s * 1.2, -12.8, BZ - 1.3)], 0.24, 8)
    wire(p, (2.15, -13.66, BZ + 0.5), (2.18, -13.68, BZ - 0.6), 0.34, 4, 0.08)

    # ---- ammunition drum under the receiver: an old can with its own patches
    DY, DZ, DR = -6.2, -2.0, 2.0
    spun(p, "Secondary", (-1.6, DY, DZ), (2.9, DY, DZ), [(0, 1.45), (0.06, DR), (0.3, DR), (0.33, 1.8), (0.67, 1.8), (0.7, DR), (0.94, DR), (1, 1.5)], 22)
    for x in (-1.0, 2.1):
        spun(p, "Hardware", (x, DY, DZ), (x + 0.3, DY, DZ), ring(1.7, 1.95, 0.3, 0.07), 22)
    spun(p, "Primary", (2.85, DY, DZ), (3.25, DY, DZ), [(0, 1.35), (0.7, 1.3), (1, 0.9)], 18)
    spun(p, "Accent", (3.2, DY, DZ), (3.65, DY, DZ), [(0, 0.55), (0.8, 0.5), (1, 0.3)], 14)
    for d in (15, 75, 195, 255, 315):
        p.bolt(side(3.22, DY + 1.02 * math.cos(math.radians(d)), DZ + 1.02 * math.sin(math.radians(d))), 0, 0, 0, 0.17, "Detail")
    for a in (-40, 220):
        an = math.radians(a)
        p.bent(
            "Red",
            [(3.35, DY, DZ), (3.15, DY + 1.3 * math.cos(an), DZ + 1.3 * math.sin(an)), (2.4, DY + 2.05 * math.cos(an), DZ + 2.0 * math.sin(an))],
            [0.5, 0.5, 0.45],
            0.18,
            (0, -math.sin(an), math.cos(an)),
        )
    wire(p, (0.0, DY, DZ), (0.75, DY, DZ), 1.82, 4, 0.09)

    def can(u, v):
        a = math.radians(330 - 190 * u)
        return (-1.2 + 3.6 * v, DY + math.cos(a) * 2.13, DZ + math.sin(a) * 2.13)

    torn(p, "Primary", lambda u, v: can(0.6 + 0.35 * u, v), 6, 5, 0.16, holes=[(0.5, 0.5, 0.18)], jag=0.55, seed=22)
    torn(p, "Accent", lambda u, v: can(0.12 + 0.25 * u, 0.25 + 0.6 * v), 5, 4, 0.16, jag=0.6, seed=23)
    for y in (-7.9, -4.5):
        strap(p, [(0.9, y, -0.8), (0.9, y + (-0.6 if y < DY else 0.6), -1.9), (0.9, y + (0.2 if y < DY else -0.2), -3.5)], 0.5, (1, 0, 0), "Red", 0.2)
    # the belt: rounds climbing from the drum into the feed port, in front of the outer plate
    path = [
        V((2.6, -5.0, -0.55)),
        V((2.9, -3.9, -0.9)),
        V((3.0, -2.9, -0.65)),
        V((3.0, -2.2, 0.15)),
        V((2.9, -2.3, 1.25)),
        V((2.55, -2.9, 1.9)),
        V((1.9, -3.6, 2.05)),
    ]
    L = [0]
    for a, e in zip(path, path[1:]):
        L.append(L[-1] + (e - a).length)

    def along_belt(s):
        i = max(k for k in range(len(path) - 1) if L[k] <= s + 1e-6)
        d = (path[i + 1] - path[i]).normalized()
        return path[i] + d * (s - L[i]), d

    n_ = int(L[-1] / 0.72)
    for i in range(n_ + 1):
        c, d = along_belt(i * L[-1] / n_)
        u = d.cross(V((1, 0, 0))).normalized()
        w = d.cross(u).normalized()
        if w.x < 0:
            w = -w
        # rounds point forward, across the run of the belt
        fwd = V((1, 0, 0)).cross(d).normalized()
        if fwd.y < 0:
            fwd = -fwd
        spun(p, "Accent", c - fwd * 0.8, c + fwd * 0.45, [(0, 0.25), (0.08, 0.32), (0.12, 0.25), (0.18, 0.32), (1, 0.31)], 14)
        spun(p, "Primary", c + fwd * 0.45, c + fwd * 1.05, [(0, 0.28), (0.4, 0.24), (1, 0.05)], 14)
        spun(p, "Hardware", c - fwd * 0.2, c + fwd * 0.12, ring(0.28, 0.39, 0.32, 0.05), 10)
    p.slab("Hardware", side(1.7, -3.7, BZ + 1.05), box(-1.0, -0.55, 0.9, 0.55, 0.2), 0.7, 0.15)
    braid(p, [(1.0, -12.0, BZ - 1.9), (2.2, -10.2, -2.6), (2.0, -8.6, -3.0), (1.0, -7.4, -2.6)], 0.2)
    pipe(p, "Hardware", [(0, -3.4, -2.6), (0.2, 0.2, -1.8), (0, 3.6, -0.2), (0, 5.0, BZ - 1.7)], 0.28, 8)
    # rust and chips
    for k, (x, y, z) in enumerate(((2.18, -12.2, BZ - 0.2), (2.18, -10.0, BZ + 1.0), (2.18, -3.3, BZ - 0.6), (-1.92, -8.4, BZ + 0.5), (-1.92, -5.0, BZ - 1.0))):
        rust(p, flat_(side(x, y, z, 1 if x > 0 else -1), 1.6, 1.4), 0.5, 0.5, 0.3, 0.3, k + 2, lift=0.08)
    for k, (y, x) in enumerate(((-11.2, 0.6), (-8.8, -0.8), (-4.2, -0.6))):
        rust(p, flat_(face((x, y, BZ + 2.2 + 0.05 * k), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), 1.8, 1.6), 0.5, 0.5, 0.3, 0.28, 30 + k, lift=0.1)
    for k, (d, y, r) in enumerate(((40, -1.7, 2.15), (200, -1.2, 2.15), (60, 11.3, 2.05), (300, 5.0, 2.15))):
        rust(p, curved(d - 25, d + 25, y - 0.4, y + 0.4, r, r), 0.5, 0.5, 0.3, 0.4, k + 40, lift=0.1)
    chips(p, 24, 3, "Primary", 0.6)
    chips(p, 18, 5, "Secondary", 0.6)
    chips(p, 10, 6, "Accent", 0.5)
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
