"""StreetCloak: two shells of cobalt slats with chrome edges and a twin white stripe, half closed round a clamped lens."""

from kit.remake import *  # noqa: F403
from kit.tier_street import *  # noqa: F403
from kit.cloak import *  # noqa: F403  (last: its `shell` is the cloak's, not kit.shell's)
from parts.JunkCloak import THICK, lean, lens, line, on, point, rails, shut_points, strap_round, tuck, yoke

V = Vector  # the grade kit's own V takes its numbers one by one
GRADE = "Street"
PAINTS = dict(STREET, Void="#1d3148", Gold="#a8743e")
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Foam"))],
}
# How many triangles the model has in the game. Close up it's the same one. The whole part is built with about that few and put in
# a node that the thinning leaves alone, so that nothing on it breaks.
PLAIN = 14000


def nut(part, place, x, y, z, r=0.34, channel="Detail"):
    """A bolt head in ten triangles: six corners at its foot, three on top, and no bottom: nobody sees that."""
    m, bm = place @ Matrix.Translation((x, y, z)), part.mesh[channel]

    def ring(n, k, h, turn):
        return [bm.verts.new(m @ V((math.cos(TAU * i / n + turn) * r * k, math.sin(TAU * i / n + turn) * r * k, h * r))) for i in range(n)]

    low, high = ring(6, 1.3, 0, 0), ring(3, 1.0, 0.95, TAU / 12)
    for i in range(3):
        a, b, c = low[2 * i], low[2 * i + 1], low[(2 * i + 2) % 6]
        bm.faces.new((a, b, high[i]))
        bm.faces.new((b, c, high[i]))
        bm.faces.new((c, high[(i + 1) % 3], high[i]))
    bm.faces.new(high)


def thrifty(part):
    """Makes the shared pieces of the cloaks (lens, yoke, rails) cheaper in this node: rings without the back that nobody sees, and
    the thinnest ones only as their face, plates that follow a path with a plain cross section and half the steps, and small bolts."""
    turned = part.turned

    def less(channel, a, b, profile, sides=24):
        a, b = V(a), V(b)
        if len(profile) > 4 and profile[0] == profile[-1]:
            rings = [(t * (b - a).length, r) for t, r in profile[:-1]]
            if (b - a).length < 0.15:
                rings = rings[1:3]  # the face
            hole(part, channel, a, (b - a).normalized(), rings, min(sides, 18))
        else:
            turned(channel, a, b, profile, sides - 1 if sides in (5, 6) else min(sides, 18))

    def bent(channel, points, widths, thick, wide, chamfer=0.07):
        points = [V(p) for p in points]
        keep = [0]  # only the points where the path bends by enough to see, so that a step between two slats stays sharp
        for i in range(2, len(points)):
            start, way = points[keep[-1]], points[i] - points[keep[-1]]
            if any((q - start).cross(way).length / way.length > 0.05 for q in points[keep[-1] + 1 : i]):
                keep.append(i - 1)
        keep.append(len(points) - 1)
        rings = []
        for i in keep:
            t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            w = V(wide[i] if isinstance(wide, list) else wide)
            w = (w - t * w.dot(t)).normalized()
            n = t.cross(w)
            half, high = widths[i] / 2, thick / 2
            rings.append([tuple(points[i] + w * x + n * z) for x, z in ((-half, -high), (half, -high), (half, high), (-half, high))])
        part.loft(channel, Matrix.Identity(4), rings)

    loft = part.loft

    def thin(channel, place, rings, caps=True):
        # the four-sided glints on the glass of the lens get three sides
        if caps and len(rings) == 9 and len(rings[0]) == 4 and channel == "Ivory":
            rings = [ring_[:3] for ring_ in rings]
        loft(channel, place, rings, caps)

    part.turned, part.bent, part.loft = less, bent, thin
    part.bolt = lambda place, x, y, z, r=0.34, channel="Detail": nut(part, place, x, y, z, r, channel)


