"""Rabble Rouser: a fast drum gun. Two thin barrels run through a pierced shroud, and the drum below shows its shells.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import bar, block, bolt, drum, hose, plate, ribs, rod, vent

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.7)
PAINTS = {
    "Primary": "#98231f",
    "Red": "#d8452a",
    "Secondary": "#e6d6b0",
    "Accent": "#d29c38",
    "Gold": "#d29c38",
    "Hardware": "#18191e",
    "Detail": "#7d838f",
    "Glow": "#ff3d6e",
}
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff3d6e"
PLAIN = 10500
V = Vector
TOP, LOW, R = 2.75, 0.6, 1.0


# ---------------------------------------------------------------- shapes that all three Warlord shotguns are drawn with


def ring_y(k, ch, y0, y1, r, hole, z, x=0.0, sides=12, c=0.12):
    """A collar around something that runs along the gun."""
    t = min(c / (y1 - y0), 0.3)
    spun(k, ch, (x, y0, z), (x, y1, z), [(0, hole), (0, r - c), (t, r), (1 - t, r), (1, r - c), (1, hole), (0, hole)], sides)


def bearing(k, o, z=0.0, inner=1.6):
    """The round black bearing on both flanks, at y = 0: it reaches the edge of the block."""
    for s in (1, -1):
        P = lambda x: (s * x, 0, z)
        drum(k, "Hardware", P(inner), P(4.3), 1.45, 12)
        drum(o, "Detail", P(3.0), P(3.5), 1.75, 16, 0.12)
        drum(k, "Accent", P(4.1), P(4.8), 2.35, 14, 0.2)
        drum(k, "Hardware", P(4.6), P(5.7), 2.1, 14, 0.25)
        drum(k, "Accent", P(5.55), P(5.85), 1.15, 14, 0.1)
        spun(k, "Hardware", P(5.8), P(6.0), [(0, 0.65), (1, 0.45)], 6)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            bolt(o, (s * 5.68, math.cos(a) * 1.6, z + math.sin(a) * 1.6), (s, 0, 0), 0.2)
            bolt(o, (s * 4.75, math.cos(a + 0.39) * 2.22, z + math.sin(a + 0.39) * 2.22), (s, 0, 0), 0.11, "Hardware")
        for r in (1.3, 1.95):
            o.loop("Detail", [(s * 5.7, math.cos(TAU * i / 40) * r, z + math.sin(TAU * i / 40) * r) for i in range(40)], 0.07, 8)
        for i in range(20):
            a = TAU * i / 20
            rod(o, "Detail", (s * 3.02, math.cos(a) * 1.75, z + math.sin(a) * 1.75), (s * 3.48, math.cos(a) * 1.75, z + math.sin(a) * 1.75), 0.1)


def barrel(k, o, z, y0=-1.6, y1=12.0, r=R, x=0.0):
    """A thin barrel with a thin wall, an open bore and a brass muzzle ring."""
    spun(k, "Hardware", (x, y0, z), (x, y1 - 0.05, z), [(0, r), (1, r), (1, r * 0.72), (0.8, r * 0.7), (0.8, 0.04)], 14)
    ring_y(k, "Accent", y1 - 0.85, y1, r + 0.27, r * 0.74, z, x, 14, 0.16)
    ring_y(o, "Detail", y1 - 1.4, y1 - 1.1, r + 0.14, r - 0.1, z, x, 12, 0.06)
    for y in (y1 - 0.66, y1 - 0.3):
        o.loop("Hardware", [(x + math.cos(TAU * i / 36) * (r + 0.27), y, z + math.sin(TAU * i / 36) * (r + 0.27)) for i in range(36)], 0.05, 6)
    for i in range(10):
        a = TAU * i / 10
        e = V((math.cos(a), 0, math.sin(a)))
        bolt(o, V((x, y1 - 0.48, z)) + e * (r + 0.27), e, 0.1, "Detail")


def holed(k, o, ch, at, u, v, w, h, r, thick=0.3, rim="Accent", n=10):
    """A plate with a round hole in it: one cell of a pierced shroud. u and v lie in the plate, and it is as thick to both sides."""
    at, u, v = V(at), V(u), V(v)
    out = u.cross(v).normalized() * thick / 2
    corner = math.atan2(h, w)
    angles = [0, corner, math.pi / 2, math.pi - corner, math.pi, math.pi + corner, math.pi * 1.5, TAU - corner]

    def edge(a):
        c, s = math.cos(a), math.sin(a)
        t = min(w / 2 / abs(c) if abs(c) > 1e-6 else 1e9, h / 2 / abs(s) if abs(s) > 1e-6 else 1e9)
        return at + u * c * t + v * s * t

    def hole(a):
        a = round(a / (math.pi / 4)) * math.pi / 4  # a regular eight-sided hole
        return at + u * math.cos(a) * r + v * math.sin(a) * r

    rings = [[tuple(edge(a) - out) for a in angles], [tuple(edge(a) + out) for a in angles], [tuple(hole(a) + out) for a in angles], [tuple(hole(a) - out) for a in angles]]
    k.loft(ch, FLAT, rings, caps=False)
    if rim:
        away = at - V((0, at.y, 1.68))
        face_ = out if out.dot(away) > 0 else -out
        way = face_.normalized()

        def ring_at(rr, d):
            return [tuple(at + face_ + way * d + (u * math.cos(TAU * i / 8) + v * math.sin(TAU * i / 8)) * rr) for i in range(8)]

        k.loft(rim, FLAT, [ring_at(r + 0.14, -0.03), ring_at(r + 0.11, 0.08), ring_at(r - 0.02, 0.08), ring_at(r - 0.04, -0.03)], caps=False)
        for side in ((1,) if out.dot(away) > 0 else (-1,)):
            o.loop(rim, [at + out * side + (u * math.cos(TAU * i / 14) + v * math.sin(TAU * i / 14)) * (r + 0.07) for i in range(14)], 0.08, 4)


def shell(k, o, a, b, r, case="Red", sides=8):
    """A shell from its brass base at a to its folded end at b."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(k, "Accent", a, a.lerp(b, 0.3), [(0, r * 0.95), (0.1, r * 1.14), (0.35, r * 1.14), (0.36, r), (1, r)], sides)
    spun(k, case, a.lerp(b, 0.29), b, [(0, r * 0.95), (0.85, r * 0.95), (1, r * 0.6)], sides)
    spun(o, "Detail", a - d * 0.08, a + d * 0.04, [(0, r * 0.4), (1, r * 0.45)], 16)
    spun(o, "Hardware", a - d * 0.12, a, [(0, r * 0.17), (1, r * 0.2)], 10)
    for t in (0.42, 0.62, 0.82):
        spun(o, case, a.lerp(b, t), a.lerp(b, t + 0.04), [(0, r * 0.95), (0.5, r * 1.05), (1, r * 0.95)], 20)
    spun(o, "Accent", a.lerp(b, 0.24), a.lerp(b, 0.28), [(0, r * 1.02), (0.5, r * 1.1), (1, r * 1.02)], 20)


