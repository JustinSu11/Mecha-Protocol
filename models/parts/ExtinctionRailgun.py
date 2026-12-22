"""Last Light: the Extinction railgun. A giant ammonite, black with gold in its seams, is the capacitor, and the last light is
still in its middle. Two straight shells of its older cousins are the rails."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import flip, right

GRADE = "Extinction"
MUZZLE = (0, 22.0, 0)
GLOW = "#ffb21a"
#         fossil black, dull gold, bleached shell, black, gray stone
COLORS = ("#33302d", "#a8812e", "#b3a68a", "#161617", "#77716a")

C = Vector((0, -19.03, 0.55))
TURNS = 3.0


def spiral(t):
    """The middle of the shell's tube at t from 0 (the eye) to 1 (the mouth), and its radius."""
    grow = 0.62 ** (TURNS * (1 - t))
    a = math.tau * TURNS * (t - 1) - 0.5 * math.pi
    r = 4.17 * grow
    return C + Vector((0, math.cos(a) * r, math.sin(a) * r)), 1.3 * grow, Vector((0, math.cos(a), math.sin(a)))


def ring(t, fat=1.0, wide=2.05, sides=14):
    q, r, d = spiral(t)
    r *= fat
    return [tuple(q + d * math.cos(math.tau * i / sides) * r + Vector((math.sin(math.tau * i / sides) * r * wide, 0, 0))) for i in range(sides)]


def straight_shell(p, s):
    """A shell like a long horn, with a gold seam between its chambers."""
    y, z = 3.0, 2.95 * s
    n = 9
    for k in range(n):
        a, b = y + 2.32 * k, y + 2.32 * (k + 1)
        r0, r1 = 1.72 - 0.115 * k, 1.72 - 0.115 * (k + 1)
        p.turned("Primary", (0, a, z), (0, b, z), [(0, r0 * 0.9), (0.08, r0), (0.5, (r0 + r1) / 2 + 0.06), (0.88, r1), (0.94, r1 * 0.9), (1, r1 * 0.9)], 20)
        if k:
            p.turned("Secondary", (0, a - 0.2, z), (0, a + 0.2, z), [(0, r0 * 0.88), (0.3, r0 * 1.03), (0.7, r0 * 1.03), (1, r0 * 0.88)], 20)
    p.turned("Accent", (0, y + 2.32 * n - 0.3, z), (0, 24, z), [(0, 0.6), (0.25, 0.72), (0.8, 0.3), (1, 0.08)], 16)



def root(p, s):
    """The thick old end of the shell. It covers the first third of the rail and leaves the gap between the rails open."""
    def half(y, k):
        points = []
        for i in range(13):
            a = math.pi * (i / 12)
            points.append((math.cos(a) * 2.55 * k, y, s * (2.75 + math.sin(a) * 2.2 * k)))
        return points + [(-1.9 * k, y, s * 1.7), (1.9 * k, y, s * 1.7)]

    p.loft("Primary", FLAT, [half(y, k) for y, k in ((2.8, 0.9), (3.4, 1.0), (7.6, 0.93), (10.0, 0.8), (10.5, 0.7))])
    for y, k in ((4.4, 1.0), (6.2, 0.97), (8.0, 0.93), (9.8, 0.83)):
        p.loft("Secondary", FLAT, [half(y - 0.3, k * 0.97), half(y - 0.12, k * 1.02), half(y + 0.12, k * 1.02), half(y + 0.3, k * 0.97)])


def build():
    p = Part("ExtinctionRailgun", (10, 48, 10), seed=263)
    with p.group("Black core with the light strip"):
        core(p, -16.0, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-12.6, 2.0, 2.4), (-11.4, 2.25, 3.6), (4.2, 2.25, 4.2), (5.6, 2.0, 3.6)], "Accent")
        slots(p, 4.1, (1.0, 2.3), 1.0)
    with p.group("Shared weapon mount"):
        side_mount(p, "Accent", side=5.0, inner=2.35)
    with p.group("Two straight shells"):
        for s in (1, -1):
            straight_shell(p, s)
            root(p, s)
            conductor(p, s, 1.3, 0.72, y1=18.0)
            p.slab("Hardware", right(-0.42), flip(box(5.0, 1.4, 18.0, 2.6), s), 0.84, 0.05, both=True)
    with p.group("Ammonite shell"):
        n = 110
        p.loft("Primary", FLAT, [ring(i / n) for i in range(n + 1)])
        p.loft("Hardware", FLAT, [ring(1 - 0.002, 0.8), ring(1.004, 0.72)])
    with p.group("Gold ribs"):
        t = 0.99
        while t > 0.3:
            step = 0.0028 / (0.25 + t * 0.75)
            p.loft("Secondary", FLAT, [ring(t - step, 1.0), ring(t - step * 0.5, 1.075), ring(t + step * 0.5, 1.075), ring(t + step, 1.0)])
            t -= 0.0175
    with p.group("Last light in the eye"):
        for s in (1, -1):
            p.turned("Glow", C + Vector((s * 0.2, 0, 0)), C + Vector((s * 1.6, 0, 0)), [(0, 0.95), (0.7, 0.95), (1, 0.5)], 20)
            for k in range(3):
                a = math.tau * k / 3 + 0.4
                d = Vector((0, math.cos(a), math.sin(a)))
                p.horn("Secondary", [C + d * 0.15 + Vector((s * 1.7, 0, 0)), C + d * 0.8 + Vector((s * 1.55, 0, 0)), C + d * 1.55 + Vector((s * 1.05, 0, 0))], [0.12, 0.2, 0.2], 8)
    with p.group("Stone it broke out of"):
        for y, z, r in ((-14.2, -3.0, 1.7), (-12.4, -2.4, 1.4), (-15.4, -4.0, 1.1)):
            p.boulder("Detail", (0.3, y, z), (r * 1.7, r, r * 0.75))
        for y, z, r in ((-14.0, 2.7, 1.4), (-12.4, 3.1, 1.1)):
            p.boulder("Detail", (-0.2, y, z), (r * 1.7, r, r * 0.75))
    return p
