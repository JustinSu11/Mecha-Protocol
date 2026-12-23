"""Street skate leg, "Longboard". The foot is a maple longboard with a kicktail at both ends, on two cast trucks with four fat
urethane wheels that light up. The shin wears a skater's knee pad over a cradle for the deck's trucks, and the thigh is armored with
cuts of laminated maple, with the colored ply showing on their edges.

The pieces are those of a longboard: plywood deck with concave and kicktails, grip tape, and reverse-kingpin trucks with baseplate,
kingpin, bushings, hanger, axle and nuts (https://en.wikipedia.org/wiki/Longboard_(skateboard),
https://en.wikipedia.org/wiki/Skateboard#Trucks). The knee and the ankle turn around the drums at KNEE and ANKLE."""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#cf8c42", Secondary="#8fe01c", Hardware="#232327", Detail="#c3cad1", Glow="#8dff3c")
GLOW = "#8dff3c"
# Each mesh is one piece of the leg. The two pairs of wheels roll.
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",))],
    "Glow.Wheels1": [("wheels1", None)],
    "Glow.Wheels2": [("wheels2", None)],
}
PLAIN = 9000

# The joints, in studs above the middle of the block. src/shared/LegSkin.luau has the same numbers.
KNEE, ANKLE = 2.0, -14.0
# The wheels: their radius, the height of the axles, how far in front of and behind the middle, and how far out.
RADIUS, AXLE, REACH, OUT = 2.75, -22.25, 4.5, 4.4
X_, Y_, Z_ = Vector(X), Vector(Y), Vector(Z)


def grain(point, _facing):
    """Maple: long stripes of lighter and darker wood."""
    wave = noise.noise(Vector((point.x * 1.6, point.y * 0.25, point.z * 0.3)))
    return min(1.0, 0.86 + 0.35 * wave)


def glowing(at):
    """Urethane with a light inside: lit at the tread, dark green on its sides and bright again at the spokes and the core."""
    far = math.hypot(abs(at.y) - REACH, at.z - AXLE)
    way = 0.75 if far > 2.5 else 0.2 if far > 1.7 else 0.9 if far > 0.9 else 1.0
    return ([[int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)] for c in ("#123d05", "#3f9e0c", "#7fe32a", "#c6ff7a")], way)


SHADES = {"Primary": grain, "Glow": lit(GLOW, glowing)}


def joint(p, at_z, r, half):
    """A dark drum across the leg with a colored cap and six bolts on each side."""
    a, b = Vector((-half, 0, at_z)), Vector((half, 0, at_z))
    spun(
        p, "Hardware", a, b, [(0, r * 0.75), (0.06, r), (0.22, r), (0.26, r * 0.82), (0.74, r * 0.82), (0.78, r), (0.94, r), (1, r * 0.75)]
    )
    for end, s in ((a, -1), (b, 1)):
        spun(p, "Secondary", end - X_ * s * 0.1, end + X_ * s * 0.3, [(0, r * 0.62), (0.7, r * 0.62), (1, r * 0.5)])
        spun(p, "Detail", end + X_ * s * 0.25, end + X_ * s * 0.6, [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.2)], 6)
        for i in range(6):
            t = TAU * i / 6 + 0.3
            c = end + Vector((s * 0.05, math.cos(t) * r * 0.8, math.sin(t) * r * 0.8))
            spun(p, "Detail", c, c + X_ * s * 0.3, [(0, r * 0.09), (1, r * 0.07)], 6)


def cheek(p, s, x, outline, thick=1.0, bolts=()):
    """A cut of laminated maple on one flank: two layers of wood with a colored ply between them that shows at the edge."""
    pts = [(s * y, z) for y, z in outline][::s]
    for step, ch, wide in ((0, "Primary", thick * 0.42), (thick * 0.4, "Secondary", thick * 0.2), (thick * 0.58, "Primary", thick * 0.42)):
        p.slab(ch, frame((s * (x + step), 0, 0), Y_ * s, Z_), pts, wide, min(0.12, wide * 0.3))
    place = frame((s * (x + thick), 0, 0), Y_ * s, Z_)
    for y, z in bolts:
        p.bolt(place, s * y, z, 0, 0.42, "Detail")


