"""The Shards: giant crystals that burst out of a cracked mound of violet rock, on both sides of the road. They follow the
selenite beams of the Cave of the Crystals at Naica in Mexico, which are up to 11 meters long, here about ten times as big:
https://www.nationalgeographic.com/science/article/giant-crystal-cave-mexico-mystery-solved
A crystal mine stands at their feet, and a mech has walked through it."""

import math

import numpy as np

from nature import Landmark, Rock
from small import *
from draw import METER, Y, along

# Light lilac and pink with bright edges, as in the approved picture: a dark violet foot that turns lilac and then pale pink
# toward the tip. The sun makes its lit and shaded sides. Nothing glows. The rock they stand in is the map's own ("rock"), with
# moss on its flat tops.
KINDS = {
    # Four tints and no more: each is a mesh or two of the landmark, and a model has at most 12.
    # Upper lilac tones (85th percentile) in docs/maps/approved/crevasse.jpg were
    # 224/174/255 against 199/173/226 in the eighth hero view. Keep the tips pink.
    "foot": dict(code="#8055ad", rough=0.3),
    "violet": dict(code="#bb87ec", rough=0.3),
    "pink": dict(code="#e5a6f5", rough=0.3),
    "pale": dict(code="#dfbde9", rough=0.3),
    # "bed" is rock of its own color in Roblox too, so it shows no shine.
    "bed": dict(code="#597d72", rough=0.95),
}
# The tints of a crystal from its foot to its tip.
LIGHT, DEEP = ("foot", "violet", "violet", "pink", "pale"), ("foot", "foot", "violet", "pink", "pale")
STUD = METER.to_scale()[0]


def mesh(w, kind, points, triangles):
    """Adds triangles to the landmark's one mesh of a kind. They are gathered here and handed over at the end."""
    all_points, all_triangles = w.gathered.setdefault(kind, ([], []))
    n = len(all_points)
    all_points.extend(points)
    all_triangles.extend([(n + a, n + b, n + c) for a, b, c in triangles])


def striated_face(w, kind, a, b, c, d, phase):
    """One taper in the plane of a long face. The points inside the face share its edges with the surrounding glass."""
    # critic/SOURCES.txt, robocraft/rc03.jpg: axial streaks on ice, luma 157 to 142 over 15 px
    # at y=160 on a 570 x 320 frame. Use the neighboring lilac tint without a second glass layer.
    middle = 0.48 + 0.28 * math.sin(phase)
    width = 0.045 + 0.018 * math.cos(phase)
    low, high = a.lerp(d, 0.08), b.lerp(c, 0.08)
    left, right = low.lerp(high, middle - width), low.lerp(high, middle + width)
    tip = low.lerp(high, middle).lerp(d.lerp(c, middle), 0.7 + 0.23 * math.sin(phase * 2))
    mesh(w, kind, [a, b, c, d, left, right, tip],
         [(0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 6, 5), (2, 3, 6), (3, 4, 6), (3, 0, 4)])
    mesh(w, "pink" if kind == "violet" else "violet", [left, right, tip], [(0, 1, 2)])


