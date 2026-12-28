"""Feather Ring: a jade barrel whose white and gold feathers of armor open behind the mouth, with six grenades that float in a ring.

References from the sheet: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.GodLauncher import Gun

GRADE = "God"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#0f8266",
    "Accent": "#cf8c14",
    "Gold": "#f2b52a",
    "Hardware": "#171b24",
    "Detail": "#b9bec8",
    "Glow": "#35f0b0",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#35f0b0"
PLAIN = 10500
V = Vector
RING = 5.15  # how far from the bore the grenades float


def mouth(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Secondary", 11.5, 13.35, 4.3, 2.85, sides=14, c=0.45, turn=11.25)
    g.ring(k, "Gold", 13.15, 13.9, 4.5, 2.9, sides=14, c=0.22, turn=11.25)
    g.ring(k, "Primary", 11.15, 11.75, 4.48, 3.0, sides=14, c=0.16, turn=11.25)
    g.ring(k, "Hardware", 3.0, 13.45, 2.95, 2.65, sides=14, c=0.05, turn=11.25)
    g.lathe(k, "Hardware", [(2.6, 2.8), (3.4, 2.8)], 14, 11.25)
    g.ring(m, "Glow", 5.6, 6.1, 2.7, 2.2, c=0.05, turn=11.25)
    g.lathe(k, "Glow", [(3.35, 1.1), (3.65, 0.75)], 10)
    # small white feathers lie back over the mouth ring
    for i in range(8):
        a = 45 * i + 22.5
        e = g.out(a)
        side = (-e.z, 0, e.x)
        g.blade(m, "Primary", [g.at(a, 4.2, 13.1), g.at(a, 4.42, 12.4), g.at(a, 4.4, 11.6)], [(0.45, 0.2), (0.72, 0.24), (0.06, 0.12)], side)
        g.blade(m, "Gold", [g.at(a, 4.5, 13.0), g.at(a, 4.68, 12.4), g.at(a, 4.6, 11.9)], [(0.12, 0.12), (0.2, 0.14), (0.04, 0.08)], side)
        g.bolt(g.at(a + 22.5, 4.25, 12.45), g.out(a + 22.5), 0.24, "Glow", m)
    for i in range(14):
        g.bolt(g.at(360 / 14 * i + 11.25, 3.7, 13.9), (0, 1, 0), 0.2)


def barrel(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Hardware", 2.9, 11.3, 3.1, 2.8, sides=12, c=0.05, turn=11.25)
    g.lathe(k, "Hardware", [(-12.9, 2.35), (2.9, 2.35)], 12, 11.25)
    # The front: a core of light under eight long jade plates.
    g.ring(k, "Glow", 2.9, 11.2, 3.3, 3.0, sides=8, c=0.05, turn=22.5)
    for i in range(8):
        a = 45 * i + 22.5
        g.shell(m, "Secondary", a, 33, 2.8, 11.2, 3.2, 3.72, 0.2, 3)
        for y in (3.3, 6.2):
            g.shell(m, "Gold", a, 35, y - 0.22, y + 0.22, 3.2, 3.9, 0.1, 3)
            for d in (-11, 11):
                g.bolt(g.at(a + d, 3.88, y), g.out(a + d), 0.14)
        f = g.face(a, 3.66, 4.75)
        shape = [(-0.6, -0.9), (0.6, -0.9), (0.6, 0.4), (0, 1.05), (-0.6, 0.4)]
        m.slab("Primary", f, shape, 0.26, 0.08)
        m.band("Gold", f, shape, 0.0, 0.18, 0.18, 0.16)
        for y in (7.0, 7.7):
            o.slab("Hardware", g.face(a, 3.66, y), box(-0.55, -0.17, 0.55, 0.17, 0.06), 0.2, 0.05)
    # The collar that the feathers grow from.
    g.ring(k, "Gold", 9.9, 11.25, 4.25, 3.0, sides=16, c=0.3, turn=11.25)
    g.ring(k, "Glow", 9.45, 10.0, 3.95, 3.0, sides=8, c=0.05, turn=22.5)
    g.ring(k, "Primary", 8.7, 9.55, 4.1, 3.0, sides=16, c=0.22, turn=11.25)
    # The saddle of the bearings.
    for y0, y1 in ((-3.3, -2.0), (1.8, 2.95)):
        g.ring(k, "Primary", y0, y1, 4.0, 2.2, sides=14, c=0.3, turn=11.25)
        g.ring(o, "Gold", y0 + 0.45, y0 + 0.75, 4.15, 3.7, c=0.07, turn=11.25)
        for i in range(12):
            g.bolt(g.at(30 * i + 15, 3.55, y1), (0, 1, 0), 0.17)
    g.ring(m, "Hardware", -2.1, 1.9, 3.35, 2.2, c=0.15, turn=11.25)
    for a in (45, 90, 135, 225, 270, 315):
        f = g.face(a, 3.2, -0.1)
        ch = "Secondary" if a % 90 else "Primary"
        shape = box(-0.85, -1.75, 0.85, 1.75, 0.35)
        m.slab(ch, f, shape, 0.55, 0.14)
        m.band("Gold", f, shape, 0.0, 0.24, 0.45, 0.2)
        for v in (-0.85, 0.0, 0.85):
            o.slab("Hardware", f @ Matrix.Translation((0, v, 0.45)), box(-0.46, -0.2, 0.46, 0.2, 0.06), 0.25, 0.05)
    # The long neck behind the bearings: black machinery with hoops, pipes and clamps.
    for y in (-5.0, -7.1, -9.2, -11.3):
        g.ring(k, "Gold", y - 0.3, y + 0.3, 2.8, 2.2, sides=12, c=0.12, turn=11.25)
        g.ring(o, "Glow", y + 0.45, y + 0.65, 2.55, 2.2, c=0.04, turn=11.25)
    for a in (30, 150, 210, 330):
        g.rod(m, "Detail", g.at(a, 2.65, -12.4), g.at(a, 2.65, -3.0), 0.3, 6)
        for y in (-6.05, -8.15, -10.25):
            g.collar(o, "Accent", g.at(a, 2.65, y), (0, 1, 0), 0.4, 0.45)
    for a in (0, 90, 180, 270):
        for y in (-6.05, -10.25):
            f = g.face(a, 2.2, y)
            m.slab("Secondary", f, box(-0.65, -0.72, 0.65, 0.72, 0.25), 0.42, 0.1)
            g.bolt(f @ V((0, 0, 0.45)), g.out(a), 0.24, "Glow", m)


def rear(g):
    k, m = g.k, g.m
    g.ring(k, "Primary", -13.3, -12.4, 3.2, 1.6, sides=14, c=0.3, turn=11.25)
    g.ring(m, "Glow", -12.55, -12.15, 2.8, 2.0, c=0.05, turn=11.25)
    g.lathe(k, "Hardware", [(-13.55, 1.45), (-13.25, 1.8), (-12.5, 1.8)], 12)
    g.lathe(k, "Glow", [(-13.8, 0.75), (-13.5, 1.0)], 10)
    g.lathe(k, "Gold", [(-14.0, 0.25), (-13.75, 0.45)], 6)
    for i in range(8):
        a = 45 * i + 22.5
        e = g.out(a)
        side = (-e.z, 0, e.x)
        g.blade(m, "Gold", [g.at(a, 2.4, -12.9), g.at(a, 3.5, -13.3), g.at(a, 4.0, -13.9)], [(0.5, 0.24), (0.42, 0.22), (0.05, 0.1)], side)
        g.bolt(g.at(a + 22.5, 2.55, -13.3), (0, -1, 0), 0.22)


# ---------------------------------------------------------------- the feathers


def feather(g, deg, path, wide, inlay):
    """One feather of armor: a white vane in two notched layers, an inlay on its back and a gold quill that ends in a point.
    `path` is (r, y) from the root to the tip."""
    k, m, o = g.k, g.m, g.o
    e = g.out(deg)
    side = V((-e.z, 0, e.x))
    pts = [g.at(deg, r, y) for r, y in path]

    def on(t, lift=0.0, across=0.0):
        """A point of the path, lifted toward the front of the feather's back."""
        i = min(int(t * (len(pts) - 1)), len(pts) - 2)
        u = t * (len(pts) - 1) - i
        d = (pts[i + 1] - pts[i]).normalized()
        up = d.cross(side).normalized()
        if up.dot(e) < 0:
            up = -up
        return pts[i].lerp(pts[i + 1], u) + up * lift + side * across

    ts = (0.0, 0.2, 0.42, 0.62, 0.8, 1.0)
    g.blade(k, "Primary", [on(t) for t in ts], [(wide * w, h) for w, h in ((0.4, 0.3), (0.86, 0.32), (1.05, 0.31), (0.72, 0.28), (0.82, 0.24), (0.06, 0.12))], side)
    # a second, shorter vane on its back, and the gold quill on that
    ts = (0.08, 0.3, 0.5, 0.72)
    g.blade(k, inlay, [on(t, 0.3) for t in ts], [(wide * w, h) for w, h in ((0.3, 0.16), (0.55, 0.18), (0.5, 0.17), (0.04, 0.1))], side)
    g.blade(k, "Gold", [on(t, 0.52) for t in (0.04, 0.3, 0.55, 0.9)], [(0.2, 0.18), (0.17, 0.17), (0.14, 0.15), (0.05, 0.1)], side)
    # rivets down both edges
    for s in (-1, 1):
        g.bolt(on(0.36, 0.28, s * wide * 0.66), on(0.36, 1.0) - on(0.36), 0.24, "Gold")
    # the hinge at the root, and a jewel where the quill starts
    a, b = pts[0] - side * wide * 0.55, pts[0] + side * wide * 0.55
    spun(k, "Hardware", a, b, [(0, 0.34), (0.12, 0.5), (0.88, 0.5), (1, 0.34)], 8)
    for at, way in ((a, -side), (b, side)):
        spun(m, "Gold", at - way * 0.1, at + way * 0.22, [(0, 0.34), (1, 0.2)], 8)
    spun(m, "Glow", on(0.14, 0.55), on(0.14, 0.92), [(0, 0.34), (1, 0.14)], 8)


