"""RiotCloak: the cloaking outline as police riot kit: two shells of black and white riot shield slats with hinged guards, barred
view ports, hazard edges and tube ram bars, half closed around a dark lens behind a wire guard."""

from kit.remake import *  # noqa: F403
from parts.JunkCloak import lean
from kit.tier_military import stencil
from kit.tier_riot import *  # noqa: F403

# after the others: `shell` here is the outline's, not the kit's armor
from kit.cloak import DEEP, FOOT, GLASS, LENS, RAILS, RING, SLATS, shell, slat

GRADE = "Riot"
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
SKIN, THICK = -0.2, 0.46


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
    # far fewer steps than the preview: a slat bends so little that nobody sees it
    nu = 2 if u1 - u0 > 0.7 and nu > 1 else 1
    nv = 1 if nv <= 2 else max(2, round(nv * 0.4))
    cut = nv > 1 and u1 - u0 > 0.5 and c >= 0.05  # only the big plates that show get cut edges
    du, dv = min(0.025, (u1 - u0) * 0.2) if cut else 0.0, min(0.008, (v1 - v0) * 0.2)
    vs = [v0] + [v0 + dv + (v1 - v0 - 2 * dv) * i / nv for i in range(nv + 1)] + [v1]
    if not cut:
        vs = [v0 + (v1 - v0) * i / nv for i in range(nv + 1)]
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


def hazard(q, k, u0, u1, v0, v1, n, lift):
    """A slanted black and yellow warning band."""
    w = (u1 - u0) / (n * 2 + 0.6)
    sheet(q, "Accent", k, u0, u1, v0, v1, lift - 0.12, lift, 6, 1, c=0.02)
    for i in range(n):
        a = u0 + w * (2 * i + 0.3)
        sheet(q, "Primary", k, a, a + w, v0 + 0.002, v1 - 0.002, lift - 0.08, lift + 0.05, 1, 1, w * 0.6, 0.015)


def nut(part, place, x, y, z, r=0.34, channel="Detail"):
    """A bolt head in ten triangles: six corners at its foot, three on top, and no bottom: nobody sees that."""
    m, bm = place @ Matrix.Translation((x, y, z)), part.mesh[channel]

    def ring(n, k, h, turn):
        return [bm.verts.new(m @ Vector((math.cos(TAU * i / n + turn) * r * k, math.sin(TAU * i / n + turn) * r * k, h * r))) for i in range(n)]

    low, high = ring(6, 1.3, 0, 0), ring(3, 1.0, 0.95, TAU / 12)
    for i in range(3):
        a, b, c = low[2 * i], low[2 * i + 1], low[(2 * i + 2) % 6]
        bm.faces.new((a, b, high[i]))
        bm.faces.new((b, c, high[i]))
        bm.faces.new((c, high[(i + 1) % 3], high[i]))
    bm.faces.new(high)


def hexbolt(q, f, r=0.17):
    """A hexagon head, wide at its foot."""
    q.bolt(f, 0, 0, 0, r, "Detail")


def port(q, k, u0, u1, v0, v1):
    """A barred view port: a dark frame, glass, and upright guard bars."""
    sheet(q, "Hardware", k, u0, u1, v0, v1, -0.1, 0.14, 4, 4, c=0.02)
    sheet(q, "Void", k, u0 + 0.07, u1 - 0.07, v0 + 0.02, v1 - 0.02, 0.0, 0.17, 4, 3, c=0.02)
    for i in range(4):
        u = u0 + 0.14 + (u1 - u0 - 0.28) * i / 3
        pipe(KEPT, "Detail", [at(k, u, v0 + 0.006, 0.12), at(k, u, (v0 + v1) / 2, 0.29), at(k, u, v1 - 0.006, 0.12)], 0.11, 4, 1)
    for u in (u0 + 0.05, u1 - 0.05):
        hexbolt(q, on(k, u, v1 - 0.012, 0.14), 0.13)


