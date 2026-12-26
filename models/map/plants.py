"""What grows in the arena, and the scrap that fell off along its roads. Both are small, so a ground of sand gets a size and
rushes by when a mech runs: a tuft of dry grass reaches a pilot to the chest, a bush is as large as a car, and a dead tree
reaches a mech to the knee.

Looked at before drawing: the tufts in front of the car and the bushes at the foot of the cliffs in Crossout, those along the
tracks in World of Tanks, and the small trees on the rock in Robocraft (docs/maps/arena-critique.md has the links).
"""

import itertools
import math
import random

from draw import METER, Wreck, move, turn  # it loads Blender
import bmesh
from mathutils import Vector
from rocks import finished

# One stud of the game in a group as it is drawn here: the map grows 2.5 times, and a group is put down 2.1 to 3.4 times as
# large (put_plants in arena_places.py, Shared.GroundCover). Sizes of plants are in studs of the game.
STUD = 1 / (2.5 * 2.7)
# A mesh has one color, so a blade is cut in pieces: dark at the root, then olive, and straw at the tip. Roblox's sun shows
# them at about (75, 78, 40), (122, 125, 68) and (190, 170, 95). Dead wood is gray brown.
STRAW, WOOD, SAGE = "#7E6830", "#584A3E", ("#575022", "#2F2C15")
PAINTS = {"tip": STRAW, "olive": SAGE[0], "root": SAGE[1], "wood": WOOD}
# What each group is made of: how many tufts of grass, dry bushes, agaves and trees. The bush or the tree is in the middle. The
# agaves have a group of their own, because maps with snow share the others.
PLANTS = {
    "Grass1": (12, 0, 0, 0),
    "Grass2": (13, 0, 0, 0),
    "Brush1": (7, 1, 0, 0),
    "Brush2": (9, 1, 0, 0),
    "Agave1": (6, 0, 3, 0),
    "DeadTree1": (6, 0, 0, 1),
    "DeadTree2": (5, 0, 0, 2),
}
# What stands far from the camera, or in large numbers: a strip of dry grass and low bushes with a third of the triangles of the groups
# above. Its blades and leaves are two to three times as wide, because from 400 studs away the thin ones are gone. How many wide tufts
# and round bushes each has.
SCRUB = {"Scrub1": (9, 0), "Scrub2": (4, 3)}
UP = Vector((0, 0, 1))
# What grows on the twigs of a bush, and half its width as a share of the bush: bare twigs, leaves and dry leaves.
SPRIGS = (("root", 0.004), ("olive", 0.01), ("tip", 0.008), ("olive", 0.011), ("tip", 0.007), ("olive", 0.009))


class Group:
    """The faces of a group, one ball for each paint. A corner can say which way it is lit from: all blades of a tuft are lit
    like one round tuft, or each of them is a flat bright or black splinter."""

    def __init__(self, paints):
        self.balls = {paint: bmesh.new() for paint in paints}
        self.soft = {paint: ball.verts.layers.float_vector.new("soft") for paint, ball in self.balls.items()}

    def face(self, paint, places, lit=None):
        ball, layer = self.balls[paint], self.soft[paint]
        corners = [ball.verts.new(place) for place in places]
        if lit:
            for corner in corners:
                corner[layer] = lit
        ball.faces.new(corners)

    def strip(self, paint, pairs, lit):
        """A thin strip that is seen from both sides, through pairs of corners. An end where both are the same is a point."""
        for (a, b), (c, d) in itertools.pairwise(pairs):
            ring = [a, b, d] if c == d else [a, d, c] if a == b else [a, b, d, c]
            self.face(paint, ring, lit)
            self.face(paint, ring[::-1], lit)

    def meshes(self, name):
        made = []
        for paint, ball in self.balls.items():
            bmesh.ops.remove_doubles(ball, verts=[v for v in ball.verts if v[self.soft[paint]].length == 0], dist=1e-5)
            bmesh.ops.triangulate(ball, faces=ball.faces)
            # No name that a mesh of the old plants has, or Roblox would show that one (models/assets.json).
            thing = finished(f"{name}{paint.title()}", ball)
            mesh = thing.data
            soft = [Vector(v.vector) for v in mesh.attributes["soft"].data]
            normals = [corner.vector.copy() for corner in mesh.corner_normals]
            mesh.normals_split_custom_set(
                [soft[loop.vertex_index] if soft[loop.vertex_index].length else n for loop, n in zip(mesh.loops, normals)]
            )
            mesh.attributes.remove(mesh.attributes["soft"])
            made.append((thing, PAINTS[paint]))
        return made


