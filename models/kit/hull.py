"""Body blocks in the look of docs/references/mech-look/README.md: big calm armor shells over a black core.

Every shell is a piece cut out of the block with planes, so the block keeps the outline of a cube and two blocks side by side
always meet. A plane is (normal, distance from the middle), and a piece keeps what is behind all of its planes."""

import math

import bmesh
from mathutils import Matrix, Vector

from kit.kit import CHAMFER, Part
from kit.shell import CHIPS, chips

SIZE = 20
OUT = 9.95  # how far the armor reaches, so that two blocks never flicker into each other
SEAM = 0.42  # how wide the black line between two shells is
AXES = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
SIDES = AXES[:4]
ROUND = [(1, 1), (1, -1), (-1, -1), (-1, 1)]


def flip(plane):
    return (-Vector(plane[0]), -plane[1])


def piece(p, channel, planes, place=None):
    """The part of the block behind all planes, as one closed shell. Nothing is built when nothing is left."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2 * OUT)
    for normal, far in planes:
        n = Vector(normal).normalized()
        d = far / Vector(normal).length
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=n * d, plane_no=n, clear_outer=True)
        rim = [e for e in bm.edges if len(e.link_faces) == 1]
        if rim:
            bmesh.ops.contextual_create(bm, geom=rim)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.02)
    if len(bm.faces) > 3:
        into = p.mesh[channel]
        made = {v: into.verts.new(place @ v.co if place else v.co) for v in bm.verts}
        for f in bm.faces:
            into.faces.new([made[v] for v in f.verts])
    bm.free()


def corners(cut, upright=False):
    """Planes that take `cut` studs off the twelve edges of the block, or only off the four that stand up."""
    pairs = [(a, b) for i, a in enumerate(AXES) for b in AXES[i + 1 :] if a.dot(b) == 0]
    return [(a + b, 2 * OUT - cut) for a, b in pairs if not upright or (a.z == 0 and b.z == 0)]


def lean(rise, at=0.0, ways=SIDES):
    """Planes that lean the sides in by `rise` studs for each stud above `at`, like sloped tank armor. A negative one leans down."""
    return [(way + Vector((0, 0, rise)), OUT + rise * at) for way in ways]


def between(low, high, seam=SEAM):
    """A flat layer of the block between two heights."""
    return [((0, 0, 1), high - (seam / 2 if high < OUT else 0)), ((0, 0, -1), -low - (seam / 2 if low > -OUT else 0))]


def split(planes, seams, seam=SEAM):
    """Cuts a piece along every seam. Returns the pieces as (planes, sides), where sides says on which side of each seam it is."""
    pieces = [(list(planes), ())]
    for normal, far in seams:
        gap = seam / 2 * Vector(normal).length
        pieces = [(q + [((normal, far - gap) if s < 0 else (-Vector(normal), -far - gap))], w + (s,)) for q, w in pieces for s in (-1, 1)]
    return pieces


def block(name, grade, core=8.9, cut=1.6, holes=()):
    """A body block with its black core. From Warlord up, the core inside the seams glows. `holes` are planes that cut into the core, too."""
    p = Part(name, (SIZE,) * 3, seed=grade)
    p.bevel = 0.34
    channel = "Hardware" if grade < 7 else "Glow"
    piece(p, channel, [(a, core) for a in AXES] + [(n, d - 2 * (OUT - core)) for n, d in corners(cut)] + list(holes))
    return p


def worn(p, grade):
    for channel in ("Primary", "Secondary"):
        chips(p, CHIPS[grade - 1], grade, channel)
    return p


def sides(ways=AXES):
    """The faces of the block as (out, right, up), where all three are axes."""
    for a in ways:
        up = Vector((0, 0, 1)) if a.z == 0 else Vector((0, 1, 0))
        yield a, up.cross(a), up


def wedge(a, b, c, gap=SEAM):
    """Planes for the sixth of the block that belongs to the face `a`, a pyramid with its tip in the middle."""
    return [(way - a, -gap / 2) for way in (b, -b, c, -c)]


def panel(p, channel, side, shape, top=OUT, deep=6.5, seam=SEAM, edge=SEAM, cut=2.6, tilt=(0, 0)):
    """An armor plate on one side of the block. `side` is one of `sides()`. `shape` is its outline as points (right, up) in studs from the
    middle of that side, bulging outward everywhere; points past the edge of the block are fine, because the plate ends in a miter
    there. `seam` is the gap around it, or a list with one for each line of the outline. `edge` is the gap at the edge of the block.
    `tilt` sinks the plate toward the right and toward the top, in studs for each stud from its middle."""
    a, b, c = side
    turn = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]))
    gaps = list(seam) if isinstance(seam, (list, tuple)) else [seam] * len(shape)
    planes = []
    for ((x0, y0), (x1, y1)), gap in zip(zip(shape, shape[1:] + shape[:1]), gaps):
        out = Vector((y1 - y0, x0 - x1)).normalized() * (1 if turn > 0 else -1)
        planes.append((b * out.x + c * out.y, out.x * x0 + out.y * y0 - gap / 2))
    x, y = (sum(q[i] for q in shape) / len(shape) for i in (0, 1))
    rise = a + b * tilt[0] + c * tilt[1]
    piece(p, channel, planes + wedge(a, b, c, edge) + corners(cut) + [(rise, top + tilt[0] * x + tilt[1] * y), (a, OUT), (-a, -deep)])


def around(at, radius, count, turn=0.0):
    """An even outline with `count` points around a point, for `panel`."""
    return [(at[0] + radius * math.cos(turn + math.tau * i / count), at[1] + radius * math.sin(turn + math.tau * i / count)) for i in range(count)]


def fan(at, inner, angles, reach=40):
    """Outlines of the rays between angles in degrees around a point. Each starts `inner` studs from it."""
    rays = []
    for low, high in zip(angles, angles[1:]):
        ends = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in (low, high)]
        rays.append([(at[0] + x * r, at[1] + y * r) for (x, y), r in ((ends[0], inner), (ends[0], reach), (ends[1], reach), (ends[1], inner))])
    return rays


WHOLE = [(-12, -12), (12, -12), (12, 12), (-12, 12)]
