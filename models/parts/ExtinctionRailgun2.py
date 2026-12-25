"""Ice Needles: a white and slate railgun whose two rails are long needles of ice, with a burst of ice needles at the back.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionRailgun import A, bar, block, bolt, cell, conductor, drum, fang, hose, hub, made, plate, rod, spring, studs

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#e4f1f6",  # white ice
    "Secondary": "#2b4053",  # deep slate
    "Accent": "#3f9fd0",  # blue ice
    "Hardware": "#14161b",
    "Detail": "#8796a3",
}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")}
GLOW = "#6fd8ff"
PLAIN = 9000
V = Vector
# A needle of ice cut across: six flat faces and a sharp ridge.
HEX = [(-1, 0), (-0.55, -1), (0.55, -1), (1, 0), (0.55, 1), (-0.55, 1)]


def needle(k, ch, a, b, r, flat=1.0, sides=6, neck=0.18):
    """A crystal with flat faces: a short root, its widest part low down and a long point."""
    spun(k, ch, a, b, [(0, r * 0.55), (neck, r), (0.45, r * 0.68), (1, 0.03)], sides)


def shard_(k, ch, stations):
    """A piece of a rail: hexagon rings (y, z, half width, half height)."""
    bar(k, ch, [(y, 0, z, w, h) for y, z, w, h in stations], HEX)


def rail(k, o, s):
    conductor(k, o, s, -4.9, 22.0, "Accent")
    Z_ = lambda v: s * v
    # A dark spine that the ice floats over, with posts into it.
    bar(k, "Secondary", [(y, 0, Z_(z), w, h) for y, z, w, h in ((-4.6, 2.3, 0.95, 0.5), (8.0, 2.15, 0.85, 0.45), (16.0, 1.85, 0.6, 0.3), (21.5, 1.4, 0.3, 0.16))])
    # The great needle of this rail, broken into three: each piece sharper than the one before.
    shard_(k, "Primary", [(-4.0, Z_(3.25), 0.9, 0.6), (-1.6, Z_(3.55), 1.9, 0.95), (3.8, Z_(3.4), 1.55, 0.75), (7.2, Z_(2.9), 0.5, 0.25)])
    shard_(k, "Primary", [(6.0, Z_(2.95), 0.45, 0.25), (8.0, Z_(3.05), 1.45, 0.72), (12.4, Z_(2.7), 1.1, 0.55), (15.2, Z_(2.25), 0.35, 0.2)])
    shard_(k, "Primary", [(14.0, Z_(2.25), 0.35, 0.2), (15.8, Z_(2.3), 0.95, 0.52), (19.6, Z_(1.8), 0.75, 0.45), (21.6, Z_(1.45), 0.6, 0.42), (24.0, Z_(0.85), 0.04, 0.04)])
    # A blue vein along the back of each piece.
    for y0, y1, z0, z1, w in ((-2.6, 4.4, 4.45, 4.02, 0.42), (7.8, 12.8, 3.72, 3.2, 0.34), (15.8, 19.6, 2.78, 2.14, 0.26)):
        shard_(k, "Accent", [(y0, Z_(z0 - 0.15), 0.08, 0.08), (y0 + 1.0, Z_(z0), w, 0.25), (y1, Z_(z1), 0.08, 0.08)])
    for x in (-1, 1):
        # Small needles that lean back off each piece, and flank shards with bolts.
        for y, z, long, out, r in ((0.2, 3.7, 6.0, 2.2, 0.55), (9.4, 3.1, 4.6, 1.8, 0.45), (16.8, 2.35, 3.4, 1.4, 0.36)):
            needle(k, "Accent", (x * r * 1.5, y, Z_(z)), (x * (r * 1.5 + out), y - long, Z_(min(4.95, z + 1.1))), r, sides=4)
        for y0, y1, z, xx in ((-3.2, 4.6, 1.95, 1.3), (7.4, 13.0, 1.85, 1.1), (15.4, 19.8, 1.62, 0.8)):
            plate(k, "Primary", [(y0, Z_(z + 0.2)), (y0 + 1.4, Z_(z - 0.35)), (y1 - 1.0, Z_(z - 0.15)), (y1 + 0.8, Z_(z - 0.2)), (y1 - 1.6, Z_(z + 0.85)), (y0 + 0.9, Z_(z + 0.95))], x * xx, x * (xx + 0.48))
            for y in (y0 + 1.4, y1 - 1.6):
                bolt(o, (x * (xx + 0.48), y, Z_(z + 0.25)), (x, 0, 0), 0.2)
            block(k, "Glow", x * (xx + 0.3), x * (xx + 0.58), (y0 + y1) / 2 - 0.9, (y0 + y1) / 2 + 0.7, Z_(z + 0.22), Z_(z + 0.48))
    for y in (1.2, 9.6, 17.2):
        rod(k, "Detail", (0, y, Z_(2.2)), (0, y, Z_(2.85 if y < 15 else 2.1)), 0.4, 6)


def clamp(k, o, y, top):
    """A clamp of dark iron with a point of blue ice on each corner."""
    for x in (-1, 1):
        block(k, "Hardware", x * 1.28, x * 1.9, y - 0.45, y + 0.45, -top, top, 0.14)
        block(k, "Secondary", x * 1.72, x * 2.25, y - 0.58, y + 0.58, -1.25, 1.25, 0.18)
        for z in (-0.7, 0.7):
            bolt(o, (x * 2.25, y, z), (x, 0, 0), 0.22)
        for s in (-1, 1):
            needle(k, "Accent", (x * 1.6, y + 0.3, s * (top - 0.4)), (x * 2.7, y - 2.0, s * (top + 0.75)), 0.4, sides=4)
    for s in (-1, 1):
        block(k, "Hardware", -1.9, 1.9, y - 0.48, y + 0.48, s * (top - 0.32), s * (top + 0.28), 0.12)


def breech(k, o):
    bar(k, "Glow", [(y, 0, 0, r, r) for y, r in ((-14.8, 1.2), (-13.0, 2.0), (-7.0, 2.0), (-4.8, 1.3))])
    for x in (-1, 1):
        for s in (-1, 1):
            cell(k, o, x * 2.3, s * 1.95, -12.6, -4.6, "Secondary", "Detail")
    # White ice floats over the cells on all four sides, with a slot of light down the middle of each shield.
    for s in (-1, 1):
        for x in (-1, 1):
            bar(k, "Primary", [(y, x * xx, s * z, w, h) for y, xx, z, w, h in ((-12.4, 1.05, 3.9, 0.35, 0.25), (-9.8, 1.75, 4.15, 1.2, 0.6), (-6.4, 1.6, 4.0, 1.0, 0.5), (-3.6, 0.8, 3.7, 0.2, 0.15))], HEX)
            for y in (-10.0, -7.0):
                bolt(o, (x * 1.7, y, s * 4.72), (0, 0, s), 0.22)
            plate(k, "Primary", [(-12.0, s * 0.45), (-9.8, s * -0.05), (-6.0, s * 0.25), (-3.8, s * 0.6), (-7.0, s * 1.55), (-10.4, s * 1.35)], x * 3.95, x * 4.55)
            plate(k, "Accent", [(-10.8, s * 0.55), (-8.0, s * 0.35), (-5.8, s * 0.6), (-8.2, s * 1.05)], x * 4.45, x * 4.82, 0.1)
            for y, z in ((-10.9, 0.7), (-5.6, 0.62)):
                bolt(o, (x * 4.55, y, s * z), (x, 0, 0), 0.22)
        for y in (-11.8, -8.6, -5.4):
            block(k, "Hardware", -1.9, 1.9, y - 0.3, y + 0.3, s * 3.1, s * 3.85, 0.1)
        rod(k, "Detail", (0, -12.2, s * 3.6), (0, -4.6, s * 3.6), 0.42, 6)
        for y in (-10.2, -7.0):
            drum(k, "Accent", (0, y - 0.45, s * 3.6), (0, y + 0.45, s * 3.6), 0.72, 8, 0.15)
    for x in (-1, 1):
        hose(k, o, [(x * 3.0, -12.6, -0.4), (x * 3.55, -10.8, -0.6), (x * 3.55, -6.5, -0.6), (x * 2.5, -4.6, -0.8)], 0.3, "Hardware", band="Detail")
        for y in (-11.8, -8.6, -5.4):
            block(k, "Hardware", x * 3.0, x * 4.2, y - 0.3, y + 0.3, -0.35, 0.35, 0.08)


def burst(k, o):
    """The burst of ice at the back: long needles that break out of a dark iron collar, each from a socket of its own."""
    drum(k, "Hardware", (0, -13.8, 0), (0, -12.2, 0), 3.3, 12, 0.3)
    drum(k, "Secondary", (0, -15.2, 0), (0, -13.6, 0), 2.5, 12, 0.3)
    drum(k, "Glow", (0, -15.6, 0), (0, -15.1, 0), 1.9, 12, 0.08)
    drum(k, "Hardware", (0, -16.8, 0), (0, -15.5, 0), 1.35, 10, 0.2)
    for i in range(10):
        t = TAU * (i + 0.5) / 10
        bolt(o, (math.cos(t) * 2.9, -13.8, math.sin(t) * 2.9), (0, -1, 0), 0.22)
    # (angle, how far out the point gets, where it ends, thickness)
    for i, (a, out, end, r) in enumerate((
        (90, 4.9, -23.9, 1.25), (45, 6.1, -23.0, 1.2), (135, 6.1, -23.8, 1.2), (0, 4.8, -22.2, 1.1), (180, 4.8, -23.4, 1.1),
        (270, 4.9, -23.9, 1.25), (225, 6.1, -22.0, 1.2), (315, 6.1, -23.4, 1.2),
    )):
        e = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        root, tip = e * 2.35 + yv(-13.0), e * out + yv(end)
        d = (tip - root).normalized()
        drum(k, "Hardware", root - d * 0.5, root + d * 1.1, r * 0.95, 8, 0.2)
        needle(k, "Primary" if i % 2 == 0 else "Accent", root, tip, r * 1.05, neck=0.25)
        drum(k, "Detail", root + d * 1.0, root + d * 1.45, r * 1.12, 8, 0.12)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e = V((math.cos(a), 0, math.sin(a)))
        fang(k, "Primary" if i % 2 else "Accent", [e * 2.0 + yv(-14.4), e * 3.3 + yv(-16.8), e * 3.9 + yv(-19.8)], [0.6, 0.4, 0.03], 4)
    needle(k, "Primary", (0, -16.4, 0), (0, -24.0, 0), 0.95)


def muzzle(k, o):
    """Frost at the muzzle: a few short spikes that lean back from the root of each point."""
    for s in (-1, 1):
        drum(k, "Hardware", (0, 19.9, s * 1.75), (0, 20.8, s * 1.75), 0.85, 8, 0.2)
        for x in (-1, 1):
            needle(k, "Accent", (x * 0.4, 20.4, s * 1.9), (x * 1.8, 16.9, s * 3.2), 0.38, sides=4)
        needle(k, "Primary", (0, 20.4, s * 2.0), (0, 17.6, s * 3.9), 0.42, sides=4)


def build():
    b, k, o = made("ExtinctionRailgun2", PAINTS, dict(Primary=(0.1, 0.3), Secondary=(0.5, 0.45), Accent=(0.2, 0.25), Hardware=(0.5, 0.4), Detail=(0.85, 0.35)))
    for s in (1, -1):
        rail(k, o, s)
    for y, top in ((6.6, 2.55), (13.8, 2.35), (18.6, 2.0)):
        clamp(k, o, y, top)
    hub(k, o, "Secondary", "Secondary", "Accent")
    breech(k, o)
    burst(k, o)
    muzzle(k, o)
    studs(b.main, [(-1.0 + 0.4 * i, -1.6, -3.55) for i in range(6)], (0, 0, -1))
    return b
