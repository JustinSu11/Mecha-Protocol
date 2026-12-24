"""Goliath Crawler: a golem's spider leg, its hooked blade and knee hood built of cracked stone plates over deep blue steel, with lava in every seam.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The other two Colossus spider legs use the small pieces of this one. Each piece has clean low shapes in a
`keep` node, which are also the far model, and close-up ornaments in a `trim` node."""

from kit.remake import *  # noqa: F403
from mathutils.bvhtree import BVHTree
from parts.SiegeSpiderLeg import Axis, Blade, band, block, lathe, prism, segment

GRADE = "Colossus"
PLAIN = 10200
GLOW = "#ff4a10"
PAINTS = {"Primary": "#2b4866", "Secondary": "#71818e", "Accent": "#da8235", "Hardware": "#17191d", "Detail": "#8d8f92", "Glow": "#ff4a10"}
MESHES = {
    f"{ch}.{node.title()}": [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    for node in ("thigh", "shin", "foot")
    for ch, holds in (("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)), ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)))
}

V = Vector
MOUNT, HIP, KNEE, ANKLE, TIP = V((-15, 0, 0)), V((-12.8, 0, 0)), V((-1, 0, 6.6)), V((12, 0, -13.2)), V((13.9, 0, -19.85))
SIDE = V((0, 1, 0))
SHIN = (ANKLE - KNEE).normalized()


def fire(point):
    q = V(point)
    way = 0.55 + 0.55 * noise.noise(q * 0.5) + 0.35 * noise.noise(q * 1.3 + V((2.0, 7.1, 3.3)))
    return [(0.5, 0.05, 0.0), (0.95, 0.18, 0.0), (1.0, 0.42, 0.02), (1.0, 0.8, 0.2)], way


SHADES = {f"Glow.{cap}": lit(PAINTS["Glow"], fire) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- shapes that the Colossus spider legs share


def bolt(t, at, out, r=0.3, ch="Detail"):
    """A close-up bolt on a washer."""
    at, n = V(at), V(out).normalized()
    t.turned(ch, at - n * 0.12, at + n * r * 0.85, [(0, r * 1.25), (0.3, r * 1.25), (0.34, r), (0.85, r), (1, r * 0.6)], 8)


def stud(k, at, out, r=0.45, ch="Detail"):
    """A big stud that the far model keeps."""
    at, n = V(at), V(out).normalized()
    k.turned(ch, at - n * 0.15, at + n * r * 0.75, [(0, r), (1, r * 0.6)], 4)


def cut(k, ch, at, x, y, z, hx, hy, hz, c=0.22, pts=4):
    """A lean block with a cut face on top (+z). With `pts` 8 its corners are cut too."""
    at, x, y, z = V(at), V(x).normalized(), V(y).normalized(), V(z).normalized()
    out = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)] if pts == 4 else box(-hx, -hy, hx, hy, c * 1.6)
    k.loft(ch, FLAT, [[at + x * a * q + y * b * q + z * h for a, b in out] for h, q in ((-hz, 1.0), (hz - c, 1.0), (hz, 1 - c / max(hx, hy)))])


def ring_(k, ch, at, way, r, w, sides=8):
    """A lean clamp ring."""
    at, way = V(at), V(way).normalized()
    lathe(k, ch, at - way * w / 2, at + way * w / 2, [(0, r - 0.14), (0.3, r), (1, r - 0.1)], sides)


def strip(k, ch, B, t0, t1, ya, yb, k0, k1, n=2):
    """A lean four-sided piece of a blade between y = ya and yb."""
    ya, yb = min(ya, yb), max(ya, yb)
    ts = [t0 + (t1 - t0) * j / n for j in range(n + 1)]
    k.loft(ch, FLAT, [[B(t, k0, ya), B(t, k1, ya), B(t, k1, yb), B(t, k0, yb)] for t in ts])


def slate(k, ch, at, y0, y1, c=0.2):
    """A lean plate from y0 out to y1, with a cut edge on its outer face."""
    mid = sum(at, V((0, 0, 0))) / len(at)
    mid.y = 0
    flat = [V((p.x, 0, p.z)) for p in at]
    s = 1 if y1 > y0 else -1
    k.loft(ch, FLAT, [[p + SIDE * y0 for p in flat], [p + SIDE * (y1 - s * c) for p in flat], [p + (mid - p).normalized() * c + SIDE * y1 for p in flat]])


def rock(k, ch, at, d, o, long, wide, high, seed, rough=0.22, sides=6):
    """A faceted boulder: `d` is its long way, `o` the way out of it, and the three sizes are halves."""
    at, d = V(at), V(d).normalized()
    o = V(o)
    o = (o - d * o.dot(d)).normalized()
    s = d.cross(o)
    dice = random.Random(seed)
    rings = []
    for u, size in ((-1.0, 0.45), (-0.65, 0.95), (0.6, 0.95), (1.0, 0.4)):
        ring = []
        for i in range(sides):
            a = TAU * (i + 0.5) / sides + dice.uniform(-0.18, 0.18)
            r = size * (1 + dice.uniform(-rough, rough))
            c, n = math.cos(a), math.sin(a)
            ring.append(at + d * long * (u + dice.uniform(-0.08, 0.08)) + s * wide * r * math.copysign(abs(c) ** 0.7, c) + o * high * r * math.copysign(abs(n) ** 0.7, n))
        rings.append(ring)
    k.loft(ch, FLAT, rings)
    return rings


def on_rock(t, rings, above, out, r):
    """A bolt that sits whole on the face of a boulder: found by a ray from `above`, straight against `out`."""
    n = len(rings[0])
    points = [p for ring in rings for p in ring]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    out = V(out).normalized()
    hit, normal, _, _ = BVHTree.FromPolygons(points, faces).ray_cast(V(above) + out * 6, -out)
    if hit:
        normal = normal if normal.dot(out) > 0 else -normal
        bolt(t, hit + normal * 0.1, normal, r)


def cracked(k, ch, B, t0, t1, k0, k1, y0, y1, nu=2, nq=2, gap=0.42, seed=1, jag=0.22, c=0.22):
    """Irregular plates with gaps between them on a flank of a blade, from y0 out to y1. What lies behind shows in the gaps."""
    dice = random.Random(seed)
    grid = {}
    for i in range(nu + 1):
        for j in range(nq + 1):
            u = i / nu + (dice.uniform(-jag, jag) / nu * 1.4 if 0 < i < nu else dice.uniform(-jag, jag) * 0.16)
            q = j / nq + (dice.uniform(-jag, jag) / nq * 1.4 if 0 < j < nq else dice.uniform(-jag, jag) * 0.22)
            grid[i, j] = (u, q)
    made = []
    for i in range(nu):
        for j in range(nq):
            corners = [grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]]
            pts = [B(t0 + (t1 - t0) * u, k0 + (k1 - k0) * q) for u, q in corners]
            # one broken corner more on a side
            mid = sum(pts, V((0, 0, 0))) / 4
            e = (i + 2 * j + seed) % 4
            half = pts[e].lerp(pts[(e + 1) % 4], 0.5)
            pts.insert(e + 1, half + (half - mid) * dice.uniform(0.05, 0.16))
            pts = [p + (mid - p).normalized() * gap * 0.75 for p in pts]
            out = y1 + (dice.uniform(-0.18, 0.22) if y1 > 0 else dice.uniform(-0.22, 0.18))
            slate(k, ch, pts, y0, out, c)
            made.append((V((mid.x, out, mid.z)), pts, out))
    return made


def joint(k, t, at, half, r, cap="Secondary", shell="Primary"):
    """A joint drum across the leg: dark body with blue clamp bands, a stone collar at each end and a lava eye."""
    at = V(at)
    lathe(k, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.86), (0.08, r * 0.95), (0.92, r * 0.95), (1, r * 0.86)], 12)
    ring_(k, "Accent", at, SIDE, r * 1.05, 0.7, 12)
    for s in (1, -1):
        o = SIDE * s
        ring_(k, shell, at + o * half * 0.58, SIDE, r * 1.12, half * 0.36, 11)
        e = at + o * half
        lathe(k, cap, e - o * 0.15, e + o * 0.45, [(0, r * 0.9), (0.55, r * 0.9), (1, r * 0.72)], 9)
        lathe(k, "Hardware", e + o * 0.35, e + o * 0.7, [(0, r * 0.52), (1, r * 0.46)], 10)
        lathe(k, "Glow", e + o * 0.6, e + o * 0.9, [(0, r * 0.3), (1, r * 0.2)], 8)
        for i in range(6):
            a = TAU * i / 6 + 0.4
            stud(k, e + o * 0.4 + V((math.cos(a), 0, math.sin(a))) * r * 0.69, o, min(0.45, r * 0.15))
            if at.x + math.cos(a) * r * 1.35 > -15:  # not past the face that meets the mech
                bolt(t, at + o * (half * 0.58) + V((math.cos(a), 0, math.sin(a))) * r * 1.1, (math.cos(a), 0, math.sin(a)), 0.28)
        for i in range(12):
            a = TAU * i / 12
            bolt(t, e + o * 0.68 + V((math.cos(a), 0, math.sin(a))) * r * 0.42, o, 0.16, "Accent")
    for i in range(14):  # ribs across the drum, between the bands
        a = TAU * i / 14 + 0.2
        way = V((math.cos(a), 0, math.sin(a)))
        block(t, "Detail", at + way * r * 0.96, SIDE, way.cross(SIDE), way, half * 0.24, 0.2, 0.2, 0.08)