def blade(group, pick, foot, out, outer, long, wide, paints, kind):
    """A blade of grass that tapers and bends over, more so the further out it stands (`outer`, 0 to 1). `kind` says how its
    colors change."""
    root, olive = paints
    lean, droop = outer * pick.uniform(0.35, 0.85) + 0.08, outer * pick.uniform(0.15, 0.6)
    side = (out.cross(UP) + UP * pick.uniform(-0.4, 0.4) + out * pick.uniform(-0.7, 0.7)).normalized()
    slant = pick.choice((-0.06, 0.06))

    def at(t):
        return foot + out * long * lean * t**1.8 + UP * long * (t - droop * t * t) * (1.1 - 0.25 * lean)

    def across(t):
        # It grows out of a point, and is widest a third of the way up. Colors meet at a slant, not at a straight cut.
        half = side * wide * (1 - t) ** 0.6 * 1.28
        return (at(t), at(t)) if t in (0, 1) else (at(t - slant) - half, at(t + slant) + half)

    lit = (UP * 0.8 + out * 0.55 * outer + Vector((pick.gauss(0, 0.12), pick.gauss(0, 0.12), 0))).normalized()
    low, mid = pick.uniform(0.2, 0.38), pick.uniform(0.5, 0.7)
    group.strip(root, [across(0), across(low)], lit)
    # Two of five blades turn from olive to straw, two are straw above the root, and one stays olive.
    if kind == 2 and outer < 0.5:
        group.strip("tip", [across(low), across(1)], lit)
    elif kind in (0, 3) and olive:
        group.strip(olive, [across(low), across(mid)], lit)
        group.strip("tip", [across(mid), across(1)], lit)
    else:
        group.strip(olive if kind == 1 and olive else "tip", [across(low), across(mid), across(1)], lit)


def tuft(group, pick, x, y, high, paints):
    """A tuft of dry grass: 30 thin blades from one root. The middle ones stand up and are the longest, the outer ones hang
    over. `paints` are those of the root and of what is still a little green."""
    blades, wind = 30, Vector((pick.gauss(0, 0.12), pick.gauss(0, 0.12), 0))
    for k in range(blades):
        way, outer = k * 2.4 + pick.uniform(-0.5, 0.5), math.sqrt((k + 0.5) / blades)
        out = Vector((math.cos(way), math.sin(way), 0))
        foot = Vector((x, y, -0.35 * STUD)) + out * high * 0.24 * outer
        long = high * pick.uniform(0.75, 1.08) * (1.08 - 0.45 * outer**2)
        blade(group, pick, foot, out + wind, outer, long, high * pick.uniform(0.024, 0.036), paints, k % 5)


def bough(group, paint, places, thick, sides, end=True):
    """A branch as one bent tube through some places, so no gap opens where it bends. `thick` is its radius at each place, and
    it ends in a point, or is broken off."""
    across, rings = None, []
    for i, place in enumerate(places):
        way = (places[min(i + 1, len(places) - 1)] - places[max(i - 1, 0)]).normalized()
        across = (across - way * across.dot(way)) if across else way.cross(Vector((0.4, 1, 0.1)))
        across.normalize()
        other = way.cross(across)
        turns = [2 * math.pi * k / sides for k in range(sides)]
        rings.append([place + (across * math.cos(a) + other * math.sin(a)) * thick[i] for a in turns])
    if end:
        rings[-1] = [places[-1]] * sides
    for low, high in itertools.pairwise(rings):
        for k in range(sides):
            m = (k + 1) % sides
            group.face(paint, [low[k], low[m], high[k]] if high[k] == high[m] else [low[k], low[m], high[m], high[k]])
    if not end:
        group.face(paint, rings[-1])


