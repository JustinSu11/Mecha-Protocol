"""What the flak guns share: 12 wide, 14 high, 30 deep, with the pivot in the middle, and an arc of teeth below the body that
raises the barrels. The barrels end 15 studs in front of the pivot."""

import math

from mathutils import Matrix, Vector

from kit.blend import core, shells, side_mount, slots
from kit.launcher import barrel
from kit.weapon import SIDES, right

SIDE, INNER = 6.0, 3.3

# Where the barrels are, and their bore.
STYLES = {
    "Flak": ([(-2.3, 0), (2.3, 0)], 0.85),
    "Airburst": ([(-2.65, 0), (2.65, 0)], 1.25),
    "Pom-pom": ([(x, z) for x in (-2.1, 2.1) for z in (-2.15, 2.15)], 0.72),
    "High angle": ([(-2.0, 0), (2.0, 0)], 0.5),
}


def at(x, z=0.0, y=0.0):
    """Use it with `p.placed()` to build around one barrel as if it were in the middle."""
    return Matrix.Translation((x, y, z))


def cartridge(p, channel, x, z, y0, y1, r):
    """A round with its nose to the front: a rim, a case, a neck and a fuse."""
    steps = [(0, r * 0.9), (0.03, r * 1.08), (0.07, r * 1.08), (0.08, r * 0.88), (0.11, r), (0.55, r), (0.62, r * 0.82), (0.64, r * 0.9)]
    p.turned(channel, (x, y0, z), (x, y1, z), steps + [(0.78, r * 0.78), (0.92, r * 0.42), (0.93, r * 0.3), (1, r * 0.2)], 18)


def base(p, channel="Primary", strip="Glow", scratch="Secondary", back=-10.0, high=4.7, cuts=(-3.4, -2.0)):
    """The black core with its light strip, the two plain shells, the mount and the arc of teeth. The theme goes in front,
    behind and on top."""
    with p.group("Black core with the light strip"):
        core(p, back, 6.0, 2.9, strip)
    with p.group("Upper and lower shell"):
        shells(p, [(-6.2, 3.2, high - 0.6), (-5.6, 3.2, high), (4.0, 3.2, high), (5.2, 3.1, high - 0.8)], channel)
        slots(p, high - 0.02, cuts, 1.3)
    with p.group("Shared weapon mount"):
        side_mount(p, scratch, SIDE, INNER)
    with p.group("Arc of teeth"):
        arc = []
        for i in range(45):
            a = math.radians(208 + i * 2.8)
            reach = 6.8 if i % 4 in (1, 2) else 6.2
            arc.append((math.cos(a) * reach, math.sin(a) * reach))
        for i in range(12, -1, -1):
            a = math.radians(208 + i * 10.3)
            arc.append((math.cos(a) * 4.3, math.sin(a) * 4.3))
        p.slab("Hardware", right(-0.7), arc, 1.4, 0.1, both=True)


def guns(p, style, outside, deep=10.5, sides=24):
    """The barrels of a style. `outside` lists (y, radius) from the back to the mouth. Returns where they are."""
    places, bore = STYLES[style]
    for i, (x, z) in enumerate(places):
        channel, steps = outside(i) if callable(outside) else outside
        with p.placed(at(x, z)):
            y, r = steps[-1]
            barrel(p, channel, steps, r - bore, deep, sides, inside=[(y, bore), (deep, bore - 0.06)])
    return places


def belts(p, case, y=-10.4, reach=4.7, count=7):
    """Two belts of rounds that run up both sides and over the breech, for a pom-pom."""
    for _, s in SIDES:
        path = []
        for i in range(count):
            a = math.radians(-28 + 100 * i / (count - 1))
            x, z = s * math.cos(a) * reach, math.sin(a) * reach
            cartridge(p, case, x, z, y, y + 4.2, 0.55)
            path.append(Vector((x, y + 1.6, z)))
        p.bent("Hardware", path, [1.1] * count, 0.3, (0, 1, 0), 0.05)


def rack(p, case, z, y=-3.4, xs=(-2.1, -0.7, 0.7, 2.1)):
    """Four rounds that lie on top, for twin barrels."""
    for x in xs:
        cartridge(p, case, x, z + 0.62, y, y + 6.2, 0.6)
    for q in (y + 1.0, y + 3.2):
        p.slab("Hardware", Matrix.Translation((0, q, z - 0.1)), [(-2.9, -0.3), (2.9, -0.3), (2.9, 0.3), (-2.9, 0.3)], 0.55, 0.08)


def ring_sight(p, channel, y, z, r=1.35):
    """The sight of a high angle gun: two rings and a cross on a post."""
    p.turned("Hardware", (0, y, z - r - 1.0), (0, y, z - r + 0.1), [(0, 0.45), (0.3, 0.28), (1, 0.24)], 10)
    for q in (r, r * 0.5):
        ring = [(math.cos(math.tau * k / 24) * q, y, z + math.sin(math.tau * k / 24) * q) for k in range(25)]
        p.horn(channel, ring, [0.14] * 3, 6)
    for a in (0, math.pi / 2):
        u = Vector((math.cos(a), 0, math.sin(a))) * r
        p.turned(channel, Vector((0, y, z)) - u, Vector((0, y, z)) + u, [(0, 0.08), (1, 0.08)], 6)
