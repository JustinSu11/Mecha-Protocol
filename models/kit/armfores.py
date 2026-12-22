"""The forearms of the punching arms, one for each design. Each one hangs down from the elbow and has an outline of its own."""

import math

from mathutils import Vector

from kit.armbase import FORE, FRONT, SIDE, UP, armored, around, at, bar, half
from kit.kit import box
from kit.shell import FLAT, GROOVE, KEEL, SECTION, SQUARE, shell


def fore_scrap(p, grade):
    """A square chute of odd panels, with the inside left open over two pistons."""
    around(p, "Primary", 0, [(3.4, 1.0), (4.6, -9), (5.2, -23)], [(5.2, 2.4), (6.6, 3.6), (7.6, 4.2)], SQUARE, 0, 0.42)
    around(p, "Secondary", 0, [(3.4, 1.0), (4.6, -9), (5.2, -23)], [(5.2, 2.4), (6.6, 3.6), (7.6, 4.2)], SQUARE, 0.46, 1)
    around(p, "Primary", half, [(3.4, -3.0), (4.8, -11), (5.6, -23)], [(4.4, 2.2), (6.0, 3.2), (7.2, 3.6)], SQUARE)
    around(p, "Accent", half, [(6.6, -13), (7.8, -16), (8.6, -20)], [(3.0, 1.2), (3.6, 1.6), (3.8, 1.6)], SQUARE)
    around(p, "Secondary", math.pi, [(3.2, -2.0), (4.4, -10), (5.0, -22)], [(4.8, 2.0), (5.8, 3.0), (6.8, 3.4)], SQUARE)
    for y in (2.6, -2.6):
        p.piston((-5.2, y, -3.0), (-6.6, y, -23.4), 1.4)
    bar(p, (-3.6, 0, -4.2), (-3.6, 0, -2.2), 2.6, 4.2)
    bar(p, (-4.6, 0, -24.4), (-4.6, 0, -22.4), 3.4, 4.6)
    p.hose([at(-4.0, -5.0, -1.0), at(-8.4, -5.6, -9), at(-7.6, -5.0, -20)], 0.8)


def fore_ram(p, grade):
    """A sleeve with a second, wider one around it, like a gun that recoils."""
    a, b = at(0, 0, -2.4), at(0, 0, -FORE + 2.0)
    p.turned("Secondary", a, a.lerp(b, 0.5), [(0, 4.6), (0.08, 5.6), (0.9, 6.0), (1, 5.6)], 36)
    for i in range(4):
        around(p, "Primary", half * i, [(5.0, -9.0), (5.8, -15), (6.0, -24.6)], [(3.8, 1.8), (5.0, 2.6), (5.4, 2.7)])
    p.turned("Accent", at(0, 0, -20.0), at(0, 0, -21.6), [(0, 8.4), (0.15, 9.0), (0.85, 9.0), (1, 8.4)], 8)
    for s in (1, -1):
        p.piston((s * 5.4, -5.4, -2.4), (s * 6.4, -6.4, -20.0), 1.1)
        bar(p, (s * 4.2, -4.4, -3.6), (s * 4.2, -4.4, -2.0), 2.2, 2.2)


def fore_beast(p, grade):
    """Long scales with light between them, and a blade that stands up behind the elbow."""
    for i, (angle, c) in enumerate(((0, None), (half, None), (math.pi, "Secondary"), (-half, "Secondary"))):
        line, sizes = [(3.4, 1.0), (5.6, -9.0), (6.6, -18), (5.4, -25.4)], [(2.6, 1.6), (5.6, 3.2), (6.6, 3.7), (4.8, 2.6)]
        if c:
            around(p, c, angle, [(3.2, -2.0), (4.8, -10), (5.4, -18), (4.8, -25)], [(2.4, 1.4), (4.8, 2.6), (5.6, 3.0), (4.2, 2.2)], KEEL)
        else:
            armored(p, grade, angle, line, sizes, KEEL)
    shell(p, "Accent", [at(0, -8.4, -19), at(0, -10.0, -9), at(0, -9.4, 1.0), at(0, -6.4, 11.5)], [(0.8, 0.8), (1.9, 2.2), (1.7, 2.0), (0.25, 0.3)], -FRONT, side=SIDE, section=KEEL)
    bar(p, (0, -5.4, -11.0), (0, -5.4, -7.0), 1.6, 3.4)


def fore_judge(p, grade):
    """A bright core in a shell of plates that hang free."""
    p.turned("Glow", at(0, 0, -1.5), at(0, 0, -FORE + 1.4), [(0, 3.4), (0.3, 5.0), (0.8, 6.0), (1, 5.0)], 32)
    for i in range(6):
        angle = i * math.tau / 6
        c = "Primary" if i % 2 == 0 else "Secondary"
        for j, (t, u) in enumerate(((0, 0.29), (0.34, 0.66), (0.71, 1))):
            around(p, "Accent" if (i % 2 and j == 1) else c, angle, [(5.0, 0.4), (7.2, -9), (8.6, -18), (7.6, -25)], [(2.0, 1.0), (3.2, 1.7), (4.0, 2.0), (3.3, 1.5)], SECTION, t, u)
    for z, r in ((-7.6, 5.6), (-17.0, 6.8)):
        p.turned("Hardware", at(0, 0, z), at(0, 0, z - 1.0), [(0, r), (0.3, r + 0.5), (0.7, r + 0.5), (1, r)], 32)


