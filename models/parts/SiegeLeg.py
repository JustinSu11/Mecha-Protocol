"""Pile Driver: a siege mech's leg with thick stepped slabs on both flanks, a big cylinder in front of the thigh and a huge spring driver behind the shin, on a split hoof.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, PAINT

GRADE = "Siege"
PAINTS = dict(PAINT)
PLAIN = 9500
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.3))
XA = Vector((1, 0, 0))


def V(x, y, z):
    return Vector((x, y, z))


# ---- pieces that the three Siege legs share: clean low shapes, which the game keeps as they are


def cyl(q, ch, a, b, r, sides=8, e=0.14):
    """A short round piece with cut ends."""
    L = (Vector(b) - Vector(a)).length
    e = min(e, r * 0.3, L * 0.3)
    if r < 1.3 or e <= 0.1:  # too small for cut ends to show
        spun(q, ch, a, b, [(0, r), (1, r)], sides)
    else:
        spun(q, ch, a, b, [(0, r - e), (e / L, r), (1 - e / L, r), (1, r - e)], sides)


def rivet(q, p, n, r=0.34, ch="Accent"):
    """The huge domed rivet of the grade."""
    p, n = Vector(p), Vector(n).normalized()
    spun(q, ch, p - n * 0.1, p + n * r * 0.85, [(0, r), (1, r * 0.5)], 5)


def side(q, ch, pts, x0, x1, c=0.25):
    """A thick plate seen from the side: a (y, z) outline from x0 to x1, chamfered on the x1 face."""
    pts = list(pts)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    d = 1 if x1 > x0 else -1
    q.loft(ch, FLAT, [[(x0, y, z) for y, z in pts], [(x1 - d * c, y, z) for y, z in pts], [(x1, p.x, p.y) for p in inset(pts, c)]])


def armor(q, ch, line, widths, t=0.9, out=1, c=0.4, lift=0.0, cx=0.0):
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
    q.loft(ch, FLAT, rings)


def at(line, z, out=1):
    """y of a side profile at height z, and the way out from the plate there."""
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        if min(z0, z1) - 1e-6 <= z <= max(z0, z1) + 1e-6:
            y = y0 + (y1 - y0) * (z - z0) / (z1 - z0)
            d = V(0, y1 - y0, z1 - z0).normalized()
            n = V(0, -d.z, d.y)
            return y, n if n.y * out >= 0 else -n
    end = min((line[0], line[-1]), key=lambda p: abs(p[1] - z))
    return end[0], V(0, out, 0)


def cut(line, widths, top, low):
    """The piece of a profile between two heights, with its widths."""

    def width(z):
        for (y0, z0), (y1, z1), w0, w1 in zip(line, line[1:], widths, widths[1:]):
            if z1 <= z <= z0:
                return w0 + (w1 - w0) * (z0 - z) / (z0 - z1)
        return widths[0] if z > line[0][1] else widths[-1]

    zs = [top] + [z for y, z in line if low < z < top] + [low]
    return [(at(line, z)[0], z) for z in zs], [width(z) for z in zs]


def on(line, z, lift=0.0, x=0.0, out=1):
    """A frame on a bent plate at height z: u across, v up, growing out of it."""
    y, n = at(line, z, out)
    return face(V(x, y, z) + n * lift, (1, 0, 0), (0, 0, 1), n)


def panel(q, f, w, h, ch="Secondary", t=0.5, r=0.34, spots=True):
    """A slab of armor on a dark bed, with cut corners and a huge rivet in each."""
    c = min(w, h) * 0.22
    q.slab("Hardware", f @ Matrix.Translation((0, 0, -0.12)), box(-w / 2 - 0.18, -h / 2 - 0.18, w / 2 + 0.18, h / 2 + 0.18, c), 0.3, 0.02)
    q.slab(ch, f @ Matrix.Translation((0, 0, 0.1)), box(-w / 2, -h / 2, w / 2, h / 2, c), t, 0.18)
    if spots:
        n = f.to_3x3() @ V(0, 0, 1)
        for sx in (-1, 1):
            for sy in (-1, 1):
                rivet(q, f @ V(sx * (w / 2 - r * 1.5), sy * (h / 2 - r * 1.5), t + 0.1), n, r)


def keyblock(q, f, w, h, d=0.45, ch="Primary"):
    """A dovetail block that locks two slabs: it lies across the gap, which runs along u. f grows outwards, v is across the gap."""
    a, b = w / 2, w * 0.2
    out = [(-a, -h / 2), (a, -h / 2), (b, 0), (a, h / 2), (-a, h / 2), (-b, 0)]
    q.slab(ch, f, out, d, 0.1)
    rivet(q, f @ V(0, 0, d), f.to_3x3() @ V(0, 0, 1), min(w * 0.17, 0.36), "Accent")


def scar(q, f, length=1.3, turn=0.6):
    """A bright gouge from a hit, in a dark bed."""
    m = f @ Matrix.Rotation(turn, 4, "Z")
    L = length / 2
    q.slab("Hardware", m, [(-L, 0), (0, -0.2), (L, 0.03), (0, 0.2)], 0.1, 0.01)
    q.slab("Detail", m @ Matrix.Translation((0.06, 0.04, 0)), [(-L * 0.75, 0), (0, -0.09), (L * 0.75, 0.02), (0, 0.11)], 0.2, 0.01)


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
    q.loft(ch, FLAT, rings)


def drum(q, p, half, r, keys=4, a0=0.4, turns=True):
    """A joint: a ribbed black drum, a thick iron cap with an oxblood ring on each end, huge rivets around it."""
    p = Vector(p)
    spun(q, "Hardware", p - XA * half, p + XA * half, [(0, r * 0.84), (0.08, r), (0.34, r), (0.37, r * 0.84), (0.63, r * 0.84), (0.66, r), (0.92, r), (1, r * 0.84)], 14)
    for s in (-1, 1):
        e = p + XA * s * half
        cyl(q, "Secondary", e - XA * s * 0.3, e + XA * s * 0.3, r * 0.92, 14, 0.1)
        cyl(q, "Accent", e + XA * s * 0.2, e + XA * s * 0.45, r * 0.55, 12, 0.08)
        cyl(q, "Primary", e + XA * s * 0.35, e + XA * s * 0.65, r * 0.4, 8, 0.1)
        for i in range(keys):
            t = TAU * i / keys + a0
            rivet(q, e + V(s * 0.28, math.cos(t) * r * 0.72, math.sin(t) * r * 0.72), (s, 0, 0), min(0.34, r * 0.14), "Detail")


def collar(q, x, p, r, w=0.45):
    """The thick ring where a joint drum comes through a slab: a clean step, keyed."""
    s = 1 if x > 0 else -1
    cyl(q, "Primary", (x - s * 0.1, p.y, p.z), (x + s * w, p.y, p.z), r, 14, 0.16)


def guard(q, p, r, w, a0=-0.9, a1=0.9, out=-1, ch="Secondary"):
    """A clamp shell around the back (out -1) of a joint drum, so that the drum is never bare."""
    p = Vector(p)
    line = [(p.y + out * math.cos(a) * (r + 0.45), p.z + math.sin(a) * (r + 0.45)) for a in (a1, a1 / 3, a0 / 3, a0)]
    armor(q, ch, line, [w * 0.82, w, w, w * 0.82], 0.6, out, c=0.3)
    armor(q, "Primary", line[1:3], [w * 0.55, w * 0.55], 0.4, out, c=0.15, lift=0.22)
    for x in (-w * 0.78, w * 0.78):
        for y, z in line[1:3]:
            rivet(q, (x, y, z), V(0, y - p.y, z - p.z), 0.34)


def absorber(q, a, b, r=0.8, turns=4.0, eyes=True, split=0.45):
    """A heavy shock absorber: fat sleeve with bands, bright rod, coil spring and two eyes."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * split
    cyl(q, "Primary", a, m, r, 10)
    cyl(q, "Accent", a + d * split * 0.55, a + d * split * 0.55 + u * 0.3, r * 1.1, 10, 0.06)
    cyl(q, "Secondary", m - u * 0.35, m + u * 0.3, r * 1.3, 10)
    cyl(q, "Detail", m, b, r * 0.55, 8)
    c0, c1 = m + u * 0.3, b - u * 0.55
    coil(q, "Secondary", c0, c1, r * 0.98, turns, r * 0.22, 4, 7)
    cyl(q, "Secondary", b - u * 0.7, b - u * 0.15, r * 1.3, 10)
    if eyes:
        for e in (a, b):
            cyl(q, "Hardware", e - XA * r * 1.45, e + XA * r * 1.45, r * 0.85, 8)