def stripe(p, s, x, a, b, wide, ch="Secondary"):
    """A raised racing stripe on a flank, from a to b as (y, z)."""
    way = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    side = Vector((-way.y, way.x)) * wide / 2
    pts = [(a[0] + side.x, a[1] + side.y), (a[0] - side.x, a[1] - side.y), (b[0] - side.x, b[1] - side.y), (b[0] + side.x, b[1] + side.y)]
    pts = [(s * y, z) for y, z in pts]
    area = sum(p0[0] * p1[1] - p1[0] * p0[1] for p0, p1 in zip(pts, pts[1:] + pts[:1]))
    p.slab(ch, frame((s * x, 0, 0), Y_ * s, Z_), pts if area > 0 else pts[::-1], 0.14, 0.03)


def thigh(p):
    # The mount: a cast plate and the hip drum.
    p.slab("Hardware", frame((0, 0, 23.8), X, Y), box(-4.6, -4.2, 4.6, 4.2, 1.0), 1.2, 0.3)
    p.slab("Detail", frame((0, 0, 23.4), X, Y), box(-4.0, -3.6, 4.0, 3.6, 0.9), 0.45, 0.12)
    for x in (-3.3, 3.3):
        for y in (-2.9, 2.9):
            spun(p, "Detail", (x, y, 23.5), (x, y, 22.8), [(0, 0.55), (0.6, 0.55), (1, 0.35)], 6)
    joint(p, 20.8, 2.5, 4.4)
    # The dark spine, ribbed, from the hip to the knee.
    spine = [(-2.6, -2.2), (2.6, -2.2), (3.0, 0.2), (2.2, 2.2), (-2.2, 2.2), (-3.0, 0.2)]
    p.loft(
        "Hardware",
        FLAT,
        [
            poly_at(z, [(x * w, y * d) for x, y in spine])
            for z, w, d in ((3.4, 0.7, 0.75), (6.0, 0.95, 1.1), (13.0, 1.15, 1.35), (19.0, 1.0, 1.1), (20.5, 0.75, 0.8))
        ],
    )
    # A plywood cut on each flank, shaped like the end of a deck, with truck bolts and two racing stripes.
    plate = [(-2.6, 5.2), (1.4, 4.6), (3.9, 8.0), (4.4, 15.4), (3.1, 18.8), (0.6, 19.6), (-2.2, 18.8), (-3.9, 15.8), (-4.0, 9.0)]
    for s in (-1, 1):
        cheek(p, s, 3.55, plate, 1.15, [(-1.7, 17.3), (1.9, 17.3), (-1.7, 15.6), (1.9, 15.6), (-1.6, 7.6), (0.8, 7.6)])
        stripe(p, s, 4.68, (-3.0, 9.6), (3.2, 13.8), 1.5)
        stripe(p, s, 4.68, (-3.2, 7.9), (3.0, 12.1), 0.55)
    # The front: a second cut of deck, curved like a tail, with grip tape on it.
    rings, grip = [], []
    for z, y, w in ((6.2, 3.0, 1.5), (8.0, 4.4, 2.8), (12.0, 5.1, 3.3), (16.0, 4.7, 3.1), (18.4, 3.9, 2.4), (19.6, 3.0, 1.2)):
        rings.append(
            [(-w, y - 1.0, z), (w, y - 1.0, z), (w, y - 0.2, z), (w * 0.5, y + 0.15, z), (-w * 0.5, y + 0.15, z), (-w, y - 0.2, z)]
        )
        g = w * 0.68
        grip.append([(-g, y, z), (g, y, z), (g * 0.6, y + 0.45, z), (-g * 0.6, y + 0.45, z)])
    p.loft("Primary", FLAT, rings)
    p.loft("Hardware", FLAT, grip[1:-1])
    for i, z in enumerate((9.6, 11.6)):
        for s in (-1, 1):
            pipe(p, "Secondary", [(0, 5.55, z + 1.3), (s * 2.0, 5.5, z - 0.2)], 0.34, 8, 1)
    for x in (-1.3, 1.3):
        for z in (15.0, 17.0):
            spun(p, "Detail", (x, 5.0, z), (x, 5.75, z), [(0, 0.45), (0.6, 0.45), (1, 0.3)], 6)
    # Behind: a gas strut and two hoses down to the knee.
    spun(p, "Detail", (0, -3.6, 18.4), (0, -4.2, 11.0), [(0, 0.7), (0.05, 1.25), (0.9, 1.25), (1, 0.8)], 20)
    spun(p, "Detail", (0, -4.2, 11.2), (0, -3.6, 5.4), [(0, 0.55), (1, 0.55)], 12)
    for y, z in ((-3.75, 16.4), (-4.1, 12.6)):
        spun(p, "Secondary", (0, y, z), (0, y - 0.07, z - 0.8), [(0, 1.3), (0.2, 1.55), (0.8, 1.55), (1, 1.3)], 20)
    for z in (18.4, 5.4):
        pipe(p, "Hardware", [(0, -3.6, z), (0, -1.6, z)], 0.8, 10, 1)
    for s in (-1, 1):
        braid(p, [(s * 1.8, -2.4, 19.0), (s * 2.6, -4.6, 15.0), (s * 2.4, -4.0, 8.0), (s * 1.8, -2.2, 5.2)], 0.3, "Detail", "Hardware")
    # Two forks that hold the knee drum.
    for s in (-1, 1):
        side = frame((s * 3.6, 0, 0), Y_ * s, Z_)
        p.slab("Hardware", side, [(s * y, z) for y, z in ((-0.9, 0.6), (0.9, 0.6), (1.9, 7.0), (-1.9, 7.0))][::s], 0.8, 0.2)
    joint(p, KNEE, 2.35, 4.7)


