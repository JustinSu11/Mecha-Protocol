"""Unwritten: the second Forbidden hover pad. An old spellbook lies open on an octagon of runes, and one page turns by itself.

Justin approved the look on 2026-12-22: the book on top, facing up, no loose pages, and one rune circle of about the pad's size on the
ground under each pad (docs/models/spellbook-pad.md). It is a showpiece: src/shared/Spellbook.luau moves its bones. The circle is a
model of its own, which the game lays on the ground."""

import math
import random

import numpy as np
from mathutils import Matrix, Vector

from kit.block import LEFT, on
from kit.bones import lighten, object_from
from kit.kit import box
from kit.moving import Moving
from kit.panel import pad
from kit.runes import Strokes
from kit.skies import clouds

GRADE = "Forbidden"
# Parchment, brass, purple leather, dark violet steel, and the pale cyan of the second ink.
# The paper and the brass are warmer than they should look, because the blue sky of the arena takes that away again.
COLORS = ("#d2b27c", "#e08c3a", "#8a2a9a", "#5a5266", "#78ffe6")
MATERIALS = {"Primary": "SmoothPlastic", "Accent": "Leather", "Detail": "Neon"}
GLOW = "#ff46e6"
SIZE = (20, 20, 8)
DARK = (0.62, 0.45, 0.82)

# The octagon: how far out its faces and its corners are, and its height.
FACE, CORNER, LOW, HIGH = 8.5, 9.2, -3.25, -0.5
# The book: half of its length along the spine, how far its covers reach, how far they tilt up, and where its pages start.
LONG, REACH, TILT, HINGE = 4.75, 7.0, 0.2, 1.75
THICK = 1.0
# The pages leave this much free next to the spine, so that its brass bands show.
GUTTER = 0.42
PAGE = 6.2
HINGE_AT = (0.3, 0, HINGE)
STRIPS = 3
PLACES = {"Near": HINGE_AT, "Far": HINGE_AT, "Ring": (0, 0, -3.6)}
PLACES.update({f"Page{k + 1}": (0.3, -math.cos(TILT) * PAGE * k / STRIPS, HINGE + math.sin(TILT) * PAGE * k / STRIPS) for k in range(STRIPS)})


def wing(side):
    """The plane of one half of the open book, through the line where all its pages start. x runs along the spine, y away from it."""
    out = Vector((0, side * math.cos(TILT), math.sin(TILT)))
    along = Vector((-side, 0, 0))
    up = along.cross(out)
    if up.z < 0:
        along, up = -along, -up
    m = Matrix((along, out, up)).transposed().to_4x4()
    m.translation = HINGE_AT
    return m


def torn_edge(gx, gy, looks):
    """Where a point of a page lies. The three outer edges are torn: they wave, with small bites in between."""

    def wave(at):
        across = np.full(len(at), looks * 5.0)
        return 0.5 * (clouds(at * 1.6, across, 21) - 0.5) + 0.32 * (clouds(at * 5, across, 27) - 0.5)

    out = np.clip((np.abs(gx) - 0.6) / 0.4, 0, 1) ** 2
    px = gx * (LONG - 0.28) + np.sign(gx) * out * (wave(gy * PAGE + 17 * np.sign(gx)) - 0.06)
    py = GUTTER + gy * (PAGE - GUTTER) + np.clip((gy - 0.6) / 0.4, 0, 1) ** 2 * (wave(gx * LONG + 50) - 0.06)
    return px, py


def torn_light(side, bones, high, back=False):
    """The second ink creeps along the torn edge of a page: a thin line that glows a little."""
    looks = -side if back else side
    up, over = np.linspace(0, 1, 13), np.linspace(-1, 1, 25)
    gx = np.concatenate([np.full(13, -1.0), over[1:-1], np.full(13, 1.0)])
    gy = np.concatenate([up, np.ones(23), up[::-1]])
    line = Strokes()
    line.strip(np.column_stack(torn_edge(gx, gy, looks)), 0.085)
    place, flat = wing(side), np.array(line.points)
    points = np.array([place @ Vector((-a if back else a, b, high)) for a, b in flat])
    return object_from("Detail", points, line.faces, *hung(flat[:, 1] / PAGE, bones), bones, np.tile((0.4, 0.42, 0.4), (len(flat), 1)))


