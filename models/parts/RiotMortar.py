"""Checkpoint: a fat white mortar tube on a police turntable, tilted by two rams behind a hinged riot shield with a mesh slit.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). Riot signature pieces: INKAS riot vehicle
https://inkasarmored.com/inkas-armored-riot-control-vehicle/ . y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("main", (c,)), ("keep", (c,))] for c in CH}

I4 = Matrix.Identity(4)
LEAN = math.radians(28)
S, C = math.sin(LEAN), math.cos(LEAN)
# The pipe drawn flat: the mouth is at y = 0, the breech at minus its length, z points to the back of the mortar.
TUBE = Matrix(((1, 0, 0, 0), (0, S, -C, 3.95), (0, C, S, 6.6), (0, 0, 0, 1)))


def V(x, y, z):
    return Vector((x, y, z))


def T(x, y, z):
    """A point of the flat pipe, in the part."""
    return TUBE @ V(x, y, z)


def lathe(q, ch, prof, sides=16, turn=0.0, caps=True):
    """Something round along y, from (y, r) points. With caps=False the profile closes on itself: a ring with a hole."""
    q.loft(ch, I4, [[(math.cos(TAU * i / sides + turn) * r, y, math.sin(TAU * i / sides + turn) * r) for i in range(sides)] for y, r in prof], caps)


def post(q, ch, x, y, prof, sides=14):
    """Something round and upright, from (z, r) points."""
    q.loft(ch, I4, [[(x + math.cos(TAU * i / sides) * r, y + math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof])


def seg(q, ch, y0, y1, r0, r1, a0, a1, c=0.1):
    """A block of a ring around the y axis, from the angle a0 to a1."""
    q.loft(ch, I4, [[(math.cos(a) * r, y, math.sin(a) * r) for r, y in ((r0, y0), (r1, y0 + c), (r1, y1 - c), (r0, y1))] for a in (a0, a1)])


def deckseg(q, ch, z0, z1, r0, r1, a0, a1, c=0.12, cx=0.0, cy=0.0):
    """The same around the upright axis."""
    q.loft(ch, I4, [[(cx + math.cos(a) * r, cy + math.sin(a) * r, z) for r, z in ((r0, z0), (r1, z0 + c), (r1, z1 - c), (r0, z1))] for a in (a0, a1)])


def cyl(q, ch, a, b, r, sides=8, ends=0.12):
    if r < 0.9:  # too small for its chamfers to show
        rod(q, ch, a, b, r, sides)
        return
    spun(q, ch, a, b, [(0, r * 0.8), (ends, r), (1 - ends, r), (1, r * 0.8)], sides)


def rod(q, ch, a, b, r, sides=6):
    spun(q, ch, a, b, [(0, r), (1, r)], sides)


def hexb(q, at, n, r=0.34, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * r * 0.9, [(0, r), (1, r * 0.8)], 6)


def fr(at, up, out):
    """A plane at `at` that looks `out`, its y towards `up`."""
    out, up = Vector(out).normalized(), Vector(up)
    up = (up - out * up.dot(out)).normalized()
    return frame(Vector(at), up.cross(out), up)


def P(f, x, y, z=0.0):
    return f @ V(x, y, z)


def N(f):
    return (f.to_3x3() @ V(0, 0, 1)).normalized()


def fbolts(q, f, pts, z, r=0.32, ch="Detail"):
    for x, y in pts:
        hexb(q, P(f, x, y, z), N(f), r, ch)


def stripe(q, f, x, y, w, h, n, z=0.0):
    """Black and yellow warning edge on a frame, w long."""

    def quad(ch, pts, lo, hi):
        q.loft(ch, f, [[(x + a, y + b, z + d) for a, b in pts] for d in (lo, hi)])

    quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.05, 0.16)
    s = w / n
    for i in range(n):
        a = -w / 2 + s * i + s * 0.04
        quad("Primary", [(a, -h / 2 + 0.03), (a + s * 0.45, -h / 2 + 0.03), (a + s * 0.92, h / 2 - 0.03), (a + s * 0.47, h / 2 - 0.03)], 0.1, 0.3)


def guard(q, f, w, h, lift=0.6, nx=4, ny=3, r=0.26):
    """A steel mesh guard: tube frame, square mesh, four legs with collars."""
    a, b = w / 2, h / 2
    pipe(q, "Hardware", [P(f, x, y, lift) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))], r, 6, 1)
    for i in range(1, nx):
        x = -a + i * w / nx
        pipe(q, "Detail", [P(f, x, -b, lift), P(f, x, b, lift)], 0.15, 4, 1)
    for i in range(1, ny):
        y = -b + i * h / ny
        pipe(q, "Detail", [P(f, -a, y, lift + 0.1), P(f, a, y, lift + 0.1)], 0.15, 4, 1)
    for x in (-a, a):
        for y in (-b, b):
            cyl(q, "Detail", P(f, x, y, -0.3), P(f, x, y, lift + 0.36), r * 1.5, 6)


def hinge(q, a, b, r=0.42):
    """Three knuckles on a pin from a to b."""
    a, b = Vector(a), Vector(b)
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        cyl(q, ch, a.lerp(b, i / 3 + 0.02), a.lerp(b, (i + 1) / 3 - 0.02), r * (1.12 if i == 1 else 1), 8)


def side(q, ch, pts, x0, x1, c=0.2):
    """A plate seen from the side: a (y, z) outline, from x0 to x1, chamfered on the x1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if x1 > x0 else -1
    q.loft(ch, I4, [[(x0, p.x, p.y) for p in e], [(x1 - d * c, p.x, p.y) for p in e], [(x1, p.x, p.y) for p in t]])


