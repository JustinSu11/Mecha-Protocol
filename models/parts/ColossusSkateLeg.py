"""Colossus skate leg, "Boulder Runner". The leg rolls on a boulder that a glacier ground round. Dark forged iron holds the ice that
has grown over it: an ice mantle with tall shards on the thigh around a frozen heart behind bars, a shield of ice on the shin, and
an iron yoke with ice claws over the boulder.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403
from mathutils import Euler
from mathutils.bvhtree import BVHTree

GRADE = "Colossus"
PAINTS = dict(
    Primary="#52bdec",
    Secondary="#3a4654",
    Accent="#6c6f72",
    Hardware="#191c21",
    Detail="#a9b4bd",
    Ivory="#e4f4fb",
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Detail.Thigh": [("thigh", ("Ivory",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Detail.Shin": [("shin", ("Ivory",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary",))],
    "Detail.Foot": [("foot", ("Ivory",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Accent.Wheels1": [("wheels1", ("Accent",))],
    "Primary.Wheels2": [("wheels2", ("Primary",))],
}
GLOW = "#6fe8ff"
PLAIN = 9000

KNEE, ANKLE = 4.0, -9.0
# The boulder: its radius and the height of its middle.
RADIUS, AXLE = 6.9, -18.1


def heart(point, _facing):
    share = 0.45 + 0.55 * max(0, 1 - math.hypot(point.x / 2.6, (point.z - 14) / 4.2))
    share *= 0.8 + 0.35 * min(1, flicker(point, 1.1))
    return (min(1, share * share * 0.6), min(1, share * 0.95), 1)


SHADES = {"Glow": heart}


def crystal(p, base, tip, r, ch="Primary", cap=True, sides=6, turn=0.3):
    """A six-sided shard of ice with a pointed end, and a white tip."""
    a, b = Vector(base), Vector(tip)
    f = along(a, b)
    long = (b - a).length
    rings = lambda steps: [[f @ Vector((x, y, long * u)) for x, y in poly(sides, r * k, turn)] for u, k in steps]
    if cap:
        p.loft(ch, FLAT, rings([(0, 0.75), (0.22, 1.0), (0.66, 0.78)]))
        p.loft("Ivory", FLAT, rings([(0.66, 0.79), (1.0, 0.05)]))
    else:
        p.loft(ch, FLAT, rings([(0, 0.75), (0.25, 1.0), (0.66, 0.7), (1.0, 0.05)]))


def inside(q):
    """A block that would leave the part's room is broken off flat there."""
    return Vector((max(-5.9, min(5.9, q.x)), max(-7.8, min(7.8, q.y)), q.z))


