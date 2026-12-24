"""Lift Leg: a street-garage leg with three stepped cobalt covers on the thigh, a lifting cylinder between two shin shells and a broad boot.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
PLAIN = 9500
HOLDS = {
    "Primary": ("Primary",),
    "Secondary": ("Secondary", "Ivory"),
    "Accent": ("Accent", "Copper", "Red", "Foam"),
    "Hardware": ("Hardware", "Void"),
    "Detail": ("Detail",),
}
MESHES = {f"{m}.{p}": [("keep" + p.lower(), c)] for p in ("Thigh", "Shin", "Foot") for m, c in HOLDS.items()}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 0.6)), Vector((0, -2.6, -18.9))
I4 = Matrix.Identity(4)
SX = Vector((1, 0, 0))


def V(x, y, z):
    return Vector((x, y, z))


def cyl(q, ch, a, b, r, n=12, e=0.12):
    big = [(0, r * 0.8), (e, r), (1 - e, r), (1, r * 0.8)]
    spun(q, ch, a, b, big if r >= 1.0 else [(0, r), (1, r)], n)


def tubed(q, ch, a, b, r, n=10):
    spun(q, ch, a, b, [(0, r), (1, r)], n)


def bolt(q, at, out, r=0.34, ch="Accent"):
    """A flush bolt: a low six-sided head."""
    at, n = Vector(at), Vector(out).normalized()
    # open at the back, where it sits on a plate
    f = along(at, at + n)
    low, top = [
        [q.mesh[ch].verts.new(f @ V(math.cos(TAU * i / 5) * r * k, math.sin(TAU * i / 5) * r * k, h)) for i in range(5)]
        for k, h in ((1, -0.12), (0.74, r * 0.62))
    ]
    for i in range(5):
        q.mesh[ch].faces.new((low[i], low[(i + 1) % 5], top[(i + 1) % 5], top[i]))
    q.mesh[ch].faces.new(top)


def side(q, ch, pts, x0, x1, c=0.16):
    """A plate seen from the side: a (y, z) outline from x0 to x1, chamfered on the x1 face."""
    e = [Vector(p) for p in pts]
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(e, e[1:] + e[:1]))
    if area < 0:
        e.reverse()
    t = inset([tuple(p) for p in e], c)
    d = 1 if x1 > x0 else -1
    q.loft(ch, I4, [[(x0, p.x, p.y) for p in e], [(x1 - d * c, p.x, p.y) for p in e], [(x1, p.x, p.y) for p in t]])


def normal(line, i, out):
    P = [V(0, y, z) for y, z in line]
    d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
    n = V(0, -d.z, d.y)
    return -n if n.y * out < 0 else n


def plate(q, ch, line, widths, t=0.9, out=1, c=0.35, x=0.0, lift=0.0):
    """A thick bent cover along a side profile. line = (y, z) of its outer face, widths = half widths."""
    rings = []
    for i, ((y, z), w) in enumerate(zip(line, widths)):
        n, cc = normal(line, i, out), min(c, w * 0.4)
        sec = [(-w, -t), (-w, -cc), (-w + cc, 0), (w - cc, 0), (w, -cc), (w, -t)]
        rings.append([V(x + a, y, z) + n * (h + lift) for a, h in sec])
    q.loft(ch, I4, rings)


def strip(q, ch, line, x0, x1, out=1, hi=0.18, lo=-0.1):
    """A raised stripe on a cover."""
    rings = []
    for i, (y, z) in enumerate(line):
        n = normal(line, i, out)
        rings.append([V(a, y, z) + n * h for a, h in ((x0, lo), (x0, hi), (x1, hi), (x1, lo))])
    q.loft(ch, I4, rings)


def twin(q, line, out=1, x=0.0, gap=0.45, w=0.6):
    for s in (-1, 1):
        a, b = x + s * gap / 2, x + s * (gap / 2 + w)
        strip(q, "Secondary", line, min(a, b), max(a, b), out)


def on(line, k, out=1):
    """The point and the way out at the share k of a profile."""
    P = [V(0, y, z) for y, z in line]
    L = [(b - a).length for a, b in zip(P, P[1:])]
    left = sum(L) * k
    for i, l in enumerate(L):
        if left <= l or i == len(L) - 1:
            p = P[i].lerp(P[i + 1], left / l)
            d = (P[i + 1] - P[i]).normalized()
            n = V(0, -d.z, d.y)
            return p, -n if n.y * out < 0 else n
        left -= l


def bolts(q, line, ks, xs, out=1, r=0.32, lift=0.02):
    for k in ks:
        p, n = on(line, k, out)
        for x in xs:
            bolt(q, p + SX * x + n * lift, n, r)


def plane(line, k, out=1, x=0.0, lift=0.0):
    """A frame on a cover: u is across, v is up the cover, and it looks out."""
    p, n = on(line, k, out)
    up = n.cross(SX).normalized()
    if up.z < 0:
        up = -up
    return face(p + SX * x + n * lift, (1, 0, 0), up, n)


def holes(q, f, pts, r=0.42):
    """Drilled holes: a chrome dimple ring with a dark floor."""
    n = (f.to_3x3() @ V(0, 0, 1)).normalized()
    for x, y in pts:
        o = f @ V(x, y, 0)
        spun(q, "Accent", o - n * 0.1, o + n * 0.16, [(0, r * 1.25), (1, r * 1.05)], 7)
        spun(q, "Hardware", o + n * 0.05, o + n * 0.32, [(0, r * 0.74), (1, r * 0.7)], 6)


def louvre(q, f, w, h, n=3, ch="Primary"):
    """A raised vent: a dark bed with tilted slats in the paint of the cover."""
    q.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2), 0.22, 0.05)
    step = h / n
    for i in range(n):
        y = -h / 2 + step * (i + 0.5)
        m = f @ Matrix.Translation((0, y + step * 0.12, 0.2)) @ Matrix.Rotation(math.radians(24), 4, "X")
        q.slab(ch, m, box(-w / 2 + 0.2, -step * 0.26, w / 2 - 0.2, step * 0.22), 0.22, 0.04)


def clamp(q, c, d, r, ch="Accent", w=0.5):
    """A V-band round a tube, with its bolt ears."""
    c, d = Vector(c), Vector(d).normalized()
    spun(q, ch, c - d * w / 2, c + d * w / 2, [(0, r * 1.02), (0.25, r * 1.32), (0.75, r * 1.32), (1, r * 1.02)], 7)


def hose(q, pts, r=0.3):
    """A braided hose with a red fitting on one end and a violet one on the other."""
    P = pipe(q, "Detail", [Vector(p) for p in pts], r, 5, 2)
    for e, nxt, ch in ((P[0], P[1], "Red"), (P[-1], P[-2], "Foam")):
        d = (nxt - e).normalized()
        spun(q, ch, e - d * 0.1, e + d * r * 2.4, [(0, r * 1.7), (1, r * 1.6)], 6)
        spun(q, "Accent", e + d * r * 2.3, e + d * r * 3.6, [(0, r * 1.4), (1, r * 1.3)], 6)
    m = len(P) // 2
    d = (P[m + 1] - P[m - 1]).normalized()
    tubed(q, "Accent", P[m] - d * 0.25, P[m] + d * 0.25, r * 1.55, 8)


def exhaust(q, pts, r=0.7, tip=2.6, ks=(0.5,)):
    """A polished pipe that ends in straw, bronze and violet heat tint and a rolled lip."""
    P = [Vector(p) for p in pts]
    line = pipe(q, "Accent", P, r, 6, 2)
    a = P[-1]
    d = (P[-1] - P[-2]).normalized()
    at = lambda k: a + d * tip * k
    for k0, k1, ch in ((0.0, 0.34, "Copper"), (0.34, 0.56, "Foam"), (0.56, 0.8, "Accent")):
        tubed(q, ch, at(k0), at(k1), r, 6)
    spun(q, "Accent", at(0.78), at(1), [(0, r), (0.3, r * 1.2), (1, r * 1.1)], 6)
    tubed(q, "Hardware", at(0.9), at(1.03), r * 0.74, 6)
    L = [(b - a).length for a, b in zip(line, line[1:])]
    for k in ks:
        left = sum(L) * k
        for i, l in enumerate(L):
            if left <= l:
                clamp(q, line[i].lerp(line[i + 1], left / l), line[i + 1] - line[i], r, "Detail", 0.6)
                break
            left -= l


def endrim(q, line, widths, t, s, ch="Secondary", out=1, x=0.0, d0=0.4, d1=0.95):
    """A raised rim along the end face (side s) of a plate(), between the depths d0 and d1 behind its face."""
    rings = []
    for i, ((y, z), w) in enumerate(zip(line, widths)):
        n = normal(line, i, out)
        rings.append([V(x + s * (w + a), y, z) - n * d for a, d in ((-0.15, d1), (0.2, d1), (0.2, d0), (-0.15, d0))])
    q.loft(ch, I4, rings)


def endbolts(q, line, widths, ks, depth, s, x=0.0, out=1, r=0.34):
    for k in ks:
        p, n = on(line, k, out)
        i = min(int(k * (len(widths) - 1)), len(widths) - 2)
        w = widths[i] + (widths[i + 1] - widths[i]) * (k * (len(widths) - 1) - i)
        bolt(q, p - n * depth + SX * (x + s * w), (s, 0, 0), r)


def coilover(q, a, b, R=0.95):
    """Coil-over damper: dark body, chrome rod, white spring, red adjuster, eyes on both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    L = (b - a).length
    tubed(q, "Hardware", a, a + d * L * 0.56, R * 0.62, 10)
    tubed(q, "Accent", a + d * L * 0.5, b, R * 0.36, 8)
    coil(q, "Ivory", a + d * L * 0.17, b - d * L * 0.15, R, max(4, int(L / (R * 2.1))), R * 0.26, 4, 7)
    for e, ch in ((a + d * L * 0.15, "Red"), (b - d * L * 0.13, "Accent")):
        tubed(q, ch, e - d * 0.26, e + d * 0.26, R * 1.3, 10)
    for e in (a, b):
        tubed(q, "Detail", e - SX * R * 0.9, e + SX * R * 0.9, R * 0.62, 6)


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = SX.cross(u).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.25
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + V(x, 0, 0) + f * y for x, y in o])
    q.loft(ch, I4, rings)


