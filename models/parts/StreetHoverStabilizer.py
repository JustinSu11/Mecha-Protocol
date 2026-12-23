"""Street hover stabilizer, "Disc Brake". Two drilled, floating brake discs turn against each other on one axle and hold the mech
level: chrome calipers with candy magenta inlays grip them from opposite corners, the gap inside each disc glows as if it were hot,
and a cyan neon ring runs between them. A rear upright stands on a short thick collar. The open side looks to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#e3147c",
    Secondary="#4b2390",
    Accent="#12b9c9",
    Hardware="#1c1a20",
    Detail="#cdd2d8",
    Red="#d8201c",
    Rock="#5c5660",
)
MESHES = {
    "Detail.HaloA": [("front*", None), ("keepfront", None)],
    "Detail.HaloB": [("back*", None), ("keepback", None)],
    "Primary": [("*", ("Primary", "Secondary", "Accent", "Red"))],
    "Detail": [("*", ("Detail", "Rock"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 9000
# The middle of the axle, which runs along y.
MID = Vector((0, 0, 0.45))
# The two discs: where they are along the axle, and how far they reach.
FRONT, BACK = (-1.35, 4.25), (1.15, 5.15)


def neon(point, _facing):
    """The neon ring between the discs is cyan, and the heat inside the discs goes from orange to pink."""
    if -0.45 < point.y < 0.25:
        return (0.02, 0.6, 0.85)
    return (0.9, 0.25, 0.02) if point.y < 0 else (0.9, 0.1, 0.12)


SHADES = {"Glow": neon}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def at(a, r, y=0.0):
    return MID + Vector((math.cos(a) * r, y, math.sin(a) * r))


def disc(q, holes, y, R, hand, outer):
    """A floating disc around its own middle: two drilled friction rings with vanes between them, on a black hat with bobbins. The holes on the `outer` face go into `holes`, which the plain model keeps."""
    for s in (-1, 1):
        tube(q, "Rock", [(s * 0.16, 2.75), (s * 0.16, R), (s * 0.34, R), (s * 0.46, R - 0.14), (s * 0.46, 2.9), (s * 0.34, 2.75)], 48)
        # the bright track that the pads wipe
        tube(q, "Detail", [(s * 0.45, R - 0.45), (s * 0.45, R - 0.2), (s * 0.5, R - 0.22), (s * 0.5, R - 0.43)], 48)
        for i in range(10):
            a0 = TAU * i / 10
            for k in range(3):  # holes drilled along a curve
                a, r = a0 + hand * k * 0.17, 3.15 + (R - 3.75) * k / 2
                e, _ = across(a)
                spun(holes if s == outer else q, "Hardware", e * r + yv(s * 0.4), e * r + yv(s * 0.49), [(0, 0.33), (1, 0.31)], 6)
    for i in range(18):
        e, _ = across(TAU * i / 18)
        bar(q, "Rock", e * 3.0, across(TAU * i / 18 + hand * 0.18)[0] * (R - 0.08), 0.22, 0.34, 0.04)
    # the hat: black anodised, with a chrome bobbin and a clip for each of its eight ears
    for s in (-1, 1):
        star = [(math.cos(TAU * i / 32) * r, math.sin(TAU * i / 32) * r) for i, r in enumerate([2.95, 2.95, 2.2, 2.2] * 8)]
        q.slab("Hardware", face(yv(s * 0.3), X, Z, yv(s)), star, 0.3, 0.08)
        for i in range(8):
            e, t = across(TAU * (i + 0.17) / 8)
            f = face(e * 2.72 + yv(s * 0.56), t, e, yv(s))
            spun(q, "Detail", e * 2.72 + yv(s * 0.5), e * 2.72 + yv(s * 0.76), ring(0, 0.3, 0.26, 0.06), 12)
            q.bolt(f, 0, 0, 0.18, 0.13, "Primary")
    tube(q, "Detail", [(-0.62, 0.8), (-0.62, 1.55), (-0.45, 1.75), (0.45, 1.75), (0.62, 1.55), (0.62, 0.8)], 32)
    for i in range(5):
        e, t = across(TAU * i / 5 + 0.3)
        for s in (-1, 1):
            q.bolt(face(e * 1.22 + yv(s * 0.6), t, e, yv(s)), 0, 0, 0, 0.22)


def caliper(q, trim, y, R, mid):
    """A monoblock caliper over the rim at the angle `mid`: two cheeks, the bridge, piston bosses and a bleed nipple."""
    lie = Matrix.Translation(MID) @ Matrix.Rotation(math.pi / 2, 4, "X")
    a0, a1 = mid - 0.52, mid + 0.52
    # in `lie`, the third number is -y
    for s in (-1, 1):
        lo, hi = sorted((-(y + s * 0.58), -(y + s * 1.05)))
        arc(q, "Detail", lie, R - 1.35, R + 0.95, a0, a1, lo, hi, 0.18, 10, 0.72)
        lo, hi = sorted((-(y + s * 1.0), -(y + s * 1.2)))
        arc(q, "Primary", lie, R - 0.75, R + 0.4, a0 + 0.09, a1 - 0.09, lo, hi, 0.07, 10, 0.7)
        for k in (-1, 0, 1):
            a = mid + k * 0.26
            c = at(a, R - 0.3, y + s * 1.15)
            spun(q, "Detail", c, c + yv(s * 0.22), ring(0, 0.34, 0.22, 0.06), 12)
            q.bolt(face(c + yv(s * 0.2), across(a)[1], across(a)[0], yv(s)), 0, 0, 0, 0.14, "Hardware")
    arc(q, "Detail", lie, R + 0.3, R + 1.15, a0 + 0.08, a1 - 0.08, -(y + 1.0), -(y - 1.0), 0.16, 10, 0.8)
    for k in (-1, 1):
        a = mid + k * 0.3
        bar(q, "Hardware", at(a, R + 1.16, y - 0.95), at(a, R + 1.16, y + 0.95), 0.3, 0.22)
    tip = at(a1 - 0.06, R + 0.7, y - 0.6)
    spun(trim, "Red", tip, tip + across(a1)[1] * 0.45, [(0, 0.18), (0.5, 0.18), (0.6, 0.11), (1, 0.09)], 8)


def build():
    b = Remake("StreetHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    move = Matrix.Translation(MID)

    # the collar: a bolted plate and a short thick neck with a purple band
    p.slab("Hardware", frame((0, 0, -6), X, Y), poly(8, 4.7, TAU / 16), 0.45, 0.14)
    boltring(p, (0, 0, -5.55), X, Y, 3.95, 8, 0.28, TAU / 16)
    p.slab("Secondary", frame((0, 0.6, -5.57), X, Y), box(-2.8, -2.9, 2.8, 2.9, 1.0), 0.55, 0.16)
    p.slab("Detail", frame((0, 0.6, -5.05), X, Y), box(-2.4, -2.5, 2.4, 2.5, 0.85), 0.2, 0.06)

    # the upright behind the discs: a forged arm with a purple rib and a bearing housing
    f = face((0, 2.3, 0), X, Z, Y)
    p.slab(
        "Detail", f, [(-2.3, -5.0), (2.3, -5.0), (1.35, -2.0), (1.8, 0.2), (1.2, 2.0), (-1.2, 2.0), (-1.8, 0.2), (-1.35, -2.0)], 0.75, 0.2
    )
    p.slab("Secondary", face((0, 3.0, 0), X, Z, Y), [(-1.3, -4.7), (1.3, -4.7), (0.6, -1.6), (-0.6, -1.6)], 0.4, 0.12)
    spun(p, "Detail", MID + yv(2.3), MID + yv(4.0), [(0, 1.7), (0.6, 1.7), (0.75, 1.35), (1, 1.15)], 28)
    boltring(p, MID + yv(3.55), Z, X, 1.5, 6, 0.18)
    spun(p, "Primary", MID + yv(3.95), MID + yv(4.5), [(0, 0.95), (0.6, 0.9), (1, 0.5)], 6)

    # two coil-overs brace the hub from the corners of the collar
    for sx in (-1, 1):
        low, top = Vector((sx * 3.7, 3.2, -5.2)), MID + Vector((sx * 1.55, 3.2, -0.1))
        spring(p, low.lerp(top, 0.08), top.lerp(low, 0.06), 0.55, 7, 0.16, "Accent", "Detail")
        for e in (low, top):
            spun(p, "Hardware", e - yv(0.4), e + yv(0.4), ring(0, 0.45, 0.8, 0.1), 12)

    # the axle with the centre lock in front
    spun(p, "Hardware", MID + yv(-2.6), MID + yv(2.5), ring(0, 0.75, 5.1, 0.1), 20)
    spun(p, "Primary", MID + yv(-2.75), MID + yv(-2.0), [(0, 0.8), (0.15, 1.05), (0.85, 1.05), (1, 0.85)], 6)
    spun(p, "Detail", MID + yv(-3.1), MID + yv(-2.7), [(0, 0.35), (0.3, 0.55), (1, 0.6)], 16)
    spun(p, "Secondary", MID + yv(-0.75), MID + yv(0.55), ring(0, 1.3, 1.3, 0.15), 24)

    for name, (y, R), hand in (("front", FRONT, 1), ("back", BACK, -1)):
        disc(b.node(name, MID + yv(y)), b.node("keep" + name, MID + yv(y), soft=0), y, R, hand, -hand)

    # the heat between the two friction rings of each disc, and the neon ring between the discs on three clamps
    g = b.node("lit")
    for y, R in (FRONT, BACK):
        hoop(g, "Glow", y - 0.13, y + 0.13, R - 0.5, R - 0.03, 0.05, 48, move)
    neon_ = b.node("neon")
    lie = move @ Matrix.Rotation(math.pi / 2, 4, "X")
    for a0 in (72, 252):  # two arcs, open where the calipers reach out
        arc(neon_, "Glow", lie, 5.05, 5.46, math.radians(a0), math.radians(a0 + 114), -0.12, 0.32, 0.14, 20, 0.7)
    for a in (math.radians(d) for d in (76, 130, 182, 256, 310, 2)):
        hoop_at = face(at(a, 5.26, -0.42), across(a)[1], across(a)[0], yv(-1))
        trim.slab("Hardware", hoop_at, box(-0.22, -0.34, 0.22, 0.34, 0.08), 0.16, 0.04)
    for a in (math.radians(150), math.radians(-30), math.radians(-90)):
        bar(p, "Hardware", at(a, 1.0, -0.1), at(a, 5.1, -0.1), 0.34, 0.26)

    # a caliper on each disc, opposite each other, with their brackets back to the upright and braided hoses
    for (y, R), mid in ((FRONT, math.radians(38)), (BACK, math.radians(218))):
        caliper(p, trim, y, R, mid)
    for y, R, mid in ((FRONT[0], FRONT[1], math.radians(38)), (BACK[0], BACK[1], math.radians(218))):
        out = R + 0.95 if y < 0 else R - 0.9
        ear = at(mid, out if y < 0 else R - 0.9, 2.55 if y < 0 else y + 1.3)
        if y < 0:
            bar(p, "Secondary", at(mid, R + 0.75, y + 0.6), at(mid, R + 0.95, 2.6), 0.55, 0.45)
            ear = at(mid, R + 0.75, 2.6)
        bar(p, "Secondary", ear, MID + yv(2.65), 0.9, 0.55)
    braid(
        p,
        [at(math.radians(8), 4.6, -2.3), at(math.radians(-5), 5.5, -0.4), at(math.radians(-25), 4.6, 2.4), (2.0, 3.2, -4.8)],
        0.17,
        "Detail",
        "Accent",
    )
    braid(
        p,
        [at(math.radians(192), 4.6, 2.4), at(math.radians(186), 4.2, 3.2), (-3.0, 3.6, -3.6), (-2.0, 3.2, -4.8)],
        0.17,
        "Detail",
        "Primary",
    )

    b.shine = dict(
        Primary=(0.55, 0.28),
        Secondary=(0.6, 0.35),
        Accent=(0.6, 0.3),
        Detail=(0.92, 0.2),
        Rock=(0.7, 0.55),
        Red=(0.2, 0.4),
        Hardware=(0.5, 0.5),
    )
    b.spots["mid"] = list(MID)
    return b