def paper(side, bones, high, back=False):
    """A sheet of old paper with torn, dark edges. `back` makes the underside of it, which looks like the other half of the book."""
    looks = -side if back else side
    n, m = 25, 13
    x = np.linspace(-1, 1, n)
    y = np.linspace(0, 1, m)
    gx, gy = np.meshgrid(x, y, indexing="ij")
    gx, gy = gx.ravel(), gy.ravel()
    torn = clouds(gx * 4 + looks * 9, gy * 4, 3)
    near = np.minimum(1 - np.abs(gx), 1 - gy)
    edge = (near < 1e-6)[:]
    px, py = torn_edge(gx, gy, looks)
    # Old paper is brown at its edges and stained in the middle, and darker where the two halves meet.
    light = np.clip(0.42 + 2.4 * near + 0.5 * (torn - 0.5), 0.3, 1) * np.where(edge, 0.7, 1) * (0.7 + 0.3 * np.clip(gy * 6, 0, 1))
    shade = np.column_stack([light, light**1.25, light**1.6])
    place = wing(side)
    # Seen from behind, left and right trade places. That also turns the faces over.
    points = np.array([place @ Vector((-a if back else a, b, high)) for a, b in zip(px, py)])
    faces = []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1
            faces += [(a, b, c), (a, c, d)]
    return object_from("Primary", points, faces, *hung(gy, bones), bones, shade)


def hung(gy, bones):
    """Which strip of the page each point hangs on. In between two strips it follows both, so that the page bends."""
    if len(bones) == 1:
        return np.zeros((len(gy), 1), int), np.ones((len(gy), 1))
    at = np.clip(np.asarray(gy) * len(bones) - 0.5, 0, len(bones) - 1)
    low = np.minimum(at.astype(int), len(bones) - 2)
    much = at - low
    return np.column_stack([low, low + 1]), np.column_stack([1 - much, much])


def writing(side, bones, high, first, back=False, big="Detail"):
    """Three lines of small runes above and below a big one that glows. The ink is a share of the paper's color."""
    ink, glow, pick = Strokes(), Strokes(), random.Random(first)
    for line in range(6):
        y, x = (0.95 if line < 3 else 3.95) + line % 3 * 0.55, -3.7
        while x < 3.2 - (line % 3 == 2) * pick.uniform(0.5, 3.0):
            # Words of two to five runes, with a gap in between.
            for _ in range(pick.randint(2, 5)):
                if x < 3.5:
                    ink.rune(pick.randrange(10**6), (x, y + pick.uniform(-0.04, 0.04)), (0.27, 0.38), 0.048)
                x += 0.34
            x += 0.26
    glow.rune(first + 5, (-0.8, 2.55), (1.6, 1.4), 0.2)
    made = []
    for strokes, channel, share in ((ink, "Primary", (0.10, 0.03, 0.12)), (glow, big, (1, 1, 1))):
        place = wing(side)
        flat = np.array(strokes.points)
        points = np.array([place @ Vector((-a if back else a, b, high)) for a, b in flat])
        made.append(object_from(channel, points, strokes.faces, *hung(flat[:, 1] / PAGE, bones), bones, np.tile(share, (len(flat), 1))))
    return made


