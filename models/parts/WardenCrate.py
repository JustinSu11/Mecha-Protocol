"""Warden Crate: the helm of the yard's jailer, keys and all. The whole face tips back to show what it guards."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front, panel, pins, side
from kit.kit import Part, box, frame, inset

SIZE = (12.0, 11.0, 11.6)
LOOK = ("#76843f", "#3b474a", "#dcc079", "#ff9a2b", "#1f2726", "#a7b0a6")
OPEN = ("turn", (0, -4.2, 2.1), (1, 0, 0), 58)
move = Matrix.Translation


def outline(k, prow, y=0.0):
    """The helm from above, `k` wide, with a sharp prow in front."""
    return [(0, prow + y), (-2.3 * k, 3.0 * k + y), (-4.1 * k, 0.6 * k + y), (-4.1 * k, -1.8 * k + y), (-2.4 * k, -3.9 * k + y),
            (2.4 * k, -3.9 * k + y), (4.1 * k, -1.8 * k + y), (4.1 * k, 0.6 * k + y), (2.3 * k, 3.0 * k + y)]  # fmt: skip


def _rings(steps):
    return [[(x, y, z) for x, y in outline(k, prow, y0)] for z, k, prow, y0 in steps]


def cheek(s, z=0.0, out=0.0):
    """The slanted side of the visor: u runs from the prow to the temple."""
    a, b = Vector((0, 4.75, 0)), Vector((s * 4.3, 0.95, 0))
    u = (b - a).normalized()
    n = Vector((s * abs(u.y), abs(u.x), 0))
    m = frame(a + n * out + Vector((0, 0, z)), u, (0, 0, 1))
    return m


def body():
    p = Part("WardenCrate", SIZE, seed=31)

    # The gorget it stands on: two wide collars.
    p.loft("Hardware", flat(), _rings([(-5.5, 0.95, 3.9, 0), (-5.3, 1.05, 4.3, 0), (-4.7, 1.05, 4.3, 0), (-4.5, 0.95, 3.9, 0)]))
    p.loft("Primary", flat(), _rings([(-4.55, 0.95, 3.8, 0), (-4.4, 1.03, 4.15, 0), (-3.95, 0.99, 4.0, 0), (-3.55, 0.85, 3.4, 0)]))
    p.rivets(flat(), [Vector(a) for a in outline(0.97, 3.95)], -3.95, 0.9)
    # The back of the skull. Its front is flat: the opening sits there.
    def half(k, z):
        pts = [(4.0 * k, -0.7), (-4.0 * k, -0.7), (-4.1 * k, -1.9), (-2.4 * k, -4.0 * k), (2.4 * k, -4.0 * k), (4.1 * k, -1.9)]
        return [(x, y, z) for x, y in reversed(pts)][::-1]

    p.loft("Primary", flat(), [half(0.92, -3.6), half(1.0, -2.6), half(1.03, 1.4), half(1.0, 2.0)])
    mouth = front(-0.75, 0, -0.55)
    hole = box(-3.75, -3.0, 3.75, 2.5, 0.8)
    p.band("Hardware", mouth, hole, 0, 0.7, 0, 2.0)
    p.slab("Glow", mouth, inset(hole, 0.6), 0.35, 0.1)
    for x in (-1.5, 0, 1.5):
        p.slab("Hardware", mouth, box(x - 0.14, -2.5, x + 0.14, 2.0, 0.04), 0.6, 0.05)
    for s in (1, -1):
        c = side(s * 4.05, -2.2, -1.4)
        panel(p, c, 1.7, 2.6, "Secondary", "Accent")
        p.fins("Hardware", c @ move((0, 0, 0.2)), 1.0, 0.3, 1.8, 5, 0.14)
        # Breathing hoses from the jaw to the back.
        for d in (0, 0.55):
            p.hose([(s * 3.6, 0.6, -3.2 - d * 0.6), (s * (4.9 + d * 0.2), -0.9, -3.4 - d * 0.4), (s * (4.6 + d * 0.3), -2.9, -2.9 - d * 0.4), (s * 2.9, -4.0, -2.2 - d)], 0.27, "Hardware")
    b = frame((0, -4.0, 0), (-1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(math.pi, 4, "Y")
    panel(p, b @ move((0, 0.2, 0)), 3.6, 3.4, "Secondary", "Accent")
    p.vent(b @ move((0, 0.2, 0.2)), 2.4, 2.2, 5)
    # The keys, on a ring under the right temple.
    ring = side(5.35, -1.0, -1.15)
    circle = [(math.cos(math.pi / 14 * i) * 1.3, math.sin(math.pi / 14 * i) * 1.3) for i in range(28)]
    p.slab("Hardware", side(4.0, -1.0, 0.0), box(-0.35, -0.45, 0.35, 0.35, 0.1), 1.75, 0.08)
    p.band("Accent", ring, circle, 0, 0.26, 0, 0.26)
    p.band("Accent", ring, circle, 0, 0.26, -0.16, 0.2)
    for a, long in ((-0.5, 1.9), (0.05, 2.3), (0.55, 1.8)):
        k = ring @ Matrix.Rotation(a, 4, "Z") @ move((0, -1.15, 0.1 + a * 0.35))
        eye = [(math.cos(math.pi / 8 * i) * 0.5, -0.4 + math.sin(math.pi / 8 * i) * 0.5) for i in range(16)]
        p.band("Detail", k, eye, 0, 0.2, 0, 0.2)
        p.slab("Detail", k, box(-0.13, -0.9 - long, 0.13, -0.8, 0.04), 0.22, 0.05)
        for t in (0.15, 0.6):
            p.slab("Detail", k, box(0.1, -0.9 - long + t, 0.6, -0.65 - long + t, 0.04), 0.2, 0.04)
    return p


def lid():
    p = Part("WardenCrateLid", SIZE, seed=32)
    # The crown: a heavy brow over the visor, a dome and a comb along the middle.
    p.loft("Secondary", flat(), _rings([(2.05, 1.0, 4.7, 0), (2.25, 1.13, 5.35, 0), (2.95, 1.13, 5.3, 0), (3.15, 1.02, 4.8, 0)]))
    p.loft("Primary", flat(), _rings([(3.1, 0.93, 4.1, 0), (4.3, 0.86, 3.75, -0.1), (5.0, 0.62, 2.6, -0.2), (5.25, 0.4, 1.5, -0.3)]))
    p.band("Accent", flat(), outline(1.1, 5.2), 0.12, 0.5, 2.93, 0.22)
    p.rivets(flat(), [Vector(a) for a in outline(1.04, 4.88)], 3.13, 0.9)
    # Ribs from the brow to the comb, so the dome is plates and not a bowl.
    for x, y in ((3.0, 1.9), (3.85, -0.6), (2.9, -2.9)):
        for s in (1, -1):
            top = Vector((s * 0.75, y * 0.35 - 0.2, 5.15))
            foot = Vector((s * x, y, 3.05))
            way = Vector((foot.x - top.x, foot.y - top.y, 0)).normalized()
            d = (Vector((foot.x, foot.y)) - Vector((top.x, top.y))).length
            m = frame((top.x, top.y, 0), way, (0, 0, 1)) @ move((0, 0, -0.3))
            p.slab("Secondary", m, [(0.2, 4.7), (d - 0.4, 3.3), (d, 3.0), (d + 0.3, 3.0), (d + 0.25, 4.0), (d - 0.6, 5.0), (0.2, 5.5)], 0.6, 0.12, both=True)
    comb = [(4.3, 3.0), (4.7, 3.5), (3.7, 4.9), (1.6, 5.9), (-1.6, 6.0), (-3.6, 5.0), (-4.3, 3.6), (-3.6, 3.2)]
    p.slab("Secondary", frame((-0.42, 0, 0), (0, 1, 0), (0, 0, 1)), comb, 0.84, 0.16, both=True)
    for y in (-2.6, -1.3, 0, 1.3, 2.6):
        z = 5.8 - 0.09 * y * y
        p.slab("Accent", flat(0, y, z - 0.3), box(-0.6, -0.26, 0.6, 0.26, 0.1), 0.62, 0.1)
    pins(p, 2.1, -4.2, [(-1.9, 1.9)], 0.45)
    wide = 5.65
    for s in (1, -1):
        m = cheek(s)
        flip = lambda pts: pts
        if m.to_3x3().col[2].y < 0:
            # Drawn from the other side, so that the plate grows outward.
            m = m @ Matrix.Rotation(math.pi, 4, "Y")
            flip = lambda pts: [(-x, y) for x, y in reversed(pts)]
        # Above the eye slit, below it, and the light in between.
        p.slab("Primary", m, flip([(0.0, 0.75), (1.1, 0.75), (wide, 1.75), (wide, 2.2), (0.0, 2.2)]), 0.75, 0.16)
        low = [(0.0, -4.3), (1.5, -4.1), (4.5, -2.6), (wide, -1.0), (wide, 0.55), (1.6, -0.25), (0.0, -0.45)]
        p.slab("Primary", m, flip(low), 0.62, 0.16)
        p.band("Accent", m, flip(low), 0.22, 0.55, 0.62, 0.14)
        p.slab("Glow", m, flip([(0.2, -0.6), (1.6, -0.4), (wide - 0.7, 0.2), (wide - 0.7, 1.75), (0.2, 0.9)]), 0.2, 0.04)
        p.slab("Hardware", m, flip([(4.7, -0.2), (wide, -0.2), (wide, 1.4), (4.7, 1.4)]), 0.5, 0.08)
        # Breathing slits.
        for i in range(4):
            for j in range(2):
                x, z = 1.3 + i * 0.75, -1.5 + i * 0.16 - j * 1.0
                if x < 4.0 - j * 0.6:
                    p.slab("Hardware", m, flip([(x, z - 0.34), (x + 0.3, z - 0.34), (x + 0.3, z + 0.34), (x, z + 0.34)]), 0.72, 0.03)
        # The arm to the temple.
        p.turned("Hardware", (s * 3.95, -0.6, 1.35), (s * 4.75, -0.6, 1.35), [(0, 1.4), (0.85, 1.55), (1, 1.4)], 32)
        c = side(s * 4.5, -0.6, 1.35)
        arm = [(-1.0, -0.9), (-0.3, -1.3), (1.9, -0.95), (1.9, 0.95), (-0.3, 1.3), (-1.0, 0.9)]
        if s < 0:
            arm = [(-x, y) for x, y in reversed(arm)]
        p.slab("Secondary", c, arm, 0.8, 0.16)
        p.turned("Accent", c @ Vector((0, 0, 0.7)), c @ Vector((0, 0, 1.1)), [(0, 0.85), (0.6, 0.85), (1, 0.65)], 28)
        p.bolt(c, 0, 0, 1.05, 0.36)
    # The ridge down the prow, crossing the eye slit.
    ridge = [(4.35, -4.5), (5.2, -4.4), (5.95, -2.4), (5.75, -0.4), (5.65, 1.4), (5.3, 2.15), (4.4, 2.15)]
    p.slab("Accent", frame((-0.38, 0, 0), (0, 1, 0), (0, 0, 1)), ridge, 0.76, 0.18, both=True)
    for z in (-3.2, -2.2, -1.2, -0.2, 0.8):
        p.rivet(frame((0.38, 5.05, z), (0, 1, 0), (0, 0, 1)), 0, 0, 0, 0.13)
    return p
