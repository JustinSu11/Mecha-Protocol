"""SiegeCloak: the cloaking outline as siege armor: two shells of thick stepped iron slabs in layers, banded, keyed together and set
with huge oxblood rivets, on buttresses and shock absorbers, half closed around a dark lens under a slab brow."""

from kit.remake import *  # noqa: F403
from parts.JunkCloak import lean
from kit.tier_siege import *  # noqa: F403

# after the others: `shell` here is the outline's, not the kit's armor
from kit.cloak import DEEP, FOOT, GLASS, LENS, RAILS, RING, SLATS, shell, slat

GRADE = "Siege"
PAINTS = dict(PAINT, Void="#14283c")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 14000
# how far the base slab of a slat lies inside the shared surface, and how thick the whole slat is
SKIN, THICK = -0.43, 0.7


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
    cut = u1 - u0 > 0.4 and c >= 0.05  # only the big plates that show get cut edges
    du, dv = min(0.025, (u1 - u0) * 0.2) if cut else 0.0, min(0.01, (v1 - v0) * 0.2)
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


def head(part, m, r, channel, n=6):
    """A heavy bolt head on the frame m, which grows outwards: straight sides, a cut edge and a flat top, and no bottom. The small
    ones have no cut edge: nobody sees it."""
    bm = part.mesh[channel]
    shape = ((1.04, -0.05), (1.0, 0.6), (0.66, 0.92)) if r >= 0.26 else ((1.08, -0.05), (0.92, 0.85))
    rings = [[bm.verts.new(m @ Vector((math.cos(TAU * i / n) * r * k, math.sin(TAU * i / n) * r * k, h * r))) for i in range(n)] for k, h in shape]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[-1])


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


def bigrivet(q, at, out, r=0.36, ch="Accent"):
    """The grade's huge rivet (`hugerivet` of the kit) as a clean head: eight sides and a dark washer on the biggest ones."""
    at, n = Vector(at), Vector(out).normalized()
    if r >= 0.5:
        bands(q, "Hardware", at - n * 0.05, n, [(0, r * 1.36), (r * 0.3, r * 1.25), (r * 0.3, r * 0.9)], 8)
    u = n.orthogonal().normalized()
    head(q, frame(at, u, n.cross(u)), r, ch, 8 if r >= 0.34 else 6)


def rivet(q, f, r=0.29):
    """The grade's huge oxblood rivet on a frame of a slat."""
    head(q, f, r * 1.12, "Accent")


def band(q, ch, k, z, half, lo, hi):
    """A strap across slat k at one height, so the straps of all slats run on as one thick band."""
    side, a, b, out, low, high = SLATS[k]
    rings = []
    for i in range(4):
        u = i / 3
        deg = a + (b - a) * (u if side > 0 else 1 - u)
        top = high - 1.7 * max(0.0, (abs(deg) - 25) / 37) ** 1.5
        P = lambda dz, lift: tuple(at(k, u, (z + dz - low) / (top - low), lift))
        rings.append([P(-half, lo), P(-half, hi - 0.09), P(-half + 0.09, hi), P(half - 0.09, hi), P(half, hi - 0.09), P(half, lo)])
    q.loft(ch, FLAT, rings)


def keyed(q, fr, w, h, d, ch="Secondary"):
    """A keyed block that locks two bands together (`keyblock` of the kit): a dovetail with one rivet."""
    outline = [(-0.5, -0.5), (-0.18, -0.3), (0.18, -0.3), (0.5, -0.5), (0.5, 0.5), (0.18, 0.3), (-0.18, 0.3), (-0.5, 0.5)]
    low = [(x * w, y * h, 0) for x, y in outline]
    mid = [(x, y, d - 0.07) for x, y, _ in low]
    top = [(x * (1 - 0.14 / w), y * (1 - 0.14 / h), d) for x, y, _ in low]
    bm = q.mesh[ch]
    rings = [[bm.verts.new(fr @ Vector(v)) for v in ring] for ring in (low, mid, top)]
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    bm.faces.new(rings[-1])
    head(q, fr @ Matrix.Translation((0, 0, d)), h * 0.24, "Detail")


