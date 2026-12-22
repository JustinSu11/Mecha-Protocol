"""Body blocks in the look of docs/references/mech-look/README.md: big calm armor shells over a black core.

Every shell is a piece cut out of the block with planes, so the block keeps the outline of a cube and two blocks side by side
always meet. A plane is (normal, distance from the middle), and a piece keeps what is behind all of its planes."""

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


def block(name, grade, core=8.9, cut=1.6):
    """A body block with its black core. From Warlord up, the core inside the seams glows."""
    p = Part(name, (SIZE,) * 3, seed=grade)
    p.bevel = 0.34
    channel = "Hardware" if grade < 7 else "Glow"
    piece(p, channel, [(a, core) for a in AXES] + [(n, d - 2 * (OUT - core)) for n, d in corners(cut)])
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
