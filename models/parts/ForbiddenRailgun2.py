"""Missing Pieces: a railgun whose rails break into big black cubes that drift off on beams of light. Behind them a great cube of light stands on its corner in a black and gold frame, higher than the rest of the gun.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from mathutils import Euler
from mathutils.kdtree import KDTree

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#1a1c2a",
    "Secondary": "#3b4258",
    "Accent": "#d8a446",
    "Gold": "#f0c468",
    "Hardware": "#101218",
    "Detail": "#8d96aa",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
# The brightest light. Darker light is a deeper blue.
GLOW = "#8df3ff"
PLAIN = 9000

HEART = Vector((0, -10.1, 0))  # the middle of the great cube
LIGHT, TREE = [], None  # each point of light, and how bright it is


def V(*a):
    return Vector(a)


def at(x, y, z, turn=(0, 0, 0)):
    return Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4()


def quads(q, ch, place, points, faces):
    bm = q.mesh[ch]
    made = [bm.verts.new(place @ Vector(p)) for p in points]
    for f in faces:
        bm.faces.new([made[i] for i in f])


def step(q, ch, place, w, h, z0, z1, slope=0.0):
    """A square plate on a plane, without the face that nobody sees."""
    a, b, c, d = w / 2, h / 2, max(0.02, w / 2 - slope), max(0.02, h / 2 - slope)
    points = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0), (-c, -d, z1), (c, -d, z1), (c, d, z1), (-c, d, z1)]
    quads(q, ch, place, points, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def bar(q, ch, x0, x1, y0, y1, z0, z1):
    """A plain closed box between these planes."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    q.loft(ch, FLAT, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])


def post(q, ch, y0, y1, x, z, r):
    """A square bar along the gun without its two ends, which sit in something else."""
    points = [(x + a * r, y, z + b * r) for y in (y0, y1) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    quads(q, ch, FLAT, points, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)])


def shining(points, level):
    LIGHT.extend((Vector(p), level) for p in points)


def dark():
    """Forgets all light, before a part is built."""
    global TREE
    LIGHT.clear()
    TREE = None


def level(spot):
    """How bright the light is at the point next to this one."""
    global TREE
    if TREE is None:
        TREE = KDTree(len(LIGHT))
        for i, (p, _) in enumerate(LIGHT):
            TREE.insert(p, i)
        TREE.balance()
    return LIGHT[TREE.find(spot)[1]][1]


def lamp(q, place, w, h, z0, z1, level):
    """A square of light on a plane."""
    step(q, "Glow", place, w, h, z0, z1)
    shining([place @ V(x * w / 2, y * h / 2, z) for x in (-1, 1) for y in (-1, 1) for z in (z0, z1)], level)