def scars(q, k, u, v, lift, n, seed):
    """The battle marks (`scars` of the kit): a dark gouge with a bright edge, both flat, each one on the slab where it lies."""
    d = random.Random(seed)
    for _ in range(n):
        f = on(k, u + d.uniform(-0.9, 0.9) / 4.5, v + d.uniform(-0.22, 0.22) / 10, lift) @ Matrix.Rotation(d.uniform(0.3, 0.9), 4, "Z")
        L = d.uniform(0.5, 1.2)
        for ch, pts, up in (
            ("Hardware", ((-L / 2, 0), (0, -0.12), (L / 2, 0.02), (0, 0.12)), 0.04),
            ("Detail", ((-L * 0.4, 0.02), (0.05, -0.05), (L * 0.45, 0.04), (0.05, 0.07)), 0.07),
        ):
            q.mesh[ch].faces.new([q.mesh[ch].verts.new(f @ Vector((x, y, up))) for x, y in pts])


def one_slat(q, k, keep):
    front = k % 4
    sheet(q, "Hardware", k, 0.0, 1.0, 0.0, 1.0, -THICK, -0.3, 6, 7, c=0.0)
    # the under slab, then stepped slabs on it
    sheet(q, "Primary", k, 0.0, 1.0, 0.0, 1.0, -0.46, 0.0, 6, 8, c=0.14)
    sheet(q, "Secondary", k, 0.1, 0.9, 0.05, 0.36, -0.05, 0.19, 5, 2, c=0.13)
    sheet(q, "Secondary", k, 0.1, 0.9, 0.56, 0.95, -0.05, 0.19, 5, 5, c=0.13)
    for u in (0.19, 0.81):
        for v in (0.095, 0.315, 0.61, 0.9):
            rivet(keep, on(k, u, v, 0.19))
    # the thick band across the middle, with its thin oxblood line
    band(q, "Primary", k, -0.2, 0.72, -0.05, 0.34)
    band(q, "Accent", k, -0.2, 0.14, 0.2, 0.42)
    if front in (1, 2):
        sheet(q, "Primary", k, 0.27, 0.73, 0.65, 0.86, 0.1, 0.34, 4, 2, c=0.12)
        for i in range(3):
            sheet(q, "Hardware", k, 0.34, 0.66, 0.68 + 0.055 * i, 0.705 + 0.055 * i, 0.25, 0.37, 3, 1, c=0.02)
        sheet(q, "Primary", k, 0.27, 0.73, 0.13, 0.28, 0.1, 0.34, 4, 2, c=0.12)
        for u in (0.37, 0.63):
            rivet(keep, on(k, u, 0.205, 0.34), 0.34)
    elif front == 3:  # at the slit: a heavy edge rib and a cast block
        sheet(q, "Primary", k, 0.8, 1.0, 0.02, 0.98, -0.2, 0.33, 2, 10, c=0.12)
        for v in (0.13, 0.29, 0.66, 0.84):
            rivet(keep, on(k, 0.9, v, 0.33), 0.26)
        f = on(k, 0.45, 0.755, 0.17)
        q.slab("Primary", f, box(-1.0, -0.9, 1.0, 0.9, 0.45), 0.22, 0.1)
        keyed(q, f @ Matrix.Translation((0, 0, 0.1)), 1.5, 0.9, 0.22)
    else:  # the rear slat: a second step
        sheet(q, "Primary", k, 0.24, 0.76, 0.64, 0.88, 0.1, 0.31, 4, 2, c=0.12)
        for u in (0.36, 0.64):
            for v in (0.69, 0.83):
                rivet(keep, on(k, u, v, 0.31), 0.22)
    # battle marks on the outer slabs
    scars(q, k, 0.5, 0.45 if front == 0 else 0.9, 0.19 if front else 0.34, 2, k + 11)
    # a thick lip on the upper end, so the slab's depth shows from far off
    sheet(q, "Primary", k, 0.02, 0.98, 0.952, 1.0, -0.62, 0.24, 6, 1, c=0.09)
    # keyed blocks that lock a slat to the next one
    if front in (1, 3):
        for v in (0.2, 0.74):
            keyed(q, on(k, 0.02 if front == 1 else 0.98, v, 0.05), 1.15, 0.8, 0.26)
    # inside: thick cross ribs, a spine and rivets
    for v in (0.16, 0.82):
        sheet(q, "Primary", k, 0.04, 0.96, v, v + 0.065, -THICK - 0.26, -THICK + 0.05, 4, 1)
    sheet(q, "Secondary", k, 0.41, 0.59, 0.03, 0.95, -THICK - 0.16, -THICK + 0.05, 2, 5)


