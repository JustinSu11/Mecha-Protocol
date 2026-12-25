"""Raid Bells: three black bell mouths on one round green body with ram horns, fed by a belt of shells from the floor.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordMortar import FLOOR, at, bar, bearing, block, bolt, collar, drum, horn, hose, leaning, made, plate, ram, rim, ring_of

GRADE = "Warlord"
COLORS = ("#2f6138", "#9d8434", "#d6c59c", "#17181b", "#8b8f99")
PAINTS = {
    "Primary": "#2f6138",
    "Secondary": "#9d8434",
    "Ivory": "#e6d9bc",
    "Accent": "#d9b154",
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
GLOW = "#5a5cff"
PLAIN = 10500
V = Vector
TUBES = (-3.5, 0.0, 3.5)
# The middle of the round body, the axis of which lies across.
CY, CZ = 1.37, 0.6


def out(deg):
    a = math.radians(deg)
    return V((0, math.cos(a), math.sin(a)))


def on(x, deg, r):
    return V((x, CY, CZ)) + out(deg) * r


def tile(x, deg, r):
    """A frame that lies on the round body: u goes across, v goes around."""
    n = out(deg)
    return frame(on(x, deg, r), (1, 0, 0), (0, n.z, -n.y))


def foot(k, o):
    """A foot shaped as a great cog: black below, olive teeth and green plates."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.2), 7.0, 18, 0.2)
    drum(k, "Hardware", (0, 0, -10), (0, 0, -9.7), 2.4, 10, 0.08)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -9.0), 6.7, 18, 0.04)
    drum(k, "Secondary", (0, 0, -9.15), (0, 0, FLOOR), 6.55, 20, 0.2)
    drum(k, "Hardware", (0, 0, FLOOR - 0.1), (0, 0, -8.2), 4.8, 16, 0.12)
    for i in range(12):
        a = TAU * i / 12 + 0.11
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        # A clamp over the rim: tapered to the outside, a green cap on top and a dark slot in its nose.
        rings = []
        for d, e, lo, hi, c in ((6.2, 1.0, -9.5, -8.3, 0.35), (7.0, 0.9, -9.6, -8.4, 0.4), (7.65, 0.55, -9.4, -8.9, 0.2)):
            sec = ((-e, lo), (e, lo), (e, hi - c), (e - c, hi), (-e + c, hi), (-e, hi - c))
            rings.append([tuple(u * d + w * a + V((0, 0, z))) for a, z in sec])
        k.loft("Secondary", FLAT, rings)
        cap = ((6.3, 0.55, -8.31), (7.0, 0.5, -8.4), (7.45, 0.32, -8.74))
        k.loft("Primary", FLAT, [[tuple(u * d + w * a + V((0, 0, z + h))) for a, h in ((-e, -0.1), (e, -0.1), (e - 0.12, 0.18), (-e + 0.12, 0.18))] for d, e, z in cap])
        k.loft("Hardware", FLAT, [[tuple(u * d + w * a + V((0, 0, z))) for a, z in ((-0.36, -9.27), (0.36, -9.27), (0.36, -9.05), (-0.36, -9.05))] for d in (7.3, 7.73)])
        bolt(o, u * 6.6 + V((0, 0, -8.12)), (0, 0, 1), 0.22, "Accent")
    for i in range(8):
        a0, a1 = TAU * (i + 0.07) / 8, TAU * (i + 0.93) / 8
        turns = [a0, (a0 + a1) / 2, a1]
        outline = [(math.cos(a) * 6.2, math.sin(a) * 6.2) for a in turns] + [(math.cos(a) * 4.9, math.sin(a) * 4.9) for a in turns[::-1]]
        k.slab("Primary", Matrix.Translation((0, 0, -8.6)), outline, 0.6, 0.15)
        for a in (a0 + 0.12, a1 - 0.12):
            bolt(o, (math.cos(a) * 5.55, math.sin(a) * 5.55, -8.0), (0, 0, 1), 0.24, "Detail")
        m = TAU * i / 8
        u, w = V((math.cos(m), math.sin(m), 0)), V((-math.sin(m), math.cos(m), 0))
        k.loft("Detail", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((1.6, -0.3), (4.6, -0.4), (4.6, 0.4), (1.6, 0.3))] for z in (-8.3, -7.95)])
    drum(k, "Secondary", (0, 0, -8.35), (0, 0, -7.75), 1.9, 10, 0.15)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft("Secondary", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.5, -0.5), (6.4, -0.9), (6.4, 0.9), (2.5, 0.5))] for z in (-9.96, -9.75)])


