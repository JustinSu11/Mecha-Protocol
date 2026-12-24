"""Hooded Tusk: a railgun whose long lower rail curves up past the muzzle as two ivory tusks, under four overlapping hoods.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import bar, bearing, block, bolt, drum, hose, made, plate, ribs, rod, studs

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#8c3b22",  # rust red hide
    "Secondary": "#6d625c",
    "Ivory": "#eee2c4",
    "Accent": "#eee2c4",
    "Red": "#eee2c4",
    "Gold": "#d8a23e",
    "Hardware": "#171514",
    "Detail": "#9a948c",
}
# The hoods are ivory and rust in turns, so Accent takes the ivory of the big shapes.
GLOW = "#ffa01e"
PLAIN = 9000
V = Vector

# A hood cut across: a domed back and sides that reach down. Half widths and heights as shares.
HOOD = [(-1.0, -1.0), (-0.98, 0.05), (-0.74, 0.68), (-0.3, 0.98), (0.3, 0.98), (0.74, 0.68), (0.98, 0.05), (1.0, -1.0)]


GAP = 0.8  # the lower face of the upper rail: nothing hangs under it in front of the bearing
NOSE = 2.4  # where the bearing block ends


def arch(k, ch, stations, thick=0.45, floor=GAP + 0.32):
    """A domed shell that is open below. Stations are (y, half width, middle height, height over the middle)."""
    rings = []
    y0, y1 = stations[0][0], stations[-1][0]
    if y0 < NOSE - 0.6 and y1 > NOSE:
        # Two more stations, so that the rim climbs in one short step right at the bearing.
        more = []
        for y in (NOSE - 0.6, NOSE):
            for a, b in zip(stations, stations[1:]):
                if a[0] < y < b[0]:
                    t = (y - a[0]) / (b[0] - a[0])
                    more.append((y, *(u + (v - u) * t for u, v in zip(a[1:], b[1:]))))
        stations = sorted([*stations, *more])
    for y, w, z, h in stations:
        outside = [(x * w, y, z + v * h) for x, v in HOOD]
        inside = [(x * (w - thick), y, z + v * h - (thick if v > -0.9 else 0)) for x, v in HOOD]
        ring = outside + inside[::-1]
        if y >= NOSE:
            ring = [(x, v, max(u, floor)) for x, v, u in ring]
        rings.append(ring)
    k.loft(ch, FLAT, rings)


def hoods(k, o):
    """Four hoods, each one over the back of the next, from the tail to the middle of the upper rail."""
    # (rear y, front y, half width, middle, height): each gets wider toward its front lip.
    for i, (y0, y1, w, z, h) in enumerate(((-22.6, -13.6, 3.55, 1.6, 2.65), (-14.6, -5.2, 3.7, 1.65, 2.7), (-6.2, 3.8, 3.45, 1.95, 2.4), (2.8, 12.0, 2.8, 2.45, 1.85))):
        ch = "Accent" if i % 2 == 0 else "Primary"
        other = "Primary" if i % 2 == 0 else "Accent"
        long = y1 - y0
        arch(k, ch, [(y0, w * 0.66, z - 0.1, h * 0.52), (y0 + long * 0.45, w * 0.84, z, h * 0.74), (y1 - 1.0, w, z, h), (y1, w * 0.97, z + 0.05, h * 0.95)])
        def there(y, rows=((y0, 0.66, 0.52, z - 0.1), (y0 + long * 0.45, 0.84, 0.74, z), (y1 - 1.0, 1.0, 1.0, z))):
            """The hood's half width, height and middle at a place along it, read from the stations that draw it."""
            for (a, *p), (c, *q) in zip(rows, rows[1:]):
                if y <= c:
                    break
            t = min(max((y - a) / (c - a), 0), 1)
            f, g, mid = (u + (v - u) * t for u, v in zip(p, q))
            return w * f, h * g, mid

        # Two dark ribs that lie on its shoulders and break up the big field.
        for x in (-1, 1):
            pts = []
            for y in (y0 + 0.5, y0 + long * 0.45, y1 - 2.4):
                ww, hh, mid = there(y)
                pts.append((x * ww * 0.74, y, mid + hh * 0.68 + 0.04))
            pipe(k, "Hardware", pts, 0.22, 4, 1)
            for t in (0.12, 0.3, 0.45, 0.6, 0.7):
                ww, hh, mid = there(y0 + long * t)
                bolt(o, (x * ww * 0.45, y0 + long * t, mid + hh * 0.88), (x * 0.3, 0, 1), 0.2, "Gold")
                bolt(o, (x * ww * 0.98, y0 + long * t, mid + hh * 0.05), (x, 0, 0), 0.18, "Detail")
        # The brass lip at the front, and a band behind it in the other color.
        arch(k, "Gold", [(y, w * 0.99 + 0.14, z + 0.04, h * 0.98 + 0.14) for y in (y1 - 0.55, y1 + 0.18)], 0.5, GAP)
        arch(k, other, [(y, ww + 0.1, z + 0.02, hh + 0.12) for y, ww, hh in ((y1 - 2.6, w * 0.96, h * 0.97), (y1 - 1.5, w * 0.98, h * 0.99))], 0.3, GAP + 0.16)
        top = z + h
        # A keel with a horn, on the back of each hood.
        bar(k, "Hardware", [(y, 0, top - 0.2 + d, ww, hh) for y, d, ww, hh in ((y0 + 2.4, -1.05, 0.3, 0.2), (y1 - 3.6, -0.05, 0.6, 0.35), (y1 - 2.8, -0.05, 0.6, 0.35))])
        plate(k, "Gold", [(y1 - 2.4, top), (y1 - 3.6, top + 0.65), (y1 - 6.2, min(4.98, top + 0.6)), (y1 - 4.4, top + 0.15), (y1 - 4.8, top - 0.45)], -0.28, 0.28, 0.08)
        for x in (-1, 1):
            # A plate on each flank of the hood, with a slit of light.
            zc = z - h * 0.4
            face_ = x * (w * 0.93)
            plate(k, "Hardware", [(y0 + long * 0.24, zc - 0.7), (y1 - 3.2, zc - 0.75), (y1 - 2.7, zc + 0.1), (y1 - 3.2, zc + 0.78), (y0 + long * 0.3, zc + 0.66)], face_ - x * 0.25, face_ + x * 0.28, 0.12)
            for y in (y0 + long * 0.36, y0 + long * 0.46, y0 + long * 0.56):
                block(k, "Glow", face_ + x * 0.1, face_ + x * 0.42, y, y + 0.45, zc - 0.42, zc + 0.45)
            for y in (y0 + long * 0.3, y1 - 3.3):
                bolt(o, (face_ + x * 0.28, y, zc), (x, 0, 0), 0.24, "Gold")
            for t in (0.2, 0.38, 0.56, 0.74, 0.92):
                if y0 + long * t < NOSE or z - h * 0.86 > GAP + 0.4:
                    bolt(o, (x * w * (0.9 + 0.11 * min(t, 0.85)), y0 + long * t, z - h * 0.86), (x, 0, 0), 0.16)
            for y in (y1 - 2.05,):
                for u, v in ((0.52, 0.85), (0.88, 0.37)):
                    bolt(o, (x * (w * u + 0.12), y, z + h * v + 0.14), (x * (1 - v), 0, v), 0.22, "Gold")
        def skin(x, y):
            """The height of the hood's back at a spot, as the HOOD profile draws it."""
            ww, hh, mid = there(y)
            u = abs(x) / ww
            return mid + hh * (0.98 - 0.3 * min(max((u - 0.3) / 0.44, 0), 1))

        for t in (0.35, 0.52):
            for x in (-1, 1):
                for d in (-0.34, 0.0, 0.34):
                    y = y0 + long * t + d
                    xa, xb = x * w * 0.3, x * w * 0.53
                    rings = [[(xx, v, skin(xx, v) + up) for xx, up in ((xa, -0.15), (xb, -0.15), (xb, 0.14), (xa, 0.14))] for v in (y - 0.11, y + 0.11)]
                    o.loft("Hardware", FLAT, rings)