def fore_drum(p, grade):
    """An oil drum: fattest in the middle, with three rolled rings and a dented hatch."""
    p.turned("Primary", at(0, 0, -1.6), at(0, 0, -FORE + 2.4), [(0, 5.0), (0.05, 6.4), (0.4, 8.2), (0.62, 8.4), (0.94, 7.0), (1, 5.6)], 28)
    for z, r in ((-6.2, 7.4), (-13.4, 8.7), (-20.4, 8.1)):
        p.turned("Hardware", at(0, 0, z + 0.7), at(0, 0, z - 0.7), [(0, r), (0.25, r + 0.7), (0.75, r + 0.7), (1, r)], 28)
    around(p, "Secondary", 0.5, [(7.2, -7.6), (8.0, -10), (7.9, -12.2)], [(3.4, 1.0), (3.6, 1.2), (3.4, 1.0)], SQUARE)
    around(p, "Accent", half + 0.4, [(7.8, -14.8), (7.8, -17), (7.4, -19)], [(4.0, 0.9), (4.2, 1.1), (3.8, 0.9)], SQUARE)
    p.hose([at(-5.0, 6.4, -3.0), at(-9.4, 4.0, -12), at(-6.0, 5.4, -22)], 0.8)


def fore_bare(p, grade):
    """Bare pistons behind one long slab that covers only the outside."""
    for x, y in ((-3.6, 4.0), (-3.6, -4.0), (2.4, 4.8), (2.4, -4.8)):
        p.piston((x, y, -2.0), (x * 1.3, y * 1.2, -FORE + 3.0), 1.5)
    for z, k in ((-3.0, 1.0), (-13.0, 1.12), (-23.0, 1.28)):
        bar(p, (-0.4, 0, z - 1), (-0.4, 0, z + 1), 4.8 * k, 5.4 * k)
    around(p, "Primary", half, [(5.4, 3.6), (6.8, -8), (8.4, -26)], [(4.6, 1.2), (7.0, 1.7), (9.0, 2.0)], SQUARE, 0, 0.6)
    around(p, "Secondary", half, [(5.2, 3.6), (6.6, -8), (8.2, -26)], [(4.6, 1.2), (7.0, 1.7), (9.0, 2.0)], SQUARE, 0.57, 1)
    around(p, "Accent", half, [(8.4, -9.5), (8.9, -12), (9.3, -14.5)], [(2.0, 0.6), (2.2, 0.7), (2.0, 0.6)], SQUARE)


def fore_steps(p, grade):
    """Three blocks, each one bigger than the one above it."""
    for z0, z1, r, c in ((0.6, -7.4, 5.0, "Secondary"), (-8.2, -15.8, 6.8, "Primary"), (-16.6, -25.4, 8.6, "Primary")):
        p.loft(c, FLAT, [[(x, y, z) for x, y in box(-r + e, -r + e, r - e, r - e, 1.6)] for z, e in ((z1, 0.6), (z1 + 0.6, 0), (z0 - 0.6, 0), (z0, 0.6))])
        for s in (1, -1):
            around(p, "Hardware", s * half, [(r - 0.6, z0 - 2.0), (r - 0.5, (z0 + z1) / 2), (r - 0.6, z1 + 2.0)], [(r * 0.45, 0.8), (r * 0.45, 0.9), (r * 0.45, 0.8)], SQUARE)
    around(p, "Accent", 0, [(8.0, -18.4), (8.2, -21), (8.0, -23.6)], [(5.4, 0.8), (5.6, 1.0), (5.4, 0.8)], SQUARE)


def fore_boom(p, grade):
    """An open crane boom with crossed struts, wider at the wrist."""
    r = lambda z: 4.6 - z * 0.16
    corners = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    for x, y in corners:
        a, b = at(x * r(0.4), y * r(0.4), 0.4), at(x * r(-25), y * r(-25), -25.0)
        p.turned("Primary", a, b, [(0, 1.3), (0.03, 1.7), (0.97, 1.7), (1, 1.3)], 8)
    levels = [-1.0, -9.0, -17.0, -25.0]
    for (x, y), (u, v) in zip(corners, corners[1:] + corners[:1]):
        for i, (top, low) in enumerate(zip(levels, levels[1:])):
            a, b = at(x * r(top), y * r(top), top), at(u * r(low), v * r(low), low)
            if i % 2:
                a, b = at(u * r(top), v * r(top), top), at(x * r(low), y * r(low), low)
            p.turned("Secondary", a, b, [(0, 0.9), (1, 0.9)], 8)
        for z in levels[1:]:
            p.turned("Hardware", at(x * r(z), y * r(z), z), at(u * r(z), v * r(z), z), [(0, 1.1), (1, 1.1)], 8)
    p.turned("Hardware", at(0, 0, 0), at(0, 0, -FORE), [(0, 3.4), (0.4, 3.4), (0.42, 2.4), (1, 2.4)], 20)
    around(p, "Accent", half, [(7.0, -17.6), (7.9, -21), (8.6, -25.6)], [(6.8, 1.0), (7.6, 1.3), (8.2, 1.0)], SQUARE)


