"""The flak gun in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. What makes people see an
anti-aircraft gun and not a launcher or a shotgun is in docs/models/flak.md:

- two or four barrels side by side, with a cone at every mouth that hides the flash
- a fat spring around each barrel that takes the kick
- pointed rounds on top, in clips or drums, because it fires fast
- a big ring sight, to lead a target that flies

It hangs between two round bearings on the side of a mech. It is 12 wide, 30 long and 14 high, with the pivot at the origin
and the muzzles in front."""

import math

from mathutils import Matrix

from kit.kit import Part, box, frame
from kit.scatter import WEAR, case, flank
from kit.scatter import pipe as round_piece
from kit.shell import chips
from kit.shotgun import receiver

SIZE = (12, 30, 14)


def pipe(p, channel, y0, y1, steps, x=0.0, z=0.0, sides=24):
    """Something round along the gun. Steps are (share of the length, radius)."""
    round_piece(p, channel, y0, y1, steps, x, z, sides=sides)


def start(name):
    p = Part(name, SIZE, 7)
    p.bevel = 0.14
    return p


def bearings(p, y=-2.0, z=0.0, inner=3.2):
    """The axle with a round bearing on both sides that bolts to the mech."""
    p.turned("Hardware", (-5.2, y, z), (5.2, y, z), [(0, 1.5), (1, 1.5)], 20)
    for s in (1, -1):
        p.turned("Hardware", (s * inner, y, z), (s * 4.7, y, z), [(0, 2.5), (0.7, 2.5), (1, 2.0)], 24)
        p.turned("Hardware", (s * 4.4, y, z), (s * 5.75, y, z), [(0, 2.3), (0.15, 2.8), (0.9, 2.8), (1, 2.55)], 32)
        p.turned("Accent", (s * 5.6, y, z), (s * 6, y, z), [(0, 1.5), (0.6, 1.5), (1, 1.25)], 6)


def barrel(p, x, z, y0, y1, r, cone=1.8, long=2.6, channel="Hardware", tip="Hardware"):
    """An open barrel that ends in a cone. `cone` is how much wider its mouth is."""
    pipe(p, channel, y0, y1 - long + 0.3, [(0, r), (1, r)], x, z, sides=28)
    m = y1 - long
    big, hole = r * cone, r * 0.7
    pipe(p, tip, m, y1, [(0, r * 1.02), (0.05, r * 1.25), (0.16, r * 1.25), (0.2, r * 1.08), (0.92, big), (1, big), (1, big * 0.84), (0.3, hole), (0.3, 0.03)], x, z, sides=28)


def spring(p, x, z, y0, y1, r, turns=8, thick=0.3, channel="Detail"):
    """A coil around a barrel, between two collars."""
    points = []
    for i in range(turns * 4 + 1):
        a = math.tau * i / 4
        points.append((x + math.cos(a) * r, y0 + 0.4 + (y1 - y0 - 0.8) * i / (turns * 4), z + math.sin(a) * r))
    p.horn(channel, points, [thick] * 2, 6)
    for a, b in ((y0 - 0.3, y0 + 0.5), (y1 - 0.5, y1 + 0.3)):
        pipe(p, "Hardware", a, b, [(0, r + 0.3), (0.2, r + 0.5), (0.8, r + 0.5), (1, r + 0.3)], x, z, sides=28)


def cartridge(p, a, b, r, grade, sides=16):
    """A pointed round from a to b: a brass case with a neck, and a tip with a band."""
    p.turned("Accent", a, b, [(0, r * 0.95), (0.03, r * 1.1), (0.07, r * 1.1), (0.09, r * 0.9), (0.12, r), (0.5, r), (0.58, r * 0.74), (0.62, r * 0.74)], sides)
    p.turned("Glow" if grade >= 7 else "Hardware", a, b, [(0.61, r * 0.76), (0.67, r * 0.76)], sides)
    p.turned("Secondary", a, b, [(0.66, r * 0.72), (0.76, r * 0.66), (0.9, r * 0.36), (1, r * 0.1)], sides)


def clip(p, x, y, z, count, grade, r=0.62, long=6.2, step=1.25, channel="Hardware"):
    """Rounds that lie on top of each other in a feed, with their tips to the front."""
    high = count * step
    for s in (1, -1):
        p.slab(channel, frame((x + s * (r + 0.12) - 0.14, 0, 0), (0, 1, 0), (0, 0, 1)), [(y - long * 0.5, z - 0.6), (y - long * 0.02, z - 0.6), (y - long * 0.08, z + high - 0.7), (y - long * 0.4, z + high - 0.7)], 0.28, 0.06)
    p.slab(channel, frame((x - r - 0.2, y - long * 0.53, 0), (1, 0, 0), (0, 0, 1)), box(0, z - 0.6, 2 * r + 0.4, z + high - 0.9, 0.1), 0.35, 0.05)
    for i in range(count):
        cartridge(p, (x, y - long / 2, z + step * i + 0.2), (x, y + long / 2, z + step * i + 0.2), r, grade)


