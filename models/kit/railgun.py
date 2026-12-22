"""The railgun in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md: two long calm shells over a
black frame, and round black hubs with a ring. Each of the twelve has shells, a tail, a muzzle
and machinery of its own, in its script in models/parts. This file has what they share. The grade decides the wear, the cuts and
the glow.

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


def hub(p, kind="round"):
    """The black hub that the gun turns on, on both sides, like the knee of the legs. It is round, or a six-sided block, or a
    long plate with two pins."""
    for s in (1, -1):
        if kind == "hex":
            p.turned("Hardware", (0, 0, 0), (s * 5, 0, 0), [(0, 3.1), (0.7, 3.3), (0.74, 3.6), (0.95, 3.6), (1, 3.2)], 6)
            p.turned("Accent", (s * 4.6, 0, 0), (s * 5, 0, 0), [(0, 2.0), (0.6, 2.0), (1, 1.7), (1, 1.0), (0.4, 0.9), (0.4, 0.03)], 24)
            continue
        if kind == "plate":
            p.turned("Hardware", (0, 0, 0), (s * 4, 0, 0), [(0, 2.8), (1, 2.8)], 28)
            p.slab("Hardware", frame((s * 3.7, 0, 0), (0, s, 0), (0, 0, 1)), box(-4.4, -2.0, 4.4, 2.0, 1.0), 1.0, 0.2)
            for y in (-2.6, 2.6):
                p.turned("Accent", (s * 4.4, y, 0), (s * 5, y, 0), [(0, 1.2), (0.7, 1.2), (1, 0.95)], 16)
            continue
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


class Railgun(Part):
    """A railgun that its script builds piece by piece. The upper shell and the lower one follow lines of (y, z), and their
    widths are (half width, height), spread evenly along them."""

    def __init__(self, name, grade, top=TOP, widths=WIDTHS, low=LOW, low_widths=LOW_WIDTHS):
        super().__init__(name, SIZE, 7)
        self.bevel = 0.16
        self.grade, self.strip = grade, "Glow" if grade >= 4 else "Detail"
        self.floats = state(grade) == "floating"
        drop, thin = (0.3, 0.88) if self.floats else (0, 1)  # room for the plates to float
        self.top = [(0, y, z - drop) for y, z in top]
        self.low = [(0, y, z + drop * 0.8) for y, z in low]
        self.widths, self.low_widths = [(a, b * thin) for a, b in widths], [(a, b * thin) for a, b in low_widths]
        self.ends = [(s, line[-1][1], abs(line[-1][2]), *sizes[-1]) for s, line, sizes in ((1, self.top, self.widths), (-1, self.low, self.low_widths))]

    def frame(self, back=-17.5, hold="round"):
        with self.group("Black frame"):
            self.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-w, -h, w, h, 0.45)] for y, w, h in ((back, 0.9, 0.9), (back + 1, 1.3, 1.4), (4.5, 1.6, 1.6), (5.5, 1.1, 1.4))])
        with self.group("Hubs"):
            hub(self, hold)

    def pistons(self):
        with self.group("Pistons and hose"):
            for x in (-1.9, 1.9):
                self.piston((x, -14.5, 0.1), (x, -2.6, -0.5), 0.62)
            self.turned("Hardware", (-2.4, -14.5, 0.1), (2.4, -14.5, 0.1), [(0, 0.6), (0.08, 0.75), (0.92, 0.75), (1, 0.6)], 14)
            self.hose([(2.2, -11.5, 1.2), (3.0, -8, -0.6), (2.9, -4.5, -1.0), (2.2, -2, -0.4)], 0.3)

    def shells(self):
        with self.group("Upper shell"):
            plating(self, self.grade, self.top, self.widths, UP, 0.7, (1, 0, 0))
        with self.group("Lower shell"):
            plating(self, self.grade, self.low, self.low_widths, DOWN, 0.6, (1, 0, 0))

    def second_plate(self, first=0.45, last=0.66):
        raised = 0.85 if self.floats else 0.22
        with self.group("Second plate"):
            shell(self, "Primary" if self.grade == 1 else "Secondary", [(x, y, z + raised) for x, y, z in self.top], [(a * 0.5, b * 0.95) for a, b in self.widths], UP, first, last, (1, 0, 0))

    def rails(self, black=True):
        """The dark conductors along the gap, and the black ends of the rails."""
        with self.group("Rails and black ends"):
            for s, end, _, half, high in self.ends:
                rail(self, s, end + 0.6, self.strip)
                if black:
                    nose(self, end, s, half * 0.8, 1.1 + high * 1.15)

    def cuffs(self, back=4.6):
        raised = 0.85 if self.floats else 0.22
        with self.group("Bands"):
            for s, end, z, half, high in self.ends:
                cuff(self, end - back, s, half * 1.32, min(z + high * 1.12 + raised, 4.9))

    def worn(self):
        if WEAR[self.grade - 1]:
            with self.group("Chips"):
                chips(self, WEAR[self.grade - 1], 3, size=0.75)
                if self.grade == 1:
                    chips(self, 30, 4, "Secondary", 0.75)


def block(p, channel, stations, corner=0.3, x=0.0):
    """A flat-sided piece along the gun. Stations are (y, half width, low side, high side)."""
    rings = []
    for y, w, low, high in stations:
        c = min(w, (high - low) / 2) * corner
        rings.append([(x + a, y, b) for a, b in box(-w, low, w, high, c)])
    p.loft(channel, FLAT, rings)


def round_piece(p, channel, y0, y1, steps, x=0.0, z=0.0, sides=20):
    """Something round along the gun. Steps are (share of the length, radius)."""
    p.turned(channel, (x, y0, z), (x, y1, z), steps, sides)


def side(s, x, y, z):
    """A plane on the right (1) or left (-1) side of the gun: v is up."""
    return frame((s * x, y, z), (0, s, 0), (0, 0, 1))


def crystal(p, channel, a, b, r, sides=6):
    """A flat-sided spike from a to b, thickest near its foot."""
    p.turned(channel, a, b, [(0, r * 0.55), (0.18, r), (0.62, r * 0.72), (1, 0.05)], sides)


def cell(p, a, b, r):
    """One energy cell from a to b: a black can with a glowing waist. Below grade 4 the waist is bare metal."""
    p.turned("Hardware", a, b, [(0, r * 0.8), (0.06, r), (0.3, r), (0.35, r * 0.82), (0.65, r * 0.82), (0.7, r), (0.94, r), (1, r * 0.8)], 16)
    a, b = Vector(a), Vector(b)
    p.turned(p.strip, a.lerp(b, 0.38), a.lerp(b, 0.62), [(0, r * 0.9), (1, r * 0.9)], 16)


def scope(p, y0, y1, x, z, foot, r=1.0, posts=2):
    """A long sight with a lit lens, on posts that stand on the gun at height `foot`."""
    round_piece(p, "Hardware", y0, y1, [(t, q * r) for t, q in SCOPE], x, z)
    round_piece(p, p.strip, y1 - 0.7, y1 - 0.4, [(0, 0.48 * r), (1, 0.48 * r)], x, z, 16)
    for i in range(posts):
        y = y0 + (y1 - y0) * (0.2 + 0.45 * i / max(posts - 1, 1))
        block(p, "Hardware", [(y, 0.35, min(foot, z), max(foot, z)), (y + 1.8, 0.35, min(foot, z), max(foot, z))], x=x)
