"""MilitaryCloak: the cloaking outline as army kit: two shells of faceted olive plates with exact gaps, flush bolt rows, ribbed box
covers, cooling fins, quick latches and bone stencils, half closed around a dark hooded lens."""

from kit.remake import *  # noqa: F403
from parts.JunkCloak import lean
from kit.tier_military import *  # noqa: F403

# after the others: `shell` here is the outline's, not the kit's armor
from kit.cloak import DEEP, FOOT, GLASS, LENS, RAILS, RING, SLATS, shell, slat

GRADE = "Military"
PAINTS = dict(COL, Void="#14283c")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 14000
# how far the outer face of a slat lies inside the shared surface, and how thick it is
SKIN, THICK = -0.22, 0.5


# The node whose shapes the thinning leaves alone (`lean` of JunkCloak). `build` sets it. The whole part goes into it and is built
# with about as few triangles as the game may have, so that the thinning finds nothing to break.
KEPT = None


def at(k, u, v, lift=0.0):
    """The point of slat k at (u along the shell, v from foot to end)."""
    return slat(k, lift + SKIN)(u, v)


def on(k, u, v, lift=0.0):
    """A frame on slat k: x along the shell, y up, z outward."""
    o = at(k, u, v, lift)
    a = (at(k, min(1, u + 0.02), v, lift) - at(k, max(0, u - 0.02), v, lift)).normalized()
    b = at(k, u, min(1, v + 0.02), lift) - at(k, u, max(0, v - 0.02), lift)
    return frame(o, a, (b - a * b.dot(a)).normalized())


def sheet(q, ch, k, u0, u1, v0, v1, lo, hi, nu=5, nv=10, skew=0.0, c=0.07):
    """A curved plate lying on slat k between the lifts lo and hi, with cut edges. skew slants its ends along u."""
    # far fewer steps than the preview: a slat bends so little that nobody sees it. The upper end is rounded, so it gets one more.
    nu = 1 if u1 - u0 <= 0.3 or nu < 2 else 3 if v1 > 0.9 and nv > 2 else 2
    nv = 1 if nv <= 2 else max(2, round(nv * 0.4))
    cut = nv > 1 and u1 - u0 > 0.5 and c >= 0.05  # only the big plates that show get cut edges
    du, dv = min(0.025, (u1 - u0) * 0.2) if cut else 0.0, min(0.008, (v1 - v0) * 0.2)
    vs = [v0 + (v1 - v0) * i / nv for i in range(nv + 1)]
    if cut:
        vs = [v0] + [v0 + dv + (v1 - v0 - 2 * dv) * i / nv for i in range(nv + 1)] + [v1]
    us = [u0 + du + (u1 - u0 - 2 * du) * i / nu for i in range(nu + 1)]
    rings = []
    for n, v in enumerate(vs):
        top = hi - c if cut and n in (0, len(vs) - 1) else hi
        s = skew * (v - v0) / (v1 - v0)

        def P(u, lift):
            return tuple(at(k, min(1, max(0, u + s)), v, lift))

        side = (top - c,) if cut else ()
        # the inner face, which lies against the slat or faces the lens, is one flat strip
        rings.append([P(u0, lo)] + [P(u0, z) for z in side] + [P(u, top) for u in us] + [P(u1, z) for z in side] + [P(u1, lo)])
    q.loft(ch, FLAT, rings)


def nut(part, place, x, y, z, r=0.34, channel="Detail"):
    """A clean six-sided bolt head without a bottom (nobody sees that). The tiniest have three corners on top: ten triangles."""
    m, bm = place @ Matrix.Translation((x, y, z)), part.mesh[channel]

    def ring(n, k, h, turn=0.0):
        return [bm.verts.new(m @ Vector((math.cos(TAU * i / n + turn) * r * k, math.sin(TAU * i / n + turn) * r * k, h * r))) for i in range(n)]

    low = ring(6, 1.18, 0.0)
    if r >= 0.17:
        high = ring(6, 1.0, 0.85)
        for i in range(6):
            bm.faces.new((low[i], low[(i + 1) % 6], high[(i + 1) % 6], high[i]))
    else:
        high = ring(3, 1.05, 0.85, TAU / 12)
        for i in range(3):
            a, b, c = low[2 * i], low[2 * i + 1], low[(2 * i + 2) % 6]
            bm.faces.new((a, b, high[i]))
            bm.faces.new((b, c, high[i]))
            bm.faces.new((c, high[(i + 1) % 3], high[i]))
    bm.faces.new(high)