def ram(k, t, a, b, r, sleeve="Primary"):
    """A hydraulic ram: eye, fat sleeve with two clamps, bright rod with a wiper, eye."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    lathe(k, sleeve, a + d * long * 0.05, a + d * long * 0.55, [(0, r * 0.7), (0.1, r), (1, r * 0.95)], 8)
    lathe(k, "Detail", a + d * long * 0.5, b - d * long * 0.03, [(0, r * 0.56), (1, r * 0.56)], 6)
    for u, w in ((0.14, 0.55), (0.52, 0.7)):
        ring_(k, "Hardware", a + d * long * u, d, r * 1.3, w)
    ring_(k, "Accent", a + d * long * 0.8, d, r * 0.95, 0.5, 6)
    for e in (a, b):
        lathe(k, "Hardware", e - SIDE * r * 0.95, e + SIDE * r * 0.95, [(0, r * 0.65), (0.25, r * 0.85), (1, r * 0.8)], 8)
        for s in (1, -1):
            bolt(t, e + SIDE * s * r * 0.95, SIDE * s, r * 0.42)
    for u in (0.24, 0.3, 0.36, 0.42):
        band(t, "Hardware", a + d * long * u, d, r * 1.14, 0.22, 16)


def hose(k, t, pts, r=0.34, ch="Hardware"):
    """A feed hose with a clamp every few studs and a fitting at each end."""
    pts = [V(p) for p in pts]
    path = pipe(k, ch, pts, r, 5, 2)
    gone = 0.0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone > 2.6:
            gone = 0.0
            ring_(k, "Accent", b, b - a, r * 1.55, 0.45, 5)
    for e, q in ((path[0], path[1]), (path[-1], path[-2])):
        d = (q - e).normalized()
        lathe(k, "Detail", e - d * 0.2, e + d * 0.8, [(0, r * 1.5), (0.7, r * 1.7), (1, r * 1.2)], 7)
    fine = curve(pts, 10)
    for a, b in zip(fine, fine[1:]):
        band(t, "Detail", (a + b) / 2, b - a, r * 1.14, 0.16, 10)


def mount(k, t, shell="Primary", rim="Secondary"):
    """The black bearing on the mech, in a collar of the leg's colors, and the hip drum."""
    lathe(k, "Hardware", MOUNT + V((0.3, 0, 0)), MOUNT + V((1.8, 0, 0)), [(0, 1.3), (0, 2.9), (0.2, 3.3), (0.7, 3.3), (1, 2.5)], 12)
    ring_(k, shell, MOUNT + V((1.05, 0, 0)), (1, 0, 0), 3.85, 0.85, 12)
    ring_(k, "Accent", MOUNT + V((0.35, 0, 0)), (1, 0, 0), 1.8, 0.4)
    lathe(k, "Glow", MOUNT + V((0.05, 0, 0)), MOUNT + V((0.45, 0, 0)), [(0, 0.8), (1, 0.95)], 10)
    for i in range(4):  # spokes on the face that meets the mech
        a = TAU * i / 4 + 1.2
        way = V((0, math.cos(a), math.sin(a)))
        cut(k, rim, MOUNT + V((0.2, 0, 0)) + way * 2.15, way.cross(V((1, 0, 0))), way, (-1, 0, 0), 0.42, 0.85, 0.2)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        stud(k, MOUNT + V((0.3, math.cos(a) * 2.45, math.sin(a) * 2.45)), (-1, 0, 0), 0.4)
        way = V((0, math.cos(a + 0.5), math.sin(a + 0.5)))
        cut(k, rim, MOUNT + V((1.05, 0, 0)) + way * 3.8, (1, 0, 0), way.cross(V((1, 0, 0))), way, 0.62, 0.75, 0.4)
    for i in range(16):
        a = TAU * i / 16
        bolt(t, MOUNT + V((1.05, math.cos(a) * 3.82, math.sin(a) * 3.82)), (0, math.cos(a), math.sin(a)), 0.17, "Accent")
    joint(k, t, HIP, 3.3, 2.0, rim, shell)


