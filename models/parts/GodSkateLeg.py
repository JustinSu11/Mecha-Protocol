"""God skate leg, "Winged Sandal": the talaria of a messenger god, made for a machine. A broad golden sandal with a layered sole,
buckled crimson straps and open toes of dark steel runs on two marble and gold wheels. A large white wing with gold quills rises
from each ankle. A muscled golden greave is tied on with two crossing laces of lightning, and the thigh is a small marble temple
that keeps a captured bolt.

Real pieces: greaves (knemides) follow the muscles of the calf and often carry a figure at the knee, such as a gorgon (ours is a lion)
(https://www.metmuseum.org/art/collection/search/256033), and the talaria are sandals with small wings at the ankle
(https://en.wikipedia.org/wiki/Talaria)."""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#f1ede2", Secondary="#a30f2a", Accent="#eaa83c", Hardware="#24252e", Detail="#b9bfc8", Gold="#f5b93e", Ivory="#e9e2cf"
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Ivory"))],
    "Accent.Thigh": [("thigh", ("Accent", "Gold"))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware", "Detail"))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary", "Ivory"))],
    "Accent.Shin": [("shin", ("Accent", "Gold"))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware", "Detail"))],
    "Glow.Shin": [("shin", ("Glow",))],
    # the two wings, with their gold quills, are a mesh of their own so that they can beat
    "Primary.Foot": [("wings", None)],
    "Accent.Foot": [("foot", ("Accent", "Gold", "Primary", "Ivory"))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware", "Detail"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
GLOW = "#ff9a10"
PLAIN = 9000

KNEE, ANKLE = 3.0, -13.0
AXLE, RADIUS, APART = -21.5, 3.4, 4.3
V3 = Vector


def charge(point, _facing):
    """Lightning: gold with white hot patches and darker orange stretches, so that it never is one flat color."""
    k = flicker(point, 0.55)
    if k > 0.72:
        return (1.0, 0.92, 0.5)
    if k > 0.42:
        return (0.95, 0.55, 0.05)
    return (0.6, 0.16, 0.0)


SHADES = {"Glow": charge}


def drum(p, z, half, r, ch="Gold"):
    """A joint across the leg with a golden rosette on each side."""
    spun(
        p,
        "Hardware",
        (-half, 0, z),
        (half, 0, z),
        [(0, r * 0.75), (0.08, r), (0.25, r), (0.3, r * 0.8), (0.7, r * 0.8), (0.75, r), (0.92, r), (1, r * 0.75)],
        28,
    )
    for s in (-1, 1):
        spun(p, ch, (s * (half - 0.1), 0, z), (s * (half + 0.4), 0, z), [(0, r * 0.8), (0.5, r * 0.82), (1, r * 0.6)], 24)
        spun(p, "Secondary", (s * (half + 0.3), 0, z), (s * (half + 0.6), 0, z), [(0, r * 0.45), (1, r * 0.4)], 20)
        spun(p, ch, (s * (half + 0.5), 0, z), (s * (half + 0.85), 0, z), [(0, r * 0.22), (1, r * 0.1)], 12)
        for i in range(8):
            a = TAU * i / 8
            spun(
                p,
                "Detail",
                (s * (half + 0.3), math.sin(a) * r * 0.66, z + math.cos(a) * r * 0.66),
                (s * (half + 0.65), math.sin(a) * r * 0.66, z + math.cos(a) * r * 0.66),
                [(0, 0.22), (1, 0.13)],
                8,
            )


def meander(p, ch, path, size, r=0.14):
    """A Greek key border: little hooks side by side along a line of places (each a function of a small step right and up)."""
    for at in path:
        pts = [(-0.5, -0.4), (-0.5, 0.4), (0.35, 0.4), (0.35, -0.1), (-0.1, -0.1)]
        pipe(p, ch, [at(u * size, v * size) for u, v in pts], r, 5, 1)
        pipe(p, ch, [at(-0.5 * size, -0.4 * size), at(0.6 * size, -0.4 * size)], r, 5, 1)


def bend(p, curve_):
    """Leans a piece: `curve_` is (z, how far forward) from top to bottom. It makes the knee stand out in front."""
    for mesh in p.mesh.values():
        for v in mesh.verts:
            for (z0, y0), (z1, y1) in zip(curve_, curve_[1:]):
                if z0 >= v.co.z >= z1:
                    v.co.y += y0 + (y1 - y0) * (z0 - v.co.z) / (z0 - z1)
                    break


def thigh(p):
    # The mount and the hip.
    p.slab("Hardware", frame((0, 0, 24.0), X, Y), box(-5.0, -4.2, 5.0, 4.2, 1.4), 1.0, 0.3)
    p.slab("Gold", frame((0, 0, 23.5), X, Y), box(-4.6, -3.8, 4.6, 3.8, 1.2), 0.55, 0.18)
    for x in (-3.8, 3.8):
        for y in (-3.0, 3.0):
            p.bolt(frame((x, y, 25.0), X, Y), 0, 0, -0.05, 0.42, "Detail")
    # Dark steel rams behind, from the hip to the knee, with gold collars.
    for x in (-2.4, 2.4):
        a, b = V3((x, -3.6, 20.2)), V3((x, -2.8, KNEE + 1.0))
        spun(p, "Hardware", a, a.lerp(b, 0.55), [(0, 1.05), (0.1, 1.25), (0.9, 1.25), (1, 1.05)], 18)
        spun(p, "Detail", a.lerp(b, 0.5), b, [(0, 0.75), (1, 0.75)], 16)
        for t in (0.08, 0.5, 0.95):
            spun(p, "Gold", a.lerp(b, t - 0.025), a.lerp(b, t + 0.025), [(0, 1.3), (0.5, 1.55), (1, 1.3)], 18)
    spun(p, "Hardware", (0, -0.8, 20.0), (0, -0.4, KNEE), [(0, 2.0), (0.5, 1.5), (1, 2.0)], 16)

    # The little temple: a stepped base, four fluted columns, an architrave and a gabled roof, open to the front.
    for z, w, d, ch in ((6.2, 3.7, 1.9, "Primary"), (7.0, 4.2, 2.3, "Gold"), (7.55, 4.45, 2.5, "Primary")):
        p.slab(ch, frame((0, 3.1, z), X, Y), box(-w, -d, w, d, 0.5), 0.65, 0.18)
    for x in (-3.55, 3.55):
        for y in (1.7, 4.9):
            spun(p, "Primary", (x, y, 8.1), (x, y, 16.0), [(0, 0.78), (0.06, 0.62), (0.5, 0.68), (0.94, 0.52), (1, 0.72)], 16)
            for i in range(6):
                a = TAU * i / 6
                pipe(
                    p,
                    "Ivory",
                    [(x + math.cos(a) * 0.62, y + math.sin(a) * 0.62, 8.6), (x + math.cos(a) * 0.52, y + math.sin(a) * 0.52, 15.5)],
                    0.13,
                    5,
                    1,
                )
            for z in (8.25, 15.75):
                spun(p, "Gold", (x, y, z - 0.25), (x, y, z + 0.25), [(0, 0.8), (0.5, 0.95), (1, 0.8)], 16)
    p.slab("Gold", frame((0, 3.2, 16.0), X, Y), box(-4.6, -2.4, 4.6, 2.4, 0.4), 0.55, 0.14)
    p.slab("Primary", frame((0, 3.2, 16.5), X, Y), box(-4.4, -2.2, 4.4, 2.2, 0.4), 0.85, 0.2)
    meander(p, "Gold", [lambda u, v, x=x: (x + u, 5.55, 16.92 + v) for x in (-3.3, -1.65, 0, 1.65, 3.3)], 0.85, 0.11)
    front = face((0, 3.3, 17.35), X, Z, (0, 1, 0))
    gable = [(-4.7, 0), (4.7, 0), (0, 2.7)]
    p.slab("Secondary", face((0, 1.2, 17.35), X, Z, (0, 1, 0)), gable, 4.0, 0.15)
    for s in (-1, 1):
        pipe(p, "Gold", [(s * 4.85, 5.35, 17.4), (0, 5.35, 20.2)], 0.36, 8, 1)
        pipe(p, "Primary", [(s * 4.75, 3.2, 17.55), (0, 3.2, 20.35)], 0.45, 8, 1)
        spun(p, "Gold", (s * 4.6, 5.1, 17.6), (s * 4.95, 5.1, 18.9), [(0, 0.6), (0.6, 0.35), (1, 0.06)], 10)
    # a sun in the gable
    spun(p, "Gold", front @ V3((0, 1.0, 1.9)), front @ V3((0, 1.0, 2.35)), [(0, 0.75), (1, 0.5)], 18)
    for i in range(10):
        a = TAU * i / 10
        pipe(
            p,
            "Gold",
            [(math.cos(a) * 0.8, 5.45, 18.35 + math.sin(a) * 0.8), (math.cos(a) * 1.25, 5.4, 18.35 + math.sin(a) * 1.2)],
            0.12,
            5,
            1,
        )
    spun(p, "Gold", (0, 4.2, 20.1), (0, 4.2, 21.6), [(0, 0.5), (0.3, 0.75), (0.6, 0.35), (1, 0.08)], 12)

    # The captured bolt: a thick jagged flash standing between the columns, before a dark niche with a gold arch.
    p.slab("Hardware", face((0, 0.9, 12.0), X, Z, (0, 1, 0)), box(-3.1, -3.9, 3.1, 3.9, 1.0), 0.8, 0.2)
    bolt = [(0.5, 3.8), (2.0, 3.8), (0.5, 0.9), (1.9, 0.9), (-1.1, -3.9), (-0.2, -0.6), (-1.8, -0.6)]
    p.slab("Glow", face((0, 3.0, 12.0), X, Z, (0, 1, 0)), bolt, 0.85, 0.22)
    p.slab("Glow", face((-0.42, 3.4, 12.0), Y, Z, (1, 0, 0)), [(x * 0.75, z) for x, z in bolt], 0.85, 0.22)
    for z in (10.2, 13.6):
        pipe(p, "Hardware", [(math.sin(TAU * i / 18) * 2.3, 3.2 + math.cos(TAU * i / 18) * 1.25, z) for i in range(19)], 0.16, 5, 1)
    for z in (15.6, 8.4):
        spun(p, "Gold", (0, 3.6, z + 0.35), (0, 3.6, z - 0.35), [(0, 0.9), (0.5, 1.15), (1, 0.7)], 14)
    for s in (-1, 1):
        pipe(
            p,
            "Glow",
            [(s * 2.7, 1.9, 9.0), (s * 1.9, 2.0, 10.6), (s * 2.6, 2.0, 11.6), (s * 1.8, 2.0, 13.4), (s * 2.7, 1.9, 14.8)],
            0.17,
            5,
            1,
        )

    # Marble side plates with gold edges, a red enamel field and a laurel rosette.
    for s in (-1, 1):
        side = face((s * 4.3, 0, 0), Y, Z, (s, 0, 0))
        out = [(-4.6, 19.4), (0.2, 19.8), (0.9, 15.8), (0.4, 8.0), (-1.6, 5.4), (-3.6, 8.4), (-5.2, 15.6)]
        out = [(side.inverted() @ V3((s * 4.3, y, z))).xy[:] for y, z in out]
        p.slab("Primary", side, out, 0.8, 0.28)
        rim = [side @ V3((x, y, 0.85)) for x, y in out + out[:1]]
        pipe(p, "Gold", rim, 0.3, 8, 1)
        field = [(y, z) for y, z in ((-3.9, 18.0), (-0.6, 18.3), (-0.3, 13.6), (-3.6, 12.6), (-4.4, 15.6))]
        p.slab("Secondary", side, [(side.inverted() @ V3((s * 4.3, y, z))).xy[:] for y, z in field], 1.15, 0.15)
        spun(p, "Gold", (s * 5.3, -2.3, 15.6), (s * 5.8, -2.3, 15.6), [(0, 0.85), (0.6, 0.6), (1, 0.2)], 16)
        for i in range(10):
            a = TAU * i / 10
            c = V3((s * 5.5, -2.3 + math.cos(a) * 1.45, 15.6 + math.sin(a) * 1.45))
            d = V3((0, -math.sin(a + 0.5), math.cos(a + 0.5)))
            spun(p, "Gold", c - d * 0.55, c + d * 0.55, [(0, 0.05), (0.5, 0.34), (1, 0.05)], 8)
        for y, z in ((-3.9, 8.8), (-1.4, 6.8), (0.1, 18.9), (-4.4, 18.6)):
            p.bolt(side, *(side.inverted() @ V3((s * 4.3, y, z))).xy[:], 0.85, 0.3, "Detail")
        # the sash: deep red cloth folds falling from the roof to the back of the knee
        for i, off in enumerate((0, 0.75, 1.5)):
            pipe(
                p,
                "Secondary",
                [
                    (s * 4.7, 1.5 - off * 0.3, 16.2 - off),
                    (s * 5.35, -0.8 - off * 0.5, 11.4 - off),
                    (s * 4.9, -3.6 - off * 0.3, 9.8 - off),
                    (s * 4.0, -4.6, 6.0 - off * 0.6),
                ],
                lambda t: 0.55 + 0.2 * math.sin(t * 9),
                8,
                6,
            )
    # A marble guard behind the rams with a gold spine of leaves.
    back = face((0, -4.7, 0), X, Z, (0, -1, 0))
    guard = [(-2.3, 18.2), (2.3, 18.2), (3.0, 14.5), (1.8, 8.6), (0, 6.8), (-1.8, 8.6), (-3.0, 14.5)]
    p.slab("Primary", back, guard, 0.8, 0.25)
    pipe(p, "Gold", [back @ V3((x, y, 0.85)) for x, y in guard + guard[:1]], 0.28, 6, 1)
    p.slab("Secondary", back, [(-1.2, 16.6), (1.2, 16.6), (1.6, 14.0), (0, 9.2), (-1.6, 14.0)], 1.1, 0.15)
    for i in range(5):
        z = 10.4 + i * 1.35
        for s in (-1, 1):
            spun(p, "Gold", (0, -5.95, z), (s * 1.25, -5.95, z + 1.1), [(0, 0.1), (0.5, 0.42), (1, 0.04)], 8)
    bend(p, ((26, 0), (21.5, 0), (17.5, -1.3), (7.0, 2.1), (3.0, 1.3), (0, 1.0)))
    drum(p, 21.0, 3.7, 2.2)
    drum(p, KNEE, 3.8, 2.1)


# The greave's cross sections from top to bottom: z, half width, front, back.
CALF = (
    (1.2, 3.3, 4.4, -1.6),
    (-0.8, 4.2, 4.9, -2.7),
    (-3.4, 4.5, 4.7, -3.3),
    (-6.4, 3.6, 4.0, -2.6),
    (-9.4, 2.7, 3.2, -1.9),
    (-11.2, 3.0, 3.4, -1.9),
)


def calf(z):
    for a, b in zip(CALF, CALF[1:]):
        if z >= b[0]:
            t = min(1, max(0, (a[0] - z) / (a[0] - b[0])))
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    return CALF[-1][1:]


def around(z, a, out=0.0):
    """A point on the surface of the shin, at an angle from the front."""
    w, front, back = calf(z)
    c = math.cos(a)
    return V3((math.sin(a) * (w + out), c * ((front + out) if c > 0 else (-back + out)), z))


def shin(p):
    # Dark steel under the greave.
    spun(p, "Hardware", (0, 0, KNEE - 0.4), (0, 0, ANKLE + 0.6), [(0, 1.8), (0.3, 2.3), (1, 1.5)], 20)
    rings = [[tuple(around(z, TAU * i / 32, -0.55)) for i in range(32)] for z, *_ in CALF]
    p.loft("Hardware", FLAT, rings)
    # The golden greave: a muscled shell over the front and sides, with a ridge down the shin bone.
    shell_ = []
    for z, *_ in CALF:
        outer = []
        for i in range(21):
            a = -2.0 + 4.0 * i / 20
            muscle = 0.45 * math.exp(-(((abs(a) - 0.75) / 0.3) ** 2)) * math.exp(-(((z + 2.8) / 3.0) ** 2)) + 0.35 * math.exp(
                -((a / 0.13) ** 2)
            )
            outer.append(tuple(around(z, a, muscle)))
        shell_.append(outer + [tuple(around(z, -2.0 + 4.0 * i / 20, -0.9)) for i in range(20, -1, -1)])
    p.loft("Gold", FLAT, shell_)
    for z in (0.9, -10.9):
        pipe(p, "Gold", [around(z, -2.0 + 4.0 * i / 24, 0.3) for i in range(25)], 0.38, 8, 1)
        pipe(p, "Secondary", [around(z - 0.62 if z > 0 else z + 0.62, -2.0 + 4.0 * i / 24, 0.12) for i in range(25)], 0.26, 6, 1)
    for s in (-1, 1):
        pipe(p, "Gold", [around(z, s * 2.0, 0.2) for z, *_ in CALF], 0.34, 8, 3)
    # meander borders
    for z in (-0.7, -9.3):
        meander(
            p, "Secondary", [lambda u, v, a=a, z=z: around(z + v, a + u / 4.3, 0.3) for a in (-1.5, -0.9, -0.3, 0.3, 0.9, 1.5)], 1.15, 0.17
        )
    # laurel: two rows of leaves climbing the shin bone
    for i in range(6):
        z = -8.0 + i * 1.15
        for s in (-1, 1):
            a, b = around(z, s * 0.1, 0.5), around(z + 1.25, s * 0.42, 0.55)
            spun(p, "Gold", a, b, [(0, 0.1), (0.45, 0.45), (0.8, 0.3), (1, 0.04)], 8)
        spun(p, "Secondary", around(z + 0.3, 0, 0.4), around(z + 0.3, 0, 0.95), [(0, 0.24), (1, 0.1)], 8)
    # The knee guard pushes forward: a lion's face in a sun, on a red disc.
    c = V3((0, 4.5, 2.4))
    spun(p, "Gold", c + V3((0, -2.0, 0)), c, [(0, 1.5), (0.5, 2.7), (0.85, 2.9), (1, 2.6)], 28)
    spun(p, "Secondary", c, c + V3((0, 0.3, 0)), [(0, 2.3), (1, 2.15)], 28)
    for i in range(14):
        a = TAU * i / 14
        d = V3((math.sin(a), 0, math.cos(a)))
        spun(
            p,
            "Gold",
            c + d * 1.1 + V3((0, 0.35, 0)),
            c + d * (2.7 if i % 2 else 3.2) + V3((0, 0.1, 0)),
            [(0, 0.55), (0.5, 0.36), (1, 0.05)],
            8,
        )
    spun(p, "Gold", c + V3((0, 0.2, 0)), c + V3((0, 1.7, -0.15)), [(0, 1.5), (0.4, 1.35), (0.75, 0.85), (1, 0.5)], 18)
    for s in (-1, 1):
        spun(p, "Hardware", c + V3((s * 0.6, 1.15, 0.4)), c + V3((s * 0.6, 1.5, 0.45)), [(0, 0.28), (1, 0.14)], 8)
        spun(p, "Gold", c + V3((s * 0.9, 0.7, 0.9)), c + V3((s * 1.35, 0.8, 1.7)), [(0, 0.45), (1, 0.06)], 8)
        pipe(p, "Secondary", [c + V3((s * 0.1, 1.55, -0.6)), c + V3((s * 0.75, 1.2, -0.85))], 0.16, 5, 1)
    spun(p, "Hardware", c + V3((0, 1.5, 0.0)), c + V3((0, 1.95, -0.1)), [(0, 0.4), (1, 0.22)], 8)
    # Behind the calf: two rams and a red plate with gold ribs.
    for s in (-1, 1):
        a, b = V3((s * 2.0, -3.9, 0.6)), V3((s * 1.6, -2.8, -10.6))
        spun(p, "Hardware", a, a.lerp(b, 0.55), [(0, 0.6), (0.1, 0.8), (1, 0.8)], 14)
        spun(p, "Detail", a.lerp(b, 0.5), b, [(0, 0.45), (1, 0.45)], 12)
        for q in (a, a.lerp(b, 0.55), b):
            spun(p, "Gold", q - V3((0.7, 0, 0)), q + V3((0.7, 0, 0)), [(0, 0.55), (0.5, 0.65), (1, 0.55)], 12)
    pipe(p, "Secondary", [(0, -3.0, 0.4), (0, -4.2, -3.6), (0, -3.0, -8.0)], 1.0, 12, 5)
    for z in (-1.6, -3.6, -5.6):
        pipe(p, "Gold", [(-1.2, -3.6, z), (0, -5.2 if z == -3.6 else -4.8, z), (1.2, -3.6, z)], 0.24, 6, 3)
    # The laces: two crossing spirals of lightning, tight on the greave, knotted with gold studs.
    for s in (-1, 1):
        pts = []
        n = 34
        for i in range(n + 1):
            t = i / n
            z = 0.2 - 10.6 * t
            jag = (0, 0.55, -0.15, -0.6)[i % 4]
            pts.append(around(z + jag, s * (-2.5 + 6.6 * t), 0.75 + 0.12 * (i % 2)))
        pipe(p, "Glow", pts, 0.36, 6, 1)
        # a dark steel thong under each lace, so that the gold light stands out against the gold greave
        pipe(p, "Hardware", [V3((q.x * 0.91, q.y * 0.91, q.z)) for q in pts], 0.72, 6, 1)
        for i in (0, n):
            spun(
                p, "Gold", pts[i] * 0.9 + V3((0, 0, pts[i].z * 0.1)), pts[i] * 1.06 - V3((0, 0, pts[i].z * 0.06)), [(0, 0.75), (1, 0.4)], 10
            )
    bend(p, ((6, 1.0), (3.0, 1.3), (0, 1.6), (-6.0, 0.2), (-11.0, -0.7), (-13, 0), (-16, 0)))
    drum(p, KNEE, 3.0, 1.9)
    drum(p, ANKLE, 3.4, 1.85)


def plan(half, front, back, z):
    """The outline of the sole seen from above."""
    return [
        (x * half, y, z)
        for x, y in (
            (-0.7, back),
            (0.7, back),
            (1, back + 2.2),
            (0.86, -0.5),
            (1, front - 3.2),
            (0.8, front - 1.0),
            (0.3, front),
            (-0.3, front),
            (-0.8, front - 1.0),
            (-1, front - 3.2),
            (-0.86, -0.5),
            (-1, back + 2.2),
        )
    ]


def foot(p):
    # The sculpted sole in layers: dark tread, red leather, a thick gold welt, and the footbed.
    for ch, z0, z1, half, front, back in (
        ("Hardware", -18.0, -17.3, 4.7, 7.6, -7.4),
        ("Gold", -17.35, -16.45, 5.3, 8.0, -7.9),
        ("Secondary", -16.5, -15.9, 4.9, 7.7, -7.5),
        ("Gold", -15.95, -15.45, 5.05, 7.8, -7.7),
    ):
        p.loft(
            ch,
            FLAT,
            [
                plan(half - 0.2, front - 0.2, back + 0.2, z0),
                plan(half, front, back, z0 + 0.18),
                plan(half, front, back, z1 - 0.18),
                plan(half - 0.2, front - 0.2, back + 0.2, z1),
            ],
        )
    for s in (-1, 1):
        for y in (-5.4, -3.6, -1.8, 0.0, 1.8, 3.6):
            spun(p, "Secondary", (s * 4.4, y, -16.9), (s * 5.45, y, -16.9), [(0, 0.45), (0.8, 0.4), (1, 0.18)], 10)
    # Open toes of dark steel: four jointed toes with bright nails, the big one inside.
    for i, x in enumerate((-3.3, -1.1, 1.1, 3.3)):
        end = 7.9 - abs(x) * 0.35
        pipe(p, "Hardware", [(x, 3.4, -14.4), (x, 5.4, -14.3), (x, end - 0.5, -14.9)], 0.95, 10, 5)
        for y in (4.6, 6.0):
            spun(p, "Detail", (x, y - 0.18, -14.45), (x, y + 0.18, -14.45), [(0, 1.0), (0.5, 1.12), (1, 1.0)], 12)
        spun(p, "Gold", (x, end - 1.0, -14.5), (x, end, -15.0), [(0, 0.8), (0.6, 0.65), (1, 0.2)], 10)
    # The instep in dark steel, and three buckled straps across it.
    shell(p, "Hardware", [(0, -4.6, -14.4), (0, -0.4, -13.2), (0, 4.0, -14.6)], [(2.9, 1.4), (3.6, 1.9), (3.5, 0.9)], (0, 0, 1), 0, 1, X)
    for y, top, half in ((3.3, -12.9, 4.6), (0.6, -10.8, 4.4)):
        band = [
            (-half - 0.2, y, -15.6),
            (-half, y, -14.0),
            (-2.4, y, top),
            (0, y, top + 0.35),
            (2.4, y, top),
            (half, y, -14.0),
            (half + 0.2, y, -15.6),
        ]
        for d in (-0.5, 0.0, 0.5):
            pipe(p, "Secondary", [(x, yy + d, z) for x, yy, z in band], 0.4, 8, 3)
        for d in (-0.85, 0.85):
            pipe(p, "Gold", [(x, yy + d, z) for x, yy, z in band], 0.17, 6, 3)
        for s in (-1, 1):
            f = face((s * (half + 0.35), y, -14.2), Y, Z, (s, 0, 0))
            pipe(
                p,
                "Gold",
                [f @ V3((u, v, 0.3)) for u, v in ((-0.95, -0.8), (0.95, -0.8), (0.95, 0.8), (-0.95, 0.8), (-0.95, -0.8))],
                0.26,
                6,
                1,
            )
            pipe(p, "Detail", [f @ V3((-0.9, 0, 0.45)), f @ V3((0.6, 0, 0.5))], 0.17, 6, 1)
        spun(p, "Gold", (0, y, top + 0.4), (0, y, top + 1.3), [(0, 0.85), (0.5, 0.65), (1, 0.15)], 14)
    # The golden heel cup, ribbed, with a red lining and a crest.
    cup = []
    for z, r in ((-15.6, 4.5), (-13.6, 4.2), (-11.8, 3.6)):
        arcpts = [(math.sin(a) * r, -2.6 - math.cos(a) * r * 1.1, z) for a in [-1.5 + 3.0 * i / 14 for i in range(15)]]
        inner = [(math.sin(a) * (r - 0.8), -2.6 - math.cos(a) * (r - 0.8) * 1.1, z) for a in [1.5 - 3.0 * i / 14 for i in range(15)]]
        cup.append(arcpts + inner)
        pipe(p, "Gold", arcpts, 0.3, 6, 1)
    p.loft("Gold", FLAT, cup)
    for a in (-1.0, -0.5, 0, 0.5, 1.0):
        pipe(
            p,
            "Secondary",
            [(math.sin(a) * r, -2.6 - math.cos(a) * r * 1.1 - 0.15, z) for z, r in ((-15.3, 4.55), (-13.6, 4.3), (-12.1, 3.75))],
            0.2,
            6,
            3,
        )
    drum(p, ANKLE - 0.0, 2.8, 1.6)
    # The wing roots: a gold boss on each side of the ankle.
    for s in (-1, 1):
        spun(p, "Gold", (s * 3.6, -1.0, -13.2), (s * 5.0, -1.0, -13.2), [(0, 2.0), (0.6, 1.9), (1, 1.5)], 24)
        # Forks that hold the two axles under the sole.
        for y in (-APART, APART):
            f = face((s * 3.75, y, 0), Y, Z, (s, 0, 0))
            tri = [(-2.2, -17.6), (2.2, -17.6), (0.9, AXLE - 0.6), (-0.9, AXLE - 0.6)]
            p.slab("Secondary", f, [(f.inverted() @ V3((s * 3.75, y + u, z))).xy[:] for u, z in tri], 0.75, 0.2)
            pipe(p, "Gold", [(s * 4.55, y + u, z) for u, z in tri + tri[:1]], 0.2, 6, 1)
            spun(p, "Gold", (s * 4.4, y, AXLE), (s * 5.2, y, AXLE), [(0, 1.1), (0.6, 0.95), (1, 0.4)], 16)


def wings(p):
    """One large wing at each ankle, sweeping up and back: long flight feathers, a layer of shorter ones over their roots and a gold
    leading edge."""
    root = V3((0, -0.6, -13.2))

    def feather(s, x, deg, start, length, width):
        a = math.radians(deg)
        along_ = V3((0, -math.cos(a), math.sin(a)))
        side = V3((0, math.sin(a), math.cos(a)))  # toward the leading edge
        at = V3((s * x, root.y, root.z)) + along_ * start
        f = face(at, along_, side, (s, 0, 0))
        world = [
            at + along_ * u + side * v * width
            for u, v in (
                (0, 0.3),
                (length * 0.55, 0.52),
                (length * 0.85, 0.42),
                (length, 0.05),
                (length * 0.9, -0.38),
                (length * 0.6, -0.5),
                (0, -0.35),
            )
        ]
        p.slab("Primary", f, [(f.inverted() @ q).xy[:] for q in world], 0.34, 0.14)
        out = V3((s * 0.42, 0, 0))
        pipe(
            p,
            "Gold",
            [at + out, at + along_ * length * 0.45 + side * width * 0.1 + out, at + along_ * length * 0.88 + side * width * 0.08 + out],
            lambda t: 0.24 - 0.18 * t,
            6,
            4,
        )

    for s in (-1, 1):
        for k, (deg, length, width) in enumerate(((77, 16.4, 2.7), (61, 13.4, 2.7), (44, 9.8, 2.6), (27, 7.7, 2.4), (9, 6.6, 2.1))):
            feather(s, 4.6 + 0.09 * k, deg, 0.4, length, width)
        for k, (deg, length, width) in enumerate(((70, 7.6, 2.1), (52, 6.6, 2.1), (33, 5.6, 2.0), (14, 4.6, 1.8))):
            feather(s, 5.1, deg, 0.6, length, width)
        # the bone of the wing along its front, with a row of small gold coverts
        bone = [V3((s * 5.2, -0.4, -13.2)), V3((s * 5.2, -0.2, -9.0)), V3((s * 5.05, -1.6, -4.0)), V3((s * 4.9, -4.4, 2.4))]
        pipe(p, "Gold", bone, lambda t: 0.75 - 0.55 * t, 10, 6)
        for i in range(5):
            c = V3((s * 5.3, -0.9 - i * 0.35, -11.4 + i * 1.7))
            spun(p, "Gold", c, c + V3((0, -1.9, 0.9)), [(0, 0.5), (0.4, 0.55), (1, 0.05)], 8)


def wheel(p):
    """A wide wheel around its axle: a gold tread with studs, marble discs, gold spokes and a red hub."""
    tyre = [
        (0, 2.4),
        (0, 2.95),
        (0.08, 3.4),
        (0.22, 3.4),
        (0.26, 3.05),
        (0.74, 3.05),
        (0.78, 3.4),
        (0.92, 3.4),
        (1, 2.95),
        (1, 2.4),
        (0, 2.4),
    ]
    spun(p, "Gold", (-3.1, 0, 0), (3.1, 0, 0), tyre, 44)
    spun(p, "Hardware", (-1.45, 0, 0), (1.45, 0, 0), [(0, 3.0), (0.5, 3.2), (1, 3.0)], 36)
    for i in range(16):
        a = TAU * i / 16
        pipe(
            p,
            "Gold",
            [
                (-1.3, math.sin(a) * 3.15, math.cos(a) * 3.15),
                (0, math.sin(a + 0.17) * 3.22, math.cos(a + 0.17) * 3.22),
                (1.3, math.sin(a) * 3.15, math.cos(a) * 3.15),
            ],
            0.2,
            5,
            1,
        )
    for s in (-1, 1):
        spun(p, "Ivory", (s * 2.9, 0, 0), (s * 3.25, 0, 0), [(0, 2.6), (1, 2.45)], 36)
        for i in range(6):
            a = TAU * i / 6
            d = V3((0, math.sin(a), math.cos(a)))
            spun(p, "Gold", V3((s * 3.35, 0, 0)) + d * 0.8, V3((s * 3.35, 0, 0)) + d * 2.55, [(0, 0.42), (0.7, 0.22), (1, 0.38)], 8)
            c = V3((s * 3.25, math.sin(a + 0.52) * 1.9, math.cos(a + 0.52) * 1.9))
            spun(p, "Secondary", c, c + V3((s * 0.2, 0, 0)), [(0, 0.34), (1, 0.2)], 10)
        spun(p, "Gold", (s * 3.1, 0, 0), (s * 3.75, 0, 0), [(0, 1.1), (0.6, 0.95), (1, 0.5)], 20)
    spun(p, "Hardware", (-3.9, 0, 0), (3.9, 0, 0), [(0, 0.5), (1, 0.5)], 12)


def build():
    b = Remake("GodSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.05, 0.4), Secondary=(0.35, 0.35), Accent=(0.85, 0.3), Gold=(0.85, 0.28), Hardware=(0.55, 0.45), Detail=(0.85, 0.35)
    )
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    wings(b.node("wings"))
    wheel(b.node("wheels1", at=(0, APART, AXLE)))
    wheel(b.node("wheels2", at=(0, -APART, AXLE)))
    return b
