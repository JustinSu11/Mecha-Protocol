"""Jack Stand: a leg built from a garage jack, a box thigh and a screw-jack shin clad in plates off three machines.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000
MESHES = {}
for _p in ("Thigh", "Shin", "Foot"):
    _n = "keep" + _p.lower()
    MESHES.update(
        {
            f"Primary.{_p}": [(_n, ("Primary",))],
            f"Secondary.{_p}": [(_n, ("Secondary",))],
            f"Accent.{_p}": [(_n, ("Accent",))],
            f"Hardware.{_p}": [(_n, ("Hardware", "Gold"))],
            f"Detail.{_p}": [(_n, ("Detail", "Ivory"))],
        }
    )

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.8))
I4 = Matrix.Identity(4)
XA = Vector((1, 0, 0))


def V(x, y, z):
    return Vector((x, y, z))


def side(q, ch, pts, x0, x1, c=0.18):
    """A plate seen from the side: a (y, z) outline, from x0 to x1, chamfered on the x1 face."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    pts = list(pts) if area > 0 else list(pts)[::-1]
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if x1 > x0 else -1
    q.loft(ch, I4, [[(x0, p.x, p.y) for p in e], [(x1 - d * c, p.x, p.y) for p in e], [(x1, p.x, p.y) for p in t]])


def armor(q, ch, line, widths, t=0.8, out=1, c=0.35, lift=0.0, x=0.0):
    """A thick bent plate along a side profile. line = (y, z) of its outer face, widths = half widths, out = which way it faces."""
    P = [V(x, y, z) for y, z in line]
    rings = []
    for i, (p, w) in enumerate(zip(P, widths)):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = V(0, -d.z, d.y)
        if n.y * out < 0:
            n = -n
        cc = min(c, w * 0.6, t * 0.6)
        sec = [(-w, -t), (-w, -cc), (-w + cc, 0), (w - cc, 0), (w, -cc), (w, -t)]
        rings.append([p + V(a, 0, 0) + n * (h + lift) for a, h in sec])
    q.loft(ch, I4, rings)


def cyl(q, ch, a, b, r, sides=10, ends=0.1):
    """A short round piece. A thin one has a chamfer on one end only, and fewer sides."""
    if r < 0.9:
        spun(q, ch, a, b, [(0, r), (1 - ends * 2, r), (1, r * 0.75)], min(sides, 8))
    else:
        spun(q, ch, a, b, [(0, r * 0.82), (ends * 1.6, r), (1, r * 0.92)], min(sides, 10 if r >= 1.5 else 8))


def hexb(q, at, n, r=0.36, ch="Detail"):
    """A new bolt head standing out along n."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * r * 0.95, [(0, r * 1.08), (1, r * 0.82)], 4)


def hole(q, at, n, r=0.34):
    """An old empty bolt hole with its bare rim."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, "Ivory", at - n * 0.1, at + n * 0.13, [(0, r * 1.4), (1, r * 1.3)], 6)
    spun(q, "Hardware", at - n * 0.05, at + n * 0.29, [(0, r * 0.85), (1, r * 0.7)], 5)