def body(k, o):
    spun(k, "Primary", (-5.85, CY, CZ), (5.85, CY, CZ), [(0, 3.4), (0.04, 4.0), (0.96, 4.0), (1, 3.4)], 20)
    # Heavy olive rings around it, between the bells.
    for x in (-5.3, -1.75, 1.75, 5.3):
        wide = 0.42 if abs(x) > 3 else 0.3
        spun(k, "Secondary", (x - wide, CY, CZ), (x + wide, CY, CZ), [(0, 3.9), (0.001, 4.4), (0.999, 4.4), (1, 3.9)], 16)
        for deg in range(20, 381, 40):
            bolt(o, on(x, deg, 4.4), out(deg), 0.24, "Detail")
    # A lit groove in the middle of each outer bay.
    for x in (-3.5, 3.5):
        spun(k, "Glow", (x - 0.18, CY, CZ), (x + 0.18, CY, CZ), [(0, 4.08), (1, 4.08)], 14)
    # Armor tiles with hatches on the back, the belly and the front.
    for x in (-3.55, 0.0, 3.55):
        for deg in (180, 240, 320):
            w = 2.3 if x == 0 else 2.5
            k.slab("Primary", tile(x, deg, 3.85), box(-w / 2, -1.5, w / 2, 1.5, 0.35), 0.7, 0.15)
            k.slab("Secondary" if deg in (240, 320) else "Detail", tile(x, deg, 4.45), box(-w / 4, -0.6, w / 4, 0.6), 0.25, 0.07)
            f = tile(x, deg, 4.55)
            for u in (-1, 1):
                for v in (-1, 1):
                    bolt(o, f @ V((u * (w / 2 - 0.35), v * 0.8, 0)), out(deg), 0.18, "Accent")


def scales(k, o):
    """Overlapping plates with gold trim on the front and the top of the drum, between the bells and the lower plates."""
    bays = ((0.0, 2.3), (2.78, 1.05), (4.22, 1.05))
    rows = [(deg, x, w, half, high) for deg, half, high in ((11, 1.2, 4.32), (37, 0.95, 4.52), (118, 1.25, 4.4)) for x, w in bays]
    for deg, x, w, half, high in rows:
        for s in (1, -1) if x else (1,):
            f = tile(s * x, deg, 3.8)
            # a gold frame and a raised green plate on it, both with few faces for the far model
            k.loft("Secondary", f, [[(u, v, h) for u, v in box(-w / 2, -half, w / 2, half)] for h in (0, high - 3.92)])
            k.loft("Primary", tile(s * x, deg, high - 0.2), [[(u, v, h) for u, v in box(-w / 2 + i, -half + i + 0.05, w / 2 - i, half - i - 0.05)] for i, h in ((0.18, 0), (0.3, 0.35))])
            g = tile(s * x, deg, high + 0.15)
            for v in (-half + 0.55, half - 0.55):
                bolt(o, g @ V((0, v, 0)), out(deg), 0.16, "Accent")


def bells(k, o):
    with leaning(k, o):
        for x in TUBES:
            with k.placed(Matrix.Translation((x, 0, 0))):
                tube(k, "Hardware", [(-5.6, 0.82), (-5.6, 1.04), (-3.2, 1.04), (-2.1, 1.14), (-1.1, 1.38), (-0.35, 1.74), (-0.3, 1.36), (-1.0, 1.04), (-2.1, 0.84), (-3.2, 0.8)], 12)
                # The lip, and the black inside.
                tube(k, "Accent", [(-0.45, 1.3), (-0.45, 1.66), (-0.3, 1.76), (-0.08, 1.76), (0, 1.66), (0, 1.36), (-0.1, 1.28)], 12)
                drum(k, "Void", (0, -5.0, 0), (0, -4.3, 0), 0.85, 10, 0.05)
            collar(k, "Glow", x, -4.55, -4.05, 0.95, 1.36, 10, 0.06)
            collar(k, "Secondary", x, -3.55, -3.05, 0.95, 1.36, 10)
            for i in range(8):
                a = TAU * i / 8 + 0.39
                bolt(o, (x + math.cos(a) * 1.34, -3.3, math.sin(a) * 1.34), (math.cos(a), 0, math.sin(a)), 0.17, "Accent")
        # A sight bar across the back of the necks.
        block(k, "Secondary", -4.6, 4.6, -3.55, -3.0, 1.35, 1.95, 0.15)
        for x in (-1.75, 1.75):
            block(k, "Hardware", x - 0.3, x + 0.3, -4.9, -3.15, 0.6, 1.75, 0.1)
            drum(o, "Accent", (x, -3.3, 1.8), (x, -3.3, 2.5), 0.4, 6, 0.1)


