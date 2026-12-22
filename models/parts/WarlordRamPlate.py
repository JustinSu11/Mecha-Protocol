"""Warlord ram plate, "Skullcracker", Elephant Guard. The brow armor of a war elephant around a forged boss that has hit so often that its cracks never cool. The front is +y"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#7a1a12",
    Secondary="#4d4a4c",
    Accent="#c08a35",
    Hardware="#141416",
    Detail="#a9a6a4",
    Gold="#e0ab3c",
    Ivory="#eadfc4",
    Copper="#c26a38",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#ff7a4c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def heat(point, _facing):
    """The cracks are almost white at the spot that hits, and orange far away from it."""
    hot = max(0, 1 - (point - Vector((1.32, 3.31, 0.85))).length / 5.5) ** 1.3
    return (0.85 + 0.15 * hot, 0.7 + 0.3 * hot, 0.6 + 0.4 * hot)


SHADES = {"Glow": heat}


def build():
    b = Remake("WarlordRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    from mathutils import noise

    AX, AZ, AY = 4.7, 4.1, 4.6  # the boss: half an egg that stands on the plane y = Y0
    Y0 = -1.0
    E = lambda a, r, y=0: Vector((math.cos(a) * r[0], y, math.sin(a) * r[1]))
    # the boss: broken into pieces along real cracks. Each piece is a cell of the dome, a little apart, with the heat behind it
    rr = random.Random(21)
    HIT = Vector((0.30, 1, 0.22)).normalized()
    hu = HIT.cross(Vector(Z)).normalized()
    hv = hu.cross(HIT)
    seeds = [HIT]
    for m, ang, jr, ja in (
        (5, 0.27, 0.05, 0.30),
        (8, 0.66, 0.11, 0.26),
        (11, 1.12, 0.13, 0.2),
        (11, 1.62, 0.10, 0.14),
    ):  # cracks run out from the place of the hit, as in struck glass
        o = rr.random() * 6
        for i in range(m):
            an = o + TAU * (i + rr.uniform(-ja, ja)) / m
            q_ = ang + rr.uniform(-jr, jr)
            d = HIT * math.cos(q_) + (hu * math.cos(an) + hv * math.sin(an)) * math.sin(q_)
            if d.y > -0.12:
                seeds.append(d)

    def dome(bm):
        for v in bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)["verts"]:
            d = v.co.normalized()
            k = (
                (abs(d.x) ** 3 + abs(d.y) ** 3 + abs(d.z) ** 3) ** (-1 / 3) * 0.94
                + 0.055 * (abs(math.cos(6 * math.atan2(d.z, d.x))) - 0.5) * min(1, max(0, (0.93 - d.y) * 4))
                + 0.03 * noise.noise(d * 3.1)
                + 0.02 * noise.noise(d * 7)
            )
            for c, w, deep in ((Vector((0.25, 0.9, 0.3)).normalized(), 0.33, 0.06), (Vector((-0.4, 0.85, -0.2)).normalized(), 0.26, 0.05)):
                k -= deep * max(0, 1 - ((d - c).length / w) ** 2)  # dents of old hits
            v.co = Vector((d.x * AX * k, d.y * AY * k, d.z * AZ * k))

    for i, s in enumerate(seeds):
        if i == 0:
            continue  # the piece that was hit has broken out
        planes = [(Vector((0, 0.05, 0)), Vector((0, -1, 0)))]
        for j, o in enumerate(seeds):
            if j == i:
                continue
            n = o - s
            m = (o + s) / 2
            hot = max(0, 1 - (m.normalized() - HIT).length / 1.2)
            gap = 0.022 + 0.085 * hot * (0.3 + 1.2 * rr.random())
            nn = Vector((n.x / AX, n.y / AY, n.z / AZ)).normalized()
            planes.append((Vector((m.x * AX, m.y * AY, m.z * AZ)) - nn * gap, nn))
        nd = b.node(f"cell{i}", (0, Y0, 0), None, 0.05)
        ok = shard(nd, "Secondary", dome, planes)
    b.spots["cells"] = [list(s) for s in seeds]
    b.spots["hit"] = [HIT.x * AX, HIT.y * AY + Y0, HIT.z * AZ]
    h = b.node("heat", (0, Y0, 0))
    bm = h.mesh["Glow"]
    for v in bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)["verts"]:
        d = v.co.normalized()
        k = (abs(d.x) ** 3 + abs(d.y) ** 3 + abs(d.z) ** 3) ** (-1 / 3) * 0.94 * 0.90
        v.co = Vector((d.x * AX * k, max(d.y, 0) * AY * k, d.z * AZ * k))
    # a heavy bronze collar around the boss, bolted, and the buffer ring behind it that takes the blow
    ell = lambda q, ch, prof, n=72: q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n) * (AX + r), y, math.sin(TAU * i / n) * (AZ + r)) for i in range(n)] for y, r in prof + prof[:1]],
        False,
    )
    ell(p, "Accent", [(-1.4, 0.0), (-1.4, 0.75), (-1.0, 1.0), (0.1, 0.95), (0.45, 0.7), (0.5, 0.35), (0.2, 0.12)])
    ell(p, "Hardware", [(-2.6, -0.6), (-2.6, 1.3), (-2.3, 1.5), (-1.3, 1.4), (-1.1, 1.0), (-1.1, -0.6)])
    # the collar: sixteen heavy studs, and a rope of brass around the boss
    for i in range(16):
        a = TAU * i / 16
        c = E(a, (AX + 0.74, AZ + 0.74), 0.05)
        spun(p, "Hardware", c, c + yv(0.38), [(0, 0.52), (1, 0.46)], 8)
        spun(p, "Gold", c + yv(0.3), c + yv(0.85), [(0, 0.40), (0.5, 0.34), (1, 0.10)], 4)
    pipe(
        p, "Gold", [E(TAU * i / 60, (AX + 0.20, AZ + 0.20), 0.52) for i in range(61)], lambda t: 0.15 + 0.05 * math.sin(t * TAU * 60), 8, 3
    )
    # mail: two rows of black iron rings between the lotus and the scales
    for j in (0, 1):
        pipe(
            p,
            "Hardware",
            [E(TAU * i / 60, (AX + 1.75 + j * 0.42, AZ + 1.75 + j * 0.38), -0.25 - j * 0.1) for i in range(61)],
            lambda t: 0.24 + 0.09 * math.sin(t * TAU * 48),
            8,
            2,
        )
    # the armor itself: rows of pointed scales that overlap outwards over a domed back. Two rows are red lacquer, the others bare steel with gold rims
    H = lambda x, z: 0.55 - 3.1 * ((x / 12.2) ** 2 + 0.62 * (z / 8) ** 2) ** 1.25

    def row(n, rx_, rz_, w, h, ch, rim, lift, seed):
        d = random.Random(seed)
        for i in range(n):
            a = TAU * (i + 0.5 * (seed % 2)) / n
            a += 0.16 * math.sin(2 * a)
            x, z = rx_ * math.cos(a), rz_ * math.sin(a)
            nr = Vector((math.cos(a) / rx_, 0, math.sin(a) / rz_)).normalized()
            y = H(x, z) + lift
            if abs(z) < 2.0 and 7.3 < abs(x) < 10.8:
                continue  # room for the tusks
            x1, z1 = x + nr.x * h, z + nr.z * h
            k = min(1, 7.95 / max(0.01, abs(z1)), 12.1 / max(0.01, abs(x1)))
            hh = h * (1 - (1 - k) * 3.2) if k < 1 else h
            if hh < 0.8:
                continue
            o = Vector((x, y, z))
            tip = Vector((x + nr.x * h, H(x1, z1) + lift - 0.10, z + nr.z * h))
            dn = (tip - o).normalized()
            u = Vector((-nr.z, 0, nr.x))
            f = face(o, u, dn, dn.cross(u) if dn.cross(u).y > 0 else u.cross(dn))
            q = b.node(f"s{seed}_{i}") if False else p
            o_ = [
                (-w * 0.5, 0),
                (w * 0.5, 0),
                (w * 0.5, hh * 0.80),
                (w * 0.30, hh * 0.90),
                (0, hh),
                (-w * 0.30, hh * 0.90),
                (-w * 0.5, hh * 0.80),
            ]
            q.slab(rim, f @ Matrix.Translation((0, 0, -0.06)), [(x_ * 1.0, y_ * 1.07) for x_, y_ in o_], 0.2, 0.04)
            q.slab(ch, f, [(x_ * 0.93, y_) for x_, y_ in o_], 0.30, 0.09)
            if hh > 1.3:
                q.rivet(f, -w * 0.3, hh * 0.62, 0.30, 0.13)
                q.rivet(f, w * 0.3, hh * 0.62, 0.30, 0.13)
                if ch == "Primary":
                    q.slab("Gold", f @ Matrix.Translation((0, hh * 0.60, 0.28)), [(-0.28, 0), (0, -0.38), (0.28, 0), (0, 0.38)], 0.16, 0.05)

    row(26, 10.5, 6.6, 2.75, 1.9, "Secondary", "Accent", -0.22, 4)
    row(24, 9.0, 6.2, 2.62, 2.05, "Secondary", "Accent", 0.02, 3)
    row(22, 7.5, 5.75, 2.45, 2.05, "Primary", "Gold", 0.26, 2)
    row(20, 6.2, 5.35, 2.25, 1.9, "Secondary", "Accent", 0.48, 1)
    # the glow under the scales: heat that runs outwards from the boss and shows in the gaps
    u_ = b.node("under", (0, 0, 0), None, 0)
    rings = []
    for k in range(9):
        q_ = 0.42 + 0.40 * k / 8
        rings.append(
            [
                (
                    math.cos(TAU * i / 56) * 12.0 * q_,
                    H(math.cos(TAU * i / 56) * 12.0 * q_, math.sin(TAU * i / 56) * 7.7 * q_) - 0.10 - 0.1 * k / 8,
                    math.sin(TAU * i / 56) * 7.7 * q_,
                )
                for i in range(56)
            ]
        )
    u_.loft("Glow", FLAT, rings + [[(x, y - 0.3, z) for x, y, z in r_] for r_ in reversed(rings)], False)
    # behind: a black frame with ribs, and four short buffers against the mech
    out = [(-8.6, -6.2), (8.6, -6.2), (11.4, -3.6), (11.4, 3.6), (8.6, 6.2), (-8.6, 6.2), (-11.4, 3.6), (-11.4, -3.6)]
    p.slab("Hardware", frame((0, -2.3, 0), X, Z), out, 0.8, 0.2)  # grows toward -y
    for x in (-7.8, -3.9, 3.9, 7.8):
        p.slab("Hardware", frame((x - 0.3, -2.0, 0), Y, Z), [(-1.4, -5.6), (0.9, -5.0), (0.9, 5.0), (-1.4, 5.6)], 0.6, 0.1)
    for x in (6.4, -6.4):
        for z in (3.6, -3.6):
            spun(p, "Hardware", (x, -4.0, z), (x, -2.6, z), [(0, 1.35), (0.12, 1.5), (0.4, 1.5), (0.45, 1.05), (1, 1.05)], 24)
            spun(p, "Accent", (x, -3.35, z), (x, -3.0, z), ring(0.9, 1.28, 0.35, 0.08), 24)
    p.slab("Hardware", frame((0, -3.0, 0), X, Z), box(-5, -4.4, 5, 4.4, 1.4), 1.0, 0.2)
    # the tusks: two blunt steel prongs that hit first, each in a riveted socket. The same seen from above and below
    p.slab("Hardware", frame((-11.4, -1.9, 0), X, Z), box(0, -2.9, 22.8, 2.9, 0.5), 0.9, 0.2) if False else None
    for s in (1, -1):
        p.slab("Hardware", face((s * 9.2, -2.2, 0), X, Z, Y), box(-2.6, -2.7, 2.6, 2.7, 0.7), 1.3, 0.3)
        tk = b.node("tusk" + ("R" if s > 0 else "L"), (0, 0, 0), None, 0.05)
        c = Vector((s * 9.0, 0, 0))
        spun(tk, "Hardware", c + yv(-2.4), c + yv(1.0), [(0, 2.0), (0.7, 2.15), (0.9, 2.1), (1, 1.8)], 32)
        spun(tk, "Gold", c + yv(0.2), c + yv(1.15), [(0, 1.75), (0, 2.3), (0.35, 2.42), (0.7, 2.3), (1, 2.0), (1, 1.6), (0, 1.75)], 32)
        for i in range(10):
            a = TAU * i / 10
            tk.rivet(frame(c + Vector((math.cos(a) * 2.02, 0.82, math.sin(a) * 2.02)), Z, X), 0, 0, 0, 0.15)
        spun(tk, "Ivory", c + yv(0.6), c + yv(5.0), [(0, 1.62), (0.3, 1.58), (0.6, 1.42), (0.85, 1.2), (1, 1.02)], 32)
        for y in (1.75, 2.15, 2.55):
            tube(tk, "Copper", [(y, 1.4), (y, 1.66), (y + 0.07, 1.7), (y + 0.16, 1.66), (y + 0.16, 1.4)], 32, Matrix.Translation(c))
        for i in range(7):
            a = TAU * i / 7
            e = Vector((math.cos(a), 0, math.sin(a)))
            scale(
                tk,
                "Gold",
                face(c + e * 1.50 + yv(2.85), Vector((-math.sin(a), 0, math.cos(a))), (yv(1) - e * 0.17).normalized(), e),
                0.85,
                1.15,
                0.12,
                None,
                False,
            )
        spun(
            tk,
            "Detail",
            c + yv(4.45),
            c + yv(5.75),
            [(0, 1.0), (0, 1.34), (0.15, 1.40), (0.42, 1.32), (0.45, 1.12), (0.85, 0.98), (1, 0.78)],
            8,
        )
        tube(tk, "Gold", [(4.35, 1.1), (4.35, 1.36), (4.6, 1.38), (4.6, 1.1)], 32, Matrix.Translation(c))
    for n_, q_, _, _ in b.nodes:  # the tusks stay short, so they look right on top of a mech too
        if n_.startswith("tusk"):
            for bm in q_.mesh.values():
                for v in bm.verts:
                    v.co.y = v.co.y if v.co.y < 1.2 else 1.2 + (v.co.y - 1.2) * 0.74
    b.shine = dict(
        Primary=(0.35, 0.38),
        Secondary=(0.85, 0.36),
        Accent=(0.9, 0.32),
        Detail=(0.9, 0.28),
        Gold=(0.95, 0.24),
        Ivory=(0.05, 0.42),
        Copper=(0.95, 0.32),
        Hardware=(0.6, 0.5),
    )
    chips(p, 40, 3, "Primary", 0.7)
    return b