def bent(pick, foot, way, long, steps, crook, rise=0.0):
    """Places along a branch that changes its way a little at each step."""
    places, way = [foot], way.normalized()
    for _ in range(steps):
        way = (way + Vector((pick.gauss(0, crook), pick.gauss(0, crook), pick.gauss(rise, crook * 0.6)))).normalized()
        places.append(places[-1] + way * long / steps)
    return places


def on(places, thick, t):
    """The place at a share of the way along a branch, which way the branch goes there, and how thick a twig can start in it: a
    thicker one would show its open end."""
    at = min(t, 0.999) * (len(places) - 1)
    k = int(at)
    most = (thick[k] + (thick[k + 1] - thick[k]) * (at - k)) * 0.85
    return places[k].lerp(places[k + 1], at - k), (places[k + 1] - places[k]).normalized(), most


def beside(pick, way, spread):
    """A way that leaves a branch to one side."""
    side = way.cross(Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 1)))).normalized()
    return (way + side * spread).normalized()


def bush(group, pick, x, y, high):
    """A dry bush: stems from one root that fork into fine twigs, with a few small leaves left at their ends. The ground shows
    through it."""
    root = Vector((x, y, -0.6 * STUD))
    stems, sprigs = 22, 0
    for k in range(stems):
        way = k * 2.4 + pick.uniform(-0.3, 0.3)
        flat = 0.15 + 1.05 * math.sqrt((k + 0.5) / stems)
        out = Vector((math.cos(way) * flat, math.sin(way) * flat, 1.05 - 0.5 * flat)).normalized()
        stem = bent(pick, root, out, high * pick.uniform(0.72, 0.95), 2, 0.16, 0.06)
        thick = [high * r for r in (0.021, 0.013, 0)]
        bough(group, "root", stem, thick, 3)
        for j in range(5):
            foot, along, most = on(stem, thick, 0.22 + 0.17 * j + pick.uniform(-0.04, 0.04))
            twig = bent(pick, foot, beside(pick, along, 0.85), high * pick.uniform(0.26, 0.42), 1, 0.1, 0.1)
            bough(group, "root", twig, [min(high * 0.009, most), 0], 3)
            for i in range(9):
                spot, along_, _ = on(twig, (0, 0), 0.1 + 0.11 * i)
                tip = spot + beside(pick, along_, 0.8) * high * pick.uniform(0.08, 0.16)
                side = (tip - spot).cross(Vector((pick.gauss(0, 1), pick.gauss(0, 1), 1))).normalized() * high
                lit = (UP * 0.7 + (spot - root).normalized() * 0.7).normalized()
                paint, wide = SPRIGS[sprigs % len(SPRIGS)]
                sprigs += 1
                group.strip(paint, [(spot - side * wide, spot + side * wide), (tip, tip)], lit)


def wide_tuft(group, pick, x, y, high):
    """Dry grass for far away: 14 wide blades that taper and hang over, dark at the root and straw above."""
    blades = 14
    for k in range(blades):
        way, outer = k * 2.4 + pick.uniform(-0.4, 0.4), math.sqrt((k + 0.5) / blades)
        out = Vector((math.cos(way), math.sin(way), 0))
        side = (out.cross(UP) + out * pick.uniform(-0.6, 0.6)).normalized()
        long, lean = high * pick.uniform(0.75, 1.1) * (1.1 - 0.4 * outer), 0.12 + outer * pick.uniform(0.45, 0.95)
        foot = Vector((x, y, -0.5 * STUD)) + out * high * 0.3 * outer
        low, bend = (foot + out * long * lean * t**1.7 + UP * long * (t - 0.3 * lean * t * t) for t in (pick.uniform(0.2, 0.38), 0.68))
        tip = foot + out * long * lean * 1.05 + UP * long * (1 - 0.42 * lean)
        half, slant = side * high * pick.uniform(0.032, 0.052), UP * high * pick.uniform(-0.05, 0.05)
        lit = (UP * 0.8 + out * 0.6 * outer).normalized()
        cut = (low - half - slant, low + half + slant)
        group.strip("root", [(foot - half * 0.7, foot + half * 0.7), cut], lit)
        # Every third one is still a little green, if the group has that color.
        above = "olive" if k % 3 == 0 and "olive" in group.balls else "tip"
        group.strip(above, [cut, (bend - half * 0.75, bend + half * 0.75), (tip, tip)], lit)


