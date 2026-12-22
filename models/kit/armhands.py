"""The fists of the punching arms. The knuckles are the lowest point of the hanging arm, and its front when it is stretched out."""

import math

from kit.armbase import FRONT, SIDE, UP, around, at, bar
from kit.kit import box, frame
from kit.shell import FLAT, GROOVE, KEEL, SECTION, SQUARE, shell


def finger(p, x, w, channel, tip="Hardware", bony=0.0, length=1.0):
    """One finger of a closed fist: the first bone runs forward and down from the knuckle, the second one folds back under it."""
    a, b, c, d = at(x, 1.0, -3.4), at(x, 3.6, -11.2 * length), at(x, -1.4, -13.6 * length), at(x, -4.4, -9.4)
    shell(p, channel, [a, a.lerp(b, 0.5) + FRONT * 0.8, b], [(w * 0.92, 2.2), (w, 2.8), (w * 0.96, 2.6)], FRONT, side=SIDE, section=SQUARE)
    shell(p, channel, [b + at(0, 0.4, -0.6), b.lerp(c, 0.5) - UP * (0.5 + bony), c], [(w * 0.96, 2.2 + bony * 0.5), (w, 2.7 + bony), (w * 0.92, 2.2)], -UP, side=SIDE, section=KEEL if bony else SQUARE)
    shell(p, tip, [c, d], [(w * 0.86, 1.8), (w * 0.7, 1.4)], -FRONT, side=SIDE, section=SQUARE)
    p.turned("Hardware", b - SIDE * w * 0.98, b + SIDE * w * 0.98, [(0, 2.1), (1, 2.1)], 20)
    p.turned("Hardware", a + at(-w * 0.98, 0.4, 0), a + at(w * 0.98, 0.4, 0), [(0, 2.4), (1, 2.4)], 20)


def thumb(p, channel, k=1.0):
    """It lies across the front of the fingers, on the side of the body."""
    a, b, c = at(-7.4 * k, 2.4, -3.6), at(-7.6 * k, 6.6, -8.0), at(-2.4, 7.6, -10.0)
    p.ball("Hardware", a, 2.5)
    shell(p, channel, [a, b], [(2.0, 1.9), (2.3, 2.2)], -SIDE + FRONT * 0.5, side=(UP * 0.7 + FRONT * 0.7).normalized(), section=SQUARE)
    p.ball("Hardware", b, 2.1)
    shell(p, channel, [b, c], [(2.2, 1.9), (1.7, 1.5)], FRONT, side=UP, section=SQUARE)


def hand_scrap(p, grade):
    """An engine block with four mismatched pistons as fingers."""
    shell(p, "Secondary", [at(0, -3.2, 0.6), at(0, -4.6, -4.6), at(0, -4.0, -9.4)], [(7.4, 1.8), (8.6, 2.6), (7.6, 1.8)], -FRONT, side=SIDE, section=SQUARE)
    for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
        finger(p, x, 2.0, ("Primary", "Primary", "Accent", "Secondary")[i])
    thumb(p, "Primary", 1.16)


def hand_ram(p, grade):
    """Three broad fingers behind one flat steel ram."""
    shell(p, "Primary", [at(0, -2.8, 0.8), at(0, -4.6, -4.8), at(0, -4.0, -10.4)], [(7.0, 1.8), (8.4, 2.7), (7.6, 1.9)], -FRONT, side=SIDE)
    for x in (-5.8, 0, 5.8):
        finger(p, x, 2.7, "Primary")
    shell(p, "Accent", [at(-9.6, 0.6, -13.6), at(0, 0.6, -14.8), at(9.6, 0.6, -13.6)], [(4.4, 1.6), (5.2, 2.6), (4.4, 1.6)], -UP, side=FRONT, section=SQUARE)
    thumb(p, "Secondary", 1.12)


def hand_beast(p, grade):
    """Four fingers that each end in a pointed knuckle."""
    shell(p, "Primary", [at(0, -2.6, 1.6), at(0, -4.8, -4.4), at(0, -3.6, -10.6)], [(5.6, 1.6), (8.4, 2.8), (6.4, 1.8)], -FRONT, side=SIDE, section=GROOVE)
    for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
        finger(p, x, 1.95, "Primary" if i % 2 else "Secondary", bony=1.8, length=1.06 if i in (1, 2) else 0.98)
    p.turned("Glow", at(-8.0, 2.2, -5.0), at(8.0, 2.2, -5.0), [(0, 1.9), (1, 1.9)], 18)
    thumb(p, "Accent", 1.14)