CHEEK = [(-4.6, -8.7), (6.2, -8.7), (4.6, -5.0), (3.9, 0.2), (2.8, 1.9), (0.0, 1.9), (-1.2, 0.2), (-3.4, -5.0)]


def cheeks(k, o):
    for s in (1, -1):
        plate(k, "Secondary", CHEEK, s * 5.95, s * 6.7, 0.16)
        rim(k, "Accent", CHEEK, s * 5.95, s * 6.7, 0.5, 0.32)
        plate(k, "Primary", [(-2.9, -7.6), (4.7, -7.6), (3.5, -4.9), (3.2, -2.4), (-0.6, -2.4), (-2.3, -4.9)], s * 6.6, s * 7.05, 0.15)
        plate(k, "Hardware", [(-1.4, -6.6), (3.4, -6.6), (2.7, -5.0), (-0.8, -5.0)], s * 7.0, s * 7.25, 0.06)
        for i in range(4):
            y = -0.55 + i * 0.85
            block(k, "Glow", s * 7.15, s * 7.35, y, y + 0.42, -6.3, -5.3)
        for y, z in ((-2.3, -7.2), (4.1, -7.2), (-1.7, -5.0), (3.1, -4.7), (2.7, -2.9), (-0.2, -2.9), (1.2, -3.8), (1.2, -7.15)):
            bolt(o, (s * 7.05, y, z), (s, 0, 0), 0.25, "Accent")
        for y, z in ((-3.9, -8.2), (-1.3, -8.2), (1.4, -8.2), (4.0, -8.2), (5.4, -8.2), (4.4, -6.0), (-3.0, -6.0)):
            bolt(o, (s * 6.95, y, z), (s, 0, 0), 0.2, "Detail")
        bearing(k, o, s, CY, CZ, 2.2, 5.45, "Accent", "Secondary")
        # A green liner on the inner face, under the drum, with two dark ribs and rivets.
        liner = [(-3.0, -8.0), (4.9, -8.0), (4.1, -5.6), (3.9, -3.2), (2.55, -3.85), (1.37, -4.05), (-0.2, -3.75), (-1.3, -3.2), (-2.0, -3.2), (-3.0, -5.6)]
        plate(k, "Primary", liner, s * 6.0, s * 5.6, 0.12)
        for y in (-0.55, 1.95):
            block(k, "Hardware", s * 5.3, s * 5.7, y - 0.4, y + 0.4, -7.75, -4.35, 0.1)
        for y, z in ((-2.3, -5.6), (0.7, -5.0), (0.7, -6.8), (3.2, -4.6), (3.2, -5.9)):
            bolt(o, (s * 5.6, y, z), (-s, 0, 0), 0.25, "Accent")
        for y in (-3.6, 1.0, 5.2):
            block(k, "Hardware", s * 5.5, s * 7.2, y - 0.65, y + 0.65, -8.75, -7.95, 0.2)
        ram_horn(k, o, s)
    for y, z in ((-2.6, -7.0), (4.4, -7.0)):
        bar(k, "Hardware", (-6.0, y, z), (6.0, y, z), 0.7, 8)
        for x in (-5.55, 5.55):
            drum(k, "Accent", (x - 0.5, y, z), (x + 0.5, y, z), 1.0, 6, 0.15)
        for x in (-3.0, 3.0):
            drum(o, "Secondary", (x - 0.45, y, z), (x + 0.45, y, z), 0.95, 8, 0.12)