def thigh_bones(k, t, A, shell="Primary"):
    """The bone of the short thigh, two rams under it, two feed hoses and the stub that goes into the knee."""
    block(k, "Hardware", A(A.long / 2), SIDE, A.n, A.d, 1.05, 1.05, A.long / 2 - 0.3, 0.3)
    for u in (2.4, 10.2):
        block(k, shell, A(u, -1.55), A.d, SIDE, A.n, 0.8, 2.0, 0.95, 0.3)
        lathe(k, "Detail", A(u, -2.35, -2.4), A(u, -2.35, 2.4), [(0, 0.3), (0.05, 0.4), (0.95, 0.4), (1, 0.3)], 8)
    for s in (1, -1):
        ram(k, t, A(2.4, -2.45, s * 1.5), A(10.2, -2.4, s * 1.5), 0.72, shell)
        hose(k, t, [A(1.4, -0.4, s * 2.0), A(3.8, -0.9, s * 3.0), A(7.8, -1.0, s * 3.0), A(11.2, -0.3, s * 2.4)], 0.32)
    for u in (4.6, 7.4):
        cut(k, "Detail", A(u, -0.4), A.d, SIDE, A.n, 0.45, 2.9, 0.4)
    lathe(k, "Hardware", KNEE - SIDE * 3.4, KNEE + SIDE * 3.4, [(0, 1.8), (1, 1.8)], 12)


