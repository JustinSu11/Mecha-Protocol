"""God hover pad, "Ascension". A piece of Heaven's Gate that lifts the mech: a pearl tower of pointed arches, a gold turbine of feather
blades that burns blue inside a rose window, and six wings that spread from it. A gold halo hangs free underneath. The mech is at +z"""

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
    "Detail.Halo": [("halo", None)],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8fd4ff"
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


def taper(q, ch, pts, widths, thick, wide, chamfer=0.06):
    q.bent(ch, pts, widths, thick, wide, chamfer)


def feather(q, root, tip, width, droop, ch="Ivory", end="Gold", lift=0.0):
    """One flight feather: a blade with a quill along it, rounded to a point, its last part gilded."""
    root, tip = Vector(root), Vector(tip)
    d = tip - root
    side = d.cross(Vector(Z)).normalized()
    at = lambda u: root + d * u + Vector((0, 0, lift + droop * math.sin(u * math.pi) * 0.45))
    w = lambda u: width * (0.45 + 1.7 * u * (1 - u) + 0.3 * (1 - u)) * (1 - u**5 * 0.85)
    for colour, u0, u1, thick in ((ch, 0.0, 0.74, 0.16), (end, 0.72, 1.0, 0.18)):
        us = [u0 + (u1 - u0) * k / 3 for k in range(4)]
        taper(q, colour, [at(u) for u in us], [w(u) for u in us], thick, side, 0.04)
    pipe(q, "Accent", [at(u) + Vector((0, 0, 0.1)) for u in (0.02, 0.35, 0.65, 0.93)], lambda t: 0.11 * (1 - 0.7 * t), 4, 2)


