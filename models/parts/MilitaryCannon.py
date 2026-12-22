"""Military cannon, "Longbow". The recoil of a shot draws two steel bows, and they push the barrel back. The mech is at -x, the muzzle at +y"""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#5a6b3a",
    Secondary="#8d7f56",
    Accent="#e8761a",
    Hardware="#17191b",
    Detail="#b9bdbe",
    Copper="#d8a044",
    Red="#c4261d",
    Gold="#eebc22",
    Ivory="#e6e2d2",
)
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Primary.Slide": [("gun", ("Primary",)), ("cyl*", ("Primary",))],
    "Detail.Slide": [("gun", None), ("cyl*", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold", "Ivory", "Secondary"))],
    "Detail": [("*", ("Detail", "Hardware"))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#ffa860"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("MilitaryCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    # what stays still: the bearing on the mech's side, the cradle and the riser that holds the bows
    lug(p, (-6, 0, 0), (-3.0, 0, 0), 3.0)
    spun(p, "Hardware", (-3.4, 0, 0), (-2.0, 0, 0), [(0, 2.4), (1, 2.9)], 32)
    for s in (1, -1):  # two rails that the barrel slides in, with an armored cheek on each
        f = frame((s * 2.05, 0, 0), (0, 1, 0), (0, 0, 1)) if s > 0 else frame((s * 2.05, 0, 0), (0, -1, 0), (0, 0, 1))
        g = lambda a: a * s
        p.slab(
            "Hardware",
            f,
            [(g(-11.5), -0.8), (g(8.5), -0.8), (g(9.6), 0), (g(8.5), 0.8), (g(-11.5), 0.8)]
            if s > 0
            else [(g(9.6), 0), (g(8.5), -0.8), (g(-11.5), -0.8), (g(-11.5), 0.8), (g(8.5), 0.8)][::-1][::-1],
            0.5,
            0.1,
        )
        if s > 0:
            cheek = shell(
                p,
                "Primary",
                [(3.0, -9.6, 0), (3.6, -3.5, 0), (3.5, 2.6, 0)],
                [(1.3, 0.9), (2.1, 1.3), (1.9, 1.2), (1.2, 0.8)],
                X,
                0,
                0.60,
                Z,
                SQUARE,
            )
            shell(
                p,
                "Primary",
                [(3.0, -9.6, 0), (3.6, -3.5, 0), (3.5, 2.6, 0)],
                [(1.3, 0.9), (2.1, 1.3), (1.9, 1.2), (1.2, 0.8)],
                X,
                0.625,
                1,
                Z,
                SQUARE,
            )
            shell(p, "Accent", [(3.67, -4.3, 0), (3.7, -3.9, 0), (3.7, -3.5, 0)], [(2.16, 1.3), (2.16, 1.3)], X, 0, 1, Z, SQUARE)
    # the riser: a forged block around the barrel, where both bows are clamped
    for z in (1, -1):
        fr = frame((-2.3, 5.4, z * 1.9), (1, 0, 0), (0, 0, z))
        p.slab(
            "Hardware",
            frame((-2.2, 7.4, 0), (0, 1, 0), (0, 0, 1)) if z > 0 else frame((-2.2, 7.4, 0), (0, 1, 0), (0, 0, 1)),
            [(-3.6, 1.2), (1.6, 1.2), (1.9, 1.7), (1.6, 2.5), (-1.0, 2.6), (-3.2, 1.9)]
            if z > 0
            else [(-3.6, -1.2), (-3.2, -1.9), (-1.0, -2.6), (1.6, -2.5), (1.9, -1.7), (1.6, -1.2)],
            4.4,
            0.22,
        )
    hoop(p, "Hardware", 5.2, 9.0, 1.78, 2.3, 0.25, 36)
    hoop(p, "Secondary", 8.9, 9.6, 1.75, 2.45, 0.2, 36)
    for i in range(10):
        e, t = across(TAU * i / 10)
        p.bolt(frame(e * 2.1 + yv(9.6), Z, X), 0, 0, 0, 0.2)

    # a bow: a pack of steel leaves, the longest outside, held by clips. It leaves the riser forwards, bends out and back, and its tip curls forward again
    def bow(z):
        L = [
            Vector((0, 8.3, z * 2.5)),
            Vector((0, 6.6, z * 3.0)),
            Vector((0, 4.2, z * 4.3)),
            Vector((0, 1.2, z * 5.35)),
            Vector((0, -2.2, z * 5.75)),
            Vector((0, -5.0, z * 5.55)),
            Vector((0, -6.6, z * 5.95)),
            Vector((0, -7.0, z * 6.6)),
        ]
        C = curve(L, 8)
        from_ = lambda k0, k1: C[int(k0 * (len(C) - 1)) : int(k1 * (len(C) - 1)) + 1]
        q = b.node(f"bow{'A' if z > 0 else 'B'}", (0, 0, 0), None, 0.04)
        for j, (k0, k1, w, ch) in enumerate(
            ((0, 1, 1.5, "Primary"), (0.02, 0.80, 1.75, "Detail"), (0.04, 0.66, 1.75, "Detail"), (0.06, 0.52, 1.75, "Detail"))
        ):
            pts = from_(k0, k1)
            m = len(pts)
            ws = [w * 2 * (0.36 + 0.64 * min(1, (m - 1 - i) / (m * 0.42)) if True else 1) for i in range(m)]
            out = []
            for i, c in enumerate(pts):
                t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
                nn = t.cross(Vector((1, 0, 0)))
                nn = nn if nn.z * z < 0 else -nn
                out.append(c + nn * (0.40 * j))
            q.bent(ch, out, ws, 0.32, X, 0.07)
        for k, n_ in ((0.36, 4), (0.60, 3), (0.76, 2)):  # the clips that hold the leaves together
            i = int(k * (len(C) - 1))
            t = (C[i + 1] - C[i - 1]).normalized()
            nn = t.cross(Vector((1, 0, 0)))
            nn = nn if nn.z * z < 0 else -nn
            c = C[i] + nn * (0.36 * (n_ - 1) / 2)
            h = 0.36 * n_ / 2 + 0.2
            f = frame(c - t * 0.38, X, nn) if Vector(X).cross(nn).dot(t) > 0 else frame(c - t * 0.38, -Vector(X), nn)
            q.band("Hardware", f, box(-2.05, -h, 2.05, h, 0.18), 0, 0.26, 0, 0.76)
            for s in (1, -1):
                q.bolt(face(c + Vector((s * 2.03, 0, 0)), Vector((0, 1, 0)), Z, Vector((s, 0, 0))), 0, 0, 0, 0.2)
        tip = C[-1]
        spun(
            q,
            "Accent",
            tip + Vector((-0.95, 0.25, -z * 0.35)),
            tip + Vector((0.95, 0.25, -z * 0.35)),
            [(0, 0.3), (0.06, 0.55), (0.2, 0.55), (0.27, 0.34), (0.73, 0.34), (0.8, 0.55), (0.94, 0.55), (1, 0.3)],
            16,
        )
        # the clamp on the riser: two U-bolts and a cap
        for y in (8.0, 6.3):
            p.horn(
                "Detail",
                [(-2.0, y, z * 1.6), (-2.05, y, z * 2.9), (-1.6, y, z * 3.5), (1.6, y, z * 3.5), (2.05, y, z * 2.9), (2.0, y, z * 1.6)],
                [0.24],
                8,
            )
        p.slab("Hardware", frame((-1.6, 7.6, z * 2.55), X, (0, z, 0)), box(0, -1.35, 3.2, 1.35, 0.3), 0.7, 0.14)
        return tip + Vector((0, 0.25, -z * 0.35))

    from kit.kit import _curve

    tips = [bow(1), bow(-1)]
    b.spots["tips"] = [list(t) for t in tips]
    # what slides: the barrel, slim and stepped, with a jacket, and the breech with two hooks for the strings
    q = b.node("gun", (0, 0, 0), None, 0.05)
    tube(q, "Hardware", [(-10, 0.8), (-10, 1.75), (4, 1.75), (4.2, 1.6), (9.8, 1.5), (10.4, 1.25), (21, 1.0), (21, 0.8)], 40)
    for k, (y0, y1) in enumerate(((10.6, 13.0), (13.2, 15.6))):
        tube(q, "Primary" if k < 2 else "Primary", [(y0, 1.1), (y0, 1.5), (y0 + 0.12, 1.62), (y1 - 0.12, 1.55), (y1, 1.42), (y1, 1.1)], 8)
    hoop(q, "Accent", 15.7, 16.0, 1.0, 1.42, 0.08, 40)
    0 and tube(q, "Hardware", [(18.6, 0.8), (18.6, 1.15), (19.0, 1.65), (19.3, 1.7), (19.4, 1.3), (19.4, 0.8)], 32)
    tube(q, "Hardware", [(20.3, 0.8), (20.3, 1.3), (20.45, 1.8), (21.1, 1.9), (21.3, 1.7), (21.3, 1.0), (21.1, 0.8)], 32)
    for i in range(6):
        e, t = across(TAU * (i + 0.5) / 6)
        q.slab(
            "Hardware",
            frame(e * 0.85 + yv(19.2) - t * 0.22, e, yv(1))
            if e.cross(yv(1)).dot(t) > 0
            else frame(e * 0.85 + yv(19.2) + t * 0.22, e, yv(1)),
            box(0, 0, 0.7, 1.3),
            0.4,
            0.05,
        )
    # the breech: a square block with a sliding wedge, a lever and the two string hooks
    q.slab("Primary", frame((0, -15.3, 0), Z, X), box(-2.3, -2.2, 2.3, 2.2, 0.7), 5.2, 0.3)
    q.slab("Hardware", frame((0, -10.5, 0), Z, X), box(-1.9, -1.85, 1.9, 1.85, 0.5), 1.2, 0.15)
    q.slab("Hardware", frame((0, -16.2, 0), Z, X), box(-1.9, -1.8, 1.9, 1.8, 0.6), 1.1, 0.2)
    q.slab("Detail", frame((1.9, -14.3, 0), Y, Z), box(-0.75, -2.55, 0.75, 2.55, 0.2), 0.55, 0.1)
    q.slab("Accent", frame((2.1, -12.4, 0), Y, Z), box(-0.14, -1.9, 0.14, 1.9, 0.05), 0.24, 0.05)
    q.horn("Detail", [(2.4, -14.3, 0.8), (3.2, -14.4, 0.9), (3.4, -15.2, 1.0), (3.3, -16.4, 1.0)], [0.26, 0.24, 0.2, 0.3], 8)
    spun(q, "Accent", (3.3, -16.2, 1.0), (3.28, -17.3, 1.0), [(0, 0.26), (0.2, 0.4), (0.8, 0.42), (1, 0.25)], 12)
    spun(q, "Detail", yv(-17.0), yv(-16.1), [(0, 0.7), (0.2, 0.95), (0.9, 1.0), (1, 1.3)], 24)
    hooks = []
    for z in (1, -1):
        c = Vector((0, -14.2, z * 2.45))
        q.slab(
            "Hardware",
            frame((-0.9, -14.2, z * 1.9), Y, Z),
            [(-1.3, -0.1), (1.0, -0.1), (0.5, 1.2), (-0.6, 1.4)] if z > 0 else [(-1.3, 0.1), (-0.6, -1.4), (0.5, -1.2), (1.0, 0.1)],
            1.8,
            0.14,
        )
        spun(
            q,
            "Accent",
            c + Vector((-1.25, 0, 0)),
            c + Vector((1.25, 0, 0)),
            [(0, 0.2), (0.08, 0.42), (0.25, 0.42), (0.3, 0.26), (0.7, 0.26), (0.75, 0.42), (0.92, 0.42), (1, 0.2)],
            14,
        )
        hooks.append(list(c))
    b.spots["hooks"] = hooks
    # the strings: three from each hook to the drum at the tip of its bow. The barrel only slides half a stud, mostly along them, so in
    # the game they slide with it and their ends stay on the drums
    for tip, hook in zip(tips, hooks, strict=True):
        way = (Vector(tip) - Vector(hook)).normalized()
        for x in (-0.6, 0, 0.6):
            off = Vector((x, 0, 0))
            pipe(q, "Detail", [Vector(hook) + off, Vector(tip) + way * 0.3 + off], 0.15, 8, 1)
    # the sight on the cheek: a hooded box with one amber lens, the only light on it
    s0 = (3.0, 4.6, 0)
    p.slab("Hardware", frame((3.0, 2.4, 0), Z, X), box(-1.05, -0.9, 1.05, 1.15, 0.3), 3.6, 0.15)
    spun(p, "Hardware", (3.15, 5.9, 0), (3.15, 6.8, 0), [(0, 0.95), (0.2, 1.0), (0.8, 1.05), (1, 0.95)], 24)
    tube(p, "Accent", [(6.7, 0.72), (6.7, 0.98), (6.95, 0.98), (6.95, 0.72)], 24, Matrix.Translation((3.15, 0, 0)))
    l = b.node("lens", (3.15, 6.83, 0), None, 0)
    spun(l, "Glow", yv(0), yv(0.12), [(0, 0.72), (0.5, 0.66), (1, 0.3)], 20)
    b.shine = dict(
        Primary=(0.2, 0.55),
        Secondary=(0.25, 0.55),
        Accent=(0.35, 0.4),
        Detail=(0.92, 0.24),
        Copper=(0.95, 0.25),
        Red=(0.2, 0.4),
        Gold=(0.2, 0.45),
    )
    b.shine = dict(
        Primary=(0.2, 0.55),
        Secondary=(0.25, 0.55),
        Accent=(0.35, 0.4),
        Detail=(0.92, 0.24),
        Copper=(0.95, 0.25),
        Red=(0.2, 0.4),
        Gold=(0.2, 0.45),
    )
    MOVE = 0
    # a ready rack: five brass rounds clipped along each cheek, tips forward, so the gun shows what it fires. Above and below alike
    for i in range(3):
        z = (i - 1) * 1.72
        o = Vector((4.75 - 0.25 * abs(i - 1), -11.0, z))
        spun(p, "Copper", o, o + yv(4.6), [(0, 0.72), (0.03, 0.80), (0.06, 0.66), (0.09, 0.76), (0.80, 0.72), (0.92, 0.54), (1, 0.52)], 20)
        spun(
            p, "Red" if i == 1 else "Accent", o + yv(4.5), o + yv(7.3), [(0, 0.52), (0.2, 0.52), (0.55, 0.40), (0.85, 0.18), (1, 0.05)], 20
        )
        spun(p, "Detail", o + yv(4.72), o + yv(4.92), [(0, 0.56), (1, 0.56)], 20)
        for y in (-10.2, -7.4):
            tube(p, "Hardware", [(-0.2, 0.74), (-0.2, 0.92), (0.2, 0.92), (0.2, 0.74)], 24, Matrix.Translation(o + yv(y + 11.0)))
    for y in (-10.2, -7.4):
        p.slab("Hardware", frame((3.0, y - 0.28, 0), X, Z), box(0, -2.7, 1.2, 2.7, 0.3), 0.56, 0.1)
    for z in (1, -1):
        p.slab("Secondary", frame((2.6, -11.6, z * 2.75 - 0.14), X, Y), box(0, 0, 2.6, 7.2, 0.4), 0.28, 0.08)
        [p.bolt(face((5.2, y, z * 2.75), Y, Z, X), 0, 0, 0, 0.16) for y in (-11.0, -5.2)]
    # recoil cylinders beside the barrel, in front of the riser
    for a in (0.75, 2.39, 3.89, 5.53):
        e, t = across(a)
        q_ = b.node(f"cyl{int(a * 10)}")
        spun(q_, "Primary", e * 2.35 + yv(4.6), e * 2.35 + yv(9.6), [(0, 0.5), (0.05, 0.62), (0.9, 0.62), (0.92, 0.72), (1, 0.7)], 16)
        spun(q_, "Detail", e * 2.35 + yv(9.6), e * 2.35 + yv(13.0), [(0, 0.3), (0.93, 0.3), (0.94, 0.5), (1, 0.45)], 14)
    # the rangefinder: a long box with a lens at both ends, on the outer side
    f = face((3.7, 2.4, 0), Z, Y, X)
    p.slab("Hardware", f, box(-1.25, -2.4, 1.25, 2.4, 0.3), 1.35, 0.15)
    p.slab("Primary", f @ Matrix.Translation((0, -0.4, 1.2)), box(-1.0, -1.7, 1.0, 1.6, 0.3), 0.35, 0.1)
    stripes(p, f @ Matrix.Translation((0, 1.75, 1.32)), 2.0, 0.5, 5)
    label(p, f @ Matrix.Translation((0, -0.4, 1.5)), 1.5, 1.7, "Gold", 4, 8)
    pipe(p, "Red", [(4.4, 0.2, 0.9), (4.7, -1.4, 1.4), (4.0, -2.8, 1.9), (3.6, -3.6, 1.7)], 0.14, 8, 5)
    pipe(p, "Gold", [(4.4, 0.2, -0.9), (4.7, -1.4, -1.3), (4.0, -2.8, -1.9), (3.6, -3.6, -1.7)], 0.14, 8, 5)
    # the barrel jacket: slots, clamp rings, heat fins and a heavy muzzle brake with three baffles
    tube(q, "Hardware", [(9.6, 1.4), (9.6, 1.95), (10.3, 1.95), (10.3, 1.4)], 32)
    for k in range(9):
        tube(
            q,
            "Detail" if k % 2 else "Hardware",
            [
                (16.2 + k * 0.26, 0.9),
                (16.2 + k * 0.26, 1.42 if k % 2 else 1.25),
                (16.2 + k * 0.26 + 0.14, 1.42 if k % 2 else 1.25),
                (16.2 + k * 0.26 + 0.14, 0.9),
            ],
            28,
        )
    for y in (18.8, 19.7, 20.6):
        q.slab("Hardware", frame((0, y - 0.0, 0), Z, X), box(-1.55, -2.1, 1.55, 2.1, 0.55), 0.34, 0.1)
        q.slab("Accent", frame((0, y + 0.08, 0), Z, X), box(-1.62, -2.17, 1.62, 2.17, 0.58), 0.14, 0.03)
    for a in (0.6, 2.54, 3.74, 5.68):
        e, t = across(a)
        pipe(q, "Detail", [e * 1.55 + yv(18.6), e * 1.55 + yv(21.0)], 0.2, 8, 1)
    tube(q, "Hardware", [(18.4, 0.8), (18.4, 1.35), (21.2, 1.25), (21.2, 0.8)], 28)
    for y0 in (10.6, 13.2):
        for i in range(8):
            e, t = across(TAU * (i + 0.5) / 8)
            q.slab("Hardware", face(e * 1.46 + yv(y0 + 1.2), t, yv(1), e), box(-0.22, -0.8, 0.22, 0.8, 0.2), 0.13, 0.03)
        for i in range(8):
            e, t = across(TAU * i / 8)
            q.rivet(face(e * 1.62 + yv(y0 + 0.3), t, yv(1), e), 0, 0, 0, 0.1)
    # the breech: stripes, a plate with the serial number and grab rails
    stripes(q, face((2.2, -13.2, 0), Z, Y, X), 3.6, 0.8, 7)
    label(q, face((-1.2 + 1.2, -12.0, 2.28), X, Y, Z), 2.6, 1.6, "Gold", 3, 4)
    label(q, face((0, -12.0, -2.28), X, Y, (0, 0, -1)), 2.6, 1.6, "Gold", 3, 5)
    for z in (1, -1):
        pipe(q, "Detail", [(1.9, -15.0, z * 2.2), (1.9, -15.0, z * 2.75), (-1.9, -15.0, z * 2.75), (-1.9, -15.0, z * 2.2)], 0.16, 8, 1)
    g_ = b.node("tracer")
    [tube(g_, "Glow", [(y, 1.30), (y, 1.36), (y + 1.5, 1.36), (y + 1.5, 1.30)], 28) for y in (11.05, 13.65)]
    chips(p, 26, 3, "Primary", 0.9)
    chips(q, 14, 5, "Primary", 0.8)
    chips(p, 16, 3, "Primary")
    b.shine = dict(
        Primary=(0.2, 0.55),
        Secondary=(0.25, 0.55),
        Accent=(0.35, 0.4),
        Detail=(0.92, 0.24),
        Copper=(0.95, 0.25),
        Red=(0.2, 0.4),
        Gold=(0.2, 0.45),
    )
    for _n, _p, _at, _t in b.nodes:
        for _bm in _p.mesh.values():
            for v in _bm.verts:
                v.co.y -= 2.0
    for k in ("tips", "hooks"):
        b.spots[k] = [[a, c - 2.0, d] for a, c, d in b.spots[k]]
    return b