def ringsight(p, y, z, r, spokes=4, channel="Accent", x=0.0):
    """The web of rings that an anti-aircraft gunner leads a target with, on a post."""
    for size, thick in ((r, 0.17), (r * 0.62, 0.12), (r * 0.26, 0.12)):
        p.loop(channel, [(x + math.cos(math.tau * i / 32) * size, y, z + math.sin(math.tau * i / 32) * size) for i in range(32)], thick, 8)
    for i in range(spokes):
        a = math.tau * (i + 0.5) / spokes
        p.turned(channel, (x + math.cos(a) * r * 0.26, y, z + math.sin(a) * r * 0.26), (x + math.cos(a) * r, y, z + math.sin(a) * r), [(0, 0.09), (1, 0.09)], 8)


def jacket(p, channel, x, z, y0, y1, r, holes=0, rows=6, first=0.0):
    """A fat sleeve around a barrel, with round holes in it for a pierced one."""
    pipe(p, channel, y0, y1, [(0, r - 0.25), (0.05, r), (0.95, r), (1, r - 0.25)], x, z, sides=28)
    for i in range(holes):
        y = y0 + (y1 - y0) * (i + 0.7) / (holes + 0.4)
        for k in range(rows):
            a = math.radians(first) + math.tau * (k + 0.5 * (i % 2)) / rows
            c, s = math.cos(a), math.sin(a)
            p.turned("Hardware", (x + c * (r - 0.1), y, z + s * (r - 0.1)), (x + c * (r + 0.05), y, z + s * (r + 0.05)), [(0, r * 0.24), (1, r * 0.24)], 12)


def slots(p, x, z, y0, r, grade=1, count=2, channel="Hardware", band="Accent"):
    """A slotted brake that ends at the muzzle: thick rings with gaps, and a black bore."""
    y1 = 14.95
    pipe(p, channel, y0, y1, [(0, r), (0.05, r * 1.15), (0.94, r * 1.15), (1, r * 1.03), (1, r * 0.72), (0.2, r * 0.7), (0.2, 0.03)], x, z, sides=28)
    step = (y1 - y0 - 0.6) / count
    for i in range(count):
        y = y0 + 0.35 + i * step
        pipe(p, band, y, y + step * 0.42, [(0, r * 1.1), (0.2, r * 1.3), (0.8, r * 1.3), (1, r * 1.1), (0, r * 1.1)], x, z, sides=28)


def collars(p, channel, x, z, y0, y1, count, r, long=0.6, sides=28):
    """Rings around a barrel, evenly spaced."""
    for i in range(count):
        y = y0 + (y1 - y0 - long) * i / max(count - 1, 1)
        pipe(p, channel, y, y + long, [(0, r - 0.15), (0.25, r), (0.75, r), (1, r - 0.15)], x, z, sides=sides)


def bridge(p, channel, y, long, w, z=0.0, high=0.6, corner=0.4):
    """A flat clamp that holds the barrels together."""
    case(p, channel, [(y, w, z - high, z + high), (y + long, w, z - high, z + high)], corner=corner)


def shield(p, channel, y, outline, thick=0.9, light=None, lean=0.0):
    """The armor plate across the gun that the barrels stick through. The outline is (sideways, up) for the right half."""
    points = list(outline) + [(-x, z) for x, z in reversed(outline) if x]
    with p.placed(Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(lean), 4, "X")):
        p.slab(channel, frame((0, thick / 2, 0), (-1, 0, 0), (0, 0, 1)), points, thick, 0.2, both=True)
        for x0, x1, z0, z1 in light or ():
            for s in (1, -1):
                p.slab("Glow", frame((0, thick * 1.5 - 0.1, 0), (-1, 0, 0), (0, 0, 1)), box(min(s * x0, s * x1), z0, max(s * x0, s * x1), z1), 0.25, 0.04)


def drum(p, s, x0, x1, y, z, r, count=8, channel="Primary"):
    """A closed round magazine on one side, with the backs of its rounds in the lid."""
    p.turned(channel, (s * x0, y, z), (s * x1, y, z), [(0, r - 0.4), (0.12, r), (0.88, r), (1, r - 0.4)], 36)
    m = (x0 + x1) / 2
    p.turned("Hardware", (s * (m - 0.2), y, z), (s * (m + 0.2), y, z), [(0, r + 0.07), (1, r + 0.07)], 36)
    p.turned("Accent", (s * (x1 - 0.1), y, z), (s * (x1 + 0.4), y, z), [(0, r * 0.27), (0.6, r * 0.27), (1, r * 0.2)], 6)
    for i in range(count):
        a = math.tau * i / count
        at = (y + math.cos(a) * r * 0.66, z + math.sin(a) * r * 0.66)
        p.turned("Accent", (s * (x1 - 0.1), *at), (s * (x1 + 0.25), *at), [(0, r * 0.15), (0.6, r * 0.15), (1, r * 0.11)], 12)


