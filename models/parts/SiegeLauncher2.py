"""Steel Block: a siege grenade launcher bored through square blocks of armor, strung on four bolts as thick as an arm, with a rack of three fat grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, V  # noqa: F401
from parts.SiegeLauncher import E, bearing, grenade, oct_, pin, plate, ring, rivet, rod, scar

GRADE = "Siege"
MUZZLE = (0, 13.9, 0)
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9500

SIDES = (V(1, 0, 0), V(0, 0, 1), V(-1, 0, 0), V(0, 0, -1))


def square(h, c):
    """A square with cut corners around the bore, as (x, z) from the right side upward."""
    return [(h, h - c), (h - c, h), (c - h, h), (-h, h - c), (-h, c - h), (c - h, -h), (h - c, -h), (h, c - h)]


def block(k, ch, y0, y1, h, cut, c=0.24):
    k.loft(ch, FLAT, [[(x, y, z) for x, z in square(hh, cut)] for y, hh in ((y0, h - c), (y0 + c, h), (y1 - c, h), (y1, h - c))])


def bored(k, ch, y0, y1, h, cut, ri, c=0.3):
    """A block with the bore through it."""
    loops = [[(x, y, z) for x, z in square(hh, cut)] for y, hh in ((y0, h - c), (y0 + c, h), (y1 - c, h), (y1, h - c))]
    for y in (y1, y0):
        loops.append([(math.cos(TAU * i / 8 + TAU / 16) * ri, y, math.sin(TAU * i / 8 + TAU / 16) * ri) for i in range(8)])
    k.loft(ch, FLAT, loops + loops[:1], False)


def panel(k, n, y, h, half_w, half_l, ch="Secondary", rivets=True, t=0.45, r=0.36):
    """A slab of armor on one face of a block, with a rivet in each corner."""
    u = n.cross(Vector(Y))
    at = n * (h - 0.06) + V(0, y, 0)
    plate(k, ch, at, Y, u, n, oct_(half_l, half_w, min(half_l, half_w) * 0.3), t, 0.15)
    if rivets:
        for a in (-1, 1):
            for b in (-1, 1):
                rivet(k, at + V(0, a * (half_l - 0.55), 0) + u * b * (half_w - 0.55) + n * t, n, r)
    return at, u


def damper(k, n, u):
    """A short shock absorber that stands on a square foot plate on each of its two walls."""
    at = n * 4.3 + u
    for y, way in ((4.38, 1), (8.42, -1)):
        plate(k, "Secondary", at + V(0, y, 0), X if n.z else Z, n, (0, way, 0), oct_(0.62, 0.62, 0.15), 0.4, 0.1)
    pin(k, "Primary", at + V(0, 4.7, 0), at + V(0, 6.6, 0), 0.5, 8)
    rod(k, "Accent", at + V(0, 6.35, 0), at + V(0, 6.75, 0), [(0, 0.58), (1, 0.58)], 8)
    rod(k, "Detail", at + V(0, 6.7, 0), at + V(0, 8.1, 0), [(0, 0.32), (1, 0.32)], 6)


def build():
    b = Remake("SiegeLauncher2", (14, 28, 14), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)

    # ---- the dark core between the blocks, with the deep bore
    ring(k, "Hardware", -7.2, 8.6, 3.9, 3.5, 8, 0.1, TAU / 16)
    ring(k, "Hardware", 4.0, 8.6, 3.62, 3.3, 14, 0.04)
    ring(k, "Hardware", 8.35, 13.25, 4.45, 3.75, 14, 0.04)
    rod(k, "Hardware", (0, 4.0, 0), (0, 4.6, 0), [(0, 3.4), (1, 3.4)], 14)
    rod(k, "Detail", (0, 4.6, 0), (0, 6.0, 0), [(0, 1.8), (0.5, 1.5), (1, 0.6)], 10)

    # ---- the mouth block: the head of the gun, wider than all behind it, with an oxblood ring around the bore
    bored(k, "Secondary", 8.4, 12.9, 6.65, 2.3, 4.3, 0.4)
    bored(k, "Primary", 12.85, 13.55, 5.4, 2.4, 4.3, 0.2)
    ring(k, "Accent", 13.4, 14.0, 4.75, 3.95, 14, 0.1)
    for i in range(8):
        rivet(k, E(45 * i + 22.5) * 5.15 + V(0, 13.5, 0), (0, 1, 0), 0.36)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rivet(k, (sx * 4.75, 12.9, sz * 4.75), (0, 1, 0), 0.6)
    for n in SIDES:
        at, u = panel(k, n, 10.65, 6.65, 3.0, 1.9, "Primary", False, 0.25)
        for a in (-1, 1):
            for c in (-1, 1):
                rivet(k, at + V(0, a * 1.35, 0) + u * c * 2.45 + n * 0.22, n, 0.24)
        # a keyed block locks the two halves of the slab
        plate(k, "Secondary", at + n * 0.2, Y, u, n,
              [(-1.1, -1.0), (-0.4, -0.6), (0.4, -0.6), (1.1, -1.0), (1.1, 1.0), (0.4, 0.6), (-0.4, 0.6), (-1.1, 1.0)], 0.2, 0.06)

    # ---- the middle block, which holds the bearings, and the rear block
    block(k, "Primary", -3.1, 4.4, 4.75, 1.45)
    block(k, "Primary", -7.3, -4.5, 4.75, 1.45)
    for n in (SIDES[1], SIDES[3]):
        at, u = panel(k, n, 0.65, 4.75, 2.9, 3.3)
        # a hatch with two dogs
        plate(k, "Primary", at + n * 0.4 + V(0, 0.35, 0), Y, u, n, oct_(1.7, 1.7, 0.6), 0.35, 0.1)
        for y in (-0.5, 1.2):
            pin(k, "Hardware", at + n * 0.85 + V(0, y, 0) - u * 1.2, at + n * 0.85 + V(0, y, 0) + u * 1.2, 0.26, 6, 0.06)
            rivet(k, at + n * 1.02 + V(0, y, 0), n, 0.3, "Detail")
        panel(k, n, -5.9, 4.75, 2.9, 1.1, "Secondary", True, 0.4, 0.32)
    for n in (SIDES[0], SIDES[2]):
        u = n.cross(Vector(Y))
        plate(k, "Secondary", n * 4.7, Y, u, n, oct_(2.85, 2.85, 1.0), 0.75, 0.2)
        for y in (-2.3, 2.3):
            for z in (-2.3, 2.3):
                rivet(k, n * 5.42 + V(0, y * 0.94, z * 0.94), n, 0.36)
        panel(k, n, -5.9, 4.75, 2.9, 1.1, "Secondary", True, 0.4, 0.32)
    bearing(k, 2.3, 5.4)

    # ---- the neck: a dark collar and short shock absorbers
    ring(k, "Secondary", 6.0, 6.8, 4.05, 3.5, 8, 0.2, TAU / 16)
    ring(k, "Detail", 5.0, 5.35, 4.0, 3.5, 8, 0.08, TAU / 16)
    for n in SIDES:
        u = n.cross(Vector(Y))
        for s in (-1, 1):
            damper(k, n, u * s * 1.45)

    # ---- the four great bolts, each through a lug on every block
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = V(sx * 4.75, 0, sz * 4.75)
            rod(k, "Detail", c + V(0, -7.4, 0), c + V(0, 8.6, 0), [(0, 0.82), (1, 0.82)], 10)
            # lugs that reach into the blocks
            inward = V(-sx, 0, -sz).normalized()
            side = inward.cross(Vector(Y))
            for y, h in ((-5.9, 0.75), (-2.3, 0.55), (3.6, 0.55)):
                plate(k, "Secondary", c + V(0, y - h, 0), side, inward, (0, 1, 0),
                      [(-0.95, -0.85), (0.95, -0.85), (0.95, 0.55), (0.6, 1.75), (-0.6, 1.75), (-0.95, 0.55)], h * 2, 0.14)
            # collars and nuts
            for y in (0.7, 6.4):
                pin(k, "Hardware", c + V(0, y - 0.5, 0), c + V(0, y + 0.5, 0), 1.04, 10)
                rod(k, "Accent", c + V(0, y - 0.14, 0), c + V(0, y + 0.14, 0), [(0, 1.13), (1, 1.13)], 10)
            for y0, y1 in ((-8.25, -7.2), (7.4, 8.45)):
                pin(k, "Primary", c + V(0, y0, 0), c + V(0, y1, 0), 1.15, 6, 0.2)
            rivet(k, c + V(0, -8.2, 0), (0, -1, 0), 0.62)

    # ---- the breech: lower than the blocks, so the rack sits in its notch
    def stern(ch, y0, y1, x, z0, z1, cut=0.9, c=0.2):
        k.loft(ch, FLAT, [[(px, y, pz) for px, pz in box(-x + d, z0 + d, x - d, z1 - d, cut)] for y, d in ((y0, c), (y0 + c, 0), (y1 - c, 0), (y1, c))])

    stern("Hardware", -13.2, -7.2, 3.9, -4.3, 1.6, 1.0)
    stern("Secondary", -9.0, -7.6, 4.6, -4.9, 2.2, 1.2)
    stern("Primary", -12.0, -10.4, 4.4, -4.7, 2.0, 1.1)
    stern("Secondary", -13.95, -12.8, 4.2, -4.6, 2.0, 1.2)
    for y in (-8.3, -11.2):
        for s in (-1, 1):
            for z in (-2.9, 0.2):
                rivet(k, (s * (4.55 if y > -10 else 4.35), y, z), (s, 0, 0), 0.38)
        for x in (-2.4, 2.4):
            rivet(k, (x, y, -4.85 if y > -10 else -4.65), (0, 0, -1), 0.38)
    for s in (-1, 1):
        rod(k, "Detail", (s * 4.1, -12.9, -1.35), (s * 4.1, -8.9, -1.35), [(0, 0.45), (1, 0.45)], 8)
        pin(k, "Accent", (s * 4.1, -9.95, -1.35), (s * 4.1, -9.55, -1.35), 0.58, 8, 0.08)
    # the end door: a round hatch with a bar across
    pin(k, "Primary", (0, -14.0, -1.4), (0, -13.7, -1.4), 2.2, 10, 0.1)
    plate(k, "Hardware", (0, -13.9, -1.4), X, Z, (0, -1, 0), oct_(1.7, 0.45, 0.2), 0.26, 0.06)
    for x in (-1.15, 1.15):
        rivet(k, (x, -14.0, -1.4), (0, -1, 0), 0.36, "Detail")
    for x in (-3.3, 3.3):
        for z in (-3.6, 0.9):
            rivet(k, (x, -13.95, z), (0, -1, 0), 0.34)

    # ---- the feed: two fat grenades lying open in their cradles
    for x in (-2.4, 2.4):
        grenade(k, (x, -13.65, 3.85), (0, 1, 0), 1.95, 6.5)
        rod(k, "Accent", (x, -13.95, 3.85), (x, -13.6, 3.85), [(0, 0.6), (1, 0.72)], 8)
        for i in range(4):
            t = TAU * i / 4 + TAU / 8
            rivet(k, (x + math.cos(t) * 1.2, -13.62, 3.85 + math.sin(t) * 1.2), (0, -1, 0), 0.3, "Detail")
        # two thick clamps around each, a keyed lock on top
        for y in (-12.45, -10.4):
            loops = [[(x + math.cos(TAU * j / 12) * r, yy, 3.85 + math.sin(TAU * j / 12) * r) for j in range(12)] for yy, r in ((y, 1.85), (y, 2.2), (y + 0.7, 2.2), (y + 0.7, 1.85))]
            k.loft("Primary", FLAT, loops + loops[:1], False)
            plate(k, "Secondary", (x, y - 0.08, 5.95), X, Y, Z, [(-0.75, 0), (0.75, 0), (0.55, 0.86), (-0.55, 0.86)], 0.4, 0.08)
            rivet(k, (x, y + 0.35, 6.35), (0, 0, 1), 0.34)
    for y, h in ((-12.55, 0.9), (-10.5, 0.9)):
        plate(k, "Secondary", (0, y, 0), X, Z, (0, 1, 0), [(-4.55, 1.35), (4.55, 1.35), (4.0, 2.5), (-4.0, 2.5)], h, 0.14)
        rivet(k, (0, y + 0.45, 2.45), (0, 0, 1), 0.45)
    return b
