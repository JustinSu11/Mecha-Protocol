"""Dead Stop: the second Forbidden ram plate. A clockwork behind a toothed jaw: gears that tick around a dial with a coiled spring.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/ram-clock.md). It is a showpiece: its
gears, hands and jaw have bones, which src/shared/RamClock.luau moves."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, FRONT, on
from kit.bones import lighten
from kit.kit import box
from kit.moving import Moving, gear, ring
from kit.panel import pad

GRADE = "Forbidden"
# Iron, gold for all clockwork (brass and copper are shades of it), crimson enamel, dark steel, and pale steel for small pieces.
# The gold and the iron are redder than they should look, because the blue sky of the arena takes that away again.
COLORS = ("#6b4646", "#ee8c3c", "#8c0f2e", "#2e262e", "#8a828c")
GLOW = "#ff0a5a"
SIZE = (24, 8, 16)
BRASS, COPPER = (0.8, 0.62, 0.42), (0.52, 0.24, 0.24)

# The gears: name, where, how far in front of the middle, radius, teeth, shade. The same places are in RamClock.luau.
# tests/ramClock.luau turns them by a whole tooth and checks that no two touch.
BACK_ROW, FRONT_ROW = -2.5, -1.62
GEARS = [("Main", 0, 0, BACK_ROW, 5.3, 30, BRASS), ("Left", -8.15, 0, BACK_ROW, 3.3, 18, COPPER), ("Right", 8.15, 0, BACK_ROW, 3.3, 18, COPPER)]
GEARS += [("SmallLeft", -8.15, 0, FRONT_ROW, 2.45, 16, (1, 1, 1)), ("SmallRight", 8.15, 0, FRONT_ROW, 2.45, 16, (1, 1, 1))]
CORNERS = {"TopLeft": (-5.3, 5.3), "TopRight": (5.3, 5.3), "LowLeft": (-5.3, -5.3), "LowRight": (5.3, -5.3)}
GEARS += [(name, x, y, BACK_ROW, 2.55, 14, (1, 1, 1)) for name, (x, y) in CORNERS.items()]
DIAL, JAW = -0.95, -1.0


def turned_by(x, y, teeth):
    """How far a small gear is turned, so that its teeth sit in the gaps of the big one."""
    if x == 0 and y == 0:
        return 0
    way = math.atan2(y, x)
    return way + math.pi + way * 30 / teeth + math.pi / teeth


def at(x, y, front):
    """A spot seen from the front, x to the right and y up, in Blender's axes."""
    return tuple(on(FRONT, front) @ Vector((x, y, 0)))


PLACES = {name: at(x, y, z) for name, x, y, z, *_ in GEARS}
PLACES.update({"Spring": at(0, 0, DIAL), "Hour": at(0, 0, DIAL), "Minute": at(0, 0, DIAL), "Jaw": at(0, 0, JAW)})


