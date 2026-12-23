"""Siege skate leg: stepped slab armor, shock absorbers beside the thigh, a boot of a shin and two riveted iron wheels in a forked truck.
The joints are those of src/shared/LegSkin.luau: knee = 2, ankle = -14. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
PLAIN = 9000
MESHES = {
    **{
        f"{mesh}.{piece.title()}": [(piece, colors)]
        for piece in ("thigh", "shin")
        for mesh, colors in (
            ("Primary", ("Primary",)),
            ("Secondary", ("Secondary",)),
            ("Accent", ("Accent",)),
            ("Hardware", ("Hardware", "Detail")),
        )
    },
    "Primary.Foot": [("foot", ("Primary",))],
    "Hardware.Foot": [("foot", ("Hardware", "Detail"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE, AXLE = 20.7, 2.0, -14.0, -21.2
FRONT = Vector((0, 1, 0))


def drum(p, z, r, half, ch="Secondary"):
    """A round joint across the leg: dark core, thick keyed bands and a riveted cap on each side."""
    at = Vector((0, 0, z))
    spun(p, "Hardware", at - X * half, at + X * half, [(0, r * 0.8), (0.06, r), (0.94, r), (1, r * 0.8)], 24)
    for s in (-1, 1):
        keyring(p, at + X * s * (half - 0.55), X, r + 0.05, 0.9, r * 0.4, 6, ch, 0.3, 24)
        end = at + X * s * half
        spun(p, "Primary", end - X * s * 0.1, end + X * s * 0.55, [(0, r * 0.68), (0.6, r * 0.68), (1, r * 0.55)], 20)
        hugerivet(p, end + X * s * 0.55, X * s, r * 0.25)
        for i in range(6):
            t = TAU * i / 6 + 0.5
            hugerivet(p, end + X * s * 0.55 + (Y * math.cos(t) + Z * math.sin(t)) * r * 0.43, X * s, r * 0.1, "Detail")


def front(p, y, outline, th=0.75, layers=("Primary", "Secondary"), step=0.5, way=1):
    """Stepped armor that faces forward (way = 1) or back. The outline is in (x, z) and the same left and right."""
    fr = face(Vector((0, y, 0)), X, Z, FRONT * way)
    return fr, stack(p, fr, outline, layers, th, step, 0)


def thigh(p):
    p.slab("Primary", frame(Vector((0, 0, 23.75)), X, Y), box(-5.6, -5.4, 5.6, 5.4, 1.4), 1.25, 0.28)
    for x in (-4.4, 4.4):
        for y in (-4.1, 4.1):
            hugerivet(p, (x, y, 24.7), Z, 0.36)
    for s in (-1, 1):
        p.slab(
            "Secondary",
            frame(Vector((s * 4.75 - 0.4, 0, 0)), Y, Z),
            [(-3.3, 23.8), (-2.0, 19.8), (0, 19.0), (2.0, 19.8), (3.3, 23.8)],
            0.8,
            0.2,
        )
        hugerivet(p, (s * 5.15, 0, HIP), X * s, 0.62)
    drum(p, HIP, 3.0, 4.3)
    p.slab("Hardware", frame(Vector((0, 1.6, 0)), X, Z), box(-2.5, KNEE + 1.5, 2.5, HIP - 1.5, 0.6), 3.2, 0.25)
    # front armor in three layers
    fr, z = front(p, 1.5, [(-2.8, 5.2), (2.8, 5.2), (4.3, 7.0), (4.8, 15.0), (3.2, 17.8), (-3.2, 17.8), (-4.8, 15.0), (-4.3, 7.0)])
    for x in (-3.1, 3.1):
        for h in (7.0, 10.4, 14.4):
            hugerivet(p, fr @ Vector((x, h, 0.75)), Y, 0.34)
    z2 = stack(p, fr @ Matrix.Translation((0, 0, z - 0.05)), box(-2.0, 7.2, 2.0, 15.8, 0.9), ("Primary",), 0.6, 0.3, 0)
    for h in (8.6, 11.5, 14.4):
        hugerivet(p, fr @ Vector((0, h, z + z2 - 0.05)), Y, 0.48)
    for h in (6.2, 16.6):
        p.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.1)), box(-2.6, h - 0.3, 2.6, h + 0.3, 0.15), 0.22, 0.06)
    scars(p, fr @ Matrix.Translation((-1.2, 10, 0)), 2, 0.2, 2.0, z + z2, 4)
    # back armor
    fr, z = front(p, -1.5, box(-3.0, 5.6, 3.0, 17.2, 1.2), way=-1)
    for x in (-1.6, 1.6):
        for h in (7.4, 11.4, 15.4):
            hugerivet(p, fr @ Vector((x, h, z)), -Y, 0.42)
    # a shock absorber on each side, on blocks
    for s in (-1, 1):
        absorber(p, Vector((s * 4.55, -0.4, 4.4)), Vector((s * 4.55, -0.4, 18.0)), 0.95)
        for h in (4.4, 18.0):
            p.slab("Primary", frame(Vector((s * 3.2 - 1.0, -1.0, h - 0.8)), X, Y), box(0, 0, 2.0, 2.0, 0.4), 1.6, 0.2)


def shin(p):
    drum(p, KNEE, 2.9, 4.3)
    p.slab("Hardware", frame(Vector((0, 1.9, 0)), X, Z), box(-2.4, ANKLE + 0.8, 2.4, KNEE - 1.0, 0.6), 3.8, 0.25)
    # knee guard
    fr, z = front(p, 2.6, [(-1.6, -0.2), (1.6, -0.2), (3.3, 1.4), (3.3, 3.4), (1.8, 5.0), (-1.8, 5.0), (-3.3, 3.4), (-3.3, 1.4)])
    for x in (-1.7, 1.7):
        for h in (1.2, 3.6):
            hugerivet(p, fr @ Vector((x, h, z)), Y, 0.4)
    p.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.1)), box(-2.2, 2.1, 2.2, 2.7, 0.15), 0.22, 0.06)
    # the boot: wider toward the bottom
    o = [(-5.0, -13.6), (5.0, -13.6), (5.4, -11.8), (3.4, -2.8), (2.2, -1.6), (-2.2, -1.6), (-3.4, -2.8), (-5.4, -11.8)]
    fr, z = front(p, 2.0, o)
    for x, h in ((-2.3, -3.2), (2.3, -3.2), (-3.2, -7.4), (3.2, -7.4), (-4.1, -12.2), (4.1, -12.2)):
        hugerivet(p, fr @ Vector((x, h, 0.75)), Y, 0.4)
    z2 = stack(
        p, fr @ Matrix.Translation((0, 0, z - 0.05)), [(-2.7, -12.0), (2.7, -12.0), (1.4, -4.0), (-1.4, -4.0)], ("Primary",), 0.55, 0.3, 0
    )
    for h in (-5.4, -8.0, -10.6):
        hugerivet(p, fr @ Vector((0, h, z + z2 - 0.05)), Y, 0.48)
    p.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.1)), box(-3.0, -3.4, 3.0, -2.8, 0.15), 0.22, 0.06)
    scars(p, fr @ Matrix.Translation((2.5, -10, 0)), 2, 0.3, 1.5, z, 9)
    fr, z = front(p, -1.9, [(-4.6, -13.4), (4.6, -13.4), (3.0, -2.4), (-3.0, -2.4)], way=-1)
    for x, h in ((-1.8, -4.2), (1.8, -4.2), (-3.0, -11.8), (3.0, -11.8), (0, -8)):
        hugerivet(p, fr @ Vector((x, h, z)), -Y, 0.45)
    # flanks: a buttress rib low down and a slab, with pipes behind
    for s in (-1, 1):
        side = face(Vector((s * 2.3, 0, 0)), Y, Z, X * s)
        o = [(-2.0, -13.4), (2.0, -13.4), (2.0, -5.0), (1.0, -3.4), (-1.0, -3.4), (-2.0, -5.0)]
        flip = 1 if (side.to_3x3() @ X).y > 0 else -1
        o = [(u * flip, v) for u, v in o] if flip > 0 else [(u * flip, v) for u, v in o][::-1]
        z = stack(p, side, o, ("Primary", "Secondary"), 0.65, 0.45, 0)
        for h in (-5.6, -8.6, -11.6):
            hugerivet(p, side @ Vector((0, h, z)), X * s, 0.48)
        p.slab("Accent", side @ Matrix.Translation((0, 0, z - 0.08)), box(-1.3, -10.4, 1.3, -9.8), 0.2, 0.05)
        pipe(
            p,
            "Detail",
            [Vector((s * 2.6, -1.6, 0.8)), Vector((s * 3.4, -2.9, -2.5)), Vector((s * 3.4, -2.9, -9)), Vector((s * 2.6, -2.0, -12.5))],
            0.42,
            8,
            3,
        )
        for h in (-4.0, -8.0):
            spun(p, "Hardware", Vector((s * 3.4, -2.9, h)), Vector((s * 3.4, -2.9, h - 0.6)), [(0, 0.66), (1, 0.66)], 12)


def foot(p):
    at = Vector((0, 0, ANKLE))
    spun(p, "Hardware", at - X * 3.9, at + X * 3.9, [(0, 1.6), (0.08, 2.0), (0.92, 2.0), (1, 1.6)], 24)
    for s in (-1, 1):
        spun(p, "Primary", at + X * s * 3.7, at + X * s * 4.6, [(0, 1.7), (0.6, 1.7), (1, 1.4)], 20)
        hugerivet(p, (s * 4.6, 0, ANKLE), X * s, 0.75, "Detail")
    # the truck: a deck over both wheels and a thick beam on each side from axle to axle
    p.slab("Primary", frame(Vector((0, 0, -16.7)), X, Y), box(-3.6, -2.4, 3.6, 2.4, 0.7), 1.2, 0.3)
    p.slab("Hardware", frame(Vector((0, 0, -16.6)), X, Y), box(-2.4, -1.6, 2.4, 1.6, 0.4), 1.8, 0.2)
    for s in (-1, 1):
        x0 = 2.85 if s > 0 else -3.95
        beam = [
            (-5.3, -22.2),
            (-3.0, -22.2),
            (-1.4, -19.6),
            (1.4, -19.6),
            (3.0, -22.2),
            (5.3, -22.2),
            (5.3, -20.2),
            (2.6, -16.2),
            (1.8, -14.0),
            (-1.8, -14.0),
            (-2.6, -16.2),
            (-5.3, -20.2),
        ]
        p.slab("Primary", frame(Vector((x0, 0, 0)), Y, Z), beam, 1.1, 0.25)
        for y in (-4.1, 4.1):
            spun(p, "Hardware", Vector((s * 3.8, y, AXLE)), Vector((s * 4.7, y, AXLE)), [(0, 1.25), (0.7, 1.25), (1, 1.0)], 16)
            hugerivet(p, (s * 4.7, y, AXLE), X * s, 0.7, "Detail")
        for y, h in ((0, -18.0), (-2.2, -17.2), (2.2, -17.2)):
            hugerivet(p, (s * 3.95, y, h), X * s, 0.45, "Detail")
    for y in (-4.1, 4.1):
        spun(p, "Detail", Vector((-3.4, y, AXLE)), Vector((3.4, y, AXLE)), [(0, 0.6), (1, 0.6)], 14)
        # mudguard: two layers over the wheel, with a stay to the beam
        place = frame(Vector((0, y, AXLE)), Y, Z)
        a0, a1 = math.radians(42), math.radians(138)
        arc(p, "Primary", place, 4.25, 4.95, a0, a1, -2.9, 2.9, 0.2, 10)
        arc(p, "Hardware", place, 4.9, 5.1, a0 + 0.12, a1 - 0.12, -2.0, 2.0, 0.06, 10)
        arc(p, "Primary", place, 5.05, 5.55, a0 + 0.2, a1 - 0.2, -2.4, 2.4, 0.16, 10)
        for a in (math.radians(68), math.radians(112)):
            for x in (-1.5, 1.5):
                n = Vector((0, math.cos(a), math.sin(a)))
                hugerivet(p, Vector((x, y, AXLE)) + n * 5.55, n, 0.36, "Detail")
        for x in (-2.6, 2.6):
            p.slab(
                "Hardware",
                frame(Vector((x - 0.3, 0, 0)), Y, Z),
                box(min(y * 0.3, y * 0.75), -17.2, max(y * 0.3, y * 0.75), -16.0, 0.2),
                0.6,
                0.12,
            )


def wheel(w):
    """A solid iron wheel around its axle: a thick tire with keyed cleats, six spokes and a bolted hub on both faces."""
    o = Vector((0, 0, 0))
    spun(w, "Hardware", -X * 2.5, X * 2.5, [(0, 3.0), (0.07, 3.6), (0.93, 3.6), (1, 3.0)], 32)
    for i in range(12):
        a = TAU * i / 12
        arc(w, "Primary", frame(o, Y, Z), 3.35, 3.8, a - 0.19, a + 0.19, -2.3, 2.3, 0.14, 3)
    for s in (-1, 1):
        keyring(w, X * s * 2.4, X, 2.95, 0.5, 0.7, 0, "Secondary", 0, 32)
        side = face(X * s * 2.3, Y, Z, X * s)
        for i in range(6):
            m = side @ Matrix.Rotation(TAU * i / 6, 4, "Z")
            w.slab("Secondary", m, [(0.6, -0.55), (2.5, -0.35), (2.5, 0.35), (0.6, 0.55)], 0.55, 0.14)
            hugerivet(w, m @ Vector((1.85, 0, 0.55)), X * s, 0.28, "Detail")
        spun(w, "Primary", X * s * 2.3, X * s * 3.15, [(0, 1.15), (0.7, 1.15), (1, 0.9)], 18)
        hugerivet(w, X * s * 3.15, X * s, 0.5)


def build():
    b = Remake("SiegeSkateLeg", (12, 16, 50), PAINT, MESHES)
    look(b, **LOOK)
    for name, make, at in (
        ("thigh", thigh, (0, 0, HIP)),
        ("shin", shin, (0, 0, KNEE)),
        ("foot", foot, (0, 0, ANKLE)),
    ):
        node = b.node(name)
        node.bevel = 0
        make(node)
    for name, y in (("wheels1", 4.1), ("wheels2", -4.1)):
        node = b.node(name, at=(0, y, AXLE))
        node.bevel = 0
        wheel(node)
    return b
