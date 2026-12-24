"""Light's End: an arched spider leg whose high knee is a total eclipse, with black plates over a river of cold violet light that dies on its way down.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The moon grows along the thigh until it covers the light at the knee, and wanes again down the shin. The other two Forbidden
arched legs use the small pieces of this one. What carries the look is built low and clean into `keep` nodes, so the far model is
all of it; stars, inlays, rivets and braids are in `trim` nodes for close up."""

from contextlib import contextmanager

from kit.kit import inset
from kit.remake import linear
from mathutils import kdtree
from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Forbidden"
PLAIN = 10480
PAINTS = dict(
    Primary="#211e30",  # black steel with a breath of violet
    Secondary="#211e30",  # the same black, for the horn and the blades
    Accent="#d6b06a",  # gold
    Copper="#94723e",  # old gold
    Hardware="#0f0f15",
    Detail="#7d7a92",
    Glow="#f0e6ff",
)
GLOW = "#f0e6ff"
CAPS = ("Primary", "Secondary", "Accent", "Detail", "Glow")


def meshes_():
    out = {}
    for node in ("thigh", "shin", "foot"):
        for channel, holds in (("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Copper")), ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",))):
            out[f"{channel}.{node.title()}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes_()

# ---------------------------------------------------------------- light: every point of a Glow mesh has a color of its own

TINTS, TREE, LAMPS = [], [None], []


def hex_(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


def blend(colors, t):
    """A color on the way through these, 0 to 1."""
    t = min(max(t, 0.0), 0.9999) * (len(colors) - 1)
    a, b, u = colors[int(t)], colors[int(t) + 1], t - int(t)
    return tuple(i + (j - i) * u for i, j in zip(a, b))


def tinted(glow):
    paint = linear(glow)

    def shade(at, _normal):
        if TREE[0] is None:
            TREE[0] = kdtree.KDTree(len(TINTS))
            for i, (co, _) in enumerate(TINTS):
                TREE[0].insert(co, i)
            TREE[0].balance()
        color = TINTS[TREE[0].find(at)[1]][1]
        code = "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in color)
        return tuple(min(1, a / b) for a, b in zip(linear(code), paint))

    return shade


SHADES = {"Glow": tinted(GLOW)}


@contextmanager
def tint(color):
    """The light that is built inside gets this color, or what the function says for each of its points."""
    start = [(q, len(q.mesh["Glow"].verts)) for q in LAMPS]
    yield
    for q, n in start:
        verts = q.mesh["Glow"].verts
        verts.ensure_lookup_table()
        for v in verts[n:]:
            TINTS.append((v.co.copy(), color(v.co) if callable(color) else color))


VOID, DEEP, VIOLET, ICE, HOT = (hex_(c) for c in ("#150a30", "#36187a", "#7038e0", "#b790ff", "#f0e6ff"))


def sky(at, size=0.55):
    """A window full of violet clouds."""
    n = 0.5 + 0.9 * noise.noise(V(at) * size) + 0.4 * noise.noise(V(at) * size * 2.6)
    return blend([DEEP, VIOLET, VIOLET, VIOLET, ICE], n * 0.8)


# What the small pieces show in their windows, and the color of a spark. Each of the three legs sets its own in `make`.
THEME = dict(sky=sky, hot=HOT)

# ---------------------------------------------------------------- places


def pol(c, r, a, y=0.0):
    """A point around an axis across the leg, `a` counted from the way out over the top."""
    return V(c) + V((math.cos(a) * r, y, math.sin(a) * r))


def flank(at, s, up=(0, 0, 1)):
    """The plane of a flank, as someone who stands beside the leg sees it."""
    up = V(up)
    return face(at, up.cross(SIDE * s), up, SIDE * s)


def seat(w, t, u, lift=0.0, grow=1.0):
    """A plane on a facet of a shell. Also says which way its x runs along the path."""
    p = on(w, t, u, grow)[0]
    d = on(w, min(1, t + 0.03), u, grow)[0] - on(w, max(0, t - 0.03), u, grow)[0]
    b = on(w, t, min(1, u + 0.05), grow)[0] - on(w, t, max(-1, u - 0.05), grow)[0]
    n = d.cross(b).normalized()
    n = n if n.dot(p - w.at(t)) > 0 else -n
    f = face(p + n * lift, d, b, n)
    return f, (1 if f.to_3x3().col[0].dot(d) > 0 else -1)


def on(w, t, u, grow=1.0, lift=0.0):
    """A point on a shell and the way out of it, u from -1 to 1 across. A path may have a side of its own, as on a cone."""
    a, b = w.size(t)
    n, side, x = w.up(t), getattr(w, "side", SIDE), abs(u)
    v = 1.0 - 0.26 * x / 0.66 if x <= 0.66 else 0.74 - 0.54 * (x - 0.66) / 0.34
    out = (n * (1 - x * 0.5) + side * u * w.lean).normalized() if hasattr(w, "lean") else (n * (1 - x * 0.5) + side * u).normalized()
    return w.at(t) + side * (u * a * grow) + n * (v * b * grow + lift), out


def turn(pts, lean):
    """Mirrors an outline that would look the wrong way."""
    return pts if lean > 0 else [(-x, y) for x, y in pts][::-1]


# ---------------------------------------------------------------- shapes


def skin(q, ch, rows, start=False, end=False):
    """Rings of points joined to an open tube. Its ends stay open where another piece hides them."""
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in r] for r in rows]
    n = len(made[0])
    for low, top in zip(made, made[1:]):
        for i in range(n):
            bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    if start:
        bm.faces.new(made[0][::-1])
    if end:
        bm.faces.new(made[-1])


def husk(q, ch, a, b, prof, sides=12, start=False, end=False, turn_=0.0):
    """Like `lathe`, with open ends."""
    f, long = along(a, b), (V(b) - V(a)).length
    skin(q, ch, [[f @ V((math.cos(TAU * i / sides + turn_) * r, math.sin(TAU * i / sides + turn_) * r, t * long)) for i in range(sides)] for t, r in prof], start, end)


def hoop_(q, ch, c, y0, y1, r0, r1, sides=16, cut=0.0):
    """A ring around an axis across the leg, with a hole in it."""
    prof = [(y0, r0), (y0, r1 - cut), (y0 + cut, r1), (y1 - cut, r1), (y1, r1 - cut), (y1, r0)] if cut else [(y0, r0), (y0, r1), (y1, r1), (y1, r0)]
    rows = [[tuple(pol(c, r, TAU * i / sides, y)) for i in range(sides)] for y, r in prof]
    q.loft(ch, FLAT, [*rows, rows[0]], caps=False)


def sector(q, ch, c, y0, y1, r0, r1, a0, a1, n=3, cut=0.0, taper=1.0):
    """A piece of such a ring. With a `taper` its ends are narrower."""
    rows = []
    for i in range(n + 1):
        a, k = a0 + (a1 - a0) * i / n, taper if i in (0, n) else 1.0
        m, w = (r0 + r1) / 2, (r1 - r0) / 2 * k
        prof = [(y0, m - w), (y0, m + w), (y1 - cut, m + w), (y1, m + w - cut), (y1, m - w + cut), (y1 - cut, m - w)] if cut else [(y0, m - w), (y0, m + w), (y1, m + w), (y1, m - w)]
        rows.append([tuple(pol(c, r, a, y)) for y, r in prof])
    q.loft(ch, FLAT, rows)


def slab_(q, ch, f, outline, z0, z1, cut=0.0):
    """A plain slab between two heights of a plane."""
    rows = [[f @ V((p[0], p[1], z0)) for p in outline], [f @ V((p[0], p[1], z1 - cut)) for p in outline]]
    if cut:
        rows.append([f @ V((p[0], p[1], z1)) for p in inset(outline, cut)])
    skin(q, ch, rows, True, True)


