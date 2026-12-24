"""Eruptor: a short thick-shouldered volcano of basalt blocks over burning cracks, fed by a cylinder of five huge grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.WarlordLauncher2 import Gun

GRADE = "Colossus"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#48505c",
    "Secondary": "#a8321f",
    "Accent": "#d9902f",
    "Hardware": "#17181b",
    "Detail": "#8b929a",
    "Glow": "#ff6a14",
}
GLOW = "#ff6a14"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector


def block(g, q, ch, deg, y0, y1, ri, r0, r1, w0, w1, c=0.3):
    """A faceted block on the round of the gun: from y0 to y1, its back at ri, its face from r0 to r1, w0 to w1 wide."""
    e = g.out(deg)
    t = V((-e.z, 0, e.x))
    long = y1 - y0
    rings = []
    for y, less in ((y0, c), (y0 + c, 0), (y1 - c, 0), (y1, c)):
        s = (y - y0) / long
        r, w = r0 + (r1 - r0) * s - less, w0 + (w1 - w0) * s - less
        rings.append([tuple(e * rr + t * u + V((0, y, g.z0))) for u, rr in ((-w, ri), (w, ri), (w * 0.95, r - 0.45), (w * 0.55, r), (-w * 0.55, r), (-w * 0.95, r - 0.45))])
    q.loft(ch, FLAT, rings)


def grenade(g, deg):
    """One huge grenade of the cylinder: brass case, black bands, a burning ring and a red ogive nose."""
    k = g.k

    def part(q, ch, y0, y1, prof, sides=12):
        spun(q, ch, g.at(deg, 4.25, y0), g.at(deg, 4.25, y1), prof, sides)

    part(k, "Accent", -12.1, -9.1, [(0, 1.85), (0.1, 2.1), (0.22, 2.1), (0.23, 1.85), (0.34, 2.05), (1, 2.05)])
    part(k, "Hardware", -9.15, -8.65, [(0, 2.12), (1, 2.12)])
    part(k, "Glow", -8.7, -8.35, [(0, 1.95), (1, 1.95)])
    part(k, "Secondary", -8.4, -5.75, [(0, 2.05), (0.3, 1.95), (0.68, 1.4), (1, 0.4)])
    for j in range(6):
        a = 60 * j + 30
        way = g.out(a)
        g.bolt(g.at(deg, 4.25, -10.6) + way * 2.0, way, 0.24, "Detail")


def back(g, plate="Secondary"):
    """The shut back of a cylinder: a ringed breech with a burning ring and a wheel lock."""
    k, m = g.k, g.m
    g.ring(k, "Hardware", -13.7, -13.0, 3.7, 1.5, sides=10, c=0.15, turn=0)
    g.ring(k, "Glow", -13.82, -13.6, 2.75, 1.95, sides=12, c=0.04, turn=0)
    g.lathe(k, "Accent", [(-14.0, 1.2), (-13.85, 1.55), (-13.2, 1.55)], 10)
    for i in range(3):
        a = 90 + 120 * i
        m.slab("Detail", face(g.at(a, 1.3, -13.8), tuple(g.out(a + 90)), tuple(g.out(a)), (0, -1, 0)), box(-0.28, -1.0, 0.28, 1.9, 0.12), 0.24, 0.07)
    for i in range(10):
        g.bolt(g.at(36 * i + 18, 3.2, -13.72), (0, -1, 0), 0.28)


def bearings(g, r):
    """The bearings of the kit without their thin silver washer, which the rock plates cut into a shard."""
    k = g.k
    for s in (-1, 1):
        spun(k, "Hardware", (s * r, 0, 0), (s * 5.3, 0, 0), [(0, 2.5), (0.6, 2.2), (1, 2.0)], 12)
        spun(k, "Hardware", (s * 5.2, 0, 0), (s * 6.7, 0, 0), [(0, 2.3), (0.18, 2.75), (0.85, 2.75), (1, 2.45)], 14)
        spun(k, "Accent", (s * 6.62, 0, 0), (s * 6.85, 0, 0), [(0, 1.95), (1, 1.85)], 14)
        spun(k, "Hardware", (s * 6.75, 0, 0), (s * 6.93, 0, 0), [(0, 1.45), (1, 1.4)], 14)
        spun(k, "Accent", (s * 6.85, 0, 0), (s * 7, 0, 0), [(0, 0.95), (1, 0.75)], 6)
        for i in range(8):
            t = TAU * i / 8 + 0.39
            g.bolt((s * 6.83, math.cos(t) * 2.3, math.sin(t) * 2.3), (s, 0, 0), 0.24)


def erupt(g):
    k, m, o = g.k, g.m, g.o

    # ---- the crater: a red lip with jagged rock teeth round a deep black bore
    g.ring(k, "Secondary", 10.6, 13.0, 4.9, 3.2, sides=10, c=0.45, turn=0)
    g.ring(k, "Accent", 12.8, 13.5, 4.3, 3.15, sides=10, c=0.14, turn=0)
    g.ring(k, "Hardware", 10.0, 10.75, 4.5, 3.15, sides=10, c=0.1, turn=0)
    for i in range(10):
        a = 36 * i + 18
        # the long teeth reach past the lip; the short ones stay on top of the red collar and end on it
        tip, low = (14.0, 4.15) if i % 2 else (12.75, 5.15)
        block(g, k, "Primary", a, 10.7, tip, 3.9, 5.65, low, 1.3, 0.28, 0.12)
        block(g, m, "Accent", 36 * i, 11.2, 12.3, 4.4, 5.05, 5.0, 0.42, 0.35, 0.1)
        g.bolt(g.at(36 * i, 5.03, 11.75), g.out(36 * i), 0.26)
    g.ring(k, "Hardware", -4.2, 13.4, 3.35, 2.95, sides=10, c=0.05, turn=0)
    g.lathe(k, "Hardware", [(3.4, 3.1), (3.9, 3.1)], 10)
    g.round_(g.at(0, 0, 3.8), g.at(0, 0, 8.8), 1.75)

    # ---- the short barrel: burning rings between black ribs, four rams
    g.lathe(k, "Glow", [(6.4, 3.45), (10.2, 3.45)], 10)
    for y0, y1 in ((6.45, 7.3), (8.05, 8.9), (9.4, 10.1)):
        g.ring(k, "Hardware", y0, y1, 3.95, 3.2, sides=10, c=0.18, turn=0)
    for i in range(10):
        a = 36 * i
        block(g, m, "Primary", a, 6.5, 8.85, 3.5, 4.25, 4.15, 0.85, 0.75, 0.15)
        g.bolt(g.at(a, 4.2, 7.0), g.out(a), 0.24)
        g.bolt(g.at(a, 4.15, 8.4), g.out(a), 0.24)
    for i in range(5):
        a = 36 + 72 * i
        g.rod(k, "Detail", g.at(a + 18, 4.2, 5.6), g.at(a + 18, 4.2, 10.8), 0.34)
        for y in (6.9, 9.6):
            spun(m, "Accent", g.at(a + 18, 4.2, y - 0.25), g.at(a + 18, 4.2, y + 0.25), [(0, 0.55), (1, 0.55)], 8)

    # ---- the volcano: two tiers of basalt blocks over a burning heart
    g.lathe(k, "Glow", [(-4.3, 4.85), (1.0, 4.35), (6.4, 3.6)], 10)
    for i in range(10):
        a = 36 * i
        if i % 5 == 0:
            continue
        s = 0.45 if i % 2 else 0.0
        block(g, k, "Primary", a, -4.1, 0.5 + s, 4.2, 6.95, 5.75, 1.65, 1.35, 0.35)
        block(g, k, "Primary", a, 1.0 + s, 6.3 + s, 3.5, 5.6, 4.15, 1.4, 0.9, 0.35)
        # crags: a second layer of rock and a red clamp that holds each block
        block(g, m, "Primary", a + 4, -3.5, -1.0 + s, 5.9, 7.0, 6.7, 0.75, 0.45, 0.2)
        block(g, m, "Primary", a - 4, 2.0 + s, 4.2 + s, 4.4, 5.55, 5.0, 0.65, 0.35, 0.2)
        block(g, m, "Secondary", a, -0.5 + s, 0.15 + s, 5.4, 6.3, 6.2, 1.0, 1.0, 0.1)
        block(g, m, "Accent", a, 4.9 + s, 5.5 + s, 3.9, 4.75, 4.6, 0.75, 0.7, 0.1)
        for u in (-1, 1):
            g.bolt(g.at(a + u * 7.5, 6.15, -0.18 + s), g.out(a + u * 7.5), 0.22, "Accent")
        g.bolt(g.at(a, 4.65, 5.2 + s), g.out(a), 0.26)
        g.bolt(g.at(a + 5, 6.85, -2.3), g.out(a + 5), 0.3)
    # the two flanks: a clamp that carries the bearings, with pipes of molten rock
    for a in (0, 180):
        block(g, k, "Hardware", a, -4.0, 3.2, 3.6, 5.25, 5.05, 1.75, 1.6, 0.3)
        block(g, k, "Secondary", a, 3.4, 6.3, 3.4, 5.1, 4.5, 1.35, 1.0, 0.25)
        for y in (4.1, 5.5):
            block(g, m, "Accent", a, y - 0.28, y + 0.28, 4.2, 5.35 - (y - 4.1) * 0.25, 5.3 - (y - 4.1) * 0.25, 0.9, 0.9, 0.08)
        for z in (-1.0, 1.0):
            for y in (-3.3, 2.7):
                g.bolt((math.cos(math.radians(a)) * 5.2, y, z * 0.75), g.out(a), 0.26, "Accent")
    g.ring(k, "Secondary", -4.75, -3.9, 5.5, 3.0, sides=10, c=0.25, turn=0)
    g.ring(o, "Accent", -4.15, -3.75, 5.6, 4.6, sides=10, c=0.1, turn=0)
    bearings(g, 3.6)

    # ---- the cylinder: five huge grenades between two red plates
    g.lathe(k, "Hardware", [(-12.3, 2.0), (-5.6, 2.0)], 10)
    g.ring(k, "Glow", -9.6, -8.4, 2.3, 1.8, sides=10, c=0.1, turn=0)
    for y0, y1 in ((-13.1, -11.9), (-5.9, -4.7)):
        g.ring(k, "Secondary", y0, y1, 6.5, 1.5, sides=10, c=0.35, turn=0)
        for i in range(10):
            a = 36 * i + 18
            g.bolt(g.at(a, 6.24, (y0 + y1) / 2), g.out(a), 0.3, "Accent")
    g.ring(m, "Accent", -12.4, -12.0, 6.72, 5.6, sides=10, c=0.1, turn=0)
    g.ring(m, "Accent", -5.75, -5.35, 6.72, 5.6, sides=10, c=0.1, turn=0)
    for i in range(5):
        a = 90 + 72 * i
        grenade(g, a)
        # the base of this round, on the back plate
        spun(k, "Accent", g.at(a, 4.35, -13.35), g.at(a, 4.35, -13.0), [(0, 1.2), (1, 1.45)], 10)
        spun(m, "Hardware", g.at(a, 4.35, -13.55), g.at(a, 4.35, -13.3), [(0, 0.55), (1, 0.65)], 8)
        g.rod(m, "Hardware", g.at(a + 36, 3.4, -13.3), g.at(a + 36, 5.9, -13.3), 0.32)
        # the port of this chamber on the front plate
        spun(k, "Hardware", g.at(a, 4.25, -4.75), g.at(a, 4.25, -4.45), [(0, 1.45), (1, 1.25)], 10)
        spun(m, "Accent", g.at(a, 4.25, -4.5), g.at(a, 4.25, -4.2), [(0, 0.75), (1, 0.55)], 8)
        for j in range(4):
            t = TAU * j / 4 + 0.78
            g.bolt(g.at(a, 4.25, -4.45) + V((math.cos(t) * 1.02, 0, math.sin(t) * 1.02)), (0, 1, 0), 0.2)
        b = a + 36
        g.rod(k, "Hardware", g.at(b, 5.35, -12.4), g.at(b, 5.35, -5.4), 0.5)
        for y in (-10.7, -7.1):
            block(g, k, "Primary", b, y - 0.55, y + 0.55, 1.8, 6.15, 6.15, 0.62, 0.62, 0.15)
            g.bolt(g.at(b, 6.22, y), g.out(b), 0.28, "Accent")
        g.rod(o, "Detail", g.at(b, 3.2, -12.2), g.at(b, 3.2, -5.6), 0.28)
        g.plate(a, 5.3, -13.0, -12.05, 1.9, "Hardware", 0.3, None, q=o, hatch=False, bolts=False)
    back(g)

    # ---- small fire stones and rivets for close up
    for i in range(20):
        a = 18 * i + 9
        g.bolt(g.at(a, 3.9, 9.75), g.out(a), 0.18)
        g.bolt(g.at(a, 4.75, 10.35), g.out(a), 0.18, "Accent")


def build():
    g = Gun("ColossusLauncher", PAINTS, 0.0)
    erupt(g)
    return g.b
