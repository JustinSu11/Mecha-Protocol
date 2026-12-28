"""Storm Column: a railgun fed by a column of huge white insulator discs round a lit core, with two forked prongs in front.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ColossusRailgun import made
from parts.WarlordRailgun import MESHES, bar, bearing, block, bolt, drum, hose, plate, ribs, rod, vent

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#34475f",  # storm slate
    "Secondary": "#d3d8da",  # white ceramic
    "Accent": "#3c83c4",  # storm blue
    "Gold": "#86bde6",
    "Hardware": "#15181d",
    "Detail": "#8f98a2",
}
GLOW = "#4a8dff"
PLAIN = 9000
V = Vector

# Where each disc sits and how far out it reaches. Wide gaps, so that each one stands for itself and the light shows between.
DISCS = ((-20.9, 3.9), (-17.2, 4.7), (-13.5, 5.0), (-9.8, 4.75), (-6.3, 4.1))


def disc(k, o, y, r):
    """One insulator: a thick white saucer with a blue band round its edge and dark ribs on both faces."""
    prof = [(-0.95, 2.2), (-0.8, r * 0.6), (-0.5, r - 0.35), (0.5, r - 0.35), (0.8, r * 0.6), (0.95, 2.2)]
    tube(k, "Secondary", [(y + p, q) for p, q in prof], 16)
    hoop(k, "Accent", y - 0.34, y + 0.34, r - 0.55, r, 0.14, 16)
    for i in range(8):
        out, way = across(TAU * (i + 0.5) / 8)
        bolt(o, out * (r - 0.05) + V((0, y, 0)), out, 0.22, "Detail")
    for side_ in (-1, 1):
        hoop(k, "Hardware", y + side_ * 0.95 - 0.2, y + side_ * 0.95 + 0.2, 2.0, 2.8, 0.1, 12)
        for i in range(4):
            out, way = across(TAU * i / 4)
            a, b = out * 2.7 + V((0, y + side_ * 0.88, 0)), out * (r - 0.55) + V((0, y + side_ * 0.55, 0))
            rod(k, "Hardware", a, b, 0.3, 4)
            bolt(o, out * (r - 0.75) + V((0, y + side_ * 0.66, 0)), (0, side_, 0), 0.24, "Accent")
        # Blue vanes between the ribs, so that no quarter of a face is bare.
        for i in range(4):
            out, way = across(TAU * (i + 0.5) / 4)
            a, b = out * (r * 0.56) + V((0, y + side_ * 0.82, 0)), out * (r - 0.75) + V((0, y + side_ * 0.62, 0))
            rod(k, "Accent", a, b, 0.42, 4)
        for i in range(8):
            out, way = across(TAU * (i + 0.5) / 8)
            bolt(o, out * (r * 0.66) + V((0, y + side_ * 0.72, 0)), (0, side_, 0), 0.18)


def column(k, o):
    drum(k, "Glow", (0, -23.0, 0), (0, -4.6, 0), 2.0, 12, 0.05)
    for y, r in DISCS:
        disc(k, o, y, r)
    # Four tie rods run through all discs and half cover the light, with a sleeve in every gap.
    for i in range(4):
        out, way = across(TAU * i / 4 + math.pi / 4)
        rod(k, "Hardware", out * 2.4 + V((0, -23.4, 0)), out * 2.4 + V((0, -4.4, 0)), 0.34, 6)
        for y in (-19.05, -15.35, -11.65, -8.05):
            rod(k, "Detail", out * 2.4 + V((0, y - 0.35, 0)), out * 2.4 + V((0, y + 0.35, 0)), 0.56, 6)
    # The end of the column: a capped terminal.
    drum(k, "Primary", (0, -23.5, 0), (0, -22.4, 0), 3.0, 12, 0.25)
    drum(k, "Accent", (0, -23.97, 0), (0, -23.4, 0), 1.35, 10, 0.12)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        bolt(o, (math.cos(a) * 2.2, -23.5, math.sin(a) * 2.2), (0, -1, 0), 0.26)


def yoke(k, o):
    block(k, "Hardware", -1.9, 1.9, -4.6, 1.5, -2.8, 2.8, 0.4)
    for s in (-1, 1):
        bar(k, "Primary", [(y, 0, s * 3.0, w, 0.45) for y, w in ((-4.4, 1.6), (-3.6, 2.2), (1.0, 2.2), (2.0, 1.6))])
        block(k, "Accent", -2.4, 2.4, -1.6, -0.6, s * 2.8, s * 3.65, 0.25)
        # A white hatch behind the band and vent slats before it.
        block(k, "Secondary", -1.3, 1.3, -3.7, -2.0, s * 3.35, s * 3.68, 0.3)
        for y in (-0.3, 0.3, 0.9):
            block(k, "Hardware", -1.4, 1.4, y, y + 0.35, s * 3.35, s * 3.63)
        for x in (-1.3, 1.3):
            for y in (-3.0, 0.7):
                bolt(o, (x, y, s * 3.45), (0, 0, s), 0.24)
    for x in (-1, 1):
        plate(k, "Primary", [(-4.5, -2.0), (-3.4, -2.9), (0.2, -2.9), (2.0, -1.6), (2.0, 1.6), (0.2, 2.9), (-3.4, 2.9), (-4.5, 2.0)], x * 1.8, x * 2.7)
        for y, z in ((-3.6, 1.9), (-3.6, -1.9), (1.5, 1.6), (1.5, -1.6), (-1.6, 2.5), (-1.6, -2.5)):
            bolt(o, (x * 2.7, y, z), (x, 0, 0), 0.22, "Accent")
        for z in (-0.8, 0, 0.8):
            block(k, "Glow", x * 2.6, x * 2.9, -4.0, -3.0, z - 0.2, z + 0.2)
        bearing(k, o, x, 2.4, rim="Accent", cap="Secondary")


def rail(k, o, s):
    Z_ = lambda v: s * v
    bar(k, "Hardware", [(y, 0, Z_(1.15), 1.15, 0.35) for y in (0.9, 14.8)])
    bar(k, "Glow", [(y, 0, Z_(1.55), 0.8, 0.16) for y in (1.8, 14.6)])
    bar(k, "Hardware", [(y, 0, Z_(2.1), 0.85, 0.6) for y in (0.9, 15.4)])
    for i in range(5):
        y = 3.6 + i * 2.5
        for x in (-1, 1):
            block(k, "Detail", x * 0.9, x * 1.42, y, y + 0.7, Z_(0.9), Z_(1.45))
    for y0, y1, w in ((2.2, 7.6, 1.95), (9.0, 13.4, 1.75)):
        bar(k, "Primary", [(y, 0, Z_(2.75), ww, 0.62) for y, ww in ((y0, w * 0.8), (y0 + 0.6, w), (y1 - 0.4, w * 0.95), (y1, w * 0.8))])
        bar(k, "Secondary", [(y, 0, Z_(3.45), ww, 0.3) for y, ww in ((y0 + 0.6, 0.6), (y0 + 1.1, 1.0), (y1 - 1.1, 0.9), (y1 - 0.7, 0.5))])
        for x in (-1, 1):
            pts = [(y0, 2.3), (y0 + 0.9, 1.72), (y1 - 0.8, 1.72), (y1 + 0.2, 2.4), (y1 - 0.3, 3.0), (y0 + 0.5, 3.0)]
            plate(k, "Primary", [(y, Z_(z)) for y, z in pts], x * (w - 0.25), x * (w + 0.4))
            plate(k, "Accent", [(y0 + 1.1, Z_(2.05)), (y1 - 1.3, Z_(2.05)), (y1 - 0.8, Z_(2.65)), (y0 + 1.6, Z_(2.65))], x * (w + 0.3), x * (w + 0.62), 0.1)
            for y in (y0 + 1.7, y1 - 1.6):
                bolt(o, (x * (w + 0.62), y, Z_(2.35)), (x, 0, 0), 0.2)
            for y in (y0 + 0.6, y1 - 0.4):
                bolt(o, (x * (w + 0.4), y, Z_(2.55)), (x, 0, 0), 0.2)
        for y in (y0 + 1.6, y1 - 1.6):
            bolt(o, (0, y, Z_(3.75)), (0, 0, s), 0.26, "Accent")
    # The root of the fork: a heavy blue collar that carries both prongs.
    block(k, "Hardware", -2.6, 2.6, 14.4, 17.4, Z_(1.25), Z_(3.4), 0.4)
    # Toward the gap: a lit contact plate in a blue frame, with three ribs that run on into the prongs.
    block(k, "Accent", -2.3, 2.3, 14.8, 17.65, Z_(1.0), Z_(1.4), 0.35)
    block(k, "Glow", -1.6, 1.6, 15.15, 17.3, Z_(0.8), Z_(1.15), 0.3)
    for x in (-0.85, 0, 0.85):
        block(k, "Primary", x - 0.2, x + 0.2, 14.95, 17.9, Z_(0.62), Z_(0.95), 0.08)
    for x in (-2.0, 2.0):
        for y in (15.2, 16.9):
            bolt(o, (x, y, Z_(1.0)), (0, 0, -s), 0.2, "Secondary")
    # And a plate on its face between the prongs.
    block(k, "Accent", -1.0, 1.0, 17.25, 17.75, Z_(1.5), Z_(3.2), 0.18)
    block(k, "Glow", -0.5, 0.5, 17.6, 17.95, Z_(1.9), Z_(2.8), 0.1)
    for x in (-0.75, 0.75):
        for z in (1.75, 2.95):
            bolt(o, (x, 17.75, Z_(z)), (0, 1, 0), 0.17, "Secondary")
    block(k, "Accent", -3.0, 3.0, 15.0, 16.8, Z_(1.1), Z_(4.3), 0.5)
    block(k, "Secondary", -1.5, 1.5, 15.3, 16.5, Z_(4.2), Z_(4.75), 0.3)
    for x in (-1, 1):
        for z in (1.9, 3.3):
            bolt(o, (x * 3.0, 15.9, Z_(z)), (x, 0, 0), 0.28)
        for y in (15.5, 16.3):
            bolt(o, (x * 2.1, y, Z_(4.3)), (0, 0, s), 0.22)
        block(k, "Glow", x * 2.8, x * 3.12, 15.5, 16.3, Z_(2.3), Z_(2.9))
        prong(k, o, s, x)
    for x in (-1, 1):
        hose(k, o, [(x * 1.4, 1.8, Z_(1.9)), (x * 2.5, 4.4, Z_(1.45)), (x * 2.55, 10.0, Z_(1.35)), (x * 2.3, 14.9, Z_(1.6))], 0.26, "Hardware", 2.9, "Accent", 4, 1)


def prong(k, o, s, x):
    """One tine of a fork: a thick blade that rises a little and then bites in toward the gap, with a light on its inner edge."""
    # y, middle of the tine from the axis, half its height and half its width.
    way = ((16.6, 2.9, 1.15, 0.8), (18.6, 3.15, 1.0, 0.75), (20.6, 2.6, 0.85, 0.65), (22.4, 1.75, 0.55, 0.48), (23.95, 0.95, 0.12, 0.12))
    bar(k, "Primary", [(y, x * 1.95, s * z, w, h) for y, z, h, w in way])
    bar(k, "Secondary", [(y, x * 1.95, s * (z + h + 0.05), w * 0.45, 0.24) for y, z, h, w in way[:4]])
    bar(k, "Glow", [(y, x * 1.95, s * (z - h - 0.02), w * 0.5, 0.14) for y, z, h, w in way[1:4]])
    for y, z, h, w in (way[1], way[2]):
        block(k, "Accent", x * 1.95 - w - 0.22, x * 1.95 + w + 0.22, y - 0.3, y + 0.3, s * (z - h - 0.25), s * (z + h + 0.2), 0.14)
        bolt(o, (x * (1.95 + w + 0.22), y, s * z), (x, 0, 0), 0.24)


def clamp(k, o, y):
    for x in (-1, 1):
        block(k, "Hardware", x * 2.0, x * 2.55, y - 0.45, y + 0.45, -3.2, 3.2, 0.16)
        block(k, "Secondary", x * 2.35, x * 2.85, y - 0.62, y + 0.62, -1.5, 1.5, 0.18)
        for z in (-2.4, 2.4):
            rod(k, "Accent", (x * 2.4, y, z), (x * 2.95, y, z), 0.48, 6)
        for z in (-0.8, 0.8):
            bolt(o, (x * 2.85, y, z), (x, 0, 0), 0.26)
    for s in (-1, 1):
        block(k, "Hardware", -2.5, 2.5, y - 0.45, y + 0.45, s * 3.1, s * 3.92, 0.16)
        for x in (-1.6, 1.6):
            bolt(o, (x, y, s * 3.92), (0, 0, s), 0.22, "Accent")


def build():
    b, k, o = made("ColossusRailgun2", PAINTS)
    column(k, o)
    yoke(k, o)
    for s in (1, -1):
        rail(k, o, s)
    for y in (3.4, 8.3, 13.6):
        clamp(k, o, y)
    return b
