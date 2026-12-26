"""The small things that people left in the arena: houses, buses, boats, tanks, cranes and trains. None of them is higher than
the hip of a mech of normal size, 17 meters, and only thin masts go up to 28. Justin on 2026-12-24: "pilots should feel that
their mechs are larger than life ... those things should feel like it would be crushed by our mechs".

Each is a mesh that the arena uses many times, so a hundred houses cost as much memory as one. They stand on their own, so a
mech can step on a single one. All are drawn in meters, stand on z = 0 and look along +X. The paint "any" is the one that
each copy brings along.
"""

import itertools
import math

from draw import (
    BOX,
    CELLS,
    FREIGHT,
    METER,
    Wreck,
    car,
    container,
    door,
    lamp,
    move,
    rail,
    round_rail,
    spiral,
    stack,
    stair,
    stair_tower,
    turn,
    wheels,
)
from mathutils import Matrix, Vector, noise  # draw.py has loaded Blender, which brings it along
from rocks import outside_foot

# A mech that stepped on something left this much of its height, and pushed it apart a little.
FLAT = Matrix.Diagonal((1.12, 1.12, 0.13, 1))


def window(w, frame, wide=1.3, high=1.3):
    """One of the nine windows of the house front on the sheet, on a wall that faces -Y."""
    column, row = CELLS["facade"]
    i, j = w.random.randrange(3), w.random.randrange(3)
    u, v = (column + (i + 0.23) / 3) / 4, (3 - row + (j + 0.24) / 3) / 4
    x = wide / 2
    points = [frame @ Vector(p) for p in ((-x, -0.05, 0), (x, -0.05, 0), (x, -0.05, high), (-x, -0.05, high))]
    w.piece("bone", points, (u, v, u + 0.55 / 12, v + 0.52 / 12))