def chain(o, pts, long=0.75, r=0.11, ch="Accent"):
    """A brass chain along these points, only for close up."""
    path = curve([V(q) for q in pts], 16)
    gone, last, n = 0.0, path[0], 0
    for i, p in enumerate(path[1:], 1):
        gone += (p - last).length
        last = p
        if gone < long * 0.6:
            continue
        gone = 0.0
        d = (path[min(i + 1, len(path) - 1)] - path[i - 1]).normalized()
        u = d.orthogonal().normalized()
        if n % 2:
            u = d.cross(u)
        o.loop(ch, [p + d * math.cos(TAU * j / 12) * long * 0.5 + u * math.sin(TAU * j / 12) * long * 0.28 for j in range(12)], r, 8)
        n += 1


def rivets_on(o, x, pts, r=0.14, ch="Detail"):
    """Bolts on a flank plate whose outer face is at x, at these (y, z) points, on both sides."""
    for s in (1, -1):
        for y, z in pts:
            bolt(o, (s * x, y, z), (s, 0, 0), r, ch)


def trim(k, ch, pts, x, wide=0.24, high=0.14):
    """A raised rim along a (y, z) outline on a flank plate whose outer face is at x, on both sides."""
    for s in (1, -1):
        q = [(y * s, z) for y, z in pts]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
            q = q[::-1]
        k.band(ch, frame((s * x, 0, 0), (0, s, 0), (0, 0, 1)), q, 0.02, wide, -0.05, high)