def spine(k, o):
    """What the hoods sit on: the breech beam, the upper rail and their ribs."""
    bar(k, "Hardware", [(y, 0, z, w, h) for y, z, w, h in ((-21.8, 1.1, 1.8, 1.3), (-17.0, 1.2, 1.9, 1.7), (-4.0, 1.4, 1.9, 1.7), (3.0, 2.0, 1.4, 1.2))])
    # The upper rail: a dark conductor with a rust jacket, out to its point.
    bar(k, "Hardware", [(y, 0, z, w, h) for y, z, w, h in ((-2.0, 1.25, 1.0, 0.45), (18.2, 1.2, 0.95, 0.4), (21.6, 1.15, 0.4, 0.3))])
    bar(k, "Primary", [(y, 0, z, w, h) for y, z, w, h in ((2.0, 2.45, 1.3, 0.9), (15.6, 2.3, 1.2, 0.85), (18.2, 2.1, 1.0, 0.65), (21.1, 1.7, 0.5, 0.3))])
    bar(k, "Gold", [(y, 0, z, w, 0.22) for y, z, w in ((16.1, 3.12, 0.55), (18.0, 2.75, 0.45), (20.2, 2.15, 0.25))])
    block(k, "Glow", -1.1, 1.1, 16.6, 17.5, 1.55, 2.45)
    for x in (-1, 1):
        plate(k, "Secondary", [(15.8, 1.5), (19.6, 1.45), (18.4, 2.45), (16.2, 2.7)], x * 1.0, x * 1.45, 0.12)
        for y in (16.5, 18.2):
            bolt(o, (x * 1.45, y, 1.95), (x, 0, 0), 0.2, "Gold")
    for y in (4.0, 6.0, 8.0, 10.0, 12.0, 14.4, 19.8):
        for x in (-1, 1):
            block(k, "Detail", x * 0.75, x * 1.2, y, y + 0.65, 0.8, 1.45)
    for y in range(3, 20):
        block(o, "Gold", -0.45, 0.45, y + 0.2, y + 0.55, 0.68, 0.9)


