"""GodFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit import remake
from kit.fine import between, grain
from kit.kit import inset
from kit.remake import *  # noqa: F403
from mathutils import Euler
from mathutils.bvhtree import BVHTree

GRADE = "God"
PAINTS = {
    "Primary": "#d5cfc0",
    "Secondary": "#c9b994",
    "Accent": "#e3a51f",
    "Hardware": "#15141b",
    "Detail": "#a9b0bd",
    "Copper": "#cf7f35",
    "Gold": "#f7c64a",
    "Ivory": "#e2dac4",
    "Red": "#b9341c",
    "Foam": "#f29a00",
}
MESHES = {
    "Accent.HaloA": [("ring0", ("Accent", "Foam", "Gold", "Hardware", "Primary")), ("ring0g", ("Accent", "Foam", "Gold", "Hardware", "Primary"))],
    "Accent.LawA": [("ring1", ("Accent", "Foam", "Gold", "Hardware", "Primary")), ("ring1g", ("Accent", "Foam", "Gold", "Hardware", "Primary"))],
    "Primary.Upper": [
        ("eye", ("Accent", "Hardware", "Primary")),
        ("ring2", ("Accent", "Hardware", "Primary")),
        ("ring2g", ("Accent", "Hardware", "Primary")),
        ("upper", ("Accent", "Hardware", "Primary")),
        ("wing0", ("Accent", "Hardware", "Primary")),
        ("wing0g", ("Accent", "Hardware", "Primary")),
        ("wing1", ("Accent", "Hardware", "Primary")),
        ("wing1g", ("Accent", "Hardware", "Primary")),
        ("wing2", ("Accent", "Hardware", "Primary")),
        ("wing2g", ("Accent", "Hardware", "Primary")),
    ],
    "Hardware.Upper": [
        ("eye", ("Gold", "Ivory", "Foam")),
        ("ring2", ("Gold", "Ivory", "Foam")),
        ("ring2g", ("Gold", "Ivory", "Foam")),
        ("upper", ("Gold", "Ivory", "Foam")),
        ("wing0", ("Gold", "Ivory", "Foam")),
        ("wing0g", ("Gold", "Ivory", "Foam")),
        ("wing1", ("Gold", "Ivory", "Foam")),
        ("wing1g", ("Gold", "Ivory", "Foam")),
        ("wing2", ("Gold", "Ivory", "Foam")),
        ("wing2g", ("Gold", "Ivory", "Foam")),
    ],
    "Glow.Fore": [("core", ("Glow",))],
    "Primary.Fore": [
        ("core", ("Accent", "Primary", "Copper")),
        ("float0", ("Accent", "Primary", "Copper")),
        ("float1", ("Accent", "Primary", "Copper")),
        ("fore", ("Accent", "Primary", "Copper")),
        ("ring0", ("Accent", "Primary", "Copper")),
        ("ring0g", ("Accent", "Primary", "Copper")),
        ("ring1", ("Accent", "Primary", "Copper")),
        ("ring1g", ("Accent", "Primary", "Copper")),
    ],
    "Accent.Fore": [
        ("core", ("Hardware", "Detail", "Ivory")),
        ("float0", ("Hardware", "Detail", "Ivory")),
        ("float1", ("Hardware", "Detail", "Ivory")),
        ("fore", ("Hardware", "Detail", "Ivory")),
        ("ring0", ("Hardware", "Detail", "Ivory")),
        ("ring0g", ("Hardware", "Detail", "Ivory")),
        ("ring1", ("Hardware", "Detail", "Ivory")),
        ("ring1g", ("Hardware", "Detail", "Ivory")),
    ],
    "Hardware.Fore": [
        ("core", ("Gold",)),
        ("float0", ("Gold",)),
        ("float1", ("Gold",)),
        ("fore", ("Gold",)),
        ("ring0", ("Gold",)),
        ("ring0g", ("Gold",)),
        ("ring1", ("Gold",)),
        ("ring1g", ("Gold",)),
    ],
    "Glow.Hand": [("bolt", ("Glow",)), ("edge", ("Glow",))],
    "Primary.Hand": [
        ("bolt", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("edge", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("hand", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("bits", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("keephand", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
    ],
    "Hardware.Hand": [("bolt", ("Gold",)), ("edge", ("Gold",)), ("hand", ("Gold",)), ("bits", ("Gold",)), ("keephand", ("Gold",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close. `simple` builds it piece by piece from few
# points, because a machine that takes points out of the whole one tears its small round pieces.
PLAIN = 10300
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "wing1": ((7.6, -10.2, 30.15), (0.0337, -0.0363, -0.0012)),
    "wing1g": ((6.812, -9.197, 29.361), (0.0, -0.0, 0.0)),
    "wing2": ((6.8, -9.8, 24.768), (0.0364, 0.0302, 0.0011)),
    "wing2g": ((5.995, -8.995, 25.745), (0.0, -0.0, 0.0)),
    "float1": ((-11.0, 4.0, -0.901), (0.0, -0.0, 0.0)),
    "ring1": ((0.0, -1.78, -8.981), (-0.1047, 0.2094, 0.0)),
    "ring1g": ((0.0, -1.78, -8.981), (-0.1047, 0.2094, 0.0)),
    "ring2": ((0.0, -5.073, 15.161), (0.2793, 0.2792, 0.0)),
    "ring2g": ((0.0, -5.073, 15.161), (0.2793, 0.2792, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (12.687, 15.403, 38.748)


def embers(points, facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))

    # The bolt: a deep amber edge round a white-hot middle, with dark seams. The heart of the coil is orange with yellow veins.
    def shown(*c):
        s = np.array(c) / 255 / 2.6 + 55 / 255
        return ((s + 0.055) / 1.055) ** 2.4 / 0.4165

    axis = np.array((-0.53, 0.70, -0.48)) / np.linalg.norm((-0.53, 0.70, -0.48))
    up_ = np.array((0, 0, 1)) - axis * axis[2]
    across_ = np.cross(axis, up_ / np.linalg.norm(up_))
    out = points - (0, 0.2, -27.0)
    bolt = points[:, 2] < -16
    rise = np.abs(out @ across_)
    middle = rise > 1.02
    hot = between(0.3, 0.52, grain(points, 0.55))[:, None]
    # Neon has no shadows. So the sides of the bolt that look down are a deeper gold, which shows the ridge between them.
    down = between(0.1, 0.35, -(facing @ up_))[:, None] * bolt[:, None]
    seam = (1 - between(0.015, 0.06, np.abs(grain(points, 0.7) * 0.65 + grain(points, 1.8) * 0.35 - 0.5)))[:, None]
    white = np.where(bolt, between(0.12, 0.36, grain(points, 0.55)), hot[:, 0])
    white = np.maximum(white, between(2.0, 2.3, rise))[:, None]
    core = shown(255, 236, 140) * (1 - white) + shown(255, 255, 250) * white
    core = core * (1 - 0.7 * seam) + shown(232, 128, 8) * 0.7 * seam
    core = core * (1 - 0.5 * down) + shown(255, 164, 10) * 0.5 * down
    edge = shown(238, 130, 4) * (1 - hot) + shown(255, 164, 10) * hot
    edge = edge * (1 - down) + shown(214, 96, 6) * down
    heart = shown(214, 96, 6) * (1 - hot) + shown(255, 176, 34) * hot
    heart = heart * (1 - seam) + shown(255, 244, 190) * seam
    return np.where(bolt[:, None], np.where(middle[:, None], core, edge), heart)
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), np.array([facing]), None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(min(half, start + (abs(p[i]) - start) * (half - start) / (over[i] - start)), p[i])
                v.co = back @ p


# The model that every mech carries. `arm(True)` draws the same arm with the tools below: the same shapes in the same places, from few points.


def fewer(rings, slack):
    """Leaves out the rings of a loft that lie on the way between two others, give or take `slack` studs."""
    rings = [[Vector(p) for p in ring] for ring in rings]
    way = [0]
    for a, b in zip(rings, rings[1:]):
        way.append(way[-1] + max(0.001, (sum(b, Vector()) - sum(a, Vector())).length / len(a)))

    def split(i, j):
        worst, at = slack, None
        for k in range(i + 1, j):
            t = (way[k] - way[i]) / (way[j] - way[i])
            off = max((p - a.lerp(b, t)).length for p, a, b in zip(rings[k], rings[i], rings[j]))
            if off > worst:
                worst, at = off, k
        return [] if at is None else [*split(i, at), at, *split(at, j)]

    return [rings[i] for i in (0, *split(0, len(rings) - 1), len(rings) - 1)]


def corners(r):
    """How many sides a round piece needs to look round from far away."""
    return next(n for size, n in ((3.6, 16), (2.3, 14), (1.3, 10), (0.8, 7), (0, 5)) if r >= size)


def coarse(q):
    """Makes a node draw everything that follows from few points."""
    loft, turned, horn = q.loft, q.turned, q.horn

    def low_loft(ch, place, rings, caps=True):
        loft(ch, place, fewer(rings, 0.25) if caps else rings, caps)

    def low_turned(ch, a, b, profile, sides=24):
        turned(ch, a, b, profile, min(sides, corners(max(r for _, r in profile))))

    def low_slab(ch, place, outline, depth, chamfer=0.22, both=False):
        steps = [(0, 0), (0, depth - chamfer), (chamfer, depth)] if chamfer > 0.25 else [(0, 0), (chamfer * 0.7, depth)]
        loft(ch, place, [[(p.x, p.y, z) for p in inset(outline, d)] for d, z in steps])

    def low_band(ch, place, outline, outer, inner, z, height):
        steps = [(outer, z - 0.05), ((outer + inner) / 2, z + height + 0.04), (inner, z - 0.05)]
        loft(ch, place, [[(p.x, p.y, h) for p in inset(outline, d)] for d, h in steps], False)

    def low_bolt(place, x, y, z, r=0.34, channel="Detail"):
        steps, sides = ((-0.5, 1.5), (1.1, 0.8)), 4 if r < 0.22 else 5
        loft(channel, place, [[(x + math.cos(TAU * k / 5) * r * w, y + math.sin(TAU * k / 5) * r * w, z + r * h) for k in range(sides)] for h, w in steps])

    def low_ball(ch, center, r, sides=20):
        c, up = Vector(center), Vector((0, 0, r))
        turned(ch, c - up, c + up, [(0, r * 0.4), (0.28, r * 1.02), (0.72, r * 1.02), (1, r * 0.4)], 8 if r > 0.6 else 5)

    q.loft, q.turned, q.slab, q.band, q.bolt, q.ball = low_loft, low_turned, low_slab, low_band, low_bolt, low_ball
    q.horn = lambda ch, points, radii, sides=12: horn(ch, points, radii, min(sides, corners(max(radii))))
    return q


BOXY = [(-1, -0.45), (-1, 0.6), (-0.8, 0.86), (0.8, 0.86), (1, 0.6), (1, -0.45)]


def low_pipe(q, ch, pts, r, sides=8, smooth=3):
    remake.pipe(q, ch, pts, r * 1.12, 4 if r > 0.45 else 3, smooth)


def low_shell(q, ch, points, sizes, out, start, end, side, _section):
    remake.shell(q, ch, points, sizes, out, start, end, side, BOXY)


def low_coil(q, ch, a, b, R, turns, r, _sides, _per):
    """The wire only shows in the four gaps between the shells. There it is a straight bar with a ridge, and the shells hide its ends."""
    f, long = along(a, b), (Vector(b) - Vector(a)).length
    for i in range(turns * 4):
        ends = []
        for turn in (0.05, 0.2):
            x, z = TAU * (i / 4 + turn), long * (i / 4 + turn) / turns
            ring = ((-r * 1.25, R - r), (0, R + r * 1.6), (r * 1.25, R - r))
            ends.append([q.mesh[ch].verts.new(f @ Vector((math.cos(x) * out, math.sin(x) * out, z + w))) for w, out in ring])
        for k in (0, 1):
            q.mesh[ch].faces.new((ends[0][k], ends[0][k + 1], ends[1][k + 1], ends[1][k]))


def simple_ring(q, R, w):
    """A ring of law from afar: a black band between two gold rims, four white plates, and eight larger marks."""
    count = 22 if R > 10 else 20
    R += 0.07  # its straight sides lie deeper than a round ring, and a shell would come through
    around = lambda r, z: [(math.cos(TAU * k / count) * r, math.sin(TAU * k / count) * r, z) for k in range(count)]
    high = w / 2 - 0.27
    q.loft("Hardware", FLAT, [around(R + r, z) for r, z in ((-0.29, -high), (0.09, -high), (0.09, high), (-0.29, high))], False)
    for s in (-1, 1):
        q.loft("Accent", FLAT, [around(R + r, s * z) for r, z in ((-0.29, high), (0.09, high), (0.06, w / 2))], False)
    for i in range(12):
        a = TAU * i / 12
        out, on = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        # The band runs straight between its corners, so what sits on it has to stand on that line.
        f = face(out * (R + 0.02), on, Z, out)
        if i % 3 == 0:
            q.slab("Gold", f, box(-0.9, -w * 0.84, 0.9, w * 0.84), 0.42, 0.1)
            q.slab("Primary", f @ Matrix.Translation((0, 0, 0.2)), box(-0.66, -w * 0.84 + 0.24, 0.66, w * 0.84 - 0.24), 0.42, 0.14)
            q.slab("Foam", f @ Matrix.Translation((0, 0, 0.5)), [(0, -0.6), (0.4, 0), (0, 0.6), (-0.4, 0)], 0.24, 0.1)
        elif i % 3 == 1:
            q.slab("Gold", f, box(-0.62, -0.17, 0.62, 0.17), 0.3, 0.06)
        else:
            q.slab("Gold", f, box(-0.2, -high * 0.72, 0.2, high * 0.72), 0.3, 0.06)


def low_braid(q, pts, r, _nut, ch):
    remake.pipe(q, ch, pts, r * 1.1, 5, 5)


def unseen(objects, least=0.06):
    """Takes the faces off that are seen from less than this share of all sides. Each piece only counts itself as cover, because the
    others move."""
    rays = []
    for i in range(160):
        z = 1 - (2 * i + 1) / 160
        rays.append(Vector((math.cos(i * 2.39996) * math.sqrt(1 - z * z), math.sin(i * 2.39996) * math.sqrt(1 - z * z), z)))
    for piece in {o.name.split(".")[1] for o in objects}:
        own = [o for o in objects if o.name.split(".")[1] == piece]
        for o in own:  # a bent face with four corners would hide itself
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()
        points, faces = [], []
        for o in own:
            faces += [[len(points) + i for i in p.vertices] for p in o.data.polygons]
            points += [v.co.copy() for v in o.data.vertices]
        tree = BVHTree.FromPolygons(points, faces)

        def seen(f):
            middle, n = f.calc_center_median(), f.normal
            spots = [middle, *(v.co.lerp(middle, w) for v in f.verts for w in (0.12, 0.5))]
            ways = [ray for ray in rays if ray.dot(n) > 0.03]
            free = sum(tree.ray_cast(at + n * 0.004, ray)[0] is None for at in spots for ray in ways)
            share = free / len(spots) / max(1, len(ways))
            # Of a big face even a small share is a hole that shows.
            return share > least or share * f.calc_area() > 0.07

        for o in own:
            if o.name.startswith("Glow.Hand"):  # the bolt grows out of the fist, so its few long faces all show a little
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen(f)], context="FACES")
            bm.to_mesh(o.data)
            bm.free()


def simple(paints):
    """The model that every mech carries, as {mesh: (its data, where)}, which is how the kit takes a plain model from a script."""
    b = arm(True)
    b.look = lambda: paints
    made = {}
    objects = b.finish()[0]
    unseen(objects)
    for o in objects:
        if o.name.startswith("Glow"):
            layer = o.data.color_attributes["Color"]
            for corner in o.data.loops:
                v = o.data.vertices[corner.vertex_index]
                layer.data[corner.index].color = (*glimmer(v.co, v.normal), 1)
        # A drum with ten sides still looks round, and the edge of a plate stays hard.
        o.data.set_sharp_from_angle(angle=math.radians(41))
        made[re.sub(r"\.\d+$", "", o.name)] = (o.data, [FLAT])
        bpy.data.objects.remove(o)
    return made


def build():
    b = arm()
    whole = b.finish

    def finish():
        made = whole()
        b.rows = simple(b.look())
        return made

    b.finish = finish
    return b


def arm(far=False):
    F = FLAT
    X_ = lambda v: Vector((v, 0, 0))
    import mathutils.geometry

    # Smite: a white and gold arm that holds a bolt of lightning. The forearm is a great coil (a Tesla transformer), the wrist its toroid, and rings of law turn around it.
    b = Remake("GodFist", (24, 30, 76), PAINTS, MESHES)
    pipe, shell, coil, braid = (low_pipe, low_shell, low_coil, low_braid) if far else (remake.pipe, remake.shell, remake.coil, remake.braid)

    def node(*all_, **own):
        return coarse(b.node(*all_, **own)) if far else b.node(*all_, **own)

    S, E, T = Vector((0, -3, 28)), Vector((0, -8.44, 7.72)), Vector((0, 0.35, -17.81))
    up, fo, ha = node("upper"), node("fore"), node("hand")

    def torus(q, ch, c, n, R, r, sides=56, tube_=14, squash=1.0, low=4):
        sides, tube_ = (18 if R > 6 else 16 if R > 2.9 else 12, low) if far else (int(sides * 0.7), max(6, int(tube_ * 0.6)))
        c, n = Vector(c), Vector(n).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        rings = []
        for i in range(tube_ + 1):
            a = TAU * (i % tube_) / tube_
            rings.append(
                [
                    tuple(c + (u * math.cos(t) + v * math.sin(t)) * (R + r * math.cos(a)) + n * r * squash * math.sin(a))
                    for t in (TAU * k / sides for k in range(sides))
                ]
            )
        q.loft(ch, F, rings, False)

    def trimmed(q, f, outline, depth, ch="Primary", inner=True, bolts=()):
        q.slab(ch, f, outline, depth, min(0.3, depth * 0.3))
        q.band("Accent", f, outline, 0.1, 0.42, depth, 0.16)
        if inner and not far:
            q.band("Gold", f, outline, 0.85, 1.02, depth, 0.09)
        for x, y in bolts:
            q.bolt(f, x, y, depth, 0.24, "Gold")

    def prism(q, ch, pts, widths, sides=4, flat=1.0, wide=(1, 0, 0)):
        """A faceted chain: sharp corners, unlike a horn."""
        P = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = Vector(wide)
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            rings.append([tuple(p + u * math.cos(TAU * k / sides) * widths[i] * flat + v * math.sin(TAU * k / sides) * widths[i]) for k in range(sides)])
        q.loft(ch, F, rings)

    # ================= forearm: a glowing heart wound with a gold coil, between four white shells
    d = (T - E).normalized()
    fw = Vector((0, -d.z, d.y))
    L = (T - E).length
    at = lambda t, x=0, y=0: E + d * t + Vector((x, 0, 0)) + fw * y
    core = node("core", (0, 0, 0), None, 0)
    spun(core, "Glow", at(4.2), at(23.0), [(0, 1.6), (0.06, 2.9), (0.3, 3.3), (0.7, 4.4), (0.94, 4.6), (1, 2.4)], 36)
    # the coil around it: the light shows between the turns
    coil(fo, "Copper", at(5.2), at(22.0), 4.9, 12, 0.32, 4, 16)
    for a in range(4):
        a = TAU * a / 4 + math.pi / 4
        o = Vector((math.cos(a), 0, 0)) + fw * math.sin(a)
        pipe(fo, "Ivory", [at(4.6) + o * 5.25, at(22.6) + o * 5.25], 0.42, 10, 1)
        for t_ in (8.0, 14.0, 20.0) if far else (6.5, 9.5, 12.5, 15.5, 18.5, 21.0):
            c = at(t_) + o * 5.25
            spun(fo, "Hardware", c - d * 0.28, c + d * 0.28, [(0, 0.58), (0.3, 0.68), (0.7, 0.68), (1, 0.58)], 10)
    for t_, r_ in ((3.6, 5.0), (23.0, 6.2))[: 1 if far else 2]:
        spun(fo, "Hardware", at(t_ - 0.7), at(t_ + 0.7), [(0, r_), (1, r_)] if far else [(0, r_ - 1), (0.2, r_), (0.8, r_), (1, r_ - 1)], 14 if far else 36)
        torus(fo, "Gold", at(t_), d, r_, 0.42, 40, 10, low=3)
    # four white armor shells, wider toward the wrist, with a gold keel and edges
    for out, side, x, y, w_ in (
        (Vector((1, 0, 0)), fw, 1, 0, 1.0),
        (Vector((-1, 0, 0)), fw, -1, 0, 0.9),
        (fw, Vector((1, 0, 0)), 0, 1, 0.95),
        (-fw, Vector((1, 0, 0)), 0, -1, 0.95),
    ):
        P = [at(2.6, x * 4.4, y * 4.4), at(10, x * 6.5, y * 6.4), at(17, x * 8.6, y * 8.2), at(22.4, x * 8.4, y * 8.0)]
        sizes = [(1.6 * w_, 0.8), (2.8 * w_, 1.4), (4.1 * w_, 1.7), (3.4 * w_, 1.2)]
        for a_, c_ in ((0, 0.46), (0.50, 1.0)):
            shell(fo, "Primary", P, sizes, out, a_, c_, side, SQUARE)
        # the gold spine of each shell, with studs
        spine = [at(2.9, x * 5.3, y * 5.3), at(10, x * 8.0, y * 7.9), at(17, x * 10.4, y * 10.0), at(22.0, x * 9.7, y * 9.3)]
        pipe(fo, "Accent", spine, 0.34, 8, 6)
        for t_, rr_ in ((7.0, 7.0), (14.0, 9.45), (20.0, 10.2)):
            c = at(t_, x * rr_ * (1 if x else 0), y * (rr_ - 0.3))
            stud = [(0, 1.05), (1, 0.4)] if far else [(0, 0.9), (0.45, 0.95), (0.75, 0.6), (1, 0.25)]
            spun(fo, "Gold", c - out * (0.5 if far else 0.2), c + out * 0.65, stud, 6 if far else 8)
        for k in (-1, 1):
            s_ = Vector(side) * k
            pipe(
                fo,
                "Gold",
                [
                    at(3.0, x * 4.6, y * 4.6) + s_ * 1.6 * w_,
                    at(10, x * 6.6, y * 6.5) + s_ * 2.85 * w_,
                    at(17, x * 8.7, y * 8.3) + s_ * 4.1 * w_,
                    at(22.2, x * 8.5, y * 8.1) + s_ * 3.4 * w_,
                ],
                0.2,
                6,
                6,
            )
            for t_, hw, rr_ in ((8.0, 2.4, 6.0), (13.0, 3.3, 7.4), (18.0, 4.0, 8.8))[3 if far else 0 :]:
                c = at(t_, x * rr_, y * rr_) + s_ * hw * w_
                for z_ in (0,):
                    spun(fo, "Detail", c, c + out * 1.55, [(0, 0.34), (0.7, 0.34), (1, 0.2)], 6)
    # the wrist toroid, the top load of the coil
    torus(fo, "Gold", at(24.6), d, 6.6, 1.9, 64, 18, 0.85, 6)
    torus(fo, "Hardware", at(24.6), d, 8.5, 0.28, 64, 8, low=3)
    torus(fo, "Accent", at(22.9), d, 7.6, 0.4, 56, 8, low=3)
    count = 14 if far else 18
    for i in range(count):
        a = TAU * i / count
        o = Vector((math.cos(a), 0, 0)) + fw * math.sin(a)
        c = at(24.6) + o * 8.45
        spun(fo, "Ivory", c - o * (0.4 if far else 0.1), c + o * 0.62, [(0, 0.45), (0.6, 0.45), (1, 0.15)], 4 if far else 8)
    spun(fo, "Hardware", at(22.5), at(27.4), [(0, 5.4), (1, 5.0)] if far else [(0, 4.4), (0.2, 5.4), (0.9, 5.0), (1, 3.8)], 36)

    # ================= elbow and upper arm: porcelain insulators on a black bone
    spun(
        fo,
        "Hardware",
        E + Vector((-5.4, 0, 0)),
        E + Vector((5.4, 0, 0)),
        [(0, 3.6), (0.2, 3.7), (0.21, 3.0), (0.79, 3.0), (0.8, 3.7), (1, 3.6)]
        if far
        else [(0, 3.0), (0.06, 3.7), (0.2, 3.7), (0.24, 3.0), (0.76, 3.0), (0.8, 3.7), (0.94, 3.7), (1, 3.0)],
        40,
    )
    for s in (1, -1):
        torus(fo, "Gold", E + X_(s * 5.5), X, 2.7, 0.55, 40, 10, low=3)
        spun(fo, "Accent", E + X_(s * 5.3), E + X_(s * 6.2), [(0, 2.2), (0.6, 2.2), (1, 1.6)], 32)
        spun(fo, "Ivory", E + X_(s * 6.1), E + X_(s * 6.8), [(0, 1.0), (0.7, 1.0), (1, 0.6)], 8)
        boltring(fo, E + X_(s * 6.22), Y if s > 0 else (0, -1, 0), Z, 1.65, 6 if far else 8, 0.2, ch="Gold")
        a_, b_ = E + Vector((s * 4.2, -2.6, -2.2)), Vector((s * 6.0, -6.8, -10.5))
        if far:
            spun(fo, "Hardware", a_, a_.lerp(b_, 0.6), [(0, 0.8), (1, 0.85)], 7)
            spun(fo, "Detail", a_.lerp(b_, 0.6), b_, [(0, 0.45), (1, 0.45)], 5)
        else:
            fo.piston(a_, b_, 0.8, 0.42)
    a_, b_ = S.lerp(E, 0.08), S.lerp(E, 0.9)
    u = (b_ - a_).normalized()
    up.horn("Hardware", [S, S.lerp(E, 0.5) + Vector((0, -0.6, 0)), E], [3.2, 2.6, 2.9], 24)
    for i in range(7):
        c = a_.lerp(b_, 0.16 + i * 0.112)
        r_ = 4.5 if i % 2 == 0 else 3.8
        disc = [(0, 3.05), (0.5, r_ * 1.02), (1, 3.05)] if far else [(0, 2.6), (0.35, r_ * 0.93), (0.55, r_), (0.72, r_ * 0.93), (1, 2.5)]
        spun(up, "Ivory", c - u * 0.7, c + u * 0.95, disc, 10 if far else 36)
        if far:
            spun(up, "Accent", c - u * 0.98, c - u * 0.7, [(0, 3.05), (1, 3.05)], 10)
        else:
            torus(up, "Accent", c - u * 0.72, u, 2.8, 0.28, 32, 8)
    # three gold tie bars and two white plates around the insulators
    for ang in (0.5, 2.65, 4.2, 5.55):
        o = Vector((math.cos(ang), math.sin(ang), 0))
        pipe(up, "Gold", [a_.lerp(b_, 0.06) + o * 4.4, a_.lerp(b_, 0.5) + o * 5.1, a_.lerp(b_, 0.96) + o * 4.2], 0.3, 8, 5)
        for t_ in (0.06, 0.96)[1 if far else 0 :]:
            spun(up, "Hardware", a_.lerp(b_, t_) + o * 4.2 - u * 0.5, a_.lerp(b_, t_) + o * 4.2 + u * 0.5, [(0, 0.5), (0.2, 0.66), (0.8, 0.66), (1, 0.5)], 12)
    for y_, side_ in ((1, Vector((1, 0, 0))), (1.0, None)):
        pass
    for ang, t0, t1 in ((0.0, 0.08, 0.78), (-math.pi / 2, 0.0, 0.68), (math.pi / 2, 0.22, 0.72)):
        o = Vector((math.cos(ang), math.sin(ang), 0))
        tg = Vector((-math.sin(ang), math.cos(ang), 0))
        shell(
            up,
            "Primary",
            [a_.lerp(b_, t0) + o * 4.6, a_.lerp(b_, (t0 + t1) / 2) + o * 5.3, a_.lerp(b_, t1) + o * 4.5],
            [(1.7, 0.8), (2.7, 1.2), (1.3, 0.7)],
            o,
            0,
            1,
            tg,
            SQUARE,
        )
        pipe(up, "Accent", [a_.lerp(b_, t0) + o * 5.5, a_.lerp(b_, (t0 + t1) / 2) + o * 6.55, a_.lerp(b_, t1) + o * 5.3], 0.25, 8, 6)
        for t_ in (t0 + 0.1, (t0 + t1) / 2, t1 - 0.1):
            c = a_.lerp(b_, t_) + o * (5.85 + (0.45 if abs(t_ - (t0 + t1) / 2) < 0.01 else 0))
            if far:
                spun(up, "Gold", c - o * 0.4, c + o * 0.75, [(0, 0.65), (1, 0.3)], 5)
            else:
                spun(up, "Gold", c, c + o * 0.8, [(0, 0.55), (0.6, 0.55), (1, 0.2)], 8)
    for s in (1, -1):
        braid(
            up,
            [S + Vector((s * 3.0, 3.0, -2.0)), Vector((s * 5.6, -1.6, 19.0)), Vector((s * 5.2, -5.0, 13.0)), E + Vector((s * 4.0, 1.4, 2.6))],
            0.42,
            "Gold",
            "Hardware",
        )

    # ================= shoulder: black bearing, gold sun gear, three tiers of white plate
    spun(
        up,
        "Hardware",
        (-10.8, S.y, S.z),
        (4.6, S.y, S.z),
        [(0, 4.2), (0.07, 4.7), (0.21, 4.7), (0.22, 3.8), (0.76, 4.2), (0.77, 5.2), (1, 5.0)]
        if far
        else [(0, 4.2), (0.07, 4.7), (0.2, 4.7), (0.24, 3.8), (0.74, 4.2), (0.78, 5.2), (0.96, 5.2), (1, 4.4)],
        40,
    )
    torus(up, "Gold", (-8.6, S.y, S.z), X, 4.7, 0.5, 48, 10, low=3)
    for i in range(12):
        a = TAU * i / 12
        c = Vector((-7.2, S.y + math.cos(a) * 4.5, S.z + math.sin(a) * 4.5))
        spun(up, "Gold", c, c - Vector((0.7, 0, 0)), [(0, 0.42), (0.7, 0.42), (1, 0.28)], 4 if far else 6)
    for z0, x_, ww, lift in ((34.0, 2.4, 7.4, 1.0), (30.6, 5.0, 8.0, 0.0), (26.6, 6.6, 6.6, -0.6)):
        P = [(x_ - 4.2, S.y, z0 + 3.0), (x_ + 1.6, S.y, z0 + 2.0 + lift * 0.3), (x_ + 4.0, S.y, z0 - 2.4)]
        shell(up, "Primary", P, [(ww * 0.78, 0.9), (ww, 1.6), (ww * 0.66, 1.0)], (0.6, 0, 1), 0, 1, (0, 1, 0), SQUARE)
        for k in (-1, 1):
            pipe(
                up,
                "Accent",
                [Vector(P[0]) + Vector((0, k * ww * 0.78, 0)), Vector(P[1]) + Vector((0, k * ww, 0)), Vector(P[2]) + Vector((0, k * ww * 0.66, 0))],
                0.36,
                8,
                6,
            )
        pipe(
            up,
            "Gold",
            [Vector(P[2]) + Vector((0.5, -ww * 0.66, -0.1)), Vector(P[2]) + Vector((0.8, 0, -0.1)), Vector(P[2]) + Vector((0.5, ww * 0.66, -0.1))],
            0.4,
            8,
            6,
        )
        for k in (-1.0, -0.34, 0.34, 1.0):
            c = Vector((x_ + 4.4, S.y + k * ww * 0.5, z0 - 2.2))
            spun(up, "Gold", c, c + Vector((0.9, 0, 0.1)), [(0, 0.5), (0.6, 0.5), (1, 0.22)], 8)
    # a disc of gold rays on the outer face of the shoulder
    c = Vector((9.6, S.y, 32.2))
    nn = Vector((0.86, 0, 0.5)).normalized()
    spun(up, "Hardware", c - nn * 1.6, c + nn * 0.7, [(0, 3.6), (0.8, 3.6), (1, 3.1)], 40)
    torus(up, "Gold", c + nn * 0.7, nn, 3.2, 0.42, 40, 10)
    node("eye", c + nn * 0.8, None, 0).turned("Foam", Vector((0, 0, 0)), nn * 0.5, [(0, 1.45), (0.6, 1.2), (1, 0.4)], 24)
    torus(up, "Accent", c + nn * 1.0, nn, 1.9, 0.28, 32, 8, low=3)
    uu = nn.orthogonal().normalized()
    vv = nn.cross(uu)
    for i in range(12):
        e = uu * math.cos(TAU * i / 12) + vv * math.sin(TAU * i / 12)
        prism(
            up,
            "Gold",
            [c + e * 2.2 + nn * 0.75, *([] if far else [c + e * 3.9 + nn * 0.9]), c + e * (6.1 if i % 3 == 0 else 5.0) + nn * (0.8 if far else 0.5)],
            [0.6, 0.02] if far else [0.38, 0.42, 0.02],
            4,
            0.5,
            tuple(nn.cross(e)),
        )
    # insulator posts with little gold balls stand on the shoulder
    for x_, y_, h in ((-2.0, -7.6, 3.4), (-2.0, 1.6, 3.4)):
        base = Vector((x_, y_, 34.6))
        for k in range(3):
            spun(up, "Ivory", base + Vector((0, 0, k * 0.8)), base + Vector((0, 0, k * 0.8 + 0.65)), [(0, 1.1), (1, 0.5)] if far else [(0, 0.5), (0.45, 1.1), (1, 0.45)], 8 if far else 20)
        spun(up, "Hardware", base + Vector((0, 0, 0.15)), base + Vector((0, 0, h - 0.6)), [(0, 0.35), (1, 0.3)], 10)
        up.ball("Gold", base + Vector((0, 0, h - 0.1)), 0.85, 20)

    # ================= floating: three long white blades behind the shoulder, and two plates off the forearm
    def blade(name, base, tip, mid, w, thick_n):
        base, tip, mid = Vector(base), Vector(tip), Vector(mid)
        q = node(name, base)
        P = [Vector(), mid - base, tip - base]
        n = Vector(thick_n).normalized()
        side = (tip - base).cross(n).normalized()
        pts = [P[0], P[0].lerp(P[1], 0.55), P[1], P[1].lerp(P[2], 0.5), P[2]]
        wd = [w * 0.5, w, w * 0.92, w * 0.6, 0.1]
        rings = []
        for p_, ww in zip(pts, wd):
            rings.append(
                [tuple(p_ + side * x_ + n * z_) for x_, z_ in ((-ww, 0), (-ww * 0.5, 0.42), (ww * 0.5, 0.42), (ww, 0), (ww * 0.5, -0.42), (-ww * 0.5, -0.42))]
            )
        q.loft("Primary", F, rings)
        for k in (-1, 1):
            pipe(q, "Accent", [p_ + side * k * ww for p_, ww in zip(pts, wd)], 0.2, 6, 1)
        for s_ in (1, -1):
            pipe(q, "Gold", [p_ + n * s_ * 0.46 for p_ in pts], 0.17, 6, 1)
            for p_, ww in list(zip(pts[1:4], wd[1:4]))[1 if far else 0 : 2 if far else 3]:
                spun(q, "Gold", p_ + n * s_ * 0.3, p_ + n * s_ * 0.85, [(0, ww * 0.3), (0.7, ww * 0.26), (1, ww * 0.1)], 4)
        spun(q, "Hardware", -(mid - base).normalized() * 1.2, (mid - base).normalized() * 0.8, [(0, 0.4), (0.4, w * 0.5), (1, w * 0.45)], 12)
        node(name + "g", base - (mid - base).normalized() * 1.5, None, 0).ball("Foam", (0, 0, 0), 0.55, 14)

    blade("wing0", (3.4, -9.8, 33.6), (7.0, -14.4, 38.4), (5.4, -13.0, 36.8), 2.1, (1, 0.3, 0))
    blade("wing1", (7.6, -10.2, 29.6), (11.6, -14.5, 30.4), (9.8, -13.0, 31.8), 2.0, (0.5, 0.3, 0.8))
    blade("wing2", (6.8, -9.8, 24.8), (10.8, -14.1, 16.2), (9.6, -12.6, 21.4), 1.7, (1, 0.4, 0.2))
    for i, (x_, y_) in enumerate(((11.1, 4.6), (-11.0, 4.0))):
        q = node(f"float{i}", (x_, y_, -1.0))
        s_ = 1 if x_ > 0 else -1
        f = face((s_ * 0.0, 0, 0), Y, Z, X_(s_))
        o = [(-1.5, -3.6), (1.5, -3.6), (2.2, -1.0), (0.9, 5.4), (0, 7.0), (-0.9, 5.4), (-2.2, -1.0)]
        q.slab("Primary", f, o, 0.9, 0.28)
        q.band("Accent", f, o, 0.08, 0.4, 0.9, 0.15)
        q.band("Accent", face((0, 0, 0), Y, Z, X_(-s_)), o, 0.08, 0.4, 0, 0.15)
        q.slab("Gold", f @ Matrix.Translation((0, 0, 0.9)), [(-0.3, -2.8), (0.3, -2.8), (0.5, 0), (0, 4.4), (-0.5, 0)], 0.35, 0.12)
        for y2 in (-2.0, 1.2):
            if not far:
                q.bolt(f, -1.1, y2, 0.9, 0.22, "Gold")
                q.bolt(f, 1.1, y2, 0.9, 0.22, "Gold")

    # each of the two stands on a gold bracket: a web from the shell to a cradle behind the leaf, with a rail along both edges.
    # It keeps out of the way of the ring that turns past it.
    for x_, y_, t_, z_ in ((11.1, 4.6, 11.4, -2.9), (-11.0, 4.0, 5.6, 3.2)):
        s_ = 1 if x_ > 0 else -1
        root, end = at(t_, s_ * (4.4 + t_ * 0.27), 0.8), Vector((x_ - s_ * 0.3, y_, z_))
        u = (end - root).normalized()
        n = u.cross(Z).normalized()
        v = n.cross(u)
        long = (end - root).length
        high = [(0, 1.9), (0.2, 1.75), (0.45, 1.0), (0.7, 0.95), (0.9, 1.35), (1, 1.4)]
        fo.loft("Gold", F, [[root + u * long * w + n * a * 0.4 + v * c * h for a, c in ((-1, -0.9), (1, -0.9), (1, 0.9), (-1, 0.9))] for w, h in high])
        for k in (-1, 1):
            pipe(fo, "Accent", [root + u * long * w + v * k * h * 0.95 for w, h in high], 0.42, 6, 1)
        for w, r_ in ((0.42, 0.95), (0.93, 0.8)):
            c = root + u * long * w
            spun(fo, "Hardware", c - n * 0.95, c + n * 0.95, [(0, r_ * 0.8), (0.12, r_), (0.88, r_), (1, r_ * 0.8)], 12)
            for k in (-1, 1):
                spun(fo, "Gold", c + n * k * 0.9, c + n * k * 1.25, [(0, r_ * 0.5), (0.6, r_ * 0.5), (1, r_ * 0.25)], 6)
        f = face((x_, y_, 0), Y, Z, X_(-s_))
        fo.slab("Accent", f, [(-0.8, z_ - 1.7), (0.8, z_ - 1.7), (0.8, z_ + 1.7), (-0.8, z_ + 1.7)], 0.45, 0.15)

    # ================= the hand, closed round the bolt. Its frame: s along the bolt, h up, x out to the knuckles.
    # The bolt runs slantwise (back, outer, high -> front, inner, low), so it crosses the outline from the front AND from the side.
    bits = node("bits", ornament=True)  # its bolts and keels, which only show close up
    kept = node("keephand", soft=0)  # its knuckles and lips, which the plain model keeps as they are
    A = Vector((-0.53, 0.70, -0.48)).normalized()
    U = (Vector((0, 0, 1)) - A * A.z).normalized()
    Xf = A.cross(U)
    C = Vector((0, 0.2, -27.0))
    B = lambda x, s, h: C + Xf * x * 1.18 + A * s * 1.12 + U * h * 1.04  # as wide as the forearm, and the bolt still sticks far out of it

    # the cuff: eight white plates that flare from the back of the hand up to the forearm, with a gold lip. It is shorter behind,
    # where the coil on the palm needs the room. Above it a black ribbed boot closes the joint of the wrist.
    def cuff(e, w, more=0.0):
        """A point on the cuff at the angle `e`, from its lip (w = 0) to its foot (w = 1)."""
        t_ = 28.0 + w * (3.1 + 0.9 * math.sin(e))
        r_ = 7.2 + 1.6 * (1 - w) ** 2.2 + more
        return at(t_) + (X_(math.cos(e)) + fw * math.sin(e)) * r_

    boot = [(0, 5.0), (0.02, 6.1), (0.16, 6.3), (0.18, 5.9), (0.3, 6.1), (0.33, 7.0), (0.46, 7.2), (0.48, 6.8), (0.6, 7.0), (0.63, 7.9), (0.8, 7.9), (1, 6.4)]
    if far:
        boot = [(0, 6.2), (0.4, 6.3), (0.42, 7.2), (1, 7.2)]
    spun(ha, "Hardware", at(26.45), at(29.4), boot, 32)
    spun(ha, "Hardware", at(29.0), at(32.6), [(0, 6.9), (0.6, 6.6), (1, 6.2)], 28)
    for i in range(8):
        a0 = TAU * i / 8
        turns = [a0 + 0.035 + (TAU / 8 - 0.07) * k / 4 for k in range(5)]
        ways = (0, 0.4, 1) if far else (0, 0.25, 0.55, 1)
        if not far:
            ha.loft("Primary", F, [[cuff(e, w) for w in ways] + [cuff(e, w, -0.6) for w in reversed(ways)] for e in turns])
        pipe(ha, "Accent", [cuff(a0, w, -0.05) for w in ways], 0.28, 6, 1)
        e = a0 + TAU / 16
        o = X_(math.cos(e)) + fw * math.sin(e)
        stud = [(0, 0.8), (1, 0.35)] if far else [(0, 0.7), (0.55, 0.7), (0.75, 0.45), (1, 0.2)]
        spun(bits, "Gold", cuff(e, 0.42) - o * 0.3, cuff(e, 0.42) + o * 0.7, stud, 6 if far else 8)
    if far:  # from afar it is one closed ring
        ha.loft("Primary", F, [[cuff(TAU * k / 16, w, more) for w, more in ((0, 0), (0.4, 0), (1, 0), (1, -0.6), (0, -0.6))] for k in range(16)], False)
    for w, r_ in ((0.0, 0.42), (0.97, 0.38)):
        count, tube_ = (16, 3) if far else (40, 6)
        loop = [cuff(TAU * k / count, w, -0.15) for k in range(count)]
        rings = []
        for k in range(tube_ + 1):
            a = TAU * (k % tube_) / tube_
            rings.append([p_ + (p_ - at((p_ - E).dot(d))).normalized() * math.cos(a) * r_ + d * math.sin(a) * r_ for p_ in loop])
        ha.loft("Gold", F, rings, False)

    def block(q, ch, pts, c=0.3):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    # palm, above the bolt
    block(
        ha,
        "Hardware",
        [B(x, s, h) for x, h in ((-4.6, 4.0), (-3.2, 6.2), (3.0, 6.4), (5.0, 4.4), (-4.4, 2.2), (3.2, 2.4)) for s in (-6.2 if h < 5 else -3.0, 6.2)],
    )

    def path_piece(q, ch, x0h0, x1h1, s0, s1, t0, t1, c=0.45, cut=0.3):
        """A chamfered block from one point to another in the (x, h) plane, between s0 and s1 along the bolt."""
        a, b_ = Vector(x0h0), Vector(x1h1)
        u = (b_ - a).normalized()
        v = Vector((-u.y, u.x))
        pts = []
        if far:
            for at_, t in ((a - u * cut * 0.5, t0), (b_ + u * cut * 0.5, t1)):
                for p_ in (at_ + v * t * 0.48, at_ - v * t * 0.48):
                    pts += [B(p_.x, s0, p_.y), B(p_.x, s1, p_.y)]
            block(q, ch, pts)
            return
        for at_, t in ((a - u * cut, t0), (a + u * 0.5, t0), (b_ - u * 0.5, t1), (b_ + u * cut, t1)):
            e = 0.72 if (at_ - a).dot(u) < 0 or (at_ - b_).dot(u) > 0 else 1.0
            for sv in (-1, 1):
                for s, wt in ((s0, t - c), (s0 + c, t), (s1 - c, t), (s1, t - c)):
                    p_ = at_ + v * sv * wt / 2 * e
                    pts.append(B(p_.x, s, p_.y))
        block(q, ch, pts)

    # the back of the hand: a white plate that comes out from under the cuff
    f = face(B(0, 0, 6.3), Xf, A, U)
    o = [(-4.3, -1.5), (4.6, -1.5), (4.6, 4.8), (3.0, 7.0), (-3.4, 7.0), (-4.3, 4.8)]
    trimmed(ha, f, o, 0.9, bolts=[(-2.6, 5.2), (2.6, 5.2), (0, 5.6)])

    def armored(p0, p1, s, half, base, thick, lip=True, bare=False):
        """A thick white plate on a piece of a finger, with a gold lip at its far end, a keel and two bolts."""
        u = (p1 - p0).normalized()
        v = Vector((-u.y, u.x))
        if v.dot((p0 + p1) / 2) < 0:
            v = -v
        m0, m1 = p0.lerp(p1, 0.16) + v * (base + thick / 2), p0.lerp(p1, 0.84) + v * (base * 0.94 + thick / 2)
        if far:  # a closed box with a bevel around its face, one gold strip at its end and a gold cross on it
            pts = []
            for e, c, w in ((0.2, -0.5, 0), (0.2, 0.12, 0), (-0.2, 0.5, 0.42)):
                for m, way in ((m0, -1), (m1, 1)):
                    p_ = m + u * way * e + v * c * thick
                    pts += [B(p_.x, s + k * (half - w), p_.y) for k in (-1, 1)]
            block(ha, "Primary", pts)
            if lip:
                path_piece(kept, "Accent", m1 - u * 0.32 + v * 0.05, m1 + v * 0.05, s - half - 0.08, s + half + 0.08, thick + 0.2, thick + 0.2, cut=0)
            if bare:
                return
            q0, q1 = m0 + v * thick / 2, m1 + v * thick / 2
            path_piece(bits, "Accent", q0.lerp(q1, 0.04), q0.lerp(q1, 0.66), s - 0.28, s + 0.28, 0.4, 0.4, cut=0)
            path_piece(bits, "Gold", q0.lerp(q1, 0.26), q0.lerp(q1, 0.44), s - 1.0, s + 1.0, 0.3, 0.3, cut=0)
            return
        path_piece(ha, "Primary", m0, m1, s - half, s + half, thick, thick * 0.94, 0.5, 0.25)
        wide, top = half + 0.07, thick / 2 + 0.12
        rim = [(-wide, -top), (-wide, top - 0.45), (-wide + 0.45, top), (wide - 0.45, top), (wide, top - 0.45), (wide, -top)]
        block(kept if lip else bits, "Accent", [B(m1.x - u.x * w + v.x * c, s + a, m1.y - u.y * w + v.y * c) for w in (0.5, 0.05) for a, c in rim])
        q0, q1 = m0 + v * thick / 2, m1 + v * thick * 0.47
        path_piece(bits, "Accent", q0.lerp(q1, 0.06), q0.lerp(q1, 0.6), s - 0.28, s + 0.28, 0.4, 0.38, 0.08, 0.06)
        mid = q0.lerp(q1, 0.34)
        for s2 in (-0.84, 0.84):
            spun(bits, "Gold", B((mid - v * 0.2).x, s + s2, (mid - v * 0.2).y), B((mid + v * 0.3).x, s + s2, (mid + v * 0.3).y), RIVET, 8)

    RIVET = [(0, 0.42), (0.65, 0.42), (1, 0.22)]
    PIN = [(0, 0.62), (0.08, 1.0), (0.18, 0.56), (0.82, 0.56), (0.92, 1.0), (1, 0.62)]
    # four fat fingers, each curling over the bolt and back under it, with a black gap between them
    PATH = [(2.2, 5.4), (6.5, 3.2), (7.0, -2.0), (3.6, -5.2), (-1.6, -4.8)]
    for i, s in enumerate((-4.95, -1.65, 1.65, 4.95)):
        P = [Vector(p) * (0.95, 1.02, 1.0, 0.92)[i] for p in PATH]
        P[0] = P[0].lerp(P[1], (0.6, 0.35, 0, 0)[i])  # the wrist needs the room above these two
        for k in range(4):
            th = (3.4, 3.4, 3.0, 2.5)[k]
            path_piece(ha, "Hardware", P[k], P[k + 1], s - 1.3, s + 1.3, th, th * 0.92)
            armored(P[k], P[k + 1], s, 1.42, th * 0.36, 1.5 if k < 3 else 1.2, k in (1, 2), k == 0 and i < 2)
            if k and not far:
                spun(ha, "Gold", B(P[k].x, s - 1.52, P[k].y), B(P[k].x, s + 1.52, P[k].y), PIN, 14)
            if k and far and i in (0, 3):  # the others hide between the fingers
                out = 1 if i else -1
                spun(ha, "Gold", B(P[k].x, s + out * 1.2, P[k].y), B(P[k].x, s + out * 1.55, P[k].y), [(0, 1.0), (1, 0.9)], 7)
        # the knuckle, the heaviest piece of the hand: a white block, a black bearing and a gold stud
        k0 = P[1]
        n = (B(k0.x, s, k0.y) - B(0, s, 0)).normalized()
        c = B(k0.x, s, k0.y) + n * 0.9
        f = face(c, A, n.cross(A), n)
        o = [(-1.62, -1.5), (-1.0, -2.5), (1.0, -2.5), (1.62, -1.5), (1.62, 1.5), (1.0, 2.5), (-1.0, 2.5), (-1.62, 1.5)]
        ha.slab("Primary", f, o, 1.9, 0.45)
        if not far:
            bits.band("Accent", f, o, -0.08, 0.14, 0.9, 0.3)
        spun(ha, "Hardware", c + n * 1.5, c + n * 2.45, [(0, 1.5), (0.7, 1.5), (1, 1.25)], 20)
        stud = [(0, 1.55), (0.24, 1.5), (0.25, 1.0), (1, 0.12)] if far else [(0, 1.5), (0.14, 1.52), (0.28, 1.25), (0.2, 0.92), (0.45, 0.8), (1, 0.1)]
        kept.turned("Gold", c + n * 2.2, c + n * 4.0, stud, 12 if far else 14)
    # thumb: closes over the bolt from the other side
    for k, (p0, p1) in enumerate((((-3.6, 4.8), (-6.6, 1.4)), ((-6.6, 1.4), (-5.4, -2.8)), ((-5.4, -2.8), (-2.4, -4.8)))):
        s0, s1 = (0.6, 4.6) if k < 2 else (0.9, 4.3)
        root = Vector(p0).lerp(Vector(p1), 0.35 if far and not k else 0)  # its square end would stick out of the cuff
        path_piece(ha, "Hardware", root, p1, s0, s1, 3.0 - k * 0.3, 2.8 - k * 0.35)
        armored(Vector(p0), Vector(p1), (s0 + s1) / 2, (s1 - s0) / 2 + 0.12, 1.05 - k * 0.1, 1.3)
        if k:
            spun(ha, "Gold", B(p0[0], s0 - 0.25, p0[1]), B(p0[0], s1 + 0.25, p0[1]), PIN, 14)
    # the free back of the palm beside the thumb: a little coil, so the mech's side is dressed too
    for k in range(4):
        spun(ha, "Copper", B(-5.3, -5.8 + k * 1.3, 2.5), B(-5.3, -5.0 + k * 1.3, 2.5), [(0, 0.8), (0.5, 1.35), (1, 0.8)] if far else [(0, 0.95), (0.3, 1.3), (0.7, 1.3), (1, 0.95)], 8 if far else 14)
    spun(ha, "Ivory", B(-5.3, -6.2, 2.5), B(-5.3, -0.2, 2.5), [(0, 0.65), (1, 0.65)], 12)
    for s_ in (-6.1, -0.5):
        spun(ha, "Hardware", B(-5.5, s_ - 0.25, 2.5), B(-5.5, s_ + 0.25, 2.5), [(0, 1.1), (0.2, 1.3), (0.8, 1.3), (1, 1.1)], 12)
    # the two ends of the palm: a white plate with a coil eye
    for s_, n_, h in ((6.3, A, 4.7), (-6.3, -A, 3.9)):
        f = face(B(0, s_, h), Xf, U, n_)
        o = [(-4.4, -1.6), (3.9, -1.6), (5.4, 0), (3.6, 2.0), (-3.4, 2.0), (-4.9, 0.2)]
        trimmed(ha, f, o, 0.8, bolts=((-3.1, -0.4), (3.1, -0.4)))
        torus(ha, "Copper", B(0, s_, h + 0.2) + n_ * 0.95, n_, 1.15, 0.32, 28, 8, low=3)

    # ================= the bolt: one long solid jagged spear of light, gripped in the middle. A diamond when cut, with a sharp ridge.
    def spear(q, rim, ridge, low):
        """Both sides rise from the jagged outline `rim` (s, h), `low` thick there, to the `ridge` (s, h, how high)."""
        top = [Vector((s, h, x)) for s, h, x in ridge]
        # the outline goes out along the upper side to the point, and back along the lower one
        tip = max(range(len(rim)), key=lambda i: abs(rim[i][0]))
        flat = [Vector((s, h, low)) for s, h in rim]
        bm = bmesh.new()
        for side in (1, -1):
            for chain in (flat[: tip + 1], flat[tip:][::-1]):
                loop = chain + top[::-1]
                vs = [bm.verts.new(A * p.x + U * p.y + Xf * p.z * side) for p in loop]
                for t_ in mathutils.geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in loop]]):
                    bm.faces.new([vs[i] for i in t_])
        for p, p2 in zip(flat[:-1], flat[1:], strict=True):
            bm.faces.new([bm.verts.new(A * v.x + U * v.y + Xf * x) for v, x in ((p, low), (p2, low), (p2, -low), (p, -low))])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh["Glow"].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    # outline of one half, from the fist out to the point; the other half is the same turned round
    EDGE = [
        (2.0, 2.4),
        (8.6, 2.7),
        (11.4, 6.4),
        (11.1, 3.5),
        (16.2, 5.4),
        (15.9, 2.9),
        (20.7, 0.3),
        (13.2, -2.9),
        (13.7, -0.4),
        (9.4, -5.3),
        (9.8, -2.5),
        (2.0, -2.4),
    ]
    CORE = [
        (2.0, 1.4),
        (9.0, 1.5),
        (10.7, 4.0),
        (10.4, 2.3),
        (15.3, 4.2),
        (15.0, 2.2),
        (18.9, 0.4),
        (14.0, -1.6),
        (14.4, 0.7),
        (10.3, -3.3),
        (10.7, -1.3),
        (2.0, -1.4),
    ]
    RIDGE = [(2.0, 0.0, 2.5), (9.4, 0.1, 2.5), (10.9, 0.7, 2.5), (14.7, 1.5, 2.2), (18.9, 0.4, 1.12)]
    edge, bolt = node("edge", C, None, 0), node("bolt", C, None, 0)
    for k in (1, -1):
        spear(edge, [(k * s, k * h) for s, h in EDGE], [(k * s, k * h, x * 0.62) for s, h, x in RIDGE[:-1]] + [(k * 20.7, k * 0.3, 0.3)], 0.3)
        spear(bolt, [(k * s, k * h) for s, h in CORE], [(k * s, k * h, x) for s, h, x in RIDGE], 1.12)
    prism(edge, "Foam", [A * -7.6, A * 7.6], [3.1, 3.1], 8, 1.0, tuple(Xf))
    # a gold collar where the bolt leaves the hand, and a black-and-gold grip band inside it
    for k in (1, -1):
        spun(ha, "Hardware", B(0, k * 6.2, 0), B(0, k * 7.3, 0), [(0, 4.1), (0.6, 4.1), (1, 3.7)], 28)
        torus(ha, "Gold", B(0, k * 7.3, 0), A, 3.6, 0.5, 40, 10, low=3)
        if not far:
            torus(edge, "Gold", A * k * 1.5, A, 3.1, 0.36, 28, 8)
            torus(edge, "Gold", A * k * 5.6, A, 3.1, 0.36, 28, 8)
        spun(edge, "Hardware", A * (k * 3.55 - 0.75), A * (k * 3.55 + 0.75), [(0, 3.4), (1, 3.4)] if far else [(0, 3.05), (0.15, 3.4), (0.85, 3.4), (1, 3.05)], 10 if far else 24)

    # ================= the rings of law: flat bands of gold with raised marks, floating around the arm
    def ringlaw(name, c, tilt, R_, w, seed):
        q = node(name, c, tilt, 0.03)
        if far:
            simple_ring(q, R_, w)
            return
        dd = random.Random(seed)
        tube_ = [(R_ - 0.3, -w / 2), (R_ + 0.3, -w / 2), (R_ + 0.3, w / 2), (R_ - 0.3, w / 2)]
        for ch_, rr_, z0, z1 in (
            ("Accent", R_, -w / 2, -w / 2 + 0.3),
            ("Accent", R_, w / 2 - 0.3, w / 2),
            ("Hardware", R_ - 0.12, -w / 2 + 0.25, w / 2 - 0.25),
        ):
            q.loft(
                ch_,
                F,
                [
                    [(math.cos(TAU * k / 56) * r_, math.sin(TAU * k / 56) * r_, z) for k in range(56)]
                    for r_, z in ((rr_ - 0.2, z0), (rr_ + 0.2, z0), (rr_ + 0.2, z1), (rr_ - 0.2, z1), (rr_ - 0.2, z0))
                ],
                False,
            )
        g_ = node(name + "g", c, tilt, 0)
        for i in range(36):  # marks: bars and hooks that are no letters
            a = TAU * i / 36
            e = Vector((math.cos(a), math.sin(a), 0))
            t_ = Vector((-math.sin(a), math.cos(a), 0))
            f = face(e * (R_ + 0.1), t_, Z, e)
            if i % 9 == 0:
                q.slab("Primary", f, box(-0.85, -w * 0.8, 0.85, w * 0.8, 0.4), 0.55, 0.16)
                q.band("Gold", f, box(-0.85, -w * 0.8, 0.85, w * 0.8, 0.4), 0.06, 0.24, 0.55, 0.1)
                g_.slab("Foam", f @ Matrix.Translation((0, 0, 0.55)), [(0, -0.55), (0.35, 0), (0, 0.55), (-0.35, 0)], 0.14, 0.04)
                continue
            h = dd.uniform(0.25, 0.8)
            y = dd.uniform(-0.3, 0.3)
            q.slab("Gold", f @ Matrix.Translation((dd.uniform(-0.2, 0.2), y * 0.4, 0)), box(-0.09, -h * w * 0.28, 0.09, h * w * 0.28, 0.03), 0.28, 0.05)
            if dd.random() < 0.6:
                q.slab("Gold", f @ Matrix.Translation((dd.uniform(-0.1, 0.2), y, 0)), box(-0.28, -0.07, 0.28, 0.07, 0.02), 0.26, 0.04)

    ringlaw("ring0", at(9.0) + Vector((0, 1.9, 0)), (math.radians(14), math.radians(-12), 0), 10.9, 1.7, 1)
    ringlaw("ring1", at(18.0) + Vector((0, 0.8, 0)), (math.radians(-6), math.radians(12), 0), 11.0, 2.1, 2)
    ringlaw("ring2", S.lerp(E, 0.62) + Vector((0, 1.3, 0)), (math.radians(16), math.radians(16), 0), 8.8, 1.2, 3)

    b.shine = dict(
        Primary=(0.28, 0.3),
        Secondary=(0.5, 0.35),
        Accent=(0.95, 0.24),
        Hardware=(0.7, 0.35),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Gold=(0.95, 0.2),
        Ivory=(0.15, 0.25),
        Red=(0.3, 0.4),
        Foam=(0.55, 0.28),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