def fang(k, ch, pts, radii, sides=5):
    """A tooth or claw through these points, with few enough faces for the far model to keep."""
    pipe(k, ch, pts, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)


def eye(k, o, y, z, x, long=1.0, ch="Primary"):
    """The living detail of a Warlord gun: a burning slit eye under a heavy brow, on both flanks."""
    for s in (1, -1):
        out = lambda d: (s * d, y, z)
        drum(k, "Hardware", out(x - 0.2), out(x + 0.3), 1.05 * long, 14, 0.1)
        drum(k, "Accent", out(x + 0.15), out(x + 0.45), 0.92 * long, 14, 0.1)
        spun(k, "Glow", out(x + 0.35), out(x + 0.68), [(0, 0.74 * long), (0.6, 0.6 * long), (1, 0.3 * long)], 14)
        k.slab("Hardware", frame((s * (x + 0.6), y, z), (0, s, 0), (0, 0, 1)), [(0, -0.56 * long), (0.16, 0), (0, 0.56 * long), (-0.16, 0)], 0.16, 0.03)
        # the brow falls toward the muzzle, and the lower lid rises to meet it
        brow = [(-1.5, 0.62), (1.45, 0.02), (1.6, 0.55), (0.3, 1.35), (-1.65, 1.3)]
        lid = [(-1.35, -0.75), (0.1, -1.15), (1.45, -0.45), (0.2, -0.56)]
        for shape, col, deep in ((brow, ch, 0.85), (lid, ch, 0.65)):
            plate(k, col, [(y + u * long, z + w * long) for u, w in shape], s * (x + 0.1), s * (x + 0.1 + deep), 0.14)
        for i, u in enumerate((-1.0, -0.2, 0.6)):
            tip = V((s * (x + 0.7), y + u * long, z + (0.7 - 0.2 * i) * long))
            fang(k, "Secondary", [tip + V((0, 0, 0.25)), tip + V((s * 0.22, 0.1, -0.1)), tip + V((s * 0.05, 0.15, -0.5 * long))], [0.2, 0.15, 0.03], 4)
        for u, w in ((-1.25, 1.0), (-0.45, 1.05), (0.35, 0.85), (1.05, 0.5), (-0.6, -0.85), (0.5, -0.82)):
            bolt(o, (s * (x + (0.95 if w > 0 else 0.75)), y + u * long, z + w * long), (s, 0, 0), 0.13, "Accent")


# ---------------------------------------------------------------- this gun


