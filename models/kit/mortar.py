"""What the mortars share: 16 wide, 20 high, 20 deep, mounted at the bottom. The pipe leans 28 degrees to the front, and it ends
exactly where `src/shared/Barrel.luau` lets the shell out."""

import math

from mathutils import Matrix

from kit.kit import along, box, inset
from kit.weapon import cross, left, right, top, tube

LEAN = math.radians(28)
DECK = -7.2  # the top of the base plate

# The middle of the mouth as (y, z), the radius of the pipe and of its bore, how long the pipe is, and where its towers stand
# and how thick they are.
STYLES = {
    "Mortar": ((4.45, 7.55), 3.4, 2.6, 14.0, 4.3, 1.1),
    "Siege mortar": ((3.95, 6.6), 4.9, 4.0, 11.8, 5.3, 0.6),
    "Quick fuse": ((5.25, 8.0), 2.6, 2.15, 15.0, 3.3, 1.1),
    "Carpet": ((5.6, 8.55), 1.65, 1.35, 15.2, 5.3, 0.6),
}
TUBES = (-3.5, 0.0, 3.5)  # where the three pipes of a carpet mortar are


def pipe(style, x=0.0):
    """Use it with `p.placed()`, and draw the pipe like a gun that lies flat: the mouth is at y = 0, the breech at minus its
    length, and z points to the back of the mortar."""
    (y, z), s, c = STYLES[style][0], math.sin(LEAN), math.cos(LEAN)
    return Matrix(((1, 0, 0, x), (0, s, -c, y), (0, c, s, z), (0, 0, 0, 1)))


def rod(p, a, b, r, out=0.45, channel="Hardware"):
    """A cylinder and its rod in one channel, so that guns of one style can share them."""
    m = [a[i] + (b[i] - a[i]) * (1 - out) for i in range(3)]
    steps = [(0, r * 0.7), (0.04, r), (0.12, r), (0.14, r * 0.86), (0.8, r * 0.86), (0.82, r * 1.12), (0.95, r * 1.12), (1, r * 0.8)]
    p.turned(channel, a, m, steps, 18)
    p.turned(channel, m, b, [(0, r * 0.5), (0.8, r * 0.5), (0.83, r * 0.85), (0.97, r * 0.85), (1, r * 0.6)], 14)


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


