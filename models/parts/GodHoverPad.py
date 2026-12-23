"""God hover pad, "Ascension". A round gate that lifts the mech, built like the crossing of a cathedral laid flat: eight tall pointed pearl
arches lean outward as a low rim around a ribbed blue lantern, a turbine of gold feather blades turns under it around a rose window, and
eight burner cups pour blue flame. A gold halo hangs free underneath. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#c9cbd6",
    Secondary="#123a8c",
    Accent="#c98a1c",
    Detail="#dfe6ee",
    Gold="#e3a62c",
    Ivory="#d8d6cc",
)
MESHES = {
    "Detail.Fan": [("fan", None)],
    "Detail.HaloA": [("halo", None)],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#6cc4ff"
PLAIN = 9000


def around(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def disc(q, ch, prof, sides=48, at=(0, 0)):
    """A lathed piece around an upright axis, from (z, radius) points."""
    z0, z1 = prof[0][0], prof[-1][0]
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), [((z - z0) / (z1 - z0), r) for z, r in prof], sides)


def band(q, ch, z0, z1, r0, r1, sides=64, c=0.12):
    q.turned(ch, (0, 0, z0), (0, 0, z1), ring(r0, r1, z1 - z0, c), sides)


def jewel(q, at, out, r, lit, ch="Glow"):
    """A blue stone in a gold setting that looks `out`. `lit` is the node that holds the stone."""
    at, out = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at, at + out * r * 0.55, [(0, r * 1.45), (0.6, r * 1.4), (1, r * 1.05)], 8)
    spun(lit, ch, at + out * r * 0.4, at + out * r * 1.05, [(0, r), (0.55, r * 0.8), (1, r * 0.25)], 8)


def lathe(q, ch, prof, sides=48):
    """A ring turned around the upright axis, from (z, radius) points that end where they begin."""
    q.turned(ch, (0, 0, 0), (0, 0, 1), prof, sides)


def pointed(half, length, spring, n=7):
    """The outline of a pointed arch: two arcs that meet `length` above its foot, straight up to `spring`."""
    h = length - spring
    c = (h * h - half * half) / (2 * half)
    top = math.asin(h / (half + c))
    right = [(-c + (half + c) * math.cos(top * k / n), spring + (half + c) * math.sin(top * k / n)) for k in range(n)]
    return [(-half, 0.0), (half, 0.0), *right, (0.0, length), *[(-x, y) for x, y in reversed(right)]]


def gate(q, windows, stones, a, foot_r, foot_z, lift, half, length, bands, tracery=True):
    """One arch of the gate. It stands on the drum and leans out at `lift` from flat. `bands` lists (color, inset from, inset to,
    height) from the outside in. It is dressed on both faces, because the lower one is what you see from below."""
    e, t = around(a, 1), around(a + math.pi / 2, 1)
    v = e * math.cos(lift) + Vector(Z) * math.sin(lift)
    n = Vector(Z) * math.cos(lift) - e * math.sin(lift)
    foot = e * foot_r + Vector((0, 0, foot_z))
    outline = pointed(half, length, length * 0.2)
    for side in (1, -1):
        f = face(foot, t, v, n * side)
        for ch, d0, d1, high in bands:
            q.band(ch, f, outline, d0, d1, 0.05, high)

        def at(x, y, z=0.2, s=side):
            return foot + t * x + v * y + n * s * z

        if tracery:
            inner = half - bands[-1][2]
            # the mullion, two small pointed lights beside it and a round eye above them
            pipe(q, "Gold", [at(0, 0.6), at(0, length * 0.52)], 0.13, 6, 1)
            for s in (-1, 1):
                sub = [
                    at(s * inner, length * 0.3),
                    at(s * inner * 0.82, length * 0.46),
                    at(s * inner * 0.45, length * 0.55),
                    at(0, length * 0.5),
                ]
                pipe(q, "Gold", sub, 0.11, 5, 2)
            eye, er = length * 0.66, min(0.55, inner * 0.55)
            pipe(q, "Accent", [at(math.cos(TAU * k / 12) * er, eye + math.sin(TAU * k / 12) * er) for k in range(13)], 0.12, 6, 1)
            jewel(q, at(0, eye, 0.05), n * side, er * 0.62, windows if side < 0 else stones)
            # bosses down the pearl stone
            for x, y in ((-half + 0.24, 0.75), (half - 0.24, 0.75), (0, length - 0.55)):
                boss = at(x, y, 0.3)
                spun(q, "Gold", boss, boss + n * side * 0.24, [(0, 0.24), (0.6, 0.2), (1, 0.08)], 8)
    # the keystone at the point, lying along the arch so that it never stands up like the point of a crown
    tip = foot + v * (length - 0.15)
    spun(q, "Accent", tip - v * 0.35, tip + v * 0.3, [(0, 0.3), (0.35, 0.44), (0.7, 0.3), (1, 0.08)], 8)


def build():
    b = Remake("GodHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0.05
    # the lit glass: the stones, and the windows in two groups that breathe against each other
    stones = b.node("stones", soft=0)
    windows = [b.node("window0", soft=0), b.node("window1", soft=0)]

    # the mount on top of the lantern
    p.slab("Accent", Matrix.Translation((0, 0, 3.0)), poly(8, 3.7, math.pi / 8), 0.55, 0.16)
    p.slab("Ivory", Matrix.Translation((0, 0, 3.35)), poly(8, 3.0, math.pi / 8), 0.5, 0.14)
    boltring(p, (0, 0, 3.83), X, Y, 2.3, 8, 0.24, 0.0, "Gold")

    # the lantern over the crossing: an eight-sided blue vault, open underneath, with gold ribs and a lit lancet in each side
    lathe(p, "Secondary", [(3.1, 3.2), (2.35, 4.6), (0.25, 5.75), (0.1, 5.25), (1.9, 4.15), (2.7, 2.9), (3.1, 3.2)], 8)
    for i in range(8):
        a = TAU * i / 8
        rib = [around(a, 3.15, 3.2), around(a, 4.75, 2.42), around(a, 5.95, 0.3)]
        pipe(p, "Gold", rib, 0.26, 8, 3)
        jewel(p, around(a, 4.85, 2.4), around(a, 0.6) + Vector((0, 0, 0.8)), 0.26, stones)
        m = a + TAU / 16
        e, t = around(m, 1), around(m + math.pi / 2, 1)
        up = (around(m, 4.2, 2.35) - around(m, 5.3, 0.35)).normalized()
        f = face(around(m, 5.36, 0.5), t, up, e + Vector((0, 0, 0.5)))
        light = pointed(0.62, 1.85, 0.55, 5)
        windows[i % 2].slab("Glow", f @ Matrix.Translation((0, 0, -0.02)), light, 0.14, 0.03)
        p.band("Ivory", f, pointed(0.82, 2.15, 0.6, 5), 0.0, 0.24, 0.04, 0.22)
        pipe(p, "Gold", [f @ Vector((0, 0.1, 0.18)), f @ Vector((0, 1.7, 0.18))], 0.07, 6, 1)

    # the drum that carries the arches: blue enamel between gold lips, with an arcade of small pearl lancets and stones
    lathe(p, "Secondary", [(-1.45, 5.35), (-1.45, 6.1), (0.15, 6.1), (0.15, 5.35), (-1.45, 5.35)])
    for z0, z1, r1 in ((0.05, 0.42, 6.42), (-1.75, -1.35, 6.42)):
        lathe(p, "Accent", [(z0, 5.15), (z0, r1 - 0.12), (z0 + 0.12, r1), (z1 - 0.12, r1), (z1, r1 - 0.12), (z1, 5.15), (z0, 5.15)])
    for i in range(32):
        a = TAU * (i + 0.5) / 32
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        f = face(around(a, 6.06, -1.3), t, Z, e)
        if i % 4 in (1, 2):
            p.band("Ivory", f, pointed(0.45, 1.3, 0.6, 4), 0.0, 0.17, 0.05, 0.2)
        else:
            jewel(p, around(a, 6.08, -0.66), e, 0.3, stones)

    # eight great arches under the sides of the lantern, and eight small gold ones between and below them
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        gate(
            p,
            windows[i % 2],
            stones,
            a,
            5.95,
            -0.35,
            math.radians(24),
            2.3,
            4.35,
            [("Ivory", 0.0, 0.52, 0.42), ("Secondary", 0.5, 0.92, 0.26), ("Gold", 0.9, 1.14, 0.34)],
        )
        gate(
            p,
            windows[i % 2],
            stones,
            TAU * i / 8,
            6.1,
            -1.35,
            math.radians(7),
            1.55,
            3.45,
            [("Gold", 0.0, 0.34, 0.3), ("Secondary", 0.32, 0.72, 0.18)],
            False,
        )
        # the pier between two great arches, with the jewel that both of them lean on
        a0 = TAU * i / 8
        jewel(p, around(a0, 6.7, 0.0), around(a0, 0.5) + Vector((0, 0, 0.87)), 0.42, stones)
        jewel(p, around(a0, 9.2, -0.92), around(a0, 1), 0.3, stones)
        pipe(p, "Ivory", [around(a0, 6.0, -1.55), around(a0, 7.6, -1.35), around(a0, 9.0, -1.0)], lambda u: 0.28 - 0.14 * u, 8, 2)

    # the burner cups under the drum, one below each pier: the flame that lifts the mech comes out of these
    cores = b.node("core", soft=0)
    spots = []
    for i in range(8):
        a = TAU * i / 8
        x, y = around(a, 6.25).x, around(a, 6.25).y
        disc(p, "Accent", [(-1.6, 0.38), (-1.95, 0.42), (-2.45, 0.74), (-2.75, 0.78), (-2.9, 0.62)], 16, (x, y))
        disc(p, "Secondary", [(-1.9, 0.54), (-2.1, 0.6), (-2.3, 0.54)], 16, (x, y))
        disc(cores, "Glow", [(-2.86, 0.58), (-2.96, 0.5), (-3.02, 0.16)], 16, (x, y))
        spots.append([round(x, 3), round(y, 3), -2.95])

    disc(p, "Secondary", [(-0.85, 5.4), (-1.05, 5.4)], 64)

    # the axle from the mount down to the rose window, and four spokes above the turbine that brace it to the drum
    disc(p, "Accent", [(3.1, 1.15), (2.6, 0.85), (-2.6, 0.75), (-2.8, 1.5)], 24)
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        pipe(p, "Gold", [around(a, 0.7, -0.45), around(a, 5.4, -0.45)], 0.22, 8, 1)

    # the turbine: twelve gold feather blades with pearl quills on a blue hub ring
    f = b.node("fan", soft=0.03)
    lathe(f, "Secondary", [(-1.6, 2.7), (-2.6, 2.7), (-2.8, 2.95), (-2.6, 3.2), (-1.6, 3.2), (-1.6, 2.7)])
    for i in range(12):
        a0 = TAU * i / 12
        widths = [0.6, 1.25, 1.55, 1.4, 0.4]
        pts, wide = [], []
        for k in range(5):
            u = k / 4
            pts.append(around(a0 + 0.62 * u**1.4, 3.05 + 2.4 * u, -2.3 - 0.1 * u))
            pitch = math.radians(24 - 8 * u)
            wide.append(around(a0 + 0.62 * u + math.pi / 2, 1) * math.cos(pitch) + Vector(Z) * math.sin(pitch))
        f.bent("Gold", pts, widths, 0.16, wide, 0.05)
        pipe(
            f,
            "Accent",
            [q + w * (s * 0.4) - Vector((0, 0, 0.14)) for q, w, s in zip(pts, wide, widths)],
            lambda t: 0.14 * (1 - 0.6 * t),
            5,
            2,
        )
        pipe(f, "Ivory", [pts[1] - wide[1] * 0.35, pts[2] - wide[2] * 0.55 + Vector((0, 0, -0.1))], 0.07, 4, 1)
        pipe(f, "Ivory", [pts[2] - wide[2] * 0.3, pts[3] - wide[3] * 0.52 + Vector((0, 0, -0.1))], 0.07, 4, 1)

    # the rose window in the middle, facing down: twelve pointed petals of glass in gold tracery around a small wheel
    z = -3.05
    disc(p, "Secondary", [(-2.75, 2.7), (z, 2.75)], 48)
    lathe(p, "Accent", [(z - 0.25, 2.5), (z - 0.25, 2.75), (z - 0.1, 2.92), (z + 0.25, 2.92), (z + 0.25, 2.5), (z - 0.25, 2.5)], 48)
    for i in range(12):
        a = TAU * i / 12
        flat_ = face(around(a, 0.85, z - 0.01), around(a + math.pi / 2, 1), around(a, 1), (0, 0, -1))
        petal = [(-0.1, 0), (0.1, 0), (0.41, 0.95), (0.27, 1.32), (0.0, 1.55), (-0.27, 1.32), (-0.41, 0.95)]
        windows[i % 2].slab("Glow", flat_, petal, 0.08, 0.02)
        p.band("Gold", flat_, [(x * 1.25, y * 1.04 - 0.03) for x, y in petal], 0.0, 0.11, 0.06, 0.1)
        jewel(stones, around(a + TAU / 24, 2.22, z), (0, 0, -1), 0.14, stones)
    lathe(p, "Gold", [(z - 0.3, 0.52), (z - 0.3, 0.72), (z - 0.1, 0.82), (z, 0.72), (z, 0.52), (z - 0.3, 0.52)], 32)
    jewel(p, (0, 0, z - 0.05), (0, 0, -1), 0.56, stones)

    # the halo: hangs free under the arches and turns slowly, with a four-pointed star at each eighth
    h = b.node("halo", soft=0.03)
    lathe(h, "Gold", [(-3.5, 8.55), (-3.5, 8.9), (-3.38, 9.02), (-3.2, 8.9), (-3.2, 8.55), (-3.38, 8.43), (-3.5, 8.55)], 64)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        fr = face(around(a, 8.75, -3.45), t, e, Z)
        star = [(0, 1.2), (0.22, 0.3), (0.85, 0), (0.22, -0.3), (0, -0.95), (-0.22, -0.3), (-0.85, 0), (-0.22, 0.3)]
        h.slab("Gold", fr, star, 0.24, 0.06)
        h.slab("Ivory", fr @ Matrix.Translation((0, 0, -0.03)), [(x * 0.5, y * 0.5) for x, y in star], 0.3, 0.03)
    b.shine = dict(
        Primary=(0.25, 0.42),
        Secondary=(0.6, 0.26),
        Accent=(0.9, 0.34),
        Detail=(0.9, 0.2),
        Gold=(1.0, 0.3),
        Ivory=(0.15, 0.45),
    )
    b.spots = dict(cups=spots)
    return b