def boltx(q, x, pts, r=0.34, ch="Detail"):
    for y, z in pts:
        hexb(q, (x, y, z), (1 if x > 0 else -1, 0, 0), r, ch)


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    """A strut of octagon section: w along x, d across."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = XA.cross(u)
    f = f.normalized() if f.length > 0.01 else V(0, 1, 0)
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.3
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + V(x, 0, 0) + f * y for x, y in o])
    q.loft(ch, I4, rings)


def slot(q, at, u, v, w, h, ch="Hardware", lift=0.2):
    """A small raised bar on a plate: a vent slit, a pressed rib or a seam. u is along it, v across."""
    at, u, v = Vector(at), Vector(u).normalized(), Vector(v).normalized()
    n = u.cross(v).normalized()
    q.loft(
        ch,
        I4,
        [
            [at + u * a * w / 2 * k + v * b * h / 2 * k + n * z for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for z, k in ((-0.12, 1.0), (lift, 0.94))
        ],
    )


def adapter(q, at, u, v, w, h, th=0.35, r=0.3, ch="Ivory", slots=0):
    """SIGNATURE. A bare steel adapter plate with cut corners, a new bolt in each and an old slot. It faces u x v."""
    f = frame(at, u, v)
    n = Vector(u).cross(Vector(v)).normalized()
    c = min(w, h) * 0.22
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, c), th, 0.09)
    for a, b in ((-1, -1), (1, 1), (-1, 1), (1, -1))[: 4 if w * h > 9 else 2]:
        hexb(q, f @ Vector((a * (w / 2 - r * 1.7), b * (h / 2 - r * 1.7), th - 0.02)), n, r)
    if slots:
        slot(q, f @ Vector((0, 0, th)), u, v, w * 0.34, min(h * 0.14, 0.4), "Hardware", 0.1)


def chip(q, at, u, v, s, seed, ch="Ivory"):
    """A scratch down to the metal."""
    d = random.Random(seed)
    at, u, v = Vector(at), Vector(u).normalized(), Vector(v).normalized()
    n = u.cross(v).normalized()
    for k in range(2):
        o = at + u * d.uniform(-s, s) + v * d.uniform(-s, s) * 0.6
        a, b = d.uniform(0.3, 0.8) * s, d.uniform(0.07, 0.16)
        pts = [o - u * a, o + u * a * 0.3 - v * b, o + u * a, o - u * a * 0.1 + v * b * 1.6]
        q.loft(ch, I4, [[p + n * z for p in pts] for z in (-0.1, 0.07 + k * 0.012)])


def ram(q, a, b, r, body="Accent"):
    """A hydraulic ram off a donor machine: eyes, a painted barrel with a gland, a bright rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.6)
    spun(q, body, a, m, [(0, r * 0.8), (0.08, r), (1, r)], 8)
    spun(q, "Hardware", m - u * 0.5, m + u * 0.3, [(0, r * 1.32), (1, r * 1.32)], 8)
    spun(q, "Detail", m, b, [(0, r * 0.6), (1, r * 0.6)], 6)
    for e in (a, b):
        spun(q, "Hardware", e - XA * r * 1.3, e + XA * r * 1.3, [(0, r * 0.95), (1, r * 0.95)], 6)


def clamp(q, a, b, t, r, ch="Ivory"):
    """A split hose clamp with its screw."""
    a, b = Vector(a), Vector(b)
    u, p = (b - a).normalized(), a.lerp(b, t)
    spun(q, ch, p - u * 0.3, p + u * 0.3, [(0, r), (1, r)], 8)
    s = 1 if p.x >= 0 else -1
    hexb(q, p + XA * s * r * 0.9, (s, 0, 0), 0.26, "Hardware")


def hose(q, pts, r=0.34, smooth=2, clamps=2):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 5, smooth)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        spun(q, "Detail", e - d * 0.1, e + d * r * 2.4, [(0, r * 1.55), (1, r * 1.4)], 6)
    for i in range(clamps):
        k = int((i + 1) * (len(P) - 1) / (clamps + 1))
        d = (P[k + 1] - P[k - 1]).normalized()
        spun(q, "Ivory", P[k] - d * 0.25, P[k] + d * 0.25, [(0, r * 1.5), (1, r * 1.5)], 6)