def base(p, style, plate, chips=1):
    """The turntable, the towers, the pipe and what shows the style. The mortars of one style share these two meshes, so add
    nothing else to Secondary and Hardware. `plate` is the armor on both towers, as (y, z) around the pivot."""
    p.shared = {"Secondary", "Hardware"}
    _, r, bore, long, inner, thick = STYLES[style]
    ring = [(0, 6.9), (0.08, 7.5), (0.34, 7.5), (0.42, 6.9), (0.6, 6.9), (0.68, 7.5), (0.94, 7.5), (1, 7.0)]
    p.turned("Hardware", (0, 0, -10), (0, 0, -8.2), ring, 48)
    p.slab("Secondary", top(-8.3), box(-7.7, -9.4, 7.7, 9.4, 3.2), DECK + 8.3, 0.25, both=True)
    tower = [(-5.6, -7.4), (5.6, -7.4), (5.0, -5.2), (2.9, 1.6), (1.6, 2.9), (-1.6, 2.9), (-2.9, 1.6), (-5.0, -5.2)]
    for x in (inner, -inner - thick):
        p.slab("Secondary", right(x), tower, thick, 0.15, both=True)
    face = inner + thick
    p.slab("Primary", right(face - 0.05), p.chipped(plate, chips), 0.65, 0.24)
    p.slab("Primary", left(-face + 0.05), p.chipped([(-a, b) for a, b in reversed(plate)], chips), 0.65, 0.24)
    for place, outline in ((right(face + 0.6), plate), (left(-face - 0.6), [(-a, b) for a, b in reversed(plate)])):
        p.band("Accent", place, outline, 0.35, 0.72, 0, 0.16)
        p.rivets(place, inset(outline, 0.53), 0.14)
    for s in (1, -1):
        p.clutch(s * (face + 0.55), s * min(face + 2.1, 7.95))
    p.slab("Hardware", right(-2.1), [(-6.4, -7.4), (2.4, -7.4), (1.2, -5.2), (-4.6, -3.6), (-5.6, -4.4)], 4.2, 0.25, both=True)

    for x in TUBES if style == "Carpet" else (0.0,):
        with p.placed(pipe(style, x)):
            steps = [(-long, r * 0.75), (-long + 0.5, r), (-0.2, r), (0, r - 0.15), (0, bore + 0.08), (-long * 0.65, bore)]
            tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=36)
            p.turned("Hardware", (0, -long + 0.2, 0), (0, -long - 0.9, 0), [(0, r * 0.8), (0.5, r * 0.8), (0.6, r * 0.55), (1, r * 0.5)], 24)

    if style == "Mortar":
        for x in (-2.5, 2.5):
            rod(p, (x, 8.2, -6.6), (x, 5.2, 2.6), 0.75)
            p.slab("Hardware", right(x - 0.75), [(7.0, -7.4), (9.1, -7.4), (8.9, -5.9), (8.3, -5.4), (7.6, -5.9)], 1.5, 0.15, both=True)
        with p.placed(pipe(style)):
            _ring(p, -4.4, -2.8, r, 0.6)
    elif style == "Siege mortar":
        for x in (-6.2, 6.2):
            for y in (-7.2, 7.2):
                foot = [(0, 1.7), (0.12, 1.7), (0.16, 1.2), (0.55, 1.2), (0.6, 1.5), (0.85, 1.5), (0.9, 0.8), (1, 0.7)]
                p.turned("Hardware", (x, y, -10), (x, y, -5.4), foot, 20)
        with p.placed(pipe(style)):
            for x in (-2.3, 2.3):
                rod(p, (x, -10.6, 5.8), (x, -1.4, 5.8), 1.0, 0.35)
            for y in (-8.2, -3.2):
                p.slab("Hardware", cross(y), [(-3.5, 4.2), (3.5, 4.2), (3.5, 6.2), (2.8, 6.95), (-2.8, 6.95), (-3.5, 6.2)], 1.0, 0.15, both=True)
    elif style == "Quick fuse":
        for x in (-4.8, -1.6, 1.6, 4.8):
            bomb(p, "Hardware", (x, -7.3, -0.6), (x, -7.3, -6.9), 1.15)
        p.slab("Hardware", top(-4.6), box(-6.3, -8.7, 6.3, -5.9, 0.6), 0.7, 0.14, both=True)
        with p.placed(pipe(style)):
            for k in range(5):
                _ring(p, -5.6 + k * 0.9, -5.1 + k * 0.9, r, 0.42)
    else:
        with p.placed(pipe(style)):
            for y in (-3.6, -9.6):
                # A frame around the pipes. A solid plate would close them.
                for s in (1, -1):
                    bar = [(-5.2, 1.4 * s), (5.2, 1.4 * s), (5.2, 1.7 * s), (4.7, 2.2 * s), (-4.7, 2.2 * s), (-5.2, 1.7 * s)]
                    p.slab("Hardware", cross(y), bar[::s], 1.1, 0.12, both=True)
                    p.slab("Hardware", cross(y, s * 5.1), box(-0.17, -1.6, 0.17, 1.6, 0.08), 1.1, 0.04, both=True)


def _ring(p, y0, y1, r, thick):
    tube(p, "Hardware", [(y0, r - 0.1, r - 0.1), (y0, r + thick - 0.12, r + thick - 0.12), (y0 + 0.12, r + thick, r + thick),
                         (y1 - 0.12, r + thick, r + thick), (y1, r + thick - 0.12, r + thick - 0.12), (y1, r - 0.1, r - 0.1)], sides=36, caps=False)  # fmt: skip


def deck(p, front=True, back=True, **kw):
    """Armor on the open ends of the base plate."""
    plate = [(-6.0, 5.6), (6.0, 5.6), (6.0, 6.7), (4.2, 8.9), (-4.2, 8.9), (-6.0, 6.7)]
    if front:
        p.armor("Primary", top(DECK - 0.05), plate, 0.75, **kw)
    if back:
        p.armor("Primary", top(DECK - 0.05), [(-x, -y) for x, y in plate], 0.75, **kw)
