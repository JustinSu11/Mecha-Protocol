"""Military seeker, "Wolfpack". A slim submarine gun: a small riveted pressure hull, a caged barrel, a four-door bow as the muzzle, a periscope on a tall stalk in front as its head, a little sonar screen and an open rack of darts. Mech at -x, muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#54728f",
    Secondary="#96202a",
    Accent="#f0bd1c",
    Hardware="#14171b",
    Detail="#a2abb2",
    Gold="#d99c34",
    Ivory="#e9e4d4",
    Red="#c92a20",
    Copper="#a85c30",
    Foam="#8dffc4",
)
# The periscope head searches from side to side in the game.
MESHES = meshes({"Primary.HaloA": [("scope", None)]})
GLOW = "#6fd695"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("MilitarySeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    Z_ = Vector((0, 0, 1))
    CX, CZ = -0.6, 0.0

    def rad(y):  # the hull: tapered stern, straight middle, rounded bow cap
        T = [(-9.4, 0.24), (-8.6, 0.42), (-7.2, 0.72), (-6.0, 0.9), (-2.4, 0.92), (-1.5, 0.8)]
        for (a, r), (c, s) in zip(T, T[1:]):
            if y <= c:
                return r + (s - r) * max(0, y - a) / (c - a)
        return T[-1][1]

    def hp(y, a, o=0.0):
        return V3((CX + math.cos(a) * (rad(y) + o), y, CZ + math.sin(a) * (rad(y) + o)))

    def nrm(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def plate(q, ch, y0, y1, a0, a1, th=0.16, lift=0.0, m=7):
        """A curved hull plate with a small chamfer."""
        n = max(3, int((a1 - a0) / 0.17))
        rings = []
        for k in range(m + 1):
            y = y0 + (y1 - y0) * k / m
            e = 0.06 if k in (0, m) else 0
            outer = [hp(y, a0 + (a1 - a0) * i / n, lift + th - e - (0.05 if i in (0, n) else 0)) for i in range(n + 1)]
            inner = [hp(y, a0 + (a1 - a0) * i / n, lift - 0.1) for i in range(n, -1, -1)]
            rings.append([tuple(v) for v in outer + inner])
        q.loft(ch, F, rings)

    def riv(q, pos, n, r=0.085):
        q.rivet(along(pos, pos + n), 0, 0, 0, r, True)

    def tang(y, a, o=0.0):  # a plane on the hull that faces out: u along the gun
        n = nrm(a)
        return face(hp(y, a, o), Y, (-n.z, 0, n.x), n)

    D = math.radians

    def torpedo(q, c, L, r, fins=True):
        """A brass torpedo dart: rounded nose, black band, red ring, tail cone, four fins and a little screw. c is its middle."""
        c = V3(c)
        at = lambda t: c + yv(L * (t - 0.5))
        spun(
            q,
            "Gold",
            at(0),
            at(1),
            [
                (0, r * 0.25),
                (0.06, r * 0.5),
                (0.2, r * 0.92),
                (0.24, r),
                (0.74, r),
                (0.82, r * 0.92),
                (0.9, r * 0.72),
                (0.96, r * 0.42),
                (1, r * 0.08),
            ],
            18,
        )
        spun(q, "Hardware", at(0.64), at(0.71), [(0, r), (0.15, r * 1.1), (0.85, r * 1.1), (1, r)], 18)
        spun(q, "Red", at(0.75), at(0.78), [(0, r), (0.5, r * 1.07), (1, r * 0.97)], 18)
        spun(q, "Detail", at(0.22), at(0.28), [(0, r), (0.3, r * 1.1), (0.7, r * 1.1), (1, r)], 18)
        spun(q, "Hardware", at(0.985), at(1.0), [(0, r * 0.2), (1, r * 0.04)], 8)
        if fins:
            for i in range(4):
                a = TAU * i / 4 + math.pi / 4
                e = V3((math.cos(a), 0, math.sin(a)))
                q.slab(
                    "Red",
                    frame(at(0.03), Y, e),
                    [(0, r * 0.25), (L * 0.2, r * 0.8), (L * 0.1, r * 1.55), (-L * 0.03, r * 1.55)],
                    0.07,
                    0.015,
                )
            for i in range(4):
                a = TAU * i / 4
                e = V3((math.cos(a), 0, math.sin(a)))
                t = V3((-math.sin(a), 0, math.cos(a)))
                q.slab(
                    "Hardware", frame(at(-0.04), e, (t + yv(0.6)).normalized()), box(0, -r * 0.2, r * 0.9, r * 0.2, r * 0.15), 0.05, 0.01
                )

    def nose(q_y):
        return V3((CX, q_y, CZ))

    # ---- the pressure hull: short and slim, grey-blue over deep red, riveted seams
    q_ = 32
    p.loft("Hardware", F, [[tuple(hp(y, TAU * i / q_, -0.05)) for i in range(q_)] for y in (-9.4, -8.6, -7.2, -6, -3.6, -2.4, -1.5)])
    for y0, y1 in ((-7.05, -5.75), (-5.55, -3.75), (-3.55, -2.0)):
        for a0, a1, ch in ((-6, 86, "Primary"), (94, 186, "Primary"), (192, 266, "Secondary"), (274, 348, "Secondary")):
            plate(p, ch, y0, y1, D(a0), D(a1), 0.13)
            for y in (y0 + 0.16, y1 - 0.16):
                for i in range(5):
                    a = D(a0 + 7) + (D(a1 - a0 - 14)) * i / 4
                    riv(p, hp(y, a, 0.13), nrm(a), 0.07)
    for a0, a1, ch in ((-6, 86, "Primary"), (94, 186, "Primary"), (192, 266, "Secondary"), (274, 348, "Secondary")):
        plate(p, ch, -9.2, -7.3, D(a0), D(a1), 0.1)
        plate(p, "Accent", -1.9, -1.55, D(a0), D(a1), 0.12, 0.08, 2)
    for a in (D(-8), D(188)):
        pipe(p, "Detail", [hp(y, a, 0.17) for y in (-8.6, -7.2, -6, -3.6, -2.4, -1.6)], 0.09, 8, 2)
    for a in (D(226), D(314)):
        for y in (-6.3, -5.3, -4.4, -3.1, -2.3):
            f = tang(y, a, 0.1)
            p.slab("Detail", f, box(-0.24, -0.3, 0.24, 0.3, 0.18), 0.09, 0.02)
            p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.06)), box(-0.13, -0.21, 0.13, 0.21, 0.1), 0.07, 0.015)
    # ---- the barrel section: a thin tube in an open cage of tie rods, gaps all round
    spun(p, "Hardware", (CX, -1.6, CZ), (CX, 4.0, CZ), [(0, 0.34), (1, 0.34)], 20)
    for y in (-0.9, -0.35, 0.2, 2.0, 2.3):
        spun(p, "Gold", (CX, y, CZ), (CX, y + 0.2, CZ), [(0, 0.34), (0.2, 0.47), (0.8, 0.47), (1, 0.34)], 20)
    spun(p, "Primary", (CX, 0.5, CZ), (CX, 1.7, CZ), [(0, 0.36), (0.08, 0.5), (0.92, 0.5), (1, 0.36)], 20)
    for i in range(8):
        a = TAU * i / 8
        p.slab(
            "Hardware",
            face(V3((CX, 1.1, CZ)) + nrm(a) * 0.5, Y, (-nrm(a).z, 0, nrm(a).x), nrm(a)),
            box(-0.42, -0.06, 0.42, 0.06, 0.03),
            0.08,
            0.012,
        )
    p.slab("Accent", face((CX + 0.52, 1.1, CZ), Y, Z, X), box(-0.3, -0.16, 0.3, 0.16, 0.07), 0.07, 0.012)
    for a in (D(45), D(135), D(225), D(315)):
        e = nrm(a) * 0.82
        o = V3((CX, 0, CZ))
        pipe(p, "Detail", [o + e + yv(-1.75), o + e + yv(3.9)], 0.085, 8, 1)
        for y in (-1.6, 3.75):
            spun(p, "Gold", o + e + yv(y - 0.14), o + e + yv(y + 0.14), [(0, 0.1), (0.2, 0.17), (0.8, 0.17), (1, 0.1)], 10)
    for y in (-1.55, 1.1, 3.85):
        hoop(p, "Primary" if y != 1.1 else "Secondary", y - 0.14, y + 0.14, 0.7, 0.98, 0.06, 32, Matrix.Translation((CX, 0, CZ)))
        for i in range(4):
            a = TAU * i / 4
            pipe(p, "Hardware", [V3((CX, y, CZ)) + nrm(a) * 0.3, V3((CX, y, CZ)) + nrm(a) * 0.75], 0.1, 8, 1)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            riv(p, V3((CX, y + 0.14, CZ)) + nrm(a) * 0.84, V3((0, 1, 0)), 0.06)
    spring(p, (CX, 2.55, CZ), (CX, 3.6, CZ), 0.48, 5, 0.075, "Detail", "Hardware")
    # ---- the bow: a small four-tube muzzle, two doors closed, two open with brass darts poking out
    spun(p, "Primary", (CX, 3.95, CZ), (CX, 5.95, CZ), [(0, 0.6), (0.14, 0.9), (0.8, 0.96), (1, 0.84)], 32)
    spun(p, "Accent", (CX, 4.55, CZ), (CX, 4.85, CZ), [(0, 0.93), (0.3, 0.99), (0.7, 0.99), (1, 0.95)], 32)
    for y in (4.35, 5.55):
        for i in range(12):
            a = TAU * i / 12
            riv(p, V3((CX, y, CZ)) + nrm(a) * 0.93, nrm(a), 0.06)
    tubes = [(0.4, 0.4, True), (-0.4, 0.4, False), (0.4, -0.4, False), (-0.4, -0.4, True)]
    b.spots["tubes"] = []
    for dx, dz, open_ in tubes:
        c = V3((CX + dx, 6.0, CZ + dz))
        out = V3((dx, 0, dz)).normalized()
        tube(p, "Gold", [(5.85, 0.26), (5.85, 0.39), (6.4, 0.39), (6.45, 0.33), (6.4, 0.26)], 20, Matrix.Translation((c.x, 0, c.z)))
        tube(p, "Hardware", [(5.8, 0.26), (5.8, 0.3), (6.42, 0.3), (6.42, 0.26)], 20, Matrix.Translation((c.x, 0, c.z)))
        if open_:
            torpedo(p, c + yv(0.9), 1.9, 0.23, True)
            b.spots["tubes"].append(list(c + yv(1.85)))
            h = c + yv(0.45) + out * 0.42
            t = V3((-out.z, 0, out.x))
            d = (out * 0.9 + yv(0.45)).normalized()
            cc = h + d * 0.36
            n = t.cross(d)
            n = n if n.y > 0 else -n
            spun(p, "Primary", cc - n * 0.06, cc + n * 0.06, [(0, 0.34), (0.3, 0.4), (0.7, 0.4), (1, 0.33)], 20)
            spun(p, "Gold", cc + n * 0.03, cc + n * 0.13, [(0, 0.2), (0.6, 0.17), (1, 0.08)], 10)
            spun(p, "Hardware", h - t * 0.28, h + t * 0.28, [(0, 0.07), (0.1, 0.11), (0.9, 0.11), (1, 0.07)], 8)
        else:
            spun(p, "Primary", c + yv(0.4), c + yv(0.64), [(0, 0.39), (0.35, 0.39), (0.6, 0.3), (0.85, 0.18), (1, 0.07)], 20)
            spun(p, "Gold", c + yv(0.6), c + yv(0.74), [(0, 0.12), (0.6, 0.11), (1, 0.05)], 10)
            p.slab("Detail", face(c + yv(0.55), X, Z, Y), box(-0.26, -0.045, 0.26, 0.045, 0.02), 0.08, 0.01)
    for s_ in (1, -1):  # the wolf grin on both cheeks
        for i in range(5):
            y = 4.95 + i * 0.2
            for up in (1, -1):
                a0 = D(-4 + up * (19 - i * 2))
                a1 = D(-4 + up * 2)
                if s_ < 0:
                    a0, a1 = math.pi - a0, math.pi - a1
                o = V3((CX, 0, CZ))
                pipe(p, "Ivory", [o + nrm(a0) * 1.01 + yv(y - 0.09), o + nrm(a1) * 1.02 + yv(y)], lambda t: 0.07 * (1 - t) + 0.01, 5, 1)

    # ---- thin rear fins: tall swept blades that stick out of the outline, and a little screw
    def blade(a, out_, ch="Primary"):
        e = nrm(a)
        f = frame(V3((CX, -8.2, CZ)) + e * 0.3, Y, e)
        p.slab(ch, f, [(-0.75, 0), (1.3, 0), (-0.35, out_), (-1.35, out_)], 0.13, 0.03)
        p.slab(
            "Accent",
            f @ Matrix.Translation((0, 0, -0.02)),
            [(-1.0, out_ * 0.7), (-0.14, out_ * 0.7), (-0.35, out_), (-1.25, out_)],
            0.17,
            0.025,
        )
        pipe(p, "Detail", [f @ V3((1.3, 0.05, 0)), f @ V3((-0.35, out_, 0))], 0.07, 8, 1)
        spun(
            p,
            "Gold",
            f @ V3((-1.0, out_, 0)) - yv(0.65),
            f @ V3((-1.0, out_, 0)) + yv(0.45),
            [(0, 0.03), (0.3, 0.13), (0.8, 0.11), (1, 0.03)],
            10,
        )
        for k in (0.3, 0.5):
            p.bolt(face(f @ V3((-0.05 - k * 0.5, out_ * k, 0.08)), Y, e, f.to_3x3() @ V3((0, 0, 1))), 0, 0, 0, 0.08)

    blade(D(90), 3.3)
    blade(D(270), 3.1, "Secondary")
    blade(D(0), 2.2)
    blade(D(180), 1.7)
    spun(p, "Gold", (CX, -9.3, CZ), (CX, -10.0, CZ), [(0, 0.26), (0.4, 0.3), (0.7, 0.2), (1, 0.05)], 14)
    for i in range(4):
        a = TAU * i / 4 + 0.5
        p.bent(
            "Gold",
            [V3((CX, -9.55, CZ)) + nrm(a) * 0.2, V3((CX, -9.62, CZ)) + nrm(a) * 0.65, V3((CX, -9.55, CZ)) + nrm(a + 0.25) * 1.05],
            [0.16, 0.46, 0.12],
            0.06,
            yv(0.5) + nrm(a + math.pi / 2),
        )
    # ---- the periscope: a tall stalk at the FRONT and the big turning head
    base = V3((CX, 5.3, CZ + 0.85))
    spun(p, "Gold", base - Z_ * 0.15, base + Z_ * 0.3, [(0, 0.5), (0.7, 0.46), (1, 0.3)], 18)
    boltring(p, base + Z_ * 0.12, X, Y, 0.5, 6, 0.07)
    NECK = base + Z_ * 1.25
    spun(p, "Detail", base + Z_ * 0.2, NECK, [(0, 0.26), (0.45, 0.25), (0.46, 0.19), (1, 0.19)], 16)
    for k in (0.35, 0.72, 1.08):
        spun(p, "Gold", base + Z_ * k, base + Z_ * (k + 0.16), [(0, 0.22), (0.2, 0.31), (0.8, 0.31), (1, 0.22)], 16)
    pipe(p, "Detail", [V3((CX, 3.85, CZ + 0.9)), V3((CX, 4.6, CZ + 1.3)), base + Z_ * 1.05], 0.09, 8, 3)
    braid(p, [V3((CX + 0.5, 4.1, CZ + 0.7)), V3((CX + 0.55, 4.6, CZ + 1.2)), base + V3((0.3, -0.1, 1.1))], 0.09, "Gold", "Hardware")
    sc_ = b.node("scope", tuple(NECK - Z_ * 0.05), None, 0.03)
    spun(sc_, "Hardware", (0, 0, 0), (0, 0, 0.4), [(0, 0.3), (0.5, 0.33), (1, 0.26)], 14)
    HZ = 0.98
    hq = sc_
    spun(sc_, "Primary", (0, -0.95, HZ), (0, 0.7, HZ), [(0, 0.2), (0.12, 0.4), (0.7, 0.48), (0.72, 0.58), (1, 0.62)], 24)
    spun(sc_, "Gold", (0, 0.62, HZ), (0, 1.0, HZ), [(0, 0.65), (0.7, 0.68), (1, 0.6), (1, 0.46)], 28)
    spun(sc_, "Foam", (0, 0.94, HZ), (0, 1.05, HZ), [(0, 0.46), (0.6, 0.36), (1, 0.12)], 24)
    spun(sc_, "Accent", (0, -0.3, HZ), (0, 0, HZ), [(0, 0.47), (0.2, 0.54), (0.8, 0.56), (1, 0.52)], 24)
    sc_.slab("Secondary", frame((0, -0.1, HZ + 0.42), Y, Z), [(-0.8, 0), (0.55, 0), (-0.35, 0.36), (-0.75, 0.36)], 0.12, 0.025)
    for x in (-0.52, 0.52):
        spun(sc_, "Hardware", (x * 0.8, -0.15, HZ), (x * 1.35, -0.15, HZ), [(0, 0.2), (0.7, 0.2), (1, 0.12)], 10)
    for bm in sc_.mesh.values():
        bmesh.ops.scale(bm, vec=(1.12, 1.15, 1.12), verts=bm.verts, space=Matrix.Translation((0, 0, -0.3)))
    b.spots["eye"] = [base.x, base.y + 1.0, NECK.z + HZ + 0.06]
    # the net cutter wire from the stalk to the top fin, with insulators
    w0, w1 = base + Z_ * 1.0, V3((CX, -9.2, CZ + 3.45))
    pipe(p, "Detail", [w0, w1], 0.04, 6, 1)
    for k in (1, 2, 3):
        c = w0.lerp(w1, k / 4)
        d = (w1 - w0).normalized()
        spun(p, "Ivory", c - d * 0.16, c + d * 0.16, [(0, 0.05), (0.5, 0.15), (1, 0.05)], 8)
    # a low hatch with two gauges on the hull's back
    spun(p, "Primary", (CX, -4.6, CZ + 0.9), (CX, -4.6, CZ + 1.3), [(0, 0.55), (0.6, 0.5), (1, 0.36)], 18)
    spun(p, "Red", (CX, -4.6, CZ + 1.45), (CX, -4.6, CZ + 1.55), [(0, 0.1), (1, 0.1)], 8)
    p.loop("Red", [V3((CX + math.cos(TAU * i / 16) * 0.34, -4.6 + math.sin(TAU * i / 16) * 0.34, CZ + 1.52)) for i in range(16)], 0.06, 6)
    for i in range(3):
        a = TAU * i / 3
        pipe(p, "Red", [V3((CX, -4.6, CZ + 1.5)), V3((CX + math.cos(a) * 0.34, -4.6 + math.sin(a) * 0.34, CZ + 1.52))], 0.045, 6, 1)
    gauge(p, frame((CX + 0.6, -2.7, CZ + 1.15), Y, Z), 0.34, "Gold", turn=1.9)
    spun(p, "Gold", (CX + 0.2, -2.7, CZ + 0.7), (CX + 0.55, -2.7, CZ + 1.1), [(0, 0.14), (1, 0.14)], 10)
    # brass air flasks above and below the tail
    for a in (D(55), D(305)):
        pts = hp(-6.0, a, 0.42)
        spun(p, "Ivory", pts + yv(-1.0), pts + yv(0.9), [(0, 0.08), (0.07, 0.22), (0.16, 0.3), (0.82, 0.3), (0.92, 0.22), (1, 0.09)], 16)
        spun(p, "Red", pts + yv(0.9), pts + yv(1.1), [(0, 0.13), (0.4, 0.16), (1, 0.1)], 8)
        for dy in (-0.55, 0.4):
            tube(
                p,
                "Hardware",
                [(pts.y + dy, 0.29), (pts.y + dy, 0.37), (pts.y + dy + 0.18, 0.37), (pts.y + dy + 0.18, 0.29)],
                14,
                Matrix.Translation((pts.x, 0, pts.z)),
            )
            pipe(p, "Hardware", [pts + yv(dy + 0.09) - nrm(a) * 0.2, hp(pts.y + dy + 0.09, a, -0.05)], 0.11, 8, 1)
        braid(
            p,
            [
                pts + yv(1.0),
                pts + yv(1.6),
                hp(-3.6, a + (0.25 if a < math.pi else -0.25), 0.2),
                hp(-2.6, a + (0.35 if a < math.pi else -0.35), 0.08),
            ],
            0.09,
            "Gold",
            "Hardware",
        )
    b.spots["vent"] = list(hp(-8.3, D(48), 0.5))
    # ---- the little sonar screen on the outer side
    SC = V3((CX + 1.45, -3.9, 0.0))
    SR = 0.82
    spun(p, "Hardware", V3((CX + 0.5, SC.y, SC.z)), SC + X_(0.04), [(0, 0.5), (0.5, 0.6), (0.55, SR + 0.08), (1, SR + 0.1)], 32)

    def tube_x(q, ch, x0, x1, r0, r1):
        spun(
            q,
            ch,
            (x0, SC.y, SC.z),
            (x1, SC.y, SC.z),
            [(0, r0), (0, r1 - 0.06), (0.25, r1), (0.8, r1), (1, r1 - 0.08), (1, r0 + 0.03), (0.7, r0), (0, r0)],
            40,
        )

    tube_x(p, "Gold", SC.x - 0.06, SC.x + 0.3, SR - 0.12, SR + 0.16)
    for i in range(8):
        a = TAU * i / 8 + 0.26
        p.bolt(frame((SC.x + 0.3, SC.y + math.cos(a) * (SR + 0.01), SC.z + math.sin(a) * (SR + 0.01)), Y, Z), 0, 0, 0, 0.07)
    spun(p, "Hardware", SC, SC + X_(0.1), [(0, SR - 0.1), (1, SR - 0.1)], 32)
    sc = b.node("screen", (SC.x + 0.14, SC.y, SC.z), None, 0.0)
    for r in (0.25, 0.48, 0.68):
        sc.loop("Glow", [V3((0, math.cos(TAU * i / 32) * r, math.sin(TAU * i / 32) * r)) for i in range(32)], 0.018, 5)
    for a in (0, math.pi / 2):
        e = V3((0, math.cos(a), math.sin(a)))
        pipe(sc, "Glow", [-e * 0.7, e * 0.7], 0.013, 5, 1)
    for i in range(18):
        a = TAU * i / 18
        e = V3((0, math.cos(a), math.sin(a)))
        pipe(sc, "Glow", [e * 0.66, e * 0.74], 0.016, 4, 1)
    b.spots["screen"] = [SC.x + 0.18, SC.y, SC.z, 0.72]
    arc(p, "Gold", frame((SC.x + 0.2, SC.y, SC.z), Y, Z), SR + 0.1, SR + 0.24, D(40), D(140), 0, 0.36, 0.04, 10)
    # ---- the open dart rack: three small darts in forks on two thin posts under the barrel
    RX = CX + 0.55
    for y in (-0.55, 2.35):
        pipe(p, "Hardware", [(CX, y, CZ - 0.8), (RX, y, CZ - 1.35), (RX, y, CZ - 3.0)], 0.11, 8, 1)
        for k in range(3):
            z = CZ - 1.5 - 0.68 * k
            x = RX + 0.42
            pipe(p, "Detail", [(RX, y, z - 0.2), (x, y, z - 0.28)], 0.07, 6, 1)
            tube(p, "Gold", [(y - 0.11, 0.25), (y - 0.11, 0.35), (y + 0.11, 0.35), (y + 0.11, 0.25)], 14, Matrix.Translation((x, 0, z)))
        spun(p, "Gold", (RX, y, CZ - 3.12), (RX, y, CZ - 2.9), [(0, 0.06), (0.3, 0.17), (1, 0.11)], 10)
    for k in range(3):
        torpedo(p, (RX + 0.42, 1.0 + (0.55 if k == 1 else 0), CZ - 1.5 - 0.68 * k), 3.0, 0.2)
    pipe(p, "Detail", [(RX, -0.55, CZ - 3.0), (RX, 2.35, CZ - 3.0)], 0.07, 6, 1)
    lug(p, (-3.6, -3.4, 0), (CX - 0.75, -3.4, 0), 1.15)
    b.shine = dict(
        Primary=(0.55, 0.4),
        Secondary=(0.35, 0.45),
        Accent=(0.2, 0.42),
        Hardware=(0.45, 0.45),
        Detail=(0.85, 0.34),
        Gold=(0.85, 0.3),
        Ivory=(0, 0.3),
        Red=(0.25, 0.35),
        Copper=(0.85, 0.35),
    )
    return b