def shin(p):
    # Forks around the knee drum, inside the thigh's.
    for s in (-1, 1):
        side = frame((s * 2.6, 0, 0), Y_ * s, Z_)
        pts = [(-1.4, -4.0), (1.4, -4.0), (1.6, 1.2), (0.8, 2.6), (-0.8, 2.6), (-1.6, 1.2)]
        p.slab("Hardware", side, [(s * y, z) for y, z in pts][::s], 0.75, 0.2)
    # The dark post of the shin.
    post = [(-2.2, -1.8), (2.2, -1.8), (2.6, 0.2), (1.6, 1.8), (-1.6, 1.8), (-2.6, 0.2)]
    p.loft(
        "Hardware", FLAT, [poly_at(z, [(x * w, y * w) for x, y in post]) for z, w in ((-12.4, 0.75), (-8.0, 0.9), (-3.0, 1.2), (-1.0, 0.9))]
    )
    # Plywood greaves on the flanks, narrow at the ankle.
    greave = [(-1.2, -11.6), (1.3, -11.6), (3.4, -6.0), (3.0, -2.6), (-2.8, -2.6), (-3.2, -6.6)]
    for s in (-1, 1):
        cheek(p, s, 3.4, greave, 1.0, [(-1.4, -4.2), (1.4, -4.2), (0, -9.8)])
        stripe(p, s, 4.4, (-2.5, -8.0), (2.6, -4.6), 1.1)
    # The shin guard in front: a maple shell with a center stripe.
    rings, band = [], []
    for z, y, w in ((-11.8, 1.8, 1.3), (-9.0, 3.2, 2.2), (-5.6, 4.2, 3.0), (-2.4, 4.0, 3.0)):
        rings.append(
            [(-w, y - 1.3, z), (w, y - 1.3, z), (w, y - 0.3, z), (w * 0.45, y + 0.25, z), (-w * 0.45, y + 0.25, z), (-w, y - 0.3, z)]
        )
        band.append([(-0.55, y, z), (0.55, y, z), (0.55, y + 0.45, z), (-0.55, y + 0.45, z)])
    p.loft("Primary", FLAT, rings)
    p.loft("Secondary", FLAT, band)
    # The knee pad: a padded back, a hard cap with three ridges, two straps and rivets.
    pad = face((0, 4.0, -0.3), X_, (0, -0.1, 1), Y_)
    round_ = [(-3.9, -2.0), (-2.6, -3.0), (2.6, -3.0), (3.9, -2.0), (3.9, 1.8), (2.4, 3.2), (-2.4, 3.2), (-3.9, 1.8)]
    p.slab("Hardware", pad, round_, 1.0, 0.35)
    cap = [(-3.0, -1.6), (-1.8, -2.5), (1.8, -2.5), (3.0, -1.6), (3.0, 1.4), (1.6, 2.6), (-1.6, 2.6), (-3.0, 1.4)]
    p.slab("Secondary", pad @ Matrix.Translation((0, 0, 0.85)), cap, 1.3, 0.6)
    for x in (-1.5, 0, 1.5):
        p.slab("Hardware", pad @ Matrix.Translation((x, 0, 2.05)), box(-0.24, -1.3, 0.24, 1.3, 0.2), 0.3, 0.1)
    for x in (-2.35, 2.35):
        for y in (-1.3, 1.1):
            p.bolt(pad, x, y, 2.1, 0.36, "Detail")
    for z in (0.9, -2.0):
        pipe(
            p,
            "Hardware",
            [(2.6, 4.2, z), (4.2, 2.6, z), (4.3, -1.8, z - 0.2), (0, -2.8, z - 0.3), (-4.3, -1.8, z - 0.2), (-4.2, 2.6, z), (-2.6, 4.2, z)],
            0.42,
            8,
            3,
        )
        spun(p, "Detail", (4.3, 0.6, z), (4.8, 0.6, z), [(0, 0.75), (0.6, 0.75), (1, 0.5)], 6)
    # The calf: two springs in a tail of the frame.
    for s in (-1, 1):
        spring(p, (s * 1.5, -2.8, -3.0), (s * 1.5, -3.2, -10.6), 0.95, 6, 0.3, "Secondary", "Detail")
        for y, z in ((-2.8, -3.0), (-3.2, -10.6)):
            pipe(p, "Hardware", [(s * 1.5, y, z), (s * 1.2, -1.2, z)], 0.7, 8, 1)
    # Two side struts down to the ankle drum.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 2.9, 0.4, -6.0), (s * 3.3, 0, -10.0), (s * 3.3, 0, ANKLE)], 0.6, 10, 4)
        spun(p, "Hardware", (s * 2.6, 0, ANKLE), (s * 4.1, 0, ANKLE), [(0, 1.25), (0.75, 1.25), (1, 0.85)], 18)
        p.bolt(frame((s * 4.1, 0, ANKLE), Y_ * s, Z_), 0, 0, 0, 0.55, "Detail")
    joint(p, ANKLE, 1.7, 2.5)


