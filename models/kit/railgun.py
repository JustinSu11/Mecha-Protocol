"""The railgun in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md: two long calm shells over a
black frame, and round black hubs with a ring. Nothing is bolted onto the shells. The gun keeps this one shape. Its style changes
how thick the rails are and what machinery shows in the gap behind the hub, and its grade the wear, the cuts and the glow.

It is 10 wide, 48 long and 10 high, with the pivot at the origin and the muzzle at the front. The gap between the rails is at
least 2.2 studs high from y 5.5 to the muzzle."""

from mathutils import Matrix, Vector

from kit.kit import Part, box, frame
from kit.shell import chips, plating, shell, state
from kit.weapon import flip, right

SIZE = (10, 48, 10)
UP, DOWN = Vector((0, 0, 1)), Vector((0, 0, -1))
FLAT = Matrix.Identity(4)
# The upper shell from its raised tail over the hub to the muzzle, as (y, z), and its (half width, height).
TOP = [(-23.6, 4.1), (-15, 2.4), (-3, 2.4), (10, 2.55), (22.6, 2.05)]
WIDTHS = [(0.45, 0.5), (2.5, 2.2), (3.3, 2.75), (3.0, 2.6), (2.4, 2.2), (1.75, 1.7)]
# The lower one is shorter and starts behind the hub.
LOW = [(-13.5, -3.3), (-6, -2.4), (6, -2.45), (20.4, -1.98)]
LOW_WIDTHS = [(0.5, 0.5), (2.5, 2.4), (2.7, 2.6), (2.1, 2.0), (1.6, 1.5)]
# Chips of bare metal, for each grade.
WEAR = [110, 85, 65, 50, 40, 32, 16, 14, 12, 0, 0, 0]

SCOPE = [(0, 0.5), (0.02, 0.62), (0.2, 0.62), (0.23, 0.45), (0.66, 0.45), (0.7, 0.7), (0.97, 0.7), (1, 0.62), (1, 0.5), (0.95, 0.48), (0.95, 0.06)]


def hub(p):
    """The black hub that the gun turns on, on both sides, like the knee of the legs."""
    for s in (1, -1):
        p.turned("Hardware", (0, 0, 0), (s * 5, 0, 0), [(0, 3.1), (0.68, 3.1), (0.71, 2.7), (0.8, 2.7), (0.83, 3.0), (0.96, 3.0), (1, 2.7), (1, 1.75), (0.93, 1.7), (0.93, 0.7), (1, 0.6)], 28)
        p.ring_of_bolts(frame((s * 4.7, 0, 0), (0, s, 0), (0, 0, 1)), 2.2, 6, 0.05, 0.25)
        p.turned("Accent", (s * 4.45, 0, 0), (s * 4.85, 0, 0), [(0, 1.45), (0.7, 1.45), (1, 1.2)], 20)


def rail(p, s, y1, strip):
    """The dark conductor under one shell, with a thin strip along the gap."""
    p.slab("Hardware", right(-0.95), flip([(3, 1.15), (y1, 1.15), (y1, 1.75), (3, 2.2)], s), 1.9, 0.08, both=True)
    p.slab(strip, right(-0.3), flip([(6, 1.1), (y1 - 0.6, 1.1), (y1 - 0.6, 1.3), (6, 1.3)], s), 0.6, 0.03, both=True)


def cuff(p, y, s, half, high):
    """The accent band around one rail, close to the muzzle, like the one over the foot of the legs."""
    rings = []
    for dy, k in ((0, 0.93), (0.3, 1), (1.7, 1), (2.0, 0.93)):
        shape = [(-0.95, 1.15), (0.95, 1.15), (half * k, 1.9), (half * k, high * 0.75), (half * 0.6 * k, high * k), (-half * 0.6 * k, high * k), (-half * k, high * 0.75), (-half * k, 1.9)]
        rings.append([(a, y + dy, b * s) for a, b in shape])
    p.loft("Accent", FLAT, rings)


def nose(p, y, s, half, high):
    """The black end of a rail, in front of its shell."""
    rings = [[(a, y + dy, (b + 1.1) * s) for a, b in box(-half * k, 0, half * k, (high - 1.1) * k, 0.35)] for dy, k in ((-1.5, 1), (0.8, 1), (1.3, 0.8))]
    p.loft("Hardware", FLAT, rings)


