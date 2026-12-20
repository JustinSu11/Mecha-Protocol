"""What the EMPs share: a round foot on the pad, and the emitters of the four styles. They are the same from every side, so that
an EMP reads as something that goes off in all directions."""

import math

from mathutils import Matrix

from kit.block import BOTTOM, TOP, on
from kit.kit import box
from kit.panel import pad

POSTS = [math.tau * i / 6 for i in range(6)]  # the posts under the big dome. They leave the front open
CELLS = [math.tau * (i + 0.5) / 8 for i in range(8)]  # where the capacitors stand


def circle(r, sides=24, shift=0.5):
    return [(math.cos(math.tau * (i + shift) / sides) * r, math.sin(math.tau * (i + shift) / sides) * r) for i in range(sides)]


def dome(p, channel, z, r, high, thick=0.5, sides=36, bands=3):
    """A hollow dome with grooves around it."""
    steps = []
    n = 12
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        w = r * math.cos(a)
        groove = 0.18 if bands and i and i < n and i % max(n // bands, 1) == 0 else 0
        steps.append((math.sin(a), max(w - groove, 0.12)))
    for i in range(n, -1, -1):
        a = math.pi / 2 * i / n
        steps.append((math.sin(a) * (1 - thick / high), max((r - thick) * math.cos(a), 0.1)))
    p.turned(channel, (0, 0, z), (0, 0, z + high), steps, sides)


def base(p, style):
    """The foot and the emitter. The EMPs of one style share these two meshes, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    p.turned("Secondary", (0, 0, -6.0), (0, 0, -4.4), [(0, 4.6), (0.15, 5.2), (0.55, 5.2), (0.7, 4.6), (1, 4.3)], 28)
    for i in range(8):
        lug = on(TOP, -5.9) @ Matrix.Rotation(math.tau * (i + 0.5) / 8, 4, "Z")
        p.slab("Hardware", lug, box(4.5, -0.6, 5.75, 0.6, 0.2), 0.95, 0.15, both=True)
    if style == "EMP":
        dome(p, "Hardware", 1.6, 5.9, 3.7)
        p.turned("Hardware", (0, 0, 1.1), (0, 0, 1.9), [(0, 5.9), (0.2, 6.2), (0.8, 6.2), (1, 5.9), (1, 5.2), (0, 5.2)], 36)
        # The coil under the dome, and the spike with its insulators.
        for k in range(3):
            r = 4.6 - k * 1.3
            p.band("Hardware", on(TOP, 1.3 + k * 0.3), circle(r, 28), 0, 0.8, 0, 1.2)
        for k in range(3):
            p.slab("Hardware", on(TOP, 1.5) @ Matrix.Rotation(math.pi * k / 3, 4, "Z"), box(-5.3, -0.3, 5.3, 0.3), 0.55, 0.1, both=True)
        p.turned("Secondary", (0, 0, 1.4), (0, 0, 5.3), [(0, 1.0), (1, 1.0)], 16)
        steps = [(0, 1.5), (0.1, 1.6), (0.2, 1.1), (0.28, 0.6), (0.34, 1.0), (0.4, 0.6), (0.46, 0.85), (0.52, 0.5), (0.58, 0.7), (0.64, 0.4), (1, 0.06)]
        p.turned("Hardware", (0, 0, 4.9), (0, 0, 7), steps, 20)
        for a in POSTS:
            c, s = math.cos(a) * 4.6, math.sin(a) * 4.6
            p.turned("Secondary", (c, s, -4.9), (c, s, 1.6), [(0, 0.75), (0.08, 0.75), (0.12, 0.5), (0.88, 0.5), (0.92, 0.75), (1, 0.75)], 12)
    elif style == "Wide pulse":
        # A neck, a wide flat dish that looks up and an emitter in its middle.
        p.turned("Secondary", (0, 0, -4.6), (0, 0, 1.2), [(0, 3.2), (0.15, 2.4), (0.3, 2.0), (0.7, 2.0), (0.85, 2.6), (1, 3.4)], 24)
        for k in range(3):
            p.turned("Hardware", (0, 0, -2.9 + k * 1.0), (0, 0, -2.2 + k * 1.0), [(0, 2.3), (0.2, 2.7), (0.8, 2.7), (1, 2.3)], 28)
        steps = [(0, 1.0), (0.1, 3.4), (0.45, 5.6), (0.85, 6.6), (1, 6.65), (1, 6.3), (0.6, 5.3), (0.36, 3.4), (0.3, 1.0)]
        p.turned("Hardware", (0, 0, 0.6), (0, 0, 3.6), steps, 44)
        steps = [(0, 1.5), (0.25, 1.5), (0.3, 0.8), (0.45, 0.8), (0.5, 1.3), (0.58, 1.3), (0.63, 0.7), (0.75, 0.7), (0.8, 1.0), (0.9, 1.0), (1, 0.5)]
        p.turned("Hardware", (0, 0, 1.2), (0, 0, 5.6), steps, 24)
    elif style == "Long jam":
        # A tower of windings that gets narrower, with a ring on top.
        p.turned("Hardware", (0, 0, -4.6), (0, 0, 5.4), [(0, 2.2), (1, 1.1)], 20)
        for k in range(9):
            r, z = 3.0 - k * 0.17, -4.3 + k * 1.02
            p.turned("Hardware", (0, 0, z), (0, 0, z + 0.72), [(0, r - 0.8), (0, r - 0.2), (0.25, r), (0.75, r), (1, r - 0.2), (1, r - 0.8)], 28)
        ring = [(math.cos(math.tau * i / 12), math.sin(math.tau * i / 12)) for i in range(12)]
        rings = []
        for i in range(32):
            a = math.tau * i / 32
            rings.append([((2.5 + 0.9 * c) * math.cos(a), (2.5 + 0.9 * c) * math.sin(a), 6.0 + 0.9 * s) for c, s in ring])
        p.loft("Hardware", Matrix.Identity(4), rings, caps=False)
        for turn in range(3):
            spoke = on(TOP, 5.7) @ Matrix.Rotation(math.tau * turn / 3, 4, "Z")
            p.slab("Hardware", spoke, box(0, -0.35, 2.5, 0.35), 0.6, 0.1, both=True)
        p.turned("Secondary", (0, 0, 5.0), (0, 0, 6.6), [(0, 1.2), (0.6, 1.0), (1, 0.5)], 16)
    else:
        dome(p, "Hardware", -0.8, 3.0, 3.0, bands=3)
        p.turned("Secondary", (0, 0, -4.6), (0, 0, -0.5), [(0, 3.1), (0.2, 2.6), (0.75, 2.6), (0.85, 3.3), (1, 3.3)], 24)
        for a in CELLS:
            c, s = math.cos(a) * 5.0, math.sin(a) * 5.0
            steps = [(0, 1.1), (0.04, 1.3), (0.12, 1.3), (0.15, 1.15), (0.8, 1.15), (0.83, 1.3), (0.9, 1.3), (0.95, 0.9), (0.95, 0.42), (1, 0.42)]
            p.turned("Hardware", (c, s, -4.9), (c, s, 1.0), steps, 18)
            # A bar from each capacitor to the dome.
            bar = on(TOP, -0.2) @ Matrix.Rotation(a, 4, "Z")
            p.slab("Secondary", bar, box(2.4, -0.28, 5.3, 0.28, 0.1), 0.45, 0.08, both=True)