def ram(g, deg, a, b):
    """A ram that holds a feather open, from the barrel to its back side."""
    a, b = g.at(deg, *a), g.at(deg, *b)
    mid = a.lerp(b, 0.55)
    g.rod(g.k, "Hardware", a, mid, 0.38, 6)
    g.rod(g.k, "Detail", mid - (b - a).normalized() * 0.1, b, 0.24, 6)
    for at, r in ((a, 0.52), (mid, 0.5), (b, 0.42)):
        g.collar(g.m, "Gold", at, b - a, r, 0.4, 8)


def feathers(g):
    for a in (45, 135, 225, 315):
        feather(g, a, [(4.1, 9.9), (6.3, 8.5), (7.9, 5.8), (9.1, 1.6)], 1.75, "Secondary")
        ram(g, a, (3.6, 3.6), (6.9, 7.2))
    for a in (90, 270):
        feather(g, a, [(4.1, 9.9), (5.6, 8.6), (6.5, 6.2), (6.65, 2.9)], 1.5, "Secondary")
        ram(g, a, (3.6, 3.9), (5.6, 7.7))
    for a in (0, 180):
        feather(g, a, [(4.1, 9.8), (5.5, 8.7), (6.3, 6.8), (6.55, 4.3)], 1.25, "Secondary")
    # between them a second row of shorter jade feathers
    for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        e = g.out(a)
        side = (-e.z, 0, e.x)
        pts = [g.at(a, 3.9, 9.0), g.at(a, 4.8, 7.8), g.at(a, 5.3, 6.6), g.at(a, 5.9, 5.0)]
        g.blade(g.k, "Secondary", pts, [(0.55, 0.26), (1.05, 0.28), (0.8, 0.24), (0.06, 0.12)], side)
        g.blade(g.m, "Gold", [p + e * 0.28 for p in pts], [(0.12, 0.13), (0.14, 0.14), (0.11, 0.12), (0.04, 0.08)], side)


