"""Cataclysm EMP, "Solar Flare", Firestorm. A small sun held by the magnets of a fusion reactor. When the magnets let go, the flare is the pulse. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#8c1531",
    Secondary="#8d8894",
    Accent="#d98a3a",
    Hardware="#141317",
    Detail="#c0bcc4",
    Rock="#2b2327",
    Gold="#eab040",
    Copper="#e07a3c",
    Ivory="#d9d2cc",
)
MESHES = {
    "Secondary.HaloA": [("tile*", ("Primary", "Secondary", "Hardware", "Copper"))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory", "Detail"))],
    "Accent": [("*", ("Accent", "Gold", "Copper"))],
    "Hardware": [("*", ("Hardware", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#ffbc38"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def fire(point, _facing):
    """The face of the sun: pale clouds with darker red lanes and a few dark spots. Everything else glows evenly."""
    if point.length > 3.2:
        return 1.0
    cloud = 0.5 + 0.5 * noise.noise(point * 0.95 + noise.noise_vector(point * 0.6) * 1.3)
    cloud = 0.65 * cloud + 0.35 * (0.5 + 0.5 * noise.noise(point * 2.6))
    hot = min(1, max(0, (cloud - 0.34) / 0.3))
    color = (0.72 + 0.28 * hot, 0.3 + 0.7 * hot, 0.3 + 0.7 * hot)
    # Sunspots: a few dark patches with a soft rim.
    spot = min(1, max(0, (noise.noise(point * 0.65 + Vector((7.3, 2.1, 4.4))) - 0.14) / 0.12))
    return tuple(c + (dark - c) * spot for c, dark in zip(color, (0.09, 0.02, 0.05)))


SHADES = {"Glow": fire}


def build():
    b = Remake("CataclysmEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    zt = lambda q, ch, prof, n=56, z0=0: q.loft(
        ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z + z0) for i in range(n)] for z, r in prof + prof[:1]], False
    )
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    # the sun
    NM = 7
    s = b.node("sun", (0, 0, 0), None, 0)
    bmesh.ops.create_icosphere(s.mesh["Glow"], subdivisions=5, radius=2.8)
    # eight D-shaped magnets stand around it, as in a tokamak: a steel case with a copper winding in its groove. One has been burnt through
    from kit.kit import _curve

    def dline(
        k=1.0, d=0
    ):  # the D: a straight inner leg that is left out here, because the sun hangs where a reactor has its middle column. So it is a deep C, open to the middle
        pts = [(1.75, 5.15), (3.3, 5.35), (4.95, 4.55), (6.0, 2.5), (6.3, 0), (6.0, -2.5), (4.95, -4.55), (3.3, -5.35), (1.75, -5.15)]
        return [Vector((r + d, 0, z * (1 + d / 6))) for r, z in pts]

    def rib(q, ch, a, d0, d1, w, k0=0, k1=1, cc=0.12, taper=0.8):
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        C = curve(dline(), 24)
        m = len(C)
        i0, i1 = round(k0 * (m - 1)), max(round(k0 * (m - 1)) + 1, round(k1 * (m - 1)))
        rings = []
        st_ = max(1, (i1 - i0) // max(1, int((k1 - k0) * 46)))
        idx = list(range(i0, i1, st_)) + [i1]
        for i in idx:
            c = C[i]
            tn = (C[min(i + 1, m - 1)] - C[max(i - 1, 0)]).normalized()
            no = Vector((-tn.z, 0, tn.x))
            no = no if no.dot(Vector((c.x - 1.5, 0, c.z))) > 0 else -no
            ww = w * (taper if i in (i0, i1) else 1)
            sh = [
                (-ww, d0 + cc),
                (-ww, d1 - cc),
                (-ww + cc, d1),
                (ww - cc, d1),
                (ww, d1 - cc),
                (ww, d0 + cc),
                (ww - cc, d0),
                (-ww + cc, d0),
            ]
            rings.append([tuple(e * (c.x + no.x * v) + Vector((0, 0, c.z + no.z * v)) + t * u) for u, v in sh])
        q.loft(ch, FLAT, rings)

    for i in range(NM):
        a = TAU * i / NM + TAU / NM / 2
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        if i == 2:  # burnt through: the case is open and the bare winding hangs in the gap
            for k0, k1 in ((0, 0.36), (0.66, 1)):
                rib(p, "Hardware", a, -0.5, 0.30, 0.52, k0, k1)
                rib(p, "Primary", a, 0.16, 0.62, 0.66, k0 + (0.02 if k0 == 0 else 0.03), k1 - (0.03 if k0 == 0 else 0.02))
            for u in (-0.28, 0, 0.28):
                rib(p, "Accent", a + u * 0.05, -0.2 + abs(u) * 0.5, 0.1 + abs(u) * 0.5, 0.10, 0.30, 0.72, 0.04)
        else:
            rib(p, "Hardware", a, -0.5, 0.30, 0.52)
            for k0, k1 in ((0.02, 0.26), (0.36, 0.64), (0.74, 0.98)):
                rib(p, "Primary", a, 0.16, 0.66, 0.68, k0, k1)
                rib(p, "Gold", a, 0.10, 0.74, 0.73, k0 + 0.012, k0 + 0.03, 0.1, 1)
                rib(p, "Gold", a, 0.10, 0.74, 0.73, k1 - 0.03, k1 - 0.012, 0.1, 1)
                C = curve(dline(), 6)
                k = (k0 + k1) / 2
                i_ = int(k * (len(C) - 1))
                c = C[i_]
                tn = (C[i_ + 1] - C[i_ - 1]).normalized()
                no = Vector((-tn.z, 0, tn.x))
                no = no if no.dot(Vector((c.x - 1.5, 0, c.z))) > 0 else -no
                w3 = lambda v: e * v.x + Vector((0, 0, v.z))
                f = face(w3(c + no * 0.62), t, w3(tn), w3(no))
                p.slab("Hardware", f, box(-0.38, -0.85, 0.38, 0.85, 0.15), 0.2, 0.05)
                [
                    p.slab("Detail", f @ Matrix.Translation((0, y, 0.12)), box(-0.28, -0.06, 0.28, 0.06), 0.16, 0.02)
                    for y in (-0.55, -0.27, 0, 0.27, 0.55)
                ]
            for k0 in (0.27, 0.65):  # the bare winding shows between the shells, turn by turn
                for j in range(6):
                    rib(p, "Copper", a, -0.42, 0.52, 0.60, k0 + j * 0.0148, k0 + j * 0.0148 + 0.0112, 0.1, 1)
        for u in (-0.27, 0.27):
            rib(p, "Accent", a + u / 6.2, -0.72, -0.38, 0.17, 0.02 if i != 2 or True else 0, 0.33 if i == 2 else 0.98, 0.05)
        if i != 2:
            for k in (0.31, 0.69):
                C = curve(dline(), 6)
                c = C[int(k * (len(C) - 1))]
                for u in (0.44, -0.44):
                    p.bolt(face(e * (c.x + 0.28) + Vector((0, 0, c.z * 1.03)) + t * u, t, Vector(Z), e), 0, 0, 0, 0.2)
    # two rings tie the magnets together above and below the middle, with a saddle at each one
    for z in (2.95, -2.95):
        zt(p, "Hardware", [(z - 0.42, 5.7), (z - 0.42, 6.35), (z - 0.28, 6.5), (z + 0.28, 6.5), (z + 0.42, 6.35), (z + 0.42, 5.7)])
        zt(p, "Accent", [(z - 0.1, 6.4), (z - 0.1, 6.62), (z + 0.1, 6.62), (z + 0.1, 6.4)])
        for i in range(NM):
            e, t = P2(TAU * i / NM + TAU / NM / 2, 1), P2(TAU * i / NM + TAU / NM / 2 + math.pi / 2, 1)
            p.slab("Secondary", face(e * 6.1 + Vector((0, 0, z)), t, Vector(Z), e), box(-0.9, -0.65, 0.9, 0.65, 0.25), 0.72, 0.12)
            p.bolt(face(e * 6.82 + Vector((0, 0, z)), t, Vector(Z), e), 0.5, 0, 0, 0.2)
            p.bolt(face(e * 6.82 + Vector((0, 0, z)), t, Vector(Z), e), -0.5, 0, 0, 0.2)
    # a pole at both ends that the field comes out of. The lower one stands on the mech, the upper one is the same, so it works on any side
    for s_ in (1, -1):
        m = lambda prof: [(z * s_, r) for z, r in prof]
        zt(p, "Hardware", m([(4.4, 0.2), (4.4, 1.6), (4.9, 2.35), (5.9, 2.5), (6.3, 2.2), (6.3, 0.2)]))
        zt(p, "Accent", m([(4.15, 0.5), (4.15, 1.15), (4.45, 1.45), (4.6, 1.2), (4.6, 0.5)]), 40)
        zt(p, "Primary", m([(5.6, 1.2), (5.6, 2.9), (5.9, 3.2), (6.5, 3.1), (6.75, 2.7), (6.75, 1.2)]), 8)
        for j in range(3):
            zt(p, "Accent", m([(4.95 + 0.24 * j, 2.3), (4.95 + 0.24 * j, 2.62), (5.10 + 0.24 * j, 2.62), (5.10 + 0.24 * j, 2.3)]), 40)
        spun(p, "Hardware", (0, 0, s_ * 3.2), (0, 0, s_ * 4.5), [(0, 0.12), (0.35, 0.3), (0.7, 0.75), (1, 1.1)], 24)
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.5), [(0, 4.0), (0.3, 4.3), (1, 4.0)], 8)
    spun(p, "Hardware", (0, 0, -6.55), (0, 0, -5.9), [(0, 3.4), (1, 3.0)], 24)
    for i in range(NM):
        p.bolt(frame(P2(TAU * i / 8, 3.6, -6.55), X, Y), 0, 0, 0, 0.24)
    for a in (0.4, 3.5):
        p.hose(
            [
                P2(a, 2.4, 5.5 * (1 if a < 1 else -1)),
                P2(a, 4.4, 5.9 * (1 if a < 1 else -1)),
                P2(a + 0.05, 5.9, 4.8 * (1 if a < 1 else -1)),
                P2(a + 0.1, 6.4, 3.2 * (1 if a < 1 else -1)),
            ],
            0.24,
            "Hardware",
        )
    # cooling lines run along both flanks of each magnet, and a lamp sits on every saddle
    C = curve(dline(0.0, 0.0), 4)
    for i in range(NM):
        a = TAU * i / NM + TAU / NM / 2
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        if i == 2:
            continue
        for u, ch in ((0.74, "Detail"), (-0.74, "Gold")):
            pipe(p, ch, [e * (c.x * 1.0 + 0.02) + Vector((0, 0, c.z)) + t * u for c in C[3:-3]], 0.11, 7, 1)
        for z in (2.95, -2.95):
            spun(
                b.node("lamps") if not any(n_[0] == "lamps" for n_ in b.nodes) else [n_[1] for n_ in b.nodes if n_[0] == "lamps"][0],
                "Glow",
                e * 6.8 + Vector((0, 0, z)),
                e * 6.98 + Vector((0, 0, z)),
                [(0, 0.2), (0.6, 0.2), (1, 0.1)],
                12,
            )
    # ceramic tiles line the inside of the two rings, some are gone
    d = random.Random(8)
    for z in (2.95, -2.95):
        for i in range(26):
            if d.random() < 0.2:
                continue
            a = TAU * i / 26
            e, t = P2(a, 1), P2(a + math.pi / 2, 1)
            p.slab(
                "Ivory" if d.random() < 0.7 else "Secondary",
                face(e * 5.72 + Vector((0, 0, z)), t, Vector(Z), -e),
                box(-0.58, -0.5, 0.58, 0.5, 0.12),
                0.22,
                0.05,
            )
        for i in range(NM * 4):
            a = TAU * i / NM / 4
            e = P2(a, 1)
            p.rivet(face(e * 6.5 + Vector((0, 0, z + 0.26)), P2(a + math.pi / 2, 1), Vector(Z), e), 0, 0, 0, 0.1)
            p.rivet(face(e * 6.5 + Vector((0, 0, z - 0.26)), P2(a + math.pi / 2, 1), Vector(Z), e), 0, 0, 0, 0.1)
    b.shine = dict(
        Primary=(0.45, 0.3),
        Secondary=(0.8, 0.35),
        Accent=(0.9, 0.3),
        Detail=(0.9, 0.25),
        Gold=(0.95, 0.24),
        Copper=(0.95, 0.26),
        Ivory=(0.05, 0.55),
    )
    # loose: scorched tiles of the inner wall that the field keeps in the air
    rr = random.Random(5)
    N = 11
    for i in range(N):
        # They hang in front of the four edges of the block, where there is room, and circle from there.
        a = math.pi / 4 + math.pi / 2 * (i % 4) + rr.uniform(-0.14, 0.14)
        r = 7.3 + 0.5 * rr.random()
        high = -4.6 + 9.2 * i / (N - 1)
        q = b.node(f"tile{i}", (math.cos(a) * r, math.sin(a) * r, high), (rr.uniform(0.9, 2.2), rr.uniform(-0.5, 0.5), a + math.pi / 2), 0.05)
        w = rr.uniform(0.5, 0.95)
        h = rr.uniform(0.5, 1.0)
        o = [(-w, -h), (w * 0.8, -h), (w, -h * 0.5), (w * 0.9, h), (-w * 0.4, h * rr.uniform(0.7, 1.1)), (-w, h * 0.4)]
        q.slab("Primary" if i % 3 else "Secondary", frame((0, 0, -0.12), X, Y), o, 0.34, 0.08)
        q.slab("Hardware", frame((0, 0, -0.3), X, Y), [(x * 0.8, y * 0.8) for x, y in o], 0.22, 0.05)
        q.slab("Copper", frame((0, 0, -0.16), X, Y), [(x * 1.07, y * 1.07) for x, y in o], 0.10, 0.02)
    b.spots["tiles"] = N
    chips(p, 9, 3, "Primary", 0.8)
    return b
