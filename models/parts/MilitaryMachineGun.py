"""Military machine gun: six barrels with two holding discs, a slim plated receiver, a ribbed ammo box with a visible belt. Mech at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_military import FR, V, eye, flush, latch, plate, ribbed, row

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Primary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.29, 14.06, 4.004)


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
    b = Remake("MilitaryMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    D = math.pi / 180
    E = lambda a: V(math.cos(a), 0, math.sin(a))

    def lathe(ch, prof, sides=20, x=0.0, z=0.0):
        p.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def octa(r, y):
        return [tuple(E(22.5 * D + TAU * i / 8) * r + V(0, y, 0)) for i in range(8)]

    def collar(ch, y0, y1, r, ri, c=0.14):
        p.loft(ch, F, [octa(r - c, y0), octa(r, y0 + c), octa(r, y1 - c), octa(r - c, y1), octa(ri, y1), octa(ri, y0), octa(r - c, y0)], False)

    def block(ch, y0, y1, x0, x1, z0, z1, c=0.35):
        p.loft(
            ch, F, [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, 0.14), (y0 + 0.14, 0), (y1 - 0.14, 0), (y1, 0.14))], True
        )

    # ---- six barrels on a spindle, two holding discs
    lathe("Secondary", [(-0.6, 0.7), (12.3, 0.7)], 16)
    for i in range(6):
        a = TAU * i / 6
        x, z = math.cos(a) * 1.5, math.sin(a) * 1.5
        lathe("Hardware", [(0, 0.56), (2.6, 0.56), (2.8, 0.43), (13.0, 0.43)], 14, x, z)
        lathe("Detail", [(2.9, 0.55), (3.3, 0.55)], 14, x, z)
        lathe("Detail", [(12.9, 0.56), (13.9, 0.56), (14.0, 0.44)], 14, x, z)
        lathe("Hardware", [(13.95, 0.27), (14.03, 0.27)], 10, x, z)
    for y0, y1, r in ((6.3, 7.3, 2.45), (11.6, 12.6, 2.4)):
        collar("Primary", y0, y1, r, 0.5, 0.2)
        collar("Accent", y1 - 0.02, y1 + 0.18, r * 0.55, 0.5, 0.04)
        for i in range(8):
            e = E(i * 45 * D)
            for d in (-0.22, 0.22):
                flush(p, FR(e * r * math.cos(22.5 * D) + V(0, (y0 + y1) / 2 + d, 0), e, Y), 0, 0, 0, 0.15)
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            flush(p, FR(E(a) * 1.8 + V(0, y0, 0), (0, -1, 0), Z), 0, 0, 0, 0.17)
    for y in (8.9, 9.6, 10.3):
        collar("Secondary", y, y + 0.3, 1.3, 0.6, 0.06)
    # ---- rotor housing: cooling rings and a clamp
    lathe("Hardware", [(-2.0, 2.1), (0.4, 2.1)], 28)
    for i in range(3):
        y = -1.75 + i * 0.55
        hoop(p, "Detail", y, y + 0.25, 1.9, 2.5, 0.08, 40)
    collar("Primary", 0.1, 1.5, 2.75, 1.9, 0.25)
    for i in range(8):
        e = E(i * 45 * D)
        flush(p, FR(e * 2.55 + V(0, 0.8, 0), e, Y), 0, 0, 0, 0.2)
    # ---- the receiver: slim, dark core, olive plates with gaps
    block("Hardware", -12.8, -1.9, -1.55, 1.55, -1.95, 1.95, 0.55)
    block("Primary", -2.6, -1.6, -2.05, 2.05, -2.55, 2.55, 0.75)
    block("Primary", -13.2, -12.2, -2.05, 2.05, -2.55, 2.55, 0.75)
    block("Secondary", -7.7, -7.0, -1.85, 1.85, -2.3, 2.3, 0.65)
    for y in (-2.1, -12.7):
        for s in (-1, 1):
            row(p, FR((s * 2.05, y, 0), V(s, 0, 0), Z), (0, -1.5), (0, 1.5), 0, 4, 0.17)
            row(p, FR((0, y, s * 2.55), V(0, 0, s), Y), (-1.0, 0), (1.0, 0), 0, 3, 0.17)
    for y0, y1 in ((-12.05, -7.85), (-6.85, -2.75)):
        ym, L = (y0 + y1) / 2, y1 - y0
        for s in (-1, 1):
            plate(p, FR((s * 1.5, ym, 0), V(s, 0, 0), Z), L, 3.0, "Primary", 0.42, 0.65, True, True)
            ribbed(p, FR((0, ym, s * 1.95), V(0, 0, s), V(-s, 0, 0)), L - 0.4, 2.5, "Secondary" if y0 < -8 else "Primary", 0.42, 4)
    # pipes along the four corners
    for s in (-1, 1):
        for x in (-1.75, 1.75):
            pipe(p, "Detail", [(x * 0.8, -12.3, s * 2.15), (x, -11.4, s * 2.3), (x, -3.4, s * 2.3), (x * 0.9, -1.9, s * 2.2)], 0.2, 8, 4)
            for y in (-10.2, -7.35, -4.4):
                spun(p, "Hardware", (x, y - 0.22, s * 2.3), (x, y + 0.22, s * 2.3), [(0, 0.28), (0.2, 0.36), (0.8, 0.36), (1, 0.28)], 10)
    # ---- the ammo box on +x, below, with ribbed covers and latches
    block("Hardware", -11.4, -4.2, 1.9, 3.45, -3.55, 0.15, 0.5)
    for y in (-11.15, -4.45):
        block("Secondary", y - 0.3, y + 0.3, 1.85, 3.95, -3.75, 0.35, 0.55)
    ribbed(p, FR((3.38, -7.8, -1.7), X, Z), 6.0, 3.2, "Primary", 0.3, 4)
    ribbed(p, FR((2.8, -7.8, -3.5), (0, 0, -1), X), 5.8, 1.6, "Secondary", 0.25, 4)
    # the box number: plate and digits from plain bars in a keep node, so it survives the plain model
    kp = b.node("keep")
    kp.bevel = 0
    NF = FR((3.68, -7.8, -1.6), X, Z)
    kp.slab("Secondary", NF, box(-1.65, -0.9, 1.65, 0.9, 0.2), 0.2, 0.05)
    NW, NH, NT = 0.74, 1.36, 0.24
    # upright strokes run the whole height (short stubs get lost in the game model)
    NA, NG, ND = (0, NH - NT, NW, NH), (0, NH / 2 - NT / 2, NW, NH / 2 + NT / 2), (0, 0, NW, NT)
    NL, NR = (0, 0, NT, NH), (NW - NT, 0, NW, NH)
    NUP, NLOW = (0, NH / 2 - NT / 2, NT, NH), (NW - NT, 0, NW, NH / 2 + NT / 2)
    with kp.readable(NF):
        for n, bars in enumerate(((NA, NR), (NA, ND, NL, NR), (NA, NG, ND, NUP, NLOW))):
            for k, (x0, y0, x1, y1) in enumerate(bars):
                kp.slab("Accent", NF @ Matrix.Translation((-1.41 + n * 1.04, -NH / 2, 0.18 + k * 0.004)), box(x0, y0, x1, y1, 0.03), 0.14, 0.02)
    for y in (-10.0, -5.6):
        latch(p, FR((4.0, y, -0.25), X, Z), 0.55)
    # brackets that carry the box
    for y in (-10.2, -5.4):
        block("Secondary", y - 0.35, y + 0.35, 0.8, 2.2, -2.7, -1.6, 0.25)
    # ---- the belt: rounds side by side from the box mouth, over, into the feed on top
    path = [V(2.95, 0, -0.1), V(3.2, 0, 1.2), V(3.05, 0, 2.4), V(2.3, 0, 3.15), V(1.3, 0, 3.3), V(0.35, 0, 3.05)]

    def at(t):
        k = t * (len(path) - 1)
        i = min(int(k), len(path) - 2)
        return path[i].lerp(path[i + 1], k - i)

    pts = [at(i / 9) for i in range(10)]
    for c in pts:
        lathe("Detail", [(-8.6, 0.3), (-8.45, 0.36), (-6.3, 0.36), (-5.9, 0.25), (-5.4, 0.25)], 14, c.x, c.z)
        lathe("Accent", [(-5.45, 0.25), (-5.0, 0.2), (-4.55, 0.05)], 12, c.x, c.z)
        for y in (-8.0, -6.7):
            lathe("Hardware", [(y - 0.2, 0.43), (y + 0.2, 0.43)], 12, c.x, c.z)
    for y in (-8.0, -6.7):
        pipe(p, "Hardware", [c + V(0, y, 0) for c in pts], 0.17, 6, 1)
    block("Secondary", -9.1, -4.6, -1.1, 0.15, 2.2, 3.55, 0.35)
    block("Primary", -9.4, -4.3, -1.25, 0.0, 3.35, 3.85, 0.15)
    for y in (-8.6, -6.85, -5.1):
        flush(p, FR((-0.6, y, 3.85), Z, Y), 0, 0, 0, 0.18)
    # ---- lifting eyes above and below, a drive motor underneath
    for y in (-11.4, -3.2):
        eye(p, (-0.3, y, 2.5 if y < -5 else 2.45), Z, 0.6, Y)
    eye(p, (-0.3, -11.4, -2.5), (0, 0, -1), 0.6, Y)
    lathe("Primary", [(-10.8, 0.65), (-10.5, 0.85), (-5.2, 0.85), (-4.9, 0.65)], 20, -0.4, -3.0)
    for y in (-9.6, -8.6, -7.6, -6.6):
        hoop(p, "Detail", y - 0.18, y + 0.18, 0.7, 0.98, 0.06, 32, Matrix.Translation((-0.4, 0, -3.0)))
    lathe("Hardware", [(-4.9, 0.5), (-2.4, 0.5)], 14, -0.4, -3.0)
    # ---- the bearing to the mech
    spun(p, "Primary", (-1.7, -7.4, 0), (-3.0, -7.4, 0), [(0, 2.2), (0.65, 2.2), (1, 1.9)], 28)
    lug(p, (-3.7, -7.4, 0), (-2.8, -7.4, 0), 1.7)
    for i in range(8):
        a = TAU * i / 8
        flush(p, FR((-3.0, -7.4 + math.cos(a) * 1.95, math.sin(a) * 1.95), (-1, 0, 0), Z), 0, 0, 0, 0.13)
    # ---- the back: end cap, motor, grips
    B = FR((0, -13.2, 0), (0, -1, 0), Z)
    p.slab("Secondary", B, box(-1.6, -2.0, 1.6, 2.0, 0.6), 0.25, 0.08)
    for x in (-1.3, 1.3):
        row(p, B, (x, -1.3), (x, 1.3), 0.25, 3, 0.16)
    spun(p, "Hardware", (0, -13.4, 0), (0, -13.8, 0), [(0, 1.05), (0.7, 1.05), (1, 0.9)], 24)
    spun(p, "Accent", (0, -13.75, 0), (0, -14.0, 0), [(0, 0.45), (1, 0.35)], 8)
    for z in (-1.55, 1.55):
        pipe(p, "Detail", [(-0.8, -13.4, z), (-0.7, -13.85, z), (0.7, -13.85, z), (0.8, -13.4, z)], 0.15, 8, 2)
    # hoses from the motor into the receiver
    for x, z in ((-1.0, -3.0),):
        braid_ = pipe(p, "Hardware", [(-0.4, -10.8, -3.0), (-0.9, -12.0, -2.9), (-1.0, -12.4, -2.0), (-1.2, -11.6, -1.4)], 0.26, 8, 6)
        fitting(p, braid_[0], braid_[1] - braid_[0], 0.22, "Accent")
        fitting(p, braid_[-1], braid_[-2] - braid_[-1], 0.22, "Accent")
    # barrel rings, a spring round the spindle between the discs, vent teeth on the rotor, more bolts on the box brackets
    for i in range(6):
        a = TAU * i / 6
        x, z = math.cos(a) * 1.5, math.sin(a) * 1.5
        for y in (4.3, 8.6, 10.0):
            hoop(p, "Secondary", y, y + 0.55, 0.36, 0.57, 0.1, 52, Matrix.Translation((x, 0, z)))
    coil(p, "Hardware", (0, 7.4, 0), (0, 11.5, 0), 0.78, 7, 0.12, 6, 16)
    for i in range(24):
        e = E(TAU * i / 24)
        p.slab("Secondary", FR(e * 1.95 + V(0, -0.75, 0), e, Y), box(-0.14, -1.0, 0.14, 1.0, 0.07), 0.42, 0.06)
    for y in (-10.2, -5.4):
        for z in (-2.4, -1.9):
            flush(p, FR((1.5, y - 0.36, z), (0, -1, 0), Z), 0, 0, 0, 0.14)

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
