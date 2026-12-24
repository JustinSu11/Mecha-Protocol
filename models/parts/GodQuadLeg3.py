"""Stone Tablets: a four-legged mech's leg whose blade is two rows of pale marble tablets with golden writing, which hang in the air
on rays of light over a golden light in the middle.

The tablets with rounded heads follow ancient law steles such as that of Hammurabi (https://www.britishmuseum.org/collection), the
leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from parts.ColossusQuadLeg2 import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, TIP, WAY, V, Xv, Yv, Zv, bar, bolt_, drum, inside, on, root, thigh_at, under_thigh,
)
from parts.GodQuadLeg import bands, beam, core, finish, point, shades

GRADE = "God"
PAINTS = dict(
    Primary="#e6e2d8",  # pale marble
    Secondary="#12755c",  # jade
    Accent="#dea926",  # gold
    Hardware="#171a22",
    Detail="#9aa0ac",  # steel, and the veins of the marble
    Glow="#ffee70",  # pale bright yellow, clearly lighter than the gold
)
GLOW = "#ffee70"
PLAIN = 10000
MESHES = __import__("parts.ColossusQuadLeg2", fromlist=["MESHES"]).MESHES
SHADES = shades()


def tablet(p, at, up, out, wide, long, seed, thick=1.7, sign=False):
    """A marble tablet with a rounded head on a jade back: a golden frame, a sun disc in its head, lines of golden writing and
    veins in the stone. `at` is the middle of its back, `up` points to its head and `out` away from the leg."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    up = (up - out * up.dot(out)).normalized()
    side = up.cross(out)
    f = face(at, side, up, out)
    k = p.far

    def block(ch, place, pts, deep):
        """A flat piece with no chamfer: the fewest triangles for the far model."""
        k.loft(ch, place, [[(x, y, z) for x, y in pts] for z in (0, deep)])

    rnd = random.Random(seed)

    def shape(w, l):
        return [(-w, -l), (w, -l), (w, l - w * 0.75), (w * 0.72, l - w * 0.28), (w * 0.3, l), (-w * 0.3, l), (-w * 0.72, l - w * 0.28), (-w, l - w * 0.75)]

    def move(x, y, z):
        return f @ Matrix.Translation((x, y, z))

    k.slab("Secondary", f, shape(wide + 0.4, long + 0.4), 0.85, 0.2)
    k.slab("Primary", move(0, 0, 0.75), shape(wide, long), thick, 0.3)
    top = 0.75 + thick
    # The golden frame, as four rings only, so that it stays cheap on the far model.
    rim = shape(wide, long)
    k.loft("Accent", f, [[(q.x, q.y, z) for q in inset(rim, d)] for d, z in ((0.3, top - 0.05), (0.42, top + 0.3), (0.78, top + 0.3), (0.82, top - 0.05))], caps=False)
    # An arched cheek stands out on each side of the round head, with a golden rim: the side outline shows arches, and the face
    # with its sun and writing stays open between them.
    yc, rad = long - wide * 0.72, wide * 0.78

    def arch(x, r, high, base=0.15, n=4):
        return [tuple(move(x, yc + math.cos(math.pi * i / n) * r, top - base + math.sin(math.pi * i / n) * high) @ V((0, 0, 0))) for i in range(n + 1)]

    for s in (-1, 1):
        x = s * (wide - 0.3)
        k.loft("Primary", FLAT, [arch(x + dx, rad, 1.6) for dx in (-0.28, 0.28)])
        p.trim.loft("Accent", FLAT, [arch(x + dx, rad + 0.16, 2.0, 0.4, 5) for dx in (-0.12, 0.12)])
    # The sun disc in the head.
    c = move(0, long - wide * 0.86, top) @ V((0, 0, 0))
    spun(k, "Accent", c - out * 0.15, c + out * 0.45, [(0, wide * 0.34), (1, wide * 0.27)], 6)
    spun(k, "Secondary", c + out * 0.35, c + out * 0.75, [(0, wide * 0.2), (1, wide * 0.13)], 6)  # the jade stone
    # The writing: short golden strokes in lines.
    low, high = -long + 1.25, long - wide * 1.45
    rows = max(int((high - low) / 1.15) + 1, 2)
    room = wide - 1.05
    for i in range(rows):
        y = low + (high - low) * i / (rows - 1)
        x = -room
        cuts = rnd.uniform(-0.3, 0.5) * room
        for a, b in ((x, cuts - 0.2), (cuts + 0.25, room * (1.0 if i % 3 else 0.6))):
            if b - a > 0.3:
                block("Accent", move(0, y, top - 0.1), [(a, -0.22), (b, -0.22), (b, 0.22), (a, 0.22)], 0.32)
        for j in range(2):
            xx = -room + (2 * room) * (j + rnd.uniform(0.2, 0.8)) / 2
            p.trim.slab("Accent", move(xx, y + 0.34, top - 0.1), [(-0.1, -0.05), (0.14, -0.05), (0.02, 0.36)], 0.3, 0.02)
    # A vein across the face of the stone, and two more down the edges of its flanks.
    y = rnd.uniform(-0.5, 0.3) * long
    crack = [(-wide + 0.8, y), (-wide * 0.35, y + 0.75), (-wide * 0.05, y + 0.45), (wide * 0.35, y + 1.5), (wide - 0.8, y + 1.7)]
    pipe(p.trim, "Detail", [move(x, v, top + 0.02) @ V((0, 0, 0)) for x, v in crack], 0.13, 4, 1)
    for s in (-1, 1):
        pts, y = [], -long + 0.3
        while y < long - wide * 0.8:
            pts.append(move(s * (wide + 0.02), y, 0.75 + thick * rnd.uniform(0.2, 0.8)) @ V((0, 0, 0)))
            y += 1.4
        if len(pts) > 1:
            pipe(p.trim, "Detail", pts, 0.14, 4, 1)
        # Golden clamps that bind the stone to its back.
        for y in (-long * 0.55, long * 0.2):
            block("Accent", move(s * (wide + 0.2), y, -0.2), [(-0.35, -0.55), (0.35, -0.55), (0.35, 0.55), (-0.35, 0.55)], top + 0.2)
            bolt_(p.trim, move(s * (wide + 0.2), y, top) @ V((0, 0, 0)), out, 0.28)
    # The back: a steel spine with two golden crossbars and a round seal.
    place, pts = move(0, 0, -0.4), [(-0.55, -long + 0.4), (0.55, -long + 0.4), (0.55, long - 1.0), (-0.55, long - 1.0)]
    (p.trim if sign else k).loft("Hardware", place, [[(x, y, z) for x, y in pts] for z in (0, 0.5)])  # far off it showed as a black stub
    for y in (-long * 0.6, long * 0.4):
        p.trim.loft("Accent", move(0, y, -0.62), [[(x, v, z) for x, v in ((-wide - 0.1, -0.35), (wide + 0.1, -0.35), (wide + 0.1, 0.35), (-wide - 0.1, 0.35))] for z in (0, 0.72)])
        for x in (-wide * 0.65, wide * 0.65):
            bolt_(p.trim, move(x, y, -0.62) @ V((0, 0, 0)), -out, 0.24)
    # A golden rim around the back, and a carved sign in its head: a ring around a jewel between two bars.
    turned = f @ Matrix.Rotation(math.pi, 4, "Y")
    back = k if sign else p.trim  # where the back is seen, the far model keeps its rim and sign
    back.band("Accent", turned, shape(wide + 0.4, long + 0.4), 0.15, 0.7, 0.0, 0.4)
    for y, w in ((long - wide * 0.8 + 0.95, wide * 0.45), (long - wide * 0.8 - 0.95, wide * 0.7)):
        back.slab("Accent", move(0, y, -0.45), [(-w, -0.22), (w, -0.22), (w, 0.22), (-w, 0.22)], 0.55, 0.0 if sign else 0.08)
    for s in (-1, 1):
        x = s * wide * 0.62
        p.trim.slab("Accent", move(x, long - wide * 0.8, -0.35), [(-0.2, -0.75), (0.2, -0.75), (0.2, 0.75), (-0.2, 0.75)], 0.45, 0.08)
    # A small boss in the back of the head, so that it is not a bare field of jade.
    c = move(0, long - wide * 0.8, 0.1) @ V((0, 0, 0))
    spun(back, "Accent", c, c - out * 0.6, [(0, wide * 0.3), (1, wide * 0.18)], 6)
    c = move(0, -long * 0.1, -0.4) @ V((0, 0, 0))
    spun(p.trim, "Accent", c + out * 0.1, c - out * 0.55, [(0, 1.15), (1, 0.8)], 6)
    return f


