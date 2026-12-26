"""The far backdrop of the yard (docs/maps/yard-look.md): what a weak phone sees of the hangar beyond the first 500 studs.

At its lowest graphics levels Roblox draws nothing whose nearest point is farther away than 500 to 1,600 studs, and the yard is 6,400
wide. It measures to the box around a mesh. So these meshes each have a speck in two far corners: their box spans the whole hangar,
the camera is always inside of it, and they are always drawn. Three of them are the simplest shapes there are, just inside the plain
parts of giant_bay.luau and giant_yard.luau, so nobody sees them where the real pieces are drawn. Their one picture is
photographed from the real pieces, straight on and without light. The other ten are the digits over the gates, cut out along
their outline, because the picture of such a mesh can't have holes. Every device shows these.

yard_kit.py writes the meshes with its own. `python yard_far.py <folder of bay_textures.py>` takes the picture, far_color.png.
"""

import math
import os
import sys

import bay
import yard_kit as kit
from bay import DOCK, HIGH, Mesh, STEP, TURN, add, cross
from bay_textures import HEAVY, MARKS, N as SHEET, font

ARENA, DOOR, WALL = kit.YARD, bay.DOOR + DOCK, bay.WALL + DOCK
HALF, FRONT = bay.WIDE / 2, kit.FRONT
INNER, ROAD, STAGE, DECK = 300, kit.ROAD, kit.STAGE, kit.DECK
# Roblox takes no mesh wider than 2,048 studs, so they get uploaded at an eighth and the game makes them larger again.
SCALE = 8
# How far the box around each mesh reaches: past every place where a camera can be.
REACH, SKY = 4600, 1300
# Everything lies this far inside of the plain parts, or below the floor.
UNDER = -0.8
# The digits over a gate: how high their middle is, how far out they are, just in front of their sign, and how many studs a pixel of
# their sheet gets.
OVER, GATE, BIG = 412, ARENA - 59.6, 0.82 * 60 / 256
ROOM = 20

N = 2048
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
minus = lambda v: tuple(-c for c in v)
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
half = lambda z: z * TURN


class Shot:
    """One photo: what is in it, where its middle is, which way it looks, how large it is in studs, and its pixels per stud. It sees
    what is up to `near` studs in front of its middle and `far` behind it. `fill` is the color of what stays empty in it."""

    def __init__(self, scene, middle, right, up, wide, high, sharp, near=100, far=60, fill=None):
        self.scene, self.middle, self.right, self.up, self.wide, self.high = scene, middle, right, up, wide, high
        self.near, self.far, self.fill = near, far, fill
        self.pixels = (round(wide * sharp), round(high * sharp))
        self.at = None

    def uv(self, p):
        p = add(p, self.middle, -1)
        s, t = dot(p, self.right) / self.wide + 0.5, dot(p, self.up) / self.high + 0.5
        # Half a pixel inside, so no color of the photo beside it gets in.
        (x, y), (w, h) = self.at, self.pixels
        s, t = (min(max(c, 0.5 / n), 1 - 0.5 / n) for c, n in ((s, w), (t, h)))
        return ((x + s * w) / N, 1 - (y + (1 - t) * h) / N)


