"""What the flak guns share: 12 wide, 14 high, 30 deep, and an arc of teeth below the body that raises the barrels."""

import math

from mathutils import Matrix

from kit.kit import box, inset
from kit.weapon import breech_cap, cheeks, collar, cross, left, right, top, tube

SIDE, INNER = 6.0, 3.3

# Where the barrels are, how thick they are, their bore, and where they leave the body.
STYLES = {
    "Flak": ([(-2.3, 0), (2.3, 0)], 1.2, 0.85, 1.0),
    "Airburst": ([(-2.65, 0), (2.65, 0)], 1.65, 1.25, 2.0),
    "Pom-pom": ([(x, z) for x in (-2.1, 2.1) for z in (-2.15, 2.15)], 1.0, 0.72, 5.0),
    "High angle": ([(-2.0, 0), (2.0, 0)], 0.78, 0.5, -1.0),
}


def at(x, z=0.0, y=0.0):
    """Use it with `p.placed()` to build around one barrel as if it were in the middle."""
    return Matrix.Translation((x, y, z))


def cartridge(p, channel, x, z, y0, y1, r):
    """A round with its nose to the front: a rim, a case, a neck and a fuse."""
    steps = [(0, r * 0.9), (0.03, r * 1.08), (0.07, r * 1.08), (0.08, r * 0.88), (0.11, r), (0.55, r), (0.62, r * 0.82), (0.64, r * 0.9)]
    p.turned(channel, (x, y0, z), (x, y1, z), steps + [(0.78, r * 0.78), (0.92, r * 0.42), (0.93, r * 0.3), (1, r * 0.2)], 18)


def base(p, style, left_plate, right_plate, chips=(2, 1)):
    """The body, the arc, the barrels and what shows the style. The guns of one style share these two meshes, so add nothing
    else to Secondary and Hardware. The plates need at least 4.7 studs on every side of the pivot."""
    p.shared = {"Secondary", "Hardware"}
    barrels, r, bore, y0 = STYLES[style]
    cheeks(p, left_plate, right_plate, chips, SIDE, INNER, 4.3)
    p.band("Accent", right(INNER + 0.6), right_plate, 0.35, 0.72, 0, 0.16)
    p.rivets(right(INNER + 0.6), inset(right_plate, 0.53), 0.14)
    p.band("Accent", left(-INNER - 0.6), left_plate, 0.12, 0.42, 0, 0.16)
    body = [(-12.6, -2.7), (-10.6, -4.1), (3.4, -4.1), (5.4, -2.6), (5.4, 2.6), (3.4, 4.1), (-10.6, 4.1), (-12.6, 2.7)]
    p.slab("Secondary", right(-INNER + 0.2), body, 2 * INNER - 0.4, 0.35, both=True)
    breech_cap(p, -12.5, 1.7, 2.35, 8, -15)

    arc = []
    for i in range(45):
        a = math.radians(203 + i * 2.8)
        reach = 6.8 if i % 4 in (1, 2) else 6.3
        arc.append((math.cos(a) * reach, math.sin(a) * reach))
    for i in range(12, -1, -1):
        a = math.radians(203 + i * 10.3)
        arc.append((math.cos(a) * 3.9, math.sin(a) * 3.9))
    p.slab("Hardware", right(-0.7), arc, 1.4, 0.1, both=True)

    for x, z in barrels:
        with p.placed(at(x, z)):
            steps = [(y0, r * 1.3), (y0 + 2.6, r * 1.3), (y0 + 3.0, r), (14.8, r), (15, r - 0.1), (15, bore + 0.06), (6.0, bore)]
            tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=26)
            _details(p, style, r)
    _extras(p, style)


def _details(p, style, r):
    """What sits on every barrel."""
    if style == "Flak":
        for k in range(6):
            collar(p, "Hardware", 6.2 + k * 0.62, 6.55 + k * 0.62, r, r, 0.4, sides=26, chamfer=0.08)
        for y, thick in ((11.6, 0.5), (12.7, 0.58), (13.8, 0.66)):
            collar(p, "Hardware", y, y + 0.62, r - 0.05, r - 0.05, thick, sides=26)
    elif style == "Airburst":
        # A wide brake with two chambers. Bars hold its rings apart.
        for y, thick in ((10.4, 0.45), (12.2, 0.62), (14.0, 0.68)):
            collar(p, "Hardware", y, y + 0.9, r - 0.05, r - 0.05, thick, sides=8, chamfer=0.14)
        for k in range(8):
            a = math.pi * (k + 0.5) / 4
            c, s = math.cos(a) * (r + 0.28), math.sin(a) * (r + 0.28)
            p.turned("Hardware", (c, 10.8, s), (c, 14.5, s), [(0, 0.2), (1, 0.2)], 8)
    elif style == "Pom-pom":
        for k in range(5):
            collar(p, "Hardware", 8.4 + k * 0.6, 8.7 + k * 0.6, r - 0.05, r - 0.05, 0.36, sides=22, chamfer=0.08)
        cone = [(12.0, r - 0.05), (12.0, r + 0.2), (14.7, r + 0.62), (15, r + 0.55), (15, r + 0.3), (14.0, r - 0.05)]
        tube(p, "Hardware", [(y, w, w) for y, w in cone], sides=26, caps=False)
    else:
        # A jacket with rows of holes, and a small cone at the mouth.
        collar(p, "Hardware", 1.6, 8.6, r, r, 0.42, sides=8, chamfer=0.14)
        cone = [(12.9, r - 0.05), (12.9, r + 0.12), (14.8, r + 0.5), (15, r + 0.42), (15, r + 0.2), (14.2, r - 0.05)]
        tube(p, "Hardware", [(y, w, w) for y, w in cone], sides=24, caps=False)


