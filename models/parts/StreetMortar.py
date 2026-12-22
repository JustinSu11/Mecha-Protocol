"""Fence Hopper: the Street mortar. The fire escape of an apartment block: a landing with a railing, ladders, and the pipe between."""

import math

from mathutils import Vector

from kit.blend import round_face, scars_on, spot
from kit.kit import Part, box
from kit.mortar import base, gun, pipe, shells
from kit.weapon import SIDES, collar, top, front

GRADE = "Street"
STYLE = "Quick fuse"
#         cream paint, brick red, park green, black iron, bare iron
COLORS = ("#cbb68c", "#a24a34", "#3f7a63", "#1d1e20", "#878b8d")


def rail(p, a, b, high, posts, ends=True):
    """A railing from a to b: a hand rail, a foot rail and thin bars. Without `ends`, its neighbors bring the posts."""
    a, b = Vector(a), Vector(b)
    up = Vector((0, 0, high))
    for t, r in ((0.12, 0.17), (1.0, 0.26)):
        p.turned("Primary", a + up * t, b + up * t, [(0, r), (1, r)], 8)
    for i in range(posts + 1):
        c = a.lerp(b, i / posts)
        if i in (0, posts) and not ends:
            continue
        r = 0.26 if i in (0, posts) else 0.13
        p.turned("Primary", c, c + up * (1.08 if i in (0, posts) else 1.0), [(0, r), (1, r)], 6)


def build():
    p = Part("StreetMortar", (16, 20, 20), seed=505)
    base(p, STYLE, "Secondary", "Detail", cheek="Primary")
    with p.group("Bricks in the wall"):
        for x in range(-2, 3):
            p.slab("Primary" if x == -1 else "Accent", front(8.88, x * 2.0, -5.75), box(-0.8, -0.28, 0.8, 0.28, 0.06), 0.16, 0.04)
    with p.group("Landing with its railing"):
        for i in range(9):
            y = 4.0 + 0.58 * i
            wide = min(6.9, 13.75 - y)  # the front corners are cut, so that the landing clears what stands next to it
            p.slab("Primary", top(-3.4), box(-wide, y - 0.17, wide, y + 0.17, 0.05), 0.3, 0.05)
        for x in (-6.7, 0, 6.7):
            p.slab("Primary", top(-3.75), box(x - 0.25, 3.8, x + 0.25, 7.0 if x else 8.9, 0.08), 0.45, 0.08)
            p.turned("Primary", (x, 6.8 if x else 8.0, -3.6), (x, 5.4 if x else 6.2, -6.0), [(0, 0.24), (1, 0.24)], 8)
        rail(p, (-4.8, 8.7, -3.4), (4.8, 8.7, -3.4), 3.2, 9)
        for _, s in SIDES:
            rail(p, (s * 6.7, 6.8, -3.4), (s * 4.8, 8.7, -3.4), 3.2, 2, ends=False)
            rail(p, (s * 6.7, 6.8, -3.4), (s * 6.7, 4.2, -3.4), 3.2, 2)
    with p.group("Slim pipe with cooling rings"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Accent", [(-14.0, 2.2), (-13.6, 2.7), (-1.6, 2.7), (-1.4, 3.05), (-0.2, 3.05), (0, 2.85)], "Secondary", 32)
        for k in range(5):
            collar(p, "Hardware", -6.2 + k * 0.9, -5.7 + k * 0.9, 2.66, 2.66, 0.4, sides=32)
        scars_on(p, round_face([(-13, 2.72), (-1.6, 2.72)]), (0, math.tau), (-10, -6.6), 6, "Detail")
        for i in range(8):
            p.turned("Detail", spot(math.tau * i / 8, 2.9, -0.8), spot(math.tau * i / 8, 3.2, -0.8), [(0, 0.22), (1, 0.16)], 6)
    with p.group("Ladder up the pipe"), p.placed(pipe(STYLE)):
        for x in (-1.3, 1.3):
            p.turned("Primary", (x, -13.0, 3.7), (x, -0.9, 3.7), [(0, 0.24), (1, 0.24)], 8)
            for y in (-12.0, -7.4, -1.6):
                p.turned("Primary", (x, y, 1.8), (x, y, 3.8), [(0, 0.2), (1, 0.2)], 6)
        for k in range(10):
            p.turned("Primary", (-1.4, -12.4 + 1.2 * k, 3.7), (1.4, -12.4 + 1.2 * k, 3.7), [(0, 0.17), (1, 0.17)], 6)
    with p.group("Four finned shells"):
        shells(p, STYLE, "Accent")
    return p