def railgun(name, grade, style):
    """A whole railgun. The styles are Plain, Heavy rail, Repeater and Long rail."""
    p = Part(name, SIZE, 7)
    p.bevel = 0.16
    fat = {"Heavy rail": 1.2, "Long rail": 0.84}.get(style, 1)
    floats = state(grade) == "floating"
    drop = 0.3 if floats else 0  # room for the plates to float
    strip = "Glow" if grade >= 4 else "Detail"

    with p.group("Black frame"):
        p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-w, -h, w, h, 0.45)] for y, w, h in ((-17.5, 0.9, 0.9), (-16.5, 1.3, 1.4), (4.5, 1.6, 1.6), (5.5, 1.1, 1.4))])
    with p.group("Hubs"):
        hub(p)
    with p.group("Pistons and hose"):
        for x in (-1.9, 1.9):
            p.piston((x, -14.5, 0.1), (x, -2.6, -0.5), 0.62)
        p.turned("Hardware", (-2.4, -14.5, 0.1), (2.4, -14.5, 0.1), [(0, 0.6), (0.08, 0.75), (0.92, 0.75), (1, 0.6)], 14)
        p.hose([(2.2, -11.5, 1.2), (3.0, -8, -0.6), (2.9, -4.5, -1.0), (2.2, -2, -0.4)], 0.3)

    thick = (fat if fat < 1 else 1.04) * (0.88 if floats else 1)
    top = [(0, y, z * (1.04 if fat > 1 else 1) - drop) for y, z in TOP]
    low = [(0, y, z + drop * 0.8) for y, z in LOW]
    wide = [(a * fat, b * thick) for a, b in WIDTHS]
    under = [(a * fat, b * thick) for a, b in LOW_WIDTHS]
    with p.group("Upper shell"):
        plating(p, grade, top, wide, UP, 0.7, (1, 0, 0))
    with p.group("Lower shell"):
        plating(p, grade, low, under, DOWN, 0.6, (1, 0, 0))
    raised = 0.85 if floats else 0.22
    with p.group("Second plate"):
        shell(p, "Primary" if grade == 1 else "Secondary", [(x, y, z + raised) for x, y, z in top], [(a * 0.5, b * 0.95) for a, b in wide], UP, 0.45, 0.66, (1, 0, 0))
    if grade >= 7:
        with p.group("Side blades"):
            for s in (1, -1):
                blade = [(s * 1.9 * fat, -17.5, 3.4), (s * 3.3 * fat, -5, 2.5), (s * 2.9 * fat, 9, 1.9)]
                shell(p, "Accent", blade, [(0.25, 0.8), (0.45, 1.6), (0.2, 0.5)], UP, side=(1, 0, 0))
    ends = [(s, line[-1][1], abs(line[-1][2]), *sizes[-1]) for s, line, sizes in ((1, top, wide), (-1, low, under))]
    with p.group("Rails and black ends"):
        for s, end, _, half, high in ends:
            rail(p, s, end + 0.6, strip)
            nose(p, end, s, half * 0.8, 1.1 + high * 1.15)
    with p.group("Bands"):
        for s, end, z, half, high in ends:
            cuff(p, end - 4.6, s, half * 1.32, min(z + high * 1.12 + raised, 4.9))

    if style == "Heavy rail":
        with p.group("Two capacitors"):
            for s in (1, -1):
                p.turned("Hardware", (s * 2.9, -14.5, -0.6), (s * 2.9, -4.2, -0.6), [(0, 1.0), (0.05, 1.45), (0.2, 1.45), (0.23, 1.2), (0.3, 1.2), (0.33, 1.45), (0.65, 1.45), (0.68, 1.2), (0.75, 1.2), (0.78, 1.45), (0.95, 1.45), (1, 1.0)], 20)
    elif style == "Repeater":
        with p.group("Two rows of cells"):
            for s in (1, -1):
                for i in range(5):
                    y = -13.6 + i * 2.15
                    p.turned("Hardware", (s * 1.2, y, -0.4), (s * 3.9, y, -0.4), [(0, 0.95), (0.6, 0.95), (0.66, 0.78), (0.76, 0.78), (0.82, 0.95), (0.95, 0.95), (1, 0.75)], 16)
                    p.turned("Accent", (s * 3.75, y, -0.4), (s * 4.0, y, -0.4), [(0, 0.45), (1, 0.4)], 12)
    elif style == "Long rail":
        with p.group("Scope"):
            p.turned("Hardware", (0, -11.5, 4.3), (0, 2.5, 4.3), SCOPE, 20)
            p.turned(strip, (0, 1.85, 4.3), (0, 2.1, 4.3), [(0, 0.48), (1, 0.48)], 16)
            for y in (-8.5, -2.0):
                p.slab("Hardware", right(-0.35, y, 3.4), box(-0.6, -1.2, 0.6, 0.9, 0.2), 0.7, 0.08, both=True)

    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, WEAR[grade - 1], 3, size=0.75)
            if grade == 1:
                chips(p, 30, 4, "Secondary", 0.75)
    return p
