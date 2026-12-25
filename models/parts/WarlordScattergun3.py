"""Midnight Drum: the whole back is one big cylinder of shells in a raven's talons, and one thin barrel and its gas tube reach far out.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import bar, block, bolt, drum, hose, plate, ribs, rod, vent
from parts.WarlordScattergun import barrel, bearing, chain, ring_y, seeds, shell

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.6)
PAINTS = {
    "Primary": "#363a78",
    "Red": "#7c46c4",
    "Secondary": "#e2dccb",
    "Accent": "#d89c2c",
    "Gold": "#d89c2c",
    "Hardware": "#15161d",
    "Detail": "#8b8a9a",
    "Glow": "#6a5cff",
}
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#6a5cff"
PLAIN = 10500
V = Vector
BZ, GZ, R = 1.6, -0.85, 1.05  # the barrel, the gas tube
Y0, Y1 = -11.3, -3.3  # the cylinder


def at(a, r, y):
    """A point around the cylinder's axle: a = 0 is the right flank, a quarter turn is the top."""
    return V((math.cos(a) * r, y, math.sin(a) * r))


def hoop_y(k, ch, y0, y1, r, hole, sides=16, c=0.16):
    ring_y(k, ch, y0, y1, r, hole, 0.0, 0.0, sides, c)


def cylinder(k, o):
    """Eight fat shells in an open cage. Their brass bases show at the back, their violet cases all around."""
    drum(k, "Hardware", (0, Y0 + 0.9, 0), (0, Y1, 0), 2.35, 12)
    rod(k, "Glow", (0, Y0 + 1.0, 0), (0, Y1 - 0.5, 0), 2.45, 8)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        shell(k, o, at(a, 3.42, Y0 + 0.05), at(a, 3.42, Y1 - 0.5), 0.95, "Red", 10)
        # a flute between two shells: a black bar with brass shoes
        b = TAU * i / 8
        rod(k, "Hardware", at(b, 4.18, Y0 + 0.8), at(b, 4.18, Y1 - 0.4), 0.3, 6)
        for y in (Y0 + 1.6, Y1 - 1.7):
            spun(k, "Accent", at(b, 4.18, y), at(b, 4.18, y + 0.45), [(0, 0.44), (1, 0.44)], 6)
        for y in (Y0 + 2.75, Y0 + 5.5):
            spun(o, "Detail", at(b, 4.18, y), at(b, 4.18, y + 0.3), [(0, 0.38), (0.5, 0.44), (1, 0.38)], 16)
        # the back plate: a spoke between two bases
        k.slab("Primary", face(at(b, 3.3, Y0 + 0.75), (-math.sin(b), 0, math.cos(b)), at(b, 1, 0), (0, -1, 0)), [(-0.42, -1.2), (0.42, -1.2), (0.28, 1.0), (-0.28, 1.0)], 0.4, 0.1)
        bolt(o, at(b, 3.75, Y0 + 0.35), (0, -1, 0), 0.2, "Accent")
    hoop_y(k, "Primary", Y0 + 0.45, Y0 + 1.1, 4.7, 4.1)
    hoop_y(k, "Accent", Y0 + 0.3, Y0 + 0.55, 4.5, 4.15, c=0.06)
    hoop_y(k, "Primary", -7.55, -6.85, 4.68, 4.36)
    hoop_y(k, "Accent", -7.3, -7.1, 4.8, 4.6, c=0.05)
    drum(k, "Primary", (0, Y1 - 0.45, 0), (0, Y1 + 0.3, 0), 4.7, 16, 0.2)
    hoop_y(k, "Accent", Y1 + 0.2, Y1 + 0.55, 4.25, 3.6, c=0.08)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        for y in (Y0 + 0.78, -7.2, Y1 - 0.08):
            bolt(o, at(a, 4.68, y), at(a, 1, 0), 0.17, "Detail")
        bolt(o, at(a, 3.92, Y1 + 0.3), (0, 1, 0), 0.2, "Accent")
    for y in (Y0 + 0.5, Y0 + 1.05, -7.5, -6.9):
        o.loop("Hardware", [at(TAU * i / 48, 4.71, y) for i in range(48)], 0.05, 6)
    # the hub at the back: a violet eye of fire in a brass crown
    drum(k, "Primary", (0, Y0 + 0.35, 0), (0, Y0 + 1.0, 0), 2.3, 14, 0.18)
    drum(k, "Accent", (0, Y0 + 0.05, 0), (0, Y0 + 0.5, 0), 1.55, 12, 0.12)
    drum(k, "Hardware", (0, Y0 - 0.25, 0), (0, Y0 + 0.2, 0), 1.0, 10, 0.1)
    spun(k, "Glow", (0, Y0 - 0.55, 0), (0, Y0 - 0.2, 0), [(0, 0.35), (1, 0.7)], 10)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        pipe(k, "Secondary", [at(a, 1.35, Y0), at(a, 1.0, Y0 - 0.5), at(a, 0.45, Y0 - 0.65)], lambda t: 0.26 - 0.22 * t, 5, 1)
    for i in range(12):
        bolt(o, at(TAU * i / 12, 1.95, Y0 + 0.35), (0, -1, 0), 0.17, "Detail")
    o.loop("Accent", [at(TAU * i / 40, 1.28, Y0 + 0.05) for i in range(40)], 0.08, 8)


