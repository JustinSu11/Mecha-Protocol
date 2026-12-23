"""Salvage seeker, "Stray Dog". A junkyard guard: a motorcycle gearbox, a fork tube barrel with a studded collar and chain, a dented food bowl full of spark plug darts, and an old headlight on a spring gooseneck that sniffs about. Mech at -x, muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#b5381b",
    Secondary="#aab1b8",
    Accent="#7c4420",
    Hardware="#17181a",
    Detail="#8d949a",
    Gold="#e6ac2c",
    Ivory="#efe9da",
    Red="#d22c1c",
)
# The head on its gooseneck sweeps in the game, its lamp with it.
MESHES = meshes({"Glow.LampA": [("head", ("Glow",))], "Primary.LampA": [("head", None)]})
GLOW = "#ff9058"


def reflector_light(co, no):
    """Shares of the glow. The reflector is fluted, and dims from the lamp in its middle to its rim."""
    # From the neck along the way the head looks.
    d = (co[0] - 2.49, co[1] - 4.71, co[2] + 1.25)
    on = -d[0] * 0.099 + d[1] * 0.99 - d[2] * 0.099
    side = (d[0] + on * 0.099, d[1] - on * 0.99, d[2] + on * 0.099)
    far = math.sqrt(sum(v * v for v in side))
    flute = 0.82 + 0.18 * math.cos(math.atan2(side[2], side[0]) * 12)
    k = min(1, max(0.6, (1.3 - 0.45 * far) * flute))
    return (k, k, k)


SHADES = {"Glow": reflector_light}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("SalvageSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    rr = random.Random(7)

    def side(x, t=1):  # a plane that faces +x (or -x): u runs along the gun, v up
        return frame((x, 0, 0), Y, Z) if t > 0 else frame((x, 0, 0), (0, -1, 0), Z)

    def xs(q, ch, y, z, x0, x1, prof, n=28):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def bx(q, y, z, x, r, n, size, ch="Secondary"):
        for i in range(n):
            a = TAU * i / n + 0.3
            q.bolt(frame((x, y + math.cos(a) * r, z + math.sin(a) * r), Y, Z), 0, 0, 0, size, ch)

    # ---- the gearbox: two cast halves with a flanged seam, rounded like the real case
    case = [
        (-9.3, -1.5),
        (-8.3, -2.55),
        (-6.0, -2.75),
        (-4.6, -3.0),
        (-2.9, -2.7),
        (-2.35, -1.6),
        (-2.3, 0.9),
        (-3.0, 1.8),
        (-5.2, 2.1),
        (-7.6, 1.85),
        (-9.1, 0.9),
        (-9.6, -0.4),
    ]
    p.slab("Primary", frame((-1.3, 0, 0), Y, Z), case, 2.6, 0.5, both=True)
    ctr = V3((0, -5.8, -0.4))
    ring_ = [V3((0, y, z)) for y, z in case]
    p.slab(
        "Detail",
        frame((-0.17, 0, 0), Y, Z),
        [tuple(x for x in ((V3((0, y, z)) - ctr) * 1.055 + ctr)[1:]) for y, z in case],
        0.34,
        0.07,
        both=True,
    )
    for i, (y, z) in enumerate(case):
        a = V3((0, y, z))
        b_ = V3((0, *case[(i + 1) % len(case)]))
        for c in (a.lerp(b_, 0.5),):
            d = (c - ctr).normalized()
            o = c + d * 0.12
            spun(p, "Detail", o + X_(-0.45), o + X_(0.45), [(0, 0.24), (1, 0.24)], 10)
            p.bolt(frame(o + X_(0.45), Y, Z), 0, 0, 0, 0.14, "Secondary")
    # the clutch cover on the outer face: a stepped black dome with a chrome ring of bolts and a brass oil window
    xs(p, "Hardware", -7.0, -0.35, 1.25, 2.15, [(0, 2.05), (0.3, 2.05), (0.42, 1.8), (0.75, 1.7), (1, 1.45)], 40)
    xs(p, "Secondary", -7.0, -0.35, 1.45, 1.75, ring(1.82, 2.18, 0.3, 0.07), 40)
    bx(p, -7.0, -0.35, 1.75, 2.0, 9, 0.13)
    xs(p, "Secondary", -7.0, -0.35, 2.1, 2.32, [(0, 1.05), (0.5, 1.05), (1, 0.85)], 32)
    xs(p, "Primary", -7.0, -0.35, 2.25, 2.45, [(0, 0.7), (1, 0.5)], 6)
    p.bolt(frame((2.45, -7.0, -0.35), Y, Z), 0, 0, 0, 0.2, "Secondary")
    xs(p, "Gold", -6.55, -1.75, 2.0, 2.2, ring(0.2, 0.42, 0.2, 0.05), 16)
    xs(p, "Gold", -6.55, -1.75, 2.0, 2.1, [(0, 0.22), (1, 0.2)], 12)
    for k in range(5):
        p.slab("Detail", face((1.33, -9.0 + k * 0.2, 1.0), Y, Z, X), box(-0.05, -0.5, 0.05, 0.4 + k * 0.08), 0.1, 0.02)
    # the sprocket cover, the sprocket itself and the kickstart
    xs(p, "Hardware", -3.8, -1.35, 1.25, 1.6, [(0, 1.15), (0.6, 1.15), (1, 1.0)], 28)
    sp_ = b.node("sprocket", (1.82, -3.8, -1.35), None, 0.02)
    teeth = []
    for i in range(14):
        a = TAU * i / 14
        for da, r in ((0, 0.78), (0.09, 1.05), (0.2, 1.05), (0.3, 0.78)):
            teeth.append((math.cos(a + da) * r, math.sin(a + da) * r))
    sp_.slab("Secondary", frame((-0.12, 0, 0), Y, Z), teeth, 0.24, 0.03, both=True)
    for i in range(5):
        a = TAU * i / 5
        sp_.slab(
            "Hardware",
            frame((0.1, 0, 0), Y, Z),
            [
                (math.cos(a) * 0.48 + math.cos(a + k * TAU / 8) * 0.17, math.sin(a) * 0.48 + math.sin(a + k * TAU / 8) * 0.17)
                for k in range(8)
            ],
            0.05,
            0.01,
        )
    xs(sp_, "Gold", 0, 0, 0, 0.35, [(0, 0.34), (0.6, 0.34), (1, 0.2)], 6)
    pipe(p, "Secondary", [(1.6, -5.0, 0.9), (2.55, -5.0, 1.0), (2.75, -5.6, 1.9), (2.75, -6.9, 2.3)], 0.2, 10, 4)
    spun(p, "Hardware", (2.75, -6.6, 2.24), (2.75, -7.75, 2.42), [(0, 0.3), (0.1, 0.4), (0.9, 0.4), (1, 0.28)], 10)
    xs(p, "Hardware", -5.0, 0.9, 1.2, 1.75, [(0, 0.5), (1, 0.45)], 12)
    # underneath: sump ribs, drain plug and a foot peg bracket
    for k in range(7):
        p.slab("Detail", frame((-1.15, -7.9 + k * 0.48, -3.05), X, Y), box(0, 0, 2.3, 0.2, 0.08), 0.42, 0.05)
    p.slab("Hardware", frame((-1.25, -8.1, -3.15), X, Y), box(0, 0, 0.3, 3.6, 0.06), 0.45, 0.05)
    p.slab("Hardware", frame((0.95, -8.1, -3.15), X, Y), box(0, 0, 0.3, 3.6, 0.06), 0.45, 0.05)
    spun(p, "Gold", (0.2, -4.2, -2.9), (0.2, -4.2, -3.4), [(0, 0.42), (0.6, 0.42), (1, 0.3)], 6)
    # ---- the finned cylinder on top, its plug, lead and the little exhaust that shakes while it idles
    jug = b.node("jug", (-0.1, -7.4, 1.72), None, 0.02)
    spun(jug, "Hardware", (0, 0, 0), (0, -0.3, 1.7), [(0, 0.75), (1, 0.66)], 20)
    u_ = V3((0, -0.3, 1.7)).normalized()
    v_ = u_.cross(V3((1, 0, 0))).normalized()
    for k in range(6):
        w = 1.25 - k * 0.06
        jug.slab(
            "Secondary",
            frame(u_ * (0.25 + k * 0.23), X, -v_ if X_(1).cross(-v_).dot(u_) > 0 else v_),
            box(-w, -w * 0.85, w, w * 0.85, 0.4),
            0.09,
            0.02,
        )
    spun(jug, "Primary", u_ * 1.6, u_ * 1.95, [(0, 0.75), (0.6, 0.75), (1, 0.5)], 14)
    spun(jug, "Ivory", u_ * 1.9, u_ * 2.2, [(0, 0.18), (0.5, 0.22), (1, 0.14)], 10)
    pipe(p, "Hardware", [(-0.1, -7.95, 3.75), (0.7, -7.4, 3.8), (1.2, -5.8, 3.0), (0.9, -4.6, 2.05)], 0.12, 7, 5)
    pipe(p, "Secondary", [(0.0, -8.1, 2.5), (0.5, -8.9, 2.6), (0.9, -9.3, 1.9), (1.0, -9.6, 0.7), (1.0, -10.0, 0.5)], 0.34, 10, 4)
    spun(p, "Hardware", (1.0, -9.45, 1.1), (1.0, -10.05, 0.45), [(0, 0.36), (0.2, 0.5), (1, 0.5)], 14)
    b.spots["exhaust"] = [1.0, -10.2, 0.35]
    for k in range(5):
        o = V3((0.15 + 0.15 * k, -8.45 - 0.2 * k, 2.6 - 0.07 * k))
    # a number plate, torn off some bike, wired over the back
    p.slab("Gold", face((1.32, -8.7, 1.0), Y, Z, X), box(-0.6, -0.45, 0.75, 0.45, 0.1), 0.12, 0.03)
    for k in range(3):
        p.slab("Hardware", face((1.44, -8.95 + k * 0.42, 1.0), Y, Z, X), box(-0.12, -0.28, 0.12, 0.28, 0.05), 0.06, 0.01)
    lug(p, (-3.6, -5.8, -0.4), (-1.3, -5.8, -0.4), 1.6)
    # ---- the barrel: a chrome fork tube out of a black receiver, a slotted sleeve, and a ring muzzle
    BX, BZ = -0.35, 1.35
    AX = Matrix.Translation((BX, 0, BZ))
    at = lambda y, a=0, r=0: V3((BX + math.cos(a) * r, y, BZ + math.sin(a) * r))
    spun(p, "Hardware", at(-4.0), at(0.3), [(0, 0.7), (0.05, 1.0), (0.85, 1.0), (0.9, 1.12), (1, 0.95)], 8)
    for y in (-1.6, -0.9, -0.2):
        hoop(p, "Primary", y, y + 0.3, 0.9, 1.16, 0.06, 8, AX)
    tube(p, "Secondary", [(0.2, 0.3), (0.2, 0.58), (6.0, 0.58), (6.1, 0.5), (8.7, 0.5), (8.7, 0.3)], 24, AX)
    tube(p, "Hardware", [(0.3, 0.62), (0.3, 0.8), (2.7, 0.8), (2.7, 0.62)], 24, AX)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        for y in (0.8, 1.7):
            p.slab(
                "Secondary",
                face(at(y + 0.2, a, 0.78), Y, (-math.sin(a), 0, math.cos(a)), (math.cos(a), 0, math.sin(a))),
                box(-0.3, -0.13, 0.3, 0.13, 0.1),
                0.07,
                0.02,
            )
    for y in (2.7, 6.1):
        hoop(p, "Gold", y, y + 0.3, 0.45, 0.86 if y < 3 else 0.7, 0.08, 20, AX)
    for y in (6.9, 7.3, 7.7):
        hoop(p, "Hardware", y, y + 0.2, 0.4, 0.72, 0.05, 20, AX)
    tube(p, "Hardware", [(8.55, 0.3), (8.55, 0.8), (8.9, 0.82), (8.9, 0.3)], 20, AX)
    tube(p, "Secondary", [(9.6, 0.36), (9.55, 0.76), (9.95, 0.72), (10.0, 0.4)], 20, AX)
    for i in range(4):
        a = TAU * i / 4 + 0.78
        pipe(p, "Secondary", [at(8.8, a, 0.66), at(9.7, a, 0.62)], 0.11, 6, 1)
    # the collar: thick leather with two stitched edges, pointed studs, a buckle and a D ring
    tube(p, "Accent", [(3.45, 0.5), (3.45, 1.02), (3.6, 1.14), (5.1, 1.14), (5.25, 1.02), (5.25, 0.5)], 36, AX)
    for y in (3.66, 5.04):
        for i in range(30):
            a = TAU * i / 30
            p.slab(
                "Ivory",
                face(at(y, a, 1.13), (-math.sin(a), 0, math.cos(a)), Y, (math.cos(a), 0, math.sin(a))),
                box(-0.08, -0.028, 0.08, 0.028),
                0.05,
                0.006,
            )
    for i in range(10):
        a = TAU * i / 10 + 0.12
        e = V3((math.cos(a), 0, math.sin(a)))
        o = at(4.35, a, 1.12)
        if i == 7:
            continue
        spun(p, "Secondary", o, o + e * 0.12, [(0, 0.34), (1, 0.3)], 8)
        spun(p, "Secondary", o + e * 0.1, o + e * 0.62, [(0, 0.25), (1, 0.015)], 4)
    a = TAU * 7 / 10 + 0.12
    e = V3((math.cos(a), 0, math.sin(a)))
    t = V3((-math.sin(a), 0, math.cos(a)))
    o = at(4.35, a, 1.2)
    p.loop(
        "Secondary",
        [
            o + t * x + yv(y)
            for x, y in ((-0.42, -0.6), (0.42, -0.6), (0.5, -0.3), (0.5, 0.3), (0.42, 0.6), (-0.42, 0.6), (-0.5, 0.3), (-0.5, -0.3))
        ],
        0.11,
        8,
    )
    pipe(p, "Secondary", [o + yv(0) + e * 0.08 - t * 0.5, o + e * 0.16 + t * 0.55], 0.07, 6, 1)
    ringp = at(4.9, -1.15, 1.35)
    p.loop("Secondary", [ringp + V3((math.cos(TAU * i / 12) * 0.32, 0, math.sin(TAU * i / 12) * 0.32)) for i in range(12)], 0.09, 6)
    # the tag
    tg = b.node("tag", tuple(ringp + V3((0, -0.05, -0.3))), None, 0.02)
    tg.loop("Secondary", [(math.cos(TAU * i / 10) * 0.2, 0, -0.05 + math.sin(TAU * i / 10) * 0.2) for i in range(10)], 0.055, 6)
    spun(tg, "Gold", (0, -0.08, -0.85), (0, 0.08, -0.85), [(0, 0.55), (0.25, 0.66), (0.75, 0.66), (1, 0.55)], 20)
    for y in (0.09,):
        tg.slab("Hardware", face((0, y, -0.85), X, Z, Y), box(-0.3, -0.06, 0.3, 0.06), 0.05, 0.01)
        [tg.ball("Hardware", (x, y + 0.02, -0.85 + z), 0.085, 8) for x, z in ((-0.3, 0.12), (-0.3, -0.12), (0.3, 0.12), (0.3, -0.12))]
    # ---- the chain: heavy links from the collar ring, looping under the outer side, back to a shackle on the gearbox
    ch_ = b.node("chain", (0.9, 0, 0.3), None, 0.02)
    from kit.kit import _curve

    path = _curve(
        [
            ringp + V3((0, -0.1, -0.1)),
            V3((1.0, 3.5, -0.9)),
            V3((1.9, 2.0, -2.6)),
            V3((2.25, 0, -3.25)),
            V3((2.2, -1.8, -2.75)),
            V3((1.65, -2.75, -1.5)),
            V3((1.45, -2.7, -0.1)),
        ],
        12,
    )
    L = [0]
    [L.append(L[-1] + (b_ - a).length) for a, b_ in zip(path, path[1:])]

    def along_(s):
        for i in range(len(path) - 1):
            if L[i + 1] >= s:
                return path[i].lerp(path[i + 1], (s - L[i]) / max(1e-6, L[i + 1] - L[i])), (path[i + 1] - path[i]).normalized()
        return path[-1], (path[-1] - path[-2]).normalized()

    n = int(L[-1] / 0.5)
    for k in range(n):
        c, d = along_((k + 0.5) * L[-1] / n)
        u = d.cross(V3((1, 0, 0))).normalized()
        v = d.cross(u)
        w = u if k % 2 else v
        c = c - ch_at if False else c - V3((0.9, 0, 0.3))
        ch_.loop("Detail", [c + d * (math.cos(TAU * i / 10) * 0.39) + w * (math.sin(TAU * i / 10) * 0.25) for i in range(10)], 0.095, 6)
    p.loop(
        "Secondary",
        [V3((1.45, -2.7, -0.1)) + V3((0, math.cos(TAU * i / 12) * 0.42, math.sin(TAU * i / 12) * 0.42)) for i in range(12)],
        0.13,
        8,
    )
    xs(p, "Hardware", -2.7, 0.25, 1.0, 1.55, [(0, 0.4), (1, 0.34)], 8)
    # ---- the food bowl: a dented steel dish as the drum of the magazine, opening forwards, turning on the gearbox output shaft
    CZ = -1.75
    spun(p, "Secondary", (0, -2.4, CZ), (0, -1.5, CZ), [(0, 0.7), (1, 0.5)], 16)
    bw = b.node("bowl", (0, -0.4, CZ), None, 0.03)

    def bowl_ring(y, r, dent=0.0, n=44):
        out = []
        for i in range(n):
            a = TAU * i / n
            k = 1 - dent * (math.exp(-(((a - 0.25) / 0.3) ** 2)) + 0.7 * math.exp(-(((a - 3.9) / 0.22) ** 2)))
            out.append((math.cos(a) * r * k, y, math.sin(a) * r * k))
        return out

    bw.loft(
        "Secondary",
        F,
        [
            bowl_ring(y, r, d)
            for y, r, d in (
                (-1.3, 0.6, 0),
                (-1.3, 2.05, 0),
                (-1.15, 2.15, 0),
                (-0.95, 2.08, 0.06),
                (-0.35, 1.72, 0.15),
                (0.15, 1.62, 0.06),
                (0.3, 1.82, 0),
                (0.5, 1.8, 0),
                (0.5, 1.58, 0),
                (0.2, 1.45, 0),
                (-0.8, 1.5, 0),
                (-0.95, 0.6, 0),
            )
        ],
    )
    tube(bw, "Primary", [(-0.8, 1.9), (-0.8, 2.02), (-0.05, 1.72), (-0.05, 1.6)], 44)
    # a paw print pressed into the side, three times around
    for k in range(3):
        a = TAU * k / 3 - 0.1
        for da, dy, r in ((0, -0.42, 0.3), (-0.24, 0.0, 0.14), (-0.085, 0.14, 0.14), (0.085, 0.14, 0.14), (0.24, 0.0, 0.14)):
            e = V3((math.cos(a + da), 0, math.sin(a + da)))
            spun(bw, "Gold", e * 1.82 + yv(-0.45 + dy), e * 1.94 + yv(-0.45 + dy), [(0, r), (0.6, r * 0.92), (1, r * 0.5)], 10)

    def plug(q, c, roll=0.0, L=1.0):  # a spark plug with fins: a dart
        at_ = lambda y: V3(c) + yv(y)
        spun(
            q,
            "Ivory",
            at_(-0.6),
            at_(0.75),
            [
                (0, 0.2),
                (0.1, 0.26),
                (0.16, 0.2),
                (0.26, 0.27),
                (0.33, 0.2),
                (0.43, 0.27),
                (0.5, 0.2),
                (0.6, 0.27),
                (0.67, 0.2),
                (0.75, 0.3),
                (1, 0.34),
            ],
            10,
        )
        spun(q, "Gold", at_(-0.85), at_(-0.55), [(0, 0.1), (0.5, 0.16), (1, 0.14)], 8)
        spun(q, "Detail", at_(0.72), at_(1.12), [(0, 0.42), (0.15, 0.46), (0.85, 0.46), (1, 0.38)], 6)
        spun(
            q,
            "Secondary",
            at_(1.1),
            at_(1.75),
            [(0, 0.3), (0.1, 0.34), (0.2, 0.27), (0.3, 0.33), (0.4, 0.27), (0.5, 0.33), (0.6, 0.27), (0.7, 0.33), (0.8, 0.27), (1, 0.28)],
            10,
        )
        spun(q, "Hardware", at_(1.72), at_(2.25), [(0, 0.17), (1, 0.015)], 7)
        for i in range(3):
            a = TAU * i / 3 + roll
            e = V3((math.cos(a), 0, math.sin(a)))
            q.slab("Red", frame(at_(-0.45), Y, e), [(-0.25, 0.16), (0.7, 0.2), (0.25, 0.66), (-0.35, 0.66)], 0.06, 0.01)

    plug(bw, (0, 1.2, 0), 0.4)
    for i in range(6):
        a = TAU * i / 6 + 0.2
        plug(bw, (math.cos(a) * 1.02, 0.85 + rr.uniform(-0.1, 0.2), math.sin(a) * 1.02), rr.uniform(0, 2))
    b.spots["plugs"] = [[math.cos(TAU * i / 6 + 0.2) * 1.02, -0.4 + 3.1, CZ + math.sin(TAU * i / 6 + 0.2) * 1.02] for i in range(6)]
    # the chute that lifts a plug from the bowl into the receiver
    for s in (1, -1):
        pipe(p, "Gold", [(BX + s * 0.5, 1.4, CZ + 1.85), (BX + s * 0.5, 0.7, BZ - 1.4), (BX + s * 0.5, -0.6, BZ - 0.7)], 0.13, 6, 4)
    for k in range(4):
        y, z = ((1.35, CZ + 1.9), (0.9, -0.15), (0.45, 0.2), (0, 0.45))[k]
        pipe(p, "Secondary", [(BX - 0.5, y, z), (BX + 0.5, y, z)], 0.08, 6, 1)

    # ---- the gooseneck: spring, knuckle, spring, ball
    def knuckle(c, r=0.55):
        xs(p, "Hardware", c[1], c[2], c[0] - 0.55, c[0] + 0.55, [(0, r * 0.8), (0.15, r), (0.85, r), (1, r * 0.8)], 16)
        p.bolt(frame((c[0] + 0.55, c[1], c[2]), Y, Z), 0, 0, 0, r * 0.45, "Gold")

    N0, N1, N2 = V3((1.0, -3.6, 1.45)), V3((2.85, 2.0, 1.95)), V3((2.5, 4.9, -1.25))
    spun(p, "Hardware", (0.7, -3.6, 1.3), (1.5, -3.55, 1.5), [(0, 0.75), (0.6, 0.75), (1, 0.55)], 12)
    for a_, c_ in ((N0 + V3((0.3, 0.2, 0.05)), N1), (N1, N2 + V3((0, -0.2, 0)))):
        d = (c_ - a_).normalized()
        spring(p, a_ + d * 0.5, c_ - d * 0.5, 0.42, int((c_ - a_).length * 2.3), 0.12, "Secondary", "Hardware")
    knuckle(N1)
    knuckle(N0 + V3((0.35, 0.15, 0)), 0.45)
    pipe(p, "Red", [(1.1, -3.0, 2.1), (2.4, -1.0, 2.9), (3.3, 2.0, 2.6), (3.2, 3.6, 0.7), (2.95, 4.4, -0.7), (2.6, 5.4, -1.15)], 0.1, 7, 6)
    p.ball("Gold", tuple(N2 + V3((0, 0.1, 0))), 0.55, 16)
    b.spots["neck"] = list(N2)
    # ---- the head: a painted bucket, a chrome rim, a reflector with a bulb in it and a stone guard
    h = b.node("head", tuple(N2), (-0.1, 0, 0.1), 0.04)
    R = 1.5
    spun(h, "Hardware", (0, 0.15, 0), (0, 0.8, 0), [(0, 0.35), (1, 0.5)], 12)
    tube(h, "Primary", [(0.45, 0.1), (0.55, 0.72), (0.85, 1.15), (1.35, 1.42), (2.2, R), (2.2, R - 0.16), (1.45, 1.24), (0.75, 0.5)], 40)
    for y, r in ((1.35, 1.43), (1.9, 1.5)):
        tube(h, "Secondary", [(y, r - 0.05), (y, r + 0.09), (y + 0.14, r + 0.09), (y + 0.14, r - 0.05)], 40)
    tube(h, "Secondary", [(2.15, 1.3), (2.15, 1.68), (2.35, 1.75), (2.65, 1.64), (2.72, 1.42), (2.55, 1.34), (2.4, 1.3)], 44)
    for i in range(8):
        a = TAU * i / 8
        e = V3((math.cos(a), 0, math.sin(a)))
        spun(h, "Hardware", e * 1.55 + yv(2.55), e * 1.58 + yv(2.82), [(0, 0.12), (1, 0.09)], 8)
    # the reflector: a fluted bowl with a lit filament across it
    h.turned(
        "Glow", (0, 1.55, 0), (0, 2.25, 0), [(0, 0.2), (0.2, 0.55), (0.35, 0.75), (0.5, 0.93), (0.7, 1.1), (0.85, 1.21), (1, 1.32)], 48
    )
    for i in range(12):
        a = TAU * i / 12 + 0.13
        e = V3((math.cos(a), 0, math.sin(a)))
        pipe(h, "Gold", [e * 0.5 + yv(2.14), e * 0.9 + yv(2.24), e * 1.3 + yv(2.3)], 0.035, 4, 1)
    pipe(h, "Ivory", [(-0.55, 2.3, 0), (-0.28, 2.34, 0.14), (0, 2.3, -0.1), (0.28, 2.34, 0.14), (0.55, 2.3, 0)], 0.075, 6, 4)
    spun(h, "Secondary", (0, 2.2, 0), (0, 2.55, 0), [(0, 0.26), (0.6, 0.3), (1, 0.12)], 14)
    for x in (-0.55, 0.55):
        z = math.sqrt(1.42**2 - x * x)
        pipe(h, "Hardware", [(x, 2.6, -z), (x, 2.95, -z * 0.55), (x, 3.02, 0), (x, 2.95, z * 0.55), (x, 2.6, z)], 0.075, 6, 4)
    pipe(h, "Hardware", [(-1.42, 2.6, 0), (-0.8, 3.0, 0), (0, 3.1, 0), (0.8, 3.0, 0), (1.42, 2.6, 0)], 0.075, 6, 4)
    # the hood over the lens is cut from an old mudguard, with rivets, and the parking lamp sits on the flank
    arc(h, "Primary", along((0, 2.05, 0), (0, 3.2, 0)), 1.7, 1.83, 0.35, math.pi - 0.35, 0, 1.05, 0.04, 18) if False else None
    for s in (1, -1):
        xs(h, "Gold", 1.3, 0, s * 1.3, s * 1.62, [(0, 0.34), (0.6, 0.34), (1, 0.2)], 12)
    stripes(h, face((0, 1.6, 1.5), X, Y, Z), 1.3, 0.45, 4, "Ivory", "Hardware")
    b.shine = dict(
        Primary=(0.35, 0.45),
        Secondary=(0.9, 0.36),
        Accent=(0.05, 0.62),
        Hardware=(0.4, 0.46),
        Detail=(0.85, 0.34),
        Gold=(0.85, 0.3),
        Ivory=(0, 0.3),
        Red=(0.2, 0.35),
    )
    chips(p, 30, 3, "Primary", 0.75)
    return b