def drum(q, at, r, half, cap, n=3):
    """A joint across the leg: a dark drum, a bolted flange off another machine and a painted cap on both sides."""
    at = Vector(at)
    spun(
        q,
        "Hardware",
        at - XA * half,
        at + XA * half,
        [(0, r * 0.82), (0.06, r), (0.3, r), (0.32, r * 0.84), (0.68, r * 0.84), (0.7, r), (0.94, r), (1, r * 0.82)],
        10,
    )
    for s in (-1, 1):
        spun(q, "Ivory", at + XA * s * (half - 0.15), at + XA * s * (half + 0.3), [(0, r * 0.84), (0.8, r * 0.84), (1, r * 0.76)], 14)
        spun(q, cap, at + XA * s * (half + 0.2), at + XA * s * (half + 0.62), [(0, r * 0.48), (0.7, r * 0.48), (1, r * 0.4)], 14)
        hexb(q, at + XA * s * (half + 0.6), (s, 0, 0), r * 0.22)
        for i in range(n):
            t = TAU * i / n + 0.3
            hexb(q, at + V(s * (half + 0.28), math.cos(t) * r * 0.66, math.sin(t) * r * 0.66), (s, 0, 0), 0.32)
    if r > 2.5:
        guard(q, at, r, half, cap)


def guard(q, at, r, half, cap):
    """What breaks up a big drum: two bolted clamp bands, a donor cover plate on its back and ribs out to the ends."""

    def way(deg):
        return V(0, math.cos(math.radians(deg)), math.sin(math.radians(deg)))

    for s in (-1, 1):
        x = XA * s * 1.85
        spun(q, "Ivory", at + x - XA * 0.34, at + x + XA * 0.34, [(0, r * 1.08), (1, r * 1.08)], 14)
        for deg in (90, 180):
            hexb(q, at + x + way(deg) * r * 1.08, way(deg), 0.34)
        for deg in (125, 180, 235):
            q.loft(
                "Ivory",
                I4,
                [
                    [at + XA * x + way(deg + d) * r * k for d, k in ((-5, 0.96), (-3.5, 1.09), (3.5, 1.09), (5, 0.96))]
                    for x in (s * 2.1, s * (half - 0.3))
                ],
            )
    rings = []
    for deg in (112, 140, 170, 200, 220):
        rings.append([at + XA * x + way(deg) * r * k for x, k in ((-1.45, 0.8), (-1.45, 1.02), (-1.15, 1.11), (1.15, 1.11), (1.45, 1.02), (1.45, 0.8))])
    q.loft(cap, I4, rings)
    for deg in (155, 185):
        d = way(deg)
        slot(q, at + d * r * 1.09, XA, XA.cross(d) if XA.cross(XA.cross(d)).dot(d) < 0 else -XA.cross(d), 2.0, 0.45, "Hardware", 0.22)
    for x in (-0.9, 0.9):
        hexb(q, at + XA * x + way(128) * r * 1.09, way(128), 0.34)


def bracket(q, a, b, gap, r, c1="Ivory", c2="Accent"):
    """SIGNATURE. A doubled bracket: two mismatched struts with a bolted eye at each end."""
    a, b = Vector(a), Vector(b)
    for k, ch in ((0.5, c1), (-0.5, c2)):
        o = XA * gap * k
        beam(q, ch, a + o, b + o, r * 0.8, r * 1.3)
    for e in (a, b):
        spun(q, "Hardware", e - XA * (gap * 0.5 + r), e + XA * (gap * 0.5 + r), [(0, r * 0.9), (1, r * 0.9)], 8)
        for k in (1, -1):
            hexb(q, e + XA * k * (gap * 0.5 + r), (k, 0, 0), r * 1.1)


def buckle(q, at, along_, out):
    """A small cam buckle on a strap: two steel cheeks and an orange lever."""
    at, a, o = Vector(at), Vector(along_).normalized(), Vector(out).normalized()
    up = a.cross(o).normalized()
    for k in (-0.8, 0.8):
        slot(q, at + a * k, up, a if up.cross(a).dot(o) > 0 else -a, 1.5, 0.35, "Ivory", 0.5)
    slot(q, at + o * 0.2, a, up if a.cross(up).dot(o) > 0 else -up, 1.7, 0.8, "Primary", 0.35)


