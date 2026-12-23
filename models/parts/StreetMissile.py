"""Street missile, "Wrong Turn". A white missile with road signs for fins, on a traffic light mast. y is forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#eef1f4",
    Secondary="#f5bc0c",
    Accent="#1457c8",
    Hardware="#15171a",
    Detail="#b4bcc2",
    Copper="#d8902f",
    Red="#d61f1a",
    Gold="#ffd21c",
    Ivory="#f4f4ee",
    Foam="#2b2f36",
)
MESHES = meshes()
GLOW = "#3ac878"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("StreetMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(9)
    V3 = Vector
    CX, CZ, R = 2.7, 1.95, 1.95

    def P(a, r, y):
        return V3((CX + math.cos(a) * r, y, CZ + math.sin(a) * r))

    def E(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def T(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    M = Matrix.Translation((CX, 0, CZ))

    def cyl(q, ch, y0, y1, prof, sides=40):
        spun(q, ch, (CX, y0, CZ), (CX, y1, CZ), prof, sides)

    def around(q, ch, y0, y1, r0, r1, c=0.1, sides=40):
        hoop(q, ch, y0, y1, r0, r1, c, sides, M)

    # ---- the missile body: white, in sections, with raised joint rings
    for y0, y1, ch in ((-8.9, -3.05, "Primary"), (-2.95, 3.0, "Primary"), (3.1, 7.6, "Primary")):
        cyl(p, ch, y0, y1, [(0, R - 0.1), (0.01, R), (0.99, R), (1, R - 0.1)])
    cyl(p, "Hardware", -8.8, 7.5, [(0, R - 0.16), (1, R - 0.16)], 32)
    for y in (-8.9, -3.2, 2.85, 7.45):
        around(p, "Detail", y, y + 0.32, R - 0.15, R + 0.14, 0.08)
        for i in range(16):
            a = TAU * i / 16 + 0.1
            p.rivet(face(P(a, R + 0.12, y + 0.16), Y, T(a), E(a)), 0, 0, 0, 0.1)
    for y, w, ch in ((-1.9, 0.75, "Red"), (-0.95, 0.2, "Accent"), (5.6, 0.9, "Accent"), (6.7, 0.22, "Red"), (-4.3, 0.3, "Accent")):
        around(p, ch, y, y + w, R - 0.08, R + 0.07, 0.04)

    def plate(a, y, w, h, ch="Detail", t_=0.1):
        f = face(P(a, R - 0.02, y), Y, T(a), E(a))
        p.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.16), t_, 0.03)
        for i in (-1, 1):
            for j in (-1, 1):
                p.rivet(f, i * (w / 2 - 0.18), j * (h / 2 - 0.18), t_, 0.1)
        return f

    f = plate(0.05, 1.0, 2.6, 1.25, "Ivory")
    label(p, f @ Matrix.Translation((0, 0, 0.08)), 2.1, 0.85, "Gold", 2, 3)
    plate(0.75, 4.3, 1.8, 1.0, "Accent")
    plate(-0.55, 4.3, 1.6, 0.9, "Detail")
    plate(1.6, 0.6, 2.4, 1.2, "Detail")
    plate(-0.95, 0.9, 2.0, 1.0, "Foam")
    plate(2.4, 4.4, 1.6, 1.1, "Red")
    for i in range(5):
        p.slab("Hardware", face(P(0.62, R + 0.02, 1.4 - i * 0.42), Y, T(0.62), E(0.62)), box(-0.09, -0.55, 0.09, 0.55, 0.04), 0.09, 0.02)
    spun(p, "Detail", P(0.5, R - 0.1, -5.0), P(0.5, R + 0.22, -5.0), [(0, 0.45), (0.7, 0.45), (1, 0.3)], 14)
    spun(p, "Red", P(0.5, R + 0.2, -5.0), P(0.5, R + 0.34, -5.0), [(0, 0.2), (1, 0.14)], 8)
    # a cable raceway along the top with clamps
    p.slab("Detail", face(P(1.95, R - 0.05, -0.2), Y, T(1.95), E(1.95)), box(-6.2, -0.24, 5.6, 0.24, 0.15), 0.3, 0.08)
    for y in (-5.2, -2.2, 1.4, 4.4):
        p.slab("Hardware", face(P(1.95, R - 0.06, y), Y, T(1.95), E(1.95)), box(-0.2, -0.42, 0.2, 0.42, 0.06), 0.46, 0.06)
    # the seeker: a short black collar with glass eyes, under the cone's rubber foot
    cyl(p, "Hardware", 7.75, 8.45, [(0, R + 0.02), (0.2, R + 0.14), (0.8, R + 0.14), (1, R)])
    for i in range(8):
        a = TAU * i / 8 + 0.2
        spun(p, "Detail", P(a, R, 8.1), P(a, R + 0.3, 8.1), [(0, 0.34), (1, 0.28)], 12)
        spun(p, "Accent", P(a, R + 0.28, 8.1), P(a, R + 0.38, 8.1), [(0, 0.2), (1, 0.1)], 10)
    # the nose cap: a traffic cone, square rubber foot and reflective collars
    p.slab("Hardware", frame((CX, 8.95, CZ), (1, 0, 0), (0, 0, 1)), box(-2.3, -2.3, 2.3, 2.3, 0.65), 0.5, 0.12)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p.bolt(face(P(a, 2.45, 8.45), X_(1), Z, (0, -1, 0)), 0, 0, 0, 0.2)
        p.bolt(face(P(a, 2.45, 8.95), X_(1), Z, (0, 1, 0)), 0, 0, 0, 0.2)
    cyl(p, "Red", 8.9, 9.25, [(0, 1.95), (0.5, 1.98), (1, 1.75)], 32)
    for y0, y1, r0, r1, ch in (
        (9.2, 9.75, 1.74, 1.49, "Red"),
        (9.75, 10.45, 1.49, 1.17, "Ivory"),
        (10.45, 10.95, 1.17, 0.93, "Red"),
        (10.95, 11.35, 0.93, 0.75, "Ivory"),
        (11.35, 11.8, 0.75, 0.52, "Red"),
    ):
        cyl(p, ch, y0, y1, [(0, r0), (0.06, r0 + 0.06), (0.94, r1 + 0.06), (1, r1)], 32)
    cyl(p, "Hardware", 11.75, 12.0, [(0, 0.54), (0.6, 0.5), (1, 0.25)], 20)
    # the tail: a boat tail, a nozzle and its bolted plate
    cyl(p, "Detail", -9.55, -8.85, [(0, 1.6), (1, R)])
    boltring(p, (CX, -9.57, CZ), X, Z, 1.38, 10, 0.14)
    tube(p, "Hardware", [(-10.7, 0.95), (-10.7, 1.32), (-10.45, 1.45), (-9.5, 1.2), (-9.5, 0.8), (-10.6, 0.95)], 32, M)
    around(p, "Copper", -10.3, -10.05, 1.2, 1.46, 0.05)
    spun(p, "Glow", (CX, -9.62, CZ), (CX, -9.5, CZ), [(0, 0.82), (1, 0.7)], 20) if False else None
    # ---- four road signs as fins, each on a stub mast with two bolted clamps
    YF = -6.3

    def reg(n, r, turn):
        return [(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r) for i in range(n)]

    def sign(a, outline, rim, fill, inner, dist, kind, YF=YF):
        outline = [(x * 1.12, y * 1.12) for x, y in outline]
        e, t = E(a), T(a)
        o = P(a, R + dist, YF)
        p.slab("Detail", frame(o + t * 0.16, (0, 1, 0), e), outline, 0.32, 0.06)  # x forward, y out, grown towards -t

        def shrink(k):
            cx = sum(x for x, y in outline) / len(outline)
            cy = sum(y for x, y in outline) / len(outline)
            return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in outline]

        for s in (1, -1):
            base = o + t * s * 0.16
            fs = face(base, Y, e, t * s)
            flip = Vector(Y).cross(e).dot(t * s) <= 0

            def sl(c, pts, th, lift=0.0):
                pts = [(-x, y) for x, y in pts][::-1] if flip else pts
                p.slab(c, fs @ Matrix.Translation((0, 0, lift)), pts, th, 0.03)

            sl(rim, shrink(0.96), 0.08)
            sl(fill, shrink(inner), 0.15)
            if kind == "arrow":  # a fat one way arrow, pointing forward
                sl("Ivory", [(-2.0, -0.36), (0.45, -0.36), (0.45, 0.36), (-2.0, 0.36)], 0.07, 0.14)
                sl("Ivory", [(0.45, -0.9), (2.15, 0), (0.45, 0.9)], 0.07, 0.14)
            if kind == "stop":
                sl("Ivory", [(-1.35, -0.24), (1.35, -0.24), (1.35, 0.24), (-1.35, 0.24)], 0.07, 0.14)
            if kind == "yield":
                cx = sum(x for x, y in outline) / 3
                cy = sum(y for x, y in outline) / 3
                sl("Red", [(cx + (x - cx) * 0.2, cy + (y - cy) * 0.2) for x, y in outline], 0.06, 0.14)
            if kind in ("turn", "turn_s"):  # a crooked arrow: the wrong turn
                k_ = 0.62 if kind == "turn_s" else 1.0

                def sm(c, pts, th, lift):
                    sl(c, [(x * k_, y * k_) for x, y in pts], th, lift)

                sm("Hardware", [(-0.95, -0.75), (-0.45, -0.75), (-0.45, 0.25), (-0.95, 0.25)], 0.07, 0.14)
                sm("Hardware", [(-0.95, 0.25), (0.25, 0.25), (0.25, 0.72), (-0.95, 0.72)], 0.07, 0.14)
                sm("Hardware", [(0.25, -0.02), (1.05, 0.48), (0.25, 1.0)], 0.07, 0.14)
            for q0 in ((shrink(0.72)[0]), (shrink(0.72)[len(outline) // 2])):
                x, y = q0
                p.rivet(fs, -x if flip else x, y, 0.14, 0.16)
        # stub post and clamps
        for y in (YF - 0.55, YF + 0.55) if kind == "turn_s" else (YF - 1.0, YF + 1.0):
            pipe(p, "Detail", [P(a, R - 0.2, y), P(a, R + dist - 0.6, y)], 0.26, 8, 1)
            p.slab("Hardware", face(P(a, R - 0.05, y), Y, T(a), E(a)), box(-0.5, -0.6, 0.5, 0.6, 0.14), 0.28, 0.06)
            for s in (1, -1):
                p.slab(
                    "Hardware", face(P(a, R + dist - 1.05, y) + t * s * 0.28, Y, e, t * s), box(-0.34, -0.35, 0.34, 0.7, 0.08), 0.22, 0.05
                )
                p.bolt(face(P(a, R + dist - 0.75, y) + t * s * 0.5, Y, e, t * s), 0, 0, 0, 0.2)
        b.spots.setdefault("fintips", []).append(list(P(a, R + dist + 2.4, YF - 1.5)))

    sign(math.radians(40), [(-2.9, -1.3), (2.7, -1.3), (2.7, 1.3), (-2.9, 1.3)], "Ivory", "Hardware", 0.9, 2.2, "arrow")
    sign(math.radians(-42), reg(8, 2.3, math.pi / 8), "Ivory", "Red", 0.83, 2.4, "stop")
    sign(math.radians(135), [(0, -2.0), (2.75, 2.0), (-2.75, 2.0)], "Red", "Ivory", 0.56, 2.45, "yield")
    sign(math.radians(222), reg(4, 2.55, 0), "Hardware", "Gold", 0.84, 2.6, "turn")
    # the warning diamond again, standing on the back of the missile where every side can see it
    sign(math.radians(90), reg(4, 1.42, 0), "Hardware", "Gold", 0.84, 1.55, "turn_s", YF=2.3)
    # little canards behind the nose, striped like a barrier
    for a in (math.radians(20), math.radians(160)):
        e, t = E(a), T(a)
        p.slab("Gold", frame(P(a, R - 0.15, 5.0) + t * 0.14, Y, e), [(-0.2, 0), (2.0, 0), (0.9, 1.45), (-0.2, 1.45)], 0.28, 0.06)
        for s in (1, -1):
            for x0 in (0.0, 0.75):
                fs = face(P(a, R - 0.15, 5.0) + t * s * 0.13, Y, e, t * s)
                pts = [(x0, 0.25), (x0 + 0.35, 0.25), (x0 + 0.1, 1.3), (x0 - 0.1, 1.3)]
                flip = Vector(Y).cross(e).dot(t * s) <= 0
                p.slab("Hardware", fs, [(-x, y) for x, y in pts][::-1] if flip else pts, 0.06, 0.01)

    # ---- the launch rail under the missile, with shoes, and the neon arrow along it
    def rail_(z, x0, x1, y0, y1, ch="Foam"):
        p.slab(ch, frame((x0, (y0 + y1) / 2, z), (1, 0, 0), (0, 1, 0)), box(0, -(y1 - y0) / 2, x1 - x0, (y1 - y0) / 2, 0.2), 1.15, 0.14)

    rail_(-2.3, 1.6, 4.0, -7.6, 6.2)
    p.slab("Detail", frame((1.45, -0.7, -1.18), (1, 0, 0), (0, 1, 0)), box(0, -7.1, 2.7, 7.1, 0.2), 0.2, 0.05)
    for y in (-6.0, -1.5, 3.6):
        p.slab("Hardware", frame((1.9, y, -1.0), (1, 0, 0), (0, 1, 0)), box(0, -0.4, 1.6, 0.4, 0.1), 1.05, 0.08)
        for x in (1.9, 3.5):
            p.bolt(frame((x, y, 0.0), (1, 0, 0), (0, 1, 0)), 0, 0, 0, 0.16)
    b.spots["chev"] = []
    for i in range(8):
        y = -7.0 + i * 1.6
        q = b.node(f"ch{i}", (4.04, y, -1.73))
        for z0, z1 in ((0.47, 0), (-0.47, 0)):
            q.loft(
                "Glow",
                F,
                [
                    [
                        (x, yy, zz)
                        for x, yy, zz in ((0, -0.45, z0 - 0.1), (0.14, -0.45, z0 - 0.1), (0.14, -0.45, z0 + 0.1), (0, -0.45, z0 + 0.1))
                    ],
                    [(0, 0.35, z1 - 0.1), (0.14, 0.35, z1 - 0.1), (0.14, 0.35, z1 + 0.1), (0, 0.35, z1 + 0.1)],
                ],
            )
        b.spots["chev"].append([4.2, y, -1.73])
    # the turn arrow at the front end of the rail, on its own black board
    p.slab("Hardware", face((3.5, 9.3, -3.5), Y, Z, X), box(-0.95, -2.4, 1.35, 2.2, 0.5), 0.45, 0.1)
    p.slab("Gold", face((3.4, 9.3, -3.5), Y, Z, X), box(-1.12, -2.57, 1.52, 2.37, 0.6), 0.2, 0.05)
    for y, z in ((8.6, -5.6), (8.6, -1.6), (10.4, -5.6), (10.4, -1.6)):
        p.bolt(face((3.95, y, z), Y, Z, X), 0, 0, 0, 0.15)
    pipe(p, "Detail", [(1.8, 7.6, -2.0), (2.4, 8.8, -2.6), (3.3, 9.3, -3.0)], 0.3, 8, 3)
    q = b.node("turn", (4.0, 9.3, -3.5))

    def bar(pts, th=0.14):
        q.slab("Glow", face((0, 0, 0), Y, Z, X), pts, th, 0.02)

    bar([(-0.85, -2.1), (-0.25, -2.1), (-0.25, 0.25), (-0.85, 0.25)])
    bar([(-0.85, 0.25), (-0.25, 0.25), (0.2, 0.55), (0.2, 1.15), (-0.45, 1.0)])
    bar([(0.2, 0.0), (1.35, 0.85), (0.2, 1.7)])
    b.spots["turn"] = [4.2, 9.3, -3.3]

    # ---- the mast: a galvanized signal pole behind, two arms, the bearing
    def octo(a, c_, r0, r1, ch="Detail"):
        spun(p, ch, a, c_, [(0, r0), (1, r1)], 8)

    lug(p, (-8, -2.0, 0), (-5.2, -2.0, 0), 2.9)
    octo((-4.3, -2.0, -6.7), (-4.3, -2.0, 5.9), 1.15, 0.85)
    for z, r in ((-6.9, 1.45), (-3.3, 1.3), (1.9, 1.15), (5.6, 1.1)):
        spun(p, "Hardware", (-4.3, -2.0, z), (-4.3, -2.0, z + 0.5), [(0, r - 0.15), (0.2, r), (0.8, r), (1, r - 0.15)], 16)
        boltring(p, (-4.3, -2.0, z + 0.52), X, Y, r - 0.3, 6, 0.12)
    spun(p, "Secondary", (-4.3, -2.0, 6.05), (-4.3, -2.0, 6.9), [(0, 0.95), (0.5, 0.8), (1, 0.2)], 16)
    for z in (-1.6, 1.0):
        p.slab("Hardware", frame((-5.5, -2.0, z), (1, 0, 0), (0, 1, 0)), box(-0.3, -1.5, 1.6, 1.5, 0.25), 0.6, 0.1)
    # lower arms carry the rail and the signal head
    for y in (-6.2, 3.6):
        pipe(p, "Detail", [(-4.3, -2.0, -2.9), (-2.6, y * 0.55 - 0.9, -2.4), (-0.6, y, -1.9), (1.8, y, -1.75)], 0.42, 10, 4)
        p.slab("Hardware", frame((1.45, y - 0.55, -2.35), (1, 0, 0), (0, 1, 0)), box(0, 0, 0.5, 1.1, 0.1), 1.25, 0.08)
        pipe(p, "Detail", [(1.0, y, -2.0), (1.6, y, -2.7), (1.9, y, -3.2)], 0.32, 8, 3)
        spun(p, "Hardware", (1.9, y, -3.45), (1.9, y, -3.0), [(0, 0.62), (1, 0.5)], 10)
    # ---- the signal head, lying flat under the rail: three lamps with hoods, on a black backplate with a yellow border
    HZ, HX = -5.1, 3.3
    f = face((HX - 0.75, 0.6, HZ), Y, Z, X)
    p.slab("Gold", f, box(-7.5, -1.9, 7.5, 1.9, 0.7), 0.18, 0.04)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.14)), box(-7.15, -1.65, 7.15, 1.65, 0.55), 0.16, 0.04)
    for i in range(3):
        y = -3.8 + i * 4.4
        p.slab("Secondary", frame((0.85, y, HZ), (0, 1, 0), (0, 0, 1)), box(-2.0, -1.72, 2.0, 1.72, 0.45), HX - 0.85, 0.2)
        p.slab("Hardware", face((HX - 0.02, y, HZ), Y, Z, X), box(-1.82, -1.55, 1.82, 1.55, 0.4), 0.2, 0.05)
        spun(p, "Hardware", (HX + 0.1, y, HZ), (HX + 0.55, y, HZ), [(0, 1.45), (1, 1.4)], 28)
        tube(
            p,
            "Detail",
            [(0, 1.14), (0, 1.36), (0.14, 1.32), (0.14, 1.16)],
            28,
            Matrix.Translation((HX + 0.55, y, HZ)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"),
        )
        q = b.node(f"lamp{i}", (HX + 0.56, y, HZ))
        spun(q, ("Red", "Gold", "Glow")[i], (0, 0, 0), (0.22, 0, 0), [(0, 1.16), (0.5, 0.98), (1, 0.5)], 28)
        # the hood: a curved shade over the top half, longer at the crown
        rings = []
        for k in range(17):
            a = math.radians(-12) + math.radians(204) * k / 16
            L = 0.55 + 1.45 * max(0, math.sin(a)) ** 0.7
            c, s = math.cos(a), math.sin(a)
            rings.append(
                [
                    (HX + 0.3, y + c * 1.5, HZ + s * 1.5),
                    (HX + 0.3 + L, y + c * 1.52, HZ + s * 1.52),
                    (HX + 0.3 + L, y + c * 1.66, HZ + s * 1.66),
                    (HX + 0.3, y + c * 1.66, HZ + s * 1.66),
                ]
            )
        p.loft("Hardware", F, rings)
        for z in (-1.3, 1.3):
            for dy in (-1.6, 1.6):
                p.bolt(face((HX + 0.18, y + dy, HZ + z), Y, Z, X), 0, 0, 0, 0.14)
        for k in range(5):
            p.slab("Hardware", frame((1.2 + k * 0.34, y - 1.5, HZ - 1.82), (1, 0, 0), (0, 1, 0)), box(0, 0, 0.16, 3.0), 0.14, 0.03)
        b.spots.setdefault("lamps", []).append([HX + 0.85, y, HZ])
    for y in (-6.0, -1.6, 2.8, 7.2):
        spun(p, "Hardware", (1.8, y - 0.25, HZ), (1.8, y + 0.25, HZ), [(0, 1.35), (0.5, 1.5), (1, 1.35)], 16)
    spun(p, "Detail", (1.8, -6.8, HZ), (1.8, 7.8, HZ), [(0, 0.6), (1, 0.6)], 12)
    for y, s in ((-6.8, -1), (7.8, 1)):
        spun(p, "Secondary", (1.8, y, HZ), (1.8, y + s * 0.55, HZ), [(0, 0.9), (0.6, 0.85), (1, 0.45)], 16)
    # ---- the upper arm: a signal mast arm with a second neon run, sign brackets and a lane sign
    pipe(
        p,
        "Detail",
        [(-4.3, -2.0, 4.6), (-3.4, -2.0, 5.6), (-2.0, -1.0, 5.85), (-1.6, 1.8, 5.75), (-1.6, 4.9, 5.55)],
        lambda t: 0.55 - 0.25 * t,
        10,
        5,
    )
    pipe(p, "Detail", [(-4.3, -2.6, 4.4), (-3.3, -4.2, 5.4), (-1.9, -6.8, 5.5)], 0.36, 8, 5)
    for y in (-5.8, -1.0, 2.4, 4.4):
        spun(
            p,
            "Hardware",
            (-1.65 - (0 if y > 0 else 0.1), y - 0.22, 5.7 - (0.2 if y < -3 else 0)),
            (-1.65 - (0 if y > 0 else 0.1), y + 0.22, 5.7 - (0.2 if y < -3 else 0)),
            [(0, 0.66), (0.5, 0.74), (1, 0.66)],
            12,
        )
    p.slab("Foam", frame((-1.5, 2.6, 5.75), (1, 0, 0), (0, 1, 0)), box(-0.7, -4.2, 0.7, 1.7, 0.25), 0.5, 0.1)
    for i in range(5):
        y = -0.8 + i * 1.15
        q = b.node(f"top{i}", (-1.5, y, 6.3))
        for x0 in (0.45, -0.45):
            q.loft(
                "Glow",
                F,
                [
                    [(x0 - 0.1, -0.4, 0), (x0 + 0.1, -0.4, 0), (x0 + 0.1, -0.4, 0.14), (x0 - 0.1, -0.4, 0.14)],
                    [(-0.1, 0.3, 0), (0.1, 0.3, 0), (0.1, 0.3, 0.14), (-0.1, 0.3, 0.14)],
                ],
            )
    pipe(p, "Hardware", [(-2.3, -6.6, 5.4), (-0.2, -6.0, 4.2), (0.7, -5.4, 3.0), P(2.3, R, -5.0)], 0.17, 8, 5)
    fitting(p, P(2.3, R - 0.1, -5.0), E(2.3), 0.2, "Gold", "Detail")
    # ---- coax, conduit, a junction cabinet and its stickers
    p.slab("Detail", frame((-2.3, -7.6, -6.4), (1, 0, 0), (0, 1, 0)), box(-1.3, -1.6, 1.2, 1.6, 0.25), 2.9, 0.14)
    f = face((-1.05, -7.6, -4.95), Y, Z, X)
    p.slab("Hardware", f, box(-1.3, -1.2, 1.3, 1.2, 0.15), 0.12, 0.03)
    p.slab("Accent", f @ Matrix.Translation((-0.2, 0, 0.1)), box(-0.9, -0.95, 0.9, 0.95, 0.1), 0.1, 0.02)
    p.bolt(f, 1.0, 0.5, 0.1, 0.18)
    p.bolt(f, 1.0, -0.5, 0.1, 0.18)
    for i in range(5):
        p.slab("Hardware", frame((-3.1, -8.4 + i * 0.4, -3.5), (1, 0, 0), (0, 1, 0)), box(0, -0.08, 1.8, 0.08), 0.12, 0.02)
    pipe(p, "Detail", [(-2.3, -7.6, -3.6), (-2.6, -7.4, -1.6), (-4.0, -4.4, -0.8), (-4.6, -3.0, 1.6)], 0.24, 8, 5)
    for k, (col, dz) in enumerate((("Hardware", 0), ("Red", -0.55), ("Accent", -1.1))):
        pipe(
            p,
            col,
            [
                (-1.2, -6.5 + k * 0.3, -4.6 + dz * 0.6),
                (0.2, -6.9 + k * 0.2, -3.9 + dz),
                (1.2, -8.8 + k * 0.2, -4.6 + dz * 0.5),
                (1.8, -8.5, HZ + 0.3 - k * 0.2),
            ],
            0.17,
            8,
            6,
        )
        fitting(p, (-1.25, -6.5 + k * 0.3, -4.6 + dz * 0.6), (1, -0.25, 0.3), 0.17, "Copper", "Detail")
    pipe(p, "Hardware", [(-1.0, -8.6, -4.4), (0.8, -10.4, -2.8), (1.8, -10.4, -0.8), P(-2.2, R - 0.1, -8.3)], 0.2, 8, 6)
    fitting(p, P(-2.2, R - 0.15, -8.3), E(-2.2), 0.2, "Gold", "Detail")
    coil(p, "Hardware", (-3.0, 5.2, -2.2), (-1.0, 6.8, -2.0), 0.55, 5, 0.13, 6, 12)
    pipe(p, "Hardware", [(-4.2, -1.6, -2.2), (-3.6, 3.0, -2.6), (-3.0, 5.2, -2.2)], 0.13, 6, 4)
    pipe(p, "Hardware", [(-1.0, 6.8, -2.0), (0.6, 7.0, -2.4), (1.8, 6.4, -1.8)], 0.13, 6, 4)
    stripes(p, face((-3.3, -2.0, -4.5), Y, Z, X), 1.6, 2.2, 5, "Gold", "Hardware")
    b.shine = dict(
        Primary=(0.25, 0.32),
        Secondary=(0.3, 0.42),
        Accent=(0.3, 0.4),
        Hardware=(0.5, 0.45),
        Detail=(0.85, 0.34),
        Copper=(0.9, 0.28),
        Red=(0.2, 0.38),
        Gold=(0.25, 0.4),
        Ivory=(0.1, 0.38),
        Foam=(0.55, 0.45),
    )
    chips(p, 14, 3, "Secondary", 0.6)
    chips(p, 12, 5, "Red", 0.5)
    return b