def shin_bones(k, t, shell="Primary", cap="Secondary", r=2.8, half=4.4):
    """The knee drum, the bone to the ankle with its clamps, the rams inside the bend and the yoke over the ankle."""
    joint(k, t, KNEE, half, r, cap, shell)
    block(k, "Hardware", (KNEE + ANKLE) / 2, SHIN.cross(SIDE), SIDE, SHIN, 0.95, 0.85, (ANKLE - KNEE).length / 2, 0.3)
    for u in (0.26, 0.42, 0.58, 0.74):
        cut(k, shell if u != 0.58 else "Accent", KNEE.lerp(ANKLE, u), SHIN.cross(SIDE), SIDE, SHIN, 1.3, 1.25, 0.55, 0.25, 8)
        for s in (1, -1):
            stud(k, KNEE.lerp(ANKLE, u) + SIDE * s * 1.2, SIDE * s, 0.42)
    a, b = V((-1.7, 0, 2.2)), V((7.3, 0, -10.6))
    for s in (1, -1):
        ram(k, t, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.85, shell)
        hose(k, t, [KNEE + V((-1.6, s * 2.6, -1.8)), V((-0.6, s * 3.1, -1.8)), V((3.4, s * 2.9, -7.2)), V((7.8, s * 2.4, -12.0)), ANKLE + V((-0.6, s * 1.9, -0.2))], 0.32)
    for s in (1, -1):  # each hose is strapped to the bone halfway
        p = V((3.4, s * 2.9, -7.2))
        lathe(k, "Detail", p, KNEE + SHIN * (p - KNEE).dot(SHIN), [(0, 0.35), (1, 0.35)], 4)
    for e, at in ((a, KNEE + V((0.2, 0, -1.0))), (b, V((9.8, 0, -10.0)))):
        lathe(k, "Detail", e - SIDE * 2.4, e + SIDE * 2.4, [(0, 0.3), (0.06, 0.45), (0.94, 0.45), (1, 0.3)], 8)
        d = (e - at).normalized()
        block(k, shell, at.lerp(e, 0.5), d.cross(SIDE), SIDE, d, 0.9, 0.55, (e - at).length / 2 + 0.45, 0.25)
    for u in (0.3, 0.62):  # braces between the two rams
        c = a.lerp(b, u)
        lathe(k, "Hardware", c - SIDE * 1.4, c + SIDE * 1.4, [(0, 0.45), (1, 0.45)], 8)
        d = (b - a).normalized()
        out = d.cross(SIDE).normalized()
        out = out if out.x > 0 else -out
        lathe(k, "Detail", c, KNEE + SHIN * (c - KNEE).dot(SHIN), [(0, 0.4), (1, 0.4)], 6)
    for s in (1, -1):
        prism(k, shell, [V((x, 0, z)) for x, z in ((9.4, -9.4), (13.0, -10.4), (13.4, -13.4), (10.6, -13.4))], s * 1.0, s * 2.6, 0.3)
        stud(k, V((11.6, s * 2.55, -11.6)), SIDE * s, 0.55, "Accent")
        bolt(t, V((12.3, s * 2.6, -10.8)), SIDE * s, 0.3)
        bolt(t, V((10.8, s * 2.6, -10.7)), SIDE * s, 0.3)


