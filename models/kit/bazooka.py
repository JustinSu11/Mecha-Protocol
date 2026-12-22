"""The splash launcher as a gunpowder cannon that a mech carries. Justin turned down the gun turrets on 2026-12-22: "Not
supposed to look like gunpowder turrets, its supposed to be gunpowder cannons or however the mech references would do grenade
launchers in their world." In those worlds that weapon is a bazooka: one big plain tube that is most of the gun, with the
grenades in a box, a drum or a cylinder on it. So here:

- the tube runs from one end to the other, or over at least two thirds of the gun. Nothing hides it
- it changes size in clear steps, and the mouth is thicker than the tube
- one feed that shows its grenades: fat rounds with a brass case and a blunt nose
- a saddle around the tube with a round bearing on both sides, which bolts to the mech. No turret, no stock and no grip

The reference of each one is in docs/models/launcher-references.md. It is 14 wide, 28 long and 14 high, with the pivot at the
origin and the muzzle in front."""

import math

from kit.kit import box, frame
from kit.scatter import case, pipe
from kit.splash import SIZE, grenade, start, wear  # noqa: F401


def tube(p, channel, y0, y1, r, z=0.0, x=0.0, steps=(), hole=None, deep=7.0, sides=36):
    """The long open tube. Steps are (y, radius) from the back to the front, on top of its own radius."""
    n = y1 - y0
    at = lambda y: (y - y0) / n  # noqa: E731
    outside = [(0, r - 0.2), (at(y0 + 0.2), r)] if not steps else []
    last = r
    for y, wide in steps:
        outside += [(at(y), last), (min(at(y + 0.25), 1), wide)] if outside else [(0, wide)]
        last = wide
    hole = hole or r * 0.74
    pipe(p, channel, y0, y1, [*outside, (at(y1 - 0.2), last), (1, last - 0.2), (1, hole), (at(y1 - deep), hole), (at(y1 - deep), 0.03)], x, z, sides=sides)


def hoop(p, channel, y0, y1, r, hole, z=0.0, x=0.0, sides=36, edge=0.2):
    """A ring around the tube."""
    n = min(edge / (y1 - y0), 0.45)
    pipe(p, channel, y0, y1, [(0, r - edge), (n, r), (1 - n, r), (1, r - edge), (1, hole), (0, hole)], x, z, sides=sides)


def saddle(p, y, z, r, long=4.4, sides=12):
    """The black clamp around the tube, and the round bearings that carry it."""
    hoop(p, "Hardware", y - long / 2, y + long / 2, r + 0.55, r - 0.4, z, sides=sides, edge=0.35)
    for s in (1, -1):
        p.turned("Hardware", (s * (r - 0.2), y, z), (s * 5.6, y, z), [(0, 1.9), (1, 1.6)], 24)
        p.turned("Hardware", (s * 5.3, y, z), (s * 6.7, y, z), [(0, 2.2), (0.15, 2.6), (0.9, 2.6), (1, 2.35)], 28)
        p.turned("Accent", (s * 6.5, y, z), (s * 7, y, z), [(0, 1.4), (0.7, 1.4), (1, 1.15)], 6)


def sleeve(p, grade, y0, y1, r, z=0.0, x=0.0, cuts=None, sides=36, glow=True):
    """Armor around the tube in pieces, with black metal or light in the seams."""
    cuts = cuts or 3
    gap = 0.18 if grade < 7 else 0.28 if grade < 10 else 0.5
    long = (y1 - y0 - gap * (cuts - 1)) / cuts
    pipe(p, "Glow" if grade >= 7 else "Hardware", y0 + 0.2, y1 - 0.2, [(0, r - 0.3), (1, r - 0.3), (1, r - 0.9), (0, r - 0.9)], x, z, sides=sides)
    for i in range(cuts):
        a = y0 + i * (long + gap)
        hoop(p, "Secondary" if grade == 1 and i == 1 else "Primary", a, a + long, r, r - 0.7, z, x, sides)


def loaded(p, grade, y, r, z=0.0, long=None):
    """The next grenade, seen in the mouth. Its nose ends at y."""
    long = long or r * 2.1
    grenade(p, (0, y - long, z), (0, y, z), r, grade, 32)
    pipe(p, "Hardware", y - long - 0.4, y - long + 0.3, [(0, r * 1.25), (1, r * 1.25)], z=z)


def drum(p, y0, y1, z, r, count, grade, x=0.0, size=None, start_at=90, plate="Primary"):
    """An open drum along the gun: two end plates, and grenades between them."""
    size = size or min(r * 0.36, r * 0.62 * math.sin(math.pi / count) * 0.97)
    for a, b, flip in ((y0, y0 + 1.2, 0), (y1 - 1.2, y1, 1)):
        pipe(p, plate, a, b, [(0, r - 0.4), (0.25, r), (0.75, r), (1, r - 0.4)], x, z, sides=36)
    pipe(p, "Glow" if grade >= 7 else "Hardware", y0 + 1, y1 - 1, [(0, r * 0.28), (1, r * 0.28)], x, z)
    for i in range(count):
        a = math.tau * i / count + math.radians(start_at)
        c, s = math.cos(a) * r * 0.64, math.sin(a) * r * 0.64
        grenade(p, (x + c, y0 + 0.9, z + s), (x + c, y1 - 0.5, z + s), size, grade)
    pipe(p, "Accent", y1 - 0.1, y1 + 0.6, [(0, r * 0.3), (0.6, r * 0.3), (1, r * 0.2)], x, z, sides=6)