def ram_horn(k, o, s):
    """A curled horn that grows out of the end of the round body and curls around its bearing."""
    turns = [(68, 3.5, 6.8), (105, 3.75, 6.8), (145, 3.85, 6.8), (190, 3.9, 6.8), (235, 3.85, 6.8), (280, 3.75, 7.0), (320, 3.8, 7.15), (350, 4.15, 7.45), (10, 4.7, 7.75)]
    path = horn(k, [on(s * x, deg, r) for deg, r, x in turns], [1.0, 0.1], "Ivory", 7, bands=(0.16, 0.26, 0.36), band="Accent", smooth=2)
    # The root ends in one short round socket along the axis of the horn, closed and chamfered at its end.
    d = (path[1] - path[0]).normalized()
    spun(k, "Hardware", path[0] - d * 0.9, path[0] + d * 0.7, [(0, 0.75), (0.25, 1.14), (1, 1.14)], 12)
    drum(k, "Accent", path[0] - d * 0.45, path[0] - d * 0.1, 1.2, 12, 0.08)
    drum(k, "Accent", path[0] + d * 0.6, path[0] + d * 1.05, 1.2, 12, 0.1)
    # One plain bracket holds it on the pivot.
    foot_, top = on(s * 6.45, 68, 1.7), on(s * 6.45, 68, 2.8)
    way = (top - foot_).normalized()
    side = V((0, -way.z, way.y))
    k.loft("Secondary", FLAT, [[tuple(p + side * u + V((x, 0, 0))) for u, x in ((-w, -0.4), (w, -0.4), (w, 0.4), (-w, 0.4))] for p, w in ((foot_, 0.75), (top, 0.55))])


def belt(k, o):
    path = [(-4.6, -7.6), (-6.4, -6.6), (-7.6, -4.8), (-7.9, -2.9), (-7.5, -1.0), (-6.4, 0.6), (-4.8, 1.6), (-3.1, 2.1)]
    for y, z in path:
        spun(k, "Accent", (-2.5, y, z), (0.6, y, z), [(0, 0.95), (0.09, 0.95), (0.14, 0.86), (1, 0.88)], 8)
        spun(k, "Ivory", (0.55, y, z), (2.3, y, z), [(0, 0.82), (0.45, 0.75), (1, 0.3)], 7)
        bar(k, "Hardware", (-1.55, y, z), (-0.85, y, z), 1.04, 8)
        # A pin through both ends, for the two chains.
        bar(k, "Hardware", (-3.0, y, z), (-2.4, y, z), 0.42, 5)
        bar(k, "Hardware", (2.2, y, z), (3.0, y, z), 0.36, 5)
        for x in (-3.15, 3.15):
            bolt(o, (x * 0.96, y, z), (x, 0, 0), 0.24, "Accent")
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        bar(k, "Detail", (-1.2, y0, z0), (-1.2, y1, z1), 0.34, 4)
        for x in (-2.75, 2.75):
            bar(k, "Detail", (x, y0, z0), (x, y1, z1), 0.34, 4)
    # The box on the floor that the belt comes out of, and the port that takes it in.
    block(k, "Secondary", -3.3, 2.0, -5.9, -2.7, -8.7, -7.5, 0.3)
    block(k, "Hardware", -3.45, 2.15, -5.2, -3.6, -8.5, -7.25, 0.2)
    for x in (-2.8, 1.5):
        for y in (-5.55, -3.05):
            bolt(o, (x, y, -7.5), (0, 0, 1), 0.22, "Accent")
    block(k, "Hardware", -3.2, 2.4, -3.5, -2.2, 1.0, 3.0, 0.3)
    block(k, "Secondary", -3.4, 2.6, -3.2, -2.5, 2.7, 3.4, 0.2)
    for x in (-2.9, 2.1):
        bolt(o, (x, -2.85, 3.4), (0, 0, 1), 0.22, "Accent")


def mount(k, o):
    for s in (-1, 1):
        ram(k, o, (s * 2.4, 5.4, -7.7), (s * 2.4, 3.6, -2.4), 0.75)
        block(k, "Secondary", s * 1.4, s * 3.4, 4.6, 6.1, -8.3, -7.6, 0.25)
        block(k, "Hardware", s * 1.6, s * 3.2, 2.9, 4.2, -3.1, -1.9, 0.2)
        hose(k, o, [(s * 4.6, -0.6, -2.6), (s * 4.5, -2.6, -4.4), (s * 4.4, -2.2, -6.6), (s * 4.2, -1.8, -8.3)], 0.36)


def build():
    b, k, o = made("WarlordMortar3", PAINTS)
    foot(k, o)
    body(k, o)
    scales(k, o)
    bells(k, o)
    cheeks(k, o)
    belt(k, o)
    mount(k, o)
    return b
