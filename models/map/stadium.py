"""The arena wall: a show stadium in 48 straight segments, full of spectators, rebuilt after every match.

Real references (ideas and proportions only): steep upper bowls, ribbon boards and cantilever roofs with a strut behind
  https://www.aia.org/design-excellence/award-winners/sofi-stadium-and-hollywood-park
  https://www.dezeen.com/2026/07/17/historic-stadium-architecture/
the Colosseum's masts
  https://en.wikipedia.org/wiki/Velarium
and the loud TV-show look of the Capitol
  https://www.wallpaper.com/art/film/inside-the-design-of-panem-the-dystopian-world-of-the-hunger-games

A segment's frame: x along the wall, y outward, z up, the inner foot at y = 0. Every kind has the same two ends.
"""

import itertools
import math
import random

import bpy  # noqa: F401  mathutils comes with it
from mathutils import Matrix, Vector

from wrecks import GROW, Wreck, describe, frame, move, pieces, turn

SEGMENTS, SECTORS = 48, 8
RADIUS = 3104.0
HALF = math.tan(math.pi / SEGMENTS)
# The screen's glass in the segment's frame: x0, x1, and the y and z of its lower and of its upper edge.
SCREEN = (-150.0, 150.0, -8.0, 184.0, -20.0, 334.0)
# The middle of the floodlights over the tower.
BANK = move(0, 46, 404) @ turn(-10, "X")

# The seating decks. Each: (y, z) of its front edge's foot. A deck is a ribbon board, a rake of seats that goes DECK_RUN back
# and DECK_RISE up, and a shaded walk behind it, under the next deck. Above some decks lies a floor of glass boxes.
TILE = 46.0  # what the crowd picture covers from side to side, in studs
# The crowd picture (stadium_textures.py): strips of people over each other, as shares of its height from the top, and how many
# sit in one. Then the laps of a row as they look from above, and the cloth of the flags, eight beside each other.
STRIPS, STRIP, SEATS_WIDE = 8, 112 / 1024, 12
LAPS, CLOTH, CLOTHS = (896.5 / 1024, 979 / 1024), (982 / 1024, 1022 / 1024), 8
BOARD, DECK_RUN, DECK_RISE, PITCH, BOXES = 3.0, 18.0, 20.0, 30.0, 8.5
BOXED = (1, 3)
DECKS = [(11.0 + 12.0 * k, 137.0 + PITCH * k + BOXES * sum(b < k for b in BOXED)) for k in range(7)]
FLOOR = 4.1
STEPS, STANDING = 4, 5.0
NOSE = 4.2  # how far the steps stand out from the line that a deck rises along
# The ribbon boards along the decks shine in the color of their sector (SECTORS in draw.py), so they read as lines of light from
# the other side, and players know which side it is. Every seventh is white.
WHITE = 7
# Where the stairs between the blocks of the crowd are, from -1 to 1 along a segment.
BLOCKS = (-1, -0.64, -0.3, 0.03, 0.37, 0.7, 1)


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


def rect(w, paint, kind, x, y, z, wide, tall):
    """A small upright face with its foot's middle at (x, y, z)."""
    s = wide / 2
    w.face(paint, kind, [(x - s, y, z), (x + s, y, z), (x + s, y, z + tall), (x - s, y, z + tall)], 0.0)


def quad(w, paint, kind, x0, x1, y0, z0, y1, z1):
    """A face toward the arena, its lower edge at (y0, z0) and its upper at (y1, z1)."""
    w.face(paint, kind, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], 0.0)


def box(w, paint, kind, size, at, taper=(1, 1), shift=(0, 0)):
    w.box(paint, kind, size, move(*at), taper, shift, cut=0.0)


def bar(w, paint, kind, p, q, thick, deep=None):
    w.bar(paint, kind, p, q, thick, deep, cut=0.0)


def door(w, x, y, z):
    """A door for people, 2.5 high and 1.25 wide, in a pale frame."""
    rect(w, "bone", "calm", x, y - 0.15, z, 2.1, 3.0)
    rect(w, "slate", "machine", x, y - 0.3, z, 1.25, 2.5)


# The plates of the wall show quiet parts of the sheet (left, bottom, right and top of a cell, and the cell's column and row from
# below): bare paint, a corner between two seams, and a row of bolts. The whole cell on each plate put the same pale scratch at the
# same height all around the arena. The last part has a smear of rust, for one plate in six.
QUIET = (
    ((0.13, 0.52, 0.87, 0.9), 0, 3),
    ((0.05, 0.06, 0.54, 0.31), 1, 3),
    ((0.06, 0.04, 0.94, 0.25), 2, 2),
    ((0.14, 0.12, 0.86, 0.5), 0, 3),
)
# How far a plate stands out of the wall, how wide its slanted edge is, and half of the dark seam around it.
OUT, SLANT, SEAM = 1.1, 1.0, 0.45