# ---------------------------------------------------------------- the ring of grenades


def grenade(g, deg):
    """A fat grenade that floats with its nose forward: a gold foot, a jade case, a band of light and a white nose."""
    k, m, o = g.k, g.m, g.o
    a, b = g.at(deg, RING, -13.2), g.at(deg, RING, -4.5)
    d = b - a
    part = lambda ch, t0, t1, prof, q=k, sides=9: spun(q, ch, a + d * t0, a + d * t1, prof, sides)
    part("Gold", 0.0, 0.12, [(0, 1.18), (0.35, 1.42), (1, 1.42)])
    part("Secondary", 0.11, 0.46, [(0, 1.3), (1, 1.3)])
    part("Gold", 0.45, 0.51, [(0, 1.44), (1, 1.44)])
    part("Glow", 0.5, 0.56, [(0, 1.19), (1, 1.19)])
    part("Gold", 0.55, 0.6, [(0, 1.4), (1, 1.4)])
    part("Primary", 0.59, 0.91, [(0, 1.3), (0.4, 1.2), (0.75, 0.9), (1, 0.52)])
    part("Gold", 0.9, 1.0, [(0, 0.6), (0.45, 0.42), (1, 0.08)])
    part("Hardware", -0.035, 0.01, [(0, 0.55), (1, 0.7)], o, 14)
    part("Accent", 0.2, 0.235, [(0, 1.32), (0.5, 1.4), (1, 1.32)], o, 20)
    part("Accent", 0.34, 0.375, [(0, 1.32), (0.5, 1.4), (1, 1.32)], o, 20)
    e = g.out(deg)
    for y in (-11.25, -9.9):
        g.bolt(g.at(deg, RING + 1.3, y), e, 0.26, "Detail", o)