def receiver(k, m, o):
    # the dark machine under the armor
    block(k, "Hardware", -1.55, 1.55, -11.0, -1.5, 0.0, 4.15)
    block(k, "Hardware", -1.25, 1.25, -1.8, 1.5, -0.7, 3.9)
    # armor on the flanks: a rear plate, a low rail and a front shoulder, with machinery between them
    rear = [(-11.3, 0.2), (-10.3, -0.15), (-8.3, -0.15), (-8.0, 0.5), (-8.0, 4.4), (-10.2, 4.4), (-11.3, 3.4)]
    sill = [(-7.8, -0.15), (-1.9, -0.15), (-1.9, 0.95), (-7.8, 0.95)]
    top = [(-7.8, 3.45), (-1.9, 3.45), (-1.9, 4.05), (-2.6, 4.45), (-7.8, 4.45)]
    for s in (1, -1):
        for shape, x1 in ((rear, 2.15), (sill, 1.98), (top, 2.02)):
            plate(k, "Primary", shape, s * 1.45, s * x1, 0.16)
    trim(k, "Accent", rear, 2.15, 0.26)
    for y in (-10.6, -8.6):
        rivets_on(o, 2.15, [(y, 0.35), (y, 3.75)])
    rivets_on(o, 1.98, [(y, 0.38) for y in (-7.2, -5.8, -4.4, -3.0)])
    rivets_on(o, 2.02, [(y, 3.95) for y in (-7.2, -5.8, -4.4, -3.0)])
    for s in (1, -1):
        # a hatch on the rear plate
        plate(k, "Hardware", [(-10.55, 1.0), (-8.7, 1.0), (-8.7, 2.9), (-10.1, 2.9), (-10.55, 2.45)], s * 2.1, s * 2.3, 0.06)
        for z in (1.45, 1.95, 2.45):
            rod(o, "Accent", (s * 2.34, -10.2, z), (s * 2.34, -9.0, z), 0.13)
        # the ejection port with a shell in it, and the bolt handle that runs under it
        shell(k, o, (s * 1.72, -7.55, 2.55), (s * 1.72, -5.35, 2.55), 0.56)
        for y in (-7.75, -5.15):
            block(k, "Detail", s * 1.4, s * 2.12, y - 0.18, y + 0.18, 1.75, 3.45, 0.06)
        rod(k, "Detail", (s * 1.8, -7.8, 1.45), (s * 1.8, -4.9, 1.45), 0.24)
        drum(k, "Accent", (s * 1.6, -6.9, 1.45), (s * 2.55, -6.9, 1.45), 0.36, 10, 0.1)
        drum(o, "Hardware", (s * 2.4, -6.9, 1.45), (s * 2.85, -6.9, 1.45), 0.5, 10, 0.12)
        for y in (-6.2, -5.7, -5.2):
            drum(o, "Hardware", (s * 1.8, y, 1.45), (s * 1.8, y + 0.2, 1.45), 0.36, 12, 0.04)
        hose(o, o, [(s * 1.6, -8.2, 3.2), (s * 2.3, -7.0, 3.5), (s * 2.2, -6.0, 3.4), (s * 1.6, -5.3, 3.3)], 0.17, every=1.6)
    eye(k, o, -3.55, 2.25, 1.75, 1.05)
    # the roof: a low rail with cooling slots that show the fire inside
    block(k, "Primary", -1.3, 1.3, -10.6, -1.9, 4.05, 4.45, 0.3)
    block(k, "Glow", -0.55, 0.55, -8.9, -3.4, 4.4, 4.58)
    for i in range(8):
        y = -9.2 + i * 0.84
        block(k, "Hardware", -1.05, 1.05, y, y + 0.34, 4.35, 4.85, 0.08)
        for x in (-0.85, 0.85):
            bolt(o, (x, y + 0.17, 4.85), (0, 0, 1), 0.1)
    for x in (-0.95, 0.95):
        bar(k, "Accent", [(-10.2, x, 4.55, 0.17, 0.2), (-2.3, x, 4.55, 0.17, 0.2)])
    block(k, "Hardware", -0.9, 0.9, -2.4, -1.5, 4.0, 4.95, 0.2)
    # the back end: a round breech cap with a boss, two recoil rods and feed pipes
    drum(k, "Hardware", (0, -11.5, 2.15), (0, -10.8, 2.15), 1.85, 14)
    drum(k, "Primary", (0, -11.75, 2.15), (0, -11.35, 2.15), 1.5, 14, 0.14)
    spun(k, "Accent", (0, -11.9, 2.15), (0, -11.65, 2.15), [(0, 0.75), (1, 0.85)], 10)
    spun(k, "Glow", (0, -11.98, 2.15), (0, -11.86, 2.15), [(0, 0.3), (1, 0.45)], 12)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        bolt(o, (math.cos(a) * 1.18, -11.75, 2.15 + math.sin(a) * 1.18), (0, -1, 0), 0.17, "Accent")
    o.loop("Detail", [(math.cos(TAU * i / 40) * 1.68, -11.45, 2.15 + math.sin(TAU * i / 40) * 1.68) for i in range(40)], 0.1, 8)
    for x in (-1.6, 1.6):
        ribs(o, o, (x, -11.7, 0.45), (x, -9.9, 0.45), 0.36, 4)
        hose(o, o, [(x * 0.8, -11.0, 3.8), (x * 1.05, -10.4, 4.55), (x * 0.65, -9.5, 4.5)], 0.17, every=1.2)
    # the bottom, behind and in front of the drum
    for y0, y1 in ((-11.1, -9.7), (-3.2, -1.9)):
        block(k, "Primary", -1.45, 1.45, y0, y1, -0.5, 0.15, 0.3)
        for x in (-0.95, 0.95):
            for y in (y0 + 0.35, y1 - 0.35):
                bolt(o, (x, y, -0.5), (0, 0, -1), 0.17)
    vent(o, (0, -10.4, -0.5), (0, 0, -1), 1.0, 1.3, 3, "Detail")
    hose(o, o, [(0.7, -10.0, -0.3), (0.9, -10.5, -1.35), (0.5, -9.5, -1.8)], 0.2, every=1.1)