def drum(q, at, half, r, n=4):
    """A joint along x: a ribbed dark drum with clamp bands, and on each end a chrome V-band, a cobalt cover and a bolted hub."""
    at = Vector(at)
    spun(q, "Hardware", at - SX * half, at + SX * half, [(0, r * 0.9), (0.04, r), (0.96, r), (1, r * 0.9)], 12)
    for x in (-half * 0.56, 0.0, half * 0.56):
        spun(q, "Detail", at + SX * (x - 0.34), at + SX * (x + 0.34), [(0, r * 1.09), (1, r * 1.09)], 10)
    for x in (-half * 0.28, half * 0.28):
        side(q, "Primary", [(at.y - r - 0.28, at.z - r * 0.4), (at.y - r * 0.8, at.z - r * 0.4), (at.y - r * 0.8, at.z + r * 0.4), (at.y - r - 0.28, at.z + r * 0.4)], x - 0.55, x + 0.55, 0.1)
    for s in (-1, 1):
        e = at + SX * s * half
        o = SX * s
        spun(q, "Accent", e - o * 0.2, e + o * 0.36, [(0, r * 0.93), (0.6, r * 0.93), (1, r * 0.82)], 12)
        spun(q, "Primary", e + o * 0.3, e + o * 0.7, [(0, r * 0.72), (1, r * 0.66)], 12)
        spun(q, "Accent", e + o * 0.64, e + o * 0.96, [(0, r * 0.3), (1, r * 0.22)], 8)
        for i in range(n):
            t = TAU * i / n + 0.5
            bolt(q, e + o * 0.7 + V(0, math.cos(t), math.sin(t)) * r * 0.5, o, 0.26)