def hand_judge(p, grade):
    """Smooth plates over a bright palm."""
    p.turned("Glow", at(-8.0, 0.4, -7.4), at(8.0, 0.4, -7.4), [(0, 4.0), (0.1, 4.6), (0.9, 4.6), (1, 4.0)], 28)
    for s in (1, -1):
        p.turned("Hardware", at(s * 7.4, 0.4, -7.4), at(s * 9.2, 0.4, -7.4), [(0, 4.7), (0.5, 4.9), (0.8, 4.3), (1, 3.2)], 28)
    shell(p, "Primary", [at(0, -4.4, 1.8), at(0, -6.4, -4.4), at(0, -5.8, -10.6)], [(6.0, 1.5), (8.6, 2.4), (6.6, 1.5)], -FRONT, side=SIDE)
    shell(p, "Accent", [at(0, -7.4, -0.6), at(0, -8.6, -4.6), at(0, -7.8, -8.6)], [(1.6, 0.8), (3.0, 1.2), (1.4, 0.7)], -FRONT, side=SIDE, section=KEEL)
    for i, x in enumerate((-6.9, -2.3, 2.3, 6.9)):
        finger(p, x, 2.0, "Primary", tip="Accent", bony=0.5)
    thumb(p, "Primary", 1.18)


def fingers(p, count, paint, tip="Hardware", bony=0.0, length=1.0, reach=7.0):
    """`count` equal fingers side by side. `paint` lists their channels."""
    w = reach / count * 1.16
    for i in range(count):
        finger(p, -reach + reach / count * (2 * i + 1), w, paint[i % len(paint)], tip, bony, length)


def back(p, channel, wide=8.4, thick=2.6, section=SECTION, long=0.0):
    """The plate on the back of the hand."""
    shell(p, channel, [at(0, -3.0, 0.8 + long), at(0, -4.8, -4.8), at(0, -4.0, -10.2)], [(wide * 0.8, thick * 0.65), (wide, thick), (wide * 0.86, thick * 0.7)], -FRONT, side=SIDE, section=section)


def hand_mitt(p, grade):
    """Two fingers as wide as doors."""
    fingers(p, 2, ("Primary",), length=1.04, reach=7.6)
    back(p, "Secondary", 9.0, 3.0, SQUARE)
    thumb(p, "Accent", 1.2)


def hand_claw(p, grade):
    """Three long fingers that end in points."""
    for i, x in enumerate((-6.0, 0, 6.0)):
        finger(p, x, 2.2, "Secondary" if i == 1 else "Primary", bony=0.6, length=0.96)
        p.horn("Accent", [at(x, 3.0, -10.4), at(x, 5.0, -14.6), at(x, 3.4, -19.4)], [1.9, 1.5, 0.15], 12)
    back(p, "Primary", 7.6, 2.4, KEEL)
    thumb(p, "Primary", 1.1)


def hand_duster(p, grade):
    """Four fingers behind a bar with four blunt studs."""
    fingers(p, 4, ("Primary",))
    back(p, "Secondary", 8.2)
    shell(p, "Accent", [at(-8.8, 5.4, -11.8), at(0, 6.0, -12.4), at(8.8, 5.4, -11.8)], [(1.8, 1.2), (2.1, 1.5), (1.8, 1.2)], at(0, 0.6, -1), side=at(0, 1, 0.6).normalized(), section=SQUARE)
    for x in (-6.4, -2.1, 2.1, 6.4):
        p.turned("Accent", at(x, 5.6, -12.4), at(x, 7.4, -16.0), [(0, 1.9), (0.6, 1.9), (0.9, 1.3), (1, 0.8)], 8)
    thumb(p, "Primary", 1.14)


