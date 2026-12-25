"""Marching Leg: a soldier's armored leg, faceted olive greave and thigh plates with exact gaps over a dark frame and two rams.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.6))
I4 = Matrix.Identity(4)
XA = Vector((1, 0, 0))


def side(q, ch, pts, x0, x1, c=0.22):
    """A faceted plate seen from the side: a (y, z) outline from x0 to x1, chamfered on the x1 face."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    d = 1 if x1 > x0 else -1
    rings = [[(x0, y, z) for y, z in pts], [(x1 - d * c, y, z) for y, z in pts], [(x1, p.x, p.y) for p in inset(pts, c)]]
    q.loft(ch, I4, rings)


def armor(q, ch, line, widths, t=0.9, out=1, c=0.45, lift=0.0, cx=0.0):
    """A thick bent plate along a side profile: line = (y, z) of its outer face, widths = half widths, out = +1 front, -1 back."""
    P = [V(0, y, z) for y, z in line]
    rings = []
    for i, (p, w) in enumerate(zip(P, widths)):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = V(0, -d.z, d.y)
        if n.y * out < 0:
            n = -n
        cc = min(c, w * 0.5, t * 0.6)
        sec = [(-w, -t), (-w, -cc), (-w + cc, 0), (w - cc, 0), (w, -cc), (w, -t)]
        rings.append([p + V(cx + x, 0, 0) + n * (h + lift) for x, h in sec])
    q.loft(ch, I4, rings)


def at(line, z):
    """y of a side profile at height z, and the way out from the plate there."""
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        if min(z0, z1) - 1e-6 <= z <= max(z0, z1) + 1e-6:
            y = y0 + (y1 - y0) * (z - z0) / (z1 - z0)
            d = V(0, y1 - y0, z1 - z0).normalized()
            return y, V(0, -d.z, d.y)
    end = min((line[0], line[-1]), key=lambda p: abs(p[1] - z))
    return end[0], V(0, 1, 0)


def cut(line, widths, top, low):
    """The piece of a profile between two heights, with its widths."""
    def width(z):
        for (y0, z0), (y1, z1), w0, w1 in zip(line, line[1:], widths, widths[1:]):
            if z1 <= z <= z0:
                return w0 + (w1 - w0) * (z0 - z) / (z0 - z1)
        return widths[0] if z > line[0][1] else widths[-1]

    zs = [top] + [z for y, z in line if low < z < top] + [low]
    return [(at(line, z)[0], z) for z in zs], [width(z) for z in zs]


def bolt(q, p, n, r=0.3, ch="Detail"):
    """A flush bolt, cheap and clean."""
    p, n = Vector(p), Vector(n).normalized()
    spun(q, ch, p - n * 0.08, p + n * 0.2, [(0, r * 1.05), (1, r * 0.8)], 4)


def bolts(q, x, pts, r=0.3):
    for y, z in pts:
        bolt(q, (x, y, z), (1 if x > 0 else -1, 0, 0), r)


def rowz(q, line, x, zs, r=0.3, out=1):
    """A row of flush bolts down a bent plate."""
    for z in zs:
        y, n = at(line, z)
        if n.y * out < 0:
            n = -n
        bolt(q, V(x, y, z), n, r)


def on(line, z, lift=0.0, x=0.0, out=1):
    """A frame on a bent plate at height z: u across, v up, growing out of it."""
    y, n = at(line, z)
    if n.y * out < 0:
        n = -n
    return FR(V(x, y, z) + n * lift, n, (0, 0, 1))


def slabc(q, ch, f, w, h, t, c=None, ch_=0.14, lift=0.0):
    c = min(w, h) * 0.2 if c is None else c
    q.slab(ch, f @ Matrix.Translation((0, 0, lift - 0.05)), box(-w / 2, -h / 2, w / 2, h / 2, c), t + 0.05, ch_)


