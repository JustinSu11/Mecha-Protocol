"""Military wheel, "Convoy Wheel". The wheel of an eight-wheel army truck with its hub cover off: a planetary reduction (a fixed ring
gear, four planet gears and a fast sun gear) over a green-lit gear case, snow chains on a chevron tire and a red air line from the hub
to the tire valve. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Military"
PAINTS = dict(
    Primary="#e6b866",
    Secondary="#5f7628",
    Accent="#d8481c",
    Hardware="#1d1e1b",
    Detail="#bcc0b8",
    Gold="#f0b020",
    Red="#d8321c",
    Ivory="#e4decb",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Detail.HaloA": [("sun", None)],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Gold", "Secondary"))],
    "Detail": [("*", ("Detail", "Ivory", "Accent", "Red"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000

# The gears: tooth size, teeth of the sun, the planets and the ring, and how far the planets' axles are from the middle.
MOD, SUN_T, PLANET_T, RING_T = 0.34, 10, 10, 30
SUN_R, PLANET_R, RING_R = SUN_T * MOD / 2, PLANET_T * MOD / 2, RING_T * MOD / 2
ORBIT = SUN_R + PLANET_R
PLANETS = [math.pi / 4 + math.pi / 2 * k for k in range(4)]


def gear_case(point, _facing):
    """The oil-wet gear case behind the gears: deep green at the edge, bright where the blackout lamps shine in."""
    r = math.hypot(point.y, point.z)
    n = noise.noise(Vector((point.y * 0.55, point.z * 0.55, 0.3)))
    hot = min(1, max(0, 0.42 - abs(r - 3.3) * 0.16 + 1.3 * n)) if r < 6.2 else 1.0
    return tuple(c + (h - c) * hot for c, h in zip(linear("#02120a"), linear("#3cdc5c")))


SHADES = {"Glow": gear_case}


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72, a0=0.0, a1=None):
    """A ring around the axle from (x, r) points, or a piece of one."""
    if a1 is None:
        q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)
    else:
        q.loft(ch, FLAT, [[tuple(W(a0 + (a1 - a0) * i / n, r, x)) for x, r in prof] for i in range(n + 1)])


def on_side(a, r, x, s):
    """A plane on a face of the wheel, looking out along s: its second axis points away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def teeth(r, n, turn=0.0, inward=False):
    """The toothed outline of a gear as (angle, radius) points. The teeth of a ring gear point inward."""
    tip, root = (r - MOD, r + 1.2 * MOD) if inward else (r + MOD, r - 1.2 * MOD)
    out = []
    for i in range(n):
        a = turn + TAU * i / n
        out += [(a + TAU / n * k, v) for k, v in ((-0.3, root), (-0.16, tip), (0.16, tip), (0.3, root), (0.5, root))]
    return out


def gear(q, ch, c, r, n, x0, x1, turn=0.0, bore=0.0):
    """A spur gear around the axle direction through `c`, from x0 to x1, with a chamfer on both faces."""
    c = Vector(c)
    pts = teeth(r, n, turn)
    rings = []
    for x, k in ((x0, -0.08), (x0 + 0.1, 0), (x1 - 0.1, 0), (x1, -0.08)):
        rings.append([tuple(c + W(a, v + k, x)) for a, v in pts])
    q.loft(ch, FLAT, rings)


def chain(q, way, pitch=0.82, width=0.34):
    """A chain along a path on the tire: oval links, each turned a quarter against the one before."""
    path = [Vector(v) for v in way]
    lengths = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(lengths)
    n = max(1, round(total / pitch))
    for i in range(n):
        s, k = (i + 0.5) * total / n, 0
        while s > lengths[k] and k < len(lengths) - 1:
            s -= lengths[k]
            k += 1
        along_ = (path[k + 1] - path[k]).normalized()
        at = path[k] + along_ * s
        out = Vector((0, at.y, at.z)).normalized()
        side = along_.cross(out).normalized()
        flat = side if i % 2 == 0 else out
        h = total / n * 0.66
        oval = [at + along_ * (math.cos(t) * h) + flat * (math.sin(t) * width) for t in (TAU * j / 10 for j in range(10))]
        q.loop("Detail", oval, 0.125, 5)


