"""Salvage drone, "Ceiling Fan". A living room fan torn off with a piece of the ceiling. y forward, z up"""

from kit.specials import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#5ccaa4",
    Secondary="#5a2f19",
    Foam="#8a5128",
    Accent="#d69a2e",
    Hardware="#1a1b1d",
    Detail="#b9bfc4",
    Gold="#e8b84a",
    Ivory="#f2cf8e",
    Red="#c23122",
    Copper="#d07b3e",
)
MESHES = meshes({"Secondary.Fan": [("blades", None)], "Accent.HaloA": [("chainR", None)]})
GLOW = "#ff9a70"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("SalvageDrone", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    V3 = lambda *a: Vector(a)
    rr = random.Random(12)

    def knot(q, ch, c, r, n=8):
        c = Vector(c)
        spun(
            q, ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.25), (0.2, r * 0.8), (0.5, r), (0.8, r * 0.8), (1, r * 0.25)], n
        )

    def line(q, ch, pts, r, sm=4, sides=6):
        return pipe(q, ch, pts, r, sides, sm)

    def disc(q, ch, z0, z1, prof, sides=48):
        spun(q, ch, (0, 0, z0), (0, 0, z1), prof, sides)

    def rad(a, r, z):
        return V3(math.cos(a) * r, math.sin(a) * r, z)

    def zring(q, ch, z, r0, r1, h, sides=48):
        disc(q, ch, z - h / 2, z + h / 2, [(0, r0), (0, r1 - h * 0.25), (0.3, r1), (0.7, r1), (1, r1 - h * 0.25), (1, r0), (0, r0)], sides)

    def screws(q, z, r, n, size=0.12, turn=0.0, up=1):
        for i in range(n):
            a = TAU * i / n + turn
            q.bolt(face(rad(a, r, z), X, Y, (0, 0, up)), 0, 0, 0, size)

    # ---- the motor: a squat enamel drum in steps, with vent slots above, brass rings and beads
    disc(p, "Primary", 0.05, 0.75, [(0, 1.9), (0.15, 2.35), (0.8, 2.45), (1, 2.45)])
    disc(p, "Hardware", 0.7, 1.55, [(0, 2.02), (1, 2.02)])
    disc(p, "Primary", 1.5, 2.5, [(0, 2.5), (0.15, 2.52), (0.45, 2.3), (0.75, 1.75), (0.9, 1.05), (1, 0.9)])
    for i in range(30):
        a = TAU * i / 30
        e = rad(a, 1, 0)
        t = V3(-e.y, e.x, 0)
        p.slab(
            "Primary",
            frame(e * 2.02 + V3(0, 0, 0.72) - t * 0.11, t, Z)
            if t.cross(V3(0, 0, 1)).dot(e) > 0
            else frame(e * 2.02 + V3(0, 0, 0.72) + t * 0.11, -t, Z),
            box(0, 0, 0.22, 0.8, 0.05),
            0.36,
            0.05,
        )
    for i in range(15):
        a = TAU * i / 15 + 0.1
        e = rad(a, 1, 0)
        t = V3(-e.y, e.x, 0)
        p.bent(
            "Hardware", [e * 2.34 + V3(0, 0, 2.04), e * 1.92 + V3(0, 0, 2.38), e * 1.5 + V3(0, 0, 2.5)], [0.22, 0.18, 0.14], 0.1, t, 0.02
        )
    for z, r, h in ((0.72, 2.56, 0.2), (1.52, 2.62, 0.24), (2.46, 1.05, 0.18), (0.08, 2.2, 0.18)):
        zring(p, "Accent", z, r - 0.4, r, h)
    for i in range(40):
        a = TAU * i / 40
        knot(p, "Gold", rad(a, 2.6, 1.52), 0.11, 6)
    screws(p, 2.42, 0.82, 6, 0.1)
    # a rating plate and a capacitor can strapped to the back of the drum
    label(p, face(rad(-1.2, 2.5, 0.42), V3(0.93, 0.36, 0), Z, rad(-1.2, 1, 0)), 1.3, 0.55, "Gold", 2, 4)
    spun(p, "Detail", rad(2.55, 2.45, 0.5), rad(2.55, 2.45, 2.2), [(0, 0.3), (0.08, 0.42), (0.9, 0.42), (0.93, 0.3), (1, 0.22)], 16)
    for z in (0.85, 1.75):
        spun(p, "Hardware", rad(2.55, 2.45, z), rad(2.55, 2.45, z + 0.2), [(0, 0.47), (1, 0.47)], 16)
    line(p, "Red", [rad(2.55, 2.45, 2.2), rad(2.45, 2.0, 2.75), rad(2.2, 1.3, 2.6)], 0.09)
    for bm in p.mesh.values():
        for v in bm.verts:
            v.co.x *= 0.7
            v.co.y *= 0.7
    # ---- the flywheel with six brass arms and long broad wood blades (point-symmetric: the game spins the mesh's middle)
    bl = b.node("blades", (0, 0, -0.35), None, 0.04)
    spun(bl, "Accent", (0, 0, -0.3), (0, 0, 0.34), [(0, 1.3), (0.2, 1.6), (0.8, 1.6), (1, 1.4)], 40)
    spun(bl, "Hardware", (0, 0, -0.42), (0, 0, -0.28), [(0, 1.15), (1, 1.3)], 40)
    for k in range(6):
        a = TAU * k / 6 + 0.32
        e = rad(a, 1, 0)
        t = V3(-e.y, e.x, 0)
        P3 = lambda r, s, z=0: e * (1.35 + (r - 2.3) * 0.65) + t * (s * 0.8) + V3(0, 0, z)
        for s in (1, -1):
            line(
                bl,
                "Accent",
                [P3(2.3, 0.25 * s), P3(2.65, 0.8 * s), P3(3.0, 0.95 * s), P3(3.35, 0.72 * s), P3(3.25, 0.42 * s), P3(3.02, 0.48 * s)],
                0.12,
                5,
            )
            line(bl, "Accent", [P3(2.35, 0.12 * s), P3(2.9, 0.18 * s), P3(3.4, 0.5 * s), P3(3.95, 0.72 * s)], 0.13, 4)
            knot(bl, "Gold", P3(3.02, 0.48 * s), 0.17)
        line(bl, "Gold", [P3(2.3, 0, 0.02), P3(4.0, 0, -0.02)], 0.15, 1)
        pitch = 0.36
        tw = t * math.cos(pitch) + V3(0, 0, math.sin(pitch))
        f = frame(V3(0, 0, -0.02), e, tw)
        B = lambda u, v, w=0: f @ V3(u, v, w)
        outline = [
            (1.6, -0.55),
            (2.5, -1.2),
            (4.9, -1.6),
            (5.55, -1.42),
            (5.9, -0.8),
            (6.02, 0),
            (5.9, 0.8),
            (5.55, 1.42),
            (4.9, 1.6),
            (2.5, 1.2),
            (1.6, 0.55),
        ]
        if k == 2:
            outline = [
                (1.6, -0.55),
                (2.5, -1.2),
                (4.9, -1.6),
                (5.55, -1.42),
                (5.2, -0.8),
                (5.9, -0.55),
                (6.02, 0),
                (5.9, 0.8),
                (5.55, 1.42),
                (4.9, 1.6),
                (2.5, 1.2),
                (1.6, 0.55),
            ]
        bl.slab("Secondary", f, outline, 0.3, 0.06)
        for side, zz in ((1, 0.29), (-1, -0.035)):
            for j in range(6):
                v = -0.9 + j * 0.36 + rr.uniform(-0.05, 0.05)
                u0 = rr.uniform(2.3, 3.3)
                u1 = rr.uniform(4.7, 5.5)
                line(
                    bl,
                    "Foam",
                    [B(u0, v, zz), B((u0 + u1) / 2, v + rr.uniform(-0.08, 0.08), zz), B(u1, v + rr.uniform(-0.1, 0.1), zz)],
                    rr.uniform(0.03, 0.055),
                    3,
                    5,
                )
            for s in (-1, 1):
                line(bl, "Gold", [B(2.2, s * 0.9, zz), B(4.9, s * 1.42, zz), B(5.5, s * 1.18, zz), B(5.8, s * 0.3, zz)], 0.07, 3, 6)
        for v in (-0.42, 0, 0.42):
            for w in (0, 0.4):
                u = 2.3 if v else 2.8
                bl.rivet(f, u, v, w, 0.13)
        bl.slab(
            "Accent",
            f @ Matrix.Translation((0, 0, -0.14)),
            [(1.6, -0.35), (2.2, -0.7), (3.1, -0.22), (3.25, 0), (3.1, 0.22), (2.2, 0.7), (1.6, 0.35)],
            0.16,
            0.04,
        )
        if k == 0:
            bl.slab("Detail", f @ Matrix.Translation((0, 0, -0.04)), [(4.3, -1.5), (4.75, -1.57), (4.55, 1.57), (4.1, 1.47)], 0.38, 0.03)
    n0 = {ch: len(bm.verts) for ch, bm in p.mesh.items()}
    # ---- above: the downrod, the canopy and the torn-off piece of ceiling
    disc(p, "Accent", 2.45, 2.85, [(0, 0.85), (0.3, 0.75), (0.6, 0.45), (1, 0.4)], 24)
    disc(p, "Primary", 2.8, 3.9, [(0, 0.3), (1, 0.3)], 16)
    for z in (2.95, 3.6):
        zring(p, "Accent", z, 0.2, 0.46, 0.2, 20)
    disc(p, "Gold", 3.7, 4.0, [(0, 0.38), (0.5, 0.62), (1, 0.55)], 20)
    disc(p, "Primary", 3.95, 4.8, [(0, 0.7), (0.3, 1.35), (0.7, 1.55), (1, 1.55)], 36)
    zring(p, "Accent", 4.72, 1.2, 1.72, 0.2, 36)
    screws(p, 4.0, 0.85, 4, 0.1, 0.5, -1)
    p.slab("Hardware", frame((0, 0, 4.78), X, Y), box(-1.9, -1.25, 1.9, 1.25, 0.25), 0.22, 0.05)
    screws(p, 5.0, 1.55, 6, 0.14, 0.3)

    # the joist, splintered at both ends
    def end(x, s):
        return [(x, -0.85), (x + s * 0.75, -0.55), (x + s * 0.15, -0.2), (x + s * 1.0, 0.15), (x + s * 0.3, 0.45), (x + s * 0.65, 0.85)]

    p.slab(
        "Secondary",
        frame((0, 0, 4.98), X, Y),
        [(-2.3, -0.85), (2.4, -0.85)] + end(2.4, 1)[1:] + [(-2.3, 0.85)] + [(x, y) for x, y in end(-2.3, -1)[::-1][1:-1]],
        0.78,
        0.09,
    )
    for y in (-0.55, -0.2, 0.2, 0.5):
        for z in (5.02, 5.76):
            x0 = rr.uniform(-2.2, -0.5)
            line(p, "Foam", [(x0, y, z), (x0 + 1.4, y + 0.06, z), (x0 + rr.uniform(2.3, 3.4), y - 0.03, z)], 0.045, 3, 5)
    for s in (1, -1):
        for y, L in ((-0.6, 0.9), (0.05, 1.4), (0.6, 0.6)):
            p.horn(
                "Foam",
                [(s * 2.4, y, 5.35 + y * 0.3), (s * (2.6 + L * 0.6), y * 1.1, 5.4 + y * 0.2), (s * (2.6 + L), y * 1.2, 5.2 + L * 0.35)],
                [0.2, 0.11, 0.01],
                4,
            )
        for y in (-0.42, 0.42):
            spun(p, "Detail", (s * 1.45, y, 5.7), (s * 1.45, y, 5.95), [(0, 0.3), (0.4, 0.3), (0.45, 0.2), (1, 0.17)], 6)
            spun(p, "Hardware", (s * 1.45, y, 5.74), (s * 1.45, y, 5.8), [(0, 0.38), (1, 0.38)], 14)
        p.slab("Hardware", frame((s * 2.05 - 0.14, 0, 0), Y, Z), box(-0.95, 4.86, 0.95, 5.85, 0.18), 0.28, 0.06)
    # plaster still stuck to it, with laths
    for cx, cy, s in ((-1.3, 1.25, 1.0), (1.7, -1.2, 0.85), (0.3, -1.35, 0.55)):
        n = 7
        p.slab(
            "Ivory",
            frame((cx, cy, 4.86), X, Y),
            [(math.cos(TAU * i / n) * s * rr.uniform(0.6, 1.15), math.sin(TAU * i / n) * s * rr.uniform(0.45, 0.8)) for i in range(n)],
            0.3,
            0.06,
        )
    for y, x0, x1 in ((1.15, -3.0, -0.2), (1.6, -2.2, 0.5), (-1.3, 0.1, 3.0)):
        p.slab(
            "Foam",
            frame((0, y, 5.16), X, Y),
            [(x0, -0.13), (x1, -0.13), (x1 + 0.25, 0.02), (x1 - 0.1, 0.13), (x0, 0.13), (x0 + 0.2, 0)],
            0.14,
            0.03,
        )
    for cx, cy, sz in ((-1.6, 0.1, 0.55), (1.0, 0.35, 0.4), (0.2, -0.4, 0.28)):
        n = 7
        p.slab(
            "Ivory",
            frame((cx, cy, 5.72), X, Y),
            [(math.cos(TAU * i / n) * sz * rr.uniform(0.7, 1.2), math.sin(TAU * i / n) * sz * rr.uniform(0.45, 0.8)) for i in range(n)],
            0.18,
            0.04,
        )
    p.slab("Detail", frame((0, 0, 5.74), X, Y), box(-0.6, -0.55, 0.55, 0.55, 0.12), 0.26, 0.06)
    screws(p, 5.98, 0.5, 4, 0.09, 0.8)
    line(p, "Red", [(0.3, 0.2, 5.86), (1.0, 0.9, 5.88), (1.9, 1.1, 5.55), (2.2, 1.3, 4.7)], 0.08)
    line(p, "Gold", [(-0.3, -0.1, 5.95), (-1.3, -0.8, 5.95), (-1.8, -1.25, 5.2)], 0.07)
    # wires ripped out of the box, and the cable that was taped up by hand
    p.slab("Detail", frame((1.0, 0.95, 4.45), X, Z), box(-0.55, -0.3, 0.55, 0.4, 0.1), 0.5, 0.08)
    line(p, "Red", [(1.0, 1.2, 4.6), (1.9, 1.55, 4.0), (2.35, 1.5, 3.55), (2.3, 1.7, 3.15)], 0.09)
    line(p, "Hardware", [(0.8, 1.2, 4.55), (1.5, 1.8, 3.9), (1.45, 2.1, 3.5), (1.75, 2.2, 3.2)], 0.09)
    for e_ in ((2.3, 1.7, 3.15), (1.75, 2.2, 3.2)):
        for d_ in ((0.15, 0.06, -0.22), (-0.06, 0.15, -0.2), (0.02, -0.1, -0.26)):
            line(p, "Copper", [e_, V3(*e_) + V3(*d_)], 0.035, 1, 5)
    CAB = [(0.45, -0.6, 4.55), (1.25, -0.55, 4.0), (1.55, -0.5, 3.25), (1.35, -0.55, 2.6), (1.7, -0.45, 2.25)]
    line(p, "Hardware", CAB, 0.16, 6)
    for z in (3.45, 3.25, 3.07):
        spun(
            p,
            "Ivory" if z != 3.25 else "Detail",
            (1.54, -0.505, z - 0.07),
            (1.56, -0.495, z + 0.1),
            [(0, 0.24), (0.5, 0.26), (1, 0.23)],
            12,
        )
    for d_ in ((0.3, 0.1, 0.1), (0.26, -0.14, -0.04), (0.22, 0.02, -0.2), (0.3, 0.0, 0.24)):
        line(p, "Copper", [(1.56, -0.5, 3.26), V3(1.56, -0.5, 3.26) + V3(*d_)], 0.03, 1, 5)
    b.spots["spark"] = [1.3, -0.33, 2.94]
    for ch, bm in p.mesh.items():
        for v in list(bm.verts)[n0.get(ch, 0) :]:
            v.co.x *= 0.7
            v.co.y *= 0.7
            v.co.z = 2.45 + (v.co.z - 2.45) * 0.6
    # ---- below: the switch housing, three brass arms with sockets and shade holders
    disc(p, "Primary", -1.95, -0.7, [(0, 1.0), (0.12, 1.45), (0.6, 1.72), (0.85, 1.7), (1, 1.3)], 40)
    zring(p, "Accent", -1.05, 1.3, 1.86, 0.24, 40)
    zring(p, "Accent", -1.95, 0.6, 1.15, 0.2, 32)
    disc(p, "Hardware", -0.8, -0.5, [(0, 1.2), (1, 1.2)], 32)
    for i in range(24):
        a = TAU * i / 24
        knot(p, "Gold", rad(a, 1.78, -1.35), 0.085, 6)
    shades = []
    for k, a in enumerate((math.radians(22), math.radians(158), math.radians(270))):
        e = rad(a, 1, 0)
        t = V3(-e.y, e.x, 0)
        d = (e * 0.55 - V3(0, 0, 0.84)).normalized()
        top = e * 2.5 + V3(0, 0, -1.55)
        line(p, "Accent", [e * 1.55 + V3(0, 0, -1.5), e * 1.85 + V3(0, 0, -1.25), e * 2.0 + V3(0, 0, -0.98), top - d * 0.55, top], 0.17, 6)
        line(
            p,
            "Gold",
            [
                e * 1.6 + V3(0, 0, -1.8),
                e * 2.0 + V3(0, 0, -1.95),
                e * 2.2 + V3(0, 0, -1.55),
                e * 2.0 + V3(0, 0, -1.3),
                e * 1.85 + V3(0, 0, -1.5),
            ],
            0.08,
            6,
        )
        spun(p, "Accent", top - d * 0.15, top + d * 0.65, [(0, 0.25), (0.2, 0.48), (0.75, 0.52), (0.8, 0.72), (1, 0.8)], 24)
        spun(p, "Gold", top + d * 0.62, top + d * 0.82, [(0, 0.9), (0.5, 0.96), (1, 0.9)], 28)
        u = d.cross(t).normalized()
        for j in range(3):
            an = TAU * j / 3 + 0.4
            o = u * math.cos(an) + t * math.sin(an)
            spun(p, "Detail", top + d * 0.72 + o * 0.85, top + d * 0.72 + o * 1.18, [(0, 0.06), (0.55, 0.06), (0.6, 0.13), (1, 0.11)], 8)
        spun(p, "Ivory", top + d * 0.6, top + d * 1.0, [(0, 0.42), (1, 0.36)], 16)
        for j in range(3):
            spun(p, "Detail", top + d * (0.99 + j * 0.1), top + d * (1.07 + j * 0.1), [(0, 0.3), (1, 0.3)], 16)
        c = top + d * 0.8
        shades.append([list(c), list(d)])
        sh = b.node(f"shade{k}", tuple(c), tuple(Vector((0, 0, 1)).rotation_difference(d).to_euler()), 0)

        def row(r, h, inset=0.0, n=64):
            out = []
            for i in range(n):
                an = TAU * i / n
                w_ = max(0, min(1, (h - 1.17) / 0.45))
                sc = abs(math.sin(an * 4))
                rrr = r * (1 + 0.1 * w_ * sc) - inset
                out.append((math.cos(an) * rrr, math.sin(an) * rrr, h + 0.18 * w_ * sc))
            return out

        PR = [(0.74, 0), (0.95, 0.25), (1.01, 0.63), (0.9, 1.04), (0.92, 1.35), (1.15, 1.66), (1.35, 1.8)]
        sh.loft("Ivory", F, [row(*v) for v in PR] + [row(r, h, 0.07) for r, h in PR[::-1]] + [row(*PR[0])], False)
        pipe(sh, "Glow", row(*PR[-1]) + row(*PR[-1])[:1], 0.07, 5, 1)
        sh_ = sh
        lip = row(*PR[-1], -0.03)
        pipe(sh_, "Gold", lip + lip[:1], 0.13, 6, 1)
        for h_, r_ in ((0.04, 0.78), (1.04, 0.92)):
            sh_.loft(
                "Gold",
                F,
                [
                    row(r_, h_ - 0.07, -0.02),
                    row(r_, h_ - 0.07, -0.12),
                    row(r_, h_ + 0.09, -0.12),
                    row(r_, h_ + 0.09, -0.02),
                    row(r_, h_ - 0.07, -0.02),
                ],
                False,
            )
        for j in range(8):
            an = TAU * j / 8
            pipe(sh_, "Gold", [(math.cos(an) * (r + 0.05), math.sin(an) * (r + 0.05), h) for r, h in PR], 0.065, 5, 2)
        g = b.node(f"bulb{k}", tuple(top + d * 1.72), None, 0)
        z_ = u
        pts = [
            d * (math.cos(i * 1.6) * 0.0 + (0.06 if i % 2 else -0.14)) + t * ((i - 4) * 0.075) + z_ * (0.05 if i % 2 else -0.05)
            for i in range(9)
        ]
        pipe(g, "Glow", pts, 0.05, 6, 1)
        spun(g, "Glow", -d * 0.35, d * 0.55, [(0, 0.22), (0.3, 0.45), (0.65, 0.55), (0.9, 0.34), (1, 0.06)], 18)
        for s in (-1, 1):
            line(p, "Detail", [top + d * 1.2 + t * (s * 0.08), top + d * 1.6 + t * (s * 0.3)], 0.025, 1, 5)
        b.spots.setdefault("bulbs", []).append(list(top + d * 1.72))
    b.spots["shades"] = shades
    # ---- the guns: a receiver hung on two yokes, twin barrels, an ammo can and its belt
    for y in (-0.75, 0.75):
        p.slab(
            "Hardware",
            frame((0, y - 0.14, 0), X, Z),
            [(-1.35, -3.3), (-0.95, -3.3), (-0.75, -2.3), (0.75, -2.3), (0.95, -3.3), (1.35, -3.3), (1.0, -1.9), (-1.0, -1.9)],
            0.28,
            0.06,
        ) if False else None
        for s in (-1, 1):
            p.slab("Hardware", frame((s * 0.95 - 0.11, 0, 0), Y, Z), box(y - 0.24, -3.55, y + 0.24, -1.6, 0.1), 0.22, 0.05)
            p.bolt(face((s * 1.08, y, -3.2), Y, Z, (s, 0, 0)), 0, 0, 0, 0.15)
    p.slab("Hardware", frame((0, 0, -2.0), X, Y), box(-1.15, -1.2, 1.15, 1.2, 0.3), 0.25, 0.06)
    p.slab("Primary", frame((0, -1.7, -3.35), X, Z) @ Matrix.Identity(4), box(-0.98, -0.6, 0.98, 0.55, 0.25), 0.01, 0.002)
    p.slab("Primary", frame((0, 1.5, -3.4), X, Z), box(-0.95, -0.62, 0.95, 0.62, 0.25), 3.2, 0.14)
    p.slab("Hardware", frame((0, 1.75, -3.4), X, Z), box(-1.02, -0.68, 1.02, 0.68, 0.28), 0.28, 0.06)
    p.slab("Accent", frame((0, -1.7, -3.4), X, Z), box(-0.75, -0.45, 0.75, 0.45, 0.2), 0.25, 0.06)
    for s in (-1, 1):
        x = s * 0.52
        spun(p, "Hardware", (x, 1.7, -3.4), (x, 5.75, -3.4), [(0, 0.24), (1, 0.22)], 14)
        spun(p, "Detail", (x, 1.7, -3.4), (x, 4.0, -3.4), [(0, 0.4), (0.06, 0.46), (0.12, 0.36), (0.92, 0.36), (0.95, 0.44), (1, 0.4)], 16)
        for j in range(6):
            for an in (0, math.pi / 2, math.pi, -math.pi / 2):
                p.slab(
                    "Hardware",
                    face(
                        (x + math.cos(an) * 0.35, 2.15 + j * 0.28, -3.4 + math.sin(an) * 0.35),
                        (-math.sin(an), 0, math.cos(an)),
                        Y,
                        (math.cos(an), 0, math.sin(an)),
                    ),
                    box(-0.07, -0.09, 0.07, 0.09, 0.03),
                    0.05,
                    0.01,
                )
        spun(p, "Accent", (x, 5.3, -3.4), (x, 5.95, -3.4), [(0, 0.26), (0.15, 0.42), (0.8, 0.42), (1, 0.3)], 12)
        spun(p, "Hardware", (x, 5.9, -3.4), (x, 6.0, -3.4), [(0, 0.18), (1, 0.16)], 10)
        p.slab("Gold", frame((s * 0.96 - 0.05, 0, 0), Y, Z), box(-1.25, -3.65, 0.9, -3.2, 0.08), 0.1, 0.02)
        for y in (-1.45, -0.3, 0.8, 1.3):
            p.rivet(face((s * 0.98, y, -2.98), Y, Z, (s, 0, 0)), 0, 0, 0, 0.1)
    p.slab("Hardware", frame((0, 3.0, -3.4), X, Z), box(-0.62, -0.3, 0.62, 0.3, 0.12), 0.24, 0.05)
    line(p, "Detail", [(0, 3.0, -3.1), (0, 2.6, -2.4), (0, 1.3, -2.0)], 0.1)
    # the ammo can under it
    p.slab("Secondary", frame((0, -0.2, -5.0), X, Z), box(-0.95, -0.7, 0.95, 0.55, 0.16), 1.4, 0.1) if False else None
    p.slab("Primary", frame((-0.2, 0, 0), Y, Z), box(-1.55, -5.75, 0.45, -4.35, 0.16), 1.25, 0.1)
    for y in (-1.25, 0.15):
        p.slab("Hardware", frame((-0.25, 0, 0), Y, Z), box(y - 0.14, -5.82, y + 0.14, -4.28, 0.06), 1.36, 0.04)
    stripes(p, face((1.14, -0.55, -5.05), Y, Z, X), 1.1, 0.5, 4)
    for y in (-1.0, -0.1):
        line(p, "Hardware", [(0.2, y, -4.35), (0.2, y, -4.0)], 0.12, 1)

    def cartridge(at, d):
        d = d.normalized()
        spun(p, "Gold", at - d * 0.05, at + d * 0.72, [(0, 0.15), (0.08, 0.19), (0.14, 0.15), (0.2, 0.19), (0.8, 0.18), (1, 0.13)], 10)
        spun(p, "Copper", at + d * 0.7, at + d * 1.08, [(0, 0.13), (0.5, 0.1), (1, 0.01)], 10)

    BELT = _curve = None
    from kit.kit import _curve

    C = _curve([V3(0.95, -0.75, -4.45), V3(1.95, -0.7, -4.6), V3(2.45, -0.6, -3.9), V3(2.1, -0.45, -3.15), V3(1.0, -0.4, -2.95)], 40)
    dist = 0
    last = C[0]
    marks = []
    for c in C:
        dist += (c - last).length
        last = c
        if dist >= 0.34:
            cartridge(c - V3(0, 0.45, 0), V3(0, 1, 0))
            marks.append(c)
            dist = 0
    for y in (-0.2, 0.15):
        line(p, "Hardware", [m + V3(0, y - 0.1, 0) for m in marks], 0.07, 1, 6)
    spun(p, "Hardware", (1.0, -0.85, -2.95), (1.0, 0.35, -2.95), [(0, 0.3), (0.1, 0.36), (0.9, 0.36), (1, 0.3)], 12)
    for s_ in (-1, 1):
        p.slab("Accent", face((s_ * 0.96, -0.55, -3.0), Y, Z, (s_, 0, 0)), box(-0.8, -0.22, 0.8, 0.22, 0.08), 0.14, 0.03)
        for k in range(5):
            p.slab("Hardware", face((s_ * 1.09, -1.1 + k * 0.28, -3.0), Y, Z, (s_, 0, 0)), box(-0.05, -0.16, 0.05, 0.16, 0.02), 0.05, 0.01)
        label(p, face((s_ * 0.96, 0.85, -3.05), Y, Z, (s_, 0, 0)), 0.95, 0.55, "Gold", 2, 7 + s_)
    x_ = -1.45
    p.slab("Accent", frame((x_, 0, 0), Y, Z), box(-1.3, -5.45, 0.2, -4.65, 0.12), 0.14, 0.03)
    label(p, face((x_, -0.55, -5.05), Y, Z, (-1, 0, 0)), 1.2, 0.65, "Ivory", 3, 9)
    for y in (-1.35, -0.75, -0.15, 0.3):
        for z in (-4.55, -5.55):
            p.rivet(face((-1.45, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.1)
            p.rivet(face((1.05, y, z), Y, Z, (1, 0, 0)), 0, 0, 0, 0.1)
    for k in range(4):
        p.slab("Hardware", frame((0, 0, -5.78), X, Y), box(-1.3, -1.35 + k * 0.48, 0.9, -1.15 + k * 0.48, 0.04), 0.14, 0.03)
    line(p, "Accent", [(-1.2, 0.5, -4.45), (-1.75, 0.2, -4.0), (-1.55, -0.3, -3.55), (-1.0, -0.4, -3.4)], 0.13, 5)
    # the finial under the switch housing, and a toggle
    disc(p, "Gold", -2.45, -2.0, [(0, 0.15), (0.3, 0.4), (0.7, 0.3), (1, 0.5)], 16)
    spun(p, "Gold", (-1.6, -0.5, -1.5), (-2.1, -0.65, -1.55), [(0, 0.2), (0.6, 0.18), (0.65, 0.26), (1, 0.22)], 10)
    # ---- two pull chains with beads
    for name, x, y, L, knob in (("chainR", 1.62, -0.95, 3.55, "wood"), ("chainL", -1.75, 0.7, 3.0, "brass")):
        top = V3(x, y, -1.55)
        spun(p, "Accent", top * 1 + V3(-x * 0.12, -y * 0.12, 0.05), top, [(0, 0.2), (1, 0.17)], 10)
        q = b.node(name, tuple(top), None, 0)
        n = int(L / 0.25)
        for i in range(n):
            knot(q, "Gold", (0, 0, -0.14 - i * 0.25), 0.13)
        line(q, "Gold", [(0, 0, 0), (0, 0, -L)], 0.045, 1, 5)
        z = -L - 0.1
        if knob == "wood":
            spun(q, "Secondary", (0, 0, z - 0.75), (0, 0, z), [(0, 0.05), (0.15, 0.26), (0.5, 0.34), (0.8, 0.22), (1, 0.14)], 14)
            spun(q, "Accent", (0, 0, z - 0.16), (0, 0, z + 0.02), [(0, 0.26), (1, 0.2)], 12)
        else:
            q.ball("Accent", (0, 0, z - 0.25), 0.33, 14)
            spun(q, "Hardware", (0, 0, z - 0.66), (0, 0, z - 0.55), [(0, 0.1), (1, 0.12)], 10)
        b.spots[name] = [x, y, -1.55 - L - 0.4]
    b.shine = dict(
        Primary=(0.35, 0.24),
        Secondary=(0.1, 0.42),
        Foam=(0.1, 0.45),
        Accent=(0.92, 0.3),
        Gold=(0.95, 0.24),
        Detail=(0.85, 0.32),
        Red=(0.3, 0.4),
        Ivory=(0.02, 0.85),
        Copper=(0.95, 0.3),
    )
    chips(p, 16, 3, "Primary", 0.55)
    return b
