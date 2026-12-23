"""Cataclysm seeker, "Plague of Locusts". A corrugated grain silo lying along the gun, eaten open by metal locusts. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403
from mathutils import noise

GRADE = "Cataclysm"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(
    Primary="#66757c",
    Secondary="#56666e",
    Accent="#7f9a12",
    Hardware="#15181a",
    Detail="#8e9a9f",
    Gold="#f0b325",
    Copper="#a85a2a",
    Foam="#d8ff5a",
    Red="#c8361e",
    Ivory="#d8d4c0",
)
# The three loose locusts circle the gun, and the head with the eye looks from side to side. Their eyes are painted, because
# the glow can't move with them.
MESHES = meshes({"Accent.HaloA": [("orbit", None)], "Secondary.HaloB": [("eye", None)]})
GLOW = "#8c9c3e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def eggs(point, _facing):
    """The egg mass in the silo: dark cells on a bright body, so that it isn't a flat sticker. Other glow stays even."""
    if (point.x - 0.35) ** 2 + point.z**2 > 1.5 or point.y > 0:
        return 1.0
    patch = 0.5 + 0.8 * noise.noise(point * 1.9)
    hot = min(1, max(0, (patch - 0.3) / 0.35))
    return (0.6 + 0.4 * hot, 0.55 + 0.45 * hot, 0.4 + 0.6 * hot)


SHADES = {"Glow": eggs}