def trimmed(q, f, outline, t=0.45, lip_=0.14, ch="Primary", rim="Accent", cut=0.14, back=True):
    """A black plate in a thin gold tray, so that its edge shines on every side."""
    wide = inset(outline, -lip_)
    rows = [[f @ V((p[0], p[1], z)) for p in wide] for z in (0.0, t * 0.6)]
    skin(q, rim, rows, False, True)
    if back:
        bm = q.mesh["Hardware"]
        facing(bm, bm.faces.new([bm.verts.new(p) for p in rows[0]][::-1]), f.to_3x3() @ V((0, 0, -1)))
    top = [[f @ V((p[0], p[1], z)) for p in o] for o, z in ((outline, t * 0.5), (outline, t - cut), (inset(outline, cut), t))]
    skin(q, ch, top, False, True)


def rimmed(q, f, outline, z=0.0, wide=0.14, high=0.26, ch="Accent"):
    """A thin gold frame on the edge of an outline."""
    b = inset(outline, wide)
    skin(q, ch, [[f @ V((p[0], p[1], h)) for p in s] for s, h in ((outline, z - 0.05), (outline, z + high), (b, z + high), (b, z - 0.05))])


def pane(k, m, f, outline, z=0.0, tone=None, stars=4, seed=1, frame_=True):
    """A window that light shows through, in a gold frame, with stars in it."""
    with tint(tone or THEME["sky"]):
        bm = k.mesh["Glow"]
        edge = [bm.verts.new(f @ V((p[0], p[1], z + 0.1))) for p in outline]
        top = bm.verts.new(f @ V((sum(p[0] for p in outline) / len(edge), sum(p[1] for p in outline) / len(edge), z + 0.16)))
        for i, v in enumerate(edge):
            bm.faces.new((v, edge[(i + 1) % len(edge)], top))
        bm.faces.new(edge[::-1])
    if frame_:
        rimmed(k, f, inset(outline, -0.08), z)
    dice = random.Random(seed)
    mid = sum((V((p[0], p[1])) for p in outline), V((0, 0))) / len(outline)
    with tint(THEME["hot"]):
        for _ in range(stars):
            p = mid.lerp(V(outline[dice.randrange(len(outline))]), dice.uniform(0.1, 0.72))
            r = dice.choice((0.05, 0.07, 0.11))
            slab_(m, "Glow", f, [(p.x + r, p.y), (p.x, p.y + r), (p.x - r, p.y), (p.x, p.y - r)], z + 0.12, z + 0.22)


def inlay(m, f, pts, z, w=0.09, ch="Accent", dots=(0, -1)):
    """A thin gold line on a plate with a stud at its ends. Only close up."""
    pts = [V((p[0], p[1])) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized() * w / 2
        n = V((-d.y, d.x))
        skin(m, ch, [[f @ V((*p, h)) for p in (a - d - n, b + d - n, b + d + n, a - d + n)] for h in (z - 0.04, z + 0.07)], False, True)
    for i in dots:
        p = pts[i]
        husk(m, ch, f @ V((p.x, p.y, z - 0.03)), f @ V((p.x, p.y, z + 0.13)), [(0, w * 1.8), (1, w * 1.4)], 8, end=True)


def nut(m, f, x, y, z, r=0.2, ch="Accent"):
    """A six-sided bolt on a dark washer. Only close up."""
    at, way = f @ V((x, y, z)), (f.to_3x3() @ V((0, 0, 1))).normalized()
    husk(m, "Hardware", at - way * 0.08, at + way * r * 0.3, [(0, r * 1.5), (1, r * 1.35)], 8, end=True)
    husk(m, ch, at, at + way * r * 0.9, [(0, r), (1, r * 0.8)], 6, end=True)


# How far the columns of a plate are from its middle.
COLUMNS = (-0.66, 0.0, 0.66)


def strip(q, ch, rings, floor=False):
    """A plate from rows of points across it. Without a floor it is open underneath, where something hides it."""
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(made[0])
    for low, top in zip(made, made[1:]):
        for i in range(n if floor else n - 1):
            bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    bm.faces.new(made[0][::-1])
    bm.faces.new(made[-1])


def rising(rows, rise):
    """How far each row stands up: the far end of a plate lies over the start of the next one."""
    t0, t1 = rows[0][0], rows[-1][0]
    return [rise * (t - t0) / (t1 - t0) for t, _, _ in rows]


def sheet(q, ch, w, rows, lo, hi, cut=0.12, rise=0.0, floor=False):
    """A curved plate on a path. `rows` are (t, left, right): how far it reaches across there, from -1 to 1. `lo` and `hi` are how
    far its floor and its top are over the shell."""
    rings = []
    for i, ((t, left, right), up) in enumerate(zip(rows, rising(rows, rise))):
        a = max(w.size(t)[0], 0.3)
        e = min(cut / a, (right - left) * 0.3)
        k = 0.6 if i in (0, len(rows) - 1) else 1.0

        def spot(u, h):
            p, n = on(w, t, max(-1.0, min(1.0, u)))
            return p + n * (h + up)

        ring = [spot(left, lo), spot(left, lo + (hi - lo) * k * 0.7)]
        ring += [spot(max(left + e, min(right - e, u)), lo + (hi - lo) * k) for u in (left + e, *COLUMNS, right - e)]
        ring += [spot(right, lo + (hi - lo) * k * 0.7), spot(right, lo)]
        rings.append(ring)
    strip(q, ch, rings, floor)


def tray(q, ch, w, rows, lo, hi, side=0.12, end=0.16, rise=0.0):
    """The gold under such a plate: it shows as a thin edge all around it."""
    rings, floor, mids, long = [], [], [], sum((b - a).length for a, b in zip(w.path, w.path[1:]))
    for i, ((t, left, right), up) in enumerate(zip(rows, rising(rows, rise))):
        a = max(w.size(t)[0], 0.3)
        t = t - end / long if i == 0 else t + end / long if i == len(rows) - 1 else t
        left, right = max(-1.0, left - side / a), min(1.0, right + side / a)
        ring, under = [], []
        for u in (left, *(max(left, min(right, u)) for u in COLUMNS), right):
            p, n = on(w, min(1, max(0, t)), u)
            over = getattr(w, "side", SIDE) * (math.copysign(side, u) if abs(u) >= 0.999 else 0)
            ring.append(p + n * (hi + up) + over)
            under.append(p + n * (lo + up) + over)
        rings.append([under[0], *ring, under[-1]])
        floor.append(under)
        mids.append(w.at(t))
    bm = q.mesh[ch]
    for r, u in ((rings[0], floor[0]), (rings[-1], floor[-1])):  # the edge at both ends, as thick as the plate
        top, low = [bm.verts.new(p) for p in r[1:-1]], [bm.verts.new(p) for p in u]
        for j in range(4):
            bm.faces.new((low[j], low[j + 1], top[j + 1], top[j]))
    quilt(q, ch, rings, mids)
    quilt(q, "Hardware", floor, mids, -1)


def plane_(at, x, n):
    """A plane from its way along and its way out."""
    n = V(n).normalized()
    x = (V(x) - n * V(x).dot(n)).normalized()
    f = Matrix((x, n.cross(x), n)).transposed().to_4x4()
    f.translation = V(at)
    return f


def facing(bm, f, way):
    """Says which way an open face looks. `make` puts that right before hidden faces are taken out: Blender guesses, often wrong."""
    f.normal_update()
    layer = bm.faces.layers.float_vector["way"]
    f[layer] = f.normal if f.normal.dot(way) > 0 else -f.normal


def quilt(q, ch, rows, mids, side=1):
    """An open patch of faces through rows of points. It looks away from the middle of each row, or toward it with a `side` of -1."""
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b, mid, more in zip(made, made[1:], mids, mids[1:]):
        for i in range(len(a) - 1):
            f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            facing(bm, f, (f.calc_center_median() - (mid + more) / 2) * side)


def seen_right(part):
    """Turns the open faces the way they should look, just before the hidden faces of a node are taken out."""
    trim = part.trim_hidden

    def trim_hidden():
        for bm in part.mesh.values():
            layer = bm.faces.layers.float_vector.get("way")
            bm.normal_update()
            bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(f[layer]) < 0])
            bm.faces.layers.float_vector.remove(layer)
            bm.normal_update()
        return trim()

    for bm in part.mesh.values():
        bm.faces.layers.float_vector.new("way")
    part.trim_hidden = trim_hidden


