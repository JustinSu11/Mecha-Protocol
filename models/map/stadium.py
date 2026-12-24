"""The arena wall: a show stadium in 48 straight segments, full of spectators, rebuilt after every match.

Real references (ideas and proportions only): steep upper bowls, ribbon boards and cantilever roofs with a strut behind
  https://www.aia.org/design-excellence/award-winners/sofi-stadium-and-hollywood-park
  https://www.dezeen.com/2026/07/17/historic-stadium-architecture/
the Colosseum's stacked outer arcades, cornices and masts
  https://www.thecollector.com/engineering-marvels-of-the-colosseum/
  https://en.wikipedia.org/wiki/Velarium
and the loud TV-show look of the Capitol
  https://www.wallpaper.com/art/film/inside-the-design-of-panem-the-dystopian-world-of-the-hunger-games

A segment's frame: x along the wall, y outward, z up, the inner foot at y = 0. Every kind has the same two ends.
"""

import math
import random

import bpy  # noqa: F401  mathutils comes with it
from mathutils import Matrix, Vector

from wrecks import GROW, Wreck, describe, frame, move, pieces, turn

SEGMENTS = 48
RADIUS = 3104.0
HALF = math.tan(math.pi / SEGMENTS)
# The screen's glass in the segment's frame: x0, x1, and the y and z of its lower and of its upper edge.
SCREEN = (-150.0, 150.0, -8.0, 184.0, -20.0, 334.0)

# The seating decks. Each: (y, z) of its front edge's foot. A deck is a ribbon board, a rake of seats that goes DECK_RUN back
# and DECK_RISE up, and a shaded walk behind it, under the next deck. Above some decks lies a floor of glass boxes.
TILE = 46.0  # what the crowd picture covers, in studs
BOARD, DECK_RUN, DECK_RISE, PITCH, BOXES = 3.0, 18.0, 20.0, 30.0, 8.5
BOXED = (1, 3)
DECKS = [(11.0 + 12.0 * k, 137.0 + PITCH * k + BOXES * sum(b < k for b in BOXED)) for k in range(7)]
FLOOR = 4.1
STEPS, STANDING = 5, 4.6
NOSE = 3.3  # how far the steps stand out from the line that a deck rises along
ARCADES = (10, 76, 150, 224, 298)  # the feet of the outside's storeys of arched windows
# Bright places of the live picture (its 0 to 1). The ribbon boards are part of the "screen" mesh and show a patch each.
PATCHES = ((0.375, 0.905), (0.805, 0.155), (0.555, 0.455), (0.855, 0.865))


def hw(y):
    """Half the width of a segment at depth y, so that neighbours meet."""
    return (RADIUS + y) * HALF


def free(w, paint, points, uv):
    """A face with UVs of its own, which may run beyond 0 to 1."""
    verts, faces, uvs, round_ = w._mesh(paint, 0.0)
    n = len(verts)
    verts.extend(w.base @ Vector(p) for p in points)
    faces.append((n, n + 1, n + 2, n + 3))
    uvs.append(tuple(uv))
    round_.append(False)


def strip(w, paint, kind, a, b, parts=1, out=False):
    """A band over the whole width from a = (y, z) up to b. `kind` can be a list that the panels take in turn.

    It is seen from the arena, or with `out` from outside.
    """
    kinds = kind if isinstance(kind, list) else [kind]
    s = -1 if out else 1
    for i in range(parts):
        t0, t1 = 2 * i / parts - 1, 2 * (i + 1) / parts - 1
        w.face(
            paint,
            kinds[i % len(kinds)],
            [
                (s * t0 * hw(a[0]), a[0], a[1]),
                (s * t1 * hw(a[0]), a[0], a[1]),
                (s * t1 * hw(b[0]), b[0], b[1]),
                (s * t0 * hw(b[0]), b[0], b[1]),
            ],
            0.0,
        )