def socket(q, r=4.6):
    """The turntable on top, with its V-band and bolts, and two cheeks down to the hip."""
    spun(q, "Hardware", (0, -0.6, 24.86), (0, -0.6, 23.5), [(0, r * 0.94), (0.15, r), (0.85, r), (1, r * 0.9)], 14)
    spun(q, "Accent", (0, -0.6, 24.6), (0, -0.6, 24.0), [(0, r * 1.07), (1, r * 1.07)], 14)
    spun(q, "Detail", (0, -0.6, 23.6), (0, -0.6, 22.8), [(0, r * 0.82), (1, r * 0.7)], 14)
    spun(q, "Accent", (0, -0.6, 24.8), (0, -0.6, 25.0), [(0, 2.4), (1, 2.1)], 14)
    for i in range(3):
        bolt(q, (math.cos(TAU * i / 3) * 3.3, -0.6 + math.sin(TAU * i / 3) * 3.3, 24.78), (0, 0, 1), 0.34, "Detail")
    for i in range(5):
        t = TAU * i / 5 + 0.39
        o = V(math.cos(t), math.sin(t), 0)
        bolt(q, V(0, -0.6, 23.85) + o * r, o, 0.34)
    for s in (-1, 1):
        side(q, "Hardware", [(-3.6, 23.2), (0.8, 23.2), (0.6, 19.6), (-2.6, 19.6)], s * 2.2, s * 3.4)