def tusk_rail(k, o):
    """The long lower rail: it curves up past the muzzle and splits into two tusks, so that the bore stays clear."""
    way = [(-21.5, -2.9, 1.5, 1.0), (-12.0, -3.4, 1.65, 1.25), (-2.0, -3.3, 1.5, 1.3), (6.0, -2.75, 1.56, 1.2), (12.0, -2.4, 1.4, 1.05), (17.0, -2.05, 1.35, 0.9)]
    bar(k, "Primary", [(y, 0, z, w, h) for y, z, w, h in way])
    # The conductor on top of it, facing the upper rail across the air gap.
    bar(k, "Hardware", [(y, 0, z, w, h) for y, z, w, h in ((-2.0, -1.55, 1.0, 0.55), (6.0, -1.35, 0.95, 0.45), (17.0, -1.15, 0.9, 0.35), (19.0, -0.95, 0.5, 0.25))])
    for y in (4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0):
        for x in (-1, 1):
            block(k, "Detail", x * 0.75, x * 1.2, y, y + 0.65, -1.45, -0.82)
    for y in range(3, 19):
        block(o, "Gold", -0.45, 0.45, y + 0.2, y + 0.55, -0.95, -0.7)
    # The two tusks.
    for x in (-1, 1):
        pts = [(16.2, -2.05, 0.75, 0.85), (19.0, -1.85, 0.66, 0.72), (21.4, -1.15, 0.48, 0.52), (22.9, -0.2, 0.3, 0.34), (23.95, 1.2, 0.08, 0.08)]
        bar(k, "Ivory", [(y, x * (0.85 + (y > 21) * 0.15), z, w, h) for y, z, w, h in pts])
        for y, z, r in ((17.4, -1.97, 0.95), (20.4, -1.45, 0.75)):
            drum(k, "Gold", (x * 0.85, y - 0.3, z - 0.06), (x * 0.85, y + 0.3, z + 0.06), r, 8, 0.1)
    block(k, "Hardware", -1.35, 1.35, 15.6, 16.9, -2.95, -1.2, 0.35)
    # Armor under the rail: four keel plates with light between them, and a cheek on each flank of each.
    for i, (y0, y1, z, w) in enumerate(((-18.5, -10.6, -4.3, 1.45), (-9.6, -1.6, -4.45, 1.5), (-0.6, 7.0, -3.95, 1.35), (8.0, 14.8, -3.35, 1.15))):
        lift = (0, 0, 0.4, 0.55)[i]
        bar(k, "Secondary", [(y0, 0, z + 0.25, w * 0.6, 0.25), (y0 + 1.2, 0, z, w, 0.45), (y1 - 1.2, 0, z + lift * 0.6, w, 0.45), (y1, 0, z + lift + 0.15, w * 0.55, 0.25)])
        block(k, "Gold", -w - 0.12, w + 0.12, y1 - 1.9, y1 - 1.35, z + lift * 0.6 - 0.52, z + 0.9 + lift * 0.6)
        ym = (y0 + y1) / 2
        for x in (-1, 1):
            zc = z + 1.15 + lift * 0.5
            plate(k, "Accent" if i % 2 else "Secondary", [(y0 + 0.8, zc - 0.5), (y1 - 2.4, zc - 0.55 + lift * 0.3), (y1 - 1.6, zc + 0.05 + lift * 0.4), (y1 - 2.4, zc + 0.6 + lift * 0.3), (y0 + 1.4, zc + 0.55)], x * 1.25, x * 1.9, 0.14)
            rod(k, "Glow", (x * 1.9, y0 + 2.0, zc + 0.02), (x * 1.9, y1 - 3.2, zc + 0.02 + lift * 0.2), 0.18, 4)
            for y in (y0 + 1.4, y1 - 2.4):
                bolt(o, (x * 1.9, y, zc + 0.02), (x, 0, 0), 0.24, "Gold")
            for y in (y0 + 2.4, ym, y1 - 2.6):
                bolt(o, (x * w, y, z + lift * 0.3), (x, 0, 0), 0.18)
        for n in range(5):
            y = ym - 0.88 + 0.44 * n
            under = [(v, z - 0.45 + lift * 0.6 * (v - y0 - 1.2) / (y1 - y0 - 2.4)) for v in (y - 0.12, y + 0.12)]
            o.loft("Hardware", FLAT, [[(-0.75, v, u - 0.14), (0.75, v, u - 0.14), (0.75, v, u + 0.15), (-0.75, v, u + 0.15)] for v, u in under])
    for y, low in ((-10.1, -4.2), (-1.1, -4.05), (7.5, -3.55)):
        block(k, "Glow", -1.0, 1.0, y - 0.6, y + 0.6, low, -2.6)