def arrow(t0, t1, wide=1.0, point=0.3, start=0.86):
    """A plate whose far end is drawn out to a point over the next one."""
    n = t1 - t0
    return [(t0, -wide * start, wide * start), (t0 + n * 0.62, -wide, wide), (t0 + n * 0.8, -wide * 0.74, wide * 0.74), (t1, -point, point)]


def scale_(k, m, w, rows, ch="Primary", thick=0.5, light=None, rise=0.0):
    """One scale of the armor: gold tray, black plate, and a cold edge of light that looks out under its far end."""
    if light:
        n = rows[-1][0] - rows[0][0]
        up = rising(rows, rise)
        with tint(light):
            rings = []
            for (t, l, r), h, more in zip(rows[-3:], up[-3:], (0.05, 0.13, 0.13)):
                c = [on(w, min(1, t + n * more), max(-1.0, min(1.0, u))) for u in (l * 1.02, (l + r) / 2 - (r - l) * 0.22, (l + r) / 2 + (r - l) * 0.22, r * 1.02)]
                rings.append([p + q * h for p, q in c])
            rings.append([p + q * (up[-1] - 0.3) for p, q in c])
            quilt(k, "Glow", rings, [w.at(min(1, r[0] + n * 0.1)) for r in (*rows[-3:], rows[-1])])
    tray(k, "Accent", w, rows, -0.12, thick * 0.55, rise=rise)
    sheet(k, ch, w, rows, thick * 0.3, thick, rise=rise)


def river(k, m, w, tone, wide=0.95, high=0.6, steps=8, start=0.0, end=1.0):
    """The light under the plates: a ribbon with a bright vein down each flank, held in dark ribs."""
    path = [start + (end - start) * i / steps for i in range(steps + 1)]
    shape = ((-1, 0.4), (1, 0.4), (1, -0.4), (0.5, -1.0), (-0.5, -1.0), (-1, -0.4))

    def ring(t, g=1.0):
        c, n, a = w.at(t), w.up(t), min(1.0, w.size(t)[0] * 0.75) * wide
        return [c + SIDE * u * a * g + n * v * high * g for u, v in shape]

    rows, dark = [ring(t) for t in path], {}
    for r in rows:  # its keel is darker than its flanks
        for p, g in zip(r, (0.1, 0.1, 0.3, 0.95, 0.95, 0.3)):
            dark[tuple(round(x, 2) for x in p)] = g
    with tint(lambda at: blend([tone(at), VOID], 0.8 * dark.get(tuple(round(x, 2) for x in at), 0.3))):
        solid(k, "Glow", rows)
    for i in range(steps * 3):  # thin black hoops cut it into cells, close up
        r = ring(start + (end - start) * (i + 0.5) / (steps * 3), 1.05)
        pipe(m, "Hardware", [*r[1:], r[0]], 0.075, 4, 1)
    with tint(lambda at: blend([tone(at), THEME["hot"]], 0.7)):
        for s in (-1, 1):
            pipe(k, "Glow", [w.at(t) + SIDE * s * min(1.0, w.size(t)[0] * 0.75) * wide for t in path[:: 2]], 0.15, 3, 1)


def stay_(k, m, a, b, r=0.34, sides=5):
    """A strut with a gold foot on both ends and a knuckle in its middle."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    husk(k, "Hardware", a, b, [(0, r), (1, r)], sides)
    for e, s in ((a, 1), (b, -1)):
        husk(k, "Accent", e - d * s * 0.1, e + d * s * 0.38, [(0, r * 1.8), (1, r * 1.45)], sides, False, True)
    if (b - a).length > 1.8:
        for t in (0.38, 0.5, 0.62):
            c = a.lerp(b, t)
            husk(m, "Detail", c - d * 0.12, c + d * 0.12, [(0, r), (0.2, r * 1.35), (0.8, r * 1.35), (1, r)], 12)


def moon(k, m, f, r, phase, tone=ICE):
    """A moon in a gold ring. `phase` runs from 0, a new moon, to 1, a full one."""
    sides = 10
    rows = [[f @ V((math.cos(TAU * i / sides) * q, math.sin(TAU * i / sides) * q, h)) for i in range(sides)] for q, h in ((r * 1.17, -0.1), (r * 1.15, 0.4), (r * 0.96, 0.34))]
    skin(k, "Accent", rows)
    disc = k.mesh["Hardware"]
    facing(disc, disc.faces.new([disc.verts.new(f @ V((x, y, 0.32))) for x, y in poly(sides, r * 0.97)]), f.to_3x3() @ V((0, 0, 1)))
    if phase > 0:
        n, inner = 4, 1 - 2 * phase
        rows = []
        for i in range(n + 1):
            a = math.pi / 2 - math.pi * i / n
            y, x = math.sin(a) * r * 0.86, max(math.cos(a) * r * 0.86, 0.03)
            rows.append([f @ V((p, y, h)) for p, h in ((x * inner - 0.02, 0.26), (x * inner - 0.02, 0.48), (x, 0.48), (x, 0.26))])
        with tint(lambda at: blend([VIOLET, tone, HOT], 0.55 + 0.8 * noise.noise(at * 0.9))):
            solid(k, "Glow", rows)
    for i in range(8):  # small claws hold it, close up
        a = TAU * i / 8 + 0.2
        p = f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 1.13, 0, 0))
        slab_(m, "Hardware", p, box(-r * 0.05, -0.08, r * 0.1, 0.08), 0, 0.5, 0.04)


def clamp_(q, ch, c, d, half, r, sides=8, fine=False):
    """A ring around a rod: a wall on both sides and the band between them."""
    husk(q, ch, c - d * half, c + d * half, [(0, r * 0.78), (0.3, r), (0.7, r), (1, r * 0.78)] if fine else [(0, r * 0.7), (0.5, r), (1, r * 0.7)], sides)


def ram_(k, m, a, b, r=0.58, share=0.56):
    """A ram: dark barrel in gold clamps, a bright rod with a gold sleeve, and an eye on a pin at both ends."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    mid = a.lerp(b, share)
    long = (mid - a).length
    husk(k, "Hardware", a, mid, [(0, r), (1, r)], 8, False, True)
    husk(k, "Detail", mid - d * 0.1, b, [(0, r * 0.55), (1, r * 0.55)], 5)
    for t in (0.22, 0.6, 0.96):
        clamp_(k, "Accent", a.lerp(mid, t), d, 0.3, r * 1.3, 7)
    clamp_(k, "Accent", mid.lerp(b, 0.5), d, 0.28, r * 0.9, 5)
    for e in (a, b):
        lathe(k, "Hardware", e - SIDE * r * 1.2, e + SIDE * r * 1.2, [(0, r * 0.95), (1, r * 0.95)], 7)
        for s in (-1, 1):
            nut(m, flank(e + SIDE * s * r * 1.2, s), 0, 0, 0, r * 0.45)
    for i in range(int(long / 0.6)):  # cooling rings between the clamps, close up
        t = (i + 0.5) / int(long / 0.6)
        if min(abs(t - q) for q in (0.22, 0.6, 0.96, 0.0)) > 0.09:
            c = a.lerp(mid, t)
            husk(m, "Primary", c - d * 0.13, c + d * 0.13, [(0, r * 1.0), (0.3, r * 1.12), (0.7, r * 1.12), (1, r * 1.0)], 14)
    side = d.cross(SIDE).normalized()
    pipe(m, "Copper", [a + d * 0.9 + side * r * 1.35, a.lerp(mid, 0.5) + side * r * 1.5, mid - d * 0.3 + side * r * 1.35], 0.1, 6, 3)


