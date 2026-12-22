"""What the railguns share: a black hub to turn on, two long shells from tail to muzzle with a dark conductor under each, and the
scope of the long ones. The gap between two rails stays at least 2.2 studs high, also between the clamps."""

from mathutils import Matrix, Vector

from kit.kit import box, frame
from kit.shell import plating
from kit.weapon import flip, right

# The line of the upper shell and its (half width, height), from the tail over the hub to the muzzle.
SPINE = [(0, -23.7, 3.7), (0, -16, 2.75), (0, -4, 2.45), (0, 8, 2.2), (0, 23.2, 1.75)]
WIDTHS = [(0.7, 0.8), (1.9, 2.0), (2.3, 2.4), (1.75, 1.9), (1.05, 1.0)]
# The lower one starts right behind the hub.
KEEL = [(0, -9.5, -2.7), (0, -2, -2.4), (0, 8, -2.1), (0, 20.8, -1.75)]
KEEL_WIDTHS = [(1.1, 1.2), (2.2, 2.3), (1.6, 1.7), (1.0, 1.0)]

SCOPE = [(0, 0.6), (0.02, 0.8), (0.14, 0.8), (0.17, 0.58), (0.3, 0.58), (0.31, 0.7), (0.4, 0.7), (0.41, 0.56)]
SCOPE += [(0.66, 0.56), (0.68, 0.68), (0.74, 0.68), (0.78, 0.86), (0.97, 0.86), (1, 0.8), (1, 0.68), (0.96, 0.66), (0.96, 0.08)]


def rails(p, channel, outline, half, strip="Glow", y0=6.0, y1=22.0):
    """The two rails of a railgun, from the outline of the upper one as (y, z). The inner faces carry a dark conductor with a
    thin strip of light. The gap between them stays at least 2.2 studs high."""
    for s in (1, -1):
        p.slab(channel, right(-half), flip(outline, s), 2 * half, 0.18, both=True)
        conductor(p, s, min(b for _, b in outline), half * 0.62, strip, y0, y1)


def conductor(p, s, z, half, strip="Glow", y0=6.0, y1=22.0):
    p.slab("Hardware", right(-half), flip([(y0, z - 0.05), (y1, z - 0.05), (y1, z + 0.4), (y0, z + 0.4)], s), 2 * half, 0.05, both=True)
    p.slab(strip, right(-half * 0.3), flip([(y0 + 0.5, z - 0.1), (y1 - 0.5, z - 0.1), (y1 - 0.5, z + 0.1), (y0 + 0.5, z + 0.1)], s), half * 0.6, 0.03, both=True)


def scope(p, z, y0=-13.6, y1=-1.4, channel="Accent", lens="Glow"):
    """The scope that tells a long rail apart. It lies above the gun, with the front lens at y1."""
    p.turned(channel, (0, y0, z), (0, y1, z), SCOPE, 20)
    p.turned(lens, (0, y1 - 0.5, z), (0, y1 - 0.12, z), [(0, 0.6), (1, 0.6)], 16)


def pivot(p, r=3.3):
    """The black hub that the gun turns on, on both sides of the block, with a ring in the accent color."""
    for s in (1, -1):
        def at(x, s=s):
            return Vector((s * x, 0, 0))

        p.turned("Hardware", at(0), at(4.55), [(0, r), (0.6, r), (0.64, r * 0.88), (0.74, r * 0.88), (0.78, r * 0.97), (0.95, r * 0.97), (1, r * 0.86)], 28)
        p.turned("Accent", at(4.4), at(4.8), [(0, r * 0.52), (0.6, r * 0.52), (1, r * 0.44)], 20)
        p.turned("Hardware", at(4.7), at(5), [(0, r * 0.24), (0.7, r * 0.24), (1, r * 0.17)], 12)
        p.ring_of_bolts(frame(at(4.5), (0, s, 0), (0, 0, 1)), r * 0.7, 6, 0.05, 0.28)


def gun(p, grade, spine=SPINE, widths=WIDTHS, keel=KEEL, keel_widths=KEEL_WIDTHS, back=-19.0, lift=0.5, strip="Glow"):
    """The whole plain gun: black frame, hub, struts, conductors and the two long shells. A theme goes on top of it, or in place of
    the tail. It returns where to build on the upper and the lower shell."""
    with p.group("Black frame"):
        p.loft("Hardware", Matrix.Identity(4), [[(a, y, b) for a, b in box(-w, -h, w, h, 0.5)] for y, w, h in ((back, 1.2, 1.3), (-8, 1.6, 1.7), (4, 1.6, 1.7), (5.5, 1.2, 1.5))])
        for x in (-1.75, 1.75):
            p.piston((x, back + 3, -0.4), (x, -2.5, -0.4), 0.6)
        for s in (1, -1):
            line = spine if s > 0 else keel
            y1 = line[-1][1] - 0.6
            conductor(p, s, 1.25, 0.8, strip, 4.0, y1)
            p.slab("Hardware", right(-0.55), flip([(3, 1.3), (y1, 1.3), (y1, 1.8), (3, 2.4)], s), 1.1, 0.06, both=True)
    with p.group("Pivot hub"):
        pivot(p)
    with p.group("Long upper shell"):
        upper = plating(p, grade, spine, widths, (0, 0, 1), lift, (1, 0, 0))
    with p.group("Long lower shell"):
        lower = plating(p, grade, keel, keel_widths, (0, 0, -1), lift, (1, 0, 0))
    return upper, lower


def cuff(p, y, s, half, high, z=1.3, wide=1.2, channel="Accent", thick=0.35):
    """A band around one rail, the only bright area of a gun. It leaves the gap open."""
    hoop = [(-half, z), (-half, high * 0.72 + z * 0.28), (-half * 0.66, high), (half * 0.66, high), (half, high * 0.72 + z * 0.28), (half, z)]
    p.bent(channel, [Vector((a, y, b * s)) for a, b in hoop], [wide] * 6, thick, (0, 1, 0))
