"""Crowd Shield: the Riot plate. The door of a prison cell, ripped out with its frame: a tall barred window with a shutter stuck half
open, a sliding bolt with a padlock, and a food hatch. Someone counted the days beside it. Three layers thick."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part, box, inset
from kit.panel import bracket

GRADE = "Riot"
GLOW = "#ff9a3d"
#         institutional green, rusted frame, bare bolt steel, soot, old brass
COLORS = ("#5f766a", "#40302a", "#a3a7a2", "#1b1d1f", "#94683f")


HINGE = [(0, 0.42), (0.08, 0.6), (0.3, 0.6), (0.32, 0.5), (0.36, 0.5), (0.38, 0.6), (0.62, 0.6), (0.64, 0.5), (0.68, 0.5), (0.7, 0.6), (0.92, 0.6), (1, 0.42)]


def at(x, y, z):
    return FRONT @ Vector((x, y, z))


def bar(p, channel, a, b, r, sides=14):
    """A round bar with a collar at both ends."""
    d = (Vector(b) - Vector(a)).length
    e = min(0.42 / d, 0.2)
    p.turned(channel, at(*a), at(*b), [(0, r * 1.45), (e * 0.7, r * 1.45), (e, r), (1 - e, r), (1 - e * 0.7, r * 1.45), (1, r * 1.45)], sides)


def hinge(p, y, long):
    """A barrel hinge on the frame, and its strap across the door."""
    p.turned("Secondary", at(-7.35, y - 0.95, 1.28), at(-7.35, y + 0.95, 1.28), HINGE, 18)
    p.slab("Secondary", on(FRONT, 0.35), [(-7.3, y - 0.62), (long - 0.9, y - 0.46), (long, y), (long - 0.9, y + 0.46), (-7.3, y + 0.62)], 0.5, 0.13)
    count = int((long + 6.6) / 1.5) + 1
    for i in range(count):
        p.bolt(on(FRONT, 0.84), -6.3 + i * 1.5, y, 0, 0.19)


def build():
    p = Part("RiotPlate", (20, 4, 20), seed=709)
    bracket(p)
    # The straps, the hinges and the soot of this door go into the two channels that the other plates share.
    p.shared = set()

    with p.group("Outer frame, chipped"):
        rim = box(-9.8, -9.8, 9.8, 9.8, 2.0)
        for piece in ([(-9.8, -7.8), (-7.8, -9.8), (7.8, -9.8), (9.8, -7.8), (7.0, -7.0), (-7.0, -7.0)], [(-9.8, 7.8), (-7.0, 7.0), (7.0, 7.0), (9.8, 7.8), (7.8, 9.8), (-7.8, 9.8)], [(-9.8, -7.6), (-7.2, -6.9), (-7.2, 6.9), (-9.8, 7.6)], [(7.2, -6.9), (9.8, -7.6), (9.8, 7.6), (7.2, 6.9)]):
            p.slab("Primary", on(FRONT, -0.6), p.chipped(piece, 3, 1.0), 1.75, 0.32, both=True)
        p.band("Accent", FRONT, inset(rim, 0.55), 0, 0.42, 1.12, 0.17)
        p.rivets(on(FRONT, 1.28), inset(rim, 0.76), 0, 1.7)
        # The inside of the frame steps down to the door.
        p.band("Hardware", FRONT, box(-7.4, -7.4, 7.4, 7.4, 0.3), 0, 0.5, 0.2, 0.75)

    with p.group("Door leaf with a pressed panel and a patch"):
        p.slab("Primary", on(FRONT, -0.6), box(-7.2, -7.2, 7.2, 7.2, 0.2), 1.0, 0.15, both=True)
        p.slab("Primary", on(FRONT, 0.3), p.chipped(box(-6.7, -6.8, -1.2, -3.0, 0.4), 2), 0.35, 0.14)
        p.patch("Secondary", on(FRONT, 0.38), 6.2, -3.9, 1.2, 1.7, 0.1, welded=True)

    with p.group("Tally marks, eleven days"):
        for g, strokes in enumerate((4, 4, 1)):
            for i in range(strokes):
                x = -6.1 + i * 0.4 + g * 1.9 if g < 2 else -2.15
                p.horn("Hardware", [at(x, -6.0, 0.64), at(x + 0.07, -5.4, 0.68), at(x - 0.04, -4.75, 0.64)], [0.05, 0.1, 0.05], 5)
            if g < 2:
                x = -6.3 + g * 1.9
                p.horn("Hardware", [at(x, -5.75, 0.68), at(x + 0.85, -5.35, 0.74), at(x + 1.65, -4.95, 0.68)], [0.05, 0.1, 0.05], 5)

    with p.group("Barred window"):
        frame = box(-5.7, 0.7, 5.7, 6.75, 0.6)
        p.slab("Hardware", on(FRONT, 0.3), box(-5.3, 1.1, 5.3, 6.4, 0.2), 0.16, 0.05)
        p.band("Secondary", FRONT, frame, 0, 0.7, 0.3, 1.1)
        p.rivets(on(FRONT, 1.4), inset(frame, 0.35), 0, 1.4)
        for i in range(6):
            x = -4.15 + i * 1.66
            if i == 4:
                # One bar was bent aside and never got straight again.
                p.horn("Accent", [at(x, 1.1, 1.0), at(x + 0.05, 2.2, 1.1), at(x + 0.72, 3.4, 1.35), at(x + 0.62, 4.4, 1.35), at(x + 0.05, 5.4, 1.1), at(x, 6.4, 1.0)], [0.34], 14)
                continue
            bar(p, "Accent", (x, 1.2, 1.0), (x, 6.25, 1.0), 0.34)
        p.slab("Accent", on(FRONT, 0.82), box(-5.1, 3.45, 1.7, 4.0, 0.1), 0.36, 0.08)
        for i in range(4):
            p.rivet(FRONT, -4.15 + i * 1.66, 3.72, 1.3, 0.16)

    with p.group("Shutter, stuck half open"):
        for y in (0.45, 7.0):
            p.slab("Hardware", on(FRONT, 0.35), box(-6.9, y - 0.2, 6.9, y + 0.2, 0.08), 0.95, 0.1)
        edge = [(-6.75, 0.75), (-3.7, 0.75), (-3.35, 1.9), (-3.75, 3.0), (-3.3, 4.4), (-3.7, 5.4), (-3.4, 6.7), (-6.75, 6.7)]
        p.slab("Primary", on(FRONT, 1.25), edge, 0.5, 0.14, both=True)
        for y in (1.7, 2.9, 4.1, 5.3):
            p.slab("Primary", on(FRONT, 1.7), box(-6.35, y - 0.26, -4.2, y + 0.26, 0.14), 0.22, 0.08)

    with p.group("Sliding bolt in three guides, with its handle"):
        y = -1.35
        p.slab("Secondary", on(FRONT, 0.35), p.chipped(box(-3.4, y - 1.15, 6.9, y + 1.15, 0.5), 2), 0.42, 0.13)
        p.turned("Accent", at(-3.2, y, 1.3), at(9.0, y, 1.3), [(0, 0.4), (0.02, 0.52), (0.9, 0.52), (0.93, 0.44), (0.99, 0.44), (1, 0.34)], 20)
        for x in (-2.0, 2.1, 5.9):
            p.slab("Secondary", on(FRONT, 0.6), box(x - 0.45, y - 1.05, x + 0.45, y + 1.05, 0.2), 1.28, 0.2)
            for v in (-0.78, 0.78):
                p.rivet(FRONT, x, y + v, 1.82, 0.13)
        # The keeper on the frame, and the handle that hangs down.
        p.slab("Secondary", on(FRONT, 1.0), box(7.55, y - 1.25, 9.35, y + 1.25, 0.35), 0.86, 0.2)
        for v in (-0.85, 0.85):
            p.rivet(FRONT, 8.45, y + v, 1.82, 0.15)
        p.turned("Accent", at(0.0, y + 0.1, 1.4), at(0.0, y - 2.0, 1.55), [(0, 0.3), (0.55, 0.24), (0.6, 0.36), (0.72, 0.42), (0.9, 0.42), (1, 0.28)], 16)

    with p.group("Padlock"):
        x = 4.0
        p.loop("Accent", [at(x + math.cos(t) * 0.72, -2.55 + math.sin(t) * 1.0, 1.15) for t in [math.tau * k / 20 for k in range(20)]], 0.2, 10)
        p.slab("Accent", on(FRONT, 0.78), [(x - 1.1, -5.1), (x + 1.1, -5.1), (x + 1.4, -4.65), (x + 1.25, -3.05), (x + 0.85, -2.7), (x - 0.85, -2.7), (x - 1.25, -3.05), (x - 1.4, -4.65)], 0.85, 0.2, both=True)
        p.band("Hardware", FRONT, [(x - 0.95, -4.85), (x + 0.95, -4.85), (x + 1.08, -4.5), (x + 1.0, -3.2), (x + 0.75, -2.98), (x - 0.75, -2.98), (x - 1.0, -3.2), (x - 1.08, -4.5)], 0, 0.12, 1.6, 0.08)
        p.turned("Hardware", at(x, -3.75, 1.55), at(x, -3.75, 1.73), [(0, 0.36), (0.8, 0.36), (1, 0.3)], 16)
        p.slab("Hardware", on(FRONT, 1.6), [(x - 0.22, -4.65), (x + 0.22, -4.65), (x + 0.12, -3.75), (x - 0.12, -3.75)], 0.12, 0.03)

    with p.group("Food hatch with a spy hole"):
        frame = box(-0.7, -6.8, 5.6, -5.35, 0.2)
        p.band("Secondary", FRONT, frame, 0, 0.3, 0.38, 0.5)
        p.slab("Primary", on(FRONT, 0.4), box(-0.3, -6.45, 5.2, -5.7, 0.12), 0.32, 0.1)
        for x in (0.7, 4.2):
            p.turned("Accent", at(x - 0.45, -5.45, 0.95), at(x + 0.45, -5.45, 0.95), [(0, 0.16), (0.1, 0.23), (0.9, 0.23), (1, 0.16)], 12)
        p.turned("Accent", at(2.45, -6.08, 0.6), at(2.45, -6.08, 0.95), [(0, 0.34), (0.6, 0.34), (0.8, 0.28), (0.8, 0.16), (0.3, 0.14), (0.3, 0.02)], 18)

    with p.group("Three hinges on the left"):
        hinge(p, -1.35, -3.6)
        # The window and the panel leave no room for a second strap, so its hinge carries the shutter rail.
        for y in (6.1, -6.1):
            p.turned("Secondary", at(-7.35, y - 0.95, 1.28), at(-7.35, y + 0.95, 1.28), HINGE, 18)

    with p.group("Two caged lamps"):
        for s in (1, -1):
            a, b = Vector((s * 4.2 - 1.25, 8.4, 1.4)), Vector((s * 4.2 + 1.25, 8.4, 1.4))
            p.caged_glow(at(*a), at(*b), 0.5, 10, "Accent")
            for v in (a, b):
                p.slab("Secondary", on(FRONT, 1.0, 0, v.x, v.y), box(-0.2, -0.68, 0.2, 0.68, 0.12), 0.98, 0.1)
        p.hose([at(-2.8, 8.4, 1.4), at(-1.4, 8.05, 1.45), at(1.4, 8.75, 1.45), at(2.8, 8.4, 1.4)], 0.15)
    return p
