"""Nightstick: a riot vehicle's slim leg, black forked shields with white blades, a segmented bow calf, baton ram bars.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotLeg import CH, I4, V, X_, beam, stripe

GRADE = "Riot"
PLAIN = 9000
# Everything is a clean low shape that the far model keeps as it is.
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.4))


def cyl(q, ch, a, b, r, sides=8):
    """A plain drum: two rings and two caps, the cheapest round shape."""
    spun(q, ch, a, b, [(0, r), (1, r)], sides)


def hexb(q, at, n, r=0.36, ch="Detail"):
    """A bolt head standing out along n, five sides to stay cheap."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.1, at + n * r * 0.95, [(0, r * 1.05), (1, r * 0.85)], 5)


def boltx(q, x, pts, r=0.36, ch="Detail"):
    for y, z in pts:
        hexb(q, (x, y, z), (1 if x > 0 else -1, 0, 0), r, ch)


def boltf(q, pts, r=0.36, ch="Detail", n=(0, 1, 0)):
    for p in pts:
        hexb(q, p, n, r, ch)


def drum(q, at, half, r, n=5):
    """A joint: a black drum with two bands, a white collar and a bolted yellow cap on each end."""
    at = Vector(at)
    spun(q, "Hardware", at - X_ * half, at + X_ * half, [(0, r * 0.82), (0.05, r), (0.3, r), (0.33, r * 0.82), (0.67, r * 0.82), (0.7, r), (0.95, r), (1, r * 0.82)], 14)
    # raised light steel ribs round the drum, as on the elbow of the Riot fist
    for x in (-0.5, 0.0, 0.5):
        cyl(q, "Detail", at + X_ * (x * half - 0.24), at + X_ * (x * half + 0.24), r * 1.12, 14)
    for s in (-1, 1):
        cyl(q, "Secondary", at + X_ * s * (half - 0.15), at + X_ * s * (half + 0.32), r * 0.8, 14)
        cyl(q, "Accent", at + X_ * s * (half + 0.2), at + X_ * s * (half + 0.62), r * 0.45, 14)
        hexb(q, at + X_ * s * (half + 0.6), (s, 0, 0), r * 0.24)
        for i in range(n):
            t = TAU * i / n + 0.3
            hexb(q, at + V(s * (half + 0.3), math.cos(t) * r * 0.62, math.sin(t) * r * 0.62), (s, 0, 0), 0.34)


def ram(q, a, b, r):
    """A hydraulic ram: eyes on both ends, a dark cylinder with a yellow gland, a bright rod."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * 0.6
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.07, r * 1.15), (1, r * 1.15)], 10)
    cyl(q, "Accent", m - u * 0.45, m + u * 0.35, r * 1.38, 14)
    cyl(q, "Detail", m, b, r * 0.68, 8)
    for e in (a, b):
        cyl(q, "Detail", e - X_ * r * 1.35, e + X_ * r * 1.35, r * 0.95, 6)


def clamp(q, a, b, t, r):
    a, b = Vector(a), Vector(b)
    u, p = (b - a).normalized(), a.lerp(b, t)
    cyl(q, "Detail", p - u * 0.38, p + u * 0.38, r, 8)
    hexb(q, p + X_ * (1 if a.x > 0 else -1) * r * 0.92, (1 if a.x > 0 else -1, 0, 0), 0.3, "Hardware")


def sleeve(q, a, b, t, r, half):
    a, b = Vector(a), Vector(b)
    u, p = (b - a).normalized(), a.lerp(b, t)
    cyl(q, "Secondary", p - u * half, p + u * half, r, 10)
    for e in (-1, 1):
        cyl(q, "Accent", p + u * e * (half - 0.22), p + u * e * (half + 0.12), r * 1.1, 8)


def hose(q, pts, r=0.3):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 6, 2)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * r * 2.4, r * 1.55, 6)


def hinges(q, at, w=1.8, r=0.45):
    at = Vector(at)
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = -w / 2 + w / 3 * i
        cyl(q, ch, at + X_ * (a + 0.04), at + X_ * (a + w / 3 - 0.04), r if i != 1 else r * 1.12, 8)


def mesh(q, at, right, up, w, h, lift=0.55, nx=4, ny=4):
    """A steel mesh guard on a tube frame and four legs."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def T(x, y, z=lift):
        return at + r * x + u * y + out * z

    a, b = w / 2, h / 2
    for x0, y0, x1, y1 in ((-a, -b, a, -b), (a, -b, a, b), (a, b, -a, b), (-a, b, -a, -b)):
        cyl(q, "Hardware", T(x0, y0), T(x1, y1), 0.28, 6)
    for i in range(1, nx):
        x = -a + i * w / nx
        cyl(q, "Detail", T(x, -b), T(x, b), 0.14, 4)
    for i in range(1, ny):
        y = -b + i * h / ny
        cyl(q, "Detail", T(-a, y, lift + 0.08), T(a, y, lift + 0.08), 0.14, 4)
    for x in (-a, a):
        for y in (-b, b):
            cyl(q, "Detail", T(x, y, -0.15), T(x, y, lift + 0.38), 0.4, 6)