def make(name, paints, thigh, shin, foot):
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.main.bevel = 0
    b.shine = dict(Primary=(0.55, 0.38), Secondary=(0.1, 0.7), Accent=(0.8, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        build_(b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True))
    # One tiny stud of each color inside every joint. A mesh with nothing but kept and close-up faces would keep the close-up
    # ones, torn to shards, in the far model.
    for node, at in (("thigh", HIP), ("shin", KNEE), ("foot", ANKLE)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            lathe(q, ch, at + V((i * 0.12 - 0.3, -0.06, 0)), at + V((i * 0.12 - 0.3, 0.06, 0)), [(0, 0.05), (1, 0.05)], 4)
    return b


# ---------------------------------------------------------------- this leg

CAP = Blade([(-12.4, 3.4), (-9.6, 7.0), (-5.6, 8.9), (-1.8, 8.6)], [(-11.0, 0.8), (-8.4, 2.4), (-5.4, 3.8), (-2.2, 4.8)])
HOOD = Blade([(-7.4, 10.4), (-5.4, 16.4), (-0.8, 19.0), (4.4, 17.6), (7.6, 11.3)], [(-5.2, 9.0), (-3.2, 13.5), (-0.2, 14.5), (2.4, 12.8), (4.6, 9.5)])
GREAVE = Blade([(6.2, 7.6), (9.4, 2.4), (12.2, -4.0), (13.4, -11.0)], [(1.8, 4.4), (4.6, -0.8), (7.2, -6.4), (9.6, -11.8)])


def stone_shell(k, t, B, t0, t1, w, seed, nu=2, lip=True, grow=0.0):
    """One segment of the golem: a blue steel rim, lava behind, and broken stone over it on both flanks and along the ridge."""
    mid = (t0 + t1) / 2
    for s in (1, -1):
        strip(k, "Glow", B, t0 + 0.012, t1 - 0.012, s * 0.02, s * (w - 0.75), 0.16, 0.8)
        cracked(k, "Secondary", B, t0 + 0.015, t1 - 0.015, 0.06, 0.9, s * (w - 0.95), s * (w + 0.1), nu, 2, 0.46, seed + s + 1)
        # a blue steel band along the inner edge, under the stone
        strip(k, "Primary", B, t0, t1, s * 0.5, s * (w - 0.45), -0.04, 0.2)
        for u in (0.2, 0.5, 0.8):
            tt = t0 + (t1 - t0) * u
            bolt(t, B(tt, 0.08, s * (w - 0.42)), SIDE * s, 0.26, "Accent")
    # boulders down the ridge, with lava between them
    n = 2 if t1 - t0 > 0.2 else 1
    for i in range(n):
        tt = t0 + (t1 - t0) * (i + 0.5) / n
        long = (B(t0, 1.0) - B(t1, 1.0)).length / n / 2 - 0.22
        rings = rock(k, "Secondary", B(tt, 0.93, 0, grow), B.down(tt), B.out(tt), long, w * 0.66, 0.95, seed * 7 + i, 0.16)
        for y in (-w * 0.3, w * 0.3):
            on_rock(t, rings, B(tt, 0.93, y, grow), B.out(tt), 0.36)
    if lip:  # the blue lip that overlaps the next segment, like a crab's
        d = B.down(t1)
        cut(k, "Primary", B(t1, 1.02), SIDE, d, B.out(t1), w + 0.35, 0.62, 0.62, 0.25, 8)
        for s in (1, -1):
            cut(k, "Primary", B(t1, 0.56, s * (w + 0.1)), d, B.out(t1), SIDE * s, 0.6, (B(t1, 1.0) - B(t1, 0.12)).length / 2, 0.45)
            stud(k, B(t1, 0.62, s * (w + 0.5)), SIDE * s, 0.55, "Accent")
            bolt(t, B(t1, 0.34, s * (w + 0.55)), SIDE * s, 0.36, "Accent")
        for y in (-w * 0.55, w * 0.55) if w > 3.6 else (0.0,):
            stud(k, B(t1, 1.02, y, 0.55), B.out(t1), 0.42, "Accent")
        for y in (-w * 0.31, w * 0.31):
            bolt(t, B(t1, 1.02, y, 0.62), B.out(t1), 0.24)
    # ribs across the underside
    for u in (0.28, 0.72):
        tt = t0 + (t1 - t0) * u
        cut(k, "Primary", B(tt, 0.02), SIDE, B.down(tt), -B.out(tt), w - 0.35, 0.45, 0.4)
        for y in (-w * 0.55, w * 0.55):
            bolt(t, B(tt, 0.02, y, -0.4), -B.out(tt), 0.36)
        for y in (-w * 0.2, w * 0.2):
            bolt(t, B(tt, 0.02, y, -0.4), -B.out(tt), 0.22)


def plug(k, B, t, sign, w):
    """Stone over the cut end of a segment: four slabs with narrow lava seams between them. `sign` 1 is the lower end."""
    out = B.down(t) * sign
    e = w - 0.3
    for ya, yb, ka, kb in ((-e, -e * 0.4, 0.06, 0.92), (-e * 0.4 + 0.3, e * 0.3, 0.06, 0.4), (-e * 0.4 + 0.3, e * 0.3, 0.47, 0.94), (e * 0.3 + 0.3, e, 0.08, 0.9)):
        face = [B(t, ka, ya), B(t, kb, ya), B(t, kb, yb), B(t, ka, yb)]
        mid = sum(face, V((0, 0, 0))) / 4
        deep = 0.62 if ka > 0.2 else 0.45
        k.loft("Secondary", FLAT, [[p - out * 0.3 for p in face], [p + out * (deep - 0.22) for p in face], [p + (mid - p).normalized() * 0.22 + out * deep for p in face]])


def thigh(k, t):
    mount(k, t)
    A = Axis((-12.8, 0), (-1, 6.6))
    thigh_bones(k, t, A)
    for i, (t0, t1, w) in enumerate(((0.0, 0.34, 3.0), (0.36, 0.66, 3.5), (0.68, 0.97, 3.15))):
        stone_shell(k, t, CAP, t0, t1, w, 11 + i * 5, 1, i < 2)


def shin(k, t):
    shin_bones(k, t)
    # ---- the hood over the knee: the biggest stones of the leg
    for i, (t0, t1, w) in enumerate(((0.0, 0.31, 3.9), (0.34, 0.66, 4.9), (0.69, 1.0, 4.3))):
        stone_shell(k, t, HOOD, t0, t1, w, 31 + i * 5, 2 if i == 1 else 1, i < 2)
    plug(k, HOOD, 0.012, -1, 3.9)
    plug(k, HOOD, 0.988, 1, 4.3)
    for tt in (0.3, 0.72):  # arms that carry the hood
        a, b = KNEE, HOOD(tt, 0.3)
        d = (b - a).normalized()
        block(k, "Hardware", (a + b) / 2, d.cross(SIDE), SIDE, d, 0.95, 1.5, (b - a).length / 2, 0.3)
        for u in (0.55, 0.78):
            cut(k, "Primary", a.lerp(b, u), d.cross(SIDE), SIDE, d, 1.25, 1.85, 0.4)
    # ---- the blade: four stone segments down to the ankle
    for i, (t0, t1, w) in enumerate(((0.0, 0.25, 3.7), (0.27, 0.52, 3.9), (0.54, 0.78, 3.45), (0.8, 1.0, 2.8))):
        stone_shell(k, t, GREAVE, t0, t1, w, 61 + i * 5, 1, i < 3)
    plug(k, GREAVE, 0.012, -1, 3.7)
    for tt in (0.15, 0.45, 0.72):
        a = GREAVE(tt, 0.2)
        b = KNEE + SHIN * max((a - KNEE).dot(SHIN) - 1.2, 1.0)
        d = (a - b).normalized()
        block(k, "Hardware", (a + b) / 2, d.cross(SIDE), SIDE, d, 0.8, 1.1, (a - b).length / 2, 0.25)
        cut(k, "Detail", b.lerp(a, 0.55), d.cross(SIDE), SIDE, d, 1.05, 1.4, 0.35)


def foot(k, t):
    """A pile driver's stake: a blue collar, stone shoes, lava in the ribs and one point."""
    joint(k, t, ANKLE, 3.0, 1.9)
    A = Axis((12, -13.2), (13.9, -19.85))
    lathe(k, "Hardware", A(1.2), A(4.3), [(0, 1.25), (1, 1.25)], 10)
    lathe(k, "Glow", A(1.9), A(3.9), [(0, 1.42), (1, 1.32)], 10)
    for u, r in ((2.0, 1.85), (3.0, 1.7), (4.05, 1.55)):
        ring_(k, "Primary", A(u), A.d, r, 0.55)
    lathe(k, "Secondary", A(4.2), A(A.long), [(0, 1.3), (0.25, 1.15), (1, 0.08)], 7)
    ring_(k, "Accent", A(4.55), A.d, 1.55, 0.35)
    for way, ch in ((A.n, "Primary"), (-A.n, "Primary"), (SIDE, "Secondary"), (-SIDE, "Secondary")):
        side = A.d.cross(way).normalized()
        rings = []
        for u, off, w, th in ((1.5, 1.45, 0.6, 0.3), (2.6, 1.62, 0.95, 0.5), (4.4, 1.4, 0.7, 0.4), (5.9, 0.7, 0.1, 0.1)):
            c = A(u) + way * off
            rings.append([c + side * w * a_ + way * th * b_ for a_, b_ in ((-1, 0), (-0.55, 0.8), (0.55, 0.8), (1, 0), (0, -0.8))])
        k.loft(ch, FLAT, rings)
        stud(k, A(2.55) + way * 1.98, way, 0.4, "Accent")
        bolt(t, A(3.7) + way * 1.7, way, 0.25)


def build():
    return make("ColossusSpiderLeg", PAINTS, thigh, shin, foot)