def pan(p, y, z, r, count, grade, size=1.0):
    """A flat round tray on top: the grenades lie in it like the spokes of a wheel, with their cases on the outside."""
    p.turned("Primary", (0, y, z - size - 0.5), (0, y, z - size + 0.1), [(0, r - 0.6), (0.4, r), (1, r)], 40)
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        c, s = math.cos(a), math.sin(a)
        grenade(p, (c * r * 0.97, y + s * r * 0.97, z), (c * r * 0.22, y + s * r * 0.22, z), size, grade, 16)
    p.turned("Primary", (0, y, z - size), (0, y, z + size + 0.3), [(0, r * 0.36), (0.8, r * 0.36), (1, r * 0.28)], 24)
    p.turned("Glow" if grade >= 7 else "Accent", (0, y, z + size + 0.2), (0, y, z + size + 0.6), [(0, r * 0.2), (1, r * 0.16)], 6)


def wheel(p, s, x, y, z, r, grade, count=6):
    """A closed drum that stands on one side, with the cases of its grenades in the lid."""
    p.turned("Primary", (s * (x - 2.4), y, z), (s * x, y, z), [(0, r - 0.5), (0.18, r), (0.82, r), (1, r - 0.5)], 40)
    p.turned("Glow" if grade >= 7 else "Hardware", (s * (x - 1.4), y, z), (s * (x - 1.0), y, z), [(0, r + 0.06), (1, r + 0.06)], 40)
    size = r * 0.6 * math.sin(math.pi / count) * 0.8
    for i in range(count):
        a = math.tau * i / count
        at = (y + math.cos(a) * r * 0.6, z + math.sin(a) * r * 0.6)
        p.turned("Accent", (s * (x - 0.1), *at), (s * (x + 0.35), *at), [(0, size), (0.6, size), (1, size * 0.8)], 18)
    p.turned("Hardware", (s * (x - 0.1), y, z), (s * (x + 0.4), y, z), [(0, r * 0.2), (0.6, r * 0.2), (1, r * 0.14)], 6)


def tray(p, grade, x, ys, z, size=1.05, long=4.2, sides=(1, -1)):
    """Grenades that stand upright in a rack on the sides."""
    for s in sides:
        case_y0, case_y1 = ys[0] - size - 0.3, ys[-1] + size + 0.3
        for h in (z - long * 0.32, z + long * 0.02):
            p.slab("Hardware", frame((0, 0, h - 0.3), (0, 1, 0), (s, 0, 0)), box(case_y0, x - size - 0.7, case_y1, x + size * 0.55, 0.25), 0.6 * s, 0.08)
        for y in ys:
            grenade(p, (s * x, y, z - long / 2), (s * x, y, z + long / 2), size, grade)


def roof(p, grade, ys, z, size=1.05, long=6.0):
    """Grenades that lie across the top, in a cradle."""
    for s in (1, -1):
        p.slab("Hardware", frame((s * long * 0.2 - 0.3, 0, z), (0, 1, 0), (0, 0, 1)), box(ys[0] - size - 0.2, -size - 0.6, ys[-1] + size + 0.2, 0.0, 0.2), 0.6, 0.08)
    for y in ys:
        grenade(p, (-long / 2, y, z), (long / 2, y, z), size, grade)


def spine(p, y0, y1, w, low, high, channel="Primary", cuts=1, gap=0.4):
    """A beam along the top or the bottom, in pieces."""
    long = (y1 - y0 - gap * (cuts - 1)) / cuts
    for i in range(cuts):
        a = y0 + i * (long + gap)
        case(p, channel, [(a, w * 0.9, low, high), (a + long, w, low, high)], corner=0.35)


def around(count, first=0.0):
    """The angles of things that sit around the tube, as (cos, sin)."""
    return [(math.cos(math.tau * i / count + math.radians(first)), math.sin(math.tau * i / count + math.radians(first))) for i in range(count)]


def fin(p, channel, c, s, y, z, r, outline, thick):
    """A plate that stands out of the tube at one angle. The outline is (along the gun, away from the tube)."""
    p.slab(channel, frame((c * r + s * thick / 2, y, z + s * r - c * thick / 2), (0, 1, 0), (c, 0, s)), outline, thick, min(0.14, thick * 0.3))


__all__ = ["SIZE", "around", "case", "drum", "fin", "grenade", "hoop", "loaded", "pan", "pipe", "roof", "saddle", "sleeve", "spine", "start", "tray", "tube", "wear", "wheel"]