def cable(k, m, pts, r=0.27, every=2.6):
    """A braided cable with gold clamps and a nut on both ends."""
    path = pipe(k, "Hardware", [V(p) for p in pts], r * 1.1, 3, 2)
    gone = every * 0.4
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.2:
            gone = 0.0
            d = (b - a).normalized()
            lathe(k, "Accent", b - d * 0.22, b + d * 0.22, [(0, r * 1.7), (1, r * 1.7)], 4)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        husk(k, "Accent", e - d * 0.25, e + d * 0.6, [(0, r * 1.8), (1, r * 1.4)], 5, False, True)
    fine = curve([V(p) for p in pts], 6)
    long = sum((b - a).length for a, b in zip(fine, fine[1:]))
    count = int(long / 0.3)
    for i in range(count):
        x = (i + 0.5) / count * (len(fine) - 1)
        a, b = fine[int(x)], fine[min(int(x) + 1, len(fine) - 1)]
        if (b - a).length > 0.01:
            at, d = a.lerp(b, x - int(x)), (b - a).normalized()
            husk(m, "Primary", at - d * 0.07, at + d * 0.07, [(0, r * 1.0), (0.5, r * 1.2), (1, r * 1.0)], 8)


def bone(k, m, a, b, wide=0.95, high=1.05, clamps=4):
    """The black bone of a segment, with gold clamps around it and a ladder of ribs on its flanks close up."""
    a, b = V(a), V(b)
    f, n, c = along(a, b, (0, 1, 0)), (b - a).length, min(wide, high) * 0.4
    skin(k, "Hardware", [[f @ V((x, y, z)) for x, y in box(-wide, -high, wide, high, c)] for z in (0, n)], True, True)
    for i in range(clamps):
        z = n * (i + 0.5) / clamps
        skin(k, "Accent", [[f @ V((x * s, y * s, z + dz)) for x, y in box(-wide, -high, wide, high, c)] for dz, s in ((-0.3, 0.92), (0.0, 1.18), (0.3, 0.92))])
        for dz in (-0.36, 0.36):
            skin(m, "Detail", [[f @ V((x * s, y * s, z + dz + e)) for x, y in box(-wide, -high, wide, high, c)] for e, s in ((-0.07, 0.95), (-0.07, 1.08), (0.07, 1.08), (0.07, 0.95))])
    for i in range(int(n / 0.8)):
        z = 0.4 + 0.8 * i
        if min(abs(z - n * (j + 0.5) / clamps) for j in range(clamps)) < 0.7:
            continue
        skin(m, "Primary", [[f @ V((x * s, y * s, z + dz)) for x, y in box(-wide, -high, wide, high, c)] for dz, s in ((-0.2, 1.0), (-0.14, 1.07), (0.14, 1.07), (0.2, 1.0))])


def belt_(q, ch, c, y0, y1, r, deep=0.86, sides=12):
    """A ring that stands out from a barrel across the leg."""
    husk(q, ch, c + SIDE * y0, c + SIDE * y1, [(0, r * deep), (0, r), (1, r), (1, r * deep)], sides)


def hinge(k, m, at, r, half, ch="Primary", sides=10):
    """A joint across the leg: a black barrel, two armored flanges with gold edges, and a gold crown wheel on both ends."""
    at = V(at)
    husk(k, "Hardware", at - SIDE * half * 0.5, at + SIDE * half * 0.5, [(0, r * 0.86), (1, r * 0.86)], sides)
    belt_(k, "Accent", at, -half * 0.12, half * 0.12, r * 1.0, 0.84, sides)
    for s in (-1, 1):
        a, b = at + SIDE * s * half * 0.42, at + SIDE * s * half
        husk(k, ch, a, b, [(0, r * 0.84), (0, r), (0.85, r), (1, r * 0.84)], sides, False, True)
        belt_(k, "Accent", at, s * half * 0.6, s * half * 0.74, r * 1.08, 0.9, sides)
        husk(k, "Accent", b - SIDE * s * 0.1, b + SIDE * s * 0.22, [(0, r * 0.7), (1, r * 0.66)], sides, False, True)
        husk(k, "Hardware", b + SIDE * s * 0.1, b + SIDE * s * 0.4, [(0, r * 0.5), (1, r * 0.46)], 10, False, True)
        for i in range(20):  # the teeth of the crown wheel
            a = TAU * i / 20
            slab_(m, "Accent", flank(pol(b, r * 0.72, a, 0), s), box(-0.09, -0.09, 0.09, 0.09), 0.0, 0.18)
        for i in range(16):
            a = TAU * i / 16
            o = V((math.cos(a), 0, math.sin(a)))
            pipe(m, "Detail", [at + SIDE * s * half * 0.16 + o * r * 0.86, at + SIDE * s * half * 0.4 + o * r * 0.86], 0.1, 6, 1)


def bearing(k, m, r=3.1, ch="Primary"):
    """The round black bearing that joins the mech, a star window in the face that looks at it, and the hip drum beside it."""
    x = lambda d: HIP + V((d, 0, 0))
    husk(k, "Hardware", x(0.25), x(1.7), [(0, r * 0.9), (0.2, r), (0.8, r), (1, r * 0.9)], 15, True, True)
    skin(k, "Accent", [[V((-15 + d, math.cos(TAU * i / 15) * q, math.sin(TAU * i / 15) * q)) for i in range(15)] for d, q in ((0.35, r * 0.92), (0.0, r * 0.88), (0.0, r * 0.68), (0.35, r * 0.66))])
    husk(k, "Accent", x(0.3), x(0.02), [(0, r * 0.3), (1, r * 0.24)], 8, False, True)
    f = face(x(0.25), (0, 1, 0), (0, 0, 1), (-1, 0, 0))
    for i in range(4):
        g = f @ Matrix.Rotation(TAU * (i + 0.5) / 4, 4, "Z")
        pane(k, m, g, [(r * 0.33, -r * 0.13), (r * 0.6, -r * 0.27), (r * 0.6, r * 0.27), (r * 0.33, r * 0.13)], 0, stars=5, seed=i + 3, frame_=False)
        rimmed(m, g, [(r * 0.31, -r * 0.13), (r * 0.62, -r * 0.29), (r * 0.62, r * 0.29), (r * 0.31, r * 0.13)], 0.0)
    husk(k, "Accent", x(1.6), x(2.0), [(0, r * 0.8), (1, r * 0.76)], 12, False, True)
    for i in range(32):
        a = TAU * i / 32
        o = V((0, math.cos(a), math.sin(a)))
        slab_(m, "Accent", face(x(0.95) + o * (r - 0.05), (1, 0, 0), o.cross(V((1, 0, 0))), o), box(-0.3, -0.13, 0.3, 0.13), 0, 0.2, 0.05)
    for i in range(12):
        a = TAU * i / 12
        nut(m, f, math.cos(a) * r * 0.79, math.sin(a) * r * 0.79, 0.1, 0.15, "Detail")
    hinge(k, m, x(2.9), 1.95, 2.9, ch)


# ---------------------------------------------------------------- Light's End

# The arch of plates over the thigh, which runs past the knee; the plates of the shin; the crescent blade in front of it.
CREST = Way([P(-10.7, 5.0), P(-7.8, 9.6), P(-3.9, 14.0), P(0.9, 17.35), P(5.6, 19.2)], [(1.4, 0.8), (2.15, 1.2), (2.35, 1.25), (2.15, 1.1), (1.5, 0.75), (0.2, 0.15)], CROWN)
SHANK = Way([P(5.0, 15.0), P(8.3, 9.6), P(10.0, 3.6), P(10.9, -3.6)], [(1.2, 0.8), (2.0, 1.3), (2.1, 1.3), (1.8, 1.15), (1.2, 0.8)], (1, 0, 0.3))
RING, EDGE = 3.6, 4.4  # the broken ring around the eclipse


def dusk(at):
    """The light is brightest at the knee and gone at the foot."""
    d = (V((at.x, 0, at.z)) - KNEE).length
    rough = 0.16 * noise.noise(V(at) * 0.7)
    if at.x < 2.5 and at.z > -1:
        return blend([ICE, VIOLET, VIOLET, VIOLET, DEEP], d / 19 + rough)
    return blend([ICE, VIOLET, VIOLET, DEEP, VOID, VOID], d / 24 + rough)


