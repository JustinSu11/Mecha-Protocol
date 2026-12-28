"""What people left around a landmark besides the small things that every map shares (props.py), in meters, whole and stepped on.
It is what makes a mech look huge: Justin asked on 2026-12-24 that ships and rigs look like something a mech would crush. So nothing here is higher than a
normal mech's hip (17 m) but thin masts, everything stands in groups, and much of it is flat, with the footprint beside it.

Films do the same: the sets of Pacific Rim have streets full of cars, cranes and scaffolds around the feet of a 76 m robot
(https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx).
"""

import math

from mathutils import Matrix, Vector  # noqa: F401

from draw import X, Z, door, lamp, move, rail, stair, turn  # noqa: F401  the landmarks take them from here
from props import FALLS, FLAT, PROPS

# What only the seven maps have, next to the small things that every map shares.
OWN = set()


def own(*draws, falls=()):
    """Makes more small things that a landmark can put() on its ground, so a mech crushes each one. They follow the rules of
    props.py: drawn in meters on z = 0, with the paint "any" for the color that each copy brings along. A mech knocks over
    the ones in `falls` and stamps the others flat."""
    for draw in (*draws, *falls):
        name = draw.__name__
        if PROPS.get(name, draw).__module__ != draw.__module__:
            raise ValueError(f"there already is a small thing called {name}")
        PROPS[name] = draw
        OWN.add(name)
    FALLS.update(draw.__name__ for draw in falls)


def coaster(w, frame, paint="teal", broken=False):
    """A small freighter, in the three parts that every map shares. A mech stepped on the middle of a `broken` one."""
    parts = ((-21, 0.4, 14), (0, 0, None), (23, 0.6, -15)) if broken else ((-20, 0, 0), (0, 0, 0), (20, 0, 0))
    for name, (x, z, tip) in zip(("stern", "hold", "bow"), parts):
        w.put(name, frame @ move(x, 0, z) @ (FLAT if tip is None else turn(tip, "Y")), paint)


def lattice(w, paint, frame, low, high, foot, head, tall, step=2.6, thick=0.22):
    """A piece of a drill tower between two heights: four legs that lean in, with braces."""
    half = lambda z: (foot + (head - foot) * z / tall) / 2
    count = max(1, round((high - low) / step))
    zs = [low + (high - low) * i / count for i in range(count + 1)]
    corner = lambda k, z: frame @ Vector(((1, 1, -1, -1)[k] * half(z), (-1, 1, 1, -1)[k] * half(z), z))
    for k in range(4):
        w.bar(paint, "steel", corner(k, low), corner(k, high), thick * 1.5)
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            w.bar(paint, "steel", corner(k, b), corner((k + 1) % 4, b), thick)
            p, q = (k, (k + 1) % 4) if (i + k) % 2 else ((k + 1) % 4, k)
            w.bar(paint, "steel", corner(p, a), corner(q, b), thick * 0.8)


def derrick(w, kicked=None):
    """A drill tower on its floor, with pipes standing in it and a shed for the engine. `kicked` is how far over its top hangs."""
    frame, tall, paint = Matrix(), 16.0, "any"
    w.box("slate", "steel", (9, 9, 0.5), frame @ move(0, 0, 3))
    for x in (-4, 4):
        for y in (-4, 4):
            w.bar("slate", "steel", frame @ Vector((x, y, -0.5)), frame @ Vector((x, y, 3)), 0.5)
    rail(w, "ochre", [(4.4, -4.4, 3.2), (4.4, 4.4, 3.2), (-4.4, 4.4, 3.2), (-4.4, -4.4, 3.2)], frame, 3, bars=1)
    stair(w, "ochre", (9.4, -2.6, 0), (4.6, -2.6, 3.2), frame, 1.2)
    w.box("bone", "calm", (6.4, 4, 3), frame @ move(-8.6, 0.6, 1.5), (0.96, 0.92), bare="b")
    door(w, frame @ move(-8.4, -1.4) @ turn(-90), "slate")
    up = frame @ move(0, 0, 3.2)
    rest = tall - 3.2
    bend = rest if kicked is None else rest * 0.3
    lattice(w, paint, up, 0, bend, 6.4, 1.8, rest)
    top = up
    if kicked is not None:
        top = up @ move(2.6, 0, bend) @ turn(kicked, "Y") @ move(-2.6, 0, -bend)
        lattice(w, paint, top, bend + 0.2, rest, 6.4, 1.8, rest)
    w.box("ochre", "hazard", (2.6, 2.6, 0.9), top @ move(0, 0, rest + 0.4), (0.8, 0.8))
    for k in range(4):
        w.rod("slate", up @ Vector((-1 + k * 0.5, 1.6, 0)), up @ Vector((-0.6 + k * 0.3, 1.0, bend * 0.96)), 0.22)
    for k in range(7):  # pipes beside it
        w.rod("slate", frame @ Vector((-6, 6 + k * 0.4, 0.5 + k % 2 * 0.3)), frame @ Vector((6, 6 + k * 0.4, 0.5 + k % 2 * 0.3)), 0.3)


def bent_derrick(w):
    derrick(w, 102)


def pier(w):
    """Eight meters of a pier of planks on posts, along X."""
    for i in range(2):
        x = i * 4 - 2
        w.box("bone", "steel", (3.9, 4.5, 0.28), move(x, 0, 2.6))
        for y in (-2, 2):
            w.bar("slate", "steel", (x, y, -1), (x, y, 3.5 if i else 2.6), 0.34)


def mast(w, bent=None):
    """A thin radio mast with its wires. `bent` is how far over its upper half hangs."""
    frame, high, paint = Matrix(), 25.0, "any"
    cut = high if bent is None else high * 0.4
    w.truss(paint, frame @ Vector((0, 0, -0.5)), frame @ Vector((0, 0, cut)), 0.7, 1.6, 0.09)
    top = frame @ move(0, 0, cut) @ turn(bent or 0, "Y")
    if bent is not None:
        w.truss(paint, top @ Vector((0, 0, 0)), top @ Vector((0, 0, high - cut)), 0.7, 1.6, 0.09)
    for k in range(3):
        a = k * 2.094
        w.rod("slate", frame @ Vector((0, 0, cut * 0.95)), frame @ Vector((math.cos(a) * cut * 0.5, math.sin(a) * cut * 0.5, 0)), 0.06)


def bent_mast(w):
    mast(w, 112)


own(bent_derrick, bent_mast, pier, falls=(derrick, mast))


def crates(w, frame, count=8, spread=6.0):
    """Barrels and boxes that lie around."""
    r = w.random
    for _ in range(count):
        at = frame @ move(r.uniform(-spread, spread), r.uniform(-spread, spread)) @ turn(r.uniform(0, 180))
        if r.random() < 0.5:
            w.box(r.choice(("ochre", "red", "sage")), "old", (1.3, 1.1, 1.0), at @ move(0, 0, 0.45), bare="b")
        else:
            w.tube(r.choice(("teal", "red", "ochre")), "calm", [(0.36, 0), (0.36, 1.0)], at, 1, 6, caps="steel")