def tire(w):
    lathe(
        w,
        "Hardware",
        [(-2.3, 7.5), (-2.95, 7.8), (-3.25, 8.6), (-3.3, 9.5), (-3.1, 10.35), (-2.6, 10.85), (-1.8, 11.0), (1.8, 11.0),
         (2.6, 10.85), (3.1, 10.35), (3.3, 9.5), (3.25, 8.6), (2.95, 7.8), (2.3, 7.5), (1.8, 7.8), (-1.8, 7.8)],
        90,
    )  # fmt: skip
    for s in (1, -1):
        for r, x in ((8.35, 3.22), (9.75, 3.25)):  # raised ribs on the side wall
            pipe(w, "Hardware", [W(TAU * i / 90, r, s * x) for i in range(91)], 0.12, 6, 1)
        for i in range(36):  # short raised marks around the side wall, in three groups
            if i % 12 < 8:
                w.slab("Hardware", on_side(TAU * i / 36, 9.05, s * 3.24, s), box(-0.32, -0.28, 0.32, 0.28, 0.1), 0.16, 0.05)
        # the chevron bars of a truck tire: they run from the middle back to the shoulder
        for i in range(22):
            a = TAU * (i + (0 if s > 0 else 0.5)) / 22
            rings = []
            for x, back, top in ((0.18, 0.0, 11.38), (1.4, 0.09, 11.4), (2.55, 0.17, 11.22), (3.12, 0.2, 10.65)):
                lead, trail = a + back - 0.075, a + back + 0.06
                base = top - 0.55
                rings.append(
                    [
                        tuple(W(lead, base, s * x)),
                        tuple(W(lead + 0.018, top, s * x)),
                        tuple(W(trail - 0.018, top, s * x)),
                        tuple(W(trail, base, s * x)),
                    ]
                )
            w.loft("Hardware", FLAT, rings)


