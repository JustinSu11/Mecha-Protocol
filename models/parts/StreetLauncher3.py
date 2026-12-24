"""Eight Corners: a street-built bazooka with an eight-sided barrel that grows toward the front, painted in alternating cobalt and
white facets, with four fat grenades lying across a rack on the breech.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V
from parts.StreetLauncher import MESHES, PAINTS, E, Gun

GRADE = "Street"
MUZZLE = (0, 13.9, -1.4)
PLAIN = 9500
Z = -1.4
TURN = math.radians(22.5)  # flat facets look up, down and to the sides
AP, HALF = math.cos(TURN), math.sin(TURN)


def radius(y):
    """The corner radius of the barrel along its length."""
    return 3.05 + (min(max(y, -4.6), 11.4) + 4.6) * 0.103


def build():
    g = Gun("StreetLauncher3", Z)
    k = g.k

    def flat(ch, deg, ys, u0, u1, lift, th):
        """A plate or a stripe on one facet. u goes across it, from -1 to 1 at its corners. It follows the taper."""
        n = E(deg)
        t = V(-n.z, 0, n.x)
        rings = []
        for y in ys:
            r = radius(y)
            a, b = t * u0 * r * HALF, t * u1 * r * HALF
            lo, hi = g.at(deg, y, r * AP + lift), g.at(deg, y, r * AP + lift + th)
            rings.append([lo + a, lo + b, hi + b, hi + a])
        k.loft(ch, FLAT, rings)

    def on(deg, u, y, lift):
        """A point on a facet."""
        n = E(deg)
        return g.at(deg, y, radius(y) * AP + lift) + V(-n.z, 0, n.x) * u

    def band(ch, y0, y1, out, deep=0.5):
        r0, r1 = radius(y0), radius(y1)
        g.ring(ch, [(y0, r0 - deep), (y0, r0 + out - 0.16), (y0 + 0.16, r0 + out), (y1 - 0.16, r1 + out), (y1, r1 + out - 0.16), (y1, r1 - deep)], 8, TURN)

    # ---- the dark eight-sided tube, open and deep
    g.ring("Hardware", [(-4.6, 2.1), (-4.6, 2.95), (11.6, 4.45), (11.6, 3.7), (-0.5, 2.6), (-0.5, 2.1)], 8, TURN)
    g.lathe("Hardware", [(-4.6, 2.4), (-2.0, 2.4)], 8, turn=TURN)
    g.ring("Detail", [(-2.0, 0.9), (-2.0, 1.8), (-1.3, 1.6), (-1.3, 1.1)], 10)

    # ---- two lengths of facet plates: cobalt and white take turns, and swap from the one to the other
    for i in range(8):
        deg = 45 * i
        for part, (y0, y1) in enumerate(((-4.0, 3.4), (5.3, 10.9))):
            cobalt = (i % 2 == 0) == (part == 0) or deg in (90, 270)
            flat("Primary" if cobalt else "Secondary", deg, (y0, y1), -0.86, 0.86, -0.02, 0.36)
            for u, y in ((-0.64, y0 + 0.5), (0.64, y1 - 0.5)):
                g.bolt(on(deg, u * radius(y) * HALF, y, 0.34), E(deg), 0.3, "Detail" if cobalt else "Accent")
    for deg in (90, 270):  # the twin stripe on top and below
        for y0, y1 in ((-3.6, 3.0), (5.6, 10.5)):
            for u in (-0.42, 0.14):
                flat("Secondary", deg, (y0, y1), u, u + 0.28, 0.3, 0.17)
    band("Detail", -4.8, -3.9, 0.5)
    band("Hardware", 3.4, 5.3, 0.14)
    band("Detail", 3.8, 4.9, 0.55)
    band("Accent", 10.9, 11.6, 0.4)
    for deg in range(0, 360, 45):
        g.bolt(on(deg, 0, 4.35, 0.55), E(deg), 0.34, "Hardware")

    # ---- vented and drilled covers on the facets
    for deg in (0, 180):
        g.louvres(face(on(deg, 0, 8.1, 0.3), V(-E(deg).z, 0, E(deg).x), (0, 1, 0), E(deg)), 2.5, 4.4, 3)
    for deg in (45, 135, 225, 315):
        f = face(on(deg, 0, 8.1, 0.3), V(-E(deg).z, 0, E(deg).x), (0, 1, 0), E(deg))
        g.drilled(f, box(-0.95, -1.9, 0.95, 1.9, 0.4), [(0, -0.95), (0, 0.95)], 0.48, "Hardware", 0.3)

    # ---- the mouth: a heavy cobalt octagon with a white lip
    g.ring("Primary", [(11.5, 3.9), (11.5, 5.0), (12.0, 5.55), (13.2, 5.55), (13.4, 5.3), (13.4, 3.95), (12.6, 3.9)], 8, TURN)
    g.ring("Secondary", [(13.3, 3.9), (13.3, 5.15), (13.75, 5.1), (13.95, 4.85), (13.95, 4.05), (13.7, 3.85)], 8, TURN)
    g.ring("Hardware", [(11.3, 3.55), (11.3, 4.15), (13.55, 4.15), (13.55, 3.55)], 8, TURN)  # the dark liner of the mouth
    for deg in range(0, 360, 45):
        g.bolt(g.at(deg, 13.9, 4.4), (0, 1, 0), 0.3, "Hardware")
        n = E(deg)
        k.slab("Detail", face(g.at(deg, 12.6, 5.55 * AP - 0.05), V(-n.z, 0, n.x), (0, 1, 0), n), box(-1.0, -0.4, 1.0, 0.4, 0.16), 0.26, 0.07)

    # ---- the breech: an eight-sided engine block with white end frames and cobalt facets
    g.lathe("Hardware", [(-12.6, 3.15), (-4.7, 3.15)], 8, turn=TURN)
    for y0, y1 in ((-12.7, -11.8), (-5.8, -4.9)):
        g.lathe("Secondary", [(y0, 3.3), (y0 + 0.18, 3.5), (y1 - 0.18, 3.5), (y1, 3.3)], 8, turn=TURN)
    for deg in (0, 180, 225, 315, 270):
        n = E(deg)
        f = face(g.at(deg, -8.8, 3.15 * AP - 0.05), V(-n.z, 0, n.x), (0, 1, 0), n)
        if deg in (0, 180):
            g.drilled(f, box(-1.15, -2.8, 1.15, 2.8, 0.45), [(0, -1.6), (0, 0), (0, 1.6)], 0.55, "Primary", 0.45)
        elif deg == 270:
            g.louvres(f, 2.3, 5.6, 4)
        else:
            k.slab("Primary", f, box(-1.0, -2.8, 1.0, 2.8, 0.45), 0.42, 0.12)
            for y in (-1.7, 0, 1.7):
                k.slab("Secondary", f @ Matrix.Translation((0, y, 0.36)), [(-0.7, -0.55), (0.7, 0.05), (0.7, 0.55), (-0.7, -0.05)], 0.18, 0.03)

    # ---- the back: a cobalt cap and a polished nozzle with heat tint
    g.lathe("Primary", [(-13.4, 2.3), (-12.7, 3.1), (-12.5, 3.1)], 8, turn=TURN)
    for deg in (45, 135, 225, 315):
        g.bolt(g.at(deg, -13.4, 1.95), (0, -1, 0), 0.3)
    g.tip((0, -13.1, Z), (0, -1, 0), 0.9, 1.3)

    g.bearing(3.95, "Secondary")

    # ---- the feed: four fat grenades lie across a rack, nose to the left and to the right in turn
    k.slab("Hardware", frame((0, -8.6, 1.4), (1, 0, 0), (0, 1, 0)), box(-2.2, -4.0, 2.2, 3.9, 0.4), 0.9, 0.15)
    k.slab("Hardware", frame((0, -8.6, 2.2), (1, 0, 0), (0, 1, 0)), box(-1.0, -4.2, 1.0, 4.1, 0.2), 1.35, 0.1)
    for side in (1, -1):
        x = side * 1.6
        for z in (2.2, 3.35):  # two chords
            k.slab("Detail", frame((x, -8.6, z), (1, 0, 0), (0, 1, 0)), box(-0.45, -4.55, 0.45, 4.45, 0.12), 0.45, 0.1)
        for y0, y1 in ((-4.35, -3.7), (-1.7, 1.7), (3.8, 4.45)):  # posts, with an opening between each two
            k.slab("Detail", frame((x, -8.6, 2.55), (1, 0, 0), (0, 1, 0)), box(-0.45, y0, 0.45, y1, 0.08), 0.85, 0.06)
        f = face((side * 2.0, -8.6, 3.0), (0, 1, 0), (0, 0, 1), (side, 0, 0))
        k.slab("Primary", f, box(-1.5, -0.72, 1.5, 0.72, 0.3), 0.3, 0.08)
        for u in (-0.9, 0.9):
            g.bolt(f @ V(u, 0, 0.3), (side, 0, 0), 0.3, "Accent")
    for i, y in enumerate((-12.0, -9.6, -7.2, -4.8)):
        s = 1 if i % 2 else -1
        g.grenade((-3.6 * s, y, 4.7), (3.6 * s, y, 4.7), 1.2, "Secondary", "Primary", 14)
    for x in (-1.6, 1.6):  # a chrome strap over all four, bolted down at both ends
        pts = [V(x, y, z) for y, z in ((-12.65, 1.75), (-13.45, 3.3), (-13.45, 5.2), (-12.6, 6.05), (-4.2, 6.05), (-3.4, 5.2), (-3.3, 1.7))]
        k.bent("Hardware", pts, [0.45] * len(pts), 0.3, (1, 0, 0))
        for y in (-10.8, -6.0):
            g.bolt((x, y, 6.15), (0, 0, 1), 0.34, "Accent")
        for y0, y1, at in ((-12.95, -11.8, -12.2), (-3.85, -2.7, -2.95)):
            k.slab("Hardware", frame((x, 0, 1.5), (1, 0, 0), (0, 1, 0)), box(-0.55, y0, 0.55, y1, 0.15), 0.55, 0.08)
            g.bolt((x, at, 2.05), (0, 0, 1), 0.27, "Accent")

    # ---- two coil-over dampers on the upper shoulders, from the breech to the middle band
    for deg in (60, 120):
        g.coilover(g.at(deg, -4.3, 4.6), g.at(deg, 4.3, 5.5), 0.7)
        k.bent("Hardware", [g.at(deg, -4.4, 2.8), g.at(deg, -4.4, 4.85)], [1.0, 0.8], 0.8, (0, 1, 0))
        k.bent("Hardware", [g.at(deg, 4.35, 3.8), g.at(deg, 4.35, 5.55)], [1.0, 0.8], 0.8, (0, 1, 0))

    # ---- two polished pipes low on the sides, out of the middle band and past the breech
    for deg in (225, 315):
        pts = [g.at(deg, 4.2, 3.9), g.at(deg, 2.2, 4.75), g.at(deg, -4.0, 4.6), g.at(deg, -11.2, 4.45)]
        g.line(pts, 0.66, "Detail", 8, 2)
        g.tip(g.at(deg, -11.1, 4.45), (0, -1, 0), 2.6, 0.76)
        for y, r in ((0.6, 4.7), (-3.6, 4.62), (-8.4, 4.5)):
            g.collar(g.at(deg, y, r), (0, 1, 0), 0.9, 0.6, "Accent" if y == -8.4 else "Hardware")
            k.bent("Hardware", [g.at(deg, y, 2.7), g.at(deg, y, r - 0.6)], [0.7, 0.7], 0.45, (0, 1, 0))

    # ---- braided lines from the breech into the rack
    for s in (1, -1):
        g.hose([V(s * 2.6, -11.6, 0.2), V(s * 3.9, -11.0, 0.9), V(s * 3.6, -7.4, 2.5), V(s * 2.0, -6.6, 2.0)], 0.28)
    return g.b
