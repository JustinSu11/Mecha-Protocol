"""Cataclysm rotor, "Eye of the Storm", Hurricane. Three heavy blades curve like the arms of a hurricane seen from space, round an open
hub where the calm eye of the storm glows. It stands on the mech (-z)."""

from kit.specials import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#1c5578", Secondary="#16263a", Accent="#3fc4d4", Hardware="#10131a", Detail="#8ea4b4")
# What spins, the loose pieces that circle the eye, and what stands still.
MESHES = {
    "Primary.Fan": [("fan", ("Primary", "Secondary", "Accent", "Hardware", "Detail")), ("keepfan", None), ("keepkeepfan*", None), ("keepfan_blade", None)],
    "Glow.Fan": [("fan", ("Glow",))],
    "Secondary.HaloA": [("halo", None)],
    "Primary": [("*", ("Primary", "Secondary", "Accent"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#6fdcf0"
# How many triangles the model has that every mech carries.
PLAIN = 11000

HIGH = 3.6  # the height of the blades
R0, R1 = 6.6, 29.2  # where a blade starts and ends
BEND = 0.8  # how far the arms of the storm wind back
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))


def storm(at):
    """The eye seen from above: three arms of cloud that wind in, over deep water, round a white heart."""
    r = math.hypot(at.x, at.y)
    steps = ((0.0, 0.04, 0.14), (0.0, 0.22, 0.42), (0.15, 0.75, 0.95), (0.9, 1.0, 1.0))
    arm = 0.5 + 0.62 * math.cos(3 * (math.atan2(at.y, at.x) + 2.6 * math.log(r + 0.12)))
    return steps, max(arm * 0.95, 1.4 - 2.6 * r)


EYE = lit("#6fdcf0", storm)
SHADES = {"Glow": lambda at, way: EYE(at, way) if at.z > HIGH + 0.6 and math.hypot(at.x, at.y) < 1.8 else (1, 1, 1)}


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=48):
    """A thick ring round the mast."""
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def table(rows, x):
    if x <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if x <= b[0]:
            k = (x - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * k for i in range(1, len(a))]
    return rows[-1][1:]


# Along the blade, from the hub (0) to the tip (1): the width and the thickness.
SHAPE = ((0, 4.2, 1.7), (0.13, 6.6, 1.5), (0.36, 8.2, 1.2), (0.62, 7.0, 0.95), (0.83, 4.9, 0.72), (1, 1.9, 0.5))
FOIL = ((0, 0, 0), (0.03, 0.45, -0.34), (0.11, 0.8, -0.56), (0.25, 1, -0.64), (0.45, 0.9, -0.52), (0.7, 0.55, -0.3), (1, 0.08, -0.05))


def spine(s):
    """The middle line of a blade, a spiral: a point, the way along it and the way to its front."""
    at = lambda s: P3(-BEND * math.log((R0 + (R1 - R0) * s) / R0), R0 + (R1 - R0) * s)
    t = (at(s + 0.002) - at(s - 0.002)).normalized()
    return at(s), t, Vector((-t.y, t.x, 0))


def spot(s, u, z=0.0):
    """A point of the blade: s along it, u from its front edge (0) to its back edge (1), and z over its middle."""
    chord = table(SHAPE, s)[0]
    at, _, front = spine(s)
    return at + front * ((0.38 - u) * chord) + Vector((0, 0, z))


def skin(u, i, thick):
    for a, b in zip(FOIL, FOIL[1:]):
        if a[0] <= u <= b[0]:
            return (a[i] + (b[i] - a[i]) * (u - a[0]) / (b[0] - a[0])) * thick
    return 0


def body(q, ch, s0, s1, u0=0.0, u1=1.0, grow=0.0, steps=14):
    """A stretch of the blade's wing shape, or a shell over it."""
    rings = []
    for k in range(steps + 1):
        s = s0 + (s1 - s0) * k / steps
        thick = table(SHAPE, s)[1]
        us = sorted({u0, u1, *[f[0] for f in FOIL if u0 < f[0] < u1]})
        pts = [spot(s, u, skin(u, 1, thick) + grow) for u in us]
        pts += [spot(s, u, skin(u, 2, thick) - grow) for u in reversed(us) if skin(u, 1, thick) - skin(u, 2, thick) > 0.001 or grow]
        rings.append([tuple(p) for p in pts])
    q.loft(ch, FLAT, rings)


def top(s, u, lift=0.0):
    thick = table(SHAPE, s)[1]
    return spot(s, u, skin(u, 1, thick) + lift)


def seam(q, ch, s0, s1, u, r, lift=0.1, sides=8):
    """A line along the blade."""
    pipe(q, ch, [top(s0 + (s1 - s0) * i / 10, u, lift) for i in range(11)], r, sides, 2)


def behind(s, d, z=0.0):
    """A point `d` studs behind the middle line of a blade."""
    at, _, front = spine(s)
    return at - front * d + Vector((0, 0, z))


def band(q, ch, s0, s1, near, far, wide, z):
    """A rain band: a long curved slat that leaves the blade and winds away behind it, as the outer arms of a hurricane do."""
    n = 26
    lines = [[], []]
    for i in range(n + 1):
        e = i / n
        s = s0 + (s1 - s0) * e
        d = near + (far - near) * e**1.5
        w = wide * max(0.06, min(1.0, 0.45 + 3 * e)) * (1 - e**2.2 * 0.94)
        lines[0].append(behind(s, d, z))
        lines[1].append(behind(s, d + w, z - 0.12))
    rings = []
    for a, b in zip(*lines):
        mid = a.lerp(b, 0.4)
        rings.append(
            [
                tuple(v)
                for v in (
                    a + Vector((0, 0, -0.18)),
                    a + Vector((0, 0, 0.18)),
                    mid + Vector((0, 0, 0.42)),
                    b + Vector((0, 0, 0.06)),
                    b + Vector((0, 0, -0.08)),
                    mid + Vector((0, 0, -0.3)),
                )
            ]
        )
    q.loft(ch, FLAT, rings)
    pipe(q, "Detail", lines[0], lambda t: 0.2 - 0.12 * t, 7, 1)
    pipe(q, "Accent", [v + Vector((0, 0, 0.05)) for v in lines[1]], lambda t: 0.19 - 0.13 * t, 7, 1)
    pipe(
        q,
        "Glow",
        [a.lerp(b, 0.62) + Vector((0, 0, 0.3)) for a, b in zip(*lines)][3:-5],
        lambda t: 0.04 + 0.11 * math.sin(math.pi * t),
        6,
        1,
    )


def flap_track(q, s, d0, d1, z):
    """A forged arm that holds a rain band behind the blade."""
    a, b = behind(s, d0, z), behind(s, d1, z - 0.2)
    across_ = spine(s)[1]
    q.bent("Hardware", [a, a.lerp(b, 0.5) + Vector((0, 0, -0.3)), b], [1.0, 0.75, 0.55], 0.45, across_)
    for v, r in ((a, 0.38), (b, 0.3)):
        spun(q, "Detail", v + Vector((0, 0, -0.45)), v + Vector((0, 0, 0.45)), [(0, r), (0.2, r * 1.15), (0.8, r * 1.15), (1, r)], 10)


def blade(q, flat):
    """One arm of the storm, built from the +x side of the hub."""
    # the spar: a full wing section of dark metal, with a bright rain strip on its front
    body(flat, "Secondary", 0.0, 0.97, 0.0, 0.7, 0.0, 13)
    body(flat, "Detail", 0.05, 0.93, 0.0, 0.1, 0.14, 13)
    body(q, "Hardware", 0.93, 1.0, 0.0, 0.75, 0.1, 4)
    # storm blue armor in overlapping shells, each a step over the next
    for k, (s0, s1) in enumerate(((0.05, 0.3), (0.28, 0.52), (0.5, 0.73), (0.71, 0.92))):
        g = 0.34 - 0.05 * k
        body(flat, "Primary", s0, s1 - 0.012, 0.16, 0.55, g + 0.04, 4)
        body(q, "Accent", s0, s0 + 0.022, 0.13, 0.58, g + 0.09, 2)
        # a cloud ridge on each shell, curling back
        ridge = [top(s0 + 0.04 + (s1 - s0 - 0.06) * e, 0.19 + 0.3 * e * e, g + 0.02) for e in (i / 8 for i in range(9))]
        pipe(q, "Secondary", ridge, lambda t: 0.42 - 0.3 * t, 8, 2)
        for e in (0.2, 0.5, 0.8):
            a = top(s0 + (s1 - s0) * e, 0.5, g)
            spun(q, "Detail", a, a + Vector((0, 0, 0.28)), [(0, 0.25), (0.7, 0.23), (1, 0.15)], 8)
    # the light in the long slot behind the spar
    body(q, "Glow", 0.08, 0.91, 0.6, 0.66, 0.1, 24)
    seam(q, "Detail", 0.07, 0.92, 0.585, 0.15, 0.22)
    # two rain bands, each further out than the one before it, on forged arms
    band(q, "Primary", 0.09, 0.84, 2.3, 4.7, 2.5, -0.1)
    band(q, "Secondary", 0.25, 0.94, 4.6, 6.2, 1.7, -0.35)
    for s_ in (0.17, 0.33, 0.49, 0.64):
        flap_track(q, s_, 1.2, 2.9 + 2.4 * ((s_ - 0.09) / 0.75) ** 1.5, -0.15)
    for s_ in (0.38, 0.55, 0.72):
        e = (s_ - 0.25) / 0.69
        flap_track(q, s_, 3.0 + 2.4 * e**1.5, 5.3 + 1.6 * e**1.5, -0.45)
    # the tip weight, where the wind comes off
    at, t, _ = spine(0.975)
    f = lambda d, z=0: at + t * d + Vector((0, 0, z))
    spun(q, "Primary", f(-2.2), f(0.9), [(0, 0.2), (0.25, 0.75), (0.65, 0.95), (0.9, 0.75), (1, 0.45)], 18)
    for d in (-0.9, 0.0):
        spun(q, "Detail", f(d), f(d + 0.3), [(0, 0.85), (0.3, 1.03), (0.7, 1.03), (1, 0.85)], 18)
    spun(q, "Glow", f(0.85), f(1.15), [(0, 0.48), (1, 0.36)], 14)
    # the root: a flap hinge, a pitch sleeve and its horn
    for x, r in ((5.9, 1.45), (6.7, 1.75), (7.5, 1.45)):
        spun(
            q,
            "Detail" if x == 6.7 else "Hardware",
            Vector((x - 0.35, 0, 0)),
            Vector((x + 0.35, 0, 0)),
            [(0, r - 0.2), (0.25, r), (0.75, r), (1, r - 0.2)],
            24,
        )
    lug(q, Vector((5.4, -1.9, 0)), Vector((5.4, 1.9, 0)), 0.8)
    for s in (-1, 1):
        q.slab(
            "Primary",
            frame((0, 0, s * 1.45), X, Y),
            [(4.6, -1.7), (8.0, -2.0), (9.6, -0.9), (9.6, 0.9), (8.0, 1.8), (4.6, 1.5)],
            0.45,
            0.14,
            both=True,
        )
        for x, y in ((7.6, -1.2), (7.6, 1.0), (8.8, 0)):
            q.bolt(frame((x, y, s * 1.45 + 0.24), X, Y), 0, 0, 0, 0.27)
    q.slab("Primary", frame((0, 0, -0.9), X, Y), [(6.2, 0.6), (8.0, 0.6), (6.3, 3.6), (5.0, 3.4)], 0.6, 0.14)


def build():
    b = Remake("CataclysmRotor", (60, 60, 20), PAINTS, MESHES)
    p = b.main
    p.bevel = 0.05
    # ---- the foot, on the 10 stud cube
    p.slab("Secondary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.6), 0.8, 0.22)
    p.slab("Hardware", frame((0, 0, -9.3), X, Y), box(-4.5, -4.5, 4.5, 4.5, 1.4), 0.45, 0.1)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y:
                p.bolt(frame((x * 4.0, y * 4.0, -9.2), X, Y), 0, 0, 0, 0.42)
    # ---- the gearbox: a waterspout of dark metal, six armored fins winding up it, light between them
    spun(p, "Hardware", (0, 0, -9.2), (0, 0, -1.6), [(0, 3.9), (0.1, 3.6), (0.45, 2.7), (1, 2.3)], 32)
    zs = [-9.0 + 6.8 * i / 14 for i in range(15)]
    wide = lambda z: 2.55 + 2.7 * ((-z - 2.2) / 6.8) ** 1.7
    for i in range(6):
        a0 = TAU * i / 6

        def fin(ch, da, w, r_in, r_out, lo=0, hi=14):
            rings = []
            for z in zs[lo : hi + 1]:
                a = a0 + da + (z + 9) * 0.2
                e, t = P3(a, 1), P3(a + math.pi / 2, 1)
                r = wide(z)
                rings.append(
                    [
                        tuple(e * (r + r_in) - t * w + Vector((0, 0, z))),
                        tuple(e * (r + r_out - 0.2) - t * w + Vector((0, 0, z))),
                        tuple(e * (r + r_out) - t * (w - 0.2) + Vector((0, 0, z))),
                        tuple(e * (r + r_out) + t * (w - 0.2) + Vector((0, 0, z))),
                        tuple(e * (r + r_out - 0.2) + t * w + Vector((0, 0, z))),
                        tuple(e * (r + r_in) + t * w + Vector((0, 0, z))),
                    ]
                )
            p.loft(ch, FLAT, rings)

        fin("Primary", 0, 0.75, -0.9, 0.35)
        fin("Accent", 0, 0.14, 0.25, 0.6, 1, 13)
        fin("Glow", TAU / 12, 0.14, -0.55, -0.12, 2, 11)
        for k in (1, 4, 12):
            z = zs[k]
            a = a0 + (z + 9) * 0.2
            at = P3(a + 0.5 / wide(z), wide(z), z)
            spun(p, "Detail", at - P3(a + math.pi / 2, 0.1), at + P3(a + math.pi / 2, 0.45), [(0, 0.3), (0.7, 0.28), (1, 0.18)], 8)
    for z, r in ((-9.0, 5.0), (-2.3, 3.0)):
        zring(p, "Secondary", z - 0.1, z + 0.7, r - 1.2, r, 0.18)
        zring(p, "Detail", z + 0.2, z + 0.4, r - 0.2, r + 0.2, 0.06)
    for i in range(12):
        p.bolt(frame(P3(TAU * i / 12, 2.45, -1.55), X, Y), 0, 0, 0, 0.26)
    # ---- the lower swash plate on three jacks
    zring(p, "Primary", -0.95, -0.25, 1.6, 4.3, 0.2)
    zring(p, "Detail", -0.75, -0.45, 4.2, 4.5, 0.08)
    for i in range(3):
        a = TAU * i / 3 + 0.9
        p.piston(P3(a, 4.6, -4.6), P3(a, 3.9, -0.8), 0.5, 0.4)
        p.slab("Secondary", frame(P3(a, 3.0, -4.8), P3(a, 1), Z), box(0, -0.5, 2.0, 0.6, 0.25), 0.7, 0.14, both=True)
    # ---- the eye stands still on a spindle through the open hub: the calm middle of the storm
    spun(p, "Hardware", (0, 0, -1.6), (0, 0, HIGH), [(0, 1.0), (1, 1.0)], 20)
    spun(p, "Secondary", (0, 0, HIGH - 0.5), (0, 0, HIGH + 0.75), [(0, 1.2), (0.3, 2.35), (0.8, 2.6), (1, 2.3)], 36)
    zring(p, "Detail", HIGH + 0.6, HIGH + 1.05, 1.85, 2.35, 0.12)
    zring(p, "Accent", HIGH + 0.75, HIGH + 1.25, 1.65, 1.92, 0.08)
    dome = b.node("keepeye", soft=0)  # fine rings, because the storm on it is painted on its points
    rings = []
    for k in range(13):
        e = k / 13
        r, z = 1.74 * math.cos(e * math.pi / 2) ** 0.8, HIGH + 0.7 + 1.0 * math.sin(e * math.pi / 2)
        rings.append([tuple(P3(TAU * i / 42, r, z)) for i in range(42)])
    dome.loft("Glow", FLAT, rings)
    for i in range(12):
        p.bolt(frame(P3(TAU * i / 12, 2.1, HIGH + 1.05), X, Y), 0, 0, 0, 0.16)

    # ======== what spins ========
    f = b.node("fan", soft=0)
    zring(f, "Secondary", -1.8, HIGH - 1.0, 1.15, 1.75, 0.12, 32)  # the hollow mast
    for z in (-0.1, 1.5):
        zring(f, "Detail", z, z + 0.4, 1.7, 2.1, 0.1, 32)
    zring(f, "Primary", 0.0, 0.65, 2.1, 4.2, 0.16)  # the upper swash plate
    # the open hub: a heavy ring round the eye, with the eyewall stepping down inside it
    zring(f, "Secondary", HIGH - 1.25, HIGH + 0.85, 4.7, 6.3, 0.35, 60)
    zring(f, "Detail", HIGH + 0.8, HIGH + 1.15, 5.0, 5.45, 0.1, 60)
    zring(f, "Accent", HIGH - 0.2, HIGH + 0.15, 6.2, 6.55, 0.1, 60)
    zring(f, "Glow", HIGH + 0.2, HIGH + 0.45, 4.6, 4.8, 0.04, 60)
    zring(f, "Primary", HIGH - 1.7, HIGH - 1.1, 3.6, 5.2, 0.16, 60)
    for i in range(9):  # spokes below, so that the eye stays open
        a = TAU * i / 9
        f.bent(
            "Hardware",
            [P3(a, 1.6, HIGH - 2.6), P3(a + 0.16, 3.0, HIGH - 2.1), P3(a + 0.36, 4.6, HIGH - 1.5)],
            [0.8, 0.9, 1.1],
            0.6,
            (0, 0, 1),
        )
    zring(f, "Detail", HIGH - 2.9, HIGH - 2.4, 1.3, 2.0, 0.1, 32)
    for i in range(12):  # the eyewall: curved vanes that wind in towards the eye
        a = TAU * i / 12
        pts = [P3(a + 0.95 * e, 4.75 - 1.95 * e, HIGH + 0.35 - 0.75 * e) for e in (k / 5 for k in range(6))]
        ways = [P3(a + 0.95 * e - 0.9, 1, 1.1) for e in (k / 5 for k in range(6))]
        f.bent("Primary" if i % 2 else "Detail", pts, [1.0, 1.15, 1.1, 0.95, 0.7, 0.4], 0.24, ways)
    flat = b.node("keepfan_blade", soft=0)  # the blades and their shells, whole on every mech
    for i in range(3):
        a = TAU * i / 3
        turned = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, HIGH))
        with f.placed(turned), flat.placed(turned):
            blade(f, flat)
        place = Matrix.Rotation(a, 4, "Z")
        low, high = place @ Vector((3.7, 2.4, 0.5)), place @ Vector((5.6, 3.1, HIGH - 1.0))
        spun(f, "Detail", low, high, [(0, 0.3), (1, 0.3)], 10)
        lug(f, low - Vector((0, 0, 0.45)), low + Vector((0, 0, 0.45)), 0.45)
        lug(f, high - Vector((0, 0, 0.45)), high + Vector((0, 0, 0.45)), 0.45)
        # a storm vane on the ring between two blades
        e = P3(a + math.pi / 3, 1)
        pts = [P3(a + math.pi / 3 - 0.55 * k, 6.0 + 2.4 * k, HIGH - 0.1) for k in (0, 0.35, 0.7, 1.0)]
        f.bent("Primary", pts, [2.2, 1.9, 1.2, 0.25], 0.6, list(e.cross(Vector(Z)) * -1 for _ in pts))
        pipe(f, "Accent", [q + Vector((0, 0, 0.38)) for q in pts], lambda t: 0.22 - 0.16 * t, 8, 3)
        for da in (-0.2, 0, 0.2):
            f.bolt(frame(P3(a + math.pi / 3 + da, 5.75, HIGH + 0.86), X, Y), 0, 0, 0, 0.28)

    # ======== loose pieces that circle the eye ========
    h = b.node("halo", soft=0)
    d = random.Random(9)
    for i in range(9):
        a = TAU * i / 9 + d.uniform(-0.1, 0.1)
        r, z = d.uniform(5.0, 5.7), HIGH + 2.3 + d.uniform(-0.2, 0.5) + (i % 3) * 0.55
        long = d.uniform(0.34, 0.5)
        pts = [P3(a + long * k, r + 0.9 * (1 - k), z + 0.25 * k) for k in (0, 0.33, 0.66, 1)]
        ways = [P3(a + long * k, 1, 0.55) for k in (0, 0.33, 0.66, 1)]
        widths = [0.25, 2.0 * long * 2, 1.5 * long * 2, 0.2]
        h.bent("Primary" if i % 3 else "Detail", pts, widths, 0.34, ways)
        h.bent("Hardware", [q - Vector((0, 0, 0.24)) for q in pts], [w * 0.7 for w in widths], 0.2, ways)
        pipe(h, "Accent", [q + Vector((0, 0, 0.2)) for q in pts], lambda t: 0.06 + 0.1 * math.sin(math.pi * t), 6, 2)
    # bigger plates of the storm wall, adrift under the blades, each a curved piece of a spiral with light along it
    for i in range(5):
        a = TAU * i / 5 + 0.3
        z = HIGH - 3.5 + (i % 2) * 0.7
        pts = [P3(a + 0.62 * e, 15.5 - 4.0 * e, z + 0.5 * e) for e in (k / 6 for k in range(7))]
        ways = [P3(a + 0.62 * e - 0.25, 1, 0.45) for e in (k / 6 for k in range(7))]
        widths = [0.3, 1.5, 2.3, 2.5, 2.1, 1.4, 0.3]
        h.bent("Secondary" if i % 2 else "Primary", pts, widths, 0.55, ways)
        h.bent("Detail", [q + Vector((0, 0, 0.3)) for q in pts[1:6]], [0.45, 0.7, 0.8, 0.65, 0.35], 0.22, ways[1:6])
        pipe(h, "Accent", [q + Vector((0, 0, 0.5)) for q in pts], lambda t: 0.08 + 0.14 * math.sin(math.pi * t), 6, 2)
        for k in (2, 4):
            spun(h, "Detail", pts[k] + Vector((0, 0, 0.3)), pts[k] + Vector((0, 0, 0.75)), [(0, 0.34), (0.6, 0.32), (1, 0.2)], 10)
    balance(b, "keepfan_blade")  # the blades reach furthest
    b.spots["tips"] = [list(spot(1.0, 0.4, HIGH)), R1]
    b.shine = dict(Primary=(0.75, 0.32), Secondary=(0.7, 0.38), Accent=(0.85, 0.25), Detail=(0.85, 0.42), Hardware=(0.65, 0.45))
    return b