def shroud(k, o):
    """The pierced sleeve that both barrels run through, open enough to show them and the fire between them."""
    y0, cell, count = 1.6, 1.46, 4
    for i in range(count):
        y = y0 + cell * (i + 0.5)
        for s in (1, -1):
            for z in (TOP - 0.02, LOW + 0.02):
                holed(k, o, "Primary", (s * 1.5, y, z), (0, s, 0), (0, 0, 1), cell, 2.11, 0.55)
        for z, s in ((4.1, 1), (-0.75, -1)):
            holed(k, o, "Primary", (0, y, z), (s, 0, 0), (0, 1, 0), 1.9, cell, 0.5)
    y1 = y0 + cell * count
    mid = (TOP + LOW) / 2
    # brass rails along the four cut corners, and a seam rail along each flank
    for x in (-1.25, 1.25):
        for z, dz in ((3.82, 1), (-0.47, -1)):
            bar(k, "Accent", [(y0, x, z, 0.34, 0.34), (y1, x, z, 0.34, 0.34)])
            for i in range(count + 1):
                y = y0 + 0.15 + (y1 - y0 - 0.3) * i / count
                bolt(o, (x * 1.2, y, z + dz * 0.24), (x, 0, dz), 0.13)
    for s in (1, -1):
        bar(o, "Accent", [(y0, s * 1.68, mid, 0.14, 0.16), (y1, s * 1.68, mid, 0.14, 0.16)])
        for i in range(count + 1):
            bolt(o, (s * 1.82, y0 + 0.1 + (y1 - y0 - 0.2) * i / count, mid), (s, 0, 0), 0.11, "Hardware")
    # the fire between the barrels, behind the holes
    for x in (-0.75, 0.75):
        rod(k, "Glow", (x, 1.4, mid), (x, 7.6, mid), 0.34, 6)
        for y in (2.35, 3.8, 5.25, 6.7):
            drum(o, "Hardware", (x, y - 0.12, mid), (x, y + 0.12, mid), 0.46, 12, 0.04)
    # the collars at both ends: eight cut corners, black and red with bolts
    for y, long in ((0.95, 0.85), (7.4, 0.9)):
        rings = []
        for yy, less in ((y, 0.18), (y + 0.16, 0), (y + long - 0.16, 0), (y + long, 0.18)):
            w, lo, hi = 1.95 - less, -1.15 + less, 4.5 - less
            rings.append([(a, yy, b) for a, b in ((-w + 0.7, lo), (w - 0.7, lo), (w, lo + 0.7), (w, hi - 0.7), (w - 0.7, hi), (-w + 0.7, hi), (-w, hi - 0.7), (-w, lo + 0.7))])
        k.loft("Primary", FLAT, rings)
        for s in (1, -1):
            for z in (0.0, 1.1, 2.3, 3.4):
                bolt(o, (s * 1.95, y + long / 2, z), (s, 0, 0), 0.19, "Accent")
            for x in (-0.7, 0.7):
                bolt(o, (x, y + long / 2, 4.5 if s > 0 else -1.15), (0, 0, s), 0.19, "Accent")


def neck(k, o):
    """The action between receiver and shroud: red cheek plates, brass cooling fins and a sight of fire."""
    for s in (1, -1):
        cheek = [(-1.55, 2.35), (0.1, 2.1), (1.05, 2.5), (1.05, 3.55), (0.4, 4.0), (-1.55, 4.0)]
        plate(k, "Primary", cheek, s * 1.15, s * 1.75, 0.14)
        trim(o, "Accent", cheek, 1.75, 0.2) if s > 0 else None
        for y, z in ((-1.15, 2.75), (-1.15, 3.6), (0.6, 2.8), (0.6, 3.4)):
            bolt(o, (s * 1.75, y, z), (s, 0, 0), 0.16, "Accent")
        spun(k, "Accent", (s * 1.65, -0.25, 3.15), (s * 1.95, -0.25, 3.15), [(0, 0.55), (1, 0.5)], 8)
        spun(k, "Glow", (s * 1.9, -0.25, 3.15), (s * 2.06, -0.25, 3.15), [(0, 0.32), (1, 0.18)], 8)
    for i, y in enumerate((-1.05, -0.35, 0.35)):
        block(k, "Accent" if i == 1 else "Detail", -0.95, 0.95, y, y + 0.34, 3.85, 4.75, 0.14)
    block(k, "Primary", -0.7, 0.7, 0.85, 1.4, 3.85, 4.7, 0.2)