def strip(q, ch, k, u0, u1, v0, v1, lo, hi, nu=4, nv=8, c=0.05):
    """A curved piece that follows slat k (`strip` of the grade 1 cloak) with far fewer steps, and cut edges only on the slats."""
    nu = 2 if u1 - u0 > 0.25 else 1  # the slots and lips of the vents bend like the cover under them
    nv = 1 if nv <= 2 else max(2, round(nv * 0.33))
    rings = []
    for j in range(nv + 1):
        v = v0 + (v1 - v0) * j / nv
        us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
        if c < 0.1:
            top = [point(k, u, v, hi) for u in us]
            edges = ([], [])
        else:
            du = c / max(1.0, (point(k, 1, v) - point(k, 0, v)).length)
            top = [point(k, min(max(u, u0 + du), u1 - du), v, hi) for u in us]
            edges = ([point(k, u0, v, hi - c)], [point(k, u1, v, hi - c)])
        # the inner face, which lies against the slat or faces the lens, is one flat strip
        rings.append([tuple(p) for p in [point(k, u0, v, lo), *edges[0], *top, *edges[1], point(k, u1, v, lo)]])
    q.loft(ch, FLAT, rings)


def hole(q, ch, o, n, rings, sides):
    """A lathed piece along n from o without ends: the bands between the rings (lift, radius)."""
    u = n.orthogonal().normalized()
    w = n.cross(u)
    bm = q.mesh[ch]
    made = [[bm.verts.new(o + n * h + (u * math.cos(TAU * i / sides) + w * math.sin(TAU * i / sides)) * r) for i in range(sides)] for h, r in rings]
    for low, high in zip(made, made[1:]):
        for i in range(sides):
            bm.faces.new((low[i], low[(i + 1) % sides], high[(i + 1) % sides], high[i]))


def out_of(k, u, v):
    return on(k, u, v).to_3x3() @ Vector((0, 0, 1))


def head(part, m, r, channel):
    """The head of the bolts on the face of the shells: a hexagon on top, three walls under it, thirteen triangles."""
    bm = part.mesh[channel]

    def ring(n, k, h):
        return [bm.verts.new(m @ V((math.cos(TAU * i / n) * r * k, math.sin(TAU * i / n) * r * k, h * r))) for i in range(n)]

    low, high = ring(3, 1.15, 0), ring(6, 1.05, 0.8)
    for i in range(3):
        a, b = 2 * i, (2 * i + 2) % 6
        bm.faces.new((low[i], low[(i + 1) % 3], high[b], high[a]))
        bm.faces.new((high[a], high[b], high[a + 1]))
    bm.faces.new(high)


def stud(q, k, u, v, lift=0.0, r=0.2):
    o, n = point(k, u, v, lift - 0.02), out_of(k, u, v)
    side = n.orthogonal().normalized()
    head(q, frame(o, side, n.cross(side)), r, "Accent")


def louvred(q, k, u0, u1, v0, n, step=0.07):
    """A vent panel bent round a slat: chrome frame, dark slots and cobalt lips that stand open."""
    v1 = v0 + step * n
    strip(q, "Accent", k, u0, u1, v0 - 0.035, v1 + 0.022, -0.05, 0.09, 6, 8, 0.07)
    strip(q, "Primary", k, u0 + 0.04, u1 - 0.04, v0 - 0.018, v1 + 0.006, 0.0, 0.13, 6, 8, 0.04)
    for i in range(n):
        v = v0 + step * i
        strip(q, "Hardware", k, u0 + 0.11, u1 - 0.11, v, v + step * 0.46, 0.08, 0.16, 4, 1, 0.02)
        strip(q, "Primary", k, u0 + 0.09, u1 - 0.09, v + step * 0.45, v + step * 0.72, 0.08, 0.3, 4, 1, 0.05)
    for u in (u0 + 0.055, u1 - 0.055):
        for v in (v0 - 0.012, v1):
            stud(q, k, u, v, 0.13, 0.17)


def dimple(q, k, u, v, r, lift=0.0):
    """A drilled hole: a chrome dimple ring with a dark floor."""
    o, n = point(k, u, v, lift), out_of(k, u, v)
    hole(q, "Accent", o, n, [(-0.1, r * 1.45), (0.12, r * 1.25), (0.12, r * 0.92), (-0.08, r * 0.92)], 8)
    disk = q.mesh["Hardware"]
    side = n.orthogonal().normalized()
    other = n.cross(side)
    disk.faces.new([disk.verts.new(o + n * 0.05 + (side * math.cos(TAU * i / 8) + other * math.sin(TAU * i / 8)) * r * 0.92) for i in range(8)])


