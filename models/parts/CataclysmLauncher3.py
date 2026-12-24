"""Doomsday Wheel: eight fat grenades strapped into a toothed wheel that turns around the barrel of an olive bazooka.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmLauncher import Gun, V, at, on, out

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#66742c",
    "Secondary": "#c2301f",
    "Accent": "#f0c22c",
    "Hardware": "#1a1b18",
    "Detail": "#aeb5ba",
    "Glow": "#84e014",
}
GLOW = "#84e014"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500


def tooth(g, ch, deg, r0, r1, y0, y1, swing, q=None):
    """A slanted tooth on a ring, all of them leaning the same way round: the wheel turns."""
    shape = [(deg - 11, r0), (deg + 9, r0), (deg + 9 + swing, r1), (deg + 4 + swing, r1)]
    (q or g.k).loft(ch, FLAT, [[tuple(at(a, r, y)) for a, r in shape] for y in (y0, y1)])


def turned(y):
    """How far round the wheel has turned at y: the grenades lie slanted, all the same way."""
    return 15 * (y - 7.25) / 8.3


def wheel(g):
    """The feed: eight grenades between two toothed rings."""
    for i in range(8):
        a = 45 * i + 22.5
        g.grenade(at(a + turned(3.1), 4.85, 3.1), at(a + turned(11.4), 4.85, 11.4), 1.38, "Glow", "Secondary")
    for y, ch in ((3.6, "Primary"), (7.0, "Hardware")):
        # A strap around the outside of all eight, with a buckle on every grenade.
        g.ring(ch, y, y + 0.85, 6.52, 5.95, 16, 0.12, 0)
        for i in range(8):
            a = 45 * i + 22.5 + turned(y + 0.42)
            f = on(a, 6.35, y + 0.42)
            g.k.slab("Accent", f, box(-0.6, -0.65, 0.6, 0.65, 0.14), 0.4, 0.1)
            for u in (-0.32, 0.32):
                g.bolt(f @ V((u, 0, 0.4)), out(a), 0.18)
            # A spoke between two grenades, from the barrel to the strap, with a clamp.
            b = 45 * i + turned(y + 0.42)
            p0, p1 = at(b, 3.4, y + 0.42), at(b, 6.2, y + 0.42)
            g.rod("Hardware", p0, p1, 0.36)
            g.collar("Detail", p0, p1, 0.55, 0.52, 0.5, g.o)
            g.bolt(at(b, 6.5, y + 0.42), out(b), 0.24)
    for i in range(8):
        for y in (3.75, 7.15):
            tooth(g, "Secondary", 45 * i + turned(y), 6.3, 7.0, y, y + 0.55, 11)
        # Glow lamps on the second strap.
        g.k.slab("Glow", on(45 * i + turned(7.42) - 7, 6.3, 7.42), box(-0.45, -0.25, 0.45, 0.25, 0.1), 0.32, 0.06)
    # The drive gear behind the wheel.
    g.ring("Primary", 2.0, 3.0, 5.3, 3.0, 16, 0.25, 0)
    for i in range(16):
        tooth(g, "Hardware", 22.5 * i, 5.1, 5.95, 2.25, 2.75, 7, g.o if i % 2 else None)
    for i in range(8):
        g.bolt(at(45 * i, 4.4, 2.02), (0, -1, 0), 0.26)
        g.bolt(at(45 * i + 22.5, 4.0, 2.02), (0, -1, 0), 0.18, "Accent")


def barrel(g):
    g.ring("Hardware", -2.6, 13.3, 3.55, 2.85, 16, 0.12)
    g.lathe("Hardware", [(1.0, 3.0), (1.6, 3.0)], 8)
    g.ring("Glow", 11.2, 11.9, 3.85, 3.3, 12, 0.08)
    # The mouth: a crown of eight blocks, red and olive in turn, with a yellow lip.
    g.ring("Hardware", 11.7, 13.5, 4.1, 2.95, 16, 0.2)
    for i in range(8):
        a = 45 * i + 22.5
        g.chunk("Primary" if i % 2 else "Secondary", math.radians(a - 19), math.radians(a + 19), 11.6, 13.65, 3.8, 4.55, 0.06)
        g.boss("Secondary" if i % 2 else "Primary", a, 4.55, 12.55, 1.35, 1.4, 0.2, "Accent")
    g.ring("Accent", 13.4, 14.0, 3.9, 2.95, 16, 0.14)
    for i in range(16):
        g.bolt(at(22.5 * i, 3.42, 14.0), Y, 0.17)


def neck(g):
    """Between the breech and the wheel: a clamp band, a hatch above and below, and feed pipes to the drive gear."""
    g.ring("Primary", -0.7, 0.7, 4.05, 3.4, 12, 0.2)
    for a in (90, 270):
        g.boss("Secondary", a, 4.3, 0.0, 2.3, 2.6, 0.3, "Accent")
    for a in (45, 135, 225, 315):
        p0, p1 = at(a, 4.0, -2.8), at(a, 4.0, 2.3)
        g.rod("Detail", p0, p1, 0.3)
        g.rod("Accent", p0.lerp(p1, 0.12), p0.lerp(p1, 0.36), 0.46, 8)
        g.collar("Primary", p0, p1, 0.78, 0.58, 0.6, None if a % 180 == 45 else g.o)


def breech(g):
    """Behind the hub: broken olive armor over the burning core, pipes, and a finned end."""
    g.ring("Glow", -10.6, -2.4, 3.4, 2.9, 16, 0.08)
    g.lathe("Hardware", [(-12.2, 3.0), (-2.4, 3.0)], 12)
    for y in (-10.9, -6.7, -3.0):
        g.ring("Hardware", y, y + 0.8, 3.95, 3.2, 12, 0.15)
    for k, (y0, y1) in enumerate(((-10.2, -6.6), (-5.8, -2.8))):
        for i in range(4):
            a = 90 * i + 45 * k
            g.chunk("Primary", math.radians(a - 38), math.radians(a + 38), y0, y1, 3.35, 4.2, 0.4)
            g.boss("Secondary" if i % 2 == k else "Primary", a, 4.2, (y0 + y1) / 2, 2.1, 2.2, 0.3, "Accent")
    for i in range(4):
        # A gas pipe in every second gap, with clamps.
        a = 90 * i + 22.5
        p0, p1 = at(a, 4.45, -11.6), at(a, 4.45, -2.2)
        g.rod("Detail", p0, p1, 0.28)
        g.rod("Accent", p0.lerp(p1, 0.3), p0.lerp(p1, 0.55), 0.46, 8)
        for t in (0.04, 0.74, 0.96):
            g.collar("Hardware", p0, p1, t, 0.55, 0.55, g.o if t > 0.9 else None)
    # The end: a finned ring, four red fins, and a burning vent.
    g.ring("Primary", -12.4, -10.9, 4.6, 2.5, 16, 0.35, 0)
    g.ring("Accent", -12.75, -12.3, 3.9, 2.9, 16, 0.12, 0)
    for i in range(4):
        a = 90 * i + 45
        g.blade("Secondary", a, [(-10.6, 4.35), (-12.0, 5.35), (-13.5, 5.9)], [2.6, 2.2, 1.0], 1.0, 0, 0.2)
        g.blade("Accent", a, [(-11.2, 4.75), (-12.0, 5.35), (-13.0, 5.75)], [0.8, 0.7, 0.35], 0.35, 0.6)
        g.bolt(at(a + 45, 3.45, -12.78), (0, -1, 0), 0.3)
        g.bolt(at(a, 3.45, -12.78), (0, -1, 0), 0.3)
    g.lathe("Hardware", [(-13.5, 2.2), (-13.0, 2.65), (-12.2, 2.65)], 12)
    g.ring("Glow", -13.65, -13.4, 1.85, 1.1, 12, 0.05)
    g.lathe("Secondary", [(-13.85, 0.95), (-13.4, 1.05)], 8)
    g.lathe("Accent", [(-14.0, 0.45), (-13.8, 0.55)], 6)
    for i in range(8):
        g.bolt(at(45 * i + 22.5, 2.25, -13.5), (0, -1, 0), 0.2)


def storm(g):
    for y, a, size in ((-7.6, 66, 1.05), (-3.6, 122, 0.95), (-9.0, 205, 0.95), (-4.2, 292, 1.1), (-8.2, 318, 0.75), (-2.8, 238, 0.75)):
        g.shard(a, 5.7, y, size * 1.1, "Secondary")


def build():
    g = Gun("CataclysmLauncher3", PAINTS, 11)
    barrel(g)
    wheel(g)
    breech(g)
    neck(g)
    g.bearings(3.9, "Primary")
    storm(g)
    return g.b