def round_bush(group, pick, x, y, high):
    """A low bush for far away: a small dark heart that nobody sees through, and wide leaves that stand out of it on all sides, so its
    outline is torn."""
    heart, count = [], 6
    for up, far in ((-0.12, 0.5), (0.28, 0.6), (0.56, 0.36)):
        ring = [(k * 2 * math.pi / count + up, far * high * pick.uniform(0.8, 1.15)) for k in range(count)]
        heart.append([Vector((x + math.cos(a) * r, y + math.sin(a) * r, up * high)) for a, r in ring])
    heart.append([Vector((x, y, high * 0.68))] * count)
    for low, top in itertools.pairwise(heart):
        for k in range(count):
            m = (k + 1) % count
            group.face("root", [low[k], low[m], top[k]] if top[k] == top[m] else [low[k], low[m], top[m], top[k]])
    leaves = 66
    for k in range(leaves):
        # From the ground up to the top, as many everywhere.
        rise, way = math.asin((k + 0.5) / leaves), k * 2.4 + pick.uniform(-0.3, 0.3)
        out = Vector((math.cos(way) * math.cos(rise), math.sin(way) * math.cos(rise), math.sin(rise)))
        spot = Vector((x, y, high * 0.02)) + out * high * 0.5
        ahead = (out + UP * 0.35 + Vector((pick.gauss(0, 0.45), pick.gauss(0, 0.45), pick.gauss(0, 0.25)))).normalized()
        side = ahead.cross(out * 0.4 + Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 1)))).normalized()
        side *= high * pick.uniform(0.045, 0.085)
        end = spot + ahead * high * pick.uniform(0.3, 0.5)
        middle = spot.lerp(end, 0.4)
        lit = (out + UP * 0.6).normalized()
        group.strip(("olive", "root", "olive", "tip", "olive")[k % 5], [(spot, spot), (middle - side, middle + side), (end, end)], lit)


def agave(group, pick, x, y, high):
    """An agave: a rosette of thick leaves that are folded along their middle, with dark edges and a thorn at the tip."""
    leaves = 21
    for k in range(leaves):
        way, outer = k * 2.4 + pick.uniform(-0.12, 0.12), ((k + 0.5) / leaves) ** 0.8
        out = Vector((math.cos(way), math.sin(way), 0))
        side = out.cross(UP)
        long, rise = high * pick.uniform(0.92, 1.08) * (1.0 + 0.12 * outer), 1.35 - 1.05 * outer
        rows = []
        for t, wide, deep in ((0.0, 0.07, 0.05), (0.3, 0.105, 0.05), (0.62, 0.085, 0.035), (0.9, 0.03, 0.014)):
            # It rises, and its end curls up a little.
            p = Vector((x, y, -0.4 * STUD)) + out * high * 0.05
            p += (out * math.cos(rise) + UP * math.sin(rise)) * long * t + UP * long * 0.16 * t**3 - UP * long * 0.1 * outer * t
            up = (UP * math.cos(rise) - out * math.sin(rise)).normalized()
            rows.append(
                (p - side * wide * high + up * deep * high * 1.1, p, p + side * wide * high + up * deep * high * 1.1, p - up * deep * high)
            )
        for a, b in itertools.pairwise(rows):
            rim = [[q.lerp(row[1], 0.2) for q in (row[0], row[2])] for row in (a, b)]
            group.face("olive", [a[1], b[1], rim[1][0], rim[0][0]])
            group.face("olive", [rim[0][1], rim[1][1], b[1], a[1]])
            group.face("root", [rim[0][0], rim[1][0], b[0], a[0]])
            group.face("root", [a[2], b[2], rim[1][1], rim[0][1]])
            group.face("olive", [a[0], b[0], b[3], a[3]])
            group.face("olive", [a[3], b[3], b[2], a[2]])
        last = rows[-1]
        thorn = last[1] + (last[1] - rows[-2][1]).normalized() * long * 0.13
        for a, b in ((1, 0), (2, 1), (0, 3), (3, 2)):
            group.face("root", [last[a], last[b], thorn][::-1])


