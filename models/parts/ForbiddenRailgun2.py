"""Missing Pieces: a railgun that comes apart into black cubes with gold edges. They hang on beams of light over the gaps they left, and a cube of light burns in an open frame behind the hub.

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

SPIN = 105  # how far the cube of light is turned around the long axis
CUBE = Vector((0, -9.6, 0))  # the middle of the open frame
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


def crate(q, place, size, rim=0.12, ch="Primary", skip=(), lift=None):
    """The cube that everything is made of: gold inside, with a black plate on each face, so a thin gold edge shows all around."""
    lift = lift or min(0.16, min(size) * 0.075)
    core = [s - 2 * lift for s in size]
    a, b, c = (s / 2 for s in core)
    points = [(x, y, z) for z in (-c, c) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    quads(q, "Accent", place, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for name, (plane, w, h) in sides(place, core).items():
        if name not in skip:
            step(q, ch, plane, w - rim, h - rim, 0, lift, lift * 0.4)
    return sides(place, size)


def panel(q, small, face_, ch="Secondary", share=0.72):
    """A second plate on a face, with a gold edge and a rivet at each corner of the face."""
    plane, w, h = face_
    k = min(w, h) * (1 - share)
    step(q, "Accent", plane, w - k, h - k, -0.02, 0.12, 0.03)
    step(q, ch, plane, w - k - 0.22, h - k - 0.22, 0.1, 0.27, 0.05)
    for x in (-1, 1):
        for y in (-1, 1):
            stud(small, plane, x * (w / 2 - k / 2 - 0.3), y * (h / 2 - k / 2 - 0.3), 0.26, 0.15)


def slots(q, small, face_, count=3, share=0.62):
    """A vent: dark slots in a silver frame."""
    plane, w, h = face_
    w, h = w * share, h * share
    step(q, "Detail", plane, w, h, 0, 0.16, 0.05)
    long = w >= h
    for i in range(count):
        t = (i + 0.5) / count - 0.5
        spot = plane @ Matrix.Translation((0, t * h * 0.9, 0) if long else (t * w * 0.9, 0, 0))
        step(q, "Hardware", spot, *((w * 0.8, h * 0.5 / count) if long else (w * 0.5 / count, h * 0.8)), 0.1, 0.3)
    for x in (-1, 1):
        for y in (-1, 1):
            stud(small, plane, x * (w / 2 + 0.12), y * (h / 2 + 0.12), 0, 0.13)


def tiles(q, small, face_, seed=1):
    """A face that is about to break up as well: it is cut into smaller cubes, some higher than others, and one of them is gone."""
    plane, w, h = face_
    dice = random.Random(seed)
    nu, nv = max(2, round(w / 1.45)), max(2, round(h / 1.45))
    gone = dice.randrange(nu * nv)
    a, b = (w - 0.3) / nu, (h - 0.3) / nv
    for i in range(nu * nv):
        spot = plane @ Matrix.Translation(((i % nu + 0.5) * a - (w - 0.3) / 2, (i // nu + 0.5) * b - (h - 0.3) / 2, 0))
        if i == gone:
            step(q, "Gold", spot, a - 0.12, b - 0.12, 0, 0.13)
            lamp(q, spot, a - 0.4, b - 0.4, 0.05, 0.22, 0.9)
            continue
        high = dice.choice((0.13, 0.2, 0.28))
        step(q, "Secondary" if dice.random() < 0.45 else "Primary", spot, a - 0.14, b - 0.14, 0, high, 0.04)
        if dice.random() < 0.5:
            stud(small, spot, 0, 0, high - 0.02, 0.14)


def ring_of(q, ch, y, inner, outer, thick, spot=(0, 0)):
    """A square ring around the long axis."""
    rings = []
    for r, dy in ((inner, 0), (outer, 0), (outer, thick), (inner, thick), (inner, 0)):
        rings.append([(spot[0] + x * r, y + dy, spot[1] + z * r) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    q.loft(ch, FLAT, rings[:-1], caps=False)


def flank(x, y, z, s):
    """A plane that looks out to one side."""
    return frame((x, y, z), (0, s, 0), (0, 0, 1))


# ---------------------------------------------------------------- the rails


# The cubes of the armor: where along the gun, how far to the side, how high over the gap, their size, their turn, and what is on them.
ROOT = [
    (1.15, 0, 2.5, (3.9, 3.3, 1.5), 0, {"x": "slots", "-x": "slots"}),
    (0.45, 0, 3.92, (3.9, 1.9, 1.3), 0, {"z": "panel"}),
]
TIP = [
    (21.5, 0, 2.6, (2.5, 1.6, 1.7), 0, {"x": "slots", "-x": "slots", "z": "panel"}),
    (22.85, 0, 2.25, (1.9, 1.0, 1.0), 0, {}),
]
TOP = [
    (4.9, 0, 3.05, (3.4, 2.7, 2.6), 0, {"z": "tiles", "-x": "panel", "x": "panel"}),
    (9.25, 0, 3.4, (3.2, 2.9, 2.4), 0, {"z": "panel", "x": "slots", "-x": "slots"}),
    (11.65, 0, 2.95, (2.3, 1.3, 1.5), 0, {}),
    (15.7, 0.15, 3.28, (2.4, 2.4, 2.4), 10, {"z": "panel", "x": "panel", "-x": "panel"}),
    (18.05, 0, 3.15, (2.6, 1.5, 1.7), 0, {"z": "slots"}),
]
LOW = [
    (4.35, 0, 2.8, (3.3, 1.6, 2.1), 0, {"z": "slots"}),
    (9.45, -0.15, 3.2, (2.7, 2.7, 2.7), -9, {"z": "panel", "x": "panel", "-x": "panel"}),
    (11.75, 0, 3.0, (2.7, 1.3, 1.6), 0, {}),
    (15.75, 0, 3.35, (3.0, 3.0, 2.2), 0, {"z": "tiles", "x": "slots", "-x": "slots"}),
    (18.1, 0, 2.95, (2.2, 1.3, 1.4), 0, {}),
]
# The rail itself, in pieces: one of them is missing on each rail.
BEDS = {1: ((-2.0, 14.2), (17.3, 23.9)), -1: ((-2.0, 7.95), (11.0, 23.9))}
# Cubes that hang farther out, each on a beam of light: where, how big, how far turned, and where its beam starts.
FAR_OUT = {
    1: [((-0.9, 2.45, 4.15), 1.35, 9, (-0.9, 2.2, 3.0)), ((2.95, 11.5, 3.6), 1.35, 16, (0.9, 11.6, 3.0)), ((-3.0, 15.9, 2.0), 1.4, 18, (-0.9, 15.7, 3.0)), ((0.9, 18.9, 4.45), 0.85, 22, (0.5, 18.2, 3.6))],
    -1: [((0.9, 2.5, 4.15), 1.35, 9, (0.9, 2.2, 3.0)), ((-0.8, 5.85, 3.65), 1.1, 14, (-0.6, 5.0, 2.9)), ((3.05, 9.2, 2.2), 1.35, 18, (0.9, 9.5, 3.0)), ((-2.85, 11.7, 3.7), 1.25, 20, (-0.9, 11.8, 3.0))],
}


def rail(q, small, s):
    flip = Matrix.Diagonal((1, 1, s, 1))
    up = "z" if s > 0 else "-z"

    def put(x, y, z, turn=(0, 0, 0)):
        return at(x, y, s * z, turn)

    # The bed: a black conductor with a line of light on both flanks and silver teeth at the gap.
    for y0, y1 in BEDS[s]:
        bar(q, "Hardware", -1.15, 1.15, y0, y1, s * 0.95, s * 1.8)
        a = max(y0 + 0.7, 2.6)
        b = y1 - 0.7
        for x in (-1, 1):
            lamp(q, flank(x * 1.15, (a + b) / 2, s * 1.4, x), b - a, 0.26, -0.05, 0.1, 0.62)
        y = a + 0.1
        while y < b - 0.8 and y < 20.4:
            step(q, "Detail", frame((0, y + 0.35, s * 0.96), X, (0, -s, 0)), 1.5, 0.95, 0, 0.22, 0.06)
            y += 1.95
        for y in (y0, y1):
            if 3 < y < 22:
                # Where the next piece broke off: a gold rim, and light in the broken end.
                d = 0.28 if y == y0 else -0.28
                bar(q, "Accent", -1.3, 1.3, y - d * 0.1, y + d, s * 0.82, s * 1.93)
                f = frame((0, y - d * 0.1, s * 1.38), (1 if d > 0 else -1, 0, 0), (0, 0, 1))
                lamp(q, f, 1.9, 0.62, -0.02, 0.16, 0.9)
                d = d / 0.28
                for a, b, r in ((-0.95, 1.6, 0.34), (0.85, 1.12, 0.3), (0.3, 1.75, 0.24), (-0.4, 0.98, 0.2)):
                    crate(small, at(a * d, y - d * (r + 0.05), s * b), (2 * r,) * 3, 0.06)
    # The light that runs through the rail: it is all that is left where a piece is missing.
    beam(q, (0, 2.0, s * 1.38), (0, 23.0, s * 1.38), 0.28, 0.85, 0.85)
    for y0, y1 in ((2.4, 13.6), (17.9, 20.6)) if s > 0 else ((2.4, 7.3), (11.7, 20.6)):
        bar(q, "Glow", -0.75, 0.75, y0, y1, s * 1.7, s * 2.05)
        shining([(x, y0 + (y1 - y0) * k / 12, s * 1.9) for x in (-0.75, 0.75) for k in range(13)], 0.66)

    for y, x, z, size, turn, on in ROOT + (TOP if s > 0 else LOW) + TIP:
        lifted = bool(turn)
        faces = crate(q, put(x, y, z, (turn * s, turn * 0.8, turn * 1.2)), size, skip=() if lifted else ("z",) if s < 0 else ("-z",))
        for name, what in on.items():
            face_ = faces[up if name == "z" else name]
            if what == "panel":
                panel(q, small, face_)
            elif what == "slots":
                slots(q, small, face_)
            else:
                tiles(q, small, face_, int(y * 10) + s)
        for name in ("x", "-x", up):
            if name not in on and not (name == up and "z" in on):
                plane, w, h = faces[name]
                for i in (-1, 1) if min(w, h) > 1.2 else ():
                    for j in (-1, 1):
                        stud(small, plane, i * (w / 2 - 0.36), j * (h / 2 - 0.36), 0, 0.12)
        if lifted:
            for x1 in (-0.6, 0.6):
                beam(q, (x1, y, s * 1.4), (x1 + x, y, s * (z - size[2] / 2 + 0.2)), 0.2, 0.85, 0.55)
        elif z - size[2] / 2 > 2.0:
            # It hangs over the bed, on light.
            for t in (-0.5, 0.5) if size[1] > 2 else (0,):
                spot_ = put(x, y + t * size[1] * 0.52, 0)
                w, d = size[0] * 0.3, size[1] * (0.17 if size[1] > 2 else 0.28)
                points = [(a * w, b * d, s * c) for c in (1.75, z - size[2] / 2 + 0.05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                order = [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
                quads(q, "Glow", spot_, points, order if s > 0 else [f[::-1] for f in order])
                shining([spot_ @ Vector(p) for p in points], 0.72)
        elif y > 3:
            # A shoe on each side that bolts the cube to the bed.
            for x1 in (-1, 1):
                bar(small, "Hardware", x1 * 1.0, x1 * 1.5, y - 0.4, y + 0.4, s * 1.55, s * (z - size[2] / 2 + 0.3))
    for spot, size, turn, root in FAR_OUT[s]:
        x, y, z = spot
        faces = crate(q, put(x, y, z, (turn * s, turn * 0.7, turn)), (size,) * 3)
        beam(q, flip @ Vector(root), flip @ Vector(spot), 0.17, 0.85, 0.5)
        for plane, w, _ in faces.values():
            step(small, "Secondary", plane, w * 0.45, w * 0.45, -0.02, 0.1, 0.03)
    # Pipes along both flanks, clipped to the bed. They are torn off where the piece is missing.
    for y0, y1 in BEDS[s]:
        a, b = max(y0 + 0.4, 2.3), min(y1 - 0.4, 20.8)
        for x in (-1, 1):
            pipe(q, "Gold", [(x * 1.42, a, s * 1.0), (x * 1.42, b, s * 1.0)], 0.16, 4, 1)
            y = a + 0.8
            while y < b - 0.2:
                bar(small, "Hardware", x * 1.0, x * 1.7, y, y + 0.36, s * 0.76, s * 1.24)
                y += 2.0


def hoop4(q, ch, y0, y1, wide, high, t):
    """A closed square ring around the long axis: its outer half width and half height, and how thick it is."""
    rings = []
    for d, y in ((t, y0), (0, y0), (0, y1), (t, y1)):
        rings.append([(x * (wide - d), y, z * (high - d)) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    q.loft(ch, FLAT, rings, caps=False)


def clamp(q, small, y, wide, high, t):
    """A closed square frame around both rails, with a lock of light on each flank."""
    half = 0.5
    hoop4(q, "Accent", y - half, y + half, wide, high, t)
    hoop4(q, "Primary", y - half * 0.76, y + half * 0.76, wide + 0.13, high + 0.13, t)
    hoop4(q, "Primary", y - half - 0.12, y + half + 0.12, wide - 0.12, high - 0.12, t - 0.24)
    for x in (-1, 1):
        f = flank(x * (wide + 0.13), y, 0, x)
        step(q, "Accent", f, 1.4, 1.4, -0.3, 0.2, 0.03)
        step(q, "Primary", f, 1.3, 1.3, 0.1, 0.34, 0.06)
        lamp(q, f, 0.7, 0.7, 0.3, 0.46, 0.95)
        for s in (1, -1):
            bar(small, "Detail", x * 1.0, x * (wide - 0.2), y - 0.3, y + 0.3, s * 1.05, s * 1.62)
            stud(small, flank(x * (wide + 0.13), y, s * (high - 0.3), x), 0, 0, 0, 0.18)
            stud(small, flank(x * (wide + 0.13), y, s * 1.35, x), 0, 0, 0, 0.18)
    for s in (1, -1):
        bar(small, "Hardware", -0.5, 0.5, y - 0.3, y + 0.3, s * 1.75, s * (high - t + 0.1))
        f = frame((0, y, s * (high + 0.13)), (s, 0, 0), Y)
        step(q, "Secondary", f, wide * 1.1, 0.5, -0.05, 0.16, 0.05)
        for x in (-1, 1):
            stud(small, f, x * (wide - 0.35), 0, 0, 0.18)


def muzzle(q, small):
    """The mouth: a cube of light held between the two tips."""
    for s in (1, -1):
        bar(q, "Accent", -0.95, 0.95, 21.3, 23.95, s * 0.8, s * 1.02)
        bar(q, "Hardware", -0.6, 0.6, 21.8, 23.4, s * 0.68, s * 0.85)
        beam(q, (0, 22.6, s * 0.72), (0, 22.6, s * 0.3), 0.14, 0.7, 0.9)
        lamp(q, frame((0, 23.9, s * 1.42), (-1, 0, 0), (0, 0, 1)), 1.5, 0.45, -0.05, 0.1, 0.9)
    solid(q, at(0, 22.6, 0, (45, 0, 45)), 0.7, 1.0)


def solid(q, place, a, level):
    """A whole cube of light."""
    a /= 2
    points = [(x, y, z) for z in (-a, a) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))]
    quads(q, "Glow", place, points, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    shining([place @ Vector(p) for p in points], level)


# ---------------------------------------------------------------- the hub


def hub(q, small):
    bar(q, "Hardware", -2.75, 2.75, -5.6, 1.9, -2.35, 2.35)
    # The mouth between the rails.
    f = frame((0, 1.9, 0), (-1, 0, 0), (0, 0, 1))
    step(q, "Gold", f, 1.7, 1.5, -0.05, 0.16, 0.05)
    lamp(q, f, 1.2, 1.0, 0.1, 0.26, 1.0)
    for s in (1, -1):
        # The roots of the rails: one big block over the back of the hub and the first of the armor in front of it.
        faces = crate(q, at(0, -2.35, s * 3.42), (4.5, 3.2, 2.5), 0.13, "Primary", ("-z",) if s > 0 else ("z",))
        top = "z" if s > 0 else "-z"
        tiles(q, small, faces[top], 7 + s)
        for name in ("x", "-x"):
            panel(q, small, faces[name], share=0.68)
        for x in (-1, 1):
            f = flank(x * 2.75, 0, 0, x)
            # Stepped armor around the bearing, with a gold edge.
            o = [(-5.0, 0.9), (-4.4, 0.9), (-4.4, 1.7), (-3.6, 1.7), (-3.6, 2.3), (1.2, 2.3), (1.2, 1.7), (1.85, 1.7), (1.85, 0.35), (-5.0, 0.35)]
            flat = [(y * x, z * s) for y, z in o]
            if x * s > 0:
                flat = flat[::-1]
            for grow, ch, z0, z1 in ((0, "Accent", 0, 0.42), (0.15, "Primary", 0.3, 0.6)):
                shape = shrink(flat, grow)
                q.loft(ch, f, [[(a, b, z) for a, b in shape] for z in (z0, z1)])
            for y, z in ((-4.55, 0.62), (-3.3, 1.95), (1.5, 1.35), (0.9, 2.0)):
                stud(small, f, y * x, z * s, 0.58, 0.16)
    for x in (-1, 1):
        for s in (1, -1):
            # Heat slots on the black block in front of the bearing and behind it.
            for y, z in ((1.55, 1.95), (-4.95, 1.75)):
                for k in range(3):
                    step(small, "Detail", flank(x * 2.75, y, s * (z + 0.0) - s * 0.22 * (k - 1) * 1.3, x), 0.55, 0.13, -0.02, 0.16, 0.03)
        # The round black bearing.
        out = lambda d, x=x: (x * d, 0, 0)
        spun(q, "Accent", out(3.0), out(3.75), [(0, 2.12), (0.75, 2.12), (1, 2.0)], 14)
        spun(q, "Hardware", out(3.2), out(4.55), [(0, 1.94), (0.85, 1.94), (1, 1.7)], 14)
        spun(q, "Gold", out(4.35), out(4.66), [(0, 1.42), (1, 1.36)], 14)
        spun(q, "Hardware", out(4.5), out(4.8), [(0, 1.16), (1, 1.06)], 14)
        f = flank(x * 4.76, 0, 0, x) @ Matrix.Rotation(math.pi / 4, 4, "Z")
        step(q, "Gold", f, 1.0, 1.0, 0, 0.12, 0.03)
        lamp(q, f, 0.66, 0.66, 0.08, 0.24, 1.0)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            stud(small, flank(x * 4.5, math.cos(a) * 1.7, math.sin(a) * 1.7, x), 0, 0, 0, 0.17)
        for i in range(24):
            a = TAU * i / 24
            c = V(0, math.cos(a), math.sin(a))
            step(small, "Detail", frame(V(x * 3.95, 0, 0) + c * 1.98, X, c.cross(V(1, 0, 0))), 0.5, 0.2, -0.05, 0.14)


def shrink(points, d):
    from kit.kit import inset

    # `inset` wants its outline counterclockwise.
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    made = inset(points if area > 0 else points[::-1], d)
    made = [(p.x, p.y) for p in made]
    return made if area > 0 else made[::-1]


# ---------------------------------------------------------------- the cube of light


def core(q, small):
    """The heart: a cube of light that stands on its corner. The black frame along its edges has come off and stands around it."""
    turn = V(1, 1, 1).rotation_difference(V(0, 1, 0)).to_matrix().to_4x4()
    place = Matrix.Translation(CUBE) @ Matrix.Rotation(math.radians(SPIN), 4, "Y") @ turn
    a = 3.7
    solid(q, place, a, 0.5)
    for plane, w, h in sides(place, (a,) * 3).values():
        for size, z, level in ((2.85, 0.14, 0.62), (1.95, 0.28, 0.76), (1.05, 0.42, 1.0)):
            lamp(q, plane, size, size, z - 0.3, z, level)
    h = a / 2 + 0.26
    for i in range(3):
        for u in (-1, 1):
            for v in (-1, 1):
                # One beam along each edge, black with a gold line on its ridge.
                along_, out = V(0, 0, 0), V(0, 0, 0)
                along_[i], out[(i + 1) % 3], out[(i + 2) % 3] = 1, u, v
                out.normalize()
                side = along_.cross(out)
                c = out * h * math.sqrt(2)
                for ch, r0, r1, t0, t1 in (("Primary", 0.42, 0.3, -0.42, 0.16), ("Gold", 0.13, 0.1, 0.1, 0.24)):
                    points = [tuple(c + side * a + out * b + along_ * z) for z in (-h + 0.4, h - 0.4) for a, b in ((-r0, t0), (r0, t0), (r1, t1), (-r1, t1))]
                    quads(q, ch, place, points, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)])
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                inner = ("-x" if x > 0 else "x", "-y" if y > 0 else "y", "-z" if z > 0 else "z")
                crate(q, place @ Matrix.Translation(V(x, y, z) * h), (1.05,) * 3, 0.08, "Primary", inner, 0.09)


def cage(q, small):
    """The open frame around it. Half of its beams have come apart: a gap, light, and a piece that hangs in it."""
    h, w, big = 3.8, 1.1, 1.9
    long = 4.3
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                c = CUBE + V(x * h, y * long, z * h)
                faces = crate(q, Matrix.Translation(c), (big,) * 3, 0.13)
                for name in ("x" if x > 0 else "-x", "z" if z > 0 else "-z"):
                    plane, u, _ = faces[name]
                    step(small, "Accent", plane, 1.1, 1.1, -0.05, 0.1, 0.02)
                    step(q, "Secondary", plane, 0.9, 0.9, 0.05, 0.22, 0.05)
                    for i in (-1, 1):
                        for j in (-1, 1):
                            stud(small, plane, i * 0.71, j * 0.71, -0.02, 0.1)
    broken = {("y", 1, 1), ("y", -1, -1), ("z", 1, -1), ("z", -1, 1), ("x", -1, 1), ("x", -1, -1)}
    for axis in "xyz":
        n = "xyz".index(axis)
        run = V(0, 0, 0)
        run[n] = 1
        half = (long if axis == "y" else h) - big / 2 + 0.05
        for i in (-1, 1):
            for j in (-1, 1):
                base = {"y": V(i * h, 0, j * h), "z": V(i * h, j * long, 0), "x": V(0, i * long, j * h)}[axis]

                def piece(t0, t1, push=0.0, fat=1.0, tilt=0, skip=()):
                    size = [w * fat] * 3
                    size[n] = (t1 - t0) * half * 2
                    c = CUBE + base + run * ((t0 + t1 - 1) * half) + base.normalized() * push
                    m = Matrix.Translation(c) @ Euler((math.radians(tilt),) * 3).to_matrix().to_4x4()
                    return crate(q, m, size, 0.1, "Primary", skip)

                if (axis, i, j) in broken:
                    piece(0.41, 0.64, 0.1, 1.15, 12)
                    for t0, t1, end in ((0, 0.27, 0.27), (0.79, 1, 0.79)):
                        r = V(1, 1, 1) * w / 2
                        for ch, a, b, k in (("Primary", t0, t1, 1.0), ("Accent", end - 0.014, end + 0.014, 1.09)):
                            r_ = r * k
                            r_[n] = (b - a) * half
                            c = CUBE + base + run * ((a + b - 1) * half)
                            bar(q, ch, c.x - r_.x, c.x + r_.x, c.y - r_.y, c.y + r_.y, c.z - r_.z, c.z + r_.z)
                    beam(q, CUBE + base - run * half * 0.6, CUBE + base + run * half * 0.75, 0.24, 0.9, 0.9)
                    continue
                for name, (plane, u, v) in piece(0, 1, skip=(axis, "-" + axis)).items():
                    if name[-1] == axis:
                        continue
                    looks = (plane.to_3x3() @ V(0, 0, 1)).dot(base)
                    size = lambda a, b, u=u, v=v: (u * a, v * b) if u > v else (u * b, v * a)
                    if looks > 0:
                        step(q, "Secondary", plane, *size(0.7, 0.45), -0.02, 0.13, 0.04)
                        for t in (-0.42, 0.42):
                            stud(small, plane, u * t if u > v else 0, 0 if u > v else v * t, 0, 0.17)
                    else:
                        lamp(q, plane, *size(0.75, 0.22), -0.02, 0.12, 0.66)
    # The cups that hold the two tips of the core, on a cross that stands in the frame.
    for s in (1, -1):
        y = CUBE.y + s * long
        ring_of(q, "Accent", y - 0.4, 0.6, 1.5, 0.8)
        ring_of(q, "Primary", y - 0.55, 0.72, 1.38, 1.1)
        for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = V(x * 2.4, y, z * 2.4)
            bar(q, "Hardware", c.x - (1.05 if x else 0.42), c.x + (1.05 if x else 0.42), y - 0.34, y + 0.34, c.z - (1.05 if z else 0.42), c.z + (1.05 if z else 0.42))
            for t in (-0.35, 0.4):
                e = V(x, 0, z)
                r = V(abs(z), 0, abs(x)) * 0.56 + V(abs(x), 0, abs(z)) * 0.18
                p0 = c + e * t
                bar(small, "Detail", p0.x - r.x, p0.x + r.x, y - 0.46, y + 0.46, p0.z - r.z, p0.z + r.z)


# ---------------------------------------------------------------- the cells


def cells(q, small):
    """Four square capacitor cells around a ribbed spine. Each breaks off at another length, and its end hangs behind it on light."""
    bar(q, "Hardware", -1.15, 1.15, -23.0, -14.0, -1.15, 1.15)
    for i in range(5):
        ring_of(small, "Detail", -15.6 - i * 1.45, 1.1, 1.35, 0.5)
    for i, (x, z, one, end) in enumerate(((1, 1, 1.55, 1.7), (-1, 1, 1.2, 1.5), (-1, -1, 1.6, 1.6), (1, -1, 1.15, 1.75))):
        cx, cz = x * 2.75, z * 2.75
        y = -14.75
        for k, long in enumerate((1.2, one, 0.75, one, 1.15)):
            y0, y1 = y - long, y
            y = y0
            if k % 2:
                post(q, "Glow", y0 - 0.1, y1 + 0.1, cx, cz, 1.12)
                shining([(cx + a * 1.12, b, cz + c * 1.12) for a in (-1, 1) for b in (y0 - 0.1, y1 + 0.1) for c in (-1, 1)], 0.8 if k == 1 else 0.62)
                for a in (-1, 1):
                    for c in (-1, 1):
                        if (a, c) == (-x, -z):
                            continue
                        post(q, "Hardware", y0 - 0.05, y1 + 0.05, cx + a * 1.14, cz + c * 1.14, 0.28)
                ym = (y0 + y1) / 2
                ring_of(q, "Accent", ym - 0.14, 1.0, 1.32, 0.28, (cx, cz))
                continue
            if k == 2:
                bar(q, "Primary", cx - 1.6, cx + 1.6, y0, y1, cz - 1.6, cz + 1.6)
                bar(q, "Accent", cx - 1.68, cx + 1.68, (y0 + y1) / 2 - 0.09, (y0 + y1) / 2 + 0.09, cz - 1.68, cz + 1.68)
                continue
            faces = crate(q, at(cx, (y0 + y1) / 2, cz), (3.3, long, 3.3), 0.13)
            for name in ("x" if x > 0 else "-x", "z" if z > 0 else "-z"):
                plane, w, h = faces[name]
                step(q if k else small, "Secondary", plane, *((w * 0.5, h * 0.7) if w < h else (w * 0.7, h * 0.5)), -0.02, 0.16, 0.04)
                for t in (-1, 1):
                    stud(small, plane, 0 if w < h else t * w * 0.42, t * h * 0.42 if w < h else 0, 0, 0.16)
        # The end that came off.
        for size, high, level in ((2.6, 0.12, 0.6), (1.5, 0.28, 0.95)):
            lamp(q, frame((cx, y, cz), X, (0, 0, 1)), size, size, -0.1, high, level)
        far = max(-24.0 + end / 2 + 0.12, y - 0.8 - end / 2)
        beam(q, (cx, y, cz), (cx, far, cz), 0.42, 0.9, 0.7)
        faces = crate(q, at(cx + x * 0.25, far, cz + z * 0.3, (0, 10 * x * z, 0)), (end * 1.15, end, end * 1.15), 0.12)
        for name in ("-y", "x" if x > 0 else "-x", "z" if z > 0 else "-z"):
            plane, w, h = faces[name]
            step(small, "Secondary", plane, w * 0.55, h * 0.55, -0.02, 0.12, 0.04)
    # What feeds them, in the cross between the cells: a pipe with collars on each side, and a pump.
    for i in range(4):
        e, t = across(TAU * i / 4)
        pipe(q, "Hardware", [e * 1.9 + yv(-14.6), e * 2.5 + yv(-16.0), e * 2.5 + yv(-20.4), e * 1.2 + yv(-21.9)], 0.42, 6, 1)
        for y in (-16.2, -18.2, -20.2):
            q.loft("Accent", frame(e * 2.5 + yv(y - 0.22), t, e), [[(a * 0.58, b * 0.58, c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (-0.22, 0.22)])
        for y in (-17.2, -19.2):
            f = face(e * 2.95 + yv(y), t, Y, e)
            step(small, "Secondary", f, 1.0, 0.9, -0.5, 0.12, 0.05)
            stud(small, f, 0, 0, 0.1, 0.2)
    for i in range(4):
        e, t = across(TAU * i / 4)
        for y in (-22.6, -21.7):
            step(small, "Detail", face(e * 1.15 + yv(y), t, Y, e), 1.9, 0.4, -0.05, 0.22, 0.06)
    # The end of the spine: a square nozzle.
    ring_of(q, "Primary", -23.8, 0.66, 1.42, 0.95)
    ring_of(q, "Accent", -23.45, 0.9, 1.52, 0.17)
    lamp(q, frame((0, -23.0, 0), X, (0, 0, 1)), 1.4, 1.4, -0.1, 0.3, 1.0)
    for x in (-1, 1):
        # Hoses from the cells through the frame to the hub.
        for z in (-1, 1):
            braid(small, [(x * 3.2, -6.0, z * 1.6), (x * 3.75, -5.0, z * 1.3), (x * 3.5, -4.1, z * 1.25), (x * 2.9, -3.7, z * 1.3)], 0.22, "Gold", "Detail")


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
    clamps = b.node("keepclamps", soft=0)
    for y, wide, high, t in ((7.05, 2.35, 2.75, 0.75), (13.15, 2.2, 2.65, 0.72), (19.75, 2.0, 2.5, 0.68)):
        clamp(clamps, small, y, wide, high, t)
    muzzle(clamps, small)
    hub(b.node("keephub", soft=0), small)
    q = b.node("keepcube", soft=0)
    core(q, small)
    cage(q, small)
    cells(b.node("keepcells", soft=0), small)
    # One small stud of each color that the far model may make coarser. A mesh with nothing but kept pieces and ornaments would
    # keep the ornaments there, torn to shards.
    for _, part, _, _ in b.nodes:
        part.trim_hidden = lambda: 0
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Hardware")):
        step(b.main, ch, frame((-2 + i, -5.61, 0), X, (0, 0, 1)), 0.7, 0.7, -0.3, 0.2)
    return b