def fore_scoop(p, grade):
    """A digger's bucket, turned over: a wide curved back that reaches down over the hand."""
    around(p, "Primary", math.pi, [(3.0, 1.0), (7.4, -8), (8.6, -19), (6.6, -31)], [(4.0, 1.4), (7.2, 2.2), (9.6, 2.6), (10.0, 1.6)], SQUARE)
    for s in (1, -1):
        shell(p, "Secondary", [at(s * 5.4, -4.4, -4), at(s * 7.8, -4.0, -14), at(s * 9.4, -3.6, -26)], [(2.4, 1.0), (4.6, 1.4), (5.0, 1.0)], SIDE * s, side=FRONT, section=SQUARE)
        p.piston((s * 3.4, 4.2, -2.0), (s * 4.6, 4.8, -FORE + 3.4), 1.5)
    around(p, "Primary", 0, [(3.2, -4.0), (4.0, -9), (3.6, -15)], [(3.4, 1.6), (4.4, 2.2), (3.6, 1.6)], SQUARE)
    for x in (-7.0, -2.4, 2.4, 7.0):
        shell(p, "Accent", [at(x, -7.6, -27), at(x, -7.0, -31), at(x, -5.4, -35.5)], [(1.5, 1.2), (1.3, 1.0), (0.4, 0.4)], -FRONT, side=SIDE, section=SQUARE)


def fore_tube(p, grade):
    """A slim forearm in two long halves with a dark gap all the way down."""
    for s, c in ((1, "Primary"), (-1, "Primary")):
        around(p, c, s * half, [(3.0, 2.6), (4.4, -6), (4.0, -16), (4.8, -25.6)], [(4.2, 2.0), (5.6, 3.0), (4.8, 2.6), (6.4, 3.0)], SECTION)
    around(p, "Accent", 0, [(4.0, -6), (4.6, -12), (4.4, -19)], [(1.3, 0.8), (1.6, 1.0), (1.3, 0.8)], SQUARE)
    around(p, "Secondary", math.pi, [(4.0, -4), (4.8, -10), (4.4, -17)], [(2.2, 1.0), (2.8, 1.5), (2.2, 1.0)], SQUARE)
    p.turned("Hardware", at(0, 0, -21.4), at(0, 0, -23.0), [(0, 7.0), (0.3, 7.6), (0.7, 7.6), (1, 7.0)], 28)


def fore_pipes(p, grade):
    """Flared like a wheel arch over the wrist, with two exhaust pipes that run up past the elbow."""
    around(p, "Primary", half, [(3.4, 1.0), (4.0, -8), (5.6, -17), (10.4, -25.4)], [(4.0, 2.0), (4.8, 2.6), (6.6, 2.8), (8.6, 1.4)], SECTION)
    around(p, "Primary", 0, [(3.4, 0.0), (3.8, -8), (5.0, -17), (8.4, -25)], [(4.0, 1.8), (4.4, 2.2), (6.0, 2.4), (7.8, 1.4)], SECTION)
    around(p, "Secondary", -half, [(3.4, -2.0), (4.0, -10), (5.4, -23)], [(4.0, 1.8), (4.4, 2.2), (6.0, 2.4)], SECTION)
    for x in (2.8, -2.8):
        line = [at(x, -5.4, -21), at(x, -7.0, -14), at(x, -7.4, -2), at(x, -9.6, 7.5)]
        p.hose(line, 1.7)
        tip, d = line[-1], (line[-1] - line[-2]).normalized()
        p.turned("Accent", tip - d * 3.4, tip + d * 0.6, [(0, 2.2), (0.9, 2.5), (1, 2.3), (1, 1.6), (0.3, 1.5)], 20)
    bar(p, (0, -6.6, -11.0), (0, -6.6, -9.0), 5.0, 2.0)


def fore_slats(p, grade):
    """Five slats that lie over each other like a roller shutter."""
    for i in range(5):
        z, r = 1.0 - i * 5.2, 3.6 + i * 0.62
        for angle, c in ((0, "Primary"), (half, "Secondary" if i % 2 else "Primary"), (math.pi, "Primary"), (-half, "Secondary")):
            around(p, "Accent" if i == 3 and angle == half else c, angle, [(r - 0.4, z), (r + 1.0, z - 3.0), (r + 2.0, z - 6.4)], [(r + 0.3, 1.2), (r + 1.2, 1.7), (r + 2.0, 1.1)], SQUARE)


def fore_visor(p, grade):
    """A round cap over the elbow and one long, smooth visor down the front."""
    p.turned("Primary", at(-6.4, -0.8, 0), at(6.4, -0.8, 0), [(0, 5.2), (0.12, 7.0), (0.5, 7.8), (0.88, 7.0), (1, 5.2)], 28)
    around(p, "Secondary", 0, [(4.6, -5.0), (6.6, -13), (6.4, -25.6)], [(5.0, 1.6), (6.8, 2.4), (7.4, 1.8)], GROOVE)
    around(p, "Primary", math.pi, [(3.4, -7.0), (4.8, -15), (5.0, -25)], [(4.6, 2.0), (6.0, 2.8), (6.4, 2.4)])
    for s in (1, -1):
        around(p, "Primary", s * half, [(3.8, -9.0), (4.6, -16), (5.0, -25)], [(3.0, 1.6), (4.2, 2.2), (4.4, 2.0)])
    around(p, "Accent", 0, [(8.4, -8.0), (8.9, -9.6), (9.0, -11.4)], [(5.2, 0.5), (5.6, 0.7), (5.4, 0.5)], SQUARE)