class Book(Moving):
    def finish(self):
        strips = [f"Page{k + 1}" for k in range(STRIPS)]
        self.glass = []
        for side, bone in ((-1, "Near"), (1, "Far")):
            self.glass += [paper(side, [bone], 0.0), torn_light(side, [bone], 0.02), *writing(side, [bone], 0.025, 100 if side < 0 else 300)]
        # The page that turns lies on the near half and has the same writing. On its back is what the far half shows, so that
        # nothing changes when it starts again.
        self.glass += [paper(-1, strips, 0.05), torn_light(-1, strips, 0.07), *writing(-1, strips, 0.075, 100)]
        self.glass += [paper(-1, strips, 0.045, True), torn_light(-1, strips, 0.025, True), *writing(-1, strips, 0.02, 300, True)]
        self.glass += self.bands()
        return super().finish()

    def bands(self):
        """Runes on the eight faces of the octagon, outside and inside, in turns of the two inks."""
        made = []
        for face in range(8):
            a = math.tau * (face + 0.5) / 8
            out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            for inside in (False, True):
                pink, cyan = Strokes(), Strokes()
                for k in range(3):
                    (pink if (face * 3 + k) % 2 else cyan).rune(500 + face * 3 + k + 60 * inside, (-1.95 + k * 1.35, -2.5), (1.2, 1.25), 0.16)
                for z in (-2.95, -0.8):
                    cyan.strip([(-2.3, z), (2.3, z)], 0.08)
                far = FACE + 0.03 if not inside else FACE - 0.83
                way = -1 if inside else 1

                def put(x, y, far=far, way=way, out=out, side=side):
                    return tuple(out * far + side * x * way + Vector((0, 0, y)))

                made += [pink.object("Glow", put), cyan.object("Detail", put)]
        ring = Strokes()
        ring.circle(7.0, 0.14)
        ring.circle(5.6, 0.1)
        ring.band(22, 5.85, 6.75, 0.13, 700)
        made.append(ring.object("Glow", lambda x, y: (x, y, -3.6), "Ring", both=True))
        ring = Strokes()
        ring.circle(4.1, 0.1)
        ring.circle(5.25, 0.08)
        ring.band(14, 4.3, 5.05, 0.12, 760)
        made.append(ring.object("Detail", lambda x, y: (x, y, -3.6), "Ring", both=True))
        return made


def octagon(r, turn=0.0):
    return [(r * math.cos(math.tau * i / 8 + turn), r * math.sin(math.tau * i / 8 + turn)) for i in range(8)]


def frame(p):
    """An octagon with a brass edge above and below, a heavy clamp on each corner, and four arms to the hub."""
    flat = Matrix.Identity(4)
    corner = 1 / math.cos(math.pi / 8)

    def lap(channel, steps, shade):
        with p.on_bone(shade=shade):
            p.loft(channel, flat, [[(x, y, z) for x, y in octagon(r * corner)] for r, z in steps], caps=False)

    lap("Hardware", [(FACE - 0.8, LOW), (FACE - 0.15, LOW), (FACE, LOW + 0.15), (FACE, HIGH - 0.15), (FACE - 0.15, HIGH), (FACE - 0.8, HIGH)], DARK)
    for low, high in ((HIGH - 0.02, HIGH + 0.24), (LOW - 0.2, LOW + 0.02)):
        lap("Secondary", [(FACE - 0.72, low), (FACE - 0.1, low), (FACE + 0.02, (low + high) / 2), (FACE - 0.1, high), (FACE - 0.72, high)], (1, 1, 1))
    for i in range(1, 9):
        if i == 4:
            continue  # the mount is there
        a = math.tau * i / 8
        out = Vector((math.cos(a), math.sin(a), 0))
        place = Matrix((Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1)), out)).transposed().to_4x4()
        place.translation = out * (CORNER - 0.35) + Vector((0, 0, (LOW + HIGH) / 2))
        plate = [(-0.75, -1.85), (0.75, -1.85), (1.15, -1.15), (1.15, 1.15), (0.75, 1.85), (-0.75, 1.85), (-1.15, 1.15), (-1.15, -1.15)]
        with p.on_bone(shade=(1, 1, 1) if i % 2 else DARK):
            p.slab("Hardware", place, plate, 0.8, 0.2)
        p.bolt(place, 0, 0, 0.78, 0.34, "Secondary")
    for i in range(4):
        turn = Matrix.Rotation(math.tau * (i + 0.5) / 4, 4, "Z")
        arm = turn @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0.42), (0, 1, 0, 0), (0, 0, 0, 1)))
        with p.on_bone(shade=DARK):
            p.slab("Hardware", arm, [(1.6, -2.7), (8.4, -2.9), (8.4, -1.6), (3.0, -0.5), (1.6, -0.5)], 0.84, 0.14, both=True)


