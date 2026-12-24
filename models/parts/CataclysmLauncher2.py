"""Burning Cracks: a fat bazooka whose slate armor has cracked apart over a burning barrel, fed through the breech by six grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmLauncher import Gun, V, at, on, out

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#5b5663",
    "Secondary": "#b8441f",
    "Accent": "#e2ab3e",
    "Hardware": "#19171c",
    "Detail": "#b0b6c0",
    "Glow": "#ff5c14",
}
GLOW = "#ff5c14"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500


def plate(g, ch, a, half, y0, y1, r0, r1, lean, jag=0.45, c=0.25):
    """A torn piece of armor around the barrel, `half` degrees to each side of `a`. Its sides run slanted, like a crack."""
    ym = (y0 + y1) / 2
    front = [g.dice.uniform(-jag, jag) for _ in range(5)]
    back = [g.dice.uniform(-jag, jag) for _ in range(5)]
    rings = []
    for i in range(5):
        base = a - half + half * i / 2
        f, t = y0 + front[i], y1 + back[i]
        sec = [(f, r0), (f, r1 - c), (f + c, r1), (t - c, r1), (t, r1 - c), (t, r0)]
        rings.append([tuple(at(base + lean * (y - ym), r, y)) for y, r in sec])
    g.k.loft(ch, FLAT, rings)


def cracked(g):
    """The barrel: a burning sleeve under plates that no longer line up, with brass staples that try to hold them."""
    g.ring("Glow", -2.6, 10.9, 3.95, 3.45, 16, 0.08)
    for y in (-2.8, 10.3):
        g.ring("Hardware", y, y + 0.8, 4.35, 3.4, 12, 0.18)
    rows = ((-2.3, 1.55, 30), (2.25, 6.1, 0), (6.8, 10.3, 30))
    for k, (y0, y1, turn) in enumerate(rows):
        for i in range(6):
            a = 60 * i + turn
            lift = g.dice.uniform(-0.12, 0.28)
            slide = g.dice.uniform(-0.25, 0.25)
            lean = g.dice.uniform(1.6, 3.0) * (1 if (i + k) % 2 else -1)
            plate(g, "Primary", a, 24.5, y0 + slide, y1 + slide, 3.75, 4.6 + lift, lean)
            ym = (y0 + y1) / 2 + slide
            ch = "Secondary" if (i + k) % 2 else "Primary"
            if k == 0 and a % 180 != 90:
                continue  # the bracket of the bearing covers this plate: a panel here would be cut in half
            g.boss(ch, a, 4.6 + lift, ym, 2.1, 2.3, 0.32, "Accent" if ch == "Primary" else "Hardware")
        if k < 2:
            # Staples over the crack between two rows.
            # None beside the bracket of the bearing.
            for a in (90, 270) if k == 0 else (90, 210, 330):
                f = on(a, 4.75, y1 + 0.35)
                g.k.slab("Accent", f, box(-0.34, -1.0, 0.34, 1.0, 0.14), 0.42, 0.1)
                for v in (-0.65, 0.65):
                    g.bolt(f @ V((0, v, 0.42)), out(a), 0.2)


def mouth(g):
    """Eight thick blocks around a deep black bore, each pushed out of line, with fire between them."""
    g.ring("Hardware", 2.0, 13.3, 3.5, 3.0, 12, 0.12)
    g.lathe("Hardware", [(2.0, 3.1), (2.6, 3.1)], 12)
    g.ring("Glow", 10.9, 12.9, 4.45, 3.45, 16, 0.08)
    for i in range(8):
        a = 45 * i + 22.5
        lift = (0.25, -0.1, 0.12, -0.2, 0.2, -0.05, -0.15, 0.1)[i]
        push = (-0.1, -0.55, -0.05, -0.4, -0.2, -0.65, 0.0, -0.35)[i]
        ch = "Secondary" if i in (1, 4, 6) else "Primary"
        plate(g, ch, a, 18.5, 11.1 + push, 13.9 + push * 0.6, 3.3, 5.25 + lift, 0, 0.12, 0.45)
        g.boss("Primary" if ch == "Secondary" else "Secondary", a, 5.25 + lift, 12.35 + push, 1.7, 1.5, 0.22, "Accent")
        e = out(a)
        g.k.turned("Accent", at(a, 3.85, 13.7 + push * 0.6), at(a, 3.7, 13.97), [(0, 0.45), (0.6, 0.3), (1, 0.08)], 6)
        g.rod("Hardware", at(a + 22.5, 4.55, 9.9), at(a + 22.5, 4.55, 11.9), 0.34)
        g.collar("Accent", at(a + 22.5, 4.55, 9.9), at(a + 22.5, 4.55, 11.9), 0.55, 0.48, 0.55)
        g.bolt(at(a + 9, 3.62, 13.88 + push * 0.6), Y, 0.17)
        g.bolt(at(a - 9, 3.62, 13.88 + push * 0.6), Y, 0.17)


def magazine(g, s):
    """Three fat grenades that lie across the gun above and below the breech, each held by two brass clamps on a post."""
    for y in (-9.95, -7.15, -4.35):
        g.grenade((-3.6 * s, y, 5.38 * s), (3.9 * s, y, 5.38 * s), 1.3, rings="close")
        # One even six-sided inset in the base of each shell.
        g.rod("Hardware", (-3.92 * s, y, 5.38 * s), (-3.5 * s, y, 5.38 * s), 0.55)
        g.rod("Detail", (-4.06 * s, y, 5.38 * s), (-3.8 * s, y, 5.38 * s), 0.24, 8, g.o)
        for x in (-1.6, 1.6):
            g.rod("Accent", (x - 0.34, y, 5.38 * s), (x + 0.34, y, 5.38 * s), 1.52, 10)
            g.k.slab("Hardware", frame((x - 0.45, y - 0.45, s * 3.65 - 0.65), X, Y), box(0, 0, 0.9, 0.9, 0.14), 1.3, 0.12)
            g.bolt((x, y, s * 6.88), (0, 0, s), 0.2)
    for x in (-1.6, 1.6):
        # A tie bar through the waist of the rack, with a tall end post on each side.
        g.rod("Detail", (x, -11.6, 4.45 * s), (x, -2.75, 4.45 * s), 0.26)
        for y in (-11.45, -2.85):
            g.k.slab("Hardware", frame((x - 0.45, y - 0.3, s * 4.4 - 1.4), X, Y), box(0, 0, 0.9, 0.6, 0.14), 2.8, 0.12)
            g.bolt((x, y, s * 5.82), (0, 0, s), 0.22)
    # The floor of the rack.
    g.k.slab("Secondary", frame((-2.7, -11.9, s * 3.55 - 0.3), X, Y), box(0, 0, 5.4, 9.4, 0.5), 0.6, 0.15)


def breech(g):
    g.lathe("Hardware", [(-12.2, 3.3), (-2.6, 3.3)], 12)
    g.ring("Glow", -7.4, -6.9, 3.55, 3.2, 12, 0.05)
    for s in (1, -1):
        magazine(g, s)
    for i in (0, 1):
        a = 180 * i
        for y0, y1, lean in ((-11.6, -7.5, 2.0), (-6.8, -2.9, -2.0)):
            plate(g, "Primary", a, 30, y0, y1, 3.1, 4.3, lean)
            g.boss("Secondary", a, 4.3, (y0 + y1) / 2, 2.0, 2.4, 0.3, "Hardware")
        for t in (-38, 38):
            p0, p1 = at(a + t, 3.9, -12.0), at(a + t, 3.9, -2.4)
            g.rod("Detail", p0, p1, 0.3)
            for q in (0.08, 0.5, 0.92):
                g.collar("Hardware", p0, p1, q, 0.55, 0.6)
    # The back: a split cap with fire in the cracks, and a black nozzle.
    g.ring("Glow", -12.5, -11.8, 3.6, 1.0, 12, 0.08)
    for i in range(6):
        a = 60 * i
        rings = [[tuple(at(a - 26 + 52 * j / 4, r, y)) for y, r in ((-13.4, 1.7), (-13.4, 3.7), (-13.0, 4.25), (-11.9, 4.25), (-11.9, 1.7))] for j in range(5)]
        g.k.loft("Secondary" if i % 2 else "Primary", FLAT, rings)
        g.stud(at(a, 3.35, -13.42), (0, -1, 0), 0.34)
        g.bolt(at(a + 13, 2.3, -13.42), (0, -1, 0), 0.18)
        g.bolt(at(a - 13, 2.3, -13.42), (0, -1, 0), 0.18)
    g.lathe("Hardware", [(-13.6, 1.75), (-12.4, 1.95)], 12)
    g.ring("Accent", -13.85, -13.45, 1.6, 0.9, 12, 0.08)
    g.lathe("Glow", [(-13.7, 0.95), (-13.4, 0.95)], 8)
    g.lathe("Detail", [(-14.0, 0.3), (-13.6, 0.45)], 6)


def storm(g):
    for y, a, size in ((-1.6, 62, 1.0), (3.9, 118, 1.15), (8.2, 45, 0.95), (-1.9, 238, 1.05), (4.4, 300, 1.15), (8.6, 205, 0.9), (0.9, 312, 0.8), (7.9, 138, 0.8)):
        g.shard(a, 5.9, y, size, "Secondary")


def build():
    g = Gun("CataclysmLauncher2", PAINTS, 7)
    cracked(g)
    mouth(g)
    breech(g)
    g.bearings(4.2, "Secondary")
    storm(g)
    return g.b