def quiet(dice, smeared):
    """A part of the sheet for one plate, turned around or upside down at random."""
    (a, b, c, d), column, row = QUIET[3] if smeared else QUIET[dice.choice((0, 0, 1, 1, 2))]
    if dice.random() < 0.5:
        a, c = c, a
    if dice.random() < 0.5:
        b, d = d, b
    return (column + a) / 4, (row + b) / 4, (column + c) / 4, (row + d) / 4


def armor_plate(w, paint, at, part, t0, t1, z0, z1, out=OUT):
    """A plate on the lower wall with slanted edges, from t0 to t1 of half its width. `at` is how deep the wall is at a height."""
    corner = lambda t, z, side, up, off, inset: (t * hw(at(z)) + side * inset, at(z) - off, z + up * inset)
    round_ = ((t0, z0, 1, 1), (t1, z0, -1, 1), (t1, z1, -1, -1), (t0, z1, 1, -1))
    foot = [corner(*one, 0.0, SEAM) for one in round_]
    face = [corner(*one, out, SEAM + SLANT) for one in round_]
    w.piece(paint, face, part)
    a, b, c, d = part
    plain = (a + (c - a) * 0.4, b + (d - b) * 0.4, a + (c - a) * 0.6, b + (d - b) * 0.6)
    for k in range(4):
        m = (k + 1) % 4
        w.piece(paint, [foot[k], foot[m], face[m], face[k]], plain)


def lower_wall(w):
    """Closed armor that mechs drive against, of plates in several sizes over a dark wall."""
    strip(w, "red", "rust", (0, -40), (0, 1))
    at = lambda z: 0.0 if z <= 16 else (z - 16) / 90 * 6  # the wall's lean
    strip(w, "slate", "machine", (0, 1), (0, 16), 6)
    strip(w, "slate", "machine", (0, 16), (6, 106), 6)
    dice, smeared = random.Random(int.from_bytes(w.name.encode(), "big") % 9973), 0
    ribs = (-1, -0.6, 0, 0.6, 1)  # the plates between two ribs are one field
    for left, right in itertools.pairwise(ribs):
        for k in range(cells := round((right - left) / 0.2)):  # a low course of steel that feet and wheels scratch
            a, b = (left + (right - left) * (i / cells) for i in (k, k + 1))
            armor_plate(w, "slate", at, quiet(dice, False), a, b, 1, 16, 1.9)
        # Each field has another order: two courses or three, and wide plates beside narrow ones.
        rows = dice.choice(((16, 62, 106), (16, 46, 106), (16, 46, 76, 106)))
        for low, high in itertools.pairwise(rows):
            cuts = dice.choice(
                ((0, 0.5, 1), (0, 0.34, 1), (0, 0.66, 1), (0, 0.33, 0.67, 1)) if high - low < 50 else ((0, 0.5, 1), (0, 0.36, 1))
            )
            for u, v in itertools.pairwise(cuts):
                smeared += 1
                paint = "brick" if dice.random() < 0.16 else "red"
                a, b = (left + (right - left) * t for t in (u, v))
                armor_plate(w, paint, at, quiet(dice, smeared % 6 == 0), a, b, low, high)
                if high < 106 or dice.random() > 0.27:
                    continue
                # Rust that ran down from the yellow edge, 20 to 60 studs of the game long. No paint reaches that part of the sheet.
                for _ in range(dice.randint(2, 4)):
                    t, wide, long = dice.uniform(a + 0.02, b - 0.02), dice.uniform(1.0, 2.8), dice.uniform(8, 24)
                    x, z = t * hw(6), 105.6
                    quad_ = [
                        (x + s, at(z_) - OUT - 0.12, z_)
                        for s, z_ in ((-wide * 0.2, z - long), (wide * 0.2, z - long), (wide, z), (-wide, z))
                    ]
                    w.piece("red", quad_, (0.78, 0.27, 0.86, 0.33))
    for t in ribs[1:-1]:
        x = t * hw(3)
        bar(w, "slate", "steel", (x, -0.9, 1), (x, 4.9, 105), 3.4, 2.6)
    for x in (-68, 68):  # big gates for mechs, each with a door for people beside it
        quad(w, "slate", "steel", x - 30, x + 30, -2.2, 1, -2.2, 16)
        quad(w, "slate", "steel", x - 30, x + 30, -2.2, 16, 1.3, 68)
        for k in range(1, 6):
            z = 1 + k * 11.2
            quad(w, "slate", "machine", x - 30, x + 30, -2.4 + at(z), z, -2.4 + at(z + 1), z + 1)
        for dx in (-32, 32):
            bar(w, "ochre", "hazard", (x + dx, -2.0, 1), (x + dx, 2.0, 68), 4, 3.5)
        bar(w, "ochre", "calm", (x - 34, 1.9, 70), (x + 34, 1.9, 70), 4, 4)
        door(w, x + 39, -2.0, 1)
    for x in (-136, 0, 136):
        door(w, x, -2.0, 1)
    strip(w, "ochre", "hazard", (6, 106), (6.4, 111), 8)
    strip(w, "red", "calm", (6.4, 111), (8, 119), 6)
    strip(w, "slate", "machine", (8, 119), (8.5, 121.5))  # a floor of windows
    strip(w, "red", "calm", (8.5, 121.5), (11, 132), 6)
    strip(w, "bone", "calm", (8.3, 126), (9.2, 130), 6)
    for i in range(-19, 20):  # its window frames
        quad(w, "bone", "calm", i * 10 - 0.3, i * 10 + 0.3, 7.8, 119, 8.3, 121.5)
    strip(w, "red", "calm", (11, 132), (11, 137), 4)