def _extras(p, style):
    """What sits on the body."""
    if style == "Flak":
        # The rack: two clips of rounds over the breech.
        for x in (-1.45, 1.45):
            for z in (4.75, 6.1):
                cartridge(p, "Hardware", x, z, -11.4, -4.6, 0.62)
            for y in (-10.8, -8.4):
                clip = [(x - 0.95, 3.9), (x + 0.95, 3.9), (x + 0.95, 6.5), (x + 0.6, 6.5), (x + 0.6, 4.4), (x - 0.6, 4.4), (x - 0.6, 6.5), (x - 0.95, 6.5)]
                p.slab("Hardware", cross(y), clip, 0.5, 0.05, both=True)
        for x in (-0.55, 0.55):
            p.turned("Hardware", (x, 3.0, -2.2), (x, 11.0, -1.5), [(0, 0.5), (0.55, 0.5), (0.57, 0.3), (0.95, 0.3), (1, 0.4)], 14)
        p.slab("Hardware", cross(10.9), box(-2.6, -1.95, 2.6, -1.0, 0.3), 0.7, 0.1, both=True)
    elif style == "Airburst":
        # Fat rounds on both sides of the breech, in two straps.
        for x in (-4.5, 4.5):
            for z in (-1.75, 1.45):
                cartridge(p, "Hardware", x, z, -13.6, -5.3, 1.35)
            for y in (-11.9, -9.4):
                s = 1 if x > 0 else -1
                strap = [(2.8, -3.3), (5.1, -3.3), (5.95, -2.5), (5.95, 2.2), (5.1, 3.0), (2.8, 3.0)]
                p.slab("Hardware", cross(y), [(a * s, b) for a, b in strap[::s]], 0.55, 0.1, both=True)
    elif style == "Pom-pom":
        # A plate that holds the four barrels, with two belts that feed them from above.
        p.slab("Hardware", cross(6.9), box(-3.6, -3.7, 3.6, 3.7, 1.0), 1.3, 0.2, both=True)
        for s in (-1, 1):
            path = [(-11.2, 4.6), (-9.9, 5.4), (-8.5, 5.9), (-7.1, 6.0), (-5.7, 5.8), (-4.4, 5.3), (-3.2, 4.6)]
            for y, z in path:
                steps = [(0, 0.4), (0.06, 0.5), (0.6, 0.5), (0.68, 0.36), (0.9, 0.3), (1, 0.12)]
                p.turned("Hardware", (s * 0.5, y, z), (s * 2.9, y, z), steps, 14)
            p.horn("Hardware", [(s * 1.5, y, z) for y, z in path], [0.62], 8, 0.5, (1, 0, 0))
    else:
        # The ring sight on its post.
        collar(p, "Hardware", -3.3, -2.8, 1.2, 1.2, 0.26, z=5.4, sides=30, chamfer=0.08)
        collar(p, "Hardware", -3.2, -2.9, 0.42, 0.42, 0.16, z=5.4, sides=20, chamfer=0.05)
        for turn in range(4):
            a = math.pi * (turn + 0.5) / 2
            c, s = math.cos(a), math.sin(a)
            p.turned("Hardware", (c * 0.45, -3.05, 5.4 + s * 0.45), (c * 1.3, -3.05, 5.4 + s * 1.3), [(0, 0.08), (1, 0.08)], 8)
        p.slab("Hardware", cross(-2.7), [(-0.9, 3.8), (0.9, 3.8), (0.4, 4.4), (-0.4, 4.4)], 0.7, 0.1, both=True)
        p.slab("Hardware", top(3.9), box(-0.7, 1.2, 0.7, 3.0, 0.2), 1.3, 0.2)
        p.slab("Hardware", cross(8.9), box(-2.5, -0.75, 2.5, 0.75, 0.3), 0.8, 0.12, both=True)


def roof(p, y0, y1, w=3.0, depth=0.9, **kw):
    """Armor on top of the body, with a nose to the front."""
    p.armor("Primary", top(4.0), [(-w, y0), (w, y0), (w, y1 - 1.4), (w - 1.4, y1), (-w + 1.4, y1), (-w, y1 - 1.4)], depth, **kw)