def fore_shield(p, grade):
    """One tall, curved shield on the outside, from over the elbow to below the knuckles."""
    line = [(7.4, 9.0), (8.8, -6), (8.8, -22), (7.4, -37)]
    around(p, "Primary", half, line, [(6.4, 0.9), (10.0, 1.5), (10.0, 1.5), (6.4, 0.9)], SQUARE)
    around(p, "Accent", half, [(9.9, -2.0), (10.4, -4), (10.4, -6)], [(8.4, 0.7), (8.6, 0.8), (8.8, 0.7)], SQUARE)
    around(p, "Secondary", half, [(9.6, -12), (10.2, -18), (9.6, -26)], [(5.4, 0.8), (6.0, 1.2), (5.4, 0.8)], SQUARE)
    for angle in (0, math.pi, -half):
        around(p, "Secondary" if angle == -half else "Primary", angle, [(3.0, 0.4), (3.8, -10), (4.2, -24.6)], [(3.4, 1.8), (4.4, 2.4), (5.0, 2.4)])
    for z in (-5.0, -21.0):
        p.turned("Hardware", at(3, 0, z), at(8.6, 0, z), [(0, 2.4), (0.8, 2.4), (1, 3.0)], 20)


def fore_baton(p, grade):
    """A slim forearm with a heavy bar beside it that sticks out behind the elbow and past the wrist."""
    for angle, c in ((0, "Primary"), (math.pi, "Primary"), (-half, "Secondary")):
        around(p, c, angle, [(2.8, 0.0), (3.8, -9), (3.4, -18), (4.2, -25)], [(3.4, 1.7), (4.4, 2.5), (4.0, 2.2), (5.0, 2.4)])
    a, b = at(8.2, 0, 13.0), at(8.2, 0, -33.0)
    p.turned("Secondary", a, b, [(0, 2.0), (0.02, 2.8), (0.2, 2.8), (0.22, 2.2), (0.46, 2.2), (0.48, 3.0), (0.98, 3.0), (1, 2.2)], 20)
    for z in (11.0, -12.0, -29.0):
        p.turned("Accent", at(8.2, 0, z), at(8.2, 0, z - 1.8), [(0, 3.0), (0.2, 3.6), (0.8, 3.6), (1, 3.0)], 20)
    for z in (-4.0, -20.0):
        bar(p, (5.2, 0, z - 1.4), (5.2, 0, z + 1.4), 3.4, 2.0)


def fore_glacis(p, grade):
    """Slanted sides that meet in one sharp edge at the front, like the nose of a tank."""
    for s in (1, -1):
        o = Vector((s * 0.82, 0.57, 0)).normalized()
        shell(p, "Primary", [o * 2.6 + UP * 1.4, o * 5.4 - UP * 10, o * 6.2 - UP * 25.4], [(4.4, 1.4), (7.6, 2.0), (9.0, 1.8)], o, side=o.cross(UP), section=SQUARE)
        around(p, "Secondary", math.pi - s * 0.7, [(3.0, -1.0), (4.6, -11), (5.6, -25)], [(3.4, 1.6), (4.6, 2.2), (5.6, 2.0)], SQUARE)
    around(p, "Accent", 0, [(6.8, 0.6), (10.8, -11), (12.0, -25.0)], [(0.6, 0.8), (1.0, 1.2), (1.2, 1.0)], SQUARE)


def fore_twin(p, grade):
    """Two separate beams with daylight between them, joined at both ends."""
    p.turned("Hardware", at(0, 0, 0), at(0, 0, -5.0), [(0, 4.6), (1, 3.6)], 24)
    for s in (1, -1):
        for q, c in ((1, "Primary"), (-1, "Secondary")):
            shell(p, c, [at(s * 6.6, q * 0.4, 2.6), at(s * 7.6, q * 0.6, -11), at(s * 7.6, q * 0.6, -25.6)], [(4.0, 1.7), (5.4, 2.4), (6.0, 2.4)], SIDE * s * q, side=FRONT, section=SQUARE)
        around(p, "Accent", s * half, [(9.4, -14), (9.8, -17), (9.4, -20)], [(4.0, 0.6), (4.4, 0.8), (4.0, 0.6)], SQUARE)
    for z in (-1.6, -23.4):
        bar(p, (0, 0, z - 1.6), (0, 0, z + 1.6), 7.4, 3.6)


def fore_cone(p, grade):
    """A short, plain cone that ends in two thick collars, so the ball below looks even bigger."""
    for i in range(6):
        around(p, "Secondary" if i % 3 == 2 else "Primary", i * math.tau / 6, [(3.2, 0.6), (3.8, -6), (5.0, -15.4)], [(2.2, 1.4), (2.6, 1.7), (3.3, 1.8)], SQUARE)
    p.turned("Hardware", at(0, 0, -15), at(0, 0, -FORE + 1), [(0, 4.6), (0.5, 3.8), (1, 4.6)], 24)
    for z in (-17.2, -20.8):
        p.turned("Accent", at(0, 0, z + 1.3), at(0, 0, z - 1.3), [(0, 5.4), (0.25, 6.6), (0.75, 6.6), (1, 5.4)], 8)


def fore_tower(p, grade):
    """An eight-sided tower with battlements around the wrist."""
    p.turned("Primary", at(0, 0, 0.6), at(0, 0, -19.0), [(0, 5.2), (0.04, 5.8), (0.95, 7.2), (1, 6.6)], 8)
    p.turned("Secondary", at(0, 0, -19.6), at(0, 0, -25.6), [(0, 8.0), (0.1, 9.4), (0.9, 9.8), (1, 9.0)], 8)
    for i in range(8):
        a = (i + 0.5) * math.tau / 8
        o = at(math.cos(a), math.sin(a), 0)
        shell(p, "Primary" if i % 2 else "Accent", [o * 8.4 - UP * 22, o * 8.8 - UP * 18, o * 8.8 - UP * 14.6], [(2.2, 1.0), (2.2, 1.2), (2.0, 1.0)], o, side=o.cross(UP), section=SQUARE)
    for angle in (0, half, math.pi, -half):
        around(p, "Hardware", angle, [(5.4, -4), (5.8, -8), (6.2, -12)], [(0.7, 0.7), (0.7, 0.8), (0.7, 0.7)], SQUARE)


