"""Three Banners: three barrels under long red war banners, held up by four bone talon legs.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordMortar import FLOOR, at, bar, barrel, bearing, block, bolt, collar, drum, horn, hose, leaning, made, mouth, plate, ram, ring_of

GRADE = "Warlord"
COLORS = ("#a11c2c", "#d3c29c", "#c99a3e", "#17181b", "#8b8f99")
PAINTS = {
    "Primary": "#a11c2c",
    "Secondary": "#d3c29c",
    "Ivory": "#e9dec2",
    "Accent": "#c99a3e",
    "Hardware": "#19181c",
    "Detail": "#8b8f99",
    "Void": "#060607",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff4fa0"
PLAIN = 10500
V = Vector
TUBES = (-3.5, 0.0, 3.5)


def foot(k, o):
    """A round foot: black below, a lit seam, a bone rim with red plates and a crown of gold spikes."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.2), 7.2, 20, 0.2)
    drum(k, "Hardware", (0, 0, -10), (0, 0, -9.7), 2.4, 10, 0.08)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -9.0), 7.35, 20, 0.04)
    drum(k, "Secondary", (0, 0, -9.12), (0, 0, FLOOR), 7.6, 24, 0.2)
    drum(k, "Hardware", (0, 0, FLOOR - 0.1), (0, 0, -8.2), 5.6, 20, 0.12)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        outline = [(5.0, -0.9), (7.2, -1.9), (7.2, 1.9), (5.0, 0.9)]
        k.loft("Primary", FLAT, [[tuple(u * d * m + w * e * m + V((0, 0, z))) for d, e in outline] for z, m in ((-8.55, 1.0), (-7.9, 1.0))])
        # Ribs on the floor of the ring.
        k.loft("Detail", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.4, -0.3), (5.4, -0.45), (5.4, 0.45), (2.4, 0.3))] for z in (-8.3, -7.95)])
        k.loft("Hardware", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((5.6, -0.5), (6.5, -0.8), (6.5, 0.8), (5.6, 0.5))] for z in (-8.0, -7.65)])
        for e in (-1.35, 1.35):
            bolt(o, u * 6.8 + w * e * 0.95 + V((0, 0, -7.9)), (0, 0, 1), 0.2, "Accent")
        bolt(o, u * 6.05 + V((0, 0, -7.65)), (0, 0, 1), 0.3, "Detail")
        # A spike between two plates.
        b = a + TAU / 16
        v = V((math.cos(b), math.sin(b), 0))
        spun(k, "Accent", v * 6.7 + V((0, 0, -8.6)), v * 7.3 + V((0, 0, -6.9)), [(0, 0.55), (0.25, 0.55), (1, 0.05)], 6)
    drum(k, "Secondary", (0, 0, -8.35), (0, 0, -7.75), 2.6, 12, 0.15)
    drum(k, "Accent", (0, 0, -7.85), (0, 0, -7.45), 1.2, 8, 0.12)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Primary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.0, -0.45), (6.6, -0.9), (6.6, 0.9), (2.0, 0.45))] for z in (-9.96, -9.78)])


def legs(k, o):
    """Four bone legs with talons that hold the bearings."""
    hub = at(-9.6)
    for s in (-1, 1):
        for f in (-1, 1):
            base, knee, top = V((s * 5.2, f * 4.6, -8.0)), V((s * 6.5, f * 4.7 + 0.2, -4.6)), V((s * 6.4, hub.y + f * 1.0, hub.z - 0.8))
            horn(k, [base, V((s * 6.2, f * 5.2, -6.4)), knee], [1.05, 0.9], "Secondary", 7, bands=(0.55,), band="Hardware")
            horn(k, [knee, V((s * 6.55, hub.y + f * 2.9 + 0.2, -2.2)), top], [1.0, 0.75], "Secondary", 7, bands=(0.5,), band="Hardware")
            # A gold knuckle at the knee and a band on each bone.
            drum(k, "Accent", knee - V((0, 0, 0.55)), knee + V((0, 0, 0.55)), 1.12, 8, 0.2)
            bolt(o, knee + V((s * 1.1, 0, 0)), (s, 0, 0), 0.4, "Detail")
            drum(k, "Accent", base + V((0, 0, -0.3)), base + V((s * 0.2, f * 0.1, 0.55)), 1.4, 8, 0.15)
            # Three talons that grip the ring.
            out = V((s * 0.75, f * 0.66, 0)).normalized()
            w = V((-out.y, out.x, 0))
            for e in (-1, 0, 1):
                root = base + w * e * 0.8 + out * 0.4
                horn(k, [root, root + out * 0.9 + w * e * 0.3 + V((0, 0, 0.3)), root + out * 1.45 + w * e * 0.45 + V((0, 0, -0.75))], [0.42, 0.05], "Ivory", 5, smooth=2)
        bearing(k, o, s, hub.y, hub.z, 2.0, 5.0)