def tree(group, pick, x, y, high, lean):
    """A dead tree: roots that hold on to the ground, a bent trunk, and branches that fork until they are thin twigs. Each one
    starts inside the one before."""
    foot = Vector((x, y, -2.5 * STUD))
    trunk = bent(pick, foot, UP + lean, high * 0.62, 5, 0.13, 0.05)
    thick = [high * r for r in (0.062, 0.046, 0.04, 0.035, 0.029, 0.018)]
    bough(group, "wood", trunk, thick, 7)
    for k in range(5):  # roots over the ground
        a = k * 1.26 + pick.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        spread = high * pick.uniform(0.1, 0.17)
        start = trunk[0].lerp(trunk[1], 0.5)
        ways = [start, start + out * spread * 0.45 - UP * high * 0.028, Vector((x, y, -1.2 * STUD)) + out * spread]
        bough(group, "wood", ways, [high * 0.026, high * 0.018, 0], 4)
    for k in range(7):
        spot, along, most = on(trunk, thick, 0.42 + 0.075 * k)
        a = k * 2.4 + pick.uniform(-0.4, 0.4)
        out = Vector((math.cos(a), math.sin(a), pick.uniform(0.35, 0.8)))
        size = min(thick[2] * (1 - 0.07 * k), most / 0.72)
        if k in (1, 4):  # broken off long ago
            stub = bent(pick, spot, out, high * pick.uniform(0.07, 0.11), 1, 0.05)
            bough(group, "wood", stub, [size * 0.55, size * 0.4], 5, end=False)
            continue
        limb = bent(pick, spot, along * 0.5 + out, high * pick.uniform(0.36, 0.52), 4, 0.2, 0.07)
        round_ = [size * r for r in (0.72, 0.55, 0.42, 0.28, 0)]
        bough(group, "wood", limb, round_, 5)
        for j in range(5):
            spot_, along_, most = on(limb, round_, 0.32 + 0.15 * j)
            twig = bent(pick, spot_, beside(pick, along_, 0.75), high * pick.uniform(0.15, 0.25), 2, 0.2, 0.08)
            thin = [min(size * 0.27, most) * r for r in (1, 0.6, 0)]
            bough(group, "wood", twig, thin, 3)
            for i in range(4):
                end, on_, most = on(twig, thin, 0.35 + 0.2 * i)
                fine = bent(pick, end, beside(pick, on_, 0.7), high * pick.uniform(0.06, 0.12), 1, 0.1, 0.05)
                bough(group, "wood", fine, [min(size * 0.085, most), 0], 3)


def plants():
    """Each is a group of plants, as a list of its meshes and their colors. The first mesh of a group of grass is its straw,
    which also makes the carpet of a meadow."""
    made = []
    for index, (name, (tufts, bushes, agaves, trees)) in enumerate(PLANTS.items()):
        pick, spots = random.Random(300 + index), []
        group = Group(("wood", "tip") if trees else ("tip", "root") if name == "Grass1" else ("tip", "olive", "root"))
        kinds = ["tree"] * trees + ["bush"] * bushes + ["agave"] * agaves + ["tuft"] * tufts
        # How far apart they stand, in studs of the game. Two of three tufts stand right next to another plant, so the group has
        # dense and bare places like real ones.
        room = {"tree": 16, "bush": 9, "agave": 8, "tuft": 3.6}
        while len(spots) < len(kinds):
            kind = kinds[len(spots)]
            p = Vector((pick.gauss(0, 10), pick.gauss(0, 7))) if spots else Vector((0, 0))
            if kind == "tuft" and spots and pick.random() < 0.66:
                by = pick.randrange(len(spots))
                way, far = pick.uniform(0, 6.28), (room["tuft"] + room[kinds[by]]) / 2 + pick.uniform(0, 1.2)
                p = spots[by] + Vector((math.cos(way), math.sin(way))) * far
            if all((p - q).length >= (room[kind] + room[other]) / 2 for q, other in zip(spots, kinds)):
                spots.append(p)
        for k, (p, kind) in enumerate(zip(spots, kinds)):
            x, y = p * STUD
            if kind == "tree":
                high = (pick.uniform(33, 37) if k == 0 else pick.uniform(17, 20)) * STUD
                tree(group, pick, x, y, high, Vector((pick.uniform(-0.25, 0.25), pick.uniform(-0.25, 0.25), 0)))
            elif kind == "bush":
                bush(group, pick, x, y, (pick.uniform(8.5, 10) if k == 0 else 6) * STUD)
            elif kind == "agave":
                agave(group, pick, x, y, pick.uniform(5.0, 6.5) * STUD)
            else:
                paints = ("wood" if trees else "root", "olive" if "olive" in group.balls else None)
                tuft(group, pick, x, y, pick.uniform(4.2, 6.8) * STUD, paints)
        made.append((name, group.meshes(name)))
    for index, (name, (tufts, bushes)) in enumerate(SCRUB.items()):
        pick, group = random.Random(320 + index), Group(("tip", "olive", "root") if bushes else ("tip", "root"))
        for k in range(tufts + bushes):
            # A long strip, because it stands along the feet of rocks and the edges of roads.
            at = ((k + 0.5) / (tufts + bushes) - 0.5) * 38 + pick.uniform(-2, 2)
            x, y = at * STUD, pick.gauss(0, 5) * STUD
            if k % 7 in (1, 3, 5) and k // 2 < bushes:
                round_bush(group, pick, x, y, pick.uniform(6, 9) * STUD)
            else:
                wide_tuft(group, pick, x, y, pick.uniform(6.5, 9) * STUD)
        made.append((name, group.meshes(name)))
    return made