def arc(r, a, b, n):
    return [(r * math.cos(a + (b - a) * i / n), r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def flipped(outline):
    """The same outline upside down, still counterclockwise."""
    return [(x, -y) for x, y in reversed(outline)]


def dial(p):
    face = on(FRONT, DIAL)
    p.turned("Hardware", face @ Vector((0, 0, -0.75)), face @ Vector((0, 0, 0)), [(0, 4.5), (0.9, 4.5), (1, 4.35)], 36)
    ring(p, "Secondary", face, 4.66, 4.3, -0.5, 0.32, 40, 0.12)
    for outer, inner in ((4.22, 4.1), (3.16, 3.07)):
        ring(p, "Glow", face, outer, inner, 0, 0.07, 48, 0.02)
    for i in range(60):
        turn = face @ Matrix.Rotation(math.tau * i / 60, 4, "Z")
        wide = 0.05 if i % 5 else 0.085
        p.slab("Glow", turn, box(-wide, 3.88 if i % 5 else 3.8, wide, 4.06), 0.07, 0.015)
    # The hours are strokes, as many as on the approved dial: three at the top, then one, two, three around.
    for hour in range(12):
        turn, strokes = face @ Matrix.Rotation(-math.tau * hour / 12, 4, "Z"), 1 + hour % 3 if hour else 3
        for k in range(strokes):
            x = (k - (strokes - 1) / 2) * 0.21
            p.slab("Glow", turn, box(x - 0.05, 3.3, x + 0.05, 3.72), 0.07, 0.015)


def spring(p):
    """A flat coil of three turns."""
    face, n, wide = on(FRONT, DIAL), 66, 0.13
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a, r = t * 3 * math.tau, 0.75 + t * 2.1
        outer.append((math.cos(a) * (r + wide), math.sin(a) * (r + wide)))
        inner.append((math.cos(a) * (r - wide), math.sin(a) * (r - wide)))
    rings = [[(*inner[i], 0), (*outer[i], 0), (*outer[i], 0.1), (*inner[i], 0.1)] for i in range(n + 1)]
    p.loft("Glow", face, rings)


def hand(p, long, wide, high, turn=0.0):
    blade = [(-wide, -0.9), (wide, -0.9), (wide * 0.8, long * 0.55), (wide * 1.9, long * 0.68), (0, long), (-wide * 1.9, long * 0.68), (-wide * 0.8, long * 0.55)]
    p.slab("Secondary", on(FRONT, DIAL + high) @ Matrix.Rotation(turn, 4, "Z"), blade, 0.18, 0.05, both=True)


def jaw(p):
    """The plate that hits: two bars with a round window between them, two ends, and wedges of gold along both edges."""
    face, start, deep = on(FRONT, JAW), math.asin(3.7 / 5.35), 1.05
    window = arc(5.35, start, math.pi - start, 14)
    top = [(11.7, 2.95), (11.7, 5.2), (9.5, 7.4), (2.2, 7.4), (1.2, 6.75), (-1.2, 6.75), (-2.2, 7.4), (-9.5, 7.4), (-11.7, 5.2), (-11.7, 2.95), (-9.7, 2.95), (-8.9, 3.7)]
    top += [*reversed(window), (8.9, 3.7), (9.7, 2.95)]
    for up in (True, False):
        turned = (lambda o: o) if up else flipped
        s = 1 if up else -1
        p.slab("Primary", face, turned(top), deep, 0.16, both=True)
        p.slab("Secondary", on(FRONT, JAW + deep - 0.1), turned(arc(5.95, start - 0.08, math.pi - start + 0.08, 16) + arc(5.42, math.pi - start + 0.04, start - 0.04, 16)), 0.34, 0.08)
        p.slab("Glow", on(FRONT, JAW + deep - 0.25), turned(arc(5.42, start, math.pi - start, 16) + arc(5.26, math.pi - start, start, 16)), 0.4, 0.03)
        for x in (-7.4, 7.4):
            p.slab("Glow", face, box(x - 1.45, min(s * 3.6, s * 3.8), x + 1.45, max(s * 3.6, s * 3.8), 0.05), deep + 0.08, 0.03)
        for i in range(8):
            middle = abs(i - 3.5)
            low, high = (6.05, 7.5) if middle < 2 else (4.6, 7.25)
            x, long, half = (i - 3.5) * 2.75, (3.66, 3.52, 3.0, 2.35)[int(middle)], 1.25
            base = [(x - half, low), (x + half, low), (x + half, high), (x - half, high)]
            if middle > 3:
                base = [(x + half if (x + half) < 11 else 11.0, y) if px > x else (max(x - half, -11.0), y) for px, y in base]
            base = turned(base)
            tip = (x, s * (low + (high - low) * 0.22))
            place = on(FRONT, JAW + deep - 0.05)

            def shrunk(k):
                return [(tip[0] + (px - tip[0]) * k, tip[1] + (py - tip[1]) * k) for px, py in base]

            # A thin collar, and a blade as long and as sharp as the block allows.
            steps = [(1, 0), (1, 0.14), (0.95, 0.2), (0.97, 0.28), (0.03, long)]
            p.loft("Secondary", place, [[(*q, z) for q in shrunk(k)] for k, z in steps])
        for k in range(3):
            for x in (-1, 1):
                p.bolt(on(FRONT, JAW + deep), x * (2.9 + k * 3.0), s * (6.35 if k == 0 else 4.15), 0, 0.24)
    for x in (-1, 1):
        p.slab("Primary", face, box(min(x * 9.7, x * 11.7), -3.0, max(x * 9.7, x * 11.7), 3.0, 0.05), deep, 0.16, both=True)
        for s in (1, -1):
            plate = [(10.0, 0.25), (11.35, 0.25), (11.35, 3.3), (10.0, 4.0)]
            outline = [(x * a, s * b) for a, b in plate]
            p.slab("Accent", on(FRONT, JAW + deep - 0.02), outline if x * s > 0 else outline[::-1], 0.36, 0.1)


def build():
    p = Moving("ForbiddenRamPlate2", SIZE, PLACES, seed=5)
    pad(p, on(BACK, 4.0), 3.5, 1.0)
    # The back plate that carries every axle.
    body = [(-10.8, -4.8), (-8.7, -6.8), (8.7, -6.8), (10.8, -4.8), (10.8, 4.8), (8.7, 6.8), (-8.7, 6.8), (-10.8, 4.8)]
    p.slab("Hardware", on(FRONT, -3.5), body, 0.85, 0.18, both=True)
    p.band("Primary", on(FRONT, -3.5), body, 0.25, 0.85, 0.85, 0.16)
    for name, x, y, z, r, *_ in GEARS:
        if z == BACK_ROW:
            p.turned("Hardware", at(x, y, -2.8), at(x, y, z + 0.02), [(0, r * 0.36), (0.6, r * 0.36), (1, r * 0.3)], 12)
    for name, x, y, z, r, teeth, shade in GEARS:
        deep = 0.72 if z == BACK_ROW else 0.55
        with p.on_bone(name, shade):
            turn = 0 if z == FRONT_ROW else turned_by(x, y, teeth)
            gear(p, "Secondary", on(FRONT, z, x=x, y=y) @ Matrix.Rotation(turn, 4, "Z"), r, teeth, deep, r * 0.13 + 0.14, 6 if r > 3 else 5)
        if name != "Main":
            with p.on_bone():
                p.bolt(on(FRONT, z), x, y, deep + 0.05, r * 0.15)
    # The dial stands on the hub of the big gear, and the hands on the dial.
    dial(p)
    with p.on_bone("Spring"):
        spring(p)
    with p.on_bone("Hour"):
        hand(p, 2.4, 0.22, 0.2, -math.tau * 0.72)
    with p.on_bone("Minute"):
        hand(p, 3.6, 0.15, 0.42)
    p.turned("Secondary", at(0, 0, DIAL), at(0, 0, DIAL + 0.75), [(0, 0.5), (0.8, 0.44), (1, 0.3)], 12)
    # Four cylinders that push the jaw. Their rods move with it.
    for x in (-10.2, 10.2):
        for y in (-5.4, 5.4):
            x_in, y_in = x * 0.94, y * 0.96
            p.turned("Primary", at(x_in, y_in, -3.0), at(x_in, y_in, -1.5), [(0, 0.95), (0.06, 1.05), (0.2, 1.05), (0.26, 0.92), (0.8, 0.92), (0.86, 1.02), (0.96, 1.02), (1, 0.9)], 14)
            p.turned("Glow", at(x_in, y_in, -1.86), at(x_in, y_in, -1.72), [(0, 0.98), (1, 0.98)], 14)
            with p.on_bone("Jaw"):
                p.turned("Detail", at(x_in, y_in, -2.4), at(x_in, y_in, JAW + 0.2), [(0, 0.5), (0.85, 0.5), (0.86, 0.7), (1, 0.7)], 10)
    with p.on_bone("Jaw"):
        jaw(p)
    return p


def light(objects):
    """What every mech carries. Nothing of it turns on a wall, so each channel stays one piece."""
    for o in objects:
        o.vertex_groups.clear()
    made = lighten(objects, {"Primary": 1500, "Secondary": 7000, "Accent": 200, "Hardware": 1000, "Glow": 2600, "Detail": 900})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(30))
    return made