def windows(w, long, wide, z, every=2.6, ends=True):
    """A row of windows along both sides of a house, and on its ends."""
    count = int((long - 1) // every)
    for side in (0, 180):
        for i in range(count):
            window(w, turn(side) @ move((i - (count - 1) / 2) * every, -wide / 2, z))
    for side in (90, 270) if ends else ():
        for i in (-1, 1) if wide > 6 else (0,):
            window(w, turn(side) @ move(i * wide * 0.24, -long / 2, z))


def gable(w, long, wide, low, high, paint="any", over=0.5, ends="bone"):
    """A roof with two slopes along X, and the walls under its ends."""
    x, y = long / 2, wide / 2
    top = low + high
    down = high * over / y  # the slopes go on past the walls
    for side in (-1, 1):
        a = [(-x - over, -y - over, low - down), (x + over, -y - over, low - down), (x + over, 0, top), (-x - over, 0, top)]
        lower = [(px, py, pz - 0.2) for px, py, pz in a]
        flip = turn(0 if side < 0 else 180)
        w.face(paint, "ribbed", [flip @ Vector(p) for p in a])
        w.face("slate", "steel", [flip @ Vector(p) for p in reversed(lower)])
        w.face("slate", "steel", [flip @ Vector(p) for p in (lower[0], lower[1], a[1], a[0])])
        end = turn(90 if side < 0 else 270)
        w.face(ends, "concrete", [end @ Vector(p) for p in ((-y, -x, low), (y, -x, low), (0.01, -x, top), (-0.01, -x, top))])


def walls(w, long, wide, high, paint="bone", kind="concrete"):
    w.box(paint, kind, (long, wide, high), move(0, 0, high / 2), bare="bt")


def skirt(w, long, wide, low=0.6, high=1.4):
    """The dirt that rain and wind threw against the foot of the four walls, with a torn upper edge. Without it a house looks set
    on the ground a moment ago."""
    for side, run, off in ((0, long, wide / 2), (180, long, wide / 2), (90, wide, long / 2), (270, wide, long / 2)):
        count = max(2, round(run / 1.8))
        tops = [w.random.uniform(low, high) for _ in range(count + 1)]
        for i in range(count):
            x0, x1, y = -run / 2 + run * i / count, -run / 2 + run * (i + 1) / count, -off - 0.07
            four = ((x0, y, 0), (x1, y, 0), (x1, y, tops[i + 1]), (x0, y, tops[i]))
            w.face("old_ochre", "concrete", [turn(side) @ Vector(q) for q in four])


def cottage(w, roof="slate", chimney=2.4):
    walls(w, 9, 7, 3.2, "any")
    skirt(w, 9, 7, 0.4, 1.1)
    windows(w, 9, 7, 1.1)
    gable(w, 9, 7, 3.2, 3, roof, ends="any")
    if chimney:
        w.box("red", "concrete", (0.9, 0.9, 3), move(chimney, 1.2, 5.6))
    door(w, move(0.6, -3.5) @ turn(-90))
    w.box("slate", "steel", (3, 1.8, 0.15), move(0.6, -4.4, 2.7))


def cottage2(w):
    """With a green roof, its chimney at the other end, and a shed."""
    cottage(w, "old_sage", -2.8)
    shed(w, 4.5, 0.4, 3.4, 4.6, 2.3, "rusted")


def cottage3(w):
    """With a brown roof and no chimney."""
    cottage(w, "rusted", None)


def shed(w, x, y, long, wide, high, roof):
    """Boards against the end of a house, under a roof that leans on it."""
    w.box("bone", "corrugated", (long, wide, high), move(x + long / 2, y, high / 2), bare="b")
    w.box(roof, "ribbed", (long + 0.7, wide + 0.6, 0.18), move(x + long / 2 + 0.2, y, high + 0.4) @ turn(13, "Y"))


def house(w, roof="red", chimney=-3):
    walls(w, 11, 8, 6, "any")
    skirt(w, 11, 8)
    windows(w, 11, 8, 0.9)
    windows(w, 11, 8, 3.8)
    gable(w, 11, 8, 6, 3.4, roof, ends="any")
    if chimney:
        w.box("red", "concrete", (1, 1, 3.4), move(chimney, -1.4, 8.6))
    door(w, move(0, -4) @ turn(-90))


def house2(w):
    """With a yellow roof, its chimney at the other end, and a shed."""
    house(w, "old_ochre", 3.4)
    shed(w, 5.5, 1.0, 3.6, 5.2, 2.6, "slate")


def house3(w):
    """With a gray roof and a hole in it, where the beams show."""
    house(w, "slate", None)
    w.box("dark", "machine", (2.6, 0.12, 1.9), move(-2.4, -2.6, 7.35) @ turn(40, "X"))
    for x in (-3.3, -2.4, -1.5):
        w.box("rusted", "steel", (0.16, 0.2, 2.1), move(x, -2.72, 7.4) @ turn(-49.6, "X"))


def ruin(w):
    """A house that a mech broke: stumps of its walls, its roof on top of them in two pieces, and the bricks around it."""
    pick = w.random
    for turned, long, off in ((0, 11, 4), (180, 11, 4), (90, 8, 5.5), (270, 8, 5.5)):
        count = 4 if long > 8 else 3
        for i in range(count):
            high = pick.choice((0.5, 1.1, 1.8, 2.7, 3.6))
            here = turn(turned) @ move((i - (count - 1) / 2) * long / count, -off, high / 2)
            w.box("any", "concrete", (long / count, 0.4, high), here, (pick.uniform(0.55, 1), 1), (pick.uniform(-0.5, 0.5), 0), bare="b")
    for x, y, z, t, a, b, size in ((-1.8, -0.8, 1.7, 14, 17, 9, (7.4, 5, 0.25)), (3, 1.6, 1.3, -28, -13, -16, (5.6, 4.6, 0.25))):
        w.box("red", "ribbed", size, move(x, y, z) @ turn(t) @ turn(a, "X") @ turn(b, "Y"))
    for i in range(5):  # beams of the roof
        at = move(pick.uniform(-4, 4), pick.uniform(-3, 3), 1.2) @ turn(pick.uniform(0, 180)) @ turn(pick.uniform(-30, 30), "Y")
        w.box("slate", "steel", (pick.uniform(3, 5.5), 0.25, 0.25), at)
    for i in range(16):
        a, far = pick.uniform(0, 6.28), pick.uniform(3, 8)
        size = pick.uniform(0.4, 1.1)
        at = (
            move(math.cos(a) * far * 1.1, math.sin(a) * far * 0.9, size * 0.2)
            @ turn(pick.uniform(0, 90))
            @ turn(pick.uniform(-30, 30), "X")
        )
        w.box("any" if i % 3 else "red", "concrete", (size * 1.6, size, size * 0.8), at, bare="b")


def flats(w):
    """Three floors with a flat roof, the largest house in a town."""
    w.box("bone", "front", (24, 10, 11), move(0, 0, 5.5), bare="bt", ends="concrete")
    w.box("any", "ribbed", (24.6, 10.6, 0.7), move(0, 0, 11.2))
    skirt(w, 24, 10)
    for x in (-8, 0, 8):
        door(w, move(x, -5) @ turn(-90), "slate", 1.6, 2.4)
        w.box("slate", "machine", (2, 1.6, 1.3), move(x + 2, 1.5, 12.1))


def flats_torn(w):
    """The same house after a mech brushed it: the corner at +x and -y is torn off over two floors, so its rooms stand open."""
    dice = w.random
    w.box("bone", "front", (17, 10, 11), move(-3.5, 0, 5.5), bare="bt", ends="concrete")
    w.box("bone", "front", (7, 5, 11), move(8.5, 2.5, 5.5), bare="bt", ends="concrete")
    w.box("bone", "front", (7, 5, 3.7), move(8.5, -2.5, 1.85), bare="b", ends="concrete")
    w.box("any", "ribbed", (17.6, 10.6, 0.7), move(-3.5, 0, 11.2))
    w.box("any", "ribbed", (7.4, 5.4, 0.7), move(8.6, 2.6, 11.2))
    w.box("any", "ribbed", (6.4, 4.2, 0.2), move(9.4, -3.6, 7.9) @ turn(-38, "X") @ turn(14, "Y"))  # its roof hangs down
    for z in (7.3, 10.6):  # what is left of the floors, and the walls between the rooms
        for x, y, long, wide in ((6.6, -1.2, 3.2, 2.4), (5.9, -3.2, 1.8, 2.2), (9.8, -0.7, 3.4, 1.4)):
            w.box("bone", "concrete", (long, wide, 0.3), move(x, y, z) @ turn(dice.uniform(-9, 9), "X"))
        w.box("plaster", "concrete", (0.25, 3.4, 2.6), move(8.4, -1.6, z - 1.9), (1, 0.5))
        for _ in range(7):
            x, y = (
                (dice.uniform(5.2, 11), dice.uniform(-2.6, -1.4))
                if dice.random() < 0.5
                else (dice.uniform(5.2, 7.5), dice.uniform(-4.4, -2))
            )
            w.bar("slate", "steel", (x, y, z), (x + dice.uniform(0, 0.9), y - dice.uniform(0.7, 1.7), z - dice.uniform(-0.3, 0.8)), 0.09)
    for i in range(11):  # broken edges of the walls
        z = 3.9 + i * 0.66
        w.box("bone", "concrete", (dice.uniform(0.4, 1.5), 0.32, 0.72), move(5.3 + dice.uniform(0, 0.5), -4.83, z), (0.7, 1))
        w.box("bone", "concrete", (0.32, dice.uniform(0.4, 1.5), 0.72), move(11.83, -0.3 - dice.uniform(0, 0.5), z), (1, 0.7))
    for _ in range(26):  # rubble on the ground floor and in front of it
        s, x, y = dice.uniform(0.35, 1.4), dice.uniform(3, 17), dice.uniform(-13, -5.6)
        w.box(
            "bone",
            dice.choice(("slab", "concrete")),
            (s * 1.5, s, s * 0.6),
            move(x, y, s * 0.2) @ turn(dice.uniform(0, 180)) @ turn(dice.uniform(-25, 25), "Y"),
            bare="b",
        )
    for x in (-8, 0):
        door(w, move(x, -5) @ turn(-90), "slate", 1.6, 2.4)
        w.box("slate", "machine", (2, 1.6, 1.3), move(x + 2, 1.5, 12.1))


def church(w):
    walls(w, 20, 9, 6)
    skirt(w, 20, 9)
    for side in (0, 180):
        for i in range(5):
            w.box("slate", "machine", (1.1, 0.12, 3.4), turn(side) @ move(-7 + i * 3.4, -4.5, 3.2))
    gable(w, 20, 9, 6, 5)
    here = move(-12, 0)
    w.box("bone", "concrete", (5.4, 5.4, 15), here @ move(0, 0, 7.5), bare="b")
    for side in range(4):
        w.box("slate", "machine", (1.6, 0.12, 2.4), here @ turn(side * 90) @ move(0, -2.7, 12.4))
    w.box("any", "ribbed", (6, 6, 10), here @ move(0, 0, 20), (0.02, 0.02), bare="b")
    w.bar("ochre", "calm", (-12, 0, 24.6), (-12, 0, 27), 0.2)
    w.bar("ochre", "calm", (-12, -0.6, 26.2), (-12, 0.6, 26.2), 0.2)
    door(w, here @ move(-2.7) @ turn(180), "red", 2, 3)


def shop(w):
    walls(w, 15, 11, 4.2)
    skirt(w, 15, 11)
    w.box("any", "ribbed", (15.6, 11.6, 0.6), move(0, 0, 4.4))
    w.box("slate", "machine", (12, 0.12, 2.2), move(0, -5.5, 1.5))
    w.box("any", "calm", (9, 0.3, 1.8), move(0, -5.8, 5.6))
    door(w, move(5, -5.6) @ turn(-90))


def pumps(w):
    """The roof of a filling station with its pumps."""
    w.box("any", "calm", (15, 8.4, 0.9), move(0, 0, 5.4), cut=0.06)
    w.box("ochre", "hazard", (15.1, 8.5, 0.25), move(0, 0, 4.95))
    for x in (-5, 5):
        w.box("bone", "calm", (0.5, 0.5, 5), move(x, 0, 2.5))
        w.box("bone", "concrete", (3.4, 1.4, 0.3), move(x, 0, 0.15))
        for y in (-0.9, 0.9):
            w.box("red", "calm", (0.8, 0.5, 1.7), move(x + y, 0, 1.1))
    w.bar("slate", "steel", (9.5, 0, 0), (9.5, 0, 9), 0.4)
    w.box("any", "code", (0.4, 3.4, 3.4), move(9.5, 0, 9.4))


def barn(w):
    walls(w, 18, 11, 5, "any", "ribbed")
    skirt(w, 18, 11)
    gable(w, 18, 11, 5, 3.6, "slate")
    w.box("bone", "ribbed", (0.2, 4.6, 4.4), move(9.05, 0, 2.2))
    w.box("bone", "ribbed", (0.2, 4.6, 4.4), move(-9.05, 0, 2.2))


def hall(w):
    """A workshop of 32 meters, as high as a mech's hip."""
    walls(w, 32, 15, 9, "any", "ribbed")
    gable(w, 32, 15, 9, 3.4, "slate")
    hall_dressing(w)


def hall_dressing(w, gone=()):
    """What a hall that was worked in has: a band of dirt at its foot, windows with panes knocked out, pipes down and along the
    wall, fans on the roof. `gone` leaves out bays of the long sides as (side, number)."""
    skirt(w, 32, 15, 0.7, 1.4)
    for side in (0, 180):
        for i in range(5):
            if (side, i) in gone:
                continue
            here = turn(side) @ move(-12.4 + i * 6.2, -7.5, 6)
            w.box("slate", "machine", (4.4, 0.14, 1.6), here)
            for x in (-2.2, -0.75, 0.75, 2.2):  # the frame stands out, so each pane has a shadow
                w.box("bone", "steel", (0.16, 0.3, 1.7), here @ move(x, -0.08, 0))
            for z in (-0.85, 0.85):
                w.box("bone", "steel", (4.6, 0.36, 0.18), here @ move(0, -0.1, z))
            if w.random.random() < 0.55:  # a pane that hangs out of its frame
                w.box("faded", "steel", (1.3, 0.08, 1.4), here @ move(w.random.choice((-1.45, 0, 1.45)), -0.35, -0.3) @ turn(28, "X"))
        for x in (-15.3, -3.1, 9.3):
            w.rod("rusted", turn(side) @ Vector((x, -7.8, 0)), turn(side) @ Vector((x, -7.8, 9.2)), 0.45)
        w.box("ochre", "ribbed", (0.3, 6.4, 6), turn(side) @ move(16.05, 0, 3), bare="b")
        w.box("ochre", "hazard", (0.4, 7, 0.8), turn(side) @ move(16.1, 0, 6.4))
    w.tube("rusted", "calm", [(0.42, -15), (0.42, 15)], move(0, -8.2, 3.6) @ turn(90, "Y"), 2, 4, caps="steel")
    for x in (-13, -5, 3, 11):
        w.box("slate", "steel", (0.3, 1.0, 0.3), move(x, -7.8, 3.6))
    door(w, move(5 if not gone else -12, -7.5) @ turn(-90))
    w.box("slate", "machine", (4, 3, 1.8), move(-7, 2, 12.4))
    for x in (-11, -1, 8):  # fans along the ridge
        w.tube("bone", "calm", [(0.8, 12), (0.8, 13.2), (1.3, 13.4), (0.2, 14.1)], move(x), 2, 4)


def hall_torn(w):
    """A hall with one bay torn open: its frame stands bare, its sheets hang out and machines show inside."""
    w.box("any", "ribbed", (20, 15, 9), move(-6, 0, 4.5), bare="bt")
    w.box("any", "ribbed", (4, 15, 9), move(14, 0, 4.5), bare="bt")
    w.box("any", "ribbed", (8, 0.4, 9), move(8, 7.3, 4.5), bare="b")
    w.box("slate", "machine", (8, 14, 0.3), move(8, 0, 0.3), bare="b")
    gable(w, 32, 15, 9, 3.4, "slate")
    hall_dressing(w, gone=((0, 3), (0, 4)))
    for x in (4, 8, 12):
        w.box("rusted", "steel", (0.45, 0.45, 9), move(x, -7.4, 4.5), bare="b")
        w.bar("rusted", "steel", (x, -7.4, 9), (x, 0, 12.2), 0.35)
    for z in (4.5, 9):
        w.bar("rusted", "steel", (4, -7.4, z), (12, -7.4, z), 0.35)
    for x, z, t, lean in ((5.2, 6.4, 8, 34), (10.6, 3.1, -14, 62), (8.4, 1.0, 40, 84)):
        w.box("any", "ribbed", (3.2, 0.18, 4.6), move(x, -8.6, z) @ turn(t, "Y") @ turn(lean, "X"))
    for x, y, long, high, paint in ((6, -2, 3, 3.6, "ochre"), (10, 0, 2.6, 5.2, "red"), (8.5, -5, 3.6, 2, "bone")):
        w.box(paint, "vents", (long, 2.4, high), move(x, y, high / 2 + 0.4), (0.9, 0.9), cut=0.1)
    for i in range(14):
        size = w.random.uniform(0.4, 1.5)
        at = move(w.random.uniform(3, 14), w.random.uniform(-12, -7.5), size * 0.25) @ turn(w.random.uniform(0, 180))
        w.box("any" if i % 2 else "rusted", "calm", (size * 1.7, size, size * 0.4), at @ turn(w.random.uniform(-25, 25), "Y"), bare="b")


def watertower(w):
    for a in range(4):
        x, y = math.cos(a * math.pi / 2 + 0.8), math.sin(a * math.pi / 2 + 0.8)
        w.bar("slate", "steel", (x * 4, y * 4, 0), (x * 2.6, y * 2.6, 12), 0.35)
        q = (math.cos(a * math.pi / 2 + 2.37), math.sin(a * math.pi / 2 + 2.37))
        w.bar("slate", "steel", (x * 3.6, y * 3.6, 3.4), (q[0] * 3.1, q[1] * 3.1, 7.6), 0.18)
        w.bar("slate", "steel", (x * 3.1, y * 3.1, 7.6), (q[0] * 3.1, q[1] * 3.1, 7.6), 0.18)
    w.tube("any", "calm", [(0.7, 10.8), (3.4, 12), (3.4, 16.2), (0.2, 17.8)], Matrix(), 6, 3)
    round_rail(w, "ochre", 3.9, 12)
    w.tube("slate", "steel", [(3.4, 11.95), (4, 11.95), (4, 12.05), (3.4, 12.05)], Matrix(), 6, 2)
    w.rod("slate", (0, 0, 0), (0, 0, 11), 0.5)


def silo(w):
    w.tube("any", "ribbed", [(2.7, 0), (2.7, 11), (1.4, 12.6), (0.2, 13)], Matrix(), 4, 5)
    w.tube("slate", "steel", [(2.75, 3.6), (2.85, 3.7), (2.85, 4), (2.75, 4.1)], Matrix(), 4, 5)
    w.tube("slate", "steel", [(2.75, 7.6), (2.85, 7.7), (2.85, 8), (2.75, 8.1)], Matrix(), 4, 5)
    w.box("slate", "steel", (0.5, 0.7, 12.6), move(2.9, 0, 6.3))


def grimed(w, radius, high, first=0.0, last=2 * math.pi):
    """The lowest sixth of a round wall, dirty, with rust that came up in patches."""
    count = max(8, round((last - first) * radius / 2.4))
    at = lambda i, z, out: Vector(
        (math.cos(first + (last - first) * i / count) * out, math.sin(first + (last - first) * i / count) * out, z)
    )
    tops = [high * w.random.uniform(0.82, 1.08) for _ in range(count + 1)]
    tops[-1] = tops[0]
    for i in range(count):
        out = radius + 0.07
        w.face("old_slate", "concrete", [at(i, 0, out), at(i + 1, 0, out), at(i + 1, tops[i + 1], out), at(i, tops[i], out)])
        if w.random.random() < 0.4:
            out, z = radius + 0.1, tops[i] * w.random.uniform(0.3, 0.8)
            w.face("rusted", "rust", [at(i, 0, out), at(i + 1, 0, out), at(i + 0.8, z, out), at(i + 0.2, z * 1.2, out)])


def runs(w, radius, top, long, count, first=0.0, last=2 * math.pi):
    """Rust that ran down from the rim: groups of thin streaks of uneven length, or they look like painted teeth. `long` is
    the shortest and the longest of them."""
    for k in range(count):
        a = first + (last - first) * (k + w.random.uniform(0.15, 0.85)) / count
        at = lambda off, z, a=a: Vector((math.cos(a + off / radius) * (radius + 0.09), math.sin(a + off / radius) * (radius + 0.09), z))
        off, far = 0.0, w.random.uniform(*long)
        for _ in range(w.random.choice((2, 3, 3))):
            wide, reach = w.random.uniform(0.35, 0.85), far * w.random.uniform(0.55, 1)
            mid = top - reach * 0.55
            w.face("rusted", "rust", [at(off, mid), at(off + wide * 0.7, mid), at(off + wide, top), at(off - 0.1, top)])
            w.face(
                "rusted",
                "rust",
                [at(off + wide * 0.3, top - reach), at(off + wide * 0.45, top - reach), at(off + wide * 0.7, mid), at(off, mid)],
            )
            off += wide + w.random.uniform(0.05, 0.25)


def patches(w, radius, count):
    """Plates that were welded on over holes, and wedges of rust on the roof."""
    for k in range(count):
        a, wide = w.random.uniform(0, 6.28), w.random.uniform(1.6, 3.2) / radius
        low = w.random.choice((3.1, 5.7))
        at = lambda b, z, out: Vector((math.cos(b) * out, math.sin(b) * out, z))
        out = radius + 0.08
        half = [at(a, low, out), at(a + wide / 2, low, out), at(a + wide / 2, low + 2.1, out), at(a, low + 2.1, out)]
        other = [at(a + wide / 2, low, out), at(a + wide, low, out), at(a + wide, low + 2.1, out), at(a + wide / 2, low + 2.1, out)]
        for four in (half, other):
            w.face("rusted" if k % 2 else "old_slate", "patched", four)
        b = a + 1.7  # the roof: a cone from 8.6 at its edge to 9.9 in its middle
        roof = lambda c, r, at=at: at(c, 8.68 + 1.3 * (1 - (r - 0.3) / 8.5), r)
        w.face("rusted", "rust", [roof(b, 8.2), roof(b + 0.3, 8.2), roof(b + 0.22, 3.5), roof(b + 0.1, 3.5)])


def rings(w, radius, heights):
    """The seams of a wall of steel plates, as ledges that throw a shadow."""
    for z in heights:
        w.tube(
            "any", "calm", [(radius, z - 0.22), (radius + 0.28, z - 0.08), (radius + 0.28, z + 0.08), (radius, z + 0.12)], Matrix(), 5, 4
        )


def roof_rail(w, radius, z, count, first=0.0, last=2 * math.pi):
    """A railing that is thick enough to be seen from a mech."""
    spots = [
        Vector((math.cos(a) * radius, math.sin(a) * radius, z)) for a in (first + (last - first) * i / count for i in range(count + 1))
    ]
    for p, q in itertools.pairwise(spots):
        w.rod("ochre", p, p + Vector((0, 0, 1.2)), 0.26)
        w.rod("ochre", p + Vector((0, 0, 1.2)), q + Vector((0, 0, 1.2)), 0.24)


def cage_ladder(w, radius, high, angle):
    """A ladder straight up the wall, in a cage."""
    here = turn(angle)
    for y in (-0.45, 0.45):
        w.rod("ochre", here @ Vector((radius + 0.45, y, 0)), here @ Vector((radius + 0.45, y, high + 1.2)), 0.2)
    for i in range(int(high / 0.8)):
        w.rod("ochre", here @ Vector((radius + 0.45, -0.45, 0.6 + i * 0.8)), here @ Vector((radius + 0.45, 0.45, 0.6 + i * 0.8)), 0.1)
    z = 2.6
    while z < high + 1:
        hoop = [here @ Vector((radius + x, y, z)) for x, y in ((0.3, -0.75), (1.35, -0.6), (1.65, 0), (1.35, 0.6), (0.3, 0.75))]
        for p, q in itertools.pairwise(hoop):
            w.rod("ochre", p, q, 0.14)
        z += 1.9


def valve(w, radius, angle):
    """A pipe out of the foot of a tank, with its wheel, on its way down into the ground."""
    here = turn(angle)
    at = lambda x, y, z: here @ Vector((radius + x, y, z))
    w.pipe("slate", "steel", at(0, 0, 0.9), at(2.6, 0, 0.9), 0.4, 2, 4)
    w.pipe("slate", "steel", at(2.6, 0, 1.0), at(2.6, 0, -0.2), 0.4, 2, 4)
    w.box("red", "calm", (0.9, 1.0, 1.1), here @ move(radius + 1.5, 0, 0.9), (0.85, 0.85), cut=0.1)
    w.rod("slate", at(1.5, 0, 1.3), at(1.5, 0, 2.1), 0.12)
    w.tube("red", "calm", [(0.7, 2.05), (0.85, 2.15), (0.7, 2.25), (0.55, 2.15), (0.7, 2.05)], here @ move(radius + 1.5, 0), 2, 4)


def footing(w, radius):
    w.tube("bone", "concrete", [(radius + 0.65, 0), (radius + 0.6, 0.35), (radius, 0.45)], Matrix(), 5, 4)


def tank(w):
    """A flat tank for oil with its stair. A mech could stand on it like on a tin can."""
    footing(w, 9)
    w.tube("any", "calm", [(9, 0), (9, 8.4), (8.8, 8.6)], Matrix(), 5, 6)
    w.tube("any", "skin", [(8.8, 8.6), (0.3, 9.9)], Matrix(), 5, 6)
    w.tube("slate", "steel", [(9.02, 7.9), (9.4, 8.0), (9.4, 8.35), (9.02, 8.45)], Matrix(), 5, 6)
    rings(w, 9, (2.9, 5.5))
    grimed(w, 9, 1.7)
    runs(w, 9, 7.9, (3.5, 6.8), 9)
    spiral(w, "ochre", 9, 0, 8.4)
    roof_rail(w, 9.15, 8.45, 14)
    patches(w, 9, 4)
    cage_ladder(w, 9, 8.6, 200)
    valve(w, 9, 330)
    w.tube("slate", "steel", [(1.3, 9.6), (1.3, 10.4), (0.2, 10.7)], Matrix(), 2, 4)


def tank_sunk(w):
    """One whose floating roof broke through and hangs askew deep inside, over what was left in it."""
    footing(w, 9)
    w.tube("any", "calm", [(9, 0), (9, 8.4)], Matrix(), 5, 6)
    w.tube("rusted", "rust", [(8.6, 1), (8.6, 8.4)], Matrix(), 5, 6, inside=True)
    w.tube("slate", "steel", [(8.6, 8.4), (9.0, 8.65), (9.4, 8.35), (9.0, 8.0)], Matrix(), 5, 6)
    w.tube("old_slate", "calm", [(8.6, 1.4), (0.2, 1.4)], Matrix(), 5, 6)
    lies = move(0.2, 0, 3.6) @ turn(11, "X") @ turn(-6, "Y")
    w.tube("any", "skin", [(8.3, 0), (8.3, 0.5), (0.3, 0.9)], lies, 5, 4)
    for k in range(6):  # its ribs
        a = math.pi * k / 3
        w.bar("slate", "steel", lies @ Vector((0, 0, 1.05)), lies @ Vector((math.cos(a) * 8, math.sin(a) * 8, 0.72)), 0.35)
    rings(w, 9, (2.9, 5.5))
    grimed(w, 9, 1.7)
    runs(w, 9, 8.0, (4, 7), 11)
    spiral(w, "ochre", 9, 0, 8.4)
    roof_rail(w, 9.15, 8.45, 12, 1.2, 5.6)
    patches(w, 9, 3)
    valve(w, 9, 330)


def tank_torn(w):
    """One that a mech ripped open from the rim down."""
    footing(w, 9)
    levels = (0, 2.2, 3.6, 5.0, 6.4, 7.4, 8.4)
    depth = (0, 1, 3, 4, 5, 5, 4, 2, 3, 1, 0)  # how many rows are gone, around the tear

    def keep(a, j):
        k = int((a / (2 * math.pi) * 30) % 30)
        return k >= len(depth) or j < 6 - depth[k]

    shell = [(9, z) for z in levels]
    w.tube("any", "calm", shell, Matrix(), 5, 6, keep=keep)
    w.tube("rusted", "rust", [(8.7, z) for z in levels], Matrix(), 5, 6, keep=keep, inside=True)
    w.tube("old_slate", "calm", [(8.7, 0.6), (0.2, 0.9)], Matrix(), 5, 6)
    for k, deep in enumerate(depth[1:-1], 1):
        a = 2 * math.pi * (k + 0.5) / 30
        z = levels[6 - deep]
        lies = turn(math.degrees(a)) @ move(9.1, 0, z) @ turn(35 + k * 17 % 40, "Y")
        w.box("rusted" if k % 3 == 0 else "any", "steel", (0.18, 1.7, 1.4 + k * 7 % 3 * 0.7), lies @ move(0, 0, 0.7), (1, 0.4))
        w.bar("slate", "steel", (math.cos(a) * 8.8, math.sin(a) * 8.8, z), (math.cos(a) * 5, math.sin(a) * 5, 1), 0.3)
    w.box("any", "calm", (6, 4.5, 0.25), move(12.6, 4.5, 0.6) @ turn(35) @ turn(-9, "Y"))
    rings(w, 9, (2.2,))
    grimed(w, 9, 1.7)
    runs(w, 9, 5.0, (2.5, 4.5), 8, 2.4, 6.1)
    roof_rail(w, 9.0, 8.4, 14, 2.5, 6.1)
    cage_ladder(w, 9, 8.4, 200)
    valve(w, 9, 75)


def tall_tank(w):
    footing(w, 3.6)
    w.tube("any", "calm", [(3.6, 0), (3.6, 11), (2.4, 12.2), (0.2, 12.6)], Matrix(), 3, 6)
    rings(w, 3.6, (3.6, 7.3, 10.8))
    grimed(w, 3.6, 2.2)
    runs(w, 3.6, 10.6, (4.5, 7.5), 5)
    spiral(w, "ochre", 3.6, 0, 11)
    roof_rail(w, 3.5, 11.1, 7)
    valve(w, 3.6, 300)


def ball(w):
    """A gas tank on legs."""
    rings = [(5 * math.cos(a), 6.6 + 5 * math.sin(a)) for a in (k * math.pi / 8 - math.pi / 2 for k in range(9))]
    rings[0], rings[-1] = (0.2, rings[0][1]), (0.2, rings[-1][1])
    w.tube("any", "calm", rings, Matrix(), 5, 3)
    for k in range(7):
        a = 2 * math.pi * k / 7
        w.bar("slate", "steel", (math.cos(a) * 4.9, math.sin(a) * 4.9, 0), (math.cos(a) * 4.7, math.sin(a) * 4.7, 6.6), 0.42)
    roof_rail(w, 1.6, 11.3, 6)
    w.tube("slate", "steel", [(4.95, 6.3), (5.3, 6.5), (5.3, 6.7), (4.95, 6.9)], Matrix(), 5, 3)
    w.pipe("slate", "steel", (0, 0, 1.6), (0, 0, 0), 0.5, 2, 4)
    valve(w, -0.4, 90)
    stair(w, "ochre", (9.5, 0, 0), (4.6, 0, 6), wide=1)


# The paints of the containers in a stack, row by row from the ground up. "any" is the color that the stack is given where it stands. No
# two that touch are alike, and one in three is without letters: its paint has a dash in front.
CANS = (
    (("teal", "any", "-slate"), ("ochre", "-bone")),
    (("-red", "ochre", "any"), ("slate", "teal")),
    (("any", "-bone", "red"), ("-orange", "slate")),
)
CANS_LOW = ((("-bone",), ("ochre",)), (("red",), ("-slate",)))
CANS_HIGH = ((("slate", "teal", "-any", "ochre"), ("bone",)), (("orange", "-any", "bone", "slate"), ("red",)))


def painted(w, rows):
    """Containers in the paints of a list from above."""
    stack(w, Matrix(), 1, len(rows), lambda i, j: len(rows[j]), lambda i, j, k: rows[j][k])


def cans(w, kind=0):
    """Containers that stand three high."""
    painted(w, CANS[kind])


def cans2(w):
    cans(w, 1)


def cans3(w):
    cans(w, 2)


def cans_low(w, kind=0):
    """The same with other colors and only two high, the upper one askew."""
    painted(w, CANS_LOW[kind])
    container(w, "any" if kind == 0 else "-any", move(0.7, -1, BOX[2] * 1.5) @ turn(5 if kind == 0 else -4))


def cans_low2(w):
    cans_low(w, 1)


def cans_high(w, kind=0):
    """Four high, beside a gap where one was taken away."""
    painted(w, CANS_HIGH[kind])


def cans_high2(w):
    cans_high(w, 1)


def box(w):
    container(w, "any", move(0, 0, BOX[2] / 2))


def box2(w):
    container(w, "-any", move(0, 0, BOX[2] / 2))


def sedan(w):
    car(w, "any", Matrix())


def van(w):
    w.box("any", "calm", (5.4, 2, 0.95), move(0, 0, 0.95), (1, 0.98), cut=0.06)
    w.box("any", "calm", (4.5, 1.94, 1), move(-0.42, 0, 1.92), (0.86, 0.88), (-0.24, 0), cut=0.06, bare="b")
    w.box("slate", "machine", (3.4, 1.98, 0.5), move(-0.1, 0, 1.86), (0.94, 0.95), (-0.1, 0), bare="bt")
    for x in (-1.1, 0.5):  # the posts between its windows
        w.box("any", "calm", (0.2, 2.0, 0.52), move(x, 0, 1.86), (1, 0.95), bare="bt")
    w.face("slate", "machine", [Vector(p) for p in ((1.86, -0.86, 1.5), (1.86, 0.86, 1.5), (1.5, 0.78, 2.3), (1.5, -0.78, 2.3))])
    w.box("slate", "steel", (5.6, 1.9, 0.22), move(0, 0, 0.55))
    for y in (-0.72, 0.72):
        w.box("bone", "calm", (0.08, 0.34, 0.22), move(2.71, y, 1.1))
        w.box("red", "calm", (0.08, 0.24, 0.4), move(-2.71, y, 1.15))
    wheels(w, [(x, y) for x in (-1.7, 1.7) for y in (-1.02, 1.02)])


def bus(w):
    w.box("any", "calm", (12, 2.5, 2.6), move(0, 0, 1.85), (0.99, 0.94), cut=0.08)
    w.box("slate", "machine", (11.4, 2.56, 0.95), move(0, 0, 2.2), (0.99, 0.96))
    for i in range(6):
        w.box("any", "calm", (0.18, 2.58, 1), move(-4.7 + i * 1.9, 0, 2.2), (1, 0.96), bare="bt")
    w.box("slate", "machine", (12.06, 2.2, 1.2), move(0, 0, 2.05), (0.99, 0.96))
    w.box("bone", "calm", (3, 1.5, 0.35), move(-3, 0, 3.25))
    wheels(w, [(x, y) for x in (-3.8, 3.8) for y in (-1.28, 1.28)], radius=0.52)


def truck(w, cab="bone"):
    """A truck with a freight container. `cab` is the paint of its cab."""
    # No letters: several trucks stand side by side.
    w.box("any", "ribbed", (11.5, 2.5, 2.7), move(-2, 0, 2.6), ends="doors")
    w.box("slate", "steel", (15, 1.1, 0.4), move(-0.6, 0, 0.95))
    # The cab: a windscreen that leans back over the grille, windows in its doors, and a spoiler on its roof.
    w.box(cab, "calm", (2.3, 2.5, 1.35), move(5.55, 0, 1.5), cut=0.08)
    w.box(cab, "calm", (2.2, 2.44, 1.25), move(5.5, 0, 2.8), (0.8, 0.92), (-0.18, 0), cut=0.08, bare="b")
    w.face("slate", "machine", [Vector(q) for q in ((6.68, -1.1, 2.25), (6.68, 1.1, 2.25), (6.3, 1.0, 3.3), (6.3, -1.0, 3.3))])
    for side in (-1, 1):
        window_ = [(6.2, 1.24, 2.25), (5.1, 1.24, 2.25), (5.15, 1.16, 3.2), (5.95, 1.16, 3.2)]
        w.face("slate", "machine", [Vector((x, side * y, z)) for x, y, z in (window_ if side > 0 else window_[::-1])])
        w.box("bone", "calm", (0.1, 0.5, 0.26), move(6.74, side * 0.86, 1.25))  # lamps
        w.box("slate", "calm", (0.12, 0.3, 0.6), move(6.5, side * 1.5, 2.8))  # mirrors
        for x, long in ((5.6, 1.5), (3.2, 1.4), (-5.7, 3.0)):  # mudguards
            w.box("slate", "calm", (long, 0.46, 0.12), move(x, side * 1.14, 1.2))
            w.box("slate", "calm", (0.12, 0.46, 0.5), move(x - long / 2, side * 1.14, 0.98))
    w.box("slate", "machine", (0.12, 1.5, 0.75), move(6.72, 0, 1.75))
    w.box("slate", "steel", (0.34, 2.56, 0.42), move(6.75, 0, 0.78), cut=0.05)
    w.box(cab, "calm", (1.3, 2.1, 0.7), move(4.95, 0, 3.7), (0.35, 0.86), (-0.35, 0), cut=0.05, bare="b")
    wheels(w, [(x, y) for x in (-6.4, -5, 3.2, 5.6) for y in (-1.25, 1.25)], radius=0.52)


def truck_flat(w):
    """A truck that a mech stepped on: its container burst open over the bent frame, the cab is pressed to its wheels."""
    dice = w.random
    for x, turned, tilt in ((-4.6, 4, -5), (1.0, -7, 6)):  # the container broke in two
        w.box("any", "ribbed", (5.9, 3.5, 0.5), move(x, 0.1, 0.55) @ turn(turned) @ turn(tilt, "Y"), (0.97, 0.9), ends="machine")
        w.box("any", "ribbed", (5.7, 2.7, 0.14), move(x + 0.3, -0.25, 1.15) @ turn(turned + 5) @ turn(tilt * 1.7, "Y") @ turn(7, "X"))
        for side in (-1, 1):  # its walls folded out
            w.box("any", "ribbed", (5.6, 1.4, 0.12), move(x, side * 2.1, 0.62) @ turn(turned) @ turn(side * 24, "X"))
    w.box("slate", "steel", (7.4, 1, 0.34), move(-4, 0.2, 0.2) @ turn(5))
    w.box("slate", "steel", (8, 1, 0.34), move(3.2, -0.3, 0.24) @ turn(-6))
    w.box("bone", "calm", (2.9, 2.9, 0.8), move(5.9, -0.5, 0.55) @ turn(-9), (0.86, 0.9), (0.2, 0), cut=0.08)
    w.box("bone", "calm", (1.9, 2.5, 0.34), move(5.6, -0.4, 1.1) @ turn(4) @ turn(-9, "Y"), (0.8, 0.9), cut=0.06)
    w.box("slate", "machine", (0.9, 2.2, 0.1), move(6.7, -0.6, 1.0) @ turn(-9) @ turn(34, "Y"))
    for x, y, t in ((-6.6, 2.5, 12), (-5, -2.4, -20), (3.2, 2.3, 8), (6.4, -2.6, -14), (7.6, 1.9, 60)):  # wheels on their sides
        w.tube(
            "slate", "machine", [(0.52, 0), (0.52, 0.42)], move(x, y, 0.05) @ turn(t) @ turn(dice.uniform(4, 16), "X"), 2, 5, caps="steel"
        )
    for _ in range(12):
        size, x, y = dice.uniform(0.3, 0.9), dice.uniform(-8, 8), dice.choice((-1, 1)) * dice.uniform(2.4, 4.4)
        w.box("any", "steel", (size * 1.7, size, 0.08), move(x, y, 0.1) @ turn(dice.uniform(0, 180)) @ turn(dice.uniform(-20, 20), "Y"))


def truck_red(w):
    truck(w, "red")


def truck_blue(w):
    truck(w, "blue")


def truck_ochre(w):
    truck(w, "ochre")


def boxcar(w):
    wagon(w, "box")


def tankcar(w):
    wagon(w, "tank")


def opencar(w):
    wagon(w, "open")


def engine(w):
    wagon(w, "engine")


# The strokes of a digit, as on a display: each from (x, z) to (x, z) in a digit that is 1 wide and 2 high.
STROKES = {"4": (((0, 2), (0, 1)), ((0, 1), (1, 1)), ((1, 2), (1, 0))), "7": (((0, 2), (1, 2)), ((1, 2), (0.3, 0)))}


def number(w, digits, frame):
    """Pale digits on a dark plate that faces -Y."""
    w.box("slate", "calm", (3.6, 0.1, 2.5), frame)
    for i, digit in enumerate(digits):
        x = (i - (len(digits) - 1) / 2) * 1.6 - 0.5
        for (x0, z0), (x1, z1) in STROKES[digit]:
            w.bar("bone", "calm", frame @ Vector((x + x0, -0.09, z0 - 1)), frame @ Vector((x + x1, -0.09, z1 - 1)), 0.34, 0.1)


def warning(w, frame):
    """A pale triangle with a dark exclamation mark, on a wall that faces -Y."""
    w.box("slate", "calm", (3.6, 0.1, 2.5), frame)
    w.face(
        "bone", "calm", [frame @ Vector(p) for p in ((-1.25, -0.07, -1.0), (1.25, -0.07, -1.0), (0.05, -0.07, 1.15), (-0.05, -0.07, 1.15))]
    )
    for high, z in ((0.85, 0.05), (0.26, -0.68)):
        w.box("slate", "calm", (0.28, 0.1, high), frame @ move(0, -0.1, z))


def wagon(w, kind):
    """A freight wagon of 16 meters or, for kind "engine", a locomotive of 20."""
    long = 20 if kind == "engine" else 16
    w.box("slate", "steel", (long, 2.8, 0.7), move(0, 0, 1.25))
    for x in (-long * 0.33, long * 0.33):
        w.box("slate", "machine", (3.4, 1.9, 1), move(x, 0, 0.55))
    if kind == "engine":
        w.box("any", "calm", (15.4, 2.7, 2.5), move(-2, 0, 2.85), (1, 0.86), cut=0.12)
        w.box("any", "calm", (3.8, 3.0, 3.0), move(7.6, 0, 3.1), (0.9, 0.88), cut=0.12)
        w.box("bone", "machine", (0.12, 2.4, 0.9), move(9.5, 0, 3.7))
        w.box("ochre", "hazard", (0.2, 2.8, 1.0), move(10.05, 0, 1.6))
        for side in (-1, 1):
            rail(w, "ochre", [(-9.8, side * 1.35, 1.6), (5.6, side * 1.35, 1.6)], gap=3)
        for x in (-6, -2, 2):
            w.tube("slate", "machine", [(0.8, 4.1), (0.8, 4.5)], move(x), 2, 5, caps="steel")
    elif kind == "tank":
        w.tube("any", "calm", [(0.7, -7.7), (1.45, -7.2), (1.45, 7.2), (0.7, 7.7)], move(0, 0, 3) @ turn(90, "Y"), 4, 4, caps="steel")
        w.box("ochre", "steel", (5, 0.8, 0.1), move(0, 0, 4.6))
    elif kind == "box":
        # No word runs along the whole side, where the door would cut it. The number stands beside the door.
        w.box("any", "ribbed", (15.6, 2.9, 2.9), move(0, 0, 3.05), ends="calm", bare="b")
        for side in (-1, 1):
            w.box("any", "steel", (2.6, 0.12, 2.6), move(0, side * 1.5, 3))
        # Beside the door a number on one side and a warning on the other, built from shapes that read from far away.
        number(w, "47", turn(0) @ move(4.6, -1.5, 3.1))
        warning(w, turn(180) @ move(4.6, -1.5, 3.1))
    else:  # open, with scrap in it
        for side in (-1, 1):
            w.box("any", "ribbed", (15.6, 0.16, 2.2), move(0, side * 1.4, 2.7))
            w.box("any", "ribbed", (0.16, 2.8, 2.2), move(side * 7.8, 0, 2.7))
        w.box("slate", "cars", (15.2, 2.6, 1.9), move(0, 0, 2.6), (0.96, 0.8), bare="b")


def hull(w, places):
    """A piece of a ship that stands on its keel. `places` are x, half the width and the height of the deck, from its stern to
    its bow. The part that is under water at sea is red."""
    line = 2.4
    for (x0, y0, z0), (x1, y1, z1) in zip(places, places[1:]):
        for side in (-1, 1):
            low = [(x0, side * y0 * 0.7, 0), (x1, side * y1 * 0.7, 0)]
            mid = [(x0, side * y0 * 0.96, line), (x1, side * y1 * 0.96, line)]
            top = [(x0, side * y0, z0), (x1, side * y1, z1)]
            edge = [(x0, side * y0, z0 + 0.9), (x1, side * y1, z1 + 0.9)]
            for a, b, paint, kind in ((low, mid, "red", "calm"), (mid, top, "any", "split"), (top, edge, "any", "calm")):
                q = [a[0], a[1], b[1], b[0]]
                w.face(paint, kind, q if side < 0 else [q[1], q[0], q[3], q[2]])
            inner = [(x0, side * (y0 - 0.05), z0), (x1, side * (y1 - 0.05), z1), edge[1], edge[0]]
            w.face("any", "calm", inner if side > 0 else [inner[1], inner[0], inner[3], inner[2]])
        w.face("slate", "rust", [(x0, -y0, z0), (x1, -y1, z1), (x1, y1, z1), (x0, y0, z0)])


def torn(w, x, half, high, way):
    """Where a ship broke: its floors and frames show. It faces `way` along X."""
    q = [(x, -half * 0.7, 0), (x, half * 0.7, 0), (x, half, high), (x, -half, high)]
    w.face("slate", "machine", q if way > 0 else [q[1], q[0], q[3], q[2]])
    for z in (2.4, 4.4):
        w.box("red", "rust", (2.4, half * 1.8, 0.2), move(x + way * 0.7, 0, z))
    for y in (-0.6, -0.2, 0.2, 0.6):
        w.box("slate", "steel", (1.4, 0.2, high * 0.9), move(x + way * 0.5, y * half, high * 0.46))


def bow(w):
    """The front third of a coaster, the small freighter that goes up rivers: 60 meters long, 10 wide."""
    hull(w, [(-10, 5, 5.6), (0, 5, 5.6), (5, 3.7, 6.4), (8.6, 1.6, 7.6), (10.4, 0.15, 8.4)])
    torn(w, -10, 5, 5.6, -1)
    w.box("any", "calm", (4.4, 4.4, 1.6), move(2, 0, 6.6), (0.86, 0.9))
    w.bar("bone", "steel", (3, 0, 7), (3, 0, 13), 0.3)
    for side in (-1, 1):
        rail(w, "bone", [(0, side * 4.8, 6.5), (5, side * 3.5, 7.3), (8.6, side * 1.5, 8.5)], gap=2.5)
        w.box("slate", "steel", (1, 0.4, 1.6), move(7.4, side * 1.9, 5.4) @ turn(side * -30))


def hold(w):
    """The middle of a coaster, with open hatches and freight in it."""
    hull(w, [(-10, 5, 5.6), (10, 5, 5.6)])
    torn(w, 10, 5, 5.6, 1)
    torn(w, -10, 5, 5.6, -1)
    for x in (-5, 5):
        w.box("ochre", "calm", (8.6, 7.4, 1.1), move(x, 0, 6.1), bare="bt")
        w.box("slate", "machine", (8.2, 7, 0.2), move(x, 0, 6.3))
    for i, y in enumerate((-2.4, 0, 2.4)):
        w.box(FREIGHT[i], "corrugated", BOX, move(-3.4 + i * 0.6, y, 7.4), ends="doors")
    for side in (-1, 1):
        rail(w, "bone", [(-10, side * 4.8, 6.5), (10, side * 4.8, 6.5)], gap=4)


def stern(w):
    """The back of a coaster with the house of its crew, its bridge and its funnel."""
    hull(w, [(-10, 3.6, 6.4), (-7, 4.8, 6), (0, 5, 5.6), (10, 5, 5.6)])
    torn(w, 10, 5, 5.6, 1)
    w.face("any", "calm", [(-10, 3.6, 2.4), (-10, -3.6, 2.4), (-10, -3.6, 7.3), (-10, 3.6, 7.3)])
    w.face("red", "calm", [(-10, 2.6, 0), (-10, -2.6, 0), (-10, -3.6, 2.4), (-10, 3.6, 2.4)])
    for k, (long, wide) in enumerate(((9, 8.4), (7.6, 7.4), (5, 8.8))):
        w.box("bone", "calm", (long, wide, 2.5), move(-3 - k * 0.2, 0, 7.2 + k * 2.6), cut=0.06)
        w.box("bone", "steel", (long + 1.2, wide + 1, 0.14), move(-3 - k * 0.2, 0, 8.5 + k * 2.6))
        rail(w, "bone", [(1.8 - k * 0.9, -wide / 2 - 0.4, 8.6 + k * 2.6), (1.8 - k * 0.9, wide / 2 + 0.4, 8.6 + k * 2.6)], gap=2)
        for side in (-1, 1):
            for i in range(3 - k // 2):
                window(w, turn(0 if side < 0 else 180) @ move((i - 1) * 2.2 + side * (3 + k * 0.2), -wide / 2, 6.6 + k * 2.6), 0.9, 0.9)
    w.box("slate", "machine", (0.14, 8, 1.1), move(-0.86, 0, 12.8))
    w.box("any", "calm", (2.4, 2.6, 4.6), move(-7.4, 0, 9.6), (0.84, 0.9), cut=0.08)
    w.box("ochre", "hazard", (2.3, 2.6, 0.7), move(-7.4, 0, 10.8))
    w.bar("bone", "steel", (-3, 0, 13.6), (-3, 0, 17.5), 0.24)
    w.bar("bone", "steel", (-3, -1.6, 16.4), (-3, 1.6, 16.4), 0.18)


def tug(w):
    hull(w, [(-12, 2.6, 3), (-8, 4, 2.9), (4, 4, 3.4), (9, 2.6, 4.4), (12, 0.2, 5.2)])
    w.face("any", "calm", [(-12, 2.6, 0), (-12, -2.6, 0), (-12, -2.6, 3.9), (-12, 2.6, 3.9)])
    w.box("bone", "calm", (8, 5, 2.6), move(1, 0, 4.6), (0.95, 0.95), cut=0.06)
    w.box("bone", "calm", (4, 4, 2.4), move(2.2, 0, 7.1), (0.9, 0.95), cut=0.06)
    w.box("slate", "machine", (4.1, 4.06, 1), move(2.2, 0, 7.3), (0.92, 0.96))
    w.box("any", "calm", (1.8, 1.8, 4), move(-2.4, 0, 7), (0.85, 0.85))
    w.bar("bone", "steel", (2, 0, 8.3), (2, 0, 13), 0.22)
    for x in range(-8, 5, 3):
        for side in (-1, 1):
            w.box("slate", "machine", (1.4, 0.5, 1.4), move(x, side * 4.15, 2.7))


def boat(w):
    """A fishing boat of 14 meters."""
    hull(w, [(-7, 1.9, 2.7), (-3, 2.3, 2.6), (3, 2.1, 2.9), (7, 0.15, 3.8)])
    w.face("any", "calm", [(-7, 1.9, 0), (-7, -1.9, 0), (-7, -1.9, 3.6), (-7, 1.9, 3.6)])
    w.box("bone", "calm", (3.2, 2.8, 2.5), move(1.4, 0, 4.1), (0.9, 0.92), cut=0.05)
    w.box("slate", "machine", (3.24, 2.84, 0.8), move(1.4, 0, 4.5), (0.94, 0.95))
    w.bar("ochre", "steel", (-1.4, 0, 2.8), (-1.4, 0, 9.4), 0.2)
    w.bar("ochre", "steel", (-1.4, 0, 4), (-6, 0, 8), 0.16)


def quay_crane(w):
    """A crane of a small harbor: 11 meters to its cab, and a thin jib."""
    for x in (-3.4, 3.4):
        for y in (-3.4, 3.4):
            w.box("any", "calm", (0.7, 0.7, 8), move(x, y, 4), (0.8, 0.8))
            w.box("slate", "machine", (2.2, 0.8, 0.9), move(x, y, 0.45))
        w.box("any", "calm", (0.7, 7.4, 0.9), move(x, 0, 7.8))
    w.box("any", "calm", (7.4, 7.4, 0.5), move(0, 0, 8.3))
    w.tube("slate", "machine", [(1.7, 8.5), (1.7, 9.6)], Matrix(), 3, 4)
    w.box("any", "calm", (7, 3.4, 3), move(-1.4, 0, 11.1), (0.94, 0.94), cut=0.08)
    w.box("slate", "machine", (2, 2.6, 1.6), move(2.6, 0, 11.6))
    w.box("slate", "machine", (2, 3.4, 2), move(-5.4, 0, 10.8))
    w.truss("any", Vector((1.6, 0, 12)), Vector((16, 0, 25)), 1.1, 2.4, 0.14)
    w.bar("any", "steel", (-2, 0, 12.6), (-2.6, 0, 18), 0.3)
    w.bar("slate", "steel", (-2.6, 0, 18), (16, 0, 25), 0.1)
    w.rod("slate", (16, 0, 25), (16, 0, 13), 0.1)
    w.box("ochre", "hazard", (0.8, 0.6, 1), move(16, 0, 12.6))
    stair(w, "ochre", (-8, -2.4, 0), (-3.8, -2.4, 8.2), wide=1)


def mast_crane(w):
    """The thin crane of a building site."""
    w.box("bone", "concrete", (5, 5, 1), move(0, 0, 0.5))
    w.truss("any", Vector((0, 0, 1)), Vector((0, 0, 23)), 1.5, 2.2, 0.16)
    w.truss("any", Vector((-9, 0, 23.8)), Vector((21, 0, 23.8)), 1.2, 2.5, 0.13)
    w.box("bone", "concrete", (2.4, 1.8, 2.4), move(-8, 0, 22.4))
    w.box("bone", "machine", (1.8, 1.6, 1.9), move(1.4, 1.2, 22.4))
    w.bar("any", "steel", (0, 0, 24.4), (0, 0, 27.8), 0.4)
    for x in (-8, 15):
        w.bar("slate", "steel", (0, 0, 27.6), (x, 0, 24.4), 0.1)
    w.rod("slate", (13, 0, 23.2), (13, 0, 10), 0.09)
    w.box("ochre", "steel", (3, 1, 0.8), move(13, 0, 9.6))


def digger(w):
    """An excavator, 10 meters long: tracks that run over wheels, a cab with windows beside the arm, and a round weight at its back."""
    for y in (-1.45, 1.45):
        out = math.copysign(0.42, y)
        w.box("slate", "machine", (3.9, 0.8, 1.16), move(0, y, 0.6))
        for x in (-1.95, 1.95):  # the track goes around a wheel at both ends
            w.tube("slate", "machine", [(0.58, -0.4), (0.58, 0.4)], move(x, y, 0.6) @ turn(90, "X"), 2, 5, caps="steel")
        for x in (-1.3, -0.45, 0.45, 1.3):
            w.tube("any", "calm", [(0.26, 0), (0.2, 0.06)], move(x, y + out, 0.42) @ turn(-90 if y > 0 else 90, "X"), 1, 6, caps="calm")
        w.box("any", "calm", (3.2, 0.1, 0.24), move(0, y + out, 0.86))
    w.tube("slate", "steel", [(1.1, 1.1), (1.1, 1.5)], Matrix(), 2, 6)
    w.box("any", "calm", (4.2, 2.9, 0.4), move(-0.5, 0, 1.68), cut=0.06)
    w.box("any", "vents", (2.3, 2.8, 1.2), move(-1.2, 0, 2.45), (0.94, 0.96), cut=0.08, bare="b")
    w.box("slate", "steel", (1.0, 2.9, 1.35), move(-2.75, 0, 2.35), (0.62, 0.92), (0.24, 0), cut=0.14)
    w.pipe("slate", "calm", (-1.5, -1.0, 3), (-1.5, -1.0, 3.9), 0.12, 1, 5)
    # The cab is dark glass between posts of the machine's color.
    w.box("slate", "machine", (1.7, 1.2, 1.5), move(0.75, 0.8, 2.75), (0.86, 0.96))
    w.box("any", "calm", (1.84, 1.3, 0.5), move(0.72, 0.8, 2.1), cut=0.05)
    w.box("any", "calm", (1.7, 1.32, 0.14), move(0.7, 0.8, 3.56), cut=0.04)
    for x in (-0.1, 1.55):
        for y in (0.2, 1.4):
            w.bar("any", "calm", (x, y, 2.3), (0.7 + (x - 0.7) * 0.9, y, 3.5), 0.12)
    # The arm in two parts, with the pistons that move them.
    elbow, wrist = Vector((4.6, -0.45, 5.9)), Vector((7.7, -0.45, 3.1))
    for p, q, thick, deep in (
        ((1.4, -0.45, 2.1), (2.9, -0.45, 4.9), 0.5, 0.95),
        ((2.9, -0.45, 4.9), elbow, 0.5, 0.8),
        (elbow, wrist, 0.42, 0.6),
    ):
        w.bar("any", "calm", p, q, deep, thick, cut=0.05)
    for y in (-0.85, -0.05):
        w.pipe("slate", "steel", (1.9, y, 1.9), (2.6, y, 3.3), 0.14, 1, 5)
        w.pipe("bone", "calm", (2.6, y, 3.3), (3.1, y, 4.5), 0.08, 1, 5)
    w.pipe("slate", "steel", (3.1, -0.45, 5.7), (4.1, -0.45, 6.6), 0.14, 1, 5)
    w.pipe("bone", "calm", (4.1, -0.45, 6.6), (5.0, -0.45, 6.4), 0.08, 1, 5)
    w.pipe("slate", "steel", (5.4, -0.45, 5.9), (7.4, -0.45, 4.1), 0.1, 1, 5)
    # A bracket from the arm to each end of the two cylinders that lie over it.
    for on_arm, end in (
        ((3.2, 5.0), (3.1, 5.7)),
        ((4.6, 5.8), (5.0, 6.4)),
        ((5.3, 5.1), (5.4, 5.9)),
        ((7.2, 3.45), (7.4, 4.1)),
    ):
        w.bar("any", "calm", (on_arm[0], -0.45, on_arm[1]), (end[0], -0.45, end[1]), 0.5, 0.36, cut=0.04)
    scoop = move(7.6, -0.45, 2.3) @ turn(-28, "Y")
    w.box("slate", "steel", (1.3, 1.4, 1.2), scoop, (0.75, 1), cut=0.05)
    for y in (-0.5, 0, 0.5):
        w.box("bone", "steel", (0.45, 0.16, 0.14), scoop @ move(-0.7, y, -0.5) @ turn(30, "Y"), (0.5, 0.6))


def dumper(w):
    """The dump truck of a mine. Its wheels are as tall as two people."""
    for x in (-2.4, 3):
        for y in (-2.5, 2.5):
            w.tube("slate", "machine", [(1.5, -0.7), (1.5, 0.7)], move(x, y, 1.5) @ turn(90, "X"), 4, 3, caps="steel")
    w.box("any", "calm", (9, 3, 1), move(0, 0, 2.6))
    w.box("any", "calm", (6.4, 5.4, 1.4), move(-1.4, 0, 4), (1.16, 1.06), cut=0.08)
    w.box("slate", "rust", (6.8, 5, 1.2), move(-1.4, 0, 5), (0.5, 0.5), bare="b")
    w.box("any", "calm", (2.4, 5.4, 0.4), move(3.8, 0, 5))
    w.box("bone", "calm", (1.8, 2, 1.8), move(3.6, 1.3, 4), (0.9, 0.9))
    w.box("slate", "machine", (1.84, 2.04, 0.8), move(3.6, 1.3, 4.3), (0.94, 0.94))
    rail(w, "ochre", [(4.9, -2.6, 3.2), (4.9, 0.2, 3.2)], gap=1.4)


def dish(w):
    """An antenna of 12 meters that listens to the sky."""
    w.tube("bone", "concrete", [(2.2, 0), (1.5, 4.4)], Matrix(), 3, 4, caps="steel")
    w.box("slate", "machine", (2.2, 3.2, 2.4), move(0, 0, 5.4), cut=0.08)
    aim = move(0, 0, 7) @ turn(38, "Y")
    rings = [(0.3, 0.2), (2.4, 0.5), (4.4, 1.5), (6, 2.9)]
    w.tube("any", "calm", rings, aim, 6, 3, inside=True)
    w.tube("any", "calm", [(r, z - 0.25) for r, z in rings], aim, 6, 3)
    w.tube("ochre", "steel", [(5.9, 2.6), (6.15, 2.8), (6.15, 3), (5.9, 3)], aim, 6, 3)
    for k in range(3):
        a = 2 * math.pi * k / 3
        w.rod("slate", aim @ Vector((math.cos(a) * 5.2, math.sin(a) * 5.2, 2.2)), aim @ Vector((0, 0, 6)), 0.16)
    w.box("red", "calm", (0.9, 0.9, 1), aim @ move(0, 0, 6))
    stair(w, "ochre", (-6, 1, 0), (-1.8, 1, 4.4), wide=0.9)


def transformer(w):
    w.box("bone", "concrete", (9, 5.4, 0.4), move(0, 0, 0.2))
    w.box("any", "calm", (5, 2.6, 3.4), move(0, 0, 2.1), cut=0.08)
    for side in (-1, 1):
        for i in range(6):
            w.box("slate", "machine", (0.16, 0.9, 2.6), move(-2 + i * 0.8, side * 1.75, 2))
    for i in range(3):
        w.tube("red", "steel", [(0.3, 3.8), (0.42, 4), (0.24, 4.4), (0.4, 4.7), (0.12, 5.4)], move(-1.5 + i * 1.5), 2, 4)
    w.tube("any", "calm", [(0.6, -1.6), (0.6, 1.6)], move(0, 0, 5.8) @ turn(90, "Y"), 3, 3, caps="steel")


def beacon(w):
    """A mast with floodlights, 26 meters high, and a ring that glows in the color of the place where it stands."""
    levels = ((1.5, 0), (1.1, 8), (0.8, 16), (0.6, 24))
    corners = lambda half, z: [Vector((x * half, y * half, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    w.box("bone", "concrete", (4.6, 4.6, 0.8), move(0, 0, 0.3), (0.86, 0.86))
    for (h0, z0), (h1, z1) in zip(levels, levels[1:]):
        a, b = corners(h0, z0), corners(h1, z1)
        for k in range(4):
            w.bar("slate", "steel", a[k], b[k], 0.24)
            w.bar("slate", "steel", a[k], b[(k + 1) % 4], 0.13)
            w.bar("slate", "steel", b[k], b[(k + 1) % 4], 0.13)
    # The ring is a dark frame with two thin lines of light, 1.5 studs high, sunk between ledges that stand out farther than they
    # do. One wide band of light was the brightest thing in the picture, with no shape.
    w.tube("slate", "machine", [(4.5, 16.7), (5, 17.0), (5, 20.1), (4.5, 20.4)], Matrix(), 4, 6)
    w.tube("slate", "machine", [(4.5, 16.7), (4.5, 20.4)], Matrix(), 4, 6, inside=True)
    for z in (17.3, 19.275):
        w.tube("any", "calm", [(5.0, z), (5.08, z), (5.08, z + 0.525), (5.0, z + 0.525)], Matrix(), 4, 6)
    for low, high in ((17.0, 17.3), (18.25, 18.85), (19.8, 20.1)):
        w.tube("slate", "steel", [(5.0, low), (5.3, low + 0.08), (5.3, high - 0.08), (5.0, high)], Matrix(), 4, 6)
    for a in range(0, 360, 90):
        w.bar("slate", "steel", (0, 0, 18.5), turn(a) @ Vector((4.7, 0, 18.5)), 0.24)
    for a in (0, 90, 180, 270):  # the lamps look down on all four sides
        here = turn(a) @ move(1.5, 0, 24.6) @ turn(24, "Y")
        w.box("slate", "machine", (0.5, 4.4, 2.4), here)
        for y in (-1.45, 0, 1.45):
            for z in (-0.6, 0.6):
                w.box("bone", "calm", (0.12, 1.1, 0.9), here @ move(0.3, y, z))


def pylon(w):
    """A mast of a power line, 25 meters high."""
    corners = lambda half, z: [Vector((x * half, y * half, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    levels = ((2.6, 0), (1.9, 6), (1.3, 12), (0.8, 18), (0.3, 25))
    for (h0, z0), (h1, z1) in zip(levels, levels[1:]):
        a, b = corners(h0, z0), corners(h1, z1)
        for k in range(4):
            w.bar("any", "steel", a[k], b[k], 0.22)
            w.bar("any", "steel", a[k], b[(k + 1) % 4], 0.12)
            w.bar("any", "steel", b[k], b[(k + 1) % 4], 0.12)
    for z, half in ((15, 5.4), (18.4, 4.4), (21.6, 3.4)):
        for side in (-1, 1):
            w.bar("any", "steel", (0, 0, z + 0.9), (0, side * half, z), 0.14)
            w.bar("any", "steel", (0, 0, z), (0, side * half, z), 0.18)
            w.bar("red", "steel", (0, side * half, z), (0, side * half, z - 1.4), 0.2)


def pole(w):
    """The wooden mast of a town's power line."""
    w.bar("red", "rust", (0, 0, 0), (0, 0, 10), 0.32)
    w.bar("red", "rust", (0, -1.3, 9.2), (0, 1.3, 9.2), 0.2)
    for y in (-1.1, 0, 1.1):
        w.box("bone", "calm", (0.16, 0.16, 0.4), move(0, y, 9.5))


def street_lamp(w):
    lamp(w, 0, 0)


def stack_pipe(w):
    """A thin chimney of steel, 27 meters high."""
    w.tube("any", "calm", [(1.5, 0), (1.1, 9), (1, 18), (1, 27)], Matrix(), 2, 6)
    w.tube("slate", "machine", [(1, 27), (0.8, 27), (0.8, 24)], Matrix(), 2, 6, inside=True)
    w.tube("ochre", "hazard", [(1.05, 23), (1.05, 25)], Matrix(), 2, 6)
    round_rail(w, "ochre", 1.7, 18)
    w.tube("slate", "steel", [(1, 17.9), (1.8, 17.9), (1.8, 18), (1, 18)], Matrix(), 2, 6)


def column(w):
    """A tower of a refinery with its platforms, 16 meters high."""
    w.tube("any", "calm", [(1.6, 0), (1.6, 13.6), (1, 14.8), (0.2, 15.2)], Matrix(), 2, 6)
    for z in (4.6, 9, 13):
        w.tube("slate", "steel", [(1.6, z - 0.1), (2.7, z - 0.1), (2.7, z), (1.6, z)], Matrix(), 2, 6)
        round_rail(w, "ochre", 2.6, z, gap=2.4)
    w.pipe("slate", "steel", (1.9, 1.4, 0), (1.9, 1.4, 14), 0.25, 1, 4)
    w.bar("slate", "steel", (1.9, 1.4, 14), (0, 0, 15), 0.4)


def oven(w):
    """A small blast furnace, as high as a mech's hip."""
    w.tube("any", "calm", [(3.4, 0), (4, 3.4), (3.6, 6), (2.2, 12), (2.2, 13.6), (1.2, 14.6)], Matrix(), 4, 4)
    for z, r in ((3.4, 4.1), (6.4, 3.6), (12, 2.4)):
        w.tube("slate", "machine", [(r, z - 0.3), (r + 0.4, z - 0.2), (r + 0.4, z + 0.2), (r, z + 0.3)], Matrix(), 4, 4)
    round_rail(w, "ochre", 3, 12.2, gap=2.4)
    w.pipe("any", "calm", (0, 0, 14.4), (6, 0, 16.6), 0.7, 2, 4)
    w.pipe("any", "calm", (6, 0, 16.6), (9, 0, 4), 0.7, 2, 4)
    w.tube("any", "calm", [(1.8, 0), (1.8, 4), (0.8, 5.4)], move(9, 0), 3, 4)
    stair_tower(w, "ochre", -5.8, 0, 12)


def pipes(w):
    """Pipes on their frame, 12 meters long, so that several make a line."""
    for x in (-3, 3):
        for y in (-1.8, 1.8):
            w.bar("slate", "steel", (x, y, 0), (x, y, 5.4), 0.3)
        for z in (3.2, 5.2):
            w.bar("slate", "steel", (x, -2.2, z), (x, 2.2, z), 0.3)
    for y, z, r, paint in (
        (-1.2, 3.7, 0.36, "any"),
        (0, 3.65, 0.3, "bone"),
        (1.2, 3.75, 0.42, "red"),
        (-0.8, 5.8, 0.42, "ochre"),
        (0.9, 5.7, 0.3, "any"),
    ):
        w.tube(paint, "calm", [(r, -6.05), (r, 6.05)], move(0, y, z) @ turn(90, "Y"), 2, 4)


def pump(w):
    """The pump at the start of a line of pipes: a motor, its round housing, and a pipe up to the frame that carries the others."""
    w.box("bone", "concrete", (9, 6, 0.5), move(0, 0, 0.25))
    w.pipe("any", "ribbed", (-3.4, -0.6, 1.9), (0.2, -0.6, 1.9), 1.05, 2, 6)
    w.tube("slate", "steel", [(1.3, -0.3), (1.6, 0), (1.6, 1.1), (1.3, 1.4)], move(0.4, -0.6, 1.9) @ turn(90, "Y"), 3, 5, caps="steel")
    for x in (-2.8, -0.6):
        w.box("slate", "steel", (0.4, 2.2, 0.9), move(x, -0.6, 0.9))
    for (p, q), r in zip(
        (
            ((1.2, -0.6, 3.2), (1.2, -1.2, 3.7)),
            ((1.2, -1.2, 3.7), (6, -1.2, 3.7)),
            ((2.8, 1.2, 0.4), (2.8, 1.2, 3.75)),
            ((2.8, 1.2, 3.75), (6, 1.2, 3.75)),
        ),
        (0.36, 0.36, 0.42, 0.42),
    ):
        w.pipe("any" if r < 0.4 else "red", "calm", p, q, r, 2, 4)
    w.box("any", "vents", (1.6, 1.2, 2.2), move(-3.2, 1.9, 1.6), cut=0.06)
    w.tube("ochre", "calm", [(0.7, -0.08), (0.7, 0.08)], move(2.8, 1.75, 2.2) @ turn(90, "X"), 2, 6, caps="steel")


def cooler(w):
    """Two fans that cool the water of a power plant."""
    walls(w, 14, 7, 6, "any", "ribbed")
    w.box("slate", "machine", (14.1, 7.1, 1.6), move(0, 0, 0.9), bare="tb")
    w.box("bone", "calm", (14.4, 7.4, 0.3), move(0, 0, 6.1))
    for x in (-3.4, 3.4):
        w.tube("bone", "calm", [(3.1, 6.2), (2.5, 7.2), (2.8, 8.8)], move(x), 3, 5)
        w.tube("slate", "machine", [(2.8, 8.8), (2.4, 7.4), (0.1, 7.2)], move(x), 3, 5, inside=True)


def cabin(w):
    """The office of a building site."""
    w.box("any", "calm", (6, 2.6, 2.7), move(0, 0, 1.4))
    for x in (-1.9, 0.1):
        w.box("slate", "machine", (1.2, 0.1, 1.0), move(x, -1.32, 1.7))
    door(w, move(2.1, -1.3, 0.1) @ turn(-90), "slate")


def fence(w):
    """A garden fence of sheet metal, 14 meters long: loose sheets that hang on two rails between posts."""
    for i in range(7):
        high = 1.5 + 0.12 * (i * 5 % 3)
        w.box("any", "ribbed", (1.95, 0.08, high), move(-6 + i * 2, 0, high / 2 + 0.1), bare="b")
    for x in (-7, -3, 1, 7):
        w.box("slate", "steel", (0.24, 0.24, 2.1), move(x, 0.1, 1.05), bare="b")
    for z in (0.55, 1.45):  # through the sheets, so they show on both sides
        w.box("slate", "steel", (14, 0.2, 0.14), move(0, 0.02, z))


def garden(w):
    """What stands behind a house: a shed, a water tank and a clothes line."""
    w.box("any", "ribbed", (3.4, 2.6, 2.4), move(-3, 0, 1.2), bare="b")
    w.box("slate", "ribbed", (3.8, 3, 0.16), move(-3, 0, 2.5) @ turn(6, "Y"))
    w.box("slate", "machine", (0.1, 1, 1.9), move(-1.3, 0, 1))
    w.tube("bone", "calm", [(0.8, 0), (0.8, 1.7), (0.1, 1.9)], move(1, 1.4), 2, 5)
    for x in (1.6, 6):
        w.bar("red", "rust", (x, -1.4, 0), (x, -1.4, 2.1), 0.14)
    w.rod("slate", (1.6, -1.4, 2), (6, -1.4, 2), 0.05)
    for i, paint in enumerate(("bone", "red", "bone")):
        w.box(paint, "plain", (1, 0.05, 1.2), move(2.4 + i * 1.3, -1.4, 1.4))


# The concrete of the building that nobody finished. In the sun, "bone" was as pale as paper.
SHELL = "paving"
BAY_X, BAY_Y = (-7.4, -2.5, 2.5, 7.4), (-5, 5)


def floor_slab(w, size, frame):
    """One floor of concrete. Its underside is dark, so one looks into the building and not at a pale stack of sheets."""
    long, wide = size
    w.box(SHELL, "concrete", (long, wide, 0.4), frame, bare="b")
    w.box("dark", "calm", (long - 0.3, wide - 0.3, 0.12), frame @ move(0, 0, -0.24), bare="t")


def inside(w, x0, x1, low, high):
    """The dark that one sees between the columns: a wall in the middle of a bay, as deep as the shade inside it."""
    w.box("dark", "calm", (x1 - x0, 0.3, high - low), move((x0 + x1) / 2, 0.8, (low + high) / 2), bare="b")


def debris(w, x, y, z, spread, high, count):
    """A heap of broken slabs and bars, `high` meters in its middle."""
    for i in range(count):
        a, far = i * 2.4, spread * ((i + 0.5) / count) ** 0.5
        size = 0.9 + (i * 7 % 5) * 0.3
        up = z + size * 0.2 + max(0.0, high - size * 0.5) * max(0.0, 1 - far / spread)
        lies = turn(i * 67 % 180) @ turn((i * 37 % 60) - 30, "X") @ turn((i * 53 % 60) - 30, "Y")
        at = move(x + math.cos(a) * far, y + math.sin(a) * far * 0.7, up) @ lies
        w.box(SHELL if i % 4 else "dark", "concrete", (size * 1.5, size, size * 0.6), at, (0.7, 0.8))
        if i % 5 == 0:
            w.rod("rusted", at @ Vector((0, 0, 0)), at @ Vector((1.8, 0.4, 1.3)), 0.12)


def bent(w, p, way, long=1.4):
    """A steel bar that sticks out of broken concrete and hangs down."""
    p, way = Vector(p), Vector(way)
    q = p + way * long * 0.6
    w.rod("rusted", p, q, 0.11)
    w.rod("rusted", q, q + way * long * 0.3 + Vector((0, 0, -long * 0.7)), 0.11)


def columns(w, floors, skip=lambda k, x, y: False):
    for k in range(floors):
        for x in BAY_X:
            for y in BAY_Y:
                if not skip(k, x, y):
                    w.box(SHELL, "concrete", (0.6, 0.6, 3), move(x, y, 3.4 * k + 1.6), bare="tb")


def starters(w, z, places=BAY_X):
    """The bars that wait for the next floor."""
    for x in places:
        for y in BAY_Y:
            w.rod("rusted", (x, y, z), (x + 0.2, y, z + 1.2), 0.1)


def frame_house(w):
    """A house of concrete that never got its walls: 4 floors, 14 meters."""
    for k in range(4):
        floor_slab(w, (16, 11), move(0, 0, 3.4 * (k + 1)))
    columns(w, 4)
    inside(w, -7.6, 7.6, 0, 13.4)
    w.box(SHELL, "slab", (3.4, 3.4, 15.4), move(-3, 0, 7.7))
    starters(w, 13.8)


def frame_house2(w):
    """The same, after years of rain: rust ran down from its bars, and dirt stands at its foot."""
    frame_house(w)
    for side in (-1, 1):
        for i, (x, top, long) in enumerate(((-6.1, 13.8, 5.2), (-1.2, 10.4, 2.6), (3.9, 13.8, 7.8), (6.6, 7.0, 3.1), (1.1, 3.6, 2.2))):
            # A run is widest where it starts.
            points = [(x - 0.55, side * 5.56, top), (x + 0.55, side * 5.56, top), (x + 0.12, side * 5.56, top - long)]
            w.flat("rusted" if i % 3 else "dark", points, [(0, 1, 2), (2, 1, 0)])
        for x in (-7.4, 2.5):
            w.box("rusted", "rust", (0.66, 0.1, 2.4), move(x, side * 5.34, 1.2), (0.6, 1), bare="b")


def frame_house_sag(w):
    """A floor gave way: it hangs in a V, and what stood on it slid into the middle."""
    for k in (0, 3):
        floor_slab(w, (16, 11), move(0, 0, 3.4 * (k + 1)))
    for k in (1, 2):
        drop = 2.5 if k == 1 else 1.4
        for side in (-1, 1):
            lean = math.degrees(math.atan2(drop, 8))
            floor_slab(w, (math.hypot(8, drop), 11), move(side * 4, 0, 3.4 * (k + 1) - drop / 2) @ turn(-side * lean, "Y"))
    columns(w, 4, lambda k, x, y: abs(x) < 3 and k in (1, 2))
    for x in (-2.5, 2.5):
        for y in BAY_Y:  # the ones that broke, still on their bars
            w.box(SHELL, "concrete", (0.6, 0.6, 2.2), move(x, y, 5.2) @ turn(17 if x < 0 else -24, "Y"))
            bent(w, (x, y, 9.8), (0.4 if x < 0 else -0.4, 0, -0.6), 1.6)
    inside(w, -7.6, 7.6, 0, 3.2)
    inside(w, -7.6, -4, 3.2, 13.4)
    inside(w, 4, 7.6, 3.2, 13.4)
    debris(w, 0, -2, 4.2, 3.2, 1.6, 9)
    starters(w, 13.8)


def frame_house_torn(w):
    """Something tore off its upper corner: the floors end ragged, and their bars hang out."""
    floor_slab(w, (16, 11), move(0, 0, 3.4))
    floor_slab(w, (16, 11), move(0, 0, 6.8))
    for k, end in ((2, 1.5), (3, -3.5)):
        z = 3.4 * (k + 1)
        floor_slab(w, (end + 8, 11), move((end - 8) / 2, 0, z))
        for i, y in enumerate((-4.4, -1.6, 1.4, 4.2)):
            reach = 0.6 + (i * 5 + k) % 4 * 0.7
            floor_slab(w, (reach, 2.6), move(end + reach / 2 - 0.1, y, z - 0.25 * (i % 2)) @ turn(12 * (i % 3), "Y"))
            bent(w, (end + reach, y, z), (1, 0.15 * (i - 1.5), 0.25), 1.8 + 0.4 * (i % 2))
    columns(w, 4, lambda k, x, y: k >= 2 and x > (1.5 if k == 2 else -3.5))
    for x in (2.5, 7.4):
        for y in BAY_Y:
            bent(w, (x, y, 7), (0.5 if x > 5 else -0.2, 0.2, 1), 1.9)
    floor_slab(w, (7, 7), move(6.2, -1, 8.9) @ turn(38, "Y"))  # one that hangs on its bars
    inside(w, -7.6, 1.2, 0, 13.4)
    inside(w, 1.2, 7.6, 0, 6.6)
    debris(w, 4.5, -3, 7.0, 3.4, 2.4, 10)
    debris(w, 8, -5, 0, 4, 3.2, 14)
    starters(w, 13.8, (-7.4, -5))


def frame_house_down(w):
    """What a foot left of one: its floors on top of each other, the stubs of its columns and a heap, 2 to 4 meters high."""
    for k, (z, x, y, lean, tip) in enumerate(
        ((0.5, 0, 0, 4, -3), (1.5, 1.2, -0.6, -7, 6), (2.5, -1.6, 0.8, 9, 8), (3.3, 2.0, 0.2, -5, -14))
    ):
        floor_slab(w, (16 - 2.4 * k, 11 - 1.0 * k), move(x, y, z) @ turn(k * 5 - 7) @ turn(lean, "X") @ turn(tip, "Y"))
    w.box("dark", "calm", (12, 7, 2.2), move(0, 0, 1.1), bare="b")
    for i, x in enumerate(BAY_X):
        for y in BAY_Y:
            w.box(SHELL, "concrete", (0.6, 0.6, 3.4), move(x * 1.05, y * 1.1, 1.4) @ turn(i * 29 + y * 4, "Y"), bare="b")
            bent(w, (x, y, 3), (0.3 * (i - 1.5), y / 8, 0.6), 1.6)
    for x, y in ((-7, -5.5), (6, 5), (7.5, -4)):
        debris(w, x, y, 0, 3.4, 2.2, 8)


def site_scaffold(w):
    """Yellow scaffolding that was left standing in front of one bay."""
    for x in (-7.5, -2.5, 2.5, 7.5):
        for y in (-6.0, -7.3):
            w.box("ochre", "steel", (0.4, 0.4, 12.6), move(x, y, 6.3), bare="b")
    for k in range(1, 4):
        w.box("ochre", "steel", (15.6, 1.8, 0.4), move(0, -6.65, 3.4 * k + 0.1))
        w.box("ochre", "steel", (15.4, 0.3, 0.3), move(0, -7.3, 3.4 * k + 1.2))
        x = (-5, 0, 5)[k % 3]
        w.rod("ochre", (x - 2.5, -7.3, 3.4 * (k - 1) + 0.2), (x + 2.5, -7.3, 3.4 * k), 0.3)


def site_net(w):
    """An orange net against falling stones, in strips that the wind pulled apart."""
    for i, (x, low, high) in enumerate(((-6.0, 6.6, 13.8), (-3.0, 3.8, 13.8), (0.0, 5.2, 13.8), (4.6, 9.4, 13.8))):
        belly = -5.75 - 0.35 * (i % 2)
        top = [(x - 1.45, -5.6, high), (x + 1.45, -5.6, high)]
        mid = [(x - 1.3, belly, (low + high) / 2), (x + 1.2, belly, (low + high) / 2)]
        foot = [(x - 1.1, -5.7, low + 0.9), (x + 0.7, -5.7, low)]
        # A clean spot of the sheet, or the net is as brown as rust.
        column, row = CELLS["calm"]
        part = ((column + 0.4) / 4, (3 - row + 0.4) / 4, (column + 0.6) / 4, (3 - row + 0.6) / 4)
        for upper, lower in ((top, mid), (mid, foot)):
            four = [lower[0], lower[1], upper[1], upper[0]]
            w.piece("orange", four, part)
            w.piece("orange", four[::-1], part)
    w.rod("slate", (-7.6, -5.6, 13.9), (6.2, -5.6, 13.9), 0.14)
    for x in (-7.6, 6.2):  # it hangs from a rope between two poles, or it would float
        w.box("slate", "steel", (0.24, 0.24, 14), move(x, -5.6, 7), bare="b")


def flood_mast(w):
    """A lamp mast over a yard, 24 meters high, with a bank of lamps."""
    w.box("bone", "concrete", (4, 4, 0.8), move(0, 0, 0.3), (0.85, 0.85))
    levels = ((1.4, 0), (1.05, 7), (0.75, 14), (0.55, 22))
    for (h0, z0), (h1, z1) in itertools.pairwise(levels):
        a = [Vector((x * h0, y * h0, z0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b = [Vector((x * h1, y * h1, z1)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            w.bar("slate", "steel", a[k], b[k], 0.3)
            w.bar("slate", "steel", a[k], b[(k + 1) % 4], 0.16)
            w.bar("slate", "steel", b[k], b[(k + 1) % 4], 0.16)
    w.box("slate", "steel", (2.4, 2.4, 0.25), move(0, 0, 22.1))
    w.box("slate", "machine", (0.7, 5.4, 2.8), move(0.6, 0, 23.8) @ turn(16, "Y"))
    for y in (-1.8, 0, 1.8):
        for z in (-0.65, 0.65):
            w.box("light", "calm", (0.16, 1.4, 1.0), move(0.6, 0, 23.8) @ turn(16, "Y") @ move(0.45, y, z))


def car_pole(w):
    """Cars that somebody threaded onto a steel mast, 24 meters high: the sign of the car stacks."""
    w.box("slate", "steel", (5.4, 5.4, 0.7), move(0, 0, 0.3), (0.8, 0.8), cut=0.1)
    for a in range(45, 405, 90):  # four feet hold the mast up, each on a plate with a bolt
        out = turn(a) @ Vector((3.9, 0, 0))
        w.bar("slate", "steel", (out.x, out.y, 0.2), (0, 0, 4.6), 0.34, 0.6, cut=0.05)
        w.box("bone", "concrete", (1.7, 1.7, 0.7), move(out.x, out.y, 0.2) @ turn(a), (0.8, 0.8), cut=0.08)
    w.tube("slate", "machine", [(0.55, 0), (0.55, 13), (0.4, 13.3), (0.4, 23.4), (0.12, 24.6)], Matrix(), 2, 6)
    kinds = (sedan, van, sedan, sedan, van, sedan, sedan, van, sedan)
    paints = ("any", "red", "bone", "teal", "any", "bone", "red", "any", "teal")
    base, height = w.base, 5.2
    for i, (kind, paint) in enumerate(zip(kinds, paints)):
        # The mast goes in through the floor and out through the roof, and each one hangs its own way.
        lies = turn(i * 137 + 20) @ turn((-9, 13, -15, 8, 17, -12, 11, -8, 24)[i], "Y") @ turn((7, -8, 11, -13, 5, 9, -10, 12, -6)[i], "X")
        w.base = base @ move(0, 0, height) @ lies @ move((0.5, -0.7, 0.9, -0.4, 0.6, -0.9, 0.3, 0.7, -0.2)[i], 0, -0.7)
        own = Wreck(w.name, i)
        own.meshes, own.base, own.quiet = {}, w.base, w.quiet
        kind(own)
        for (color, cut), (verts, faces, uvs, round_) in own.meshes.items():
            to = w.meshes.setdefault((paint if color == "any" else "bone" if color == "red" else color, cut), ([], [], [], []))
            n = len(to[0])
            to[0].extend(verts)
            to[1].extend(tuple(n + k for k in face) for face in faces)
            to[2].extend(uvs)
            to[3].extend(round_)
        w.base = base
        w.tube("slate", "steel", [(0.6, 0), (1.0, 0.06), (1.0, 0.26), (0.6, 0.32)], move(0, 0, height + 1.15), 2, 5)
        height += 2.05 if kind is sedan else 2.4
    w.tube("any", "calm", [(0.5, 0), (0.85, 0.2), (0.85, 0.5), (0.5, 0.7)], move(0, 0, height - 0.6), 2, 6, caps="steel")


def stone_belt(w):
    """The conveyor belt of a quarry, 17 meters high: it carries stone up from a hopper and drops it onto a heap."""
    low, high = Vector((-15, 0, 1.6)), Vector((9, 0, 14.6))
    way = (high - low).normalized()
    over = Vector((-way.z, 0, way.x))
    for y in (-1.35, 1.35):  # two girders with braces between their rails
        side = Vector((0, y, 0))
        w.bar("any", "calm", low + side, high + side, 0.42, 0.3, cut=0.05)
        w.bar("any", "calm", low + side - over * 1.5, high + side - over * 1.5 - way * 1.6, 0.34, 0.26)
        for k in range(13):
            a, b = low + (high - low) * (k / 13), low + (high - low) * ((k + 0.5) / 13)
            w.bar("any", "steel", a + side, b + side - over * 1.5, 0.16)
            w.bar("any", "steel", b + side - over * 1.5, low + (high - low) * ((k + 1) / 13) + side, 0.16)
    lies = turn(-math.degrees(math.atan2(way.z, way.x)), "Y")
    middle, long = (low + high) / 2, (high - low).length
    w.box("slate", "machine", (long, 2.1, 0.22), Matrix.Translation(middle + over * 0.45) @ lies)
    for k in range(9):  # rollers under the belt, and the round bearings at their ends
        at = low + (high - low) * ((k + 0.5) / 9) + over * 0.24
        w.tube("slate", "steel", [(0.2, -1.6), (0.2, 1.6)], Matrix.Translation(at) @ turn(90, "X"), 1, 5, caps="steel")
    for at, wide in ((low, 0.75), (high, 0.95)):  # the drums at both ends
        w.tube("slate", "steel", [(wide, -1.2), (wide, 1.2)], Matrix.Translation(at) @ turn(90, "X"), 3, 4, caps="machine")
    dice = w.random
    for k in range(22):  # the stone on the belt
        at, size = low + (high - low) * ((k + 0.7) / 23) + over * 0.85, dice.uniform(0.7, 1.35)
        turned = turn(dice.uniform(0, 180)) @ turn(dice.uniform(-30, 30), "X")
        w.box("chalk", "concrete", (size * 1.3, size, size * 0.8), move(at.x, dice.uniform(-0.4, 0.4), at.z) @ turned, (0.6, 0.7), cut=0.1)
    for x, spread in ((-5, 2.4), (4.5, 3.4)):  # two trestles, wider the higher they are
        top = low.z + (x - low.x) * way.z / way.x - 1.5
        for y in (-1, 1):
            for lean in (-1, 1):  # two legs that meet at the girder, or a trestle is one thin stick from the side
                foot = Vector((x + lean * top * 0.17, y * spread, 0))
                w.bar("any", "calm", foot, (x + lean * 0.3, y * 1.35, top + lean * 0.2), 0.42, 0.4, cut=0.05)
                w.box("chalk", "concrete", (1.5, 1.4, 0.6), move(foot.x, foot.y, 0.2), (0.8, 0.8), cut=0.08)
            w.bar("any", "steel", (x - top * 0.105, y * spread * 0.88, top * 0.4), (x + top * 0.105, y * spread * 0.88, top * 0.4), 0.24)
        for k in range(2):
            z0, z1 = top * (0.12 + k * 0.42), top * (0.5 + k * 0.42)
            y0, y1 = (spread + (1.35 - spread) * z / top for z in (z0, z1))
            w.bar("any", "steel", (x, -y0, z0), (x, y1, z1), 0.2)
            w.bar("any", "steel", (x, y0, z0), (x, -y1, z1), 0.2)
    # The hopper is a funnel with thick ribs, full of stone.
    w.box("any", "rust", (4.6, 4.6, 2.6), move(-15.4, 0, 4.2) @ turn(180, "X"), (0.5, 0.5), cut=0.1)
    w.box("slate", "steel", (5.1, 5.1, 0.4), move(-15.4, 0, 5.6), cut=0.08)
    for a in range(0, 360, 90):
        for y in (-1.5, 1.5):
            p, q = turn(a) @ Vector((2.5, y, 5.5)), turn(a) @ Vector((2.1, y * 1.2, 0))
            w.bar("slate", "steel", (p.x - 15.4, p.y, p.z), (q.x - 15.4, q.y, q.z), 0.3)
    for k in range(7):
        x, y, size = dice.uniform(-1.6, 1.6), dice.uniform(-1.6, 1.6), dice.uniform(1.2, 2)
        w.box(
            "chalk", "concrete", (size * 1.2, size, size * 0.9), move(x - 15.4, y, 5.9) @ turn(k * 50) @ turn(20, "X"), (0.6, 0.7), cut=0.12
        )
    # The cabin for its motor at the top, and a walkway beside the belt.
    w.box("any", "vents", (2.6, 3.4, 2.1), Matrix.Translation(high - way * 2.2 + over * 1.9) @ lies, (0.94, 0.94), cut=0.1)
    w.bar("any", "hazard", high + over * 0.1 + Vector((0, -1.7, 0)), high + over * 0.1 + Vector((0, 1.7, 0)), 0.6)
    walk = Vector((0, 2.15, 0))
    w.bar("slate", "steel", low + walk + way * 3, high + walk - way * 2, 0.12, 1.1)
    for z in (0.6, 1.1):
        w.rod("any", low + walk + way * 3 + Vector((0, 0.5, z)), high + walk - way * 2 + Vector((0, 0.5, z)), 0.1)
    for k in range(9):
        at = low + walk + way * (3 + k * (long - 5) / 8) + Vector((0, 0.5, 0))
        w.rod("any", at, at + Vector((0, 0, 1.1)), 0.1)
    # The heap under its end: a cone with a rough skin, and larger stones around its foot.
    ring, rows = 20, 7
    skin = [[None] * (rows + 1) for _ in range(ring + 1)]
    for i in range(ring + 1):
        a = 2 * math.pi * (i % ring) / ring
        for j in range(rows + 1):
            t = j / rows
            bumps = 1 + 0.12 * math.sin(a * 3 + j * 1.9) + 0.09 * math.sin(a * 7 + j * 4.1) + 0.06 * math.sin(a * 5 - j * 2.7)
            far = 8.4 * math.cos(t * math.pi / 2) ** 0.9 * bumps * (1 - 0.12 * t)
            skin[i][j] = Vector((11.2 + math.cos(a) * far, math.sin(a) * far * 0.92, -0.3 + 7.4 * t))
    # One piece of the sheet for all of it: with several, their seams ran over the heap like tiles.
    w.surface("chalk", "concrete", skin, (ring, rows))
    for k in range(34):
        a, t = k * 2.4, dice.uniform(0, 0.75)
        far, size = (
            8.2 * math.cos(t * math.pi / 2) ** 0.9 * (1 - 0.12 * t) + dice.uniform(-0.3, 0.7),
            dice.uniform(0.7, 1.9) * (1 - t * 0.5),
        )
        at = move(11.2 + math.cos(a) * far, math.sin(a) * far * 0.92, 7.4 * t + size * 0.1)
        w.box(
            "chalk", "concrete", (size * 1.3, size, size * 0.85), at @ turn(k * 71) @ turn(dice.uniform(-28, 28), "X"), (0.62, 0.7), cut=0.1
        )


def mech_hand(w):
    """The hand and the forearm of a dead mech, which reach 17 meters out of the sand."""
    # wrecks.py takes the small things from this file, so this can't be at the top.
    from wrecks import cable, piston, wide_hand

    arm = turn(-17, "Y") @ turn(9, "X")
    w.tube("slate", "machine", [(1.75, -1), (1.75, 8.2)], arm, 6, 4)
    # Three shells of armor that get narrower, with dark gaps where the machine shows.
    for low, high, wide, paint in ((-1.4, 2.4, 3.05, "any"), (5.4, 6.4, 2.6, "any")):
        w.armor(paint, (wide * 1.55, wide * 1.3, high - low), arm @ move(0, 0, (low + high) / 2), (0.92, 0.92), thick=0.09, holes=0.12)
        w.tube(
            "slate",
            "steel",
            [(wide * 0.76, 0), (wide * 0.82, 0.08), (wide * 0.82, 0.36), (wide * 0.76, 0.44)],
            arm @ move(0, 0, high),
            6,
            4,
        )
    w.box("bone", "calm", (4.2, 3.5, 0.5), arm @ move(0, 0, 2.75), (0.96, 0.96), cut=0.08)
    for y in (-1, 1):  # pistons from the arm to the hand, on both sides
        for x in (-1.15, 1.15):
            piston(w, arm @ Vector((x, y * 1.75, 3.4)), arm @ Vector((x * 1.1, y * 1.35, 8.5)), 0.3, 0.42)
    for k, (x, y) in enumerate(((2.35, 0.5), (2.3, -0.6), (-2.35, 0.2), (-2.25, -0.8))):
        cable(w, "slate", [arm @ Vector((x, y, 2.4)), arm @ Vector((x * 1.35, y * 1.4, 5)), arm @ Vector((x * 0.8, y, 7.8))], 0.2, 5, 4)
    # The wrist is a drum between two cheeks.
    w.tube("slate", "machine", [(1.25, -1.9), (1.25, 1.9)], arm @ move(0, 0, 7.7) @ turn(90, "Y"), 5, 4, caps="steel")
    for x in (-1.75, 1.75):
        w.tube(
            "any", "calm", [(1.5, -0.25), (1.6, -0.12), (1.6, 0.12), (1.5, 0.25)], arm @ move(x, 0, 7.7) @ turn(90, "Y"), 5, 4, caps="steel"
        )
    wide_hand(w, "any", arm @ move(0, 0, 8.2) @ turn(8, "Y") @ turn(9, "X"), 6)
    # One plate came loose from the arm and hangs by its upper edge. Behind it are ribs and pipes.
    loose = arm @ move(0, -2.35, 5.2) @ turn(-24, "X") @ turn(7, "Y")
    w.box("any", "patched", (3.4, 0.3, 3.0), loose @ move(0, 0, -1.4), (0.94, 1), cut=0.09)
    w.box("slate", "vents", (3.0, 0.12, 2.6), loose @ move(0, 0.2, -1.4))
    for z in (3.0, 3.7, 4.4, 5.1):
        w.box("slate", "steel", (3.7, 3.5, 0.24), arm @ move(0, 0, z), cut=0.05)
    dice = w.random
    for k in range(9):  # what fell off it
        a, far, size = k * 2.4, dice.uniform(3.6, 6.2), dice.uniform(0.7, 1.7)
        lies = turn(dice.uniform(0, 180)) @ turn(dice.uniform(-25, 25), "X")
        w.box(
            "any" if k % 3 else "slate",
            "steel",
            (size * 1.6, size, 0.3),
            move(math.cos(a) * far, math.sin(a) * far, 0.2) @ lies,
            (0.9, 0.8),
            cut=0.05,
        )


def crate(w, size, frame):
    w.box("old_ochre", "steel", (size, size, size * 0.85), frame @ move(0, 0, size * 0.43), cut=0.08, bare="b")
    for z in (0.12, 0.74):
        w.box("rusted", "rust", (size * 1.06, size * 1.06, size * 0.12), frame @ move(0, 0, size * z), bare="b")


def barrel(w, paint, frame):
    w.tube(paint, "calm", [(0.45, 0), (0.55, 0.35), (0.55, 1.15), (0.45, 1.5), (0.1, 1.5)], frame, 2, 4)
    w.tube("slate", "steel", [(0.56, 0.7), (0.63, 0.76), (0.56, 0.84)], frame, 2, 4)


def yard(w):
    """What stands against the wall of a house: crates, barrels and a bush. Its wall is along +Y."""
    crate(w, 1.5, move(-2.4, 0.2) @ turn(8))
    crate(w, 1.1, move(-1.0, 0.0) @ turn(-21))
    crate(w, 1.0, move(-2.3, 0.2, 1.3) @ turn(33))
    barrel(w, "red", move(0.6, 0.3))
    barrel(w, "teal", move(1.8, 0.1))
    bush(w, 3.4, 0)


def bush(w, x, y):
    """A dry bush: a few clumps of thin, bent leaves."""
    for _ in range(11):
        a, far, high = w.random.uniform(0, 6.28), w.random.uniform(0.4, 1.3), w.random.uniform(0.8, 1.9)
        foot = Vector((x + w.random.uniform(-0.4, 0.4), y + w.random.uniform(-0.4, 0.4), 0))
        w.rod("mark_lime", foot, foot + Vector((math.cos(a) * far, math.sin(a) * far, high)), 0.24)


def yard2(w):
    """An awning on two posts over a bench, and a barrel. Its wall is along +Y."""
    for x in (-2.2, 2.2):
        w.rod("slate", (x, -1.1, 0), (x, -1.1, 2.4), 0.2)
    for i in range(6):  # striped cloth
        w.box("red" if i % 2 else "bone", "calm", (0.8, 2.4, 0.14), move(-2.0 + i * 0.8, 0, 2.65) @ turn(16, "X"))
        w.box("red" if i % 2 else "bone", "calm", (0.62, 0.08, 0.34), move(-2.0 + i * 0.8, -1.2, 2.15))
    w.box("old_ochre", "steel", (2.8, 0.7, 0.14), move(-0.3, 0.4, 0.62))
    w.box("old_ochre", "steel", (2.8, 0.12, 0.6), move(-0.3, 0.78, 1.1) @ turn(-10, "X"))
    for x in (-1.5, 0.9):
        w.box("slate", "steel", (0.16, 0.6, 0.6), move(x, 0.4, 0.3), bare="b")
    barrel(w, "ochre", move(2.8, 0.3))
    crate(w, 0.9, move(-3.1, 0.2) @ turn(14))


def yard3(w):
    """A water tank on its stand, pipes and crates. Its wall is along +Y."""
    for x, y in ((-0.8, -0.6), (0.8, -0.6), (-0.8, 0.6), (0.8, 0.6)):
        w.rod("slate", (x, y, 0), (x, y, 1.8), 0.22)
    w.tube("faded", "calm", [(0.3, 1.8), (1.15, 1.95), (1.15, 3.9), (0.3, 4.2)], Matrix(), 3, 4)
    w.tube("slate", "steel", [(1.17, 2.7), (1.28, 2.82), (1.17, 2.95)], Matrix(), 3, 4)
    w.rod("rusted", (1.1, 0, 2.1), (1.6, 0, 0), 0.24)
    crate(w, 1.3, move(2.6, 0.1) @ turn(-12))
    barrel(w, "slate", move(-2.2, 0.2))
    barrel(w, "red", move(-2.6, -1.1, 0.55) @ turn(40) @ turn(90, "X"))
    bush(w, -3.8, 0.2)


# --- what a mech stepped on -------------------------------------------------------------------------------------------

# Only squeezed (FLAT), a house was a clean white sticker. These keep the shape of the foot instead: a hollow with the heel and
# the toes in it, a wall around it that was pushed up, folds that run around it, and ends that still stand and lean in.


def ridge(t):
    """A fold with a sharp crest: from 0 up to 1 and back for each whole number."""
    return 1 - abs(2 * (t % 1) - 1)


# How far outside of a foot the wall around its hollow starts and ends, and from there how far it is from each crest to the next
# valley, in meters.
SOLE, LIP, CREASE = -0.34, 0.12, 1.0


def trample(w, high, foot, stands, reach=6.0, floor=0.45, rim=1.5, fold=0.8, cell=0.75, dirt=("dark", "rusted")):
    """Presses the shape of a foot into everything drawn so far, which is `high` meters tall. `foot` is where the foot came down,
    where it pointed and how long it is. Beside it the thing is `rim` meters over the bottom of the hollow, which is a `floor`
    over the ground, and `reach` meters further out it still stands with the share `stands` of its height. `dirt` are the paints
    of the wall around the hollow and of the bottom of the folds."""
    fx, fy, turned, size = foot
    unit, back, out_of = size / 20, w.base.inverted(), turn(-turned)

    def off(p):
        """How far a place is outside of the foot, below 0 in it. Further out the folds wander."""
        q = out_of @ Vector((p.x - fx, p.y - fy, 0))
        d = float(outside_foot(q.x / unit, q.y / unit)) * unit
        return d + 0.8 * min(1.0, max(0.0, d / 2)) * noise.noise(Vector((p.x * 0.3, p.y * 0.3, 4.4)))

    lines = (-0.95, SOLE, LIP, *(LIP + CREASE * k for k in range(1, 9)))

    def beside(p):
        """The place itself, or if one of the `lines` around the foot runs near it, the nearest place on that line: so the wall
        around the hollow and every fold follow the heel and the toes, and not the grid of the faces."""
        d = off(p)
        to = min(lines, key=lambda line: abs(line - d))
        way = Vector((off(p + Vector((0.05, 0, 0))) - d, off(p + Vector((0, 0.05, 0))) - d, 0))
        if abs(to - d) > cell * 0.62 or way.length < 0.01:
            return p, d
        return p + way.normalized() * (to - d), to

    def pressed(p):
        p, d = beside(p)
        share = p.z / high
        rough = noise.noise(Vector((p.x * 0.23, p.y * 0.23, 1.7)))
        fine = noise.noise(Vector((p.x * 0.9, p.y * 0.9, p.z * 0.5)))
        away = Vector((p.x - fx, p.y - fy, 0))
        away = away.normalized() if away.length > 0.01 else Vector((1, 0, 0))
        if d < -0.3:  # the sole left two sets of creases across each other
            up = floor + 0.3 * ridge(p.x * 0.42 + rough) + 0.16 * fine
            pull = 0.0
        else:
            far = min(1.0, max(0.0, d / reach))
            rise = min(1.0, (d + 0.3) / 0.45)
            torn_ = rim * (0.75 + 1.1 * max(0.0, rough + 0.35)) * math.exp(-max(0.0, d - 0.2) / 1.6)
            up = floor + rise * (rim * 0.55 + torn_)
            up += max(0.0, high * stands - up) * far * far * (3 - 2 * far)
            # Folds around the foot, close together beside it and flatter further out.
            up += rise * fold * (ridge((d - LIP) / CREASE / 2 + 0.5) - 0.4) * (1 - 0.45 * far) * (0.8 + rough) + 0.2 * fine
            pull = 0.42 * (1 - far) + 0.75 * max(0.0, stands * share) * far * (1.25 - far)
        gone = 1 - min(1.0, up / high)
        # Walls that lose their height fold up like paper, in and out.
        out = 0.62 * gone * (ridge(p.z * 2.6 / high + rough) - 0.45) * min(1.0, p.z * 1.5)
        return Vector((p.x, p.y, max(0.02, up * share))) + away * (out - pull * share)

    old, w.meshes = w.meshes, {}
    for (paint, _), (verts, faces, uvs, round_) in old.items():
        seen = {}
        for face, uv, soft in zip(faces, uvs, round_):
            p = [back @ verts[i] for i in face]
            if len(p) == 4:
                wide = max((p[1] - p[0]).length, (p[2] - p[3]).length)
                tall = max((p[3] - p[0]).length, (p[2] - p[1]).length)
                thin = min(wide, tall) < 0.5  # beams and rails only bend along their length
                nx, ny = (max(1, min(60, math.ceil(v / (cell * (1.7 if thin else 1)) - 0.05))) for v in (wide, tall))
                grid = [
                    [(p[0].lerp(p[1], i / nx).lerp(p[3].lerp(p[2], i / nx), j / ny), i / nx, j / ny) for i in range(nx + 1)]
                    for j in range(ny + 1)
                ]
                (a, b), (c, d), (e, f), (g, h) = uv
                mix = lambda u, v, k0, k1, k2, k3: (k0 * (1 - u) + k1 * u) * (1 - v) + (k3 * (1 - u) + k2 * u) * v
                small = [[grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]] for j in range(ny) for i in range(nx)]
                small = [([q for q, *_ in four], [(mix(u, v, a, c, e, g), mix(u, v, b, d, f, h)) for _, u, v in four]) for four in small]
            else:
                small = [(p, uv)]
            if len(small[0][0]) == 4:  # in two halves, or a bent one shades like a pillow
                small = [([four[k] for k in ks], [at[k] for k in ks]) for four, at in small for ks in ((0, 1, 2), (0, 2, 3))]
            for four, at in small:
                middle_, deep = sum(four, Vector()) / len(four), [beside(q)[1] for q in four]
                to = paint
                if middle_.z > high * 0.25 and paint not in ("slate", "dark"):
                    if min(deep) < (SOLE + LIP) / 2 < max(deep):
                        to = dirt[0]
                    elif -0.95 - cell * 0.5 < min(deep) and max(deep) < 0:  # in the corner at its bottom
                        to = dirt[1]
                mesh = w.meshes.setdefault((to, 0.0), ([], [], [], []))
                ring = []
                for q in four:
                    key = (to, round(q.x, 2), round(q.y, 2), round(q.z, 2))
                    if key not in seen:
                        seen[key] = len(mesh[0])
                        mesh[0].append(w.base @ pressed(q))
                    ring.append(seen[key])
                if len(set(ring)) < 3:
                    continue
                mesh[1].append(tuple(ring))
                mesh[2].append(tuple(at))
                mesh[3].append(soft or len(ring) == 3)


def flap(w, paint, kind, at, long, wide, curl=60):
    """A strip of sheet metal that was torn loose at `at` and curls up along X, ragged and narrower to its end."""
    dice, count, here, thick = w.random, 4, at, 0.11
    rings = []
    for i in range(count + 1):
        a, b = (wide / 2 * (1 - 0.17 * i) * dice.uniform(0.75, 1.15) for _ in range(2))
        rings.append([here @ Vector(p) for p in ((0, -a, 0), (0, b, 0), (0, b, thick), (0, -a, thick))])
        here = here @ move(long / count) @ turn(-curl / count * dice.uniform(0.5, 1.6), "Y") @ turn(dice.uniform(-12, 12), "X")
    for (a0, b0, c0, d0), (a1, b1, c1, d1) in itertools.pairwise(rings):
        w.face(paint, kind, (d0, d1, c1, c0))
        w.face(paint, kind, (b0, b1, a1, a0))
        w.face(paint, "steel", (a0, a1, d1, d0))
        w.face(paint, "steel", (c0, c1, b1, b0))
    for a, b, c, d in (rings[0][::-1], rings[-1]):
        w.face(paint, "steel", (a, b, c, d))


def flaps(w, paint, kind, foot, places, rise=1.5):
    """Torn sheets that stand up around a foot. `places` are (ahead, aside, way) in the units of the foot."""
    fx, fy, turned, size = foot
    here = move(fx, fy) @ turn(turned)
    for ahead, aside, way in places:
        p = here @ Vector((ahead * size / 20, aside * size / 20, 0))
        long = w.random.uniform(0.8, 1.35) * rise
        flap(w, paint, kind, move(p.x, p.y, w.random.uniform(1.0, 1.5)) @ turn(turned + way) @ turn(-38, "Y"), long, long * 0.95, 80)


def litter(w, paints, long, wide, count, reach=4.4):
    """What broke off, on the ground at most `reach` meters around a thing: bent sheets, lumps of wall and bars."""
    dice = w.random
    for i in range(count):
        side, share = dice.randrange(4), dice.uniform(-0.55, 0.55)
        off = dice.uniform(0.5, reach) * dice.uniform(0.4, 1)
        x, y = (share * long, (wide / 2 + off) * (side - 2)) if side in (1, 3) else ((long / 2 + off) * (side - 1), share * wide)
        size, at = dice.uniform(0.45, 1.25), turn(dice.uniform(0, 360))
        paint, kind = paints[i % len(paints)]
        if i % 3 == 0:
            flap(w, paint, kind, move(x, y, 0.12) @ at @ turn(dice.uniform(-14, 4), "Y"), size * 2.2, size * 1.3, dice.uniform(-20, 75))
        elif i % 3 == 1:
            lies = at @ turn(dice.uniform(-28, 28), "X") @ turn(dice.uniform(-22, 22), "Y")
            w.box(paint, kind, (size * 1.5, size, size * 0.55), move(x, y, size * 0.2) @ lies, (dice.uniform(0.55, 0.9),) * 2, bare="b")
        else:
            tip = Vector((x, y, 0.15)) + at @ Vector((size * 2.4, 0, dice.uniform(0, 1.1)))
            w.bar("slate", "steel", (x, y, 0.15), tip, 0.17)


def flats_crushed(w):
    """The largest house of a town with a footprint in its roof. Both ends still stand, and lean in over it."""
    foot = (0.6, 0.2, 9, 12.6)
    w.box("bone", "front", (24, 10, 11), move(0, 0, 5.5), bare="bt", ends="concrete")
    w.box("any", "ribbed", (24.6, 10.6, 0.7), move(0, 0, 11.2), bare="b")
    for x in (-8.6, 9.6):
        w.box("slate", "machine", (2, 1.6, 1.3), move(x, 1.5, 12.1))
    trample(w, 11.5, foot, 0.62, reach=5.5)
    flaps(w, "any", "ribbed", foot, ((-12.6, 1, 180), (-4, 5.6, 100), (10.6, 0.5, 0), (7, 9.4, 45), (-3, -6, -110), (6.8, -9.2, -50)))
    for i in range(9):  # what is left of its floors sticks out of the folds
        x, side = -8 + i * 2 + w.random.uniform(-0.6, 0.6), (-1, 1)[i % 2]
        w.bar(
            "slate",
            "steel",
            (x, side * 4, 1.2),
            (x + w.random.uniform(-1, 1), side * w.random.uniform(5.6, 7), w.random.uniform(0.9, 2.9)),
            0.17,
        )
    litter(w, (("any", "ribbed"), ("bone", "concrete"), ("bone", "slab")), 24, 10, 20)


def house_crushed(w):
    """A small house with the toes of a foot in it. The end behind the heel stands."""
    foot = (1.6, -0.3, 172, 10.4)
    walls(w, 11, 8, 6, "any")
    skirt(w, 11, 8)
    for side in (0, 180):  # its roof without the boards under it, which would come through the folds
        w.face("red", "ribbed", [turn(side) @ Vector(p) for p in ((-5.8, -4.3, 5.75), (5.8, -4.3, 5.75), (5.8, 0, 9.4), (-5.8, 0, 9.4))])
        w.face("any", "concrete", [turn(side) @ Vector(p) for p in ((5.5, -4, 6), (5.5, 4, 6), (5.5, 0.01, 9.4), (5.5, -0.01, 9.4))])
    trample(w, 9.4, foot, 0.66, reach=4.2, floor=0.4, rim=1.25, fold=0.65, cell=0.65)
    flaps(w, "red", "ribbed", foot, ((-4, 5.6, 100), (10.2, 0.5, 0), (-3, -6, -110), (6.8, -9.0, -50)), 1.3)
    litter(w, (("red", "ribbed"), ("any", "concrete"), ("any", "slab")), 11, 8, 17, 4)


def hall_crushed(w):
    """A workshop with a whole foot in it. Its gables still stand, and between them the roof hangs down into the hollow."""
    foot = (-1, 0.3, -8, 17)
    walls(w, 32, 15, 9, "any", "ribbed")
    skirt(w, 32, 15, 0.7, 1.4)
    for side in (0, 180):  # its roof without the boards under it, which would come through the folds
        w.face(
            "old_slate", "ribbed", [turn(side) @ Vector(p) for p in ((-16.4, -8, 8.8), (16.4, -8, 8.8), (16.4, 0, 12.4), (-16.4, 0, 12.4))]
        )
        w.face("bone", "concrete", [turn(side) @ Vector(p) for p in ((16, -7.5, 9), (16, 7.5, 9), (16, 0.01, 12.4), (16, -0.01, 12.4))])
        w.box("ochre", "ribbed", (0.3, 6.4, 6), turn(side) @ move(16.05, 0, 3), bare="b")
    trample(w, 12.4, foot, 0.7, reach=6.5, floor=0.5, rim=1.7, fold=0.95, cell=1.0)
    flaps(
        w,
        "old_slate",
        "ribbed",
        foot,
        ((-12.6, 1, 180), (-4, 5.6, 100), (10.6, 0.5, 0), (7, 9.4, 45), (-3, -6, -110), (6.8, -9.2, -50)),
        2.2,
    )
    for i in range(10):  # its frame sticks out of the folds
        x, side = -11 + i * 2.4 + w.random.uniform(-0.6, 0.6), (-1, 1)[i % 2]
        w.bar(
            "rusted",
            "steel",
            (x, side * 6, 1.4),
            (x + w.random.uniform(-1.5, 1.5), side * w.random.uniform(7.8, 9.5), w.random.uniform(1.2, 4)),
            0.26,
        )
    litter(w, (("old_slate", "ribbed"), ("any", "ribbed"), ("bone", "concrete")), 32, 15, 20)


def tank_crushed(w):
    """A tank for oil that a mech stepped on like on a tin can: its wall folded up in rings around the foot."""
    foot = (0.4, 0.3, 24, 14.5)
    footing(w, 9)
    # Its faces are as small as trample() cuts them, or two rings that are cut into different numbers leave holes between them.
    w.tube("any", "calm", [(9, 0), (9, 2.8), (9, 5.6), (9, 8.4), (8.8, 8.6)], Matrix(), 12, 6)
    w.tube("any", "skin", [(8.8 - k * 0.773, 8.6 + k * 0.118) for k in range(12)], Matrix(), 12, 6)
    w.tube("slate", "steel", [(9.02, 7.9), (9.4, 8.0), (9.4, 8.35), (9.02, 8.45)], Matrix(), 6, 6)
    spiral(w, "ochre", 9, 0, 8.4)
    trample(w, 9.2, foot, 0.5, reach=4.4, floor=0.5, rim=1.5, fold=0.9, cell=0.8)
    flaps(w, "any", "calm", foot, ((-12.6, 1, 180), (-4, 5.6, 100), (10.6, 0.5, 0), (-3, -6, -110), (6.8, -9.2, -50)), 1.7)
    litter(w, (("any", "calm"), ("rusted", "rust"), ("any", "calm")), 18, 18, 18)


def boxcar_crushed(w):
    """A freight wagon that a foot broke in the middle: both ends rear up from the hollow."""
    foot = (0.3, 0.4, 68, 9.6)
    w.box("slate", "steel", (16, 2.8, 0.7), move(0, 0, 1.25))
    for x in (-5.3, 5.3):
        w.box("slate", "machine", (3.4, 1.9, 1), move(x, 0, 0.55))
    w.box("any", "ribbed", (15.6, 2.9, 2.9), move(0, 0, 3.05), ends="calm", bare="b")
    trample(w, 4.5, foot, 0.98, reach=4.6, floor=0.4, rim=0.75, fold=0.4, cell=0.45)
    flaps(w, "any", "ribbed", foot, ((-3, 5.4, 105), (4, -8.8, -60), (4, 8.8, 60), (-3, -5.8, -105)), 1.4)
    litter(w, (("any", "ribbed"), ("rusted", "rust"), ("any", "calm")), 16, 3, 16, 4)


def hold_crushed(w):
    """The middle of a coaster under a foot: its sides burst outward, its deck and its freight lie folded in the hollow."""
    foot = (0.2, 0.2, 6, 12.4)
    hull(w, [(-10, 5, 5.6), (-5, 5, 5.6), (0, 5, 5.6), (5, 5, 5.6), (10, 5, 5.6)])
    torn(w, 10, 5, 5.6, 1)
    torn(w, -10, 5, 5.6, -1)
    for x in (-5, 5):
        w.box("ochre", "calm", (8.6, 7.4, 1.1), move(x, 0, 6.1), bare="b")
    for i, y in enumerate((-2.4, 0, 2.4)):
        w.box(FREIGHT[i], "ribbed", BOX, move(-5.6 + i * 0.6, y, 7.4), bare="b")
    trample(w, 6.6, foot, 0.8, reach=4.6, floor=0.5, rim=1.5, fold=0.8, cell=0.7)
    flaps(w, "any", "calm", foot, ((-12.6, 1, 180), (-4, 5.8, 100), (10.6, 0.5, 0), (7, 9.4, 45), (-3, -6, -110), (6.8, -9.2, -50)), 1.8)
    for i in range(8):  # its frames
        x, side = -8 + i * 2.2, (-1, 1)[i % 2]
        w.bar(
            "red",
            "rust",
            (x, side * 3.6, 0.6),
            (x + w.random.uniform(-1, 1), side * w.random.uniform(5.6, 7), w.random.uniform(1.4, 3.2)),
            0.26,
        )
    litter(w, (("any", "calm"), ("red", "rust"), ("ochre", "calm")), 20, 10, 20)


# Who wears which of them. What isn't here is squeezed flat (FLAT).
CRUSHED = {
    "flats": "flats_crushed",
    "house": "house_crushed",
    "barn": "house_crushed",
    "hall": "hall_crushed",
    "tank": "tank_crushed",
    "tank_sunk": "tank_crushed",
    "boxcar": "boxcar_crushed",
    "opencar": "boxcar_crushed",
    "tankcar": "boxcar_crushed",
    "hold": "hold_crushed",
}


def stamped(name, frame):
    """What one of the small things is after a mech stepped on it, and its place."""
    if name not in CRUSHED:
        return name, frame @ FLAT
    if name.startswith("tank") and name != "tankcar":  # round, so no two in a row have to show the foot from the same side
        frame = frame @ turn(round(frame.translation.x * 37 + frame.translation.y * 53) % 360)
    return CRUSHED[name], frame


PROPS = {
    f.__name__: f
    for f in (
        cottage, cottage2, cottage3, house, house2, house3, ruin, flats, flats_torn, church, shop, pumps, barn, hall, watertower, silo, tank, tall_tank, ball, cans, cans2, cans3, cans_low, cans_low2, cans_high, cans_high2, box, box2, sedan, van,
        bus, truck, truck_flat, truck_red, truck_blue, truck_ochre, boxcar, tankcar, opencar, engine, bow, hold, stern, tug, boat, quay_crane, mast_crane, digger, dumper, dish,
        transformer, pylon, pole, street_lamp, stack_pipe, column, oven, pipes, pump, cooler, cabin, fence, garden, frame_house, frame_house2, frame_house_sag, frame_house_torn, frame_house_down,
        site_scaffold, site_net, beacon, hall_torn, tank_sunk, tank_torn, flood_mast, yard, yard2, yard3, car_pole, stone_belt, mech_hand,
        flats_crushed, house_crushed, hall_crushed, tank_crushed, boxcar_crushed, hold_crushed,
    )
}  # fmt: skip


# Thin towers, which a mech knocks over. It stamps everything else flat (src/client/SmallThings.luau).
FALLS = {"beacon", "silo", "quay_crane", "mast_crane", "pylon", "pole", "street_lamp", "stack_pipe", "column", "flood_mast", "car_pole"}


# How high something that people built may be, in meters: the hip of a mech of normal size. Thin towers reach its chest.
HIP, CHEST = 18, 28.5


def made(name):
    """One of the small things as a Wreck, in studs of the drawn map."""
    w = Wreck(name, 7)
    PROPS[name](w)
    high = max(v.z for verts, *_ in w.meshes.values() for v in verts) / METER[0][0]
    if high > (CHEST if name in FALLS or name == "church" else HIP):
        raise ValueError(f"{name} is {high:.0f} meters high, too much beside a mech")
    return w


MADE = {}


def gather(w):
    """Draws the small things of a wreck into its own meshes, for a picture of it."""
    for name, frame, paint in w.props:
        thing = MADE.setdefault(name, made(name))
        here = frame @ thing.base.inverted()
        mirrored = here.determinant() < 0
        for (own, cut), (verts, faces, uvs, round_) in thing.meshes.items():
            to = w.meshes.setdefault((paint if own == "any" else own, cut), ([], [], [], []))
            n = len(to[0])
            to[0].extend(here @ v for v in verts)
            order = -1 if mirrored else 1
            to[1].extend(tuple(n + i for i in face)[::order] for face in faces)
            to[2].extend(uv[::order] for uv in uvs)
            to[3].extend(round_)
    w.props = []


if __name__ == "__main__":  # how high, how long and how heavy each is
    for name in PROPS:
        w = made(name)
        places = [v / w.base[0][0] for verts, *_ in w.meshes.values() for v in verts]
        size = [max(p[k] for p in places) - min(p[k] for p in places) for k in range(3)]
        faces = sum(len(f) - 2 for _, polygons, *_ in w.meshes.values() for f in polygons)
        print(
            f"{name:14s} {size[0]:5.1f} x {size[1]:5.1f} m, {max(p.z for p in places):5.1f} high {faces:5d} triangles, {len({p for p, _ in w.meshes})} paints"
        )