def fore_press(p, grade):
    """Four thick columns between two plates: a press."""
    p.loft("Primary", FLAT, [[(x, y, z) for x, y in box(-8 + e, -8 + e, 8 - e, 8 - e, 2.2)] for z, e in ((-5.4, 0.5), (-4.9, 0), (-1.0, 0), (-0.5, 0.5))])
    p.loft("Primary", FLAT, [[(x, y, z) for x, y in box(-9.4 + e, -9.4 + e, 9.4 - e, 9.4 - e, 2.6)] for z, e in ((-26.0, 0.5), (-25.5, 0), (-20.6, 0), (-20.1, 0.5))])
    for x in (-5.8, 5.8):
        for y in (-5.8, 5.8):
            p.turned("Hardware", at(x, y, -5), at(x, y, -21), [(0, 2.8), (0.45, 2.8), (0.5, 2.0), (1, 2.0)], 20)
            p.turned("Accent", at(x, y, -5.2), at(x, y, -7.0), [(0, 3.2), (0.8, 3.2), (1, 2.8)], 20)
    around(p, "Secondary", 0, [(2.0, -6), (2.4, -12), (2.0, -19)], [(2.6, 1.4), (2.8, 1.8), (2.6, 1.4)], SQUARE)


def fore_tusks(p, grade):
    """A broad forearm with two long tusks that curve forward past the fist."""
    armored(p, grade, half, [(3.4, 2.0), (5.8, -8), (6.4, -18), (5.6, -25.4)], [(4.4, 1.8), (7.0, 3.0), (7.2, 3.2), (6.0, 2.4)], SECTION)
    around(p, "Secondary", -half, [(3.2, 0), (5.0, -10), (5.2, -25)], [(4.0, 1.8), (6.2, 2.8), (5.6, 2.4)])
    around(p, "Primary", math.pi, [(3.2, 0), (5.2, -10), (5.0, -25)], [(3.0, 1.6), (4.6, 2.4), (4.2, 2.0)])
    around(p, "Primary", 0, [(3.4, 0), (5.4, -8), (5.8, -17)], [(3.4, 1.8), (5.0, 2.6), (4.2, 1.6)], GROOVE)
    for s in (1, -1):
        p.turned("Hardware", at(s * 5.6, 5.0, -14.0), at(s * 6.3, 7.0, -18.6), [(0, 2.6), (0.7, 3.0), (1, 2.6)], 20)
        p.horn("Accent", [at(s * 6.2, 6.6, -17.6), at(s * 9.0, 9.4, -25), at(s * 9.4, 9.6, -33), at(s * 6.6, 6.2, -41)], [2.4, 2.1, 1.5, 0.2], 16)


def fore_fins(p, grade):
    """Slim and dark, with three curved blades that sweep back from the outside."""
    for angle, c in ((0.35, "Primary"), (-half, "Secondary"), (math.pi, "Primary")):
        line, sizes = [(2.8, 1.0), (4.2, -9), (3.8, -18), (4.4, -25)], [(2.4, 1.4), (3.8, 2.5), (3.4, 2.2), (4.4, 2.2)]
        if c == "Primary":
            armored(p, grade, angle, line, sizes, KEEL)
        else:
            around(p, c, angle, line, sizes, KEEL)
    for i, z in enumerate((-20.5, -13.0, -5.5)):
        k = 1 - i * 0.1
        shell(p, "Accent" if i == 1 else "Primary", [at(3.4, 1.0, z - 2.5), at(8.0 * k, -2.0, z + 0.5), at(11.0 * k, -7.0, z + 6), at(11.4 * k, -13.0 * k, z + 14)], [(4.4, 1.6), (4.2, 1.5), (2.9, 1.1), (0.3, 0.3)], SIDE + UP * -0.6, side=(FRONT + UP * -0.5).normalized(), section=KEEL)


def fore_greave(p, grade):
    """A bracer that is widest at the elbow, with a tall collar and flutes like a column."""
    p.turned("Glow", at(0, 0, 1), at(0, 0, -FORE + 2), [(0, 7.6), (0.2, 7.3), (0.7, 5.4), (1, 5.4)], 28)
    for i in range(8):
        a = (i + 0.5) * math.tau / 8
        around(p, "Primary" if i % 2 else "Secondary", a, [(8.6, 6.4), (7.6, -4), (5.4, -15), (5.0, -22)], [(3.0, 1.0), (2.75, 1.7), (1.9, 1.5), (1.75, 1.2)], KEEL)
    p.turned("Accent", at(0, 0, -20.8), at(0, 0, -25.4), [(0, 6.4), (0.15, 7.8), (0.5, 7.2), (0.85, 7.8), (1, 6.8)], 32)