def cover(q, f, w, h, ch="Secondary", ribs=3, t=0.42, down=True):
    """The ribbed box cover of this grade: a dark gasket, a chamfered lid, raised ribs and a bolt in each corner."""
    slabc(q, "Hardware", f, w + 0.36, h + 0.36, 0.16, 0, 0.05)
    slabc(q, ch, f, w, h, t)
    for i in range(ribs):
        k = (i + 0.5) / ribs - 0.5
        if down:
            g = f @ Matrix.Translation((0, k * (h - 0.9), t - 0.06))
            slabc(q, "Hardware" if ch == "Primary" else "Primary", g, w - 1.3, (h - 0.9) / ribs * 0.52, 0.28, 0, 0.08)
        else:
            g = f @ Matrix.Translation((k * (w - 0.9), 0, t - 0.06))
            slabc(q, "Hardware" if ch == "Primary" else "Primary", g, (w - 0.9) / ribs * 0.52, h - 1.3, 0.28, 0, 0.08)
    R = f.to_3x3()
    for sx in (-1, 1):
        bolt(q, f @ V(sx * (w / 2 - 0.34), sx * (h / 2 - 0.34), t), R @ V(0, 0, 1), 0.24)


def cyl(q, ch, a, b, r, sides=6, e=0.14):
    spun(q, ch, a, b, [(0, r), (1 - 2 * e, r), (1, r * 0.8)], sides)


def bar(q, ch, a, b, w, d, w1=None, d1=None):
    """A chamfered strut."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    ref = XA if abs(u.x) < 0.9 else V(0, 1, 0)
    f = ref.cross(u).normalized()
    s = u.cross(f).normalized()
    if s.dot(ref) < 0:
        s = -s
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.3
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + s * x + f * y for x, y in o])
    q.loft(ch, I4, rings)


def ring_eye(q, p, up=(0, 0, 1), s=1.0, turn=(0, 1, 0)):
    """A lifting eye: collar and forged ring."""
    p, up = Vector(p), Vector(up).normalized()
    u = Vector(turn)
    u = (u - up * u.dot(up)).normalized()
    cyl(q, "Hardware", p - up * 0.15, p + up * 0.35 * s, 0.55 * s)
    c = p + up * 0.85 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 8) * 0.55 * s + up * math.sin(TAU * i / 8) * 0.55 * s for i in range(8)], 0.19 * s, 6)


def clip_(q, p, n, up=(0, 0, 1), s=1.0):
    """A quick latch: base and keeper, a bone lever and two wires over the gap."""
    f = FR(p, n, up)
    for v0 in (-0.8, 0.75):
        slabc(q, "Hardware", f @ Matrix.Translation((0, v0 * s, 0)), 1.0 * s, 0.6 * s, 0.22, 0, 0.05)
    for x in (-0.3, 0.3):
        pipe(q, "Detail", [f @ V(x * s, -0.4 * s, 0.3), f @ V(x * s, 0.85 * s, 0.28)], 0.1 * s, 4, 1)
    q.slab("Accent", f @ Matrix.Translation((0, -0.55 * s, 0.3)) @ Matrix.Rotation(-0.14, 4, "X"), box(-0.3 * s, -0.5 * s, 0.3 * s, 0.6 * s), 0.24, 0.06)


def drum(q, p, half, r, n=4, a0=0.8):
    """A joint: a ribbed black drum, an olive cap, a bone ring and a ring of flush bolts on each end."""
    p = Vector(p)
    spun(q, "Hardware", p - XA * half, p + XA * half, [(0, r * 0.82), (0.08, r), (0.22, r), (0.25, r * 0.82), (0.75, r * 0.82), (0.78, r), (0.92, r), (1, r * 0.82)], 12)
    for s in (-1, 1):
        e = p + XA * s * half
        cyl(q, "Primary", e - XA * s * 0.15, e + XA * s * 0.38, r * 0.86, 12)
        cyl(q, "Accent", e + XA * s * 0.25, e + XA * s * 0.56, r * 0.46, 10)
        cyl(q, "Secondary", e + XA * s * 0.45, e + XA * s * 0.76, r * 0.28, 6)
        for i in range(n):
            t = TAU * i / n + a0
            bolt(q, e + V(s * 0.36, math.cos(t) * r * 0.66, math.sin(t) * r * 0.66), (s, 0, 0), 0.28)


def guard(q, p, r, w, a0=-0.85, a1=0.85, out=-1, ch="Secondary"):
    """A clamp shell round the back (out -1) or front of a joint drum, so that the drum is never bare."""
    p = Vector(p)
    line = [(p.y + out * math.cos(a) * (r + 0.4), p.z + math.sin(a) * (r + 0.4)) for a in (a1, a1 / 3, a0 / 3, a0)]
    armor(q, ch, line, [w * 0.85, w, w, w * 0.85], 0.55, out, c=0.3)
    armor(q, "Accent", line[1:3], [w * 0.32, w * 0.32], 0.3, out, c=0.12, lift=0.18)
    for x in (-w * 0.7, w * 0.7):
        for y, z in line[1:3]:
            bolt(q, (x, y, z), V(0, y - p.y, z - p.z), 0.26)


def ram(q, a, b, r=0.75, collars=(0.14, 0.38, 0.82), ch="Primary"):
    """A ram: eyes on both ends, a dark cylinder with clamps, an olive gland with a bone band, a bright rod."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.6)
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.07, r * 1.1), (0.92, r * 1.1), (1, r)], 8)
    cyl(q, ch, m - u * 0.55, m + u * 0.4, r * 1.45, 8)
    cyl(q, "Accent", m - u * 0.25, m + u * 0.05, r * 1.56, 8)
    spun(q, "Detail", m, b, [(0, r * 0.66), (1, r * 0.66)], 8)
    for t in collars:
        c = a.lerp(b, t)
        cyl(q, "Secondary", c - u * 0.4, c + u * 0.4, r * 1.42, 8)
    for e in (a, b):
        cyl(q, "Detail", e - XA * r * 1.35, e + XA * r * 1.35, r * 0.9, 8)


