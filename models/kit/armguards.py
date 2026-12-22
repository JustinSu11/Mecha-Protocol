"""The shoulder guards of the punching arms, with the armor of the upper arm. The body is on the left (-X)."""

import math

from kit.armbase import FRONT, SIDE, UP, armored, around, at, half
from kit.kit import box, frame
from kit.shell import FLAT, GROOVE, KEEL, SECTION, SQUARE, shell


def guard_scrap(p, grade):
    """One car-body guard that sits crooked, and a plain sleeve."""
    shell(p, "Secondary", [at(-4.5, 0, 7.4), at(3, 0.4, 8.6), at(8.6, 0.6, 3.6), at(9.4, 0.4, -5.0)], [(6.2, 1.2), (7.6, 1.7), (7.8, 1.8), (6.0, 1.2)], at(0.6, 0, 1), side=FRONT, section=SQUARE)
    shell(p, "Primary", [at(6.0, -1.8, 10.0), at(10.6, -1.8, 5.0), at(11.2, -1.8, -1.0)], [(2.2, 0.5), (2.6, 0.7), (2.2, 0.5)], at(1, 0, 0.7), side=FRONT, section=SQUARE)
    around(p, "Primary", 0, [(2.6, -6.4), (3.2, -11), (2.8, -16.6)], [(4.6, 2.4), (5.0, 3.0), (4.4, 2.4)], SQUARE)
    around(p, "Secondary", math.pi / 2, [(2.6, -8.0), (3.0, -11.6), (2.6, -15.8)], [(3.6, 1.8), (4.0, 2.2), (3.4, 1.8)], SQUARE)


def guard_ram(p, grade):
    """A round, layered guard like a tank's mantlet."""
    for i, (r, z, c) in enumerate(((8.9, 0, "Primary"), (8.2, -4.6, "Secondary"))):
        shell(p, c, [at(-4 + i * 5, 0, 8.4 - i * 3.6), at(4 + i * 2, 0, 8.6 + z * 0.7), at(r, 0, 3.4 + z), at(r + 0.5, 0, -4.4 + z)], [(5.0, 1.0), (7.4, 1.7), (7.6, 1.8), (5.6, 1.1)], at(0.7, 0, 1), side=FRONT)
    around(p, "Primary", 0, [(2.4, -6.0), (3.4, -11), (2.6, -17)], [(4.0, 2.0), (4.8, 3.0), (3.8, 2.2)])
    around(p, "Primary", math.pi / 2, [(2.8, -9.0), (3.3, -12.4), (2.8, -17)], [(3.4, 1.7), (4.0, 2.3), (3.2, 1.7)])


def guard_beast(p, grade):
    """Three blades that sweep back over the shoulder like raised fur."""
    for i, (y, k) in enumerate(((5.2, 0.86), (0.0, 1.0), (-5.0, 0.92))):
        shell(p, "Accent" if i == 1 else "Primary", [at(8.6, y * 0.8, -6.5), at(9.0, y, 1.6), at(6.2, y - 0.8, 8.4), at(2.0 - i, y - 4.6, 13.8 * k)], [(1.0, 0.8), (3.0, 1.7), (2.7, 1.5), (0.3, 0.3)], at(1, 0, 0.6), side=FRONT, section=KEEL)
    shell(p, "Secondary", [at(-3.5, 0, 6.2), at(3.0, 0, 7.2), at(7.0, 0, 2.6), at(7.4, 0, -4.0)], [(4.4, 1.0), (6.2, 1.5), (6.6, 1.6), (5.0, 1.0)], at(0.7, 0, 1), side=FRONT)
    armored(p, grade, 0, [(2.2, -5.0), (3.4, -10.6), (2.4, -17.4)], [(3.6, 1.8), (4.8, 3.2), (3.2, 2.0)], KEEL)
    around(p, "Secondary", math.pi / 2, [(2.8, -8.0), (3.4, -12), (2.8, -17.4)], [(2.6, 1.4), (3.8, 2.2), (2.4, 1.4)], KEEL)