def flat_marks(part):
    """Painted marks, ticks and blades are too thin for a cut edge to show: they get straight walls, a face and no back."""
    slab = part.slab

    def thin(channel, place, outline, depth, chamfer=0.07, both=False):
        if chamfer > 0.025:
            slab(channel, place, outline, depth, chamfer)
            return
        bm = part.mesh[channel]
        low, high = ([bm.verts.new(place @ Vector((x, y, z))) for x, y in outline] for z in (0.0, depth))
        for i in range(len(low)):
            bm.faces.new((low[i], low[(i + 1) % len(low)], high[(i + 1) % len(low)], high[i]))
        bm.faces.new(high)

    part.slab = thin


def bands(q, ch, o, n, rings, sides):
    """A lathed piece along n from o without ends: the bands between the rings (lift, radius)."""
    o, n = Vector(o), Vector(n).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    bm = q.mesh[ch]
    made = [[bm.verts.new(o + n * h + (u * math.cos(TAU * i / sides) + w * math.sin(TAU * i / sides)) * r) for i in range(sides)] for h, r in rings]
    for low, high in zip(made, made[1:]):
        for i in range(sides):
            bm.faces.new((low[i], low[(i + 1) % sides], high[(i + 1) % sides], high[i]))


def brick(q, ch, f, x0, x1, y0, y1, z0, z1):
    """A small block with square edges: at its size a cut edge only makes a jagged one."""
    q.loft(ch, f, [[(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for z in (z0, z1)])


def bolt(q, f, r=0.15):
    """The grade's flush bolt on a frame of a slat."""
    KEPT.bolt(f, 0, 0, 0, r, "Detail")


def flush(q, f, x, y, z, r=0.17):
    """The grade's flush bolt (`flush` of the kit) without its socket."""
    KEPT.bolt(f, x, y, z, r, "Detail")


def facet(q, ch, k, u0, u1, v0, v1, lo=-0.1, hi=0.14, bolts=True):
    """A faceted armor plate on slat k: flat facets, cut edges, a flush bolt row along both long sides."""
    sheet(q, ch, k, u0, u1, v0, v1, lo, hi, 3, 3, c=0.11)
    if bolts:
        n = max(2, int((v1 - v0) * 11 / 1.0))
        for u in (u0 + 0.075, u1 - 0.075):
            for i in range(n):
                bolt(q, on(k, u, v0 + 0.035 + (v1 - v0 - 0.07) * i / max(1, n - 1), hi), 0.14)


def latch(q, f, s):
    """The grade's quick latch (`latch` of the kit) with far fewer triangles: two seats, a wire hook and a broad lever."""
    for y0, y1 in ((-1.0, -0.35), (0.55, 1.0)):
        brick(q, "Hardware", f, -0.48 * s, 0.48 * s, y0 * s, y1 * s, 0.0, 0.2 * s)
    for x in (-0.31, 0.31):
        brick(q, "Detail", f, (x - 0.09) * s, (x + 0.09) * s, -0.45 * s, 0.8 * s, 0.18 * s, 0.34 * s)
    q.slab("Accent", f @ Matrix.Translation((0, -0.45 * s, 0.26 * s)), box(-0.26 * s, -0.55 * s, 0.26 * s, 0.4 * s), 0.22 * s, 0.025)


def eye(q, at, up, s, turn):
    """The grade's lifting eye (`eye` of the kit) with fewer sides: a collar and a round forged ring with an open hole."""
    at, up = Vector(at), Vector(up).normalized()
    u = Vector(turn)
    u = (u - up * u.dot(up)).normalized()
    bands(q, "Hardware", at - up * 0.1, up, [(0, 0.6 * s), (0.3 * s, 0.6 * s), (0.5 * s, 0.4 * s), (0.5 * s, 0.01)], 8)
    c = at + up * 0.86 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 12) * 0.56 * s + up * math.sin(TAU * i / 12) * 0.56 * s for i in range(10)], 0.17 * s, 6)