def guard(q, k, u0, u1, v0, v1, ch):
    """A hinged shield plate over the lower half of a slat: cut corners, a raised band, hinge knuckles at the top."""
    sheet(q, "Hardware", k, u0, u1, v0, v1, -0.05, 0.1, 5, 4, c=0.02)
    sheet(q, ch, k, u0 + 0.05, u1 - 0.05, v0 + 0.014, v1 - 0.014, 0.0, 0.24, 5, 4)
    sheet(q, "Hardware", k, u0 + 0.1, u1 - 0.1, v0 + 0.035, v0 + 0.085, 0.1, 0.29, 4, 1, c=0.03)
    mark = random.Random(k * 7 + int(v1 * 100))
    for _ in range(2):
        u, v = mark.uniform(u0 + 0.22, u1 - 0.32), mark.uniform(v0 + 0.14, v1 - 0.08)
        pipe(q, "Detail", [at(k, u, v, 0.23), at(k, u + 0.06, v + 0.022, 0.28), at(k, u + 0.12, v + 0.04, 0.23)], 0.045, 3, 1)
    for u in (u0 + 0.14, u1 - 0.14):
        for v in (v0 + 0.11, v1 - 0.045):
            hexbolt(q, on(k, u, v, 0.24), 0.15)
    for u in (u0 + 0.24, u1 - 0.24):
        a, b = at(k, u - 0.11, v1 + 0.006, 0.13), at(k, u + 0.11, v1 + 0.006, 0.13)
        for i, ch2 in ((0, "Detail"), (2, "Detail")):
            spun(q, ch2, a.lerp(b, i / 3 + 0.02), a.lerp(b, (i + 1) / 3 - 0.02), [(0, 0.19), (1, 0.19)], 6)
        spun(q, "Hardware", a.lerp(b, 0.3), a.lerp(b, 0.7), [(0, 0.12), (1, 0.12)], 5)
        tab = on(k, u, v1 + 0.04, 0.02)
        q.loft("Hardware", tab, [[(x, y, z) for x, y in ((-0.34, -0.34), (0.34, -0.34), (0.34, 0.14), (-0.34, 0.14))] for z in (0.0, 0.14)])
        hexbolt(q, on(k, u, v1 + 0.04, 0.16), 0.12)


def one_slat(q, k, keep):
    front = k % 4
    white = front != 2
    ch, other = ("Secondary", "Primary") if white else ("Primary", "Secondary")
    sheet(q, ch, k, 0, 1, 0, 1, -THICK, 0.0, 6, 11, c=0.1)
    # black rubber lips along the long edges and the top
    for u0, u1 in ((0.0, 0.07), (0.93, 1.0)):
        sheet(q, "Hardware", k, u0, u1, 0.0, 1.0, -0.14, 0.1, 1, 8)
    sheet(q, "Hardware", k, 0.07, 0.93, 0.955, 1.0, -0.14, 0.12, 6, 1)
    for v in (0.25, 0.54, 0.83):
        hexbolt(q, on(k, 0.115 if front > 1 else 0.885, v, 0.0), 0.15)
    hazard(q, k, 0.07, 0.93, 0.025, 0.11, 4, 0.11)
    sheet(q, "Hardware", k, 0.07, 0.93, 0.11, 0.135, -0.05, 0.13, 5, 1, c=0.02)
    if front in (1, 2):
        port(q, k, 0.17, 0.83, 0.6, 0.83)
        guard(q, k, 0.17, 0.83, 0.18, 0.49, other)
    elif front == 3:  # the slat at the slit: a yellow grab strip, a number
        stencil(keep, on(k, 0.52, 0.6, 0.02), "17" if k < 4 else "04", 1.25, 0.0, "Primary")
        sheet(KEPT, "Hardware", k, 0.18, 0.84, 0.76, 0.84, -0.05, 0.14, 4, 2)
        for u in (0.3, 0.51, 0.72):
            sheet(KEPT, "Accent", k, u - 0.06, u + 0.06, 0.775, 0.825, 0.0, 0.2, 1, 1, c=0.02)
        guard(q, k, 0.17, 0.83, 0.18, 0.44, "Primary")
    else:  # the rear slat: pressed stiffening ribs
        guard(q, k, 0.17, 0.83, 0.18, 0.5, "Primary")
        for v in (0.6, 0.69, 0.78):
            sheet(q, "Hardware", k, 0.2, 0.8, v, v + 0.045, -0.05, 0.14, 4, 1)
            for u in (0.25, 0.75):
                hexbolt(q, on(k, u, v + 0.022, 0.14), 0.11)
    # inside: cross ribs, a spine and their bolts
    for v in (0.16, 0.84):
        sheet(q, "Hardware", k, 0.06, 0.94, v, v + 0.05, -THICK - 0.22, -THICK + 0.05, 1, 1)
    sheet(q, "Primary", k, 0.42, 0.58, 0.04, 0.94, -THICK - 0.14, -THICK + 0.05, 2, 6)