def hose(q, pts, r=0.34, clamps=()):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 4, 2)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * 0.9, r * 1.6, 6)
    for i in clamps:
        k = int(i * (len(P) - 2))
        d = (P[k + 1] - P[k]).normalized()
        cyl(q, "Accent", P[k], P[k] + d * 0.55, r * 1.5, 6)


def mount(q):
    """The turntable on top: a dark ring with bolts, an olive collar and a bone band."""
    spun(q, "Hardware", (0, -0.3, 24.7), (0, -0.3, 23.5), [(0, 4.2), (0.2, 4.6), (0.8, 4.6), (1, 4.1)], 14)
    cyl(q, "Primary", (0, -0.3, 24.5), (0, -0.3, 25), 2.6, 10)
    for i in range(6):
        t = TAU * i / 6
        bolt(q, (math.cos(t) * 3.5, -0.3 + math.sin(t) * 3.5, 24.72), (0, 0, 1), 0.34)
    spun(q, "Primary", (0, -0.3, 23.6), (0, -0.3, 22.4), [(0, 3.9), (0.35, 4.15), (1, 3.5)], 14)
    cyl(q, "Accent", (0, -0.3, 23.55), (0, -0.3, 23.15), 4.3, 14)
    for i in range(6):
        t = TAU * i / 6 + 0.5
        d = V(math.cos(t), math.sin(t), 0)
        bolt(q, V(0, -0.3, 24.3) + d * 4.55, d, 0.34)


def assemble(name, thigh, shin, foot):
    b = Remake(name, (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + piece, soft=0))
    return b


# The Marching Leg: a flared thigh, a tall greave that starts above the knee, and a closed broad boot.

FACE = [(2.6, 22.4), (4.1, 17.0), (5.8, 10.5), (7.2, 4.6)]
FACEW = [2.8, 3.7, 4.9, 5.6]
GREAVE = [(6.0, 7.8), (7.5, 1.6), (6.2, -6.0), (3.7, -13.0), (2.5, -17.4)]
GREAVEW = [1.9, 3.9, 3.7, 3.2, 3.6]


