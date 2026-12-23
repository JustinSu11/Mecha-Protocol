"""Military skate leg. Army steel from a factory: a stout thigh with a faceted olive plate between two shock absorbers, a knee guard,
a shin that widens like a boot, and a forked truck with two bolted road wheels under mudguards. Latches, lifting eyes and bone
stencils. The knee and ankle are those of src/shared/LegSkin.luau, JOINTS."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware"))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Primary.Foot": [("foot", ("Primary", "Accent"))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware", "Detail"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}

XV, YV, ZV = Vector(X), Vector(Y), Vector(Z)
KNEE, ANKLE = Vector((0, 0, 2.0)), Vector((0, 0, -14.0))
AXLES, WZ, R = (4.1, -4.1), -21.2, 3.8


def beam(q, ch, stations, front, c=0.35):
    """A chamfered bar through (point, half width, half depth)."""
    front = Vector(front).normalized()
    rings = []
    for at, w, d in stations:
        k = min(c, w * 0.6, d * 0.6)
        pts = ((-w + k, -d), (w - k, -d), (w, -d + k), (w, d - k), (w - k, d), (-w + k, d), (-w, d - k), (-w, -d + k))
        rings.append([tuple(Vector(at) + XV * u + front * v) for u, v in pts])
    q.loft(ch, F, rings, True)


def drum(q, at, r, half):
    """A joint: a dark drum with steel bands, and on each side an olive cap, a bone ring and a ring of bolts."""
    prof = [(0, r * 0.8), (0.05, r), (0.2, r), (0.24, r * 0.84), (0.76, r * 0.84), (0.8, r), (0.95, r), (1, r * 0.8)]
    spun(q, "Hardware", at - XV * half, at + XV * half, prof, 28)
    for s in (-1, 1):
        e = at + XV * s * half
        spun(q, "Primary", e - XV * s * 0.1, e + XV * s * 0.45, [(0, r * 0.9), (0.6, r * 0.88), (1, r * 0.72)], 24)
        spun(q, "Accent", e + XV * s * 0.4, e + XV * s * 0.58, [(0, r * 0.52), (1, r * 0.5)], 20)
        spun(q, "Secondary", e + XV * s * 0.5, e + XV * s * 0.82, [(0, r * 0.4), (0.6, r * 0.38), (1, r * 0.25)], 16)
        boltring(q, e + XV * s * 0.46, Y, Z, r * 0.7, 6, 0.21)


def bar(q, a, b, r=0.22, ch="Detail"):
    pipe(q, ch, [a, b], r, 8, 1)


def thigh(p):
    # The square mount plate with its bolt rows.
    p.slab("Secondary", frame((0, 0, 24.0), X, Y), box(-4.9, -4.9, 4.9, 4.9, 1.3), 1.0, 0.22)
    p.slab("Hardware", frame((0, 0, 23.55), X, Y), box(-4.3, -4.3, 4.3, 4.3, 1.1), 0.5, 0.1)
    for s in (-1, 1):
        for f in (FR((0, s * 4.9, 24.5), (0, s, 0), Z), FR((s * 4.9, 0, 24.5), (s, 0, 0), Z)):
            row(p, f, (-3.2, 0), (3.2, 0), 0, 5, 0.22)
        f = FR((s * 4.55, 0, 21.9), (s, 0, 0), Z)
        p.slab("Secondary", f, [(-3.5, 2.1), (-2.4, -1.6), (-1.2, -2.6), (1.2, -2.6), (2.4, -1.6), (3.5, 2.1)], 0.7, 0.2)
        for u in (-2.3, 2.3):
            flush(p, f, u, 1.2, 0.7, 0.27)
    drum(p, Vector((0, 0, 21.0)), 2.6, 4.75)
    beam(p, "Hardware", [((0, 0, 19.5), 2.8, 2.6), ((0, 0, 11), 3.0, 2.8), ((0, 0, 3.5), 2.4, 2.0)], YV)
    # The armor in front.
    front = FR((0, 3.0, 11.6), Y, Z)
    p.slab("Secondary", front, box(-3.6, -7.0, 3.6, 7.0, 1.4), 0.55, 0.14)
    plate(p, front @ Matrix.Translation((0, 1.0, 0.55)), 7.0, 10.6, "Primary", 0.7, 1.6)
    stencil(p, front @ Matrix.Translation((0, 2.8, 0)), "05", 2.0, 1.45)
    chevrons(p, front @ Matrix.Translation((0, -0.6, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3, 1.6, 1.45)
    ribbed(p, front @ Matrix.Translation((0, -5.0, 0.55)), 5.6, 2.8, "Secondary", 0.6, 4)
    for u in (-1.6, 1.6):
        latch(p, front @ Matrix.Translation((u, -3.0, 1.2)), 0.85)
    # A ribbed cover with cooling fins behind.
    back = FR((0, -2.7, 11.6), (0, -1, 0), Z)
    ribbed(p, back @ Matrix.Translation((0, 2.6, 0)), 5.6, 6.6, "Primary", 0.7, 4)
    for i in range(6):
        z = 5.0 + i * 1.1
        beam(p, "Detail", [((0, -2.9, z), 2.8, 1.2), ((0, -2.9, z + 0.4), 2.8, 1.2)], YV, 0)
    # A shock absorber on each side.
    for s in (-1, 1):
        a, b = Vector((s * 4.7, -0.4, 19.6)), Vector((s * 4.7, 0.4, 4.0))
        spun(p, "Secondary", a, a.lerp(b, 0.34), [(0, 0.7), (0.15, 1.05), (1, 1.05)], 18)
        spun(p, "Detail", a.lerp(b, 0.34), b, [(0, 0.5), (1, 0.5)], 14)
        coil(p, "Detail", a.lerp(b, 0.38), a.lerp(b, 0.9), 0.85, 6, 0.24, 6, 12)
        for t in (0.34, 0.9):
            spun(p, "Accent", a.lerp(b, t), a.lerp(b, t + 0.05), [(0, 1.0), (0.3, 1.25), (0.7, 1.25), (1, 1.0)], 16)
        for at in (a, b):
            bar(p, at - XV * s * 2.0, at + XV * s * 0.7, 0.65, "Hardware")
            spun(p, "Detail", at + XV * s * 0.6, at + XV * s * 1.0, [(0, 0.45), (1, 0.35)], 6)
        eye(p, (s * 3.6, 2.4, 19.0), Z, 0.55, Y)
        braid(p, [(s * 2.4, -3.0, 18.6), (s * 3.3, -4.6, 14.0), (s * 3.4, -4.6, 8.0), (s * 2.4, -2.4, 4.2)], 0.3, "Accent")


def shin(p):
    drum(p, KNEE, 2.4, 4.8)
    # The knee guard.
    guard = FR((0, 3.5, 1.6), Y, Z)
    p.slab("Secondary", guard, [(-2.5, -2.6), (2.5, -2.6), (3.2, 0.6), (1.6, 3.2), (-1.6, 3.2), (-3.2, 0.6)], 0.6, 0.16)
    p.slab(
        "Primary",
        guard @ Matrix.Translation((0, 0, 0.55)),
        [(-1.9, -2.1), (1.9, -2.1), (2.5, 0.5), (1.2, 2.5), (-1.2, 2.5), (-2.5, 0.5)],
        0.6,
        0.25,
    )
    for u in (-1.5, 0, 1.5):
        flush(p, guard, u, -1.4, 1.15, 0.22)
    for s in (-1, 1):
        bar(p, (s * 2.6, 0, 1.6), (s * 2.6, 3.7, 1.6), 0.5, "Hardware")
    # The boot: a dark core that gets wider down, armored in front, at the sides and behind.
    beam(p, "Hardware", [((0, 0, 0), 2.2, 1.8), ((0, 0, -7), 3.0, 2.8), ((0, 0, -13), 3.7, 3.2)], YV)
    f = FR((0, 3.45, -6.7), (0, 1, 0.1), Z)
    out = [(-4.4, -6.3), (4.4, -6.3), (4.7, -3.6), (2.9, 4.8), (1.4, 5.6), (-1.4, 5.6), (-2.9, 4.8), (-4.7, -3.6)]
    p.slab("Secondary", f, [(u * 1.07, v * 1.04) for u, v in out], 0.45, 0.12)
    p.slab("Primary", f @ Matrix.Translation((0, 0, 0.4)), out, 0.7, 0.24)
    ribbed(p, f @ Matrix.Translation((0, -3.3, 1.05)), 5.0, 3.0, "Secondary", 0.3, 4)
    stencil(p, f @ Matrix.Translation((0, 1.6, 0)), "51", 1.5, 1.15)
    p.slab("Accent", f @ Matrix.Translation((0, -0.6, 1.08)), box(-2.6, -0.3, 2.6, 0.3, 0.1), 0.12, 0.02)
    for s in (-1, 1):
        row(p, f, (s * 4.05, -5.2), (s * 2.4, 4.4), 1.1, 7, 0.2)
        latch(p, f @ Matrix.Translation((s * 1.6, 4.0, 1.05)), 0.75)
        side = FR((s * 3.75, -0.3, -7.2), (s, 0, -0.1), Z)
        plate(p, side, 5.2, 9.6, "Primary", 0.7, 1.4, raise_=False)
        ribbed(p, side @ Matrix.Translation((0, -1.0, 0.6)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 4.6, 2.9, "Secondary", 0.3, 4)
        eye(p, (s * 3.7, -0.3, -1.6), (s * 0.5, 0, 1), 0.5, Y)
        a, b = Vector((s * 1.8, -4.1, 0.2)), Vector((s * 2.2, -4.4, -11.6))
        p.piston(a, b, 0.75, 0.5)
        for at in (a, b):
            bar(p, at, at + YV * 2.0, 0.6, "Hardware")
        braid(p, [(s * 0.6, -2.6, 0.6), (s * 0.7, -5.0, -3.6), (s * 0.8, -4.8, -8.6), (s * 0.8, -3.2, -11.6)], 0.28, "Accent")


def foot(p):
    drum(p, ANKLE, 2.0, 4.2)
    # The truck: a spine over both wheels and a forked arm on each side down to the axles.
    beam(p, "Hardware", [((0, 0, -14), 2.4, 1.6), ((0, 0, -17.4), 2.6, 1.4)], YV)
    for s in (-1, 1):
        f = FR((s * 2.75, 0, 0), (s, 0, 0), Z)
        arm = [
            (-5.0, -22.4),
            (-3.2, -22.4),
            (-0.9, -19.2),
            (0.9, -19.2),
            (3.2, -22.4),
            (5.0, -22.4),
            (4.7, -20.2),
            (2.0, -14.6),
            (-2.0, -14.6),
            (-4.7, -20.2),
        ]
        p.slab("Secondary", f, arm, 0.8, 0.2)
        p.slab("Primary", f @ Matrix.Translation((0, 0, 0.75)), [(-2.0, -19.0), (2.0, -19.0), (1.5, -15.4), (-1.5, -15.4)], 0.5, 0.18)
        p.slab("Accent", f @ Matrix.Translation((0, 0, 1.2)), box(-1.0, -17.4, 1.0, -16.9, 0.1), 0.12, 0.02)
        for u in (-1.2, 1.2):
            flush(p, f, u, -18.3, 1.25, 0.24)
        for y in AXLES:
            spun(p, "Detail", (s * 3.4, y, WZ), (s * 4.3, y, WZ), [(0, 1.15), (0.6, 1.05), (1, 0.7)], 16)
            boltring(p, (s * 3.6, y, WZ), Y, Z, 0.9, 5, 0.18)
    # A mudguard over each wheel.
    for y in AXLES:
        angles = [math.radians(36 + i * 18) for i in range(7)]
        ring_ = lambda r: [(y + math.cos(a) * r, WZ + math.sin(a) * r) for a in angles]
        inner, outer = ring_(4.15), ring_(4.65)
        rings = [[(-3.0, *i), (3.0, *i), (3.0, *o), (-3.0, *o)] for i, o in zip(inner, outer)]
        p.loft("Primary", F, rings, True)
        for s in (-1, 1):
            pipe(p, "Secondary", [(s * 3.05, a, b) for a, b in ring_(4.45)], 0.3, 6, 1)


def wheel(p):
    """Built around its axle, which lies along x."""
    tire = [
        (0, 2.7),
        (0, 3.3),
        (0.12, 3.8),
        (0.3, 3.8),
        (0.32, 3.55),
        (0.4, 3.55),
        (0.42, 3.8),
        (0.58, 3.8),
        (0.6, 3.55),
        (0.68, 3.55),
        (0.7, 3.8),
        (0.88, 3.8),
        (1, 3.3),
        (1, 2.7),
        (0, 2.7),
    ]
    spun(p, "Hardware", (-2.5, 0, 0), (2.5, 0, 0), tire, 24)
    for s in (-1, 1):
        e = XV * s
        spun(p, "Primary", e * 1.7, e * 2.65, [(0, 3.0), (1, 2.85), (1, 2.45), (0.3, 2.2)], 24)
        spun(p, "Secondary", e * 1.5, e * 2.0, [(0, 2.5), (1, 2.4)], 20)
        for i in range(5):
            a = TAU * i / 5
            d = Vector((0, math.cos(a), math.sin(a)))
            bar(p, e * 2.25 + d * 0.8, e * 2.25 + d * 2.55, 0.42, "Primary")
        spun(p, "Accent", e * 2.0, e * 2.7, [(0, 1.15), (1, 0.95)], 16)
        boltring(p, e * 2.7, Y, Z, 0.65, 5, 0.18)


def build():
    b = Remake("MilitarySkateLeg", (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    nodes = {name: b.node(name) for name in ("thigh", "shin", "foot")}
    thigh(nodes["thigh"])
    shin(nodes["shin"])
    foot(nodes["foot"])
    for name, y in zip(("wheels1", "wheels2"), AXLES):
        wheel(b.node(name, at=(0, y, WZ)))
    return b