def prism(q, ch, pts, x0, x1, c=0.22):
    """A plate seen from the side, an (y, z) outline from x0 to x1, chamfered on both faces."""
    e = [Vector(p) for p in pts]
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(e, e[1:] + e[:1]))
    if area < 0:
        e.reverse()
    t = inset([tuple(p) for p in e], c)
    lo, hi = min(x0, x1), max(x0, x1)
    q.loft(ch, I4, [[(x, p.x, p.y) for p in ring] for x, ring in ((lo, t), (lo + c, e), (hi - c, e), (hi, t))])


def strip(q, ch, line, half, x=0.0, t=0.6, c=0.22):
    """A thick bent plate along (y, z) points of its outer face, x = its middle. The inner side is toward the leg's middle."""
    P = [Vector((0, y, z)) for y, z in line]
    mid = sum(P, Vector()) / len(P)
    rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector((0, -d.z, d.y))
        if n.y * (1 if mid.y > -0.5 else -1) < 0:
            n = -n
        w = half[i] if isinstance(half, list) else half
        cc = min(c, w * 0.5)
        sec = [(-w, -t), (-w, -cc), (-w + cc, 0), (w - cc, 0), (w, -cc), (w, -t)]
        rings.append([p + Vector((x + a, 0, 0)) + n * h for a, h in sec])
    q.loft(ch, I4, rings)