def fore_crater(p, grade):
    """Broken basalt around a burning core that opens at the wrist like a crater."""
    p.turned("Glow", at(0, 0, -2), at(0, 0, -FORE + 2.0), [(0, 3.8), (0.5, 5.6), (1, 7.8)], 24)
    dice = p.random
    for i in range(7):
        a = i * math.tau / 7
        for j, (z0, z1, r0, r1) in enumerate(((1.6, -8.6, 4.4, 6.0), (-9.6, -17.0, 6.2, 7.2), (-18.0, -26.0, 7.4, 10.2))):
            turn, k = a + (j % 2) * 0.45, dice.uniform(0.85, 1.1)
            w = r1 * 0.47 * k
            around(p, ("Primary", "Secondary", "Primary")[(i + j) % 3], turn, [(r0, z0 + dice.uniform(-1, 1)), ((r0 + r1) / 2 + 0.4, (z0 + z1) / 2), (r1, z1 + dice.uniform(-1.6, 0.6))], [(w * 0.8, 1.3), (w, 2.2 * k), (w * 0.85, 1.4)], SQUARE)
    for a in (0.4, 2.2, 4.4):
        around(p, "Accent", a, [(9.6, -19), (11.2, -23), (12.0, -27)], [(1.6, 0.9), (1.8, 1.1), (0.6, 0.5)], KEEL)


def fore_ice(p, grade):
    """Long ice crystals that all lean the same way, down past the wrist."""
    dice = p.random
    p.turned("Glow", at(0, 0, -1), at(0, 0, -FORE + 1.5), [(0, 3.4), (0.6, 5.4), (1, 5.0)], 20)
    for i in range(11):
        a = i * math.tau / 11 + dice.uniform(-0.12, 0.12)
        top, low, lean = dice.uniform(-1, 5) - (i % 3) * 5, dice.uniform(-25, -19) - (i % 2) * 5, 3.2 + (i % 2) * 1.4
        o = at(math.sin(a), math.cos(a), 0)
        r = 1.9 + (i % 3) * 0.35
        A, B = o * 3.6 + UP * top, o * (4.6 + lean) + UP * low
        p.turned(("Primary", "Secondary", "Primary", "Accent")[i % 4], A, B, [(0, 0.4), (0.16, r * 0.9), (0.7, r * 1.25), (0.98, 0.3), (1, 0.05)], 6)
    p.turned("Hardware", at(0, 0, -20.0), at(0, 0, -23.0), [(0, 5.6), (0.3, 6.6), (0.7, 6.6), (1, 5.6)], 24)


def fore_split(p, grade):
    """Two huge halves that a glowing crack runs through, from the elbow to the wrist."""
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 2), [(0, 4.4), (0.2, 5.2), (1, 8.4)], 20)
    zig = [1.6, -1.5, 1.4, -1.6, 1.2, -1.0]
    for s, c in ((1, "Primary"), (-1, "Secondary")):
        rings = []
        for i, x in enumerate(zig):
            z = 2.0 - i * 5.5
            r = 5.8 + i * 0.85 if i else 4.4
            edge = [at(x + s * 0.95, r, z), at(s * r * 0.72 + s, r * 0.92, z), at(s * (r + 1.0), r * 0.35, z), at(s * (r + 1.0), -r * 0.35, z), at(s * r * 0.72 + s, -r * 0.92, z), at(-x + s * 0.95, -r, z)]
            rings.append([tuple(q) for q in (edge if s > 0 else reversed(edge))])
        p.loft(c, FLAT, rings)
    for s in (1, -1):
        for z in (-6.0, -18.0):
            y = s * (6.6 - z * 0.13)
            shell(p, "Accent", [at(-4.6, y, z + 1.4), at(0, y + s * 0.7, z), at(4.6, y, z - 1.4)], [(1.0, 0.8), (1.3, 1.1), (1.0, 0.8)], FRONT * s, side=UP, section=SQUARE)


def fore_flames(p, grade):
    """Rows of vents shaped like flames, blown back from the wrist to the elbow."""
    p.turned("Glow", at(0, 0, -2), at(0, 0, -FORE + 2.6), [(0, 3.8), (0.6, 5.2), (1, 5.4)], 20)
    for row, (z, n, long) in enumerate(((-24.0, 6, 13.0), (-16.5, 6, 12.5), (-9.5, 5, 12.0))):
        for i in range(n):
            a = (i + (row % 2) * 0.5) * math.tau / n
            o = at(math.sin(a), math.cos(a), 0)
            u = o.cross(UP)
            r = 6.2 - row * 0.9
            shell(p, ("Primary", "Secondary", "Primary")[(i + row) % 3] if row != 1 or i % 3 else "Accent", [o * (r - 1.2) + UP * (z - 1.5), o * (r + 1.0) + UP * (z + 3), o * (r + 2.4) + u * 0.8 + UP * (z + 8), o * (r + 5.0) + u * 2.6 + UP * (z + long)], [(2.4, 1.0), (3.1, 1.6), (2.2, 1.3), (0.15, 0.2)], o, side=u, section=KEEL)
    p.turned("Hardware", at(0, 0, -23.8), at(0, 0, -25.8), [(0, 6.0), (0.3, 7.0), (0.7, 7.0), (1, 6.0)], 24)


def fore_spiral(p, grade):
    """Three bands of armor that wind around a bright core like a whirlwind and get wider on the way down."""
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 1.6), [(0, 3.8), (0.7, 5.4), (1, 6.0)], 24)
    for i, c in enumerate(("Primary", "Secondary", "Accent")):
        line, wide, size = [], [], []
        for k in range(25):
            t = k / 24
            a, r = i * math.tau / 3 + t * 4.4, 4.8 + 4.2 * t
            line.append(at(math.sin(a) * r, math.cos(a) * r, 2.0 - t * 27.5))
            wide.append((UP + at(math.cos(a), -math.sin(a), 0) * 0.55).normalized())
            size.append((1.4 + 5.0 * math.sin(math.pi * min(t * 0.75 + 0.12, 1))) * (0.5 if c == "Accent" else 1))
        p.bent(c, line, size, 1.6, wide, 0.4)


