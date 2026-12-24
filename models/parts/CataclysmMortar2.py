"""Second Tremor: a mortar that is a pile driver, with a heavy ram block on two rails behind its armored pipe.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from parts.CataclysmMortar import (FLOOR, LEAN, at, bar, barrel, bearing, block, bolt, cheek, collar, drum, hose, leaning, made, mouth, ram,
                                   ring_of, chunk, underside)
from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
COLORS = ("#c2471f", "#4a3b45", "#e0b04a", "#19171b", "#9a949c")
PAINTS = {
    "Primary": "#c2471f",
    "Secondary": "#54424f",
    "Accent": "#e0b04a",
    "Hardware": "#1b181d",
    "Detail": "#aaa4ac",
    "Void": "#060506",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff7a0a"
PLAIN = 10500
V = Vector


def foot(k, o):
    """An eight-sided striking plate with four anchor shoes and glowing cracks from the last blow."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.2), 7.0, 16, 0.2)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -8.95), 7.15, 8, 0.04)
    drum(k, "Secondary", (0, 0, -9.05), (0, 0, FLOOR), 7.4, 8, 0.15)
    for i in range(8):
        a = TAU * i / 8
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Primary" if i % 2 else "Secondary", FLAT, [[tuple(u * d * m + w * e * m + V((0, 0, z))) for d, e in ((4.9, -1.5), (6.9, -2.25), (6.9, 2.25), (4.9, 1.5))] for z, m in ((-8.6, 1.0), (-8.05, 1.0), (-7.85, 0.97))])
        for e in (-1.4, 1.4):
            bolt(o, u * 6.35 + w * e + V((0, 0, -7.85)), (0, 0, 1), 0.22, "Accent")
        # A glowing crack toward the middle, under a clamp.
        b = a + TAU / 16
        v, q = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0))
        zig = [(2.2, 0.0), (3.4, 0.45), (4.3, -0.25), (5.6, 0.3), (6.9, 0.0)]
        k.loft("Glow", FLAT, [[tuple(v * d + q * (e + s) + V((0, 0, z))) for s, z in ((-0.18, -8.6), (0.18, -8.6), (0.18, -8.28), (-0.18, -8.28))] for d, e in zig])
        k.loft("Hardware", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((5.9, -0.6), (7.6, -0.7), (7.6, 0.7), (5.9, 0.6))] for z in (-8.5, -7.9)])
        bolt(o, v * 7.0 + V((0, 0, -7.9)), (0, 0, 1), 0.25, "Detail")
    # Four anchor shoes at the corners.
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Primary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e, z in ((r, -h, -9.78), (r, h, -9.78), (r, h, top), (r, -h, top))] for r, h, top in ((6.2, 1.5, -7.5), (7.9, 1.4, -8.2), (8.9, 0.6, -9.3))])
        k.loft("Accent", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e, z in ((r, -0.35, t - 0.05), (r, 0.35, t - 0.05), (r, 0.35, t + 0.3), (r, -0.35, t + 0.3))] for r, t in ((6.3, -7.53), (7.9, -8.2), (8.6, -9.0))])
        for e in (-0.85, 0.85):
            bolt(o, u * 7.0 + w * e + V((0, 0, -7.85)), (0, 0, 1), 0.25, "Detail")


