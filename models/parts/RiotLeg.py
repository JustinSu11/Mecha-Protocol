"""Stomper: a riot vehicle's leg, hinged white shield plates on a black frame, mesh guards, tube ram bars and two rams.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {
    f"{c}.{p}": [(p.lower(), (c,)), ("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH
}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.6))
I4 = Matrix.Identity(4)


def V(x, y, z):
    return Vector((x, y, z))


def side(q, ch, pts, x0, x1, c=0.18):
    """A plate seen from the side: a (y, z) outline, from x0 to x1, chamfered on the x1 face."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    d = 1 if x1 > x0 else -1
    rings = [[(x0, p.x, p.y) for p in e], [(x1 - d * c, p.x, p.y) for p in e], [(x1, p.x, p.y) for p in t]]
    q.loft(ch, I4, rings)


def armor(q, ch, line, widths, t=0.9, out=1, keel=0.0, c=0.35, lift=0.0):
    """A thick bent plate along a side profile. line = (y, z) of its outer face, widths = half widths, out = which way it faces."""
    P = [V(0, y, z) for y, z in line]
    rings = []
    for i, (p, w) in enumerate(zip(P, widths)):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = V(0, -d.z, d.y)
        if n.y * out < 0:
            n = -n
        cc = min(c, w * 0.6)
        sec = [(-w, -t), (-w, -cc), (-w + cc, 0), (0, keel), (w - cc, 0), (w, -cc), (w, -t)]
        rings.append([p + V(x, 0, 0) + n * (h + lift) for x, h in sec])
    q.loft(ch, I4, rings)


def cyl(q, ch, a, b, r, sides=10, ends=0.12):
    spun(q, ch, a, b, [(0, r * 0.78), (ends, r), (1 - ends, r), (1, r * 0.78)], sides)


def hexb(q, at, n, r=0.36, ch="Detail"):
    """A hex bolt head standing out along n."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.1, at + n * r * 0.95, [(0, r), (1, r * 0.82)], 6)


def boltx(q, x, pts, r=0.36, ch="Detail"):
    for y, z in pts:
        hexb(q, (x, y, z), (1 if x > 0 else -1, 0, 0), r, ch)


def boltf(q, pts, r=0.36, ch="Detail", n=(0, 1, 0)):
    for p in pts:
        hexb(q, p, n, r, ch)


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = X_.cross(u).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.25
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + V(x, 0, 0) + f * y for x, y in o])
    q.loft(ch, I4, rings)


X_ = V(1, 0, 0)


def ram(q, a, b, r, band="Accent"):
    """A hydraulic ram: eyes on both ends, a dark cylinder with a gland, a bright rod."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * 0.6
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.07, r * 1.15), (0.88, r * 1.15), (1, r)], 12)
    cyl(q, band, m - u * 0.45, m + u * 0.35, r * 1.38, 14)
    spun(q, "Detail", m, b, [(0, r * 0.68), (1, r * 0.68)], 10)
    for e in (a, b):
        cyl(q, "Detail", e - X_ * r * 1.35, e + X_ * r * 1.35, r * 0.95, 8)


def clamp(k, q, a, b, t, r):
    """A split clamp round a ram, with a bolt on its back and on each side."""
    a, b = Vector(a), Vector(b)
    u, p = (b - a).normalized(), a.lerp(b, t)
    cyl(k, "Detail", p - u * 0.38, p + u * 0.38, r, 8)
    back = X_.cross(u).normalized()
    if back.y > 0:
        back = -back
    for n in (back, X_ if a.x > 0 else -X_):
        hexb(q, p + n * r * 0.92, n, 0.3, "Hardware")


def sleeve(k, a, b, t, r, half):
    """A white guard sleeve on a ram with a yellow ring at each end."""
    a, b = Vector(a), Vector(b)
    u, p = (b - a).normalized(), a.lerp(b, t)
    cyl(k, "Secondary", p - u * half, p + u * half, r, 10)
    for e in (-1, 1):
        cyl(k, "Accent", p + u * e * (half - 0.22), p + u * e * (half + 0.12), r * 1.1, 8)