def fore_meteor(p, grade):
    """Torn chunks of rock that hang around a white-hot core. The biggest ones are at the wrist."""
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 1), [(0, 3.0), (0.4, 3.8), (0.8, 5.0), (1, 4.6)], 20)
    for i, (a, z, r, k) in enumerate( ((0.2, -2, 4.4, 4.0), (2.3, -3, 4.4, 4.2), (4.3, -1.5, 4.4, 4.0), (1.2, -9.5, 5.6, 5.0), (3.3, -10.5, 5.4, 5.2), (5.3, -9.5, 5.6, 5.0), (0.1, -18.6, 6.8, 6.0), (1.75, -20, 7.0, 5.8), (3.4, -19, 6.8, 6.2), (4.95, -20.4, 6.8, 5.8))):
        p.boulder(("Primary", "Secondary", "Primary", "Accent", "Primary")[i % 5], at(math.sin(a) * r, math.cos(a) * r, z), (k, k * 0.8, k * 1.05))


def fore_ribs(p, grade):
    """A spine with pairs of ribs that close around the light."""
    p.turned("Glow", at(0, 0.6, -1), at(0, 0.6, -FORE + 2), [(0, 2.8), (0.5, 4.2), (1, 4.6)], 20)
    for i in range(6):
        z, r = 0.6 - i * 4.5, 5.0 + i * 0.75
        shell(p, "Secondary", [at(0, -r - 0.6, z + 2.2), at(0, -r - 1.4, z), at(0, -r - 0.8, z - 2.0)], [(1.8, 1.4), (2.2, 1.9), (1.7, 1.2)], -FRONT, side=SIDE, section=KEEL)
        shell(p, "Accent", [at(0, -r - 1.8, z), at(0, -r - 4.2, z + 1.6), at(0, -r - 5.4, z + 4.0)], [(0.9, 0.9), (0.7, 0.8), (0.1, 0.2)], -FRONT, side=SIDE, section=KEEL)
        for s in (1, -1):
            p.horn("Primary", [at(s * 0.8, -r - 0.4, z), at(s * (r + 0.6), -r * 0.45, z - 0.8), at(s * (r + 1.2), r * 0.5, z - 2.4), at(s * 1.2, r + 1.4, z - 4.2)], [1.5, 1.45, 1.2, 0.35], 12)
    p.turned("Hardware", at(0, 0, -23.6), at(0, 0, -26), [(0, 6.2), (0.3, 7.0), (0.7, 7.0), (1, 6.0)], 24)


def fore_scythe(p, grade):
    """Bone-thin, with one huge scythe that grows from the wrist and curves back over the elbow."""
    for angle, c in ((0, "Primary"), (half, "Primary"), (math.pi, "Secondary"), (-half, "Secondary")):
        for start, end in ((0, 0.3), (0.36, 0.66), (0.72, 1)):
            around(p, c, angle, [(3.4, 0.0), (4.4, -9), (4.0, -17), (5.2, -25.4)], [(1.8, 1.0), (2.8, 1.8), (2.4, 1.6), (3.6, 1.8)], KEEL, start, end)
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 1), [(0, 2.9), (0.5, 3.6), (1, 4.0)], 20)
    p.turned("Hardware", at(3.5, 0, -20.5), at(10.2, 0, -20.5), [(0, 3.4), (0.8, 3.4), (1, 2.6)], 24)
    line = [at(8.0, 7.0, -24.5), at(8.6, -5.0, -23.0), at(8.6, -14.0, -14.0), at(7.8, -18.0, -1.0), at(6.4, -15.0, 13.0)]
    shell(p, "Accent", line, [(0.7, 1.5), (0.95, 3.7), (0.9, 3.9), (0.7, 2.6), (0.12, 0.2)], at(0, -1, -0.6), side=SIDE, section=KEEL)


def fore_wings(p, grade):
    """Long feathers of armor that fold back from the wrist, on the outside only."""
    p.turned("Glow", at(0, 0, -1), at(0, 0, -FORE + 1), [(0, 3.2), (0.6, 4.6), (1, 4.6)], 24)
    for start, end in ((0, 0.31), (0.36, 0.65), (0.7, 1)):
        for angle, c in ((0, "Primary"), (-half, "Secondary"), (math.pi, "Primary")):
            around(p, c, angle, [(4.2, 0.6), (5.6, -10), (5.6, -25)], [(3.0, 1.3), (4.2, 2.0), (4.4, 1.7)], SECTION, start, end)
    for i in range(6):
        k = i / 5
        a, b = at(6.0 + k * 1.6, 3.6 - k * 1.4, -22.5 + k * 9), at(8.8 + k * 2.4, -7.0 - 7.0 * (1 - k), -4 + k * 20 - 4 * (1 - k))
        shell(p, "Accent" if i == 5 else "Primary" if i % 2 == 0 else "Secondary", [a, a.lerp(b, 0.45) + SIDE * 1.4, b], [(2.4, 0.8), (2.6, 0.9), (0.4, 0.3)], SIDE, side=(FRONT * 0.8 + UP * 0.45).normalized(), section=KEEL)
    p.turned("Hardware", at(2, 1.5, -19.5), at(6.4, 1.5, -19.5), [(0, 3.4), (1, 2.6)], 20)