def thigh(q):
    mount(q)
    drum(q, HIP, 4.9, 2.9)
    bar(q, "Hardware", (0, -1.2, 19.0), (0, 2.2, 3.4), 2.3, 1.9, 2.0, 1.5)
    # dark machinery behind the plates
    side(q, "Hardware", [(0.0, 20.4), (2.3, 20.6), (5.0, 8.0), (5.5, 4.8), (1.0, 4.8), (-0.6, 13)], -2.3, 2.3, 0.3)
    for top, low in ((22.4, 14.4), (13.3, 4.4)):
        line, w = cut(FACE, FACEW, top, low)
        armor(q, "Primary", line, w, 1.0, c=0.55)
        line, w = cut(FACE, FACEW, top - 0.25, low + 0.25)
        armor(q, "Secondary", line, [x - 0.55 for x in w], 0.8, lift=-0.85)
    # the gap: two ribbed hinge barrels and a latch each side
    cyl(q, "Detail", (-4.4, 3.9, 13.85), (4.4, 3.9, 13.85), 0.55, 8)
    for x in (-1.4, 0, 1.4):
        cyl(q, "Hardware", (x - 0.45, 3.9, 13.85), (x + 0.45, 3.9, 13.85), 0.82, 8)
    for s in (-1, 1):
        y, n = at(FACE, 13.85)
        clip_(q, (s * 3.1, y, 13.85), n)
    # upper plate: a ribbed box cover and two bolt rows
    cover(q, on(FACE, 18.1, 0.02), 4.0, 5.0, "Secondary", 3)
    for s in (-1, 1):
        for z, x in ((21.2, 2.35), (18.3, 2.85), (15.4, 3.4)):
            rowz(q, FACE, s * x, (z,), 0.3)
    # lower plate: a stencil on a dark olive field, chevrons, a bone foot band
    slabc(q, "Secondary", on(FACE, 9.6), 5.8, 4.4, 0.3)
    stencil(q, on(FACE, 9.9), "05", 2.4, 0.4)
    chevrons(q, on(FACE, 8.1), 3, 0.7, 0.42)
    slabc(q, "Accent", on(FACE, 5.8), 8.0, 0.75, 0.16, 0.2, 0.06)
    for s in (-1, 1):
        for z, x in ((12.2, 3.85), (9.6, 4.2), (6.9, 4.7)):
            rowz(q, FACE, s * x, (z,), 0.3)
    # flanks
    for s in (-1, 1):
        side(q, "Secondary", [(-2.3, 16.6), (1.2, 17.6), (3.4, 9.6), (4.4, 4.6), (0.6, 4.0), (-1.6, 8.6)], s * 2.8, s * 4.7, 0.35)
        side(q, "Primary", [(-1.4, 15.6), (0.9, 16.3), (2.9, 9.0), (2.9, 6.0), (0.4, 5.4), (-0.9, 9.2)], s * 4.6, s * 5.45, 0.3)
        cover(q, FR((s * 5.45, 0.7, 10.0), (s, 0, 0), (0, -0.24, 1)), 1.9, 3.8, "Secondary", 3, 0.3)
        bolts(q, s * 5.45, [(-0.5, 14.5), (0.6, 14.9), (0.6, 6.5), (2.1, 6.8)])
        bolts(q, s * 4.7, [(-1.6, 16.0), (3.5, 5.2), (-1.1, 8.4)], 0.3)
        ring_eye(q, (s * 4.0, -0.4, 16.9), (0, -0.2, 1), 0.85)
    # behind: a hip back plate, a crossbar, two rams, fins on the bone, hoses
    armor(q, "Primary", [(-3.6, 22.3), (-5.2, 20.6), (-5.2, 18.6), (-4.3, 16.9)], [2.0, 2.7, 2.7, 2.0], 0.8, -1)
    cover(q, FR((0, -5.2, 19.6), (0, -1, 0), (0, 0, 1)), 3.6, 2.2, "Secondary", 2, 0.3)
    cyl(q, "Secondary", (-3.0, -4.5, 16.4), (3.0, -4.5, 16.4), 0.8, 8)
    bar(q, "Hardware", (0, -4.3, 16.4), (0, -1.0, 16.4), 0.9, 0.8)
    for s in (-1, 1):
        cyl(q, "Accent", (s * 2.9, -4.5, 16.4), (s * 3.4, -4.5, 16.4), 0.95, 10)
        ram(q, (s * 1.8, -4.6, 16.0), (s * 1.8, -1.2, 4.6), 0.75)
        hose(q, [(s * 3.0, -2.6, 18.0), (s * 3.3, -3.0, 13.5), (s * 2.7, -1.0, 8.0), (s * 2.4, 0.6, 5.0)], 0.34, (0.25, 0.5, 0.72))
    cyl(q, "Secondary", (-3.15, -1.2, 4.6), (3.15, -1.2, 4.6), 0.5, 8)
    bar(q, "Hardware", (0, -1.2, 4.6), (0, 1.4, 4.6), 1.6, 0.7)
    for z, y in ((14.0, -2.2), (12.6, -1.9), (11.2, -1.6), (9.8, -1.3), (8.4, -1.0)):
        bar(q, "Detail", (-2.6, y - 0.2, z), (2.6, y - 0.2, z), 0.3, 0.55)
    side(q, "Primary", [(-3.0, 14.6), (-1.8, 14.8), (-0.4, 8.0), (-1.6, 7.8)], -0.55, 0.55, 0.15)


