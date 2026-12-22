"""The mortar in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. It is a heavy gun on a mech's
roof, not a gun turret: a short fat pipe that points up, with a mouth you can look into, on an open mount that shows how it is
held, and finned shells you can see. The references are in docs/models/mortars.md. It shares grenades and seams with the splash
launcher in kit/bazooka.py.

It is 16 wide, 20 deep and 20 high, and stands on the mech. The pipe leans 28 degrees to the front and ends where
`src/shared/Barrel.luau` lets the shell out, so `pipe()` from kit/mortar.py places it."""

import math

from mathutils import Matrix, Vector

from kit.bazooka import hoop, tube
from kit.blend import FLAT
from kit.kit import Part, along, box, frame
from kit.mortar import STYLES, pipe as leaning
from kit.scatter import pipe as round_piece
from kit.shell import chips

SIZE = (16, 20, 20)
FLOOR = -8.5  # the top of the turntable


def ring(p, channel, y0, y1, steps, x=0.0, z=0.0, sides=24):
    """Something round along the pipe. Steps are (share of the length, radius)."""
    round_piece(p, channel, y0, y1, steps, x, z, sides=sides)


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



def stave(p, channel, a0, a1, stations, thick, n=6):
    """A curved plate along the pipe, from angle a0 to a1 in degrees. 90 is the back of the mortar and -90 its front.
    Stations are (y, radius of its outside), from the breech to the mouth. Use it in the space of the pipe."""
    turns = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    rings = []
    for y, r in stations:
        out = [(math.cos(a) * r, y, math.sin(a) * r) for a in turns]
        rings.append(out + [(math.cos(a) * (r - thick), y, math.sin(a) * (r - thick)) for a in reversed(turns)])
    p.loft(channel, FLAT, rings)


def staves(p, channel, count, wide, stations, thick, first=90, skip=()):
    """Curved plates evenly around the pipe, `wide` degrees each."""
    for i in range(count):
        if i not in skip:
            m = first + 360 * i / count
            stave(p, channel, m - wide / 2, m + wide / 2, stations, thick, max(2, int(wide / 11)))


def hub(p, style, back, x0, x1, r=2.4):
    """The round bearing on both sides that the pipe tilts on."""
    at = spot(style, back)
    for s in (1, -1):
        m = x1 - 0.55
        p.turned("Hardware", (s * x0, at.y, at.z), (s * m, at.y, at.z), [(0, r), (0.7, r), (0.95, r * 0.96), (1, r * 0.85)], 28)
        p.turned("Accent", (s * (m - 0.2), at.y, at.z), (s * x1, at.y, at.z), [(0, r * 0.54), (0.6, r * 0.54), (1, r * 0.43)], 6)


def cheeks(p, style, channel, x, outline, thick=1.1, back=8.0, r=2.4, light=None, chamfer=0.2):
    """Two side plates and the bearing between them. The outline is (to the front, up)."""
    for s in (1, -1):
        plate(p, channel, s * x, outline, thick, chamfer)
        if light:
            plate(p, "Glow", s * (x + thick - 0.15), light, 0.3, 0.04)
    hub(p, style, back, x - 2.2, 7.95, r)


def piston(p, a, b, r, at=0.55):
    """A hydraulic cylinder from a, with its bright rod up to b."""
    a, b = Vector(a), Vector(b)
    m = a.lerp(b, at)
    p.turned("Hardware", a, m, [(0, r * 0.8), (0.06, r), (0.88, r), (0.9, r * 1.18), (1, r * 1.18)], 18)
    p.turned("Detail", a.lerp(b, at - 0.05), b, [(0, r * 0.58), (1, r * 0.58)], 14)
    for c in (a, b):
        p.turned("Accent", c - Vector((r * 0.9, 0, 0)), c + Vector((r * 0.9, 0, 0)), [(0, r * 0.8), (0.2, r), (0.8, r), (1, r * 0.8)], 12)


def coil(p, a, b, r, thick, turns, channel="Hardware"):
    """A big spring from a up to b, between two plates."""
    m = along(Vector(a), Vector(b))
    n = (Vector(b) - Vector(a)).length
    points = [m @ Vector((math.cos(math.tau * i / 4) * r, math.sin(math.tau * i / 4) * r, n * i / (turns * 4))) for i in range(turns * 4 + 1)]
    p.horn(channel, points, [thick, thick], 8)
    for c, d in ((0, 0.5 / n), (1 - 0.5 / n, 1)):
        p.turned("Hardware", Vector(a).lerp(Vector(b), c), Vector(a).lerp(Vector(b), d), [(0, r + thick * 0.8), (0.3, r + thick * 1.3), (0.7, r + thick * 1.3), (1, r + thick * 0.8)], 24)