def ram(q, a, b, r):
    """A hydraulic ram: eyes, a dark cylinder with a yellow gland, a bright rod with a clamp."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * 0.55
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.07, r * 1.15), (0.9, r * 1.15), (1, r)], 10)
    cyl(q, "Accent", m - u * 0.45, m + u * 0.45, r * 1.45, 14)
    rod(q, "Detail", m, b, r * 0.65, 8)
    for t in (0.14, 0.34):
        p = a + d * t
        cyl(q, "Secondary" if t > 0.2 else "Detail", p - u * 0.5, p + u * 0.5, r * 1.38, 14)
    p = a + d * 0.82
    cyl(q, "Hardware", p - u * 0.4, p + u * 0.4, r * 1.1, 8)
    for e in (a, b):
        cyl(q, "Detail", e - V(r * 1.4, 0, 0), e + V(r * 1.4, 0, 0), r * 0.95, 8)


def clampring(q, y0, y1, r, hole, bolts=6, sides=16, turn=0.0, ch="Primary"):
    """A band round the pipe with bolts on it."""
    lathe(q, ch, [(y0, hole), (y0, r - 0.2), (y0 + 0.2, r), (y1 - 0.2, r), (y1, r - 0.2), (y1, hole)], sides, turn, False)
    for i in range(bolts):
        a = TAU * (i + 0.5) / bolts + turn
        d = V(math.cos(a), 0, math.sin(a))
        hexb(q, d * r * math.cos(math.pi / sides) + V(0, (y0 + y1) / 2, 0), d, 0.3)


def bore(q, r, deep, sides=16, turn=0.0):
    """The black inside of the mouth."""
    lathe(q, "Hardware", [(-0.45, r + 0.06), (-0.45, r - 0.14), (-deep, r - 0.14), (-deep, r + 0.06)], sides, turn, False)
    lathe(q, "Primary", [(-deep - 0.15, r), (-deep + 0.2, r)], sides, turn)


def shell(q, x, y, z, r, h):
    """A mortar shell standing on its fins."""
    post(q, "Hardware", x, y, [(z, r * 0.5), (z + h * 0.22, r * 0.4)], 8)
    post(q, "Secondary", x, y, [(z + h * 0.2, r * 0.45), (z + h * 0.36, r), (z + h * 0.66, r), (z + h * 0.8, r * 0.72)])
    post(q, "Primary", x, y, [(z + h * 0.79, r * 0.74), (z + h * 0.9, r * 0.45), (z + h, r * 0.15)])
    post(q, "Accent", x, y, [(z + h * 0.52, r * 1.08), (z + h * 0.62, r * 1.08)])
    for i in range(4):
        a = TAU * i / 4 + 0.78
        u = V(math.cos(a), math.sin(a), 0)
        f = frame(V(x, y, z), u, (0, 0, 1))
        q.slab("Detail", f @ Matrix.Translation((0, 0, -0.16)), [(r * 0.2, 0), (r * 1.15, 0), (r * 1.15, h * 0.16), (r * 0.2, h * 0.3)], 0.32, 0.06)


def under(q, r):
    """Ribs, a hub and bolts under the foot."""
    for a in (0.4, 0.4 + math.pi / 2):
        u = V(math.cos(a), math.sin(a), 0) * (r - 1.0)
        v = V(-math.sin(a), math.cos(a), 0) * 0.55
        q.loft("Detail", I4, [[V(0, 0, z) + p for p in (-u - v, u - v, u + v, -u + v)] for z in (-9.8, -9.4)])
    post(q, "Accent", 0, 0, [(-10.0, 1.5), (-9.4, 1.8)], 14)
    for i in range(4):
        a = TAU * i / 4 + 0.4
        post(q, "Detail", math.cos(a) * (r - 1.6), math.sin(a) * (r - 1.6), [(-9.8, 0.6), (-9.4, 0.75)], 6)


def deck(q, r=7.55, bolts=10):
    """The round foot: a black sole, a deck, a warning rim, hex bolts and a braced underside."""
    post(q, "Hardware", 0, 0, [(-9.6, r - 0.45), (-9.4, r - 0.25), (-9.1, r - 0.25)], 24)
    post(q, "Primary", 0, 0, [(-9.3, r - 0.1), (-8.8, r), (-8.5, r - 0.45)], 24)
    for i in range(24):
        deckseg(q, "Accent" if i % 2 else "Primary", -9.55, -8.72, r - 0.3, r + 0.32, TAU * i / 24, TAU * (i + 1) / 24 - 0.012)
    under(q, r)
    for i in range(bolts):
        a = TAU * (i + 0.5) / bolts
        hexb(q, (math.cos(a) * (r - 0.95), math.sin(a) * (r - 0.95), -8.45), (0, 0, 1), 0.36)


def checkpoint_tube(q):
    hole = 3.6
    lathe(q, "Secondary", [(-12.8, 3.9), (-11.8, 4.7), (-0.8, 4.7), (-0.8, hole), (-6.0, hole)])
    bore(q, hole, 5.9)
    # muzzle: a black ring with a warning rim and bolts on its face
    lathe(q, "Primary", [(-1.7, 4.55), (-1.7, 5.1), (-1.4, 5.3), (-0.25, 5.3), (0, 5.05), (0, hole - 0.1), (-0.9, hole - 0.1), (-0.9, 4.55)], 16, 0, False)
    for i in range(16):
        seg(q, "Accent" if i % 2 else "Secondary", -1.35, -0.35, 5.15, 5.6, TAU * i / 16 + 0.01, TAU * (i + 1) / 16 - 0.01)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        hexb(q, (math.cos(a) * 4.4, 0, math.sin(a) * 4.4), (0, 1, 0), 0.34)
    lathe(q, "Accent", [(-3.25, 4.6), (-3.2, 4.92), (-2.6, 4.92), (-2.55, 4.6)], 16, 0, False)
    clampring(q, -4.9, -3.75, 5.1, 4.6)
    clampring(q, -11.6, -10.3, 5.1, 4.55)
    # breech cap
    lathe(q, "Primary", [(-14.0, 2.2), (-13.6, 3.4), (-12.6, 4.25)])
    lathe(q, "Hardware", [(-14.45, 1.0), (-14.3, 1.5), (-13.8, 1.5)], 14)
    for i in range(6):
        a = TAU * i / 6
        hexb(q, (math.cos(a) * 2.6, -13.85, math.sin(a) * 2.6), (0, -1, 0), 0.4)
    # tube ram bars along the pipe, from band to band
    for deg in (52, 128, 218, 322):
        a = math.radians(deg)
        x, z = math.cos(a) * 5.35, math.sin(a) * 5.35
        rod(q, "Hardware", (x, -11.3, z), (x, -4.1, z), 0.36)
        for y in (-10.9, -7.7, -4.35):
            cyl(q, "Detail", (x, y - 0.35, z), (x, y + 0.35, z), 0.6, 8)
        rod(q, "Detail", (x * 0.84, -7.7, z * 0.84), (x, -7.7, z), 0.3)
    # a sight box on the back of the pipe, under a mesh guard
    f = fr((0, -7.5, 4.55), (0, 1, 0), (0, 0, 1))
    q.slab("Primary", f, box(-1.9, -2.3, 1.9, 2.3, 0.45), 0.85, 0.2)
    q.slab("Accent", f @ Matrix.Translation((0, 0.9, 0.7)), box(-1.2, -0.7, 1.2, 0.7, 0.2), 0.4, 0.1)
    for y in (-1.5, -0.7):
        q.slab("Detail", f @ Matrix.Translation((0, y, 0.7)), box(-1.3, -0.2, 1.3, 0.2), 0.35, 0.06)
    guard(q, f, 4.4, 4.8, 1.4, 4, 4)
    # hatches on the flanks and the belly
    for deg in (15, 165, 270):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 4.55 + V(0, -9.0 if deg != 270 else -7.6, 0), (0, 1, 0), n)
        q.slab("Primary", f, box(-1.25, -1.1, 1.25, 1.1, 0.35), 0.4, 0.1)
        q.slab("Detail", f @ Matrix.Translation((0, 0, 0.35)), box(-0.6, -0.25, 0.6, 0.25, 0.1), 0.3, 0.08)
        fbolts(q, f, [(-0.85, -0.7), (0.85, -0.7), (-0.85, 0.7), (0.85, 0.7)], 0.45, 0.24)
    # lugs for the rams
    for s in (-1, 1):
        # a boss wider than the ram's eye, which starts outside the band: no two faces share a plane
        rod(q, "Primary", (s * 3.4, -4.0, 3.0), (s * 4.95, -4.0, 3.0), 1.02, 10)


def cheek(q, s):
    side(q, "Primary", [(-4.3, -8.7), (4.8, -8.7), (2.5, 0.5), (1.3, 1.9), (-1.1, 1.9), (-2.3, 0.5)], s * 5.0, s * 5.95)
    side(q, "Secondary", [(-3.4, -7.6), (3.6, -7.6), (2.3, -2.7), (-2.3, -2.7)], s * 5.85, s * 6.45)
    for y, z in ((-2.7, -7.0), (2.7, -7.0), (-1.9, -3.4), (1.7, -3.4)):
        hexb(q, (s * 6.45, y, z), (s, 0, 0), 0.34)
    side(q, "Hardware", [(-1.5, -6.0), (1.6, -6.0), (1.2, -4.2), (-1.1, -4.2)], s * 6.35, s * 6.75, 0.12)
    for z in (-5.5, -4.75):
        rod(q, "Detail", (s * 6.75, -1.0, z), (s * 6.75, 1.1, z), 0.22)
    stripe(q, fr((s * 5.98, 0.3, -8.1), (0, 0, 1), (s, 0, 0)), 0, 0, 7.6, 0.9, 6)
    hinge(q, (s * 6.3, -2.2, -2.65), (s * 6.3, 2.2, -2.65), 0.36)
    # trunnion: a drum, a white collar, a yellow cap and a ring of bolts
    at = V(0, 0.23, -0.38)
    cyl(q, "Hardware", at + V(s * 4.5, 0, 0), at + V(s * 7.0, 0, 0), 2.1, 16)
    cyl(q, "Secondary", at + V(s * 6.85, 0, 0), at + V(s * 7.35, 0, 0), 1.65, 16)
    cyl(q, "Accent", at + V(s * 7.25, 0, 0), at + V(s * 7.7, 0, 0), 0.9, 14)
    hexb(q, at + V(s * 7.7, 0, 0), (s, 0, 0), 0.5)
    for i in range(5):
        t = TAU * i / 5 + 0.3
        hexb(q, at + V(s * 7.35, math.cos(t) * 1.27, math.sin(t) * 1.27), (s, 0, 0), 0.28)


def ramfoot(q, s):
    """A thick lug that carries the foot out under a ram's lower bracket, with two bolts."""
    pts = [(2.9, -5.4), (4.3, -8.4), (7.5, -8.4), (7.5, -5.9), (5.2, -4.3)]
    pts = [(s * x, y) for x, y in pts]
    if s < 0:
        pts.reverse()
    top = inset(pts, 0.25)
    q.loft("Primary", I4, [[V(x, y, -10.0) for x, y in pts], [V(x, y, -8.65) for x, y in pts], [V(p.x, p.y, -8.4) for p in top]])
    stripe(q, fr((s * 7.5, -7.15, -9.35), (0, 0, 1), (s, 0, 0)), 0, 0, 2.3, 0.8, 2)
    for y in (-6.5, -7.8):
        hexb(q, (s * 7.0, y, -8.4), (0, 0, 1), 0.36)