def crystal(w, base, way, long, thick, kinds=LIGHT, cap="chisel", solid=True, snapped=False):
    """A six-sided crystal from `base` along `way`: one flat face per side, a thin pale cut along every edge and a slim step
    near the tip. `kinds` are its tints from the foot to the top. `cap` is how it ends: "chisel" comes to a slanted blade,
    "broken" is snapped off in jagged steps. A `snapped` one broke off at its foot, too."""
    r = w.random
    base, way = Vector(base), Vector(way).normalized()
    u = way.orthogonal().normalized()
    u = Matrix.Rotation(r.uniform(0, 6.3), 3, way) @ u
    v = way.cross(u)
    corners = []
    for k in range(6):
        a = k * math.pi / 3 + r.uniform(-0.12, 0.12)
        far = thick * r.uniform(0.82, 1.14)
        corners.append(Vector((math.cos(a) * far * 1.18, math.sin(a) * far * 0.9)))
    # Every corner is cut into a narrow strip, which catches the light.
    ring = []
    for k in range(6):
        p = corners[k]
        ring += [p.lerp(corners[k - 1], 0.055), p.lerp(corners[(k + 1) % 6], 0.055)]
    step = r.uniform(0.6, 0.72)
    wide = 1.0 + (step - 0.2) * 0.1
    # The width runs evenly between these places, so each side stays one flat face.
    at_ = lambda t: (t, 0.92 + (wide - 0.92) * t / step)
    # Vary growth stages without drawing more random numbers, so the smaller crystals stay in place.
    offset = 0.04 * math.sin(long + thick) if long > 180 else 0
    stations = [(0.0, 0.92), at_(0.13 + offset), at_(0.27), at_(0.44 - offset), (step, wide), (step + 0.006, wide * 0.9)]
    if long > 200:
        stations += [(step + 0.09, wide * 0.9), (step + 0.096, wide * 0.82)]
    last = stations[-1][1]
    place = lambda p, t: base + way * (long * t) + u * p.x + v * p.y
    rows = [[place(p * s, t) for p in ring] for t, s in stations]
    a = r.uniform(0, 6.3)
    ridge = Vector((math.cos(a), math.sin(a)))
    across = Vector((-ridge.y, ridge.x))
    slant = r.uniform(0.03, 0.07) * r.choice((-1, 1))
    shoulder, tips = [], []
    for i, p in enumerate(ring):
        q = p * last
        if cap == "chisel":
            t = 0.93 - 0.08 * abs(q.dot(across)) / thick + slant * q.dot(ridge) / thick
            shoulder.append(place(q, t))
            tips.append(place(ridge * q.dot(ridge) * 0.6, 1.0 + slant * 1.2 * q.dot(ridge) / thick))
        else:
            t = 0.88 + r.choice((-0.06, -0.01, 0.05, 0.1)) * (1 if i % 2 else 0.6)
            shoulder.append(place(q, t))
            tips.append(place(q * 0.45, t + r.uniform(-0.07, 0.03)))
    rows.append(shoulder)
    rows.append(tips)
    low, body, high = kinds[0], kinds[2], kinds[4]
    # Which tint each row has, from the foot to the tip, in soft steps.
    steps = [0, 1, 1] + [2] * (len(rows) - 6) + [3, 3]
    for j in range(len(rows) - 1):
        tone = steps[min(j, len(steps) - 1)]
        for i in range(12):
            k = (i + 1) % 12
            a, b, c, d = rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]
            triangles = [(0, 1, 2)] if (c - d).length < 1e-4 else [(0, 1, 2), (0, 2, 3)]
            if i % 2:  # a face: every other one is a tint lighter
                kind = kinds[min(4, tone + (i // 2) % 2)]
                if long > 180 and j == 2 + (i // 2 + int(long)) % 2:
                    striated_face(w, kind, a, b, c, d, long + i * 1.73)
                    continue
            else:  # the bright edge, which fades into the dark foot
                kind = "pale" if tone >= 2 else kinds[tone + 2]
            mesh(w, kind, [a, b, c, d], triangles)
    if long > 110:
        # Broken growth seams on single facets. Sample all three levels as before
        # so the following shards and their solid shapes keep the same random sequence.
        for t in (r.uniform(0.15, 0.25), r.uniform(0.29, 0.41), r.uniform(0.46, 0.55)):
            scale = lambda h: at_(h)[1] * 1.003
            for i in range(1, 12, 2):
                if r.random() < 0.7:
                    rise = r.uniform(-0.034, 0.034)
                    if abs(rise) < 0.018:
                        continue
                    p, q = ring[i], ring[(i + 1) % 12]
                    end = t + rise
                    seam = [place(p * scale(t), t), place(q * scale(end), end),
                            place(p * scale(t + 0.009), t + 0.009)]
                    mesh(w, kinds[3 if t < 0.3 else 4], seam, [(0, 1, 2)])
    if cap == "chisel" and long > 110:  # a second, lower point beside the tip
        side = u * r.choice((-1, 1))
        splinter(w, base + way * (long * 0.74) + side * thick * 0.55, way + side * 0.12, long * 0.2, thick * 0.34, high)
    if cap == "broken":
        middle = sum(tips, Vector()) / 12 - way * (long * 0.03)
        for i in range(12):
            mesh(w, "pale" if i % 3 == 0 else high, [tips[i], tips[(i + 1) % 12], middle], [(0, 1, 2)])
    mesh(w, low, rows[0], [(0, i + 1, i) for i in range(1, 11)])
    # Where it broke, long pale spikes stand out of the face, no two alike.
    breaks = ([(tips, way, high)] if cap == "broken" else []) + ([(rows[0], -way, body)] if snapped else [])
    for face, out, tint_ in breaks:
        middle = sum(face, Vector()) / 12
        for i in range(0, 12, 2):
            root = face[i].lerp(middle, r.uniform(0.15, 0.55)) - out * thick * 0.25
            splinter(w, root, out + (root - middle) / thick * r.uniform(0.1, 0.5), thick * r.uniform(0.6, 1.9), thick * r.uniform(0.16, 0.3), kinds[3] if i % 6 == 0 else tint_)
    if solid:
        count = max(1, round(long * 0.84 / 45))
        for k in range(count):
            p = base + way * (long * 0.86 * k / count)
            q = base + way * (long * 0.86 * (k + 1) / count)
            n = (q - p).length
            w.solid.append({"shape": "Block", "size": [round(thick * 1.7, 2), round(thick * 1.7, 2), round(n, 2)], "frame": along(p, q) @ move(0, 0, n / 2)})


def splinter(w, base, way, long, thick, kind):
    """A crystal too small for more than six sides and a point."""
    way = Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    around = [(u * math.cos(k * math.pi / 3) + v * math.sin(k * math.pi / 3)) * thick for k in range(6)]
    points = [base + p for p in around] + [base + p * 0.9 + way * (long * 0.74) for p in around] + [base + way * long]
    triangles = [t for i in range(6) for t in ((i, (i + 1) % 6, (i + 1) % 6 + 6), (i, (i + 1) % 6 + 6, i + 6), (i + 6, (i + 1) % 6 + 6, 12))]
    mesh(w, kind, points, triangles)


def leaning(azimuth, lean):
    a, b = math.radians(azimuth), math.radians(lean)
    return Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))


def sprouts(w, x, y, out, count, long, kinds=LIGHT, middle=None):
    """Small crystals around the foot of a big one, all leaning away from it, or from the `middle` of its group."""
    r = w.random
    for _ in range(count):
        a = r.uniform(0, 360)
        far = out * r.uniform(0.85, 1.35)
        px, py = x + math.cos(math.radians(a)) * far, y + math.sin(math.radians(a)) * far
        size = long * r.uniform(0.35, 1.0)
        from_ = math.degrees(math.atan2(py - middle[1], px - middle[0])) if middle else a
        way = leaning(from_ + r.uniform(-30, 30), r.uniform(12, 55))
        cap = "broken" if r.random() < 0.2 else "chisel"
        crystal(w, (px, py, w.ground_at(px, py) + 4), way, size, size * r.uniform(0.1, 0.18), kinds, cap, solid=False)


TALL = 1.25
# x, y, azimuth, lean, length, half width, kinds. The first one of each group is its tallest.
BIG = [
    (292, 108, 150, 7, 362, 40, LIGHT),
    (256, 96, 192, 33, 318, 29, DEEP),
    (322, 132, 38, 27, 300, 31, DEEP),
    (262, 140, 118, 36, 255, 23, LIGHT),
    (318, 72, 305, 37, 262, 26, LIGHT),
    (352, 108, 355, 50, 192, 20, LIGHT),
    (262, 62, 232, 49, 160, 18, LIGHT),
    (300, 168, 82, 48, 170, 18, DEEP),
    (-322, 150, 12, 21, 292, 32, DEEP),
    (-352, 182, 128, 37, 196, 22, LIGHT),
]


def mound(w, x, y, radius, high, feet, seed):
    """A heap of violet rock that the crystals pushed up and split: collars around their feet and deep cracks."""
    z = w.ground_at(x, y)
    r = Rock((x - radius - 40, y - radius - 40, z - 30), (x + radius + 40, y + radius + 40, z + high + 90), 3.0, seed=seed)
    r.limb([(x, y, z - 70, radius), (x + 4, y, z - 18, radius * 0.68), (x, y + 6, z + high * 0.55, radius * 0.24)], 30)
    for fx, fy, azimuth, lean, long, thick, _ in feet:
        way = leaning(azimuth, lean)
        base = Vector((fx, fy, z - 20))
        top = base + way * (high + 36 + thick * 0.5)
        r.limb([(*base, thick * 2.3), (*base.lerp(top, 0.65), thick * 1.55), (*top, thick * 0.75)], 14)
    r.warp(70, 11)
    r.joints(34, 17, 0.5)
    r.layers((9, 22), 7.0, (0.22, -0.16))
    r.wear(((55, 7.0), (20, 3.0), (9, 1.2)))
    r.veins(64, 0.035, 15, 0.6)
    w.stone(r, most=int(radius * 66))
    moss(w, *w.stones["rock"][-1][:2])


def moss(w, points, faces):
    """Moss on what is nearly flat on top of a rock, a little above it."""
    a, b, c = (points[faces[:, i]] for i in range(3))
    normal = np.cross(b - a, c - a)
    flat = normal[:, 2] > 0.8 * np.linalg.norm(normal, axis=1)
    for face in faces[flat]:
        x, y, z = points[face].mean(0)
        if z > w.ground_at(float(x), float(y)) + 8:
            mesh(w, "bed", [Vector((float(p[0]), float(p[1]), float(p[2]) + 0.7)) for p in points[face]], [(0, 1, 2)])


def slab(w, x, y, size, kind="rock", up=0.0):
    """A plate of rock that broke loose and stands on end."""
    r = w.random
    at = Matrix.Translation((x, y, w.ground_at(x, y) + size * 0.14 + up)) @ turn(r.uniform(0, 360)) @ turn(r.uniform(-32, 32), "X")
    low = [at @ Vector((math.cos(k * 1.05) * size * r.uniform(0.6, 1.2), math.sin(k * 1.05) * size * r.uniform(0.4, 0.8), -size * 0.25)) for k in range(6)]
    top = [at @ Vector((math.cos(k * 1.05 + 0.2) * size * r.uniform(0.45, 0.85), math.sin(k * 1.05 + 0.2) * size * r.uniform(0.3, 0.55), size * r.uniform(0.2, 0.42))) for k in range(6)]
    mesh(w, kind, low + top, [t for i in range(6) for t in ((i, (i + 1) % 6, (i + 1) % 6 + 6), (i, (i + 1) % 6 + 6, i + 6))])
    mesh(w, kind, top, [(0, i, i + 1) for i in range(1, 5)])


def shards(w):
    r = w.random
    for number, (x, y, azimuth, lean, long, thick, kinds) in enumerate(BIG):
        # Tall enough to show over the plates from further away.
        long, thick = long * TALL, thick * (1 + (TALL - 1) / 2)
        way = leaning(azimuth, lean)
        foot = Vector((x, y, w.ground_at(x, y) + 12)) - way * 34
        crystal(w, foot, way, long + 34, thick, kinds, "broken" if number in (2, 4, 6, 9) else "chisel")
        # Side shards of different sizes that grew out of its stem.
        u = way.orthogonal().normalized()
        for k in range(3):
            turned = Matrix.Rotation(k * 2.4 + r.uniform(-0.4, 0.4), 3, way) @ u
            size = long * r.uniform(0.09, 0.27)
            at = foot + way * (34 + long * r.uniform(0.04, 0.42)) + turned * thick * 0.75
            splinter(w, at, way * r.uniform(0.6, 1.0) + turned * r.uniform(0.45, 0.9), size, size * r.uniform(0.11, 0.17), kinds[2 + k % 2])
        up = Vector((x, y, w.ground_at(x, y) + 40))
        sprouts(w, up.x, up.y, thick * 1.7, 5, thick * 2.6, kinds, (300, 108) if x > 0 else (-334, 160))
        foot_of(w, x, y, thick, thick * 2.3)
        frost(w, x, y, thick)
    mound(w, 300, 108, 158, 52, BIG[:8], 41)
    mound(w, -334, 160, 92, 36, BIG[8:], 43)
    for x, y, out in ((300, 108, 165), (-334, 160, 96)):
        for _ in range(26):
            a, far = r.uniform(0, 2 * math.pi), out * r.uniform(0.82, 1.22)
            slab(w, x + math.cos(a) * far, y + math.sin(a) * far, r.uniform(6, 22))
        for k in range(7):  # clumps of small crystals that break through around it
            a = k * 0.9 + r.uniform(-0.3, 0.3)
            px, py = x + math.cos(a) * out * 0.98, y + math.sin(a) * out * 0.98
            sprouts(w, px, py, 7, 4, r.uniform(20, 42), LIGHT if k % 2 else DEEP, (x, y))


def foot_of(w, x, y, thick, out_to):
    """What lies around the foot of a big crystal: broken blocks that lean on it."""
    r = w.random
    for k in range(7):
        a = k * 0.9 + r.uniform(-0.35, 0.35)
        far = thick * r.uniform(1.5, 2.3)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        size = thick * r.uniform(0.35, 0.75)
        slab(w, px, py, size, up=max(0.0, out_to - math.hypot(px - x, py - y)) * 0.12)


def frost(w, x, y, thick):
    """The crust of small pale crystals around a big one's foot, thickest close to it."""
    r = w.random
    for k in range(46):
        a, far = r.uniform(0, 2 * math.pi), thick * (1.0 + 2.4 * r.random() ** 2)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        size = r.uniform(7, 24) * max(0.45, 1.6 - far / thick * 0.42)
        way = leaning(math.degrees(a) + r.uniform(-40, 40), r.uniform(10, 70))
        splinter(w, Vector((px, py, w.ground_at(px, py) - 1 + max(0.0, 2.2 * thick - far) * 0.25)), way, size, size * r.uniform(0.16, 0.26), ("pale", "pink", "violet", "foot")[k % 4])


def broken(w):
    """One beam snapped and fell. Its two pieces lie where they came down, with what splintered off between them."""
    r = w.random
    for x, y, azimuth, long, thick, cap in ((-400, -232, 6, 128, 21, "broken"), (-250, -205, 196, 96, 19, "chisel")):
        way = leaning(azimuth, 89)
        base = Vector((x, y, w.ground_at(x, y) + thick * 0.62))
        if cap == "chisel":  # the tip half: its broken end looks back at the other one
            base = base + Vector((-way.x, -way.y, 0)) * 112
        way.z = (w.ground_at(x + way.x * long, y + way.y * long) - w.ground_at(x, y)) / long
        crystal(w, base, way, long, thick, LIGHT, cap, snapped=cap == "chisel")
    for _ in range(30):
        x, y = -252 + r.gauss(0, 30), -220 + r.gauss(0, 22)
        size = r.uniform(7, 30)
        crystal(w, (x, y, w.ground_at(x, y) + size * 0.08), leaning(r.uniform(0, 360), r.uniform(72, 92)), size, size * r.uniform(0.1, 0.2), r.choice((LIGHT, DEEP)), r.choice(("chisel", "broken")), False)
    for _ in range(12):
        slab(w, -250 + r.gauss(0, 55), -222 + r.gauss(0, 32), r.uniform(3, 7))


# --- the mine, in meters --------------------------------------------------------------------------------------------


def head_frame(w, kicked=None):
    """The tower over a shaft: a lattice of 15 m with its wheel, the back leg that takes the rope's pull and the winding
    house. `kicked` is how far over its top hangs."""
    w.box("slate", "slab", (6.6, 6.6, 0.6), move(0, 0, 0.1), bare="b")
    bend = 11.6 if kicked is None else 5.0
    top = Matrix()
    lattice(w, "any", top, 0, bend, 5.0, 2.4, 11.6, 2.4, 0.2)
    if kicked is not None:
        top = move(1.8, 0, bend) @ turn(kicked, "Y") @ move(-1.8, 0, -bend)
        lattice(w, "any", top, bend + 0.3, 11.6, 5.0, 2.4, 11.6, 2.4, 0.2)
    w.box("slate", "steel", (3.4, 3.4, 0.25), top @ move(0, 0, 11.7))
    rail(w, "ochre", [(-1.7, -1.7, 11.8), (1.7, -1.7, 11.8), (1.7, 1.7, 11.8), (-1.7, 1.7, 11.8), (-1.7, -1.7, 11.8)], top, 2, bars=1)
    for side in (-0.9, 0.9):
        w.bar("any", "steel", top @ Vector((0, side, 11.7)), top @ Vector((0, side, 13.4)), 0.24)
    # The winding wheel turns in the XZ plane.
    at = lambda k, far, y=0.0: top @ Vector((math.cos(k * math.pi / 8) * far, y, 13.4 + math.sin(k * math.pi / 8) * far))
    for k in range(16):
        w.bar("ochre", "steel", at(k, 1.6), at(k + 1, 1.6), 0.28)
        if k % 2 == 0:
            w.rod("slate", at(k, 0), at(k, 1.6), 0.09)
    w.bar("slate", "steel", at(0, 0, -0.6), at(0, 0, 0.6), 0.5)
    for side in (-1.2, 1.2):
        w.bar("any", "steel", top @ Vector((-0.8, side * 0.8, 11.2)), (-7.5, side * 1.7, 0), 0.3)
    w.box("bone", "calm", (4.2, 3.6, 2.8), move(-10.4, 0, 1.4), (0.96, 0.94), bare="b")
    for side in (-1, 1):
        w.box("slate", "ribbed", (4.6, 2.2, 0.16), move(-10.4, side * 0.98, 3.1) @ turn(-side * 24, "X"))
    door(w, move(-8.3, 0), "slate", 1.1, 2.1)
    w.rod("slate", top @ Vector((-1.5, 0, 13.6)), (-9.4, 0, 3.0), 0.1)
    w.rod("slate", top @ Vector((1.6, 0, 13.4)), (0.6, 0, 1.6), 0.1)
    w.box("ochre", "hazard", (1.5, 1.5, 1.9), move(0.4, 0, 1.3), bare="b")  # the cage


def bent_head_frame(w):
    head_frame(w, 106)


def load(w, frame, count, long, spread):
    """A heap of cut crystals."""
    r = w.random
    for _ in range(count):
        p = METER @ frame @ Vector((r.uniform(-spread.x, spread.x), r.uniform(-spread.y, spread.y), r.uniform(0, spread.z)))
        way = leaning(r.uniform(0, 360), r.uniform(20, 85))
        size = long * r.uniform(0.6, 1.3) * STUD
        splinter(w, p - way * size * 0.4, way, size, size * 0.2, r.choice(("violet", "pink", "pale")))


def wagon(w):
    w.box("slate", "machine", (2.6, 1.2, 0.35), move(0, 0, 0.65))
    w.box("any", "old", (2.5, 1.3, 1.05), move(0, 0, 1.35), (1.18, 1.3))
    for side in (-1, 1):
        w.bar("ochre", "steel", (-1.5, side * 0.85, 1.9), (1.5, side * 0.85, 1.9), 0.14)
        for x in (-0.8, 0.8):
            w.tube("slate", "machine", [(0.34, -0.09), (0.34, 0.09)], move(x, side * 0.62, 0.36) @ turn(90, "X"), 1, 8, caps="steel")


def loco(w):
    w.box("slate", "machine", (3.6, 1.3, 0.4), move(0, 0, 0.7))
    w.box("any", "calm", (2.0, 1.2, 1.1), move(0.6, 0, 1.45), (0.92, 0.85), cut=0.12, bare="b")
    w.box("any", "calm", (1.3, 1.35, 1.8), move(-1.05, 0, 1.8), (0.9, 0.95), cut=0.1, bare="b")
    w.box("slate", "machine", (1.34, 1.38, 0.55), move(-1.05, 0, 2.2), (0.95, 0.97), bare="tb")
    w.box("red", "calm", (0.16, 1.45, 0.3), move(1.82, 0, 0.75))
    w.box("bone", "calm", (0.14, 0.35, 0.28), move(1.66, 0, 1.75))
    for x in (-1.2, 1.0):
        for side in (-0.62, 0.62):
            w.tube("slate", "machine", [(0.4, -0.09), (0.4, 0.09)], move(x, side, 0.42) @ turn(90, "X"), 1, 8, caps="steel")


def railway(w, points, train=(), derailed=()):
    """A narrow track over the ground through places in studs. `train` is how far along, in studs, each wagon stands, and
    the locomotive is the last. Those in `derailed` lie beside it."""
    points = [Vector((p[0], p[1], 0)) for p in points]
    spots = []
    for p, q in zip(points, points[1:]):
        count = max(1, round((q - p).length / 3.2))
        spots += [p.lerp(q, i / count) for i in range(count)]
    spots.append(points[-1])
    for p in spots:
        p.z = w.ground_at(p.x, p.y) + 0.5
    METERS = METER.inverted()
    for i, (p, q) in enumerate(zip(spots, spots[1:])):
        way = (q - p).normalized()
        side = Vector((-way.y, way.x, 0)).normalized()
        heading = math.degrees(math.atan2(way.y, way.x))
        w.box("red", "old", (0.35, 2.0, 0.16), METERS @ Matrix.Translation((p + q) / 2 - Z * 0.3) @ turn(heading) @ METER, bare="b")
        for s in (-0.65, 0.65):
            w.rod("slate", METERS @ (p + side * s), METERS @ (q + side * s), 0.11)
    for k, far in enumerate(train):
        i = min(int(far / 3.2), len(spots) - 2)
        way = spots[i + 1] - spots[i]
        heading = math.degrees(math.atan2(way.y, way.x))
        here = Matrix.Translation(spots[i]) @ turn(heading)
        if k in derailed:
            here = Matrix.Translation(spots[i] + Vector((-way.y, way.x, 0)).normalized() * 3.4 - Z * 0.2) @ turn(heading + 24) @ turn(-78, "X")
        frame = METERS @ here @ METER
        if k == len(train) - 1:
            w.put("loco", frame, "ochre")
        else:
            w.put("wagon", frame, ("teal", "orange", "red")[k % 3])
        if k in derailed:  # what it carried
            load(w, METERS @ Matrix.Translation(spots[i] + Vector((-way.y, way.x, 0)).normalized() * 6 - Z * 0.5) @ METER, 9, 1.1, Vector((1.4, 1.0, 0.2)))


def conveyor(w, fallen=False):
    """A belt that carries crystals up to drop them on a heap. A `fallen` one broke in the middle."""
    a, b = Vector((-9.5, 0, 0.9)), Vector((9.5, 0, 8.5))
    parts = ((a, b),)
    if fallen:
        parts = ((a, a.lerp(b, 0.45) - Z * 2.4), (a.lerp(b, 0.6) - Z * 4.6, b - Z * 7.2 + Y * 2.5))
    for p, q in parts:
        w.truss("any", p, q, 0.9, 2.2, 0.12)
        at = along(p, q) @ move(0, 0, (q - p).length / 2) @ turn(-90, "Y")
        w.box("slate", "steel", ((q - p).length, 1.3, 0.12), at @ move(0, 0, 0.58))
        for side in (-0.72, 0.72):
            w.rod("ochre", p + Y * side + Z * 0.75, q + Y * side + Z * 0.75, 0.14)
    for t in (0.3, 0.68, 0.96):
        p = a.lerp(b, t)
        if fallen and t > 0.3:
            p.z = 0.8
        for side in (-0.8, 0.8):
            w.bar("slate", "steel", (p.x, side * 1.6, -0.4), (p.x, side * 0.5, p.z - 0.4), 0.22)
    w.box("ochre", "hazard", (2.2, 2.2, 1.6), move(-10.1, 0, 0.8), (0.9, 0.9), bare="b")
    if not fallen:
        w.box("slate", "machine", (1.6, 1.8, 1.2), move(10, 0, 8.5), (0.8, 0.8))


def broken_conveyor(w):
    conveyor(w, True)


own(bent_head_frame, wagon, loco, conveyor, broken_conveyor, falls=(head_frame,))


def spoil(w, x, y, radius, high):
    """A heap of broken rock from the shaft, in studs, with lumps and splinters of crystal on its skirt."""
    r = w.random
    around, rings = 20, (1.15, 0.92, 0.68, 0.46, 0.25, 0.1)
    points = []
    for j, share in enumerate(rings):
        for i in range(around):
            a = 2 * math.pi * (i + j * 0.5) / around
            far = radius * share * r.uniform(0.78, 1.22)
            px, py = x + math.cos(a) * far, y + math.sin(a) * far
            points.append(Vector((px, py, w.ground_at(px, py) - 1 + high * (1 - share / 1.15) ** 0.9 * r.uniform(0.7, 1.3))))
    points.append(Vector((x, y, w.ground_at(x, y) + high)))
    triangles = []
    for j in range(len(rings) - 1):
        for i in range(around):
            a, b = j * around + i, j * around + (i + 1) % around
            triangles += [(a, b, a + around), (b, b + around, a + around)]
    top = (len(rings) - 1) * around
    triangles += [(top + i, top + (i + 1) % around, len(points) - 1) for i in range(around)]
    mesh(w, "rock", points, triangles)
    for k in range(24):
        a, far = r.uniform(0, 6.3), radius * r.uniform(0.3, 1.35)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        up = high * max(0, 1 - far / radius / 1.15) ** 0.9
        slab(w, px, py, r.uniform(1.4, 3.8), "rock", up)
        if k % 3 == 0:
            splinter(w, Vector((px + 3, py, w.ground_at(px + 3, py))), leaning(r.uniform(0, 360), 70), r.uniform(4, 8), 0.9, "pink")


def crystal_truck(w, x, y, turned, paint, pressed=False):
    frame = w.at(x, y, turned, 9)
    w.put("dumper", frame @ FLAT if pressed else frame, paint)
    load(w, frame @ move(-7, 0, 0.1), 8, 1.5, Vector((1.2, 1.4, 0.3)))  # what it has just tipped out


def mine(w):
    r = w.random
    # The main yard, south of the big mound, between it and the road.
    w.put("head_frame", w.at(384, -106, 196, 12), "ochre")
    w.put("bent_head_frame", w.at(226, -92, 150, 12), "red")
    railway(w, [(452, -40), (400, -80), (322, -130), (248, -146), (204, -116), (172, -20), (148, 80), (142, 190), (176, 276), (260, 318)], (14, 19, 24, 29, 34.5), (1, 2))
    w.put("conveyor", w.at(326, -78, 214, 20) @ move(9.5), "teal")
    spoil(w, 262, -96, 23, 18)
    for x, y, t, paint in ((422, -148, 100, "sage"), (330, -176, 8, "bone")):
        w.put("cabin", w.at(x, y, t, 7), paint)
    for x, y, t, roof in ((296, -194, -6, "teal"), (246, -184, 24, "red"), (384, -178, 76, "red"), (188, -140, 80, "teal")):
        w.put("cottage", w.at(x, y, t, 9) @ FLAT, roof)
    w.put("cabin", w.at(404, -190, -32, 7), "ochre")
    crystal_truck(w, 322, -205, 160, "ochre")
    crystal_truck(w, 232, -50, 236, "red", True)
    crystal_truck(w, 424, -92, 60, "teal")
    crystal_truck(w, 362, -156, 14, "sage", True)
    for x, y, t, gone in ((368, -198, 40, False), (290, -160, 200, True), (312, -222, 150, False), (206, -156, 10, False), (188, -62, 70, True)):
        w.put("street_lamp", w.at(x, y, t, 1) @ (turn(84, "Y") if gone else Matrix()), "slate")
    for x, y in ((352, -190), (268, -168), (240, -108), (402, -120), (340, -214)):
        crates(w, w.at(x, y, r.uniform(0, 90), 6), 9, 4)
    for x, y, paint in ((276, -214, "teal"), (198, -116, "red"), (396, -212, "ochre"), (262, -206, "bone")):
        w.put("sedan", w.at(x, y, r.uniform(0, 180), 4) @ (FLAT if x < 300 else Matrix()), paint)

    # What the last shift left at the road's edge.
    for x, y, t in ((346, -222, 20), (388, -224, 110), (318, -240, 72)):
        crates(w, w.at(x, y, t, 4), 7, 3)
    crystal_truck(w, 382, -208, 188, "red")
    w.put("sedan", w.at(342, -212, 130, 4), "bone")
    railway(w, [(470, -214), (404, -222), (356, -212), (300, -228), (262, -250)], (44, 49, 54), (0,))
    w.put("cottage", w.at(312, -214, -18, 9) @ FLAT, "red")
    w.put("street_lamp", w.at(374, -232, 160, 1), "slate")

    # The camp at the fallen beam, on both sides of it.
    w.put("bent_head_frame", w.at(-150, -264, 14, 12), "ochre")
    w.put("broken_conveyor", w.at(-352, -272, 24, 20) @ move(9.5), "teal")
    spoil(w, -438, -176, 24, 15)
    spoil(w, -404, -150, 15, 10)
    for x, y, t, paint in ((-182, -144, 196, "bone"), (-286, -136, 172, "sage")):
        w.put("cabin", w.at(x, y, t, 7), paint)
    for x, y, t, roof in ((-214, -262, 20, "red"), (-262, -266, -14, "teal"), (-232, -148, 60, "red")):
        w.put("cottage", w.at(x, y, t, 9) @ FLAT, roof)
    crystal_truck(w, -112, -172, 118, "sage")
    crystal_truck(w, -300, -258, 14, "ochre", True)
    railway(w, [(-92, -232), (-124, -160), (-214, -124), (-320, -118), (-430, -128)], (30, 35, 40.5, 46), (0,))
    for x, y, t, gone in ((-160, -158, 160, False), (-248, -138, 30, False), (-330, -262, 100, True), (-362, -146, 0, False)):
        w.put("street_lamp", w.at(x, y, t, 1) @ (turn(84, "Y") if gone else Matrix()), "slate")
    for x, y in ((-198, -250), (-332, -250), (-268, -148)):
        crates(w, w.at(x, y, r.uniform(0, 90), 6), 9, 4)

    # A second shaft north of the mound.
    w.put("head_frame", w.at(316, 314, 250, 12), "red")
    spoil(w, 388, 300, 30, 19)
    w.put("cabin", w.at(236, 350, 14, 7), "bone")
    w.put("cottage", w.at(196, 318, 70, 9) @ FLAT, "teal")
    crystal_truck(w, 262, 282, 190, "teal")
    for x, y, t in ((214, 288, 0), (292, 358, 200), (360, 344, 150)):
        w.put("street_lamp", w.at(x, y, t, 1) @ (turn(84, "Y") if t == 0 else Matrix()), "slate")
    crates(w, w.at(342, 280, 30, 6), 10, 4)
    w.put("mast", w.at(420, 362, 0, 2), "red")
    w.put("bent_mast", w.at(-128, -150, 0, 2), "red")

    # A mech walked through both camps and up the road's side.
    w.tracks([(456, -230, 0), (362, -188, 0), (268, -192, 0), (200, -130, 0), (150, -30, 0)], 24, 10)
    w.tracks([(-96, -288, 0), (-170, -248, 0), (-258, -240, 0), (-270, -160, 0), (-350, -124, 0), (-440, -150, 0)], 24, 10)


def landmark():
    w = Landmark("Shards", "crevasse", 41)
    w.gathered = {}
    shards(w)
    broken(w)
    mine(w)
    for kind, (points, triangles) in w.gathered.items():
        v = np.array(points, np.float32)
        n = len(v)
        w.stones.setdefault(kind, []).append((v, np.array(triangles), np.ones(n), np.zeros(n), np.zeros(n)))
    return w
