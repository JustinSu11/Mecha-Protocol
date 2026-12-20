"""Wolfpack: the Military seeker. Nineteen small muzzles between the jaws of a wolf, with ears on the roof and drums of rounds behind."""

import math

from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, right, top

GRADE = "Military"


def build():
    p = Part("MilitarySeeker", (8, 20, 8), seed=1005)
    base(p, "Swarm", PLATE, [(-3.95, -2.3), (-2.3, -3.95), (2.3, -3.95), (3.95, -2.3), (3.95, 2.3), (2.3, 3.95), (-2.3, 3.95), (-3.95, 2.3)])
    # The jaws above and below, with fangs that reach past the muzzles but stay beside them.
    for s in (1, -1):
        z = 3.15 * s
        place = top(z) if s > 0 else bottom(z)
        snout = [(-2.6, 3.0), (2.6, 3.0), (2.5, 7.2), (1.5, 9.0), (-1.5, 9.0), (-2.5, 7.2)]
        p.slab("Primary", place, snout, 0.8, 0.22)
        p.slab("Accent", place, [(x * 0.55, 3.9 + (y - 3.0) * 0.7) for x, y in snout], 0.84, 0.1)
        for side, sign in SIDES:
            cheek = [(3.2, s * 1.5), (8.4, s * 2.2), (8.0, s * 3.5), (3.2, s * 3.7)]
            cheek = [(y * sign, b) for y, b in cheek]
            area = sum(cheek[i - 1][0] * q[1] - q[0] * cheek[i - 1][1] for i, q in enumerate(cheek))
            p.slab("Primary", side(2.9 * sign), cheek if area > 0 else cheek[::-1], 0.8, 0.18)
            for y in (5.2, 6.6, 8.0):
                big = 1.0 if y < 7 else 1.35
                p.horn("Accent", [(sign * 3.35, y, s * 2.5), (sign * 3.45, y + 0.15, s * (2.5 - 0.8 * big)), (sign * 3.4, y + 0.45, s * (2.5 - 1.5 * big))], [0.36, 0.28, 0.03], 6)
    # The ears, and a ridge of fur between them that runs to the back.
    for s in (1, -1):
        p.horn("Primary", [(s * 1.6, 3.4, 3.2), (s * 1.9, 2.0, 3.7), (s * 2.1, 0.2, 3.85)], [0.75, 0.6, 0.06], 6, 0.4, (1, 0, 0))
    for k in range(5):
        y = 2.0 - k * 2.1
        p.slab("Primary", right(-0.45), [(y + 0.9, 2.7), (y - 2.0, 3.9), (y - 1.5, 2.7)], 0.9, 0.12, both=True)
    p.slab("Primary", top(2.8), box(-1.8, -8.6, 1.8, 2.8, 0.5), 0.45, 0.15)
    # Two drums of rounds at the breech.
    for side, sign in SIDES:
        for z in (-1.75, 1.75):
            a, b = (sign * 1.4, -6.6, z), (sign * 3.3, -6.6, z)
            p.turned("Primary", a, b, [(0, 1.6), (0.15, 1.7), (0.8, 1.7), (0.9, 1.5), (1, 1.5)], 24)
            p.turned("Accent", (sign * 3.2, -6.6, z), (sign * 3.65, -6.6, z), [(0, 1.0), (0.5, 1.0), (0.6, 0.6), (1, 0.5)], 18)
            for i in range(8):
                a = math.tau * i / 8
                p.bolt(side(3.3 * sign), -6.6 * sign + math.cos(a) * 1.25, z + math.sin(a) * 1.25, 0, 0.14)
    p.slab("Primary", bottom(-2.8), box(-1.7, -8.2, 1.7, 2.6, 0.5), 0.6, 0.18)
    # Two lamps behind bars are its eyes.
    for s in (1, -1):
        p.caged_glow((s * 3.55, 4.0, 3.1), (s * 3.55, 5.5, 2.75), 0.36, 8, "Accent")
    return p