def damper(q, a, b, R):
    """The grade's coil-over damper (`coilover` of the kit) with far fewer sides: dark body, chrome rod, white spring, red collar, eyes."""
    d, length = (b - a).normalized(), (b - a).length
    spun(q, "Hardware", a, a + d * length * 0.55, [(0, R * 0.6), (1, R * 0.6)], 8)
    spun(q, "Accent", a + d * length * 0.5, b, [(0, R * 0.34), (1, R * 0.34)], 8)
    coil(q, "Ivory", a + d * length * 0.13, b - d * length * 0.13, R, max(4, int(length / (R * 0.9))), R * 0.19, 3, 8)
    for e, ch in ((a + d * length * 0.1, "Red"), (b - d * length * 0.1, "Accent")):
        spun(q, ch, e - d * 0.16, e + d * 0.16, [(0, R * 1.2), (1, R * 1.2)], 10)
    u = d.orthogonal().normalized()
    for e in (a, b):
        spun(q, "Detail", e - u * R * 0.7, e + u * R * 0.7, [(0, R * 0.5), (1, R * 0.5)], 8)


def hose(q, pts, r):
    """The braided hose (`anline` of the grade kit) with fewer steps, and one collar on each end."""
    P = pipe(q, "Detail", pts, r, 4, 2)
    for (a, b), ch in (((P[0], P[1]), "Red"), ((P[-1], P[-2]), "Foam")):
        spun(q, ch, a, a + (b - a).normalized() * r * 2.2, [(0, r * 1.7), (1, r * 1.7)], 6)


def exhaust(q, a, d, L, r, sides=14):
    """The end of a polished pipe (`pipetip` of the grade kit): chrome, then straw, bronze and violet heat tint, a rolled lip and a
    dark mouth. Fourteen sides all the way."""
    a, d = V(a), V(d).normalized()
    for k0, k1, ch in ((0, 0.56, "Accent"), (0.56, 0.72, "Copper"), (0.72, 0.82, "Foam"), (0.82, 0.94, "Accent")):
        hole(q, ch, a, d, [(L * k0, r), (L * k1, r)], sides)
    lip = [(L - 0.15, r), (L - 0.04, r * 1.14), (L + 0.14, r * 1.14), (L + 0.2, r * 0.96), (L + 0.2, r * 0.74)]
    hole(q, "Accent", a, d, lip, sides)
    hole(q, "Hardware", a, d, [(L + 0.2, r * 0.74), (L - 0.55, r * 0.72), (L - 0.6, 0.02)], sides)