def hose(q, pts, r=0.34, clamps=()):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 4, 2)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * 0.8, r * 1.65, 6)
    for i in clamps:
        k = int(i * (len(P) - 2))
        d = (P[k + 1] - P[k]).normalized()
        cyl(q, "Primary", P[k], P[k] + d * 0.6, r * 1.55, 6)


def mount(q):
    """The turntable on top: two thick iron rings with a ring of rivets."""
    spun(q, "Hardware", (0, -0.3, 24.8), (0, -0.3, 22.6), [(0, 3.9), (0.1, 4.1), (0.9, 3.4), (1, 3.0)], 14)
    spun(q, "Secondary", (0, -0.3, 25), (0, -0.3, 24.1), [(0, 4.3), (0.2, 4.7), (1, 4.7)], 14)
    spun(q, "Primary", (0, -0.3, 23.6), (0, -0.3, 22.7), [(0, 4.3), (0.6, 4.3), (1, 3.8)], 14)
    for i in range(6):
        t = TAU * i / 6 + TAU / 12
        d = V(math.cos(t), math.sin(t), 0)
        rivet(q, V(0, -0.3, 24.55) + d * 4.6, d, 0.36)


def assemble(name, thigh, shin, foot):
    b = Remake(name, (12, 16, 50), PAINTS, MESHES)
    b.main.bevel = 0
    b.shine = LOOK
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + piece, soft=0))
    return b


