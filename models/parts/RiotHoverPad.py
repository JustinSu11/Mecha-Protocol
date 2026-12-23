"""Riot hover pad, "Downwash". A police helicopter's lift deck slung under the mech: a four-blade rotor in an open guard ring, the gearbox and two
turboshafts that drive it, the searchlight that hangs through the hub, and red and blue beacons. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#b81f1c",
    Secondary="#d8dce0",
    Accent="#f4b417",
    Hardware="#17191d",
    Detail="#b4bcc3",
    Copper="#c97b42",
    Red="#e0261c",
    Ivory="#eef0f2",
)
MESHES = {
    "Detail.Fan": [("fan", None)],
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary", "Ivory", "Detail"))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
# The searchlight's cold white, and the red of the beacons (the effect colors those apart).
GLOW = "#bfe8ff"
PLAIN = 9000
ROTOR_Z = -1.85


def lights(point, _facing):
    """Red beacons in front and behind, blue ones at the sides, orange deep in the exhausts and a warm white searchlight."""
    if point.z > 0.3 and point.xy.length > 7 and min(abs(point.x), abs(point.y)) < 1.5:
        return (1, 0.05, 0.03) if abs(point.y) > abs(point.x) else (0.05, 0.22, 1)
    if point.y < -5:
        return (1, 0.27, 0.04)
    return (1, 0.85, 0.65)


SHADES = {"Glow": lights}


def around(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def disc(q, ch, prof, sides=48, at=(0, 0)):
    """A lathed piece around an upright axis, from (z, radius) points."""
    z0, z1 = prof[0][0], prof[-1][0]
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), [((z - z0) / (z1 - z0), r) for z, r in prof], sides)


def band(q, ch, z0, z1, r0, r1, sides=64, c=0.12):
    q.turned(ch, (0, 0, z0), (0, 0, z1), ring(r0, r1, z1 - z0, c), sides)


def build():
    b = Remake("RiotHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main

    # the mount: a bolted deck plate with four lugs
    p.slab("Hardware", Matrix.Translation((0, 0, 3.0)), poly(8, 4.6, math.pi / 8), 0.7, 0.2)
    p.slab("Primary", Matrix.Translation((0, 0, 2.8)), poly(8, 4.95, math.pi / 8), 0.35, 0.1)
    boltring(p, (0, 0, 3.68), X, Y, 3.7, 8, 0.28)

    # the main gearbox: a ribbed casting, narrow at the neck, with a sight glass and oil lines
    disc(p, "Hardware", [(3.2, 2.8), (2.7, 2.9), (2.4, 2.2), (0.9, 2.3), (0.4, 3.3), (0.0, 3.3), (-0.2, 2.4), (-0.5, 2.2)], 40)
    for i in range(14):
        a = TAU * i / 14 + 0.11
        p.bent(
            "Detail",
            [around(a, 2.25, 2.35), around(a, 2.5, 1.5), around(a, 3.05, 0.55)],
            [0.24, 0.3, 0.24],
            0.45,
            around(a + math.pi / 2, 1),
        )
    band(p, "Accent", 0.05, 0.38, 3.0, 3.55, 40)
    boltring(p, (0, 0, 0.4), X, Y, 3.28, 16, 0.14)

    # two turboshafts lie along the sides: intake with a centre spike in front, a heat-stained pipe behind
    for s in (1, -1):
        cx, cz = s * 5.15, 1.75
        yy = lambda y: (cx, y, cz)
        spun(p, "Hardware", yy(-4.0), yy(4.3), [(0, 1.0), (0.04, 1.28), (0.96, 1.28), (1, 1.1)], 28)
        # red cowling in two halves with a white flash
        spun(p, "Primary", yy(-1.0), yy(3.2), [(0, 1.3), (0.05, 1.55), (0.45, 1.6), (0.95, 1.5), (1, 1.3)], 28)
        spun(p, "Secondary", yy(1.2), yy(1.9), [(0, 1.62), (0.2, 1.68), (0.8, 1.68), (1, 1.62)], 28)
        for y in (-1.0, 0.2, 3.2):
            spun(p, "Detail", yy(y - 0.14), yy(y + 0.14), ring(1.3, 1.7, 0.28, 0.06), 28)
        # intake: a bell lip, a mesh screen and the spike
        spun(p, "Secondary", yy(4.3), yy(5.6), [(0, 1.2), (0.3, 1.35), (0.7, 1.62), (0.9, 1.65), (1, 1.45), (0.95, 1.3), (0.35, 1.05)], 28)
        spun(p, "Accent", yy(5.0), yy(6.3), [(0, 0.55), (0.35, 0.5), (0.7, 0.3), (1, 0.06)], 18)
        for k in (-0.7, 0.0, 0.7):
            h = math.sqrt(1.45**2 - k * k)
            pipe(p, "Detail", [(cx + k, 5.55, cz - h), (cx + k, 5.75, cz), (cx + k, 5.55, cz + h)], 0.09, 6, 4)
            pipe(p, "Detail", [(cx - h, 5.55, cz + k), (cx, 5.75, cz + k), (cx + h, 5.55, cz + k)], 0.09, 6, 4)
        # compressor stage: rings of little cooling slots
        for y in (-3.3, -2.6, -1.9):
            spun(p, "Detail", yy(y), yy(y + 0.3), ring(1.2, 1.5, 0.3, 0.07), 28)
        # exhaust: a flared pipe turned outward, with a dark mouth and a glow deep in it
        tail = [Vector((cx, -4.0, cz)), Vector((cx + s * 0.1, -5.3, cz)), Vector((cx + s * 0.9, -6.6, cz - 0.1))]
        pipe(p, "Copper", tail, lambda t: 1.0 + 0.2 * t, 18, 6)
        d = (tail[2] - tail[1]).normalized()
        spun(p, "Hardware", tail[2] - d * 0.2, tail[2] + d * 0.45, ring(0.95, 1.45, 0.65, 0.12), 24)
        hot = b.node(f"hot{int(s > 0)}", (0, 0, 0), None, 0)
        spun(hot, "Glow", tail[2] - d * 0.1, tail[2] + d * 0.05, [(0, 0.8), (1, 0.8)], 20)
        b.spots[f"pipe{int(s > 0)}"] = [list(tail[2] + d * 0.6), list(d)]
        # fuel line, clamps and a data plate
        braid(
            p,
            [(cx - s * 1.0, -2.8, cz + 0.9), (cx - s * 1.7, -1.5, cz + 1.3), (cx - s * 2.3, 0, cz + 0.8), (s * 2.3, 0.7, 2.0)],
            0.2,
            "Red",
        )
        out = Vector((s * 0.8, 0, 0.6)).normalized()
        label(p, face(Vector((cx, -0.4, cz)) + out * 1.62, (0, s, 0), Vector((-s * 0.6, 0, 0.8)), out), 1.6, 1.0, "Accent", 3, 5 + s)
        stripes(p, face((cx + s * 1.6, 2.55, cz), (0, s, 0), Z, (s, 0, 0)), 0.95, 0.9, 3, "Accent")
        # the drive shaft cover to the gearbox
        pipe(p, "Detail", [(cx - s * 1.1, 0.3, cz), (s * 2.0, 0.1, 1.5)], 0.55, 14, 1)
        spun(p, "Accent", (cx - s * 1.7, 0.27, 1.7), (cx - s * 1.25, 0.3, 1.74), ring(0.45, 0.85, 0.45, 0.08), 18)
        # a saddle that carries the engine down to the struts
        for y in (-3.0, 2.6):
            p.slab("Hardware", frame((cx, y, 0.15), X, Y), box(-1.1, -0.35, 1.1, 0.35, 0.1), 0.55, 0.08)

    # four struts out to the guard ring, each with a brace and a gusset
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        p.bent(
            "Hardware",
            [e * 2.6 + Vector((0, 0, 0.15)), e * 6 + Vector((0, 0, 0.2)), e * 9.2 + Vector((0, 0, -0.1))],
            [1.25, 1.0, 1.4],
            0.5,
            t,
        )
        p.bent(
            "Primary",
            [e * 3.4 + Vector((0, 0, 0.55)), e * 6 + Vector((0, 0, 0.55)), e * 8.6 + Vector((0, 0, 0.4))],
            [0.6, 0.5, 0.6],
            0.25,
            t,
        )
        pipe(p, "Detail", [e * 2.5 + Vector((0, 0, 2.5)), e * 8.8 + Vector((0, 0, 0.3))], 0.24, 10, 1)
        for r in (4.2, 6.4):
            p.bolt(frame(e * r + Vector((0, 0, 0.66)), X, Y), 0, 0, 0, 0.2)

    # the guard ring: two rails all round, four short riot panels, and wide open bays between them so that the rotor shows from the side
    band(p, "Hardware", -0.15, 0.4, 8.95, 9.75)
    band(p, "Hardware", -3.45, -2.9, 8.95, 9.75)
    band(p, "Accent", -3.7, -3.45, 9.1, 9.65)
    for i in range(4):
        a = TAU * i / 4
        half = 0.25
        arc(p, "Primary", FLAT, 9.25, 9.85, a - half, a + half, -3.1, 0.15, 0.16, 16)
        arc(p, "Secondary", FLAT, 9.6, 9.97, a - half + 0.05, a + half - 0.05, -1.75, -1.0, 0.08, 16)
        # a lattice window in each panel, a yellow trim above and below
        for z in (-2.7, -0.35):
            arc(p, "Accent", FLAT, 9.65, 9.95, a - half + 0.07, a + half - 0.07, z - 0.1, z + 0.1, 0.05, 14)
        for k in (-1, 1):  # black end posts with bolts
            aa = a + k * half
            arc(p, "Hardware", FLAT, 9.05, 10.0, aa - 0.05, aa + 0.05, -3.55, 0.55, 0.12, 2)
            for z in (-2.9, -1.35, 0.1):
                e = around(aa, 1)
                p.bolt(face(e * 9.98 + Vector((0, 0, z)), around(aa + math.pi / 2, 1), Z, e), 0, 0, 0, 0.2)
        for k in (-0.11, 0.0, 0.11):
            e, t = around(a + k, 1), around(a + k + math.pi / 2, 1)
            p.slab("Hardware", face(e * 9.93 + Vector((0, 0, -1.375)), t, Z, e), box(-0.14, -0.38, 0.14, 0.38, 0.1), 0.1, 0.03)
    for i in range(4):
        a0 = TAU * (i + 0.5) / 4
        for k in (0.0,):  # one stay in the middle of each bay
            e = around(a0 + k, 9.35)
            pipe(p, "Detail", [e + Vector((0, 0, -3.0)), e + Vector((0, 0, 0.0))], 0.17, 8, 1)
            disc(p, "Accent", [(-1.75, 0.2), (-1.65, 0.32), (-1.35, 0.32), (-1.25, 0.2)], 10, (e.x, e.y))
    # a beacon on each panel, red in front and behind, blue at the sides: a black foot and a lens in a wire cage
    for i in range(4):
        x, y = around(TAU * (i + 1) / 4, 8.9).x, around(TAU * (i + 1) / 4, 8.9).y
        disc(p, "Hardware", [(0.3, 0.9), (0.75, 0.9), (0.85, 0.7)], 20, (x, y))
        lamp = b.node(f"beacon{i}", (0, 0, 0), None, 0)
        disc(lamp, "Glow", [(0.8, 0.62), (1.25, 0.66), (1.6, 0.45), (1.75, 0.15)], 18, (x, y))
        for k in range(4):
            u = around(TAU * k / 4 + 0.4, 0.72)
            pipe(p, "Detail", [(x + u.x, y + u.y, 0.75), (x + u.x, y + u.y, 1.45), (x, y, 1.9)], 0.08, 6, 4)
        b.spots[f"beacon{i}"] = [x, y, 1.3]

    # the mast runs down through the hub and carries the searchlight
    disc(p, "Detail", [(-0.5, 0.8), (-2.9, 0.8)], 20)
    disc(p, "Hardware", [(-2.45, 1.3), (-2.6, 2.0), (-3.0, 2.3), (-3.45, 2.45), (-3.5, 2.15)], 40)
    band(p, "Primary", -3.62, -3.02, 2.2, 2.65, 40, 0.14)
    band(p, "Accent", -3.82, -3.58, 1.85, 2.3, 40, 0.07)
    boltring(p, (0, 0, -3.66), X, -Vector(Y), 2.45, 12, 0.16)
    lamp = b.node("lens", (0, 0, 0), None, 0)
    disc(lamp, "Glow", [(-3.45, 1.85), (-3.62, 1.7), (-3.75, 1.2), (-3.83, 0.45)], 36)
    for k in (-0.62, 0.62):  # louvres over the lens
        h = math.sqrt(1.95**2 - k * k)
        pipe(p, "Hardware", [(-h, k, -3.62), (0, k, -3.92), (h, k, -3.62)], 0.11, 6, 5)

    # the rotor. Its swash plate and pitch links turn with it, above the blades
    f = b.node("fan", (0, 0, 0), None, 0.04)
    band(f, "Detail", -0.95, -0.62, 1.1, 2.35, 40, 0.08)
    band(f, "Hardware", -1.2, -0.95, 1.0, 2.05, 40, 0.06)
    band(f, "Hardware", -2.35, -1.35, 0.85, 1.9, 8, 0.2)
    band(f, "Accent", -2.5, -2.3, 1.0, 1.65, 24, 0.05)
    for i in range(4):
        a = TAU * i / 4 + 0.25
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        at = lambda r, side=0.0, z=ROTOR_Z: e * r + t * side + Vector((0, 0, z))
        # grip: a forged cuff between two hinge bolts
        spun(f, "Detail", at(1.6), at(3.4), [(0, 0.55), (0.1, 0.72), (0.25, 0.55), (0.75, 0.5), (0.85, 0.68), (1, 0.5)], 14)
        for r in (2.0, 3.05):
            disc(
                f,
                "Hardware",
                [(ROTOR_Z - 0.75, 0.3), (ROTOR_Z - 0.62, 0.42), (ROTOR_Z + 0.62, 0.42), (ROTOR_Z + 0.75, 0.3)],
                12,
                (at(r).x, at(r).y),
            )
        # pitch horn and pitch link up to the swash plate, lead-lag damper to the next arm
        f.bent("Detail", [at(2.6, 0.3), at(2.3, 1.15)], [0.5, 0.35], 0.25, e)
        pipe(f, "Secondary", [at(2.3, 1.1), at(1.9, 0.9, -0.75)], 0.17, 8, 1)
        pipe(f, "Accent", [at(3.0, -0.5), e.lerp(-t, 0.6).normalized() * 1.9 + Vector((0, 0, ROTOR_Z))], 0.26, 10, 1)
        # the blade: black root, white aerofoil with a steel leading edge, a yellow and red tip
        pitch = math.radians(25)
        wide = t * math.cos(pitch) + Vector(Z) * math.sin(pitch)
        up = e.cross(wide).normalized()
        if up.z < 0:
            up = -up

        def blade(ch, r0, r1, w0, w1, thick, shift=0.0, lift=0.0):
            f.bent(ch, [at(r0) + wide * shift + up * lift, at(r1) + wide * shift + up * lift], [w0, w1], thick, wide, 0.09)

        blade("Hardware", 3.3, 4.2, 1.1, 2.5, 0.36)
        blade("Ivory", 4.15, 7.2, 2.6, 2.6, 0.26)
        blade("Accent", 7.15, 7.75, 2.62, 2.62, 0.3)
        blade("Red", 7.7, 8.55, 2.62, 2.3, 0.3)
        blade("Detail", 4.3, 7.15, 0.36, 0.36, 0.34, 1.14)
        blade("Hardware", 4.3, 7.0, 0.2, 0.2, 0.34, -0.7)
        for r in (4.45, 4.95):
            disc(f, "Accent", [(ROTOR_Z - 0.25, 0.2), (ROTOR_Z + 0.25, 0.2)], 8, (at(r).x, at(r).y))
    chips(p, 24, 4, "Primary")
    b.shine = dict(
        Primary=(0.4, 0.3),
        Secondary=(0.45, 0.34),
        Accent=(0.5, 0.32),
        Detail=(0.9, 0.24),
        Hardware=(0.6, 0.42),
        Copper=(0.95, 0.3),
        Red=(0.4, 0.3),
        Ivory=(0.1, 0.55),
    )
    return b