def shin(q):
    drum(q, KNEE, 4.2, 2.6)
    guard(q, KNEE, 2.6, 2.6)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.4, -17.2), 1.9, 1.3, 1.6, 1.2)
    side(q, "Hardware", [(2.0, -1.0), (5.4, -1.6), (2.4, -13.6), (0.0, -16.6), (-1.6, -12), (0.2, -4)], -2.0, 2.0, 0.3)
    bar(q, "Hardware", (0, 3.0, 2.0), (0, 6.2, 2.4), 1.8, 1.2)
    # the greave in three pieces
    for top, low in ((7.8, -0.9), (-2.0, -11.4), (-12.5, -17.4)):
        line, w = cut(GREAVE, GREAVEW, top, low)
        armor(q, "Primary", line, w, 1.1, c=0.6)
        line, w = cut(GREAVE, GREAVEW, top - 0.25, low + 0.25)
        armor(q, "Secondary", line, [x - 0.6 for x in w], 0.8, lift=-0.9)
    # knee piece: a raised dark panel, a bone bar, a lifting eye
    line, w = cut(GREAVE, GREAVEW, 5.4, 0.4)
    armor(q, "Secondary", line, [x * 0.55 for x in w], 0.4, lift=0.26, c=0.25)
    slabc(q, "Accent", on(GREAVE, 3.4, 0.26), 2.6, 0.7, 0.2, 0.15, 0.06)
    slabc(q, "Accent", on(GREAVE, 2.2, 0.26), 2.0, 0.45, 0.2, 0.1, 0.05)
    for s in (-1, 1):
        rowz(q, GREAVE, s * 1.3, (5.8,), 0.28)
        rowz(q, GREAVE, s * 2.6, (2.6,), 0.28)
        rowz(q, GREAVE, s * 3.05, (0.4,), 0.28)
    ring_eye(q, (0, 5.3, 7.7), (0, -0.25, 1), 0.85, (1, 0, 0))
    # the gaps: hinge barrels and latches
    for z, wide in ((-1.45, 3.3), (-11.95, 2.7)):
        y = at(GREAVE, z)[0] - 0.8
        cyl(q, "Detail", (-wide, y, z), (wide, y, z), 0.5, 8)
        for x in (-0.9, 0.9):
            cyl(q, "Hardware", (x - 0.4, y, z), (x + 0.4, y, z), 0.76, 8)
    for s in (-1, 1):
        for z in (-1.45, -11.95):
            y, n = at(GREAVE, z)
            clip_(q, (s * 2.3, y, z), n, s=0.95)
    # middle piece: ribbed cover, stencil, bolt rows
    cover(q, on(GREAVE, -5.0), 4.2, 3.8, "Secondary", 3)
    stencil(q, on(GREAVE, -8.9), "51", 1.7, 0.1)
    for s in (-1, 1):
        rowz(q, GREAVE, s * 2.9, (-3.4, -6.8, -10.2), 0.32)
    # ankle piece
    slabc(q, "Accent", on(GREAVE, -14.2), 4.8, 0.65, 0.16, 0.2, 0.05)
    cover(q, on(GREAVE, -16.0), 3.4, 1.7, "Secondary", 2, 0.3, False)
    for s in (-1, 1):
        rowz(q, GREAVE, s * 2.6, (-13.3, -16.4), 0.3)
    # flanks
    for s in (-1, 1):
        side(q, "Secondary", [(-0.8, -2.8), (4.0, -3.4), (3.2, -7.6), (0.8, -14.4), (-2.2, -13.0), (-2.4, -6.0)], s * 2.2, s * 3.9, 0.35)
        side(q, "Primary", [(-0.8, -4.0), (2.8, -4.4), (2.2, -7.4), (1.4, -9.2), (-1.4, -9.0), (-1.6, -5.6)], s * 3.8, s * 4.7, 0.3)
        cover(q, FR((s * 4.7, 0.4, -6.5), (s, 0, 0), (0, 0, 1)), 2.8, 2.6, "Secondary", 2, 0.3)
        bolts(q, s * 3.9, [(-1.6, -12.2), (0.4, -13.2), (2.9, -4.0), (-1.9, -5.4)], 0.3)
        for i in range(3):
            z = -10.2 - i * 0.95
            side(q, "Detail", [(-1.6, z - 0.2), (1.6 - i * 0.4, z + 0.05), (1.6 - i * 0.4, z + 0.5), (-1.6, z + 0.25)], s * 3.8, s * 4.3, 0.12)
        hose(q, [(s * 2.6, 1.0, -1.8), (s * 2.9, -2.8, -6.0), (s * 2.7, -3.2, -10.5), (s * 2.2, -2.6, -14.4)], 0.32, (0.3, 0.62))
    # calf and rams
    calf = [(-2.0, -2.0), (-4.5, -5.0), (-4.8, -8.4), (-3.9, -11.0)]
    armor(q, "Secondary", calf, [2.0, 2.9, 2.9, 2.1], 1.6, -1, c=0.5)
    cover(q, on(calf, -6.6, 0.0, 0.0, -1), 3.8, 3.6, "Primary", 3, 0.4)
    for s in (-1, 1):
        rowz(q, calf, s * 2.2, (-4.0, -9.4), 0.3, -1)
        ram(q, (s * 1.6, -4.1, -10.6), (s * 1.6, -4.3, -16.8), 0.62, (0.2,))
        bar(q, "Hardware", (s * 1.6, -1.2, -17.0), (s * 1.6, -4.3, -16.8), 0.55, 0.55)
    cyl(q, "Primary", (-2.7, -3.8, -10.9), (2.7, -3.8, -10.9), 0.7, 10)
    bar(q, "Hardware", (0, -3.6, -10.9), (0, -0.8, -10.9), 1.2, 0.8)


