"""Three Moons: a three-barrelled mortar that stands in a crescent moon. Two broken rings hang in the air around it, and its next three rounds are the moons they carry.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403

from parts.ForbiddenMortar import BARRELS, LEAN, Rig, blend, ccw, hex_, lean, middle, move, round_, smaller, tinted, under

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#211d33",  # black-violet steel
    "Secondary": "#241b63",  # night-blue enamel
    "Accent": "#d6b06a",  # gold
    "Hardware": "#100f18",
    "Detail": "#85879c",
    "Ivory": "#9a97aa",  # moon rock
    "Rock": "#4c495c",
    "Copper": "#94723e",  # old gold
    "Void": "#040308",
    "Glow": "#e6d8ff",
}
GLOW = "#e6d8ff"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10450
SHADES = {"Glow": tinted(GLOW)}
V = Vector
NIGHT, DEEP, VIOLET, BRIGHT, HOT = (hex_(c) for c in ("#0d0626", "#2a1077", "#6a2cf0", "#9a5cff", "#d3b4ff"))

# The middle of the rings, on the barrels.
HUB = lean(0, -7.2, 0)
# Where the barrels tilt, and the way the crescent runs from there down to its foot.
PIVOT = lean(0, -11.8, 0)
DOWN = V((0, -math.cos(math.radians(50)), -math.sin(math.radians(50))))


def orbit(slope, roll):
    """The plane of a ring around the barrels. At 90 degrees on it lies its far end, at this slope."""
    b = math.radians(slope)
    return frame(HUB, X, (0, math.cos(b), math.sin(b))) @ Matrix.Rotation(math.radians(roll), 4, "Y")


LOW, HIGH = orbit(-21, 10), orbit(114, -6)  # a wide one that lies, and a smaller one that stands
R_LOW, R_HIGH = (6.9, 7.8), (5.7, 6.55)


def at_(f, deg, r, z=0.0):
    a = math.radians(deg)
    return f @ V((math.cos(a) * r, math.sin(a) * r, z))


def sky(at):
    """The night behind a window: dark, with a cloud of light in it."""
    n = 0.5 + 1.1 * noise.noise(V(at) * 0.55 + V((7, 3, 1))) + 0.5 * noise.noise(V(at) * 1.6)
    return blend([NIGHT, DEEP, VIOLET, BRIGHT], n * 0.85)


# ---------------------------------------------------------------- pieces


def tile(g, q, ch, corners, out, high=0.16, gap=0.1, tone=None):
    """A plate that lies on a face with four corners, a little smaller than it, so the gold under it shows as a thin edge. Gives
    back its frame and outline for what lies on top."""
    corners = [V(p) for p in corners]
    at = sum(corners, V()) / 4
    n = (corners[2] - corners[0]).cross(corners[3] - corners[1]).normalized()
    n = n if n.dot(out) > 0 else -n
    right = (corners[1] - corners[0]).normalized()
    right = (right - n * right.dot(n)).normalized()
    up = n.cross(right)
    f = face(at, right, up, n)
    shape = inset(ccw([((p - at).dot(right), (p - at).dot(up)) for p in corners]), gap)
    if ch == "Glow":
        with g.tint(tone or sky):
            g.lid(q, ch, f, shape, -0.05, high)
    else:
        g.lid(q, ch, f, shape, -0.05, high)
    return f, shape


def strip(g, q, ch, rows, i, j, a, b, away, high=0.17, gap=0.1):
    """A plate that follows a bend, from row i to row j and between two of the corners of each row. `away` is the point it looks away
    from. Gives back a frame and an outline for each of its flat pieces."""
    line = [(V(rows[n][a]), V(rows[n][b])) for n in range(i, j + 1)]
    mids = [(u + v) / 2 for u, v in line]
    made = []
    for n, (u, v) in enumerate(line):
        t = (mids[min(n + 1, len(mids) - 1)] - mids[max(n - 1, 0)]).normalized()
        w = (v - u).normalized()
        out = t.cross(w).normalized()
        out = out if out.dot(mids[n] - away(mids[n])) > 0 else -out
        shift = t * gap * (1 if n == 0 else -1 if n == len(line) - 1 else 0)
        made.append([u + w * gap + shift - out * 0.05, u + w * gap + shift + out * high, v - w * gap + shift + out * high, v - w * gap + shift - out * 0.05])
    bm = q.mesh[ch]
    points = [[bm.verts.new(p) for p in row] for row in made]
    for low, top in zip(points, points[1:]):
        for n in range(3):
            bm.faces.new((low[n], low[n + 1], top[n + 1], top[n]))
    bm.faces.new(points[0][::-1])
    bm.faces.new(points[-1])
    flat = []
    for low, top in zip(made, made[1:]):
        c = (low[1] + low[2] + top[1] + top[2]) / 4
        right = ((top[1] + top[2]) - (low[1] + low[2])).normalized()
        out = right.cross(low[2] - low[1]).normalized()
        out = out if out.dot(c - away(c)) > 0 else -out
        f = face(c, right, out.cross(right), out)
        flat.append((f, ccw([((p - c).dot(right), (p - c).dot(out.cross(right))) for p in (low[1], top[1], top[2], low[2])])))
    return flat


def crate(g, points, z0, z1, share=0.86, top="Primary", side="Primary", q=None):
    """A gold block with a dark plate on each of its faces."""
    q, low = q or g.k, ccw(points)
    high = smaller(low, share)
    q.loft("Accent", FLAT, [[(p.x, p.y, z0) for p in low], [(p.x, p.y, z1) for p in high]])
    m = middle(low)
    n = len(low)
    for i in range(n):
        a, b, c, d = low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]
        if (b - a).length > 0.8:
            tile(g, q, side, [(*a, z0), (*b, z0), (*c, z1), (*d, z1)], (*((a + b) / 2 - m), 0))
    g.lid(q, top, FLAT, inset(high, 0.12), z1 - 0.05, z1 + 0.16)


def medal(g, f, r, lit, q=None, sides=10):
    """A phase of the moon on a gold disc. `lit` is how much of it shines: 0 new, 1 full. A minus sign turns it to the other side."""
    q = q or g.k
    circle = lambda s: [(math.cos(TAU * i / sides) * s, math.sin(TAU * i / sides) * s) for i in range(sides)]
    g.lid(q, "Accent", f, circle(r * 1.2), -0.05, 0.1)
    if lit == 0:
        g.lid(q, "Hardware", f, circle(r), 0.05, 0.2)
        return
    q.mesh["Ivory"].faces.new([q.mesh["Ivory"].verts.new(f @ V((*p, 0.2))) for p in circle(r)])
    g.skin(g.o, "Ivory", [[f @ V((*p, z)) for p in circle(r)] for z in (0.05, 0.2)])
    if abs(lit) < 1:
        s, k, w = (1 if lit > 0 else -1), 2 * abs(lit) - 1, r * 0.99
        rim = [(-math.cos(a) * w * s, math.sin(a) * w) for a in (math.radians(d) for d in range(90, -91, -30))]
        edge = [(-k * math.cos(a) * w * s, math.sin(a) * w) for a in (math.radians(d) for d in (-60, -30, 0, 30, 60))]
        g.lid(q, "Hardware", f, ccw(rim + edge), 0.15, 0.31)
    way = 0 if abs(lit) == 1 else (1 if lit > 0 else -1)
    for x, y, w in ((0.45, 0.42, 0.2), (0.62, -0.18, 0.15), (0.3, -0.62, 0.17)) + (() if way else ((-0.4, 0.1, 0.26), (-0.35, -0.55, 0.13))):
        c = f @ move(x * r * (way or 1), y * r)
        hole = lambda u, z: [c @ V((math.cos(TAU * i / 7) * u * r, math.sin(TAU * i / 7) * u * r, z)) for i in range(7)]
        g.skin(g.o, "Ivory", [hole(w * 1.3, 0.18), hole(w, 0.27), hole(w * 0.75, 0.24)])
        g.skin(g.o, "Rock", [hole(w * 0.78, 0.2), hole(w * 0.76, 0.245)], end=True)


def star(g, f, x, y, z, r=0.32, ch="Accent", q=None):
    """A small star with four points."""
    pts = [(x + math.cos(TAU * i / 8) * (r if i % 2 == 0 else r * 0.3), y + math.sin(TAU * i / 8) * (r if i % 2 == 0 else r * 0.3)) for i in range(8)]
    if ch == "Glow":
        with g.tint(HOT):
            g.lid(q or g.o, ch, f, pts, z - 0.03, z + 0.09)
    else:
        g.lid(q or g.o, ch, f, pts, z - 0.03, z + 0.09)


SIGNS = (  # a dipper, a hook, a harp and a crown
    ((-1, 0.7), (-0.5, 0.5), (-0.1, 0.15), (0.3, 0.05), (0.4, -0.65), (1, -0.6), (0.95, 0.15), (0.3, 0.05)),
    ((-1, 0.0), (-0.6, 0.65), (-0.1, 0.5), (0.25, 0.0), (0.3, -0.6), (0.75, -0.8), (1, -0.3)),
    ((-0.9, 0.75), (-0.35, 0.3), (0.3, 0.6), (0.85, -0.35), (0.1, -0.75), (-0.35, 0.3)),
    ((-1, 0.6), (-0.75, -0.3), (-0.2, -0.65), (0.4, -0.5), (0.8, 0.0), (0.85, 0.7)),
)


def signs(g, f, shape, z, seed):
    """Stars joined with thin lines, as on an old map of the sky."""
    inner = inset(shape, 0.42)
    m = middle(inner)
    w, h = max(p.x for p in inner) - m.x, max(p.y for p in inner) - m.y
    line = SIGNS[seed % 4]
    turn = (-1 if seed // 4 % 2 else 1, -1 if seed // 8 % 2 else 1)
    long = 0 if w >= h else 1  # it runs along the longer side
    pts = [(m.x + p[long] * w * turn[0], m.y + p[1 - long] * h * turn[1]) for p in line]
    g.trace(f, pts, z, (0, 2, 4, 5), 0.05)
    star(g, f, *pts[1], z, 0.23)
    star(g, f, *pts[3], z, 0.17)


def strip(g, q, ch, rows, i, j, a, b, away, high=0.17, gap=0.1):
    """A plate that follows a bend, from row i to row j and between two of the corners of each row. `away` is the point it looks away
    from. Gives back a frame and an outline for each of its flat pieces."""
    line = [(V(rows[n][a]), V(rows[n][b])) for n in range(i, j + 1)]
    mids = [(u + v) / 2 for u, v in line]
    made = []
    for n, (u, v) in enumerate(line):
        t = (mids[min(n + 1, len(mids) - 1)] - mids[max(n - 1, 0)]).normalized()
        w = (v - u).normalized()
        out = t.cross(w).normalized()
        out = out if out.dot(mids[n] - away(mids[n])) > 0 else -out
        shift = t * gap * (1 if n == 0 else -1 if n == len(line) - 1 else 0)
        made.append([u + w * gap + shift - out * 0.05, u + w * gap + shift + out * high, v - w * gap + shift + out * high, v - w * gap + shift - out * 0.05])
    bm = q.mesh[ch]
    points = [[bm.verts.new(p) for p in row] for row in made]
    for low, top in zip(points, points[1:]):
        for n in range(3):
            bm.faces.new((low[n], low[n + 1], top[n + 1], top[n]))
    bm.faces.new(points[0][::-1])
    bm.faces.new(points[-1])
    flat = []
    for low, top in zip(made, made[1:]):
        c = (low[1] + low[2] + top[1] + top[2]) / 4
        right = ((top[1] + top[2]) - (low[1] + low[2])).normalized()
        out = right.cross(low[2] - low[1]).normalized()
        out = out if out.dot(c - away(c)) > 0 else -out
        f = face(c, right, out.cross(right), out)
        flat.append((f, ccw([((p - c).dot(right), (p - c).dot(out.cross(right))) for p in (low[1], top[1], top[2], low[2])])))
    return flat


def crate(g, points, z0, z1, share=0.86, top="Primary", side="Primary", q=None):
    """A gold block with a dark plate on each of its faces."""
    q, low = q or g.k, ccw(points)
    high = smaller(low, share)
    q.loft("Accent", FLAT, [[(p.x, p.y, z0) for p in low], [(p.x, p.y, z1) for p in high]])
    m = middle(low)
    n = len(low)
    for i in range(n):
        a, b, c, d = low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]
        if (b - a).length > 0.8:
            tile(g, q, side, [(*a, z0), (*b, z0), (*c, z1), (*d, z1)], (*((a + b) / 2 - m), 0))
    g.lid(q, top, FLAT, inset(high, 0.12), z1 - 0.05, z1 + 0.16)


def medal(g, f, r, lit, q=None, sides=10):
    """A phase of the moon on a gold disc. `lit` is how much of it shines: 0 new, 1 full. A minus sign turns it to the other side."""
    q = q or g.k
    circle = lambda s: [(math.cos(TAU * i / sides) * s, math.sin(TAU * i / sides) * s) for i in range(sides)]
    g.lid(q, "Accent", f, circle(r * 1.2), -0.05, 0.1)
    if lit == 0:
        g.lid(q, "Hardware", f, circle(r), 0.05, 0.2)
        return
    q.mesh["Ivory"].faces.new([q.mesh["Ivory"].verts.new(f @ V((*p, 0.2))) for p in circle(r)])
    g.skin(g.o, "Ivory", [[f @ V((*p, z)) for p in circle(r)] for z in (0.05, 0.2)])
    if abs(lit) < 1:
        s, k, w = (1 if lit > 0 else -1), 2 * abs(lit) - 1, r * 0.99
        rim = [(-math.cos(a) * w * s, math.sin(a) * w) for a in (math.radians(d) for d in range(90, -91, -30))]
        edge = [(-k * math.cos(a) * w * s, math.sin(a) * w) for a in (math.radians(d) for d in (-60, -30, 0, 30, 60))]
        g.lid(q, "Hardware", f, ccw(rim + edge), 0.15, 0.31)
    way = 0 if abs(lit) == 1 else (1 if lit > 0 else -1)
    for x, y, w in ((0.45, 0.42, 0.2), (0.62, -0.18, 0.15), (0.3, -0.62, 0.17)) + (() if way else ((-0.4, 0.1, 0.26), (-0.35, -0.55, 0.13))):
        c = f @ move(x * r * (way or 1), y * r)
        hole = lambda u, z: [c @ V((math.cos(TAU * i / 7) * u * r, math.sin(TAU * i / 7) * u * r, z)) for i in range(7)]
        g.skin(g.o, "Ivory", [hole(w * 1.3, 0.18), hole(w, 0.27), hole(w * 0.75, 0.24)])
        g.skin(g.o, "Rock", [hole(w * 0.78, 0.2), hole(w * 0.76, 0.245)], end=True)


def star(g, f, x, y, z, r=0.32, ch="Accent", q=None):
    """A small star with four points."""
    pts = [(x + math.cos(TAU * i / 8) * (r if i % 2 == 0 else r * 0.3), y + math.sin(TAU * i / 8) * (r if i % 2 == 0 else r * 0.3)) for i in range(8)]
    if ch == "Glow":
        with g.tint(HOT):
            g.lid(q or g.o, ch, f, pts, z - 0.03, z + 0.09)
    else:
        g.lid(q or g.o, ch, f, pts, z - 0.03, z + 0.09)


def rivets(g, f, shape, z, d=0.24, r=0.09, ch="Detail"):
    for p in inset(shape, d):
        g.nut(f, p.x, p.y, z, r, ch)


def pane(g, corners, out, bars=(-0.33, 0.33)):
    """A window between two plates, with dark bars and a star in it."""
    f, shape = tile(g, g.k, "Glow", corners, out, 0.09)
    w, y = max(p.x for p in shape), max(p.y for p in shape) + 0.05
    for x in bars:
        g.lid(g.o, "Hardware", f, box(x * w - 0.08, -y, x * w + 0.08, y), 0, 0.2)
    star(g, f, w * 0.1, 0, 0.09, 0.22, "Glow")


def segment(g, f, a0, a1, r0, r1, h, blue, seed, steps=3):
    """A piece of a ring: a gold bone with long dark plates on it, so its edges shine, a window in the middle, and a gold plate on
    both ends."""
    k = g.k
    turns = [math.radians(a0 + (a1 - a0) * i / steps) for i in range(steps + 1)]
    at = lambda a, r, z: V((math.cos(a) * r, math.sin(a) * r, z))
    rows = [[f @ at(a, r, z) for r, z in ((r0, -h), (r1, -h), (r1, h), (r0, h))] for a in turns]
    k.loft("Accent", FLAT, rows)
    away = lambda p: p - f.to_3x3() @ V(Z)
    under_ = lambda p: p + f.to_3x3() @ V(Z)
    middle_ = lambda p: f @ V((0, 0, (f.inverted() @ p).z))
    outside = lambda p: p + (p - middle_(p))
    for i, j in ((0, 1), (2, 3)):
        for t, shape in strip(g, k, "Primary", rows, i, j, 1, 2, middle_):
            signs(g, t, shape, 0, seed * 5 + i)
    m = f @ at((turns[1] + turns[2]) / 2, 1, 0) - f @ V((0, 0, 0))
    pane(g, [rows[1][1], rows[2][1], rows[2][2], rows[1][2]], m)
    for t, shape in strip(g, k, "Hardware", rows, 0, steps, 0, 3, outside):
        rivets(g, t, shape, 0)
        g.lid(g.o, "Copper", t, box(-0.12, min(p.y for p in shape) + 0.15, 0.12, max(p.y for p in shape) - 0.15), -0.05, 0.12)
    for (a, b), way, ch in (((3, 2), away, "Secondary" if blue else "Primary"), ((0, 1), under_, "Primary" if blue else "Secondary")):
        for n, (t, shape) in enumerate(strip(g, k, ch, rows, 0, steps, a, b, way)):
            if n == 1:
                star(g, t, 0, 0, 0, 0.3)
            else:
                rivets(g, t, shape, 0, 0.22, 0.1)
    for a, d in ((turns[0], 1), (turns[-1], -1)):
        t = V((-math.sin(a), math.cos(a), 0)) * d
        q = f @ face(at(a, (r0 + r1) / 2, 0), at(a, 1, 0), Z, t)
        w, m = (r1 - r0) / 2 + 0.12, h + 0.12
        k.loft("Accent", q, [[(x, y, z) for x, y in box(-w, -m, w, m)] for z in (-0.08, 0.16)])


def circle(g, f, reach, h, gaps, parts, seed):
    """A ring of segments with light between them. `gaps` are the angles where a moon hangs, and `parts` how many segments follow each."""
    r0, r1 = reach
    m = (r0 + r1) / 2
    for i, (start, n) in enumerate(zip(gaps, parts)):
        end = gaps[(i + 1) % len(gaps)] + (360 if i + 1 == len(gaps) else 0)
        half = math.degrees(math.asin(2.25 / m))
        a0, a1 = start + half, end - half
        gap = 4.2
        long = (a1 - a0 - gap * (n - 1)) / n
        for j in range(n):
            b0 = a0 + j * (long + gap)
            segment(g, f, b0, b0 + long, r0, r1, h, (i + j) % 2, seed + i * 7 + j)
            if j:
                with g.tint(BRIGHT):
                    g.husk(g.k, "Glow", at_(f, b0 - gap - 0.8, m), at_(f, b0 + 0.8, m), [(0, 0.42), (1, 0.42)], 4)


def moon(g, at, r, light, dark, seed, craters=5):
    """A moon with craters. The side away from `light` wears a shell of black armor that reaches `dark` degrees around it, with a
    gold edge and lit windows in it."""
    k, o, at, light = g.k, g.o, V(at), V(light).normalized()
    f = frame(at, light.orthogonal(), light.cross(light.orthogonal()))  # z runs to the light
    ball = lambda s, a, b: f @ V((math.cos(b) * math.sin(a) * s, math.sin(b) * math.sin(a) * s, math.cos(a) * s))
    n, end = 12, math.pi - math.radians(dark)
    rings_ = 5 if dark < 100 else 3
    turns = [end * (i + 0.45) / (rings_ - 0.55) for i in range(rings_)]
    turns[-1] = end + 0.12
    g.skin(k, "Ivory", [[ball(r, a, TAU * j / n) for j in range(n)] for a in turns], start=True)
    dice, made = random.Random(seed), []
    for _ in range(600):
        a, b, s = math.acos(dice.uniform(math.cos(max(end - 0.3, 0.2)), 1)), dice.uniform(0, TAU), dice.choice((0.66, 0.46, 0.3) if len(made) < craters else (0.3, 0.2, 0.14))
        p = (ball(1, a, b) - at).normalized()
        if a + s / r * 1.1 < end and all((p - q).length * r > (s + t) * 1.12 for q, t in made) and len(made) < craters * 3:
            q = k if len(made) < craters else o
            made.append((p, s))
            u = p.orthogonal().normalized()
            c = face(at + p * r * 0.985, u, p.cross(u), p)
            rim = lambda w, z: [c @ V((math.cos(TAU * i / 8) * w, math.sin(TAU * i / 8) * w, z)) for i in range(8)]
            g.skin(q, "Ivory", [rim(s * 1.3, -0.1), rim(s, 0.1), rim(s * 0.78, 0.05)])
            q.mesh["Rock"].faces.new([q.mesh["Rock"].verts.new(p) for p in rim(s * 0.8, 0.055)])
            if s > 0.4:
                g.skin(o, "Ivory", [rim(s * 0.3, 0.0), rim(s * 0.12, 0.16)], end=True)
    # The dark side.
    s, m = r + 0.14, 3 if dark > 100 else 2
    rows = [[ball(s, a, TAU * j / n) for j in range(n)] for a in [end + (math.pi - end) * i / (m + 0.5) for i in range(m + 1)]]
    g.skin(k, "Primary", rows, end=True)
    ring_ = [(r - 0.05, end - 0.07), (s + 0.09, end), (s - 0.05, end + 0.12)]
    g.skin(k, "Accent", [[ball(w, a, TAU * j / n) for j in range(n)] for w, a in ring_])
    for i in range(m):
        for j in range(n):
            corners = [rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]]
            if i == 0:
                corners = [p.lerp(q, 0.3) if n_ < 2 else p for n_, (p, q) in enumerate(zip(corners, corners[::-1]))]
            lit = (j + i) % 2 == 0
            tile(g, k if lit and dark > 80 and j % 4 == i % 2 else o, "Glow" if lit else "Hardware", corners, sum(corners, V()) / 4 - at, 0.05 if lit else 0.08, 0.13)
    return at


def claw(g, f, deg, r, d, size):
    """The gold crescent at the end of a ring that holds a moon, with light between the two. `d` is the way to the moon."""
    a = math.radians(deg)
    q = f @ face((math.cos(a) * r, math.sin(a) * r, 0), V((-math.sin(a), math.cos(a), 0)) * d, Z, V((math.cos(a), math.sin(a), 0)) * d)
    out = [(size * (1 - math.cos(b)) * 1.0 + 0.0, math.sin(b) * size) for b in (math.radians(x) for x in (-62, -36, 0, 36, 62))]
    back = [(x - w, y) for (x, y), w in zip(out, (0.12, 0.48, 0.62, 0.48, 0.12))]
    g.prism(g.k, "Accent", q, ccw(out + back[::-1]), -0.3, 0.3)
    with g.tint(lambda _: BRIGHT):
        g.husk(g.k, "Glow", q @ V((-0.1, 0, 0)), q @ V((0.7, 0, 0)), [(0, 0.55), (0.5, 0.2), (1, 0.45)], 4)


# ---------------------------------------------------------------- the mortar


def rings(g):
    circle(g, LOW, R_LOW, 0.95, (128, 236), (2, 4), 1)
    circle(g, HIGH, R_HIGH, 0.78, (60,), (6,), 40)
    for f, deg, r, reach, size, light, dark, seed in (
        (LOW, 128, 1.75, 7.1, 2.2, (0.1, 0.8, 0.55), 58, 3),
        (LOW, 236, 1.7, 7.1, 2.15, (-0.9, -0.2, 0.35), 90, 5),
        (HIGH, 60, 1.6, 6.05, 2.05, (0.55, 0.15, 0.8), 122, 8),
    ):
        moon(g, at_(f, deg, reach), r, light, dark, seed, 5 if dark < 100 else 3)
        m = sum(R_LOW if f is LOW else R_HIGH) / 2
        half = math.degrees(math.asin(2.25 / m))
        for d in (-1, 1):
            claw(g, f, deg + d * (half - 0.5), m, -d, size)


def beams(g):
    """The light that holds the rings: from gold cups on the barrels to the insides of the segments."""
    k = g.k
    for f, deg, r, start in (
        (LOW, 84, R_LOW[0], (0, -7.0, -1.45)),
        (LOW, 30, R_LOW[0], (3.5, -7.0, -1.45)),
        (LOW, 280, R_LOW[0], (0, -7.0, 1.45)),
        (HIGH, 106, R_HIGH[0], (0, -4.9, 1.5)),
        (HIGH, 160, R_HIGH[0], (-3.5, -4.9, 1.5)),
        (HIGH, 267, R_HIGH[0], (0, -8.6, -1.45)),
    ):
        a, b = lean(*start), at_(f, deg, r + 0.1)
        d = (b - a).normalized()
        for p, e in ((a, d), (b, -d)):
            g.husk(k, "Accent", p - e * 0.1, p + e * 0.5, [(0, 0.62), (1, 0.45)], 5, end=True)
        long = (b - a).length
        with g.tint(lambda at: blend([HOT, BRIGHT, VIOLET], abs((at - a).length / long - 0.5) * 1.8)):
            pipe(k, "Glow", [a + d * 0.4, a.lerp(b, 0.5), b - d * 0.4], lambda t: 0.32 - 0.62 * t * (1 - t), 4, 1)


def barrels(g):
    k, o = g.k, g.o
    n = 12
    for x in BARRELS:
        g.mouth(x, n)
        # A jacket of seven staves with light in the slits between them.
        with g.tint(lambda at: blend([BRIGHT, VIOLET, DEEP], abs(at.y + 2.4) * 0.3)):
            g.husk(k, "Glow", (x, -5.5, 0), (x, -1.45, 0), [(0, 1.4), (0.5, 1.4), (1, 1.4)], n)
        for i in range(7):
            e, t = V((math.cos(TAU * i / 7), 0, math.sin(TAU * i / 7))), V((-math.sin(TAU * i / 7), 0, math.cos(TAU * i / 7)))
            f = face(V((x, -3.4, 0)) + e * 1.36, t, Y, e)
            g.lid(k, "Primary", f, box(-0.52, -1.75, 0.52, 1.5), 0, 0.27)
            g.lid(o, "Accent", f, box(-0.3, -1.2, 0.3, 0.95, 0.12), 0.2, 0.33)
            g.lid(o, "Secondary" if i % 2 else "Hardware", f, box(-0.22, -1.12, 0.22, 0.87, 0.1), 0.25, 0.4)
            for y in (-1.5, 1.24):
                g.nut(f, 0, y, 0.27, 0.1)
        for y, w, prof in ((-1.72, 0.2, [(0, 1.35), (0.05, 1.71), (1, 1.71)]), (-5.45, 0.32, [(0, 1.71), (0.95, 1.71), (1, 1.35)])):
            g.husk(k, "Accent", (x, y - w, 0), (x, y + w, 0), prof, n)
        g.husk(k, "Hardware", (x, -9.6, 0), (x, -5.4, 0), [(0, 1.36), (1, 1.36)], 12)
        for y in (-7.9, -8.75):
            g.husk(k if y < -8 else o, "Copper", (x, y - 0.16, 0), (x, y + 0.16, 0), [(0, 1.3), (0.5, 1.64), (1, 1.3)], 10)
        for i in range(5):
            y = -6.95 - i * 0.18
            g.husk(o, "Detail", (x, y - 0.05, 0), (x, y + 0.05, 0), [(0, 1.3), (0.2, 1.45), (0.8, 1.45), (1, 1.3)], 16)
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            e = V((math.cos(a), 0, math.sin(a)))
            g.bolt(V((x, -5.45, 0)) + e * 1.7, e, 0.15, "Hardware")
    # Two clamps join them.
    for y, t in ((-6.35, 0.36), (-9.35, 0.36)):
        shape = pill(5.15, 1.78)
        place = frame((0, y, 0), X, -V(Z))
        g.prism(k, "Accent", place, ccw(inset(ccw(shape), -0.1)), -t * 0.4, t * 0.4)
        g.prism(k, "Primary", place, ccw(shape), -t, t, 0.97)
        for x in (-1.75, 1.75):
            for s in (-1, 1):
                g.bolt((x, y + t, s * 1.2), Y, 0.22)
        for x in (-3.5, -1.75, 0, 1.75, 3.5):
            for s in (-1, 1):
                g.bolt((x, y, s * 1.86), (0, 0, s), 0.18, "Detail")


def pill(x, r):
    """An outline with round ends."""
    c = x - r
    turns = [math.radians(a) for a in (-90, -45, 0, 45, 90)]
    return [(c + math.cos(a) * r, math.sin(a) * r) for a in turns] + [(-c - math.cos(a) * r, -math.sin(a) * r) for a in turns]


def breech(g):
    """The block that the barrels end in, with a hatch over each of them and a phase of the moon behind each."""
    k, o = g.k, g.o
    shape = pill(4.95, 2.0)
    k.loft("Hardware", FLAT, [[(x, y, z) for x, z in shape] for y in (-13.0, -9.5)])
    for y in (-9.95, -12.75):
        k.loft("Accent", FLAT, [[(x, y + d, z) for x, z in inset(shape, -0.13)] for d in (-0.16, 0.16)])
    for s in (-1, 1):
        f = round_(90 * s, 2.0, -11.35)
        for i, x in enumerate((-2.35, 0.0, 2.35)):
            q = f @ move(x)
            w = 1.02
            g.armor(q, box(-w, -1.05, w, 1.05, 0.25), 0.42, 0.1, back=False)
            if x:
                g.window(q, box(-0.42, -0.62, 0.42, 0.62, 0.18), 0.42, sky)
                for y in (-0.22, 0.22):
                    g.lid(o, "Hardware", q, box(-0.5, y - 0.08, 0.5, y + 0.08), 0.45, 0.72)
            else:
                g.vent(q, 1.15, 1.35, 3, 0.42)
            for u in (-0.72, 0.72):
                for v in (-0.85, 0.85):
                    g.nut(q, u, v, 0.42, 0.1)
    for s in (-1, 1):
        for i in range(5):
            y = -10.55 - i * 0.4
            pipe(o, "Copper" if i % 2 else "Detail", [(s * (2.95 + math.cos(a) * 2.03), y, math.sin(a) * 2.03) for a in (-1.45, -0.75, 0, 0.75, 1.45)], 0.11, 5, 1)
    for x, lit in zip(BARRELS, (0.25, 0.5, 1.0)):
        g.husk(k, "Primary", (x, -12.9, 0), (x, -13.55, 0), [(0, 1.62), (1, 1.5)], 12, end=True)
        medal(g, face((x, -13.55, 0), X, Z, -V(Y)), 0.88, lit)
        for i in range(10):
            a = TAU * i / 10
            g.bolt((x + math.cos(a) * 1.27, -13.52, math.sin(a) * 1.27), (0, -1, 0), 0.1)


def crescent(g):
    """The cradle: a crescent moon that leans back and holds the barrels between its horns."""
    k, o = g.k, g.o
    f = frame(PIVOT, X, DOWN)  # x to the right, y down along the crescent, z to the back
    top = 116
    steps = 14
    cut = [-top + 2 * top * i / steps for i in range(steps + 1)]

    def wide(a):
        a = abs(a)
        return 3.5 - 1.5 * (a / 100) ** 1.6 if a < 100 else 2.0 - 1.85 * ((a - 100) / (top - 100))

    def spots(a):
        r, h = math.radians(a), 0.95 if abs(a) < 100 else 0.95 - 0.55 * (abs(a) - 100) / (top - 100)
        e = V((math.sin(r), math.cos(r), 0))
        p = V((0, 1.62, 0)) + e * 7.5
        return [f @ (p + V((0, 0, z))) if i else f @ (p - e * wide(a) + V((0, 0, z))) for i, z in ((0, -h), (1, -h), (1, h), (0, h))]

    rows = [spots(a) for a in cut]
    k.loft("Accent", FLAT, rows)
    mid, n = f @ V((0, 1.62, 0)), f.to_3x3() @ V(Z)
    parts = ((0, 3), (3, 6), (6, 8), (8, 11), (11, 14))
    for side, (a, b, away) in enumerate(((0, 1, lambda p: p + n), (3, 2, lambda p: p - n), (1, 2, lambda _: mid), (0, 3, lambda p: p + p - mid))):
        for c, (i, j) in enumerate(parts):
            if side == 2 and c in (1, 3):
                pane(g, [rows[i + 1][1], rows[i + 2][1], rows[i + 2][2], rows[i + 1][2]], rows[i + 1][1] - mid)
                flat = strip(g, k, "Primary", rows, i, i + 1, a, b, away) + strip(g, k, "Primary", rows, i + 2, j, a, b, away)
            else:
                flat = strip(g, k, "Hardware" if side == 3 else "Primary", rows, i, j, a, b, away)
            if side > 1:
                for t, shape in flat:
                    rivets(g, t, shape, 0, 0.26, 0.11, "Detail" if side == 3 else "Accent")
                continue
            # The faces: phases of the moon, blue fields with stars, and rivets along the edges.
            for d, (t, shape) in enumerate(flat):
                if j - i == 3 and d == 1:
                    medal(g, t, 1.12 if c in (1, 3) else 0.7, {0: 0.25, 1: 0.6, 3: -0.6, 4: -0.25}[c], k if c in (1, 3) else o)
                elif c == 2:
                    inner = smaller(shape, 0.62)
                    g.field(t, inner, 0, 0.2)
                    signs(g, t, inner, 0.2, 2 + side * 5 + d)
                elif c in (1, 3):
                    g.field(t, smaller(shape, 0.56), 0, 0.2, q=k if d == (2 if c == 1 else 0) else o)
                    star(g, t, *middle(shape), 0.2, 0.4)
                rivets(g, t, shape, 0, 0.26, 0.11, "Accent")
    # The bearings.
    for s in (-1, 1):
        at = lambda x: V((s * x, PIVOT.y, PIVOT.z))
        g.husk(k, "Hardware", at(4.6), at(5.4), [(0, 1.5), (1, 1.5)], 12)
        g.husk(k, "Accent", at(4.95), at(5.35), [(0, 1.75), (1, 1.75)], 12, True, True)
        g.husk(k, "Primary", at(5.3), at(7.45), [(0, 1.5), (0.9, 1.5), (1, 1.38)], 12, end=True)
        g.husk(k, "Accent", at(6.9), at(7.25), [(0, 1.42), (0.5, 1.66), (1, 1.4)], 12)
        medal(g, frame(at(7.45), (0, s, 0), Z), 0.98, 0.5 * s)
        g.husk(k, "Accent", at(7.6), at(7.98), [(0, 0.3), (0.6, 0.3), (1, 0.2)], 6, end=True)
        for i in range(12):
            a = TAU * i / 12
            e = V((0, math.cos(a), math.sin(a)))
            g.bolt(at(7.42) + e * 1.27, (s, 0, 0), 0.09, "Detail")
            g.bolt(at(6.2) + e * 1.48, e, 0.14, "Accent")


PLANET = V((0, 0.55, -6.05))


def planet(g):
    """The heart: a small world of light in a gold cage, with a ring of its own. The moons turn around it."""
    k, o = g.k, g.o
    f = Matrix.Translation(PLANET) @ Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Rotation(math.radians(14), 4, "Y")
    back = f.inverted()

    def storms(at):
        p = back @ V(at)
        n = math.sin(p.z * 4.2 + 1.3 * noise.noise(p * 0.9)) * 0.5 + 0.5
        return blend([DEEP, VIOLET, BRIGHT, HOT], n * 0.95 + 0.25 * noise.noise(p * 1.7))

    ball = lambda r, a, b: f @ V((math.cos(b) * math.sin(a) * r, math.sin(b) * math.sin(a) * r, math.cos(a) * r))
    with g.tint(storms):
        g.skin(k, "Glow", [[ball(1.65, math.pi * i / 9, TAU * j / 12) for j in range(12)] for i in range(1, 9)], True, True)
    for s in (0, 1):
        cap = lambda r, a: [ball(r, math.pi - a if s else a, TAU * j / 8) for j in range(8)]
        g.skin(k, "Primary", [cap(1.6, 0.62), cap(1.92, 0.6), cap(1.98, 0.28)], end=True)
        g.skin(k, "Accent", [cap(1.62, 0.72), cap(2.04, 0.66), cap(1.85, 0.52)])
    for i in range(4):
        b = TAU * (i + 0.5) / 4
        pipe(k, "Accent", [ball(1.95, a, b) for a in (0.62, 1.1, 1.57, 2.04, 2.52)], 0.13, 4, 1)
        g.bolt(ball(1.95, 1.57, b), ball(1.95, 1.57, b) - PLANET, 0.3, "Hardware")
    # Its ring: a dark band with gold edges and light on it.
    for r0, r1, h, ch in ((2.42, 2.98, 0.11, "Accent"), (2.52, 2.88, 0.2, "Hardware")):
        rows = [[f @ V((math.cos(TAU * i / 14) * r, math.sin(TAU * i / 14) * r, z)) for i in range(14)] for r, z in ((r0, -h), (r1, -h), (r1, h), (r0, h))]
        k.loft(ch, FLAT, rows, caps=False)
    for i in range(12):
        a = TAU * i / 12
        q = f @ face((math.cos(a) * 2.7, math.sin(a) * 2.7, 0.2), (-math.sin(a), math.cos(a), 0), (-math.cos(a), -math.sin(a), 0), Z)
        star(g, q, 0, 0, 0.0, 0.2)
    # Light carries it: one beam from the pool below, one to the breech above.
    pole = f.to_3x3() @ V(Z)
    for a, b in ((PLANET - pole * 1.9, V((0, 0.2, -9.05))), (PLANET + pole * 1.9, lean(0, -12.9, -0.6))):
        with g.tint(lambda at: blend([HOT, BRIGHT, VIOLET], abs((at - a).length / (b - a).length - 0.5) * 1.8)):
            pipe(k, "Glow", [a, a.lerp(b, 0.5), b], lambda t: 0.62 - 1.0 * t * (1 - t), 6, 1)


def foot(g):
    """A round foot like an old calendar: eight plates with the phases of the moon around a pool of night sky."""
    k, o = g.k, g.o
    g.husk(k, "Hardware", (0, 0, -9.2), (0, 0, -9.85), [(0, 7.3), (0.6, 7.3), (1, 6.8)], 16, end=True)

    def pool(at):
        r, a = math.hypot(at.x, at.y), math.atan2(at.y, at.x)
        n = 0.5 + 0.5 * math.sin(2 * a - r * 1.5)
        return blend([HOT, BRIGHT, VIOLET, DEEP, NIGHT], r * 0.2 + 0.22 - 0.3 * n * min(1, r / 2) + 0.06)

    with g.tint(pool):
        g.skin(k, "Glow", [[(math.cos(TAU * i / 16) * r, math.sin(TAU * i / 16) * r, z) for i in range(16)] for r, z in ((4.9, -9.4), (4.9, -9.15), (2.4, -9.05))], True, True)
    dice = random.Random(6)
    for _ in range(26):
        a, r = dice.uniform(0, TAU), dice.uniform(1.6, 4.5)
        star(g, move(math.cos(a) * r, math.sin(a) * r), 0, 0, -9.08, dice.choice((0.12, 0.18, 0.28)), "Glow")
    g.skin(k, "Accent", [[(math.cos(TAU * i / 16) * u, math.sin(TAU * i / 16) * u, z) for i in range(16)] for u, z in ((3.17, -9.2), (3.3, -8.9), (3.43, -9.2))])
    # The ring of plates: eight wide ones, and a narrow one between two of them.
    turns = []
    for i in range(8):
        turns += [TAU * i / 8 - math.radians(16.5), TAU * i / 8 + math.radians(16.5)]
    prof = [(4.75, -9.4), (7.5, -9.4), (7.5, -8.7), (4.75, -8.7)]
    rows = [[(math.cos(a) * r, math.sin(a) * r, z) for r, z in prof] for a in turns]
    k.loft("Accent", FLAT, rows, caps=False)
    for t, _ in strip(g, k, "Primary", [*rows, rows[0]], 0, 16, 1, 2, lambda p: V((0, 0, p.z)), 0.1, 0.09):
        for x in (-0.45, 0.45):
            g.nut(t, x, 0, 0, 0.13)
    phases = (1.0, 0.75, 0.5, 0.25, 0.0, -0.25, -0.5, -0.75)
    for i in range(16):
        p, q = rows[i], rows[(i + 1) % 16]
        big = i % 2 == 0
        a = TAU * (i // 2) / 8 if big else TAU * (i // 2 + 0.5) / 8
        f, shape = tile(g, k, "Primary" if big else "Glow", [p[3], p[2], q[2], q[3]], Z, 0.18 if big else 0.08, 0.11)
        out = V((math.cos(a), math.sin(a), 0))
        if big:
            if i // 2 != 6:  # there stands the crescent
                turn = Matrix.Translation(out * 6.0 + V((0, 0, -8.52))) @ Matrix.Rotation(a - math.pi / 2, 4, "Z")
                medal(g, turn, 0.92, phases[(i // 2 - 2) % 8], q=k if i // 2 != 4 else o)
                for x in (-1.35, 1.35):
                    star(g, turn, x, 0.35, 0.0, 0.26)
                    g.trace(turn, [(x * 0.92, -0.75), (x * 1.0, 0.1)], 0.0, (0,), 0.06)
            for u in inset(shape, 0.26):
                g.nut(f, u.x, u.y, 0.18, 0.12, "Detail")
        else:
            for x in (-0.42, 0.42):
                g.prism(o, "Hardware", Matrix.Translation(out * (6.0 + x * 1.6) + V((0, 0, -8.72))) @ Matrix.Rotation(a, 4, "Z"), box(-0.1, -0.75, 0.1, 0.75), 0.0, 0.3)
    # The shoe of the crescent and its two side blocks.
    crate(g, [(-2.7, -7.0), (2.7, -7.0), (3.3, -6.2), (3.3, -4.0), (2.3, -3.6), (-2.3, -3.6), (-3.3, -4.0), (-3.3, -6.2)], -8.8, -7.15, 0.8, "Hardware", "Primary")
    for s in (-1, 1):
        crate(g, [(s * 4.1, -5.9), (s * 5.4, -5.0), (s * 5.7, -3.7), (s * 4.0, -3.7)], -8.8, -7.4, 0.8, "Hardware", "Secondary")
        g.vent(frame((s * 1.15, -6.9, -8.02), X, Z) @ Matrix.Rotation(-0.2, 4, "X"), 1.7, 0.75, 2, 0.08, q=o)
        # Two rams tilt the barrels, two hoses feed them.
        g.ram((s * 2.35, 5.7, -7.95), lean(s * 2.6, -12.4, -2.35), 0.46)
        turn = Matrix.Translation((s * 2.35, 5.67, 0)) @ Matrix.Rotation(-s * math.radians(22.5), 4, "Z")
        g.block(k, "Accent", s * 1.7, s * 3.0, 4.75, 6.6, -8.75, -8.35)
        g.prism(k, "Primary", turn, box(-0.75, -0.8, 0.75, 0.8), -8.45, -7.85, 0.82)
        g.hose([(s * 2.3, -3.9, -7.7), (s * 2.7, -3.0, -6.6), (s * 3.3, -2.0, -5.2), lean(s * 3.4, -13.4, 0.5)], 0.38, "Hardware", 2.6)


def build():
    g = Rig("ForbiddenMortar2", PAINTS, MESHES)
    g.b.shine.update(Ivory=(0.0, 0.75), Rock=(0.0, 0.8))
    foot(g)
    under(g, "Secondary", "Primary", 8)
    crescent(g)
    planet(g)
    with g.placed(LEAN):
        barrels(g)
        breech(g)
    rings(g)
    beams(g)
    return g.done((0, 0, -9.62))
