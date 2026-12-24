"""Spine of the Mountain: a railgun under a row of thick stone vertebrae, with two huge coils behind the hub and a hammer for a muzzle.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import MESHES, bar, bearing, block, bolt, drum, hose, plate, ribs, rod, vent

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#2f5a47",  # mountain green
    "Secondary": "#b9b39c",  # the stone of the spine
    "Accent": "#c4763a",  # copper
    "Gold": "#d99a52",
    "Hardware": "#17191c",
    "Detail": "#8f9498",
}
GLOW = "#3cdcbe"
PLAIN = 9000
V = Vector
SHINE = dict(Primary=(0.55, 0.4), Secondary=(0.2, 0.55), Accent=(0.8, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))


def made(name, paints):
    """The part, the node the far model keeps as it is, and the ornaments that only show close up."""
    b = Remake(name, (10, 48, 10), paints, MESHES)
    b.shine = SHINE
    k, o = b.node("keep", soft=0), b.node("trim", soft=0, ornament=True)
    # One stud of each color on the bearing's rim: a mesh with nothing but kept and close-up faces would keep the close-up ones,
    # torn to shards, in the far model.
    q = b.node("studs", soft=0)
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        a = TAU * i / 6 + 0.55
        for x in (-1, 1):
            bolt(q, (x * 4.25, math.cos(a) * 2.1, math.sin(a) * 2.1), (x, 0, 0), 0.2, ch)
    return b, k, o


# The vertebrae: where each one sits and how big it is.
SPINE = ((-4.6, 1.08), (-0.6, 1.1), (3.4, 1.05), (7.4, 1.0), (11.3, 0.95), (15.1, 0.9))


def vertebra(k, o, y, size):
    """One bone of the spine: a body, a tall hooked spine and a wing to each side."""
    bar(k, "Secondary", [(y + p, 0, 3.55, w * size, h) for p, w, h in ((-1.4, 1.6, 0.35), (-0.95, 2.15, 0.62), (0.8, 2.15, 0.62), (1.3, 1.5, 0.35))])
    fin = [(y - 0.8, 3.9), (y + 1.25, 3.9), (y + 0.55, 4.65), (y - 0.1, 5.0), (y - 1.85, 5.0), (y - 0.95, 4.45)]
    plate(k, "Secondary", fin, -0.72 * size, 0.72 * size, 0.22)
    for x in (-1, 1):
        W = lambda u, z, p: (x * u * size, y + p, z)
        rings = [[W(u, z - h, -w), W(u, z - h, w), W(u, z + h, w * 0.8), W(u, z + h, -w * 0.8)] for u, z, w, h in ((1.8, 3.7, 1.0, 0.5), (3.2, 3.3, 0.7, 0.42), (3.8, 3.1, 0.55, 0.34))]
        k.loft("Secondary", FLAT, rings)
        rod(k, "Accent", (x * 3.5 * size, y, 3.1), (x * 4.1 * size, y, 3.1), 0.56, 6)
        bolt(o, (x * 4.1 * size, y, 3.1), (x, 0, 0), 0.24)
        bolt(o, (x * 1.35 * size, y - 0.4, 4.17), (0, 0, 1), 0.2, "Accent")
        rod(o, "Hardware", (x * 0.68 * size, y - 0.2, 4.4), (x * 0.92 * size, y - 0.2, 4.4), 0.32, 8)
    # The marrow: a disc of light in the joint behind it.
    block(k, "Glow", -1.5 * size, 1.5 * size, y - 1.95, y - 1.5, 3.1, 3.55)


def spine(k, o):
    for y, size in SPINE:
        vertebra(k, o, y, size)
    # The cord that they all sit on.
    bar(k, "Hardware", [(y, 0, 3.0, 1.35, 0.3) for y in (-6.2, 16.6)])
    # Under the gun, low flat plates of the same stone: rolled over, no side is bare.
    for y in (-2.6, 5.5, 10.5, 15.4):
        bar(k, "Secondary", [(y + p, 0, -3.35, w, h) for p, w, h in ((-1.8, 0.9, 0.2), (-1.1, 1.8, 0.45), (1.0, 1.8, 0.45), (1.8, 0.8, 0.2))])
        for x in (-1, 1):
            rod(k, "Accent", (x * 1.5, y, -3.35), (x * 2.2, y, -3.35), 0.42, 6)
            bolt(o, (x * 0.9, y + 0.3, -3.8), (0, 0, -1), 0.24, "Accent")
    bar(k, "Hardware", [(y, 0, -2.95, 1.2, 0.25) for y in (-4.3, 16.6)])


COILS = (-19.55, -10.85)


def coil_drum(k, o, y):
    """A huge coil that lies across the gun: copper windings between two green cheeks with a ring of wire and light behind straps."""
    r = 4.05
    prof = [(0, r - 0.6)]
    for i in range(3):
        t = 0.02 + i * 0.327
        prof += [(t, r - 0.55), (t + 0.06, r), (t + 0.25, r), (t + 0.31, r - 0.55)]
    spun(k, "Accent", (-3.5, y, 0), (3.5, y, 0), prof + [(1, r - 0.6)], 14)
    for x in (-1, 1):
        P = lambda u: (x * u, y, 0)
        drum(k, "Primary", P(3.3), P(4.15), 4.4, 14, 0.3)
        drum(k, "Hardware", P(4.05), P(4.3), 3.55, 14, 0.08)
        hoop(k, "Accent", 4.15, 4.6, 2.45, 3.15, 0.14, 12, Matrix.Translation((0, y, 0)) @ Matrix.Rotation(-x * math.pi / 2, 4, "Z"))
        drum(k, "Glow", P(4.2), P(4.45), 2.3, 12, 0.05)
        drum(k, "Hardware", P(4.35), P(4.75), 1.05, 10, 0.12)
        drum(k, "Secondary", P(4.65), P(4.98), 0.6, 6, 0.08)
        for i in range(4):
            a = TAU * i / 4 + math.pi / 4
            c, d = math.cos(a), math.sin(a)
            rod(k, "Hardware", (x * 4.62, y + c * 0.7, d * 0.7), (x * 4.62, y + c * 3.3, d * 3.3), 0.36, 4)
            block(k, "Detail", x * 4.0, x * 4.65, y + c * 3.45 - 0.45, y + c * 3.45 + 0.45, d * 3.45 - 0.45, d * 3.45 + 0.45, 0.14)
            bolt(o, (x * 4.65, y + c * 3.45, d * 3.45), (x, 0, 0), 0.26, "Accent")
        for i in range(16):
            a = TAU * (i + 0.5) / 16
            bolt(o, (x * 4.15, y + math.cos(a) * 3.95, math.sin(a) * 3.95), (x, 0, 0), 0.18)
        for i in range(8):
            a = TAU * i / 8
            bolt(o, (x * 4.58, y + math.cos(a) * 2.8, math.sin(a) * 2.8), (x, 0, 0), 0.16)


def straps(k, o, y, ways):
    """Iron straps with a stone pad that lie across the windings, so that no side of a coil is bare."""
    for dy, dz in ways:
        for x in (-1.7, 1.7):
            if dz:
                block(k, "Hardware", x - 0.45, x + 0.45, y - 1.1, y + 1.1, dz * 3.7, dz * 4.22, 0.14)
            else:
                block(k, "Hardware", x - 0.45, x + 0.45, y + dy * 3.7, y + dy * 4.22, -1.1, 1.1, 0.14)
        if dz:
            block(k, "Secondary", -2.6, 2.6, y - 0.6, y + 0.6, dz * 4.05, dz * 4.55, 0.2)
            for x in (-1.7, 0, 1.7):
                bolt(o, (x, y, dz * 4.55), (0, 0, dz), 0.26, "Accent")
        else:
            block(k, "Secondary", -2.6, 2.6, y + dy * 4.0, y + dy * 4.4, -0.6, 0.6, 0.1)
            for x in (-1.7, 1.7):
                bolt(o, (x, y + dy * 4.4, 0), (0, dy, 0), 0.26, "Accent")


def breech(k, o):
    bar(k, "Hardware", [(y, 0, 0, 1.9, 2.2) for y in (-23.5, -4.0)])
    for y in COILS:
        coil_drum(k, o, y)
        straps(k, o, y, ((0, 1), (0, -1)))
    # A yoke of stone between the two coils and one before them, over and under.
    for y, long, high in ((-15.2, 0.65, 4.4), (-5.6, 0.85, 3.2)):
        block(k, "Primary", -2.8, 2.8, y - long, y + long, -high + 0.5, high - 0.5, 0.4)
        for s in (-1, 1):
            block(k, "Secondary", -2.0, 2.0, y - long + 0.1, y + long - 0.1, s * (high - 0.6), s * high, 0.25)
            for x in (-1.3, 1.3):
                bolt(o, (x, y, s * high), (0, 0, s), 0.24, "Accent")
        for x in (-1, 1):
            block(k, "Glow", x * 2.7, x * 2.98, y - 0.22, y + 0.22, -1.3, 1.3)
            for z in (-2.0, 2.0):
                bolt(o, (x * 2.8, y, z), (x, 0, 0), 0.26, "Accent")
    # The tail bone.
    drum(k, "Primary", (0, -23.6, 0), (0, -22.6, 0), 2.3, 12, 0.3)
    drum(k, "Accent", (0, -23.97, 0), (0, -23.5, 0), 1.3, 10, 0.1)
    for i in range(8):
        a = TAU * i / 8
        bolt(o, (math.cos(a) * 1.85, -23.6, math.sin(a) * 1.85), (0, -1, 0), 0.22)
    # Thick leads from coil to coil and into the hub, on both flanks.
    for x in (-1, 1):
        for z in (-1.5, 1.5):
            ribs(k, o, (x * 2.3, -6.6, z), (x * 2.3, -3.9, z), 0.72, 2, "Accent")


def yoke(k, o):
    block(k, "Hardware", -1.9, 1.9, -4.3, 1.5, -2.8, 2.8, 0.4)
    for x in (-1, 1):
        plate(k, "Primary", [(-3.9, -2.4), (0.2, -2.9), (2.0, -1.6), (2.0, 1.6), (0.2, 2.9), (-3.9, 2.4), (-3.0, 0)], x * 1.8, x * 2.7)
        for y, z in ((-3.3, 1.9), (-3.3, -1.9), (1.5, 1.6), (1.5, -1.6), (-1.6, 2.5), (-1.6, -2.5)):
            bolt(o, (x * 2.7, y, z), (x, 0, 0), 0.22, "Accent")
        bearing(k, o, x, 2.4, rim="Accent", cap="Secondary")


def rail(k, o, s):
    Z_ = lambda v: s * v
    # The conductor at the gap, its contacts and the dark web behind it.
    bar(k, "Hardware", [(y, 0, Z_(1.15), 1.15, 0.35) for y in (0.9, 18.4)])
    bar(k, "Glow", [(y, 0, Z_(1.55), 0.8, 0.16) for y in (1.8, 18.2)])
    bar(k, "Hardware", [(y, 0, Z_(2.1), 0.85, 0.6) for y in (0.9, 18.4)])
    for i in range(5):
        y = 4.2 + i * 2.9
        for x in (-1, 1):
            block(k, "Accent", x * 0.9, x * 1.42, y, y + 0.7, Z_(0.9), Z_(1.45))
            bolt(o, (x * 1.42, y + 0.35, Z_(1.18)), (x, 0, 0), 0.16)
    for i, (y0, y1, w) in enumerate(((1.9, 7.7, 1.9), (8.6, 12.9, 1.75), (13.8, 17.0, 1.6))):
        bar(k, "Primary", [(y, 0, Z_(2.45), ww, 0.52) for y, ww in ((y0, w * 0.85), (y0 + 0.5, w), (y1, w * 0.92))])
        for x in (-1, 1):
            pts = [(y0, 2.2), (y0 + 0.9, 1.72), (y1 - 0.8, 1.72), (y1 + 0.3, 2.3), (y1 - 0.2, 2.8), (y0 + 0.4, 2.8)]
            plate(k, "Primary", [(y, Z_(z)) for y, z in pts], x * (w - 0.25), x * (w + 0.4))
            plate(k, "Detail", [(y0 + 1.1, Z_(2.05)), (y1 - 1.2, Z_(2.05)), (y1 - 0.8, Z_(2.55)), (y0 + 1.5, Z_(2.55))], x * (w + 0.3), x * (w + 0.62), 0.1)
            for y in (y0 + 1.6, y1 - 1.5):
                bolt(o, (x * (w + 0.62), y, Z_(2.3)), (x, 0, 0), 0.2, "Accent")
            for y in (y0 + 0.6, y1 - 0.4):
                bolt(o, (x * (w + 0.4), y, Z_(2.35)), (x, 0, 0), 0.2)
    for x in (-1, 1):
        hose(k, o, [(x * 1.4, 1.8, Z_(1.9)), (x * 2.55, 4.4, Z_(1.45)), (x * 2.6, 10.5, Z_(1.35)), (x * 2.4, 15.0, Z_(1.45)), (x * 1.5, 17.9, Z_(1.9))], 0.26, "Hardware", 2.9, "Accent", 4, 1)


def clamp(k, o, y):
    for x in (-1, 1):
        block(k, "Hardware", x * 2.0, x * 2.55, y - 0.45, y + 0.45, -3.0, 3.0, 0.16)
        block(k, "Secondary", x * 2.35, x * 2.85, y - 0.62, y + 0.62, -1.5, 1.5, 0.18)
        for z in (-2.3, 2.3):
            rod(k, "Accent", (x * 2.4, y, z), (x * 2.95, y, z), 0.48, 6)
        for z in (-0.8, 0.8):
            bolt(o, (x * 2.85, y, z), (x, 0, 0), 0.26)
    for s in (-1, 1):
        block(k, "Hardware", -2.5, 2.5, y - 0.45, y + 0.45, s * 2.85, s * 3.25, 0.16)


def hammer(k, o, s):
    """Half of the hammer's head, on the end of one rail: a neck, a heavy block and a steel striking face with square teeth."""
    Z_ = lambda v: s * v
    block(k, "Hardware", -1.8, 1.8, 16.9, 18.9, Z_(0.8), Z_(3.6), 0.4)
    block(k, "Accent", -2.4, 2.4, 17.4, 18.3, Z_(1.0), Z_(4.1), 0.35)
    rings = []
    for y, w, z0, z1 in ((18.3, 3.3, 1.1, 4.15), (18.9, 3.95, 0.85, 4.5), (22.4, 3.95, 0.85, 4.5), (22.9, 3.45, 1.1, 4.3)):
        c = 0.9
        rings.append([(x, y, Z_(z)) for x, z in ((-w + c, z0), (w - c, z0), (w, z0 + c), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c), (-w, z0 + c))])
    k.loft("Primary", FLAT, rings)
    # The striking face: a black flange round a steel plate.
    block(k, "Hardware", -4.1, 4.1, 22.35, 22.85, Z_(1.05), Z_(5.0), 0.5)
    block(k, "Detail", -3.0, 3.0, 22.75, 23.5, Z_(1.3), Z_(4.3), 0.6)
    for x in (-1.55, 1.55):
        for z in (2.05, 3.55):
            spun(k, "Accent", (x, 23.4, Z_(z)), (x, 23.98, Z_(z)), [(0, 0.95), (0.5, 0.88), (1, 0.55)], 6)
    for y in (19.45, 21.85):
        block(k, "Accent", -4.2, 4.2, y - 0.35, y + 0.35, Z_(1.8), Z_(4.0), 0.3)
        for x in (-1, 1):
            for z in (2.3, 3.5):
                bolt(o, (x * 4.2, y, Z_(z)), (x, 0, 0), 0.22)
    for x in (-1, 1):
        block(k, "Hardware", x * 3.8, x * 4.1, 20.05, 21.25, Z_(1.9), Z_(3.9), 0.1)
        for z in (2.3, 2.9, 3.5):
            block(k, "Glow", x * 3.95, x * 4.22, 20.2, 21.1, Z_(z - 0.16), Z_(z + 0.16))
        bolt(o, (x * 3.6, 20.65, Z_(1.4)), (x, 0, -s), 0.26)
    # The cap on the head's outer face: a dark frame, two thick ribs of the spine's stone and a copper keel between them.
    block(k, "Hardware", -3.0, 3.0, 19.0, 22.2, Z_(4.35), Z_(4.7), 0.35)
    for x in (-1, 1):
        block(k, "Secondary", x * 0.75, x * 2.65, 19.3, 21.9, Z_(4.55), Z_(4.95), 0.3)
        for y in (19.85, 21.35):
            bolt(o, (x * 1.7, y, Z_(4.8)), (0, 0, s), 0.16, "Accent")
    block(k, "Accent", -0.45, 0.45, 19.15, 22.05, Z_(4.55), Z_(4.99), 0.2)
    # The mouth of the gun: a lit lip on each side of the gap.
    block(k, "Glow", -0.9, 0.9, 21.6, 23.2, Z_(0.62), Z_(1.0))


def build():
    b, k, o = made("ColossusRailgun", PAINTS)
    spine(k, o)
    breech(k, o)
    yoke(k, o)
    for s in (1, -1):
        rail(k, o, s)
        hammer(k, o, s)
    for y in (8.15, 13.35, 16.3):
        clamp(k, o, y)
    return b
