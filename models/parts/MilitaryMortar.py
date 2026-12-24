"""Howitzer: a short fat army siege mortar tilted between two bolted cheeks, two recoil cylinders on its back and the next shell waiting in front.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V

GRADE = "Military"
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("main", (c,)), ("keep", (c,))] for c in CH}
PLAIN = 9500

I4 = Matrix.Identity(4)
S, C = math.sin(math.radians(28)), math.cos(math.radians(28))
# The pipe drawn flat: the mouth is at y = 0, the breech at minus its length, z points to the back of the mortar.
TUBE = Matrix(((1, 0, 0, 0), (0, S, -C, 3.95), (0, C, S, 6.6), (0, 0, 0, 1)))


def T(x, y, z):
    """A point of the flat pipe, in the part."""
    return TUBE @ V(x, y, z)


def lathe(q, ch, prof, sides=16, turn=0.0, caps=True, x=0.0, z=0.0):
    """Something round along y, from (y, r) points. With caps=False the profile closes on itself: a ring with a hole."""
    q.loft(ch, I4, [[(x + math.cos(TAU * i / sides + turn) * r, y, z + math.sin(TAU * i / sides + turn) * r) for i in range(sides)] for y, r in prof], caps)


def ring(q, ch, y0, y1, r, hole, c=0.2, sides=16, turn=0.0):
    """A thick band with chamfered edges round the y axis."""
    lathe(q, ch, [(y0, hole), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, hole), (y0, hole)], sides, turn, False)


def post(q, ch, x, y, prof, sides=14, turn=0.0):
    """Something round and upright, from (z, r) points."""
    q.loft(ch, I4, [[(x + math.cos(TAU * i / sides + turn) * r, y + math.sin(TAU * i / sides + turn) * r, z) for i in range(sides)] for z, r in prof])


def arcblock(q, ch, z0, z1, r0, r1, a0, a1, c=0.15):
    """A faceted block of a ring around the upright axis, chamfered on its outer edges."""
    q.loft(ch, I4, [[(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((r0, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0, z1))] for a in (a0, a1)])


def cyl(q, ch, a, b, r, sides=12, c=0.12):
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    spun(q, ch, a, b, [(0, r - c), (min(0.45, c / (b - a).length), r), (1 - min(0.45, c / (b - a).length), r), (1, r - c)], sides)


def rod(q, ch, a, b, r, sides=6):
    spun(q, ch, a, b, [(0, r), (1, r)], sides)


def bolt(q, at, n, r=0.3, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * 0.2, [(0, r), (1, r * 0.75)], 5)


def fr(at, up, out):
    return FR(at, out, up)


def bolts(q, f, pts, z, r=0.3):
    n = f.to_3x3() @ V(0, 0, 1)
    for u, v in pts:
        bolt(q, f @ V(u, v, z), n, r)


def slab(q, ch, f, u0, v0, u1, v1, t=0.4, c=0.3, ch_=0.1):
    q.slab(ch, f, box(u0, v0, u1, v1, c), t, ch_)


def latch(q, f, s=1.0):
    """A quick latch: base, lever and pivot along v."""
    slab(q, "Hardware", f, -0.5 * s, -0.95 * s, 0.5 * s, 0.95 * s, 0.3, 0.12, 0.05)
    slab(q, "Detail", f @ Matrix.Translation((0, -0.3 * s, 0.22)), -0.3 * s, -0.55 * s, 0.3 * s, 0.6 * s, 0.35, 0.1, 0.08)
    cyl(q, "Accent", f @ V(-0.55 * s, 0.6 * s, 0.45), f @ V(0.55 * s, 0.6 * s, 0.45), 0.24 * s, 8, 0.05)


def eye(q, at, up=(0, 0, 1), turn=(1, 0, 0), s=1.0):
    """A lifting eye: collar and forged ring."""
    at, up = Vector(at), Vector(up).normalized()
    u = Vector(turn)
    u = (u - up * u.dot(up)).normalized()
    spun(q, "Hardware", at - up * 0.15, at + up * 0.35 * s, [(0, 0.6 * s), (1, 0.45 * s)], 8)
    c = at + up * 0.78 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 8) * 0.55 * s + up * math.sin(TAU * i / 8) * 0.55 * s for i in range(8)], 0.18 * s, 5)


def number(q, f, z, s=1.0):
    """A bone white stencil "05"."""
    bars = dict(
        a=(0.08, 1.22, 0.72, 1.45), g=(0.08, 0.61, 0.72, 0.84), d=(0.08, 0.0, 0.72, 0.23), f=(0.0, 0.76, 0.23, 1.38),
        b=(0.57, 0.76, 0.8, 1.38), e=(0.0, 0.07, 0.23, 0.69), c=(0.57, 0.07, 0.8, 0.69),
    )
    with q.readable(f):
        for x, segments in ((-0.95, "abcdef"), (0.15, "afgcd")):
            for k in segments:
                x0, y0, x1, y1 = bars[k]
                pts = box(x + x0, y0 - 0.72, x + x1, y1 - 0.72)
                q.loft("Accent", f, [[(u * s, v * s, h) for u, v in pts] for h in (z - 0.04, z + 0.12)])


def chevrons(q, f, n, h, z):
    for i in range(n):
        x = i * h * 0.75 - (n - 1) * h * 0.375 - h * 0.35
        q.slab("Accent", f @ Matrix.Translation((x, 0, z)), [(0, -h / 2), (h * 0.3, -h / 2), (h * 0.72, 0), (h * 0.3, h / 2), (0, h / 2), (h * 0.42, 0)], 0.15, 0.03)


def ribbed(q, f, w, h, t=0.7, ribs=4, ch="Secondary"):
    """A ribbed box cover: a chamfered lid with raised ribs and a bolt in every corner."""
    slab(q, ch, f, -w / 2, -h / 2, w / 2, h / 2, t, 0.45, 0.16)
    for i in range(ribs):
        u = -w / 2 + 0.95 + (w - 1.9) * i / max(1, ribs - 1)
        slab(q, "Hardware", f @ Matrix.Translation((u, 0, t - 0.05)), -0.22, -h / 2 + 0.55, 0.22, h / 2 - 0.55, 0.28, 0, 0.07)
    bolts(q, f, [(sx * (w / 2 - 0.4), sy * (h / 2 - 0.4)) for sx in (-1, 1) for sy in (-1, 1)], t, 0.26)


def side(q, ch, pts, x0, x1, c=0.2):
    """A plate seen from the side: a (y, z) outline, from x0 to x1, chamfered on the x1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if x1 > x0 else -1
    q.loft(ch, I4, [[(x0, p.x, p.y) for p in e], [(x1 - d * c, p.x, p.y) for p in e], [(x1, p.x, p.y) for p in t]])