def ice(p, at, size, turn=(0, 0, 0), seed=0, snow=True, cracks=1):
    """A broken block of glacier ice: skewed corners, pale edges where light comes through, cracks inside and snow on top."""
    rnd = random.Random(seed)
    place = Matrix.Translation(at) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4()
    half = Vector(size) / 2 * 1.18
    bm = bmesh.new()
    # A box cut off at random, so the faces stay flat and broad but no two have the same shape.
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                bm.verts.new(Vector((x * half.x, y * half.y, z * half.z)) * rnd.uniform(0.8, 1.1))
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(24), verts=bm.verts[:], edges=bm.edges[:])
    for _ in range(4):
        n = Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized()
        reach = max(v.co.dot(n) for v in bm.verts)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * reach * 0.68, plane_no=n, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=min(size) * 0.12)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    edge = min(size) * 0.065
    lit = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=edge, segments=1, affect="EDGES", profile=0.5)["faces"])
    bm.normal_update()
    big = []
    for f in bm.faces:
        points = [inside(place @ v.co) for v in f.verts]
        normal = (place.to_3x3() @ f.normal).normalized()
        middle = sum(points, Vector()) / len(points)
        # Each face is a thin solid of its own, so that the pale edges can be another color than the flat sides.
        p.loft("Ivory" if f in lit else "Primary", FLAT, [[q - normal * 0.3 for q in points], points])
        if f not in lit:
            big.append((f.calc_area(), points, normal, middle))
    bm.free()
    big.sort(key=lambda face_: -face_[0])
    for _, points, normal, middle in big:
        if snow and normal.z > 0.35:  # snow lies on whatever looks up
            low = [inside(middle + (q - middle) * 1.04 + normal * 0.04) for q in points]
            high = [inside(middle + (q - middle) * rnd.uniform(0.55, 0.85)) + Vector((0, 0, rnd.uniform(0.45, 0.8))) for q in points]
            p.loft("Ivory", FLAT, [low, high])
    for _, points, normal, middle in [f for f in big if abs(f[2].z) < 0.6][: cracks * 3]:
        start, end = points[0].lerp(middle, 0.12), points[len(points) // 2].lerp(middle, 0.3)
        side = normal.cross(end - start).normalized()
        path = [start, start.lerp(end, 0.35) + side * 0.45, start.lerp(end, 0.6) - side * 0.35, end]
        pipe(p, "Ivory", [inside(q + normal * 0.03) for q in path], lambda u: 0.13 * (1 - u * 0.8), 4, 1)
        pipe(p, "Ivory", [path[1] + normal * 0.03, inside(path[1] + side * 0.9 + (end - start) * 0.12 + normal * 0.03)], lambda u: 0.08 * (1 - u * 0.7), 4, 1)


def band(p, z, hx, hy, h=0.9, ch="Secondary"):
    """A forged iron band around the leg, with bolts on its front and sides."""
    ring_ = lambda g, at: poly_at(at, box(-hx - g, -hy - g, hx + g, hy + g, 1.1))
    p.loft(ch, FLAT, [ring_(-0.2, z - h / 2), ring_(0.1, z - h / 4), ring_(0.1, z + h / 4), ring_(-0.2, z + h / 2)])
    for x in (-hx * 0.55, hx * 0.55):
        p.bolt(face((x, hy + 0.1, z), X, Z, Y), 0, 0, 0, 0.42, "Secondary")
    for s in (-1, 1):
        for y in (-hy * 0.45, hy * 0.45):
            p.bolt(face((s * (hx + 0.1), y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.42, "Secondary")


def thigh(p):
    p.slab("Secondary", frame((0, 0, 23.0), X, Y), box(-4.2, -3.8, 4.2, 3.8, 1.2), 1.0, 0.25)
    for x in (-3, 3):
        for y in (-2.7, 2.7):
            p.bolt(frame((x, y, 24.0), X, Y), 0, 0, 0, 0.55, "Secondary")
    lug(p, (-4.4, 0, 22.0), (4.4, 0, 22.0), 2.0)
    # The iron core of the thigh, behind everything else.
    core = [(-2.9, -2.8), (2.9, -2.8), (3.4, 0), (2.4, 1.6), (-2.4, 1.6), (-3.4, 0)]
    p.loft("Secondary", FLAT, [poly_at(z, [(x * k * 1.25, y * k) for x, y in core]) for z, k in ((6.0, 0.75), (10, 1), (19.5, 1.05), (21, 0.8))])
    # The frozen heart stands out of the thigh's outer side, in a cage of bars between two iron collars.
    crystal(p, (3.2, -1.2, 14), (3.3, -0.9, 18.8), 2.7, "Glow", False)
    crystal(p, (3.2, -1.2, 14), (3.3, -1.5, 9.2), 2.7, "Glow", False, 6, 0.8)
    for s in (-1, 1):
        y = lambda v: -1.2 + s * v
        pipe(p, "Secondary", [(2.8, y(2.2), 8.8), (4.7, y(2.8), 11.2), (5.3, y(2.9), 14), (4.7, y(2.8), 16.8), (2.8, y(2.2), 19.3)], 0.4, 8, 4)
    pipe(p, "Secondary", [(3.2, -1.2, 8.6), (5.4, -1.2, 11.4), (5.75, -1.2, 14), (5.4, -1.2, 16.6), (3.2, -1.2, 19.4)], 0.22, 8, 4)
    for z in (8.8, 19.4):
        spun(p, "Secondary", (3.1, -1.2, z - 0.6), (3.1, -1.2, z + 0.6), [(0, 2.3), (0.3, 2.9), (0.7, 2.9), (1, 2.3)], 16)
    band(p, 7.2, 3.8, 3.3, 1.1)
    band(p, 20.2, 3.9, 3.4, 1.1)
    # The ice mantle: a few big broken blocks that the leg has collected, none like another.
    ice(p, (-3.9, -3.8, 18.6), (4.2, 6.8, 8.6), (-24, -10, 12), 3, cracks=2)
    ice(p, (-3.9, -3.6, 14.6), (3.8, 5.4, 4.6), (18, 14, -16), 8, cracks=2)
    ice(p, (3.3, -3.2, 22.6), (4.6, 5.0, 4.0), (-8, 22, 24), 5)
    ice(p, (-4.1, -3.8, 10.0), (3.4, 5.4, 4.6), (32, 8, -10), 11)
    ice(p, (0.2, -5.0, 21.0), (5.0, 4.6, 5.4), (-34, 6, 30), 14)
    ice(p, (3.9, -3.8, 8.0), (3.2, 4.0, 3.0), (-14, -20, 20), 2, snow=False)
    for s in (-1,):  # iron straps that hold the ice to the core, on the side without the heart
        for z in (10.4, 18.0):
            pipe(p, "Secondary", [(s * 2.4, 1.2, z), (s * 4.4, 0.8, z - 0.4), (s * 5.3, -1.8, z - 1.2)], 0.55, 8, 3)
            p.bolt(face((s * 4.6, 1.3, z - 0.4), Y, Z, (s, 0, 0)), 0, 0, 0, 0.6, "Secondary")
    # Down to the knee: two iron struts and the drum.
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 2.6, -0.6, 7.0), (s * 4.4, -0.3, 5.4), (s * 4.7, 0, KNEE)], 1.15, 10, 4)
        pipe(p, "Secondary", [(s * 2.0, 2.2, 6.8), (s * 3.0, 2.4, 5.4), (s * 4.3, 0.6, KNEE + 0.4)], 0.4, 8, 4)
    spun(p, "Secondary", (0, -1.8, 7.0), (0, -0.4, KNEE + 1), [(0, 0.8), (1, 0.8)], 12)
    lug(p, (-4.6, 0, KNEE), (4.6, 0, KNEE), 2.1)