def station(y):
    """The deck at this length: half width and how far the kicktail lifts it."""
    far = abs(y)
    lift = max(0.0, far - 5.4) ** 2 * 0.3
    wide = 4.5 - 0.25 * max(0.0, 1 - (y / 3.5) ** 2) - max(0.0, far - 5.6) ** 2 * 0.42
    return wide, lift


def board(p, ch, low, high, shrink=0.0, ends=7.9):
    """One ply of the deck between two heights, a little hollow across."""
    rings = []
    ys = [-ends, -7.4, -6.6, -5.6, -4.0, -2.0, 0.0, 2.0, 4.0, 5.6, 6.6, 7.4, ends]
    for y in ys:
        wide, lift = station(y)
        wide -= shrink
        across_ = [-1, -0.82, -0.45, 0, 0.45, 0.82, 1]
        top = [(t * wide, y, high + lift + 0.45 * t * t) for t in across_]
        bottom = [(t * wide, y, low + lift + 0.45 * t * t) for t in reversed(across_)]
        rings.append(top + bottom)
    p.loft(ch, FLAT, rings)


def foot(p):
    # The deck: maple, a colored ply, maple, and grip tape on top.
    board(p, "Primary", -18.2, -17.65)
    board(p, "Secondary", -17.66, -17.3, -0.08)
    board(p, "Primary", -17.31, -16.75)
    board(p, "Hardware", -16.76, -16.5, 0.45, 7.55)
    # Cuts in the grip tape that let the wood and the color show.
    for y in (-3.4, 3.4):
        for i, ch in enumerate(("Secondary", "Primary")):
            off = y + (0.75 if y > 0 else -0.75) * i
            p.slab(
                ch, frame((0, 0, -16.55), X, Y), [(-3.5, off - 0.22), (3.5, off - 0.22), (3.5, off + 0.22), (-3.5, off + 0.22)], 0.12, 0.03
            )
    # A skid plate under each kicktail.
    for s in (-1, 1):
        z = -18.2 + station(7.0)[1]
        p.slab("Detail", face((0, s * 7.0, z), X_, (0, s, 0.95), (0, s, -1)), box(-2.0, -0.55, 2.0, 0.55, 0.3), 0.3, 0.08)
    # The binding on top that takes the ankle: a chrome base, two bushings and a yoke around the drum.
    p.slab("Detail", frame((0, 0, -16.6), X, Y), box(-3.3, -3.0, 3.3, 3.0, 0.9), 0.65, 0.18)
    for x in (-2.6, 2.6):
        for y in (-2.3, 2.3):
            spun(p, "Hardware", (x, y, -16.0), (x, y, -15.6), [(0, 0.45), (1, 0.35)], 6)
    spun(p, "Secondary", (0, 0, -16.0), (0, 0, -14.9), [(0, 2.0), (0.2, 2.35), (0.45, 1.8), (0.55, 1.8), (0.8, 2.35), (1, 1.9)], 24)
    spun(p, "Detail", (0, 0, -15.0), (0, 0, ANKLE - 0.4), [(0, 1.9), (1, 1.5)], 20)
    for s in (-1, 1):
        side = frame((s * 2.55, 0, 0), Y_ * s, Z_)
        pts = [(-2.2, -16.1), (2.2, -16.1), (1.2, -13.6), (0.5, -12.9), (-0.5, -12.9), (-1.2, -13.6)]
        p.slab("Detail", side, [(s * y, z) for y, z in pts][::s], 0.65, 0.18)
        p.bolt(frame((s * 3.2, 0, ANKLE), Y_ * s, Z_), 0, 0, 0, 0.55, "Detail")
    # The two trucks.
    for way in (-1, 1):
        y = way * REACH
        p.slab("Detail", frame((0, y, -18.8), X, Y), box(-2.5, -1.7, 2.5, 1.7, 0.6), 0.65, 0.16)
        for x in (-1.9, 1.9):
            for k in (-1.1, 1.1):
                spun(p, "Hardware", (x, y + k, -18.7), (x, y + k, -19.1), [(0, 0.36), (1, 0.28)], 6)
        a, b = Vector((0, y - way * 2.0, -18.6)), Vector((0, y - way * 0.6, -21.4))
        spun(p, "Detail", a, b, [(0, 0.45), (1, 0.45)], 12)
        spun(
            p,
            "Secondary",
            a.lerp(b, 0.22),
            a.lerp(b, 0.82),
            [(0, 0.8), (0.15, 1.15), (0.4, 0.95), (0.5, 0.6), (0.6, 0.95), (0.85, 1.15), (1, 0.8)],
            20,
        )
        spun(p, "Hardware", a.lerp(b, 0.82), a.lerp(b, 1.15), [(0, 0.75), (1, 0.6)], 6)
        # The hanger: a cast wing across, thick in the middle.
        rings = []
        for x, h, d in ((-2.75, 0.5, 0.5), (-1.3, 0.85, 0.75), (0, 1.25, 1.0), (1.3, 0.85, 0.75), (2.75, 0.5, 0.5)):
            rings.append([(x, y - d, AXLE - h * 0.5), (x, y - d * 0.5, AXLE - h * 0.75), (x, y + d * 0.5, AXLE - h * 0.75), (x, y + d, AXLE - h * 0.5),
                          (x, y + d * 0.7, AXLE + h), (x, y - d * 0.7, AXLE + h)])  # fmt: skip
        p.loft("Detail", FLAT, rings)
        pipe(p, "Detail", [(0, y - way * 0.3, AXLE + 0.6), (0, y, -18.7)], 0.7, 10, 1)
        spun(p, "Hardware", (-5.85, y, AXLE), (5.85, y, AXLE), [(0, 0.36), (1, 0.36)], 10)
        for s in (-1, 1):
            spun(p, "Detail", (s * 5.6, y, AXLE), (s * 6.0, y, AXLE), [(0, 0.66), (0.7, 0.66), (1, 0.4)], 6)
            spun(p, "Hardware", (s * 2.55, y, AXLE), (s * 2.95, y, AXLE), [(0, 0.85), (1, 0.85)], 16)


