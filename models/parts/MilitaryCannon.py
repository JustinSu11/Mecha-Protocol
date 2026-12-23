"""Military cannon: one heavy barrel in an olive sleeve, box muzzle brake, two recoil cylinders, faceted receiver. Mech at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_military import FR, V, chevrons, eye, flush, latch, plate, ribbed, row, stencil

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.52, 18.154, 5.527)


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
    b = Remake("MilitaryCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    E = lambda a: V(math.cos(a), 0, math.sin(a))
    D = math.pi / 180

    def lathe(ch, prof, sides=28, x=0.0, z=0.0):
        p.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def octa(r, y, turn=22.5):
        return [tuple(E(turn * D + TAU * i / 8) * r + V(0, y, 0)) for i in range(8)]

    def slug(ch, y0, y1, r, c=0.2):
        p.loft(ch, F, [octa(r - c, y0), octa(r, y0 + c), octa(r, y1 - c), octa(r - c, y1)], True)

    def collar(ch, y0, y1, r, ri, c=0.18):
        p.loft(ch, F, [octa(r - c, y0), octa(r, y0 + c), octa(r, y1 - c), octa(r - c, y1), octa(ri, y1), octa(ri, y0), octa(r - c, y0)], False)

    def block(ch, y0, y1, x0, x1, z0, z1, c=0.4):
        p.loft(
            ch, F, [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, 0.18), (y0 + 0.18, 0), (y1 - 0.18, 0), (y1, 0.18))], True
        )

    def faces(r, y, idx=range(8), dy=(0,), size=0.16):
        for i in idx:
            e = E(i * 45 * D)
            rr_ = r * math.cos(22.5 * D)
            for d in dy:
                flush(p, FR(e * rr_ + V(0, y + d, 0), e, Y), 0, 0, 0, size)

    # ---- the barrel: one thick tube
    lathe("Hardware", [(-3.4, 2.05), (3.6, 2.05)])
    lathe("Secondary", [(3.4, 1.7), (11.4, 1.62)])
    lathe("Detail", [(11.2, 1.75), (14.2, 1.75)])
    # cooling fins at the root
    for i in range(5):
        y = -1.3 + i * 0.86
        hoop(p, "Hardware" if i % 2 else "Secondary", y, y + 0.42, 1.9, 2.62, 0.12, 48)
    collar("Primary", -2.5, -1.45, 2.95, 1.9)
    faces(2.95, -1.98, size=0.2)
    collar("Primary", 3.0, 4.2, 2.75, 1.6)
    faces(2.75, 3.6, size=0.18)
    # thermal sleeve: two olive faceted sections with an exact gap, a bone band between
    for y0, y1 in ((4.45, 7.35), (7.95, 10.85)):
        slug("Primary", y0, y1, 2.55, 0.28)
        for i in (0, 4):
            e = E(i * 45 * D)
            f = FR(e * 2.34 + V(0, (y0 + y1) / 2, 0), e, Z)
            p.slab("Secondary", f, box(-0.55, -1.15, 0.55, 1.15, 0.28), 0.22, 0.08)
            for v in (-0.75, 0.75):
                flush(p, f, 0, v, 0.22, 0.15)
    collar("Accent", 7.4, 7.9, 2.72, 1.5, 0.08)
    collar("Secondary", 11.0, 11.9, 2.7, 1.3)
    faces(2.7, 11.45, size=0.16)
    collar("Accent", 12.45, 12.95, 2.05, 1.6, 0.06)
    # ---- the muzzle brake: a box with two open ports, open bore
    collar("Secondary", 13.6, 14.6, 2.6, 1.2, 0.25)
    faces(2.6, 14.1)
    lathe("Hardware", [(14.4, 1.35), (17.2, 1.35)], 20)
    collar("Primary", 15.45, 16.25, 3.1, 1.2, 0.2)
    faces(3.1, 15.85, size=0.18)
    collar("Primary", 16.95, 18.0, 3.2, 1.25, 0.28)
    faces(3.2, 17.45, (1, 2, 3, 5, 6, 7, 0, 4), size=0.18)
    collar("Accent", 17.75, 17.98, 2.15, 1.25, 0.04)
    lathe("Hardware", [(17.2, 1.27), (17.3, 1.27)], 20)
    for s in (-1, 1):
        block("Primary", 14.3, 17.3, -1.15, 1.15, s * 2.85 - 0.35, s * 2.85 + 0.35, 0.2)
        for y in (14.9, 16.6):
            for x in (-0.6, 0.6):
                flush(p, FR((x, y, s * 3.2), V(0, 0, s), Y), 0, 0, 0, 0.15)
    # ---- two recoil cylinders, above and below, rods to a yoke on the barrel
    for s in (-1, 1):
        z = s * 3.9
        lathe("Primary", [(-3.2, 0.75), (-2.9, 1.0), (4.6, 1.0), (4.9, 0.8)], 12, 0, z)
        for y in (-1.9, 3.7):
            lathe("Secondary", [(y - 0.35, 1.0), (y - 0.25, 1.12), (y + 0.25, 1.12), (y + 0.35, 1.0)], 12, 0, z)
        lathe("Accent", [(1.0, 0.98), (1.45, 0.98)], 12, 0, z)
        lathe("Hardware", [(4.8, 0.72), (5.4, 0.6)], 14, 0, z)
        lathe("Detail", [(5.2, 0.52), (10.2, 0.52)], 10, 0, z)
        block("Secondary", 9.3, 10.6, -0.85, 0.85, min(s * 2.0, s * 4.7), max(s * 2.0, s * 4.7), 0.3)
        for x in (-0.86, 0.86):
            for y in (9.65, 10.25):
                flush(p, FR((x, y, z), V(x, 0, 0), Z), 0, 0, 0, 0.18)
        spun(p, "Detail", (0, 10.55, z), (0, 11.0, z), [(0, 0.45), (0.8, 0.45), (1, 0.3)], 6)
    collar("Hardware", 9.3, 10.6, 2.75, 1.5, 0.15)
    # ---- cradle cheeks beside the barrel root
    for s in (-1, 1):
        f = FR((s * 2.55, -0.1, 0), V(s, 0, 0), Z)
        pts = [(-3.0, -2.1), (1.5, -2.1), (3.6, -0.9), (3.6, 0.9), (1.5, 2.1), (-3.0, 2.1)]
        if s < 0:
            pts = [(-u, v) for u, v in pts][::-1]
        p.slab("Primary", f, pts, 0.55, 0.16)
        p.slab("Secondary", f @ Matrix.Translation((-0.9 * s, 0, 0.5)), box(-1.6, -1.15, 1.6, 1.15, 0.4), 0.25, 0.08)
        for u in (-2.0, 0.2):
            for v in (-0.75, 0.75):
                flush(p, f, u * s, v, 0.75, 0.17)
        for v in (-1.55, 1.55):
            row(p, f, (-2.5 * s, v), (1.0 * s, v), 0.55, 3, 0.18)
        spun(p, "Detail", (s * 2.9, 2.3, 0), (s * 3.55, 2.3, 0), [(0, 0.8), (0.6, 0.8), (1, 0.6)], 12)
        spun(p, "Hardware", (s * 3.5, 2.3, 0), (s * 3.7, 2.3, 0), [(0, 0.35), (1, 0.3)], 6)
    # ---- the receiver: dark machinery under big olive plates
    block("Hardware", -16.4, -2.4, -3.0, 3.0, -3.7, 3.7, 1.0)
    # front and back frames
    block("Primary", -3.7, -2.4, -3.7, 3.7, -4.4, 4.4, 1.3)
    block("Primary", -16.6, -15.3, -3.7, 3.7, -4.4, 4.4, 1.3)
    block("Secondary", -10.1, -9.3, -3.45, 3.45, -4.1, 4.1, 1.1)
    for y in (-3.05, -15.95):
        for s in (-1, 1):
            row(p, FR((s * 3.7, y, 0), V(s, 0, 0), Z), (0, -2.6), (0, 2.6), 0, 5, 0.2)
            row(p, FR((0, y, s * 4.4), V(0, 0, s), Y), (0, -2.0), (0, 2.0), 0, 4, 0.2)

    # upper and lower plates of the sides
    def side(s):
        for y0, y1 in ((-15.1, -10.3), (-9.1, -3.9)):
            ym = (y0 + y1) / 2
            L = y1 - y0
            f = FR((s * 3.0, ym, 0), V(s, 0, 0), Z)
            plate(p, f, L, 5.6, "Primary", 0.7, 1.0, False, False)
            for v in (-2.35, 2.35):
                row(p, f, (-L / 2 + 1.2, v), (L / 2 - 1.2, v), 0.7, 5, 0.17)
            for z in (-3.05, 3.05):
                p.slab("Secondary", FR((s * 2.9, ym, z), V(s, 0, 0), Z), box(-L / 2 + 0.3, -0.3, L / 2 - 0.3, 0.3, 0.15), 0.5, 0.1)

    side(1)
    side(-1)
    # +x: rear a ribbed box cover with latches, front a stencil hatch
    ribbed(p, FR((3.7, -12.7, -0.2), X, Z), 4.0, 3.5, "Secondary", 0.45, 3)
    for y in (-13.8, -11.6):
        latch(p, FR((4.15, y, 1.45), X, Z), 0.7)
    f = FR((3.7, -6.5, 0.1), X, Z)
    p.slab("Secondary", f, box(-2.25, -1.55, 2.25, 1.55, 0.45), 0.35, 0.1)
    stencil(p, f, "5-07", 1.55, 0.38)
    stencil(p, f, "5-07", 1.55, 0.42)
    for u in (-1.9, 1.9):
        for v in (-1.2, 1.2):
            flush(p, f, u, v, 0.35, 0.15)
    chevrons(p, FR((3.7, -5.6, -1.95), X, Z), 2, 0.6)
    # -x: the bearing to the mech
    spun(p, "Primary", (-3.5, -9.7, 0), (-4.6, -9.7, 0), [(0, 3.2), (0.6, 3.2), (1, 2.8)], 28)
    lug(p, (-5.6, -9.7, 0), (-4.4, -9.7, 0), 2.5)
    for i in range(10):
        a = TAU * i / 10
        flush(p, FR((-4.6, -9.7 + math.cos(a) * 2.85, math.sin(a) * 2.85), (-1, 0, 0), Z), 0, 0, 0, 0.16)
    # top and bottom alike: ribbed covers, latches, lifting eyes
    for s in (-1, 1):
        n = V(0, 0, s)
        for y, L, ch, k in ((-12.7, 4.6, "Primary", 4), (-6.5, 4.8, "Secondary", 4)):
            ribbed(p, FR((0, y, s * 3.7), n, V(-s, 0, 0)), L, 4.6, ch, 0.55, k)
            for x in (-2.5, 2.5):
                latch(p, FR((x, y, s * 3.95), n, V(1 if x > 0 else -1, 0, 0)), 0.55)
        for y in (-15.95, -3.05):
            eye(p, (0, y, s * 4.3), n, 0.75, Y)
    # pipes along the lower and upper corners
    for s in (-1, 1):
        for x in (-3.3, 3.3):
            P = pipe(p, "Detail", [(x * 0.8, -15.4, s * 4.0), (x, -14.4, s * 4.1), (x, -5.0, s * 4.1), (x * 0.8, -3.5, s * 4.0)], 0.3, 8, 4)
            for y in (-11.6, -7.6):
                spun(p, "Hardware", (x, y - 0.3, s * 4.1), (x, y + 0.3, s * 4.1), [(0, 0.42), (0.2, 0.52), (0.8, 0.52), (1, 0.42)], 10)
    # ---- the back: breech buffer, a hatch, grips
    B = FR((0, -16.6, 0), (0, -1, 0), Z)
    p.slab("Primary", B, box(-2.9, -3.4, 2.9, 3.4, 0.9), 0.4, 0.14)
    for x in (-2.35, 2.35):
        row(p, B, (x, -2.5), (x, 2.5), 0.4, 5, 0.19)
    spun(p, "Hardware", (0, -16.9, 0), (0, -17.45, 0), [(0, 1.8), (0.7, 1.8), (1, 1.55)], 24)
    spun(p, "Primary", (0, -17.4, 0), (0, -17.85, 0), [(0, 1.25), (0.7, 1.25), (1, 1.0)], 16)
    spun(p, "Accent", (0, -17.8, 0), (0, -18.0, 0), [(0, 0.5), (1, 0.42)], 8)
    boltring(p, (0, -17.45, 0), X, Z, 1.5, 8, 0.17)
    for z in (-2.6, 2.6):
        pipe(p, "Detail", [(-1.4, -16.9, z), (-1.3, -17.6, z), (1.3, -17.6, z), (1.4, -16.9, z)], 0.22, 8, 2)
    # recoil springs on the rods, hoses from the cylinders into the receiver, vent slats, ribs on the bare barrel
    for s in (-1, 1):
        z = s * 3.9
        coil(p, "Hardware", (0, 5.7, z), (0, 9.2, z), 0.78, 8, 0.17, 7, 18)
        for x in (-1, 1):
            braid_ = pipe(p, "Hardware", [(x * 0.8, -2.4, z), (x * 1.7, -1.6, z - s * 0.1), (x * 1.75, 0.2, z - s * 0.2), (x * 0.85, 0.9, z)], 0.24, 8, 6)
            fitting(p, braid_[0], braid_[1] - braid_[0], 0.2, "Accent")
            fitting(p, braid_[-1], braid_[-2] - braid_[-1], 0.2, "Accent")
    for x in (-1, 1):
        for z in (-1, 1):
            for k in range(4):
                p.slab("Hardware", FR((x * 3.72, -9.7, z * (0.55 + k * 0.55)), V(x, 0, 0), Z), box(-0.3, -0.14, 0.3, 0.14, 0.08), 0.22, 0.05)
    for i in range(8):
        e = E(i * 45 * D)
        spun(p, "Secondary", e * 1.85 + V(0, 11.8, 0), e * 1.85 + V(0, 13.7, 0), [(0, 0.16), (0.12, 0.28), (0.88, 0.28), (1, 0.16)], 12)
    for y0 in (-2.62, 2.9, 10.86, 12.32, 14.62, 16.3):
        hoop(p, "Primary" if y0 < 3 else "Secondary", y0, y0 + 0.14, 1.6, 2.2 if y0 > 12 else 2.45, 0.05, 56)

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