def build():

    b = Remake("CataclysmSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    p.bevel = 0
    CX = 0.35
    R = 2.38
    rr = random.Random(11)
    Y0, Y1 = -8.3, 1.1

    def cyl(th, y, r):
        return V3((CX + math.cos(th) * r, y, math.sin(th) * r))

    def radial(th):
        return V3((math.cos(th), 0, math.sin(th)))

    def tang(th):
        return V3((-math.sin(th), 0, math.cos(th)))

    def on(th, y, r):
        return face(cyl(th, y, r), Y, tang(th), radial(th))  # u along the gun, v around, grows outwards

    # ---- the holes that were eaten: (angle, y, half size around, half size along, seed)
    HOLES = [
        (0.25, -3.9, 1.75, 2.5, 1),
        (1.95, -1.6, 1.25, 1.6, 2),
        (-1.05, -5.6, 1.6, 2.1, 3),
        (1.35, -6.9, 0.95, 1.15, 4),
        (-0.55, -0.6, 0.7, 0.8, 5),
        (3.7, -1.6, 0.9, 1.4, 6),
        (2.55, -5.2, 0.7, 1.1, 7),
    ]

    def hole(th, y, grow=0.0):
        for t0, y0, a, l, s in HOLES:
            du = ((th - t0 + math.pi) % TAU - math.pi) * R
            dy = y - y0
            A, L = a + grow, l + grow
            d = math.hypot(du / A, dy / L)
            if d > 1.6:
                continue
            an = math.atan2(dy / L, du / A)
            edge = 0.86 + 0.2 * abs(math.sin(an * 4.5 + s)) ** 0.5 + 0.12 * math.sin(an * 2 + s * 2.3) + 0.07 * abs(math.sin(an * 13 + s))
            if d < edge:
                return True
        return False

    def skin():
        NA, NY = 88, 72

        def vert(i, j, inner):
            th = TAU * i / NA
            y = Y0 + (Y1 - Y0) * j / NY
            r = R + 0.11 * math.sin((y - Y0) / 0.47 * TAU) - (0.1 if inner else 0)
            return tuple(cyl(th, y, r))

        keep = [[not hole(TAU * (i + 0.5) / NA, Y0 + (Y1 - Y0) * (j + 0.5) / NY) for j in range(NY)] for i in range(NA)]
        made = {}

        def v(ch, i, j, inner):
            k = (ch, i % NA, j, inner)
            if k not in made:
                made[k] = p.mesh[ch].verts.new(vert(i % NA, j, inner))
            return made[k]

        def quad(ch, pts):
            try:
                p.mesh[ch].faces.new([v(ch, *q) for q in pts])
            except ValueError:
                pass

        for i in range(NA):
            sheet = "Primary" if (i * 8 // NA) % 2 == 0 else "Primary"
            for j in range(NY):
                if not keep[i][j]:
                    continue
                quad(sheet, [(i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0)])
                quad("Hardware", [(i, j + 1, 1), (i + 1, j + 1, 1), (i + 1, j, 1), (i, j, 1)])
                for di, dj, e in (
                    (-1, 0, ((i, j), (i, j + 1))),
                    (1, 0, ((i + 1, j + 1), (i + 1, j))),
                    (0, -1, ((i + 1, j), (i, j))),
                    (0, 1, ((i, j + 1), (i + 1, j + 1))),
                ):
                    ni, nj = (i + di) % NA, j + dj
                    if nj < 0 or nj >= NY or keep[ni][nj]:
                        continue
                    a, c = e
                    quad("Detail", [(a[0], a[1], 0), (a[0], a[1], 1), (c[0], c[1], 1), (c[0], c[1], 0)])

    skin()
    # ---- the frame under the skin: hoops and stringers, seen through the holes
    for y in (-7.4, -5.6, -2.3, 0.1):
        hoop(p, "Secondary", y - 0.14, y + 0.14, R - 0.42, R - 0.14, 0.05, 40, AXs) if False else tube(
            p,
            "Hardware",
            [(y - 0.14, R - 0.4), (y - 0.14, R - 0.14), (y + 0.14, R - 0.14), (y + 0.14, R - 0.4)],
            40,
            Matrix.Translation((CX, 0, 0)),
        )
    for k in range(6):
        th = TAU * (k + 0.5) / 6
        pipe(p, "Hardware", [cyl(th, Y0, R - 0.3), cyl(th, Y1, R - 0.3)], 0.13, 6, 1)
    # outer stiffeners with bolts, broken off where a hole is
    for th in (-2.35, -0.2, 0.98, 2.25, 3.14):
        y = Y0 + 0.3
        while y < Y1 - 0.2:
            if hole(th, y, 0.12):
                y += 0.25
                continue
            y1 = y
            while y1 < Y1 - 0.2 and not hole(th, y1 + 0.25, 0.12) and y1 - y < 3.2:
                y1 += 0.25
            if y1 - y > 0.4:
                L = y1 - y
                f = on(th, y + L / 2, R + 0.08)
                p.slab("Secondary", f, box(-L / 2, -0.2, L / 2, 0.2, 0.08), 0.22, 0.06)
                for i in range(int(L / 0.62) + 1):
                    p.bolt(f, -L / 2 + 0.2 + i * 0.6 if -L / 2 + 0.2 + i * 0.6 < L / 2 - 0.1 else L / 2 - 0.2, 0, 0.2, 0.09)
            y = y1 + 0.4
    # acid green bands at both ends with rivets, and a sickness stripe
    for y0, y1 in ((Y0 - 0.1, Y0 + 0.55), (Y1 - 0.5, Y1 + 0.1)):
        tube(
            p,
            "Accent",
            [(y0, R - 0.1), (y0, R + 0.2), (y0 + 0.1, R + 0.3), (y1 - 0.1, R + 0.3), (y1, R + 0.2), (y1, R - 0.1)],
            56,
            Matrix.Translation((CX, 0, 0)),
        )
        for i in range(28):
            p.bolt(on(TAU * i / 28, (y0 + y1) / 2, R + 0.28), 0, 0, 0, 0.1)
    # a ladder along the silo and a rating plate, as a silo has
    for th in (0.99, 1.21):
        pipe(p, "Gold", [cyl(th, -5.0, R + 0.2), cyl(th, -4.7, R + 0.48), cyl(th, 0.2, R + 0.48), cyl(th, 0.5, R + 0.2)], 0.075, 6, 2)
    for i in range(11):
        y = -4.5 + i * 0.45
        pipe(p, "Gold", [cyl(0.99, y, R + 0.48), cyl(1.21, y, R + 0.48)], 0.055, 5, 1)
    label(p, on(-0.2, -7.2, R + 0.26), 1.5, 0.9, "Gold", 3, 9)
    stripes(p, on(-2.0, -2.6, R + 0.08), 3.2, 0.7, 7, "Accent", "Hardware")
    # eaten edges that bent outwards: torn corrugated tongues around the holes
    for t0, y0, a, l, s in HOLES[:5]:
        for k in range(5):
            an = TAU * (k + 0.3) / 5 + s
            du = math.cos(an) * a * 1.02
            dy = math.sin(an) * l * 1.02
            th = t0 + du / R
            y = max(Y0 + 0.6, min(Y1 - 0.6, y0 + dy))
            o = cyl(th, y, R)
            inw = (cyl(t0, y0, R) - o).normalized()
            side = inw.cross(radial(th)).normalized()
            w = rr.uniform(0.25, 0.55)
            L = rr.uniform(0.35, 0.75)
            p.bent(
                "Primary",
                [o - inw * 0.25, o + inw * L * 0.5 + radial(th) * 0.18, o + inw * L + radial(th) * 0.55],
                [w, w * 0.7, 0.06],
                0.08,
                side,
                0.02,
            )
    # ---- the roof at the back: a cone of wedge sheets with seams, an eave ring and a cap vent
    tube(
        p,
        "Accent",
        [(Y0 - 0.45, R - 0.2), (Y0 - 0.45, R + 0.42), (Y0 - 0.1, R + 0.42), (Y0 - 0.1, R - 0.2)],
        16,
        Matrix.Translation((CX, 0, 0)),
    )
    spun(p, "Primary", (CX, Y0 - 0.35, 0), (CX, -9.55, 0), [(0, R + 0.22), (0.12, R + 0.02), (0.95, 0.75), (1, 0.7)], 16)
    for k in range(16):
        th = TAU * k / 16
        pipe(p, "Detail", [cyl(th, Y0 - 0.42, R + 0.26), cyl(th, -9.58, 0.78)], 0.085, 6, 1)
        p.bolt(face(cyl(th, Y0 - 0.28, R + 0.42), Y, tang(th), radial(th)), 0, 0, 0, 0.12)
    spun(p, "Secondary", (CX, -9.5, 0), (CX, -10.0, 0), [(0, 0.55), (0.3, 0.55), (0.35, 0.9), (0.8, 0.85), (1, 0.25)], 16)
    for i in range(8):
        th = TAU * i / 8
        pipe(p, "Hardware", [cyl(th, -9.5, 0.6), cyl(th, -9.66, 0.6)], 0.12, 5, 1)
    # ---- the front end: a dark bulkhead with a ring of bolts
    spun(p, "Hardware", (CX, Y1 - 0.1, 0), (CX, Y1 + 0.5, 0), [(0, R - 0.05), (0.6, R - 0.25), (1, R - 0.7)], 40)
    boltring(p, (CX, Y1 + 0.42, 0), Z, X, R - 0.65, 16, 0.14)
    spun(p, "Primary", (CX, Y1 + 0.4, 0), (CX, Y1 + 0.95, 0), [(0, 1.2), (0.7, 1.05), (1, 0.85)], 24)
    # ---- the core: an auger along the axis, egg capsules of green light wound around it in a wire cage
    pipe(p, "Hardware", [(CX, Y0, 0), (CX, Y1, 0)], 0.32, 10, 1)

    def screw(q, ch, y0, y1, r0, r1, pitch, at, th=0.07):
        n = int((y1 - y0) / pitch * 20)
        rings = []
        for i in range(n + 1):
            a = TAU * i / 20
            y = y0 + (y1 - y0) * i / n
            c, s = math.cos(a), math.sin(a)
            rings.append([tuple(V3(at) + V3((c * r, y + dy, s * r))) for r, dy in ((r0, 0), (r1, 0), (r1, th), (r0, th))])
        q.loft(ch, F, rings)

    screw(p, "Secondary", Y0 + 0.2, Y1 - 0.1, 0.3, 0.72, 2.1, (CX, 0, 0))
    core = b.node("core", (CX, -3.86, 0), None, 0)
    spun(core, "Glow", (0, -3.4, 0), (0, 3.4, 0), [(0, 0.3), (0.12, 1.0), (0.3, 1.25), (0.5, 1.45), (0.7, 1.25), (0.88, 1.0), (1, 0.3)], 24)
    for i in range(46):
        a = i * 2.39
        y = -3.2 + i * 0.14
        o = V3((math.cos(a) * 1.4, y, math.sin(a) * 1.4))
        d = V3((math.cos(a + 1.3) * 0.2, 0.46, math.sin(a + 1.3) * 0.2))
        spun(core, "Glow", o - d * 0.5, o + d * 0.5, [(0, 0.04), (0.3, 0.2), (0.7, 0.2), (1, 0.04)], 8)
    for k in range(5):
        pipe(
            p, "Hardware", [cyl(TAU * k / 5 + 0.15 + j * 0.22, -7.3 + j * 0.72, 1.68 if 0 < j < 10 else 0.5) for j in range(11)], 0.07, 5, 3
        )
    for y in (-5.9, -2.9):
        tube(p, "Secondary", [(y - 0.1, 1.62), (y - 0.1, 1.8), (y + 0.1, 1.8), (y + 0.1, 1.62)], 30, Matrix.Translation((CX, 0, 0)))
        for k in range(4):
            pipe(p, "Secondary", [cyl(TAU * k / 4, y, 1.75), cyl(TAU * k / 4, y, R - 0.3)], 0.09, 5, 1)
    # ---- the grain: kernels heaped inside, spilling from the holes, lying in the trough below
    gm = p.mesh["Gold"]

    def kernel(at, s=0.17):
        M = Matrix.Translation(at) @ Matrix.Rotation(rr.uniform(0, TAU), 4, (rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.2, 1)))
        vs = [
            gm.verts.new(M @ V3(c))
            for c in ((s * 1.5, 0, 0), (-s * 1.5, 0, 0), (0, s * 0.8, 0), (0, -s * 0.8, 0), (0, 0, s * 0.65), (0, 0, -s * 0.65))
        ]
        for a in (0, 1):
            for i, j in ((2, 4), (4, 3), (3, 5), (5, 2)):
                gm.faces.new((vs[a], vs[i], vs[j]) if a == 0 else (vs[a], vs[j], vs[i]))

    def heap(c, rx, ry, h, n):
        c = V3(c)
        for i in range(n):
            a = rr.uniform(0, TAU)
            q = rr.random() ** 0.5
            z = h * (1 - q * q) * rr.uniform(0.72, 1.0)
            kernel(c + V3((math.cos(a) * rx * q, math.sin(a) * ry * q, z)), rr.uniform(0.12, 0.17))

    for y, h in ((-7.0, 0.6), (-5.6, 0.75), (-4.1, 0.9), (-2.7, 0.75), (-1.2, 0.6)):
        heap((CX, y, -2.0), 1.35, 1.0, h, 100)
    # the trough with its own auger, carrying the grain forward to the feed
    TX, TZ = CX + 0.55, -2.95
    for s in (1, -1):
        p.bent(
            "Secondary",
            [(TX + s * 0.95, -7.6, TZ + 0.25), (TX + s * 0.95, 1.9, TZ + 0.25)],
            [0.75, 0.75],
            0.16,
            V3((s * 0.45, 0, 0.9)),
            0.04,
        )
        pipe(p, "Detail", [(TX + s * 1.14, -7.7, TZ + 0.6), (TX + s * 1.14, 2.0, TZ + 0.6)], 0.12, 6, 1)
    p.bent("Hardware", [(TX, -7.6, TZ - 0.1), (TX, 1.9, TZ - 0.1)], [1.6, 1.6], 0.2, X, 0.04)
    for y in (-7.6, -4.9, -2.1, 0.7, 1.9):
        p.slab(
            "Primary",
            frame((TX, y + 0.15, TZ), X, Z),
            [(-1.3, 0.65), (-0.85, -0.3), (0.85, -0.3), (1.3, 0.65), (1.05, 0.65), (0.7, -0.05), (-0.7, -0.05), (-1.05, 0.65)],
            0.3,
            0.06,
        )
        for s in (1, -1):
            p.bolt(face((TX + s * 0.7, y - 0.15, TZ - 0.05), X, Z, (0, -1, 0)), 0, 0, 0, 0.12)
        if y < 1:
            pipe(p, "Hardware", [(TX, y, TZ - 0.1), (CX, y, -R + 0.2)], 0.2, 6, 1)
    for y, n, h in ((-6.3, 110, 0.65), (-4.7, 90, 0.5), (-3.2, 100, 0.6), (-0.6, 110, 0.65), (0.9, 70, 0.45)):
        heap((TX, y, TZ + 0.02), 0.75, 0.95, h, n)
    # a solid bed of grain under the kernels, so that the plain model keeps the yellow in its trough
    pipe(p, "Gold", [(TX, -7.3, TZ + 0.55), (TX, 1.4, TZ + 0.55)], 0.5, 8, 1)

    # a spill running out of the lower hole and the big side hole
    for t0, y0, n in ((-1.0, -5.6, 90), (0.05, -3.9, 90), (-0.45, -0.7, 40)):
        a, c = cyl(t0, y0, R - 0.2), V3((TX + 0.35, y0 + 0.3, TZ + 0.5))
        for i in range(n):
            u = rr.random()
            kernel(
                a.lerp(c, u) + V3((rr.gauss(0, 0.14) + 0.35 * math.sin(u * math.pi), rr.gauss(0, 0.3 * (0.4 + u)), rr.gauss(0, 0.1))),
                rr.uniform(0.11, 0.16),
            )
    spun(p, "Accent", (TX, 1.9, TZ + 0.1), (TX, 2.7, TZ + 0.1), [(0, 0.7), (0.2, 0.8), (0.8, 0.8), (1, 0.55)], 16)
    gauge(p, face((TX + 0.75, 2.3, TZ + 0.1), Y, Z, X), 0.45)
    # ---- the silo is squeezed to two thirds of its width and made a bit shorter
    K = 0.66

    def ry(y):
        return -4.2 + (y + 4.0) * 0.85

    for bm in p.mesh.values():
        for v in bm.verts:
            v.co = V3((CX + (v.co.x - CX) * K, ry(v.co.y), v.co.z * K))
    for bm in core.mesh.values():
        for v in bm.verts:
            v.co = V3((v.co.x * K, v.co.y * 0.85, v.co.z * K))
    # ---- the lug: a round bearing to the mech
    lug(p, (-3.58, -5.1, 0), (CX - R * K + 0.15, -5.1, 0), 1.45)
    for z in (0.8, -0.8):
        p.piston((-2.6, -3.3, z * 1.2), (CX - R * K * 0.8, -1.4, z), 0.2)

    # ---- a locust: head, saddle, ringed body, folded wing blades, jumping legs. Length 2.6 at size 1, nose at +y
    def locust(q, M, s=1.0, body="Detail", wing="Gold", leg="Secondary", spread=False, knee_z=0.82):
        P = lambda x, y, z: M @ (V3((x, y, z)) * s)
        q.loft(
            body,
            F,
            [
                [
                    tuple(P(x * w, y, z * h + dz))
                    for x, z in ((1, 0), (0.6, 0.8), (0, 1), (-0.6, 0.8), (-1, 0), (-0.6, -0.7), (0, -0.9), (0.6, -0.7))
                ]
                for y, w, h, dz in ((0.62, 0.17, 0.2, 0.02), (0.95, 0.25, 0.3, 0.02), (1.14, 0.2, 0.27, -0.03), (1.28, 0.07, 0.1, -0.1))
            ],
        )  # head
        q.loft(
            "Secondary",
            F,
            [
                [
                    tuple(P(x * w, y, z * h))
                    for x, z in ((1, -0.5), (0.95, 0.35), (0.45, 0.9), (0, 1.18), (-0.45, 0.9), (-0.95, 0.35), (-1, -0.5), (0, -0.35))
                ]
                for y, w, h in ((0.02, 0.24, 0.27), (0.12, 0.31, 0.35), (0.58, 0.26, 0.31), (0.66, 0.19, 0.22))
            ],
        )  # saddle
        for i, (y0, y1, w) in enumerate(((-0.35, 0.08, 0.23), (-0.68, -0.3, 0.2), (-0.98, -0.63, 0.15), (-1.24, -0.93, 0.09))):
            spun(q, "Hardware" if i % 2 else body, P(0, y1, -0.03), P(0, y0, -0.03), [(0, w * s * 0.85), (0.3, w * s), (1, w * s * 0.7)], 8)
        for x in (1, -1):
            e = P(x * 0.19, 0.99, 0.1)
            q.ball("Foam" if spread else "Glow", tuple(e), 0.12 * s, 8)
            o = [P(x * 0.2, 0.45, 0.26), P(x * 0.27, -0.2, 0.34), P(x * 0.2, -0.9, 0.3), P(x * 0.07, -1.55, 0.2)]
            if spread:
                for y0, reach, back, wide in ((0.45, 1.28, 0.6, 0.27), (0.05, 1.05, 1.0, 0.34)):
                    pts = [P(x * 0.2, y0, 0.3), P(x * reach * 0.55, y0 - back * 0.35, 0.66), P(x * reach, y0 - back, 0.78)]
                    q.bent(wing, pts, [wide * 0.55 * s, wide * s, 0.05 * s], 0.05 * s, M.to_3x3() @ V3((0, 1, 0)), 0.01)
                    pipe(
                        q,
                        leg,
                        [p_ + M.to_3x3() @ V3((0, wide * 0.5 * s * k, 0.02 * s)) for p_, k in zip(pts, (0.55, 0.9, 0.1))],
                        0.035 * s,
                        4,
                        1,
                    )
            else:
                q.bent(wing, o, [0.14 * s, 0.3 * s, 0.24 * s, 0.03 * s], 0.05 * s, M.to_3x3() @ V3((x * 0.65, 0, -0.75)), 0.01)
            knee = P(x * 0.62, -0.55, knee_z)
            pipe(q, leg, [P(x * 0.24, 0.08, -0.1), knee], lambda t: s * (0.15 - 0.08 * t), 5, 1)
            pipe(q, leg, [knee, P(x * 0.48, -1.25, -0.2)], 0.065 * s, 4, 1)
            pipe(q, leg, [P(x * 0.48, -1.25, -0.2), P(x * 0.56, -1.5, -0.24)], 0.055 * s, 4, 1)
            for y, dy in ((0.5, 0.28), (0.2, -0.1)):
                pipe(q, leg, [P(x * 0.2, y, -0.18), P(x * 0.46, y + dy * 0.5, -0.18), P(x * 0.5, y + dy, -0.42)], 0.038 * s, 4, 1)
            pipe(q, "Hardware", [P(x * 0.1, 1.18, 0.18), P(x * 0.3, 1.45, 0.45), P(x * 0.55, 1.45, 0.5)], 0.025 * s, 4, 3)

    def pose(at, fwd, up):
        f = V3(fwd).normalized()
        u = V3(up)
        u = (u - f * u.dot(f)).normalized()
        r = f.cross(u)
        M = Matrix((r, f, u)).transposed().to_4x4()
        M.translation = V3(at)
        return M

    # ---- the barrel: slim and ribbed, a crown of four mandibles at the mouth
    ax = Matrix.Translation((CX, 0, 0))
    tube(p, "Hardware", [(0.5, 0.3), (0.5, 0.72), (2.2, 0.68), (2.4, 0.45), (8.1, 0.38), (8.1, 0.24)], 24, ax)
    for k in range(13):
        y = 2.35 + k * 0.4
        r = 0.62 - 0.009 * k
        tube(
            p,
            "Detail" if k % 2 else "Secondary",
            [(y, 0.34), (y, r - 0.05), (y + 0.06, r), (y + 0.18, r), (y + 0.24, r - 0.05), (y + 0.24, 0.34)],
            24,
            ax,
        )
    for k in range(4):
        th = TAU * k / 4 + math.pi / 4
        pipe(p, "Secondary", [cyl(th, 2.2, 0.68), cyl(th, 7.8, 0.6)], 0.08, 5, 1)
    tube(p, "Accent", [(0.9, 0.7), (0.9, 0.95), (1.1, 1.05), (1.45, 0.95), (1.45, 0.7)], 24, ax)
    boltring(p, (CX, 1.48, 0), Z, X, 0.82, 8, 0.09)
    tube(p, "Secondary", [(7.75, 0.3), (7.75, 0.66), (7.95, 0.72), (8.25, 0.66), (8.25, 0.24)], 24, ax)
    for k in range(4):
        th = TAU * k / 4 + math.pi / 4
        p.horn("Detail", [cyl(th, 8.0, 0.6), cyl(th, 8.65, 0.74), cyl(th, 9.0, 0.22)], [0.19, 0.15, 0.02], 6)
    spun(p, "Glow", (CX, 8.22, 0), (CX, 8.35, 0), [(0, 0.26), (1, 0.22)], 12)
    # ---- the darts: three big locusts loaded point first beside and under the barrel, each on a rail with a clip
    DARTS = [
        ((CX + 1.85, 4.4, 0.35), (1, 0, 0), (0, 0, 1)),
        ((CX + 0.85, 4.0, -2.15), (0.35, 0, -1), (0.35, 0, -0.93)),
        ((CX - 1.9, 4.2, -0.4), (-1, 0, -0.2), (-0.3, 0, 1)),
    ]
    for k, (at, out, up) in enumerate(DARTS):
        at = V3(at)
        out = V3(out).normalized()
        locust(p, pose(at, Y, up), 1.95, "Accent", "Gold", "Secondary", False, 0.4)
        u = V3(up)
        u = u.normalized()
        for y in (3.0, 4.5):
            a0 = V3((CX, y, 0)) + (V3((at.x - CX, 0, at.z))).normalized() * 0.55
            c = V3((at.x, y, at.z)) - u * 0.5
            pipe(p, "Secondary", [a0, c], 0.12, 6, 1)
            p.slab("Accent", face(c, Y, u.cross(Y), u), box(-0.2, -0.32, 0.2, 0.32, 0.1), 0.16, 0.04)
        pipe(p, "Hardware", [V3((at.x, 2.5, at.z)) - u * 0.52, V3((at.x, 5.0, at.z)) - u * 0.52], 0.09, 6, 1)
    # ---- the head: the compound eye on a jointed stalk, out in front above the muzzle
    EX, EY, EZ = CX, 8.15, 2.45
    NECK = V3((CX, 6.5, 2.4))
    stalk = [V3((CX, 0.2, 1.3)), V3((CX, 1.5, 2.3)), V3((CX, 3.6, 2.65)), NECK]
    pipe(p, "Secondary", stalk, 0.24, 8, 6)
    for at_, d_ in ((V3((CX, 1.5, 2.3)), (0, 1.0, 0.6)), (V3((CX, 3.6, 2.66)), (0, 1, 0)), (V3((CX, 5.4, 2.52)), (0, 1, -0.1))):
        d_ = V3(d_).normalized()
        spun(p, "Accent", at_ - d_ * 0.22, at_ + d_ * 0.22, [(0, 0.26), (0.2, 0.38), (0.8, 0.38), (1, 0.26)], 14)
    braid(p, [(CX + 0.45, 0.2, 1.1), (CX + 0.5, 1.6, 2.65), (CX + 0.42, 3.8, 3.0), (CX + 0.35, 6.3, 2.6)], 0.08, "Accent", "Hardware")
    for y0_, z0_, y1_, z1_ in ((2.3, 0.62, 3.6, 2.5), (7.75, 0.66, 6.2, 2.25)):
        pipe(p, "Hardware", [(CX, y0_, z0_), (CX, y1_, z1_)], 0.11, 6, 1)
        p.ball("Gold", (CX, y0_, z0_), 0.18, 8)
    e = b.node("eye", tuple(NECK), None, 0.02)
    h = b.node("headbits", (0, 0, 0), None, 0.02) if False else e
    ES = 0.92
    OFF = V3((0, EY - NECK.y, 0))
    start = {ch: len(bm.verts) for ch, bm in e.mesh.items()}
    spun(e, "Hardware", (0, -0.8, 0), (0, -0.2, 0), [(0, 0.45), (0.6, 0.95), (1, 1.05)], 24)
    tube(e, "Detail", [(-0.3, 0.9), (-0.3, 1.15), (-0.12, 1.3), (0.16, 1.3), (0.3, 1.16), (0.3, 1.0), (0.0, 0.95)], 36)
    tube(e, "Accent", [(-0.55, 0.8), (-0.55, 1.12), (-0.34, 1.18), (-0.34, 0.8)], 36)
    for i in range(10):
        a = TAU * i / 10
        e.bolt(face((math.cos(a) * 1.14, 0.27, math.sin(a) * 1.14), X, Z, (0, 1, 0)), 0, 0, 0, 0.1)
    spun(e, "Hardware", (0, -0.1, 0), (0, 0.86, 0), [(0, 1.0), (0.35, 0.93), (0.7, 0.68), (0.92, 0.35), (1, 0.05)], 24)

    def facet(d, r):
        d = V3(d).normalized()
        c = V3((0, -0.12, 0)) + d * 1.03
        spun(e, "Foam", c - d * 0.08, c + d * 0.05, [(0, r), (0.7, r * 0.94), (1, r * 0.55)], 6)

    facet((0, 1, 0), 0.13)
    for k in range(1, 6):
        th = k * 0.235
        n = max(6, int(TAU * math.sin(th) * 1.03 / 0.262))
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n
            facet((math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)), 0.13)
    for ch, bm in e.mesh.items():
        bm.verts.ensure_lookup_table()
        for v in bm.verts:
            v.co = v.co * ES + OFF
    # neck joint and the two feelers, which turn with the head
    spun(e, "Accent", (0, -0.2, 0), (0, 0.95, 0), [(0, 0.28), (0.3, 0.42), (0.7, 0.38), (1, 0.5)], 16)
    tips = []
    for s_ in (1, -1):
        pts = [
            OFF + V3((s_ * 0.5, -0.2, 0.65)),
            OFF + V3((s_ * 1.0, 0.2, 1.35)),
            OFF + V3((s_ * 1.7, 0.9, 1.55)),
            OFF + V3((s_ * 2.35, 1.6, 1.25)),
        ]
        P_ = pipe(e, "Hardware", pts, lambda t: 0.14 - 0.08 * t, 7, 8)
        for k in range(3, len(P_) - 1, 4):
            d = (P_[k + 1] - P_[k]).normalized()
            spun(e, "Accent", P_[k], P_[k] + d * 0.13, [(0, 0.17 - 0.09 * k / len(P_)), (1, 0.15 - 0.09 * k / len(P_))], 7)
        e.ball("Foam", tuple(P_[-1]), 0.17, 8)
        tips.append(list(NECK + P_[-1]))
    b.spots["eye"] = [EX, EY, EZ]
    b.spots["off"] = list(OFF)
    b.spots["tips"] = tips
    # ---- what circles the silo: three big locusts with their wings spread, wide of the body, as its rear vanes
    o = b.node("orbit", (CX, 0, 0), None, 0)
    for th, y in ((0.0, -7.2), (2.2, -7.2), (4.08, -7.2)):
        at = V3((math.cos(th) * 2.3, y, math.sin(th) * 2.3))
        locust(o, pose(at, V3((0, 1, 0)) + tang(th) * 0.25, radial(th)), 1.65, "Accent", "Gold", "Secondary", True, 0.42)
    b.shine = dict(
        Primary=(0.6, 0.46),
        Secondary=(0.55, 0.46),
        Accent=(0.3, 0.4),
        Hardware=(0.5, 0.45),
        Detail=(0.7, 0.4),
        Gold=(0.45, 0.36),
        Copper=(0.6, 0.5),
    )
    b.round = (0, 2)
    return b
