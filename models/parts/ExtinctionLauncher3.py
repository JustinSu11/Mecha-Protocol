"""Six Scythes: six black scythe blades twisted round a burning core are the barrel, and open like an iris at the mouth.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionLauncher import anchor, shell_, stud
from parts.WarlordLauncher2 import Gun

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#34453f",  # blackened green iron
    "Secondary": "#cdd3b8",  # ground edge
    "Accent": "#8a7340",  # tarnished brass
    "Hardware": "#141719",
    "Detail": "#6e7a78",
    "Glow": "#3cf06e",
}
GLOW = "#3cf06e"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector
STEPS = [(0.0, 0.1, 0.03), (0.02, 0.3, 0.07), (0.05, 0.65, 0.14), (0.25, 0.95, 0.3), (0.8, 1.0, 0.65)]
SHADES = {"Glow": lit(GLOW, lambda at: (STEPS, flicker(at, 0.6)))}

# The way of one blade from its root to its tip: (y, middle radius, turn in degrees, width).
WAY = [(2.0, 3.95, 0, 2.2), (4.4, 4.3, 17, 3.4), (7.0, 4.45, 36, 3.7), (9.4, 4.7, 55, 3.6), (11.4, 5.2, 72, 3.1), (12.9, 5.85, 86, 2.1), (13.95, 6.4, 99, 0.15)]


def along_(t):
    i = min(int(t), len(WAY) - 2)
    u = t - i
    return [a + (b - a) * u for a, b in zip(WAY[i], WAY[i + 1])]


def point(turn, t, side, lift):
    """A spot on a blade: t along it, side -1 (spine) to 1 (edge), lift away from the axis."""
    y, r, a, w = along_(t)
    half = math.degrees(w / 2 / r)
    deg = math.radians(turn + a + side * half)
    r += lift
    return V((math.cos(deg) * r, min(y - side * w * 0.12, 13.97), math.sin(deg) * r))


def strip(q, ch, turn, t0, t1, profile, n=8):
    """A piece that follows a blade. `profile` is its cross-section as (side, lift) points."""
    rings = []
    for k in range(n + 1):
        t = t0 + (t1 - t0) * k / n
        rings.append([tuple(point(turn, t, s, h)) for s, h in profile])
    q.loft(ch, FLAT, rings)


def blade(g, turn):
    k, m, o = g.k, g.m, g.o
    end = len(WAY) - 1
    # the body of the scythe: thick at its spine
    strip(k, "Primary", turn, 0, end, [(-1.0, -0.35), (0.45, -0.3), (0.5, 0.2), (-0.65, 0.55), (-1.0, 0.35)], 9)
    # its ground edge, wide and pale
    strip(k, "Secondary", turn, 0, end, [(0.42, -0.28), (1.0, -0.05), (1.0, 0.02), (0.46, 0.34)], 9)
    # a raised rib along the spine
    strip(k, "Accent", turn, 0.25, 4.6, [(-0.98, 0.3), (-0.74, 0.3), (-0.74, 0.78), (-0.98, 0.7)], 5)
    # plates riveted to the blade, with a burning slot between them
    for t0, t1 in ((0.45, 1.55), (1.95, 3.05), (3.45, 4.35)):
        strip(m, "Primary", turn, t0, t1, [(-0.55, 0.3), (0.3, 0.15), (0.28, 0.55), (-0.5, 0.72)], 3)
        strip(o, "Hardware", turn, t0 + 0.3, t1 - 0.3, [(-0.28, 0.5), (0.05, 0.45), (0.03, 0.72), (-0.26, 0.78)], 2)
        for t in (t0 + 0.14, t1 - 0.14):
            way = point(turn, t, -0.12, 1) - point(turn, t, -0.12, 0)
            g.bolt(point(turn, t, -0.12, 0.56), way, 0.26)
    for t0, t1 in ((1.62, 1.88), (3.12, 3.38)):
        strip(k, "Glow", turn, t0, t1, [(-0.7, 0.4), (0.3, 0.2), (0.3, 0.42), (-0.68, 0.66)], 1)


def barrel(g):
    k, m, o = g.k, g.m, g.o
    # the burning core, caged by black hoops, inside the blades
    g.lathe(k, "Hardware", [(1.6, 2.75), (1.6, 3.0), (11.8, 3.0), (11.8, 2.7)], 14)
    k.loft("Hardware", FLAT, [[tuple(g.at(360 * i / 14, 2.8, y)) for i in range(14)] for y in (1.6, 1.9)])
    g.lathe(k, "Glow", [(2.0, 2.95), (2.0, 3.4), (10.0, 3.4), (10.0, 2.95)], 14, 0)
    for y, r in ((4.2, 3.8), (7.0, 3.9)):
        g.ring(k, "Hardware", y, y + 0.8, r, 3.2, sides=12, c=0.18, turn=15)
    for i in range(6):
        a = 60 * i
        g.rod(k, "Hardware", g.at(a, 3.55, 2.0), g.at(a, 3.55, 10.4), 0.26, 4)
        for y in (3.1, 5.9, 8.9):
            spun(o, "Detail", g.at(a, 3.55, y - 0.25), g.at(a, 3.55, y + 0.25), [(0, 0.42), (1, 0.42)], 8)
    # the mouth: a thick iris ring that the blades open around
    g.ring(k, "Hardware", 10.0, 12.0, 4.25, 2.8, sides=12, c=0.3, turn=15)
    g.ring(k, "Accent", 11.7, 12.6, 3.75, 2.75, sides=12, c=0.2, turn=15)
    g.ring(k, "Glow", 12.35, 12.75, 3.05, 2.85, sides=14, c=0.04, turn=0)
    for i in range(12):
        g.bolt(g.at(30 * i, 3.35, 12.62), (0, 1, 0), 0.22)
    for i in range(6):
        blade(g, 60 * i + 22)


def collar(g):
    """Where the blades are rooted, and where the two bearings sit."""
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-3.0, 3.7), (2.2, 3.7)], 12, 15)
    g.ring(k, "Accent", 1.6, 2.7, 4.75, 3.2, sides=12, c=0.3, turn=15)
    g.ring(k, "Primary", -3.3, -2.2, 4.7, 3.4, sides=12, c=0.3, turn=15)
    for i in range(12):
        stud(g, 30 * i + 15, 4.6, 2.15, 0.24)
        stud(g, 30 * i + 15, 4.55, -2.75, 0.24)
    for a in (90, 270):
        g.plate(a, 3.6, -2.3, 1.7, 3.4, "Primary", 0.65, "Accent")
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.55, -0.3)
        k.slab("Primary", f, box(-0.95, -1.9, 0.95, 1.9, 0.5), 0.5, 0.12)
        m.slab("Hardware", f @ Matrix.Translation((0, 0, 0.42)), box(-0.62, -1.3, 0.62, 1.3, 0.25), 0.2, 0.05)
        for i in (-1, 0, 1):
            m.slab("Glow", f @ Matrix.Translation((0, i * 0.75, 0.54)), box(-0.44, -0.18, 0.44, 0.18, 0.08), 0.18, 0.04)
        for v in (-1.55, 1.55):
            for u in (-0.55, 0.55):
                g.bolt(f @ V((u, v, 0.5)), g.out(a), 0.2)
    g.bearings(3.6)


def feed(g):
    """Three fat grenades in open claws round the breech."""
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-13.0, 2.5), (-3.0, 2.5)], 12, 15)
    g.ring(k, "Glow", -11.0, -4.4, 2.8, 2.4, sides=12, c=0.04, turn=15)
    for y in (-9.6, -7.4, -5.2):
        g.ring(k, "Hardware", y, y + 0.7, 3.1, 2.4, sides=12, c=0.14, turn=15)
    for i in range(3):
        a = 120 * i + 90
        p0, p1 = g.at(a, 4.45, -12.0), g.at(a, 4.45, -3.3)
        spun(k, "Accent", p0, p0.lerp(p1, 0.58), [(0, 1.7), (0.06, 1.95), (1, 1.95)], 12)
        spun(k, "Glow", p0.lerp(p1, 0.57), p0.lerp(p1, 0.66), [(0, 1.82), (1, 1.82)], 12)
        spun(k, "Secondary", p0.lerp(p1, 0.65), p1, [(0, 1.95), (0.4, 1.8), (0.75, 1.3), (1, 0.55)], 12)
        spun(k, "Hardware", p1 - V((0, 0.15, 0)), p1 + V((0, 0.35, 0)), [(0, 0.6), (1, 0.35)], 8)
        for t in (0.09, 0.45):
            spun(k, "Hardware", p0.lerp(p1, t), p0.lerp(p1, t + 0.09), [(0, 1.98), (0.15, 2.18), (0.85, 2.18), (1, 1.98)], 12)
            shell_(k, "Hardware", [(p0.lerp(p1, t + d).y, 2.3, 3.2, a, 13) for d in (0, 0.09)], 1)
            for side in (-28, 28):
                stud(g, a + side * 0.0 + (7 if side > 0 else -7), 6.55, p0.lerp(p1, t + 0.045).y, 0.22)
        for t in (0.22, 0.34):
            spun(o, "Detail", p0.lerp(p1, t), p0.lerp(p1, t + 0.035), [(0, 1.95), (0.5, 2.08), (1, 1.95)], 20)
        # a black sickle hooked round each grenade's side, as on the barrel
        for side in (-1, 1):
            b = a + side * 37
            pts = [(-3.6, 3.0, 3.8), (-6.0, 3.3, 5.2), (-9.0, 3.3, 5.6), (-11.6, 2.9, 4.7)]
            shell_(k, "Primary", [(y, ri, ro, b + side * t, h) for (y, ri, ro), t, h in zip(pts, (0, 2, 2, -3), (7, 10, 10, 4))], 2)
            shell_(k, "Secondary", [(y, ro - 0.12, ro + 0.22, b + side * t, h) for (y, ri, ro), t, h in zip(pts, (0, 2, 2, -3), (2, 3, 3, 1.5))], 1)
            for y, r in ((-6.0, 5.4), (-9.0, 5.8)):
                stud(g, b - side * 4, r - 0.2, y, 0.24)
        b = a + 60
        pipe(k, "Detail", [g.at(b, 2.9, -11.4), g.at(b, 4.2, -9.6), g.at(b, 4.2, -5.0), g.at(b, 3.8, -2.8)], 0.36, 5, 2)
        for y in (-9.2, -7.3, -5.4):
            spun(o, "Accent", g.at(b, 4.2, y - 0.22), g.at(b, 4.2, y + 0.22), [(0, 0.54), (1, 0.54)], 10)
    # the breech cap: a brass wheel over a burning throat, ringed by small hooks
    g.ring(k, "Primary", -13.3, -11.7, 4.6, 2.0, sides=12, c=0.45, turn=15)
    g.ring(k, "Accent", -13.75, -13.1, 3.4, 1.9, sides=12, c=0.2, turn=15)
    g.lathe(k, "Glow", [(-13.2, 0.3), (-13.2, 2.1), (-12.9, 2.1), (-12.9, 0.3)], 12)
    spun(k, "Accent", (0, -13.97, 0), (0, -13.2, 0), [(0, 0.55), (1, 1.0)], 6)
    for i in range(6):
        a = 60 * i
        g.rod(k, "Hardware", g.at(a, 0.8, -13.45), g.at(a, 2.3, -13.45), 0.3, 4)
        shell_(k, "Primary", [(-11.9, 3.9, 4.75, a, 8), (-12.9, 4.0, 5.35, a + 14, 14), (-13.95, 5.0, 5.6, a + 30, 1.5)], 2)
        shell_(k, "Secondary", [(-11.9, 4.6, 4.95, a, 3), (-12.9, 5.2, 5.6, a + 15, 5), (-13.97, 5.45, 5.75, a + 31, 1)], 2)
        stud(g, a - 18, 4.5, -12.5, 0.3)
    for i in range(12):
        g.bolt(g.at(30 * i, 2.75, -13.8), (0, -1, 0), 0.2)


def build():
    g = Gun("ExtinctionLauncher3", PAINTS, 0.0)
    barrel(g)
    collar(g)
    feed(g)
    anchor(g)
    return g.b