def guns(k, o):
    with leaning(k, o):
        for x in TUBES:
            barrel(k, o, x, -14.2, 1.55, 1.25, 12, 6.0)
            mouth(k, o, x, 1.55, 1.25, 1.73)
            collar(k, "Detail", x, -2.3, -1.75, 1.45, 1.72)
            collar(k, "Glow", x, -8.7, -8.2, 1.45, 1.66, 10, 0.05)
            drum(k, "Secondary", (x, -14.8, 0), (x, -13.8, 0), 1.68, 10, 0.25)
            drum(k, "Hardware", (x, -15.6, 0), (x, -14.7, 0), 1.05, 8, 0.2)
            drum(k, "Accent", (x, -16.2, 0), (x, -15.5, 0), 0.6, 6, 0.12)
            ring_of(o, (x, -14.8, 0), (0, -1, 0), 1.3, 8, 0.15, "Detail")
            for y in (-11.6, -5.2):
                collar(o, "Accent", x, y, y + 0.35, 1.45, 1.68, 16, 0.08)
            # A red shield on the front of each barrel, with vents in it.
            k.loft("Primary", FLAT, [[(x + u, y, z) for u, z in ((-1.3, -1.45), (1.3, -1.45), (0.8, -2.35), (-0.8, -2.35))] for y in (-12.9, -9.2)])
            k.loft("Accent", FLAT, [[(x + u, y, z) for u, z in ((-1.0, -1.6), (1.0, -1.6), (0.65, -2.55), (-0.65, -2.55))] for y in (-9.4, -8.8)])
            for i in range(3):
                block(k, "Hardware", x - 0.6, x + 0.6, -12.3 + i * 0.95, -11.8 + i * 0.95, -2.55, -2.2)
            for y in (-12.6, -9.6):
                for u in (-0.6, 0.6):
                    bolt(o, (x + u, y, -2.35), (0, 0, -1), 0.17)
        # Saddle bands across all three, above and below the bores.
        for y0, y1 in ((-13.7, -12.9), (-4.9, -4.0)):
            for z in (-1, 1):
                block(k, "Hardware", -5.3, 5.3, y0, y1, z * 1.45, z * 2.0, 0.2)
                for x in (-5.0, -1.75, 1.75, 5.0):
                    bolt(k, (x, (y0 + y1) / 2, z * 2.0), (0, 0, z), 0.28)
            for s in (-1, 1):
                block(k, "Secondary", s * 4.7, s * 5.55, y0 - 0.1, y1 + 0.1, -1.7, 1.7, 0.2)
                bolt(o, (s * 5.55, (y0 + y1) / 2, 0), (s, 0, 0), 0.3)
        # The yoke that the bearings turn.
        for z in (-1, 1):
            block(k, "Hardware", -5.6, 5.6, -10.8, -8.9, z * 1.4, z * 2.0, 0.3)
        for s in (-1, 1):
            block(k, "Hardware", s * 4.85, s * 5.9, -11.2, -8.0, -1.6, 1.6, 0.35)
            for y in (-7.0, -6.0):
                bar(k, "Accent", (s * 5.0, -13.0, y + 6.6), (s * 5.0, -4.4, y + 6.6), 0.24, 4)


def banner(k, o, x, lift, long):
    """A war banner blade on the back of a barrel, seen from the side. `long` moves its tip toward the sky."""
    top = [(-17.2, 3.3), (-13.6, 3.0), (-10.6, 4.4 + lift), (-8.0, 3.2), (-4.6 + long * 0.4, 3.9 + lift), (long, 3.0 + lift * 0.3)]
    under = [(long - 2.6, 2.2), (-5.2, 2.0), (-6.4, 1.4), (-12.6, 1.4), (-14.4, 2.2)]
    outline = top + under
    for s in (-1, 1):
        plate(k, "Primary", outline, x, x + s * 0.45, 0.12)
        # A gold emblem with a lit stone, and a second layer toward the tail.
        plate(k, "Accent", [(-11.8, 2.6), (-10.4, 3.7 + lift), (-9.0, 2.6), (-10.4, 1.7)], x + s * 0.4, x + s * 0.68, 0.1)
        plate(k, "Glow", [(-11.0, 2.6), (-10.4, 3.1 + lift), (-9.8, 2.6), (-10.4, 2.15)], x + s * 0.6, x + s * 0.82, 0.05)
        plate(k, "Hardware", [(-7.6, 2.25), (-3.8, 2.6), (long - 2.8, 2.9), (-4.6, 3.1), (-7.6, 2.8)], x + s * 0.4, x + s * 0.64, 0.08)
        for y, z in ((-13.4, 2.3), (-7.4, 1.95), (-4.8, 2.45), (long - 2.3, 2.75)):
            bolt(o, (x + s * 0.5, y, z), (s, 0, 0), 0.2)
    pipe(k, "Accent", [(x, y, z) for y, z in top], 0.34, 4, 1)
    pipe(k, "Accent", [(x, y, z) for y, z in [top[-1], *under, top[0]]], 0.2, 4, 1)
    for y in (-12.0, -6.6):
        block(k, "Secondary", x - 0.75, x + 0.75, y - 0.5, y + 0.5, 1.35, 2.0, 0.15)
        for s in (-1, 1):
            bolt(o, (x + s * 0.75, y, 1.7), (s, 0, 0), 0.2)


def mount(k, o):
    with leaning(k, o):
        for x in TUBES:
            banner(k, o, x, 0.3 if x == 0 else 0.0, -0.2 if x == 0 else -2.4)
    for s in (-1, 1):
        ram(k, o, (s * 1.75, 5.0, -7.7), at(-9.8, -1.8, s * 1.75), 0.66)
        block(k, "Secondary", s * 0.8, s * 2.7, 4.3, 5.7, -8.3, -7.6, 0.25)
        hose(k, o, [at(-14.6, -0.6, s * 1.75), (s * 1.9, -4.6, -5.6), (s * 2.6, -4.6, -7.0), (s * 2.9, -4.2, -8.0)], 0.34)
    ram(k, o, (0, -2.8, -7.7), at(-13.2, -1.8), 0.85)
    block(k, "Secondary", -1.6, 1.6, -3.8, -1.8, -8.3, -7.6, 0.3)


def build():
    b, k, o = made("WarlordMortar2", PAINTS)
    foot(k, o)
    legs(k, o)
    guns(k, o)
    mount(k, o)
    return b