HALL = (ARENA + WALL) / 2
SHOTS = {
    # From the yard: the front of a bay, the guard tower from two sides, and the mast.
    "front": Shot("bay", (0, 235, ARENA), minus(X), Y, 2 * FRONT, 470, 1.4),
    "tower": Shot("tower", (0, 336, ARENA), minus(X), Y, 150, 672, 1.2, 140),
    "towerSide": Shot("tower", (0, 336, ARENA - 45), minus(Z), Y, 150, 672, 1, 100),
    "mast": Shot("mast", (0, 360, ARENA), minus(X), Y, 216, 720, 1, 80),
    # Inside: the way through the gate, the hall and what stands between two bays.
    "way": Shot("bay", (HALF, 200, (ARENA + DOOR) / 2), Z, Y, DOOR - ARENA, 400, 1, 80, 20),
    "back": Shot("bay", (0, 223, WALL), minus(X), Y, 2 * half(WALL), 446, 0.9, 330, 20, "#3a3c3e"),
    "inner": Shot("bay", (0, 223, DOOR), X, Y, 2 * half(DOOR), 446, 0.7, 80, 20, "#3a3c3e"),
    "pier": Shot("bay", (half(WALL - 175), 223, WALL - 175), Z, Y, 380, 446, 0.8, 90, 20, "#3a3c3e"),
    "ceiling": Shot("bay", (0, 400, HALL), X, Z, 2 * half(WALL), WALL - ARENA, 0.4, 66, 60, "#3a3c3e"),
    "floor": Shot("bay", (0, 0, HALL), minus(X), Z, 2 * half(WALL), WALL - ARENA, 0.5, 30, 10, "#6a6865"),
    "roof": Shot("bay", (0, 460, HALL), minus(X), Z, 2 * half(WALL), WALL - ARENA, 0.3, 60, 20, "#3a3c3e"),
    # The yard.
    "ground": Shot("bay", (0, 0, (INNER + ARENA) / 2), minus(X), Z, 2 * FRONT, ARENA - INNER, 0.35, 5, 5),
    "deck": Shot("stage", (0, DECK, 0), X, minus(Z), 2 * STAGE, 2 * STAGE, 0.4, 12, 10),
    "deckSide": Shot("stage", (0, 32, STAGE), X, Y, 2 * STAGE * math.tan(math.pi / 8), 70, 1.5, 40, 40),
    "screen": Shot("stage", (0, 424, 270), X, Y, 620, 512, 1, 60, 60, "#101214"),
    "head": Shot("stage", (0, 600, 0), X, minus(Z), 600, 600, 0.25, 60, 40),
    "target": Shot("target", (0, 118, 0), X, Y, 196, 236, 1.2, 60, 40),
    "targetBack": Shot("target", (0, 118, 0), minus(X), Y, 196, 236, 0.8, 60, 40),
    "block": Shot("CoverBlock", (0, 100, 30), X, Y, 146, 206, 1, 30, 20),
    "blockSide": Shot("CoverBlock", (65, 100, 0), minus(Z), Y, 76, 206, 1, 30, 20),
    "wall": Shot("CoverWall", (0, 70, 80), X, Y, 56, 146, 1, 30, 20),
    "wallSide": Shot("CoverWall", (20, 70, 0), minus(Z), Y, 176, 146, 1, 30, 20),
}


