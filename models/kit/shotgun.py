"""The mech shotgun that reads as a shotgun. Justin said on 2026-12-22 that the first ones "look more like cannons": they had a
fat round housing, and one wide barrel that was hardly longer than its bore. What makes people see a shotgun is the opposite:

- long, thin barrels with a thin wall, two thirds of the gun: side by side, over and under, or over a tube magazine
- a flat receiver that is taller than it is wide, with an ejection port
- a pump with ribs, a rib on top of the barrel, a pierced heat shield, or a drum
- shells: a colored hull on a brass base, on the side of the receiver where everybody sees them

It hangs between two round bearings and has no stock, grip or trigger, because nobody holds it. References are in
docs/models/shotgun-references.md. It is 12 wide, 24 long and 10 high, with the pivot at the origin and the muzzle in front."""

import math

from mathutils import Matrix

from kit.kit import Part, box, frame
from kit.scatter import FLAT, SIZE, WEAR, case, flank, pipe, ring8
from kit.shell import CUTS, chips, state


def start(name):
    p = Part(name, SIZE, 7)
    p.bevel = 0.12
    return p


def bearings(p, y=-3.0, z=0.0, inner=2.0):
    """The axle through the gun, with a round bearing on both sides that bolts to the mech."""
    p.turned("Hardware", (-5.2, y, z), (5.2, y, z), [(0, 1.15), (1, 1.15)], 20)
    for s in (1, -1):
        p.turned("Hardware", (s * inner, y, z), (s * (inner + 1.1), y, z), [(0, 1.9), (0.7, 1.9), (1, 1.5)], 24)
        p.turned("Hardware", (s * 4.6, y, z), (s * 5.8, y, z), [(0, 1.8), (0.15, 2.15), (0.9, 2.15), (1, 1.95)], 28)
        p.turned("Accent", (s * 5.7, y, z), (s * 6, y, z), [(0, 1.15), (0.6, 1.15), (1, 0.95)], 6)


def receiver(p, grade, body, corner=0.3):
    """The flat body at the back, cut the way its grade is. The body is a list of (y, half width, low side, high side)."""
    kind = state(grade)
    floats = kind == "floating"
    case(p, "Hardware" if grade < 7 else "Glow", body, 0.015, 0.985, -0.35, corner=corner)
    for i, (first, last) in enumerate(CUTS[kind]):
        channel = "Secondary" if kind == "patched" and i == 1 else "Primary"
        case(p, channel, body, first, last, 0.05 if floats else 0, (0.05, 0.1, 0.12, 0.12, 0.1)[i] if floats else 0, corner)


def shell(p, x, y, z, long=3.4, r=0.62, up=1, hull="Secondary"):
    """One shotgun shell that stands on its brass base: a ribbed hull with a folded end."""
    a, b = (x, y, z - up * long / 2), (x, y, z + up * long / 2)
    p.turned("Accent", a, b, [(0, r * 0.9), (0.02, r * 1.16), (0.07, r * 1.16), (0.09, r * 0.98), (0.12, r * 1.02), (0.36, r * 1.02), (0.37, r * 0.9)], 16)
    p.turned(hull, a, b, [(0.35, r * 0.9), (0.36, r * 0.97), (0.9, r * 0.97), (0.96, r * 0.8), (0.96, r * 0.45), (0.92, 0.03)], 16)


def saddle(p, x, y0, count, z=0.0, step=1.45, grade=1, long=3.4):
    """A row of shells on both sides of the receiver, held by a black carrier."""
    m = y0 + (count - 1) * step / 2
    for s in (1, -1):
        for i in range(count):
            shell(p, s * (x + 0.55), y0 + i * step, z, long)
        p.slab("Hardware", flank(s, x - 0.15, m, z - 0.25), box(-(count * step) / 2 - 0.1, -0.5, (count * step) / 2 + 0.1, 0.5, 0.15), 1.5, 0.08)
        if grade >= 4:
            p.slab("Glow", flank(s, x + 1.32, m, z - 0.25), box(-(count * step) / 2 + 0.4, -0.14, (count * step) / 2 - 0.4, 0.14), 0.2, 0.03)