def build():
    b = Remake("GodHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main
    # the lit glass: the stones, and the windows in two groups that breathe against each other
    stones = b.node("stones", soft=0)
    windows = [b.node("window0", soft=0), b.node("window1", soft=0)]

    # the mount: a gilded eight-sided plate
    p.slab("Accent", Matrix.Translation((0, 0, 3.1)), poly(8, 4.0, math.pi / 8), 0.6, 0.18)
    p.slab("Primary", Matrix.Translation((0, 0, 3.35)), poly(8, 3.3, math.pi / 8), 0.5, 0.15)
    boltring(p, (0, 0, 3.82), X, Y, 2.55, 8, 0.24, 0.0, "Gold")

    # the tower: eight pointed arches around a deep blue shaft, each with a lit window, and buttresses between them
    disc(p, "Secondary", [(3.2, 3.0), (-0.6, 3.2)], 32)
    band(p, "Accent", 2.8, 3.2, 2.8, 4.05, 48, 0.12)
    band(p, "Accent", -0.55, -0.05, 2.9, 4.2, 48, 0.14)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        f = face(e * 3.3 + Vector((0, 0, 0)), t, Z, e)
        arch = [(-0.95, 0.0), (0.95, 0.0), (0.95, 1.6), (0.62, 2.25), (0.0, 2.75), (-0.62, 2.25), (-0.95, 1.6)]
        p.band("Ivory", f, arch, 0.0, 0.34, 0.1, 0.4)
        p.band("Accent", f, arch, 0.3, 0.46, 0.1, 0.25)
        windows[i % 2].slab("Glow", f, [(-0.5, 0.45), (0.5, 0.45), (0.5, 1.6), (0.0, 2.25), (-0.5, 1.6)], 0.16, 0.04)
        pipe(p, "Gold", [f @ Vector((0, 0.4, 0.22)), f @ Vector((0, 2.3, 0.22))], 0.08, 6, 1)
        pipe(p, "Gold", [f @ Vector((-0.55, 1.35, 0.22)), f @ Vector((0.55, 1.35, 0.22))], 0.08, 6, 1)
        # the buttress with its pinnacle
        a2 = TAU * i / 8
        e2, t2 = around(a2, 1), around(a2 + math.pi / 2, 1)
        g = face(e2 * 3.0, e2, Z, t2)
        p.slab(
            "Primary",
            g @ Matrix.Translation((0, 0, -0.22)),
            [(0, -0.2), (1.75, -0.2), (1.55, 0.6), (0.85, 1.4), (0.75, 2.7), (0, 2.9)],
            0.44,
            0.1,
        )
        disc(p, "Accent", [(2.55, 0.28), (2.75, 0.4), (3.0, 0.22), (3.35, 0.05)], 8, (e2.x * 3.6, e2.y * 3.6))

    # the great ring: pearl with gold lips, set with stones
    band(p, "Secondary", -1.55, -0.45, 3.9, 5.4, 72, 0.3)
    for z in (-1.32, -0.68):  # pearl lines on the blue
        band(p, "Ivory", z - 0.1, z + 0.1, 5.25, 5.52, 72, 0.05)
    band(p, "Accent", -0.55, -0.25, 4.1, 5.1, 72, 0.08)
    band(p, "Accent", -1.8, -1.45, 4.3, 5.6, 72, 0.1)
    band(p, "Secondary", -2.45, -1.75, 4.6, 5.2, 72, 0.1)
    band(p, "Accent", -2.75, -2.4, 4.55, 5.45, 72, 0.1)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        jewel(p, around(a, 5.3, -1.0), around(a, 1), 0.34, stones)
    boltring(p, (0, 0, -0.22), X, Y, 4.6, 24, 0.13, 0.0, "Gold")

    # six wings, sweeping one way around the ring
    for i in range(6):
        a = TAU * i / 6
        arm = [around(a, 5.0, -0.3), around(a + 0.08, 7.4, 0.8), around(a + 0.3, 8.8, 1.45), around(a + 0.64, 9.45, 1.6)]
        line = curve(arm, 8)
        at = lambda u: line[min(len(line) - 1, int(round(u * (len(line) - 1))))]
        # flight feathers: from short ones at the root to long primaries that carry the sweep on past the tip
        for k in range(13):
            u = 0.06 + 0.94 * k / 12
            root = at(u)
            az = math.atan2(root.y, root.x)
            turn = -0.62 + 0.5 * (k / 12) ** 1.6
            r_end = min(9.6, 7.1 + 0.3 * k)
            end = around(az + turn, r_end, root.z - 1.45 + 0.7 * (k / 12) ** 2)
            feather(p, root, end, 1.55, 0.45, "Ivory" if k % 2 == 0 else "Primary", "Gold", -0.12 - 0.035 * (k % 2))
        # coverts: a short second row in gold and pearl
        for k in range(8):
            u = 0.06 + 0.82 * k / 7
            root = at(u)
            az = math.atan2(root.y, root.x)
            end = around(az - 0.36 + 0.55 * (k / 7) ** 2, math.hypot(root.x, root.y) + 0.35, root.z - 0.7)
            feather(p, root + Vector((0, 0, 0.14)), end, 1.15, 0.3, "Secondary", "Gold" if k % 2 else "Ivory")
        # the arm of the wing: a gilded bone with knuckles and stones
        pipe(p, "Accent", arm, lambda t: 0.52 * (1 - 0.72 * t), 12, 8)
        pipe(p, "Primary", [v + Vector((0, 0, 0.3)) for v in arm[:3]], lambda t: 0.3 * (1 - 0.5 * t), 8, 8)
        for u, r in ((0.3, 0.34), (0.62, 0.27)):
            jewel(p, at(u) + Vector((0, 0, 0.35)), Z, r, stones)
        # the shoulder where the wing leaves the ring
        f = face(around(a, 4.9, -1.15), around(a + math.pi / 2, 1), Z, around(a, 1))
        p.slab("Accent", f, [(-1.1, -0.55), (0, -1.0), (1.1, -0.55), (1.0, 0.9), (0, 1.35), (-1.0, 0.9)], 0.75, 0.2)
        jewel(p, around(a, 5.62, -0.95), around(a, 1), 0.48, stones)

    # the rose window underneath: twelve pointed petals of gold tracery between a small and a large ring
    z = -3.15
    band(p, "Accent", z - 0.2, z + 0.2, 1.7, 2.15, 48, 0.08)
    band(p, "Accent", z - 0.22, z + 0.22, 4.85, 5.45, 72, 0.1)
    for i in range(12):
        a = TAU * i / 12
        mid, half = a + TAU / 24, TAU / 24
        for s, start in ((1, a), (-1, a + 2 * half)):
            pipe(
                p,
                "Gold",
                [
                    around(start, 2.0, z),
                    around(start + s * half * 0.1, 3.3, z),
                    around(start + s * half * 0.55, 4.3, z),
                    around(mid, 4.95, z),
                ],
                0.14,
                6,
                5,
            )
        pipe(p, "Accent", [around(a, 2.0, z), around(a, 5.0, z)], 0.11, 6, 1)
        ring_at = around(mid, 3.7, z)
        pipe(p, "Gold", [ring_at + around(TAU * k / 12, 0.42) for k in range(13)], 0.09, 6, 1)
        disc(p, "Accent", [(z - 0.35, 0.12), (z - 0.2, 0.28), (z + 0.2, 0.28)], 8, (around(a, 5.15).x, around(a, 5.15).y))
    for i in range(4):  # the posts that hold the window
        a = TAU * (i + 0.5) / 4
        pipe(p, "Gold", [around(a, 5.2, -2.6), around(a, 5.15, -3.1)], 0.24, 8, 1)

    # the burner in its middle: a gold cup open downwards, with the light deep inside
    disc(p, "Accent", [(-0.6, 1.0), (-2.6, 1.0), (-2.9, 1.75), (-3.45, 1.9), (-3.75, 1.65)], 36)
    band(p, "Secondary", -2.0, -1.5, 0.9, 1.35, 32, 0.1)
    core = b.node("core", soft=0)
    disc(core, "Glow", [(-3.62, 1.45), (-3.8, 1.35), (-3.92, 0.7), (-3.97, 0.15)], 32)
    for i in range(8):
        a = TAU * i / 8
        pipe(p, "Gold", [around(a, 1.75, -3.3), around(a, 1.95, -3.7), around(a, 1.55, -3.95)], lambda t: 0.15 * (1 - 0.6 * t), 6, 5)

    # the turbine: twelve gold feather blades on a blue hub, between the ring and the window
    f = b.node("fan", soft=0.03)
    disc(f, "Secondary", [(-1.2, 1.7), (-2.35, 1.75), (-2.55, 1.3)], 36)
    band(f, "Gold", -1.75, -1.5, 1.6, 2.0, 36, 0.05)
    for i in range(12):
        a0 = TAU * i / 12
        pts, wide = [], []
        for k in range(5):
            u = k / 4
            pts.append(around(a0 + 0.55 * u**1.5, 1.5 + 3.15 * u, -1.95 - 0.1 * u))
            pitch = math.radians(36 - 12 * u)
            wide.append(around(a0 + 0.55 * u + math.pi / 2, 1) * math.cos(pitch) + Vector(Z) * math.sin(pitch))
        taper(f, "Gold", pts, [0.6, 1.25, 1.5, 1.4, 0.55], 0.14, wide, 0.05)
        taper(f, "Ivory", [q + w * (s / 2 - 0.1) for q, w, s in zip(pts, wide, [0.6, 1.25, 1.5, 1.4, 0.55])], [0.22] * 5, 0.22, wide, 0.05)

    # the halo: hangs free under the wings and turns slowly. Stars with four points mark its sixths
    h = b.node("halo", soft=0.03)
    band(h, "Gold", -3.45, -3.1, 7.3, 7.75, 96, 0.1)
    band(h, "Ivory", -3.36, -3.19, 7.72, 7.95, 96, 0.04)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        fr = face(e * 7.55 + Vector((0, 0, -3.3)), t, e, Z)
        star = [(0, 1.45), (0.24, 0.32), (0.95, 0), (0.24, -0.32), (0, -1.1), (-0.24, -0.32), (-0.95, 0), (-0.24, 0.32)]
        h.slab("Gold", fr, star, 0.3, 0.07)
        for s, out in ((Z, 1), ((0, 0, -1), -1)):
            jewel(h, e * 7.55 + Vector((0, 0, -3.3 + out * 0.18)), s, 0.3, h, "Secondary")
    b.shine = dict(
        Primary=(0.25, 0.42),
        Secondary=(0.6, 0.26),
        Accent=(0.9, 0.34),
        Detail=(0.9, 0.2),
        Gold=(1.0, 0.3),
        Ivory=(0.15, 0.45),
    )
    return b
