"""Wall Hopper: the Siege mortar. A slim pipe with a scaling ladder, braced behind a wedge of armor."""

from mathutils import Matrix

from kit.kit import Part, box
from kit.mortar import base, deck, pipe, rod
from kit.weapon import bottom, front, right, top, tube

GRADE = "Siege"


def build():
    p = Part("SiegeMortar", (16, 20, 20), seed=433)
    base(p, "Quick fuse", box(-5.0, -7.0, 5.0, 3.8, 1.5), 1)
    with p.placed(pipe("Quick fuse")):
        tube(p, "Primary", [(-13.2, 2.8, 2.8, 0.8), (-12.9, 3.1, 3.1, 0.9), (-7.2, 3.1, 3.1, 0.9), (-6.9, 2.8, 2.8, 0.8), (-6.9, 2.4, 2.4, 0.7), (-13.2, 2.4, 2.4, 0.7)], caps=False)
        tube(p, "Primary", [(-1.6, 2.8, 2.8, 0.9), (-1.4, 3.3, 3.3, 1.0), (-0.3, 3.3, 3.3, 1.0), (-0.02, 3.0, 3.0, 0.9), (-0.02, 2.4, 2.4, 0.7), (-1.6, 2.4, 2.4, 0.7)], caps=False)
        for side, z in ((top, 3.15), (bottom, -3.15)):
            p.slab("Accent", side(z), box(-1.6, -1.2, 1.6, -0.5, 0.2), 0.25, 0.08)
        # The ladder on the front, with hooks that go over a wall.
        for x in (-1.5, 1.5):
            p.slab("Accent", right(x - 0.22), [(-11.6, -4.2), (0.9, -4.2), (1.5, -3.5), (1.5, -2.6), (0.9, -2.6), (0.6, -3.4), (-11.6, -3.4)], 0.44, 0.1, both=True)
            for y in (-10.6, -1.0):
                p.slab("Accent", right(x - 0.35), box(y - 0.4, -3.6, y + 0.4, -2.2, 0.12), 0.7, 0.1, both=True)
        for i in range(8):
            p.turned("Accent", (-1.5, -10.8 + i * 1.45, -3.8), (1.5, -10.8 + i * 1.45, -3.8), [(0, 0.2), (1, 0.2)], 10)
    # A wedge like a ram in front, in two steps.
    for s in (1, -1):
        wedge = [(0.1, -7.2), (6.4, -7.2), (6.4, -3.4), (5.0, -2.2), (0.1, -2.2)]
        m = front(8.8, 0) @ _turn(-0.32 * s)
        for a in (1.4, 3.3, 5.2):
            p.slab("Accent", m @ _at(-a * s - 0.35, 0, -0.05), [(0, -6.9), (0.7, -6.9), (0.7, -3.2), (0.35, -2.8), (0, -3.2)], 0.28, 0.08)
            for z in (-6.2, -4.0):
                p.bolt(m, -a * s, z, 0.23, 0.22)
        p.slab("Primary", m @ _at(0, 0, -1.0), p.chipped(wedge, 1) if s < 0 else [(-a, b) for a, b in reversed(p.chipped(wedge, 1))], 1.0, 0.28)
    p.slab("Accent", front(8.6), [(-0.75, -7.4), (0.75, -7.4), (0.75, -2.6), (0, -1.7), (-0.75, -2.6)], 0.75, 0.2)
    for x in (-4.6, 4.6):
        rod(p, (x, 3.8, -6.8), (x, 6.1, -4.2), 0.6, channel="Accent")
        p.slab("Accent", right(x - 0.5), [(2.8, -7.4), (4.8, -7.4), (4.5, -6.0), (3.2, -6.0)], 1.0, 0.12, both=True)
    deck(p, front=False, chips=1)
    for x in (-1, 1):
        p.slab("Accent", right(x * 6.05 - 0.35), box(-6.4, -4.4, -4.4, -2.6, 0.35), 0.7, 0.12, both=True)
        p.slab("Glow", right(x * 6.3 - 0.2), box(-6.0, -3.8, -4.8, -3.2, 0.1), 0.4, 0.04, both=True)
        for k in range(3):
            p.slab("Accent", right(x * 6.4 - 0.2), box(-5.85 + k * 0.4, -4.0, -5.7 + k * 0.4, -3.0), 0.4, 0.03, both=True)
        p.slab("Primary", right(x * 5.4 - 0.5), [(-6.2, -7.3), (-4.2, -7.3), (-4.4, -2.8), (-6.2, -2.8)], 1.0, 0.18, both=True)
    return p


def _at(x, y, z=0.0):
    return Matrix.Translation((x, y, z))


def _turn(angle):
    return Matrix.Rotation(angle, 4, "Y")