def fittings(o):
    """What only shows close up: rows of rivets on the hoops, knurls, wire wound on the barrel and stitched seams."""
    for y, rad in ((Y0 + 0.62, 4.7), (Y0 + 0.93, 4.7), (-7.42, 4.68), (-6.98, 4.68), (Y1 - 0.25, 4.7), (Y1 + 0.1, 4.7)):
        for i in range(24):
            a = TAU * (i + 0.25) / 24
            bolt(o, at(a, rad - 0.03, y), at(a, 1, 0), 0.08, "Accent" if i % 2 else "Detail")
    for i in range(48):
        a = TAU * i / 48
        rod(o, "Accent" if i % 2 else "Detail", at(a, 2.3, Y0 + 0.5), at(a, 2.3, Y0 + 0.95), 0.08)
        rod(o, "Hardware", at(a, 4.71, -7.22), at(a, 4.83, -7.18), 0.09)
    for y0, y1 in ((2.05, 2.65), (3.65, 4.25), (4.75, 5.45), (6.45, 6.95), (7.45, 7.95), (8.95, 9.3)):
        coil(o, "Detail", (0, y0, BZ), (0, y1, BZ), R + 0.02, 2, 0.06, 8, 20)
    for s in (1, -1):
        for y in (-2.7, -2.0, 0.55, 1.0):
            for x, z in ((0.45, 3.75), (1.15, 3.55), (0.45, -2.6), (1.15, -2.4)):
                if y < -1.5 or y > 0:
                    bolt(o, (s * x, y, z), (0, 0, 1 if z > 0 else -1), 0.09, "Detail")


def talons(k, o):
    """Four ivory claws reach back from the frame and grip the cylinder, one on each corner."""
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        pts = [at(a, 4.2, -2.3), at(a, 5.3, -3.0), at(a, 5.55, -4.8), at(a, 5.4, -6.6), at(a, 4.75, -8.3)]
        path = pipe(k, "Secondary", pts, lambda t: max(0.06, 0.7 * (1 - t**2)), 8, 2)
        # the scaled toe: a brass knuckle at the root and dark bands
        spun(k, "Accent", at(a, 3.7, -2.2), at(a, 4.95, -2.65), [(0, 0.9), (0.7, 0.82), (1, 0.66)], 8)
        n = len(path) - 1
        for t in (0.22, 0.45):
            j = int(n * t)
            d = (path[j + 1] - path[j - 1]).normalized()
            r = 0.7 * (1 - t * t)
            spun(k, "Accent", path[j] - d * 0.2, path[j] + d * 0.2, [(0, r * 1.22), (1, r * 1.18)], 8)
        for t in (0.1, 0.16, 0.56, 0.64):
            j = max(1, int(n * t))
            d = (path[j + 1] - path[j - 1]).normalized()
            r = 0.7 * (1 - t * t)
            spun(o, "Detail", path[j] - d * 0.07, path[j] + d * 0.07, [(0, r * 1.12), (1, r * 1.12)], 14)