# ---- the Pile Driver


SLAB = [(-2.6, 23.0), (2.4, 23.0), (4.3, 19.2), (4.9, 13.0), (3.6, 5.0), (-0.8, 5.0), (-2.8, 9.0), (-4.2, 15.5), (-4.1, 20.4)]


def thigh(q):
    mount(q)
    drum(q, HIP, 5.35, 2.5)
    # the dark core between the slabs
    side(q, "Hardware", [(-2.2, 22.8), (2.2, 22.8), (3.2, 9.0), (2.8, 5.2), (-0.4, 5.2), (-2.4, 12)], -2.7, 2.7, 0.3)
    for s in (-1, 1):
        # the flank: a dark under slab, then two stepped outer slabs with a keyed gap
        side(q, "Primary", SLAB, s * 2.7, s * 4.4, 0.4)
        collar(q, s * 4.4, HIP, 3.1, 0.55)
        side(q, "Secondary", [(1.0, 22.0), (2.0, 22.0), (3.7, 18.6), (4.2, 14.4), (-3.4, 14.4), (-3.4, 16.0), (0.4, 16.4), (1.2, 17.4)], s * 4.3, s * 5.25, 0.3)
        side(q, "Secondary", [(-2.8, 12.8), (4.2, 12.8), (3.2, 7.0), (2.6, 5.8), (-0.4, 5.8), (-2.1, 9.0)], s * 4.3, s * 5.25, 0.3)
        for y in (-1.6, 2.0):
            keyblock(q, face((s * 5.0, y, 13.6), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 1.7, 2.9, 0.55)
        for y, z in ((3.3, 17.2), (-2.5, 15.3), (3.25, 11.7), (-1.8, 11.9), (3.2, 9.7), (-1.75, 9.8), (2.0, 6.75), (-0.1, 6.75), (0.8, 12.3)):
            rivet(q, (s * 5.25, y, z), (s, 0, 0), 0.46)
        rivet(q, (s * 5.25, 1.8, 20.9), (s, 0, 0), 0.34)
        # the second step on the lower slab: a thick plate with two buttress ribs
        step_ = [(-1.2, 11.2), (-0.7, 11.8), (2.3, 11.8), (2.8, 11.2), (2.8, 8.2), (2.0, 7.4), (-0.3, 7.4), (-1.2, 8.6)]
        side(q, "Primary", step_, s * 5.15, s * 5.65, 0.22)
        for y in (0.15, 1.45):
            bar(q, "Secondary", (s * 5.6, y, 8.0), (s * 5.6, y, 11.3), 0.32, 0.4)
        for y in (-0.6, 2.2):
            for z in (8.5, 10.9):
                rivet(q, (s * 5.62, y, z), (s, 0, 0), 0.34)
        # edge rivets on the under slab, seen from the front and the back
        for y, z, n in ((4.5, 10.2, (0, 1, -0.2)), (-3.6, 12.4, (0, -1, -0.3))):
            rivet(q, (s * 3.55, y, z), n, 0.36)
    # the thigh bone down into the knee, with a clamp
    bar(q, "Hardware", (0, -0.2, 9.0), (0, 2.6, 1.2), 2.0, 1.6, 1.8, 1.4)
    u = (KNEE - V(0, -0.2, 9.0)).normalized()
    c = V(0, -0.2, 9.0).lerp(KNEE, 0.48)
    bar(q, "Primary", c - u * 0.6, c + u * 0.6, 2.35, 1.95)
    for x in (-1.3, 1.3):
        rivet(q, c + V(x, 0, 0) + XA.cross(u).normalized() * (1.95 if XA.cross(u).y > 0 else -1.95), (0, 1, 0.4), 0.36)
    # the big cylinder in front
    a, b = V(0, 4.0, 22.0), V(0, 5.3, 6.0)
    u = (b - a).normalized()
    m = a.lerp(b, 0.62)
    cyl(q, "Secondary", a, m, 1.95, 14, 0.3)
    cyl(q, "Detail", m, b, 1.25, 10, 0.1)
    for t, r, ch in ((0.04, 2.35, "Primary"), (0.17, 2.2, "Primary"), (0.3, 2.2, "Primary"), (0.57, 2.45, "Primary")):
        c = a.lerp(b, t)
        cyl(q, ch, c - u * 0.45, c + u * 0.45, r, 14, 0.2)
        for ang in (-0.6, 0.6):
            n = V(math.sin(ang), math.cos(ang), 0)
            rivet(q, c + n * (r - 0.05), n, 0.32)
    for t in (0.44,):
        c = a.lerp(b, t)
        cyl(q, "Accent", c - u * 0.15, c + u * 0.15, 2.05, 14, 0.06)
    cyl(q, "Primary", b - u * 3.0, b - u * 2.2, 1.65, 12, 0.1)
    cyl(q, "Secondary", b - u * 0.9, b + u * 0.2, 1.75, 12, 0.1)
    for c, z in ((a, 21.6), (b, 6.4)):
        bar(q, "Hardware", (-3.0, c.y - 0.9, z), (3.0, c.y - 0.9, z), 0.9, 0.9)
        bar(q, "Hardware", (0, c.y - 0.3, z), (0, 1.8, z), 1.5, 0.8)
    # behind: a stepped hip plate, a crossbar, two shock absorbers and ribs on the core
    armor(q, "Primary", [(-3.6, 22.6), (-5.3, 20.8), (-5.3, 18.4), (-4.2, 17.0)], [2.3, 3.1, 3.1, 2.3], 1.2, -1)
    panel(q, face((0, -5.3, 19.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 4.4, 2.2, "Secondary", 0.4, 0.32)
    for s in (-1, 1):
        absorber(q, (s * 1.6, -4.3, 16.6), (s * 1.6, -2.0, 6.0), 0.85, 3.5)
        hose(q, [(s * 2.4, -2.8, 17.6), (s * 3.3, -3.2, 13.4), (s * 3.0, -2.0, 9.0), (s * 2.4, -0.2, 6.2)], 0.36, (0.3, 0.65))
    bar(q, "Primary", (-3.0, -4.2, 16.8), (3.0, -4.2, 16.8), 0.75, 0.75)
    bar(q, "Hardware", (0, -4.0, 16.8), (0, -1.8, 16.8), 1.3, 0.8)
    bar(q, "Primary", (-3.0, -1.9, 5.8), (3.0, -1.9, 5.8), 0.75, 0.75)
    bar(q, "Hardware", (0, -1.8, 5.8), (0, 0.2, 5.8), 1.6, 0.6)
    for z, y in ((14.2, -2.1), (11.6, -1.7), (9.0, -1.1)):
        bar(q, "Detail", (-2.9, y - 0.2, z), (2.9, y - 0.2, z), 0.45, 0.5)


GREAVE = [(3.6, -2.2), (5.2, -4.6), (4.8, -9.0), (3.2, -13.4), (1.4, -16.6)]
GREAVEW = [2.9, 4.0, 4.1, 3.5, 2.8]


def knee_slabs(q):
    """Two thick blocks in front of the knee, keyed together."""
    for z0, z1, y in ((4.8, 1.8, 6.6), (0.9, -1.8, 6.9)):
        line = [(y - 0.7, z0), (y, z0 - 0.8), (y, z1 + 0.8), (y - 0.7, z1)]
        armor(q, "Primary", line, [3.3, 3.8, 3.8, 3.3], 1.5, c=0.45)
        f = on(line, (z0 + z1) / 2)
        q.slab("Secondary", f, box(-2.9, -0.8, 2.9, 0.8, 0.4), 0.45, 0.16)
        for x in (-2.2, 0, 2.2):
            rivet(q, f @ V(x, 0, 0.45), (0, 1, 0), 0.36 if x else 0.45)
    for x in (-1.5, 1.5):
        keyblock(q, face((x, 6.3, 1.35), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 1.3, 1.9, 0.75, "Detail")
    for s in (-1, 1):
        bar(q, "Hardware", (s * 2.2, 3.0, 2.8), (s * 2.2, 5.8, 3.0), 0.8, 0.9)
        bar(q, "Hardware", (s * 2.2, 3.0, -0.6), (s * 2.2, 6.0, -0.6), 0.8, 0.9)


def shin(q):
    drum(q, KNEE, 3.55, 2.75)
    guard(q, KNEE, 2.75, 2.7)
    knee_slabs(q)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.5, -17.6), 2.0, 1.4, 1.7, 1.2)
    side(q, "Hardware", [(2.0, -1.8), (4.0, -5.0), (3.6, -9.6), (1.0, -15.8), (-1.8, -13), (0.2, -4)], -2.2, 2.2, 0.3)
    # the greave: two thick pieces with a keyed gap, a stepped slab on each
    for top, low in ((-2.2, -8.8), (-9.9, -16.6)):
        line, w = cut(GREAVE, GREAVEW, top, low)
        armor(q, "Primary", line, w, 1.3, c=0.55)
        line, w = cut(GREAVE, GREAVEW, top - 0.8, low + 0.7)
        armor(q, "Secondary", line, [x - 0.85 for x in w], 0.55, lift=0.4, c=0.3)
        rib, _ = cut(GREAVE, GREAVEW, top - 1.1, low + 1.0)
        armor(q, "Primary", rib, [0.55] * len(rib), 0.4, lift=0.7, c=0.2)
        for z in (top - 1.9, low + 1.8):
            y, n = at(GREAVE, z)
            rivet(q, V(0, y, z) + n * 0.68, n, 0.38)
        for y, z in (line[0], line[-1]):
            zz = z - 0.55 if z == line[0][1] else z + 0.55
            yy, n = at(GREAVE, zz)
            for s in (-1, 1):
                i = cut(GREAVE, GREAVEW, zz, zz - 0.1)[1][0]
                rivet(q, V(s * (i - 1.45), yy, zz) + n * 0.4, n, 0.34)
        for s in (-1, 1):
            zz = (top + low) / 2
            yy, n = at(GREAVE, zz)
            rivet(q, V(s * (cut(GREAVE, GREAVEW, zz, zz - 0.1)[1][0] - 0.42), yy, zz), n, 0.4)
    for x in (-1.6, 1.6):
        keyblock(q, on(GREAVE, -9.35, -0.1, x), 1.5, 2.3, 0.75, "Detail")
    # flanks: a buttress slab on each side with a band and rivets
    for s in (-1, 1):
        side(q, "Primary", [(-0.6, -3.0), (3.6, -4.6), (3.2, -9.0), (0.6, -14.6), (-1.9, -12.6), (-1.2, -6.0)], s * 2.1, s * 3.6, 0.35)
        side(q, "Secondary", [(-0.4, -4.6), (2.8, -5.6), (2.4, -8.6), (-1.1, -9.2), (-1.0, -6.6)], s * 3.5, s * 4.35, 0.25)
        side(q, "Accent", [(-1.2, -10.0), (2.0, -9.5), (1.6, -10.3), (-1.3, -10.8)], s * 3.5, s * 3.85, 0.1)
        for y, z in ((1.9, -6.5), (-0.3, -7.9)):
            rivet(q, (s * 4.35, y, z), (s, 0, 0), 0.42)
        for y, z in ((-0.4, -12.2),):
            rivet(q, (s * 3.6, y, z), (s, 0, 0), 0.36)
    # the pile driver behind: a fat barrel, spring, rod and ram head
    a, b = V(0, -4.3, -0.6), V(0, -5.0, -17.0)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    cyl(q, "Secondary", a, m, 2.45, 14, 0.4)
    for t, r, w in ((0.07, 2.85, 0.55), (0.185, 2.62, 0.3), (0.3, 2.75, 0.5), (0.55, 2.95, 0.65)):
        c = a.lerp(b, t)
        cyl(q, "Primary", c - u * w, c + u * w, r, 14, 0.22)
        for i in range(6):
            ang = TAU * i / 6
            n = V(math.cos(ang), math.sin(ang), 0)
            rivet(q, c + n * (r - 0.06), n, 0.34)
    for t in (0.43,):
        c = a.lerp(b, t)
        cyl(q, "Accent", c - u * 0.18, c + u * 0.18, 2.55, 14, 0.06)
    cyl(q, "Detail", m, b, 1.2, 10)
    coil(q, "Secondary", m + u * 0.6, b - u * 1.2, 1.75, 3.6, 0.36, 4, 8)
    cyl(q, "Primary", b - u * 1.4, b + u * 0.1, 2.35, 14, 0.3)
    cyl(q, "Accent", b - u * 1.0, b - u * 0.65, 2.48, 14, 0.06)
    for z in (-2.6, -8.6):
        t = (z - a.z) / (b.z - a.z)
        c = a.lerp(b, t)
        by = 2.6 + (z - 0.0) / -17.6 * -5.1
        bar(q, "Hardware", (0, c.y, z), (0, by, z), 1.6, 0.8)
    bar(q, "Primary", (-2.8, -1.8, -15.6), (2.8, -1.8, -15.6), 0.6, 0.6)
    bar(q, "Hardware", (0, -5.0, -16.4), (0, -2.2, -16.4), 0.9, 0.6)
    for s in (-1, 1):
        hose(q, [(s * 2.4, 1.4, -1.4), (s * 3.1, -1.6, -4.6), (s * 3.0, -2.6, -10.0), (s * 2.3, -2.2, -14.6)], 0.36, (0.28, 0.62))


def foot(q):
    drum(q, ANKLE, 2.45, 1.85, 4)
    guard(q, ANKLE, 1.85, 1.7, -0.3, 0.95)
    bar(q, "Hardware", (0, -2.4, -19.0), (0, -0.8, -23.4), 2.2, 1.7, 3.4, 2.6)
    # the sole, in treads
    for y in (-5.0, -1.7, 1.7, 5.0):
        side(q, "Hardware", [(y - 1.0, -25), (y + 1.0, -25), (y + 1.3, -24.3), (y - 1.3, -24.3)], -5.3, 5.3, 0.2)
    side(q, "Primary", [(-6.3, -24.4), (6.0, -24.4), (7.2, -24.0), (6.4, -23.1), (-6.4, -23.1), (-7.2, -23.8)], -5.5, 5.5, 0.35)
    for s in (-1, 1):
        for y in (-5.0, 1.7, 5.0):
            rivet(q, (s * 5.5, y, -23.75), (s, 0, 0), 0.42)
    # two hoof toes, each a stepped wedge
    toe = [(0.4, -19.2), (3.6, -20.4), (6.9, -23.4)]
    for s in (-1, 1):
        armor(q, "Primary", toe, [1.9, 2.4, 2.5], 2.0, c=0.5, cx=s * 2.75)
        armor(q, "Secondary", [(1.6, -19.65), (3.6, -20.4), (6.0, -22.6)], [1.3, 1.7, 1.75], 0.55, lift=0.38, cx=s * 2.75)
        for z, dx in ((-20.55, -1.0), (-20.55, 1.0), (-21.9, -1.0), (-21.9, 1.0)):
            y, n = at(toe, z)
            rivet(q, V(s * 2.75 + dx, y, z) + n * 0.38, n, 0.34)
        side(q, "Secondary", [(-4.6, -23.3), (-3.4, -21.0), (-0.4, -20.2), (2.2, -23.3)], s * 3.3, s * 4.9, 0.3)
        for y, z in ((-3.0, -22.4), (-0.6, -21.6)):
            rivet(q, (s * 4.9, y, z), (s, 0, 0), 0.38)
        bar(q, "Hardware", (s * 2.6, 0.4, -20.4), (s * 2.6, 1.2, -23.4), 1.2, 1.0)
    heel = [(-2.6, -19.6), (-4.9, -20.8), (-6.8, -23.2)]
    armor(q, "Primary", heel, [2.6, 3.3, 3.5], 1.8, -1, c=0.5)
    f = on(heel, -21.6, 0, 0, -1)
    panel(q, f, 4.8, 2.2, "Secondary", 0.35, 0.32)
    for x in (-1.3, 1.3):
        buttress_ = face((x, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        q.slab("Primary", buttress_ @ Matrix.Translation((0, 0, -0.35)), [(-1.0, -23.4), (2.6, -23.4), (-1.0, -20.2)], 0.7, 0.12)


def build():
    return assemble("SiegeLeg", thigh, shin, foot)
