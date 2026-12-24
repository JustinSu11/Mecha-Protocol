"""Comet Trail: a burning boulder that breaks apart behind the hub, and rails that stream out of it like a comet.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionRailgun import A, bar, block, bolt, cell, conductor, drum, fang, hose, hub, made, plate, rod, studs

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#433a36",  # burnt rock
    "Secondary": "#91806e",  # broken rock
    "Accent": "#d2591c",  # flame iron
    "Hardware": "#151418",
    "Detail": "#a6a09a",
}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")}
GLOW = "#ff7412"
PLAIN = 9000
V = Vector
MID = V((0, -15.0, 0))  # the middle of the boulder
ROCK = [(-1, -0.45), (-0.7, -1), (0.6, -0.9), (1, -0.3), (0.85, 0.65), (0.15, 1), (-0.8, 0.7)]


def inside(p):
    """Keeps a point in the block, so that the whole gun isn't squeezed and the bearings reach its sides."""
    return (min(4.97, max(-4.97, p[0])), max(-23.98, p[1]), min(4.97, max(-4.97, p[2])))


def rock(k, ch, stations):
    """A lump of broken rock along y: (y, x, z, half width, half height) with seven uneven sides."""
    bar(k, ch, stations, ROCK)


def chunk(k, o, way, corners, ch, far, dice):
    """One piece of the broken boulder: a thick shard that floats off the fire, with a crater rock on top of it."""
    way = V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    n = len(corners)
    rings = []
    for deep, share in ((far - 1.45, 0.62), (far - 0.35, 1.0), (far, 0.76)):
        rings.append([inside(MID + way * (deep + dice.uniform(-0.12, 0.12)) + (u * x + v * z) * share) for x, z in corners])
    k.loft(ch, FLAT, rings)
    top = MID + way * (far - 0.12)
    low = [top + (u * math.cos(TAU * i / 5) + v * math.sin(TAU * i / 5)) * dice.uniform(0.6, 0.95) for i in range(5)]
    high = [top + way * 0.42 + (p - top) * 0.45 + u * 0.15 for p in low]
    k.loft("Secondary" if ch == "Primary" else "Primary", FLAT, [[inside(p) for p in low], [inside(p) for p in high]])
    for i in (0, n // 2):
        x, z = corners[i]
        bolt(o, V(inside(MID + way * far + (u * x + v * z) * 0.62)) - way * 0.42, way, 0.24, "Accent")


def boulder(k, o):
    """Twelve shards around a core of fire, one for each face of a ball cut in twelve, with light in every crack."""
    spun(k, "Glow", MID - yv(3.5), MID + yv(3.5), [(0, 0.9), (0.18, 2.6), (0.4, 3.35), (0.62, 3.35), (0.82, 2.6), (1, 0.9)], 12)
    dice = random.Random(7)
    f = (1 + 5**0.5) / 2
    ways = [V(p) for a in (-1, 1) for b in (-f, f) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    for i, way in enumerate(ways):
        way = way.normalized()
        # The boulder is as wide as the block on the flanks, the top and the bottom.
        far = 4.75 + dice.uniform(-0.25, 0.25) + 0.55 * abs(way.y)
        size = 2.85 if i % 2 else 2.6
        turn = dice.uniform(0, TAU)
        corners = [(math.cos(turn + TAU * j / 5) * size * dice.uniform(0.82, 1.08), math.sin(turn + TAU * j / 5) * size * dice.uniform(0.82, 1.08)) for j in range(5)]
        chunk(k, o, way, corners, "Primary" if i % 3 else "Secondary", far, dice)
    # What is left of the old iron cage: three bent straps with bolts, around the cracks.
    for tilt in (0.35, -1.0, 2.0):
        e = V((math.cos(tilt), 0, math.sin(tilt)))
        pts = [MID + e * 3.6 * math.sin(a) + yv(3.6 * math.cos(a)) for a in [TAU * i / 14 for i in range(15)]]
        pipe(k, "Hardware", pts, 0.3, 4, 1)
        for p in pts[1:14:3]:
            bolt(o, p, p - MID, 0.3)


def debris(k, o):
    """What breaks off behind: the burnt stem of the comet with rocks that hang on iron rods from it."""
    drum(k, "Hardware", (0, -22.3, 0), (0, -18.6, 0), 1.0, 8, 0.2)
    drum(k, "Accent", (0, -20.8, 0), (0, -20.0, 0), 1.35, 8, 0.2)
    drum(k, "Glow", (0, -22.7, 0), (0, -22.2, 0), 0.75, 8, 0.1)
    for y, x, z, r in ((-21.6, 2.5, 1.9, 1.15), (-22.6, -2.2, -1.2, 0.95), (-21.0, -1.5, 2.9, 0.8), (-21.4, 1.3, -2.8, 0.9), (-23.0, 0.5, 1.8, 0.65), (-19.6, -3.3, 1.0, 0.7)):
        rod(k, "Hardware", (0, -20.4, 0), (x, y, z), 0.3, 4)
        rock(k, "Primary" if r > 0.85 else "Secondary", [(y - r, x, z, r * 0.3, r * 0.3), (y - r * 0.3, x + 0.2, z, r, r * 0.9), (y + r * 0.4, x, z + 0.2, r * 0.85, r), (y + r, x - 0.1, z, r * 0.25, r * 0.3)])
        fang(k, "Accent", [(x, y - r * 0.5, z), (x * 1.04, y - r - 0.5, z * 1.04), (x * 1.02, max(-23.7, y - r - 1.3), z * 1.02)], [r * 0.5, r * 0.3, 0.03], 4)


def flame(k, pts, wide, thick, ch="Accent"):
    """A streamer of the trail: a flat tongue that waves out from the boulder and ends in a point."""
    rings = []
    for i, p in enumerate(pts):
        w = wide * (1 - i / (len(pts) - 0.82))
        t = thick * (1 - 0.7 * i / (len(pts) - 1))
        p = V(p)
        out = V((p.x, 0, p.z)).normalized()
        side = V((-out.z, 0, out.x))
        rings.append([tuple(p - side * w), tuple(p + out * t), tuple(p + side * w), tuple(p - out * t)])
    k.loft(ch, FLAT, rings)


def trail(k, o):
    """The tongues of fire that stream forward from the front of the boulder: each lies down on the hub or a rail and ends there."""
    # Over and under: broad tongues that press on the hub and lick along the first rock of each rail.
    for s in (-1, 1):
        flame(k, [(0, -11.6, s * 4.55), (0.45, -8.4, s * 4.4), (-0.2, -4.6, s * 4.3), (0.15, -1.0, s * 3.75), (-0.1, 2.6, s * 4.0), (0, 6.0, s * 4.45)], 1.45, 0.42)
        # Iron straps with bolts that hold the tongue down, and a slit of light between each two.
        for x, y, z, w in ((0.45, -8.4, 4.4, 1.28), (-0.2, -4.6, 4.3, 0.98), (0.15, -1.0, 3.75, 0.72), (-0.1, 2.6, 4.0, 0.45)):
            block(k, "Hardware", x - w, x + w, y - 0.32, y + 0.32, s * (z - 0.5), s * (z + 0.46), 0.12)
            bolt(o, (x, y, s * (z + 0.42)), (0, 0, s), 0.12, "Accent")
        for x, y, z in ((0.12, -6.5, 4.52), (-0.02, -2.8, 4.18)):
            bar(k, "Glow", [(y - 1.0, x, s * z, 0.06, 0.12), (y, x, s * (z + 0.03), 0.3, 0.2), (y + 1.0, x, s * (z - 0.05), 0.06, 0.12)], [(-1, -1), (1, -1), (1, 1), (-1, 1)])
    for x in (-1, 1):
        for s in (-1, 1):
            flame(k, [(x * 3.3, -12.0, s * 3.3), (x * 3.55, -9.0, s * 3.75), (x * 2.9, -5.8, s * 3.45), (x * 2.4, -2.8, s * 3.3), (x * 2.0, 0.2, s * 3.35)], 0.9, 0.36)


def rail(k, o, s):
    Z_ = lambda v: s * v
    conductor(k, o, s, -5.2, 23.5, "Accent")
    bar(k, "Hardware", [(y, 0, Z_(z), w, h) for y, z, w, h in ((-10.5, 2.3, 0.9, 0.6), (8.0, 2.1, 0.85, 0.45), (18.0, 1.85, 0.6, 0.3), (22.4, 1.45, 0.35, 0.18))])
    # Rocks torn out of the boulder that trail along the back of the rail, smaller and smaller toward the muzzle.
    dice = random.Random(3 if s > 0 else 11)
    for i, (y0, y1, w, z, h) in enumerate(((2.6, 6.6, 1.75, 3.15, 0.8), (7.4, 11.2, 1.55, 2.95, 0.72), (12.0, 15.2, 1.3, 2.65, 0.6), (15.9, 18.6, 1.05, 2.4, 0.5), (19.3, 21.4, 0.8, 2.05, 0.4))):
        x = dice.uniform(-0.2, 0.2)
        ch = "Secondary" if i % 2 else "Primary"
        rock(k, ch, [(y0, x, Z_(z), w * 0.7, h * 0.65), (y0 + 1.0, -x, Z_(z + 0.25), w, h), (y1 - 0.8, x, Z_(z + 0.1), w * 0.82, h * 0.8), (y1, 0, Z_(z - 0.2), w * 0.3, h * 0.3)])
        # A tongue of fire that leaps off each rock, forward.
        flame(k, [(0, y0 + 1.2, Z_(z + h * 0.9)), (0.25, y0 + 2.8, Z_(z + h + 0.65)), (0, y1 + 1.4, Z_(z + h + 0.35))], w * 0.45, 0.22)
        # Light in the crack under the rock.
        block(k, "Glow", -w * 0.62, w * 0.62, y0 + 0.9, y1 - 0.8, Z_(z - h * 0.75), Z_(z - h * 0.75 - 0.35))
        for x_ in (-1, 1):
            plate(k, "Primary" if i % 2 else "Secondary", [(y0 + 0.4, Z_(z - 0.55)), (y0 + 1.3, Z_(z - 1.5)), (y1 - 0.9, Z_(z - 1.3)), (y1 - 0.2, Z_(z - 0.7)), (y1 - 1.2, Z_(z - 0.15))], x_ * (w * 0.68), x_ * (w * 0.68 + 0.42), 0.12)
            bolt(o, (x_ * (w * 0.68 + 0.42), (y0 + y1) / 2, Z_(z - 0.85)), (x_, 0, 0), 0.2, "Accent")
    # The point of the rail glows like a hot iron.
    k.loft("Accent", FLAT, [[(-w, y, Z_(z0)), (w, y, Z_(z0)), (w, y, Z_(z1)), (0, y, Z_(z1 + 0.25)), (-w, y, Z_(z1))] for y, w, z0, z1 in ((21.8, 0.75, 0.98, 1.95), (24.0, 0.1, 0.62, 0.8))])


def clamp(k, o, y, top):
    """An iron clamp with a knob of rock at each end."""
    for x in (-1, 1):
        block(k, "Hardware", x * 1.28, x * 1.88, y - 0.45, y + 0.45, -top, top, 0.14)
        block(k, "Accent", x * 1.7, x * 2.2, y - 0.56, y + 0.56, -1.2, 1.2, 0.18)
        for z in (-0.65, 0.65):
            bolt(o, (x * 2.2, y, z), (x, 0, 0), 0.22)
        for s in (-1, 1):
            rock(k, "Secondary", [(y - 0.7, x * 1.6, s * top, 0.25, 0.25), (y, x * 1.7, s * top, 0.62, 0.55), (y + 0.65, x * 1.6, s * top, 0.3, 0.25)])
    for s in (-1, 1):
        block(k, "Hardware", -1.88, 1.88, y - 0.48, y + 0.48, s * (top - 0.32), s * (top + 0.25), 0.12)


def feed(k, o):
    """The capacitor cells between the boulder and the hub, fed by the fire through thick cables."""
    bar(k, "Hardware", [(y, 0, 0, 1.6, 1.9) for y in (-11.6, -4.6)])
    for x in (-1, 1):
        for s in (-1, 1):
            cell(k, o, x * 2.35, s * 1.95, -11.2, -4.6, "Secondary", "Hardware")
        hose(k, o, [(x * 3.0, -11.6, -0.3), (x * 3.95, -9.4, -0.5), (x * 3.95, -6.6, -0.5), (x * 2.5, -4.6, -0.7)], 0.32, "Hardware", band="Accent")
        block(k, "Primary", x * 1.6, x * 3.5, -8.3, -7.5, -0.35, 0.35, 0.1)
    for s in (-1, 1):
        for y0, y1 in ((-10.9, -8.2), (-7.6, -4.9)):
            rock(k, "Primary", [(y0, 0, s * 3.2, 0.9, 0.45), (y0 + 0.8, 0.15, s * 3.45, 1.55, 0.75), (y1, -0.1, s * 3.2, 1.0, 0.5)])
            bolt(o, (0, (y0 + y1) / 2, s * 4.1), (0, 0, s), 0.28, "Accent")
        rod(k, "Detail", (0, -11.4, s * 2.2), (0, -4.6, s * 2.2), 0.55, 6)


def build():
    b, k, o = made("ExtinctionRailgun3", PAINTS, dict(Primary=(0.15, 0.8), Secondary=(0.1, 0.75), Accent=(0.5, 0.4), Hardware=(0.5, 0.4), Detail=(0.85, 0.35)))
    for s in (1, -1):
        rail(k, o, s)
    for y, top in ((7.0, 2.5), (11.6, 2.35), (18.95, 1.95)):
        clamp(k, o, y, top)
    hub(k, o, "Primary", "Hardware", "Accent")
    feed(k, o)
    boulder(k, o)
    debris(k, o)
    trail(k, o)
    studs(b.main, [(-1.0 + 0.4 * i, -1.6, -3.55) for i in range(6)], (0, 0, -1))
    return b
