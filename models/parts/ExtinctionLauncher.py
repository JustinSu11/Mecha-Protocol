"""Ashfall: a long tapered barrel of burnt scale plates floating off an ember core, with a carousel of six grenades and a wide smoking back.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.WarlordLauncher2 import Gun

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#6b6462",  # ash iron
    "Secondary": "#d3c3a0",  # pale ash
    "Accent": "#8c5230",  # scorched bronze
    "Hardware": "#17181c",
    "Detail": "#7b828c",
    "Glow": "#ff7a22",
}
GLOW = "#ff7a22"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector
STEPS = [(0.16, 0.02, 0.0), (0.4, 0.07, 0.0), (0.8, 0.22, 0.0), (1.0, 0.48, 0.02), (1.0, 0.78, 0.22)]
SHADES = {"Glow": lit(GLOW, lambda at: (STEPS, flicker(at, 0.55)))}


def shell_(q, ch, stations, n=4):
    """A thick curved plate about the bore. Each station is (y, r_in, r_out, middle angle, half angle) in degrees."""
    rings = []
    for y, ri, ro, mid, half in stations:
        angles = [math.radians(mid - half + 2 * half * i / n) for i in range(n + 1)]
        rings.append([(math.cos(a) * ro, y, math.sin(a) * ro) for a in angles] + [(math.cos(a) * ri, y, math.sin(a) * ri) for a in reversed(angles)])
    q.loft(ch, FLAT, rings)


def stud(g, deg, r, y, size=0.26, ch="Detail", q=None):
    g.bolt(g.at(deg, r, y), g.out(deg), size, ch, q)


def scale_(g, mid, half, y0, y1, r0, r1, ch="Primary", t=0.6):
    """One ash scale: it rises towards the front, over the next one, and ends in a long point whose edges still burn."""
    n = y1 - y0

    def r(u):
        return r0 + (r1 - r0) * u

    shape = ((0.0, 0.74), (0.14, 1.0), (0.5, 1.0), (1.0, 0.14))
    shell_(g.k, ch, [(y0 + n * u, r(u) - t, r(u), mid, half * w) for u, w in shape], 3)
    for s in (-1, 1):
        shell_(g.k, "Glow", [(y0 + n * u, r(u) - 0.15, r(u) + 0.2, mid + s * (half * w - 1.5), 2.0) for u, w in ((0.5, 1.0), (1.008, 0.14))], 1)
    # a pale raised spine with a row of burnt slots
    shell_(g.k, "Secondary", [(y0 + n * u, r(u) - 0.1, r(u) + 0.28, mid, half * w) for u, w in ((0.1, 0.14), (0.24, 0.24), (0.86, 0.07))], 1)
    for u in (0.3, 0.45, 0.6):
        shell_(g.o, "Hardware", [(y0 + n * v, r(v) + 0.24, r(v) + 0.42, mid, half * 0.12) for v in (u, u + 0.07)], 1)
    for s in (-1, 1):
        stud(g, mid + s * half * 0.62, r(0.18), y0 + n * 0.18, 0.28)
        stud(g, mid + s * half * 0.55, r(0.48), y0 + n * 0.48, 0.24)


def barrel(g):
    k, m, o = g.k, g.m, g.o
    # ---- the deep bore and the burning core
    g.lathe(k, "Hardware", [(2.0, 3.0), (2.0, 3.35), (12.4, 3.35), (12.4, 2.95)], 14)
    k.loft("Hardware", FLAT, [[tuple(g.at(360 * i / 14, 3.05, y)) for i in range(14)] for y in (2.0, 2.3)])
    g.lathe(k, "Glow", [(2.2, 3.2), (2.2, 3.4), (11.3, 3.4), (11.3, 3.2)], 14, 0)
    for y, ring_r in ((4.55, 4.05), (6.85, 3.85), (9.15, 3.62)):
        g.ring(k, "Hardware", y, y + 0.75, ring_r, 3.3, sides=12, c=0.15, turn=0)
        for i in range(8):
            stud(g, 45 * i, ring_r - 0.02, y + 0.37, 0.24)
    for a in range(30, 360, 60):
        g.rod(k, "Hardware", g.at(a, 3.3, 2.2), g.at(a, 3.3, 11.2), 0.24, 6)
        for y in (3.5, 5.8, 8.1, 10.4):
            spun(o, "Detail", g.at(a, 3.3, y - 0.22), g.at(a, 3.3, y + 0.22), [(0, 0.34), (1, 0.34)], 8)
    # ---- three rows of long overlapping scales, each row a step smaller and turned
    for y, r0, turn in ((2.4, 4.9, 0), (5.4, 4.35, 36), (8.4, 4.05, 0)):
        for i in range(5):
            mid = 72 * i + turn + 18
            scale_(g, mid, 30.0, y, y + 3.6 if y < 8 else 11.6, r0, r0 + 0.7)
            # the peg that the floating scale stands on
            g.rod(k, "Hardware", g.at(mid, 3.3, y + 0.8), g.at(mid, r0 - 0.3, y + 0.8), 0.45, 4)


def mouth(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Primary", 11.6, 13.6, 4.95, 3.05, sides=12, c=0.4, turn=15)
    g.ring(k, "Accent", 13.3, 13.95, 4.35, 3.0, sides=12, c=0.18, turn=15)
    g.ring(k, "Hardware", 11.25, 11.75, 4.5, 3.3, sides=12, c=0.1, turn=15)
    g.ring(k, "Glow", 13.55, 13.8, 3.3, 3.0, sides=14, c=0.04, turn=0)
    for i in range(6):
        a = 60 * i + 30
        shell_(k, "Secondary", [(y, ri, ro, a, h) for y, ri, ro, h in ((10.7, 4.95, 5.35, 8), (11.6, 4.95, 5.65, 17), (13.0, 4.9, 5.55, 13), (13.95, 4.75, 4.95, 2))])
        shell_(m, "Accent", [(y, 5.5, 5.8, a, 5) for y in (11.6, 12.7)], 2)
        stud(g, a, 5.78, 12.15, 0.3)
        stud(g, a + 30, 4.8, 12.5, 0.34, "Detail")
        for d in (-10, 10):
            stud(g, a + d, 5.55, 11.7, 0.2)
    for i in range(6):
        g.bolt(g.at(60 * i, 3.9, 13.85), (0, 1, 0), 0.26)


def middle(g):
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-2.6, 3.9), (2.4, 3.9)], 12, 15)
    for y0, y1 in ((-2.95, -2.15), (1.7, 2.6)):
        g.ring(k, "Accent", y0, y1, 4.7, 3.6, sides=12, c=0.2, turn=15)
        for i in range(12):
            stud(g, 30 * i + 15, 4.62, (y0 + y1) / 2, 0.22)
    for a in (90, 270):
        g.plate(a, 3.8, -2.0, 1.55, 3.6, "Primary", 0.65, "Accent")
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.8, -0.2)
        k.slab("Hardware", f, box(-0.9, -1.8, 0.9, 1.8, 0.3), 0.35, 0.1)
        for i in (-1, 0, 1):
            m.slab("Glow", f @ Matrix.Translation((0, i * 1.05, 0.25)), box(-0.62, -0.24, 0.62, 0.24, 0.1), 0.2, 0.05)
        for i in range(4):
            o.slab("Detail", f @ Matrix.Translation((0, -1.55 + i * 1.05, 0.32)), box(-0.75, -0.11, 0.75, 0.11, 0.04), 0.24, 0.03)
    g.bearings(3.6)


def carousel(g):
    """The feed: six fat grenades in an open ring round the breech."""
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-9.6, 3.1), (-2.8, 3.1)], 10, 15)
    g.ring(k, "Glow", -8.3, -4.1, 3.45, 3.0, sides=12, c=0.04, turn=15)
    for y in (-7.0, -5.3):
        g.ring(k, "Hardware", y, y + 0.55, 3.75, 3.0, sides=12, c=0.12, turn=15)
    for y0, y1 in ((-9.7, -8.7), (-3.9, -3.0)):
        g.ring(k, "Primary", y0, y1, 4.75, 3.0, sides=12, c=0.25, turn=0)
    for i in range(6):
        a = 60 * i + 30
        g.round_(g.at(a, 5.45, -9.88), g.at(a, 5.45, -2.7), 1.3, 10)
        for y0, y1 in ((-9.55, -8.85), (-5.6, -4.9)):
            # a clamp round the grenade, on a foot that stands in the ring
            spun(k, "Hardware", g.at(a, 5.45, y0), g.at(a, 5.45, y1), [(0, 1.3), (0.1, 1.5), (0.9, 1.5), (1, 1.3)], 10)
            shell_(k, "Hardware", [(y, 3.2, 4.6, a, 9) for y in (y0, y1)], 1)
            stud(g, a, 6.9, (y0 + y1) / 2, 0.24)
        b = a + 30
        pipe(k, "Detail", [g.at(b, 4.3, -9.1), g.at(b, 4.55, -6.4), g.at(b, 4.3, -3.4)], 0.3, 5, 2)
        for y in (-7.6, -6.4, -5.2):
            spun(o, "Accent", g.at(b, 4.5, y - 0.2), g.at(b, 4.5, y + 0.2), [(0, 0.45), (1, 0.45)], 10)
        stud(g, b, 4.62, -9.2, 0.28)
        stud(g, b, 4.62, -3.45, 0.26)


def back(g):
    """The wide smoking back: flared scales round a burning throat, and six soot pipes."""
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-13.0, 1.9), (-13.0, 4.0), (-9.5, 3.4), (-9.5, 1.9)], 12, 15)
    g.lathe(k, "Glow", [(-12.6, 0.0 + 0.3), (-12.6, 2.2), (-12.2, 2.2), (-12.2, 0.3)], 12)
    for a in (0, 60, 120):
        u = g.out(a) * 2.2
        g.rod(k, "Hardware", u + V((0, -13.0, 0)), -u + V((0, -13.0, 0)), 0.32, 6)
    spun(k, "Accent", (0, -13.5, 0), (0, -12.8, 0), [(0, 0.55), (1, 0.8)], 6)
    g.ring(k, "Accent", -13.4, -12.6, 3.0, 2.0, sides=12, c=0.18, turn=15)
    for i in range(6):
        a = 60 * i
        for ch, lip, mid, y0, y1, r0, r1 in (
            ("Primary", "Accent", a, -9.4, -12.4, 4.7, 5.9),
            ("Secondary" if i % 2 else "Primary", "Accent", a + 30, -11.2, -13.95, 4.9, 6.45),
        ):
            shell_(k, ch, [(y0 + (y1 - y0) * u, r0 + (r1 - r0) * u - 0.6, r0 + (r1 - r0) * u, mid, h) for u, h in ((0, 17), (0.2, 24), (0.75, 23), (1, 11))], 3)
            shell_(k, lip, [(y0 + (y1 - y0) * u, r0 + (r1 - r0) * u - 0.1, r0 + (r1 - r0) * u + 0.22, mid, h) for u, h in ((0.78, 22), (1.012, 11))], 2)
            shell_(m, ch, [(y0 + (y1 - y0) * u, r0 + (r1 - r0) * u - 0.1, r0 + (r1 - r0) * u + 0.22, mid, 6) for u in (0.14, 0.68)], 2)
            for d in (-14, 14):
                u = 0.45
                stud(g, mid + d, r0 + (r1 - r0) * u, y0 + (y1 - y0) * u, 0.26)
        # a soot pipe in the throat, open at the back
        p0, p1 = g.at(a + 30, 3.7, -11.0), g.at(a + 30, 4.3, -13.6)
        spun(k, "Hardware", p0, p1, [(0, 0.75), (0.8, 0.75), (0.82, 0.95), (1, 0.95), (1, 0.55), (0.7, 0.55)], 8)
        spun(k, "Accent", p0.lerp(p1, 0.45), p0.lerp(p1, 0.62), [(0, 0.95), (1, 0.95)], 8)


def anchor(g, at=(0, 0, 0)):
    """A mesh of only kept shapes and ornaments keeps its ornaments in the far model, as torn bits. A small plain block that hides
    inside the core, of each such color, lets the far model drop them."""
    for ch in ("Hardware", "Detail", "Accent", "Primary", "Secondary", "Glow"):
        g.m.slab(ch, Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4, 0.1), 0.6, 0.05)


def build():
    g = Gun("ExtinctionLauncher", PAINTS, 0.0)
    barrel(g)
    mouth(g)
    middle(g)
    carousel(g)
    back(g)
    anchor(g)
    return g.b