def shin(p):
    for s in (-1, 1):
        side = frame((s * 3.0, 0, 0), Vector(Y) * s, Z)
        p.slab("Secondary", side, [(s * y, z) for y, z in ((-1.4, 0.2), (1.4, 0.2), (1.7, 4.4), (0.8, 5.8), (-0.8, 5.8), (-1.7, 4.4))][::s], 0.8, 0.22)
        # Two fat iron legs with steel pistons behind them.
        pipe(p, "Secondary", [(s * 3.0, 0.2, 1.8), (s * 4.3, 0.6, -2.5), (s * 4.2, 0, ANKLE)], 1.5, 12, 4)
        pipe(p, "Secondary", [(s * 2.2, -1.4, 1.2), (s * 2.7, -3.0, -3.0), (s * 3.2, -0.8, ANKLE + 0.3)], 0.5, 10, 4)
        spun(p, "Secondary", (s * 2.45, -2.3, -0.8), (s * 2.7, -2.9, -3.2), [(0, 0.8), (0.15, 0.95), (0.85, 0.95), (1, 0.8)], 12)
        spun(p, "Secondary", (s * 3.3, 0, ANKLE), (s * 5.0, 0, ANKLE), [(0, 1.3), (0.7, 1.3), (1, 0.9)], 18)
        p.bolt(frame((s * 5.0, 0, ANKLE), Vector(Y) * s, Z), 0, 0, 0, 0.55, "Secondary")
    post = [(-2.2, -1.6), (2.2, -1.6), (2.4, 0.6), (1.4, 1.8), (-1.4, 1.8), (-2.4, 0.6)]
    p.loft("Secondary", FLAT, [poly_at(z, [(x * k, y * k) for x, y in post]) for z, k in ((-7.6, 0.7), (-5, 0.95), (1.0, 1), (2.0, 0.75))])
    band(p, -6.2, 2.7, 2.1, 0.8)
    # A slab of glacier ice for a shin guard, split in two unequal pieces.
    ice(p, (-1.3, 3.8, 0.1), (6.0, 3.8, 7.4), (8, 16, -8), 21, cracks=1)
    ice(p, (2.6, 3.4, -4.0), (4.6, 3.2, 4.6), (-10, -28, 14), 17)
    ice(p, (3.6, 2.4, 2.0), (3.0, 3.0, 3.4), (14, 30, 10), 9)
    p.slab("Secondary", face((0, 2.0, -1.8), X, Z, Y), box(-2.6, -5.0, 2.6, 3.8, 1.0), 0.8, 0.22)
    for x in (-1.6, 1.6):
        braid(p, [(x * 0.8, -1.8, 1.6), (x * 1.5, -3.6, -1.6), (x * 1.2, -2.8, -5.0), (x * 0.8, -1.5, -7.0)], 0.38, "Secondary", "Secondary")
    lug(p, (-3.3, 0, ANKLE), (3.3, 0, ANKLE), 1.7)


