"""What the mortars share: 16 wide, 20 high, 20 deep, mounted at the bottom. The pipe leans 28 degrees to the front, and it ends
exactly where `src/shared/Barrel.luau` lets the shell out."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT
from kit.kit import along, box
from kit.weapon import right, top, tube

LEAN = math.radians(28)
DECK = -4.8  # the top of the base

# The middle of the mouth as (y, z), the radius of the bore, how long the pipe is, and where the cheeks start.
STYLES = {
    "Mortar": ((4.45, 7.55), 2.6, 13.6, 4.4),
    "Siege mortar": ((3.95, 6.6), 4.0, 11.6, 5.6),
    "Quick fuse": ((5.25, 8.0), 2.15, 14.4, 3.6),
    "Carpet": ((5.6, 8.55), 1.35, 14.6, 5.6),
}
TUBES = (-3.5, 0.0, 3.5)  # where the three pipes of a carpet mortar are


def pipe(style, x=0.0):
    """Use it with `p.placed()`, and draw the pipe like a gun that lies flat: the mouth is at y = 0, the breech at minus its
    length, and z points to the back of the mortar."""
    (y, z), s, c = STYLES[style][0], math.sin(LEAN), math.cos(LEAN)
    return Matrix(((1, 0, 0, x), (0, s, -c, y), (0, c, s, z), (0, 0, 0, 1)))


def gun(p, style, channel, outside, shell="Accent", sides=36):
    """The pipe with its bore, drawn flat, and the nose of a shell in it. `outside` lists (y, radius) from the breech to the mouth."""
    bore = STYLES[style][1]
    y, _ = outside[-1]
    tube(p, channel, [(a, b, b) for a, b in outside + [(y, bore + 0.1), (-7.0, bore)]], 0, sides)
    p.turned("Hardware", (0, outside[0][0] + 0.4, 0), (0, outside[0][0] - 0.8, 0), [(0, bore), (0.5, bore), (0.6, bore * 0.7), (1, bore * 0.6)], 20)
    if shell:
        r = bore * 0.84
        steps = [(0, r), (0.45, r), (0.5, r * 0.93), (0.56, r), (0.75, r * 0.85), (0.9, r * 0.5), (0.92, r * 0.34), (1, r * 0.2)]
        p.turned(shell, (0, -7.4, 0), (0, -1.5 - bore * 0.15, 0), steps, 24)


def bomb(p, channel, a, b, r, fins="Hardware"):
    """A shell with its nose at b and four fins at a."""
    steps = [(0, r * 0.4), (0.04, r * 0.5), (0.24, r * 0.42), (0.4, r * 0.85), (0.5, r), (0.56, r), (0.58, r * 0.92), (0.64, r * 0.92)]
    p.turned(channel, a, b, steps + [(0.66, r), (0.74, r * 0.95), (0.88, r * 0.6), (0.9, r * 0.42), (0.97, r * 0.36), (1, r * 0.2)], 20)
    long = math.dist(a, b)
    place = along(a, b)
    for i in range(4):
        m = place @ Matrix.Rotation(math.pi * (i + 0.5) / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        fin = [(r * 0.3, 0.02 * long), (r * 1.05, 0.0), (r * 1.05, 0.17 * long), (r * 0.3, 0.3 * long)]
        p.slab(fins, m @ Matrix.Translation((0, 0, -r * 0.07)), fin, r * 0.14, 0.03, both=True)


def layer(p, channel, rings, cut=2.4):
    """A flat block that lies on the turntable. `rings` lists (z, half width, half depth) from the bottom up."""
    p.loft(channel, FLAT, [[(x, y, z) for x, y in box(-w, -d, w, d, cut)] for z, w, d in rings])


def base(p, style, channel="Primary", strip="Glow", cheek=None, wall=None):
    """The black turntable and core with the light strip around it, two calm shells, and the two cheeks that hold the pipe.
    `cheek` is their channel, and `wall` their outline as (y, z) around the pivot."""
    inner = STYLES[style][3]
    with p.group("Black turntable"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.6), [(0, 7.0), (0.12, 7.5), (0.8, 7.5), (1, 7.1)], 40)
    with p.group("Black core with the light strip"):
        layer(p, "Hardware", [(-8.7, 6.9, 7.9), (DECK - 0.6, 6.9, 7.9)])
        layer(p, strip, [(-7.05, 7.15, 8.15), (-6.7, 7.15, 8.15)])
    with p.group("Lower and upper shell"):
        layer(p, channel, [(-9.0, 7.3, 8.6), (-8.7, 7.6, 9.0), (-7.75, 7.6, 9.0), (-7.4, 7.3, 8.6)], 2.7)
        layer(p, channel, [(-6.35, 7.3, 8.6), (-6.0, 7.5, 8.9), (DECK - 0.4, 7.3, 8.6), (DECK, 6.8, 8.0)], 2.7)
    with p.group("Two cheeks with the clutch"):
        wall = wall or [(-5.4, DECK - 0.4), (5.0, DECK - 0.4), (4.4, -2.6), (3.0, 2.0), (1.7, 3.3), (-1.7, 3.3), (-3.0, 2.0), (-4.6, -2.6)]
        for s in (1, -1):
            x = inner if s > 0 else -inner - 1.0
            p.slab(cheek or channel, right(x), p.chipped(wall, 1), 1.0, 0.24, both=True)
            p.clutch(s * (inner + 0.95), s * min(inner + 2.7, 7.95), 2.3)
            face = right(inner + 1.02) if s > 0 else right(-inner - 1.02)
            for points in ([(-4.6, -4.0), (-4.0, -2.6), (-3.3, -0.6)], [(4.3, -4.0), (3.8, -2.6), (3.2, -0.6)]):
                p.bent("Accent", [face @ Vector((a, b, 0)) for a, b in points], [0.5] * 3, 0.3, (0, 1, 0), 0.1)


def shells(p, style, channel, z=DECK, y=-7.3, tall=5.6):
    """Four finned shells in a row behind the pipe, for a quick fuse."""
    for x in (-4.8, -1.6, 1.6, 4.8):
        bomb(p, channel, (x, y, z - 0.2), (x, y, z + tall), 1.15)
    p.slab("Hardware", top(z + tall * 0.3), box(-6.3, y - 1.4, 6.3, y + 1.4, 0.6), 0.6, 0.14, both=True)