def socket(q, cap="Accent"):
    """The turntable that hangs on the mech, the neck below it and the hip."""
    spun(q, "Hardware", (0, -0.3, 25), (0, -0.3, 23.3), [(0, 4.3), (0.15, 4.7), (0.8, 4.7), (1, 4.0)], 14)
    spun(q, "Ivory", (0, -0.3, 23.55), (0, -0.3, 22.7), [(0, 4.1), (0.3, 4.4), (1, 3.9)], 16)
    for i in range(6):
        t = TAU * i / 6 + 0.39
        d = V(math.cos(t), math.sin(t), 0)
        hexb(q, V(0, -0.3, 24.2) + d * 4.6, d, 0.38)
    beam(q, "Hardware", (0, -0.6, 23.2), HIP, 2.4, 2.0)
    drum(q, HIP, 2.75, 4.7, cap)


def box_(q, ch, x0, x1, y0, y1, z0, z1, c=0.4):
    """A block with its long edges cut."""
    side(q, ch, [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)], x0, x1, c * 0.6)


def finish(b, parts):
    look(b, **MAT)
    for name, make in parts:
        make(b.node("keep" + name, soft=0))
    return b


# Jack Stand.


def thigh(q):
    socket(q, "Accent")
    beam(q, "Hardware", HIP, KNEE, 2.0, 1.7)
    # the box: a dark core, and a shell of three donor plates with gaps between them
    box_(q, "Hardware", -4.5, 4.5, 0.2, 5.8, 10.0, 21.6, 0.8)
    # front: machine orange, with its pressed ribs
    armor(q, "Primary", [(6.0, 22.2), (6.9, 18.0), (7.1, 13.6), (6.8, 9.8)], [4.4, 4.9, 4.9, 4.4], 1.0)
    for x in (-2.9, -1.5):
        slot(q, (x, 7.02, 14.4), (0, 0, 1), (-1, 0, 0), 4.2, 0.55, "Primary", 0.26)
    number(q, face((2.0, 7.08, 14.6), (-1, 0, 0), (0, 0, 1), (0, 1, 0)), "37", 2.8, "Secondary", 4, 0.06)
    adapter(q, (0, 6.55, 20.3), (-1, 0, 0), (0, -0.2, 0.98), 6.2, 2.2, 0.4, 0.34)
    hole(q, (-3.9, 7.05, 12.2), (0, 1, 0), 0.34)
    hole(q, (3.9, 6.95, 18.3), (0, 1, 0), 0.34)
    chip(q, (-2.5, 7.08, 17.3), (-1, 0, 0.3), (0.3, 0, 1), 1.1, 1)
    chip(q, (2.8, 7.05, 11.0), (-1, 0, 0), (0, 0, 1), 0.9, 2)
    # flanks: truck white on the right, sea green on the left
    for s, ch in ((1, "Secondary"), (-1, "Accent")):
        side(q, ch, [(0.3, 21.6), (5.2, 22.3), (5.9, 16.0), (5.7, 9.6), (1.2, 9.4), (-0.4, 14.0)], s * 4.4, s * 5.45, 0.25)
        x = s * 5.45
        up, out = (0, 0, 1), V(s, 0, 0)
        for z in (20.6, 19.7, 18.8):
            slot(q, (x, 3.3, z), (0, s, 0), up, 2.8, 0.42)
        adapter(q, (x, 2.8, 11.4), (0, s, 0), up, 4.4, 2.5, 0.25, 0.3, slots=1)  # under the strap
        for y, z in ((1.0, 16.9), (4.9, 16.9), (0.6, 13.6), (5.1, 13.4)):
            hexb(q, (x, y, z), out)
    number(q, face((5.5, 2.9, 17.2), (0, 1, 0), (0, 0, 1), (1, 0, 0)), "62", 2.2, "Hardware", 9, 0.05)
    # a hatch with hinge and latch on the green flank
    side(q, "Hardware", [(1.3, 15.7), (4.7, 15.7), (4.7, 18.0), (1.3, 18.0)], -5.3, -5.62, 0.08)
    side(q, "Accent", [(1.55, 15.95), (4.45, 15.95), (4.45, 17.75), (1.55, 17.75)], -5.55, -5.85, 0.1)
    for y in (2.0, 4.0):
        cyl(q, "Detail", (-5.95, y - 0.45, 17.8), (-5.95, y + 0.45, 17.8), 0.28, 6)
    slot(q, (-5.86, 3.0, 16.3), (0, -1, 0), (0, 0, 1), 0.9, 0.35, "Ivory", 0.2)
    chip(q, (5.47, 4.4, 14.4), (0, 1, 0.4), (0, -0.4, 1), 0.8, 3)
    chip(q, (-5.47, 2.6, 13.6), (0, -1, 0.3), (0, 0.3, 1), 0.9, 5)
    # the ratchet strap round the whole box
    loop = [(-5.7, 0.2, 12.9), (-5.7, 5.9, 12.9), (-4.8, 7.35, 12.9), (4.8, 7.35, 12.9), (5.7, 5.9, 12.9), (5.7, 0.2, 12.9), (4.4, -0.5, 12.9), (-4.4, -0.5, 12.9)]
    strap(q, loop, (0, 0, 1), 1.05, 0.24)
    ratchet(q, (-2.3, 7.5, 12.9), (-1, 0, 0), (0, 1, 0), 0.75)
    # the bare steel gray plate low on the front, on two hinge knuckles
    armor(q, "Ivory", [(6.45, 9.0), (6.0, 7.0), (5.0, 5.2)], [4.4, 4.2, 3.3], 0.9)
    box_(q, "Hardware", -3.6, 3.6, 2.6, 5.4, 5.6, 9.8, 0.5)
    for x in (-3.2, 3.2):
        cyl(q, "Hardware", (x - 0.8, 6.0, 9.45), (x + 0.8, 6.0, 9.45), 0.55, 8)
    for x, y, z in ((-3.2, 6.45, 8.3), (3.2, 6.45, 8.3), (-2.5, 5.65, 6.2), (2.5, 5.65, 6.2)):
        hexb(q, (x, y, z), (0, 1, 0.2), 0.38)
    for z, y in ((7.9, 6.28), (7.1, 6.0)):
        slot(q, (0, y, z), (-1, 0, 0), (0, 0.35, 1), 3.0, 0.4)
    # bone below the box: ribbed collars and doubled brackets
    for t in (0.55, 0.7, 0.83):
        p = HIP.lerp(KNEE, t)
        beam(q, "Ivory", p - V(0, -0.1, 0.4), p + V(0, -0.1, 0.4), 2.5, 2.1)
    for s in (-1, 1):
        bracket(q, (s * 3.3, 0.8, 10.3), (s * 3.0, 2.3, 3.6), 0.7, 0.3, "Ivory", "Primary" if s > 0 else "Accent")
    # the back: a crossbar and two jack rams, a plate over the core and two hoses
    beam(q, "Hardware", (0, -4.6, 17.2), (0, -0.4, 17.0), 1.0, 0.7)
    cyl(q, "Primary", (-3.72, -4.7, 17.2), (3.72, -4.7, 17.2), 0.85, 12)
    for x in (-1.2, 0.0, 1.2):
        cyl(q, "Ivory", (x - 0.3, -4.7, 17.2), (x + 0.3, -4.7, 17.2), 1.05, 10)
    for s in (-1, 1):
        hexb(q, (s * 3.67, -4.7, 17.2), (s, 0, 0), 0.55)
        a, c = V(s * 2.6, -4.7, 16.9), V(s * 2.4, -1.8, 4.4)
        ram(q, a, c, 0.75, "Accent")
        clamp(q, a, c, 0.24, 1.0)
        clamp(q, a, c, 0.84, 0.72)
        hose(q, [(s * 3.9, -0.3, 17.6), (s * 4.2, -2.6, 14.0), (s * 3.9, -1.6, 8.8), (s * 2.4, 0.2, 7.0)], 0.34, 2, 1)
    cyl(q, "Hardware", (-3.0, -1.8, 4.4), (3.0, -1.8, 4.4), 0.7, 10)
    beam(q, "Hardware", (0, -1.8, 4.4), (0, 1.6, 4.6), 1.3, 0.6)
    armor(q, "Secondary", [(-0.9, 15.6), (-1.2, 12.6), (-0.6, 10.0)], [3.2, 3.4, 2.8], 0.6, -1)
    for i in range(3):
        slot(q, (0, -1.22, 13.8 - i * 0.9), (1, 0, 0), (0, 0, 1), 3.4, 0.4)
    for x in (-2.5, 2.5):
        for z in (15.0, 10.8):
            hexb(q, (x, -1.0, z), (0, -1, 0))