def hand_ball(p, grade):
    """A wrecking ball that shows only the ends of its fingers."""
    c, r = at(0, 0, -8.6), 10.4
    p.ball("Hardware", c, r * 0.94, 28)
    for i in range(6):
        a = (i + 0.5) * math.tau / 6
        o = at(math.cos(a), math.sin(a), 0)
        line = [c + (o * math.sin(t) + UP * math.cos(t)) * r * 0.96 for t in (0.42, 0.9, 1.4, 1.9, 2.3)]
        shell(p, "Primary" if i % 2 else "Secondary", line, [(1.8, 0.9), (4.1, 1.2), (4.9, 1.3), (4.3, 1.2), (2.4, 0.9)], o, side=o.cross(UP), section=SQUARE)
    for x in (-5.0, -1.7, 1.7, 5.0):
        shell(p, "Accent", [at(x, 8.0, -13.8), at(x, 5.6, -17.6), at(x, 0.6, -19.6)], [(1.4, 1.0), (1.5, 1.3), (1.3, 0.9)], at(0, 0.5, -1), side=SIDE, section=SQUARE)


def hand_sledge(p, grade):
    """A block like the head of a sledgehammer, with a striking face on both ends."""
    fingers(p, 4, ("Secondary",), length=0.9, reach=5.6)
    p.loft("Primary", frame((-8.6, -1.6, -7.0), FRONT, UP), [[(x, y, z) for x, y in box(-5.2 + e, -5.4 + e, 5.2 - e, 5.4 - e, 1.4)] for z, e in ((0, 0.6), (0.6, 0), (16.6, 0), (17.2, 0.6))])
    for s in (1, -1):
        p.turned("Accent", at(s * 8.2, -1.6, -7.0), at(s * 12.0, -1.6, -7.0), [(0, 5.0), (0.3, 6.6), (0.85, 6.6), (1, 5.8)], 8)
    shell(p, "Hardware", [at(0, -6.4, -2.6), at(0, -7.0, -7), at(0, -6.4, -11.4)], [(5.0, 0.8), (5.4, 1.0), (5.0, 0.8)], -FRONT, side=SIDE, section=SQUARE)


def hand_plate(p, grade):
    """One thick, square plate in front of the knuckles, on four posts."""
    fingers(p, 4, ("Secondary",), length=0.86, reach=6.4)
    back(p, "Primary", 7.8, 2.4, SQUARE)
    p.loft("Primary", FLAT, [[(x, y, z) for x, y in box(-9.8 + e, -8.2 + e, 9.8 - e, 8.6 - e, 2.4)] for z, e in ((-18.4, 1.0), (-17.4, 0), (-15.0, 0), (-14.4, 0.6))])
    for x in (-6.6, 6.6):
        for y in (-5.0, 5.4):
            p.turned("Hardware", at(x, y, -4.0), at(x, y, -14.8), [(0, 1.7), (0.5, 1.7), (0.55, 1.2), (1, 1.2)], 14)
            p.turned("Accent", at(x, y, -17.4), at(x, y, -20.0), [(0, 2.4), (0.6, 2.4), (1, 1.4)], 8)


def hand_talon(p, grade):
    """Four slim fingers with a blade on each knuckle."""
    fingers(p, 4, ("Primary", "Secondary"), bony=0.6, length=1.05, reach=6.0)
    back(p, "Primary", 6.8, 2.6, KEEL, 2.0)
    for x in (-4.5, -1.5, 1.5, 4.5):
        shell(p, "Accent", [at(x, 4.8, -8.0), at(x, 7.4, -13), at(x, 6.6, -21 + abs(x) * 0.5)], [(1.0, 1.6), (1.15, 2.1), (0.15, 0.3)], FRONT, side=SIDE, section=KEEL)
    thumb(p, "Secondary", 1.0)


def hand_crystal(p, grade):
    """A fist with a burst of crystals over its knuckles."""
    fingers(p, 3, ("Primary",), length=0.92)
    back(p, "Secondary", 8.0, 2.6, KEEL)
    dice = p.random
    for i, x in enumerate((-7.2, -4.0, -0.8, 2.6, 5.4, 7.6)):
        a = at(x, 1.5 + (i % 2) * 2.6, -10.4)
        d = at(x * 0.05, 0.25 * (1 if i % 2 else -0.6), -1).normalized()
        p.turned("Accent" if i % 3 == 1 else "Primary", a, a + d * (dice.uniform(7.5, 9) if i in (0, 5) else dice.uniform(10, 12.5)), [(0, 1.6), (0.5, 2.3), (0.98, 0.3), (1, 0.05)], 6)
    thumb(p, "Primary", 1.12)