def hose(q, pts, r=0.34, smooth=3):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 8, smooth)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * r * 2.4, r * 1.55, 8)


def stripe(k, at, right, up, w, h, n):
    """Black and yellow warning edge, built cheap and kept whole at a distance."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def quad(ch, pts, lo, hi):
        k.loft(ch, I4, [[at + r * x + u * y + out * z for x, y in pts] for z in (lo, hi)])

    quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.05, 0.14)
    s = w / n
    for i in range(n):
        x = -w / 2 + s * i + s * 0.05
        quad("Primary", [(x, -h / 2 + 0.02), (x + s * 0.45, -h / 2 + 0.02), (x + s * 0.9, h / 2 - 0.02), (x + s * 0.45, h / 2 - 0.02)], 0.1, 0.21)


def mesh(q, at, right, up, w, h, lift=0.55, nx=4, ny=4):
    """A steel mesh guard on a tube frame and four legs."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()

    def T(x, y, z=lift):
        return at + r * x + u * y + out * z

    a, b = w / 2, h / 2
    pipe(q, "Hardware", [T(x, y) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))], 0.3, 6, 1)
    for i in range(1, nx):
        x = -a + i * w / nx
        pipe(q, "Detail", [T(x, -b), T(x, b)], 0.14, 4, 1)
    for i in range(1, ny):
        y = -b + i * h / ny
        pipe(q, "Detail", [T(-a, y, lift + 0.08), T(a, y, lift + 0.08)], 0.14, 4, 1)
    for x in (-a, a):
        for y in (-b, b):
            cyl(q, "Detail", T(x, y, -0.15), T(x, y, lift + 0.38), 0.42, 6)


def hinges(q, at, w=1.8, r=0.45):
    """Three knuckles on a pin across the leg."""
    at = Vector(at)
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = -w / 2 + w / 3 * i
        cyl(q, ch, at + X_ * (a + 0.04), at + X_ * (a + w / 3 - 0.04), r if i != 1 else r * 1.12, 10)


def drum(q, at, half, r, n=6):
    """A joint: a ribbed black drum, a white collar and a yellow cap with a ring of bolts on each end."""
    at = Vector(at)
    spun(q, "Hardware", at - X_ * half, at + X_ * half, [(0, r * 0.82), (0.05, r), (0.3, r), (0.33, r * 0.82), (0.67, r * 0.82), (0.7, r), (0.95, r), (1, r * 0.82)], 16)
    for s in (-1, 1):
        cyl(q, "Secondary", at + X_ * s * (half - 0.15), at + X_ * s * (half + 0.32), r * 0.8, 16)
        cyl(q, "Accent", at + X_ * s * (half + 0.2), at + X_ * s * (half + 0.62), r * 0.45, 14)
        hexb(q, at + X_ * s * (half + 0.6), (s, 0, 0), r * 0.24)
        for i in range(n):
            t = TAU * i / n + 0.3
            hexb(q, at + V(s * (half + 0.3), math.cos(t) * r * 0.62, math.sin(t) * r * 0.62), (s, 0, 0), 0.35)