def shin(q):
    drum(q, KNEE, 3.05, 4.3, "Primary")
    # the knee guard: two thick blocks with a slot between them, on arms
    for z0, z1, y1 in ((1.9, 4.5, 7.1), (-1.6, 1.0, 7.3)):
        box_(q, "Accent", -3.9, 3.9, 4.6, y1, z0, z1, 0.6)
        for x in (-2.9, 2.9):
            hexb(q, (x, y1, (z0 + z1) / 2), (0, 1, 0), 0.4)
        slot(q, (0, y1, (z0 + z1) / 2), (-1, 0, 0), (0, 0, 1), 3.4, 0.75, "Ivory", 0.22)
    box_(q, "Hardware", -2.8, 2.8, 3.6, 5.4, -0.6, 3.6, 0.4)
    for x in (-1.9, 1.9):
        beam(q, "Ivory", (x, 7.35, -0.9), (x, 7.15, 3.8), 0.4, 0.28)
    for s in (-1, 1):
        adapter(q, (s * 3.9, 5.85, -0.3), (0, s, 0), (0, 0, 1), 1.9, 2.2, 0.3, 0.25, slots=0)
    # the neck and the guide rails of the jack
    beam(q, "Hardware", (0, 2.6, 0.0), (0, 1.8, -3.0), 3.0, 2.0)
    beam(q, "Hardware", (0, -0.8, -12.8), (0, -2.6, -18.8), 2.2, 1.6)
    # upper sleeve: a square housing, truck white in front, orange behind
    box_(q, "Hardware", -4.5, 4.5, -2.4, 4.8, -9.0, -2.4, 0.7)
    armor(q, "Secondary", [(6.0, -2.2), (5.9, -5.6), (5.0, -9.2)], [5.0, 5.4, 5.3], 1.4)
    armor(q, "Primary", [(-2.9, -2.3), (-3.6, -5.6), (-3.9, -9.2)], [4.6, 5.0, 4.8], 1.1, -1)
    for s in (-1, 1):
        out = V(s, 0, 0)
        side(q, "Secondary", [(1.2, -2.6), (4.7, -2.8), (4.2, -9.0), (0.6, -8.8)], s * 4.4, s * 5.25, 0.2)
        for z in (-3.9, -4.9, -5.9, -6.9):
            slot(q, (s * 4.5, -1.1, z), (0, s, 0), (0, 0, 1), 2.4, 0.45, "Ivory", 0.2)
        for y, z in ((2.0, -3.4), (3.9, -3.5), (1.5, -8.0), (3.5, -8.1)):
            hexb(q, (s * 5.25, y, z), out)
        hole(q, (s * 5.25, 2.8, -5.8), out, 0.45)
        for x in (s * 4.0,):
            hexb(q, (x, 6.0, -3.2), (0, 1, 0), 0.4)
            hexb(q, (x, 5.6, -8.0), (0, 1, 0), 0.4)
    number(q, face((0.2, 5.95, -5.4), (-1, 0, 0), (0, 0, 1), (0, 1, 0)), "8", 3.4, "Primary", 6, 0.05)
    for x in (-2.9, 2.9):
        adapter(q, (x, 5.9, -5.5), (-1, 0, 0), (0, 0.06, 1), 2.0, 5.0, 0.3, 0.26)
    # a filler cap and a lifting eye on the back
    cyl(q, "Ivory", (1.8, -3.3, -4.4), (1.8, -4.4, -4.5), 1.0, 12)
    cyl(q, "Hardware", (1.8, -4.2, -4.5), (1.8, -4.85, -4.55), 0.6, 8)
    for i in range(3):
        slot(q, (-1.7, -3.75, -4.6 - i * 1.0), (1, 0, 0), (0, -0.1, 1), 2.8, 0.45)
    adapter(q, (0, -3.75, -7.8), (1, 0, 0), (0, 0.1, 1), 7.0, 1.6, 0.35, 0.3, slots=0)
    # the screw of the jack with its nut, its crank handle and two guide posts
    a, c = V(0, 1.4, -8.6), V(0, -0.9, -13.4)
    spun(q, "Hardware", a, c, [(0, 2.3), (1, 2.3)], 10)
    for t in (0.2, 0.52, 0.72, 0.9):
        o, d = a.lerp(c, t), (c - a).normalized()
        spun(q, "Ivory", o - d * 0.28, o + d * 0.28, [(0, 2.45), (0.5, 3.15), (1, 2.45)], 10)
    cyl(q, "Primary", a.lerp(c, 0.3), a.lerp(c, 0.42), 3.3, 8)
    n = (c - a).normalized()
    m = a.lerp(c, 0.36)
    cyl(q, "Detail", m + V(0, -3.0, -1.4), m + V(0, -4.3, -2.0), 0.42, 8)
    cyl(q, "Accent", m + V(-1.3, -4.3, -2.0), m + V(1.3, -4.3, -2.0), 0.5, 8)
    for s in (-1, 1):
        a2, c2 = V(s * 4.2, 2.0, -8.6), V(s * 4.2, -0.4, -13.4)
        cyl(q, "Detail", a2, c2, 0.52, 8)
        clamp(q, a2, c2, 0.5, 0.85, "Ivory")
    # lower sleeve: sea green, with an orange door in front
    box_(q, "Hardware", -4.3, 4.3, -3.6, 2.2, -16.8, -12.4, 0.7)
    armor(q, "Accent", [(3.3, -12.4), (2.9, -14.6), (1.8, -17.2)], [5.0, 5.2, 4.8], 1.1)
    armor(q, "Accent", [(-4.1, -11.9), (-4.9, -14.4), (-4.9, -16.9)], [4.6, 4.8, 4.4], 1.0, -1)
    for s in (-1, 1):
        out = V(s, 0, 0)
        side(q, "Accent", [(-3.6, -12.3), (1.8, -12.8), (0.9, -16.9), (-4.2, -16.9)], s * 4.2, s * 5.1, 0.2)
        adapter(q, (s * 5.1, -1.3, -14.6), (0, s, 0), (0, 0, 1), 3.4, 3.0, 0.35, 0.3)
        hexb(q, (s * 5.1, -3.4, -13.2), out)
        for x in (s * 4.0,):
            hexb(q, (x, 3.1, -13.2), (0, 1, 0), 0.38)
            hexb(q, (x, -4.9, -14.6), (0, -1, 0), 0.38)
    # over the steel plates on both flanks, never through them; closed once, so no stretch of webbing lies on itself
    half = [(5.22, -4.9), (5.68, -3.1), (5.68, 0.5), (5.4, 2.5), (4.6, 3.3)]
    loop = [(4.4, -5.35)] + half[:] + [(-x, y) for x, y in half[::-1]] + [(-4.4, -5.35), (4.4, -5.35)]
    q.bent("Gold", [V(x, y, -14.6) for x, y in loop], [1.0] * len(loop), 0.24, V(0, 0, 1), 0.05)
    buckle(q, (2.0, 3.45, -14.6), (1, 0, 0), (0, 1, 0))
    for s in (-1, 1):
        hose(q, [(s * 3.0, -3.6, -3.4), (s * 3.5, -5.0, -8.0), (s * 3.2, -3.6, -12.6)], 0.36, 2, 2)
    chip(q, (0.8, -4.47, -13.0), (1, 0, 0), (0, 0.32, 1), 1.0, 11)


