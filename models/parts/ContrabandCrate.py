"""Contraband Crate: a smuggler's drop pod. A stealth hull shut like a jaw, three clamps over it and a thruster at each end."""

import math

from mathutils import Matrix, Vector

from kit.crate import ccw, flat, front, pins, side, strap, stripes
from kit.kit import Part, box, frame

SIZE = (13.4, 9.8, 9)
LOOK = ("#0f6e73", "#13212e", "#c8f24a", "#8fffe4", "#191f26", "#7f8b92")
OPEN = ("turn", (0, -4.1, 0.3), (1, 0, 0), 66)
move = Matrix.Translation

# Half of the hull's section, as (y, z) from the front to the back. The front juts out like a lower jaw.
LOW = [(4.3, -0.15), (4.3, -0.75), (3.0, -3.3), (-2.9, -3.3), (-3.9, -2.2), (-3.9, -0.15)]
HIGH = [(4.3, 0.15), (4.3, 0.7), (2.4, 2.9), (-2.5, 3.3), (-3.9, 2.0), (-3.9, 0.15)]


def shell(p, channel, half):
    s = 1 if half is HIGH else -1
    n = len(half)
    xs = [(-5.6, 0.7), (-4.2, 0.97), (-1.5, 1.0), (1.5, 1.0), (4.2, 0.97), (5.6, 0.7)]
    wall = 0.6
    # Outline from above at a level (y front, y back), swept as rings around the hull at each level of the section.
    levels = []
    fronts, backs = half[: n // 2], half[n // 2 :][::-1]
    for (yf, zf), (yb, zb) in zip(fronts, backs):
        levels.append((yf, zf, yb, zb))

    def ring(yf, zf, yb, zb, grow):
        pts = []
        for x, k in xs:
            pts.append((x * grow, yf * (0.3 + 0.7 * k), zf * (k if abs(zf) > 1 else 1)))
        for x, k in reversed(xs):
            pts.append((x * grow, yb * (0.3 + 0.7 * k), zb * (k if abs(zb) > 1 else 1)))
        return pts

    rings = [ring(*a, 1) for a in levels]
    yf, zf, yb, zb = levels[0]
    lip = ring(yf - wall, zf, yb + wall, zb, 0.88)
    deep = ring(yf - wall - 0.2, s * 1.9, yb + wall + 0.2, s * 1.9, 0.86)
    p.loft(channel, Matrix.Identity(4), [deep, lip] + rings)


def body():
    p = Part("ContrabandCrate", SIZE, seed=51)
    shell(p, "Primary", LOW)
    p.slab("Glow", flat(0, 0, -1.75), INNER, 0.4, 0.05)
    p.band("Glow", flat(), OUT, 0.32, 0.62, -0.12, 0.26)
    for x in (-2.8, 0, 2.8):
        p.slab("Hardware", flat(x, 0, -1.4), box(-0.2, -3.2, 0.2, 3.6), 0.35, 0.07)
    # The lower halves of the clamps, and feet under them.
    for x, w in CLAMPS:
        strap(p, "Hardware", x, w, [(4.3, -0.3), (4.3, -0.85), (3.0, -3.35), (-2.9, -3.35), (-3.95, -2.2), (-3.95, -0.7)], 0.42, 0.14)
        p.slab("Hardware", frame((x - w / 2 - 0.1, 0, -4.5), (0, 1, 0), (0, 0, 1)), [(-3.4, 0), (3.5, 0), (3.9, 0.5), (3.0, 1.0), (-2.9, 1.0), (-3.7, 0.5)], w + 0.2, 0.12, both=True)
        strap(p, "Secondary", x, w * 0.5, [(4.3, -0.9), (3.0, -3.35), (-2.9, -3.35)], 0.55, 0.08)
    # Slashes of signal paint, which run on over the seam.
    slope = frame((0, 3.65, -2.03), (-1, 0, 0), (0, 1.3, 2.55))
    slash(p, slope, -1)
    for x in (-1.5, 1.5):
        p.slab("Secondary", slope @ move((-x, 0, 0)), box(-0.62, -1.15, 0.62, 1.15, 0.2), 0.14, 0.05)
        for k in (-0.8, 0, 0.8):
            p.rivet(slope @ move((-x, 0, 0)), 0, k, 0.14, 0.12)
    # Folded armor and louvers on both ends, and the fuel lines to the thrusters.
    for s in (-1, 1):
        strap(p, "Secondary", s * 4.35, 0.75, [(4.05, -0.35), (4.05, -0.85), (2.8, -3.2), (-2.8, -3.2)], 0.24, 0.08)
        strap(p, "Accent", s * 4.35, 0.2, [(4.05, -0.85), (2.8, -3.2)], 0.32, 0.05)
        p.hose([(s * 4.4, 3.2, -2.6), (s * 5.1, 3.3, -2.5), (s * 5.75, 2.3, -2.0), (s * 5.8, 1.4, -1.6)], 0.2, "Hardware")
        p.hose([(s * 4.4, 2.6, -3.0), (s * 5.2, 2.7, -3.0), (s * 5.9, 1.7, -2.5), (s * 5.9, 0.9, -2.2)], 0.2, "Hardware")
    # A thruster at each end.
    for s in (-1, 1):
        a = Vector((s * 5.2, 0, -1.0))
        p.turned("Hardware", a, a + Vector((s * 1.35, 0, 0)), [(0, 1.7), (0.2, 1.8), (0.55, 1.8), (0.62, 1.6), (0.8, 1.6), (0.86, 1.75), (1, 1.7), (1, 1.3), (0.6, 1.1)], 8)
        p.turned("Glow", a + Vector((s * 0.7, 0, 0)), a + Vector((s * 0.95, 0, 0)), [(0, 1.15), (1, 1.05)], 24)
        for k in (-0.55, 0, 0.55):
            p.slab("Hardware", side(s * 6.1, 0, -1.0 + k), box(-1.3, -0.1, 1.3, 0.1), 0.16, 0.03)
    # Hinges.
    pins(p, 0.3, -4.1, [(-3.2, -1.9), (1.9, 3.2)])
    for x in (-2.55, 2.55):
        p.slab("Hardware", frame((x, -3.85, -0.6), (1, 0, 0), (0, 0, 1)), box(-0.6, -0.7, 0.6, 0.6, 0.15), 0.4, 0.1)
    # The lower jaw of the lock.
    p.slab("Hardware", front(4.3, 0, -1.0), [(-1.1, -0.75), (1.1, -0.75), (1.5, 0.1), (1.5, 0.75), (-1.5, 0.75), (-1.5, 0.1)], 0.45, 0.13)
    return p


OUT = ccw([(-5.6, 3.4), (-4.2, 4.21), (4.2, 4.21), (5.6, 3.4), (5.6, -3.08), (4.2, -3.82), (-4.2, -3.82), (-5.6, -3.08)])
INNER = ccw([(-4.8, 2.6), (-3.7, 3.4), (3.7, 3.4), (4.8, 2.6), (4.8, -2.4), (3.7, -3.1), (-3.7, -3.1), (-4.8, -2.4)])
CLAMPS = [(-3.05, 1.15), (3.05, 1.15)]


def slash(p, place, way):
    for i in range(3):
        x = -0.35 - i * 0.62
        lean = 1.15
        a = [(x, -1.15), (x + 0.36, -1.15), (x + 0.36 + lean, 1.15), (x + lean, 1.15)]
        p.slab("Accent", place @ move((0.35, 0, 0)), a, 0.07, 0.02)


def lid():
    p = Part("ContrabandCrateLid", SIZE, seed=52)
    shell(p, "Primary", HIGH)
    for x, w in CLAMPS:
        strap(p, "Hardware", x, w, [(4.3, 0.3), (4.3, 0.78), (2.4, 2.95), (-2.5, 3.35), (-3.95, 2.0), (-3.95, 0.9)], 0.42, 0.14)
        strap(p, "Secondary", x, w * 0.5, [(4.3, 0.85), (2.4, 2.95), (-2.5, 3.35), (-3.9, 2.05)], 0.55, 0.08)
        for y, z in ((1.7, 3.5), (-1.8, 3.78)):
            p.bolt(frame((x, y, z), (1, 0, 0), (0, 1, -0.08)), 0, 0, 0, 0.24)
        # A latch over the seam.
        p.slab("Hardware", front(4.65, x, -0.05), [(-0.5, -0.95), (0.5, -0.95), (0.72, -0.5), (0.72, 0.8), (-0.72, 0.8), (-0.72, -0.5)], 0.35, 0.1)
        p.slab("Glow", front(5.0, x, 0.1) @ move((0, 0, -0.04)), box(-0.36, -0.12, 0.36, 0.12, 0.04), 0.1, 0.03)
    slash(p, frame((0, 3.35, 1.8), (-1, 0, 0), (0, -1.9, 2.2)), 1)
    for x in (-1.75, 1.75):
        q = frame((x, 3.35, 1.8), (-1, 0, 0), (0, -1.9, 2.2))
        p.slab("Secondary", q, box(-0.5, -1.15, 0.5, 1.15, 0.18), 0.14, 0.05)
        for k in (-0.8, 0, 0.8):
            p.rivet(q, 0, k, 0.14, 0.12)
    # Folded armor over both ends, bolted to the hull.
    for s in (-1, 1):
        strap(p, "Secondary", s * 4.35, 0.75, [(4.05, 0.35), (4.05, 0.75), (2.3, 2.82), (-2.45, 3.2), (-3.75, 1.95), (-3.75, 0.9)], 0.24, 0.08)
        strap(p, "Accent", s * 4.35, 0.2, [(4.05, 0.75), (2.3, 2.82), (-2.45, 3.2)], 0.32, 0.05)
    # Chevron vents on the pinched ends of the roof.
    for s in (-1, 1):
        q = frame((s * 5.05, 0, 2.62), (0, s, 0), (-s * 1.4, 0, 0.75))
        p.slab("Hardware", q, box(-1.3, -0.62, 1.3, 0.55, 0.25), 0.22, 0.07)
        for k in (-0.75, -0.25, 0.25, 0.75):
            p.slab("Accent", q, [(k - 0.12, -0.35), (k + 0.08, -0.35), (k + 0.2, 0.3), (k, 0.3)], 0.28, 0.03)
    # An aerial that someone cut and bent, and the tracker's empty socket.
    p.turned("Hardware", (-1.55, -2.2, 3.2), (-1.55, -2.2, 3.95), [(0, 0.5), (0.4, 0.5), (0.5, 0.36), (1, 0.3)], 14)
    p.horn("Detail", [(-1.55, -2.2, 3.8), (-1.6, -2.2, 4.7), (-1.95, -2.1, 5.1)], [0.12, 0.09, 0.08], 8)
    # The upper jaw of the lock, with a barred light.
    k = front(4.3, 0, 0.1)
    p.slab("Hardware", k, [(-1.6, -0.35), (-1.1, -0.95), (1.1, -0.95), (1.6, -0.35), (1.6, 0.55), (1.1, 1.05), (-1.1, 1.05), (-1.6, 0.55)], 0.6, 0.16)
    p.slab("Glow", k, box(-0.85, -0.42, 0.85, 0.5, 0.25), 0.66, 0.05)
    for i in range(5):
        p.slab("Hardware", k, [(-0.8 + i * 0.36, -0.5), (-0.64 + i * 0.36, -0.5), (-0.44 + i * 0.36, 0.58), (-0.6 + i * 0.36, 0.58)], 0.76, 0.03)
    # Roof: an armor plate with cooling slots, and a bent tracker aerial that someone cut.
    top = frame((0, 0, 3.12), (1, 0, 0), (0, 1, -0.0816))
    p.armor("Secondary", top, box(-2.05, -1.9, 2.05, 1.8, 0.6), 0.3, None, "Hardware", chips=2)
    p.fins("Hardware", top @ move((0, 0, 0.3)), 2.2, 0.4, 2.2, 6)
    pins(p, 0.3, -4.1, [(-1.7, 1.7)])
    p.slab("Hardware", frame((0, -3.85, 0.95), (1, 0, 0), (0, 0, 1)), box(-1.5, -0.6, 1.5, 0.55, 0.15), 0.4, 0.1)
    return p
