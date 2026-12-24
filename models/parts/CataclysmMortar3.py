"""Rift Vent: a mortar whose armor has split into three long blades that spread at the mouth, with fire between them.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from parts.CataclysmMortar import (FLOOR, LEAN, at, bar, barrel, bearing, block, bolt, cheek, chunk, collar, drum, hose, leaning, lining, made,
                                   mouth, ram, ring_of, underside)
from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
COLORS = ("#6d7c2a", "#b52f1f", "#e2c434", "#191a18", "#8f9288")
PAINTS = {
    "Primary": "#71822b",
    "Secondary": "#bb2f1e",
    "Accent": "#e2c434",
    "Hardware": "#1b1c19",
    "Detail": "#a3a69c",
    "Void": "#060606",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd21e"
# How much of that yellow is left where the fire is orange.
ORANGE = (1.0, 0.11, 0.25)
HOT = set()
PLAIN = 10500
V = Vector
BLADES = (30, 150, 270)
RIFTS = (90, 210, 330)


def polar(a, r, y):
    """A place around the pipe: a degrees around it, r from its axis, y along it."""
    a = math.radians(a)
    return V((math.cos(a) * r, y, math.sin(a) * r))


def foot(k, o):
    """A round foot with three vents that the fire shows through, one under each rift."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.2), 7.2, 18, 0.2)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -9.0), 7.3, 18, 0.04)
    drum(k, "Hardware", (0, 0, -9.1), (0, 0, FLOOR), 6.6, 18, 0.15)
    for i in range(9):
        a0, a1 = TAU * (i + 0.05) / 9, TAU * (i + 0.95) / 9
        turns = [a0, (a0 + a1) / 2, a1]
        outline = [(math.cos(a) * 7.7, math.sin(a) * 7.7) for a in turns] + [(math.cos(a) * 5.5, math.sin(a) * 5.5) for a in turns[::-1]]
        k.slab("Primary", Matrix.Translation((0, 0, -9.1)), outline, 1.05, 0.22)
        m = (a0 + a1) / 2
        u, w = V((math.cos(m), math.sin(m), 0)), V((-math.sin(m), math.cos(m), 0))
        k.loft("Secondary" if i % 3 else "Accent", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((5.9, -0.8), (7.15, -1.1), (7.15, 1.1), (5.9, 0.8))] for z in (-8.15, -7.8)])
        for e in (-0.6, 0.6):
            bolt(o, u * 6.6 + w * e + V((0, 0, -7.8)), (0, 0, 1), 0.2, "Hardware")
        v = V((math.cos(a0 - TAU * 0.05 / 9), math.sin(a0 - TAU * 0.05 / 9), 0))
        q = V((-v.y, v.x, 0))
        k.loft("Detail", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((5.3, -0.3), (7.8, -0.4), (7.8, 0.4), (5.3, 0.3))] for z in (-8.7, -7.9)])
        bolt(o, v * 7.2 + V((0, 0, -7.9)), (0, 0, 1), 0.2, "Accent")
    for a in (30, 150, 270):
        a = math.radians(a)
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Secondary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.3, -0.9), (5.0, -1.7), (5.0, 1.7), (2.3, 0.9))] for z in (-8.65, -8.15)])
        k.loft("Primary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.9, -0.6), (4.5, -0.95), (4.5, 0.95), (2.9, 0.6))] for z in (-8.2, -7.9)])
        for d, e in ((2.7, -0.75), (2.7, 0.75), (4.7, -1.3), (4.7, 1.3)):
            bolt(o, u * d + w * e + V((0, 0, -8.15)), (0, 0, 1), 0.18, "Detail")
    for a in (90, 210, 330):
        a = math.radians(a)
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Glow", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.0, -0.8), (5.0, -1.6), (5.0, 1.6), (2.0, 0.8))] for z in (-8.65, -8.3)])
        for d in (2.5, 3.4, 4.3):
            k.loft("Hardware", FLAT, [[tuple(u * (d + x) + w * e + V((0, 0, z))) for x, e in ((-0.22, -1.8), (0.22, -1.8), (0.22, 1.8), (-0.22, 1.8))] for z in (-8.4, -7.95)])
            for e in (-1.55, 1.55):
                bolt(o, u * d + w * e + V((0, 0, -7.95)), (0, 0, 1), 0.16, "Detail")


def pipe_(k, o):
    with leaning(k, o):
        barrel(k, -15.0, 2.6, 2.15)
        mouth(k, o, 2.6, 2.15, 3.25, "Accent")
        collar(k, "Hardware", -2.0, -1.45, 2.5, 3.4, 14)
        # The fire inside, seen between black ribs.
        collar(k, "Glow", -9.2, -2.0, 2.45, 2.85, 14, 0.04)
        for i in range(9):
            a = 40 * i + 10
            k.loft("Hardware", FLAT, [[tuple(polar(a + d, r, y)) for r, d in ((2.65, -8), (3.05, -5.5), (3.05, 5.5), (2.65, 8))] for y in (-9.2, -2.0)])
        for y in (-6.9, -4.3):
            collar(k, "Hardware", y - 0.3, y + 0.3, 2.6, 3.4, 14, 0.1)
        # The ring that the blades grow from.
        collar(k, "Primary", -10.0, -8.6, 2.5, 3.75, 14, 0.25)
        collar(k, "Accent", -9.55, -9.05, 3.4, 3.95, 14, 0.08)
        ring_of(o, (0, -8.6, 0), (0, 1, 0), 3.25, 12, 0.17, "Hardware")
        # The yoke and the breech.
        collar(k, "Hardware", -12.4, -10.0, 2.4, 3.2, 14, 0.2)
        collar(k, "Secondary", -11.7, -11.1, 3.0, 3.5, 14, 0.1)
        drum(k, "Primary", (0, -15.2, 0), (0, -12.3, 0), 3.3, 14, 0.4)
        for y in (-14.5, -13.0):
            collar(k, "Hardware", y - 0.22, y + 0.22, 3.1, 3.55, 14, 0.06)
        collar(k, "Glow", -13.9, -13.6, 3.1, 3.42, 14, 0.03)
        for a in range(0, 360, 45):
            e, t = across(math.radians(a))
            k.slab("Secondary", face(e * 3.25 + yv(-13.75), t, Y, e), box(-0.45, -0.55, 0.45, 0.55, 0.15), 0.42, 0.1)
            for y in (-14.0, -13.5):
                bolt(o, e * 3.67 + yv(y), e, 0.14, "Detail")
        drum(k, "Hardware", (0, -15.9, 0), (0, -15.1, 0), 2.4, 10, 0.25)
        drum(k, "Accent", (0, -16.3, 0), (0, -15.85, 0), 1.2, 8, 0.12)
        ring_of(o, (0, -15.9, 0), (0, -1, 0), 1.85, 8, 0.18, "Detail")


# Along each blade: where, how far out its middle is, and half its width in degrees.
LINE = [(-9.6, 3.3, 30), (-8.3, 3.8, 40), (-5.8, 3.6, 36), (-3.4, 3.8, 29), (-1.8, 4.4, 23), (-0.8, 4.8, 13), (-0.1, 4.95, 2)]


def flame(k, a, start, end, out, wide, hot):
    """One tongue of fire that leaves the pipe, sways and ends in a point. A hot one is yellow."""
    way = [(start, 2.8, 0, 0.7), (start + (end - start) * 0.34, out - 0.7, 6, 1.0), (start + (end - start) * 0.67, out - 0.55, -4, 0.62), (end, out, 4, 0.05)]
    rings = []
    for y, r, sway, m in way:
        mid = polar(a + sway, r, y)
        side_, up = polar(a + sway + 90, 1, 0), polar(a + sway, 1, 0)
        w = wide * m
        rings.append([tuple(mid + side_ * w), tuple(mid + up * 0.24), tuple(mid - side_ * w), tuple(mid - up * 0.24)])
    k.loft("Glow", FLAT, rings)
    if hot:
        HOT.update(place(LEAN @ V(p)) for ring_ in rings for p in ring_)


def place(p):
    return tuple(round(c, 1) for c in p)


def tone(point, _normal):
    """The light is yellow in the hot tongues and orange everywhere else."""
    return (1.0, 1.0, 1.0) if place(point) in HOT else ORANGE


SHADES = {"Glow": tone}


def blades(k, o):
    with leaning(k, o):
        for a in BLADES:

            def shell_(ch, stations, share, lo, hi):
                rings = []
                for y, r, half in stations:
                    wide = half * share
                    turns = (-wide, -wide * 0.4, wide * 0.4, wide)
                    rings.append([tuple(polar(a + d, r + lo, y)) for d in turns] + [tuple(polar(a + d, r + hi, y)) for d in turns[::-1]])
                k.loft(ch, FLAT, rings)

            shell_("Primary", LINE, 1.0, -0.4, 0.45)
            # A red second layer in two broken pieces, with fire in the break.
            shell_("Secondary", LINE[1:3] + [(-5.0, 3.64, 34)], 0.62, 0.3, 0.85)
            shell_("Secondary", [(-4.0, 3.74, 32)] + LINE[3:5] + [(-1.1, 4.6, 17)], 0.62, 0.3, 0.85)
            shell_("Glow", [(-5.1, 3.63, 34), (-3.9, 3.74, 32)], 0.56, 0.28, 0.62)
            # A black spine on top, and a yellow cutting edge on both sides.
            pipe(k, "Hardware", [polar(a, r + 0.95, y) for y, r, _ in LINE[1:-2]], 0.34, 4, 1)
            for s in (-1, 1):
                pipe(k, "Accent", [polar(a + s * half, r, y) for y, r, half in LINE], 0.3, 4, 1)
            drum(k, "Accent", polar(a, 4.8, -0.95), polar(a, 5.35, -0.75), 0.55, 8, 0.12)
            for y, r, half in (LINE[1], LINE[2], LINE[3], LINE[4]):
                for s in (-1, 1):
                    p = polar(a + s * half * 0.78, r + 0.45, y)
                    bolt(o, p, polar(a + s * half * 0.78, 1, 0), 0.22, "Detail")
                bolt(o, polar(a, r + 1.2, y), polar(a, 1, 0), 0.18, "Accent")
            # Struts that have pushed the blade open.
            for y, r in ((-6.3, 3.35), (-2.7, 3.7)):
                drum(k, "Detail", polar(a, 2.8, y - 0.7), polar(a, r, y), 0.4, 8, 0.08)
                drum(k, "Hardware", polar(a, 2.75, y - 0.75), polar(a, 3.25, y - 0.4), 0.65, 8, 0.1)
        # Tongues of fire in the three rifts: orange ones with gaps between them, and a yellow tongue lying on each.
        for a in RIFTS:
            for turn, start, end, out, wide in ((0, -8.6, -0.5, 4.45, 0.66), (-21, -8.6, -3.4, 3.95, 0.45), (21, -8.6, -2.2, 4.05, 0.45)):
                flame(k, a + turn, start, end, out, wide, 0.0)
                flame(k, a + turn, start + 0.3, start + (end - start) * 0.72, out + 0.28, wide * 0.68, 1.0)


def magazine(k, o):
    """A drum of five shells behind the pipe, the feed."""
    z = 6.0
    with leaning(k, o):
        block(k, "Hardware", -1.5, 1.5, -14.4, -10.2, 2.9, 3.9, 0.3)
        drum(k, "Detail", (0, -15.6, z), (0, -8.9, z), 0.7, 8, 0.1)
        for y0, y1 in ((-15.0, -13.9), (-11.0, -10.0)):
            drum(k, "Primary", (0, y0, z), (0, y1, z), 2.75, 12, 0.28)
            drum(k, "Accent", (0, (y0 + y1) / 2 - 0.16, z), (0, (y0 + y1) / 2 + 0.16, z), 2.92, 12, 0.06)
        for i in range(5):
            a = TAU * i / 5 + TAU / 4
            x, h = math.cos(a) * 1.9, z + math.sin(a) * 1.9
            drum(k, "Hardware", (x, -15.4, h), (x, -9.6, h), 0.8, 8, 0.15)
            drum(k, "Detail", (x, -12.9, h), (x, -12.0, h), 0.94, 8, 0.1)
            spun(k, "Secondary", (x, -9.95, h), (x, -7.5, h), [(0, 0.85), (0.3, 0.92), (0.7, 0.62), (1, 0.1)], 8)
            drum(k, "Glow", (x, -9.3, h), (x, -8.95, h), 0.98, 8, 0.04)
            drum(k, "Accent", (x, -15.75, h), (x, -15.3, h), 0.55, 6, 0.1)
        drum(k, "Accent", (0, -9.1, z), (0, -8.5, z), 0.95, 6, 0.15)
        ring_of(o, (0, -15.0, z), (0, -1, 0), 2.3, 8, 0.18, "Detail")
        ring_of(o, (0, -10.0, z), (0, 1, 0), 0.95, 6, 0.14, "Detail")


def cradle(k, o):
    pivot = at(-11.4)
    lining(k, o, [(-3.6, -7.8), (3.6, -7.8), (1.9, -3.4), (-2.6, -3.4)], "Primary", "Accent")
    for s in (1, -1):
        bearing(k, o, s, pivot.y, pivot.z, 2.3, 2.9, "Accent", "Primary")
    cheek(k, o, [(-4.8, -8.6), (4.8, -8.6), (3.9, -6.6), (2.2, -4.6), (1.5, -0.7), (0.9, -0.1), (-1.4, -0.1), (-2.1, -0.9), (-4.4, -6.4)], pivot, "Secondary", "Primary")
    for s in (1, -1):
        # A ram from the front of the foot and a fire pipe up to the breech.
        ram(k, o, (s * 1.8, 4.5, -7.8), at(-9.4, -3.35, s * 1.8), 0.7, foot=False)
        hose(k, o, [(s * 3.4, -5.2, -8.4), (s * 3.3, -6.2, -5.8), (s * 2.7, -5.4, -3.6), at(-12.8, 2.6, s * 1.9)], 0.5, "Detail", 2.2)
        drum(k, "Accent", (s * 3.4, -5.2, -8.8), (s * 3.4, -5.2, -7.7), 0.95, 8)


def embers(k, o):
    dice = random.Random(33)
    with leaning(k, o):
        for y, a, r, size in (
            (-3.4, 90, 5.5, 0.75), (-4.8, 66, 5.5, 0.9), (-3.0, 214, 6.0, 0.95), (-1.4, 332, 5.6, 0.85),
            (-6.0, 318, 6.1, 1.0), (-6.8, 222, 6.0, 0.8),
        ):
            chunk(k, o, y, a, r, size, dice, "Hardware", "Secondary")


def build():
    b, k, o = made("CataclysmMortar3", PAINTS)
    foot(k, o)
    underside(k, o, "Primary", "Secondary")
    pipe_(k, o)
    blades(k, o)
    magazine(k, o)
    cradle(k, o)
    embers(k, o)
    return b
