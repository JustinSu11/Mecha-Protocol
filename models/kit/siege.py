"""The mortar in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. It is a heavy gun on a mech's
roof, not a gun turret: a short fat pipe that points up, with a mouth you can look into, on an open mount that shows how it is
held, and finned shells you can see. The references are in docs/models/mortars.md. It shares grenades and seams with the splash
launcher in kit/bazooka.py.

It is 16 wide, 20 deep and 20 high, and stands on the mech. The pipe leans 28 degrees to the front and ends where
`src/shared/Barrel.luau` lets the shell out, so `pipe()` from kit/mortar.py places it."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, along, box, frame
from kit.mortar import STYLES, pipe as leaning
from kit.scatter import pipe as ring

SIZE = (16, 20, 20)
FLOOR = -8.5  # the top of the turntable


def start(name, seed=11):
    p = Part(name, SIZE, seed)
    p.bevel = 0.16
    return p


def spot(style, back, z=0.0, x=0.0):
    """A place on the leaning pipe, `back` studs behind its mouth, in the space of the part."""
    return leaning(style) @ Vector((x, -back, z))


def turntable(p, channel="Primary", r=7.6, bolts=12):
    """The ring the mortar turns on: black below, armor on top, with bolts around it."""
    p.turned("Hardware", (0, 0, -10), (0, 0, -8.9), [(0, r - 0.5), (0.2, r - 0.1), (1, r - 0.1)], 48)
    p.turned(channel, (0, 0, -9.3), (0, 0, FLOOR), [(0, r), (0.6, r), (1, r - 0.35)], 48)
    for i in range(bolts):
        a = math.tau * (i + 0.5) / bolts
        c, s = math.cos(a) * (r - 1.0), math.sin(a) * (r - 1.0)
        p.turned("Accent", (c, s, FLOOR - 0.1), (c, s, FLOOR + 0.3), [(0, 0.42), (0.6, 0.42), (1, 0.3)], 6)


def shell(p, a, b, r, grade, sides=24, body="Secondary"):
    """A finned mortar shell with its nose at b: a drop with a band, a thin tail and four fins."""
    a, b = Vector(a), Vector(b)
    p.turned("Hardware", a, a.lerp(b, 0.4), [(0, r * 0.4), (0.1, r * 0.46), (0.8, r * 0.4), (1, r * 0.7)], 14)
    p.turned(body, a.lerp(b, 0.3), b, [(0, r * 0.42), (0.18, r * 0.85), (0.3, r), (0.52, r), (0.54, r * 0.93), (0.6, r * 0.93), (0.62, r * 0.98), (0.8, r * 0.7), (0.9, r * 0.42), (1, r * 0.16)], sides)
    p.turned("Glow" if grade >= 7 else "Accent", a.lerp(b, 0.665), a.lerp(b, 0.73), [(0, r * 0.99), (1, r * 0.99)], sides)
    long = (b - a).length
    place = along(a, b)
    for i in range(4):
        m = place @ Matrix.Rotation(math.pi * (i + 0.5) / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        fin = [(r * 0.25, 0.02 * long), (r * 0.98, 0.0), (r * 0.98, 0.15 * long), (r * 0.25, 0.27 * long)]
        p.slab("Accent", m @ Matrix.Translation((0, 0, -r * 0.08)), fin, r * 0.16, 0.03, both=True)


def liner(p, y0, hole, x=0.0, sides=40):
    """Black metal inside the mouth, so that every bore is dark. Use it in the space of the pipe."""
    ring(p, "Hardware", y0, -0.35, [(0, hole + 0.06), (1, hole + 0.06), (1, hole - 0.12), (0, hole - 0.12)], x, 0, sides=sides)
    ring(p, "Hardware", y0 - 0.3, y0 + 0.1, [(0, hole + 0.02), (1, hole + 0.02)], x, 0, sides=sides)


def plate(p, channel, x, outline, thick, chamfer=0.2):
    """A side plate that stands along the gun. The outline is (to the front, up). It grows away from the middle."""
    s = 1 if x > 0 else -1
    points = [(a * s, b) for a, b in outline]
    p.slab(channel, frame((x, 0, 0), (0, s, 0), (0, 0, 1)), points if s > 0 else points[::-1], thick, chamfer)


def strut(p, channel, a, b, r, sides=12):
    """A round leg with a collar on both ends."""
    n = (Vector(b) - Vector(a)).length
    c = min(0.9 / n, 0.3)
    p.turned(channel, a, b, [(0, r * 1.3), (c, r * 1.3), (c * 1.3, r), (1 - c * 1.3, r), (1 - c, r * 1.3), (1, r * 1.3)], sides)


__all__ = ["FLOOR", "STYLES", "box", "frame", "leaning", "liner", "plate", "shell", "spot", "start", "strut", "turntable"]