def shell(q, a, b, r, body="Primary"):
    """A mortar shell from its tail fins at a to its fuze at b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    spun(q, "Hardware", a, a + d * 0.3, [(0, r * 0.5), (0.2, r * 0.42), (1, r * 0.45)], 8)
    spun(q, body, a + d * 0.27, a + d * 0.74, [(0, r * 0.45), (0.3, r), (0.9, r), (1, r * 0.92)], 12)
    spun(q, "Accent", a + d * 0.52, a + d * 0.6, [(0, r * 1.09), (1, r * 1.09)], 12)
    spun(q, "Secondary", a + d * 0.73, a + d * 0.9, [(0, r * 0.93), (1, r * 0.45)], 12)
    spun(q, "Detail", a + d * 0.89, b, [(0, r * 0.45), (0.5, r * 0.38), (1, r * 0.14)], 10)
    x = u.orthogonal().normalized()
    y = u.cross(x)
    for i in range(4):
        t = TAU * i / 4 + 0.78
        e = x * math.cos(t) + y * math.sin(t)
        q.slab("Detail", frame(a + u * 0.18, e, u) @ Matrix.Translation((0, 0, -0.16)), [(r * 0.2, 0), (r * 1.02, 0), (r * 1.02, d.length * 0.16), (r * 0.2, d.length * 0.3)], 0.32, 0.05)


def foot(q, r=7.55, plates=8, turn=0.0):
    """The round foot: a black sole, an olive deck, one even ring of rim plates that follows both, and a bolt seated in every one."""
    post(q, "Hardware", 0, 0, [(-9.65, r - 0.75), (-9.4, r - 0.35), (-9.0, r - 0.35)], 24)
    post(q, "Primary", 0, 0, [(-9.15, r - 0.45), (-8.8, r - 0.4), (-8.5, r - 0.85)], 24)
    side15, half = TAU / 24, math.cos(TAU / 48)
    out, gap = r + 0.2, 0.03

    def chord(a, rr):
        """The point radius on the flat side of the 24-sided foot at angle a."""
        return rr * half / math.cos((a % side15) - side15 / 2)

    n = 24 // plates
    for i in range(plates):
        k = i * n + round(turn / side15)
        angles = [k * side15 + gap] + [(k + j) * side15 for j in range(1, n)] + [(k + n) * side15 - gap]
        q.loft("Secondary", I4, [[(math.cos(a) * chord(a, rr), math.sin(a) * chord(a, rr), z) for rr, z in ((r - 0.75, -9.55), (out, -9.55), (out, -8.8), (out - 0.15, -8.65), (r - 0.75, -8.65))] for a in angles])
        for j in (0, n - 1):
            t = (k + j + 0.5) * side15
            bolt(q, (math.cos(t) * out * half, math.sin(t) * out * half, -9.1), (math.cos(t), math.sin(t), 0), 0.3)
        t = (k + n / 2) * side15
        bolt(q, (math.cos(t) * (r - 1.3), math.sin(t) * (r - 1.3), -8.48), (0, 0, 1), 0.38)
    under(q, r)


def under(q, r):
    """Underside: two ribs, a hub and a hatch with bolts in each quarter."""
    L, w = r - 1.1, 0.6
    plus = [(w, w), (w, L), (-w, L), (-w, w), (-L, w), (-L, -w), (-w, -w), (-w, -L), (w, -L), (w, -w), (L, -w), (L, w)]
    turn = Matrix.Rotation(0.4, 4, "Z")
    q.loft("Secondary", turn, [[V(x, y, z) for x, y in plus] for z in (-10.0, -9.5)])
    for i in range(4):
        a = TAU * i / 4 + 0.4 + math.pi / 4
        c = V(math.cos(a) * (r - 3.1), math.sin(a) * (r - 3.1), 0)
        post(q, "Primary", c.x, c.y, [(-9.85, 1.25), (-9.5, 1.55)], 8)
        post(q, "Detail", c.x, c.y, [(-10.0, 0.45), (-9.8, 0.55)], 5)


def hose(q, pts, r=0.34, clamps=()):
    pipe(q, "Hardware", [Vector(p) for p in pts], r, 6, 1)
    pts = [Vector(p) for p in pts]
    for i in clamps:
        u = (pts[i + 1] - pts[i - 1]).normalized()
        cyl(q, "Detail", pts[i] - u * 0.4, pts[i] + u * 0.4, r * 1.55, 8, 0.08)


def mouth(q, r, hole, deep, sides=16, turn=0.0, long=2.4):
    """The thick mouth: an olive faceted collar, a bone rim on its face, bolts and a deep black bore."""
    lathe(q, "Primary", [(-long, hole), (-long, r - 0.45), (-long + 0.45, r), (-0.4, r), (0, r - 0.4), (0, hole + 0.1), (-0.8, hole), (-long, hole)], sides, turn, False)
    lathe(q, "Hardware", [(-0.7, hole + 0.04), (-0.7, hole - 0.14), (-deep, hole - 0.14), (-deep, hole + 0.04), (-0.7, hole + 0.04)], sides, turn, False)
    lathe(q, "Hardware", [(-deep - 0.3, hole), (-deep + 0.2, hole)], sides, turn)
    ring(q, "Accent", -0.1, 0.18, hole + 0.55, hole + 0.02, 0.08, sides, turn)
    for i in range(sides // 2):
        a = TAU * (i + 0.25) / (sides // 2) + turn
        k = (r - 0.4 + hole + 0.55) / 2
        bolt(q, (math.cos(a) * k, 0.0, math.sin(a) * k), (0, 1, 0), 0.3)


def barrel(q):
    hole = 3.95
    mouth(q, 5.55, hole, 6.4, 16, 0, 2.5)
    # the dark core of the pipe
    lathe(q, "Hardware", [(-12.8, 4.5), (-6.4, 4.5), (-2.4, 4.3)], 16)
    # cooling fins behind the mouth
    for ch, y in (("Primary", -4.35), ("Detail", -3.45)):
        lathe(q, ch, [(y, 4.2), (y, 5.0), (y + 0.15, 5.12), (y + 0.3, 5.12), (y + 0.45, 5.0), (y + 0.45, 4.2)], 16, caps=False)
    # the trunnion band
    ring(q, "Secondary", -9.0, -5.55, 5.05, 4.3, 0.35, 16)
    ring(q, "Accent", -5.35, -4.95, 5.15, 4.3, 0.08, 16)
    # raised armor segments on the belly between the cheeks, front and back, with dark gaps between them
    for deg, w in ((230, 2.8), (270, 2.8), (310, 2.8), (33, 2.0), (147, 2.0)):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 4.9 + V(0, -7.25, 0), (0, 1, 0), n)
        q.slab("Primary", f, box(-w / 2, -1.55, w / 2, 1.55, 0.4), 0.6, 0.14)
        if deg == 270:
            slab(q, "Secondary", f @ Matrix.Translation((0, 0, 0.55)), -0.85, -0.8, 0.85, 0.8, 0.25, 0.25, 0.08)
        bolts(q, f, [(sx * (w / 2 - 0.4), sx * 1.1) for sx in (-1, 1)], 0.6, 0.28)
    # faceted olive plates with exact gaps on the rear half
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 4.35 + V(0, -10.6, 0), (0, 1, 0), n)
        q.slab("Primary", f, box(-1.62, -1.4, 1.62, 1.4, 0.45), 0.55, 0.16)
        if n.z < -0.9:
            pass  # these two lie on the gear box, out of sight
        elif i % 2:
            slab(q, "Secondary", f @ Matrix.Translation((0, 0, 0.48)), -0.95, -0.75, 0.95, 0.75, 0.3, 0.25, 0.08)
            bolts(q, f, [(-0.5, 0), (0.5, 0)], 0.78, 0.24)
        else:
            bolts(q, f, [(-1.1, -0.9), (1.1, 0.9)], 0.55, 0.28)
    # breech: a band, a faceted cap and a locking hub
    ring(q, "Secondary", -12.85, -11.9, 5.0, 4.2, 0.25, 16)
    lathe(q, "Primary", [(-14.2, 2.9), (-13.6, 4.2), (-12.7, 4.6)], 8, TAU / 16)
    lathe(q, "Hardware", [(-14.55, 1.7), (-14.2, 2.0), (-14.0, 2.0)], 14)
    lathe(q, "Detail", [(-14.9, 0.8), (-14.5, 1.0)], 6)
    for i in range(4):
        a = TAU * i / 4 + 0.4
        bolt(q, (math.cos(a) * 2.45, -14.2, math.sin(a) * 2.45), (0, -1, 0), 0.32)
    for deg in (270,):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        latch(q, fr(n * 4.9 + V(0, -12.3, 0), (0, 1, 0), n), 0.85)
    # stencil plate on the mouth, seen from the front
    for deg in (270,):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.4 + V(0, -1.2, 0), (0, 1, 0), n)
        slab(q, "Secondary", f, -1.6, -0.95, 1.6, 0.95, 0.3, 0.25)
        number(q, f, 0.3, 0.85)
    for deg in (55, 125):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        eye(q, n * 5.45 + V(0, -1.2, 0), n, (0, 1, 0))
    # armor segments round the rest of the collar
    for deg in (0, 90, 180):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.4 + V(0, -1.3, 0), (0, 1, 0), n)
        slab(q, "Secondary", f, -1.6, -0.95, 1.6, 0.95, 0.3, 0.25)
        if deg == 90:
            for v in (-0.4, 0.3):
                slab(q, "Hardware", f @ Matrix.Translation((0, v, 0.1)), -1.0, -0.2, 1.0, 0.2, 0.3, 0, 0.05)
        else:
            chevrons(q, f, 2, 1.1, 0.28)
    # small ribbed vents on the mouth flanks
    for deg in (225, 315):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.42 + V(0, -1.25, 0), (0, 1, 0), n)
        for v in (-0.5, 0.15):
            slab(q, "Hardware", f @ Matrix.Translation((0, v, 0)), -0.85, -0.2, 0.85, 0.2, 0.24, 0, 0.05)


def recoil(q):
    """Two recoil cylinders on the back of the pipe, rods into lugs on the mouth."""
    z = 6.25
    for x in (-2.0, 2.0):
        lathe(q, "Secondary", [(-12.6, 0.8), (-12.2, 1.2), (-5.4, 1.2), (-5.1, 0.95)], 12, x=x, z=z)
        for y in (-11.4, -7.0):
            lathe(q, "Primary", [(y - 0.45, 1.2), (y - 0.3, 1.42), (y + 0.3, 1.42), (y + 0.45, 1.2)], 12, x=x, z=z)
        lathe(q, "Hardware", [(-5.15, 0.85), (-4.5, 0.85), (-4.3, 0.7)], 10, x=x, z=z)
        lathe(q, "Detail", [(-4.4, 0.55), (-1.5, 0.55)], 8, x=x, z=z)
        lathe(q, "Accent", [(-3.3, 0.8), (-2.8, 0.8)], 10, x=x, z=z)
        slab(q, "Hardware", fr((x, -1.45, 5.7), (0, 0, 1), (0, 1, 0)), -0.75, -1.0, 0.75, 1.2, 0.9, 0.3, 0.12)
        bolt(q, (x, -0.55, z), (0, 1, 0), 0.4)
    for y in (-10.2, -7.1):
        f = fr((0, y, 0), (0, 0, 1), (0, -1, 0))
        q.slab("Primary", f @ Matrix.Translation((0, 0, -0.45)), [(-3.6, 3.9), (3.6, 3.9), (3.5, 6.3), (2.6, 7.0), (1.0, 7.0), (0.6, 6.2), (-0.6, 6.2), (-1.0, 7.0), (-2.6, 7.0), (-3.5, 6.3)], 0.9, 0.18)
        bolts(q, f, [(-3.0, 4.6), (3.0, 4.6), (0, 4.9)], 0.45, 0.3)


def cheek(q, s):
    side(q, "Primary", [(-5.6, -8.7), (5.6, -8.7), (5.6, -7.2), (2.6, 0.5), (1.4, 2.0), (-0.9, 2.0), (-2.2, 0.6), (-5.6, -6.4)], s * 5.15, s * 6.15)
    side(q, "Secondary", [(-4.3, -7.9), (4.4, -7.9), (2.4, -2.6), (-2.2, -2.6)], s * 6.0, s * 6.55)
    for y, z in ((-3.6, -7.4), (3.7, -7.4), (-2.0, -3.15), (2.0, -3.15), (-5.0, -7.9), (5.0, -7.9)):
        bolt(q, (s * (6.55 if abs(y) < 4 else 6.15), y, z), (s, 0, 0), 0.32)
    f = fr((s * 6.55, 0.05, -5.5), (0, 0, 1), (s, 0, 0))
    slab(q, "Hardware", f, -1.9, -1.25, 1.9, 1.25, 0.22, 0.35)
    number(q, f, 0.22, 1.3)
    # trunnion: a black drum, a steel ring, a bone cap and a ring of bolts
    at = V(0, 0.48, 0.07)
    X = V(s, 0, 0)
    cyl(q, "Hardware", at + X * 4.6, at + X * 7.0, 2.25, 16)
    cyl(q, "Detail", at + X * 6.85, at + X * 7.35, 1.75, 14)
    cyl(q, "Secondary", at + X * 7.3, at + X * 7.65, 1.15, 14)
    cyl(q, "Accent", at + X * 7.6, at + X * 7.95, 0.55, 8)
    for i in range(4):
        t = TAU * i / 4 + 0.3
        bolt(q, at + V(s * 7.35, math.cos(t) * 1.42, math.sin(t) * 1.42), X, 0.25)
    # a cap strap over the trunnion, held by a latch below it
    side(q, "Primary", [(-1.9, -1.9), (2.9, -1.9), (2.2, -1.0), (-1.2, -1.0)], s * 6.1, s * 7.1, 0.18)
    eye(q, (s * 5.65, -4.1, -4.2), (0, -0.7, 0.72), (0, 1, 0), 0.75)
    latch(q, fr((s * 6.4, -3.7, -6.6), (0, 0.45, 0.9), (s, 0, 0)), 0.85)
    latch(q, fr((s * 6.4, 3.8, -6.6), (0, -0.4, 0.9), (s, 0, 0)), 0.85)


def build():
    b = Remake("MilitaryMortar", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    q = b.node("keep", soft=0)
    foot(q)
    with q.placed(TUBE):
        barrel(q)
        recoil(q)
    for s in (-1, 1):
        cheek(q, s)
    # the next shell, lying across two saddles in front
    shell(q, (-5.6, 7.3, -6.3), (5.9, 7.3, -6.3), 1.75)
    for x in (-1.7, 2.6):
        f = fr((x, 7.3, 0), (0, 0, 1), (1, 0, 0))  # u is y, v is z
        q.slab("Secondary", f @ Matrix.Translation((0, 0, -0.45)), [(-2.0, -8.8), (2.0, -8.8), (2.2, -6.2), (1.5, -6.2), (0.8, -7.7), (-0.8, -7.7), (-1.5, -6.2), (-2.2, -6.2)], 0.9, 0.18)
        cyl(q, "Detail", (x - 0.25, 7.3, -6.3), (x + 0.25, 7.3, -6.3), 1.9, 14, 0.06)
    # a ribbed gear box between the cheeks, under the pipe
    slab(q, "Primary", fr((0, 3.6, -8.6), (0, 1, 0), (0, 0, 1)), -4.6, -2.2, 4.6, 1.5, 1.6, 0.5, 0.2)
    ribbed(q, fr((0, 3.25, -7.05), (0, 1, 0), (0, 0, 1)), 7.6, 3.0, 0.55, 5)
    for s in (-1, 1):
        latch(q, fr((s * 3.0, 5.1, -7.8), (0, 0, 1), (0, 1, 0)), 0.7)
    number(q, fr((0, 5.1, -7.8), (0, 0, 1), (0, 1, 0)), 0.02, 0.85)
    # behind: a ribbed pump box with two hoses up to the recoil cylinders
    slab(q, "Primary", fr((0, -5.2, -8.6), (0, 1, 0), (0, 0, 1)), -3.6, -1.6, 3.6, 1.7, 2.3, 0.5, 0.25)
    ribbed(q, fr((0, -5.2, -6.35), (0, 1, 0), (0, 0, 1)), 6.2, 2.7, 0.45, 4)
    ribbed(q, fr((0, -6.8, -7.4), (0, 0, 1), (0, -1, 0)), 5.6, 1.9, 0.3, 5)
    for s in (-1, 1):
        a = T(s * 2.0, -12.5, 6.25)
        pts = [V(s * 2.3, -6.0, -6.4), V(s * 2.3, -7.2, -4.6), V(s * 2.0, a.y, a.z - 1.1), a]
        hose(q, pts, 0.45, (1, 2))
        cyl(q, "Detail", V(s * 2.3, -6.0, -6.45), V(s * 2.3, -6.35, -5.85), 0.75, 8)
        with q.placed(TUBE):
            lathe(q, "Detail", [(-13.0, 0.55), (-12.6, 0.85)], 8, x=s * 2.0, z=6.25)
    return b