def beam(q, a, b, r, start=1.0, end=0.55):
    """A square beam of light from a to b, darker at its far end."""
    a, b = Vector(a), Vector(b)
    f = along(a, b)
    long, rings = (b - a).length, []
    for t, k in ((0, start), (1, end)):
        ring_ = [(x * r, y * r, t * long) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rings.append(ring_)
        shining([f @ Vector(p) for p in ring_], k)
    q.loft("Glow", f, rings)


def sides(place, size):
    """The six faces of a box: its name, a plane on it that looks out, and how wide and high it is there."""
    found = {}
    for i, name in enumerate("xyz"):
        for s in (1, -1):
            j, k = (i + 1) % 3, (i + 2) % 3
            out, u, v = Vector(), Vector(), Vector()
            out[i], u[j], v[k] = s, s, 1
            plane = frame(out * size[i] / 2, u, v)
            found[name if s > 0 else "-" + name] = (place @ plane, size[j], size[k])
    return found


def stud(q, plane, x, y, z, r=0.17):
    """A square rivet."""
    step(q, "Detail", plane @ Matrix.Translation((x, y, 0)), r * 2, r * 2, z - 0.05, z + r * 0.8, r * 0.35)


def crate(q, place, size, rim=0.12, ch="Primary", skip=(), lift=None, core_="Accent"):
    """The cube that everything is made of: gold inside, with a black plate on each face, so a thin gold edge shows all around."""
    lift = lift or min(0.16, min(size) * 0.075)
    core = [s - 2 * lift for s in size]
    a, b, c = (s / 2 for s in core)
    points = [(x, y, z) for z in (-c, c) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    quads(q, core_, place, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for name, (plane, w, h) in sides(place, core).items():
        if name not in skip:
            step(q, ch, plane, w - rim, h - rim, 0, lift, lift * 0.4)
    return sides(place, size)


def ring_of(q, ch, y, inner, outer, thick, spot=(0, 0)):
    """A square ring around the long axis."""
    rings = []
    for r, dy in ((inner, 0), (outer, 0), (outer, thick), (inner, thick), (inner, 0)):
        rings.append([(spot[0] + x * r, y + dy, spot[1] + z * r) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    q.loft(ch, FLAT, rings[:-1], caps=False)


def flank(x, y, z, s):
    """A plane that looks out to one side."""
    return frame((x, y, z), (0, s, 0), (0, 0, 1))


def loop4(q, ch, place, outer, inner, z0, z1):
    """A square frame that lies on a plane, without the side that nobody sees."""
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    points = [(x * r / 2, y * r / 2, z) for r, z in ((outer, z0), (outer, z1), (inner, z1), (inner, z0)) for x, y in corners]
    quads(q, ch, place, points, [(b * 4 + i, b * 4 + (i + 1) % 4, b * 4 + 4 + (i + 1) % 4, b * 4 + 4 + i) for b in range(3) for i in range(4)])


def hoop4(q, ch, y0, y1, wide, high, t):
    """A closed square ring around the long axis: its outer half width and half height, and how thick it is."""
    rings = []
    for d, y in ((t, y0), (0, y0), (0, y1), (t, y1)):
        rings.append([(x * (wide - d), y, z * (high - d)) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    q.loft(ch, FLAT, rings, caps=False)


def trimmed(q, y0, y1, wide, high, t):
    """A black square ring with a thin gold line along both of its outer edges."""
    hoop4(q, "Primary", y0, y1, wide - 0.1, high - 0.1, t - 0.1)
    hoop4(q, "Accent", y0 - 0.1, y1 + 0.1, wide, high, 0.17)
    hoop4(q, "Primary", y0 + 0.05, y1 - 0.05, wide + 0.15, high + 0.15, 0.3)


def block(q, place, size, ch="Primary", skip=(), lift=0.12):
    """A calm black block: a dark seam runs around it instead of a gold edge."""
    return crate(q, place, size, 0.1, ch, skip, lift, "Hardware")


def solid(q, place, a, level):
    """A whole cube of light."""
    a /= 2
    points = [(x, y, z) for z in (-a, a) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))]
    quads(q, "Glow", place, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    shining([place @ Vector(p) for p in points], level)


# ---------------------------------------------------------------- the rails


# The pieces of each rail along the gun. Between them the rail is gone.
RAILS = {1: ((-4.9, 4.1), (9.5, 15.0), (19.7, 23.9)), -1: ((-4.9, 8.4), (13.5, 23.9))}
CLAMPS = ((3.25, 2.0, 2.75, 0.7), (14.25, 1.95, 2.6, 0.7), (20.7, 1.85, 2.45, 0.65))
HIGH = 2.85  # how far the saddle reaches up and down
# What came out of the gaps: on which rail, where it hangs, how big it is, how far it is turned, and where its beam starts.
GONE = (
    (1, (1.2, 7.3, 2.85), 3.4, (6, -4, 9), (0, 6.9, 1.5)),
    (-1, (-1.2, 11.35, 2.97), 3.15, (-7, 5, -10), (0, 11.0, 1.5)),
    (1, (1.1, 17.75, 3.05), 3.0, (8, 6, 12), (0, 17.4, 1.5)),
)
# Smaller ones that went farther. They stay plain black.
FAR_OUT = (
    (1, (-2.2, 9.6, 3.75), 1.5, 14, (-0.2, 8.0, 3.1)),
    (-1, (2.0, 13.3, 3.7), 1.4, 17, (0.2, 11.9, 3.1)),
    (1, (-1.9, 19.4, 3.75), 1.25, 20, (-0.2, 18.1, 3.1)),
)


def thick(y):
    """How far the armor of a rail reaches from the middle: heavy at the root and slim at the muzzle."""
    return 2.4 - 0.024 * max(0, y)


def segment(q, small, s, y0, y1):
    """One piece of a rail: a black conductor with a line of light, and armor on its back."""
    flip = lambda z0, z1: sorted((s * z0, s * z1))
    bar(q, "Hardware", -1.0, 1.0, y0, y1, *flip(0.85, 1.6))
    a, b = max(y0 + 0.5, 2.2), y1 - 0.5
    for x in (-1, 1):
        lamp(q, flank(x, (a + b) / 2, s * 1.16, x), b - a, 0.24, -0.05, 0.1, 0.56)
        # The one gold line of the rail: the edge that its armor stands on.
        bar(q, "Accent", x * 1.3, x * 1.52, y0 + 0.1, y1 - 0.1, *flip(1.42, 1.56))
    y = a + 0.35
    while y < b - 0.4:
        step(q if y < 21 else small, "Detail", frame((0, y, s * 0.86), X, (0, -s, 0)), 1.5, 0.8, 0, 0.17, 0.06)
        y += 1.7
    # The armor, in blocks of about three studs with a dark seam between them.
    n = max(1, round((y1 - y0) / 3.1))
    for i in range(n):
        c0, c1 = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        c = (c0 + c1) / 2
        high = thick(c)
        faces = block(q, at(0, c, s * (1.5 + high) / 2), (2.8, c1 - c0 - 0.06, high - 1.5), "Primary", ("-z",) if s > 0 else ("z",))
        if -2.2 < c < 1.8 or any(abs(c - k[0]) < 0.7 for k in CLAMPS):
            continue
        plane, w, h = faces["z" if s > 0 else "-z"]
        long = max(w, h)
        turned_ = plane if h >= w else plane @ Matrix.Rotation(math.pi / 2, 4, "Z")
        if i % 2:
            step(q, "Detail", turned_, 1.3, long * 0.6, -0.02, 0.14, 0.05)
            for k in range(3):
                step(q, "Hardware", turned_ @ Matrix.Translation((0, (k - 1) * long * 0.19, 0)), 1.0, long * 0.1, 0.1, 0.24)
        else:
            step(q, "Secondary", turned_, 1.7, long * 0.62, -0.02, 0.2, 0.08)
            step(small, "Hardware", turned_, 0.9, long * 0.3, 0.15, 0.3, 0.05)
        for u in (-1.12, 1.12):
            for v in (-0.38, 0.38):
                stud(small, turned_, u, v * long, 0, 0.13)
        for x in (-1, 1):
            f = flank(x * 1.4, c, s * (1.55 + high) / 2, x)
            step(q, "Secondary", f, (c1 - c0) * 0.62, (high - 1.5) * 0.55, -0.02, 0.15, 0.05)
            for v in (-0.41, 0.41):
                stud(small, f, v * (c1 - c0), 0, 0, 0.12)
            for v in (-0.18, 0, 0.18):
                step(small, "Hardware", f @ Matrix.Translation((v * (c1 - c0), 0, 0)), 0.16, (high - 1.5) * 0.36, 0.1, 0.2)


def broken(q, small, s, y, d):
    """The end of a rail where the next piece broke off: a gold collar, a dark throat, and light deep inside. `d` looks into the gap."""
    high = thick(y) + 0.12
    m, half = (0.75 + high) / 2, (high - 0.75) / 2
    rings = []
    for r, k in ((0.26, y - d * 0.2), (0, y - d * 0.2), (0, y + d * 0.14), (0.26, y + d * 0.14)):
        ring_ = [(x * (1.56 - r), k, s * m + z * (half - r)) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        rings.append(ring_ if d > 0 else ring_[::-1])
    q.loft("Accent", FLAT, rings, caps=False)
    f = frame((0, y, s * m), (-d, 0, 0), (0, 0, 1))
    step(q, "Hardware", f, 2.5, half * 2 - 0.7, -0.05, 0.05)
    for w, h, z, much in ((1.9, 0.62, 0.62, 0.5), (1.5, 0.42, 0.95, 0.72), (1.05, 0.24, 1.0, 1.0)):
        lamp(q, f, w, (half * 2 - 0.7) * h * 1.3, 0.0, 0.02 + 0.12 * (1 + (0.62, 0.95, 1.0).index(z)), much)
    # What is left of the rail in there: a few stumps, one longer than the next.
    for x, z, long, r in ((-1.0, 0.42, 0.7, 0.3), (0.95, -0.3, 0.5, 0.27), (0.5, 0.5, 0.35, 0.22)):
        block(small, at(x * d, y + d * long / 2, s * (m + z * half)), (2 * r, long, 2 * r), lift=0.05)


def rail(q, small, s):
    for y0, y1 in RAILS[s]:
        segment(q, small, s, y0, y1)
        if y0 > 0:
            broken(q, small, s, y0, -1)
        if y1 < 22:
            broken(q, small, s, y1, 1)
    # The light that runs on where the rail is gone.
    for (_, y0), (y1, _) in zip(RAILS[s], RAILS[s][1:]):
        beam(q, (0, y0, s * 1.5), (0, y1, s * 1.5), 0.3, 0.95, 0.95)
        for y in (y0 + 0.75, y1 - 0.75):
            beam(small, (0, y - 0.1, s * 1.5), (0, y + 0.1, s * 1.5), 0.46, 0.6, 0.6)
    for side, spot, size, turn, root in GONE:
        if side != s:
            continue
        drift(q, small, s, spot, size, turn, root)
    for side, spot, size, turn, root in FAR_OUT:
        if side != s:
            continue
        x, y, z = spot
        faces = block(q, at(x, y, s * z, (turn * s, turn * 0.7, turn)), (size,) * 3, lift=0.09)
        beam(q, (root[0], root[1], s * root[2]), (x, y, s * z), 0.3, 0.7, 0.45)
        for plane, w, _ in faces.values():
            step(small, "Secondary", plane, w * 0.5, w * 0.5, -0.02, 0.1, 0.03)


def drift(q, small, s, spot, size, turn, root):
    """A big piece of the rail that floats away, on a thick beam of light."""
    x, y, z = spot
    faces = crate(q, at(x, y, s * z, tuple(k * s for k in turn)), (size,) * 3, 0.17, "Primary", (), 0.2)
    beam(q, (root[0], root[1], s * root[2]), (x, y, s * z), 0.55, 1.0, 0.6)
    beam(small, (root[0], root[1], s * (root[2] - 0.1)), (root[0], root[1], s * (root[2] + 0.12)), 0.85, 0.5, 0.5)
    inner, outer = ("-z", "z") if s > 0 else ("z", "-z")
    for name, (plane, w, h) in faces.items():
        if name == inner:
            # The side that it broke off with still glows.
            loop4(q, "Accent", plane, w * 0.72, w * 0.56, -0.02, 0.14)
            lamp(q, plane, w * 0.56, w * 0.56, -0.02, 0.07, 0.6)
            continue
        if name[-1] == "y":
            step(q, "Secondary", plane, w * 0.6, h * 0.6, -0.02, 0.18, 0.08)
            step(small, "Hardware", plane, w * 0.36, h * 0.36, 0.12, 0.3, 0.05)
        elif name == outer:
            for k in range(4):
                a, b = k % 2 - 0.5, k // 2 - 0.5
                step(q, "Secondary" if k in (0, 3) else "Primary", plane @ Matrix.Translation((a * w * 0.4, b * h * 0.4, 0)), w * 0.36, h * 0.36, -0.02, (0.2, 0.32, 0.26, 0.14)[k], 0.06)
        else:
            # A square eye on both flanks, as on the great cube.
            step(q, "Secondary", plane, w * 0.62, h * 0.62, -0.02, 0.16, 0.06)
            step(q, "Hardware", plane, w * 0.38, h * 0.38, 0.1, 0.24, 0.04)
            lamp(q, plane, w * 0.2, h * 0.2, 0.2, 0.32, 0.85)
        for i in (-1, 1):
            for j in (-1, 1):
                stud(small, plane, i * w * 0.39, j * h * 0.39, 0, 0.15)


def clamp(q, small, y, wide, high, t):
    """A closed square frame around both rails, with a lock of light on each flank."""
    trimmed(q, y - 0.5, y + 0.5, wide, high, t)
    for x in (-1, 1):
        f = flank(x * (wide + 0.15), y, 0, x)
        step(q, "Accent", f, 1.3, 1.3, -0.3, 0.17, 0.03)
        step(q, "Hardware", f, 1.12, 1.12, 0.1, 0.33, 0.06)
        lamp(q, f, 0.6, 0.6, 0.28, 0.46, 0.95)
        for s in (1, -1):
            bar(q, "Hardware", x * 1.3, x * (wide - t + 0.1), y - 0.3, y + 0.3, s * 1.65, s * 2.15)
            stud(small, flank(x * (wide + 0.15), y, s * (high - 0.35), x), 0, 0, 0, 0.17)
            stud(small, flank(x * (wide + 0.15), y, s * 1.2, x), 0, 0, 0, 0.17)
    for s in (1, -1):
        f = frame((0, y, s * (high + 0.15)), (s, 0, 0), Y)
        step(q, "Secondary", f, wide * 1.1, 0.42, -0.05, 0.16, 0.05)
        for x in (-1, 1):
            stud(small, f, x * (wide - 0.35), 0, 0, 0.17)


def muzzle(q, small):
    """The mouth: a cube of light held between the two tips."""
    for s in (1, -1):
        high = thick(23.5) + 0.1
        m, half = (0.8 + high) / 2, (high - 0.8) / 2
        bar(q, "Accent", -1.5, 1.5, 22.9, 23.3, s * 0.78, s * high)
        bar(q, "Primary", -1.36, 1.36, 23.2, 24.0, s * 0.7, s * (high - 0.12))
        f = frame((0, 23.95, s * m), (-1, 0, 0), (0, 0, 1))
        step(small, "Secondary", f, 1.9, half * 1.1, 0, 0.17, 0.06)
        bar(q, "Hardware", -0.75, 0.75, 21.8, 22.8, s * 0.62, s * 0.95)
        beam(q, (0, 22.6, s * 0.72), (0, 22.6, s * 0.3), 0.16, 0.7, 0.9)
        for x in (-1, 1):
            step(q, "Secondary", flank(x * 1.36, 23.6, s * m, x), 0.5, half * 1.1, -0.02, 0.12, 0.04)
    solid(q, at(0, 22.6, 0, (45, 0, 45)), 0.75, 1.0)


# ---------------------------------------------------------------- the bearing


def saddle(q, small):
    """The black frame that both rails run through. It carries the round bearing on both sides."""
    trimmed(q, -1.55, 1.55, 2.37, HIGH - 0.15, 0.7)
    spun(q, "Hardware", (-2.4, 0, 0), (2.4, 0, 0), [(0, 0.62), (1, 0.62)], 8)
    for s in (1, -1):
        f = frame((0, 0, s * HIGH), (s, 0, 0), Y)
        step(q, "Secondary", f, 3.4, 2.0, -0.02, 0.2, 0.1)
        step(q, "Accent", f, 2.0, 1.1, 0.1, 0.3, 0.03)
        step(q, "Hardware", f, 1.8, 0.9, 0.2, 0.4, 0.05)
        for x in (-1, 1):
            step(q, "Gold", f @ Matrix.Translation((x * 0.45, 0, 0)), 0.34, 0.5, 0.35, 0.5, 0.05)
            for y in (-0.72, 0.72):
                stud(small, f, x * 1.4, y, 0.18, 0.17)
            bar(q, "Hardware", x * 1.3, x * 1.75, -1.1, 1.1, s * 1.6, s * 2.35)
    for x in (-1, 1):
        for y in (-1.15, 1.15):
            for s in (1, -1):
                stud(small, flank(x * 2.52, y, s * (HIGH - 0.45), x), 0, 0, 0, 0.19)
        out = lambda d, x=x: (x * d, 0, 0)
        spun(q, "Primary", out(2.4), out(3.1), [(0, 2.3), (0.7, 2.3), (1, 2.12)], 8)
        spun(q, "Accent", out(3.0), out(3.5), [(0, 2.05), (0.75, 2.05), (1, 1.95)], 14)
        spun(q, "Hardware", out(3.2), out(4.55), [(0, 1.88), (0.85, 1.88), (1, 1.66)], 14)
        spun(q, "Gold", out(4.35), out(4.66), [(0, 1.4), (1, 1.34)], 14)
        spun(q, "Hardware", out(4.5), out(4.8), [(0, 1.16), (1, 1.06)], 14)
        f = flank(x * 4.76, 0, 0, x) @ Matrix.Rotation(math.pi / 4, 4, "Z")
        step(q, "Gold", f, 1.0, 1.0, 0, 0.12, 0.03)
        lamp(q, f, 0.66, 0.66, 0.08, 0.24, 1.0)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            stud(small, flank(x * 4.5, math.cos(a) * 1.66, math.sin(a) * 1.66, x), 0, 0, 0, 0.16)
        for i in range(24):
            a = TAU * i / 24
            c = V(0, math.cos(a), math.sin(a))
            step(small, "Detail", frame(V(x * 3.95, 0, 0) + c * 1.92, X, c.cross(V(1, 0, 0))), 0.5, 0.2, -0.05, 0.14)


# ---------------------------------------------------------------- the great cube


SPAN = 7.07  # how long one edge of its frame is
WIDE = 1.16  # how much wider than that it is across the gun


def heart_place():
    """It stands on an edge, so that both flanks of the gun show a whole face of it as a diamond."""
    return Matrix.Translation(HEART) @ Matrix.Rotation(math.pi / 4, 4, "X")


def window(q, small, plane, w, h):
    """A face of the great cube: square rings that turn a little further and shine a little brighter toward the middle, like a shaft
    that leads somewhere else."""
    turn, much = math.radians(13), (0.4, 0.5, 0.62, 0.76, 0.9)
    share = 1 / (math.cos(turn) + math.sin(turn))
    stretch = plane @ Matrix.Diagonal((w / h, 1, 1, 1))
    size, a = h * 0.93, 0.0
    for k, light_ in enumerate(much):
        place = stretch @ Matrix.Rotation(a, 4, "Z")
        bar_ = size * (0.085 if k else 0.07)
        loop4(q, "Hardware" if k % 2 == 0 else "Gold", place, size, size - 2 * bar_, -0.05, 0.27 + 0.04 * k)
        size -= 2 * bar_
        lamp(q, place, size, size, -0.05, 0.05 + 0.04 * k, light_)
        size *= share
        a += turn
    lamp(q, stretch @ Matrix.Rotation(a, 4, "Z"), size * 0.72, size * 0.72, 0.1, 0.42, 1.0)
    # Small steel teeth on the outer ring.
    for k in range(4):
        edge = plane @ Matrix.Rotation(k * math.pi / 2, 4, "Z")
        for t in (-0.3, -0.1, 0.1, 0.3):
            far = (w if k % 2 == 0 else h) * 0.43
            step(small, "Detail", edge @ Matrix.Translation((far, t * (h if k % 2 == 0 else w), 0)), 0.2, 0.42, 0.35, 0.5, 0.04)


def heart(q, small):
    """A cube of light, higher than the whole gun, in a black frame with gold ridges."""
    place = heart_place()
    corner_ = 1.3
    h = SPAN / 2 - corner_ / 2
    size = V(2 * h * WIDE - 0.75, 2 * h - 0.75, 2 * h - 0.75)
    half = V(h * WIDE, h, h)
    points = [place @ V(x * size.x / 2, y * size.y / 2, z * size.z / 2) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    quads(q, "Glow", FLAT, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    shining(points, 0.3)
    for plane, u, v in sides(place, size).values():
        if u > v:
            window(q, small, plane, u, v)
        else:
            window(q, small, plane @ Matrix.Rotation(math.pi / 2, 4, "Z"), v, u)
    for i in range(3):
        for u in (-1, 1):
            for v in (-1, 1):
                # One beam along each edge, black with a gold line on its ridge.
                along_, out, c = V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)
                along_[i], out[(i + 1) % 3], out[(i + 2) % 3] = 1, u, v
                c[(i + 1) % 3], c[(i + 2) % 3] = u * half[(i + 1) % 3], v * half[(i + 2) % 3]
                out.normalize()
                side = along_.cross(out)
                end = half[i] - 0.4
                for ch, r0, r1, t0, t1 in (("Primary", 0.66, 0.36, -0.62, 0.22), ("Gold", 0.15, 0.12, 0.1, 0.34)):
                    points = [tuple(c + side * a_ + out * b + along_ * z) for z in (-end, end) for a_, b in ((-r0, t0), (r0, t0), (r1, t1), (-r1, t1))]
                    quads(q, ch, place, points, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)])
                # Small plates on both slopes of the beam, with a rivet between them.
                for k in (-1, 1):
                    n = (side * k * 0.942 + out * 0.336).normalized()
                    for t in (-0.62, -0.21, 0.21, 0.62):
                        step(small, "Secondary", place @ face(c + side * k * 0.51 - out * 0.2 + along_ * end * t, along_, n.cross(along_), n), end * 0.3, 0.5, -0.02, 0.1, 0.04)
                    for t in (-0.41, 0, 0.41):
                        stud(small, place @ face(c + side * k * 0.51 - out * 0.2 + along_ * end * t, along_, n.cross(along_), n), 0, 0, 0, 0.13)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                inner = ("-x" if x > 0 else "x", "-y" if y > 0 else "y", "-z" if z > 0 else "z")
                faces = crate(q, place @ Matrix.Translation(V(x * half.x, y * half.y, z * half.z)), (corner_,) * 3, 0.1, "Primary", inner, 0.1)
                for name, (plane, w, _) in faces.items():
                    if name not in inner:
                        step(small, "Secondary", plane, w * 0.5, w * 0.5, -0.02, 0.12, 0.04)


def socket(q, small, d):
    """What grips a corner of the great cube: a square block with a gold edge, toward the rails (`d` 1) or toward the cells (-1)."""
    y = HEART.y + d * 3.95
    lo, hi = sorted((y, y + d * 1.75))
    bar(q, "Hardware", -1.5, 1.5, lo, hi, -1.5, 1.5)
    a, b = sorted((y - d * 0.2, y + d * 1.4))
    trimmed(q, a, b, 1.75, 1.75, 0.5)
    m = (a + b) / 2
    for i in range(4):
        e, t = across(TAU * i / 4)
        f = face(e * 1.9 + yv(m), t, Y, e)
        step(q, "Secondary", f, 1.7, 0.66, -0.02, 0.16, 0.05)
        step(q, "Gold", f, 0.5, 0.5, 0.1, 0.3, 0.05)
        for u in (-1.35, 1.35):
            stud(small, f, u, 0, 0, 0.17)
        for u in (-0.7, 0.7):
            step(small, "Hardware", f @ Matrix.Translation((u, 0, 0)), 0.4, 0.36, 0.1, 0.24, 0.03)


def roots(q):
    """Where the rails grow out of the front socket, and the mouth of light between them."""
    y = HEART.y + 5.5
    f = frame((0, y, 0), (-1, 0, 0), (0, 0, 1))
    step(q, "Gold", f, 1.9, 1.5, -0.05, 0.14, 0.05)
    lamp(q, f, 1.4, 1.0, 0.1, 0.22, 0.6)
    lamp(q, f, 0.8, 0.55, 0.1, 0.36, 1.0)


# ---------------------------------------------------------------- the cells


def cells(q, small):
    """Four square capacitor cells around a ribbed spine. Each breaks off at another length, and its end hangs behind it on light."""
    bar(q, "Hardware", -0.95, 0.95, -23.0, -15.6, -0.95, 0.95)
    # The plate that carries them.
    bar(q, "Hardware", -2.4, 2.4, -16.25, -15.6, -2.4, 2.4)
    trimmed(q, -16.36, -15.52, 2.75, 2.75, 0.5)
    for i in range(4):
        ring_of(small, "Detail", -18.0 - i * 1.35, 0.9, 1.12, 0.45)
    for i, (x, z, one, end) in enumerate(((1, 1, 1.25, 1.55), (-1, 1, 1.0, 1.35), (-1, -1, 1.3, 1.45), (1, -1, 0.95, 1.6))):
        cx, cz = x * 1.6, z * 1.6
        y = -16.35
        for k, long in enumerate((0.55, one, 0.6, one, 0.85)):
            y0, y1 = y - long, y
            y = y0
            if k % 2:
                post(q, "Glow", y0 - 0.1, y1 + 0.1, cx, cz, 0.8)
                shining([(cx + a * 0.8, b, cz + c * 0.8) for a in (-1, 1) for b in (y0 - 0.1, y1 + 0.1) for c in (-1, 1)], 0.62 if k == 1 else 0.45)
                for a in (-1, 1):
                    for c in (-1, 1):
                        if (a, c) == (-x, -z):
                            continue
                        post(q, "Hardware", y0 - 0.05, y1 + 0.05, cx + a * 0.8, cz + c * 0.8, 0.24)
                ym = (y0 + y1) / 2
                ring_of(q, "Accent", ym - 0.12, 0.7, 0.98, 0.24, (cx, cz))
                continue
            if k == 2:
                bar(q, "Primary", cx - 1.15, cx + 1.15, y0, y1, cz - 1.15, cz + 1.15)
                continue
            faces = block(q, at(cx, (y0 + y1) / 2, cz), (2.4, long, 2.4))
            for name in ("x" if x > 0 else "-x", "z" if z > 0 else "-z"):
                plane, w, h = faces[name]
                step(q if k else small, "Secondary", plane, *((w * 0.5, h * 0.66) if w < h else (w * 0.66, h * 0.5)), -0.02, 0.15, 0.04)
                for t in (-1, 1):
                    stud(small, plane, 0 if w < h else t * w * 0.42, t * h * 0.42 if w < h else 0, 0, 0.13)
        # The end that came off.
        f = frame((cx, y, cz), X, (0, 0, 1))
        loop4(q, "Accent", f, 2.2, 1.8, -0.1, 0.16)
        for size, high, much in ((1.8, 0.06, 0.45), (0.9, 0.24, 0.95)):
            lamp(q, f, size, size, -0.1, high, much)
        far = max(-24.0 + end / 2 + 0.1, y - 0.75 - end / 2)
        beam(q, (cx, y, cz), (cx, far, cz), 0.36, 0.95, 0.7)
        faces = crate(q, at(cx + x * 0.2, far, cz + z * 0.25, (0, 10 * x * z, 0)), (end * 1.25, end, end * 1.25), 0.13, "Primary", (), 0.12)
        for name in ("-y", "x" if x > 0 else "-x", "z" if z > 0 else "-z"):
            plane, w, h = faces[name]
            step(q, "Secondary", plane, w * 0.5, h * 0.5, -0.02, 0.13, 0.04)
    # A hose with collars in each groove between two cells.
    for i in range(4):
        e, t = across(TAU * i / 4)
        pipe(q, "Hardware", [e * 1.5 + yv(-16.6), e * 1.95 + yv(-17.4), e * 1.95 + yv(-20.4), e * 1.0 + yv(-21.8)], 0.36, 6, 1)
        for y in (-17.6, -19.0, -20.3):
            q.loft("Accent", frame(e * 1.95 + yv(y - 0.18), t, e), [[(a * 0.5, b * 0.5, c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (-0.18, 0.18)])
        for y in (-22.4, -21.6):
            step(small, "Detail", face(e * 0.95 + yv(y), t, Y, e), 1.5, 0.34, -0.05, 0.2, 0.06)
        f = face(e * 2.9 + yv(-16.0), t, Y, e)
        for u in (-2.3, -1.15, 0, 1.15, 2.3):
            stud(small, f, u, 0, 0, 0.16)
    # The end of the spine: a square nozzle.
    ring_of(q, "Primary", -23.8, 0.56, 1.2, 0.95)
    ring_of(q, "Accent", -23.45, 0.8, 1.3, 0.17)
    lamp(q, frame((0, -23.0, 0), X, (0, 0, 1)), 1.2, 1.2, -0.1, 0.3, 1.0)


def shade(spot, _facing):
    """The color of the light: pale at its heart, a deeper blue farther out."""
    s = level(spot)
    return (s**5, s**1.6, s**0.9)


SHADES = {"Glow": shade}


def build():
    dark()
    b = Remake("ForbiddenRailgun2", (10, 48, 10), PAINTS, MESHES)
    b.main.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        rail(b.node(f"keeprail{s + 1}", soft=0), small, s)
    q = b.node("keepclamps", soft=0)
    for y, wide, high, t in CLAMPS:
        clamp(q, small, y, wide, high, t)
    muzzle(q, small)
    saddle(q, small)
    q = b.node("keepheart", soft=0)
    heart(q, small)
    for d in (1, -1):
        socket(q, small, d)
    roots(q)
    cells(b.node("keepcells", soft=0), small)
    for _, part, _, _ in b.nodes:
        part.trim_hidden = lambda: 0
    # One small stud of each color that the far model may make coarser. A mesh with nothing but kept pieces and ornaments would
    # keep the ornaments there, torn to shards.
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Hardware")):
        step(b.main, ch, frame((-1.2 + i * 0.6, -15.9, 0), X, (0, 0, 1)), 0.4, 0.4, -0.3, 0.1)
    return b
