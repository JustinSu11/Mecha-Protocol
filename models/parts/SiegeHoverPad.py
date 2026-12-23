"""Siege hover pad: a thick iron duct with four stepped armor segments keyed together, a square mount plate on four ribbed arms,
shock absorbers and hoses over the top, and a five-blade fan that shows from below. Joined at the top. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MESHES = {"Hardware.Fan": [("fan", None)], **{c: [("main", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}}
PLAIN = 9000

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def way(a):
    """The way out from the middle at an angle, and the way around it there."""
    return Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))


def hoopz(q, ch, z0, z1, r0, r1, c=0.18, sides=56):
    k = c / (z1 - z0)
    prof = [(0, r1 - c), (k, r1), (1 - k, r1), (1, r1 - c), (1, r0 + c), (1 - k, r0), (k, r0), (0, r0 + c)]
    spun(q, ch, Z * z0, Z * z1, prof + prof[:1], sides)


def body(p):
    # the duct: a thick iron ring with a lip below and a dark liner
    hoopz(p, "Primary", -2.8, 0.9, 7.2, 8.9, 0.35)
    hoopz(p, "Secondary", -3.6, -2.6, 7.5, 9.4, 0.3)
    hoopz(p, "Hardware", -2.9, 0.6, 6.95, 7.4, 0.1)
    hoopz(p, "Detail", 0.8, 1.2, 7.4, 8.3, 0.1)
    hoopz(p, "Accent", -3.95, -3.55, 8.3, 8.7, 0.1)
    for i in range(16):
        e, t = way(TAU * (i + 0.5) / 16)
        hugerivet(p, e * 8.35 - Z * 3.9, -Z, 0.3, "Detail")
    place = Matrix.Identity(4)
    for i in range(4):
        a = TAU * i / 4
        # the armor segment: two layers with stepped edges and huge rivets
        h = math.radians(34)
        arc(p, "Primary", place, 8.7, 9.45, a - h, a + h, -2.9, 1.5, 0.28, 10)
        h = math.radians(28)
        arc(p, "Hardware", place, 9.3, 9.55, a - h, a + h, -2.2, 0.9, 0.08, 10)
        arc(p, "Secondary", place, 9.45, 9.95, a - h, a + h, -2.45, 1.15, 0.22, 10)
        for d in (-22, -7.5, 7.5, 22):
            e, t = way(a + math.radians(d))
            hugerivet(p, e * 9.92 + Z * 0.45, e, 0.36)
            hugerivet(p, e * 9.92 - Z * 1.75, e, 0.36)
            hugerivet(p, e * 9.0 + Z * 1.5, Z, 0.34, "Detail")
        arc(p, "Accent", place, 9.85, 10.02, a - math.radians(23), a + math.radians(23), -0.8, -0.56, 0.05, 8)
        # a keyed block locks the gap between two segments, with a short buttress up to the deck
        b = a + TAU / 8
        e, t = way(b)
        keyblock(p, face(e * 8.8 - Z * 0.8, t, Z, e), 2.0, 2.4, 0.8, "Secondary")
        buttress(p, e * 8.6 + Z * 0.9, e * 6.0 + Z * 0.9, Z, 1.6, 0.8)
        # the arm to the mount plate
        e, t = way(a)
        p.slab("Primary", frame(Vector((0, 0, 0.9)), e, t), box(1.5, -1.3, 8.2, 1.3, 0.4), 0.9, 0.22)
        p.slab("Secondary", frame(Vector((0, 0, 1.75)), e, t), box(2.5, -0.85, 7.6, 0.85, 0.3), 0.45, 0.15)
        for r in (5.0, 6.8):
            hugerivet(p, e * r + Z * 2.2, Z, 0.38)
        buttress(p, e * 3.6 + Z * 2.0, e * 6.4 + Z * 2.0, Z, 1.2, 0.7)
        # shock absorbers from the plate down to the ring
        e, t = way(a + TAU / 8)
        absorber(p, e * 3.6 + Z * 2.75, e * 7.9 + Z * 1.4, 0.55)
    # two thick hoses over the top
    for s in (-1, 1):
        pts = [Vector((s * 2.4, -4.0, 2.6)), Vector((s * 5.4, -3.2, 3.4)), Vector((s * 6.2, 1.6, 3.2)), Vector((s * 5.2, 5.4, 1.2))]
        pipe(p, "Hardware", pts, 0.5, 9, 5)
        fitting(p, pts[0], pts[1] - pts[0], 0.36, "Detail")
        fitting(p, pts[-1] + Z * 0.2, pts[-2] - pts[-1], 0.36, "Detail")
    # the mount plate: two stepped layers on a dark neck
    spun(p, "Hardware", Z * 0.8, Z * 3.0, [(0, 2.8), (1, 2.6)], 20)
    p.slab("Primary", frame(Vector((0, 0, 2.55)), X, Y), box(-4.4, -4.4, 4.4, 4.4, 1.3), 0.85, 0.22)
    p.slab("Secondary", frame(Vector((0, 0, 3.35)), X, Y), box(-3.8, -3.8, 3.8, 3.8, 1.1), 0.65, 0.2)
    for x in (-2.8, 0, 2.8):
        for y in (-2.8, 0, 2.8):
            if x or y:
                hugerivet(p, (x, y, 3.75 if x and y else 3.9), Z, 0.42 if x and y else 0.3)
    # the fan's bearing below the neck, and two guard bars under the blades
    spun(p, "Primary", Z * -0.4, Z * 0.95, [(0, 1.6), (0.7, 2.6), (1, 2.6)], 24)
    for x in (-3.6, 3.6):
        p.slab("Primary", frame(Vector((x, 0, -3.55)), Y, X), box(-6.9, -0.28, 6.9, 0.28, 0.1), 0.45, 0.1)


def fan(q):
    """Five broad pitched blades with a bolted hub. Built around the middle of the fan."""
    spun(q, "Detail", Z * -1.1, Z * 0.9, [(0, 1.3), (0.2, 2.1), (1, 2.1)], 24)
    spun(q, "Secondary", Z * -1.7, Z * -1.0, [(0, 0.8), (0.4, 1.4), (1, 1.4)], 20)
    hugerivet(q, (0, 0, -1.7), -Z, 0.7)
    for i in range(5):
        a = TAU * i / 5
        rings = []
        for r, w, tilt in ((1.7, 1.0, 0.55), (3.6, 1.8, 0.45), (5.6, 2.3, 0.36), (6.7, 2.1, 0.32)):
            e, t = way(a + 0.04 * r)
            u = t * math.cos(tilt) + Z * math.sin(tilt)
            n = u.cross(e).normalized() * 0.18
            c = e * r
            rings.append(
                [
                    tuple(c - u * w - n * 0.3),
                    tuple(c - u * w * 0.6 - n),
                    tuple(c + u * w - n * 0.3),
                    tuple(c + u * w * 0.6 + n),
                    tuple(c - u * w * 0.6 + n),
                ]
            )
        q.loft("Detail", FLAT, rings)
    for i in range(5):
        e, t = way(TAU * i / 5 + 0.6)
        hugerivet(q, e * 1.6 - Z * 1.05, -Z, 0.26, "Accent")


def build():
    b = Remake("SiegeHoverPad", (20, 20, 8), PAINT, MESHES)
    look(b, **LOOK)
    b.round = (0, 1)
    p = b.main
    p.bevel = 0
    body(p)
    f = b.node("fan", (0, 0, -1.6), soft=0)
    fan(f)
    return b