def hand_lava(p, grade):
    """Blocks of broken stone with light in the cracks."""
    p.turned("Glow", at(-7.6, 1.0, -8.0), at(7.6, 1.0, -8.0), [(0, 3.6), (0.1, 4.2), (0.9, 4.2), (1, 3.6)], 20)
    for i, x in enumerate((-7.0, -2.4, 2.4, 7.0)):
        k = (1.0, 1.16, 1.08, 0.94)[i]
        p.boulder("Primary" if i % 2 else "Secondary", at(x, 2.4, -11.6), (3.3 * k, 4.9 * k, 4.6 * k))
        p.boulder("Secondary" if i % 2 else "Primary", at(x, 4.6, -5.4), (3.2 * k, 3.2 * k, 4.2 * k))
    for x in (-4.4, 4.4):
        p.boulder("Primary", at(x, -5.0, -5.6), (6.0, 3.6, 6.4))
    p.boulder("Accent", at(-9.0, 4.4, -7.6), (2.8, 3.8, 3.4))


def hand_bone(p, grade):
    """Bare finger bones, closed tightly around a light."""
    p.ball("Glow", at(0, 0.4, -7.6), 4.2)
    for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
        a, b, c, d = at(x * 0.8, 0.4, -2.6), at(x, 6.4, -8.6), at(x * 1.05, 3.4, -14.4 - (i in (1, 2)) * 1.0), at(x, -2.4, -12.0)
        for u, v, r in ((a, b, 1.9), (b, c, 1.7), (c, d, 1.4)):
            q = [u.lerp(v, t) for t in (0, 0.3, 0.7, 1)]
            p.horn("Primary", q, [r * 1.25, r * 0.8, r * 0.75, r * 1.15], 12)
        for q in (b, c):
            p.turned("Accent", q - SIDE * 1.9, q + SIDE * 1.9, [(0, 1.2), (0.3, 1.9), (0.7, 1.9), (1, 1.2)], 14)
    back(p, "Secondary", 6.4, 2.0, KEEL)
    thumb(p, "Primary", 0.96)


def hand_open(p, grade):
    """Curved plates in two rows that float around a dark, caged ball."""
    c = at(0, 0.4, -8.4)
    p.turned("Glow", c - SIDE * 8.0, c + SIDE * 8.0, [(0, 4.6), (0.15, 5.6), (0.85, 5.6), (1, 4.6)], 28)
    for s in (1, -1):
        p.turned("Hardware", c + SIDE * (s * 7.4), c + SIDE * (s * 9.4), [(0, 5.8), (0.5, 5.8), (1, 4.0)], 28)
    for i in range(4):
        x = -6.9 + i * 4.6
        for start, end, color in ((1.75, 0.55, "Primary"), (0.4, -0.75, "Accent" if i in (1, 2) else "Secondary"), (-0.9, -2.0, "Primary")):
            line = [at(x, 0.4, -8.4) + (FRONT * math.sin(t) - UP * math.cos(t)) * 7.6 for t in (start, (start + end) / 2, end)]
            o = FRONT * math.sin((start + end) / 2) - UP * math.cos((start + end) / 2)
            shell(p, color, line, [(1.7, 1.1), (2.1, 2.0), (1.7, 1.1)], o, side=SIDE, section=KEEL)
    thumb(p, "Secondary", 1.2)


def hand_seal(p, grade):
    """A closed fist with a round disc over the knuckles."""
    fingers(p, 4, ("Primary",), bony=0.3, length=0.94, reach=6.8)
    back(p, "Secondary", 8.0, 2.4)
    p.turned("Hardware", at(0, 0.6, -10), at(0, 0.6, -15), [(0, 4.4), (1, 4.4)], 24)
    p.turned("Accent", at(0, 0.6, -14.2), at(0, 0.6, -17.6), [(0, 8.6), (0.3, 9.8), (0.6, 9.4), (1, 6.6)], 40)
    p.turned("Glow", at(0, 0.6, -17.0), at(0, 0.6, -18.6), [(0, 4.8), (0.6, 4.6), (1, 3.4)], 32)
    thumb(p, "Primary", 1.12)