def thigh(q, k):
    # mount: a turntable and a warning collar
    spun(q, "Hardware", (0, -0.3, 25), (0, -0.3, 23.4), [(0, 4.3), (0.15, 4.7), (0.8, 4.7), (1, 4.2)], 18)
    spun(q, "Primary", (0, -0.3, 23.5), (0, -0.3, 22.3), [(0, 4.0), (0.3, 4.3), (1, 3.6)], 14)
    for i in range(8):
        t = TAU * i / 8 + 0.39
        d = V(math.cos(t), math.sin(t), 0)
        hexb(q, V(0, -0.3, 24.1) + d * 4.6, d, 0.38)
    stripe(k, (0, 4.15, 22.9), (-1, 0, 0), (0, 0, 1), 4.2, 0.9, 4)
    # hip drum in yoke cheeks
    drum(q, HIP, 4.7, 2.6)
    for s in (-1, 1):
        side(q, "Secondary", [(-3.9, 22.7), (0.9, 22.7), (0.3, 20.6), (-0.8, 19.6), (-2.6, 21.0)], s * 4.0, s * 5.0)
        boltx(q, s * 5.0, [(-2.6, 22.1), (-0.4, 22.1)])
    # core of the thigh
    beam(q, "Hardware", (0, -0.9, 19.5), (0, 0.8, 12), 2.6, 2.0)
    beam(q, "Hardware", (0, 0.8, 12), (0, 2.6, 2.6), 2.4, 1.9, 2.0, 1.4)
    for y, z in ((-0.4, 16.4), (0.4, 13.2), (1.2, 9.6), (2.0, 6.0)):
        beam(q, "Detail", (0, y, z - 0.4), (0, y, z + 0.4), 3.1, 2.1)
    # front: two hinged shields with a gap that shows the machinery
    armor(q, "Primary", [(2.7, 21.8), (4.6, 17.2), (5.1, 14), (4.9, 11.8)], [4.0, 5.2, 5.2, 4.8], 0.8)
    armor(q, "Secondary", [(3.3, 21.2), (5.2, 16.8), (5.7, 14), (5.5, 12.5)], [3.5, 4.7, 4.7, 4.4], 0.9)
    armor(q, "Primary", [(5.0, 10.6), (4.4, 9), (3.0, 5.8), (2.2, 4.2)], [4.6, 4.6, 3.8, 3.0], 0.8)
    armor(q, "Secondary", [(5.55, 10.2), (4.95, 8.8), (3.6, 6.0), (3.0, 5.2)], [4.2, 4.2, 3.4, 2.9], 0.9)
    for s in (-1, 1):
        # hinge posts and latch blocks over the gap
        cyl(q, "Detail", (s * 2.6, 4.5, 12.7), (s * 2.6, 4.5, 10.0), 0.55, 8)
        cyl(q, "Accent", (s * 2.6, 4.5, 11.9), (s * 2.6, 4.5, 10.8), 0.85, 10)
        boltf(q, [(s * 3.6, 4.0, 20.0), (s * 4.1, 5.2, 16.6), (s * 3.9, 5.65, 13.2), (s * 3.5, 5.55, 9.6)], 0.4)
    for s in (-1, 1):
        armor_at = [(4.0, 20.3), (5.55, 16.9), (6.0, 14.0), (5.85, 12.8)]
        for a, c in zip(armor_at, armor_at[1:]):
            beam(q, "Hardware", (s * 3.45, a[0] - 0.05, a[1]), (s * 3.45, c[0] - 0.05, c[1]), 0.35, 0.28)
        boltf(q, [(s * 3.45, 5.0, 19.2 - 1.0), (s * 3.45, 6.05, 14.9)], 0.38)
    hinges(q, (0, 4.0, 21.6), 3.2, 0.55)
    # an inspection hatch on the big upper shield: dark seam, white lid, a slotted view port, hinge and latch
    lid = [(3.82, 20.0), (4.94, 17.4)]
    armor(k, "Primary", lid, [2.55, 2.75], 0.4, c=0.3, lift=0.14)
    armor(k, "Secondary", [(3.96, 19.68), (4.83, 17.66)], [2.2, 2.35], 0.4, c=0.3, lift=0.34)
    face = V(0, 0.92, 0.395)
    armor(k, "Primary", [(4.22, 19.08), (4.6, 18.2)], [1.45, 1.5], 0.3, c=0.15, lift=0.46)
    for y, z in ((4.30, 18.9), (4.50, 18.43)):
        beam(k, "Detail", V(0, y, z - 0.09) + face * 0.5, V(0, y, z + 0.09) + face * 0.5, 1.25, 0.13)
    for x in (-1.4, 0.0, 1.4):
        cyl(k, "Detail", V(x - 0.55, 3.82, 20.05) + face * 0.45, V(x + 0.55, 3.82, 20.05) + face * 0.45, 0.34, 6)
    for x in (-1.85, 1.85):
        for y, z in ((4.14, 19.25), (4.64, 18.1)):
            hexb(q, V(x, y, z) + face * 0.45, face, 0.34)
    beam(k, "Accent", V(0, 4.76, 17.62) + face * 0.45, V(0, 4.93, 17.22) + face * 0.45, 0.55, 0.18)
    hinges(q, (0, 5.0, 11.3), 2.4, 0.55)
    # upper shield: a raised vision plate with a slot, lower one: a mesh guard
    armor(q, "Primary", [(5.62, 17.4), (6.05, 15.8), (6.1, 14.6)], [2.4, 2.9, 2.9], 0.6, c=0.25)
    for z in (16.5, 15.4):
        beam(q, "Detail", (0, 6.0, z - 0.2), (0, 6.0, z + 0.2), 2.0, 0.22)
    mesh(q, (0, 4.35, 8.1), (-1, 0, 0), (0, 0.45, 1), 5.0, 3.6, 0.75, 5, 3)
    stripe(k, (0, 5.85, 13.0), (-1, 0, 0), (0, 0.1, 1), 8.2, 1.0, 6)
    stripe(k, (0, 3.15, 4.9), (-1, 0, 0), (0, 0.65, 1), 5.4, 0.9, 4)
    # flanks: a slanted shield with inlay, a cooler behind it, a brace
    for s in (-1, 1):
        side(q, "Primary", [(-0.2, 19.0), (3.3, 19.4), (4.7, 14.0), (4.0, 8.6), (0.9, 8.0), (-0.6, 13)], s * 3.3, s * 4.9)
        side(q, "Secondary", [(0.2, 18.4), (2.9, 18.8), (4.1, 14.0), (3.5, 9.4), (1.3, 9.0), (0.0, 13)], s * 4.8, s * 5.55)
        side(q, "Primary", [(0.7, 16.8), (2.5, 17.1), (3.1, 14.6), (1.0, 14.2)], s * 5.5, s * 5.8, 0.1)
        for i in range(3):
            z = 12.9 - i * 0.95
            side(q, "Hardware", [(0.7, z - 0.25), (3.0, z + 0.05), (3.0, z + 0.5), (0.7, z + 0.2)], s * 5.5, s * 5.8, 0.08)
        boltx(q, s * 5.55, [(0.6, 17.9), (2.7, 18.2), (3.7, 14.4), (3.1, 10.1), (1.4, 9.8), (0.5, 13.4)], 0.38)
        stripe(k, (s * 5.62, 2.3, 8.95), (0, s, 0), (0, 0, 1), 2.6, 0.8, 3)
        # lower flank brace and clamp
        cyl(q, "Detail", (s * 2.9, 1.6, 8.6), (s * 2.9, 2.7, 3.4), 0.55, 8)
        cyl(q, "Accent", (s * 2.9, 1.9, 7.0), (s * 2.9, 2.15, 5.8), 0.9, 10)
        side(q, "Primary", [(0.3, 5.0), (3.4, 5.4), (3.5, 3.4), (1.6, 3.0)], s * 2.2, s * 3.2)
        boltx(q, s * 3.2, [(1.6, 4.2), (2.8, 4.4)])
    # behind: two rams on a crossbar, hoses, a guard
    beam(q, "Hardware", (0, -5.0, 16.5), (0, -1.0, 17.0), 0.9, 0.7)
    cyl(q, "Primary", (-3.1, -4.9, 16.3), (3.1, -4.9, 16.3), 0.95, 10)
    for x in (-1.0, 0.0, 1.0):
        cyl(q, "Detail", (x - 0.3, -4.9, 16.3), (x + 0.3, -4.9, 16.3), 1.14, 10)
    armor(q, "Secondary", [(-3.4, 21.4), (-4.45, 20.0), (-4.3, 18.0)], [1.6, 2.2, 1.7], 0.6, -1)
    for x in (-1.3, 1.3):
        boltf(q, [(x, -4.45, 20.2), (x, -4.4, 18.7)], 0.38, n=(0, -1, 0))
    stripe(k, (0, -4.55, 19.4), (1, 0, 0), (0, 0, 1), 3.4, 0.8, 3)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.7, -4.9, 16.3), (s * 3.2, -4.9, 16.3), 1.15, 10)
        cyl(k, "Secondary", (s * 3.15, -4.9, 16.3), (s * 3.55, -4.9, 16.3), 1.02, 12)
        cyl(k, "Accent", (s * 3.5, -4.9, 16.3), (s * 3.78, -4.9, 16.3), 0.55, 8)
        hexb(q, (s * 3.76, -4.9, 16.3), (s, 0, 0), 0.34)
        for i in range(5):
            t = TAU * i / 5 + 0.3
            hexb(q, (s * 3.52, -4.9 + math.cos(t) * 0.78, 16.3 + math.sin(t) * 0.78), (s, 0, 0), 0.2)
        ram(q, (s * 1.7, -4.7, 16.0), (s * 1.7, -0.9, 4.0), 0.8)
        hose(q, [(s * 2.9, -1.6, 18.0), (s * 3.3, -3.6, 13.0), (s * 3.1, -2.2, 8.0), (s * 2.6, 0.0, 4.6)])
        cyl(q, "Detail", (s * 3.2, -3.4, 12.3), (s * 3.2, -3.2, 11.0), 0.65, 8)
        a, b = (s * 1.7, -4.7, 16.0), (s * 1.7, -0.9, 4.0)
        clamp(k, q, a, b, 0.2, 1.22)
        sleeve(k, a, b, 0.41, 1.12, 0.85)
        clamp(k, q, a, b, 0.81, 0.82)
        # the hose port on the sleeve, and a second clamp on the hose
        cyl(q, "Detail", (s * 2.5, -3.14, 11.1), (s * 3.3, -3.14, 11.1), 0.45, 8)
        cyl(q, "Accent", (s * 3.1, -2.45, 8.7), (s * 3.1, -2.05, 7.6), 0.62, 8)
    side(q, "Primary", [(-2.6, 15.0), (-1.2, 15.2), (0.2, 6.0), (-1.0, 5.6)], -0.5, 0.5)
    cyl(q, "Hardware", (-2.4, -1.2, 4.0), (2.4, -1.2, 4.0), 0.75, 10)
    for i in range(3):
        beam(q, "Detail", (0, -2.6 + i * 0.45, 14.6 - i * 1.0), (0, -2.55 + i * 0.45, 15.1 - i * 1.0), 2.5, 0.5)