# How many flags the crowd waves on each deck of a segment.
FLAGS = 3


def empty(strip):
    """The seats of a strip that nobody sits on, as stadium_textures.py draws them."""
    return {(strip * 5 + 2) % SEATS_WIDE, (strip * 5 + 2 + 5 * (strip % 4 == 0)) % SEATS_WIDE}


def stander(w, dice, paint, x, y, z):
    """One of the people in the picture, cut out along the head and the shoulders, with the foot of the cut at (x, y, z)."""
    strip = dice.randrange(STRIPS)
    seat = dice.choice([n for n in range(SEATS_WIDE) if n not in empty(strip)])
    # The outline in pixels from the middle of the seat and from the top of the strip. The dark around the person is its rim.
    half = [(41, 111), (43, 72), (33, 56), (23, 50), (28, 24), (18, 6)]
    line = [(-a, b) for a, b in half] + [(a, b) for a, b in reversed(half)]
    size = TILE / 1024 * dice.uniform(1.0, 1.12)
    verts, faces, uvs, round_ = w._mesh(paint, 0.0)
    n = len(verts)
    verts.extend(w.base @ Vector((x + a * size, y, z + (111 - b) * size)) for a, b in line)
    faces.append(tuple(reversed(range(n, n + len(line)))))
    uvs.append(tuple(((seat + 0.5) / SEATS_WIDE + a / 1024, 1 - strip * STRIP - b / 1024) for a, b in reversed(line)))
    round_.append(False)


