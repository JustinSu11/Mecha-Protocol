"""Extinction hover pad, "Dead Sky". A sun that burnt out: one round ember ball with bright cracks stands up out of the middle of a
broken disc, the seven curved plates of its charred shell, which float around it with even gaps. A downward turbine under the ball
holds it up. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#4b3d3f",
    Secondary="#50535c",
    Hardware="#1d1b20",
    Detail="#b4b9c1",
    Ivory="#bfb4a4",
    Red="#7a1a0d",
)
MESHES = {
    "Primary.HaloA": [("shell", ("Primary", "Red"))],
    "Secondary.HaloA": [("shell", ("Secondary",))],
    "Glow.HaloA": [("shell", ("Glow",))],
    "Detail.Fan": [("fan", None)],
    "Hardware": [("*", ("Hardware", "Secondary", "Red", "Primary", "Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff9c3c"
PLAIN = 9000

# The dead sun: its middle, its radius and the middles of the crust tiles the cracks run between.
SUN, BALL = Vector((0, 0, 0.1)), 3.75
TILES = 24


def seeds():
    """Even spots over the ball, each pushed a bit aside. The effect of the preview makes the same ones."""
    out = []
    for i in range(TILES):
        z = 1 - 2 * (i + 0.5) / TILES
        a = i * 2.39996 + 0.7 * math.sin(i * 12.9)
        z = max(-0.98, min(0.98, z + 0.13 * math.sin(i * 7.7)))
        r = math.sqrt(1 - z * z)
        out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


SEEDS = seeds()


def bent(n):
    """Bends a direction a little before the nearest tile is looked up, so the cracks wander."""
    wave = Vector((math.sin(6 * n.y + 1), math.sin(7 * n.z + 2), math.sin(8 * n.x + 3)))
    return (n + 0.13 * wave).normalized()


def crack(at):
    """The sun is deep red crust, orange toward the edge of each tile and yellow in the crack between two tiles."""
    steps = [(0.3, 0.008, 0.0), (0.52, 0.035, 0.0), (0.8, 0.1, 0.0), (1.0, 0.3, 0.01), (1.0, 0.95, 0.25)]
    if (Vector(at) - SUN).length < BALL - 0.12:
        return steps, 0.82  # the hot inside, seen where three cracks meet
    n = bent((Vector(at) - SUN).normalized())
    near = sorted(math.acos(max(-1, min(1, n.dot(q)))) for q in SEEDS)[:2]
    way = max(0, 1 - (near[1] - near[0]) / 0.2)
    mottle = 0.09 * noise.noise(Vector(at) * 1.3)
    return steps, way**1.3 + mottle


def seam(at):
    """The broken edges of the shell plates still glow: orange with yellow patches."""
    hot = 0.62 + 0.55 * noise.noise(Vector(at) * 0.6)
    return [(0.5, 0.025, 0.0), (0.95, 0.16, 0.0), (1.0, 0.45, 0.03)], hot


SHADES = {"Glow": lit(GLOW, crack), "Glow.HaloA": lit(GLOW, seam)}

PLATES = 7
INNER, OUTER, GAP = 4.95, 9.85, 1.4


def border(k, r):
    """The angle of the crack between plate k-1 and plate k at radius r: a jagged line both plates follow."""
    k %= PLATES
    jag = 0.55 * noise.noise(Vector((r * 0.7, k * 5.3, 0.5))) + 0.2 * math.sin(r * 2.1 + k * 2)
    return TAU * (k + 0.2) / PLATES + 0.07 * math.sin(k * 4.1) + jag / r


def dome(r):
    """How high the upper face of the disc is at radius r: it curves down to its edge."""
    return -0.75 - 1.0 * max(0, (r - INNER) / (OUTER - INNER)) ** 1.7


def plate(p, k):
    """One of the curved pieces of the broken shell, with glowing broken edges, a steel rim and one crack across it."""
    d = random.Random(20 + k)
    float_ = 0.24 * math.sin(k * 2.7)

    def place(u, r, lift):
        # u runs from one crack to the next, and the gap to the neighbor stays as wide all the way out
        a0 = border(k, r) + GAP / 2 / r
        a1 = border(k + 1, r) - GAP / 2 / r + (TAU if k == PLATES - 1 else 0)
        a = a0 + (a1 - a0) * u
        return Vector((math.cos(a) * r, math.sin(a) * r, dome(r) + lift + float_))

    def inner(u):
        return INNER + 0.3 * noise.noise(Vector((u * 4, k * 3.7, 0)))

    def outer(u):
        return OUTER - 0.55 * max(0, noise.noise(Vector((u * 3.3, k * 2.1, 4))))

    def shell(ch, lift, thick, u0, u1, v0, v1, n, m):
        bm = p.mesh[ch]
        grids = []
        for h in (lift + thick, lift):
            grid = []
            for i in range(n + 1):
                u = u0 + (u1 - u0) * i / n
                lo, hi = inner(u), outer(u)
                grid.append([bm.verts.new(place(u, lo + (hi - lo) * (v0 + (v1 - v0) * j / m), h)) for j in range(m + 1)])
            grids.append(grid)
        top, low = grids
        for i in range(n):
            for j in range(m):
                bm.faces.new((top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]))
                bm.faces.new((low[i][j], low[i + 1][j], low[i + 1][j + 1], low[i][j + 1]))
        edge = (
            [(i, 0) for i in range(n)] + [(n, j) for j in range(m)] + [(i, m) for i in range(n, 0, -1)] + [(0, j) for j in range(m, 0, -1)]
        )
        for e, (i, j) in enumerate(edge):
            i2, j2 = edge[(e + 1) % len(edge)]
            bm.faces.new((top[i][j], top[i2][j2], low[i2][j2], low[i][j]))

    shell("Primary", -0.62, 0.62, 0, 1, 0, 1, 10, 9)
    shell("Red", -0.74, 0.12, 0.06, 0.94, 0.05, 0.95, 6, 5)
    # an armor band of burnt steel around the outer edge, and a raised lip on it
    shell("Secondary", -0.05, 0.26, 0.05, 0.95, 0.7, 0.97, 8, 3)
    shell("Secondary", 0.12, 0.22, 0.07, 0.93, 0.91, 1.0, 8, 1)
    # a second, smaller crust plate further in
    u = d.uniform(0.14, 0.3)
    shell("Primary", -0.02, 0.22, u, u + d.uniform(0.4, 0.55), 0.14, d.uniform(0.46, 0.6), 5, 3)
    for u in (0.18, 0.5, 0.82):
        q = place(u, outer(u) - 0.95, 0.2)
        spun(p, "Hardware", q, q + Vector((0, 0, 0.28)), [(0, 0.27), (0.6, 0.24), (1, 0.1)], 8)
    # the broken edges glow: both sides and the inner edge
    for u in (0.0, 1.0):
        pts = [place(u, inner(u) + (outer(u) - inner(u)) * j / 9, -0.3) for j in range(10)]
        pipe(p, "Glow", pts, lambda t: 0.19 - 0.08 * t, 6, 1)
    pipe(p, "Glow", [place(i / 8, inner(i / 8), -0.12) for i in range(9)], 0.22, 6, 1)
    # one crack runs out from the sun across the plate and forks
    u = d.uniform(0.3, 0.7)
    pts = []
    for j in range(6):
        u = min(0.88, max(0.12, u + d.uniform(-0.17, 0.17)))
        r = INNER + 0.2 + 2.75 * j / 5
        pts.append(place(u, r, 0.24 if j else -0.05))
    pipe(p, "Glow", pts, lambda t: 0.13 * (1 - t) + 0.035, 5, 1)
    fork = [pts[2], place(min(0.9, max(0.1, u + (0.28 if u < 0.5 else -0.28))), INNER + 2.5, 0.24)]
    pipe(p, "Glow", fork, lambda t: 0.08 * (1 - t) + 0.03, 4, 1)


def sun(c):
    """The ball: crust tiles with their cracks sunk between them, over a hot inner skin."""
    bm = c.mesh["Glow"]
    made = bmesh.new()
    bmesh.ops.create_icosphere(made, subdivisions=4, radius=BALL - 0.17)
    bmesh.ops.translate(made, verts=made.verts, vec=SUN)
    skin = bpy.data.meshes.new("skin")
    made.to_mesh(skin)
    bm.from_mesh(skin)
    bpy.data.meshes.remove(skin)
    made.free()
    around, steps = 26, ((0.45, 0.13), (0.72, 0.14), (0.87, 0.09), (1.0, -0.09))
    for i, s in enumerate(SEEDS):
        x = s.orthogonal().normalized()
        y = s.cross(x)
        rings = [[] for _ in steps]
        for j in range(around):
            phi = TAU * j / around
            way = x * math.cos(phi) + y * math.sin(phi)
            lo, hi = 0.0, 1.4
            for _ in range(14):
                mid = (lo + hi) / 2
                n = s * math.cos(mid) + way * math.sin(mid)
                if max(range(TILES), key=lambda q: bent(n).dot(SEEDS[q])) == i:
                    lo = mid
                else:
                    hi = mid
            for ring_, (share, lift) in zip(rings, steps):
                n = s * math.cos(lo * share) + way * math.sin(lo * share)
                ring_.append(bm.verts.new(SUN + n * (BALL + lift)))
        heart = bm.verts.new(SUN + s * (BALL + 0.13))
        for j in range(around):
            j2 = (j + 1) % around
            bm.faces.new((heart, rings[0][j], rings[0][j2]))
            for a, b_ in zip(rings, rings[1:]):
                bm.faces.new((a[j], b_[j], b_[j2], a[j2]))


def build():
    b = Remake("ExtinctionHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    zt = lambda q, ch, prof, n=48: q.loft(
        ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False
    )
    deg = math.radians

    s = b.node("shell", soft=0.04)
    for k in range(PLATES):
        plate(s, k)

    # the sun, on a neck that stands on the bearing of the turbine
    sun(b.node("core", (0, 0, 0), None, 0))

    # the mount: a clamp on the pole of the sun, low and small, so the ball stays round
    zt(p, "Hardware", [(3.65, 0.3), (3.65, 1.15), (3.8, 1.3), (4.0, 1.05), (4.0, 0.3)], 8)
    zt(p, "Secondary", [(3.5, 1.05), (3.5, 1.5), (3.72, 1.4), (3.72, 1.05)], 24)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        p.bolt(frame(P2(a, 0.85, 3.82), X, Y), 0, 0, 0, 0.17)

    # the rim that holds the turbine in the open belly
    zt(p, "Hardware", [(-3.25, 6.15), (-3.3, 6.75), (-3.0, 7.0), (-2.1, 6.9), (-1.9, 6.5), (-2.1, 6.1)])
    zt(p, "Detail", [(-3.42, 6.1), (-3.55, 6.45), (-3.4, 6.75), (-3.22, 6.7), (-3.22, 6.15)])
    zt(p, "Red", [(-2.5, 6.9), (-2.5, 7.15), (-2.25, 7.15), (-2.25, 6.9)])
    zt(p, "Secondary", [(-1.95, 6.2), (-1.85, 6.75), (-1.6, 6.55), (-1.65, 6.2)])
    for i in range(48):  # cooling fins around the outside
        a = TAU * i / 48
        if i % 12 in (11, 0, 1):
            continue
        if i % 2 == 0:
            p.slab("Secondary", face(P2(a, 6.95, -2.6), P2(a + math.pi / 2, 1), Z, P2(a, 1)), box(-0.14, -0.4, 0.14, 0.45), 0.4, 0.03)
    for i in range(4):
        a = TAU * i / 4
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        # a clamp that grips the ring, with a lip under it and two bolts
        p.slab("Secondary", face(e * 6.95 + Vector((0, 0, -2.55)), t, Z, e), box(-1.05, -1.0, 1.05, 0.6, 0.3), 0.65, 0.12)
        p.slab("Detail", face(e * 7.6 + Vector((0, 0, -2.55)), t, Z, e), box(-0.55, -0.75, 0.55, 0.45, 0.15), 0.22, 0.06)
        p.slab("Hardware", frame(e * 6.35 + Vector((0, 0, -3.75)), e, t), box(-0.45, -0.8, 1.1, 0.8, 0.15), 0.4, 0.08)
        for z in (-3.0, -2.1):
            p.bolt(face(e * 7.82 + Vector((0, 0, z)), t, Z, e), 0, 0, 0, 0.27)
        a2 = a + TAU / 8
        gauge(p, face(P2(a2 + 0.3, 7.0, -2.55), P2(a2 + 0.3 + math.pi / 2, 1), Z, P2(a2 + 0.3, 1)), 0.55, "Secondary")
    for i in range(3):  # the spider behind the rotor that carries its bearing
        a = TAU * i / 3 + 0.4
        p.bent("Hardware", [P2(a, 0.7, -2.15), P2(a + 0.2, 3.5, -1.95), P2(a + 0.3, 6.3, -2.2)], [0.75] * 3, 0.3, Vector(Z), 0.08)
    spun(p, "Hardware", (0, 0, -2.4), (0, 0, -1.9), [(0, 1.3), (1, 1.6)], 20)
    spun(p, "Secondary", (0, 0, -2.0), (0, 0, 0.0), [(0, 1.1), (0.4, 0.8), (1, 1.4)], 16)

    # the turbine: nine broad twisted blades of tarnished silver
    w = b.node("fan", (0, 0, 0), None, 0.02)
    spun(w, "Detail", (0, 0, -2.45), (0, 0, -3.15), [(0, 1.75), (0.3, 1.9), (1, 1.65)], 24)
    spun(w, "Secondary", (0, 0, -3.1), (0, 0, -3.98), [(0, 1.3), (0.2, 1.35), (0.55, 1.0), (0.85, 0.55), (1, 0.15)], 20)
    zt(w, "Red", [(-3.2, 1.34), (-3.2, 1.55), (-3.04, 1.55), (-3.04, 1.34)], 24)
    for i in range(9):
        a0 = TAU * i / 9
        rings = []
        for k in range(8):
            q = k / 7
            r = 1.6 + 4.35 * q
            a = a0 + 0.5 * q**1.5
            chord = 1.0 + 1.9 * math.sin(math.pi * (0.12 + 0.7 * q))
            twist = deg(52 - 26 * q)
            along_ = P2(a + math.pi / 2, 1) * math.cos(twist) + Vector(Z) * math.sin(twist)
            normal = along_.cross(P2(a, 1)).normalized()
            mid = P2(a, r, -2.8)
            h = 0.11 - 0.05 * q
            rings.append(
                [tuple(mid - along_ * chord * 0.5), tuple(mid + normal * h), tuple(mid + along_ * chord * 0.5), tuple(mid - normal * h)]
            )
        w.loft("Detail", FLAT, rings)
        # a scorched root on each blade
        w.slab(
            "Secondary",
            frame(P2(a0, 2.0, -2.8), P2(a0, 1), P2(a0 + math.pi / 2, 1) * 0.6 + Vector(Z) * 0.8),
            box(-0.35, -0.6, 0.45, 0.6, 0.15),
            0.3,
            0.05,
        )

    b.shine = dict(Primary=(0.3, 0.6), Secondary=(0.75, 0.4), Hardware=(0.6, 0.45), Detail=(0.85, 0.45), Red=(0.2, 0.55))
    b.round = (0, 1)
    return b