def straps(k, o):
    for y in (4.52,):
        for s in (1, -1):
            block(k, "Hardware", s * 1.55, s * 1.95, y - 0.17, y + 0.17, -0.55, 3.9, 0.08)
            block(k, "Hardware", -1.1, 1.1, y - 0.17, y + 0.17, 4.15 if s > 0 else -1.12, 4.52 if s > 0 else -0.75, 0.08)
            for z in (-0.15, 1.68, 3.5):
                bolt(o, (s * 1.95, y, z), (s, 0, 0), 0.17, "Detail")


def muzzle(k, o):
    mid = (TOP + LOW) / 2
    # fangs from the front collar bite forward around the barrels: a mouth that the barrels come out of
    for s in (1, -1):
        for z, dz, size in ((3.95, -1, 1.0), (-0.6, 1, 0.85)):
            fang(k, "Secondary", [(s * 1.35, 8.05, z), (s * 1.75, 9.00, z - dz * 0.35), (s * 1.5, 9.80, z + dz * 0.15), (s * 1.05, 10.30, z + dz * 0.85)], [0.5 * size, 0.4 * size, 0.23 * size, 0.04])
            spun(k, "Accent", (s * 1.35, 8.00, z), (s * 1.55, 8.60, z - dz * 0.2), [(0, 0.62 * size), (1, 0.55 * size)], 8)
        fang(k, "Secondary", [(s * 1.6, 8.05, mid), (s * 2.3, 8.75, mid), (s * 2.25, 9.50, mid), (s * 1.75, 10.00, mid)], [0.42, 0.34, 0.2, 0.04])
        spun(k, "Accent", (s * 1.55, 8.00, mid), (s * 1.95, 8.50, mid), [(0, 0.52), (1, 0.46)], 8)
    # the clamp that holds the two barrels apart
    block(k, "Hardware", -0.55, 0.55, 10.05, 10.55, LOW + 0.6, TOP - 0.6, 0.12)
    for z in (TOP, LOW):
        ring_y(k, "Hardware", 9.95, 10.45, R + 0.2, R - 0.1, z)


def tips(k, o):
    """On the bare ends of the barrels: a brass band each, and a bead sight's clamp."""
    for z in (TOP, LOW):
        ring_y(k, "Accent", 8.55, 8.95, R + 0.18, R - 0.1, z, 0.0, 8, 0.08)
    block(k, "Detail", -0.2, 0.2, 8.4, 10.1, TOP + 0.9, TOP + 1.3, 0.06)


def under(k, m, o):
    """The gas tube under the shroud, with its clamps and two hoses."""
    rod(k, "Detail", (0, -2.0, -1.75), (0, 7.6, -1.75), 0.42, 10)
    for y in (1.1, 3.9, 5.7, 7.3):
        ring_y(k, "Hardware", y, y + 0.55, 0.68, 0.3, -1.75)
        block(o, "Hardware", -0.36, 0.36, y + 0.05, y + 0.5, -1.45, -0.85)
        for s in (1, -1):
            bolt(o, (s * 0.68, y + 0.27, -1.75), (s, 0, 0), 0.14, "Accent")
    ribs(o, o, (0, 1.9, -1.75), (0, 3.7, -1.75), 0.58, 4, "Accent")
    spun(o, "Accent", (0, 7.8, -1.75), (0, 8.5, -1.75), [(0, 0.6), (0.6, 0.6), (1, 0.2)], 10)
    block(k, "Hardware", -0.5, 0.5, -2.2, -1.2, -2.0, -0.4, 0.15)
    for s in (1, -1):
        hose(o, o, [(s * 0.5, -1.7, -1.4), (s * 1.25, -0.2, -1.95), (s * 1.0, 1.5, -1.3), (s * 0.8, 2.0, -0.85)], 0.16, every=1.4)
    chain(o, [(1.9, 1.3, -0.5), (2.05, 3.0, -1.9), (1.9, 4.5, -1.0), (2.05, 6.2, -1.8), (1.9, 7.8, -0.5)])
    chain(o, [(-1.9, 1.3, -0.5), (-2.05, 3.0, -1.9), (-1.9, 4.5, -1.0), (-2.05, 6.2, -1.8), (-1.9, 7.8, -0.5)])
    for s in (1, -1):
        for y in (1.3, 4.5, 7.8):
            drum(o, "Hardware", (s * 1.4, y, -0.5 if y != 4.5 else -0.8), (s * 2.0, y, -0.55 if y != 4.5 else -1.0), 0.28, 8, 0.06)