def crest_plate(k, m, w, t0, t1, seed, window=True, fin=0.0, rise=0.45, light=None, ch="Primary", rows=None):
    """One scale of the arch with a window on both cheeks, a gold fin on its spine, and inlays close up."""
    n = t1 - t0
    scale_(k, m, w, rows or arrow(t0, t1), ch, 0.5, dusk if light is None else light, rise)
    a, b = w.size(t0 + n * 0.4)
    long = (w.at(t1) - w.at(t0)).length
    for s in (-1, 1):
        f, lean = seat(w, t0 + n * 0.36, s * 0.36, 0.5 + rise * 0.36)
        h, x = a * 0.24, long * 0.23
        if window:
            pane(k, m, f, turn([(-x, -h * 0.9), (x, -h), (x * 0.86, h), (-x, h * 0.9)], lean), 0, stars=5, seed=seed + (s > 0))
        else:  # a slim gold bar where the plate is too short for a window
            slab_(k, "Accent", f, turn([(-x, -0.13), (x, -0.22), (x, 0.1), (-x, 0.13)], lean), -0.15, 0.2)
        f, lean = seat(w, t0 + n * 0.36, s * 0.84, 0.48 + rise * 0.36)
        inlay(m, f, [(-long * 0.24, 0.22), (-long * 0.1, -0.16), (long * 0.16, -0.16), (long * 0.26, 0.12)], 0, 0.07)
        for q in (0.2, 0.58):
            f, _ = seat(w, t0 + n * q, s * 0.9, 0.48 + rise * q)
            nut(m, f, 0, 0, 0, 0.15)

    def over(q, u):
        p, o = on(w, t0 + n * q, u)
        return p + o * (0.5 + rise * q)

    # a seam across the plate, and one along both of its edges
    for q in (0.1, 0.67):
        pipe(m, "Copper", [over(q, u) for u in (-0.86, -0.66, 0.0, 0.66, 0.86)], 0.055, 4, 1)
    for s in (-1, 1):
        pipe(m, "Copper", [over(q, s * u) for q, u in ((0.1, 0.86), (0.35, 0.93), (0.62, 0.93), (0.67, 0.86))], 0.055, 4, 1)
    if fin:
        up, d = w.up(t0 + n * 0.45), w.way(t0 + n * 0.45)
        c = [w.at(t0 + n * q) + w.up(t0 + n * q) * (w.size(t0 + n * q)[1] + 0.38 + rise * q) for q in (0.12, 0.55, 0.86)]
        side = getattr(w, "side", SIDE)
        solid(k, "Accent", [[c[0] + side * s * 0.17, c[2] + side * s * 0.12, c[2] + up * fin + d * 0.45 + side * s * 0.04, c[1] + up * fin * 0.42 + side * s * 0.08] for s in (1, -1)])


def belly(k, m, w, q, half, near, far, up, seed):
    """A burning window on the floor of a plate that stands free, with a gold line on both sides."""
    d, a = w.way(q), w.size(q)[0]
    f = face(w.at(q) + w.up(q) * (w.size(q)[1] * 0.76 - 0.1 + up), d, getattr(w, "side", SIDE), -w.up(q))
    lean = 1 if f.to_3x3().col[0].dot(d) > 0 else -1
    pane(k, m, f, turn([(-half, -a * near), (half, -a * far), (half, a * far), (-half, a * near)], lean), 0.0, stars=5, seed=seed)
    for s in (-1, 1):
        inlay(m, f, [(-half * lean, s * a * (near + 0.17)), (half * lean, s * a * (far + 0.17))], 0.0)


# The horn over the hip: a black claw that grows out of the joint and bends back over the bearing.
HORN = Way([P(-12.1, 0.6), P(-11.85, 3.2), P(-11.8, 5.6), P(-12.3, 7.9), P(-13.4, 9.6), P(-14.95, 10.4)], [(2.25, 1.6), (1.7, 1.36), (1.36, 1.12), (1.02, 0.88), (0.64, 0.56), (0.04, 0.04)], (1, 0, 0.25))
HOOK = ((0, 1.1), (0.58, 0.78), (1.0, 0.1), (0.74, -0.62), (0, -0.95), (-0.74, -0.62), (-1.0, 0.1), (-0.58, 0.78))


def sting(k, m):
    """Three black plates that lie over one another like the scales of a claw, cold light under each edge, and a long black point."""

    def around(t, g, drop=0.0):
        """A ring around the claw. With a `drop` it leans with the bend, and its front is drawn out to a point."""
        out = []
        for u, v in HOOK:
            q = t + drop * (0.45 * v + (0.9 if u == 0 and v > 0 else 0.0))
            c, n, (a, b) = HORN.at(q), HORN.up(q), HORN.size(q)
            out.append(c + SIDE * u * a * g + n * v * b * g)
        return out

    cuts = ((0.0, 0.25, 1.1, 1.1), (0.22, 0.43, 0.94, 1.12), (0.4, 0.57, 0.92, 1.14))
    lean = 0.12
    for i, (t0, t1, g0, g1) in enumerate(cuts):
        n = t1 - t0
        ring = lambda q: around(t0 + n * q, g0 + (g1 - g0) * q, lean * min(1.0, q * 1.6))
        rows = [ring(q) for q in (0.0, 0.45, 0.94)]
        skin(k, "Secondary", rows, True, True)
        solid(k, "Accent", [ring(0.9), around(t1 - 0.012, g1 + 0.09, lean), around(t1 + 0.004, g1 + 0.08, lean)])
        with tint(lambda at: blend([VIOLET, VIOLET, ICE], (at.z - 3.5) / 9)):
            solid(k, "Glow", [around(t1 - 0.03, g1 - 0.08, lean), around(t1 + 0.028, g1 - 0.05, lean)])
        # a gold thorn on its back, and close up a gold line that follows the bend on both flanks
        up, d, c = HORN.up(t0 + n * 0.6), HORN.way(t0 + n * 0.6), [r[0] for r in rows]
        solid(k, "Accent", [[c[0].lerp(c[1], 0.7) + SIDE * x * 0.15, c[2] + SIDE * x * 0.11, c[2] + up * 0.5 + d * 0.3 + SIDE * x * 0.03, c[1].lerp(c[2], 0.35) + up * 0.22 + SIDE * x * 0.08] for x in (1, -1)])
        for j in (2, 6):
            pipe(m, "Accent", [r[j] for r in rows], 0.1, 4, 1)
        for j in (1, 3, 5, 7):  # close up: fine seams along the edges, and studs over the gold
            pipe(m, "Copper", [r[j] for r in rows], 0.055, 4, 1)
        o = ring(0.8)
        for j, e in enumerate(o):
            f = o[(j + 1) % 8]
            rivet_(m, (e + f) / 2, (e + f) / 2 - HORN.at(t0 + n * 0.8), 0.13)
        for x, j in ((1, 2), (-1, 6)):  # an inlay that ends in a stud, on the wide facets of each flank
            for j1 in (j - x, j + x):
                e = [r[j].lerp(r[j1 % 8], q) for r, q in zip((ring(0.0), ring(0.33), ring(0.66)), (0.7, 0.55, 0.3))]
                pipe(m, "Accent", e, 0.06, 4, 1)
                rivet_(m, e[2], e[2] - HORN.at(t0 + n * 0.66), 0.12)
    # the point: a black blade with a gold line on its back and a ring where it starts
    solid(k, "Hardware", [around(t, g) for t, g in ((0.52, 0.92), (0.72, 1.0), (0.84, 1.0), (0.93, 1.0), (1.0, 1.0))])
    pipe(k, "Accent", [around(t, 1.03)[0] for t in (0.68, 0.76, 0.85, 0.94)], 0.13, 3, 1)
    for t in (0.72, 0.765, 0.81, 0.855):
        r = around(t, 1.05)
        pipe(m, "Primary", [*r, r[0]], 0.07, 4, 1)
    # its root: two claws of armor that hold the barrel of the joint, with gold edges
    c = HIP + V((2.9, 0, 0))
    for s in (-1, 1):
        for q, ch, r1, w, a0 in ((m, "Accent", 2.14, 0.42, -0.62), (k, "Secondary", 2.28, 0.3, -0.52)):
            sector(q, ch, c, *sorted((s * (1.46 - w), s * (1.46 + w))), 1.7, r1, a0, 1.5, 4)
        for a in (-0.3, 0.3):
            nut(m, face(pol(c, 2.28, a, s * 1.46), SIDE, V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a)))), 0, 0, 0, 0.13)


