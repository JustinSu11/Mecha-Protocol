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


def tubemag(p, y1, z=-0.8, x=0.0, r=1.0, y0=-2.0, cap="Hardware"):
    """The tube under or beside the barrel that holds the shells, with a screw cap."""
    pipe(p, "Hardware", y0, y1, [(0, r), (1, r)], x, z)
    pipe(p, cap, y1 - 0.7, y1 + 0.3, [(0, r + 0.2), (0.75, r + 0.2), (1, r - 0.1)], x, z, sides=12)


def clamp(p, y, w, low, high, channel="Hardware", long=0.9, corner=0.55):
    """A solid block that holds barrels and tubes together. Keep it more than five studs behind the muzzle."""
    case(p, channel, [(y, w, low, high), (y + long, w, low, high)], corner=corner)


def choke(p, channel, y0, y1, r, x=0.0, z=0.0, last=None):
    """A barrel that gets narrower toward the muzzle in two clear steps."""
    n = y1 - y0
    at = lambda y: (y - y0) / n  # noqa: E731
    a, b = r * 0.84, r * 0.68
    pipe(p, channel, y0, y1 - 2.2, [(0, r), (at(y1 - 5.4) * n / (n - 2.2), r), (at(y1 - 5.0) * n / (n - 2.2), a), (0.97, a), (1, a - 0.1)], x, z, sides=28)
    pipe(p, last or channel, y1 - 2.8, y1, [(0, b), (0.96, b), (1, b - 0.08), (1, b * 0.72), (0.15, b * 0.72), (0.15, 0.03)], x, z, sides=28)


def fins(p, channel, y0, y1, count, r, x=0.0, z=0.0, thick=0.35, sides=28):
    """Cooling fins around a barrel."""
    for i in range(count):
        y = y0 + (y1 - y0 - thick) * i / (count - 1)
        pipe(p, channel, y, y + thick, [(0, r - 0.12), (0.3, r), (0.7, r), (1, r - 0.12)], x, z, sides=sides)


def boxmag(p, channel, y, z, long=2.6, wide=1.7, high=3.4, lean=0.6, bands=2):
    """A box magazine under the receiver that curves forward, with ribs."""
    outline = [(y, z), (y + long, z), (y + long + lean * 0.35, z - high * 0.5), (y + long + lean, z - high), (y + lean, z - high), (y + lean * 0.35, z - high * 0.5)]
    p.slab(channel, frame((-wide / 2, 0, 0), (0, 1, 0), (0, 0, 1)), outline, wide, 0.15)
    for i in range(bands):
        t = (i + 1) / (bands + 1)
        a, h = y + lean * t * t, z - high * t
        p.slab("Hardware", frame((-wide / 2 - 0.12, 0, 0), (0, 1, 0), (0, 0, 1)), box(a - 0.1, h - 0.16, a + long + 0.1, h + 0.16), wide + 0.24, 0.06)


def cylinder(p, y0, y1, z, r, count, grade, x=0.0, plate="Primary", size=None):
    """An open cylinder of shells between two round plates. The shells lie along the gun."""
    for a, b in ((y0, y0 + 0.6), (y1 - 0.6, y1)):
        pipe(p, plate, a, b, [(0, r - 0.2), (0.25, r), (0.75, r), (1, r - 0.2)], x, z, sides=32)
    pipe(p, "Glow" if grade >= 7 else "Hardware", y0 + 0.3, y1 - 0.3, [(0, r * 0.35), (1, r * 0.35)], x, z)
    s = size or min(r * 0.27, r * 0.68 * math.sin(math.pi / count) * 0.95)
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        u, v = x + math.cos(a) * r * 0.68, z + math.sin(a) * r * 0.68
        m = y0 + 0.4 + (y1 - y0 - 0.8) * 0.3
        pipe(p, "Accent", y0 + 0.4, m, [(0, s * 1.08), (1, s * 1.08)], u, v, sides=14)
        pipe(p, "Secondary", m - 0.1, y1 - 0.4, [(0, s), (1, s)], u, v, sides=14)
    for a, b in ((y0 - 0.35, y0 + 0.2), (y1 - 0.2, y1 + 0.35)):
        pipe(p, "Accent", a, b, [(0, r * 0.3), (0.5, r * 0.36), (1, r * 0.3)], x, z, sides=6)


def bar(p, channel, x, y0, y1, z, high=0.5, thick=0.35, chamfer=0.06):
    """A flat bar along the gun, on both sides."""
    for s in (1, -1):
        p.slab(channel, frame((s * x - thick / 2, (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1)), box(-(y1 - y0) / 2, -high / 2, (y1 - y0) / 2, high / 2, min(high, 1) * 0.25), thick, chamfer)


def side(p, channel, x, outline, thick=0.5, chamfer=0.1):
    """A flat plate with this (y, z) outline, its middle at x. For both sides call it twice."""
    p.slab(channel, frame((x - thick / 2, 0, 0), (0, 1, 0), (0, 0, 1)), outline, thick, chamfer)


def roofshells(p, y0, count, z, step=1.45, long=3.4, r=0.62):
    """Shells that lie across the roof."""
    for i in range(count):
        with p.placed(Matrix.Translation((0, y0 + i * step, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y")):
            shell(p, 0, 0, 0, long, r)
    m = y0 + (count - 1) * step / 2
    for x in (-0.9, 0.9):
        p.slab("Hardware", frame((x, m, z + 0.1), (0, 1, 0), (1, 0, 0)), box(-(count * step) / 2 - 0.1, -0.22, (count * step) / 2 + 0.1, 0.22), 1.0, 0.06)