def foot(p):
    top = AXLE + RADIUS  # the crown of the boulder
    # The ankle block and the broad iron deck over the boulder.
    p.slab("Secondary", frame((0, 0, -11.0), X, Y), box(-4.4, -2.4, 4.4, 2.4, 0.8), 0.9, 0.25)
    for s in (-1, 1):
        cheek = frame((s * 5.0, 0, 0), Vector(Y) * s, Z)
        p.slab("Secondary", cheek, [(s * y, z) for y, z in ((-2.6, -11.4), (2.6, -11.4), (1.3, -8.4), (0.6, -7.8), (-0.6, -7.8), (-1.3, -8.4))][::s], 0.6, 0.18)
        p.bolt(frame((s * 5.3, 0, ANKLE), Vector(Y) * s, Z), 0, 0, 0, 0.75, "Secondary")
        # The open yoke: a forked iron bar down each side, so the boulder shows around it.
        pipe(p, "Secondary", [(s * 4.7, 1.8, -10.8), (s * 5.3, 1.6, -13.8), (s * 5.3, 0.3, AXLE)], 0.6, 8, 3)
        pipe(p, "Secondary", [(s * 4.7, -1.8, -10.8), (s * 5.3, -1.6, -13.8), (s * 5.3, -0.3, AXLE)], 0.6, 8, 3)
        spun(p, "Secondary", (s * 4.9, 0, AXLE), (s * 5.7, 0, AXLE), [(0, 1.6), (0.6, 1.6), (1, 1.1)], 18)
        for i in range(5):
            a = TAU * i / 5
            p.bolt(face((s * 5.65, math.cos(a) * 1.0, AXLE + math.sin(a) * 1.0), Y, Z, (s, 0, 0)), 0, 0, 0, 0.3, "Secondary")
    # A short iron hood behind the crown of the boulder, and ice that has grown over the deck.
    points = [(0, math.cos(a) * (RADIUS + 0.7), AXLE + math.sin(a) * (RADIUS + 0.7)) for a in [math.radians(v) for v in (80, 96, 112, 126)]]
    p.bent("Secondary", points, [6.0, 5.6, 5.0, 4.2], 0.7, X, 0.2)
    ice(p, (-3.4, -5.0, -10.0), (4.4, 4.6, 3.4), (26, -14, 18), 31)
    ice(p, (3.6, -4.2, -10.6), (3.6, 4.0, 2.8), (10, 24, -20), 33)
    ice(p, (2.8, 4.4, -10.2), (4.0, 3.6, 3.0), (-22, 12, 30), 36)
    ice(p, (-3.6, 3.8, -10.6), (3.0, 3.0, 2.4), (-10, -24, -15), 38)
    band(p, -10.6, 3.6, 2.8, 0.8)