def sector(p, x, y, z, r, a0, a1, teeth, channel="Accent", thick=0.7, wide=1.0):
    """A toothed arc that tilts the pipe, standing along the gun. Angles in degrees, 0 is to the front and 90 is up."""
    points = []
    for i in range(teeth * 2 + 1):
        a, b = (math.radians(a0 + (a1 - a0) * (i + k) / (teeth * 2 + 1)) for k in (0.15, 0.85))
        h = r + (0.45 if i % 2 == 0 else 0)
        points += [(y + math.cos(a) * h, z + math.sin(a) * h), (y + math.cos(b) * h, z + math.sin(b) * h)]
    for i in range(teeth + 1):
        a = math.radians(a1 + (a0 - a1) * i / teeth)
        points.append((y + math.cos(a) * (r - wide), z + math.sin(a) * (r - wide)))
    p.slab(channel, frame((x - thick / 2, 0, 0), (0, 1, 0), (0, 0, 1)), points, thick, 0.08)


def cylinder(p, y0, y1, z, r, count, size, grade, x=0.0, plate="Primary"):
    """A turning drum along the pipe that shows its shells, between two round plates."""
    for a, b in ((y0, y0 + 1.0), (y1 - 1.0, y1)):
        ring(p, plate, a, b, [(0, r - 0.35), (0.3, r), (0.7, r), (1, r - 0.35)], x, z, sides=36)
    ring(p, "Glow" if grade >= 7 else "Hardware", y0 + 0.8, y1 - 0.8, [(0, r * 0.36), (1, r * 0.36)], x, z)
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        c, s = math.cos(a) * (r - size - 0.1), math.sin(a) * (r - size - 0.1)
        shell(p, (x + c, y0 + 0.7, z + s), (x + c, y1 + 1.4, z + s), size, grade, 18)
    ring(p, "Accent", y1 - 0.1, y1 + 0.5, [(0, r * 0.3), (0.6, r * 0.3), (1, r * 0.2)], x, z, sides=6)


def barrel(p, channel, long, r, hole, steps=None, x=0.0, sides=36, deep=6.0, y1=0.0):
    """An open pipe with a black bore. Steps are (y, radius) from the breech to the mouth."""
    tube(p, channel, -long, y1, r, z=0, x=x, steps=steps or ((-long, r),), hole=hole, deep=deep, sides=sides)
    ring(p, "Hardware", y1 - deep + 0.1, y1 - 0.35, [(0, hole + 0.06), (1, hole + 0.06), (1, hole - 0.12), (0, hole - 0.12)], x, 0, sides=sides)
    ring(p, "Hardware", y1 - deep - 0.2, y1 - deep + 0.2, [(0, hole + 0.02), (1, hole + 0.02)], x, 0, sides=sides)


def shine(p, y0, y1, r, x=0.0, sides=36):
    """A thin sleeve of light around a barrel. It is hollow, so the bore stays black."""
    ring(p, "Glow", y0, y1, [(0, r), (1, r), (1, r - 0.3), (0, r - 0.3), (0, r)], x, 0, sides=sides)


def flare(p, channel, y0, y1, r0, r1, hole0, hole1, x=0.0, sides=36, inside="Hardware"):
    """A mouth that opens like a bell. Its inside is black."""
    n = 6
    out = [(i / n, r0 + (r1 - r0) * (i / n) ** 1.8) for i in range(n + 1)]
    back = [(i / n, hole0 + (hole1 - hole0) * (i / n) ** 1.8) for i in range(n, -1, -1)]
    ring(p, channel, y0, y1, out + back + [out[0]], x, 0, sides=sides)
    ring(p, inside, y0, y1 - 0.12, [(a, h - 0.02) for a, h in back[::-1]] + [(a, h - 0.14) for a, h in back] + [(0, back[-1][1] - 0.02)], x, 0, sides=sides)


def arm(p, base, elbow, hand, grade, r=1.5, long=6.5, tilt=None):
    """A loading arm that holds the next shell over the breech."""
    p.horn("Primary", [base, elbow, hand], [1.2, 1.05, 0.7], 6, 0.8)
    p.turned("Hardware", Vector(elbow) - Vector((1.1, 0, 0)), Vector(elbow) + Vector((1.1, 0, 0)), [(0, 1.1), (0.2, 1.35), (0.8, 1.35), (1, 1.1)], 20)
    d = Vector(tilt or (0, math.sin(math.radians(28)), math.cos(math.radians(28)))).normalized()
    a, b = Vector(hand) - d * long * 0.45, Vector(hand) + d * long * 0.55
    shell(p, a, b, r, grade)
    p.turned("Hardware", a.lerp(b, 0.42), a.lerp(b, 0.52), [(0, r * 1.02), (0.2, r * 1.2), (0.8, r * 1.2), (1, r * 1.02)], 24)


def wear(p, grade):
    """Chipped paint for the lower grades."""
    if grade < 10:
        with p.group("Chips"):
            chips(p, (60, 48, 40, 30, 26, 22, 10, 8, 8)[grade - 1], 3, size=0.8)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.8)


__all__ = [
    "FLOOR", "STYLES", "arm", "barrel", "box", "cheeks", "coil", "cylinder", "flare", "frame", "hoop", "hub", "leaning", "liner",
    "piston", "plate", "ring", "sector", "shell", "shine", "spot", "start", "stave", "staves", "strut", "turntable", "wear",
]
