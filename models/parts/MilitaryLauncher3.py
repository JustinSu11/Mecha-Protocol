"""Field Clip: a field gun for grenades, its barrel on a cradle between two recoil cylinders and a clip of three fat grenades above.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryLauncher2 import C8, E, MESHES, PAINTS, Gear

GRADE = "Military"
MUZZLE = (0, 13.9, -1.0)
PLAIN = 9000

Z0 = -1.0  # the bore


def build():
    b = Remake("MilitaryLauncher3", (14, 28, 14), PAINTS, MESHES)
    b.main.bevel = 0
    p = b.node("keep", soft=0)
    g = Gear(p, Z0)
    T = Matrix.Translation((0, 0, Z0))

    # ---- the barrel: dark, open at the mouth, with a plug deep inside
    tube(p, "Hardware", [(-6.0, 2.3), (-6.0, 2.9), (9.6, 2.9), (9.6, 2.3)], 14, T)
    g.lathe("Hardware", [(1.0, 2.4), (1.4, 2.4)], 14)
    # recoil rings the barrel slides on
    for y in (-3.0, -1.6, -0.2, 1.2, 2.6):
        g.ring("Detail" if y == -0.2 else "Hardware", y, y + 0.7, 2.8, 3.3, 0.12, 12)

    # ---- the olive jacket in front of the bearings
    g.band("Primary", 3.6, 8.2, 3.5, 2.8, 0.35)
    g.band("Accent", 8.2, 8.6, 3.3, 2.8, 0.08)
    for a in (0, 90, 180):
        f = g.face_at(a, 3.5 * C8, 5.9)
        p.slab("Secondary", f, box(-0.95, -1.8, 0.95, 1.8, 0.35), 0.26, 0.08)
        g.bolts(f, [(-0.55, -1.4), (0.55, 1.4), (0.55, -1.4), (-0.55, 1.4)], 0.26, 0.25)
        if a == 90:
            g.latch(f @ Matrix.Translation((0, 0, 0.2)), 0.8)
        else:
            g.number(f @ Matrix.Rotation(math.pi / 2 if a == 0 else -math.pi / 2, 4, "Z"), 0.26, 0.92)
    for a in (45, 135):
        g.slots(g.face_at(a, 3.5 * C8, 5.9), 4, 1.3, 0.85, h=0.4)

    # ---- the muzzle brake: three heavy faceted rings with dark gaps, and a bone ring on the mouth
    g.band("Secondary", 9.2, 10.4, 4.0, 2.75, 0.3)
    g.band("Secondary", 10.9, 12.1, 4.0, 2.75, 0.3)
    g.band("Primary", 12.6, 13.9, 4.1, 2.85, 0.3)
    g.ring8("Hardware", [(9.3, 2.93), (13.84, 2.93)], 2.45)
    g.ring("Accent", 13.78, 13.99, 2.9, 3.35, 0.06, 16)
    for y in (10.35, 12.05):
        g.ring("Hardware", y, y + 0.62, 2.75, 3.15, 0.08, 12)
    for i in range(8):
        g.bolt(E(45 * i) * 3.6 + V(0, 13.9, Z0), (0, 1, 0), 0.26)
    for a in (0, 90, 180, 270):
        # a tie bar across the brake
        f = g.face_at(a, 3.95 * C8, 11.1)
        p.slab("Primary", f, box(-0.5, -1.9, 0.5, 1.6, 0.2), 0.34, 0.1)
        g.bolts(f, [(0, -1.45), (0, 1.15)], 0.34, 0.26)

    # ---- the trunnion that carries the bearings
    g.band("Primary", -2.6, 2.6, 3.85, 3.0, 0.4)
    for a in (45, 135):
        f = g.face_at(a, 3.85 * C8, 0.0)
        p.slab("Secondary", f, box(-0.95, -1.7, 0.95, 1.7, 0.35), 0.24, 0.08)
        g.bolts(f, [(-0.5, -1.25), (0.5, 1.25)], 0.24, 0.26)
        g.eye(E(a) * 3.8 + V(0, 0.0, Z0), E(a), 0.8)
    for a in (90, 270):
        f = g.face_at(a, 3.85 * C8, 0.0)
        p.slab("Secondary", f, box(-1.1, -2.0, 1.1, 2.0, 0.4), 0.26, 0.08)
        g.slots(f @ Matrix.Translation((0, 0, 0.22)), 4, 1.5, 0.8, h=0.34)
        g.bolts(f, [(sx * 0.75, sy * 1.65) for sx in (-1, 1) for sy in (-1, 1)], 0.26, 0.24)
    g.bearings()

    # ---- the breech: a long faceted box with side hatches, open at the back
    def cross(y, w, lo, hi, c=1.3):
        return [(x, y, Z0 + z) for x, z in ((-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c))]

    p.loft("Primary", FLAT, [cross(-12.6, 3.1, -3.2, 2.9), cross(-12.0, 3.6, -3.6, 3.3), cross(-5.4, 3.6, -3.6, 3.3), cross(-4.8, 3.2, -3.2, 3.0)])
    g.ring8("Secondary", [(-14.0, 3.2), (-13.75, 3.6), (-13.0, 3.6), (-12.5, 3.3)], 2.3)
    g.ring("Accent", -13.98, -13.75, 2.35, 2.8, 0.06, 14)
    g.ring("Hardware", -13.6, -12.4, 2.0, 2.35, 0.08, 14)
    g.lathe("Hardware", [(-12.7, 2.1), (-12.4, 2.1)], 14)
    for i in range(4):
        g.bolt(E(45 + 90 * i) * 3.0 + V(0, -14.0, Z0), (0, -1, 0), 0.28)
    for s in (-1, 1):
        f = FR((s * 3.55, -8.7, -1.15), (s, 0, 0), Z)  # u runs along y, v is up
        p.slab("Secondary", f, box(-3.0, -1.7, 3.0, 1.7, 0.5), 0.36, 0.12)
        g.latch(f @ Matrix.Translation((s * -1.9, 0.0, 0.3)), 0.8)
        g.number(f @ Matrix.Translation((s * 0.1, 0.0, 0)), 0.36, 1.05)
        g.slots(f @ Matrix.Translation((s * 2.1, 0, 0.34)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3, 1.9, 0.55, h=0.28)
        g.bolts(f, [(x, y) for x in (-2.55, 0.0, 2.55) for y in (-1.3, 1.3)], 0.36, 0.25)
    for y in (-11.5, -5.9):
        # steel bands around the breech
        p.loft("Detail" if y < -8 else "Secondary", FLAT, [cross(y - 0.35, 3.75, -3.75, 3.45), cross(y + 0.35, 3.75, -3.75, 3.45)])

    f = FR((0, -8.7, -4.5), (0, 0, -1), Y)
    p.slab("Secondary", f, box(-1.75, -2.05, 1.75, 2.05, 0.45), 0.42, 0.14)
    g.slots(f @ Matrix.Translation((0, 0, 0.38)), 4, 2.0, 0.8, h=0.36)
    g.bolts(f, [(sx * 1.35, sy * 1.6) for sx in (-1, 1) for sy in (-1, 1)], 0.42, 0.25)

    # ---- the cradle under the barrel
    p.loft("Secondary", FLAT, [cross(y, w, lo, -2.4, 0.6) for y, w, lo in ((-5.0, 1.9, -4.5), (-4.0, 1.9, -4.6), (7.0, 1.6, -4.2), (7.8, 1.3, -3.6))])
    for y in (-2.4, 1.4, 5.2):
        f = FR((0, y, -5.45), (0, 0, -1), Y)
        p.slab("Primary", FR((0, y, -5.35), (0, 0, -1), Y), box(-1.25, -1.45, 1.25, 1.45, 0.35), 0.4, 0.12)
        g.slots(FR((0, y, -5.7), (0, 0, -1), Y), 3, 1.4, 0.7, h=0.34)
        g.bolts(f, [(sx * 0.95, sy * 1.15) for sx in (-1, 1) for sy in (-1, 1)], 0.28, 0.23)

    # ---- the two recoil cylinders, their booted rods and the yoke on the muzzle brake
    for s in (-1, 1):
        x, z = s * 3.0, -4.05
        g.lathe("Secondary", [(-4.6, 0.7), (-4.3, 1.05), (3.2, 1.05), (3.5, 0.75)], 12, x, z)
        for y in (-3.6, -0.7, 2.3):
            g.lathe("Primary", [(y - 0.45, 1.0), (y - 0.3, 1.25), (y + 0.3, 1.25), (y + 0.45, 1.0)], 12, x, z)
        boot = [(3.45, 0.7)] + [(3.7 + 0.7 * i + dy, r) for i in range(5) for dy, r in ((0.0, 0.95), (0.35, 0.65))] + [(7.3, 0.7)]
        g.lathe("Hardware", boot, 8, x, z)
        g.lathe("Accent", [(7.2, 0.82), (7.55, 0.82)], 10, x, z)
        g.lathe("Detail", [(7.5, 0.52), (9.2, 0.52)], 8, x, z)
        p.slab("Primary", FR((x, 9.45, -4.75), Z, Y), box(-0.62, -0.7, 0.62, 0.7, 0.25), 1.85, 0.18)
        spun(p, "Hardware", (s * 3.5, 9.45, z), (s * 3.82, 9.45, z), [(0, 0.55), (1, 0.55)], 10)
        g.bolt((s * 3.82, 9.45, z), (s, 0, 0), 0.34)

    # ---- the clip: three fat grenades dropped in from above, between two end frames
    for x, z in ((-1.3, 3.6), (1.3, 3.6), (0.0, 5.65)):
        g.grenade((x, -12.0, z), (x, -5.0, z), 1.2)
    for y in (-10.9, -7.3):
        f = FR((0, y - 0.35, 2.2), Y, Z)  # v is up
        pts = [(-2.75, 0.0), (-1.75, 0.0), (-1.75, 1.0), (1.75, 1.0), (1.75, 0.0), (2.75, 0.0), (2.75, 1.6), (1.1, 4.45), (-1.1, 4.45), (-2.75, 1.6)]
        # two claws and a bar over the top, so the grenades stay open between them
        for s in (-1, 1):
            p.slab("Primary", f, [(s * u, v) for u, v in ((2.35, 0.0), (2.95, 0.0), (2.95, 1.9), (2.35, 1.9))][::s], 0.7, 0.14)
            p.slab("Primary", f, [(s * u, v) for u, v in ((2.95, 1.9), (1.45, 4.55), (0.8, 4.55), (2.35, 1.85))][::s], 0.7, 0.12)
        p.slab("Primary", f, box(-1.45, 4.4, 1.45, 4.8, 0.12), 0.7, 0.1)
        for u, v in ((-2.65, 0.9), (2.65, 0.9), (-0.9, 4.6), (0.9, 4.6)):
            g.bolt((u, y + 0.36, 2.2 + v), (0, 1, 0), 0.24)
    for x in (-2.55, 2.55):
        p.slab("Secondary", FR((x, -9.1, 2.0), Z, Y), box(-0.45, -2.6, 0.45, 2.6, 0.2), 0.7, 0.14)
    p.slab("Hardware", FR((0, -12.45, 2.0), Z, Y), box(-2.2, -0.45, 2.2, 0.45, 0.2), 1.9, 0.14)
    return b