def clamp(k, o, y, wide=0.0):
    for x in (-1, 1):
        block(k, "Hardware", x * (1.3 + wide), x * (1.85 + wide), y - 0.42, y + 0.42, -2.7, 2.6)
        block(k, "Secondary", x * (1.55 + wide), x * (2.05 + wide), y - 0.56, y + 0.56, -0.7, 0.7)
        for z in (-2.2, 2.1):
            drum(k, "Gold", (x * (1.75 + wide), y, z), (x * (2.25 + wide), y, z), 0.44, 6, 0.08)
        for z in (-0.35, 0.35):
            bolt(o, (x * (2.05 + wide), y, z), (x, 0, 0), 0.18, "Gold")
    for z0, z1 in ((-2.75, -2.35), (2.35, 2.8)):
        block(k, "Hardware", -1.85 - wide, 1.85 + wide, y - 0.4, y + 0.4, z0, z1)


def yoke(k, o):
    block(k, "Hardware", -2.0, 2.0, -4.4, 2.4, -2.4, 2.05, 0.4)
    for x in (-1, 1):
        plate(k, "Secondary", [(-3.4, -2.6), (1.4, -2.6), (3.2, -1.2), (2.6, 1.2), (1.0, 2.6), (-2.4, 2.6), (-3.9, 0)], x * 1.8, x * 2.75)
        for y, z in ((-3.0, -1.9), (1.6, -1.9), (-2.4, 2.0), (1.2, 2.0), (-3.2, 0)):
            bolt(o, (x * 2.75, y, z), (x, 0, 0), 0.22, "Gold")
        for y in (3.6, 4.4, 5.2):
            block(k, "Gold", x * 1.1, x * 1.75, y - 0.22, y + 0.22, -2.0, -1.3)
        bearing(k, o, x, 2.5, cap="Gold")


