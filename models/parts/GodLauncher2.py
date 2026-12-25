"""White Gates: one wide barrel inside a gate of three pointed white arches, with a round magazine of fat grenades on each side.

References from the sheet: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.GodLauncher import Gun, slim

GRADE = "God"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#1d55b8",
    "Accent": "#cf8c14",
    "Gold": "#f2b52a",
    "Hardware": "#171b24",
    "Detail": "#b9bec8",
    "Glow": "#3fbcff",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#3fbcff"
PLAIN = 10500
V = Vector

# The right half of an arch over the barrel as (x, z), from the pillar at the side up to the point.
ARCH = [(6.25, 0.0), (6.2, 1.9), (5.3, 3.75), (3.55, 4.95), (1.6, 5.55), (0.0, 6.6)]
MAG = -9.2  # the middle of the magazines


def mouth(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Primary", 11.6, 13.4, 4.4, 2.95, c=0.45, turn=11.25, sides=14)
    g.ring(k, "Gold", 13.2, 13.9, 4.6, 3.0, c=0.22, turn=11.25, sides=14)
    g.ring(k, "Gold", 11.3, 11.85, 4.58, 3.2, c=0.15, turn=11.25, sides=14)
    g.ring(k, "Hardware", 3.0, 13.5, 3.05, 2.75, c=0.05, turn=11.25, sides=14)
    g.lathe(k, "Hardware", [(2.6, 2.9), (3.4, 2.9)], 16, 11.25)
    g.ring(m, "Glow", 5.6, 6.1, 2.8, 2.3, c=0.05, turn=11.25, sides=14)
    g.lathe(k, "Glow", [(3.35, 1.15), (3.65, 0.8)], 12)
    for i in range(8):
        a = 45 * i + 22.5
        f = g.face(a, 4.3, 12.45)
        m.slab("Secondary", f, box(-0.75, -0.62, 0.75, 0.62, 0.25), 0.24, 0.07)
        m.band("Gold", f, box(-0.75, -0.62, 0.75, 0.62, 0.25), 0.0, 0.18, 0.16, 0.18)
        g.bolt(f @ V((0, 0, 0.2)), g.out(a), 0.2, "Glow", m)
    for i in range(16):
        g.bolt(g.at(22.5 * i + 11.25, 3.75, 13.9), (0, 1, 0), 0.19)


def barrel(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Hardware", 2.9, 11.5, 3.3, 3.0, c=0.05, turn=11.25, sides=12)
    g.lathe(k, "Hardware", [(-11.8, 3.3), (2.9, 3.3)], 12, 11.25)
    # A core of light along the barrel, half covered by long white plates.
    g.ring(m, "Glow", 2.9, 11.3, 3.5, 3.2, sides=8, c=0.05, turn=11.25)
    for i in range(8):
        a = 45 * i + 22.5
        g.shell(m, "Primary", a, 33, 2.8, 11.3, 3.4, 3.95, 0.2, 3)
        for y in (3.3, 5.55, 8.75):
            g.shell(m, "Gold", a, 35, y - 0.2, y + 0.2, 3.4, 4.12, 0.1, 3)
            for d in (-11, 11):
                g.bolt(g.at(a + d, 4.1, y), g.out(a + d), 0.14)
        for y in (6.6, 7.3, 9.8, 10.5):
            o.slab("Hardware", g.face(a, 3.88, y), box(-0.6, -0.16, 0.6, 0.16, 0.06), 0.18, 0.05)
    # The middle: white hoops that carry the bearings, black machinery and ribs between them.
    for y0, y1 in ((-3.4, -2.1), (1.7, 2.9)):
        g.ring(k, "Primary", y0, y1, 4.1, 3.1, sides=14, c=0.3, turn=11.25)
        g.ring(o, "Gold", y0 + 0.45, y0 + 0.75, 4.25, 3.8, c=0.07, turn=11.25)
        for i in range(12):
            g.bolt(g.at(30 * i + 15, 3.95, y1 - 0.15), (0, 1, 0), 0.17)
    for a in (45, 90, 135, 225, 270, 315):
        f = g.face(a, 3.2, -0.2)
        m.slab("Primary" if a % 90 else "Secondary", f, box(-0.9, -1.75, 0.9, 1.75, 0.35), 0.55, 0.14)
        m.band("Gold", f, box(-0.9, -1.75, 0.9, 1.75, 0.35), 0.0, 0.24, 0.45, 0.2)
        for v in (-0.85, 0.0, 0.85):
            o.slab("Hardware", f @ Matrix.Translation((0, v, 0.45)), box(-0.5, -0.2, 0.5, 0.2, 0.06), 0.25, 0.05)
    # The breech between and behind the magazines.
    g.ring(k, "Primary", -5.2, -4.4, 3.85, 3.1, c=0.22, turn=11.25, sides=12)
    for a in (90, 270):
        for y0, y1 in ((-12.0, -9.0), (-8.5, -5.6)):
            f = g.face(a, 3.1, (y0 + y1) / 2)
            shape = box(-1.6, -(y1 - y0) / 2, 1.6, (y1 - y0) / 2, 0.5)
            m.slab("Primary", f, shape, 0.6, 0.16)
            m.band("Gold", f, shape, 0.0, 0.3, 0.5, 0.2)
            m.slab("Secondary", f @ Matrix.Translation((0, 0, 0.55)), box(-0.7, -0.8, 0.7, 0.8, 0.3), 0.2, 0.07)
            g.bolt(f @ V((0, 0, 0.75)), g.out(a), 0.34, "Glow", m)
            for u in (-1.05, 1.05):
                for v in (-0.8, 0.8):
                    g.bolt(f @ V((u, v, 0.6)), g.out(a), 0.2)
    g.ring(k, "Gold", -12.4, -11.7, 3.9, 2.0, c=0.2, turn=11.25, sides=12)
    g.ring(m, "Glow", -12.75, -12.35, 3.0, 1.9, c=0.06, turn=11.25)
    g.ring(k, "Primary", -13.35, -12.6, 3.45, 1.6, c=0.3, turn=11.25, sides=12)
    g.lathe(k, "Hardware", [(-13.6, 1.45), (-13.3, 1.8), (-12.2, 1.8)], 10)
    g.lathe(m, "Glow", [(-13.8, 0.75), (-13.55, 1.0)], 12)
    g.lathe(k, "Gold", [(-14.0, 0.25), (-13.75, 0.45)], 6)
    for i in range(8):
        a = 45 * i
        g.blade(m, "Gold", [g.at(a, 2.9, -13.0), g.at(a, 4.3, -12.4), g.at(a, 5.1, -11.6)], [(0.42, 0.26), (0.3, 0.2), (0.05, 0.1)], (-g.out(a).z, 0, g.out(a).x))
        g.bolt(g.at(a + 22.5, 2.7, -13.35), (0, -1, 0), 0.22)


# ---------------------------------------------------------------- the three gates


def arch_path(scale, q):
    """One whole arch, over the barrel (q = 1) or under it (q = -1), from the right pillar to the left one."""
    right = [(x * (0.4 + 0.6 * scale), z * scale) for x, z in ARCH]
    return [(x, q * z) for x, z in right] + [(-x, q * z) for x, z in right[::-1][1:]]


def sweep(q, ch, path, y0, y1, inner, outer, c=0.14, plain=False):
    """A beam that follows a path in x and z. `inner` and `outer` are how far it reaches toward the barrel and away from it."""
    rings = []
    for i, p in enumerate(path):
        a, b = V((path[max(i - 1, 0)][0], 0, path[max(i - 1, 0)][1])), V((path[min(i + 1, len(path) - 1)][0], 0, path[min(i + 1, len(path) - 1)][1]))
        d = (b - a).normalized()
        n = V((-d.z, 0, d.x))
        at = V((p[0], 0, p[1]))
        if n.dot(at) < 0:
            n = -n
        lo, hi = at - n * inner, at + n * outer
        cut = ((lo, y0 + c), (lo, y1 - c), (lo + n * c, y1), (hi - n * c, y1), (hi, y1 - c), (hi, y0 + c), (hi - n * c, y0), (lo + n * c, y0))
        rings.append([tuple(v + V((0, y, 0))) for v, y in (((lo, y0), (lo, y1), (hi, y1), (hi, y0)) if plain is True else cut[:2] + cut[3:5] + cut[6:] if plain == "six" else cut)])
    q.loft(ch, FLAT, rings)


def gate(g, y, scale):
    k, m, o = g.k, g.m, g.o
    top = ARCH[-1][1] * scale
    for q in (1, -1):
        path = arch_path(scale, q)
        sweep(k, "Primary", path, y - 0.65, y + 0.65, 0.36, 0.45, 0.2, "six")
        sweep(k, "Gold", path, y - 0.4, y + 0.4, 0.6, -0.3, 0.0, True)
        sweep(k, "Glow", path, y - 0.14, y + 0.14, -0.3, 0.55, 0.0, True)
        for side in (1, -1):
            x = 0.4 + 0.6 * scale
            # a jade stone on each shoulder, and a gold thorn beyond it
            px, pz = side * ARCH[2][0] * x, q * ARCH[2][1] * scale
            way = V((side * 0.74, 0, q * 0.67))
            at = V((px, y, pz))
            spun(m, "Gold", at - way * 0.3, at + way * 0.62, [(0, 0.66), (0.7, 0.66), (1, 0.5)], 8)
            spun(m, "Secondary", at + way * 0.55, at + way * 0.85, [(0, 0.42), (1, 0.2)], 8)
            for way_y in (1, -1):
                spun(m, "Gold", V((px, y + way_y * 0.5, pz)), V((px, y + way_y * 0.95, pz)), [(0, 0.55), (0.6, 0.5), (1, 0.34)], 8)
                spun(m, "Glow", V((px, y + way_y * 0.9, pz)), V((px, y + way_y * 1.12, pz)), [(0, 0.3), (1, 0.15)], 8)
            for t in (1, 3):
                bx, bz = ARCH[t]
                for way_y in (1, -1):
                    g.bolt((side * bx * x, y + way_y * 0.65, q * bz * scale), (0, way_y, 0), 0.19)
        # the point of the arch
        g.blade(k, "Gold", [(0, y, q * (top - 0.3)), (0, y, q * (top + 0.45)), (0, y, q * min(top + 1.5, 6.85))], [(0.8, 0.55), (0.45, 0.4), (0.06, 0.12)], (1, 0, 0))
        spun(m, "Hardware", (0, y, q * 3.3), (0, y, q * (top - 0.35)), [(0, 0.55), (1, 0.45)], 8)
        for t in (0.25, 0.72):
            z = 3.3 + (top - 3.3 - 0.35) * t
            g.collar(m, "Gold", (0, y, q * z), (0, 0, 1), 0.72, 0.42)
        g.collar(m, "Primary", (0, y, q * 3.55), (0, 0, 1), 0.95, 0.6)
    for side in (1, -1):
        x = side * ARCH[0][0] * (0.4 + 0.6 * scale)
        # the pillar's clasp, where the two arches meet, on a strut from the barrel
        k.slab("Gold", frame((x - 0.55, y - 0.85, -0.75), X, Y), box(0, 0, 1.1, 1.7, 0.3), 1.5, 0.3)
        spun(m, "Hardware", (side * 3.3, y, 0), (x - side * 0.5, y, 0), [(0, 0.7), (1, 0.6)], 8)
        g.collar(m, "Detail", (side * 4.0, y, 0), (1, 0, 0), 0.85, 0.35)
        spun(m, "Glow", (x + side * 0.45, y, 0), (x + side * 0.72, y, 0), [(0, 0.5), (1, 0.3)], 8)


def gates(g):
    for y, scale in ((3.95, 1.0), (7.05, 0.91), (10.05, 0.82)):
        gate(g, y, scale)


# ---------------------------------------------------------------- the magazines


def grenade(g, a, b):
    """A fat grenade from its base at a to its tip at b, in few faces, so that twelve of them stay whole far away."""
    d = b - a
    part = lambda ch, t0, t1, prof: spun(g.k, ch, a + d * t0, a + d * t1, prof, 7)
    part("Accent", 0.0, 0.5, [(0, 1.36), (0.2, 1.2), (1, 1.2)])
    part("Primary", 0.49, 0.6, [(0, 1.34), (1, 1.34)])
    part("Secondary", 0.59, 0.91, [(0, 1.2), (0.45, 1.08), (1, 0.45)])
    part("Gold", 0.9, 1.0, [(0, 0.5), (1, 0.08)])


def magazine(g, s):
    k, m, o = g.k, g.m, g.o

    def at(x, a, r):
        a = math.radians(a)
        return V((s * x, MAG + math.cos(a) * r, math.sin(a) * r))

    def disc(q, ch, x0, x1, r, ri=0.0, sides=20, c=0.14):
        prof = [(x0, ri), (x0, r - c), (x0 + c, r), (x1 - c, r), (x1, r - c), (x1, ri)]
        rings = [[tuple(at(x, 360 * i / sides, rr)) for i in range(sides)] for x, rr in prof]
        q.loft(ch, FLAT, [*rings, rings[0]] if ri else rings, caps=not ri)

    disc(k, "Hardware", 2.6, 3.4, 3.9, sides=14)
    disc(k, "Primary", 3.3, 4.05, 4.55, sides=14, c=0.25)
    disc(m, "Gold", 3.5, 3.9, 4.75, 4.2, sides=16, c=0.08)
    disc(m, "Glow", 3.95, 4.2, 4.3, 4.0, c=0.05)
    disc(k, "Hardware", 3.9, 5.9, 1.45, sides=12)
    disc(k, "Gold", 5.8, 6.35, 1.75, sides=12)
    disc(k, "Primary", 6.25, 6.7, 1.15, sides=12)
    disc(k, "Glow", 6.6, 6.85, 0.7, sides=10, c=0.05)
    disc(k, "Gold", 6.78, 7.0, 0.3, sides=6, c=0.05)
    for i in range(6):
        a = 60 * i
        grenade(g, at(3.7, a, 3.0), at(6.98, a, 3.0))
        b = a + 30
        # a white claw between two grenades, with a gold tip
        g.blade(m, "Primary", [at(3.9, b, 4.15), at(5.0, b, 4.3), at(5.8, b, 3.7)], [(0.5, 0.3), (0.34, 0.24), (0.14, 0.16)], at(0, b + 90, 1) - at(0, 0, 0))
        g.bolt(at(5.0, b, 4.55), at(0, b, 1) - at(0, 0, 0), 0.24, "Gold", m)
        g.bolt(at(4.05, b, 1.9), (s, 0, 0), 0.24)
        g.rod(m, "Detail", at(5.6, a, 1.3), at(5.6, a, 2.0), 0.3)
    for i in range(12):
        a = 30 * i + 15
        g.bolt(at(4.05, a, 4.4), (s, 0, 0), 0.17)
        g.bolt(at(2.6, a, 3.3), (-s, 0, 0), 0.22)
    for i in range(6):
        a = 60 * i + 15
        o.slab("Primary", face(at(2.62, a, 2.4), tuple(at(0, a + 90, 1) - at(0, 0, 0)), tuple(at(0, a, 1) - at(0, 0, 0)), (-s, 0, 0)), box(-0.45, -1.0, 0.45, 1.0, 0.15), 0.25, 0.07)


def build():
    g = Gun("GodLauncher2", PAINTS, MESHES)
    mouth(g)
    barrel(g)
    slim(g, 0.9)  # air between the barrel and its gates
    gates(g)
    for s in (-1, 1):
        magazine(g, s)
    g.bearings(3.0)
    return g.b