def rails(q):
    """The two curved rails inside each shell, the roller block of each slat on them, and the posts that hold them up."""
    for side in (1, -1):
        for z in RAILS:
            pts = [shell(side, d, z, -1.22) for d in range(-56, 57, 16)]
            pipe(q, "Detail", pts, 0.24, 5, 1)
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
            spun(q, "Primary", low - Vector((0, 0, 0.42)), low + Vector((0, 0, 0.42)), [(0, 0.45), (1, 0.45)], 6)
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
            spun(q, "Primary", p - t * 0.78, p + t * 0.78, [(0, 0.38), (1, 0.38)], 6)


def hoop(q, ch, y0, y1, r0, r1, c, sides, axis):
    """A ring of the lens with square edges and fewer sides than the preview's, so that the thinning can leave it alone."""
    tube(q, ch, [(y0, r0), (y0, r1), (y1, r1), (y1, r0)], 16, axis)


def line_ring(q, ch, y, r0, r1):
    """A thin flat ring around the lens, seen from one side only."""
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
    D = math.radians
    hoop(q, "Primary", -DEEP / 2, DEEP / 2, GLASS, RING, 0.3, 40, Matrix.Translation(LENS))
    hoop(q, "Secondary", -0.45, 0.45, RING - 0.3, RING + 0.16, 0.14, 40, Matrix.Translation(LENS))
    spun(q, "Hardware", LENS - yv(0.25), LENS + yv(0.25), [(0, GLASS + 0.1), (1, GLASS + 0.1)], 16)
    for s in (-1, 1):
        o = Matrix.Translation(LENS)

        def ring_at(ch, y, deep, r0, r1, c=0.1):
            hoop(q, ch, min(s * y, s * (y + deep)), max(s * y, s * (y + deep)), r0, r1, c, 36, o)

        ring_at("Secondary", DEEP / 2 - 0.1, 0.3, 3.3, 3.95, 0.1)
        line_ring(q, "Accent", s * (DEEP / 2 + 0.26), 3.53, 3.77)
        step_ring(q, "Detail", *sorted((s * (DEEP / 2 - 0.1), s * (DEEP / 2 + 0.25))), GLASS - 0.12, GLASS + 0.22)
        step_ring(q, "Void", *sorted((s * 0.95, s * 1.25)), 2.35, GLASS - 0.08)
        line_ring(q, "Detail", s * 1.27, 2.35, 2.55)
        step_ring(q, "Void", *sorted((s * 0.55, s * 0.83)), 1.5, 2.22)
        line_ring(q, "Hardware", s * 0.85, 1.5, 1.68)
        # iris blades around a dark hole
        for i in range(8):
            a = TAU * i / 8
            f = face(LENS + yv(s * (0.3 + 0.012 * i)), (-s, 0, 0), Z, (0, s, 0))
            P = lambda r, t: (math.cos(a + t) * r, math.sin(a + t) * r)
            blade = q.mesh["Hardware" if i % 2 else "Secondary"]
            blade.faces.new([blade.verts.new(f @ Vector((x, y, 0.1))) for x, y in (P(0.55, 0.35), P(1.45, -0.28), P(1.45, 0.45), P(0.62, 1.0))])
        spun(q, "Void", LENS + yv(s * 0.2), LENS + yv(s * 0.62), [(0, 0.66), (0.45, 0.56), (0.8, 0.36), (1, 0.08)], 12)
        # two glints on the glass, so it reads as glass and not as a hole
        for r, a0, a1, y in ((2.68, 105, 160, 1.26), (1.85, 300, 335, 0.85)):
            pts = [LENS + Vector((math.cos(D(a)) * r, s * y, math.sin(D(a)) * r)) for a in range(a0, a1 + 1, 7)]
            pipe(q, "Detail", pts, lambda t: 0.03 + 0.07 * math.sin(math.pi * t), 3, 1)


