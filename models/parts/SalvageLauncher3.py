"""Three Pipes: three fat salvaged pipes, each in the paint of its own donor, fed by three open grenades and fired by one hammer.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, donor, ratchet, strap
from parts.SalvageLauncher import MESHES, PAINTS, E, Gun  # noqa: F401

GRADE = "Salvage"
MUZZLE = (0, 13.9, 0)
PLAIN = 9000
D = 3.7  # from the axle to the middle of each pipe


def build():
    g = Gun("SalvageLauncher3", 0.0)
    p = g.p
    pipes = [(a, math.cos(math.radians(a)) * D, math.sin(math.radians(a)) * D, ch) for a, ch in ((90, "Primary"), (210, "Secondary"), (330, "Accent"))]

    # ---- the three pipes
    for a, x, z, ch in pipes:
        g.ring("Hardware", [(-5.6, 2.0), (-5.6, 2.55), (13.9, 2.55), (13.9, 2.2), (3.0, 2.0)], 14, x, z)
        g.lathe("Hardware", [(2.9, 2.05), (3.3, 2.05)], 14, x, z)
        g.hoop(ch, -4.6, 2.7, 2.85, 2.4, 0.18, 14, x, z)
        g.hoop(ch, 4.1, 11.9, 2.85, 2.4, 0.18, 14, x, z)
        g.flange(-6.0, -4.6, 3.15, 2.4, x, z, n=4, turn=math.radians(a) + 0.8)
        g.hoop("Hardware", 12.0, 13.95, 3.22, 2.4, 0.3, 14, x, z)
        g.hoop("Ivory", 13.5, 14.0, 2.62, 2.18, 0.1, 14, x, z)
        g.hoop(ch, 12.35, 13.2, 3.34, 3.0, 0.12, 14, x, z)
        for t in (-70, 0, 70):
            g.bolt((x + E(a + t).x * 2.9, 13.9, z + E(a + t).z * 2.9), (0, 1, 0), 0.3)
        # on the outside of each pipe: a welded-on service plate, its old number, and slots on the flanks
        f = g.face_at(a, -1.0, 2.82, x, z)
        g.plate(f, 2.3, 3.4, 0.32)
        f = g.face_at(a, 6.6, 2.82, x, z)
        for turn in (-58, 58) if a != 90 else ():
            fs = g.face_at(a + turn, 6.6, 2.8, x, z)
            g.slab("Ivory", fs, 1.5, 3.3, 0.36, 0.3)
            g.louvres(fs @ Matrix.Translation((0, 0, 0.32)), 1.0, 3, 0.9)
            for y in (-2.6,):
                g.bolt(g.at(a + turn, y, 2.84, x, z), E(a + turn), 0.34)
        # one hoop behind the strap and one steel band in front of the clamp: no tube runs bare for more than 3 studs
        g.hoop("Hardware", -2.0, -1.45, 3.0, 2.7, 0.12, 14, x, z)
        g.hoop("Ivory", 6.45, 7.05, 3.02, 2.7, 0.12, 14, x, z)
    # donor patches on the rear of the top pipe's flanks and on the upper faces of the lower ones
    for at, x, z, ch, y in ((163, 0, D, "Accent", -1.5), (17, 0, D, "Secondary", -1.5), (84, pipes[2][1], pipes[2][2], "Secondary", -1.3), (96, pipes[1][1], pipes[1][2], "Accent", -1.3),
                            (84, pipes[2][1], pipes[2][2], "Primary", 6.5), (96, pipes[1][1], pipes[1][2], "Primary", 6.5)):
        f = g.face_at(at, y, 2.84, x, z)
        g.slab(ch, f, 1.9, 2.5, 0.3, 0.4)
        for u, v in ((-0.55, -0.85), (0.55, 0.85)):
            g.bolt(f @ V(u, v, 0.28), E(at), 0.3)
        for u in (-0.3, 0.3):
            g.slab("Hardware", f @ Matrix.Translation((u, 0, 0.22)), 0.26, 1.0, 0.18, 0.08, 0.04)
    # vents under the 17
    for at in (-5, 185):
        f = g.face_at(at, 6.6, 2.8, 0, D)
        g.slab("Ivory", f, 1.5, 3.0, 0.4, 0.3)
        g.louvres(f @ Matrix.Translation((0, 0, 0.36)), 1.0, 3, 0.8)
    # the old numbers: on the two side faces of the top pipe and under the two lower ones
    for a, x, z, ch, turn, text in ((90, 0, D, "Primary", -55, "17"), (90, 0, D, "Primary", 55, "17"), (210, pipes[1][1], pipes[1][2], "Secondary", -8, "52"), (330, pipes[2][1], pipes[2][2], "Accent", 8, "86")):
        n, way = E(a + turn), V(0, 1 if E(a + turn).x >= 0 else -1, 0)
        f = face(g.at(a + turn, 7.4 if a == 90 else 6.8, 2.75, x, z), way, n.cross(way), n)
        g.slab(ch, f, 3.3, 2.3, 0.35, 0.35)
        g.stencil(f, text, 1.8, "Hardware" if ch == "Secondary" else "Secondary", 0.35)

    # ---- the axle they turn on, with a three-way clamp near the mouth and one in the middle
    g.lathe("Hardware", [(-12.0, 1.5), (13.2, 1.5)], 10)
    g.lathe("Ivory", [(13.2, 1.55), (13.55, 1.55), (13.75, 1.0)], 10)
    g.bolt((0, 13.75, 0), (0, 1, 0), 0.6)
    for y0, y1, ch in ((3.0, 3.9, "Ivory"), (9.6, 10.4, "Ivory")):
        tri = [(math.cos(math.radians(t)) * 4.1, math.sin(math.radians(t)) * 4.1) for t in (75, 105, 195, 225, 315, 345)]
        p.loft(ch, FLAT, [[(x, y, z) for x, z in tri] for y in (y0, y1)])
        for a, x, z, _ in pipes:
            g.hoop("Hardware", y0 - 0.1, y1 + 0.1, 3.12, 2.7, 0.12, 14, x, z)
    # one ratchet strap round all three
    loop = []
    for a, x, z, _ in pipes:
        loop += [g.at(a + t, 1.7, 3.0, x, z) for t in (-60, -30, 0, 30, 60)]
    strap(p, loop, (0, 1, 0), 0.9, 0.24)
    ratchet(p, (0, 1.7, -4.9), (1, 0, 0), (0, 0, -1), 0.9)

    # ---- the feed: three fat grenades in the open, each going into its pipe
    for a, x, z, ch in pipes:
        # a fat round-nosed grenade, whole and clear of its pipe
        for part, prof in (
            ("Ivory", [(-10.75, 1.95), (-10.05, 1.95)]),
            (ch, [(-10.1, 1.75), (-8.3, 1.75)]),
            ("Hardware", [(-8.35, 1.9), (-7.95, 1.9)]),
            ("Secondary" if ch != "Secondary" else "Primary", [(-8.0, 1.7), (-7.15, 1.45), (-6.5, 0.9), (-6.15, 0.3)]),
        ):
            g.lathe(part, prof, 10, x, z)
    for a in (30, 150, 270):  # the cradle rails between them
        e = E(a)
        spun(p, "Ivory", e * 4.1 + V(0, -11.2, 0), e * 4.1 + V(0, -5.2, 0), [(0, 0.45), (1, 0.45)], 8)
        way = V(-e.z, 0, e.x)
        yoke = face(e * 3.55 + V(0, -5.3, 0), way, e.cross(way), e)
        g.slab("Ivory", yoke, 2.8, 1.1, 1.15, 0.25)
        for u in (-0.85, 0.85):
            g.bolt(yoke @ V(u, 0, 1.13), e, 0.3)
        for y in (-9.6, -7.3):
            spun(p, "Hardware", e * 4.1 + V(0, y, 0), e * 4.1 + V(0, y + 0.7, 0), [(0, 0.65), (1, 0.65)], 8)
    g.lathe("Hardware", [(-6.0, 2.3), (-5.0, 2.3)], 12)

    # ---- the breech: a white wheel with an orange rim behind the grenades, a sea green hub and a knob
    g.lathe("Secondary", [(-12.0, 5.0), (-11.6, 5.45), (-11.0, 5.45), (-10.7, 5.1)], 16)
    g.hoop("Primary", -11.75, -10.95, 5.65, 5.2, 0.14, 16)
    for i in range(8):
        a = 45 * i + 22
        g.bolt(g.at(a, -12.0, 4.6), (0, -1, 0), 0.36)
    for a in (0, 90, 180, 270):
        f = face(g.at(a, -12.0, 3.4), E(a), (0, 0, 1) if a in (0, 180) else (1, 0, 0), (0, -1, 0))
        g.slab("Hardware", f, 1.7, 0.7, 0.2, 0.2)
    g.lathe("Accent", [(-13.2, 2.1), (-12.8, 2.6), (-11.9, 2.6)], 14)
    g.flange(-12.7, -12.1, 3.0, 2.2, n=6)
    g.lathe("Hardware", [(-13.97, 0.9), (-13.75, 1.5), (-13.1, 1.5)], 12)
    g.ring("Ivory", [(-14.0, 0.4), (-14.0, 0.95), (-13.85, 0.95), (-13.85, 0.4)], 12)

    # ---- the one hammer: a fat dark arm on a bolted pivot, its steel face over the top pipe's grenade
    for s in (1, -1):
        p.slab("Primary", face((s * 0.9, -12.6, 4.9), (0, 1, 0), (0, 0, 1), (s, 0, 0)), [(-1.2, -0.9), (1.0, -0.9), (1.2, 0.4), (0.4, 1.0), (-1.0, 0.8)], 0.35, 0.1)
        g.bolt((s * 1.3, -12.6, 4.9), (s, 0, 0), 0.55)
    p.bent("Hardware", [V(0, -12.6, 4.6), V(0, -13.2, 6.1), V(0, -11.9, 6.4), V(0, -10.9, 6.3)], [1.3, 1.2, 1.3, 1.5], 0.95, (1, 0, 0), 0.2)
    g.lathe("Ivory", [(-11.1, 0.75), (-10.85, 1.0), (-9.9, 1.0), (-9.7, 0.7)], 10, 0, 6.0)
    g.lathe("Primary", [(-10.6, 1.06), (-10.2, 1.06)], 10, 0, 6.0)

    # ---- the bearings, each on a steel plate on the pipes, braced back to the wheel
    g.bearing(5.25, w=5.8, h=4.6)
    for s in (1, -1):
        p.slab("Hardware", frame((s * 4.5, -0.2, -1.2), (1, 0, 0), (0, 1, 0)), box(-0.9, -1.8, 0.9, 1.8, 0.3), 2.4, 0.15)
        path = ((5.45, -2.5, -0.6), (6.55, -4.1, -0.5), (6.55, -6.5, -0.5), (4.85, -11.2, -0.4))
        for k, ch in ((0.35, "Ivory"), (-0.35, "Accent")):
            p.bent(ch, [V(s * x, y, z + k) for x, y, z in path], [0.62] * 4, 0.34, (0, 0, 1))
        for x, y, z in (path[0], path[-1]):
            g.bolt((s * (x + 0.15), y, z + 0.6), (s, 0, 0), 0.34)
            g.bolt((s * (x + 0.15), y, z - 0.6), (s, 0, 0), 0.34)
        for x, y in ((6.55, -3.9), (6.55, -6.7), (5.7, -8.85)):  # clamps round the two struts
            spun(p, "Hardware", (s * x, y - 0.3, -0.45), (s * x, y + 0.3, -0.45), [(0, 0.8), (1, 0.8)], 8)
    # two gas hoses under the belly, from the wheel to the middle clamp
    for s in (1, -1):
        g.hose([(s * 1.3, -10.8, -4.4), (s * 1.0, -8.0, -5.0), (s * 0.9, -5.0, -3.6), (s * 0.8, -1.5, -2.6), (s * 0.9, 3.2, -2.9)], 0.42, 2.6)
    return g.b