def belt(p, path, grade, r=0.75, long=6.4, x=0.0, links=(-1.6, 0.6)):
    """Rounds across the gun on a belt that follows a path of (y, z)."""
    for y, z in path:
        cartridge(p, (x - long / 2, y, z), (x + long / 2, y, z), r, grade)
    for k in links:
        p.bent("Hardware", [(x + k, y, z) for y, z in path], [0.5] * len(path), r * 1.1, (1, 0, 0), 0.08)


def wheel(p, y, z, r, count, grade, size=0.7, x=0.0, plate="Primary"):
    """A wheel of rounds that stands along the gun. They point outward, like the rays of a sun."""
    p.turned(plate, (x - size - 0.35, y, z), (x + size + 0.35, y, z), [(0, r * 0.38), (0.15, r * 0.46), (0.85, r * 0.46), (1, r * 0.38)], 28)
    p.turned("Accent", (x - size - 0.6, y, z), (x + size + 0.6, y, z), [(0, r * 0.16), (0.2, r * 0.2), (0.8, r * 0.2), (1, r * 0.16)], 6)
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        c, s = math.cos(a), math.sin(a)
        cartridge(p, (x, y + c * r * 0.38, z + s * r * 0.38), (x, y + c * r, z + s * r), size, grade)


def tray(p, y0, count, z, grade, r=0.7, long=6.6, step=1.6, x=0.0):
    """Rounds that lie across the roof in a flat feed, between two rails."""
    y1 = y0 + (count - 1) * step
    for s in (1, -1):
        p.slab("Hardware", frame((x + s * long * 0.28 - 0.25, 0, 0), (0, 1, 0), (0, 0, 1)), box(y0 - r - 0.4, z - r - 0.7, y1 + r + 0.4, z - r * 0.2, 0.2), 0.5, 0.06)
    for i in range(count):
        y = y0 + i * step
        cartridge(p, (x - long / 2, y, z), (x + long / 2, y, z), r, grade)


def sidesaddle(p, x, ys, z, grade, r=0.62, long=5.4):
    """Rounds that stand upright on both sides of the housing."""
    for s in (1, -1):
        p.slab("Hardware", flank(s, x - 0.3, (ys[0] + ys[-1]) / 2, z), box(-(ys[-1] - ys[0]) / 2 - r - 0.3, -0.7, (ys[-1] - ys[0]) / 2 + r + 0.3, 0.7, 0.2), 0.7, 0.08)
        for y in ys:
            cartridge(p, (s * (x + r + 0.15), y, z - long / 2), (s * (x + r + 0.15), y, z + long / 2), r, grade)


def boxes(p, channel, xs, y, z, long, high, wide=1.5, lean=1.4, up=1, grade=1):
    """Curved box magazines above (up = 1) or below the housing, with a round in each mouth."""
    for x in xs:
        outline = [(y, z), (y + long, z), (y + long + lean * 0.3, z + up * high * 0.5), (y + long + lean, z + up * high), (y + lean, z + up * high), (y + lean * 0.3, z + up * high * 0.5)]
        p.slab(channel, frame((x - wide / 2, 0, 0), (0, 1, 0), (0, 0, 1)), outline if up > 0 else outline[::-1], wide, 0.14)
        for t in (0.35, 0.7):
            a, h = y + lean * t * t, z + up * high * t
            p.slab("Hardware", frame((x - wide / 2 - 0.12, 0, 0), (0, 1, 0), (0, 0, 1)), box(a - 0.1, h - 0.18, a + long + 0.1, h + 0.18), wide + 0.24, 0.05)
        if up > 0:
            cartridge(p, (x, y + lean - 0.1, z + high + 0.1), (x, y + long + lean + 0.7, z + high + 0.1), wide * 0.36, grade, 14)


def fin(p, channel, x, outline, thick=0.6, chamfer=0.14):
    """A flat plate along the gun with this (forward, up) outline, on both sides, or once in the middle at x = 0."""
    for s in (1, -1) if x else (1,):
        p.slab(channel, frame((s * x - thick / 2, 0, 0), (0, 1, 0), (0, 0, 1)), outline, thick, chamfer, both=True)


def wear(p, grade):
    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, WEAR[grade - 1], 3, size=0.7)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.7)


__all__ = [
    "barrel", "bearings", "belt", "box", "boxes", "bridge", "cartridge", "case", "clip", "collars", "drum", "fin", "flank", "frame",
    "jacket", "pipe", "receiver", "ringsight", "shield", "sidesaddle", "slots", "spring", "start", "tray", "wear", "wheel",
]