def wave(w, dice, x, y, z):
    """A flag that somebody in the crowd waves: a pole that leans, and a cloth in three bends. Its color is the sector's in three
    of four, and the picture has the others."""
    size, side = dice.choice((1.0, 1.0, 1.25, 1.7)), dice.choice((-1, 1))
    wide, tall, high, lean = 13 * size, 8 * size, 15 * size, dice.uniform(-0.25, 0.25)
    cell = dice.randrange(CLOTHS // 2) + (CLOTHS // 2 if dice.random() < 0.25 else 0)
    w.bar("bone", "steel", (x, y, z), (x + lean * high, y - 1.5, z + high), 0.5 * size, cut=0.0)
    phase, bends = dice.uniform(0, 6.28), 4
    at = lambda u, t: (
        x + lean * (high - tall * (1 - t)) + side * wide * u,
        y - 1.7 - 1.3 * size * math.sin(phase + u * 5) * u,
        z + high - tall * (1 - t) + tall * 0.22 * math.sin(phase + u * 4) * u,
    )
    paint, (up, low) = "fans" if dice.random() < 0.2 else "crowd", CLOTH
    for k in range(bends):
        u, v = k / bends, (k + 1) / bends
        pts = [(at(u, 0), u, 1 - low), (at(v, 0), v, 1 - low), (at(v, 1), v, 1 - up), (at(u, 1), u, 1 - up)]
        if side < 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        free(w, paint, [p for p, _, _ in pts], [((cell + 0.03 + 0.94 * u_) / CLOTHS, v_) for _, u_, v_ in pts])


def deck(w, k, y, z):
    """One tier of the stands: board, rail, seats with their crowd, tunnel mouths and the shaded walk behind."""
    dice = random.Random(100 + k)
    turn_ = 0.24 if k % 2 else -0.24  # where the ribbon board changes its color
    for n, (t0, t1) in enumerate(((-1, turn_), (turn_, 1))):
        quad(w, "light" if (k * 2 + n) % WHITE == 3 else "tier", "calm", t0 * hw(y), t1 * hw(y), y, z, y, z + BOARD)
    foot, top = (y + 0.3, z + BOARD), (y + DECK_RUN, z + BOARD + DECK_RISE)
    quad(w, "bone", "calm", -hw(y), hw(y), y - 0.2, z + BOARD + 1.04, y - 0.2, z + BOARD + 1.24)  # the front rail
    # Fans of one color sit together: a third of the blocks belongs to another team, and none of those are side by side.
    guests = {(k * 2 + 1) % 6, (k * 2 + 4) % 6} if k % 3 else {k % 6}
    # The stairs between two blocks run a little aside from those of the decks above and below.
    edges = [t + (dice.uniform(-0.05, 0.05) if abs(t) < 1 else 0) for t in BLOCKS]
    seat = TILE / SEATS_WIDE

    def rows(a, b, low, high):
        """One row of the crowd from a = (y, z) up to b, with the picture between two heights. It starts at another seat each time.
        In a third of the blocks some friends of the other team sit together, or each block is a rectangle of one color."""
        shift = dice.randrange(SEATS_WIDE) + dice.random()
        for n, (t0, t1) in enumerate(zip(edges, edges[1:])):
            own, runs = n in guests, [(t0, t1, False)]
            if dice.random() < 0.36:
                many = dice.randint(3, 8) * seat / hw(a[0])
                start = dice.uniform(t0, t1 - many)
                near = dice.random()
                if near < 0.33:
                    runs = [(t0, t0 + many, True), (t0 + many, t1, False)]
                elif near < 0.66:
                    runs = [(t0, t1 - many, False), (t1 - many, t1, True)]
                else:
                    runs = [(t0, start, False), (start, start + many, True), (start + many, t1, False)]
            for u, v, other in runs:
                pts = [(u * hw(a[0]), *a), (v * hw(a[0]), *a), (v * hw(b[0]), *b), (u * hw(b[0]), *b)]
                uv = [((p[0] / seat + shift) / SEATS_WIDE, 1 - q) for p, q in zip(pts, (low, low, high, high))]
                free(w, "fans" if own != other else "crowd", pts, uv)

    def strip_(n):
        """The lower and the upper end of a strip of people, half a pixel inside of it."""
        return (n + 1) * STRIP - 0.0008, n * STRIP + 0.0008

    # In steps, because a mech looks up at the stands and would see a flat slope only as a thin line. A step is as high as the
    # head and the shoulders of one row, so nobody is cut in half.
    run, rise = (top[0] - foot[0]) / STEPS, (top[1] - foot[1]) / STEPS
    order = dice.sample(range(STRIPS), STEPS + 1)
    for i in range(STEPS):
        y0, z0 = foot[0] + run * i, foot[1] + rise * i
        rows((y0, z0), (y0 + run * 0.15, z0 + rise), *strip_(order[i]))
        rows((y0 + run * 0.15, z0 + rise), (y0 + run, z0 + rise), *reversed(LAPS))
        # Some of them jumped up, in groups. They stand in front of the next row and stick out over it.
        for _ in range(dice.randint(1, 3)):
            x = dice.uniform(-0.94, 0.94) * hw(y)
            for _ in range(dice.randint(1, 4)):
                stander(w, dice, "fans" if dice.random() < 0.3 else "crowd", x, y0 + run * 0.6, z0 + rise + dice.uniform(-0.3, 1.0))
                x += seat * dice.uniform(1, 1.7)
    for _ in range(FLAGS):  # and some wave a flag
        x, i = dice.uniform(-0.93, 0.93) * hw(y), dice.randrange(STEPS)
        wave(w, dice, x, foot[0] + run * i - 0.8, foot[1] + rise * i)
    for t in edges[1:-1]:  # the stairs between the blocks, pale, so the blocks can be told apart from afar
        x, (ya, za), (yb, zb) = t * hw(y), foot, top
        quad(w, "bone", "slab", x - 1.5, x + 1.5, ya - NOSE, za + 0.35, yb - NOSE, zb + 0.35)
    # Phones and torches in the crowd. They sit in groups, and few of them, or they are white grain from the other side.
    for n in range(5):
        x0, row = dice.uniform(-0.95, 0.95) * hw(y), dice.uniform(0, STEPS)
        for _ in range(dice.randint(3, 13)):
            x, i = x0 + dice.gauss(0, 11), int(min(max(dice.gauss(row, 1.1), 0), STEPS - 1))
            if abs(x) > hw(y) - 3:
                continue
            size, up = dice.uniform(0.7, 1.15), dice.uniform(1.6, rise - 0.3)
            rect(w, "tier" if n % 3 == 0 else "light", "calm", x, foot[0] + run * i - 0.25, foot[1] + rise * i + up, size, size)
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
    rows(top, (top[0] - 0.02, top[1] + STANDING), *strip_(order[STEPS]))  # those who stand behind the last row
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
        rect(w, "light", "calm", x, 54.8, 372.6 + up(x), 8.0, 4.2)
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


def outside(w):
    """The back. Nobody gets behind the wall, so it is only closed."""
    strip(w, "red", "calm", (112, -40), (112, 322), out=True)
    strip(w, "red", "calm", (112, 322), (110, 384), out=True)


def segment(name, lift=24.0):
    w = Wreck(name, seed=7, base=Matrix(), span=14)
    w.span = 20
    lower_wall(w)
    w.span = 40  # high up, fewer and larger cells
    seats(w)
    roof(w, lift)
    outside(w)
    w.block((2 * hw(44), 42, 174), move(0, 23, 47))
    w.block((2 * hw(120), 96, 266), move(0, 72, 267))
    return w


def stand():
    return segment("StadiumStand")


def glass():
    """The middle of the screen, leaning as it does, and how long it is from its foot to its top."""
    _, _, y0, z0, y1, z1 = SCREEN
    lean = math.degrees(math.atan2(y0 - y1, z1 - z0))
    return move(0, (y0 + y1) / 2, (z0 + z1) / 2) @ turn(lean, "X"), math.hypot(y0 - y1, z1 - z0)


def front(z):
    """How deep the glass front of the house stands at a height."""
    return 10 - 8 * (z - 230) / 60


# The girders that hold the screens and the house of glass: 7 drawn studs wide, 17 in the game. Thinner ones don't show from a
# lift, and the big boxes seemed to hang on nothing.
GIRDER, BRACE = 7.0, 1.4


def girder(w, p, q):
    """A lattice arm from p to q with a plate and a pin at both ends."""
    w.truss("bone", p, q, GIRDER, 11.0, BRACE, "steel")
    for at in (p, q):
        w.box("ochre", "steel", (GIRDER + 3, GIRDER + 1, GIRDER + 1), move(*at), cut=1.2)


def cable(w, p, q, sag):
    """A thick dark cable that hangs through between two points."""
    p, q = Vector(p), Vector(q)
    points = [p.lerp(q, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in (0, 0.25, 0.5, 0.75, 1)]
    for a, b in itertools.pairwise(points):
        w.bar("dark", "calm", a, b, 1.5, cut=0.0)


def vent(w, frame, wide, tall):
    """A vent in a wall that faces the frame's -Y: a rim, a dark hole and four slats over it."""
    w.box("slate", "steel", (wide + 3, 1.4, tall + 3), frame @ move(0, -0.4, 0), cut=0.6)
    w.box("dark", "calm", (wide, 0.8, tall), frame @ move(0, -1.3, 0), cut=0.0)
    for k in range(4):
        w.box("slate", "steel", (wide - 1, 1.3, tall / 9), frame @ move(0, -2.0, tall * (k - 1.5) / 4.4) @ turn(-28, "X"), cut=0.15)


def screen():
    x0, x1, y0, z0, y1, z1 = SCREEN
    w = segment("StadiumScreen")
    frame, long = glass()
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
        face("light", i * 12.4 + 6, long / 2 + 8, 6.0, 3.2, -4)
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
    # The back stands clear of the stands, and players see it from the side along the wall.
    for i in range(-4, 5):
        w.box("slate", "steel", (3.0, 4.0, long + 6), frame @ move(i * 36, 11, 0), cut=0.9)
    for z in (-long / 2 + 4, 0, long / 2 - 4):
        w.box("bone", "steel", (x1 - x0 + 14, 3.0, 3.5), frame @ move(0, 12.5, z), cut=0.8)
    for s in (-1, 1):
        x = s * (x1 + 5)
        for z in (-48, 0, 48):
            vent(w, frame @ move(x, 6, z) @ turn(90 * s), 9, 22)
        cable(w, at(s * (x1 + 6), 9, long / 2 - 8), (s * 132, 40, 205), 12)
        # Two arms up to the edge of the roof, and two masts down to the top of the wall.
        girder(w, at(s * 130, 3, long / 2 + 6), (s * 130, 59, 397))
        girder(w, at(s * 130, 4, -long / 2 - 8), (s * 130, 9, 126))
    w.block((x1 - x0 + 34, 15, long + 26), frame @ move(0, 3, 0))
    return w


def tower():
    w = segment("StadiumTower", lift=0.0)
    # The house of the show's makers: fourteen floors of glass that lean out over the arena.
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
    for s in (-1, 1):
        for y in (3, 19, 35, 50):  # ribs down its sides
            w.box("bone", "steel", (3.6, 2.6, 66), move(s * 81.2, y, 260), cut=0.8)
        for y, z in ((11, 244), (27, 272), (43, 244)):
            vent(w, move(s * 81, y, z) @ turn(90 * s), 10, 14)
        cable(w, (s * 84, 34, 290), (s * 86, 54, 236), 8)
        cable(w, (s * 72, 40, 292), (s * 76, 72, 366), 9)
        # Two arms from its roof to the edge of the big one, and two masts from its floor to the top of the wall.
        girder(w, (s * 68, 6, 294), (s * 68, 59, 382))
        girder(w, (s * 68, 22, 221), (s * 68, 8, 127))
    w.block((170, 52, 90), move(0, 30, 262))
    # The floodlight mast through the roof, and its bank of small lamps that looks into the arena.
    w.truss("bone", (0, 100, 350), (0, 56, 408), 16, 24, 1.2, "steel")
    for x in (-52, 52):
        bar(w, "bone", "steel", (x, 116, 394), (x * 0.5, 54, 408), 1.6)
    for z in (-21, -7, 7, 21):
        w.box("ochre", "calm", (170, 4, 2), BANK @ move(0, 3, z), cut=0.0)
    w.box("slate", "machine", (170, 1, 44), BANK @ move(0, 1, 0), cut=0.0)
    for x in range(-84, 85, 28):
        w.box("red", "steel", (1.4, 3, 44), BANK @ move(x, 2, 0), cut=0.0)
    for i in range(-7, 8):
        for k in (-14, 0, 14):
            x = i * 11.6
            w.face(
                "light", "calm", [BANK @ Vector((x + a, -1, k + b)) for a, b in ((-3.6, -4.2), (3.6, -4.2), (3.6, 4.2), (-3.6, 4.2))], 0.0
            )
    return w


# Which bars of a digit shine: the top, the two on the right from the top, the bottom, the two on the left from the bottom, and
# the middle. A 1 also has a foot.
DIGITS = {1: "bcd", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg"}


# The plate between the two gates of a segment: its digit's width and height, the height of its foot and how far it stands out.
SIGN = (40.0, 60.0, 34.0, -3.4)


def sign_plate(w):
    wide, tall, foot, y = SIGN
    w.box("slate", "machine", (wide + 20, 5, tall + 18), move(0, y + 3.5, foot + tall / 2), cut=1.5)
    # A dark plate with a rim behind the digit. Without them its glow ran into the wall, and the 5 read as an S.
    w.box("dark", "calm", (wide + 14, 1.0, tall + 12), move(0, y + 0.7, foot + tall / 2), cut=0.2)
    for s in (-1, 1):
        w.box("slate", "steel", (wide + 19, 2.2, 2.6), move(0, y + 0.4, foot + tall / 2 + s * (tall / 2 + 7.3)), cut=0.6)
        w.box("slate", "steel", (2.6, 2.2, tall + 12), move(s * (wide / 2 + 8.2), y + 0.4, foot + tall / 2), cut=0.6)
    for s in (-1, 1):  # what holds it on the wall
        w.box("ochre", "calm", (wide + 24, 6, 4), move(0, y + 3, foot + tall / 2 + s * (tall / 2 + 10)), cut=0.8)
        for x in (-22, 22):
            w.box("slate", "steel", (5, 9, 5), move(x, y + 8, foot + tall / 2 + s * 26), cut=0.4)


def hazard():
    """What stands between the gates of the other segments: the same plate with three chevrons that point down to the gates. With
    the number on every plate, "5" stood there five times in a row and didn't say where one was."""
    w = Wreck("StadiumNumberGate", seed=3)
    sign_plate(w)
    _, _, foot, y = SIGN
    for k in range(3):
        z = foot + 9 + k * 17
        for s in (-1, 1):
            w.bar("ochre", "calm", (0, y - 0.6, z), (s * 18, y - 0.6, z + 12), 9.0, 2.6, cut=1.0)
    return w


def number(sector):
    """The number of a sector, on one segment in the middle of it."""
    w = Wreck(f"StadiumNumber{sector}", seed=3)
    sign_plate(w)
    wide, tall, foot, y = SIGN
    thick = 9.8
    x, z = (
        (-wide / 2, -wide / 2 + thick, wide / 2 - thick, wide / 2),
        (0, thick, (tall - thick) / 2, (tall + thick) / 2, tall - thick, tall),
    )
    bars = {
        "a": [(0, 4), (1, 4), (2, 4)],
        "b": [(2, 4), (2, 3), (2, 2)],
        "c": [(2, 2), (2, 1), (2, 0)],
        "d": [(0, 0), (1, 0), (2, 0)],
        "e": [(0, 0), (0, 1), (0, 2)],
        "f": [(0, 2), (0, 3), (0, 4)],
        "g": [(0, 2), (1, 2), (2, 2)],
    }
    full = {cell for bar_ in DIGITS[sector] for cell in bars[bar_]}
    if sector == 1:  # its upright stands in the middle, on a foot, and has a flag
        x = (-thick * 1.5, -thick / 2, thick / 2, thick * 1.5)
        full = {(1, row) for row in range(5)} | {(0, 4), (0, 0), (2, 0)}
    for column, row in full:
        (x0, x1), (z0, z1) = x[column : column + 2], (foot + z[row], foot + z[row + 1])
        # The outer corners are cut a little, as on the back of a jersey. The top left of the 5 stays a sharp corner, and its belly
        # is cut as little as the rest, or it turns into an S.
        free_ = lambda dx, dz: (column + dx, row + dz) not in full
        points, cut = [], thick * 0.22
        for (px, dx), (pz, dz) in (((x0, -1), (z0, -1)), ((x1, 1), (z0, -1)), ((x1, 1), (z1, 1)), ((x0, -1), (z1, 1))):
            if free_(dx, 0) and free_(0, dz) and not free_(-dx, 0) and not free_(0, -dz) and not (sector == 5 and dx < 0 and dz > 0):
                points += [(px, pz - dz * cut), (px - dx * cut, pz)]
            else:
                points.append((px, pz))
        middle = ((x0 + x1) / 2, (z0 + z1) / 2)
        points.sort(key=lambda q: math.atan2(q[1] - middle[1], q[0] - middle[0]))
        faces = [points[:4]]
        if len(points) == 5:
            half = tuple((a + b) / 2 for a, b in zip(points[3], points[4]))
            faces.append([points[0], points[3], half, points[4]])
        for corners in faces:
            w.face("tier", "calm", [(px, y, pz) for px, pz in corners], 0.0)
    return w


# The axis of a pylon, and where its shaft starts and ends.
PYLON = (15.0, 100.0, 440.0)


def pylon():
    """A round tower in front of the joint between two stands, with the flags of its sector. Without one, the stands look like one
    long stripe. The idea is from the eleven towers of San Siro, which stand out of its wall and carry the roof:
    https://en.wikipedia.org/wiki/San_Siro"""
    w = Wreck("StadiumPylon", seed=11, base=Matrix(), span=20)
    y, low, high = PYLON
    axis = move(0, y, 0)
    w.tube("slate", "machine", [(3, low - 48), (11, low - 24), (22, low)], axis, panels=6, faces=3)
    # The walk around the shaft goes up in rings, one floor of the stands apart.
    w.tube("bone", "calm", [(16, low), (16, high)], axis, panels=6, faces=3)
    floors = int((high - low) // 15)
    for k in range(floors):
        z = low + k * 15
        w.tube("red" if k % 5 == 0 else "bone", "steel", [(16, z - 1), (22, z), (22, z + 5.5), (16, z + 6)], axis, panels=6, faces=3)
    # Its head: a wide crown with a ring of lamps, and a mast with a long flag.
    w.tube("red", "calm", [(16, high), (30, high + 14), (30, high + 26), (22, high + 32)], axis, panels=8, faces=2, caps="steel")
    w.tube("ochre", "calm", [(30, high + 13), (31.5, high + 14), (31.5, high + 17), (30, high + 18)], axis, panels=8, faces=2)
    for k in range(16):
        around = axis @ turn(k * 22.5)
        points = [
            around @ Vector((x, -31.2 * math.cos(math.pi / 16), high + 22 + z)) for x, z in ((-4, -2.5), (4, -2.5), (4, 2.5), (-4, 2.5))
        ]
        w.face("light", "calm", points, 0.0)
    w.tube("bone", "steel", [(1.6, high + 30), (0.9, high + 104)], axis, panels=2, faces=3)
    # The light up its front shines in the color of the sector.
    w.box("tier", "calm", (4, 1.4, high - low - 14), move(0, y - 22.4, (low + high) / 2), cut=0.0)
    for s in (-1, 1):
        w.box("slate", "steel", (2.2, 2.6, high - low - 10), move(s * 3.2, y - 22.0, (low + high) / 2), cut=0.0)
    # A flag on each side, from an arm under the crown. It hangs a little crooked and ends in two tails.
    top, foot = high - 34, high - 214
    for s in (-1, 1):
        w.bar("bone", "steel", (s * 12, y, top + 3), (s * 66, y, top + 3), 3.2, cut=0.0)
        w.bar("bone", "steel", (s * 14, y, top + 30), (s * 62, y, top + 4), 1.4, cut=0.0)
        w.bar("bone", "steel", (s * 12, y, foot + 34), (s * 64, y, foot + 34), 1.6, cut=0.0)
        flag(w, s * 45, y - 2.4, foot, top)
    pennant(w, y, high + 66, high + 100)
    w.block((44, 44, high - low + 30), move(0, y, (low + high) / 2 + 15))
    return w


def cloth(w, paint, grid):
    """A cloth that is seen from both sides. `grid` has its rows from the foot up, each from the left to the right."""
    verts = [p for row in grid for p in row]
    wide = len(grid[0])
    faces = [
        (k * wide + i, k * wide + i + 1, (k + 1) * wide + i + 1, (k + 1) * wide + i) for k in range(len(grid) - 1) for i in range(wide - 1)
    ]
    behind = [(x, y + 0.6, z) for x, y, z in verts]
    w.flat(paint, verts, faces, smooth=True)
    w.flat(paint, behind, [tuple(reversed(face)) for face in faces], smooth=True)


def flag(w, x, y, foot, top):
    """A long flag in the color of the sector, with two pale stripes and a pale ring, 36 wide."""
    sway = lambda u, t: y - 1.6 * math.sin(u * 5 + t * 7) * (1 - t) - 0.8 * math.sin(t * 15)
    rows = 12

    def sheet(paint, x0, x1, z0, z1, over, tails=0.0):
        grid = []
        for k in range(rows + 1):
            row = []
            for i in range(5):
                u = i / 4
                z = z0 + (z1 - z0) * k / rows
                if k == 0:
                    z += tails * (1 - abs(2 * u - 1))
                px = x0 + (x1 - x0) * u
                row.append((px, sway((px - x) / 36, (z - foot) / (top - foot)) - over, z))
            grid.append(row)
        cloth(w, paint, grid)

    sheet("flag", x - 18, x + 18, foot, top, 0.0, 16.0)
    for s in (-1, 1):
        sheet("pale", x + s * 14.5 - 1.2, x + s * 14.5 + 1.2, foot + 8, top, 0.5)
    # The ring: a cog, the sign of the mechyard.
    middle, around = (foot + top) / 2 + 24, 24
    ring = []
    for k in range(around):
        a, b = 2 * math.pi * k / around, 2 * math.pi * (k + 1) / around
        far_ = 11.5 if k % 3 else 8.6
        for r, c in ((5, a), (far_, a), (far_, b), (5, b)):
            px, z = x + math.cos(c) * r, middle + math.sin(c) * r
            ring.append((px, sway((px - x) / 36, (z - foot) / (top - foot)) - 0.7, z))
    w.flat("pale", ring, [tuple(4 * k + i for i in range(4)) for k in range(around)])


def pennant(w, y, low, high):
    """The flag on the mast, which blows to one side."""
    grid = []
    for k in range(4):
        t = k / 3
        grid.append(
            [(1 + 62 * u, y + 5 * math.sin(u * 7) * u, low + (high - low) * (u * 0.5 + t * (1 - u))) for u in (i / 8 for i in range(9))]
        )
    cloth(w, "flag", grid)


KINDS = {"stand": stand, "screen": screen, "tower": tower}


def fronts():
    """What hangs in front of the stands, for arena_far.py: the corners of each front from its lower left, and where its back is."""
    corners = lambda wide, low, high: ((-wide, low), (wide, low), (wide, high), (-wide, high))
    middle, long = glass()
    return {
        "screen": [([middle @ Vector((x, 1, z)) for x, z in corners(SCREEN[1] + 6, -long / 2 - 6, long / 2 + 6)], 0)],
        "tower": [
            ([(x, front(z), z) for x, z in corners(80, 224, 292)], 54),
            ([BANK @ Vector((x, 2, z)) for x, z in corners(85, -22, 22)], 56),
        ],
        "pylon": [
            ([(x, PYLON[0] - 22, z) for x, z in corners(20, PYLON[1] - 20, PYLON[2])], PYLON[0] + 20),
            ([(x, PYLON[0] - 30, z) for x, z in corners(29, PYLON[2] + 8, PYLON[2] + 32)], PYLON[0] + 30),
            *(([(s * 45 + x, PYLON[0] - 4, z) for x, z in corners(18, PYLON[2] - 206, PYLON[2] - 30)], PYLON[0] + 4) for s in (-1, 1)),
        ],
    }


def ring():
    """Where the 48 segments stand: (kind, Matrix), in design studs around the middle of the map."""
    for i in range(SEGMENTS):
        kind = "screen" if i % 6 == 0 else "tower" if i % 6 == 3 else "stand"
        yield kind, turn(i * 360 / SEGMENTS) @ move(0, RADIUS, 0)


def pylons():
    """Where the pylons stand: (number of the segment before it, Matrix). Between two screens there is a tower with floodlights in the
    middle, and a pylon on each side of it, so something else stands in the wall every 1,500 studs."""
    for i in range(1, SEGMENTS, 3):
        yield i, turn((i + 0.5) * 360 / SEGMENTS) @ move(0, RADIUS / math.cos(math.pi / SEGMENTS), 0)


def build():
    """The three kinds of segments, the pylon and the numbers of the sectors, like build() in wrecks.py."""
    for thing in [make() for make in KINDS.values()] + [pylon()] + [hazard()] + [number(sector) for sector in range(1, SECTORS + 1)]:
        yield {"group": "edge", **describe(thing, GROW)}, list(pieces(thing, GROW))


# Which segment of a sector's six carries the number, and how much larger it is there than the hazard signs.
NUMBERED, NUMBER_GROW = 3, 1.6


def places():
    """Where wrecks.luau puts the segments, for `fixed` in wrecks.json."""
    names = {kind: make().name for kind, make in KINDS.items()}
    for i, (kind, matrix) in enumerate(ring()):
        x, y, z, *turned = frame(matrix)
        # From one screen to the next is one sector, with a color and a number of its own.
        sector = i // (SEGMENTS // SECTORS) + 1
        at = [round(v * GROW, 3) for v in (x, y, z)] + turned
        yield {"piece": names[kind], "at": at, "tint": sector}
        if i % (SEGMENTS // SECTORS) != NUMBERED:
            yield {"piece": "StadiumNumberGate", "at": at, "tint": sector}
            continue
        # The number stands once in its sector, larger, and lower so that it stays on the wall under the stands.
        lower = at[1] - (NUMBER_GROW - 1) * (SIGN[2] + SIGN[1] / 2) * GROW * 0.8
        big = [at[0], round(lower, 3), *at[2:]]
        yield {"piece": f"StadiumNumber{sector}", "at": big, "tint": sector, "scale": [NUMBER_GROW] * 3}
    for i, matrix in pylons():
        x, y, z, *turned = frame(matrix)
        yield {"piece": "StadiumPylon", "at": [round(v * GROW, 3) for v in (x, y, z)] + turned, "tint": i // (SEGMENTS // SECTORS) + 1}