def box_cover(q, k, u, v, w, h):
    """A ribbed box cover: dark seat, chamfered lid, raised ribs, a bolt in each corner."""
    f = on(k, u, v, -0.16)
    q.slab("Hardware", f, box(-w / 2 - 0.16, -h / 2 - 0.16, w / 2 + 0.16, h / 2 + 0.16, 0.5), 0.18, 0.025)
    q.slab("Secondary", f, box(-w / 2, -h / 2, w / 2, h / 2, 0.42), 0.34, 0.12)
    for i in range(3):
        x = -w / 2 + 0.62 + (w - 1.24) * i / 2
        q.slab("Primary", f @ Matrix.Translation((x, 0, 0.28)), box(-0.17, -h / 2 + 0.55, 0.17, h / 2 - 0.55, 0.12), 0.16, 0.07)
    for x in (-1, 1):
        for y in (-1, 1):
            flush(q, f, x * (w / 2 - 0.3), y * (h / 2 - 0.3), 0.34, 0.14)


def clip_latch(q, k, u, v, s=0.62):
    """A quick latch that reaches across a joint between two slats."""
    f = on(k, u, v, -0.14) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    latch(q, f, s)


def one_slat(q, k, keep):
    front = k % 4
    sheet(q, "Hardware", k, 0.0, 1.0, 0.0, 1.0, -THICK, -0.04, 6, 8, c=0.0)
    # three plates with exact gaps over the dark frame
    cuts = ((0.025, 0.315), (0.34, 0.665), (0.69, 0.975))
    if front in (1, 2):
        facet(q, "Primary", k, 0.035, 0.965, *cuts[0])
        facet(q, "Primary", k, 0.035, 0.965, *cuts[1], bolts=False)
        facet(q, "Secondary" if front == 1 else "Primary", k, 0.035, 0.965, *cuts[2])
        box_cover(q, k, 0.5, 0.502, 2.5, 3.0)
    else:
        facet(q, "Primary", k, 0.035, 0.965, *cuts[0])
        facet(q, "Primary", k, 0.035, 0.965, *cuts[1])
        facet(q, "Primary" if front == 3 else "Secondary", k, 0.035, 0.965, *cuts[2])
    if front == 1:
        # a vent: dark slot with slanted slats
        for i in range(3):
            v = 0.775 + 0.048 * i
            sheet(q, "Hardware", k, 0.22, 0.78, v, v + 0.028, 0.02, 0.18, 4, 1, c=0.02)
        stencil(keep, on(k, 0.5, 0.17, 0.14), "05" if k < 4 else "15", 1.15)
    elif front == 2:
        stencil(keep, on(k, 0.5, 0.825, 0.14), "27", 0.95)
        for i in range(2):
            v = 0.12 + 0.11 * i  # two grab handles on bolted feet
            pipe(q, "Detail", [at(k, 0.3, v, 0.1), at(k, 0.34, v, 0.34), at(k, 0.66, v, 0.34), at(k, 0.7, v, 0.1)], 0.13, 6, 1)
            for u in (0.3, 0.7):
                q.slab("Secondary", on(k, u, v, 0.12), box(-0.32, -0.3, 0.32, 0.3, 0.1), 0.1, 0.04)
    elif front == 3:  # the slat at the slit: a big number, arrow marks
        stencil(keep, on(k, 0.46, 0.51, 0.14), "05" if k < 4 else "15", 1.45)
        chevrons(keep, on(k, 0.46, 0.18, 0.14), 3, 0.8)
        sheet(q, "Accent", k, 0.2, 0.74, 0.76, 0.782, 0.02, 0.19, 4, 1, c=0.02)
        sheet(q, "Accent", k, 0.2, 0.62, 0.805, 0.822, 0.02, 0.19, 4, 1, c=0.02)
    else:  # the rear slat: cooling fins
        sheet(q, "Hardware", k, 0.15, 0.85, 0.37, 0.64, 0.02, 0.18, 4, 4)
        for i in range(5):
            v = 0.385 + 0.051 * i
            sheet(q, "Detail", k, 0.19, 0.81, v, v + 0.022, 0.05, 0.3, 4, 1, c=0.03)
        chevrons(keep, on(k, 0.5, 0.17, 0.14), 2, 0.75)
    # latches over the joints to the next slat
    if front in (1, 3):
        for v in (0.25, 0.73):
            clip_latch(q, k, 0.02 if front == 1 else 0.99, v)
    # inside: cross ribs, a spine and their bolts
    for v in (0.12, 0.5, 0.88):
        sheet(q, "Primary", k, 0.06, 0.94, v, v + 0.05, -THICK - 0.22, -THICK + 0.05, 4, 1)
    sheet(q, "Secondary", k, 0.42, 0.58, 0.04, 0.94, -THICK - 0.14, -THICK + 0.05, 2, 5)