def ring_of_grenades(g):
    k, m, o = g.k, g.m, g.o
    for i in range(6):
        a = 90 + 60 * i
        grenade(g, a)
        # pieces of a gold halo in the gaps, which hold nothing: they float with the grenades
        b = a + 30
        e = g.out(b)
        for q, ch, r0, r1, y0, y1 in ((k, "Gold", 4.75, 5.3, -9.7, -9.0), (m, "Glow", 4.9, 5.15, -9.85, -8.85)):
            g.shell(q, ch, b, 36 if ch == "Gold" else 22, y0, y1, r0, r1, 0.12, 3)
        for d in (-13, 13):
            g.bolt(g.at(b + d, 5.28, -9.35), g.out(b + d), 0.18)
        spun(k, "Primary", g.at(b, 4.5, -9.35), g.at(b, 6.0, -9.35), [(0, 0.55), (0.7, 0.5), (1, 0.25)], 8)
        spun(m, "Glow", g.at(b, 5.9, -9.35), g.at(b, 6.2, -9.35), [(0, 0.3), (1, 0.14)], 8)
    # four beams of light hold the halo to the barrel
    for a in (60, 120, 240, 300):
        g.rod(k, "Glow", g.at(a, 2.5, -9.2), g.at(a, 4.9, -9.35), 0.24, 6)
        g.collar(k, "Gold", g.at(a, 2.85, -9.22), g.out(a), 0.55, 0.6, 8)
        g.collar(m, "Gold", g.at(a, 4.5, -9.33), g.out(a), 0.5, 0.45, 8)


def build():
    g = Gun("GodLauncher3", PAINTS, MESHES)
    mouth(g)
    barrel(g)
    rear(g)
    feathers(g)
    ring_of_grenades(g)
    g.bearings(2.2)
    return g.b