def pipe_(k, o):
    with leaning(k, o):
        barrel(k, -15.0, 2.7, 2.15, sides=8)
        mouth(k, o, 2.7, 2.15, 3.55, "Primary", 8, 1.7)
        collar(k, "Accent", -2.3, -1.65, 2.5, 3.75, 8)
        # A core of light, shown in the gaps between broken sleeves of armor.
        collar(k, "Glow", -9.4, -2.2, 2.5, 2.9, 8, 0.04)
        for y0, y1, ch in ((-4.4, -2.8, "Secondary"), (-7.6, -5.4, "Primary"), (-10.0, -8.5, "Secondary")):
            for i in range(8):
                a = TAU * (i + 0.5) / 8
                e, t = across(a)
                lo, hi = (y0 + (0.5 if i % 3 == 0 else 0)), (y1 - (0.45 if i % 3 == 1 else 0))
                k.loft(ch, FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((2.75, -1.02), (3.35, -0.9), (3.35, 0.9), (2.75, 1.02))] for y in (lo, hi)])
                bolt(o, e * 3.35 + yv(lo + 0.35), e, 0.2, "Detail")
                bolt(o, e * 3.35 + yv(hi - 0.35), e, 0.2, "Detail")
        for i in range(8):
            e, t = across(TAU * i / 8)
            k.loft("Hardware", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((2.7, -0.34), (3.12, -0.24), (3.12, 0.24), (2.7, 0.34))] for y in (-10.2, -2.2)])
        # The yoke in the two bearings.
        collar(k, "Hardware", -12.4, -10.3, 2.5, 3.35, 8, 0.2)
        collar(k, "Accent", -11.7, -11.1, 3.1, 3.6, 8, 0.1)
        # The breech: a fat drum with ribs and a striking cap.
        drum(k, "Primary", (0, -15.2, 0), (0, -12.4, 0), 3.35, 12, 0.4)
        for y in (-14.5, -13.1):
            collar(k, "Hardware", y - 0.22, y + 0.22, 3.1, 3.6, 12, 0.06)
        for i in range(6):
            e, t = across(TAU * i / 6)
            k.slab("Accent", face(e * 3.3 + yv(-13.8), t, Y, e), box(-0.55, -0.42, 0.55, 0.42, 0.12), 0.36, 0.08)
            for x in (-0.25, 0.25):
                bolt(o, e * 3.66 + t * x + yv(-13.8), e, 0.14, "Hardware")
        drum(k, "Secondary", (0, -15.8, 0), (0, -15.1, 0), 2.6, 10, 0.25)
        drum(k, "Detail", (0, -16.2, 0), (0, -15.75, 0), 1.3, 8, 0.12)
        ring_of(o, (0, -15.8, 0), (0, -1, 0), 1.95, 8, 0.18, "Accent")


def rails(k, o):
    """Two rails behind the pipe, their clamps, the striker and its big spring."""
    with leaning(k, o):
        for s in (1, -1):
            x = s * 3.55
            block(k, "Detail", x - 0.45, x + 0.45, -15.2, -1.3, 4.0, 5.2, 0.14)
            block(k, "Hardware", x - 0.2, x + 0.2, -15.0, -1.5, 5.1, 5.5)
            for y in [-14.6 + 0.85 * i for i in range(16)]:
                block(k, "Hardware", x + s * 0.4, x + s * 0.68, y, y + 0.36, 4.25, 4.95)
            for y0, y1 in ((-15.6, -14.5), (-2.0, -1.0)):
                block(k, "Accent", x - 0.75, x + 0.75, y0, y1, 3.6, 5.85, 0.2)
                bolt(o, (x, (y0 + y1) / 2, 5.85), (0, 0, 1), 0.3, "Hardware")
        # Three brackets that carry the rails on the pipe.
        for y, deep in ((-14.0, 3.1), (-9.9, 3.0), (-2.0, 2.7)):
            block(k, "Secondary", -4.1, 4.1, y - 0.45, y + 0.45, 3.3, 4.1, 0.2)
            for s in (-1, 1):
                block(k, "Hardware", s * 0.8, s * 2.0, y - 0.35, y + 0.35, deep - 0.6, 3.4)
                bolt(o, (s * 4.1, y, 3.7), (s, 0, 0), 0.25, "Detail")
                bolt(o, (s * 2.6, y - 0.45, 3.7), (0, -1, 0), 0.22, "Accent")
        # The ram block.
        block(k, "Primary", -5.0, 5.0, -8.6, -4.6, 5.2, 7.9, 0.65)
        block(k, "Secondary", -3.6, 3.6, -8.3, -4.9, 7.8, 8.35, 0.45)
        for x in (-2.2, 0, 2.2):
            block(k, "Accent", x - 0.5, x + 0.5, -7.9, -5.3, 8.25, 8.65, 0.18)
            for y in (-7.45, -5.75):
                bolt(o, (x, y, 8.65), (0, 0, 1), 0.2, "Hardware")
        for y in (-7.4, -5.8):
            block(k, "Glow", -5.12, 5.12, y - 0.18, y + 0.18, 5.9, 6.5)
        for y in (-8.6, -4.6):
            out = -1 if y < -6 else 1
            block(k, "Hardware", -3.0, 3.0, y + out * 0.45, y - out * 0.1, 5.6, 7.3, 0.2)
            for x in (-2.4, -0.8, 0.8, 2.4):
                bolt(o, (x, y + out * 0.45, 6.45), (0, out, 0), 0.24, "Detail")
        for s in (-1, 1):
            block(k, "Hardware", s * 4.8, s * 5.4, -7.5, -5.7, 6.75, 7.6, 0.2)
            for y in (-7.0, -6.2):
                bolt(o, (s * 5.4, y, 7.2), (s, 0, 0), 0.25, "Accent")
            for y in (-8.0, -5.2):
                block(k, "Secondary", s * 2.8, s * 4.75, y - 0.65, y + 0.65, 3.55, 5.55, 0.2)
                bolt(o, (s * 4.75, y, 4.6), (s, 0, 0), 0.3, "Accent")
        # The striker rod and the spring that throws the block.
        drum(k, "Detail", (0, -13.9, 6.2), (0, -8.4, 6.2), 0.55, 8, 0.1)
        coil(k, "Hardware", (0, -13.6, 6.2), (0, -8.7, 6.2), 1.25, 5, 0.34, 4, 8)
        block(k, "Accent", -1.8, 1.8, -14.6, -13.5, 3.8, 7.5, 0.3)
        block(k, "Secondary", -1.7, 1.7, -9.1, -8.55, 5.0, 7.6, 0.2)
        for x in (-1.1, 1.1):
            for z in (4.5, 6.9):
                bolt(o, (x, -14.6, z), (0, -1, 0), 0.25, "Hardware")
        for s in (-1, 1):
            hose(k, o, [(s * 1.4, -4.4, 6.6), (s * 2.2, -3.0, 6.2), (s * 2.3, -2.4, 4.6), (s * 2.1, -2.6, 2.3)], 0.36, "Hardware", 2.0)