def shin(q, k):
    drum(q, KNEE, 3.1, 2.3)
    # the knee guard: the tall pointed shield that stands in front of the thigh, on two brackets
    armor(q, "Primary", [(4.7, -2.8), (6.5, 0.6), (7.2, 4.4), (7.6, 9.4)], [2.5, 3.5, 2.2, 0.25], 0.9)
    armor(q, "Secondary", [(5.25, -2.2), (7.05, 0.7), (7.7, 4.3), (7.9, 8.2)], [2.0, 2.9, 1.7, 0.2], 0.8, keel=0.25)
    for s in (-1, 1):
        side(q, "Hardware", [(2.6, 2.0), (6.4, 2.6), (6.0, 0.2), (3.0, -0.2)], s * 1.4, s * 2.2)
        boltf(q, [(s * 1.9, 7.5, 1.0), (s * 1.1, 7.95, 4.0)], 0.4)
    side(q, "Primary", [(3.6, 0.0), (6.0, 0.4), (6.9, 4.6), (7.5, 9.3), (5.4, 4.4)], -0.9, 0.9, 0.25)
    hinges(q, (0, 5.7, -2.5), 3.0, 0.5)
    # a second plate on the lower kneecap: dark seam, raised white plate, a panel line and bolts
    armor(k, "Primary", [(5.75, -1.5), (7.06, 0.72), (7.25, 1.8)], [1.95, 2.45, 2.2], 0.45, keel=0.25, lift=0.2)
    armor(k, "Secondary", [(5.92, -1.22), (7.06, 0.72), (7.21, 1.56)], [1.6, 2.05, 1.85], 0.4, keel=0.25, lift=0.45)
    beam(k, "Primary", (0, 7.36, -0.02), (0, 7.49, 0.2), 1.9, 0.3)
    for y, z in ((6.3, -0.75), (7.14, 1.05)):
        for x in (-1.25, 1.25):
            hexb(q, (x, y + 0.5, z - 0.22), (0, 0.86, -0.51), 0.34)
    stripe(k, (0, 7.85, 2.5), (-1, 0, 0), (0, 0.14, 1), 3.6, 0.9, 4)
    # bones
    for s in (-1, 1):
        beam(q, "Hardware", (s * 1.8, 2.6, 0.0), (s * 1.6, -2.4, -17.6), 0.7, 1.0, 0.6, 0.8)
    beam(q, "Hardware", (0, 3.6, -3.0), (0, -0.6, -16.0), 1.0, 1.2)
    for y, z in ((2.0, -3.4), (0.7, -8.0), (-0.5, -12.4), (-1.6, -15.8)):
        cyl(q, "Detail", (-3.0, y, z), (3.0, y, z), 0.6, 8)
        cyl(q, "Accent", (-0.7, y, z), (0.7, y, z), 1.0, 10)
    # the works between the bones and the calf: a gearbox and a stack of cooler fins
    side(q, "Hardware", [(2.2, -2.6), (-2.9, -2.8), (-3.4, -10.0), (-1.0, -12.6), (0.6, -11.0)], -2.3, 2.3, 0.4)
    for s in (-1, 1):
        for i in range(4):
            z = -4.0 - i * 1.25
            side(q, "Detail", [(-2.6, z), (0.2, z + 0.4), (0.2, z + 0.95), (-2.6, z + 0.55)], s * 2.2, s * 2.75, 0.1)
    for y, z in ((3.6, -10.4), (1.6, -13.8)):
        side(q, "Primary", [(y - 3.6, z - 0.7), (y + 0.6, z - 0.2), (y + 0.3, z + 1.1), (y - 3.6, z + 0.6)], -1.3, 1.3, 0.3)
    # front keel: two shields that meet in a ridge
    armor(q, "Primary", [(4.2, -2.4), (5.9, -6.2), (5.6, -8.8)], [3.9, 4.6, 4.3], 0.8, keel=0.3)
    armor(q, "Secondary", [(4.9, -3.0), (6.45, -6.2), (6.25, -8.3)], [3.4, 4.1, 3.9], 0.9, keel=0.35)
    armor(q, "Primary", [(5.0, -9.7), (3.4, -12.8), (1.6, -16.4), (1.0, -17.2)], [4.1, 3.6, 3.0, 2.7], 0.8, keel=0.3)
    armor(q, "Secondary", [(5.55, -10.0), (4.0, -12.8), (2.3, -16.0), (1.8, -16.7)], [3.6, 3.1, 2.55, 2.3], 0.9, keel=0.35)
    mesh(q, (0, 6.55, -5.2), (-1, 0, 0), (0, -0.4, 1), 4.2, 2.6, 0.55, 4, 2)
    hinges(q, (0, 5.0, -2.6), 2.2, 0.5)
    hinges(q, (0, 5.7, -9.2), 2.6, 0.55)
    for s in (-1, 1):
        boltf(q, [(s * 2.8, 5.75, -4.6), (s * 3.3, 6.45, -6.8), (s * 2.9, 5.35, -10.6), (s * 2.4, 4.0, -13.2), (s * 1.9, 2.8, -15.4)], 0.4)
        # tube ram bar over the lower shield
        P = [V(s * 1.5, 5.4, -9.8), V(s * 1.7, 6.5, -10.6), V(s * 1.5, 3.3, -16.0), V(s * 1.3, 2.0, -16.4)]
        pipe(q, "Hardware", P, 0.42, 8, 1)
        for p in P[1:3]:
            cyl(q, "Detail", p - V(0, 0, 0.45), p + V(0, 0, 0.45), 0.62, 8)
        a, b = P[1], P[2]
        for i, t in enumerate((0.25, 0.4, 0.55)):
            cyl(q, "Accent" if i != 1 else "Primary", a.lerp(b, t), a.lerp(b, t + 0.15), 0.6, 10)
    stripe(k, (0, 6.75, -7.6), (-1, 0, 0), (0, 0, 1), 7.0, 1.0, 5)
    stripe(k, (0, 2.45, -16.2), (-1, 0, 0), (0, 0.55, 1), 4.6, 0.8, 4)
    # flanks: a narrow shield on each side, with mesh over the pipes below it
    for s in (-1, 1):
        side(q, "Primary", [(-0.6, -2.8), (3.6, -3.0), (4.8, -7.0), (2.4, -10.8), (-0.8, -9.4)], s * 2.9, s * 4.1)
        side(q, "Secondary", [(-0.2, -3.5), (3.2, -3.7), (4.1, -6.9), (2.2, -10.0), (-0.3, -8.8)], s * 4.0, s * 4.65)
        side(q, "Primary", [(0.4, -5.0), (2.4, -5.1), (2.8, -6.9), (0.5, -7.2)], s * 4.6, s * 4.9, 0.1)
        boltx(q, s * 4.65, [(0.2, -4.3), (2.8, -4.4), (3.4, -6.9), (2.0, -9.1), (0.1, -8.3)], 0.37)
        boltx(q, s * 4.9, [(1.5, -6.1)], 0.45, "Accent")
        mesh(q, (s * 2.55, 0.0, -12.9), (0, s, 0), (0, 0.2, 1), 3.2, 4.4, 0.95 * 1.0, 3, 4)
        hose(q, [(s * 2.4, 1.8, -2.6), (s * 2.7, -0.6, -10.0), (s * 2.6, -0.2, -13.5), (s * 2.0, -2.4, -16.8)], 0.36)
    # calf: a shield at the back, coolers, and two rams down to the ankle
    armor(q, "Primary", [(-2.5, -1.6), (-4.0, -4.6), (-3.9, -7.6), (-3.0, -10.6)], [2.4, 3.6, 3.4, 2.2], 1.0, -1)
    armor(q, "Secondary", [(-3.0, -2.4), (-4.45, -4.8), (-4.35, -7.0)], [1.7, 2.9, 2.8], 0.7, -1, keel=0.2)
    for i in range(3):
        z = -5.0 - i * 0.85
        beam(q, "Primary", (0, -4.62 + i * 0.03, z - 0.2), (0, -4.62 + i * 0.03, z + 0.2), 1.5, 0.22)
    for s in (-1, 1):
        boltf(q, [(s * 2.2, -4.5, -5.0), (s * 2.1, -4.5, -6.6)], 0.38, n=(0, -1, 0))
        ram(q, (s * 1.7, -3.6, -9.4), (s * 1.7, -4.5, -16.8), 0.75)
        cyl(q, "Hardware", (s * 1.7, -0.8, -16.8), (s * 1.7, -4.5, -16.8), 0.55, 8)
        a, b = (s * 1.7, -3.6, -9.4), (s * 1.7, -4.5, -16.8)
        sleeve(k, a, b, 0.36, 1.05, 0.55)
        clamp(k, q, a, b, 0.81, 0.78)
    cyl(q, "Primary", (-2.9, -3.5, -10.2), (2.9, -3.5, -10.2), 0.75, 10)
    for z in (-8.4, -9.3):
        beam(q, "Detail", (0, -3.9, z - 0.25), (0, -3.9, z + 0.25), 2.3, 0.45)
    cyl(q, "Hardware", (-2.6, -1.9, -16.5), (2.6, -1.9, -16.5), 0.8, 10)
    stripe(k, (0, -4.15, -8.0), (1, 0, 0), (0, 0.25, 1), 5.4, 0.9, 4)


