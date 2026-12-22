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


__all__ = ["SIZE", "case", "grenade", "hoop", "pipe", "saddle", "sleeve", "start", "tube", "wear"]
