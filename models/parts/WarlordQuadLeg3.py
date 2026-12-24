"""Ridgeback: a four-legged mech's leg as the back of a great lizard: a spine of bone runs down a dark green hide, with ribs that
close over a green light and one great claw as its foot.

The scales, the back spines and the claw follow the hide of crocodiles and of the thorny devil; the segments follow the scorpion of
the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.WarlordQuadLeg import MESHES, bar, bolts, joint, line, ram, rect, rivet_, sized, taper  # noqa: F401
from parts.WarlordQuadLeg2 import ANKLE, FRONT, HIP, KNEE, RISE, SHIN, TIP, WAY, barrel, block, cable, hip_bearing, keel, make, prism, pt, way_of

GRADE = "Warlord"
GLOW = "#7ddc3c"
PAINTS = dict(
    Primary="#2b4424",  # dark hide
    Secondary="#e3d6b0",  # bone
    Red="#5c7c30",  # the lighter scales
    Accent="#5c7c30",
    Gold="#c8913e",  # bronze, the one bright metal
    Ivory="#e3d6b0",
    Hardware="#14150f",
    Detail="#62685c",
    Glow="#7ddc3c",
)
PLAIN = 8800

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)


def marsh(point):
    q = V(point)
    return [(0.06, 0.2, 0.02), (0.22, 0.55, 0.06), (0.5, 0.9, 0.2), (0.85, 1.0, 0.55)], 0.5 + 0.55 * noise.noise(q * 0.6)


SHADES = {f"Glow.{cap}": lit(GLOW, marsh) for cap in ("Thigh", "Shin", "Foot")}

# A round back with a flat belly, not the sharp keel of a blade.
BACK = [(-1, -0.4), (-0.98, 0.18), (-0.78, 0.62), (-0.4, 0.92), (0, 1.0), (0.4, 0.92), (0.78, 0.62), (0.98, 0.18), (1, -0.4), (0.6, -0.68), (-0.6, -0.68)]


def scute(p, at, out, along_, long, wide, high, ch="Red"):
    """One keeled scale: a low four-sided hump with its point swept toward the knee."""
    at, out, along_ = V(at), V(out).normalized(), V(along_).normalized()
    side = out.cross(along_).normalized()
    base = [at + along_ * long - out * 0.2, at + side * wide - out * 0.2, at - along_ * long - out * 0.2, at - side * wide - out * 0.2]
    tip_ = at - along_ * long * 0.45 + out * high
    p.far.loft(ch, FLAT, [[tuple(q) for q in base], [tuple(tip_ + (q - at) * 0.1) for q in base]])


def spine(p, root, out, back, long, r, sweep=1.0):
    """A great spine of bone in a socket of bronze, curved toward the knee."""
    root, out, back = V(root), V(out).normalized(), V(back).normalized()
    socket = out
    spun(p.far, "Gold", root - socket * 0.5, root + socket * 0.65, [(0, r * 1.4), (0.6, r * 1.35), (1, r * 1.05)], 8)
    pts = [root, root + out * long * 0.45 + back * long * 0.08, root + out * long * 0.78 + back * long * 0.36 * sweep, root + out * long * 0.92 + back * long * 0.72 * sweep]
    rings = []
    for i, c in enumerate(pts):
        d = (pts[min(i + 1, 3)] - pts[max(i - 1, 0)]).normalized()
        n = d.cross(Yv).normalized()
        q = r * (1.0, 0.82, 0.52, 0.07)[i]
        rings.append([tuple(c + n * u * q * 1.25 + Yv * v_ * q * 0.7) for u, v_ in ((1, 0), (0.4, 1), (-0.6, 0.85), (-1, 0), (-0.6, -0.85), (0.4, -1))])
    p.far.loft("Ivory", FLAT, rings)
    d = (pts[1] - pts[0]).normalized()
    c, n, q = pts[0].lerp(pts[1], 0.72), d.cross(Yv).normalized(), r * 0.87 * 1.14
    p.far.loft("Hardware", FLAT, [[tuple(c + d * t + n * u * q * 1.25 + Yv * v_ * q * 0.7) for u, v_ in ((1, 0), (0.4, 1), (-0.6, 0.85), (-1, 0), (-0.6, -0.85), (0.4, -1))]
                                  for t in (-0.24, 0.24)])


def rib(p, pts, r, smooth=2):
    """A rib of bone that lies on the hide."""
    pipe(p.far, "Ivory", pts, lambda t: r * (1 - 0.6 * t), 4, smooth)


def vertebra(p, c, d, out, wide):
    """A bone of the spine: a body, two wings and a dark disc."""
    c, d, out = V(c), V(d).normalized(), V(out).normalized()
    block(p.far, "Ivory", c, d, out, 0.72, wide * 0.55, 0.55)
    for s in (-1, 1):
        root = c + Yv * s * wide * 0.45
        base = [root + d * 0.45, root + out * 0.3, root - d * 0.45, root - out * 0.4]
        end = c + Yv * s * (wide + 0.45) - out * 0.55 - d * 0.55
        p.far.loft("Ivory", FLAT, [[tuple(q) for q in base], [tuple(end + (q - root) * 0.2) for q in base]])
        p.trim.rivet(face(c + Yv * s * wide * 0.3 + out * 0.58, d, Yv, out), 0, 0, 0.0, 0.26)


def hide(p, at, sizes, out, t0, t1, rows=2, facets=(0, 1, 2, 5, 6, 7)):
    """The skin of one plate of the back: overlapping scales of the lighter green on every facet of its sides, and
    on the flat inner side a bronze strap on each slope and a vent between them."""
    long = t1 - t0

    def flare(x):
        return 1.0 + 0.14 * min(max((x - 0.08) / 0.84, 0), 1)

    def spot(x, k, s, lift):
        """x along the plate, facet k of BACK, s across the facet, lift out of it."""
        t = t0 + long * x
        c, d, m = way_of(at, min(t, 1.0), out)
        a, b = sized(sizes, t)
        q = flare(x)
        (u0, v0), (u1, v1) = BACK[k], BACK[(k + 1) % len(BACK)]
        p0, p1 = Yv * u0 * a * q + m * v0 * b * q, Yv * u1 * a * q + m * v1 * b * q
        n = (p1 - p0).cross(d).normalized()
        if n.dot((p0 + p1) / 2) < 0:
            n = -n
        return c + p0.lerp(p1, s) + n * lift, n

    for k in facets:
        for row in range(rows):
            x0 = 0.04 + row * 0.92 / rows
            h = 0.92 / rows
            for ch, edge, over, up in (("Red", 0.07, 0.3, 0.1),):
                outline = [(x0 + edge * 0.12, edge, 0.14 + up), (x0 + edge * 0.12, 1 - edge, 0.14 + up), (x0 + h * 0.6, 1 - edge, 0.3 + up),
                           (min(x0 + h * (1 + over), 1.0), 0.5, 0.48 + up), (x0 + h * 0.6, edge, 0.3 + up)]
                p.far.loft(ch, FLAT, [[tuple(spot(x, k, s, -0.3)[0]) for x, s, _ in outline], [tuple(spot(x, k, s, z)[0]) for x, s, z in outline]])
    for k in (8, 10):  # the slopes of the inner side
        p.far.loft("Gold", FLAT, [[tuple(spot(x, k, s, z)[0]) for x, s in ((0.16, 0.25), (0.84, 0.25), (0.84, 0.75), (0.16, 0.75))] for z in (-0.2, 0.28)])
        for x in (0.28, 0.72):
            where, n = spot(x, k, 0.5, 0.28)
            spun(p.trim, "Detail", where - n * 0.1, where + n * 0.36, [(0, 0.34), (0.7, 0.34), (1, 0.22)], 8)
    for x0, x1 in ((0.2, 0.44), (0.56, 0.8)):  # the vent in the flat inner side
        p.far.loft("Detail", FLAT, [[tuple(spot(x, 9, s, z)[0]) for x, s in ((x0, 0.08), (x1, 0.08), (x1, 0.92), (x0, 0.92))] for z in (-0.2, 0.34)])


# ---------------------------------------------------------------- thigh


def thigh(p):
    hip_bearing(p, teeth=8)
    barrel(p, HIP + Xv * 3.3, 2.55, 3.3, "Gold")
    for s in (-1, 1):
        fang_wheel(p, HIP + Xv * 3.3, s, 3.45, 1.5, 5)
    a, b = HIP + WAY * 2.0, KNEE - WAY * 1.6
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.0, -1.3, 1.0, 1.3, 0.35)] for z in (0, (b - a).length)])
    at = line([HIP + WAY * 4.4 + RISE * 0.9, HIP + WAY * 10.5 + RISE * 1.4, KNEE - WAY * 2.8 + RISE * 0.8])
    sizes = [(2.5, 1.9), (3.4, 2.7), (2.4, 2.0)]
    keel(p.far, "Glow", at, sizes, RISE, 0.06, 0.94, 0.89, 2, BACK)
    for i, (t0, t1) in enumerate(((0.0, 0.29), (0.36, 0.65), (0.72, 1.0))):
        keel(p.far, "Primary", at, sizes, RISE, t0, t1, 1.0, 1, BACK, 1.14)
        tm = (t0 + t1) / 2
        c, d, m = way_of(at, tm, RISE)
        wide, high = sized(sizes, tm)
        spine(p, c + m * high * 0.92, m - WAY * 0.1, -WAY, 3.9 - 0.25 * i, 0.85, 0.6)
        hide(p, at, sizes, RISE, t0, t1, 1 if i else 2)
        for s in (-1, 1):
            f = face(c + Yv * s * (wide + 0.3) - m * high * 0.45, d, m, Yv * s)
            prism(p.far, "Gold", f, rect((t1 - t0) * 6.0, 0.45), 0.4)
            for x in (-0.6, 0.6):
                p.trim.bolt(f, x, 0, 0.45, 0.28, "Gold")
    for t in (0.32, 0.68):  # ribs that close over the light between the plates
        c, d, m = way_of(at, t, RISE)
        wide, high = sized(sizes, t)
        vertebra(p, c + m * high * 0.95, d, m, 1.3)
        for s in (-1, 1):
            rib(p, [c + m * high * 0.95 + Yv * s * 0.6, c + m * high * 0.55 + Yv * s * wide * 1.06, c - m * high * 0.45 + Yv * s * wide * 1.12, c - m * high * 1.0 + Yv * s * wide * 0.7], 0.55, 1)
    # Under the thigh: one heavy ram between two thin ones, two feed cables and the scales of the belly.
    a, b = HIP + V((3.4, 0, -3.2)), KNEE + V((-2.0, 0, -3.3))
    d = (b - a).normalized()
    ram(p, a, b, 1.15)
    for t in (0.2, 0.42):
        c = a.lerp(b, t)
        spun(p.far, "Gold", c - d * 0.35, c + d * 0.35, [(0, 1.45), (1, 1.45)], 10)
    for s in (-1, 1):
        ram(p, a + Yv * s * 2.0 + d * 0.3, b + Yv * s * 2.0 - d * 0.3, 0.5)
        cable(p, [HIP + V((3.0, s * 2.8, -1.4)), HIP + V((7.0, s * 3.4, -0.6)), HIP + V((11.5, s * 3.2, 1.8)), KNEE + V((-2.6, s * 2.4, -1.2))], 0.34,
              lambda q: HIP + WAY * (q - HIP).dot(WAY) + Yv * q.y * 0.3)
        f = face(HIP + WAY * 7.0 - RISE * 0.3 + Yv * s * 1.55, WAY, RISE, Yv * s)
        for i in range(4):
            prism(p.far, "Red", f @ Matrix.Translation((i * 1.5 - 1.6, 0, 0.1 * (i % 2))), [(-0.9, -0.9), (0.4, -1.1), (1.0, 0), (0.4, 1.1), (-0.9, 0.9), (-0.45, 0)], 0.45)
    joint(p, a - Yv * 2.6, a + Yv * 2.6, 0.9)
    joint(p, b - Yv * 2.6, b + Yv * 2.6, 0.9)
    bar(p, HIP + V((3.4, 0, -1.2)), a, 0.75, "Hardware")
    bar(p, b, KNEE - WAY * 1.6, 0.75, "Hardware")
    c = a.lerp(b, 0.62)
    bar(p, c, c + RISE * 2.6, 0.55, "Hardware")


# ---------------------------------------------------------------- shin

SPINE = [pt(-3.7, 15.7), pt(-0.6, 12.4), pt(2.9, 8.2), pt(6.6, 1.6), pt(9.9, -4.6), pt(12.0, -9.6)]
SIZES = [(1.0, 0.8), (2.9, 2.2), (4.3, 3.2), (4.5, 3.3), (3.6, 2.8), (2.6, 2.2)]
# The great spines: how far along the back, and how long.
SPINES = ((0.11, 4.8, 1.15), (0.27, 6.4, 1.3), (0.43, 6.8, 1.22), (0.59, 6.0, 1.08), (0.74, 5.0, 0.95), (0.89, 3.9, 0.8))


def fang_wheel(p, centre, s, half, r, n):
    """A ring of bone teeth round a green lamp, on one end of a joint."""
    e = centre + Yv * s * half
    spun(p.far, "Hardware", e - Yv * s * 0.2, e + Yv * s * 0.45, [(0, r), (1, r * 0.88)], 10)
    for i in range(n):
        a = TAU * (i + 0.5) / n
        u, w = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        base = [e + u * r * 0.75 + w * r * 0.3, e + u * r * 0.75 - w * r * 0.3]
        ring_ = [base[0] + Yv * s * 0.15, base[1] + Yv * s * 0.15, base[1] + Yv * s * 0.8, base[0] + Yv * s * 0.8]
        end = e + u * r * 1.6 + w * r * 0.42 + Yv * s * 0.4
        p.far.loft("Ivory", FLAT, [[tuple(q) for q in ring_], [tuple(end + (q - base[0]) * 0.08) for q in ring_]])
    spun(p.far, "Gold", e + Yv * s * 0.35, e + Yv * s * 0.75, [(0, r * 0.62), (1, r * 0.52)], 10)
    spun(p.far, "Glow", e + Yv * s * 0.65, e + Yv * s * 1.0, [(0, r * 0.38), (1, r * 0.18)], 6)


def shin(p):
    at = line(SPINE, 10)
    barrel(p, KNEE, 3.1, 3.7, "Gold")
    for s in (-1, 1):
        fang_wheel(p, KNEE, s, 3.85, 2.3, 8)
    # A green light under five plates of hide. Ribs of bone close over each gap.
    keel(p.far, "Glow", at, SIZES, FRONT, 0.06, 0.96, 0.91, 5, BACK)
    cuts = ((0.0, 0.16), (0.22, 0.37), (0.43, 0.58), (0.64, 0.79), (0.85, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        keel(p.far, "Primary", at, SIZES, FRONT, t0, t1, 1.0, 1, BACK, 1.13)
        tm = (t0 + t1) / 2
        c, d, m = way_of(at, tm, FRONT)
        wide, high = sized(SIZES, tm)
        for s in (-1, 1):
            side = (Yv * s + m * 0.22).normalized()
            span = (t1 - t0) * 27.0
            f = face(c + Yv * s * (wide + 0.3) - m * high * 0.46, d, m, Yv * s)
            prism(p.far, "Gold", f, rect(span * 0.85, 0.42), 0.45)
            for x in (-0.3, 0.3):
                p.trim.bolt(f, x * span, 0, 0.45, 0.28, "Gold")
            scute(p, c - d * span * 0.1 + Yv * s * wide * 0.62 + m * high * 1.0, m + Yv * s * 0.5, d, span * 0.24, 0.6, 0.85, "Primary")
        hide(p, at, SIZES, FRONT, t0, t1, 2, (0, 1, 2, 3, 4, 5, 6, 7) if i in (1, 2) else (0, 1, 2, 5, 6, 7))
        if i < 4:
            tg = t1 + 0.03
            c, d, m = way_of(at, tg, FRONT)
            wide, high = sized(SIZES, tg)
            for s in (-1, 1):
                rib(p, [c + m * high * 1.0 + Yv * s * 0.7, c + m * high * 0.66 + Yv * s * wide * 1.02, c - m * high * 0.1 + Yv * s * wide * 1.14, c - m * high * 0.8 + Yv * s * wide * 0.82], 0.5, 1)
                q = c - m * high * 0.12 + Yv * s * wide * 1.12
                spun(p.far, "Gold", q, q + Yv * s * 0.55, [(0, 0.55), (1, 0.4)], 6)
    # The spine of the beast: bone after bone down the ridge of the back, and six great spines on it.
    for i in range(12):
        t = 0.04 + i * 0.084
        c, d, m = way_of(at, t, FRONT)
        _, high = sized(SIZES, t)
        vertebra(p, c + m * (high + 0.15), d, m, 1.35 if 0.1 < t < 0.85 else 1.0)
    for t, long, r in SPINES:
        c, d, m = way_of(at, t, FRONT)
        _, high = sized(SIZES, t)
        spine(p, c + m * (high + 0.35), m, -d, long, r)
    # Inside the bend: the spar with its rings, two rams and two cables.
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.4
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.0, -1.2, 1.0, 1.2, 0.4)] for z in (0, (b - a).length)])
    back = -FRONT
    for i in range(6):
        c = a.lerp(b, (i + 0.5) / 6)
        spun(p.far, "Detail", c - SHIN * 0.55, c + SHIN * 0.55, [(0, 1.75), (1, 1.75)], 6)
        spun(p.far, "Gold", c - SHIN * 0.22, c + SHIN * 0.22, [(0, 2.0), (1, 2.0)], 6)
        f = face(c + back * 1.7, SHIN, SHIN.cross(back), back)
        prism(p.far, "Red", f, [(-0.95, -0.7), (0.3, -0.95), (1.1, 0), (0.3, 0.95), (-0.95, 0.7), (-0.5, 0)], 0.5)
    ram_a, ram_b = KNEE + V((-0.6, 0, -3.8)), KNEE.lerp(ANKLE, 0.66) + V((-2.7, 0, -1.6))
    d = (ram_b - ram_a).normalized()
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.8, ram_b + Yv * s * 1.8, 0.75)
        for t in (0.18, 0.36):
            c = ram_a.lerp(ram_b, t) + Yv * s * 1.8
            spun(p.far, "Gold", c - d * 0.3, c + d * 0.3, [(0, 0.95), (1, 0.95)], 8)
        cable(p, [KNEE + V((-2.2, s * 3.0, 1.2)), KNEE + V((-0.4, s * 3.6, -5.2)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 3.0, -1.6)), KNEE.lerp(ANKLE, 0.8) + V((-1.4, s * 1.5, -0.6))], 0.34,
              lambda q: KNEE + SHIN * (q - KNEE).dot(SHIN) + Yv * q.y * 0.3)
    joint(p, ram_a - Yv * 2.7, ram_a + Yv * 2.7, 0.9)
    joint(p, ram_b - Yv * 2.7, ram_b + Yv * 2.7, 0.9)
    bar(p, KNEE, ram_a, 0.8, "Hardware")
    bar(p, ram_b, KNEE.lerp(ANKLE, 0.7), 0.8, "Hardware")
    # Over the ankle the hide ends in a pair of jaws: a band with teeth that point down.
    down = V((0.36, 0, -1)).normalized()
    c = V((11.4, 0, -8.6))
    spun(p.far, "Primary", c, c + down * 2.4, [(0, 2.5), (0.16, 3.15), (0.84, 3.15), (1, 2.5)], 12)
    for t in (0.16, 0.84):
        spun(p.far, "Gold", c + down * (2.4 * t - 0.25), c + down * (2.4 * t + 0.25), [(0, 3.3), (1, 3.3)], 12)
    w = down.cross(Yv).normalized()
    for i in range(8):
        a_ = TAU * (i + 0.5) / 8
        r = Yv * math.cos(a_) + w * math.sin(a_)
        side = down.cross(r).normalized()
        root = c + down * 1.9 + r * 3.0
        shape = [root + side * 0.62, root + r * 0.55, root - side * 0.62, root - r * 0.3]
        end = root + down * (2.4 if i % 2 else 1.7) + r * 0.45
        p.far.loft("Ivory", FLAT, [[tuple(q) for q in shape], [tuple(end + (q - root) * 0.08) for q in shape]])
        if i % 2:
            scute(p, c + down * 1.2 + r * 3.12, r, -down, 0.85, 0.5, 0.45)


# ---------------------------------------------------------------- foot


def foot(p):
    barrel(p, ANKLE, 2.05, 2.7, "Gold")
    for s in (-1, 1):
        fang_wheel(p, ANKLE, s, 2.85, 1.25, 5)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    out = out if out.x > 0 else -out

    def on(t):
        return ANKLE.lerp(TIP, t)

    # One great claw of bone, hooked a little, out of a knuckle of hide with a bronze band.
    spun(p.far, "Primary", on(0.12), on(0.36), [(0, 1.9), (0.35, 2.3), (1, 1.9)], 10)
    spun(p.far, "Gold", on(0.34), on(0.45), [(0, 2.05), (0.5, 2.2), (1, 1.85)], 10)
    rings = []
    for t, bow, r in ((0.4, 0.0, 1.75), (0.56, 0.55, 1.5), (0.72, 0.72, 1.1), (0.87, 0.5, 0.65), (1.0, 0.0, 0.07)):
        c = on(t) + out * bow
        rings.append([tuple(c + out * u * r + Yv * v_ * r * 0.72) for u, v_ in ((1, 0), (0.45, 1), (-0.55, 0.9), (-1, 0), (-0.55, -0.9), (0.45, -1))])
    p.far.loft("Ivory", FLAT, rings)
    pipe(p.far, "Gold", [on(0.42) + out * 1.75, on(0.57) + out * 2.0, on(0.73) + out * 1.75, on(0.86) + out * 1.1], lambda t: 0.3 - 0.1 * t, 4, 1)
    for s in (-1, 1):  # plates of hide that grip the root of the claw
        side = d.cross(Yv * s).normalized()
        shape = [on(0.28) + Yv * s * 2.15 + out * 0.9, on(0.28) + Yv * s * 2.15 - out * 0.9, on(0.46) + Yv * s * 1.85 - out * 0.5, on(0.68) + Yv * s * 0.95, on(0.46) + Yv * s * 1.85 + out * 0.8]
        p.far.loft("Red", FLAT, [[tuple(q - Yv * s * 0.5) for q in shape], [tuple(q + Yv * s * 0.2) for q in shape]])
        rivet_(p, on(0.42) + Yv * s * 2.05, Yv * s, 0.36)
    scute(p, on(0.24) + out * 2.1, out, -d, 1.2, 0.8, 0.7)


def build():
    return make("WarlordQuadLeg3", PAINTS, thigh, shin, foot)
