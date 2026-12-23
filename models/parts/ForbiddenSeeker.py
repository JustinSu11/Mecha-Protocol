"""Forbidden seeker, "Fate". A great slit eye looks out of the gun, between claws, dart cells and feather armor; small eyes look from the gaps."""

from kit.specials import *  # noqa: F403

GRADE = "Forbidden"
# Where the shots leave: the front of the eye.
MUZZLE = (0, 8, 0)
PAINTS = dict(Primary="#1f1a26", Secondary="#3b3145", Accent="#a897c2", Hardware="#0b0a0e", Detail="#4a3f55")
# The slit looks from side to side and the feather armor breathes. Black hardware and violet trim share the other iron.
MESHES = {
    "Hardware.HaloA": [("keeppupil", None)],
    "Primary.HaloB": [("feathers", None), ("keepfeathers", None)],
    "Primary": [("*", ("Primary", "Hardware"))],
    "Secondary": [("*", ("Secondary", "Detail"))],
    "Accent": [("*", ("Accent",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8cdc6e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9700


def _iris(at):
    """The eye: a dark rim, streaks by angle and near white heat beside the slit. Veins and small eyes are plain green."""
    deep, green, bright, pale = (0.01, 0.1, 0.04), (0.1, 0.55, 0.11), (0.42, 0.95, 0.22), (0.86, 1.0, 0.68)
    steps = [deep, green, bright, pale]
    d = at - Vector((0, 5.6, 0))
    if d.length > 2.9:
        return steps, 0.62
    a = math.acos(max(-1.0, min(1.0, d.y / d.length)))
    if d.length > 2.75 or a > 0.78:
        return steps, 0.36
    if a > 0.66:
        return steps, 0.04
    turn = math.atan2(d.z, d.x)
    ray = 0.6 * math.sin(turn * 13 + 2.0 * math.sin(a * 6)) + 0.4 * math.sin(turn * 7 + 1.7)
    near = math.hypot(d.x / 0.75, d.z / 1.9)
    way = 1.0 - 0.72 * min(1.0, max(0.0, (near - 0.3) / 0.7))
    return steps, way + 0.16 * ray * min(1.0, near * 1.4)


SHADES = {"Glow": lit(GLOW, _iris)}


def build():

    b = Remake("ForbiddenSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    spun(
        b.node("keepmount", (0, 0, 0), None, 0),
        "Hardware",
        (-4, -2, 0),
        (-1.0, -2, 0),
        [(0, 2.4), (0.16, 2.4), (0.22, 2.0), (0.6, 1.8), (1, 1.6)],
        20,
    )
    spun(p, "Hardware", yv(-9), yv(4.6), [(0, 0.5), (0.1, 1.5), (0.3, 2.05), (0.62, 2.1), (0.8, 2.5), (0.93, 3.0), (1, 2.75)], 28)
    mid = Vector((0, 5.6, 0))

    def ball(a, turn, r):
        return mid + Vector((math.sin(a) * math.cos(turn) * r, math.cos(a) * r, math.sin(a) * math.sin(turn) * r))

    def cap(q, ch, r, a0, steps, sides):
        angles = [a0 * (1 - i / steps) for i in range(steps)] + [0.03]
        lo, hi = r * math.cos(a0), r
        q.turned(ch, yv(5.6 + lo), yv(5.6 + hi), [((r * math.cos(a) - lo) / (hi - lo), r * math.sin(a)) for a in angles], sides)

    # dark violet skin, the green iris on the front alone and a dark raised rim around it
    cap(b.node("keepskin", (0, 0, 0), None, 0), "Secondary", 2.62, 2.15, 11, 28)
    cap(b.node("keepiris", (0, 0, 0), None, 0), "Glow", 2.68, 0.75, 8, 36)
    rim = b.node("keeprim", (0, 0, 0), None, 0)
    pipe(rim, "Hardware", [ball(0.77, TAU * i / 28, 2.69) for i in range(29)], 0.13, 5, 1)
    veins = b.node("keepveins", (0, 0, 0), None, 0)
    for i in range(12):
        turn = TAU * i / 12 + 0.17 * math.sin(i * 5)
        way = [(1.85 - 0.2 * k, turn + 0.11 * math.sin(k * 1.7 + i * 1.9)) for k in range(6)]
        way[-1] = (0.86, way[-1][1])
        pipe(veins, "Glow", [ball(a, t, 2.65) for a, t in way], lambda f: 0.022 + 0.036 * f, 4, 2)
        a, t = way[2]
        side = 1 if i % 2 else -1
        fork = [(a, t), (a - 0.14, t + 0.14 * side), (a - 0.34, t + 0.17 * side)]
        pipe(veins, "Glow", [ball(a, t, 2.65) for a, t in fork], 0.026, 4, 2)
    # the black slit, a skin just in front of the eye that turns about the eye's middle
    q = b.node("keeppupil", (0, 0, 0), None, 0)

    def on(x, z, r):
        return Vector((x, 5.6 + math.sqrt(r * r - x * x - z * z), z))

    rows = [(-1.75 + 3.5 * i / 20) for i in range(21)]
    for z0, z1 in zip(rows, rows[1:]):
        w0, w1 = (0.03 + 0.42 * (1 - (z / 1.75) ** 2) for z in (z0, z1))
        q.loft("Hardware", F, [[on(-w, z, 2.75), on(0, z, 2.81), on(w, z, 2.75), on(0, z, 2.6)] for z, w in ((z0, w0), (z1, w1))], True)
    for i in range(4):  # four tubes with a black thorn in each
        e, t = E2(TAU * i / 4 + math.pi / 4)
        c = e * 3.45
        spun(
            p,
            "Secondary",
            c + yv(-1.6),
            c + yv(6.6),
            [(0, 0.45), (0.1, 0.76), (0.6, 0.82), (0.95, 0.9), (1, 0.8), (1, 0.62), (0.7, 0.58)],
            18,
        )
        spun(p, "Accent", c + yv(5.7), c + yv(6.1), ring(0.76, 0.96, 0.4, 0.08), 18)
        p.horn("Hardware", [c + yv(3), c + yv(6.4), c + yv(8.4)], [0.5, 0.42, 0.03], 8)
        out, side = E2(TAU * i / 4 + math.pi / 4)
        green = b.node(f"keepmouth{i}", (0, 0, 0), None, 0)
        pipe(
            green,
            "Glow",
            [c + yv(6.55) + (out * math.cos(TAU * k / 12) + side * math.sin(TAU * k / 12)) * 0.63 for k in range(13)],
            0.085,
            4,
            1,
        )
        clamp = b.node(f"keepclamp{i}", (0, 0, 0), None, 0)
        for y, r in ((0.5, 0.86), (3.3, 0.9)):
            pipe(
                clamp,
                "Accent",
                [c + yv(y) + (out * math.cos(TAU * k / 12) + side * math.sin(TAU * k / 12)) * r for k in range(13)],
                0.13,
                4,
                1,
            )
            clamp.loft(
                "Detail",
                F,
                [
                    [c + out * h + side * w + yv(y + v) for w, v in ((-0.2, -0.24), (0.2, -0.24), (0.2, 0.24), (-0.2, 0.24))]
                    for h in (r - 0.05, r + 0.3)
                ],
                True,
            )
        b.node(f"tube{i}", c + yv(5.2)).turned("Glow", yv(0), yv(0.1), [(0, 0.62), (1, 0.6)], 16)
    # the lids: two rows of claws that close toward the pupil
    n = 0
    for s in (1, -1):
        for k in range(7):
            a = math.pi / 2 * s + (k - 3) * 0.36
            e, t = E2(a)
            m = 1 - 0.1 * abs(k - 3)
            o = e * 2.9 + yv(5.0)
            q = b.node(f"lid{n}", o, None, 0.03)
            n += 1
            q.horn(
                "Primary",
                [Vector(v) for v in (e * 0.55 - yv(1.6), e * 0.75 + yv(0.4), e * 0.1 + yv(2.0 * m), e * -1.05 * m + yv(3.0 * m))],
                [0.62, 0.66 * m, 0.42 * m, 0.04],
                7,
                0.7,
                t,
            )
            pipe(q, "Accent", [e * 0.98 + yv(-1.0), e * 1.2 + yv(0.4), e * 0.62 + yv(1.8 * m), e * -0.5 * m + yv(2.75 * m)], 0.1, 4, 2)
    # the shell: long ribs of black plate that hang free of the body, with eyes in the gaps
    fe = b.node("feathers", (0, 0, 0), None, 0)
    edges = b.node("keepfeathers", (0, 0, 0), None, 0)
    for i in range(6):
        e, t = E2(TAU * i / 6 + math.pi / 6)
        for k, (y, L, w, r) in enumerate(((0.6, 4.4, 1.3, 2.6), (-4.0, 4.6, 1.15, 2.45), (-7.6, 4.2, 0.85, 1.85))):
            o = e * r + yv(y)
            shell(
                fe,
                "Primary",
                [o + yv(L / 2), o + e * 0.3, o + yv(-L / 2) + e * (0.35 + 0.2 * k)],
                [(w * 0.8, 0.5), (w, 0.75), (w * 0.8, 0.55), (0.12, 0.12)],
                e,
                0,
                1,
                t,
                KEEL,
            )
            for s in (1, -1):
                line = [
                    o + yv(L / 2) + t * s * w * 0.8,
                    o + yv(L / 6) + e * 0.24 + t * s * w,
                    o + yv(-L / 6) + e * (0.3 + 0.07 * k) + t * s * w * 0.85,
                ]
                pipe(edges, "Accent", [*line, o + yv(-L / 2) + e * (0.35 + 0.2 * k) + t * s * 0.12], 0.085, 3, 1)
            fe.horn(
                "Primary",
                [o + e * 0.5 + yv(-L * 0.1), o + e * 1.0 + yv(-L * 0.32), o + e * (1.2 + 0.15 * k) + yv(-L * 0.66)],
                [0.4, 0.28, 0.02],
                6,
                0.7,
                t,
            )
    # pairs of small slit eyes between dark lids, looking out from among the feathers
    eyes = b.node("keepsmall", (0, 0, 0), None, 0)
    for a, y, r, s in (
        (0, -1.3, 2.95, 0.5),
        (0, -5.5, 2.6, 0.4),
        (180, -1.3, 2.95, 0.5),
        (180, -5.5, 2.6, 0.4),
        (90, -2.6, 3.4, 0.42),
        (270, -2.6, 3.4, 0.42),
    ):
        e, t = E2(math.radians(a))
        for k in (-1, 1):
            c = e * r + yv(y + k * s * 1.15)

            def at(u, v, w):
                return c + yv(u * s) + t * (v * s) + e * (w * s)

            for ch, wide, high, back, front in (("Primary", 1.3, 0.95, -0.7, -0.05), ("Glow", 1.0, 0.62, -0.1, 0.34)):
                rows = [(u, high * (1 - u * u) + 0.04) for u in (-1, -0.55, 0, 0.55, 1)]
                eyes.loft(
                    ch, F, [[at(u * wide, -h, 0), at(u * wide, 0, front), at(u * wide, h, 0), at(u * wide, 0, back)] for u, h in rows], True
                )
            slit = [(-0.5, 0.03), (0, 0.15), (0.5, 0.03)]
            eyes.loft("Hardware", F, [[at(-w, v, 0.3), at(0, v, 0.42), at(w, v, 0.3), at(0, v, 0.2)] for v, w in slit], True)
            for up, ch in ((1, "Secondary"), (-1, "Hardware")):
                lid = [at(u * 1.15, up * (0.72 * (1 - u * u) + 0.08), 0.22) for u in (-1, -0.5, 0, 0.5, 1)]
                pipe(eyes, ch, lid, 0.2 * s, 4, 1)
    # a crown of long thorns, wider than the gun
    for i in range(12):
        e, t = E2(TAU * (i + 0.5) / 12)
        big = i % 2 == 0
        o = e * (3.15 if big else 2.95) + yv(2.2 if big else -0.4)
        L = 1.0 if big else 0.72
        fe.horn(
            "Primary",
            [o + yv(2.2 * L) - e * 0.2, o + e * 0.2, o + yv(-3.6 * L) + e * 0.3, o + yv(-7.2 * L) + e * 0.85 * L],
            [0.04, 0.62 * L, 0.4 * L, 0.02],
            6,
            0.6,
            t,
        )
        spine = [o + yv(2.0 * L) + e * 0.02, o + e * 0.82 * L, o + yv(-3.6 * L) + e * (0.3 + 0.4 * L), o + yv(-6.6 * L) + e * 0.82 * L]
        pipe(edges, "Accent", spine, 0.08, 3, 1)
    b.shine = dict(high=15)
    return b