def thigh(k, m):
    bearing(k, m)
    bone(k, m, th(2.6), th(18.8), 0.95, 1.0, 4)
    # The fork that holds the knee, one cheek on each side of its barrel.
    for s in (-1, 1):
        f = flank(th(18.4, 0, s * 1.45), s, CROWN)
        lean = 1 if f.to_3x3().col[0].dot(CLIMB) > 0 else -1
        trimmed(k, f, turn([(-3.0, -0.95), (1.6, -1.55), (2.6, -0.6), (2.6, 0.6), (1.6, 1.55), (-3.0, 0.95)], lean), 0.5)
        for x, y in ((-2.4, 0.5), (-2.4, -0.5), (-1.0, 0.7), (-1.0, -0.7)):
            nut(m, f, x * lean, y, 0.5, 0.17)
    river(k, m, CREST, dusk, 0.95, 0.75, 7, 0.02, 0.86)
    cuts = ((0.04, 0.22), (0.2, 0.42), (0.4, 0.62), (0.6, 0.81), (0.79, 0.985))
    for i, (t0, t1) in enumerate(cuts):
        crest_plate(k, m, CREST, t0, t1, 10 + 3 * i, i < 4, (0.0, 0.7, 0.9, 0.8, 0.0)[i], 0.45 if i < 4 else 0.0, None if i < 4 else False)
    belly(k, m, CREST, 0.89, 0.8, 0.55, 0.3, 0.0, 210)
    for t, q in ((4.0, 0.03), (8.8, 0.27), (13.8, 0.49)):
        stay_(k, m, th(t, 0.8), CREST.at(q) - CREST.up(q) * 0.5, 0.42)
    # The moon grows toward the knee.
    for i, t in enumerate((6.7, 10.0, 13.3)):
        for s in (-1, 1):
            moon(k, m, flank(th(t, 0, s * 1.0), s) @ Matrix.Rotation(0.5 * s, 4, "Z"), 0.95, (0.2, 0.5, 0.82)[i])
    sting(k, m)
    a, b = th(4.2, -2.3), th(16.4, -3.0)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
        cable(k, m, [th(5.9, 0.7, s * 1.35), th(7.6, 1.5, s * 1.5), th(11.0, 1.3, s * 1.45), th(15.0, 1.6, s * 1.5), th(17.4, 1.2, s * 1.6)], 0.24)
    for p, q in ((th(4.4, -0.6), a), (th(16.2, -0.6), b)):
        stay_(k, m, p, q, 0.5)
        husk(k, "Detail", q - SIDE * 2.1, q + SIDE * 2.1, [(0, 0.3), (1, 0.3)], 6, True, True)
    # a black keel plate on the floor of the bone, between the rams
    for t in (7.2, 10.4, 13.6):
        f = face(th(t, -0.98), CLIMB, SIDE, -CROWN)
        trimmed(k, f, box(-1.2, -0.62, 1.2, 0.62, 0.3), 0.36, 0.1, back=False)
        for x in (-0.8, 0.8):
            nut(m, f, x, 0, 0.36, 0.14)


def eclipse(k, m, s):
    """The heart of the leg, on one flank of the knee: a black moon that covers a burning light, in a broken ring of armor."""
    c, spot = KNEE, lambda r, a, d: pol(KNEE, r, a, s * d)
    out, on_way = lambda a: V((math.cos(a), 0, math.sin(a))), lambda a: V((-math.sin(a), 0, math.cos(a)))
    # the dark dish behind the light, on the barrel of the joint
    husk(k, "Hardware", c + SIDE * s * 1.85, c + SIDE * s * 2.4, [(0, 2.2), (0.5, 3.35), (1, 3.35)], 15, True, True)

    hoop_(m, "Accent", c, *sorted((s * 1.98, s * 2.2)), 2.7, 2.95, 40)
    for i in range(20):  # ribs on the back of the dish
        a = TAU * i / 20
        pipe(m, "Detail", [spot(2.2, a, 1.88), spot(3.2, a, 2.1)], 0.09, 6, 1)

    # the corona: a white rim, a pale glow around it, and streamers that go dark at their tips
    def fire(at):
        return blend([HOT, ICE, VIOLET, VIOLET, VIOLET, DEEP], (V((at.x - c.x, 0, at.z - c.z)).length - 2.4) / 1.6)

    n = 14
    long = [4.0, 3.1, 3.45, 3.05, 3.7, 3.2, 3.05, 3.9, 3.1, 3.5, 3.1, 3.3, 3.75, 3.1]
    with tint(fire):
        bm = k.mesh["Glow"]
        for i in range(n):
            a, h = TAU * i / n + 0.42, TAU / n / 2
            v = [bm.verts.new(p) for p in (spot(2.1, a - h, 2.55), spot(2.72, a - h, 2.5), spot(long[i], a + 0.06, 2.46), spot(2.72, a + h, 2.5), spot(2.1, a + h, 2.55), spot(2.72, a, 2.8), spot(2.1, a, 2.8))]
            for q in ((0, 1, 5, 6), (1, 2, 5), (2, 3, 5), (3, 4, 6, 5)):
                bm.faces.new([v[j] for j in q])
        for i in range(48):  # finer threads over them, close up
            a = TAU * (i + 0.5) / 48
            horn(m, "Glow", [spot(2.4, a, 2.75), spot(2.85, a + 0.05, 2.78), spot(3.1 + 0.45 * ((i * 7) % 5) / 5, a + 0.13, 2.5)], (0.06, 0.05, 0.01), 4, 1)
    with tint(HOT):
        husk(k, "Glow", c + SIDE * s * 2.6, c + SIDE * s * 3.0, [(0, 2.52), (1, 2.49)], 18, False, True)
    # the moon: a black dome with dark seas, and a thin gold limb on the side away from the last bead of light
    dome = ((2.36, 0.0), (2.3, 0.5), (1.85, 0.8), (1.05, 1.0), (0.0, 1.04))

    def high(r):
        for (r0, h0), (r1, h1) in zip(dome, dome[1:]):
            if r >= r1:
                return 2.6 + 1.1 * (h1 + (h0 - h1) * (min(r, r0) - r1) / (r0 - r1))
        return 2.6 + 1.1

    husk(k, "Hardware", c + SIDE * s * 2.6, c + SIDE * s * 3.7, [(h, r) for r, h in dome[:-1]], 18, False, True)
    rows = []
    for i in range(7):
        a, w = 0.72 + math.pi + 1.25 * (i / 3 - 1), 0.34 * math.sin(math.pi * (i + 0.3) / 6.6)
        rows.append([spot(r, a, high(r) + h) for r, h in ((2.05 - w, -0.1), (2.05 - w, 0.17), (2.08, 0.17), (2.08, -0.1))])
    solid(k, "Accent", rows)
    for a, r, size in ((2.15, 1.05, 0.5), (3.1, 1.62, 0.3), (1.15, 1.6, 0.3), (3.9, 0.55, 0.24), (5.5, 1.1, 0.34)):  # craters
        o, w = out(a), on_way(a)
        n_ = (SIDE * s - o * (high(r + 0.1) - high(r - 0.1)) / 0.2).normalized()
        f = face(spot(r, a, high(r)), w, o, n_)
        rows = [[f @ V((math.cos(TAU * i / 14) * size * q, math.sin(TAU * i / 14) * size * q, h)) for i in range(14)] for q, h in ((1.35, -0.06), (1.0, 0.09), (0.86, 0.07), (0.6, -0.04))]
        skin(m, "Primary", rows, False, True)
        skin(m, "Detail", [[f @ V((math.cos(TAU * i / 14) * size * q, math.sin(TAU * i / 14) * size * q, h)) for i in range(14)] for q, h in ((1.02, 0.07), (0.98, 0.12), (0.92, 0.07))])
    for r in (2.12,):
        belt = [[spot(q, TAU * i / 40, high(r) + h) for i in range(40)] for q, h in ((r - 0.03, -0.05), (r - 0.03, 0.08), (r + 0.03, 0.08), (r + 0.03, -0.05))]
        skin(m, "Copper", belt)
    # the last bead of light, where the sun breaks out
    a = 0.72
    gem, o, w = spot(2.5, a, 3.05), out(a), on_way(a)
    with tint(HOT):
        solid(k, "Glow", [[gem + (o * math.cos(TAU * i / 6) + w * math.sin(TAU * i / 6)) * r + SIDE * s * h for i in range(6)] for h, r in ((-0.3, 0.4), (0.05, 0.6), (0.42, 0.22))])
    with tint(lambda at: blend([HOT, ICE, VIOLET], (at - gem).length / 2.0)):
        for d, size in ((o, 1.7), (w, 1.4), (-w, 1.4)):
            horn(k, "Glow", [gem + SIDE * s * 0.3, gem + SIDE * s * 0.3 + d * size], (0.2, 0.02), 4, 1)
    # the broken ring: armor in gold trays with violet windows, and thorns like rays where nothing stands behind it
    for i, (mid, half, thorn) in enumerate(((0.2, 0.42, 0.9), (1.3, 0.5, 0), (2.42, 0.42, 0), (3.5, 0.44, 0.0), (5.05, 0.62, 1.0))):
        a0, a1, big = mid - half, mid + half, EDGE + (0.15 if i % 2 else 0.0)
        steps = 3 if half < 0.5 else 4
        sector(k, "Accent", c, s * 2.55, s * 3.0, RING - 0.1, big + 0.1, a0 - 0.03, a1 + 0.03, steps)
        sector(k, "Primary", c, s * 2.8, s * 3.3, RING + 0.03, big - 0.03, a0, a1, steps)
        with tint(sky):
            sector(k, "Glow", c, s * 3.2, s * 3.42, RING + 0.26, big - 0.26, a0 + 0.12, a1 - 0.12, steps)
        for e in (a0 + 0.05, a1 - 0.05):
            nut(m, flank(spot((RING + big) / 2, e, 3.3), s), 0, 0, 0, 0.12)
        sector(m, "Hardware", c, s * 2.42, s * 2.6, RING + 0.12, big - 0.12, a0 + 0.06, a1 - 0.06, 6)
        for r in (RING + 0.2, big - 0.2):
            sector(m, "Accent", c, s * 3.2, s * 3.5, r - 0.05, r + 0.05, a0 + 0.1, a1 - 0.1, 8)
        for e in (mid,):  # the bracket to the dish
            solid(k, "Hardware", [[spot(r, e, d) + on_way(e) * u for u, d in ((-0.4, 2.1), (0.4, 2.1), (0.4, 2.6), (-0.4, 2.6))] for r in (3.2, RING + 0.1)])
        if thorn:
            t, g, o = spot(big, mid, 2.95), on_way(mid), out(mid)
            solid(k, "Accent", [[t + g * u * w + SIDE * v * w * 0.7 + o * h for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))] for w, h in ((0.45, -0.1), (0.03, thorn))])