def baton(q, a, b, r, x_side):
    """A tube ram bar like a nightstick: a black grip with yellow bands, a steel tip, a side handle and two clamps."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    cyl(q, "Hardware", a, b, r, 8)
    for e, s in ((a, -1), (b, 1)):
        cyl(q, "Detail", e - u * 0.5, e + u * 0.5, r * 1.45, 8)
    for t in (0.28, 0.42, 0.56):
        p = a.lerp(b, t)
        cyl(q, "Accent", p - u * 0.35, p + u * 0.35, r * 1.22, 8)
    p = a.lerp(b, 0.76)
    cyl(q, "Detail", p - u * 0.55, p + u * 0.55, r * 1.3, 8)
    cyl(q, "Hardware", p, p + Vector((x_side * 1.35, 0, 0)), r * 0.7, 8)
    cyl(q, "Secondary", p + Vector((x_side * 1.1, 0, 0)), p + Vector((x_side * 1.6, 0, 0)), r * 0.95, 8)


def thigh(q):
    # mount
    spun(q, "Hardware", (0, -0.6, 25), (0, -0.6, 23.3), [(0, 3.9), (0.15, 4.4), (0.8, 4.4), (1, 3.8)], 14)
    spun(q, "Primary", (0, -0.6, 23.4), (0, -0.6, 22.3), [(0, 3.4), (0.3, 3.8), (1, 3.0)], 12)
    for i in range(6):
        t = TAU * i / 6 + 0.55
        d = V(math.cos(t), math.sin(t), 0)
        hexb(q, V(0, -0.6, 24.15) + d * 4.3, d, 0.4)
    drum(q, HIP, 4.7, 2.5, 4)
    # the bone and its cooler
    beam(q, "Hardware", (0, -1.0, 19.5), (0, 1.0, 11), 1.5, 1.5)
    beam(q, "Hardware", (0, 1.0, 11), (0, 2.6, 2.4), 1.4, 1.3)
    for y, z in ((-0.2, 16.0), (1.8, 6.6)):
        beam(q, "Detail", (0, y, z - 0.35), (0, y, z + 0.35), 2.0, 1.8)
    # a gearbox in the middle of the fork: a round cover with a bright lid on each side
    cyl(q, "Hardware", (-2.0, 0.8, 11.6), (2.0, 0.8, 11.6), 2.1, 12)
    for s in (-1, 1):
        cyl(q, "Secondary", (s * 1.9, 0.8, 11.6), (s * 2.3, 0.8, 11.6), 1.45, 12)
        cyl(q, "Accent", (s * 2.2, 0.8, 11.6), (s * 2.6, 0.8, 11.6), 0.6, 10)
        for i in range(3):
            t = TAU * i / 3 + 0.5
            hexb(q, (s * 2.3, 0.8 + math.cos(t), 11.6 + math.sin(t)), (s, 0, 0), 0.3)
    # the two forked blades: black shields with a frame, a white panel and a warning foot
    for s in (-1, 1):
        prism(q, "Primary", [(0.2, 23.2), (2.6, 22.9), (6.6, 18.7), (6.6, 16.0), (5.6, 12.4), (4.4, 3.2), (3.6, 3.0), (1.8, 11.0), (0.6, 18.0)], s * 2.5, s * 4.5)
        prism(q, "Secondary", [(1.6, 21.6), (3.0, 21.3), (5.8, 18.2), (5.8, 16.2), (5.1, 13.6), (2.6, 13.4), (1.6, 18.0)], s * 4.35, s * 4.95)
        # a slotted vision port in the white panel
        prism(q, "Hardware", [(2.4, 18.6), (4.6, 18.9), (4.6, 17.4), (2.4, 17.1)], s * 4.85, s * 5.2, 0.1)
        for y in (3.0, 3.8):
            prism(q, "Detail", [(y, 17.4), (y + 0.3, 17.45), (y + 0.3, 18.55), (y, 18.5)], s * 5.1, s * 5.35, 0.06)
        boltx(q, s * 4.95, [(2.2, 20.6), (5.2, 14.8), (2.2, 16.0)], 0.36)
        # lower blade: a frame piece and a second black layer with a latch
        prism(q, "Hardware", [(1.9, 12.6), (5.3, 12.8), (4.3, 4.8), (3.2, 4.8)], s * 4.35, s * 4.8, 0.14)
        prism(q, "Primary", [(2.7, 11.4), (4.6, 11.6), (4.0, 6.6), (3.3, 6.6)], s * 4.7, s * 5.15, 0.14)
        boltx(q, s * 4.8, [(4.8, 12.2), (3.6, 5.6)], 0.34)
        boltx(q, s * 5.15, [(3.7, 8.8)], 0.34)
        cyl(q, "Accent", (s * 4.9, 3.3, 9.0), (s * 4.9, 4.7, 9.1), 0.45, 8)
        stripe(q, (s * 5.02, 3.7, 14.9 - 2.0), (0, s, 0), (0, 0, 1), 2.6, 0.8, 3)
        # white edge strip down the front of each blade, in two hinged pieces
        strip(q, "Secondary", [(3.1, 22.7), (6.95, 18.6), (7.0, 16.2), (6.6, 14.6)], 0.95, s * 3.5, 0.7)
        strip(q, "Secondary", [(6.25, 13.4), (5.75, 11.0), (4.85, 4.6)], [1.0, 0.95, 0.7], s * 3.5, 0.7)
        cyl(q, "Detail", (s * 2.6, 6.4, 14.0), (s * 4.4, 6.4, 14.0), 0.5, 8)
        cyl(q, "Hardware", (s * 3.0, 6.4, 14.0), (s * 4.0, 6.4, 14.0), 0.65, 8)
        boltf(q, [(s * 3.5, 5.4, 20.2), (s * 3.5, 6.95, 17.4), (s * 3.5, 5.72, 10.6), (s * 3.5, 5.25, 7.4)], 0.36)
    # cross ties between the blades, with yellow collars
    for y, z in ((3.6, 19.4), (3.9, 12.8), (3.3, 6.0)):
        cyl(q, "Hardware", (-2.7, y, z), (2.7, y, z), 0.6, 8)
        cyl(q, "Accent", (-0.9, y, z), (0.9, y, z), 0.9, 8)
    # the works in the slot between the blades: a ribbed cylinder low, two steel rods with yellow collars above
    cyl(q, "Hardware", (0, 3.8, 13.0), (0, 3.7, 19.4), 1.5, 12)
    for z in (14.3, 16.1, 17.9):
        cyl(q, "Detail", (0, 3.8, z - 0.3), (0, 3.78, z + 0.3), 1.95, 12)
    cyl(q, "Accent", (0, 3.8, 15.0), (0, 3.79, 15.45), 1.7, 12)
    for s in (-1, 1):
        a, b = Vector((s * 1.4, 4.0, 19.3)), Vector((s * 1.4, 2.0, 22.7))
        cyl(q, "Detail", a, b, 0.45, 8)
        for t in (0.3, 0.72):
            p, u = a.lerp(b, t), (b - a).normalized()
            cyl(q, "Accent", p - u * 0.38, p + u * 0.38, 0.75, 8)
        # a feed line on the inside of each blade, clamped to the blade
        cyl(q, "Detail", (s * 2.2, 4.9, 12.8), (s * 2.2, 4.9, 20.2), 0.36, 6)
        for z in (14.4, 17.4, 19.4):
            cyl(q, "Accent" if z != 17.4 else "Detail", (s * 2.2, 4.9, z - 0.35), (s * 2.2, 4.9, z + 0.35), 0.58, 6)
            cyl(q, "Hardware", (s * 2.1, 4.9, z), (s * 2.7, 4.9, z), 0.34, 6)
    # mesh guard over the cooler in front
    mesh(q, (0, 3.5, 9.4), (-1, 0, 0), (0, 0.14, 1), 3.6, 4.4, 0.8, 3, 4)
    # the white guard blade at the back, hinged to the hip on two arms
    strip(q, "Secondary", [(-3.4, 19.0), (-4.7, 16.4), (-5.6, 12.0), (-5.9, 8.4)], [1.7, 2.0, 1.3, 0.4], 0, 0.8)
    strip(q, "Primary", [(-4.2, 17.9), (-5.0, 16.0), (-5.65, 13.0)], [0.8, 1.0, 0.8], 0, 0.5)
    stripe(q, (0, -5.72, 11.5), (1, 0, 0), (0, -0.2, 1), 2.4, 0.8, 3)
    for y, z in ((-4.95, 16.6), (-5.75, 13.2)):
        boltf(q, [(-1.3, y + 0.05, z), (1.3, y + 0.05, z)], 0.34, n=(0, -1, 0.2))
    for y0, y1, z in ((-1.0, -4.0, 17.4), (0.4, -5.0, 12.4)):
        beam(q, "Hardware", (0, y0, z), (0, y1, z), 0.55, 0.55)
        cyl(q, "Detail", (-1.0, y1 + 0.4, z), (1.0, y1 + 0.4, z), 0.55, 8)
    # two rams behind the bone, on a yoke
    cyl(q, "Primary", (-3.0, -3.0, 16.0), (3.0, -3.0, 16.0), 0.8, 10)
    beam(q, "Hardware", (0, -3.0, 16.0), (0, -0.6, 16.4), 0.8, 0.7)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.6, -3.0, 16.0), (s * 3.2, -3.0, 16.0), 1.05, 10)
        a, b = (s * 1.9, -3.1, 15.7), (s * 1.9, 0.4, 4.6)
        ram(q, a, b, 0.68)
        sleeve(q, a, b, 0.36, 0.98, 0.8)
        clamp(q, a, b, 0.8, 0.72)
        hose(q, [(s * 1.6, -1.6, 18.0), (s * 3.2, -3.2, 12.0), (s * 2.9, -1.4, 7.0), (s * 2.2, 0.8, 4.2)])
        cyl(q, "Detail", (s * 3.1, -3.05, 11.4), (s * 3.1, -2.8, 10.2), 0.55, 8)
    cyl(q, "Hardware", (-2.6, 0.4, 4.6), (2.6, 0.4, 4.6), 0.7, 8)


def shin(q):
    drum(q, KNEE, 3.7, 2.2, 4)
    # the knee blade: a white pointed shield standing over the knee on two arms
    strip(q, "Secondary", [(6.9, 7.8), (7.7, 2.6), (7.0, -0.8), (5.4, -2.6)], [0.3, 2.4, 2.5, 1.4], 0, 1.0)
    strip(q, "Primary", [(7.6, 5.2), (8.0, 2.6), (7.55, 0.4)], [0.5, 1.0, 1.0], 0, 0.5)
    stripe(q, (0, 7.55, -0.55), (-1, 0, 0), (0, 0.35, 1), 3.4, 0.8, 3)
    for s in (-1, 1):
        prism(q, "Hardware", [(3.0, 2.4), (6.6, 3.4), (6.4, 0.6), (3.0, -0.2)], s * 0.9, s * 1.7)
        boltf(q, [(s * 1.55, 7.55, 2.2), (s * 1.5, 7.2, 0.3)], 0.34)
    # bone: two rails and crossbars
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.5, 2.6, 0.0), (s * 1.4, -2.4, -17.6), 0.6, 0.85)
    for y, z in ((1.6, -4.4), (0.4, -8.6), (-0.8, -12.8), (-1.7, -16.0)):
        cyl(q, "Detail", (-2.5, y, z), (2.5, y, z), 0.5, 8)
        cyl(q, "Accent", (-0.6, y, z), (0.6, y, z), 0.85, 8)
    # the bow calf: four hinged black shields that swing back and return to the ankle
    segs = [
        [(3.2, -1.9), (1.0, -1.2), (-1.8, -2.4), (-0.7, -4.6), (1.0, -3.6), (2.8, -3.3)],
        [(-2.3, -2.8), (-4.5, -5.3), (-6.0, -8.3), (-3.9, -9.4), (-2.6, -6.6), (-1.0, -4.9)],
        [(-6.2, -8.9), (-6.6, -11.8), (-5.8, -13.0), (-3.7, -12.4), (-4.1, -10.0)],
        [(-5.6, -13.6), (-4.3, -16.6), (-2.6, -16.2), (-3.6, -12.9)],
    ]
    widths = (3.0, 3.5, 3.3, 2.5)
    for pts, w in zip(segs, widths):
        prism(q, "Primary", pts, -w, w, 0.3)
        mid = sum((Vector(p) for p in pts), Vector((0, 0))) / len(pts)
        small = [tuple(mid + (Vector(p) - mid) * 0.58) for p in pts]
        for s in (-1, 1):
            prism(q, "Hardware", small, s * (w - 0.15), s * (w + 0.35), 0.14)
            boltx(q, s * (w + 0.35), [tuple(mid + (Vector(p) - mid) * 0.38) for p in (pts[0], pts[2], pts[-2])], 0.34)
    # white spine plates along the outside of the bow
    strip(q, "Secondary", [(1.1, -0.95), (-1.9, -2.15), (-3.4, -3.8)], 1.7, 0, 0.55)
    strip(q, "Secondary", [(-3.9, -4.4), (-4.8, -5.5), (-6.25, -8.4)], 1.9, 0, 0.55)
    strip(q, "Secondary", [(-6.6, -9.3), (-6.95, -11.8), (-6.2, -13.1)], 1.8, 0, 0.55)
    stripe(q, (0, -5.8, -7.2), (1, 0, 0), (0, -0.45, 0.9), 3.6, 1.0, 3)
    for y, z in ((-2.2, -2.5), (-4.9, -5.9), (-6.95, -10.4)):
        for x in (-1.1, 1.1):
            hexb(q, (x, y, z), (0, -0.8, 0.5), 0.34)
    for y, z, w in ((-2.0, -3.9, 2.4), (-4.9, -9.2, 2.4), (-5.2, -13.3, 2.0)):
        hinges(q, (0, y, z), w, 0.5)
    # the works inside the bow: two struts to the rails, a gearbox and a mesh guard over it
    for y0, z0, y1, z1 in ((0.6, -8.0, -3.8, -8.4), (-1.0, -13.4, -4.2, -13.0)):
        for s in (-1, 1):
            cyl(q, "Detail", (s * 1.4, y0, z0), (s * 1.4, y1, z1), 0.55, 8)
            cyl(q, "Accent", (s * 1.4, (y0 + y1) / 2 - 0.5, (z0 + z1) / 2), (s * 1.4, (y0 + y1) / 2 + 0.5, (z0 + z1) / 2), 0.85, 8)
    prism(q, "Hardware", [(0.6, -8.8), (-2.8, -7.4), (-3.4, -11.4), (-0.6, -12.2)], -2.0, 2.0, 0.35)
    for s in (-1, 1):
        mesh(q, (s * 2.0, -1.7, -10.0), (0, s, 0), (0, 0, 1), 2.8, 3.2, 0.65, 3, 3)
        hose(q, [(s * 2.3, 1.6, -2.6), (s * 2.9, -0.8, -6.4), (s * 2.6, -1.4, -13.6), (s * 1.9, -2.6, -16.6)])
        cyl(q, "Detail", (s * 2.85, -0.9, -6.3), (s * 2.7, -1.2, -7.6), 0.55, 8)
    # front keel: a white hinged shield over a black backing, with a baton ram bar on each side
    prism(q, "Primary", [(2.8, -2.6), (4.2, -3.1), (2.9, -8.4), (0.2, -13.0), (-0.6, -12.4), (1.0, -7.6), (1.8, -3.0)], -2.2, 2.2, 0.3)
    strip(q, "Secondary", [(4.75, -3.0), (4.35, -5.4), (3.55, -8.0)], [1.9, 2.3, 2.0], 0, 0.7)
    strip(q, "Secondary", [(3.1, -9.2), (1.8, -11.4), (0.75, -13.1)], [1.9, 1.5, 0.6], 0, 0.7)
    stripe(q, (0, 4.7, -4.7), (-1, 0, 0), (0, 0.18, 1), 3.8, 0.9, 3)
    hinges(q, (0, 3.4, -8.7), 2.6, 0.5)
    boltf(q, [(x, y, z) for x in (-1.35, 1.35) for y, z in ((4.15, -6.5), (3.6, -7.9), (2.9, -9.6), (1.95, -11.2))], 0.34)
    for s in (-1, 1):
        a, b = (s * 3.15, 3.4, -2.8), (s * 2.7, -0.6, -15.4)
        baton(q, a, b, 0.5, s)
        for p in (Vector(a).lerp(Vector(b), 0.1), Vector(a).lerp(Vector(b), 0.9)):
            cyl(q, "Detail", p, (s * 1.3, p.y - 0.4, p.z), 0.4, 8)
    cyl(q, "Hardware", (-2.4, -2.2, -16.4), (2.4, -2.2, -16.4), 0.7, 8)


def foot(q):
    drum(q, ANKLE, 2.6, 1.7, 4)
    beam(q, "Hardware", (0, -2.5, -19.2), (0, -0.6, -23.0), 1.7, 1.4, 2.2, 1.6)
    for s in (-1, 1):
        prism(q, "Primary", [(-3.8, -19.0), (-1.4, -19.2), (1.4, -22.6), (-3.8, -22.8)], s * 1.5, s * 2.5)
        boltx(q, s * 2.5, [(-2.8, -21.4), (-1.0, -21.6)], 0.36)
    # the long pointed toe: black sole, white shell, black ridge
    prism(q, "Hardware", [(-1.6, -25), (6.4, -25), (8.0, -24.6), (6.0, -23.6), (-1.6, -23.0)], -2.3, 2.3, 0.3)
    prism(q, "Primary", [(-1.4, -23.6), (7.0, -24.2), (3.0, -20.6), (-1.0, -19.6)], -1.7, 1.7, 0.35)
    for s in (-1, 1):
        prism(q, "Secondary", [(0.2, -21.6), (2.6, -21.2), (7.6, -24.0), (6.6, -24.5), (0.2, -23.4)], s * 1.55, s * 2.6, 0.25)
        boltx(q, s * 2.6, [(1.2, -22.4), (3.0, -22.6), (5.0, -23.4)], 0.34)
    strip(q, "Secondary", [(0.6, -19.9), (3.2, -21.0), (6.6, -23.2)], [1.2, 1.0, 0.6], 0, 0.5)
    stripe(q, (0, 4.7, -21.77), (-1, 0, 0), (0, -0.84, 0.543), 1.5, 1.0, 2)
    hinges(q, (0, -0.2, -19.5), 2.4, 0.45)
    # side outriggers that make the stance broad
    for s in (-1, 1):
        cyl(q, "Hardware", (s * 1.8, 0.0, -23.0), (s * 4.6, 0.6, -23.6), 0.65, 8)
        cyl(q, "Accent", (s * 2.8, 0.22, -23.21), (s * 3.6, 0.39, -23.38), 0.95, 8)
        prism(q, "Hardware", [(-2.2, -25), (3.4, -25), (3.8, -24.2), (-2.6, -24.2)], s * 3.6, s * 5.8, 0.2)
        prism(q, "Primary", [(-2.0, -24.3), (3.4, -24.3), (2.2, -22.8), (-0.8, -22.6)], s * 3.9, s * 5.5, 0.25)
        prism(q, "Secondary", [(-1.0, -23.0), (1.6, -23.1), (2.2, -23.9), (-1.4, -23.9)], s * 5.4, s * 5.9, 0.12)
        boltx(q, s * 5.9, [(-0.4, -23.5), (1.2, -23.5)], 0.34)
        ram(q, (s * 1.3, 1.8, -22.4), (s * 1.3, -1.6, -19.4), 0.38)
    # the thin high heel
    beam(q, "Hardware", (0, -2.6, -20.0), (0, -5.6, -22.0), 1.1, 0.9)
    prism(q, "Hardware", [(-6.4, -21.6), (-5.0, -22.0), (-6.0, -25), (-7.2, -25)], -1.0, 1.0, 0.25)
    strip(q, "Secondary", [(-3.6, -19.6), (-5.9, -20.8), (-7.3, -23.6)], [1.3, 1.6, 0.8], 0, 0.7)
    stripe(q, (0, -6.72, -22.2), (1, 0, 0), (0, 0.447, 0.894), 1.7, 0.8, 2)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 0.8, -5.6, -22.6), (s * 1.6, -5.6, -22.6), 0.6, 8)


def build():
    b = Remake("RiotLeg2", (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + name, soft=0))
    return b