def sole(q, outline, half, z0=-25.0, z1=-23.7):
    """A dark tread plate, chamfered, seen from above as (x, y)."""
    q.slab("Hardware", frame((0, 0, z0), X, Y), outline, z1 - z0, 0.25)


def cover_slat(q, line, widths, x=0.0):
    plate(q, "Primary", line, widths, 2.3, x=x)


# The lift leg itself.

SLATS = (
    ([(2.4, 22.6), (4.5, 21.3), (5.3, 18.4), (5.1, 15.9)], [3.3, 4.5, 4.8, 4.5]),
    ([(4.4, 15.3), (5.9, 13.8), (6.1, 11.6), (5.6, 10.1)], [4.3, 4.9, 4.9, 4.5]),
    ([(5.3, 9.5), (6.6, 8.0), (6.7, 5.6), (5.9, 4.0)], [4.4, 4.8, 4.5, 3.6]),
)


def thigh(q):
    socket(q)
    drum(q, HIP, 4.6, 3.0, 3)
    # the bone, with clamp ribs
    beam(q, "Hardware", (0, -1.4, 18.5), (0, 2.4, 2.4), 2.5, 2.0, 2.2, 1.7)
    for z in (15.4, 10.0, 4.8):
        y = -1.4 + (18.5 - z) * 0.236
        beam(q, "Detail", (0, y - 0.1, z + 0.45), (0, y + 0.1, z - 0.45), 2.9, 2.35)
    # three covers in steps, each with the twin stripe
    for i, (line, w) in enumerate(SLATS):
        cover_slat(q, line, w)
        twin(q, line)
        if i != 1:
            bolts(q, line, (0.12, 0.88), (-w[1] + 0.9, w[1] - 0.9))
        # a rolled chrome lip under each step
        y, z = line[-1]
        cyl(q, "Accent", (-w[-1] + 0.3, y - 0.45, z - 0.05), (w[-1] - 0.3, y - 0.45, z - 0.05), 0.34, 8)
        for s in (-1, 1):
            beam(q, "Detail", (s * 2.6, y - 3.0, z + 1.4), (s * 2.6, y - 0.9, z + 1.6), 0.5, 0.55)
            # a white rim and a bolt on the end of each cover
            endrim(q, line, w, 2.3, s, d0=0.75, d1=1.3)
            endbolts(q, line, w, (0.5,), 1.82, s, r=0.3)
    for s in (-1, 1):
        louvre(q, plane(SLATS[0][0], 0.55, x=s * 2.95, lift=0.02), 2.2, 3.4, 4)
        holes(q, plane(SLATS[1][0], 0.5, x=s * 2.9), ((0, 1.3), (0, -0.1), (0, -1.5)), 0.46)
        louvre(q, plane(SLATS[2][0], 0.5, x=s * 2.8, lift=0.02), 2.0, 3.0, 3)
    # flank covers on the bone, with a polished pipe down each side
    for s in (-1, 1):
        side(q, "Primary", [(-0.6, 18.0), (2.2, 17.4), (4.4, 7.2), (2.0, 6.2), (0.4, 8.6)], s * 2.4, s * 3.7)
        side(q, "Secondary", [(0.4, 16.6), (1.1, 16.5), (3.1, 7.6), (2.4, 7.4)], s * 3.6, s * 3.86, 0.08)
        side(q, "Secondary", [(1.5, 16.4), (2.0, 16.3), (3.9, 7.7), (3.4, 7.6)], s * 3.6, s * 3.86, 0.08)
        for y, z in ((-0.1, 17.2), (2.9, 7.2)):
            bolt(q, (s * 3.7, y, z), (s, 0, 0), 0.34)
        exhaust(q, [(s * 2.4, -2.4, 17.6), (s * 3.7, -2.5, 15.4), (s * 3.8, -0.9, 10.0), (s * 3.8, 0.1, 6.8)], 0.66, 2.6, (0.2, 0.5, 0.8))
    # behind: two coil-overs on a crossbar, a hatch and two braided hoses
    cyl(q, "Detail", (-3.3, -4.3, 16.9), (3.3, -4.3, 16.9), 0.7, 10)
    for s in (-1, 1):
        beam(q, "Hardware", (s * 2.4, -4.3, 16.9), (s * 2.4, -1.4, 17.8), 0.6, 0.7)
        cyl(q, "Accent", (s * 3.0, -4.3, 16.9), (s * 3.6, -4.3, 16.9), 0.95, 14)
        coilover(q, (s * 1.7, -4.3, 16.5), (s * 1.7, -1.5, 4.2), 1.1)
        beam(q, "Hardware", (s * 1.7, -1.5, 4.2), (s * 1.7, 1.2, 4.4), 0.55, 0.65)
        hose(q, [(s * 0.45, -2.9, 17.0), (s * 0.55, -4.0, 13.0), (s * 0.55, -2.6, 9.0), (s * 0.5, -0.4, 5.6)])
    plate(q, "Primary", [(-3.0, 14.4), (-2.05, 10.6)], [1.9, 1.9], 0.8, -1)
    bolts(q, [(-3.0, 14.4), (-2.05, 10.6)], (0.14, 0.86), (-1.35, 1.35), -1, 0.28)