def foot(q):
    drum(q, ANKLE, 1.9, 4.0, "Accent", 3)
    spun(q, "Hardware", (0, -2.4, -19.6), (0, -1.0, -23.0), [(0, 2.2), (0.4, 2.6), (0.7, 3.2), (1, 3.9)], 16)
    cyl(q, "Ivory", (0, -1.2, -22.3), (0, -1.0, -22.9), 4.3, 16)
    for i in range(6):
        t = TAU * i / 6
        hexb(q, (math.cos(t) * 3.9, -1.0 + math.sin(t) * 3.9, -22.3), (0, 0, 1), 0.34)
    # the square pad of the stand: black rubber, then the orange pan
    q.slab("Hardware", frame((0, 0, -24.7), (1, 0, 0), (0, 1, 0)), box(-5.8, -7.3, 5.8, 7.1, 1.3), 0.85, 0.2)
    for y in (-4.0, 3.8):
        slot(q, (0, y, -24.7), (1, 0, 0), (0, -1, 0), 9.0, 2.2, "Hardware", 0.3)
    q.slab("Primary", frame((0, 0, -24.0), (1, 0, 0), (0, 1, 0)), box(-5.5, -7.0, 5.5, 6.8, 1.6), 1.25, 0.3)
    for s in (-1, 1):
        out = V(s, 0, 0)
        # four corner feet in the paint of another stand
        for y in (-5.6, 5.4):
            box_(q, "Secondary", s * 3.4, s * 5.95, y - 1.5, y + 1.5, -23.9, -22.35, 0.35)
            hexb(q, (s * 4.7, y, -22.35), (0, 0, 1), 0.5)
        adapter(q, (s * 5.5, -0.1, -23.4), (0, s, 0), (0, 0, 1), 4.6, 1.05, 0.3, 0.2, slots=1)
        ram(q, (s * 2.7, 3.6, -22.4), (s * 3.3, -0.8, -19.4), 0.42, "Primary")
        bracket(q, (s * 2.6, -5.6, -22.5), (s * 2.9, -3.4, -19.6), 0.55, 0.26, "Ivory", "Accent")
    # the toe shield and the heel step
    armor(q, "Accent", [(2.0, -21.4), (4.4, -21.6), (6.6, -22.6)], [2.6, 2.8, 2.3], 0.9)
    for x in (-1.6, 1.6):
        hexb(q, (x, 3.6, -21.55), (0, 0.1, 1), 0.36)
        slot(q, (x * 0.5, 5.4, -22.06), (0, 0.9, -0.4), (-1, 0, 0), 1.6, 0.4)
    adapter(q, (0, -5.2, -22.75), (1, 0, 0), (0, 1, 0), 4.6, 2.8, 0.45, 0.34)
    beam(q, "Hardware", (0, -4.2, -22.0), (0, -3.0, -19.8), 1.2, 0.6)
    chip(q, (2.3, -1.6, -22.75), (1, 0, 0), (0, 1, 0), 0.8, 13)
    chip(q, (-2.6, 4.0, -22.75), (1, 0.4, 0), (-0.4, 1, 0), 0.8, 17)


def build():
    b = Remake("SalvageLeg", (12, 16, 50), PAINT, MESHES)
    return finish(b, (("thigh", thigh), ("shin", shin), ("foot", foot)))