def guard_judge(p, grade):
    """A ring of plates around a bright shoulder."""
    p.turned("Glow", (0.4, 0, 0), (7.4, 0, 0), [(0, 5.6), (0.6, 5.6), (1, 4.6)], 32)
    p.turned("Hardware", (6.6, 0, 0), (8.6, 0, 0), [(0, 5.0), (0.4, 5.2), (0.7, 4.6), (1, 3.4)], 32)
    p.turned("Accent", (8.2, 0, 0), (9.0, 0, 0), [(0, 2.8), (0.7, 2.8), (1, 2.2)], 24)
    for i in range(5):
        a = math.radians(-100 + i * 50)
        o = at(0.25, math.sin(a), math.cos(a)).normalized()
        across = o.cross(SIDE).normalized()
        shell(p, "Primary" if i % 2 == 0 else "Accent", [o * 8.6 - SIDE * 3.5, o * 9.6 + SIDE * 2.6, o * 7.4 + SIDE * 8.2], [(2.9, 1.0), (4.0, 1.7), (1.5, 0.8)], o, side=across)
    armored(p, grade, 0, [(2.4, -8.4), (3.2, -12), (2.6, -17.6)], [(3.6, 1.8), (4.6, 2.7), (3.4, 2.0)], SECTION)
    around(p, "Primary", math.pi / 2, [(3.8, -8.8), (4.4, -12.4), (3.8, -17.2)], [(3.0, 1.5), (3.8, 2.0), (2.8, 1.4)])


def sleeve(p, grade, section=SECTION, k=1.0):
    """The plain armor on the upper arm: one shell at the front and one on the outside."""
    armored(p, grade, 0, [(2.4, -6.4), (3.2, -11.4), (2.6, -17.4)], [(3.8 * k, 1.9), (4.7 * k, 2.8), (3.6 * k, 2.0)], section)
    around(p, "Secondary", half, [(2.8, -8.0), (3.3, -12), (2.8, -17.2)], [(3.0 * k, 1.6), (3.9 * k, 2.2), (2.9 * k, 1.6)], section)


def guard_dome(p, grade):
    """One smooth, round cap."""
    p.turned("Primary", (-3.6, 0, 1.0), (10.6, 0, 1.0), [(0, 8.4), (0.06, 9.2), (0.35, 9.4), (0.62, 8.2), (0.84, 5.6), (0.97, 2.4), (1, 1.6)], 36)
    p.turned("Accent", (9.6, 0, 1.0), (11.4, 0, 1.0), [(0, 3.0), (0.7, 3.0), (1, 2.3)], 24)
    sleeve(p, grade)


def guard_leaves(p, grade):
    """Four leaves that lie over each other, from the neck down to the elbow."""
    for i in range(4):
        x, z = 2.6 + i * 2.5, 8.8 - i * i * 0.7 - i * 2.4
        o = at(0.35 + i * 0.3, 0, 1).normalized()
        shell(p, ("Primary", "Secondary", "Primary", "Accent")[i], [at(x - 5.4, 0, z + 0.6), at(x - 1.6, 0, z + 0.4), at(x + 1.6, 0, z - 3.6)], [(6.0 + i * 0.3, 1.1), (7.4 + i * 0.2, 1.5), (6.6, 0.9)], o, side=FRONT, section=SQUARE)
    sleeve(p, grade, SQUARE)


def guard_wedge(p, grade):
    """A sharp wedge that points out to the side."""
    for s in (1, -1):
        o = at(0.35, s * 0.55, 0.75).normalized()
        shell(p, "Primary", [at(-4, s * 2.8, 7.6), at(3.4, s * 3.8, 7.6), at(13.6, s * 1.4, 1.0)], [(3.4, 1.0), (4.6, 1.8), (1.6, 0.9)], o, side=o.cross(SIDE).normalized(), section=SQUARE)
    shell(p, "Secondary", [at(5, 0, 3.4), at(9.4, 0, -1.2), at(9.6, 0, -6.6)], [(5.0, 1.0), (5.8, 1.5), (3.2, 0.9)], SIDE, side=FRONT, section=SQUARE)
    shell(p, "Accent", [at(-4, 0, 9.6), at(4, 0, 9.4), at(13.8, 0, 2.4)], [(1.0, 0.8), (1.2, 1.0), (0.8, 0.7)], at(0.4, 0, 1), side=FRONT, section=SQUARE)
    sleeve(p, grade, KEEL)