def plate(q, f, w, h, n):
    """A vented number plate (`louvres` of the grade kit) with small bolts."""
    q.slab("Accent", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.24, 0.07)
    step = (h - 0.7) / n
    for i in range(n):
        y = -h / 2 + 0.35 + step * (i + 0.5)
        x = w / 2 - 0.6
        q.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.12, 0.2)), box(-x, -step * 0.22, x, step * 0.22, step * 0.2), 0.08, 0.02)
        q.slab("Accent", f @ Matrix.Translation((0, y + step * 0.18, 0.22)), box(-x - 0.06, -step * 0.1, x + 0.06, step * 0.14, 0.05), 0.2, 0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            nut(q, f, sx * (w / 2 - 0.27), sy * (h / 2 - 0.25), 0.22, 0.14, "Accent")


def build():
    b = Remake("StreetCloak", (14, 14, 14), PAINTS, MESHES)
    look3(b)
    keep = p = lean(b)
    thrifty(keep)
    b.shine.update(Void=(0.55, 0.08), Gold=(1.0, 0.2))

    lens(keep, "Hardware", "Accent", "Detail", "Ivory", "Accent")
    for s in (1, -1):  # cobalt segments on the chrome lens ring
        for a0 in (25, 115, 205, 295):
            disk = frame(LENS + yv(s * 1.47), X, Z) if s < 0 else frame(LENS + yv(s * 1.47), (-1, 0, 0), Z)
            rings = [
                [(math.cos(t) * r, math.sin(t) * r, z) for r, z in ((3.42, -0.06), (3.98, -0.06), (3.98, 0.16), (3.42, 0.16))]
                for t in (math.radians(a0 + 40 * i / 3) for i in range(4))
            ]
            p.loft("Primary", disk, rings)
    for y in (-0.62, 0.62):  # the barrel is held together by two V-band clamps, open rings so that the lens stays clear
        band = [(0, 3.9), (0, 4.07), (0.2, 4.24), (0.8, 4.24), (1, 4.07), (1, 3.9), (0, 3.9)]
        spun(p, "Accent", LENS + yv(y - 0.3), LENS + yv(y + 0.3), band, 24)
        for s in (1, -1):  # its draw bolt, on top
            spun(p, "Detail", LENS + V((s * 0.25, y, 4.3)), LENS + V((s * 0.75, y, 4.3)), [(0, 0.3), (1, 0.24)], 8)
        spun(p, "Hardware", LENS + V((-0.85, y, 4.3)), LENS + V((0.85, y, 4.3)), [(0, 0.14), (1, 0.14)], 8)
    yoke(p, "Accent", "Primary", "Detail")
    rails(p, "Accent", "Hardware", "Detail", "Hardware")

    # ---- eight cobalt slats, their upper and side edges rolled round a chrome rod
    for k in range(8):
        strip(p, "Primary", k, 0.0, 1.0, 0.0, 1.0, -THICK, 0.0, 8, 16, 0.14)
        strip(p, "Hardware", k, 0.08, 0.92, 0.04, 0.96, -THICK - 0.1, -THICK + 0.04, 6, 12)
        for v in (0.22, 0.55, 0.84):  # ribs inside
            strip(p, "Accent", k, 0.14, 0.86, v - 0.018, v + 0.018, -THICK - 0.24, -THICK, 5, 1)
        front = 1 if k < 4 else 0  # the edge at the slit of the front-most slat, and at the slit behind of the rear one
        edge = [(0.02, 0.012), (0.02, 0.5), (0.04, 0.96), (0.2, 1.0), (0.5, 1.004), (0.8, 1.0), (0.96, 0.96), (0.98, 0.5), (0.98, 0.012)]
        pipe(p, "Accent", line(k, edge[2:7], -0.1), 0.2, 5, 2)
        if k % 4 in (0, 3):
            u = front if k % 4 == 3 else 1 - front
            pipe(p, "Accent", [point(k, abs(u - 0.02), 0.012 + 0.95 * i / 10, -0.14) for i in range(0, 11, 2)], 0.22, 5, 1)

    # ---- the twin racing stripe up each shell, over its top
    for k in (2, 6):
        for u0, u1 in ((0.17, 0.4), (0.47, 0.59)):
            strip(p, "Secondary", k, u0, u1, 0.012, 0.985, -0.05, 0.085, 3, 18, 0.04)
            for v in (0.05, 0.93):
                stud(p, k, (u0 + u1) / 2, v, 0.085, 0.17)
    # louvred covers on the middle slats and the front ones, drilled ones at the back
    for k in (1, 5):
        louvred(p, k, 0.14, 0.7, 0.38, 5)
        for i in range(3):
            dimple(keep, k, 0.42, 0.15 + 0.085 * i, 0.3)
        for v in (0.06, 0.9):
            for u in (0.2, 0.66):
                stud(p, k, u, v)
    for k in (3, 7):
        louvred(p, k, 0.2, 0.8, 0.54, 3, 0.085)
        for i in range(3):
            dimple(keep, k, 0.5, 0.17 + 0.1 * i, 0.38 - 0.045 * abs(i - 1))
        for v in (0.07, 0.88):
            for u_ in (0.2, 0.8):
                stud(p, k, u_, v)
    for k in (0, 4):
        strip(p, "Accent", k, 0.2, 0.8, 0.2, 0.82, -0.05, 0.08, 6, 10, 0.07)
        strip(p, "Primary", k, 0.25, 0.75, 0.22, 0.8, 0.0, 0.14, 6, 10, 0.05)
        for i in range(4):
            v = 0.3 + 0.14 * i
            for u in (0.39, 0.61) if i % 2 else (0.5,):
                dimple(keep, k, u, v, 0.34, 0.12)
        for u in (0.31, 0.69):
            for v in (0.245, 0.775):
                stud(p, k, u, v, 0.14, 0.17)

    # ---- a polished band round each shell, with its draw bolt
    for side in (1, -1):
        pts = strap_round(side, -2.75, 0.1)
        p.bent("Accent", pts, [0.62] * len(pts), 0.16, Z, 0.05)
        p.bent("Hardware", strap_round(side, -2.75, 0.2), [0.18] * len(pts), 0.08, Z, 0.02)
        for i in (0, -1, 10, 20):
            d = V((pts[i].x, pts[i].y, 0)).normalized()
            nut(p, along(pts[i] + d * 0.08, pts[i] + d), 0, 0, 0, 0.22, "Accent")

    # ---- a coil-over damper shuts each shell
    for side in (1, -1):
        a, c = shut_points(side)
        damper(p, a, c, 0.66)
        hose(p, [a + V((0, 1.0, -0.2)), V((side * 4.6, 2.3, -1.6)), V((side * 3.4, 2.7, -3.4)), V((side * 2.2, 2.2, -4.5))], 0.2)

    # ---- the drum: polished, with two V-bands and vent slots
    hole(p, "Hardware", V((0, 0, -5.4)), V((0, 0, 1)), [(0, 2.5), (1.95, 2.5)], 16)
    spun(p, "Accent", (0, 0, -5.1), (0, 0, -3.55), [(0, 2.8), (0.12, 3.02), (0.88, 3.02), (1, 2.8)], 20)
    for z in (-4.95, -3.75):
        spun(keep, "Detail", (0, 0, z - 0.15), (0, 0, z + 0.15), [(0, 3.0), (0.2, 3.16), (0.8, 3.16), (1, 3.0)], 20)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        d = V((math.cos(a), math.sin(a), 0))
        f = face(d * 3.0 + V((0, 0, -4.35)), (-d.y, d.x, 0), Z, d)
        p.loft("Hardware", f, [[(x, y, z) for x, y in ((-0.16, -0.33), (0.16, -0.33), (0.16, 0.33), (-0.16, 0.33))] for z in (0.0, 0.09)])

    # ---- the foot: dark sole, cobalt deck with a twin stripe, and a polished side pipe down each side
    half, low, high = FOOT
    p.slab("Hardware", frame((0, 0, low), X, Y), box(-half, -half, half, half, 2.1), high - low - 0.45, 0.22)
    p.slab("Primary", frame((0, 0, high - 0.5), X, Y), box(-4.85, -4.85, 4.85, 4.85, 1.9), 0.45, 0.14)
    for x0, x1 in ((-1.35, -0.3), (0.2, 0.65)):
        p.slab("Secondary", frame((0, 0, high - 0.1), X, Y), box(x0, -4.75, x1, 4.75), 0.13, 0.04)
    for x in (-3.9, 3.9):
        for y in (-3.3, 3.3):
            nut(p, Matrix.Translation((x, y, high - 0.03)), 0, 0, 0, 0.36, "Accent")
    for s in (1, -1):
        x, z = s * 5.55, -6.15
        pipe(p, "Accent", [V((s * 3.6, 4.7, z)), V((s * 4.9, 4.3, z)), V((x, 3.0, z)), V((x, -3.0, z))], 0.62, 12, 2)
        exhaust(p, V((x, -2.9, z)), (0, -1, 0), 2.6, 0.66)
        for y in (-1.8, 1.8):
            spun(keep, "Detail", (x, y - 0.18, z), (x, y + 0.18, z), [(0, 0.74), (1, 0.74)], 12)
            p.slab("Hardware", frame((s * 5.0, y, z - 0.25), X, Y), box(-0.5, -0.32, 0.5, 0.32, 0.1), 0.5, 0.07)
        spun(p, "Red", (s * 3.75, 4.65, z), (s * 3.1, 4.85, z), [(0, 0.72), (1, 0.66)], 8)
    for y, sy in ((half - 0.04, 1), (-half + 0.04, -1)):  # number plates front and back
        f = face(V((0, y, -6.15)), (1, 0, 0), Z, (0, sy, 0))
        plate(keep, f, 4.0, 1.4, 3)

    chips(p, 6, 3, "Primary", 0.35)
    tuck(b)
    return b