def rock_mesh(bm):
    """The boulder itself: rough, with broad flat faces where the glacier ground it."""
    random.seed(4)
    rnd = random.Random(9)
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        k = 1 + 0.13 * noise.noise(v.co * 1.7) + 0.09 * noise.noise(v.co * 4.1) + random.uniform(-0.035, 0.035)
        v.co = Vector((v.co.x * 4.9, v.co.y * RADIUS, v.co.z * RADIUS)) * min(1.03, k)
    for i in range(20):
        n = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        reach = Vector((n.x * 4.9, n.y * RADIUS, n.z * RADIUS)).length
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * reach * rnd.uniform(0.8, 0.9), plane_no=n, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = False
    for e in bm.edges:
        e.smooth = False


def boulder(p, veins):
    """Built around its axle. Its cracks are full of ice, so that turning shows."""
    shard(p, "Accent", rock_mesh, [])
    bm = bmesh.new()
    rock_mesh(bm)
    tree = BVHTree.FromBMesh(bm)
    rnd = random.Random(12)

    def on_rock(d):
        d = d.normalized()
        hit = tree.ray_cast(d * 20, -d)[0]
        return hit + d * 0.05

    def crack(start, heading, steps, wide):
        d, h, path = Vector(start).normalized(), Vector(heading), []
        for _ in range(steps):
            path.append(on_rock(d))
            h = (h - d * h.dot(d)).normalized()
            h = (h + d.cross(h) * rnd.uniform(-0.9, 0.9)).normalized()
            d = (d + h * 0.2).normalized()
        pipe(veins, "Primary", path, lambda u: wide * (1 - 0.75 * u), 5, 1)
        return path

    for s in (-1, 1):
        for start, heading in (((s, 0.5, 0.6), (0, 1, -1)), ((s, -0.7, 0.1), (0, -0.2, -1)), ((s, 0.1, -0.8), (0, 1, 0.3))):
            path = crack(start, heading, 8, 0.36)
            crack(path[3], Vector(heading).cross(Vector((s, 0, 0))), 5, 0.22)
    for i in range(5):
        a = TAU * i / 5 + 0.4
        crack((rnd.uniform(-0.4, 0.4), math.cos(a), math.sin(a)), (1, 0.3, -0.3), 7, 0.32)
    bm.free()
    for s in (-1, 1):
        spun(p, "Accent", (s * 3.6, 0, 0), (s * 4.9, 0, 0), [(0, 1.6), (1, 1.3)], 10)


def iron_only(p):
    """The kit's lugs and braids bring steel and other colors of their own. Here they are all the same forged iron."""
    for ch in ("Accent", "Hardware", "Detail"):
        m = bpy.data.meshes.new("iron")
        p.mesh[ch].to_mesh(m)
        p.mesh["Secondary"].from_mesh(m)
        p.mesh[ch].clear()
        bpy.data.meshes.remove(m)


def build():
    b = Remake("ColossusSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.2), Secondary=(0.6, 0.45), Accent=(0.05, 0.85), Hardware=(0.4, 0.65), Detail=(0.85, 0.3), Ivory=(0.0, 0.8))
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    for _, piece, _, _ in b.nodes:
        iron_only(piece)
    boulder(b.node("wheels1", at=(0, 0, AXLE), soft=0), b.node("wheels2", at=(0, 0, AXLE), soft=0))
    return b