def hub(p):
    with p.on_bone(shade=DARK):
        p.turned("Hardware", (0, 0, -3.1), (0, 0, 0.35), [(0, 1.3), (0.12, 1.6), (0.35, 1.9), (0.55, 2.7), (0.72, 3.7), (0.9, 3.85), (1, 3.6)], 24)
    p.turned("Secondary", (0, 0, -0.15), (0, 0, 0.12), [(0, 3.72), (0.3, 3.95), (0.7, 3.95), (1, 3.72)], 24)


def book(p):
    x0 = HINGE_AT[0]
    spine = HINGE - THICK - 0.1
    p.turned("Accent", (x0 - LONG - 0.1, 0, spine), (x0 + LONG + 0.1, 0, spine), [(0, 0.55), (0.02, 0.72), (0.98, 0.72), (1, 0.55)], 14)
    for x in (-3.6, -1.2, 1.2, 3.6):
        p.turned("Secondary", (x0 + x - 0.2, 0, spine), (x0 + x + 0.2, 0, spine), [(0, 0.74), (0.25, 0.84), (0.75, 0.84), (1, 0.74)], 14)
    # The back of the book shows between the pages, with a cord of brass around it.
    back = HINGE - 0.42
    p.turned("Accent", (x0 - LONG + 0.2, 0, back), (x0 + LONG - 0.2, 0, back), [(0, 0.3), (0.02, 0.38), (0.98, 0.38), (1, 0.3)], 10)
    for k in range(9):
        x = -4.0 + k
        p.turned("Secondary", (x0 + x - 0.12, 0, back), (x0 + x + 0.12, 0, back), [(0, 0.38), (0.3, 0.45), (0.7, 0.45), (1, 0.38)], 10)
    for side, bone in ((-1, "Near"), (1, "Far")):
        place = wing(side)
        with p.on_bone(bone):
            cover = box(-LONG - 0.25, 0.45, LONG + 0.25, REACH, 0.2)
            p.slab("Accent", place @ Matrix.Translation((0, 0, -THICK - 0.42)), cover, 0.42, 0.1, both=True)
            for s in (-1, 1):
                clasp = [(s * (LONG + 0.38), REACH + 0.12), (s * (LONG - 1.0), REACH + 0.12), (s * (LONG + 0.38), REACH - 1.3)]
                outline = clasp if s < 0 else clasp[::-1]
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
                p.slab("Secondary", place @ Matrix.Translation((0, 0, -THICK - 0.52)), outline if area > 0 else outline[::-1], 0.66, 0.12, both=True)
        # The edges of all its pages: thin steps, light and dark in turns.
        for k in range(9):
            low, shade = -THICK + k * THICK / 9, 0.9 if k % 2 else 0.42
            inn = 0.0 if k % 2 else 0.07
            with p.on_bone(bone, (shade, shade**1.2, shade**1.5)):
                sheet = box(-LONG + 0.25 + inn, GUTTER - 0.06, LONG - 0.25 - inn, PAGE + 0.12 - inn)
                p.slab("Primary", place @ Matrix.Translation((0, 0, low)), sheet, THICK / 9 - 0.01, 0.01)
    # A ribbon that hangs out of the book toward the front of the spine.
    with p.on_bone("Near"):
        place = wing(-1)
        path = [(LONG - 1.5, 1.0, 0.1), (LONG - 0.2, 1.1, 0.12), (LONG + 0.35, 1.15, -0.25), (LONG + 0.5, 1.2, -1.3), (LONG + 0.45, 1.25, -2.1)]
        p.horn("Accent", [tuple(place @ Vector(q)) for q in path], [0.3, 0.3, 0.3, 0.3, 0.22], 6, 0.12, tuple(place.to_3x3() @ Vector((0, 1, 0))))