def feed(k, m, o):
    """The drum below: an open cage of eight shells between two round plates, brass bases to the back."""
    y0, y1, z, r = -9.35, -3.5, -2.32, 2.48
    for a, b in ((y0, y0 + 0.6), (y1 - 0.7, y1)):
        drum(k, "Primary", (0, a, z), (0, b, z), r, 16, 0.2)
        for i in range(8):
            t = TAU * i / 8
            y = (a + b) / 2
            bolt(o, (math.cos(t) * r, y, z + math.sin(t) * r), (math.cos(t), 0, math.sin(t)), 0.16, "Accent")
    drum(k, "Accent", (0, y0 - 0.35, z), (0, y0 + 0.1, z), 1.15, 14, 0.12)
    drum(o, "Hardware", (0, y0 - 0.55, z), (0, y0 - 0.3, z), 0.55, 8, 0.06)
    drum(k, "Accent", (0, y1 - 0.1, z), (0, y1 + 0.45, z), 1.45, 14, 0.12)
    drum(k, "Hardware", (0, y1 + 0.35, z), (0, y1 + 0.85, z), 0.8, 10, 0.12)
    rod(k, "Glow", (0, y0 + 0.5, z), (0, y1 - 0.5, z), 0.75, 8)
    for y in (-7.7, -5.4):
        drum(o, "Hardware", (0, y, z), (0, y + 0.35, z), 1.05, 12, 0.08)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        x, up = math.cos(a) * 1.78, math.sin(a) * 1.78
        shell(k, o, (x, y0 + 0.4, z + up), (x, y1 - 0.45, z + up), 0.6)
        t = TAU * i / 8
        e = V((math.cos(t), 0, math.sin(t)))
        if i != 2:
            rod(k, "Hardware", e * 2.3 + V((0, y0 + 0.4, z)), e * 2.3 + V((0, y1 - 0.5, z)), 0.17, 6)
            for y in (y0 + 1.3, y1 - 1.5):
                drum(o, "Detail", e * 2.3 + V((0, y, z)), e * 2.3 + V((0, y + 0.3, z)), 0.26, 12, 0.06)
    for i in range(24):
        t = TAU * i / 24
        for y in (y0 + 0.05, y1 - 0.05):
            bolt(o, (math.cos(t) * 1.9, y, z + math.sin(t) * 1.9), (0, -1 if y < -6 else 1, 0), 0.09, "Hardware")
    # the yokes that hang it from the receiver
    for y in (y0 + 0.05, y1 - 0.65):
        block(k, "Hardware", -1.5, 1.5, y, y + 0.55, -1.1, 0.2, 0.2)


def seeds(m, at=(0.0, -6.0, 2.0)):
    """A speck of each mesh deep inside the gun. A mesh made only of ornaments would keep them, crumpled, in the far model."""
    x, y, z = at
    for ch in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow"):
        block(m, ch, x - 0.1, x + 0.1, y - 0.1, y + 0.1, z - 0.1, z + 0.1)


def build():
    b = Remake("WarlordScattergun", (12, 24, 10), PAINTS, MESHES)
    m = b.main
    m.bevel = 0
    k = b.node("keep", soft=0)
    o = b.node("orn", soft=0, ornament=True)
    receiver(k, m, o)
    for z in (TOP, LOW):
        barrel(k, o, z)
    shroud(k, o)
    straps(k, o)
    neck(k, o)
    muzzle(k, o)
    tips(k, o)
    under(k, m, o)
    feed(k, m, o)
    bearing(k, o)
    seeds(m)
    return b