def keyband(q, c, axis, r, w, th, n=8, ch="Secondary", turn=0.0, sides=24):
    """A thick band with keyed blocks around it (`keyring` of the kit) without its inner wall, which the lens or the drum fills."""
    c, a = Vector(c), Vector(axis).normalized()
    bands(q, ch, c - a * w / 2, a, [(0, r - th), (0, r - 0.16), (0.16, r), (w - 0.16, r), (w, r - 0.16), (w, r - th)], sides)
    f = along(c, c + a)
    for i in range(n):
        t = TAU * i / n + turn
        e = (f.to_3x3() @ Vector((math.cos(t), math.sin(t), 0))).normalized()
        keyed(q, face(c + e * (r - 0.12), a.cross(e), a, e), min(TAU * r / n * 0.42, 1.25), w * 1.12, 0.42, "Accent")


def armor_ring(q):
    """A thick keyed band around the lens housing, slab brows with visible layers over both faces, and huge rivets."""
    keyband(q, LENS, Y, 4.38, 1.15, 0.45, 8, "Secondary", TAU / 16, 28)
    ringf = frame(tuple(LENS), X, Z)  # local z = -y, angles from +x toward +z
    D = math.radians
    for s in (-1, 1):
        for i in range(3):
            a0 = D(31 + 40 * i)
            for ch, r0, r1, far in (("Primary", 3.5, 4.25, 1.0), ("Secondary", 3.78, 4.42, 0.62)):
                z0, z1 = sorted((-s * (DEEP / 2 - 0.2), -s * (DEEP / 2 + far + 0.2 * (i == 1))))
                arc(q, ch, ringf, r0, r1, a0, a0 + D(37), z0, z1, 0.14, 2)
        for i in range(7):
            a = D(222 + 16 * i)
            p = LENS + Vector((math.cos(a) * 3.62, s * (DEEP / 2 - 0.05), math.sin(a) * 3.62))
            bigrivet(q, p, (0, s, 0), 0.3)


def yoke(q):
    """The fork that holds the lens: two thick riveted arms to a great bolted pivot on each side."""
    top = FOOT[2]
    for s in (-1, 1):
        arm = [(1.5, top + 1.1), (3.0, top + 1.1), (5.1, -0.9), (5.1, 1.6), (3.95, 1.6), (3.95, -0.6), (2.5, -2.9), (1.5, -2.9)]
        q.loft("Primary", FLAT, [[(s * x, y, z) for x, z in arm] for y in (-0.75, 0.75)])
        p = Vector((s * 4.55, 0, LENS.z))
        spun(q, "Hardware", p, p + Vector((s * 0.75, 0, 0)), [(0, 1.35), (0.5, 1.35), (0.7, 1.15), (1, 1.1)], 16)
        bigrivet(q, p + Vector((s * 0.75, 0, 0)), (s, 0, 0), 0.62, "Accent")
        for i in range(6):
            a = TAU * i / 6
            bigrivet(q, p + Vector((s * 0.72, math.cos(a) * 0.96, math.sin(a) * 0.96)), (s, 0, 0), 0.22, "Detail")


def foot(q):
    lo, hi = FOOT[1], FOOT[2]
    w = FOOT[0]
    stack(q, frame((0, 0, lo), X, Y), box(-w, -w, w, w, 1.9), ("Primary", "Secondary"), 0.78, 0.45, 0)
    for i in range(4):
        e = Vector((math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0))
        f = face(e * (w - 0.04) + Vector((0, 0, lo + 0.4)), Vector(Z).cross(e), Z, e)
        q.slab("Accent", f, box(-2.9, -0.13, 2.9, 0.13), 0.09, 0.03)
        for x in (-2.2, 0, 2.2):
            keyed(q, f @ Matrix.Translation((x, 0, 0.0)), 1.15, 0.72, 0.22)
        d = Vector((math.cos(TAU * i / 4 + TAU / 8), math.sin(TAU * i / 4 + TAU / 8), 0))
        bigrivet(q, d * 5.3 + Vector((0, 0, hi - 0.06)), Z, 0.55)


