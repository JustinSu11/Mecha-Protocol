"""Hook Pincer: a dark green railgun whose two rails open like pincers and close again at the tips, under a ridge of ivory hooks.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import MESHES, bar, bearing, block, bolt, drum, hose, made, plate, ribs, rod, vent

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#35633a",  # war green
    "Secondary": "#6a746b",
    "Ivory": "#eadfb4",
    "Accent": "#d0992f",
    "Red": "#d0992f",
    "Gold": "#d8a23e",
    "Hardware": "#141719",
    "Detail": "#959c98",
}
GLOW = "#8fe03a"
PLAIN = 9000
V = Vector

# y, inner edge and outer edge of a rail: open in the middle, closed at the tips.
LINE = [(-3.0, 0.65, 3.3), (3.0, 0.7, 3.3), (7.0, 0.95, 3.6), (11.0, 1.08, 3.8), (14.0, 1.05, 3.6), (17.0, 0.95, 3.25), (20.0, 0.65, 2.55), (22.0, 0.45, 1.85), (23.9, 0.32, 0.72)]


def at(y):
    for (y0, a0, b0), (y1, a1, b1) in zip(LINE, LINE[1:]):
        if y <= y1:
            t = max(0, (y - y0) / (y1 - y0))
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return LINE[-1][1:]


def span(y0, y1, n=3):
    return [y0 + (y1 - y0) * i / n for i in range(n + 1)]


def band(k, ch, s, ys, w, lo, hi, x=0.0):
    """A bar that follows a rail, between two shares of its thickness (0 at the gap, 1 outside)."""
    rows = []
    for y in ys:
        a, b = at(y)
        t = b - a
        rows.append((y, x, s * (a + t * (lo + hi) / 2), w * min(1, 0.45 + t * 0.25), t * (hi - lo) / 2))
    bar(k, ch, rows)


def z_at(s, y, share):
    a, b = at(y)
    return s * (a + (b - a) * share)


def rail(k, o, s):
    band(k, "Hardware", s, span(-3, 7, 3) + span(8, 22.7, 6), 1.1, 0.0, 0.3)
    band(k, "Hardware", s, span(-3, 7, 3) + span(8, 22.6, 6), 0.75, 0.2, 0.75)
    y = 3.6
    while y < 20.5:
        # Contacts along the conductor, seen from both flanks.
        for x in (-1, 1):
            block(k, "Detail", x * 0.85, x * 1.28, y, y + 0.6, z_at(s, y, 0.04), z_at(s, y, 0.26))
        block(o, "Gold", -0.45, 0.45, y + 0.8, y + 1.15, z_at(s, y + 1, -0.04), z_at(s, y + 1, 0.12))
        y += 2.35
    for i, (y0, y1) in enumerate(((2.0, 8.3), (9.3, 14.6), (15.6, 19.4), (20.3, 22.4))):
        w = (1.55, 1.5, 1.35, 1.0)[i]
        ys = span(y0, y1)
        band(k, "Primary", s, ys, w, 0.6, 1.0)
        band(k, "Gold", s, span(y0 + 0.3, y1 - 0.3), 0.2, 0.94, 1.09)
        for x in (-1, 1):
            wide = w * min(1, 0.45 + (at((y0 + y1) / 2)[1] - at((y0 + y1) / 2)[0]) * 0.25)
            # The cheek: a claw shaped plate that reaches down and back over the conductor.
            pts = [(y0 - 0.45, z_at(s, y0, 0.36)), (y0 + 1.2, z_at(s, y0 + 1.2, 0.34)), ((y0 + y1) / 2, z_at(s, (y0 + y1) / 2, 0.4)), (y1 - 0.2, z_at(s, y1, 0.55)),
                   (y1 - 0.2, z_at(s, y1, 0.86)), ((y0 + y1) / 2, z_at(s, (y0 + y1) / 2, 0.9)), (y0 + 0.3, z_at(s, y0 + 0.3, 0.84))]
            plate(k, "Primary", pts, x * wide * 0.8, x * (wide + 0.3))
            if y1 - y0 > 3:
                ym = (y0 + y1) / 2
                plate(k, "Secondary", [(y0 + 0.9, z_at(s, y0 + 0.9, 0.52)), (y1 - 1.0, z_at(s, y1 - 1.0, 0.6)), (y1 - 1.6, z_at(s, y1 - 1.6, 0.78)), (y0 + 1.3, z_at(s, y0 + 1.3, 0.74))], x * (wide + 0.22), x * (wide + 0.55), 0.1)
                rod(k, "Glow", (x * (wide + 0.56), y0 + 1.6, z_at(s, y0 + 1.6, 0.63)), (x * (wide + 0.56), y1 - 2.0, z_at(s, y1 - 2.0, 0.68)), 0.16, 4)
                for y in (y0 + 1.3, y1 - 1.6):
                    bolt(o, (x * (wide + 0.55), y, z_at(s, y, 0.66)), (x, 0, 0), 0.15, "Gold")
            for y in (y0 + 0.5, y1 - 0.8):
                bolt(o, (x * (wide + 0.3), y, z_at(s, y, 0.47)), (x, 0, 0), 0.17)
        for y in (y0 + 0.9, y1 - 0.9):
            for x in (-0.8, 0.8):
                bolt(o, (x * w * min(1, 0.45 + (at(y)[1] - at(y)[0]) * 0.25), y, z_at(s, y, 0.97)), (0, 0, s), 0.17, "Gold")
    for y in (8.8, 15.1, 19.85):
        band(k, "Glow", s, (y - 0.7, y + 0.7), 1.08, 0.3, 0.82)
    # The tip of the pincer: an ivory claw that bends in toward the gap.
    rings = []
    for y, w, z0, z1 in ((21.9, 0.85, at(21.9)[0] + 0.15, at(21.9)[1] + 0.05), (23.0, 0.55, 0.4, 1.2), (24.0, 0.08, 0.32, 0.46)):
        rings.append([(-w, y, s * z0), (w, y, s * z0), (w, y, s * (z0 + (z1 - z0) * 0.6)), (0, y, s * z1), (-w, y, s * (z0 + (z1 - z0) * 0.6))])
    k.loft("Ivory", FLAT, rings)
    # Small teeth inside the pincer.
    for y in (17.6, 19.0, 20.4):
        for x in (-0.55, 0.55):
            spun(o, "Ivory", (x, y, z_at(s, y, 0.05)), (x, y + 0.45, s * (at(y)[0] - 0.42)), [(0, 0.24), (1, 0.04)], 6)


def clamp(k, o, y):
    a, b = at(y)
    top = b - 0.25
    for x in (-1, 1):
        block(k, "Hardware", x * 1.45, x * 2.0, y - 0.42, y + 0.42, -top, top, 0.14)
        block(k, "Secondary", x * 1.7, x * 2.18, y - 0.56, y + 0.56, -a - 0.35, a + 0.35, 0.16)
        for s in (-1, 1):
            drum(k, "Gold", (x * 1.9, y, s * (a + 0.8)), (x * 2.4, y, s * (a + 0.8)), 0.45, 6, 0.08)
            bolt(o, (x * 2.0, y, s * (top - 0.45)), (x, 0, 0), 0.25)
    for s in (-1, 1):
        block(k, "Hardware", -2.0, 2.0, y - 0.46, y + 0.46, s * (top - 0.35), s * (top + 0.4), 0.14)
        block(k, "Secondary", -1.0, 1.0, y - 0.56, y + 0.56, s * (top + 0.25), s * (top + 0.6), 0.18)
        for x in (-1.5, 1.5):
            bolt(o, (x, y, s * (top + 0.4)), (0, 0, s), 0.2, "Gold")


def hook(k, o, y, z, big):
    """One hook of the ridge: an ivory claw that curls back, in a brass socket."""
    pts = [(0.95, 0), (0.85, 0.75), (0.05, 1.45), (-1.05, 1.5), (-2.15, 0.7), (-0.95, 1.0), (-0.3, 0.65), (-0.5, 0)]
    plate(k, "Ivory", [(y + p * big, z + q * big) for p, q in pts], -0.38, 0.38, 0.16)
    block(k, "Gold", -0.6, 0.6, y - 0.7 * big, y + 1.2 * big, z - 0.3, z + 0.18, 0.15)
    for x in (-1, 1):
        bolt(o, (x * 0.6, y + 0.35 * big, z - 0.06), (x, 0, 0), 0.14)


def yoke(k, o):
    block(k, "Hardware", -1.9, 1.9, -4.4, 2.4, -2.9, 2.9, 0.4)
    for s in (-1, 1):
        bar(k, "Primary", [(y, 0, s * z, w, 0.48) for y, z, w in ((-4.2, 3.0, 2.0), (-3.2, 3.25, 2.3), (1.0, 3.25, 2.3), (2.6, 2.95, 1.6))])
        block(k, "Gold", -2.42, 2.42, 0.3, 0.85, s * 2.9, s * 3.62)
        for x in (-1.3, 1.3):
            for y in (-2.6, -0.6):
                bolt(o, (x, y, s * 3.73), (0, 0, s), 0.22)
    bar(k, "Secondary", [(y, 0, -3.85, w, 0.25) for y, w in ((-3.2, 0.8), (-2.6, 1.2), (0.0, 1.2), (1.0, 0.6))])
    for x in (-1, 1):
        plate(k, "Primary", [(-4.1, -2.5), (0.6, -2.7), (3.0, -1.2), (3.0, 1.2), (0.6, 2.7), (-4.1, 2.5), (-3.2, 0)], x * 1.8, x * 2.65)
        for y, z in ((-3.4, 2.0), (-3.4, -2.0), (1.8, 1.5), (1.8, -1.5)):
            bolt(o, (x * 2.65, y, z), (x, 0, 0), 0.22, "Gold")
        for z in (-0.8, 0, 0.8):
            block(k, "Glow", x * 2.55, x * 2.85, 1.9, 2.7, z - 0.16, z + 0.16)
        bearing(k, o, x, 2.4, cap="Gold")


def wheels(k, o):
    """Three capacitor drums lie across the breech: their faces show on both flanks."""
    bar(k, "Hardware", [(y, 0, 0, 1.6, 1.6) for y in (-19.4, -4.2)])
    for y in (-16.8, -11.8, -6.8):
        drum(k, "Hardware", (-3.3, y, 0), (3.3, y, 0), 2.25, 9, 0.25)
        for x in (-1, 1):
            P = lambda u: (x * u, y, 0)
            drum(k, "Primary", P(2.1), P(3.65), 2.34, 11, 0.22)
            drum(k, "Glow", P(3.55), P(3.82), 1.7, 10, 0.05)
            drum(k, "Secondary", P(3.6), P(4.0), 1.38, 10, 0.14)
            drum(k, "Gold", P(3.9), P(4.3), 0.62, 6, 0.1)
            # Four straps across the face, each with a bolt, so that the light shows in quarters.
            for i in range(4):
                a = TAU * i / 4 + math.pi / 4
                c, d = math.cos(a), math.sin(a)
                rod(k, "Hardware", (x * 4.0, y + c * 0.7, d * 0.7), (x * 3.85, y + c * 2.2, d * 2.2), 0.3, 4)
                bolt(o, (x * 3.66, y + c * 2.12, d * 2.12), (x, 0, 0), 0.24, "Gold")
            for i in range(12):
                a = TAU * i / 12
                bolt(o, (x * 3.65, y + math.cos(a) * 2.02, math.sin(a) * 2.02), (x, 0, 0), 0.11)
                if i % 3 == 0:
                    bolt(o, (x * 4.0, y + math.cos(a) * 1.08, math.sin(a) * 1.08), (x, 0, 0), 0.13)
    # Bridges between the drums, and green armor over and under them.
    for s in (-1, 1):
        for y0, y1 in ((-19.2, -14.6), (-14.2, -9.4), (-9.0, -4.4)):
            bar(k, "Primary", [(y, 0, s * z, w, 0.4) for y, z, w in ((y0, 2.35, 1.5), (y0 + 1.1, 2.72, 2.0), (y1 - 1.1, 2.72, 2.0), (y1, 2.35, 1.5))])
            block(k, "Gold", -2.12, 2.12, y0 + 1.3, y0 + 1.75, s * 2.4, s * 3.25)
            for x in (-1.45, 1.45):
                for y in (y0 + 0.9, y1 - 1.0):
                    bolt(o, (x, y, s * 3.1), (0, 0, s), 0.18)
            for x in (-1.35, 1.35):
                vent(o, (x, (y0 + y1) / 2 + 0.5, s * 3.14), (0, 0, s), 1.8, 0.8, 4)
    for x in (-1, 1):
        for y in (-14.3, -9.3):
            block(k, "Secondary", x * 2.6, x * 3.4, y - 0.4, y + 0.4, -1.1, 1.1, 0.14)
            for z in (-0.6, 0.6):
                bolt(o, (x * 3.4, y, z), (x, 0, 0), 0.2, "Gold")
        for s in (-1, 1):
            far = k if s > 0 else o  # the lower ones only close up
            hose(far, o, [(x * 2.7, -17.6, s * 2.3), (x * 3.3, -15.2, s * 2.75), (x * 3.3, -13.4, s * 2.75), (x * 2.7, -11.4, s * 2.3)], 0.24, every=3.0, sides=4, smooth=2)
            hose(far, o, [(x * 2.7, -12.2, s * 2.3), (x * 3.3, -10.2, s * 2.75), (x * 3.3, -8.4, s * 2.75), (x * 2.7, -6.4, s * 2.3)], 0.24, every=3.0, sides=4, smooth=2)
        hose(k, o, [(x * 2.8, -5.6, -2.1), (x * 3.1, -4.3, -2.5), (x * 2.9, -3.0, -2.2), (x * 2.1, -2.4, -1.8)], 0.3, "Gold", band="Hardware", sides=4, smooth=2)


def rear(k, o):
    bar(k, "Primary", [(y, 0, 0, w, h) for y, w, h in ((-22.4, 2.0, 2.0), (-21.4, 2.9, 2.9), (-19.8, 3.0, 3.0), (-19.0, 2.4, 2.5))])
    drum(k, "Hardware", (0, -23.3, 0), (0, -22.2, 0), 1.9, 10)
    drum(k, "Gold", (0, -23.6, 0), (0, -23.1, 0), 1.45, 10)
    drum(k, "Glow", (0, -23.9, 0), (0, -23.5, 0), 0.75, 10, 0.05)
    for i in range(6):
        a = TAU * i / 6
        rod(k, "Detail", (math.cos(a) * 1.65, -23.5, math.sin(a) * 1.65), (math.cos(a) * 1.65, -22.0, math.sin(a) * 1.65), 0.28, 5)
    for i in range(10):
        a = TAU * i / 10
        bolt(o, (math.cos(a) * 1.1, -23.6, math.sin(a) * 1.1), (0, -1, 0), 0.13)
    for x in (-1, 1):
        plate(k, "Secondary", [(-22.0, -1.5), (-19.6, -1.9), (-18.8, 0), (-19.6, 1.9), (-22.0, 1.5)], x * 2.8, x * 3.35)
        for z in (-0.8, 0.0, 0.8):
            block(k, "Glow", x * 3.2, x * 3.48, -21.4, -20.0, z - 0.17, z + 0.17)
        for y, z in ((-21.7, 1.2), (-21.7, -1.2), (-19.5, 0)):
            bolt(o, (x * 3.35, y, z), (x, 0, 0), 0.2, "Gold")
    # The long ivory spur under the tail.
    way = [(-23.95, -4.8, 0.08, 0.08), (-21.6, -4.15, 0.42, 0.4), (-18.8, -3.6, 0.65, 0.62), (-15.0, -3.35, 0.6, 0.5)]
    bar(k, "Ivory", [(y, 0, z, w, h) for y, z, w, h in way])
    for y, z, w in ((-18.6, -3.6, 0.85), (-15.6, -3.38, 0.82)):
        block(k, "Gold", -w, w, y - 0.35, y + 0.35, z - 0.78, z + 0.7, 0.2)
        block(k, "Hardware", -0.5, 0.5, y - 0.3, y + 0.3, -2.4, z + 0.2)


def build():
    b, k, o = made("WarlordRailgun2", PAINTS)
    for s in (1, -1):
        rail(k, o, s)
    for y in (8.8, 15.1, 19.85):
        clamp(k, o, y)
    yoke(k, o)
    wheels(k, o)
    rear(k, o)
    # The ridge of hooks, from the tail to the middle of the upper rail.
    for y, z, big in ((-19.9, 2.9, 1.38), (-15.9, 3.1, 1.26), (-11.0, 3.1, 1.26), (-6.0, 3.1, 1.26), (-1.4, 3.6, 0.95), (5.4, 3.5, 1.0), (11.6, 3.75, 0.85)):
        hook(k, o, y, z, big)
    return b