def scrap(kind):
    """A few pieces that fell off a mech or a truck, 5 to 15 studs long in the game."""
    w = Wreck(f"RoadScrap{kind}", 70 + kind, METER)
    pick = w.random
    lies = lambda x, y, z, tip=18: (
        move(x, y, z) @ turn(pick.uniform(0, 360)) @ turn(pick.uniform(-tip, tip), "X") @ turn(pick.uniform(-tip, tip), "Y")
    )
    paint = ("sage", "ochre", "red")[kind - 1]
    if kind == 1:  # armor plates
        w.box(paint, "patched", (4.6, 2.6, 0.35), lies(0, 0, 0.5), (0.9, 0.8), cut=0.12)
        w.box(paint, "split", (2.8, 2.2, 0.3), lies(3.4, 2.2, 0.25, 9), (0.8, 0.9), cut=0.1)
        w.box("slate", "machine", (1.9, 1.2, 1.0), lies(-2.6, 1.8, 0.3), (0.8, 0.8), cut=0.1)
    elif kind == 2:  # a girder, a drum and a tire
        frame = lies(0, 0, 0.55, 8)
        for z, high, thick in ((-0.4, 0.12, 0.9), (0.4, 0.12, 0.9), (0, 0.8, 0.14)):
            w.box("slate", "steel", (5.2, thick, high), frame @ move(0, 0, z))
        w.tube(paint, "calm", [(0.62, -0.95), (0.62, 0.95)], lies(3, 1.6, 0.5, 5) @ turn(90, "X"), 2, 6, caps="steel")
        w.tube("slate", "machine", [(0.55, 0), (0.95, 0.1), (0.95, 0.55), (0.55, 0.65)], lies(-2.4, -1.7, 0, 6), 3, 5)
        w.tube("slate", "machine", [(0.55, 0), (0.55, 0.65)], move(-2.4, -1.7, 0), 3, 5, inside=True)
    else:  # a piece of a leg, and what it was full of
        frame = lies(0, 0, 0.8, 12)
        w.box(paint, "armor", (3.6, 1.9, 1.7), frame, (0.84, 0.8), cut=0.16)
        w.tube("slate", "machine", [(0.75, -1.05), (0.75, 1.05)], frame @ move(2, 0, 0) @ turn(90, "X"), 3, 4, caps="steel")
        for k in range(4):
            p = frame @ Vector((-1.7, -0.6 + k * 0.4, 0))
            w.pipe("slate", "calm", p, p + Vector((pick.uniform(-1.9, -1), pick.uniform(-0.8, 0.8), -0.7)), 0.13, 1, 4)
        w.box(paint, "calm", (1.7, 1.3, 0.25), lies(-2.6, 2.1, 0.2, 9), (0.9, 0.7), cut=0.08)
    for _ in range(6):
        size = pick.uniform(0.25, 0.7)
        w.box("slate", "steel", (size * 1.6, size, size * 0.4), lies(pick.gauss(0, 3), pick.gauss(0, 2.4), 0.1), (0.8, 0.9))
    return w