def shield_front(q):
    up = V(0, -math.sin(math.radians(14)), math.cos(math.radians(14)))
    out = V(0, up.z, -up.y)
    f = fr((0, 7.95, -5.4), up, out)
    q.slab("Primary", f @ Matrix.Translation((0, 0, -0.35)), [(-6.5, -3.1), (6.5, -3.1), (6.5, 3.9), (5.1, 5.35), (-5.1, 5.35), (-6.5, 3.9)], 0.45, 0.1)
    q.slab("Secondary", f, [(-6.2, -2.1), (6.2, -2.1), (6.2, 1.75), (-6.2, 1.75)], 0.6, 0.18)
    q.slab("Secondary", f, [(-6.2, 3.15), (6.2, 3.15), (6.2, 3.8), (4.95, 5.1), (-4.95, 5.1), (-6.2, 3.8)], 0.6, 0.18)
    # the slit, with mesh bars over it
    for i in range(7):
        x = -4.5 + 1.5 * i
        rod(q, "Detail", P(f, x, 1.55, 0.45), P(f, x, 3.35, 0.45), 0.17, 4)
    rod(q, "Detail", P(f, -5.9, 2.45, 0.62), P(f, 5.9, 2.45, 0.62), 0.17, 4)
    for s in (-1, 1):
        q.slab("Accent", f @ Matrix.Translation((s * 5.55, 2.45, 0)), box(-0.55, -0.95, 0.55, 0.95, 0.2), 0.8, 0.15)
        fbolts(q, f, [(s * 5.55, 2.0), (s * 5.55, 2.9)], 0.8, 0.26)
    # hinged upper flap
    for s in (-1, 1):
        hinge(q, P(f, s * 1.3, 3.2, 0.75), P(f, s * 3.9, 3.2, 0.75), 0.36)
        fbolts(q, f, [(s * 4.2, 4.45), (s * 1.8, 4.45)], 0.6)
        # lower plate: a raised panel, bolts in rows
        q.slab("Primary", f @ Matrix.Translation((s * 3.1, 0.1, 0.5)), box(-1.9, -1.0, 1.9, 1.0, 0.4), 0.35, 0.1)
        for y in (-0.35, 0.4):
            q.slab("Detail", f @ Matrix.Translation((s * 3.1, y, 0.78)), box(-1.25, -0.2, 1.25, 0.2), 0.25, 0.06)
        fbolts(q, f, [(s * 5.55, -1.4), (s * 5.55, 0.6), (s * 0.75, -1.4), (s * 0.75, 0.6)], 0.6)
    stripe(q, f, 0, -2.55, 12.4, 1.05, 9, 0.2)
    q.slab("Accent", f @ Matrix.Translation((0, 4.45, 0.55)), box(-0.6, -0.4, 0.6, 0.4, 0.15), 0.4, 0.1)
    # hinged side wings, angled back
    for s in (-1, 1):
        g = fr((s * 6.95, 7.55, -5.65), up, V(s * 0.55, 0.84, 0) + up * 0.0)
        q.slab("Primary", g @ Matrix.Translation((0, 0, -0.3)), box(-1.05, -2.8, 1.05, 3.2, 0.5), 0.4, 0.1)
        q.slab("Secondary", g, box(-0.8, -2.45, 0.8, 2.85, 0.4), 0.45, 0.15)
        fbolts(q, g, [(0, -1.8), (0, 0.3), (0, 2.3)], 0.45, 0.3)
        for y in (-1.5, 2.2):
            hinge(q, P(f, s * 6.4, y - 0.85, 0.35), P(f, s * 6.4, y + 0.85, 0.35), 0.38)
    # the back of the shield: ribs, and a brace each side down to the deck
    for y in (-1.8, 0.8, 3.8):
        rod(q, "Hardware", P(f, -5.9, y, -0.45), P(f, 5.9, y, -0.45), 0.32)
        fbolts(q, fr(P(f, 0, 0, 0), up, -out), [(-4.6, y), (4.6, y)], 0.55, 0.36)
    for s in (-1, 1):
        a, b = V(s * 3.4, 4.4, -8.6), P(f, s * 3.4, 0.9, -0.4)
        rod(q, "Hardware", a, b, 0.45, 8)
        cyl(q, "Accent", a.lerp(b, 0.35), a.lerp(b, 0.6), 0.65, 14)
        for p in (a, b):
            cyl(q, "Detail", p - V(0.6, 0, 0), p + V(0.6, 0, 0), 0.6, 8)