def shin(k, m):
    # the barrel of the knee: dark ribs over a wheel of light between the two eclipses
    husk(k, "Hardware", KNEE - SIDE * 1.95, KNEE + SIDE * 1.95, [(0, 1.75), (1, 1.75)], 12)
    with tint(ICE):
        for s in (-1, 1):
            belt_(k, "Glow", KNEE, s * 0.8, s * 1.15, 2.0)
    belt_(k, "Primary", KNEE, -0.68, 0.68, 2.3, 0.7)
    belt_(k, "Accent", KNEE, -0.2, 0.2, 2.45, 0.9)
    for s in (-1, 1):
        eclipse(k, m, s)
    for i in range(18):
        a = TAU * i / 18
        nut(m, face(pol(KNEE, 2.3, a, 0.44), SIDE, V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a)))), 0, 0, 0, 0.13)
    bone(k, m, sh(1.6), sh(20.8), 0.85, 0.9, 5)
    # The plates of the shin, over the same river of light. It dies on its way down.
    river(k, m, SHANK, dusk, 0.95, 0.7, 6, 0.03, 0.97)
    cuts = ((0.015, 0.27), (0.25, 0.52), (0.5, 0.77), (0.75, 0.985))
    for i, (t0, t1) in enumerate(cuts):
        crest_plate(k, m, SHANK, t0, t1, 60 + 3 * i, i < 3, (0.5, 0.6, 0.5, 0.0)[i], 0.4 if i < 3 else 0.0)
    for t, q in ((4.0, 0.12), (10.4, 0.44), (16.4, 0.78)):
        stay_(k, m, sh(t, 0.7), SHANK.at(q) - SHANK.up(q) * 0.5, 0.4)
    # The moon wanes toward the foot.
    for i, t in enumerate((6.6, 10.0, 13.4)):
        for s in (-1, 1):
            moon(k, m, flank(sh(t, 0, s * 0.9), s) @ Matrix.Rotation(math.pi - 0.4 * s, 4, "Z"), 0.85, (0.6, 0.24, 0.0)[i], VIOLET)
    crescent(k, m)
    a, b = sh(3.4, -2.6), sh(15.4, -2.1)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.1, b + SIDE * s * 1.1, 0.5)
        cable(k, m, [sh(3.0, -0.8, s * 1.5), sh(7.0, -1.3, s * 1.35), sh(11.0, -1.0, s * 1.3), sh(15.0, -1.2, s * 1.35), sh(19.4, -0.6, s * 1.2)], 0.22)
    for p, q in ((sh(3.4, -0.6), a), (sh(15.4, -0.6), b)):
        stay_(k, m, p, q, 0.42)
        husk(k, "Detail", q - SIDE * 1.85, q + SIDE * 1.85, [(0, 0.27), (1, 0.27)], 6, True, True)


def blade(k, m, points, wide, out, tone, ch="Secondary", thick=0.52, y=0.0, smooth=2, spots=()):
    """A thin blade in the plane of the leg: enamel with a gold spine, and an edge of light on the side `out`. It hangs on struts
    from the points in `spots`: (how far along it, where the strut starts)."""
    path = curve([V(p) for p in points], smooth)
    n = len(path) - 1
    outer, inner, mids = [], [], []
    for i, c in enumerate(path):
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        o = d.cross(SIDE).normalized()
        o = o if o.dot(V(out)) > 0 else -o
        w = wide(i / n)
        outer.append(c + o * w * 0.35)
        inner.append(c - o * w * 1.35)
        mids.append((c - o * w * 0.35, w))
    k_ = lambda w: min(1, w * 1.6)
    solid(k, ch, [[p.lerp(q, 0.12), mid + SIDE * thick * k_(w), p.lerp(q, 0.94), mid - SIDE * thick * k_(w)] for p, q, (mid, w) in zip(outer, inner, mids)])
    with tint(tone):
        solid(k, "Glow", [[p + (p - q).normalized() * 0.12 * min(1, w * 2), p.lerp(q, 0.2) + SIDE * 0.2, p.lerp(q, 0.2) - SIDE * 0.2] for p, q, (_, w) in zip(outer, inner, mids)])
    for s in (-1, 1):
        pipe(k, "Accent", [mid + SIDE * s * thick * k_(w) for mid, w in mids[1:-1:2]], 0.14, 3, 1)
        pipe(m, "Accent", [p.lerp(q, 0.72) + SIDE * s * 0.58 * thick * k_(w) for p, q, (_, w) in zip(outer, inner, mids)][2:-2], 0.07, 6, 1)
        for i in range(2, n - 1):
            mid, w = mids[i]
            rivet_(m, mid + SIDE * s * 0.72 * thick * k_(w) + (inner[i] - mid) * 0.42, SIDE * s, 0.12)
    for i in range(3, n - 1, 3):  # thin gold clasps over the edge of light, close up
        p, q, w = outer[i], inner[i], mids[i][1]
        tip = p + (p - q).normalized() * (0.12 * min(1, w * 2) + 0.05)
        pipe(m, "Accent", [p.lerp(q, 0.24) + SIDE * 0.27, tip + SIDE * 0.08, tip - SIDE * 0.08, p.lerp(q, 0.24) - SIDE * 0.27], 0.07, 4, 1)
    for q, root in spots:
        p = mids[round(q * n)][0].lerp(inner[round(q * n)], 0.5)
        stay_(k, m, root, p, 0.32, 5)
        lathe(k, "Accent", p - SIDE * (thick + 0.18), p + SIDE * (thick + 0.18), [(0, 0.44), (1, 0.44)], 7)


