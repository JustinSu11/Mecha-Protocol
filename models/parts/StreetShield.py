"""Subwoofer: the Street shield. A speaker cabinet with one huge cone, and a second speaker folded flat on its back."""

import math

from mathutils import Vector

from kit.block import BACK, FRONT, LEFT, RIGHT, TOP, on
from kit.dish import base, spot, strut
from kit.kit import Part, box, frame

GRADE = "Street"


def speaker(p, at, r, deep):
    """A speaker that looks up from its plane: basket, rubber ring, cone and cap."""
    v = lambda z: at @ Vector((0, 0, z))
    circle = lambda q: [tuple(spot(q, 2 * math.pi * i / 36).xy) for i in range(36)]
    p.band("Accent", at, circle(r * 1.14), 0, r * 0.17, -0.1, 0.6)
    # The cone goes up behind, over its rubber edge and down again in front.
    cone = [(0, r * 0.3), (0.9, r * 0.97), (1, r * 0.94), (1, r * 0.9), (0.9, r * 0.84), (0.88, r * 0.8), (0.12, r * 0.26)]
    p.turned("Primary", v(-deep - 0.4), v(0.35), cone, 36)
    for k in (0.4, 0.6):
        z = -deep - 0.4 + (deep + 0.75) * (0.12 + 0.76 * (k - 0.26) / 0.54)
        p.band("Accent", at, circle(r * (k + 0.05)), 0, r * 0.07, z - 0.05, 0.4)
    p.turned("Accent", v(-deep - 0.1), v(-deep + 0.9), [(0, r * 0.32), (0.5, r * 0.3), (0.85, r * 0.18), (1, 0.1)], 24)
    p.ring_of_bolts(at, r * 1.06, 8, 0.45, 0.26, math.pi / 8)


def build():
    p = Part("StreetShield", (14, 14, 14), seed=903)
    base(p)
    # The cabinet is open at the front, behind the cone.
    case = box(-6.6, -3.0, 6.6, 6.7, 0.9)
    p.slab("Primary", on(FRONT, -2.6), case, 1.0, 0.25, both=True)
    p.band("Primary", FRONT, case, 0, 1.2, -1.8, 6.0)
    face = [(math.cos(2 * math.pi * i / 32) * 4.6, 1.85 + math.sin(2 * math.pi * i / 32) * 4.6) for i in range(32)]
    p.band("Primary", on(FRONT, 3.4), face, -0.45, 0.2, -0.3, 0.9)
    speaker(p, on(FRONT, 4.0, 0, 0, 1.85), 4.35, 3.2)
    for s in (1, -1):
        for y in (-2.0, 5.7):
            # Corner protectors.
            x = s * 5.4
            p.slab("Accent", on(FRONT, 3.2), box(x - 1.2, y - 1.0, x + 1.2, y + 1.0, 0.3), 1.2, 0.3, both=True)
            p.rivet(on(FRONT, 4.4), x, y, 0, 0.3)
        # Handles, and fins that cool the amplifier.
        wall = RIGHT if s > 0 else LEFT
        p.slab("Accent", on(wall, 6.3, 0, s * 1.2, 4.2), box(-1.6, -0.9, 1.6, 0.9, 0.3), 0.55, 0.15, both=True)
        p.fins("Accent", on(wall, 6.4, 0, s * 1.2, 0.2), 4.2, 0.5, 4.2, 6, 0.3)
    # The second speaker is folded flat onto the back, on two arms.
    p.slab("Primary", on(BACK, 3.2), box(-4.4, -2.6, 4.4, 5.8, 1.6), 1.4, 0.3, both=True)
    speaker(p, on(BACK, 4.6, 0, 0, 1.6), 3.1, 1.0)
    for s in (1, -1):
        arm = [(-4.9, 0.6), (-3.9, 0.6), (-2.0, 5.6), (-2.0, 6.6), (-3.2, 6.6), (-4.9, 2.2)]
        p.slab("Accent", frame((s * 4.9 - 0.45, 0, 0), (0, 1, 0), (0, 0, 1)), arm, 0.9, 0.2, both=True)
        p.turned("Detail", (s * 4.2, -2.7, 6.0), (s * 5.7, -2.7, 6.0), [(0, 0.5), (0.1, 0.7), (0.9, 0.7), (1, 0.5)], 16)
        p.turned("Detail", (s * 4.2, -4.3, 1.4), (s * 5.7, -4.3, 1.4), [(0, 0.4), (0.1, 0.55), (0.9, 0.55), (1, 0.4)], 14)
        strut(p, (s * 3.4, -2.6, -2.4), (s * 4.9, -4.2, 0.9), 0.45)
    p.slab("Accent", on(TOP, -3.1), box(-4.4, -3.2, 4.4, 4.2, 1.2), 0.6, 0.2, both=True)
    return p
