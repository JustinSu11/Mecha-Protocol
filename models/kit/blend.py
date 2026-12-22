"""What the parts in the Robocraft blend share: a black core with one light strip, plain shells over it, and bare scratches.

Justin picked this look on 2026-12-21. Big plain faces and one clear job per part come from Robocraft. The wear and a theme for
every part are ours. Spend pieces on the theme, and leave the shells calm."""

import math

from mathutils import Matrix, Vector

from kit.kit import box, frame
from kit.scattergun import INNER, SIDE
from kit.weapon import SIDES, bottom, cheeks, left, right, top

FLAT = Matrix.Identity(4)


def spot(a, r, y, z=0.0):
    """A point on a circle around the barrel. The angle starts at the right and goes up."""
    return Vector((math.cos(a) * r, y, math.sin(a) * r + z))


def tangent(a):
    return Vector((-math.sin(a), 0, math.cos(a)))


def turn(i, n, start=0.0):
    return math.tau * i / n + start


def core(p, y0, y1, half=2.7, strip="Glow"):
    """The black middle with a strip on both sides. Grades 1 to 3 have no light, so theirs is bare metal."""
    p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-half, -half, half, half, 0.7)] for y in (y0, y1)])
    for _, s in SIDES:
        x = sorted((s * (half - 0.3), s * (half + 0.25)))
        p.loft(strip, FLAT, [[(a, y, b) for a, b in box(x[0], -0.17, x[1], 0.17)] for y in (y0 + 0.4, y1 - 0.6)])


def shell(p, channel, stations, up, low=0.6):
    """Half of a six-sided case, above (1) or below (-1) the strip. Stations are (y, half width, height)."""
    rings = []
    for y, w, h in stations:
        r = [(-w * 0.94, y, low), (w * 0.94, y, low), (w, y, h * 0.55), (w * 0.56, y, h), (-w * 0.56, y, h), (-w, y, h * 0.55)]
        rings.append(r if up > 0 else [(-a, b, -c) for a, b, c in r])
    p.loft(channel, FLAT, rings)


def shells(p, stations, channel="Primary", low=0.6):
    for up in (1, -1):
        shell(p, channel, stations, up, low)


def slots(p, z, ys, half=1.3, under=True):
    """Dark slots across the flat top, and across the bottom too."""
    for place in (top(z), bottom(-z))[: 1 + under]:
        for y in ys:
            p.slab("Hardware", place, box(-half, y - 0.42, half, y + 0.42, 0.15), 0.12, 0.03)


def scars(p, place, w, h, count, channel="Secondary"):
    """Bare metal where the paint is gone: short, uneven scratches on a flat face."""
    for _ in range(count):
        x, y = p.random.uniform(-w, w), p.random.uniform(-h, h)
        a, long = p.random.uniform(-0.5, 0.5), p.random.uniform(0.5, 1.3)
        d = (math.cos(a) * long, math.sin(a) * long)
        points = [place @ Vector((x + d[0] * t, y + d[1] * t, 0)) for t in (-0.5, 0, 0.5)]
        p.bent(channel, points, [0.05, p.random.uniform(0.16, 0.34), 0.05], 0.08, place.to_3x3() @ Vector((-d[1], d[0], 0)), 0.02)


def scars_on(p, at, u, v, count, channel="Secondary"):
    """The same on a face that is round or slanted. `at` turns two numbers into a point on it, and u and v are their ranges."""
    for _ in range(count):
        a, b = p.random.uniform(*u), p.random.uniform(*v)
        c, step = at(a, b), 0.01
        du, dv = (at(a + step, b) - c).normalized(), (at(a, b + step) - c).normalized()
        lean, long = p.random.uniform(-0.5, 0.5), p.random.uniform(0.5, 1.2) / 2
        way = dv * math.cos(lean) + du * math.sin(lean)
        wide = du * math.cos(lean) - dv * math.sin(lean)
        p.bent(channel, [c - way * long, c, c + way * long], [0.05, p.random.uniform(0.16, 0.34), 0.05], 0.12, wide, 0.02)


def round_face(steps):
    """For scars_on: the outside of a turned piece, from its (y, radius) steps. u is the angle and v is y."""

    def at(a, y):
        for (y0, r0), (y1, r1) in zip(steps, steps[1:]):
            if y <= y1:
                break
        return spot(a, r0 + (r1 - r0) * (y - y0) / (y1 - y0), y)

    return at


def side_mount(p, scratch="Secondary", side=SIDE, inner=INNER):
    """The mount of every side-mounted gun, with two bent bands on the cheek that players see. `side` and `inner` are the
    same as in `cheeks`."""
    plate = [(-4.4, -3.0), (-2.9, -4.4), (1.8, -4.4), (3.0, -3.2), (3.0, 3.2), (1.8, 4.4), (-2.9, 4.4), (-4.4, 3.0)]
    cheeks(p, box(-4.7, -4.4, 4.7, 4.4, 1.5), plate, (2, 2), side, inner)
    for place in (right(inner - 1.3), left(1.3 - inner)):
        p.slab("Hardware", place, box(-2, -2, 2, 2), 2.0, 0.1)
    face = inner + 0.67
    for points, wide in (([(-4.0, 1.6), (-4.0, 2.8), (-2.8, 4.0), (-1.4, 4.0)], (0, -0.7, 0.7)), ([(2.6, -1.6), (2.6, -3.0), (1.6, -4.0), (0.2, -4.0)], (0, 0.7, -0.7))):
        p.bent("Accent", [right(face + 0.02) @ Vector((a * 0.93, b * 0.93, 0)) for a, b in points], [0.5] * 4, 0.3, wide, 0.1)
    scars(p, frame((face, -3.7, -0.7), (0, 0, 1), (0, -1, 0)), 1.5, 0.15, 5, scratch)


def cog(p, channel, y0, y1, r, teeth, depth=0.5, z=0.0):
    """A solid toothed wheel around the barrel."""
    outline = []
    for i in range(teeth):
        for at, far in ((0.0, r - depth), (0.22, r - depth), (0.34, r), (0.66, r), (0.78, r - depth)):
            outline.append((turn(i + at, teeth), far))
    p.loft(channel, FLAT, [[tuple(spot(a, f, y, z)) for a, f in outline] for y in (y0, y1)])


def coil(p, channel, y0, y1, r, turns, thick, z=0.0, steps=14):
    """Wire or rope wound around the barrel."""
    n = turns * steps
    p.horn(channel, [spot(turn(i, steps), r, y0 + (y1 - y0) * i / n, z) for i in range(n + 1)], [thick] * 3, 6)