def guard_crate(p, grade):
    """A square block with cut corners and a dark vent on its side."""
    p.loft("Primary", FLAT, [[(x, y, z) for x, y in box(-4 + e, -7.8 + e, 9.4 - e, 7.8 - e, 2.0)] for z, e in ((-5.4, 0.7), (-4.8, 0), (7.4, 0), (9.0, 1.5))])
    for y in (-3.6, 0, 3.6):
        shell(p, "Hardware", [at(9.2, y, 5.6), at(9.5, y, 1.4), at(9.2, y, -3.0)], [(1.0, 0.6), (1.0, 0.7), (1.0, 0.6)], SIDE, side=FRONT, section=SQUARE)
    shell(p, "Accent", [at(-3, 0, 9.0), at(2.6, 0, 9.4), at(8, 0, 9.0)], [(2.4, 0.8), (2.6, 0.9), (2.4, 0.8)], UP, side=FRONT, section=SQUARE)
    sleeve(p, grade, SQUARE)


def guard_horn(p, grade):
    """A low guard with one great horn that rises from it."""
    shell(p, "Primary", [at(-4, 0, 7.0), at(3, 0, 8.4), at(8.4, 0, 3.6), at(9.4, 0, -5.0)], [(5.6, 1.0), (7.2, 1.7), (7.2, 1.8), (4.6, 1.0)], at(0.7, 0, 1), side=FRONT, section=GROOVE)
    p.turned("Hardware", at(5.2, 0, 5.6), at(8.4, 0, 9.6), [(0, 3.8), (0.6, 4.2), (1, 3.4)], 24)
    p.horn("Accent", [at(7.4, 0, 8.4), at(12.4, 0.8, 12.4), at(13.0, 2.6, 18.4), at(9.0, 5.0, 23.0)], [3.1, 2.7, 1.8, 0.2], 16)
    sleeve(p, grade)


def guard_fan(p, grade):
    """Plates that open to the back like a fan."""
    for i in range(5):
        a = math.radians(-18 + i * 32)
        o = at(0, -math.sin(a), math.cos(a))
        x = 4.2 + i * 1.15
        shell(p, "Accent" if i == 4 else "Secondary" if i % 2 else "Primary", [at(x, 0, 0) + o * 3.0, at(x + 0.8, 0, 0) + o * 10.0, at(x + 0.4, 0, 0) + o * (18.0 - abs(i - 2) * 1.6)], [(2.6, 0.8), (3.9, 1.0), (0.6, 0.4)], SIDE, side=o.cross(SIDE).normalized(), section=KEEL)
    p.turned("Hardware", (5.0, 0, 0), (10.4, 0, 0), [(0, 4.0), (0.85, 4.0), (1, 3.2)], 28)
    p.turned("Primary", (9.6, 0, 0), (11.6, 0, 0), [(0, 5.4), (0.5, 5.2), (1, 3.0)], 28)
    sleeve(p, grade, KEEL)


def guard_disc(p, grade):
    """A large, flat, round shield on the outside of the shoulder."""
    p.turned("Primary", (5.6, 0, 0), (8.8, 0, 0), [(0, 10.6), (0.35, 11.4), (0.7, 10.8), (1, 8.4)], 40)
    p.turned("Secondary", (8.2, 0, 0), (10.0, 0, 0), [(0, 7.4), (0.6, 7.2), (1, 5.8)], 36)
    p.turned("Accent", (9.4, 0, 0), (12.0, 0, 0), [(0, 3.8), (0.5, 3.8), (1, 2.0)], 24)
    p.ring_of_bolts(frame((8.7, 0, 0), FRONT, UP), 9.0, 10, 0, 0.45)
    sleeve(p, grade)


def guard_shards(p, grade):
    """A cluster of crystals that grows up and out of the shoulder."""
    shell(p, "Primary", [at(-3.4, 0, 6.4), at(3.4, 0, 7.4), at(7.6, 0, 2.0), at(7.8, 0, -4.4)], [(4.6, 0.9), (6.6, 1.5), (6.6, 1.5), (4.0, 0.9)], at(0.7, 0, 1), side=FRONT, section=KEEL)
    for i, (x, y, dx, dy, dz, long) in enumerate(((4, 0, 0.45, 0, 1, 14), (5.5, 4, 0.7, 0.5, 0.8, 10), (5.0, -4, 0.6, -0.6, 0.9, 11), (7, 1.5, 1, 0.2, 0.25, 9), (1, 3, 0.0, 0.4, 1, 9), (1.5, -3, 0.1, -0.4, 1, 10))):
        a, d = at(x, y, 4.6 if i != 3 else 0), at(dx, dy, dz).normalized()
        p.turned(("Accent", "Primary", "Secondary")[i % 3], a, a + d * long, [(0, 1.6), (0.6, 2.4), (0.98, 0.3), (1, 0.05)], 6)
    sleeve(p, grade, KEEL)