def braid(q, pts, r, c1, ch):
    """A hose with a fitting on both ends (`braid` of the kit) with far fewer triangles."""
    P = pipe(q, ch, pts, r, 5, 2)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        spun(q, c1, a, a + (b - a).normalized() * r * 2.6, [(0, r * 1.7), (1, r * 1.7)], 6)


def rails(q):
    """The two curved rails inside each shell, the roller block of each slat on them, and the posts that hold them up."""
    for side in (1, -1):
        for z in RAILS:
            pts = [shell(side, d, z, -1.22) for d in range(-56, 57, 14)]
            pipe(q, "Detail", pts, 0.24, 6, 1)
            for d, p in ((-56, pts[0]), (56, pts[-1])):
                way = (pts[0] - pts[1] if d < 0 else pts[-1] - pts[-2]).normalized()
                spun(q, "Detail", p - way * 0.1, p + way * 0.35, [(0, 0.36), (1, 0.24)], 6)
        # posts from the foot to the lower rail, a brace up to the upper one
        for d in (-38, 38):
            low, high = shell(side, d, RAILS[0], -1.22), shell(side, d, RAILS[1], -1.3)
            foot = Vector((side * 3.6 * math.cos(math.radians(d)), 4.0 * math.sin(math.radians(d)), FOOT[2] - 0.1))
            pipe(q, "Hardware", [foot, low], 0.36, 6, 1)
            bands(q, "Detail", foot, Z, [(0, 0.66), (0.22, 0.66), (0.35, 0.36)], 8)
            pipe(q, "Hardware", [low, shell(side, d, 0.2, -1.45), high], 0.27, 5, 1)
            for p in (low, high):
                spun(q, "Primary", p - Vector((0, 0, 0.42)), p + Vector((0, 0, 0.42)), [(0, 0.45), (1, 0.45)], 6)
    for k, (side, a, b, out, lo, hi) in enumerate(SLATS):
        mid = (a + b) / 2
        for z in RAILS:
            p, o = shell(side, mid, z, -1.22), shell(side, mid, z, out + SKIN - THICK + 0.3)
            n = (o - p).normalized()
            # the roller block: a square stem and one axle with a wheel on it, both mostly hidden behind the slat
            t = n.cross(Vector(Z)).normalized()
            w, up = t * 0.45, Vector(Z) * 0.4
            ends = (p - n * 0.3, p + n * max(0.1, (o - p).length - 0.15))
            q.loft("Hardware", FLAT, [[tuple(e + a) for a in (-w - up, w - up, w + up, -w + up)] for e in ends])
            spun(q, "Detail", p - t * 0.78, p + t * 0.78, [(0, 0.38), (1, 0.38)], 6)


def hoop(q, ch, y0, y1, r0, r1, c, sides, axis):
    """A ring of the lens with square edges and fewer sides than the preview's, so that the thinning can leave it alone."""
    tube(q, ch, [(y0, r0), (y0, r1), (y1, r1), (y1, r0)], 16, axis)


def line_ring(q, ch, y, r0, r1):
    """A thin flat ring on the glass, seen from one side only."""
    rings = [[LENS + Vector((math.cos(TAU * i / 16) * r, y, math.sin(TAU * i / 16) * r)) for i in range(16)] for r in (r0, r1)]
    if y < 0:
        rings.reverse()
    bm = q.mesh[ch]
    low, high = ([bm.verts.new(p) for p in ring] for ring in rings)
    for i in range(16):
        bm.faces.new((low[i], low[(i + 1) % 16], high[(i + 1) % 16], high[i]))