def braid(q, pts, r, c1, ch):
    """A hose with a fitting on both ends (`braid` of the kit) with far fewer triangles."""
    P = pipe(q, ch, pts, r, 5, 2)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        spun(q, c1, a, a + (b - a).normalized() * r * 2.2, [(0, r * 1.7), (1, r * 1.7)], 6)


def rambar(q, pts, r, bands):
    """The grade's tube ram bar (`rambar` of the kit) with far fewer sides, and four warning sleeves instead of six."""
    P = [Vector(v) for v in pts]
    pipe(q, "Hardware", P, r, 12, 1)
    for i in range(1, len(P) - 1):
        d = (P[i + 1] - P[i - 1]).normalized()
        spun(q, "Hardware", P[i] - d * r, P[i] + d * r, [(0, r * 1.2), (1, r * 1.2)], 12)
    for i in bands:
        a, d = P[i], P[i + 1] - P[i]
        for k in range(4):
            spun(q, "Primary" if k % 2 else "Accent", a + d * (0.2 + 0.15 * k), a + d * (0.35 + 0.15 * k), [(0, r * 1.22), (1, r * 1.22)], 10)


def rails(q):
    """The two curved rails inside each shell, the roller block of each slat on them, and the posts that hold them up."""
    for side in (1, -1):
        for z in RAILS:
            pts = [shell(side, d, z, -1.22) for d in range(-56, 57, 16)]
            pipe(q, "Detail", pts, 0.24, 5, 1)
            for d, p in ((-56, pts[0]), (56, pts[-1])):
                way = (pts[0] - pts[1] if d < 0 else pts[-1] - pts[-2]).normalized()
                spun(q, "Accent", p - way * 0.1, p + way * 0.35, [(0, 0.36), (1, 0.24)], 6)
        # posts from the foot to the lower rail, a brace up to the upper one
        for d in (-38, 38):
            low, high = shell(side, d, RAILS[0], -1.22), shell(side, d, RAILS[1], -1.3)
            foot = Vector((side * 3.6 * math.cos(math.radians(d)), 4.0 * math.sin(math.radians(d)), FOOT[2] - 0.1))
            pipe(q, "Hardware", [foot, low], 0.36, 6, 1)
            spun(q, "Detail", foot, foot + Vector((0, 0, 0.35)), [(0, 0.66), (0.6, 0.66), (1, 0.45)], 12)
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
            spun(q, "Accent", p - t * 0.8, p + t * 0.8, [(0, 0.36), (1, 0.36)], 6)


def hoop(q, ch, y0, y1, r0, r1, c, sides, axis):
    """A ring of the lens with square edges and fewer sides than the preview's, so that the thinning can leave it alone."""
    prof = ((y0, r0), (y0, r1), (y1, r1), (y1, r0))
    rings = [[(math.cos(TAU * i / 16) * r, y, math.sin(TAU * i / 16) * r) for i in range(16)] for y, r in prof]
    q.loft(ch, axis, rings, False)


def line_ring(q, ch, y, r0, r1):
    """A thin flat ring on the glass, seen from one side only."""
    rings = [[LENS + Vector((math.cos(TAU * i / 16) * r, y, math.sin(TAU * i / 16) * r)) for i in range(16)] for r in (r0, r1)]
    if y < 0:
        rings.reverse()
    bm = q.mesh[ch]
    low, high = ([bm.verts.new(p) for p in ring] for ring in rings)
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
            q.loft("Accent" if i % 2 else "Secondary", ringf, rings)
            if i % 2 == 0:
                continue
            p = LENS + Vector((math.cos(a) * 3.73, s * (DEEP / 2 + 0.2), math.sin(a) * 3.73))
            q.bolt(frame(p, X, (0, 0, s)) if s < 0 else frame(p, (-1, 0, 0), Z), 0, 0, 0, 0.17, "Detail")
        ring_at("Detail", DEEP / 2 - 0.1, 0.35, GLASS - 0.12, GLASS + 0.22)
        ring_at("Void", 0.95, 0.3, 2.35, GLASS - 0.08)
        line_ring(q, "Detail", s * 1.0, 2.2, 2.4)
        ring_at("Void", 0.55, 0.28, 1.5, 2.22)
        line_ring(q, "Hardware", s * 0.6, 1.36, 1.55)
        # iris blades around a dark hole
        for i in range(8):
            a = TAU * i / 8
            f = face(LENS + yv(s * (0.3 + 0.012 * i)), (-s, 0, 0), Z, (0, s, 0))
            P = lambda r, t: (math.cos(a + t) * r, math.sin(a + t) * r)
            q.slab("Hardware" if i % 2 else "Primary", f, [P(0.55, 0.35), P(1.45, -0.28), P(1.45, 0.45), P(0.62, 1.0)], 0.1, 0.025)
        spun(q, "Void", LENS + yv(s * 0.2), LENS + yv(s * 0.62), [(0, 0.66), (0.45, 0.56), (0.8, 0.36), (1, 0.08)], 12)
        # two glints on the glass, so it reads as glass and not as a hole
        for r, a0, a1, y in ((2.68, 105, 160, 1.26), (1.85, 300, 335, 0.85)):
            pts = [LENS + Vector((math.cos(D(a)) * r, s * y, math.sin(D(a)) * r)) for a in range(a0, a1 + 1, 7)]
            pipe(q, "Detail", pts, lambda t: 0.03 + 0.07 * math.sin(math.pi * t), 3, 1)