def bore(p, channel, y0, y1, r, x=0.0, z=0.0, tip=None, sides=28, deep=5.0):
    """A long thin barrel with a thin wall. `tip` is its radius at the muzzle, for a choke or a flare."""
    tip = tip or r
    n = y1 - y0
    at = lambda y: (y - y0) / n  # noqa: E731
    hole = 0.76
    steps = [(0, r), (at(y1 - 3.2), r), (at(y1 - 0.9), tip), (at(y1 - 0.12), tip), (1, tip - 0.1), (1, tip * hole), (at(y1 - 0.9), tip * hole), (at(y1 - 3.2), min(r, tip) * hole), (at(y1 - deep), min(r, tip) * hole), (at(y1 - deep), 0.03)]
    pipe(p, channel, y0, y1, steps, x, z, sides=sides)


def rib(p, channel, y0, y1, z, wide=0.32, posts=7, gap=0.45):
    """The ventilated rib on top of a barrel: a flat strip on small posts, with a bead at the end."""
    p.slab(channel, frame((0, (y0 + y1) / 2, z + gap), (0, 1, 0), (1, 0, 0)), box(-(y1 - y0) / 2, -wide, (y1 - y0) / 2, wide), 0.28, 0.05)
    for i in range(posts):
        y = y0 + 0.5 + (y1 - y0 - 1.0) * i / (posts - 1)
        p.slab(channel, frame((0, y, z + gap / 2 - 0.1), (0, 1, 0), (1, 0, 0)), box(-0.22, -wide * 0.7, 0.22, wide * 0.7), gap + 0.3, 0.03)
    p.turned("Accent", (0, y1 - 0.5, z + gap), (0, y1 - 0.5, z + gap + 0.6), [(0, 0.2), (0.6, 0.24), (1, 0.12)], 10)


def pump(p, channel, y0, y1, w, low, high, ribs=7, corner=0.5):
    """The pump around the tube magazine: deep ribs, and two bars that run back into the receiver."""
    step = (y1 - y0) / (ribs + 0.5)
    rings = [ring8(w - 0.3, low + 0.3, high - 0.3, y0, corner)]
    for i in range(ribs + 1):
        a = y0 + i * step
        for y, less in ((a + 0.06, 0), (a + step * 0.55 - 0.05, 0), (a + step * 0.55 + 0.03, 0.34), (a + step - 0.03, 0.34)):
            if y < y1:
                rings.append(ring8(w - less, low + less, high - less, y, corner))
    rings.append(ring8(w - 0.3, low + 0.3, high - 0.3, y1, corner))
    p.loft(channel, FLAT, rings)


def shroud(p, channel, y0, y1, r, z, rows=4, arcs=(90, 38, 142), wall=0.3):
    """The pierced heat shield of a trench gun: half a pipe over the barrel, with rows of round holes."""
    arc = [math.radians(a) for a in range(-14, 195, 13)]
    outline = [(math.cos(a) * r, math.sin(a) * r) for a in arc] + [(math.cos(a) * (r - wall), math.sin(a) * (r - wall)) for a in reversed(arc)]
    p.loft(channel, FLAT, [[(x, y, up + z) for x, up in outline] for y in (y0, y1)])
    for i in range(rows):
        for k, a in enumerate(arcs):
            y = y0 + (y1 - y0) * (i + (0.5 if k == 0 else 0.5)) / rows
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.turned("Hardware", (c * (r - 0.1), y, s * (r - 0.1) + z), (c * (r + 0.05), y, s * (r + 0.05) + z), [(0, 0.36), (1, 0.36)], 14)


def port(p, x, y, z, long=3.0, high=1.1, loaded=True):
    """The ejection port on both sides, with a shell in it."""
    for s in (1, -1):
        p.slab("Hardware", flank(s, x - 0.05, y, z), box(-long / 2, -high / 2, long / 2, high / 2, 0.2), 0.3, 0.04)
        if loaded:
            r = high * 0.36
            a, b = (s * (x + 0.02), y - long * 0.4, z), (s * (x + 0.02), y + long * 0.4, z)
            p.turned("Accent", a, b, [(0, r), (0.04, r * 1.15), (0.1, r * 1.15), (0.12, r), (0.4, r)], 12)
            p.turned("Secondary", a, b, [(0.38, r * 0.95), (0.95, r * 0.95), (1, r * 0.6)], 12)


def wear(p, grade, count=None):
    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, count or WEAR[grade - 1], 3, size=0.7)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.7)


def spun(angle, x=0.0, z=0.0):
    """Turns what is built inside `with p.placed(...)` around a line along the gun, in degrees."""
    return Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(angle), 4, "Y")