def shin(q):
    drum(q, KNEE, 4.25, 3.0, 3)
    # two dark bones and the crossbars
    for s in (-1, 1):
        beam(q, "Hardware", (s * 3.0, 2.4, -0.6), (s * 2.6, -2.2, -17.8), 0.8, 1.2, 0.7, 0.9)
    for y, z, w in ((2.2, -3.0, 4.6), (-1.6, -16.4, 3.8)):
        cyl(q, "Detail", (-w, y, z), (w, y, z), 0.75, 10)
    # two slim shells in front, each in two pieces over a gap, with one stripe each
    upper = [(4.3, -2.6), (5.8, -4.4), (5.7, -8.4), (4.9, -10.4)]
    lower = [(4.7, -11.0), (4.2, -13.0), (2.6, -16.6), (1.5, -17.8)]
    for s in (-1, 1):
        for line, w in ((upper, [1.4, 1.75, 1.75, 1.65]), (lower, [1.65, 1.7, 1.5, 1.1])):
            plate(q, "Primary", line, w, 1.2, x=s * 3.7)
            strip(q, "Secondary", line, s * 3.7 - 0.42, s * 3.7 + 0.42)
        bolts(q, upper, (0.1, 0.9), (s * 4.65,))
        bolts(q, lower, (0.12, 0.8), (s * 4.55,))
        # a dark rib down the back of the lower blade, bolted at both ends
        strip(q, "Hardware", [(y - 1.2, z) for y, z in lower[:-1]], s * 3.7 - 0.55, s * 3.7 + 0.55, hi=0.1, lo=-0.4)
        bolts(q, [(y - 1.2, z) for y, z in lower[:-1]], (0.18, 0.82), (s * 3.7,), -1, 0.34, 0.4)
        side(q, "Hardware", [(2.0, -3.4), (4.2, -3.6), (4.0, -9.6), (0.8, -10.6)], s * 3.2, s * 4.3)
        side(q, "Primary", [(-2.9, -6.0), (3.4, -3.4), (2.3, -12.2), (-0.6, -13.6), (-3.0, -10.4)], s * 3.4, s * 4.5, 0.3)
        louvre(q, face((s * 4.5, 0.4, -7.4), (0, s, 0), (0, 0, 1), (s, 0, 0)), 3.0, 3.4, 3)
        for y, z in ((-2.0, -6.8), (-2.0, -10.0), (0.4, -11.8)):
            bolt(q, (s * 4.5, y, z), (s, 0, 0), 0.34)
    side(q, "Hardware", [(2.6, -4.4), (-0.9, -4.8), (-1.9, -13.6), (0.6, -14.6)], -2.2, 2.2, 0.4)
    for s in (-1, 1):
        for z in (-7.0, -9.0, -11.0):
            side(q, "Detail", [(-0.9, z), (1.2, z + 0.3), (1.2, z + 0.9), (-0.9, z + 0.6)], s * 2.1, s * 2.55, 0.1)
    # the lifting cylinder between the shells
    a, b = V(0, 4.0, -2.4), V(0, -0.2, -16.6)
    d = b - a
    spun(q, "Hardware", a, a + d * 0.55, [(0, 1.0), (0.05, 1.45), (0.95, 1.45), (1, 1.2)], 12)
    for k in (0.08, 0.3, 0.55):
        clamp(q, a + d * k, d, 1.42, "Accent", 0.8)
    tubed(q, "Accent", a + d * 0.55, b, 0.82, 12)
    cyl(q, "Detail", a + d * 0.8, a + d * 0.9, 1.15, 12)
    for e in (a, b):
        cyl(q, "Detail", e - SX * 2.0, e + SX * 2.0, 0.85, 10)
    # calf: two louvred cobalt shells and two polished pipes between them
    calf = [(-1.9, -3.2), (-3.9, -6.2), (-4.2, -9.6), (-3.0, -14.2)]
    for s in (-1, 1):
        plate(q, "Primary", calf, [1.0, 1.5, 1.55, 1.0], 1.1, -1, x=s * 3.0)
        strip(q, "Secondary", calf, s * 3.0 - 0.36, s * 3.0 + 0.36, -1)
        bolts(q, calf, (0.14, 0.86), (s * 2.2, s * 3.8), -1, 0.26)
        beam(q, "Detail", (s * 2.8, -3.2, -6.4), (s * 2.6, 0.0, -6.2), 0.55, 0.6)
        beam(q, "Detail", (s * 2.8, -2.6, -11.8), (s * 2.6, -0.6, -11.6), 0.55, 0.6)
        exhaust(q, [(s * 0.9, -0.6, -4.0), (s * 1.0, -2.9, -6.4), (s * 1.0, -3.3, -10.0), (s * 1.0, -3.6, -12.6)], 0.72, 2.8, (0.2, 0.52, 0.84))
    cyl(q, "Primary", (-1.9, -2.6, -8.2), (1.9, -2.6, -8.2), 0.65, 8)