def step_ring(q, ch, y0, y1, r0, r1):
    """A ring of the glass without its outer wall, which the ring around it covers: its two faces and the inner wall."""
    rings = [[LENS + Vector((math.cos(TAU * i / 16) * r, y, math.sin(TAU * i / 16) * r)) for i in range(16)] for y, r in ((y0, r1), (y0, r0), (y1, r0), (y1, r1))]
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in ring] for ring in rings]
    for low, high in zip(made, made[1:]):
        for i in range(16):
            bm.faces.new((low[i], low[(i + 1) % 16], high[(i + 1) % 16], high[i]))


def lens(q):
    """The dark lens: a black housing, glass rings that step inward, an iris behind them; the same to the front and the back."""
    ringf = frame(tuple(LENS), X, Z)  # local z = -y, angles from +x toward +z
    D = math.radians
    hoop(q, "Primary", -DEEP / 2, DEEP / 2, GLASS, RING, 0.3, 40, Matrix.Translation(LENS))
    hoop(q, "Secondary", -0.45, 0.45, RING - 0.3, RING + 0.16, 0.14, 40, Matrix.Translation(LENS))
    spun(q, "Hardware", LENS - yv(0.25), LENS + yv(0.25), [(0, GLASS + 0.1), (1, GLASS + 0.1)], 16)
    for s in (-1, 1):
        o = Matrix.Translation(LENS)

        def ring_at(ch, y, deep, r0, r1, c=0.1):
            hoop(q, ch, min(s * y, s * (y + deep)), max(s * y, s * (y + deep)), r0, r1, c, 36, o)

        # hazard segments and bolts on the face of the housing
        for i in range(12):
            a = D(30 * i + 15)
            z0, z1 = sorted((-s * (DEEP / 2 - 0.05), -s * (DEEP / 2 + 0.2)))
            rings = [
                [(math.cos(t) * r, math.sin(t) * r, z) for r, z in ((3.45, z0), (4.0, z0), (4.0, z1), (3.45, z1))]
                for t in (a - D(12.5), a, a + D(12.5))
            ]
            q.loft("Primary" if i % 2 else "Secondary", ringf, rings)
            p = LENS + Vector((math.cos(a) * 3.73, s * (DEEP / 2 + 0.2), math.sin(a) * 3.73))
            q.bolt(frame(p, X, Z) if s < 0 else frame(p, (-1, 0, 0), Z), 0, 0, 0, 0.17, "Detail" if i % 2 else "Secondary")
        ring_at("Detail", DEEP / 2 - 0.1, 0.35, GLASS - 0.12, GLASS + 0.22)
        step_ring(q, "Void", *sorted((s * 0.95, s * 1.25)), 2.35, GLASS - 0.08)
        line_ring(q, "Detail", s * 1.27, 2.35, 2.55)
        step_ring(q, "Void", *sorted((s * 0.55, s * 0.83)), 1.5, 2.22)
        line_ring(q, "Hardware", s * 0.85, 1.5, 1.68)
        # iris blades around a dark hole
        for i in range(8):
            a = TAU * i / 8
            f = face(LENS + yv(s * (0.3 + 0.012 * i)), (-s, 0, 0), Z, (0, s, 0))
            P = lambda r, t: (math.cos(a + t) * r, math.sin(a + t) * r)
            q.slab("Hardware" if i % 2 else "Secondary", f, [P(0.55, 0.35), P(1.45, -0.28), P(1.45, 0.45), P(0.62, 1.0)], 0.1, 0.025)
        spun(q, "Void", LENS + yv(s * 0.2), LENS + yv(s * 0.62), [(0, 0.66), (0.45, 0.56), (0.8, 0.36), (1, 0.08)], 12)
        # two glints on the glass, so it reads as glass and not as a hole
        for r, a0, a1, y in ((2.68, 105, 160, 1.26), (1.85, 300, 335, 0.85)):
            pts = [LENS + Vector((math.cos(D(a)) * r, s * y, math.sin(D(a)) * r)) for a in range(a0, a1 + 1, 7)]
            pipe(q, "Detail", pts, lambda t: 0.03 + 0.07 * math.sin(math.pi * t), 3, 1)