def foot(q):
    drum(q, ANKLE, 2.9, 1.8, 4, 0.8)
    guard(q, ANKLE, 1.8, 1.5, -0.55, 1.0)
    bar(q, "Hardware", (0, -2.4, -19.2), (0, -0.8, -23.2), 1.9, 1.5, 3.0, 2.2)
    for y in (-5.0, -1.7, 1.7, 5.0):
        side(q, "Secondary", [(y - 0.8, -25), (y + 0.8, -25), (y + 1.0, -24.6), (y - 1.0, -24.6)], -4.3, 4.3, 0.15)
    side(q, "Hardware", [(-6.6, -24.75), (6.6, -24.75), (7.7, -24.2), (6.4, -23.0), (-6.4, -23.0), (-7.6, -24.2)], -4.9, 4.9, 0.4)
    toe = [(0.0, -19.4), (3.4, -20.3), (7.8, -23.2)]
    under = [(0.5, -19.5), (3.4, -20.3), (7.4, -22.9)]
    heel = [(-1.0, -19.6), (-4.6, -20.6), (-7.5, -23.0)]
    for s in (-1, 1):
        armor(q, "Primary", toe, [1.8, 2.35, 2.0], 1.3, c=0.5, cx=s * 2.5)
        armor(q, "Secondary", under, [1.5, 2.0, 1.7], 0.6, lift=-1.0, cx=s * 2.5)
        cover(q, on(toe, -21.4, 0.0, s * 2.5), 2.9, 2.6, "Secondary", 2, 0.3)
        slabc(q, "Accent", on(toe, -22.75, 0.0, s * 2.5), 3.4, 0.6, 0.18, 0.15, 0.05)
        for dx in (-1.6 * s, 1.6 * s)[1:]:
            rowz(q, toe, s * 2.5 + dx, (-20.3, -21.9), 0.28)
        ring_eye(q, (s * 3.9, 1.6, -19.8), (0, 0.25, 1), 0.65)
        side(q, "Secondary", [(-5.6, -23.6), (-4.0, -21.6), (2.0, -21.2), (5.4, -23.2), (5.0, -24.0), (-5.0, -24.2)], s * 4.4, s * 5.7, 0.3)
        bolts(q, s * 5.7, [(-4.2, -23.0), (-1.0, -22.3), (2.2, -22.5), (4.2, -23.4)], 0.3)
        side(q, "Primary", [(-3.8, -19.4), (-1.0, -18.6), (0.8, -21.6), (-4.4, -21.8)], s * 2.0, s * 3.0, 0.25)
        bolts(q, s * 3.0, [(-3.2, -21.0), (-0.6, -21.0)], 0.28)
    armor(q, "Primary", heel, [2.8, 3.4, 2.7], 1.4, -1, c=0.5)
    cover(q, on(heel, -21.6, 0.0, 0.0, -1), 3.8, 2.4, "Secondary", 3, 0.3, False)
    for s in (-1, 1):
        rowz(q, heel, s * 2.5, (-20.5, -22.2), 0.28, -1)
    cyl(q, "Detail", (-1.7, -0.3, -20.0), (1.7, -0.3, -20.0), 0.55, 8)


def build():
    return assemble("MilitaryLeg", thigh, shin, foot)