def rect(w, paint, kind, x, y, z, wide, tall, out=False):
    """A small upright face with its foot's middle at (x, y, z)."""
    s = -wide / 2 if out else wide / 2
    w.face(paint, kind, [(x - s, y, z), (x + s, y, z), (x + s, y, z + tall), (x - s, y, z + tall)], 0.0)


def quad(w, paint, kind, x0, x1, y0, z0, y1, z1):
    """A face toward the arena, its lower edge at (y0, z0) and its upper at (y1, z1)."""
    w.face(paint, kind, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], 0.0)


def box(w, paint, kind, size, at, taper=(1, 1), shift=(0, 0)):
    w.box(paint, kind, size, move(*at), taper, shift, cut=0.0)


def bar(w, paint, kind, p, q, thick, deep=None):
    w.bar(paint, kind, p, q, thick, deep, cut=0.0)


def seam(w, paint, kind, a, b, wide, deep):
    """Half a girder on each end, along the slanted side. With the neighbour's half it is a whole one."""
    for s in (-1, 1):
        bar(w, paint, kind, (s * (hw(a[0]) - wide / 2 - 0.3), a[0], a[1]), (s * (hw(b[0]) - wide / 2 - 0.3), b[0], b[1]), wide, deep)


def door(w, x, y, z, out=False):
    """A door for people, 2.5 high and 1.25 wide, in a pale frame."""
    d = 0.15 if out else -0.15
    rect(w, "bone", "calm", x, y + d, z, 2.1, 3.0, out)
    rect(w, "slate", "machine", x, y + 2 * d, z, 1.25, 2.5, out)


def lower_wall(w):
    """Smooth closed armor that mechs drive against, of many plates."""
    strip(w, "red", "rust", (0, -40), (0, 1))
    at = lambda z: 0.0 if z <= 16 else (z - 16) / 90 * 6  # the wall's lean
    rows, cols, dice = (1, 16, 46, 76, 106), 10, random.Random(5)
    for z0, z1 in zip(rows, rows[1:]):
        for i in range(cols):
            a, b = 2 * i / cols - 1, 2 * (i + 1) / cols - 1
            paint = "ochre" if dice.random() < 0.06 else "red"
            w.face(
                paint,
                dice.choice(("calm", "calm", "calm", "rust")),
                [(a * hw(at(z0)), at(z0), z0), (b * hw(at(z0)), at(z0), z0), (b * hw(at(z1)), at(z1), z1), (a * hw(at(z1)), at(z1), z1)],
                0.0,
            )
    for i in range(1, cols):  # seams and, on each second one, a low rib
        x = (2 * i / cols - 1) * hw(3)
        bar(w, "red", "steel", (x, -0.4, 1), (x, 5.4, 105), 1.3, 1.0)
    for x in (-68, 68):  # big gates for mechs, each with a door for people beside it
        quad(w, "slate", "steel", x - 30, x + 30, -0.9, 1, -0.9, 16)
        quad(w, "slate", "steel", x - 30, x + 30, -0.9, 16, 2.6, 68)
        for k in range(1, 6):
            z = 1 + k * 11.2
            quad(w, "slate", "machine", x - 30, x + 30, -1.1 + at(z), z, -1.1 + at(z + 1), z + 1)
        for dx in (-32, 32):
            bar(w, "ochre", "hazard", (x + dx, -1.2, 1), (x + dx, 3.4, 68), 4, 2.5)
        bar(w, "ochre", "calm", (x - 34, 3.0, 70), (x + 34, 3.0, 70), 4, 3)
        door(w, x + 39, -0.6, 1)
    for x in (-136, 0, 136):
        door(w, x, -0.7, 1)
    strip(w, "ochre", "hazard", (6, 106), (6.4, 111), 8)
    strip(w, "red", "calm", (6.4, 111), (8, 119), 6)
    strip(w, "slate", "machine", (8, 119), (8.5, 121.5))  # a floor of windows
    strip(w, "red", "calm", (8.5, 121.5), (11, 132), 6)
    strip(w, "bone", "calm", (8.3, 126), (9.2, 130), 6)
    for i in range(-19, 20):  # its window frames
        quad(w, "bone", "calm", i * 10 - 0.3, i * 10 + 0.3, 7.8, 119, 8.3, 121.5)
    strip(w, "red", "calm", (11, 132), (11, 137), 4)