def frame_(k, o):
    """The flat frame between the cylinder and the barrel, with the raven's eyes on its flanks."""
    block(k, "Hardware", -1.6, 1.6, -3.1, 0.9, -2.3, 3.4, 0.3)
    for y0, y1, w in ((-3.0, -1.7, 2.0), (0.3, 1.25, 1.85)):
        rings = []
        for yy, less in ((y0, 0.18), (y0 + 0.16, 0), (y1 - 0.16, 0), (y1, 0.18)):
            x, lo, hi = w - less, -2.6 + less, 3.75 - less
            rings.append([(a, yy, b) for a, b in ((-x + 0.7, lo), (x - 0.7, lo), (x, lo + 0.7), (x, hi - 0.7), (x - 0.7, hi), (-x + 0.7, hi), (-x, hi - 0.7), (-x, lo + 0.7))])
        k.loft("Primary", FLAT, rings)
        for s in (1, -1):
            for z in (-1.4, 0.0, 1.4, 2.6):
                bolt(o, (s * w, (y0 + y1) / 2, z), (s, 0, 0), 0.2, "Accent")
            for x in (-0.8, 0.8):
                bolt(o, (x, (y0 + y1) / 2, 3.75 if s > 0 else -2.6), (0, 0, s), 0.2, "Accent")
    for s in (1, -1):
        # the eye: burning, slit, under a feathered brow
        c = lambda d: (s * d, -0.65, 3.05)
        drum(k, "Accent", c(1.45), c(2.0), 0.82, 10, 0.1)
        spun(k, "Glow", c(1.9), c(2.3), [(0, 0.6), (0.6, 0.46), (1, 0.2)], 10)
        k.slab("Hardware", frame((s * 2.22, -0.65, 3.05), (0, s, 0), (0, 0, 1)), [(0, -0.42), (0.14, 0), (0, 0.42), (-0.14, 0)], 0.16, 0.03)
        brow = [(-2.2, 3.85), (-1.5, 4.3), (0.9, 3.95), (1.25, 3.15), (0.35, 3.55)]
        plate(k, "Primary", brow, s * 1.55, s * 2.5, 0.14)
        # three thorns stand up from the brow, each on a brass foot
        for y, z in ((-1.35, 4.27), (-0.45, 4.14), (0.45, 4.01)):
            spun(k, "Accent", (s * 2.05, y, z - 0.25), (s * 2.05, y, z + 0.17), [(0, 0.45), (0.6, 0.45), (1, 0.34)], 8)
            pipe(k, "Secondary", [(s * 2.05, y, z + 0.05), (s * 2.07, y - 0.12, z + 0.43), (s * 2.1, y - 0.45, z + 0.69)], lambda t: 0.34 - 0.3 * t, 7, 2)
        for y, z in ((-1.65, 3.8), (-0.9, 3.8), (0.0, 3.7)):
            bolt(o, (s * 2.5, y, z), (s, 0, 0), 0.13, "Accent")
        hose(o, o, [(s * 1.5, -2.6, -2.3), (s * 2.2, -1.2, -2.9), (s * 1.6, 0.4, -2.7), (s * 0.7, 1.5, -1.6)], 0.2, every=1.1)
        hose(o, o, [(s * 1.4, -1.9, 3.6), (s * 1.3, -0.6, 4.35), (s * 1.0, 0.6, 3.6)], 0.16, every=0.9)
    # fins of fire on the roof and the floor
    for q, z, deep in ((1, 3.4, 0.6), (-1, -2.3, 0.28)):
        block(k, "Glow", -0.5, 0.5, -1.7, 0.3, z - 0.1 * q, z + 0.2 * q)
        for i in range(4):
            y = -1.6 + i * 0.5
            block(k, "Accent" if i % 2 else "Detail", -1.0, 1.0, y, y + 0.22, z - 0.1 * q, z + deep * q, 0.08)
    # below, the fins lie in a frame: two rails between the clamps
    for s in (1, -1):
        block(k, "Primary", s * 0.95, s * 1.45, -1.8, 0.4, -2.75, -2.15, 0.12)
        for y in (-1.3, -0.1):
            bolt(o, (s * 1.2, y, -2.75), (0, 0, -1), 0.14, "Accent")