def shaft(p, a, b, r=0.75):
    """A long golden stylus with a sharp end on each side, bound every few studs, with white ribs inlaid on its points."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    k = p.far
    long = (b - a).length
    spun(k, "Accent", a, b, [(0, 0.08), (3.2 / long, r), (0.5, r * 1.15), (1 - 3.6 / long, r), (1, 0.08)], 6)
    first, last = 3.3, long - 3.6
    n = math.ceil((last - first) / 3.5)
    for i in range(n + 1):
        c = a + d * (first + (last - first) * i / n)
        spun(k, ("Secondary", "Primary")[i % 2], c - d * 0.48, c + d * 0.48, [(0, r * 1.45), (1, r * 1.45)], 6)
        for e in (-0.68, 0.48):
            spun(p.trim, "Detail", c + d * e, c + d * (e + 0.2), [(0, r * 1.6), (1, r * 1.6)], 8)
    side = d.cross(Yv).normalized()
    for end, way, tip in ((a, d, 3.2), (b, -d, 3.6)):
        c = end + way * tip * 0.52
        spun(p.trim, "Secondary", c - way * 0.3, c + way * 0.3, [(0, r * 0.78), (1, r * 0.78)], 6)
        for out, q in ((Yv, k), (-Yv, p.trim), (side, p.trim), (-side, p.trim)) if end is b else ((Yv, k), (-Yv, k), (side, p.trim), (-side, p.trim)):
            pipe(q, "Primary", [end + way * tip * u + out * (r * u * 0.92 + 0.1) for u in (0.22, 0.95)], 0.22, 4, 1)


def shin(p):
    drum(p, KNEE, 2.8, 6.3)
    bands(p, KNEE, 2.85, ((2.1, 0.8, "Secondary"), (4.4, 1.1, "Accent")))
    inside(p, plate="Primary", cap="Accent")
    k = p.far
    core(p, on, -8.6, 22.4, 2.7, 2.25)
    # The tablets in two rows, each a little turned around the leg. The rows don't end at the same height, as if set by hand.
    for i, (t, long, wide, h) in enumerate(((-6.2, 3.8, 3.1, 5.8), (2.8, 4.3, 3.35, 6.4), (12.6, 4.1, 3.0, 5.9), (20.6, 2.9, 2.35, 5.0))):
        for s in (-1, 1):
            tt = t + (0.7 if s > 0 else -0.1)
            y = s * (wide + 0.55)
            out = (FRONT + Yv * s * 0.24).normalized()
            at = on(tt, h, y)
            tablet(p, at, -SHIN, out, wide, long, i * 2 + (s > 0), sign=i == 0)
            beam(p, on(tt - 0.3, 2.7 + 1.3, s * 1.2), at - out * 0.3 - Yv * s * 1.0, 0.36, False)
    # A golden stylus along each side, on two axles through the cage.
    for s in (-1, 1):
        shaft(p, on(-10.2, 3.0, s * 7.75), on(25.4, 0.6, s * 7.75))
    for t in (-3.4, 14.6):
        f = (t + 10.2) / 35.6
        c = on(t, 3.0 - 2.4 * f)
        bar(p, c - Yv * 7.6, c + Yv * 7.6, 0.55, "Detail")
    # The cuff that ends the light above the ankle.
    spun(k, "Accent", on(21.8, 1.4), on(23.6, 1.3), [(0, 1.7), (0.3, 2.2), (0.75, 2.2), (1, 1.6)], 8)
    bar(p, on(22.6, 0.0), on(22.6, 1.6), 1.0)


def thigh(p):
    root(p)
    under_thigh(p)
    core(p, thigh_at, 3.4, 17.4, 1.3, 1.9)
    for i, (t, long, wide) in enumerate(((6.7, 3.0, 4.3), (13.9, 3.0, 3.8))):
        at = thigh_at(t, 4.0)
        tablet(p, at, WAY, RISE, wide, long, 11 + i, 1.4)
        for s in (-1, 1):
            beam(p, thigh_at(t, 2.0, s * 0.9), at - RISE * 0.3 + Yv * s * 2.2, 0.34, False)
    for s in (-1, 1):
        shaft(p, thigh_at(2.6, 0.9, s * 5.9), thigh_at(20.4, 0.9, s * 5.9), 0.65)
    for t in (7.4, 15.0):
        c = thigh_at(t, 0.9)
        bar(p, c - Yv * 5.8, c + Yv * 5.8, 0.5, "Detail")


def foot(p):
    point(p)


def build():
    return finish("GodQuadLeg3", PAINTS, thigh, shin, foot)