def fore_sun(p, grade):
    """Two wide discs with rays, around a bright rod."""
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 1), [(0, 3.6), (1, 4.6)], 24)
    for z, r, n in ((-6.0, 8.0, 10), (-19.0, 10.4, 12)):
        p.turned("Primary", at(0, 0, z + 1.5), at(0, 0, z - 1.5), [(0, r - 1.4), (0.3, r), (0.7, r), (1, r - 1.4)], 40)
        p.turned("Hardware", at(0, 0, z + 2.3), at(0, 0, z - 2.3), [(0, r * 0.62), (0.1, r * 0.68), (0.9, r * 0.68), (1, r * 0.62)], 32)
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            o = at(math.sin(a), math.cos(a), 0)
            shell(p, "Accent", [o * (r - 1.0) + UP * z, o * (r + 1.0) + UP * (z + 1.6), o * (r + 1.6) + UP * (z + (5.0 if i % 2 else 3.4))], [(1.1, 0.7), (0.9, 0.7), (0.1, 0.2)], o, side=o.cross(UP), section=KEEL)
    for i in range(4):
        around(p, "Secondary", (i + 0.5) * half, [(4.8, -8.6), (5.6, -12), (5.4, -16.4)], [(2.4, 1.1), (2.8, 1.5), (2.6, 1.1)], SECTION)


def fore_hourglass(p, grade):
    """Two cones that meet in a thin, bright waist, held by three thin rods."""
    p.turned("Glow", at(0, 0, -8.5), at(0, 0, -17.0), [(0, 3.9), (0.5, 3.5), (1, 3.9)], 24)
    for i in range(6):
        a = i * math.tau / 6
        c = "Primary" if i % 2 else "Secondary"
        around(p, c, a, [(7.2, 3.4), (6.4, -2), (3.2, -10.4)], [(3.9, 1.1), (3.4, 1.7), (1.4, 0.9)], KEEL)
        around(p, c, a, [(3.2, -14.4), (6.8, -21), (8.4, -26.4)], [(1.4, 0.9), (3.6, 1.8), (4.4, 1.2)], KEEL)
    for i in range(3):
        a = (i + 0.5) * math.tau / 3
        o = at(math.sin(a), math.cos(a), 0)
        p.turned("Accent", o * 9.6 + UP * 2, o * 9.6 - UP * 25, [(0, 0.5), (0.05, 1.3), (0.12, 0.8), (0.88, 0.8), (0.95, 1.3), (1, 0.5)], 12)
        for z in (0.0, -23.0):
            p.turned("Hardware", o * 5.0 + UP * z, o * 9.8 + UP * z, [(0, 0.9), (1, 0.9)], 10)


def fore_jaws(p, grade):
    """Two long jaws with teeth, and the fist comes out of the mouth."""
    p.turned("Glow", at(0, 0, -2), at(0, 0, -FORE + 1), [(0, 3.6), (0.6, 5.0), (1, 4.6)], 20)
    for s, c in ((1, "Primary"), (-1, "Secondary")):
        line = [at(0, s * 3.4, 3.0), at(0, s * 7.2, -7), at(0, s * 9.2, -19), at(0, s * 10.6, -34)]
        for start, end in ((0, 0.3), (0.335, 0.64), (0.675, 1)):
            shell(p, c, line, [(3.4, 1.6), (7.0, 2.4), (8.2, 2.4), (4.6, 0.9)], FRONT * s, start, end, side=SIDE, section=KEEL)
        for x in (1, -1):
            for i in range(5):
                z = -14 - i * 4.4
                b = at(x * (7.4 - i * 0.65), s * (8.2 + i * 0.3), z)
                p.horn("Accent", [b, b - FRONT * s * 1.8 + SIDE * x * 0.4, b - FRONT * s * (4.0 - (i % 2))], [1.05, 0.8, 0.1], 10)
    for x in (1, -1):
        p.turned("Hardware", at(x * 4.0, 0, -6), at(x * 8.4, 0, -6), [(0, 3.6), (0.7, 3.6), (1, 2.6)], 24)


def fore_ring(p, grade):
    """A thin arm inside one huge tilted ring that floats around it."""
    p.turned("Glow", at(0, 0, 0), at(0, 0, -FORE + 1), [(0, 3.0), (0.5, 4.8), (1, 3.4)], 28)
    for i in range(3):
        a = i * math.tau / 3
        for start, end in ((0, 0.4), (0.6, 1)):
            around(p, "Secondary", a, [(3.8, 1.0), (5.8, -12.5), (4.4, -26)], [(2.6, 1.1), (3.4, 1.6), (3.2, 1.3)], KEEL, start, end)
    middle, n = at(0, 0, -12.8), 40
    u, w = (SIDE - UP * 0.5).normalized(), (FRONT + UP * -0.5).normalized()
    normal = u.cross(w).normalized()
    for c, r0, long, gap in (("Primary", 11.2, 0.42, 0.0), ("Accent", 8.7, 0.27, 0.4)):
        for j in range(3):
            line, wide, size = [], [], []
            for k in range(15):
                t = (k / 14 - 0.5) * 2
                a = gap + j * math.tau / 3 + t * math.pi * long / 1.35
                line.append(middle + (u * math.cos(a) + w * math.sin(a)) * r0)
                wide.append(normal)
                size.append((4.6 if c == "Primary" else 1.7) * (1 - abs(t) ** 4 * 0.45))
            p.bent(c, line, size, 1.5 if c == "Primary" else 1.0, wide, 0.4)