def snow_chains(w):
    def over(x):  # how far out the chain lies, so that it rides on the bars and wraps the shoulders
        ax = abs(x)
        return 11.56 if ax < 2.4 else 11.56 - (ax - 2.4) * 1.15

    zigs = 18
    for k in range(zigs):
        s = 1 if k % 2 == 0 else -1
        a0, a1 = TAU * k / zigs, TAU * (k + 1) / zigs
        way = []
        for j in range(9):
            t = j / 8
            x = s * 3.45 * (1 - 2 * t)
            way.append(W(a0 + (a1 - a0) * t, over(x), x))
        chain(w, way)
    for s in (1, -1):
        chain(w, [W(TAU * i / 72, 10.32, s * 3.45) for i in range(73)], 0.9, 0.3)
        for k in range(zigs // 2):  # the hooks that tie the cross chains to the side chain
            a = TAU * (k * 2 + (1 if s > 0 else 0)) / zigs
            c = W(a, 10.35, s * 3.5)
            spun(w, "Accent", c, c + Vector((s * 0.35, 0, 0)), [(0, 0.34), (0.6, 0.34), (1, 0.18)], 8)


def rim(w):
    """The split rim in desert paint: a barrel, a bolted lock ring on each face and four hooded blackout lamps outside."""
    lathe(
        w,
        "Primary",
        [
            (-2.6, 7.9),
            (-2.95, 7.55),
            (-2.85, 6.95),
            (-2.4, 6.4),
            (2.4, 6.4),
            (2.85, 6.95),
            (2.95, 7.55),
            (2.6, 7.9),
            (2.2, 7.6),
            (1.9, 7.0),
            (-1.9, 7.0),
            (-2.2, 7.6),
        ],
        80,
    )
    for s in (1, -1):
        lathe(w, "Primary", [(s * 2.9, 6.1), (s * 3.3, 6.25), (s * 3.42, 6.8), (s * 3.3, 7.3), (s * 2.9, 7.45)], 80)
        lathe(w, "Secondary", [(s * 3.3, 6.55), (s * 3.55, 6.65), (s * 3.55, 7.0), (s * 3.3, 7.1)], 80)
        for i in range(20):
            w.bolt(on_side(TAU * i / 20, 6.82, s * 3.52, s), 0, 0, 0, 0.2)
    for i in range(8):  # wedge clamps that hold the lock ring
        a = TAU * i / 8 + TAU / 16
        f = on_side(a, 7.35, 3.25, 1)
        w.slab("Secondary", f, [(-0.55, -0.45), (0.55, -0.45), (0.4, 0.45), (-0.4, 0.45)], 0.5, 0.14)
        w.bolt(f, 0, 0, 0.5, 0.22)
    for i in range(4):
        a = TAU * i / 4
        f = on_side(a, 6.95, 3.5, 1)
        w.slab("Hardware", f, box(-1.0, -0.55, 1.0, 0.55, 0.3), 0.55, 0.14)
        w.slab("Secondary", f @ Matrix.Translation((0, 0.42, 0.35)), box(-1.12, -0.2, 1.12, 0.26, 0.14), 0.55, 0.08)
        for x in (-0.45, 0.45):
            w.slab("Glow", f, box(x - 0.3, -0.24, x + 0.3, 0.1, 0.1), 0.62, 0.05)


def hub(w, sun, planets):
    """The open wheel hub: planets on a red carrier, a sun gear in the middle and the air line that feeds the tire."""
    for i, a in enumerate(PLANETS):
        c = W(a, ORBIT)
        q = planets[i]  # built around its own axle
        gear(q, "Gold", (0, 0, 0), PLANET_R, PLANET_T, 2.85, 3.95, math.pi / PLANET_T)
        lathe(q, "Hardware", [(3.93, 0.95), (4.0, 1.02), (4.0, 1.2), (3.93, 1.27)], 30)
        for k in range(5):
            t = TAU * k / 5
            spun(
                q,
                "Hardware",
                (3.9, math.cos(t) * 0.68, math.sin(t) * 0.68),
                (4.0, math.cos(t) * 0.68, math.sin(t) * 0.68),
                [(0, 0.22), (1, 0.22)],
                10,
            )
        # the planet's pin with its cap on the carrier
        spun(w, "Detail", c + Vector((3.9, 0, 0)), c + Vector((4.75, 0, 0)), [(0, 0.55), (0.6, 0.55), (0.7, 0.42), (1, 0.34)], 18)
        w.bolt(on_side(a, ORBIT, 4.7, 1), 0, 0, 0, 0.26)
        f = face(W(a, 0, 4.1), W(a + math.pi / 2, 1), W(a, 1), Vector((1, 0, 0)))
        w.slab(
            "Accent",
            f,
            [(-0.34, 1.0), (0.34, 1.0), (0.3, ORBIT), (0.62, 5.5), (0.75, 6.55), (-0.75, 6.55), (-0.62, 5.5), (-0.3, ORBIT)],
            0.34,
            0.08,
        )
        spun(w, "Accent", c + Vector((4.05, 0, 0)), c + Vector((4.5, 0, 0)), [(0, 0.8), (0.5, 0.82), (1, 0.62)], 20)
        w.bolt(f, 0, 5.95, 0.34, 0.27)
    lathe(w, "Accent", [(4.05, 0.62), (4.5, 0.66), (4.5, 0.9), (4.05, 0.95)], 32)
    gear(sun, "Detail", (0, 0, 0), SUN_R, SUN_T, 2.8, 4.0)
    spun(sun, "Hardware", (3.9, 0, 0), (4.03, 0, 0), [(0, 1.2), (1, 1.1)], 24)
    boltring(sun, Vector((4.0, 0, 0)), (0, 1, 0), (0, 0, 1), 0.82, 6, 0.17)
    spun(sun, "Accent", (3.95, 0, 0), (4.2, 0, 0), [(0, 0.5), (1, 0.4)], 6)
    # the air union in the middle and its braided line to the valve on the rim
    spun(w, "Detail", (4.45, 0, 0), (4.62, 0, 0), [(0, 0.6), (0.5, 0.62), (1, 0.5)], 20)
    spun(w, "Red", (4.55, 0, 0), (4.95, 0, 0), [(0, 0.38), (0.7, 0.38), (1, 0.24)], 6)
    va = math.radians(90)
    braid(w, [(4.75, 0.15, 0.3), W(va - 0.18, 2.3, 4.95), W(va + 0.12, 4.9, 4.85), W(va, 7.3, 3.9)], 0.2, "Red", "Red")
    f = on_side(va, 7.45, 3.3, 1)
    w.slab("Detail", f, box(-0.45, -0.4, 0.45, 0.4, 0.15), 0.75, 0.12)
    spun(w, "Accent", W(va, 7.45, 4.0), W(va, 7.45, 4.45), [(0, 0.28), (1, 0.2)], 8)


def gear_box(p, lamp):
    """What stands still behind the gears: the green-lit case, the ring gear bolted to the axle and its stiffening ribs."""
    lathe(lamp, "Glow", [(2.45, 1.0), *((2.62, r) for r in (1.2, 2.0, 2.8, 3.6, 4.4, 5.2)), (2.45, 5.5)], 60)
    for i in range(12):  # thin ribs cast into the case, dark against the light
        f = on_side(TAU * i / 12, 0, 2.55, 1)
        lamp.slab("Hardware", f, [(-0.13, 1.2), (0.13, 1.2), (0.22, 5.4), (-0.22, 5.4)], 0.2, 0.04)
    inner = teeth(RING_R, RING_T, inward=True)
    prof = lambda a, r: [
        tuple(W(a, r, 2.7)),
        tuple(W(a, 6.0, 2.7)),
        tuple(W(a, 6.0, 3.75)),
        tuple(W(a, r + 0.08, 3.75)),
        tuple(W(a, r, 3.65)),
    ]
    p.loft("Secondary", FLAT, [prof(a, r) for a, r in inner + inner[:1]], False)
    lathe(p, "Detail", [(3.7, 5.72), (3.88, 5.76), (3.88, 6.0), (3.7, 6.04)], 72)
    for i in range(24):
        p.bolt(on_side(TAU * i / 24, 5.87, 3.86, 1), 0, 0, 0, 0.09)


def inner_face(w):
    """The side towards the mech: a ribbed brake drum with its bolts."""
    lathe(w, "Secondary", [(-1.6, 6.45), (-2.5, 6.3), (-2.9, 5.8), (-2.95, 4.2), (-2.4, 3.9), (-1.6, 3.9)], 64)
    for i in range(18):
        f = on_side(TAU * i / 18, 0, -2.9, -1)
        w.slab("Secondary", f, [(-0.18, 4.3), (0.18, 4.3), (0.3, 5.8), (-0.3, 5.8)], 0.35, 0.08)
        w.bolt(on_side(TAU * i / 18 + TAU / 36, 5.25, -2.92, -1), 0, 0, 0, 0.2)
    lathe(w, "Accent", [(-2.8, 3.55), (-3.3, 3.6), (-3.35, 4.1), (-2.8, 4.15)], 48)
    for i in range(10):
        w.bolt(on_side(TAU * i / 10, 3.85, -3.32, -1), 0, 0, 0, 0.2)


def arm(p):
    """The still arm on the inner side: a portal gear housing, a box arm up to the mounting plate, two shocks and the air tank."""
    spun(p, "Detail", (-4.0, 0, 0), (2.6, 0, 0), [(0, 1.0), (1, 1.0)], 20)
    spun(p, "Secondary", (-4.85, 0, 0), (-2.5, 0, 0), [(0, 2.5), (0.12, 3.1), (0.6, 3.1), (0.65, 2.7), (1, 2.6)], 36)
    boltring(p, Vector((-4.85, 0, 0)), (0, -1, 0), (0, 0, 1), 2.55, 12, 0.22)
    spun(p, "Accent", (-5.0, 0, 0), (-4.8, 0, 0), [(0, 1.3), (1, 1.2)], 28)
    boltring(p, Vector((-5.0, 0, 0)), (0, -1, 0), (0, 0, 1), 0.85, 6, 0.17)
    leg = [(-4.35, 0, 1.8), (-4.45, 0, 5.0), (-4.45, 0, 8.4), (-4.2, 0, 10.4), (-3.2, 0, 11.5)]
    shell(p, "Secondary", leg, [(2.0, 0.55), (1.75, 0.55), (1.6, 0.55), (1.8, 0.55), (2.2, 0.55)], (-1, 0, 0), 0, 1, Y, SQUARE)
    for z in (4.0, 8.9):
        p.slab("Hardware", face((-4.9, 0, z), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), box(-1.95, -0.35, 1.95, 0.35, 0.15), 0.1, 0.03)
    stripes(p, face((-4.92, 0, 6.3), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 3.0, 1.6, 4, "Gold", "Hardware")
    for y in (2.55, -2.55):  # a shock absorber on each side of the arm
        a, c = Vector((-4.2, y * 1.05, 1.2)), Vector((-4.1, y * 1.45, 9.9))
        spring(p, a.lerp(c, 0.08), a.lerp(c, 0.92), 0.66, 8, 0.17, "Gold", "Detail")
        lug(p, (-4.55, a.y, a.z), (-3.45, a.y, a.z), 0.62)
        lug(p, (-4.55, c.y, c.z), (-3.45, c.y, c.z), 0.55)
        p.horn("Secondary", [(-4.3, 0, c.z + 0.5), (-4.15, c.y, c.z)], [0.6, 0.45], 8)
    # the air tank of the tire pressure system, strapped behind the arm, and its hose down to the axle
    spun(p, "Red", (-4.1, -4.4, 3.6), (-4.1, -4.4, 7.9), [(0, 0.45), (0.06, 0.85), (0.14, 0.9), (0.86, 0.9), (0.94, 0.85), (1, 0.45)], 20)
    for z in (4.6, 6.9):
        spun(p, "Detail", (-4.1, -4.4, z - 0.18), (-4.1, -4.4, z + 0.18), [(0, 0.98), (1, 0.98)], 20)
        p.horn("Hardware", [(-4.3, -1.6, z), (-4.2, -3.7, z)], [0.3, 0.3], 8)
    braid(p, [(-4.1, -4.4, 3.4), (-4.5, -3.9, 1.6), (-4.65, -2.0, 0.9), (-4.62, -0.6, 0.45)], 0.2, "Red", "Red")
    gauge(p, frame((-4.75, -4.4, 8.75), (0, -1, 0), (0, 0, 1)), 0.75)
    p.hose([(-4.55, 2.9, 11.2), (-4.65, 3.9, 8.0), (-4.6, 3.7, 3.0), (-4.6, 2.2, 0.4)], 0.18, "Hardware")
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.95, -3.5, 2.4, 3.5, 0.9), 0.6, 0.12)
    p.slab("Secondary", frame((0, 0, 11.3), X, Y), box(-4.5, -2.9, 1.9, 2.9, 0.7), 0.15, 0.03)
    for x in (-3.9, 1.3):
        for y in (-2.6, 2.6):
            p.bolt(frame((x, y, 11.4), Y, X), 0, 0, 0, 0.3)
            p.bolt(frame((x, y, 11.3), X, -Vector(Y)), 0, 0, 0, 0.22)


def build():
    b = Remake("MilitaryWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    sun = b.node("sun", (0, 0, 0), None, 0.04)
    planets = [b.node(f"planet{i}", tuple(W(a, ORBIT)), None, 0.04) for i, a in enumerate(PLANETS)]
    lamp = b.node("lamp", (0, 0, 0), None, 0)
    tire(w)
    snow_chains(w)
    rim(w)
    hub(w, sun, planets)
    inner_face(w)
    gear_box(p, lamp)
    arm(p)
    b.round = (1, 2)
    b.spots["orbit"] = [ORBIT, *PLANETS]
    b.shine = dict(
        Primary=(0.35, 0.48),
        Secondary=(0.35, 0.5),
        Accent=(0.4, 0.45),
        Hardware=(0.15, 0.7),
        Detail=(0.85, 0.36),
        Gold=(0.85, 0.3),
        Red=(0.3, 0.4),
        Ivory=(0, 0.6),
    )
    chips(p, 70, 3, "Secondary", 0.9)
    chips(w, 90, 4, "Primary", 0.8)
    return b
