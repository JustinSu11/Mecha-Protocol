"""Ice Shards: a long tube frozen into a thicket of ice crystals, the biggest pointing past the mouth, with a grenade rack above and below.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionLauncher import anchor, shell_, stud
from parts.WarlordLauncher2 import Gun

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#b8d8e4",  # glacier ice
    "Secondary": "#2b4b64",  # deep frozen iron
    "Accent": "#9c7440",  # old bronze
    "Hardware": "#14171c",
    "Detail": "#71808c",
    "Glow": "#2ebcff",
}
GLOW = "#2ebcff"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector
STEPS = [(0.0, 0.05, 0.14), (0.0, 0.18, 0.42), (0.02, 0.45, 0.85), (0.2, 0.75, 1.0), (0.75, 0.95, 1.0)]
SHADES = {"Glow": lit(GLOW, lambda at: (STEPS, flicker(at, 0.6)))}


def crystal(q, a, b, r, ch="Primary", sides=6):
    """A faceted shard from its root a to its point b."""
    spun(q, ch, V(a), V(b), [(0, r * 0.62), (0.3, r), (0.62, r * 0.8), (1, r * 0.04)], sides)


def cluster(g, deg, y, r, long, out, thick, ch="Primary"):
    """One big shard and its small ones, out of a bronze socket on the gun."""
    k, m, o = g.k, g.m, g.o
    a, b = g.at(deg, r, y), g.at(deg, r + out, y + long)
    d = (b - a).normalized()
    crystal(k, a, b, thick, ch)
    spun(k, "Accent", a - d * 0.3, a + d * 1.0, [(0, thick * 0.9), (0.6, thick * 1.05), (1, thick * 0.85)], 6)
    for side, part, size, tone in ((-1, 0.62, 0.62, "Secondary"), (1, 0.45, 0.5, "Primary")):
        root = g.at(deg + side * 11, r - 0.1, y + 0.2)
        crystal(k, root, root.lerp(g.at(deg + side * 17, r + out * 0.7, y + long * part), 1.0), thick * size, tone, 4)
    for side in (-1, 1):
        root = g.at(deg + side * 6, r, y + 1.3)
        crystal(o, root, g.at(deg + side * 9, r + 0.9 + out * 0.4, y + 2.9), thick * 0.3, "Primary", 5)
    # the frost line along the back of the big shard
    crystal(o, a.lerp(b, 0.12) + g.out(deg) * thick * 0.72, a.lerp(b, 0.72) + g.out(deg) * thick * 0.66, thick * 0.26, "Primary", 4)


def tube_(g):
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(2.0, 2.9), (2.0, 3.15), (11.6, 3.15), (11.6, 2.85)], 14)
    k.loft("Hardware", FLAT, [[tuple(g.at(360 * i / 14, 2.95, y)) for i in range(14)] for y in (2.0, 2.3)])
    g.lathe(k, "Glow", [(2.2, 3.1), (2.2, 3.35), (10.2, 3.35), (10.2, 3.1)], 12, 15)
    # floating plates of frozen iron over the cold core, in two rows with light between them
    for y0, y1 in ((2.9, 5.9), (6.7, 9.6)):
        for i in range(6):
            mid = 60 * i + 30
            shell_(k, "Secondary", [(y, ri, ro, mid, h) for y, ri, ro, h in ((y0, 3.55, 3.95, 17), (y0 + 0.5, 3.55, 4.2, 24), (y1 - 0.5, 3.55, 4.2, 24), (y1, 3.55, 3.95, 17))], 3)
            shell_(m, "Primary", [(y, 4.1, 4.42, mid, 5) for y in (y0 + 0.45, y1 - 0.45)], 1)
            g.rod(k, "Hardware", g.at(mid, 3.2, (y0 + y1) / 2), g.at(mid, 3.7, (y0 + y1) / 2), 0.45, 4)
            for d in (-14, 14):
                for y in (y0 + 0.75, y1 - 0.75):
                    stud(g, mid + d, 4.18, y, 0.22)
    for i in range(6):
        g.rod(k, "Detail", g.at(60 * i, 3.62, 2.3), g.at(60 * i, 3.62, 10.3), 0.26, 4)
        for y in (3.7, 5.3, 7.5, 9.0):
            spun(o, "Accent", g.at(60 * i, 3.62, y - 0.22), g.at(60 * i, 3.62, y + 0.22), [(0, 0.42), (1, 0.42)], 8)
    g.ring(k, "Hardware", 6.0, 6.6, 3.9, 3.2, sides=12, c=0.12, turn=0)
    # the frozen thicket
    for i in range(6):
        cluster(g, 60 * i + 30, 2.9, 3.9, 4.4 + (i % 2) * 0.8, 1.9, 0.9, "Primary")
        cluster(g, 60 * i, 6.9, 4.05, 4.6 + (i % 3) * 0.5, 1.6, 0.75, "Primary" if i % 2 else "Secondary")


def mouth(g):
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Secondary", 10.1, 12.1, 4.7, 2.9, sides=12, c=0.4, turn=15)
    g.ring(k, "Accent", 11.9, 12.55, 4.05, 2.85, sides=12, c=0.18, turn=15)
    g.ring(k, "Glow", 12.3, 12.75, 3.2, 2.94, sides=14, c=0.04, turn=0)
    g.ring(k, "Hardware", 9.7, 10.3, 4.3, 3.2, sides=12, c=0.1, turn=15)
    # the six great shards, out past the mouth
    for i in range(6):
        deg = 60 * i + 30
        a, b = g.at(deg, 4.6, 6.9), g.at(deg, 6.0, 13.97)
        crystal(k, a, b, 1.42)
        spun(k, "Accent", g.at(deg, 4.45, 9.9), g.at(deg, 5.3, 11.0), [(0, 1.25), (0.3, 1.55), (0.8, 1.45), (1, 1.2)], 6)
        root = g.at(deg + 13, 4.5, 10.4)
        crystal(k, root, g.at(deg + 19, 5.6, 13.2), 0.55, "Primary", 4)
        crystal(o, a.lerp(b, 0.15) + g.out(deg) * 1.1, a.lerp(b, 0.75) + g.out(deg) * 0.8, 0.34, "Primary", 4)
        stud(g, deg + 30, 4.62, 11.1, 0.34, "Detail")
        for d in (-22, 22):
            stud(g, deg + 30 + d, 4.55, 11.5, 0.2)
        g.bolt(g.at(deg + 30, 3.5, 12.55), (0, 1, 0), 0.26)


def middle(g):
    """The collar that carries the two bearings."""
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-2.8, 3.8), (2.4, 3.8)], 12, 15)
    for y0, y1, r in ((-2.9, -1.9, 4.55), (1.5, 2.6, 4.75)):
        g.ring(k, "Secondary", y0, y1, r, 3.6, sides=12, c=0.25, turn=15)
        g.ring(k, "Accent", y0 + 0.35, y1 - 0.35, r + 0.14, 4.0, sides=12, c=0.06, turn=15)
        for i in range(6):
            stud(g, 60 * i, r + 0.1, (y0 + y1) / 2, 0.26)
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.65, -0.2)
        k.slab("Secondary", f, box(-1.1, -1.55, 1.1, 1.55, 0.45), 0.5, 0.12)
        m.slab("Hardware", f @ Matrix.Translation((0, 0, 0.42)), box(-0.6, -1.0, 0.6, 1.0, 0.25), 0.22, 0.06)
        for i in (-1, 0, 1):
            m.slab("Glow", f @ Matrix.Translation((0, i * 0.55, 0.56)), box(-0.4, -0.14, 0.4, 0.14, 0.06), 0.16, 0.03)
        for u in (-0.78, 0.78):
            for v in (-1.15, 1.15):
                g.bolt(f @ V((u, v, 0.48)), g.out(a), 0.2)
    for a in (90, 270):
        k.slab("Detail", g.face(a, 3.75, -0.2), box(-0.9, -1.4, 0.9, 1.4, 0.3), 0.3, 0.08)
        for i in (-1, 0, 1):
            o.slab("Hardware", g.face(a, 3.98, -0.2 + i * 0.75), box(-0.65, -0.16, 0.65, 0.16, 0.06), 0.24, 0.03)
    g.bearings(3.6)


def round_(g, a, b, r):
    """A fat frost grenade: dark case, bronze bands, a burning cold ring and a nose of ice."""
    a, b = V(a), V(b)
    k = g.k
    spun(k, "Secondary", a, a.lerp(b, 0.58), [(0, r * 0.85), (0.08, r), (1, r)], 10)
    for t0, t1 in ((0.04, 0.13), (0.45, 0.53)):
        spun(k, "Accent", a.lerp(b, t0), a.lerp(b, t1), [(0, r * 1.1), (1, r * 1.1)], 10)
    spun(k, "Glow", a.lerp(b, 0.57), a.lerp(b, 0.66), [(0, r * 0.92), (1, r * 0.92)], 10)
    spun(k, "Primary", a.lerp(b, 0.65), b.lerp(a, 0.04), [(0, r), (0.45, r * 0.93), (0.78, r * 0.7), (1, r * 0.34)], 10)
    spun(k, "Accent", b.lerp(a, 0.06), b, [(0, r * 0.36), (1, r * 0.2)], 8)
    d = (b - a).normalized()
    spun(g.o, "Detail", a - d * 0.14, a + d * 0.1, [(0, r * 0.45), (1, r * 0.5)], 16)
    for t in (0.22, 0.34):
        spun(g.o, "Detail", a.lerp(b, t), a.lerp(b, t + 0.035), [(0, r), (0.5, r * 1.07), (1, r)], 20)


def rack(g, s):
    """Half of the feed: two grenades side by side in bronze claws, above or below."""
    k, m, o = g.k, g.m, g.o
    deg = 90 if s > 0 else 270
    for x in (-1.5, 1.5):
        round_(g, (x, -10.2, s * 5.35), (x, -2.9, s * 5.35), 1.4)
    for y in (-9.0, -6.2):
        # a band over both grenades on two posts
        k.slab("Hardware", face(V((0, y, s * 6.55)), X, Y, (0, 0, s)), box(-2.2, -0.45, 2.2, 0.45, 0.2), 0.35, 0.08)
        for x in (-2.95, 0.0, 2.95):
            g.rod(k, "Hardware", (x * 0.8, y, s * 3.3), (x, y, s * 5.6), 0.32, 4)
        for x in (-2.95, 2.95):
            k.slab("Accent", face(V((x, y, s * 5.45)), Y, (0, 0, 1), (1 if x > 0 else -1, 0, 0)), box(-0.5, -0.9, 0.5, 0.9, 0.2), 0.3, 0.06)
            g.bolt((x * 1.1, y, s * 5.45), (1 if x > 0 else -1, 0, 0), 0.24)
        for x in (-1.5, 1.5):
            g.bolt((x, y, s * 6.88), (0, 0, s), 0.2)
    g.plate(deg, 2.95, -10.0, -3.0, 2.6, "Secondary", 0.45, "Accent", q=m, hatch=False)


def breech(g):
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-11.0, 3.2), (-2.8, 3.2)], 12, 15)
    g.ring(k, "Glow", -9.6, -3.4, 3.45, 3.0, sides=12, c=0.04, turn=15)
    for y in (-8.1, -5.4, -4.1):
        g.ring(k, "Hardware", y, y + 0.6, 3.75, 3.0, sides=12, c=0.12, turn=15)
    # ribbed flanks under the bearings' side
    for a in (0, 180):
        for dy in range(5):
            f = g.face(a, 3.5, -9.3 + dy * 1.45)
            k.slab("Secondary", f, box(-1.7, -0.48, 1.7, 0.48, 0.25), 0.55, 0.1)
            stud(g, a - 16, 4.1, -9.3 + dy * 1.45, 0.2)
            stud(g, a + 16, 4.1, -9.3 + dy * 1.45, 0.2)
    for a in (35, 145, 215, 325):
        pipe(k, "Accent", [g.at(a, 3.6, -10.2), g.at(a, 4.45, -8.6), g.at(a, 4.45, -4.6), g.at(a, 3.9, -2.7)], 0.3, 5, 2)
        for y in (-8.2, -6.6, -5.0):
            spun(o, "Detail", g.at(a, 4.45, y - 0.2), g.at(a, 4.45, y + 0.2), [(0, 0.46), (1, 0.46)], 8)
    # the back cap, grown over with short ice
    g.ring(k, "Secondary", -12.7, -10.4, 4.7, 2.2, sides=12, c=0.45, turn=15)
    g.ring(k, "Accent", -13.3, -12.5, 3.5, 1.9, sides=12, c=0.2, turn=15)
    g.lathe(k, "Hardware", [(-12.8, 2.1), (-12.4, 2.1)], 12, 15)
    g.ring(k, "Glow", -13.05, -12.7, 1.9, 1.25, sides=12, c=0.04, turn=15)
    spun(k, "Accent", (0, -13.4, 0), (0, -12.7, 0), [(0, 0.6), (1, 1.0)], 6)
    for i in range(3):
        u = g.out(60 * i) * 2.0
        g.rod(k, "Detail", u + V((0, -13.0, 0)), -u + V((0, -13.0, 0)), 0.26, 4)
    for i in range(8):
        deg = 45 * i + 22.5
        crystal(k, g.at(deg, 3.9, -11.3), g.at(deg, 5.7 + (i % 2) * 0.6, -13.95), 0.8 - (i % 2) * 0.1, "Primary" if i % 2 else "Secondary")
        spun(k, "Accent", g.at(deg, 3.8, -11.2), g.at(deg, 4.6, -12.2), [(0, 0.85), (1, 0.75)], 6)
        stud(g, deg + 22.5, 4.6, -11.5, 0.26)
        g.bolt(g.at(deg, 2.9, -13.4), (0, -1, 0), 0.22)


def build():
    g = Gun("ExtinctionLauncher2", PAINTS, 0.0)
    tube_(g)
    mouth(g)
    middle(g)
    breech(g)
    for s in (-1, 1):
        rack(g, s)
    anchor(g)
    return g.b
