"""Military repairbeam, "Field Medic". A field injector: three serum vials in a revolver ring, a sprung plunger driven by a rack, one long needle. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#66772c",
    Secondary="#c4a15c",
    Accent="#dca53a",
    Hardware="#17181a",
    Detail="#cfd4d6",
    Copper="#a85f2a",
    Red="#c5281c",
    Gold="#edb92a",
    Ivory="#efeadb",
    Rock="#868d91",
)
MESHES = meshes({"Primary.Slide": [("plunger", None)]})
# The serum is solid: three shades of one teal, dark where a vial turns away, with bubbles and a bright meniscus.
GLOW = "#8c9999"
SERUM = (((0, 0.16, 0.2), (0, 0.55, 0.55)), ((0, 0.25, 0.2), (0.02, 0.76, 0.6)), ((0, 0.36, 0.24), (0.16, 0.98, 0.72)))


def serum(at):
    for k, (dark, bright) in enumerate(SERUM):
        a = TAU * k / 3
        x, z = at[0] - math.cos(a) * 2.42, at[2] - math.sin(a) * 2.42
        if math.hypot(x, z) < 1.25 and abs(at[1] - 0.2) < 1.45:
            r = max(math.hypot(x, z), 0.01)
            facing = max(x / r, 0.85 * abs(z / r), 0)
            if abs(at[1] - 1.38) < 0.14 or noise.noise(Vector(at) * 3.1 + Vector((k * 7, 0, 0))) > 0.46:
                return ((dark, (0.6, 1, 0.95)), 0.45 + 0.55 * facing)
            swirl = 0.5 + 0.7 * noise.noise(Vector((at[0] * 1.6, at[1] * 1.1, at[2] * 1.6)))
            return ((dark, bright), 0.75 * facing**1.5 + 0.35 * swirl - 0.05)
    return (((0, 0.55, 0.5), (0.3, 0.98, 0.9)), 0.6)


SHADES = {"Glow": lit(GLOW, serum)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("MilitaryRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V_ = Vector

    def ys(q, ch, y0, y1, prof, n=36, x=0, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=36, x=0, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def xs(q, ch, x0, x1, y, z, prof, n=28):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def strap(q, ch, pts, w, th, wide):
        q.bent(ch, [V_(v) for v in pts], [w] * len(pts), th, wide, 0.05)

    # ---- the needle: a brass hub with a knurled collar, a long thick steel shaft with rings, a slanted bevel tip
    ys(p, "Accent", 4.0, 5.3, [(0, 1.05), (0.1, 1.26), (0.55, 1.2), (0.6, 0.86), (1, 0.72)], 32)
    yr(p, "Hardware", 4.14, 4.34, 1.0, 1.35, 0.05)
    for i in range(16):
        a = TAU * i / 16
        e, t = E2(a)
        p.slab("Accent", face(e * 1.15 + yv(4.75), t, yv(1), e), box(-0.09, -0.3, 0.09, 0.3, 0.03), 0.15, 0.03)
    ys(p, "Detail", 5.25, 6.25, [(0, 0.66), (0.2, 0.8), (0.5, 0.56), (1, 0.5)], 24)
    ys(p, "Detail", 6.2, 9.25, [(0, 0.4), (0.9, 0.33), (1, 0.32)], 16)
    spun(p, "Detail", (0, 9.2, 0), (0, 9.98, -0.06), [(0, 0.32), (0.5, 0.25), (1, 0.04)], 14)
    for y, r in ((6.55, 0.78), (7.25, 0.62), (7.95, 0.5)):
        yr(p, "Accent", y, y + 0.2, 0.25, r, 0.05, 24)
    ys(p, "Red", 5.75, 6.02, [(0, 0.56), (0.5, 0.76), (1, 0.56)], 20)
    b.spots["tip"] = [0, 9.98, -0.06]
    for s_ in (1, -1):
        pipe(p, "Detail", [(0, 4.1, 1.3 * s_), (0, 5.8, 1.75 * s_), (0, 7.5, 1.42 * s_), (0, 8.55, 0.9 * s_)], 0.16, 8, 6)
        ys(p, "Hardware", 8.4, 8.85, [(0, 0.17), (0.4, 0.28), (1, 0.14)], 10, 0, 0.85 * s_)
    # ---- the manifold: an olive casting that gathers the three vials into the needle
    ys(p, "Primary", 2.0, 4.1, [(0, 1.5), (0.1, 1.82), (0.4, 1.86), (0.55, 1.45), (0.8, 1.35), (1, 1.05)], 36)
    yr(p, "Accent", 2.75, 3.05, 1.4, 1.98, 0.08)
    yr(p, "Hardware", 3.7, 3.95, 1.0, 1.55, 0.06)
    for i in range(10):
        e, t = E2(TAU * (i + 0.5) / 10)
        p.bolt(face(e * 1.86 + yv(2.45), t, yv(1), e), 0, 0, 0, 0.15)
    # the pressure gauge, large, on the outer side, and a red hand valve above and below
    spun(p, "Accent", (1.3, 3.15, 0), (2.5, 3.15, 0), [(0, 0.55), (0.5, 0.55), (0.6, 0.75), (1, 0.7)], 20)
    gauge(p, face((2.5, 3.15, 0), Y, Z, X), 1.22, "Accent", "Ivory", 1.0)
    for s_ in (1, -1):
        spun(p, "Detail", (0, 3.1, 1.6 * s_), (0, 3.1, 2.55 * s_), [(0, 0.36), (0.6, 0.34), (0.7, 0.46), (1, 0.4)], 8)
        p.loop("Red", [(math.cos(TAU * i / 16) * 0.72, 3.1 + math.sin(TAU * i / 16) * 0.72, 2.75 * s_) for i in range(16)], 0.15, 8)
        for a in range(3):
            t = TAU * a / 3
            pipe(p, "Red", [(0, 3.1, 2.72 * s_), (math.cos(t) * 0.7, 3.1 + math.sin(t) * 0.7, 2.75 * s_)], 0.09, 6, 1)
        spun(p, "Gold", (0, 3.1, 2.5 * s_), (0, 3.1, 2.95 * s_), [(0, 0.22), (1, 0.16)], 8)
    # ---- the revolver: two scalloped olive plates, a steel spindle with ratchet teeth, three glass vials of serum
    ANG = (0, TAU / 3, 2 * TAU / 3)
    R = 2.42
    VR = 1.14

    def plate(y, d, ch):
        o = []
        for i in range(72):
            a = TAU * i / 72
            k = (0.5 + 0.5 * math.cos(3 * a)) ** 0.7
            r = 1.55 + 2.0 * k
            r = min(r, 3.42)
            o.append((math.cos(a) * r, math.sin(a) * r))
        p.slab(ch, frame((0, y + d, 0), X, Z), o, d, 0.09)  # grows towards -y

    for y, d in ((-1.85, 0.4), (2.05, 0.4)):
        plate(y, d, "Primary")
    ys(p, "Detail", -1.9, 2.2, [(0, 0.55), (1, 0.55)], 20)
    for y in (-1.1, 0.0, 1.1):
        yr(p, "Hardware", y, y + 0.34, 0.4, 0.95, 0.06, 24)
        for i in range(12):
            a = TAU * i / 12
            e, t = E2(a)
            p.slab("Hardware", face(e * 0.9 + yv(y + 0.17), t, yv(1), e), [(-0.14, -0.16), (0.14, -0.16), (0.02, 0.16)], 0.24, 0.02)
    b.spots["vials"] = []
    for k, a in enumerate(ANG):
        e, t = E2(a)
        c = e * R
        for y0, y1 in ((-1.75, -1.15), (1.55, 2.15)):
            ys(p, "Accent", y0, y1, [(0, VR + 0.02), (0.15, VR + 0.16), (0.85, VR + 0.16), (1, VR + 0.02)], 32, c.x, c.z)
        for y in (-2.2, 2.42):
            ys(p, "Hardware", y, y + 0.2, [(0, 0.55), (1, 0.5)], 8, c.x, c.z)
            ys(p, "Detail", y - 0.1 if y < 0 else y + 0.15, y if y < 0 else y + 0.4, [(0, 0.28), (1, 0.22)], 6, c.x, c.z)
        n_ = b.node(f"serum{k}", (c.x, 0.2, c.z), None, 0)
        spun(n_, "Glow", yv(-1.38), yv(1.38), [(i / 22, VR - 0.08) for i in range(23)], 36)
        # a cage of three flat brass ribs and graduation marks, so the glass reads without the shader
        for j, da in enumerate((-1.25, 1.25, math.pi)):
            e2, t2 = E2(a + da)
            o = c + e2 * (VR + 0.06)
            strap(p, "Accent", [o + yv(-1.2), o + yv(0.2), o + yv(1.6)], 0.17, 0.1, t2)
        for i in range(9):
            y = -0.8 + i * 0.25
            e2, t2 = E2(a)
            m = c + e2 * (VR + 0.04) + yv(y)
            p.slab("Ivory", face(m, t2, yv(1), e2), box(-0.34 if i % 2 == 0 else -0.2, -0.035, 0.12, 0.035), 0.05, 0.008)
        b.spots["vials"].append([c.x, 0.2, c.z])
    # ---- the rear housing: olive block with brass bands; the plunger runs out of its back
    ys(p, "Primary", -3.9, -1.95, [(0, 1.45), (0.12, 1.85), (0.85, 1.85), (1, 1.5)], 8)
    for y in (-3.7, -2.35):
        yr(p, "Accent", y, y + 0.24, 1.5, 1.98, 0.07, 8)
    label(p, face((0, -2.9, -1.72), X, Y, (0, 0, -1)), 1.5, 1.0, "Gold", 3, 4)
    lug(p, (-3.6, -2.9, 0), (-1.6, -2.9, 0), 1.45)
    # ---- the plunger: a steel rod, a big spring round it, a pusher plate with a brass pull knob, and the rack that drives the gear
    q = b.node("plunger", (0, 0, 0), None, 0.04)
    ys(q, "Hardware", -9.0, -3.0, [(0, 0.6), (1, 0.6)], 16)
    for i in range(9):
        yr(q, "Detail", -8.5 + i * 0.5, -8.4 + i * 0.5, 0.4, 0.72, 0.02, 16)
    ys(q, "Primary", -9.25, -8.6, [(0, 1.55), (0.2, 1.95), (0.8, 1.95), (1, 1.65)], 24)
    yr(q, "Accent", -9.42, -9.15, 0.7, 1.78, 0.07, 24)
    ys(q, "Accent", -9.95, -9.4, [(0, 0.5), (0.15, 0.95), (0.6, 0.95), (1, 0.45)], 14)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        q.bolt(frame(e * 1.36 + yv(-9.4), X, Z), 0, 0, 0, 0.17)
    q.slab("Hardware", frame((-0.42, -8.9, 1.7), X, Y), box(0, 0, 0.84, 5.6, 0.06), 0.34, 0.06)
    for i in range(16):
        y = -8.3 + i * 0.3
        q.slab("Detail", frame((-0.42, y, 2.02), (0, 1, 0), (0, 0, 1)), [(0, 0), (0.2, 0), (0.15, 0.22), (0.05, 0.22)], 0.84, 0.025)
    sp_ = b.node("spring", (0, -3.9, 0), None, 0)
    coil(sp_, "Rock", (0, -4.75, 0), (0, 0, 0), 1.34, 7, 0.2, 8, 22)
    yr(p, "Accent", -4.15, -3.88, 0.6, 1.72, 0.07, 24)
    # ---- the gear over the rack, in a brass fork
    GY, GZ, GR = -3.1, 3.1, 0.72
    g = b.node("gear", (0, GY, GZ), None, 0.02)
    xs(g, "Accent", -0.32, 0.32, 0, 0, [(0, GR * 0.92), (0.15, GR), (0.85, GR), (1, GR * 0.92)], 28)
    for i in range(14):
        a = TAU * i / 14
        e = Vector((0, math.cos(a), math.sin(a)))
        t = Vector((0, -math.sin(a), math.cos(a)))
        g.slab("Accent", face(e * (GR - 0.03) - X_(0.26), t, e, X), [(-0.14, 0), (0.14, 0), (0.07, 0.26), (-0.07, 0.26)], 0.52, 0.025)
    xs(g, "Hardware", -0.42, 0.42, 0, 0, [(0, 0.3), (1, 0.3)], 6)
    for x in (-0.36, 0.36):
        for i in range(5):
            a = TAU * i / 5
            xs(g, "Hardware", x - 0.05, x + 0.05, math.cos(a) * 0.48, math.sin(a) * 0.48, [(0, 0.13), (1, 0.12)], 8)
    for x in (-0.62, 0.62):
        p.slab("Primary", frame((x - 0.13, GY, 0), Y, Z), [(-0.75, 1.6), (0.75, 1.6), (0.34, 3.4), (-0.34, 3.4)], 0.26, 0.06)
        p.bolt(face((x + (0.13 if x > 0 else -0.13), GY, GZ), Y, Z, (x, 0, 0)), 0, 0, 0, 0.24)
    # ---- stretcher poles as rails, above and below on the outer side: turned wood, brass ferrules, grips, iron saddles
    for s_ in (1, -1):
        x, z = 2.05, 2.95 * s_
        ys(p, "Copper", -9.3, 6.1, [(0, 0.25), (1, 0.25)], 14, x, z)
        ys(p, "Accent", 6.0, 6.6, [(0, 0.32), (0.6, 0.34), (1, 0.14)], 14, x, z)
        ys(p, "Hardware", -9.95, -8.3, [(0, 0.2), (0.06, 0.42), (0.12, 0.32), (0.88, 0.32), (0.95, 0.4), (1, 0.22)], 14, x, z)
        for i in range(6):
            yr(p, "Detail", -9.7 + i * 0.2, -9.62 + i * 0.2, 0.2, 0.37, 0.02, 14, x, z)
        for y in (-7.2, -4.4, -1.6, 2.5, 4.6):
            yr(p, "Accent", y, y + 0.3, 0.2, 0.43, 0.07, 14, x, z)
        for y, ix in ((-2.9, 1.3), (2.2, 1.0)):
            p.slab(
                "Hardware",
                frame((0, y + 0.42, 0), X, Z),
                [(ix, 1.1 * s_), (ix + 0.5, 1.1 * s_), (x + 0.22, z - 0.2 * s_), (x - 0.3, z - 0.1 * s_)][:: (1 if s_ > 0 else -1)],
                0.42,
                0.07,
            )
    # the olive canvas of the stretcher, laced between the two poles at the back
    strap(p, "Secondary", [(1.6, -8.0, 2.85), (0.4, -8.0, 2.75), (-0.9, -8.0, 2.2)], 0.5, 0.12, Y) if False else None
    # ---- the canvas roll of ampoules slung under the plunger: a flat flap with pockets, the rest rolled up below, leather straps
    p.slab("Secondary", frame((2.45, -6.2, 0), Y, Z), box(-2.35, -2.95, 2.35, -1.3, 0.2), 0.3, 0.08)
    ys(
        p,
        "Secondary",
        -8.6,
        -3.8,
        [(0, 0.45), (0.04, 0.66), (0.2, 0.62), (0.5, 0.68), (0.8, 0.62), (0.96, 0.66), (1, 0.45)],
        20,
        2.55,
        -3.2,
    )
    for y in (-8.65, -3.77):
        for r in (0.42, 0.22):
            p.loop("Copper", [(2.55 + math.cos(TAU * i / 20) * r, y, -3.2 + math.sin(TAU * i / 20) * r) for i in range(20)], 0.07, 6)
    amp = b.node("amp")
    for i in range(6):
        y = -8.15 + i * 0.78
        spun(p, "Detail", (3.0, y, -2.65), (3.0, y, -2.42), [(0, 0.16), (1, 0.26)], 12)
        spun(amp, "Glow", (3.0, y, -2.42), (3.0, y, -1.45), [(0, 0.28), (0.85, 0.28), (1, 0.2)], 12)
        spun(p, "Detail", (3.0, y, -1.45), (3.0, y, -0.92), [(0, 0.22), (0.35, 0.12), (0.55, 0.2), (1, 0.07)], 12)
        spun(p, "Accent", (3.0, y, -2.0), (3.0, y, -1.84), ring(0.22, 0.32, 0.16, 0.03), 12)
    p.slab("Copper", frame((2.95, -6.2, -2.32), Y, Z), box(-2.45, -0.2, 2.45, 0.2, 0.08), 0.4, 0.07)
    [p.rivet(face((3.35, -8.53 + i * 0.78, -2.32), Y, Z, X), 0, 0, 0, 0.09) for i in range(7)]
    for y in (-7.77, -4.65):
        strap(
            p,
            "Hardware",
            [(1.3, y, -1.2), (2.9, y, -1.0), (3.4, y, -1.9), (3.4, y, -3.1), (2.9, y, -3.9), (2.1, y, -3.6), (1.6, y, -2.3)],
            0.34,
            0.1,
            Y,
        )
        p.band("Gold", face((3.42, y, -2.95), Y, Z, X), box(-0.3, -0.24, 0.3, 0.24, 0.06), 0, 0.1, 0, 0.18)
    # ---- serum lines from the manifold back to the rear housing, above and below, and toward the mech side
    for s_ in (1, -1):
        braid(
            p,
            [
                (-1.15, -2.4, 1.3 * s_),
                (-2.3, -1.7, 2.75 * s_),
                (-2.5, 0.6, 3.0 * s_ if s_ < 0 else 3.45 * s_),
                (-1.9, 2.4, 2.2 * s_),
                (-1.1, 2.9, 1.1 * s_),
            ],
            0.2,
            "Accent",
            "Hardware",
        ) if s_ < 0 else braid(
            p, [(0.2, -2.4, -1.7), (-0.9, -2.2, -3.0), (-2.6, -0.3, -1.7), (-2.3, 1.8, -1.0), (-1.2, 2.7, -0.6)], 0.2, "Accent", "Hardware"
        )
    chips(p, 18, 3, "Primary", 0.8)
    chips(q, 4, 5, "Primary", 0.5)
    b.shine = dict(
        Primary=(0.25, 0.5),
        Secondary=(0.02, 0.85),
        Accent=(0.85, 0.28),
        Detail=(0.95, 0.34),
        Copper=(0.25, 0.45),
        Red=(0.3, 0.4),
        Gold=(0.8, 0.3),
        Ivory=(0.05, 0.4),
    )
    b.spots["gear"] = [GR]
    return b