def cradle(k, o):
    pivot = at(-11.4)
    for s in (1, -1):
        bearing(k, o, s, pivot.y, pivot.z, 2.4, 3.0, "Accent", "Primary")
    cheek(k, o, [(-5.0, -8.6), (5.0, -8.6), (4.3, -6.6), (2.2, -5.2), (1.4, -1.0), (0.8, -0.4), (-1.5, -0.4), (-2.4, -1.8), (-4.8, -6.6)], pivot, "Secondary", "Primary")
    for s in (1, -1):
        ram(k, o, (s * 1.8, 4.6, -7.9), at(-8.9, -3.3, s * 1.8), 0.68)
        block(k, "Hardware", s * 0.8, s * 2.8, 3.8, 5.4, -8.6, -7.6, 0.25)


def shells(k, o):
    """Three shells in a rack at the front, the feed."""
    for x in (-2.7, 0.0, 2.7):
        a = V((x, 7.0, FLOOR))
        drum(k, "Hardware", a, a + V((0, 0, 0.7)), 0.75, 10, 0.1)
        spun(k, "Primary", a + V((0, 0, 0.6)), a + V((0, 0, 4.9)), [(0, 0.7), (0.15, 1.15), (0.55, 1.15), (0.82, 0.8), (1, 0.14)], 10)
        drum(k, "Glow", a + V((0, 0, 2.05)), a + V((0, 0, 2.45)), 1.22, 10, 0.05)
        drum(k, "Accent", a + V((0, 0, 1.2)), a + V((0, 0, 1.65)), 1.24, 10, 0.08)
        for i in range(4):
            e = V((math.cos(TAU * i / 4 + TAU / 8), math.sin(TAU * i / 4 + TAU / 8), 0))
            k.loft("Accent", FLAT, [[tuple(a + e * r + V((-e.y, e.x, 0)) * w + V((0, 0, z))) for r, z in ((0.4, 0.3), (1.3, 0.3), (1.15, 1.0), (0.6, 1.6))] for w in (-0.16, 0.16)])
    for z in (-5.6,):
        block(k, "Secondary", -4.2, 4.2, 5.2, 6.1, z, z + 0.55, 0.15)
        for x in (-4.0, 4.0):
            block(k, "Hardware", x - 0.35, x + 0.35, 5.3, 6.0, FLOOR - 0.1, z + 0.2, 0.12)
            bolt(o, (x, 5.65, z + 0.55), (0, 0, 1), 0.25, "Detail")
        for x in (-2.7, 0.0, 2.7):
            bolt(o, (x, 5.4, z + 0.55), (0, 0, 1), 0.2, "Accent")


def quake(k, o):
    dice = random.Random(21)
    with leaning(k, o):
        for y, a, r, size in (
            (-1.0, 180, 5.7, 0.95), (-3.8, 232, 6.2, 1.05), (-2.8, 286, 5.3, 0.85), (-4.6, 338, 6.3, 1.0),
            (-7.0, 265, 5.9, 0.85), (-2.6, 25, 6.0, 0.8), (-7.6, 196, 6.1, 0.7),
        ):
            chunk(k, o, y, a, r, size, dice, "Secondary" if a % 4 else "Primary", "Primary" if a % 4 else "Accent")


def build():
    b, k, o = made("CataclysmMortar2", PAINTS)
    foot(k, o)
    underside(k, o, "Secondary", "Primary")
    pipe_(k, o)
    rails(k, o)
    cradle(k, o)
    shells(k, o)
    quake(k, o)
    return b