def rear(q):
    """Behind: a caged pump box and two shells in a clamp rack."""
    for x in (-1.45, 1.45):
        shell(q, x, -5.7, -8.5, 1.15, 5.4)
    rod(q, "Hardware", (-3.2, -5.7, -5.4), (3.2, -5.7, -5.4), 0.3)
    for s in (-1, 1):
        rod(q, "Hardware", (s * 3.0, -5.7, -8.6), (s * 3.0, -5.7, -5.2), 0.38, 8)
        cyl(q, "Accent", (s * 3.0, -5.7, -7.2), (s * 3.0, -5.7, -6.4), 0.62, 14)
    for x in (-1.45, 1.45):
        cyl(q, "Detail", (x, -5.7, -5.75), (x, -5.7, -5.05), 1.34, 14, 0.05)
    # pump box in front of the shells, under a guard
    f = fr((0, -3.3, -8.55), (0, 1, 0), (0, 0, 1))
    q.slab("Hardware", f, box(-2.6, -1.0, 2.6, 2.0, 0.3), 1.7, 0.2)
    guard(q, f @ Matrix.Translation((0, 0.5, 1.7)), 4.4, 2.6, 0.55, 5, 3)
    for s in (-1, 1):
        pipe(q, "Hardware", [V(s * 2.5, -3.0, -7.8), V(s * 4.2, -3.0, -6.4), V(s * 4.6, -1.0, -3.6), V(s * 3.4, 0.0, -2.0)], 0.34, 6, 1)
        for p in (V(s * 4.2, -3.0, -6.4), V(s * 4.6, -1.0, -3.6), V(s * 2.7, -3.0, -7.63)):
            cyl(q, "Detail", p - V(0, 0, 0.35), p + V(0, 0, 0.35), 0.55, 8)


def build():
    b = Remake("RiotMortar", (16, 20, 20), COL, MESHES)
    look(b, **LOOK)
    q = b.node("keep", soft=0)
    deck(q)
    with q.placed(TUBE):
        checkpoint_tube(q)
    for s in (-1, 1):
        cheek(q, s)
        a, c = V(s * 5.7, -7.1, -7.9), T(s * 5.82, -4.0, 3.0)
        ram(q, a, c, 0.78)
        side(q, "Primary", [(-8.0, -8.7), (-6.2, -8.7), (-6.7, -7.5), (-7.5, -7.5)], s * 4.9, s * 6.5)
        ramfoot(q, s)
    shield_front(q)
    rear(q)
    return b