def foot(q):
    drum(q, ANKLE, 3.0, 1.85, 3)
    sole(q, [(-3.4, -7.8), (3.4, -7.8), (5.3, -5.0), (5.3, 5.2), (3.3, 8.0), (-3.3, 8.0), (-5.3, 5.2), (-5.3, -5.0)], 5.3)
    beam(q, "Hardware", (0, -2.6, -19.6), (0, -1.6, -23.9), 2.3, 2.0, 3.4, 3.0)
    top = [(-0.2, -19.7), (3.0, -20.8), (7.6, -23.0)]
    plate(q, "Primary", top, [2.8, 4.8, 3.8], 1.3)
    twin(q, top, gap=0.6, w=0.75)
    bolts(q, top, (0.45, 0.86), (-3.2, 3.2))
    for s in (-1, 1):
        holes(q, plane(top, 0.64, x=s * 2.55), ((0, 0.6), (0, -0.8)), 0.4)
        side(q, "Primary", [(-4.6, -23.8), (-2.6, -21.2), (2.4, -21.2), (6.0, -23.8)], s * 3.6, s * 4.9)
        side(q, "Secondary", [(-3.0, -23.2), (-2.0, -22.4), (3.4, -22.4), (4.4, -23.2)], s * 4.8, s * 5.15, 0.1)
        for y in (-3.6, 4.8):
            bolt(q, (s * 4.9, y, -23.45), (s, 0, 0), 0.32)
        a, b = V(s * 3.9, -1.2, -19.6), V(s * 3.9, 3.8, -21.9)
        tubed(q, "Hardware", a, a.lerp(b, 0.6), 0.5, 8)
        tubed(q, "Accent", a.lerp(b, 0.55), b, 0.3, 8)
        tubed(q, "Secondary", a.lerp(b, 0.2), a.lerp(b, 0.32), 0.7, 10)
        tubed(q, "Accent", a.lerp(b, 0.42), a.lerp(b, 0.52), 0.65, 10)
        for e in (a, b):
            tubed(q, "Detail", e - SX * 0.55, e + SX * 0.55, 0.45, 6)
    heel = [(-3.6, -20.9), (-5.6, -21.8), (-7.6, -23.4)]
    plate(q, "Primary", heel, [2.4, 3.2, 2.6], 1.1, -1)
    twin(q, heel, -1, gap=0.5, w=0.55)
    bolts(q, heel, (0.3, 0.8), (-2.1, 2.1), -1, 0.28)
    # chrome bumper round the toe
    pipe(q, "Accent", [V(-5.0, 5.6, -23.6), V(-3.2, 7.45, -23.6), V(3.2, 7.45, -23.6), V(5.0, 5.6, -23.6)], 0.4, 8, 1)
    for x in (-2.0, 2.0):
        cyl(q, "Detail", (x - 0.4, 7.45, -23.6), (x + 0.4, 7.45, -23.6), 0.55, 8)


def make(name, parts):
    b = Remake(name, (12, 16, 50), STREET, MESHES)
    look3(b)
    for piece, fn in zip(("thigh", "shin", "foot"), parts):
        fn(b.node("keep" + piece, soft=0))
    return b


def build():
    return make("StreetLeg", (thigh, shin, foot))