def guard_hoops(p, grade):
    """Hoops like ribs over an open, dark shoulder."""
    for i in range(4):
        x, r = -1.6 + i * 3.3, 9.4 - i * i * 0.45
        line = [at(x + abs(t) * 0.3, math.sin(t) * r, math.cos(t) * r) for t in [math.radians(-125 + k * 250 / 16) for k in range(17)]]
        p.horn("Accent" if i == 1 else "Primary", line, [0.4, 1.4, 1.6, 1.4, 0.4], 12)
    shell(p, "Secondary", [at(-3, 0, 9.8), at(4, 0, 9.2), at(9.6, 0, 5.4)], [(1.6, 1.0), (1.9, 1.3), (0.6, 0.6)], at(0.4, 0, 1), side=FRONT, section=KEEL)
    p.turned("Hardware", (5, 0, 0), (9.6, 0, 0), [(0, 4.4), (0.8, 4.4), (1, 3.4)], 28)
    sleeve(p, grade)


def guard_cowl(p, grade):
    """A high collar that stands up beside the head, over a small cap."""
    shell(p, "Primary", [at(-2.4, 0, 4.0), at(-3.4, 0, 10), at(0.4, 0, 17.4)], [(6.6, 1.2), (7.0, 1.6), (3.0, 0.8)], SIDE, side=FRONT, section=SECTION)
    shell(p, "Secondary", [at(-1, 0, 7.4), at(5.4, 0, 6.8), at(8.8, 0, 0.6), at(9.0, 0, -5.6)], [(5.4, 1.0), (6.6, 1.6), (6.4, 1.5), (4.0, 0.9)], at(0.7, 0, 1), side=FRONT, section=SECTION)
    shell(p, "Accent", [at(8.6, 0, 3.0), at(9.9, 0, -1.4), at(9.6, 0, -5.4)], [(1.4, 0.7), (1.8, 0.9), (1.2, 0.6)], SIDE, side=FRONT, section=KEEL)
    sleeve(p, grade)


def guard_straps(p, grade):
    """The bare ball with two crossed straps and a pad on top."""
    for s in (1, -1):
        line = [at(math.sin(t) * 4 + 1.4 * s * math.cos(t * 2), math.sin(t) * 7.4, math.cos(t) * 7.4) for t in [math.radians(-105 + k * 210 / 16) for k in range(17)]]
        p.bent("Secondary", line, [3.0] * 17, 1.2, SIDE, 0.3)
    shell(p, "Primary", [at(-4.0, 0, 8.6), at(1.6, 0, 9.8), at(7.0, 0, 7.4)], [(4.4, 1.2), (5.4, 1.9), (4.0, 1.1)], at(0.25, 0, 1), side=FRONT, section=SQUARE)
    p.turned("Accent", (5.6, 0, 0), (8.6, 0, 0), [(0, 4.8), (0.6, 4.8), (1, 3.8)], 8)
    sleeve(p, grade, SQUARE, 1.12)


def guard_halo(p, grade):
    """A wide ring that stands around the shoulder without touching it."""
    n = 6
    for j in range(n):
        line = [at(4.4, math.sin(a) * 12.0, math.cos(a) * 12.0) for a in [j * math.tau / n + (k / 8 - 0.5) * math.tau / n * 0.84 for k in range(9)]]
        p.bent("Accent" if j % 2 else "Primary", line, [1.8, 3.6, 4.6, 5.0, 5.0, 5.0, 4.6, 3.6, 1.8], 1.5, SIDE, 0.4)
    p.turned("Glow", (1, 0, 0), (8.0, 0, 0), [(0, 6.0), (0.6, 6.0), (1, 4.4)], 32)
    p.turned("Hardware", (7.2, 0, 0), (10.0, 0, 0), [(0, 4.6), (0.6, 4.4), (1, 2.6)], 28)
    shell(p, "Secondary", [at(-3, 0, 7.0), at(3, 0, 7.4), at(7.6, 0, 3.6)], [(3.0, 1.0), (3.8, 1.4), (2.0, 0.8)], at(0.5, 0, 1), side=FRONT, section=KEEL)
    sleeve(p, grade, KEEL)