def wheels(p):
    """A pair of wheels on one axle, built around it: a fat urethane ring, five spokes and a core, so that turning shows."""
    for s in (-1, 1):
        x = s * OUT
        ring_ = [
            (0, 1.95),
            (0, 2.35),
            (0.07, 2.6),
            (0.2, RADIUS),
            (0.8, RADIUS),
            (0.93, 2.6),
            (1, 2.35),
            (1, 1.95),
            (0.86, 1.82),
            (0.14, 1.82),
            (0, 1.95),
        ]
        spun(p, "Glow", (x - 1.25, 0, 0), (x + 1.25, 0, 0), ring_, 36)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            mid = Vector((x, math.cos(a), math.sin(a)))
            pipe(p, "Glow", [Vector((x, mid.y * 0.5, mid.z * 0.5)), Vector((x, mid.y * 1.9, mid.z * 1.9))], 0.32, 8, 1)
        spun(p, "Glow", (x - 0.95, 0, 0), (x + 0.95, 0, 0), [(0, 0.6), (0.15, 0.85), (0.85, 0.85), (1, 0.6)], 18)


def build():
    b = Remake("StreetSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.05, 0.35), Secondary=(0.2, 0.35), Hardware=(0.35, 0.65), Detail=(0.9, 0.24))
    # The wheels turn around x, so both of the other axes get the same squeeze.
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    wheels(b.node("wheels1", at=(0, REACH, AXLE)))
    wheels(b.node("wheels2", at=(0, -REACH, AXLE)))
    return b