def deck(w, k, y, z):
    """One tier of the stands: board, rail, seats with their crowd, tunnel mouths and the shaded walk behind."""
    dice = random.Random(100 + k)
    for i in range(8):  # the LED ribbon board, glowing
        t0, t1 = i / 4 - 1, (i + 1) / 4 - 1
        u, v = PATCHES[(i // 2 + k) % 4]
        free(
            w,
            "screen",
            [(t0 * hw(y), y, z), (t1 * hw(y), y, z), (t1 * hw(y), y, z + BOARD), (t0 * hw(y), y, z + BOARD)],
            [(u - 0.012, v - 0.004), (u + 0.012, v - 0.004), (u + 0.012, v + 0.004), (u - 0.012, v + 0.004)],
        )
    foot, top = (y + 0.3, z + BOARD), (y + DECK_RUN, z + BOARD + DECK_RISE)
    quad(w, "bone", "calm", -hw(y), hw(y), y - 0.2, z + BOARD + 1.04, y - 0.2, z + BOARD + 1.24)  # the front rail
    shift, seen = dice.random(), k * 0.37

    def people(a, b):  # a band of the crowd from a = (y, z) up to b
        nonlocal seen
        high = math.hypot(b[0] - a[0], b[1] - a[1]) / TILE
        pts = [(-hw(a[0]), *a), (hw(a[0]), *a), (hw(b[0]), *b), (-hw(b[0]), *b)]
        free(w, "crowd", pts, [(p[0] / TILE + shift, seen + v) for p, v in zip(pts, (0, 0, high, high))])
        seen += high

    # In steps, because a mech looks up at the stands and would see a flat slope only as a thin line.
    run, rise = (top[0] - foot[0]) / STEPS, (top[1] - foot[1]) / STEPS
    for i in range(STEPS):
        y0, z0 = foot[0] + run * i, foot[1] + rise * i
        people((y0, z0), (y0 + run * 0.15, z0 + rise))
        people((y0 + run * 0.15, z0 + rise), (y0 + run, z0 + rise))
    on = lambda t: (foot[0] + (top[0] - foot[0]) * t, foot[1] + (top[1] - foot[1]) * t)
    for x in (-145, -87, -29, 29, 87, 145):  # tunnel mouths, 3 high
        x += (k % 2) * 14 - 7
        (ya, za), (_, zb) = on(0.36), on(0.36 + 3.0 / DECK_RISE)
        ya -= NOSE
        quad(w, "slate", "machine", x - 2.6, x + 2.6, ya, za, ya, zb)
        quad(w, "bone", "calm", x - 3.2, x + 3.2, ya - 0.2, zb, ya - 0.2, zb + 0.8)
    # The walk behind, dark under the next deck, with thin columns and doors.
    end = z + PITCH
    strip(w, "red", "machine", (top[0], top[1] + STANDING), (top[0], end))
    people(top, (top[0] - 0.02, top[1] + STANDING))  # those who stand behind the last row
    for i in range(-7, 8):
        rect(w, "bone", "calm", i * 26, top[0] - 0.3, top[1], 1.1, end - top[1])
    strip(w, "bone", "calm", (top[0] - 0.4, top[1] + 1.0), (top[0] - 0.4, top[1] + 1.35))
    nose = y + 12.0
    strip(w, "red", "steel", (top[0], end - 0.05), (nose, end))  # the next deck's underside


def boxes(w, y, z):
    """A floor of glass boxes between two decks, one floor high."""
    strip(w, "bone", "calm", (y, z), (y, z + 2.2), 6)
    strip(w, "slate", "machine", (y + 0.5, z + 2.2), (y + 0.5, z + 2.2 + FLOOR), 6)
    strip(w, "red", "steel", (y, z + 2.2 + FLOOR), (y, z + BOXES), 4)
    dice = random.Random(int(z))
    for i in range(-20, 21):
        x = i * 9.8
        if abs(x) < hw(y) - 9 and dice.random() < 0.18:  # a lit box
            rect(w, "ochre", "calm", x + 4.9, y + 0.3, z + 2.2, 8.8, FLOOR)
        if abs(x) < hw(y) - 1:
            rect(w, "bone", "calm", x, y + 0.1, z + 2.2, 0.5, FLOOR)


def seats(w):
    for k, (y, z) in enumerate(DECKS):
        deck(w, k, y, z)
        if k in BOXED:
            boxes(w, y + 12.0, z + PITCH)
    # Grand stairs at the joints of the segments, 3 wide, half to each side.
    for y, z in DECKS:
        for s in (-1, 1):
            a, b = (y, z + BOARD + 0.3), (y + DECK_RUN, z + BOARD + DECK_RISE + 0.3)
            xa, xb = s * (hw(a[0]) - 1.6), s * (hw(b[0]) - 1.6)
            w.face(
                "bone",
                "slab",
                [
                    (xa - 1.6, a[0] - NOSE, a[1]),
                    (xa + 1.6, a[0] - NOSE, a[1]),
                    (xb + 1.6, b[0] - NOSE, b[1]),
                    (xb - 1.6, b[0] - NOSE, b[1]),
                ],
                0.0,
            )
    # Behind the top deck.
    y, z = DECKS[-1]
    top = z + PITCH
    if top < 364:
        strip(w, "red", "machine", (y + 12.0, top), (106, 364))


def arched(w, paint, kind, a, b, lift, parts=8, out=False):
    """A strip that rises toward its middle and meets the neighbour's at the profile (a, b)."""
    s = -1 if out else 1
    for i in range(parts):
        t0, t1 = 2 * i / parts - 1, 2 * (i + 1) / parts - 1
        up = lambda t: lift * (1 - t * t)
        w.face(
            paint,
            kind,
            [
                (s * t0 * hw(a[0]), a[0], a[1] + up(t0)),
                (s * t1 * hw(a[0]), a[0], a[1] + up(t1)),
                (s * t1 * hw(b[0]), b[0], b[1] + up(t1)),
                (s * t0 * hw(b[0]), b[0], b[1] + up(t0)),
            ],
            0.0,
        )


def roof(w, lift):
    up = lambda x: lift * (1 - (x / hw(80)) ** 2)
    strip(w, "red", "machine", (106, 364), (110, 384), 4)
    # The cantilever canopy, of small panels.
    depth = (56, 73, 90, 107, 124)
    for i, (a, b) in enumerate(zip(depth, depth[1:])):
        za, zb = 378 + 14 * (a - 56) / 68, 378 + 14 * (b - 56) / 68
        arched(w, "red", "old" if i % 2 else "steel", (b, zb), (a, za), lift)
        arched(w, "bone" if i % 2 == 0 else "red", "corrugated", (a, za + 10), (b, zb + 9), lift)
    arched(w, "red", "rust", (124, 392), (124, 401), lift, out=True)
    # Its front edge is an open girder of thin members.
    n = 20
    pts = [((2 * i / n - 1) * (hw(56) - 0.6)) for i in range(n + 1)]
    arched(w, "bone", "calm", (55.5, 377), (55.5, 379), lift, 10)
    arched(w, "ochre", "calm", (55.5, 389), (55.5, 391), lift, 10)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        lo, hi = (a, b) if i % 2 == 0 else (b, a)
        bar(w, "bone", "steel", (lo, 56, 378 + up(lo)), (hi, 56, 390 + up(hi)), 0.9)
    for i in range(-12, 13):  # floodlights, 5 wide
        x = i * 16
        rect(w, "bone", "calm", x, 54.8, 373.2 + up(x), 5.0, 3.0)
    for i in range(-3, 4):  # thin ribs under the canopy and struts
        x = i * 58
        bar(w, "bone", "steel", (x, 122, 390 + up(x)), (x, 57, 377 + up(x)), 1.6)
        bar(w, "bone", "steel", (x, 100, 362), (x, 70, 379 + up(x)), 1.4)
    # On every joint a thin mast with cables and a flag.
    for s in (-1, 1):
        x = s * (hw(106) - 1.0)
        bar(w, "bone", "steel", (x, 106, 394), (x, 106, 430), 1.6)
        for y, z in ((60, 390), (124, 401)):
            bar(w, "ochre", "steel", (x, 106, 424), (s * (hw(y) - 1.0), y, z), 0.5)
    x = -hw(106) + 2
    w.face("red", "calm", [(x, 106, 421), (x + 11, 106, 423), (x + 11, 106, 428), (x, 106, 429)], 0.0)
    w.face("red", "calm", [(x + 11, 106.1, 423), (x, 106.1, 421), (x, 106.1, 429), (x + 11, 106.1, 428)], 0.0)


def outside(w, banners):
    """The face toward the hangar yard: a building of ninety floors with arcades, buttresses and stair towers."""
    wall = 112
    strip(w, "red", "rust", (wall, -40), (wall, 1), out=True)
    strip(w, "red", "split", (wall, 1), (wall, 110), 4, out=True)
    strip(w, "red", "patched", (wall, 110), (wall, 224), 4, out=True)
    strip(w, "bone", "calm", (wall, 224), (wall, 322), 6, out=True)
    strip(w, "red", "calm", (wall, 322), (110, 384), 6, out=True)
    taken = [(z - 3, z + 17) for z in ARCADES]
    z = 3.0
    while z < 378:  # ribbon windows, one dark strip 2 high a floor
        if not any(a - 2 < z < b for a, b in taken):
            y = wall + 0.4 if z < 322 else wall + 0.4 - (z - 322) / 62 * 2
            strip(w, "slate", "machine", (y, z), (y, z + 2.1), out=True)
        z += FLOOR
    for i in range(-13, 14):  # piers that cut the ribbons into windows
        x = i * 15.0
        rect(w, "bone", "calm", x, wall + 0.7, 1, 1.4, 320, out=True)
    for z in ARCADES:  # storeys of arches, two floors high
        strip(w, "bone", "concrete", (wall + 0.9, z - 0.5), (wall + 0.9, z + 9), 6, out=True)
        for i in range(-24, 25):  # two floors of arched windows, each 2 high
            x = i * 8.4
            for f in (z + 1.0, z + 1.0 + FLOOR):
                w.face(
                    "slate",
                    "machine",
                    [(x + 1.0, wall + 1.2, f), (x - 1.0, wall + 1.2, f), (x - 0.55, wall + 1.2, f + 2.0), (x + 0.55, wall + 1.2, f + 2.0)],
                    0.0,
                )
        strip(w, "ochre", "calm", (wall + 4, z + 13), (wall + 4, z + 15), out=True)  # cornice
        strip(w, "bone", "slab", (wall + 4, z + 15), (wall, z + 15.6), out=True)
        strip(w, "red", "steel", (wall, z + 11.5), (wall + 4, z + 13), out=True)
        strip(w, "red", "calm", (wall + 0.9, z + 9), (wall + 0.9, z + 11.5), 4, out=True)
        for i in range(-12, 13):  # a row of lamps
            rect(w, "bone", "calm", i * 16.4 + 5, wall + 4.3, z + 13.2, 2.2, 1.4, out=True)
    for i in range(-12, 13):  # doors for people along the foot
        if i % 5:
            door(w, i * 15.4 + 4, wall + 1.2, 1, out=True)
    for x in (-153, 153):  # stair towers, one flight a floor, 1.4 wide in zigzag
        y = wall + 1.6
        rect(w, "red", "machine", x, y, 1, 9, 370, out=True)
        for dx in (-4.6, 4.6):
            rect(w, "bone", "calm", x + dx, y + 0.8, 1, 0.5, 373, out=True)
        flat = lambda pts: w.face("bone", "calm", pts, 0.0)
        for j in range(89):
            z, s = 1 + j * FLOOR, 1 if j % 2 else -1
            for low, thick, d in ((0.0, 0.55, 0.9), (1.44, 0.2, 1.1)):  # the flight and its rail
                q = [
                    (x + s * 3.4, y + d, z + low),
                    (x + s * 3.4, y + d, z + low + thick),
                    (x - s * 3.4, y + d, z + FLOOR + low + thick),
                    (x - s * 3.4, y + d, z + FLOOR + low),
                ]
                flat(q[:: (1 if s > 0 else -1)])
    for x, paint in ((-58, "ochre"), (50, "bone")) if banners else ():  # giant banners
        y = wall + 6
        for dx, col, wide in ((0, paint, 34), (0, "red", 11)):
            rect(w, col, "calm", x, y + (0.3 if col == "red" else 0), 118, wide, 164, out=True)
        w.face(paint, "calm", [(x + 1, y, 96), (x - 1, y, 96), (x - 17, y, 118), (x + 17, y, 118)], 0.0)
        bar(w, "bone", "steel", (x - 20, y, 283), (x + 20, y, 283), 2)
    for x in (-102, 0, 102):  # buttresses, floor by floor narrower, with ledges
        for z0, z1, wide, y in ((-40, 90, 13, 120), (90, 224, 10, 117), (224, 366, 7, 115)):
            box(w, "bone", "calm", (wide, 2 * (y - wall), z1 - z0), (x, y - (y - wall) / 1, (z0 + z1) / 2))
            for z in range(int(max(z0, 0)) + 22, int(z1), 22):
                rect(w, "ochre", "calm", x, y + 0.3, z, wide + 2, 1.3, out=True)
        bar(w, "bone", "steel", (x, 116, 366), (x, 116, 384), 1.6)
        box(w, "red", "machine", (8, 4, 3), (x, 118, 385))
        for dx in (-2, 2):
            rect(w, "bone", "calm", x + dx, 120.3, 384, 3, 2, out=True)
    for i in range(-16, 17):  # the feet of the canopy: a comb of thin brackets (SoFi)
        x = i * 12.5
        w.face("bone", "calm", [(x + 0.7, 113, 366), (x - 0.7, 113, 366), (x - 0.7, 127.5, 392), (x + 0.7, 127.5, 392)], 0.0)
    strip(w, "ochre", "calm", (128, 392), (128, 394.5), 4, out=True)
    seam(w, "bone", "calm", (115, -40), (113, 392), 4, 4)


def segment(name, lift=24.0, banners=True):
    w = Wreck(name, seed=7, base=Matrix(), span=14)
    w.span = 20
    lower_wall(w)
    w.span = 40  # high up, fewer and larger cells
    seats(w)
    roof(w, lift)
    outside(w, banners)
    w.block((2 * hw(44), 42, 174), move(0, 23, 47))
    w.block((2 * hw(120), 96, 266), move(0, 72, 267))
    return w


def stand():
    return segment("StadiumStand")


def screen():
    x0, x1, y0, z0, y1, z1 = SCREEN
    w = segment("StadiumScreen", banners=False)
    lean = math.degrees(math.atan2(y0 - y1, z1 - z0))
    long, mid = math.hypot(y0 - y1, z1 - z0), (z0 + z1) / 2
    frame = move(0, (y0 + y1) / 2, mid) @ turn(lean, "X")
    at = lambda x, y, z: frame @ Vector((x, y, z))
    # The glass: one flat face with UVs from 0 to 1, so the game can show a picture on it.
    free(w, "screen", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    w.box("red", "machine", (x1 - x0 + 10, 8, long + 10), frame @ move(0, 5.5, 0), cut=0.0)
    for s in (-1, 1):
        w.box("ochre", "calm", (x1 - x0 + 16, 8, 6), frame @ move(0, 1, s * (long / 2 + 3.2)), cut=0.0)
        w.box("ochre", "calm", (6, 8, long + 1), frame @ move(s * (x1 + 3.2), 1, 0), cut=0.0)
    face = lambda paint, x, z, a, b, y=-3.3: w.face(
        paint,
        "calm",
        [at(x - a / 2, y, z - b / 2), at(x + a / 2, y, z - b / 2), at(x + a / 2, y, z + b / 2), at(x - a / 2, y, z + b / 2)],
        0.0,
    )
    for i in range(-12, 13):  # seams of the frame's many plates, and small lamps over it
        face("red", i * 12.4, long / 2 + 3.2, 0.7, 6)
        face("red", i * 12.4, -long / 2 - 3.2, 0.7, 6)
        face("bone", i * 12.4 + 6, long / 2 + 8, 4.5, 2.6, -4)
    for i in range(1, 16):
        for s in (-1, 1):
            face("red", s * (x1 + 3.2), -long / 2 + i * long / 16, 6, 0.7)
    # A catwalk with its rail under the screen.
    w.box("red", "steel", (x1 - x0 + 16, 7, 1.0), frame @ move(0, -1, -long / 2 - 9), cut=0.0)
    face("bone", 0, -long / 2 - 7.2, x1 - x0 + 16, 0.25, -4.6)
    for i in range(-13, 14):  # posts every 6
        face("bone", i * 12.0, -long / 2 - 7.9, 0.25, 1.3, -4.6)
    # Slender trusses that hang it from the back of the bowl.
    for x in (-112, 112):
        w.truss("bone", at(x, 11, 40), (x, 100, 374), 8, 55, 1.1, "steel")
        bar(w, "bone", "steel", at(x, 10, -50), (x, 50, 222), 2.5)
        bar(w, "bone", "steel", at(x, 10, 66), (x, 57, 376), 2)
    w.block((x1 - x0 + 34, 15, long + 26), frame @ move(0, 3, 0))
    emblem(w)
    return w


def emblem(w):
    """Outside, behind the screen: a great eight-sided eye in an open frame, the sign of the show."""
    y, z = 123, 262

    def ring_of(r, turn_by=22.5):
        return [(r * math.cos(math.radians(a + turn_by)), r * math.sin(math.radians(a + turn_by))) for a in range(0, 360, 45)]

    def disc(paint, kind, r, depth):
        p = ring_of(r)
        for i in (0, 2, 4, 6):  # four faces of four points make the eight corners
            q = [(0, 0), p[i], p[(i + 1) % 8], p[(i + 2) % 8]]
            w.face(paint, kind, [(-a, depth, z + b) for a, b in q], 0.0)

    disc("red", "machine", 56, y - 2)
    disc("bone", "calm", 28, y)
    disc("ochre", "calm", 14, y + 2)
    for outer, paint, thick in ((68, "ochre", 3), (58, "ochre", 2), (30, "red", 2)):
        p = ring_of(outer)
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
            bar(w, paint, "calm", (a, y, z + b), (c, y, z + d), thick)
    for i in range(12):
        a = math.radians(i * 30)
        bar(w, "bone", "calm", (30 * math.cos(a), y, z + 30 * math.sin(a)), (78 * math.cos(a), y, z + 78 * math.sin(a)), 1.2)


def tower():
    w = segment("StadiumTower", lift=0.0, banners=False)
    # The house of the show's makers: fourteen floors of glass that lean out over the arena.
    front = lambda z: 10 - 8 * (z - 230) / 60
    for i in range(14):
        za = 230 + i * FLOOR
        zb = za + FLOOR
        quad(w, "bone", "calm", -80, 80, front(za), za, front(za + 1.7), za + 1.7)
        quad(w, "slate", "calm", -80, 80, front(za + 1.7), za + 1.7, front(zb), zb)
    for i in range(-10, 11):
        bar(w, "bone", "steel", (i * 8, front(230) - 0.3, 230), (i * 8, front(287.4) - 0.3, 287.4), 0.45)
    for x in (-80, -40, 0, 40, 80):
        bar(w, "bone", "calm", (x, front(230) - 0.8, 230), (x, front(287.4) - 0.8, 287.4), 1.8)
    dice = random.Random(9)
    for _ in range(40):  # lit rooms
        i, f = dice.randrange(-10, 10), dice.randrange(14)
        za, zb = 230 + f * FLOOR + 1.3, 230 + (f + 1) * FLOOR
        quad(w, "ochre", "calm", i * 8 + 0.4, i * 8 + 7.6, front(za) - 0.15, za, front(zb) - 0.15, zb)
    for s in (-1, 1):  # its sides
        x = 80 * s
        p = [(x, 54, 230), (x, front(230), 230), (x, front(287.4), 287.4), (x, 54, 287.4)]
        w.face("red", "steel", p if s < 0 else [p[1], p[0], p[3], p[2]], 0.0)
        for i in range(14):
            za = 231.3 + i * FLOOR
            q = [(x + 0.2 * s, 50, za), (x + 0.2 * s, front(za) + 4, za), (x + 0.2 * s, front(za) + 4, za + 2), (x + 0.2 * s, 50, za + 2)]
            w.face("slate", "machine", q if s < 0 else [q[1], q[0], q[3], q[2]], 0.0)
    box(w, "red", "split", (166, 48, 8), (0, 30, 226), (1.02, 1.05))
    box(w, "ochre", "calm", (170, 56, 5), (0, 24, 290), (0.96, 0.96))
    for i in range(-14, 15):  # a rail on its roof and one under it
        rect(w, "bone", "calm", i * 5.9, -3.5, 292.5, 0.25, 1.3)
        rect(w, "bone", "calm", i * 5.9, 4.5, 222.5, 0.6, 3)
    rect(w, "bone", "calm", 0, -3.6, 293.7, 168, 0.25)
    box(w, "bone", "front", (60, 24, 16), (0, 30, 300.5), (0.8, 0.7))
    for x in (-66, 66):
        bar(w, "bone", "steel", (x, 26, 222), (x, 55, 196), 3)
    for x in (-30, 30):
        bar(w, "ochre", "steel", (x, 34, 308), (x, 34, 344), 0.8)
    w.block((170, 52, 90), move(0, 30, 262))
    # The floodlight mast through the roof, and its bank of small lamps that looks into the arena.
    w.truss("bone", (0, 100, 350), (0, 56, 408), 16, 24, 1.2, "steel")
    for x in (-52, 52):
        bar(w, "bone", "steel", (x, 116, 394), (x * 0.5, 54, 408), 1.6)
    bank = move(0, 46, 404) @ turn(-10, "X")
    for z in (-21, -7, 7, 21):
        w.box("ochre", "calm", (170, 4, 2), bank @ move(0, 3, z), cut=0.0)
    w.box("slate", "machine", (170, 1, 44), bank @ move(0, 1, 0), cut=0.0)
    for x in range(-84, 85, 28):
        w.box("red", "steel", (1.4, 3, 44), bank @ move(x, 2, 0), cut=0.0)
    for i in range(-7, 8):
        for k in (-14, 0, 14):
            x = i * 11.6
            w.face(
                "bone", "calm", [bank @ Vector((x + a, -1, k + b)) for a, b in ((-2.2, -2.6), (2.2, -2.6), (2.2, 2.6), (-2.2, 2.6))], 0.0
            )
    return w


KINDS = {"stand": stand, "screen": screen, "tower": tower}


def ring():
    """Where the 48 segments stand: (kind, Matrix), in design studs around the middle of the map."""
    for i in range(SEGMENTS):
        kind = "screen" if i % 6 == 0 else "tower" if i % 6 == 3 else "stand"
        yield kind, turn(i * 360 / SEGMENTS) @ move(0, RADIUS, 0)


def build():
    """The three kinds of segments, like build() in wrecks.py."""
    for make in KINDS.values():
        segment = make()
        yield {"group": "edge", **describe(segment, GROW)}, list(pieces(segment, GROW))


def places():
    """Where wrecks.luau puts the segments, for `fixed` in wrecks.json."""
    names = {kind: make().name for kind, make in KINDS.items()}
    for kind, matrix in ring():
        x, y, z, *turned = frame(matrix)
        yield {"piece": names[kind], "at": [round(v * GROW, 3) for v in (x, y, z)] + turned}