def wire_guard(q):
    """A round wire guard on standoffs before and behind the lens."""
    for s in (-1, 1):
        y = s * 2.35
        P = lambda x, z: LENS + Vector((x, y, z))
        R = 3.0
        KEPT.loop("Hardware", [P(math.cos(TAU * i / 20) * R, math.sin(TAU * i / 20) * R) for i in range(20)], 0.17, 4)
        for d in (-1.25, 1.25):
            h = math.sqrt(R * R - d * d)
            pipe(KEPT, "Detail", [P(d, -h), P(d, h)], 0.1, 4, 1)
            pipe(KEPT, "Detail", [P(-h, d) + yv(s * 0.08), P(h, d) + yv(s * 0.08)], 0.1, 4, 1)
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            x, z = math.cos(a) * R, math.sin(a) * R
            far = P(x * 1.17, z * 1.17) - yv(s * 0.75)
            pipe(q, "Hardware", [P(x, z), far], 0.19, 6, 1)
            spun(q, "Accent", P(x, z) - yv(0.2), P(x, z) + yv(0.2), [(0, 0.3), (1, 0.3)], 8)


def yoke(q):
    """The fork that holds the lens: two arms from the drum to a bolted pivot on each side."""
    top = FOOT[2]
    for s in (-1, 1):
        arm = [(1.6, top + 1.2), (3.0, top + 1.2), (4.95, -0.9), (4.95, 1.55), (4.05, 1.55), (4.05, -0.6), (2.6, -2.95), (1.6, -2.95)]
        rings = [[(s * x, y, z) for x, z in (arm if s > 0 else arm)] for y in (-0.55, 0.55)]
        q.loft("Secondary", FLAT, rings)
        p = Vector((s * 4.55, 0, LENS.z))
        spun(q, "Hardware", p, p + Vector((s * 0.75, 0, 0)), [(0, 1.15), (0.5, 1.15), (0.7, 0.95), (1, 0.9)], 20)
        spun(q, "Accent", p + Vector((s * 0.7, 0, 0)), p + Vector((s * 1.0, 0, 0)), [(0, 0.62), (0.7, 0.62), (1, 0.45)], 6)
        boltring(q, p + Vector((s * 0.76, 0, 0)), Y, Z, 0.78, 6, 0.13)


def foot(q):
    lo, mid, hi = FOOT[1], -5.95, FOOT[2]
    w = FOOT[0]
    q.slab("Hardware", frame((0, 0, lo), X, Y), box(-w, -w, w, w, 1.9), mid - lo, 0.14)
    q.slab("Primary", frame((0, 0, mid - 0.04), X, Y), box(-w + 0.3, -w + 0.3, w - 0.3, w - 0.3, 1.7), hi - mid, 0.2)
    for i in range(4):
        e = Vector((math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0))
        f = face(e * (w - 0.02) + Vector((0, 0, (lo + mid) / 2)), Vector(Z).cross(e), Z, e)
        bars(q, f, 6.0, mid - lo - 0.14, 7)
        for s in (-1, 1):
            q.bolt(f, s * 3.2, 0, 0.0, 0.2, "Detail")
        d = Vector((math.cos(TAU * i / 4 + TAU / 8), math.sin(TAU * i / 4 + TAU / 8), 0))
        c = d * 5.4 + Vector((0, 0, hi - 0.05))
        spun(q, "Secondary", c, c + Vector((0, 0, 0.22)), [(0, 0.66), (0.7, 0.66), (1, 0.55)], 8)
        q.bolt(frame(c, X, Y), 0, 0, 0.2, 0.34, "Detail")