def foot(q, k):
    drum(q, ANKLE, 1.9, 1.75, 6)
    # neck and ankle cheeks
    beam(q, "Hardware", (0, -2.5, -19.4), (0, -0.8, -23.0), 1.9, 1.5, 2.6, 1.8)
    for s in (-1, 1):
        side(q, "Primary", [(-4.0, -18.6), (-1.4, -18.8), (1.6, -22.6), (-4.6, -22.8)], s * 1.3, s * 2.3)
        side(q, "Secondary", [(-3.6, -20.4), (-1.6, -20.0), (0.4, -22.2), (-3.9, -22.3)], s * 2.2, s * 2.6, 0.12)
        boltx(q, s * 2.6, [(-2.9, -21.2), (-1.1, -21.4)])
    # the instep: a hinged shield sloping to the toes
    armor(q, "Primary", [(-0.8, -19.2), (2.0, -20.5), (4.6, -22.3)], [2.1, 2.9, 2.5], 1.0)
    armor(q, "Secondary", [(0.0, -19.1), (2.1, -20.0), (4.0, -21.4)], [1.6, 2.3, 2.0], 0.7, keel=0.25)
    hinges(q, (0, -0.4, -19.3), 2.2, 0.45)
    for s in (-1, 1):
        boltf(q, [(s * 1.4, 1.1, -19.6), (s * 1.6, 3.2, -20.9)], 0.38, n=(0, 0.45, 1))
        # two broad toes: black sole, a long sloping shell, a white cap, tube bumper
        side(q, "Hardware", [(-1.0, -25), (5.6, -25), (7.6, -24.5), (5.6, -23.6), (-1.0, -23.0)], s * 0.7, s * 5.2, 0.3)
        side(q, "Primary", [(0.2, -23.6), (7.4, -24.3), (5.4, -22.8), (2.0, -20.8), (-0.2, -20.6)], s * 1.0, s * 5.3, 0.3)
        side(q, "Secondary", [(0.8, -21.6), (2.0, -21.1), (6.2, -23.5), (5.4, -23.9), (0.8, -23.0)], s * 4.9, s * 5.8, 0.2)
        cyl(q, "Detail", (s * 1.6, 0.6, -20.8), (s * 4.8, 0.6, -20.8), 0.5, 8)
        cyl(q, "Accent", (s * 2.5, 0.6, -20.8), (s * 3.9, 0.6, -20.8), 0.75, 10)
        boltx(q, s * 5.8, [(1.8, -22.4), (3.8, -23.1)], 0.36)
        boltx(q, s * 5.2, [(0.4, -24.1), (2.4, -24.2), (4.4, -24.3)], 0.4)
        P = [V(s * 1.2, 6.4, -24.45), V(s * 1.6, 7.45, -24.2), V(s * 4.4, 7.0, -24.2), V(s * 5.4, 5.0, -24.3)]
        pipe(q, "Hardware", P, 0.42, 8, 1)
        for p in P[1:3]:
            cyl(q, "Detail", p - V(0.45, 0, 0), p + V(0.45, 0, 0), 0.6, 8)
        stripe(k, (s * 3.2, 4.3, -22.02), (-1, 0, 0), (0, -0.86, 0.51), 3.4, 1.0, 3)
        ram(q, (s * 1.3, 1.6, -23.0), (s * 1.3, -1.6, -19.6), 0.42)
    # heel spur, hooked down to the ground
    beam(q, "Hardware", (0, -1.4, -22.2), (0, -5.6, -22.8), 1.8, 1.0, 1.4, 0.8)
    side(q, "Hardware", [(-7.0, -25), (-6.0, -25), (-4.6, -23.2), (-5.6, -21.8), (-7.5, -23.0)], -1.9, 1.9, 0.3)
    armor(q, "Primary", [(-2.4, -20.8), (-5.4, -21.4), (-7.3, -23.2)], [2.0, 2.3, 1.3], 0.8, -1)
    armor(q, "Secondary", [(-3.0, -20.65), (-5.4, -21.1), (-6.9, -22.5)], [1.4, 1.7, 0.9], 0.6, -1)
    for s in (-1, 1):
        boltf(q, [(s * 1.1, -4.8, -20.9)], 0.36, n=(0, -0.25, 1))
        cyl(q, "Accent", (s * 1.5, -5.8, -23.0), (s * 2.5, -5.8, -23.0), 0.7, 10)


def build():
    b = Remake("RiotLeg", (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    return b