def arrange():
    """Puts the photos on the picture, the highest first, each where it ends lowest, with room for the colors at its edges."""
    ends = [0] * (N // 8)  # how far down the picture is full, for each strip of 8 pixels
    for shot in sorted(SHOTS.values(), key=lambda s: -s.pixels[1]):
        wide, high = (math.ceil((c + 16) / 8) for c in shot.pixels)
        top, first = min((max(ends[k : k + wide]), k) for k in range(len(ends) - wide + 1))
        ends[first : first + wide] = [top + high] * wide
        shot.at = (first * 8 + 8, top * 8 + 8)
    assert max(ends) * 8 <= N, f"the photos need a picture {max(ends) * 8} high"


arrange()


class Far(Mesh):
    def __init__(self, name):
        super().__init__(name, "far")
        self.turn = 0.0
        for x, y in ((-REACH, -9), (REACH, SKY)):
            speck = [(x, y, x), (x, y, x + 4), (x + 4, y, x)]
            self.face(speck, [SHOTS["roof"].uv((0, 460, HALL))] * 3, [Y] * 3)

    def put(self, shot, points, out, seen=None):
        """A flat piece whose outside looks along `out`. Its picture is what the shot sees there, or at the points `seen`."""
        uvs = [SHOTS[shot].uv(p) for p in seen or points]
        q = self.turn
        turned = lambda v: (v[0] * math.cos(q) + v[2] * math.sin(q), v[1], v[2] * math.cos(q) - v[0] * math.sin(q))
        self.face([turned(p) for p in points], uvs, [turned(out)] * len(points))

    def box(self, shot, x, y, z, side=None, faces="nsewt", front=-1):
        """A box from x[0] to x[1] and so on: n is its front (towards the yard, or with `front` 1 away from the middle of the yard), s its
        back, e and w its sides, t and b its top and bottom. A side shows the shot `side`, or all of the front's picture."""
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        a, b = (z0, z1) if front < 0 else (z1, z0)
        for key, depth, out in (("n", a, front), ("s", b, -front)):
            if key in faces:
                self.put(shot, [(x0, y0, depth), (x1, y0, depth), (x1, y1, depth), (x0, y1, depth)], (0, 0, out))
        for key, at, out in (("e", x1, 1), ("w", x0, -1)):
            if key in faces:
                points = [(at, y0, z0), (at, y0, z1), (at, y1, z1), (at, y1, z0)]
                self.put(side or shot, points, (out, 0, 0), None if side else [(x0, y0, a), (x1, y0, a), (x1, y1, a), (x0, y1, a)])
        for key, at, out in (("t", y1, 1), ("b", y0, -1)):
            if key in faces:
                points = [(x0, at, z0), (x1, at, z0), (x1, at, z1), (x0, at, z1)]
                self.put(shot, points, (0, out, 0), [(p[0], at, a) for p in points])

    def small(self):
        self.points = [tuple(c / SCALE for c in p) for p in self.points]
        return self


def bays():
    """Two bays with the guard tower and the mast beside them, and the ground in front."""
    m = Far("YardFarBays")
    for slot in range(2):
        m.turn = math.radians(STEP) * slot
        front = ARENA + 4
        for s in (-1, 1):
            m.put("front", [(s * a, y, front) for a, y in ((HALF, 0), (FRONT + 1, 0), (FRONT + 1, 438), (HALF, 438))], minus(Z))
            # The frame of the gate and its foot.
            for x, y, out in ((186, 220), (0, 370), 30), ((181, 231), (5, 49), 52):
                m.box("front", sorted((s * x[0], s * x[1])), y, (ARENA - out, front), faces="newt")
            m.put("way", [(s * (HALF + 6), 0, front), (s * (HALF + 6), 0, DOOR), (s * (HALF + 6), 402, DOOR), (s * (HALF + 6), 402, front)], (-s, 0, 0))
            m.put("inner", [(s * a, y, DOOR - 6) for a, y in ((HALF, 0), (half(DOOR), 0), (half(DOOR), 446), (HALF, 446))], Z)
        x = half(WALL)
        m.put("back", [(-x, 0, WALL + 6), (x, 0, WALL + 6), (x, 446, WALL + 6), (-x, 446, WALL + 6)], minus(Z))
        for shot, a, b in ("floor", ARENA, WALL + 6), *(("ground", *r) for r in ((INNER + 15, ROAD[0]), ROAD, (ROAD[1], 2140), (2140, ARENA))):
            m.put(shot, [(-half(a), UNDER, a), (half(a), UNDER, a), (half(b), UNDER, b), (-half(b), UNDER, b)], Y)
        # Between this bay and the next one.
        m.turn += math.radians(STEP / 2)
        middle = SHOTS["pier"].middle
        for a, b in ((-131, 10), (-361, -299)):
            for s in (-1, 1):
                z = (WALL + a, WALL + b)
                points = [(s * 11, 0, z[0]), (s * 11, 0, z[1]), (s * 11, 442, z[1]), (s * 11, 442, z[0])]
                m.put("pier", points, (s, 0, 0), [(middle[0], *p[1:]) for p in points])
            points = [(-11, 0, WALL + a), (11, 0, WALL + a), (11, 442, WALL + a), (-11, 442, WALL + a)]
            m.put("pier", points, minus(Z), [(middle[0], y, z + x) for x, y, z in points])
        (tower if slot == 0 else mast)(m)
    return m.small()


def shaft(m, shot, outline, high):
    """A pier that gets thinner towards the yard. The outline goes from one side to the other, seen from above."""
    for (x0, z0), (x1, z1) in zip(outline, outline[1:]):
        points = [(x0, 0, ARENA - z0), (x1, 0, ARENA - z1), (x1, high, ARENA - z1), (x0, high, ARENA - z0)]
        out = cross(add(points[1], points[0], -1), Y)
        m.put(shot, points, out if out[2] < 0 or out[0] * (x0 + x1) > 0 else minus(out))


def tower(m):
    shaft(m, "tower", [(-49, -4), (-43, 31), (-24, 58), (24, 58), (43, 31), (49, -4)], 454)
    m.box("tower", (-53, 53), (5, 55), (ARENA - 67, ARENA), "towerSide", "newt")
    m.box("tower", (-65, 65), (456, 464), (ARENA - 103, ARENA + 19), "towerSide", "newstb")
    m.box("tower", (-46, 46), (464, 523), (ARENA - 77, ARENA + 1), "towerSide", "news")
    m.box("tower", (-58, 58), (523, 533), (ARENA - 91, ARENA + 15), "towerSide", "newstb")
    m.box("tower", (-1.6, 1.6), (533, 662), (ARENA - 21.6, ARENA - 18.4), "towerSide", "news")


def mast(m):
    shaft(m, "mast", [(-41, -4), (-35, 26), (-20, 42), (20, 42), (35, 26), (41, -4)], 444)
    m.box("mast", (-45, 45), (5, 47), (ARENA - 52, ARENA), faces="newt")
    m.box("mast", (-49, 49), (441, 451), (ARENA - 58, ARENA + 20), faces="newt")
    for s in (-1, 1):
        m.box("mast", sorted((s * 21.5, s * 26.5)), (451, 638), (ARENA - 10, ARENA - 2), faces="news")
    # The rack of floodlights, tilted down as the real one.
    q = math.radians(28)
    lean = lambda x, y, z: (x, 664 + y * math.cos(q) - z * math.sin(q), ARENA - 24 - y * math.sin(q) - z * math.cos(q))
    for z in (2, -2):
        out = (0, -math.sin(q), -math.cos(q))
        m.put("mast", [lean(x, y, z) for x, y in ((-97, -46), (97, -46), (97, 46), (-97, 46))], out if z > 0 else minus(out))


def over():
    """What hangs over the mechs of the same two bays. The game takes it away for the pilot of a mech that doesn't fit below."""
    m = Far("YardFarOver")
    for slot in range(2):
        m.turn = math.radians(STEP) * slot
        wide = (-FRONT - 1, FRONT + 1)
        m.box("front", wide, (354, 432), (ARENA - 36, ARENA + 4), faces="nb")
        m.box("front", (-98, 98), (375, 450), (ARENA - 54, ARENA - 30), faces="newtb")
        m.box("front", wide, (436, 467), (ARENA + 14.5, ARENA + 16), faces="n")
        m.box("inner", (-HALF, HALF), (354, 446), (DOOR - 12, DOOR - 6), faces="n", front=1)
        for shot, y, out, a, b, x0, x1 in (
            ("ceiling", 402, minus(Y), ARENA + 4, DOOR - 6, HALF + 6, HALF + 6),
            ("ceiling", 444, minus(Y), DOOR - 6, WALL + 6, half(DOOR), half(WALL)),
            ("roof", 448, Y, ARENA + 16, WALL + 6, half(ARENA), half(WALL)),
        ):
            m.put(shot, [(-x0, y, a), (x0, y, a), (x1, y, b), (-x1, y, b)], out)
    return m.small()


def centre():
    """The stage with its screens, and the practice targets."""
    m = Far("YardFarStage")
    r, low = STAGE - 8, DECK - 4
    w = r * math.tan(math.pi / 8)
    for k in range(8):
        m.turn = math.pi / 4 * k
        m.put("deckSide", [(-w, UNDER, r), (w, UNDER, r), (w, low, r), (-w, low, r)], Z)
    m.turn = 0.0
    ring = [(r / math.cos(math.pi / 8) * math.sin(q), low, r / math.cos(math.pi / 8) * math.cos(q)) for q in (math.pi / 4 * (k + 0.5) for k in range(8))]
    m.put("deck", ring, Y)
    for k in range(4):
        m.turn = math.pi / 2 * k
        # The box behind the screens, their frame, the strip and the lamps on top.
        m.put("screen", [(-264, 237, 264), (264, 237, 264), (264, 547, 264), (-264, 547, 264)], Z)
        for s in (-1, 1):
            m.box("screen", sorted((s * 263, s * 281)), (222, 562), (247, 285), faces="newtb", front=1)
        for y in ((222, 243), (541, 562)):
            m.box("screen", (-277, 277), y, (249, 283), faces="ntb", front=1)
        m.box("screen", (-233, 233), (176, 212), (243, 264), faces="nsewtb", front=1)
        m.box("screen", (-276, 276), (567, 590), (240, 281), faces="nsewt", front=1)
        q = math.radians(24)
        lean = lambda x, y, z: (x, 640 + y * math.cos(q) - z * math.sin(q), 262 + y * math.sin(q) + z * math.cos(q))
        for z in (2, -2):
            out = (0, -math.sin(q), math.cos(q))
            m.put("screen", [lean(x, y, z) for x, y in ((-164, -34), (164, -34), (164, 34), (-164, 34))], out if z > 0 else minus(out))
        # The core of a column, thin enough to stay inside of the steel of the real one.
        m.turn += math.pi / 4
        post(m, 3, low, 238, 185)
    m.turn = 0.0
    for y, out in ((590, Y), (229, minus(Y))):
        m.put("head", [(-264, y, -264), (264, y, -264), (264, y, 264), (-264, y, 264)], out)
    m.box("head", (-72, 72), (590, 632), (-72, 72), faces="news", front=1)
    m.put("head", [(-72, 632, -72), (72, 632, -72), (72, 632, 72), (-72, 632, 72)], Y)
    post(m, 4, 632, 815, 0)
    for item in kit.layout():
        if item["piece"] not in ("TargetRound", "CoverBlock", "CoverWall"):
            continue
        for slot in range(item["first"], 33, item["every"]):
            alone = Far("Alone")
            alone.points, alone.faces, alone.uvs, alone.normals = [], [], [], []
            {"TargetRound": target, "CoverBlock": block, "CoverWall": screen}[item["piece"]](alone)
            whole = Mesh("Whole")
            whole.take(alone, item)
            m.take(whole, {"at": (0, 0, 0), "turn": STEP * (slot - 0.5)})
    return m.small()


def post(m, r, low, high, z):
    """A dark upright. It shows a plain bit of the mast."""
    for k in range(4):
        at = lambda x, y: (x * math.cos(q) + r * math.sin(q), y, z + r * math.cos(q) - x * math.sin(q))
        q = math.pi / 2 * k
        points = [at(-r, low), at(r, low), at(r, high), at(-r, high)]
        m.put("mast", points, (math.sin(q), 0, math.cos(q)), [(32, 150, ARENA)] * 4)


def target(m):
    disc = [(74 * math.cos(q), 140 + 74 * math.sin(q), 1) for q in (math.pi / 8 * k for k in range(16))]
    m.put("target", disc, Z)
    m.put("targetBack", [(x, y, 0) for x, y, _ in disc], minus(Z))
    m.box("target", (-72, 72), (UNDER, 24), (-31, 31), faces="nsewt", front=1)
    for s in (-1, 1):
        m.box("target", sorted((s * 47, s * 56)), (24, 225), (-11, -2), faces="nsew", front=1)


def block(m):
    m.box("block", (-64, 64), (UNDER, 196), (-29, 29), "blockSide", "nsewt", 1)


def screen(m):
    m.box("wall", (-19, 19), (UNDER, 136), (-79, 79), "wallSide", "nsewt", 1)


def strips(k):
    """The digit k of bay_textures.py, cut into flat strips: the row of pixels where one starts and ends, and its left and right edges
    at both. A strip goes on as long as its edges stay within two pixels of a straight line."""
    from PIL import Image, ImageDraw

    # A 4 is a little wider than its cell.
    wide, high = (n + 2 * ROOM for n in MARKS[str(k)][2:])
    picture = Image.new("L", (wide, high))
    ImageDraw.Draw(picture).text((wide / 2, high / 2), str(k), 255, font(430, HEAVY), "mm")
    rows = [[x for x in range(1, wide) if (picture.getpixel((x - 1, y)) > 127) != (picture.getpixel((x, y)) > 127)] for y in range(high)]
    first, out = next(y for y in range(high) if rows[y]), []
    while first < high and rows[first]:
        last = first
        for y in range(first + 1, high):
            if len(rows[y]) != len(rows[first]):
                break
            line = lambda i, r: rows[first][i] + (rows[y][i] - rows[first][i]) * (r - first) / (y - first)
            if any(abs(rows[r][i] - line(i, r)) > 2 for r in range(first, y) for i in range(len(rows[y]))):
                break
            last = y
        # The next one starts where this one ends, or a pixel lower with another number of edges.
        going = last + 1 < high and len(rows[last + 1]) == len(rows[last]) and last > first
        out.append((first, last if going else last + 1, rows[first], rows[last]))
        first = last if going else last + 1
    return out


def digits():
    """The digits over the gates. Each stands in the middle over its gate, and yard_look.luau puts it to the left or right."""
    for k in range(10):
        m = Far(f"YardFar{k}")
        m.sheet = "farMarks"
        x0, y0, wide, high = MARKS[str(k)]
        x0, y0, wide, high = x0 - ROOM, y0 - ROOM, wide + 2 * ROOM, high + 2 * ROOM
        for top, low, above, below in strips(k):
            for i in range(0, len(above), 2):
                corners = [(below[i], low), (below[i + 1], low), (above[i + 1], top), (above[i], top)]
                # Read from the yard, so its left is at +x.
                points = [((wide / 2 - x) * BIG, OVER + (high / 2 - y) * BIG, GATE) for x, y in corners]
                m.face(points, [((x0 + x) / SHEET, 1 - (y0 + y) / SHEET) for x, y in corners], [minus(Z)] * 4)
        yield m.small()


def meshes():
    return [bays(), over(), centre(), *digits()]


def layout():
    """As in yard_kit.py. `at` is where the part stands. What hangs over the mechs has to stand there for src/client/Overhead.luau."""
    return [
        {"piece": "YardFarBays", "first": 1, "every": 2, "at": (0, 0, 0), "turn": 0, "scale": SCALE},
        {"piece": "YardFarOver", "first": 1, "every": 2, "at": (half(ARENA), 420, ARENA), "turn": 0, "scale": SCALE, "over": True},
        {"piece": "YardFarStage", "first": 1, "every": 32, "at": (0, 0, 0), "turn": 0, "scale": SCALE},
        # The number of each bay: the first digit on the left, the second on the right.
        *({"piece": f"YardFar#{k}", "first": 1, "every": 1, "at": (s * 33, OVER, GATE), "turn": 0, "scale": SCALE, "aside": s * 33, "over": True} for k, s in ((1, 1), (2, -1))),
    ]


# ---- the picture


def photograph(textures, out):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    from PIL import Image, ImageFilter

    # The colors that look_kit.luau gives the hangar.
    orange, yellow = "#dc5412", bay.MACHINE
    linear = lambda h: [*(c / 12.92 if c < 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))), 1]
    R = lambda p: Vector((p[0], -p[2], p[1]))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    looks, data = {}, {}

    def look(sheet, tint):
        """The colors of a sheet without any light, only darker in corners and a little darker below."""
        if (sheet, tint) in looks:
            return looks[sheet, tint]
        material = bpy.data.materials.new(sheet)
        material.use_nodes = True
        tree = material.node_tree
        tree.nodes.clear()
        node, link = tree.nodes.new, tree.links.new
        picture = node("ShaderNodeTexImage")
        picture.image = bpy.data.images.load(os.path.join(textures, f"{sheet}_color.png"), check_existing=True)
        if sheet == "trim":
            picture.image.alpha_mode = "CHANNEL_PACKED"
        color = picture.outputs["Color"]
        if tint or sheet == "trim":
            mix = node("ShaderNodeMix")
            mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
            mix.inputs[0].default_value = 1
            mix.inputs[7].default_value = linear(tint or orange)
            if sheet == "trim":
                link(picture.outputs["Alpha"], mix.inputs[0])
            link(color, mix.inputs[6])
            color = mix.outputs[2]
        corners, dark = node("ShaderNodeAmbientOcclusion"), node("ShaderNodeMix")
        corners.inputs["Distance"].default_value = 30
        corners.samples = 8
        dark.data_type, dark.blend_type = "RGBA", "MULTIPLY"
        dark.inputs[0].default_value = 0.75
        link(color, dark.inputs[6])
        link(corners.outputs["Color"], dark.inputs[7])
        light, see, side, both, end = (node(f"ShaderNode{k}") for k in ("Emission", "BsdfTransparent", "NewGeometry", "MixShader", "OutputMaterial"))
        link(dark.outputs[2], light.inputs[0])
        link(light.outputs[0], both.inputs[1])
        link(see.outputs[0], both.inputs[2])
        link(side.outputs["Backfacing"], both.inputs[0])
        if sheet == "marks":
            clear = node("ShaderNodeMixShader")
            link(picture.outputs["Alpha"], clear.inputs[0])
            link(see.outputs[0], clear.inputs[1])
            link(both.outputs[0], clear.inputs[2])
            both = clear
        link(both.outputs[0], end.inputs["Surface"])
        looks[sheet, tint] = material
        return material

    def show(m, item, z=0.0, turn=0.0):
        if m.name not in data:
            data[m.name] = bay.to_blender(m)
            data[m.name].materials.append(look(m.sheet, m.tint))
        o = bpy.data.objects.new(m.name, data[m.name])
        scene.collection.objects.link(o)
        s = item.get("scale", 1)
        flat = Matrix.Rotation(-math.pi / 2, 4, "X") if item.get("flat") else Matrix.Identity(4)
        x, y, deep = item["at"]
        size = Matrix.Diagonal((s * item.get("wide", 1), s, s, 1))
        o.matrix_world = Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation(R((x, y, deep + z))) @ Matrix.Rotation(math.radians(item["turn"]), 4, "Z") @ flat @ size

    yard = {m.name: m for m in kit.pieces()}
    hall = {m.name: m for m in [*bay.pieces(), *bay.joined("Odd")]}
    here = {"at": (0, 0, 0), "turn": 0}

    def fill(name):
        if name == "bay":
            for item in bay.layout("Odd"):
                if not item["piece"].startswith("Mark#"):
                    show(hall[item["piece"]], item, DOCK)
            for item in kit.layout():
                if item["every"] == 1 and not item.get("seam") and not item["piece"].startswith("Mark#"):
                    show(yard[item["piece"]], item)
        elif name in ("tower", "mast"):
            for piece in ("YardTower", "YardTowerGlass") if name == "tower" else ("YardMast",):
                show(yard[piece], {"at": (0, 0, ARENA), "turn": 180})
        elif name == "stage":
            for k in range(8):
                show(yard["StageDeck"], here, turn=math.pi / 4 * k)
            for k in range(4):
                show(yard["StageScreen"], here, turn=math.pi / 2 * k)
            show(yard["StageRoof"], here)
        else:
            show(yard[{"target": "TargetRound"}.get(name, name)], here)

    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 24, False, 1
    scene.cycles.transparent_max_bounces = 16
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGBA"
    camera = bpy.data.cameras.new("Camera")
    camera.type = "ORTHO"
    eye = bpy.data.objects.new("Camera", camera)
    whole = Image.new("RGB", (N, N), "#3a3c3e")
    for name in dict.fromkeys(shot.scene for shot in SHOTS.values()):
        for o in list(scene.collection.objects):
            scene.collection.objects.unlink(o)
        fill(name)
        scene.collection.objects.link(eye)
        scene.camera = eye
        for key, shot in SHOTS.items():
            if shot.scene != name:
                continue
            away = cross(shot.right, shot.up)
            a, b, c = R(shot.right), R(shot.up), R(away)
            eye.matrix_world = Matrix.Translation(R(add(shot.middle, away, shot.near))) @ Matrix((a, b, c)).transposed().to_4x4()
            camera.clip_start, camera.clip_end = 0.01, shot.near + shot.far
            camera.ortho_scale = max(shot.wide, shot.high)
            scene.render.resolution_x, scene.render.resolution_y = shot.pixels
            scene.render.filepath = os.path.join(out, f"far_{key}.png")
            bpy.ops.render.render(write_still=True)
            taken = Image.open(scene.render.filepath).convert("RGBA")
            os.remove(scene.render.filepath)
            if shot.fill:
                taken = Image.alpha_composite(Image.new("RGBA", taken.size, shot.fill), taken)
            # Room around it, and the colors at the edges spread into what is empty.
            wide = Image.new("RGBA", (taken.width + 16, taken.height + 16))
            wide.paste(taken, (8, 8))
            pixels = np.asarray(wide).astype(np.float32) / 255
            there = (pixels[..., 3:] > 0.6).astype(np.float32)
            layers = Image.fromarray((np.dstack([pixels[..., :3], there]) * 255).astype(np.uint8), "RGBA")
            color, known = pixels[..., :3] * there, there
            for _ in range(12):
                if known.min() > 0:
                    break
                step = 2 ** min(_, 7)
                spread, weight = np.zeros_like(color), np.zeros_like(known)
                for dy, dx in ((0, step), (0, -step), (step, 0), (-step, 0), (step, step), (-step, -step), (step, -step), (-step, step)):
                    spread += np.roll(color * known, (dy, dx), (0, 1))
                    weight += np.roll(known, (dy, dx), (0, 1))
                new = (known == 0) & (weight > 0)
                color = np.where(new, spread / np.maximum(weight, 1), color)
                known = np.where(new, 1, known)
            whole.paste(Image.fromarray((color * 255 + 0.5).astype(np.uint8)), (shot.at[0] - 8, shot.at[1] - 8))
    whole.save(os.path.join(out, "far_color.png"))


if __name__ == "__main__":
    folder = sys.argv[1]
    photograph(folder, sys.argv[2] if len(sys.argv) > 2 else folder)