def crescent(k, m):
    """The blade in front of the shin: a thin moon with a cold edge."""
    blade(k, m, [P(14.3, 9.2), P(13.95, 4.6), P(13.5, 0.4), P(13.0, -3.4), P(11.9, -6.4)], lambda t: 0.06 + 1.0 * math.sin(math.pi * min(1, t * 0.92 + 0.03)) ** 0.8, (1, 0, 0),
          lambda at: blend([DEEP, VIOLET, VIOLET, ICE], (at.z + 6) / 15), spots=[(q, SHANK.at(min(0.95, t / 19.0))) for q, t in ((0.52, 9.8), (0.68, 13.4), (0.86, 17.6))])


def foot(k, m):
    hinge(k, m, ANKLE, 1.8, 2.35)
    for s in (-1, 1):  # a new moon: only its rim is left
        e = ANKLE + SIDE * s * 2.65
        husk(k, "Hardware", e, e + SIDE * s * 0.4, [(0, 0.8), (0.6, 0.74), (1, 0.45)], 10, False, True)
        with tint(ICE):
            husk(k, "Glow", ANKLE + SIDE * s * 2.5, ANKLE + SIDE * s * 2.84, [(0, 0.96), (1, 0.94)], 10, False, True)
    down = (TIP - ANKLE).normalized()
    front = V((-down.z, 0, down.x))
    spike = Way([ANKLE + down * 0.6 + front * 0.1, ANKLE.lerp(TIP, 0.45) + front * 0.35, ANKLE.lerp(TIP, 0.75) + front * 0.2, TIP], [(1.2, 1.3), (1.3, 1.45), (0.8, 0.95), (0.05, 0.06)], front)
    ring = lambda t, g: [spike.at(t) + SIDE * x * spike.size(t)[0] * g + spike.up(t) * z * spike.size(t)[1] * g for x, z in ((0, 1), (0.8, 0.45), (0.9, -0.3), (0, -1), (-0.9, -0.3), (-0.8, 0.45))]
    solid(k, "Hardware", [ring(t, 1.0) for t in (0.0, 0.2, 0.45, 0.7, 0.87, 1.0)])
    # a sheath of three scales that ends well before the point, and the last light under them
    guard = Way([ANKLE + down * 1.6 + front * 0.6, ANKLE.lerp(TIP, 0.42) + front * 0.66, ANKLE.lerp(TIP, 0.8) + front * 0.2], [(1.5, 1.0), (1.6, 1.08), (1.15, 0.72), (0.3, 0.2)], front)
    for t0, t1 in ((0.02, 0.5), (0.46, 0.98)):
        scale_(k, m, guard, arrow(t0, t1, 1.0, 0.16), "Primary", 0.45, lambda at: blend([VIOLET, DEEP, VOID], (-at.z - 8) / 8), 0.3)
        for s in (-1, 1):
            f, lean = seat(guard, t0 + 0.2, s * 0.36, 0.57)
            slab_(k, "Accent", f, turn([(-0.9, -0.12), (0.8, -0.2), (0.8, 0.08), (-0.9, 0.12)], lean), -0.15, 0.18)
        for s in (-1, 1):
            f, lean = seat(guard, t0 + 0.3, s * 0.8, 0.6)
            inlay(m, f, [(-0.6 * lean, -0.1), (0.2 * lean, -0.1), (0.7 * lean, 0.2)], 0)
            nut(m, seat(guard, t0 + 0.08, s * 0.82, 0.5)[0], 0, 0, 0, 0.15)
    # side blades: long black leaves with gold edges that lie on the spike
    for s in (-1, 1):
        f = flank(ANKLE.lerp(TIP, 0.36) + SIDE * s * 1.2 - front * 0.55, s, -down)
        lean = 1 if f.to_3x3().col[0].dot(front) > 0 else -1
        trimmed(k, f, turn([(-0.85, 1.6), (-0.95, 0.2), (-0.45, -2.8), (0.05, -4.6), (0.55, -2.2), (0.8, 0.6), (0.5, 2.0)], lean), 0.5, 0.13)
        pane(k, m, f, turn([(-0.35, 0.9), (-0.3, -0.6), (0.0, -1.9), (0.22, -0.5), (0.2, 0.9)], lean), 0.48, lambda at: blend([VIOLET, DEEP, VOID], (-at.z - 9) / 5), 4, 90 + s)
        for x, y in ((-0.5, 1.4), (0.3, 1.5)):
            nut(m, f, x * lean, y, 0.5, 0.14)
        horn(k, "Accent", [ANKLE - front * 1.1 + SIDE * s * 1.2 + down * 0.7, ANKLE - front * 2.2 + SIDE * s * 1.25 + down * 2.0, ANKLE - front * 1.9 + SIDE * s * 1.0 + down * 4.0], (0.5, 0.36, 0.03), 5, 2)  # spurs
    for t, r in ((0.1, 1.9), (0.6, 1.6)):
        c, d = spike.at(t) - front * (0.16 if t > 0.5 else 0.0), spike.way(t)
        clamp_(k, "Accent", c, d, 0.3, r, 8, True)
        clamp_(m, "Hardware", c, d, 0.5, r * 0.93, 16)
    back = Way([ANKLE + down * 2.4 - front * 0.9, ANKLE.lerp(TIP, 0.7) - front * 0.2], [(0.7, 0.35), (0.35, 0.25)], -front)
    for t0, t1 in ((0.0, 0.46), (0.5, 1.0)):
        sheet(k, "Secondary", back, [(t0, -0.8, 0.8), (t0 + 0.08, -1, 1), (t1 - 0.12, -1, 1), (t1, -0.3, 0.3)], -0.1, 0.35)


def make(name, paints, thigh_, shin_, foot_, sky_=sky, hot=HOT, dark=DEEP):
    THEME.update(sky=sky_, hot=hot)
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.shine = dict(Primary=(0.55, 0.3), Secondary=(0.55, 0.35), Accent=(0.85, 0.28), Copper=(0.85, 0.35), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    TINTS.clear()
    TREE[0] = None
    LAMPS.clear()
    for node, build_, at in (("thigh", thigh_, HIP + V((2.9, 0, 0))), ("shin", shin_, KNEE), ("foot", foot_, ANKLE)):
        k, m, plain = b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True), b.node(node, soft=0)
        LAMPS.extend((k, m, plain))
        for q in (k, m, plain):
            seen_right(q)
        build_(k, m)
        # A mesh of only kept shapes and ornaments keeps its ornaments in the far model, as torn bits. A small block of each color
        # inside the joint lets the far model drop them.
        with tint(dark):
            for ch in CAPS:
                plain.slab(ch, Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4), 0.7, 0.05)
    return b


def build():
    return make("ForbiddenArchSpiderLeg", PAINTS, thigh, shin, foot)