def canisters(k, o):
    """Five capacitor canisters stand upright on each flank, between the hoods and the lower rail."""
    bar(k, "Hardware", [(y, 0, -1.1, 1.3, 1.4) for y in (-20.6, -4.0)])
    ys = (-19.0, -15.6, -12.2, -8.8, -5.4)
    for x in (-1, 1):
        for y in ys:
            P = lambda z: (x * 2.65, y, z)
            drum(k, "Secondary", P(-2.6), P(0.9), 1.15, 9)
            drum(k, "Hardware", P(-2.95), P(-2.3), 1.35, 9, 0.14)
            drum(k, "Hardware", P(0.3), P(0.95), 1.35, 9, 0.14)
            drum(k, "Glow", P(-1.3), P(-0.6), 1.22, 9, 0.05)
            drum(k, "Gold", P(-1.7), P(-1.3), 1.32, 9, 0.1)
            drum(k, "Gold", P(-0.6), P(-0.2), 1.32, 9, 0.1)
            for a in (-0.7, 0.0, 0.7):
                c, d = math.cos(a) * 1.3, math.sin(a) * 1.3
                rod(o, "Hardware", (x * (2.65 + c), y + d, -1.5), (x * (2.65 + c), y + d, -0.4), 0.13, 5)
            bolt(o, (x * 3.8, y, -1.95), (x, 0, 0), 0.2, "Gold")
            bolt(o, (x * 3.8, y, 0.05), (x, 0, 0), 0.2, "Gold")
        for y0, y1 in zip(ys, ys[1:]):
            hose(k if y0 in (-19.0, -12.2) else o, o, [(x * 3.0, y0 + 0.2, -2.7), (x * 3.5, y0 + 1.1, -3.35), (x * 3.5, y1 - 1.1, -3.35), (x * 3.0, y1 - 0.2, -2.7)], 0.22, "Gold", band="Hardware", sides=4, smooth=2)
        hose(k, o, [(x * 2.7, -4.6, -2.4), (x * 3.1, -3.4, -3.0), (x * 2.9, -1.8, -2.9), (x * 2.0, -0.8, -2.2)], 0.3, sides=4, smooth=2)


def rear(k, o):
    block(k, "Hardware", -2.3, 2.3, -22.2, -20.4, -3.6, 1.45, 0.5)
    for z, r in ((0.2, 1.5), (-2.6, 0.95)):
        drum(k, "Gold", (0, -23.1, z), (0, -22.0, z), r, 10)
        drum(k, "Hardware", (0, -23.6, z), (0, -22.9, z), r * 0.75, 10)
        drum(k, "Glow", (0, -23.9, z), (0, -23.4, z), r * 0.45, 8, 0.05)
        for i in range(8):
            a = TAU * i / 8
            bolt(o, (math.cos(a) * r * 0.88, -23.1, z + math.sin(a) * r * 0.88), (0, -1, 0), 0.14)
    for x in (-1, 1):
        plate(k, "Secondary", [(-22.4, -3.0), (-20.6, -3.3), (-19.9, -1.0), (-20.6, 1.6), (-22.4, 1.3)], x * 2.1, x * 2.8)
        for z in (-1.9, -0.9, 0.1):
            block(k, "Glow", x * 2.65, x * 2.95, -21.9, -20.9, z - 0.2, z + 0.2)
        for y, z in ((-21.5, -2.7), (-21.5, 0.9)):
            bolt(o, (x * 2.8, y, z), (x, 0, 0), 0.24, "Gold")
        # Recoil springs beside the tail nozzle.
        ribs(k, o, (x * 1.75, -23.3, -1.2), (x * 1.75, -20.8, -1.2), 0.55, 4)


def build():
    b, k, o = made("WarlordRailgun3", PAINTS)
    spine(k, o)
    hoods(k, o)
    tusk_rail(k, o)
    for y in (7.4, 13.2):
        clamp(k, o, y)
    clamp(k, o, 18.6, 0.3)  # outside the tusks
    yoke(k, o)
    canisters(k, o)
    rear(k, o)
    studs(b.main, [(1.8, -3.0 + 0.5 * i, -2.4) for i in range(6)], (0, 0, -1))
    return b
