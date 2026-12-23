"""Forbidden hover stabilizer, "Dead Center". A maze of crooked staircases turns around one small lit house that always stays
upright. The house stands on a crooked rock that grows out of an iron root mount. The lower stairs turn one way, the upper stairs
with their little towers turn the other way, and pale green fire burns in every window."""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#613a9c",
    Secondary="#1f6f70",
    Accent="#a81c42",
    Hardware="#2a2233",
    Detail="#d9b77c",
    Ivory="#c9bfa8",
)
MESHES = {
    "Primary.HaloA": [("lower", None)],
    "Secondary.HaloB": [("upper", None)],
    "Hardware": [("main", ("Hardware", "Primary", "Secondary"))],
    "Accent": [("main", ("Accent",))],
    "Detail": [("main", ("Detail", "Ivory"))],
    "Glow": [("main", ("Glow",))],
}
GLOW = "#a6ff8c"
PLAIN = 9000


def fire(point, _facing):
    share = 0.55 + 0.45 * min(1, flicker(point, 1.4))
    return (share * 0.85, min(1, share * 1.15), share * 0.75)


SHADES = {"Glow": fire}


def at_(r, a, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def step(p, ch, r0, r1, a0, a1, z, high):
    """One wedge of a round stair."""
    outline = [(math.cos(a) * r, math.sin(a) * r) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
    p.slab(ch, frame((0, 0, z), X, Y), outline, high, 0.06)


def stair(p, ch, a0, a1, z0, z1, n, r0=4.0, r1=5.55, seed=1):
    """A crooked flight that winds from angle a0 to a1 and from z0 to z1, with a banister on its outer edge."""
    d = random.Random(seed)
    da = (a1 - a0) / n
    rail_ = []
    for i in range(n):
        a = a0 + da * i
        z = z0 + (z1 - z0) * i / (n - 1) + d.uniform(-0.08, 0.08)
        out = r1 + d.uniform(-0.2, 0.15)
        lo, hi = sorted((a, a + da * 0.96))
        step(p, "Ivory", r0, out, lo, hi, z, 0.26)
        step(p, ch, r0 + 0.2, out - 0.2, lo, hi, z - 0.7, 0.72)
        mid = a + da * 0.5
        base = at_(out - 0.18, mid, z + 0.2)
        top = at_(out - 0.18 + d.uniform(-0.18, 0.12), mid + d.uniform(-0.04, 0.04), z + 1.25)
        if i % 2 == 0:
            pipe(p, ch, [base, top], lambda t: 0.16 - 0.04 * t, 6, 1)
            rail_.append(top)
            p.ball("Detail", top, 0.2, 8)
    pipe(p, "Detail", rail_, 0.11, 6, 3)


def arch(p, ch, a, z, r=4.75, lean=0.18):
    """A leaning doorway that stands on a stair and leads nowhere."""
    out, side = at_(1, a, 0), at_(1, a + math.pi / 2, 0)
    mid = at_(r, a, z)
    up = Vector((side.x * lean, side.y * lean, 1)).normalized()
    pts = [mid - out * 0.8, mid - out * 0.85 + up * 1.4, mid + up * 2.25, mid + out * 0.75 + up * 1.4, mid + out * 0.7]
    pipe(p, ch, pts, lambda t: 0.3 - 0.08 * math.sin(t * math.pi), 8, 4)
    for q in (pts[0], pts[-1]):
        spun(p, "Ivory", q - up * 0.1, q + up * 0.35, [(0, 0.45), (0.6, 0.45), (1, 0.32)], 10)
    spun(p, "Detail", mid + up * 2.3, mid + up * 2.95, [(0, 0.28), (0.3, 0.34), (1, 0.03)], 8)


def turret(p, ch, a, z, h, r=4.8, lean=(0.1, -0.08)):
    """A thin crooked tower with a pointed roof."""
    base = at_(r, a, z)
    top = base + Vector((lean[0] * h, lean[1] * h, h))
    spun(p, "Ivory", base, top, [(0, 0.62), (0.1, 0.5), (0.85, 0.42), (0.9, 0.56), (1, 0.56)], 10)
    tip = top + Vector((-lean[0] * 2, -lean[1] * 2, 1.35))
    spun(p, ch, top, tip, [(0, 0.82), (0.14, 0.7), (0.55, 0.3), (1, 0.03)], 10)
    for k in range(3):
        w = TAU * k / 3 + a
        c = base.lerp(top, 0.55) + Vector((math.cos(w), math.sin(w), 0)) * 0.46
        p.slab("Hardware", face(c, (-math.sin(w), math.cos(w), 0), Z, (math.cos(w), math.sin(w), 0)), box(-0.14, -0.3, 0.14, 0.3, 0.08), 0.1, 0.02)


def lower(p):
    stair(p, "Primary", math.radians(0), math.radians(150), -4.7, -1.7, 12, seed=3)
    stair(p, "Primary", math.radians(185), math.radians(320), -2.0, -4.3, 11, seed=5)
    step(p, "Primary", 3.9, 5.7, math.radians(150), math.radians(185), -2.0, 0.5)
    arch(p, "Primary", math.radians(167), -1.6)
    arch(p, "Primary", math.radians(335), -4.3, lean=-0.3)
    lost(p, "Primary", math.radians(60), -3.2, 0.42)
    lost(p, "Primary", math.radians(250), -2.9, -0.36)
    turret(p, "Primary", math.radians(208), -3.0, 1.7, r=5.1, lean=(-0.03, 0.08))
    turret(p, "Primary", math.radians(2), -5.2, 2.0, lean=(0.05, -0.1))
    # A flight that runs upside down under the landing.
    for i in range(5):
        a = math.radians(188 + 8 * i)
        step(p, "Ivory", 4.3, 5.2, a, a + math.radians(7), -3.1 - 0.42 * i, 0.3)


def upper(p):
    stair(p, "Secondary", math.radians(150), math.radians(15), 0.4, 3.6, 11, seed=11)
    stair(p, "Secondary", math.radians(345), math.radians(225), 2.9, 1.1, 10, seed=13)
    step(p, "Secondary", 3.9, 5.7, math.radians(-15), math.radians(15), 3.4, 0.45)
    turret(p, "Secondary", math.radians(0), 3.6, 1.0, lean=(0.04, 0.09))
    turret(p, "Secondary", math.radians(152), 0.0, 2.6, lean=(-0.09, -0.03))
    arch(p, "Secondary", math.radians(285), 2.3, lean=0.35)
    lost(p, "Secondary", math.radians(80), 2.3, 0.4)
    turret(p, "Secondary", math.radians(232), 1.2, 3.1, r=5.0, lean=(0.08, 0.05))


def lost(p, ch, a, z, rise, n=6):
    """A short flight that leaves the ring toward the house and ends in the air."""
    for i in range(n):
        r = 4.3 - 0.27 * i
        turn = a + 0.07 * i
        p.slab("Ivory", frame(at_(r, turn, z + rise * i), at_(1, turn, 0), at_(1, turn + math.pi / 2, 0)), box(-0.16, -0.55, 0.16, 0.55), 0.2, 0.04)
        pipe(p, ch, [at_(r, turn, z + rise * i - 0.7), at_(r, turn, z + rise * i)], 0.17, 6, 1)


def window(p, at, out, w=0.52, h=0.72):
    out = Vector(out)
    right = Vector((-out.y, out.x, 0))
    f = face(Vector(at), right, Z, out)
    outline = [(-w, -h), (w, -h), (w, h * 0.55), (0, h), (-w, h * 0.55)]
    p.slab("Glow", f, outline, 0.14, 0.03)
    p.band("Hardware", f, outline, -0.2, 0.02, 0, 0.3)
    p.slab("Hardware", f, box(-0.06, -h, 0.06, h * 0.9), 0.22, 0.02)
    p.slab("Hardware", f, box(-w, -0.06, w, 0.06), 0.22, 0.02)


def house(p):
    # The walls lean out a little as they rise.
    walls = lambda z, w, d, x=0.0: [(-w + x, -d, z), (w + x, -d, z), (w + x, d, z), (-w + x, d, z)]
    p.loft("Detail", FLAT, [walls(-1.6, 1.55, 1.35), walls(0.2, 1.75, 1.55, 0.08), walls(1.7, 2.0, 1.75, 0.2)])
    for z, w, d in ((-1.6, 1.75, 1.55), (0.25, 1.9, 1.7)):
        p.loft("Hardware", FLAT, [walls(z - 0.18, w, d, 0.06), walls(z + 0.18, w, d, 0.06)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            pipe(p, "Hardware", [(sx * 1.6, sy * 1.4, -1.6), (sx * 2.02 + 0.2, sy * 1.78, 1.7)], 0.17, 6, 1)
    # A steep crooked roof with rows of tiles and a bent tip.
    eave = [(-2.5, -2.3, 1.55), (2.85, -2.3, 1.55), (2.85, 2.3, 1.55), (-2.5, 2.3, 1.55)]
    ridge = [(-0.1, -1.6, 4.15), (0.55, -1.6, 4.15), (0.55, 1.6, 4.15), (-0.1, 1.6, 4.15)]
    p.loft("Accent", FLAT, [eave, ridge])
    for k in (0.04, 0.3, 0.56, 0.8):
        lo = [Vector(a).lerp(Vector(b), k) for a, b in zip(eave, ridge)]
        lo = [v + Vector((0.14 * (1 if v.x > 0.2 else -1), 0.14 * (1 if v.y > 0 else -1), 0)) for v in lo]
        pipe(p, "Accent", lo + [lo[0]], 0.16, 6, 1)
    pipe(p, "Detail", [(0.2, -1.95, 4.05), (0.25, 0, 4.3), (0.2, 1.95, 4.05)], 0.2, 8, 4)
    for s in (-1, 1):
        pipe(p, "Detail", [(0.2, s * 1.9, 4.1), (0.15, s * 2.25, 4.8), (-0.3, s * 2.15, 5.1)], lambda t: 0.16 * (1 - t) + 0.03, 6, 4)
    # The chimney.
    spun(p, "Detail", (-1.4, -0.7, 2.3), (-1.75, -0.85, 4.6), [(0, 0.45), (0.85, 0.4), (0.88, 0.58), (1, 0.55)], 8)
    # Windows on every side, and the door at the front.
    for s in (-1, 1):
        window(p, (0.08 + s * 1.84, 0, 0.95), (s, 0, 0), 0.55, 0.7)
        window(p, (s * 0.9 + 0.05, -1.63, 0.95), (0, -1, 0), 0.42, 0.66)
        window(p, (s * 0.95 + 0.05, 1.63, 0.95), (0, 1, 0), 0.42, 0.66)
        window(p, (s * 1.66 + 0.04, 0, -0.75), (s, 0, 0), 0.34, 0.44)
    window(p, (0.05, 1.5, -0.6), (0, 1, 0), 0.55, 0.95)
    window(p, (0.05, -1.5, -0.65), (0, -1, 0), 0.45, 0.55)
    # A dormer window in each roof side.
    for s in (-1, 1):
        window(p, (0.18 + s * 1.78, 0.0, 2.6), (s, 0, 0), 0.4, 0.5)


def mount(p):
    # The iron seat it stands on, with bolts and four roots that grip up and out.
    spun(p, "Hardware", (0, 0, -6), (0, 0, -5.15), [(0, 2.7), (0.4, 3.0), (1, 2.4)], 16)
    spun(p, "Primary", (0, 0, -5.55), (0, 0, -5.3), [(0, 3.0), (0.5, 3.15), (1, 3.0)], 16)
    for i in range(8):
        a = TAU * i / 8
        p.bolt(frame(at_(2.1, a, -5.15), X, Y), 0, 0, 0, 0.3, "Detail")
    for i in range(4):
        a = TAU * i / 4 + 0.6
        pipe(p, "Hardware", [at_(1.0, a, -4.4), at_(2.6, a + 0.2, -5.2), at_(3.4, a + 0.35, -4.4), at_(3.1, a + 0.55, -3.5)], lambda t: 0.6 * (1 - t) + 0.08, 8, 5)
    # The crooked rock under the house, built of broken stones.
    for (x, y, z), size in (
        ((0, 0, -4.6), (1.5, 1.4, 0.9)),
        ((0.35, -0.2, -3.6), (1.15, 1.1, 0.95)),
        ((-0.25, 0.2, -2.75), (1.35, 1.25, 0.85)),
        ((0.05, 0, -2.0), (2.15, 1.9, 0.6)),
    ):
        p.boulder("Primary" if z in (-3.6, -2.0) else "Hardware", (x, y, z), size)
    for i in range(5):  # loose stones hang under its rim
        a = TAU * i / 5
        p.boulder("Primary", tuple(at_(1.9, a, -2.5 - 0.3 * (i % 2))), (0.34, 0.34, 0.6))


def build():
    b = Remake("ForbiddenHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.shine = dict(Primary=(0.2, 0.55), Secondary=(0.2, 0.55), Accent=(0.15, 0.5), Hardware=(0.45, 0.55), Detail=(0.35, 0.45), Ivory=(0.05, 0.6))
    b.round = (0, 1)
    mount(b.main)
    house(b.main)
    lower(b.node("lower", soft=0.05))
    upper(b.node("upper", soft=0.05))
    return b