def hood(q):
    """A faceted rain and glare hood over each face of the lens, two lifting eyes on the housing and stenciled range marks."""
    ringf = frame(tuple(LENS), X, Z)  # local z = -y, angles from +x toward +z
    D = math.radians
    for s in (-1, 1):
        for i in range(3):
            a0 = D(33 + 39 * i)
            z0, z1 = sorted((-s * (DEEP / 2 - 0.2), -s * (DEEP / 2 + 1.6 + 0.25 * (i == 1))))
            arc(q, "Primary", ringf, 3.5, 3.95, a0, a0 + D(36), z0, z1, 0.14, 2)
            am = a0 + D(18)
            e = Vector((math.cos(am), 0, math.sin(am)))
            f = face(LENS + e * 3.93 + yv(s * (DEEP / 2 + 0.4)), yv(1).cross(e), yv(1), e)
            q.slab("Secondary", f, box(-0.6, -0.55, 0.6, 0.55, 0.18), 0.16, 0.06)
            for x in (-0.3, 0.3):
                flush(q, f, x, 0, 0.16, 0.14)
        for i in range(7):  # range ticks under the glass
            a = D(228 + 14 * i)
            e = Vector((math.cos(a), 0, math.sin(a)))
            f = face(LENS + e * 3.72 + yv(s * (DEEP / 2 + 0.2)), yv(s).cross(e) * 1, e, yv(s))
            q.slab("Accent", f, box(-0.08, -0.22 - 0.1 * (i % 3 == 0), 0.08, 0.22), 0.08, 0.02)
    for a in (58, 122):
        e = Vector((math.cos(D(a)), 0, math.sin(D(a))))
        eye(q, LENS + e * 4.1, e, 0.8, (1, 0, 0) if abs(e.x) < 0.9 else (0, 0, 1))


def yoke(q):
    """The fork that holds the lens: two faceted arms from the drum to a bolted pivot on each side."""
    top = FOOT[2]
    for s in (-1, 1):
        arm = [(1.6, top + 1.2), (3.0, top + 1.2), (4.95, -0.9), (4.95, 1.55), (4.05, 1.55), (4.05, -0.6), (2.6, -2.95), (1.6, -2.95)]
        q.loft("Secondary", FLAT, [[(s * x, y, z) for x, z in arm] for y in (-0.55, 0.55)])
        p = Vector((s * 4.55, 0, LENS.z))
        spun(q, "Hardware", p, p + Vector((s * 0.75, 0, 0)), [(0, 1.15), (0.5, 1.15), (0.7, 0.95), (1, 0.9)], 20)
        spun(q, "Primary", p + Vector((s * 0.7, 0, 0)), p + Vector((s * 1.0, 0, 0)), [(0, 0.7), (0.7, 0.7), (1, 0.5)], 8)
        for i in range(6):
            a = TAU * i / 6
            c = p + Vector((s * 0.74, math.cos(a) * 0.82, math.sin(a) * 0.82))
            spun(q, "Detail", c, c + Vector((s * 0.16, 0, 0)), [(0, 0.15), (1, 0.11)], 6)


def foot(q):
    lo, mid, hi = FOOT[1], -5.95, FOOT[2]
    w = FOOT[0]
    q.slab("Secondary", frame((0, 0, lo), X, Y), box(-w, -w, w, w, 1.9), mid - lo, 0.14)
    q.slab("Primary", frame((0, 0, mid - 0.04), X, Y), box(-w + 0.3, -w + 0.3, w - 0.3, w - 0.3, 1.7), hi - mid, 0.2)
    for i in range(4):
        e = Vector((math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0))
        f = face(e * (w - 0.02) + Vector((0, 0, (lo + mid) / 2)), Vector(Z).cross(e), Z, e)
        q.slab("Hardware", f, box(-2.9, -0.4, 2.9, 0.4, 0.2), 0.08, 0.02)
        for j in range(7):
            flush(q, f, -2.4 + 0.8 * j, 0, 0.08, 0.17)
        d = Vector((math.cos(TAU * i / 4 + TAU / 8), math.sin(TAU * i / 4 + TAU / 8), 0))
        c = d * 5.4 + Vector((0, 0, hi - 0.05))
        bands(q, "Secondary", c, Z, [(0, 0.66), (0.16, 0.66), (0.22, 0.55), (0.22, 0.01)], 8)
        flush(q, frame(c, X, Y), 0, 0, 0.22, 0.34)
    for t in (-1, 1):
        eye(q, (0, t * 4.45, hi), Z, 0.85, (1, 0, 0))
        for x in (-2.0, 2.0):  # quick latches that hold the deck plate down
            latch(q, face((x, t * (w - 0.3), -5.65), (-t, 0, 0), Z, (0, t, 0)), 0.6)