def rib(q, a, b, out, foot, w=0.8):
    """A buttress rib (`buttress` of the kit): a stepped triangle web from a wall, with its ledge and a rivet on each side."""
    a, b, out = Vector(a), Vector(b), Vector(out).normalized()
    u = b - a
    L = u.length
    u.normalize()
    f = frame(a, u, out)
    n = (f.to_3x3() @ Vector((0, 0, 1))).normalized()
    f.translation = a - n * w / 2
    q.slab("Primary", f, [(0, 0), (L, 0), (L, foot * 0.22), (L * 0.45, foot * 0.55), (L * 0.28, foot), (0, foot)], w, 0.14)
    pipe(q, "Secondary", [a + u * L * x + out * foot * y for x, y in ((0, 1.02), (0.28, 1.02), (0.45, 0.57), (1, 0.24))], w * 0.3, 6, 1)
    for s in (-1, 1):
        bigrivet(q, a + u * L * 0.2 + out * foot * 0.42 + n * s * w / 2, n * s, min(0.3, foot * 0.2))


def drum(q):
    top = FOOT[2]
    bands(q, "Hardware", (0, 0, top - 0.1), Z, [(0, 2.6), (-3.0 - top + 0.1, 2.45)], 12)
    keyband(q, (0, 0, -4.35), Z, 2.95, 0.95, 0.55, 8, "Secondary", TAU / 16, 24)
    bands(q, "Primary", (0, 0, -3.6), Z, [(0, 2.7), (0.24, 3.0), (0.6, 2.5), (0.6, 0.01)], 20)
    q.slab("Primary", frame((0, 0, -3.35), X, Y), box(-2.1, -1.45, 2.1, 1.45, 0.4), 0.55, 0.12)
    for s in (-1, 1):  # buttress ribs before and behind the drum
        for x in (-1.55, 1.55):
            rib(q, (x, s * 2.6, top - 0.1), (x, s * 2.6, -2.7), (0, s, 0), 2.4, 0.75)


def shock(q, a, b, R=0.6):
    """A heavy shock absorber (`absorber` of the kit) with far fewer sides: fat sleeve, bright rod, coil spring and two eyes."""
    a, b = Vector(a), Vector(b)
    d = b - a
    spun(q, "Primary", a, a + d * 0.44, [(0, R * 0.7), (0.08, R), (0.85, R), (0.86, R * 1.18), (1, R * 1.18)], 8)
    spun(q, "Detail", a + d * 0.4, b, [(0, R * 0.5), (1, R * 0.5)], 6)
    coil(q, "Accent", a + d * 0.46, a + d * 0.9, R * 0.88, 3.5, R * 0.23, 3, 8)
    spun(q, "Primary", a + d * 0.9, b, [(0, R * 1.18), (0.5, R * 1.18), (1, R * 0.75)], 8)
    for e in (a, b):
        s = d.orthogonal().normalized()
        spun(q, "Hardware", e - s * R * 1.05, e + s * R * 1.05, [(0, R * 0.8), (1, R * 0.8)], 8)
        for k in (-1, 1):
            bigrivet(q, e + s * k * R * 1.05, s * k, R * 0.42, "Detail" if k < 0 else "Accent")


def extras(q):
    """What only this grade has: a shock absorber before and behind each yoke arm, that lets a shell give way and pulls it shut."""
    for s in (-1, 1):
        for t in (-1, 1):
            shock(q, (s * 2.3, t * 1.95, -4.9), (s * 3.9, t * 2.0, -1.7), 0.5)
            spun(q, "Hardware", (s * 3.9, t * 2.0, -1.7), (s * 4.55, t * 1.9, -1.5), [(0, 0.45), (1, 0.45)], 8)


def build():
    b = Remake("SiegeCloak", (14, 14, 14), PAINTS, MESHES)
    global KEPT
    KEPT = p = lean(b)
    p.bolt = lambda place, x, y, z, r=0.34, channel="Detail": head(p, place @ Matrix.Translation((x, y, z)), r, channel)
    b.shine = dict(LOOK, Void=(0.9, 0.12))
    for k in range(len(SLATS)):
        one_slat(p, k, p)
    rails(p)
    lens(p)
    armor_ring(p)
    yoke(p)
    foot(p)
    drum(p)
    extras(p)
    return b