def build():
    p = Book("ForbiddenHoverPad2", SIZE, PLACES, seed=9)
    pad(p, on(LEFT, 10), 3.0, 1.5)
    with p.on_bone(shade=DARK):
        p.slab("Hardware", on(LEFT, 7.4), [(-3.4, -2.6), (3.4, -2.6), (3.4, -0.6), (2.3, 1.2), (1.5, 2.3), (-1.5, 2.3), (-2.3, 1.2), (-3.4, -0.6)], 1.5, 0.25, both=True)
    frame(p)
    hub(p)
    book(p)
    return p


def light(objects):
    """What every mech carries. Nothing of it turns on a wall, so each channel stays one piece."""
    for o in objects:
        o.vertex_groups.clear()
    made = lighten(objects, {"Primary": 4600, "Secondary": 1700, "Accent": 600, "Hardware": 1100, "Glow": 1300, "Detail": 1300})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(30))
    return made


def circle():
    """The rune circle on the ground, 26 studs across: two rings of runes, a star with seven points and a small ring at each point."""
    outer, inner = Strokes(), Strokes()
    for r, wide in ((12.5, 0.26), (12.8, 0.12), (10.4, 0.2), (7.2, 0.15)):
        outer.circle(r, wide, 64)
    outer.band(34, 10.75, 12.15, 0.2, 800)
    tips = [(10.4 * math.cos(math.tau * i / 7), 10.4 * math.sin(math.tau * i / 7)) for i in range(7)]
    for i, a in enumerate(tips):
        outer.circle(0.62, 0.16, 14, a)
        outer.circle(0.2, 0.2, 8, a)
        # The lines of the star stop at the small rings and at the ring in the middle.
        b = tips[(i + 3) % 7]
        a, b = np.array(a), np.array(b)
        way = (b - a) / np.linalg.norm(b - a)
        mid = -(a @ way)
        half = math.sqrt(max(0.0, 7.2**2 - (a @ a - mid * mid)))
        outer.strip([a + way * 0.7, a + way * (mid - half)], 0.13)
        outer.strip([a + way * (mid + half), b - way * 0.7], 0.13)
    inner.circle(5.46, 0.14, 48)
    inner.circle(2.2, 0.14, 32)
    inner.band(15, 5.8, 6.95, 0.19, 900)

    def flat(x, y):
        return (x, y, 0)

    made = [outer.object("Glow", flat), inner.object("Detail", flat)]
    for o in made:
        # A mesh without any height could lose its size in Studio.
        for i, v in enumerate(o.data.vertices):
            v.co.z = 0.03 * (i % 2)
    return made


def fall():
    """The spell that runs from the pad toward the ground: faint runes in a ring 7 studs high, fewer and darker further down."""
    pick, made = random.Random(41), []
    for channel, r, count in (("Glow", 8.6, 18), ("Detail", 7.6, 16)):
        runes = Strokes()
        for level in range(4):
            for k in range(count):
                # The top row has all of its runes, so that the middle of the mesh is the middle of the ring.
                if (k + level) % 2 == 0 and (level == 0 or pick.random() < 0.8 - 0.15 * level):
                    runes.rune(pick.randrange(10**6), (math.tau * r * k / count, -1.6 - 1.75 * level - pick.uniform(0, 0.4 * min(level, 1))), (1.2, 1.35), 0.13)
        points = np.array([(r * math.cos(x / r), r * math.sin(x / r), y) for x, y in runes.points])
        n = len(points)
        light = np.clip(0.52 + 0.052 * points[:, 2], 0.12, 1)
        # They show from both sides.
        faces = runes.faces + [tuple(i + n for i in f[::-1]) for f in runes.faces]
        points = np.concatenate([points, points])
        made.append(object_from(channel, points, faces, np.zeros((2 * n, 1), int), np.ones((2 * n, 1)), ["Root"], np.tile(light[:, None], (2, 3))))
    return made


# Models that the game moves next to the part: what build.py calls the file, and what builds it.
EFFECTS = {"RuneCircle": circle, "RuneFall": fall}