def bars(q, f, w, h, n):
    """The slanted warning stripes of the foot (`stripes` of the kit) as flat bars without cut edges."""
    q.slab("Accent", f, box(-w / 2, -h / 2, w / 2, h / 2), 0.1, 0.02)
    s, k = w / n, h * 0.6
    for i in range(n):
        x = -w / 2 + s * i
        x1 = min(x + s * 0.5, w / 2)
        shape = [
            (max(x - k / 2, -w / 2), -h / 2),
            (max(x1 - k / 2, -w / 2 + 0.02), -h / 2),
            (min(x1 + k / 2, w / 2), h / 2),
            (min(x + k / 2, w / 2 - 0.02), h / 2),
        ]
        q.loft("Primary", f, [[(a, b, z) for a, b in shape] for z in (0.08, 0.14)])


def drum(q):
    top = FOOT[2]
    spun(q, "Hardware", (0, 0, top - 0.1), (0, 0, -3.0), [(0, 2.55), (1, 2.3)], 16)
    spun(q, "Secondary", (0, 0, top), (0, 0, top + 0.5), [(0, 3.0), (0.7, 3.0), (1, 2.6)], 20)
    spun(q, "Primary", (0, 0, -3.75), (0, 0, -3.05), [(0, 2.5), (0.2, 2.8), (0.8, 2.8), (1, 2.35)], 20)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e = Vector((math.cos(a), math.sin(a), 0))
        f = face(e * 2.42 + Vector((0, 0, -4.3)), Vector(Z).cross(e), Z, e)
        q.slab("Primary" if i % 2 else "Accent", f, box(-0.55, -0.5, 0.55, 0.5, 0.18), 0.2, 0.06)
        q.bolt(f, 0, 0, 0.2, 0.2, "Detail")
    for s in (-1, 1):  # the lens cradle: a saddle under the housing, and cables from it
        for t in (-1, 1):
            braid(
                q,
                [
                    Vector((s * 1.2, t * 2.25, -4.9)),
                    Vector((s * 1.9, t * 3.0, -3.7)),
                    Vector((s * 1.6, t * 2.2, -2.5)),
                    Vector((s * 1.5, t * 1.4, -2.15)),
                ],
                0.2,
                "Accent",
                "Hardware",
            )
    q.slab("Primary", frame((0, 0, -3.35), X, Y), box(-1.9, -1.25, 1.9, 1.25, 0.4), 0.55, 0.12)


def extras(q):
    """What only this grade has: tube ram bars before the slit, front and back, and a piston on each side that pulls a shell shut."""
    for s in (-1, 1):
        for t in (-1, 1):
            pts = [(s * 2.5, t * 4.3, -5.9), (s * 2.9, t * 6.25, -4.6), (s * 3.0, t * 6.6, -2.3)]
            rambar(q, pts + [tuple(shell(s, t * 57, -1.8, -0.5))], 0.32, (1,))
            clampblock(q, (s * 2.97, t * 6.47, -3.2), (0, t * 0.15, 1), 0.32)
            spun(q, "Detail", (s * 2.5, t * 4.3, -6.0), (s * 2.5, t * 4.3, -5.2), [(0, 0.6), (0.5, 0.6), (1, 0.4)], 12)
        a, b = Vector((s * 2.2, -2.3, -4.7)), Vector((s * 4.3, -2.2, -2.1))
        m = a.lerp(b, 0.55)
        spun(q, "Hardware", a, m, [(0, 0.45), (0.82, 0.42), (0.86, 0.52), (1, 0.45)], 10)
        spun(q, "Detail", m, b, [(0, 0.23), (1, 0.23)], 10)
        fitting(q, (s * 2.0, -2.3, -4.9), (s, 0, 1), 0.22, "Detail")
        spun(q, "Hardware", (s * 4.3, -2.75, -2.1), (s * 4.3, -1.65, -2.1), [(0, 0.34), (0.2, 0.46), (0.8, 0.46), (1, 0.34)], 12)


def build():
    b = Remake("RiotCloak", (14, 14, 14), PAINTS, MESHES)
    global KEPT
    KEPT = p = lean(b)
    p.bolt = lambda place, x, y, z, r=0.34, channel="Detail": nut(p, place, x, y, z, r, channel)
    b.shine = dict(LOOK, Void=(0.9, 0.12))
    for k in range(len(SLATS)):
        one_slat(p, k, p)
    rails(p)
    lens(p)
    wire_guard(p)
    yoke(p)
    foot(p)
    drum(p)
    extras(p)
    return b