def front(k, o):
    """One thin barrel over its gas tube, with three clamps, a vented rib and a choke."""
    barrel(k, o, BZ, 0.8, 12.0, R)
    spun(k, "Hardware", (0, 0.8, GZ), (0, 8.7, GZ), [(0, 0.55), (1, 0.55)], 10)
    spun(k, "Accent", (0, 8.5, GZ), (0, 9.5, GZ), [(0, 0.72), (0.5, 0.82), (0.75, 0.6), (1, 0.25)], 10)
    for y in (2.7, 5.5, 8.0):
        rings = []
        for yy, less in ((y, 0.14), (y + 0.12, 0), (y + 0.78, 0), (y + 0.9, 0.14)):
            w, lo, hi = 1.45 - less, GZ - 0.95 + less, BZ + 1.45 - less
            rings.append([(a, yy, b) for a, b in ((-w + 0.6, lo), (w - 0.6, lo), (w * 0.7, lo + 1.7), (w, hi - 0.6), (w - 0.6, hi), (-w + 0.6, hi), (-w, hi - 0.6), (-w * 0.7, lo + 1.7))])
        k.loft("Primary", FLAT, rings)
        for s in (1, -1):
            drum(k, "Accent", (s * 1.3, y + 0.45, BZ), (s * 1.68, y + 0.45, BZ), 0.5, 8, 0.07)
            spun(k, "Glow", (s * 1.62, y + 0.45, BZ), (s * 1.78, y + 0.45, BZ), [(0, 0.24), (1, 0.14)], 6)
            bolt(o, (s * 1.2, y + 0.45, GZ - 0.2), (s, 0, 0), 0.18, "Detail")
            for x in (-0.55, 0.55):
                bolt(o, (x, y + 0.45, BZ + 1.45 if s > 0 else GZ - 0.95), (0, 0, s), 0.14, "Accent")
    # collars between the clamps, and springs on the gas tube
    for y in (1.6, 4.3, 7.0):
        ring_y(k, "Detail", y, y + 0.4, R + 0.2, R - 0.1, BZ, 0.0, 8, 0.08)
    for y0, y1 in ((3.75, 5.35), (6.55, 7.85)):
        ribs(o, o, (0, y0, GZ), (0, y1, GZ), 0.72, 4, "Detail")
        ring_y(k, "Detail", y0 + 0.45, y0 + 0.85, 0.72, 0.4, GZ, 0.0, 8, 0.06)
    # the vented rib on top, on posts, and its bead
    for y in (1.4, 4.45, 6.95, 9.3):
        block(k, "Hardware", -0.18, 0.18, y, y + 0.36, BZ + 0.95, BZ + 1.62)
    bar(k, "Accent", [(1.25, 0, BZ + 1.72, 0.42, 0.14), (9.9, 0, BZ + 1.72, 0.42, 0.14)])
    for i in range(10):
        block(k, "Hardware", -0.3, 0.3, 1.5 + i * 0.84, 1.95 + i * 0.84, BZ + 1.8, BZ + 1.95)
    spun(k, "Secondary", (0, 9.7, BZ + 1.75), (0, 9.7, BZ + 2.3), [(0, 0.22), (0.5, 0.3), (1, 0.08)], 8)
    # the choke: a midnight sleeve with four ivory beaks over the muzzle
    ring_y(k, "Primary", 9.6, 11.0, R + 0.48, R - 0.1, BZ, 0.0, 12, 0.2)
    ring_y(k, "Accent", 9.35, 9.65, R + 0.34, R - 0.1, BZ, 0.0, 12, 0.08)
    for i in range(8):
        a = TAU * i / 8
        e = V((math.cos(a), 0, math.sin(a)))
        mid = V((0, 10.3, BZ)) + e * (R + 0.4)
        if i % 2:
            # a claw: one even curve out of a round brass socket on the choke
            c = V((0, 0, BZ)) + e * (R + 0.6)
            spun(k, "Accent", c + V((0, 10.05, 0)), c + V((0, 10.7, 0)), [(0, 0.36), (0.25, 0.48), (0.8, 0.48), (1, 0.4)], 10)
            pts = [c + V((0, y, 0)) + e * out for y, out in ((10.4, 0.0), (10.95, 0.14), (11.45, 0.08), (11.85, -0.22))]
            pipe(k, "Secondary", pts, lambda t: 0.32 - 0.28 * t, 8, 2)
        else:
            rod(k, "Glow", mid - V((0, 0.4, 0)), mid + V((0, 0.4, 0)), 0.18, 6)
        bolt(o, V((0, 9.9, BZ)) + e * (R + 0.46), e, 0.13, "Accent")
    for s in (1, -1):
        hose(o, o, [(s * 0.55, 0.9, GZ - 0.3), (s * 1.0, 2.0, GZ - 0.9), (s * 0.9, 2.9, GZ - 0.7)], 0.14, every=0.9)
        for y in (3.1, 5.95, 8.4):
            rod(o, "Hardware", (s * 0.7, y, GZ - 0.6), (s * 1.45, y, GZ - 0.6), 0.2)
            drum(o, "Accent", (s * 1.25, y, GZ - 0.6), (s * 1.48, y, GZ - 0.6), 0.3, 10, 0.05)
        chain(o, [(s * 1.35, 3.1, GZ - 0.6), (s * 1.45, 4.4, GZ - 1.8), (s * 1.35, 5.9, GZ - 0.6)], 0.6, 0.09)
        chain(o, [(s * 1.35, 6.0, GZ - 0.6), (s * 1.45, 7.1, GZ - 1.7), (s * 1.35, 8.4, GZ - 0.6)], 0.6, 0.09)


def build():
    b = Remake("WarlordScattergun3", (12, 24, 10), PAINTS, MESHES)
    m = b.main
    m.bevel = 0
    k = b.node("keep", soft=0)
    o = b.node("orn", soft=0, ornament=True)
    cylinder(k, o)
    talons(k, o)
    fittings(o)
    frame_(k, o)
    front(k, o)
    bearing(k, o)
    seeds(m, (0.0, -1.0, 0.5))
    return b