def drum(q):
    top = FOOT[2]
    bands(q, "Hardware", (0, 0, top - 0.1), Z, [(0, 2.3), (-3.0 - top + 0.1, 2.2)], 12)
    for i in range(5):  # cooling fins
        z = top + 0.12 + 0.38 * i
        bands(q, "Detail", (0, 0, z), Z, [(0, 2.3), (0.03, 2.95), (0.14, 2.95), (0.17, 2.3)], 12)
    bands(q, "Secondary", (0, 0, -3.5), Z, [(0, 2.6), (0.25, 2.9), (0.5, 2.4), (0.5, 0.01)], 16)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e = Vector((math.cos(a), math.sin(a), 0))
        f = face(e * 2.95 + Vector((0, 0, -4.25)), Vector(Z).cross(e), Z, e)
        q.slab("Primary", f, box(-0.6, -0.95, 0.6, 0.95, 0.22), 0.24, 0.08)
        for y in (-0.55, 0.55):
            flush(q, f, 0, y, 0.24, 0.17)
    for s in (-1, 1):
        for t in (-1, 1):
            braid(
                q,
                [
                    Vector((s * 1.2, t * 2.5, -4.9)),
                    Vector((s * 1.9, t * 3.2, -3.7)),
                    Vector((s * 1.6, t * 2.3, -2.5)),
                    Vector((s * 1.5, t * 1.4, -2.15)),
                ],
                0.2,
                "Primary",
                "Hardware",
            )
    q.slab("Primary", frame((0, 0, -3.35), X, Y), box(-1.9, -1.25, 1.9, 1.25, 0.4), 0.55, 0.12)


def piston(q, a, b, r):
    """A cylinder with a gland nut, and a thinner rod with an eye (`piston` of the kit) with fewer sides."""
    a, b = Vector(a), Vector(b)
    m = a.lerp(b, 0.55)
    spun(q, "Hardware", a, m, [(0, r * 0.75), (0.08, r), (0.82, r * 0.92), (0.86, r * 1.14), (1, r * 1.05)], 10)
    spun(q, "Detail", m, b, [(0, r * 0.5), (0.86, r * 0.5), (0.9, r * 0.85), (1, r * 0.7)], 8)


def extras(q):
    """On each side a piston that pulls its shell shut, with a thinner guide ram in front of it."""
    for s in (-1, 1):
        piston(q, (s * 2.2, -2.3, -4.7), (s * 4.3, -2.2, -2.1), 0.45)
        way = Vector((s, 0, 1)).normalized()
        spun(q, "Detail", Vector((s * 2.0, -2.3, -4.9)), Vector((s * 2.0, -2.3, -4.9)) + way * 0.7, [(0, 0.38), (1, 0.36)], 6)
        spun(q, "Hardware", (s * 4.3, -2.75, -2.1), (s * 4.3, -1.65, -2.1), [(0, 0.34), (0.2, 0.46), (0.8, 0.46), (1, 0.34)], 10)
        piston(q, (s * 2.2, 2.3, -4.7), (s * 4.3, 2.2, -2.1), 0.3)


def build():
    b = Remake("MilitaryCloak", (14, 14, 14), PAINTS, MESHES)
    global KEPT
    KEPT = p = lean(b)
    p.bolt = lambda place, x, y, z, r=0.34, channel="Detail": nut(p, place, x, y, z, r, channel)
    flat_marks(p)
    b.shine = dict(LOOK, Void=(0.9, 0.12))
    for k in range(len(SLATS)):
        one_slat(p, k, p)
    rails(p)
    lens(p)
    hood(p)
    yoke(p)
    foot(p)
    drum(p)
    extras(p)
    return b
