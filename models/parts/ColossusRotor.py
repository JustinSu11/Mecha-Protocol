"""Colossus rotor, "Titan's Orrery", set Titan. A giant's machine: bronze gearwheels like the Antikythera mechanism turn against
each other in an open drum, with warm light between them, and five heavy blades like a trireme's oars turn above. It stands on the
mech (-z)."""

from kit.remake import *  # noqa: F403
from kit.specials import balance, meshes

GRADE = "Colossus"
PAINTS = dict(
    Primary="#0f2a58", Secondary="#4a2c17", Accent="#98571a", Gold="#c8912c", Hardware="#17120e", Detail="#b4a688", Ivory="#e6dcc4"
)
GLOW = "#ffc24a"
MESHES = meshes({"Primary.Fan": [("fan*", None), ("keepfan*", None), ("keepkeepfan*", None)], "Accent.HaloA": [("wheel", None)]})
PLAIN = 11000

BLADE_Z = 4.2
WHEEL_Z = -3.6
# Half widths of an oar blade along its way out: x, the leading side, the trailing side.
OAR = ((15.6, 1.2, -1.2), (17.0, 2.0, -2.5), (20.0, 2.6, -3.7), (24.0, 3.0, -4.7), (27.5, 3.2, -5.1), (29.0, 2.6, -4.6), (29.7, 1.0, -3.0))


def P3(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def sides_at(x):
    for a, b in zip(OAR, OAR[1:]):
        if x <= b[0]:
            k = max(0, (x - a[0]) / (b[0] - a[0]))
            return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
    return OAR[-1][1:]


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=48):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def gear(q, ch, r, teeth, z, thick_, deep, turn=0.0):
    """The pointed teeth of a hand-filed bronze wheel, round a rim of radius r."""
    for i in range(teeth):
        a = TAU * i / teeth + turn
        w = math.pi / teeth
        pts = [P3(a - w * 0.82, r - 0.15), P3(a - w * 0.18, r + deep), P3(a + w * 0.18, r + deep), P3(a + w * 0.82, r - 0.15)]
        q.loft(ch, FLAT, [[(p.x, p.y, z + dz) for p in pts] for dz in (-thick_ / 2, thick_ / 2)])


def oar(q, fine, flat):
    """One blade, along +x: a round loom with a leather sleeve, and a broad bronze-bound blade."""
    z = BLADE_Z
    # the loom and its leather sleeve where the thole pin would hold it
    spun(q, "Secondary", (6.5, 0, z), (17.8, 0, z), [(0, 1.15), (0.55, 0.95), (1, 0.7)], 16)
    spun(q, "Hardware", (9.0, 0, z), (12.2, 0, z), [(0, 1.05), (0.15, 1.22), (0.85, 1.22), (1, 1.05)], 12)
    coil(fine, "Hardware", (9.0, 0, z), (12.2, 0, z), 1.2, 7, 0.22, 6, 14)
    for x, r in ((8.3, 1.75), (12.3, 1.55), (15.4, 1.35)):
        spun(q, "Gold", (x, 0, z), (x + 0.6, 0, z), [(0, r - 0.25), (0.3, r), (0.7, r), (1, r - 0.25)], 20)
    lug(q, Vector((6.7, -1.6, z)), Vector((6.7, 1.6, z)), 0.85)
    for s in (-1, 1):
        q.slab(
            "Accent",
            frame((0, 0, z + s * 1.15 - 0.22), X, Y),
            [(4.6, -1.5), (7.2, -1.2), (7.8, 0), (7.2, 1.2), (4.6, 1.5)],
            0.44,
            0.12,
            both=True,
        )
    # the blade: thick along the middle, thin at both edges
    xs = sorted({r[0] for r in OAR} | {18.5, 22.0, 26.0})
    rings = []
    for x in xs:
        a, b = sides_at(x)
        h = 0.7 - 0.45 * (x - 15.6) / 14
        rings.append(
            [
                (x, a, z),
                (x, a * 0.55, z + h * 0.75),
                (x, 0, z + h),
                (x, b * 0.55, z + h * 0.75),
                (x, b, z),
                (x, b * 0.55, z - h * 0.6),
                (x, 0, z - h),
                (x, a * 0.55, z - h * 0.6),
            ]
        )
    flat.loft("Primary", FLAT, rings)
    high = lambda x, k: z + (0.7 - 0.45 * (x - 15.6) / 14) * (1.0 if k == 0 else 0.75 if abs(k) < 0.6 else 0.1)
    for k, side in ((1.0, 1), (-1.0, 0)):  # bronze binding round the edge
        pts = [(x, sides_at(x)[0 if k > 0 else 1], z) for x in xs]
        pipe(flat, "Accent", pts, lambda t: 0.55 - 0.2 * t, 5, 1)
    # the gilt midrib, and bronze straps riveted across the planks
    pipe(flat, "Gold", [(x, 0, high(x, 0) + 0.1) for x in xs[:-1]], lambda t: 0.5 - 0.2 * t, 5, 1)
    for x in (18.8, 22.2, 25.4):
        a, b = sides_at(x)
        pts = [
            (x, a + 0.1, z),
            (x, a * 0.55, high(x, 0.55) + 0.1),
            (x, 0, high(x, 0) + 0.12),
            (x, b * 0.55, high(x, 0.55) + 0.1),
            (x, b - 0.1, z),
        ]
        flat.bent("Accent", pts, [1.0, 1.0, 1.0, 1.0, 1.0], 0.35, (1, 0, 0))
        for y, k in ((a * 0.62, 0.55), (b * 0.62, 0.55), (b * 0.32, 0.3)):
            fine.rivet(Matrix.Translation((x, y, high(x, k) + 0.3)), 0, 0, 0, 0.3)
    # plank seams
    for k in (0.33, 0.68):
        pipe(fine, "Hardware", [(x, sides_at(x)[1] * k, high(x, k * 0.9) + 0.02) for x in xs[1:-1]], 0.13, 5, 1)
    # the sheath on the tip
    tip = [
        (27.2, sides_at(27.2)[0] + 0.3),
        (29.2, 2.9),
        (30.0, 1.0),
        (30.0, -2.9),
        (29.2, -4.8),
        (27.2, sides_at(27.2)[1] - 0.3),
        (28.0, -1.0),
    ]
    flat.slab("Accent", frame((0, 0, z - 0.55), X, Y), [Vector(p) for p in tip], 1.1, 0.3, both=True)
    pipe(flat, "Gold", [(x, y, z + 0.6) for x, y in tip[:5]], 0.3, 6, 1)


def build():
    b = Remake("ColossusRotor", (60, 60, 20), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.15, 0.6), Secondary=(0.75, 0.45), Accent=(0.8, 0.45), Gold=(0.82, 0.46), Hardware=(0.6, 0.45), Detail=(0.5, 0.45)
    )
    p = b.main
    p.bevel = 0.05
    fine = b.node("fine", soft=0, ornament=True)  # rivets and windings, only close up
    crown = b.node("keepcrown", soft=0)  # the sun on top, which the plain model keeps whole
    # ---- the foot and the drum's floor
    p.slab("Hardware", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.6), 0.8, 0.22)
    zring(p, "Secondary", -9.4, -8.3, 0.9, 12.8, 0.28, 64)
    zring(p, "Accent", -9.15, -8.55, 12.6, 13.3, 0.12, 64)
    zring(p, "Gold", -8.35, -8.05, 11.4, 11.9, 0.08, 64)
    zring(p, "Gold", -8.35, -8.05, 4.4, 4.9, 0.08, 48)
    for i in range(30):  # warm light in slots round the floor
        a = TAU * i / 30
        out, side = P3(a, 1), P3(a + math.pi / 2, 1)
        p.slab(
            "Glow",
            frame(out * 8.2 + Vector((0, 0, -8.34)), out, side),
            [(-2.6, -0.28), (2.6, -0.55), (2.6, 0.55), (-2.6, 0.28)],
            0.24,
            0.05,
        )
    # ---- the pillars of the drum, like the posts of a watch, and the open ring they carry
    for i in range(6):
        a = TAU * i / 6 + 0.25
        base = P3(a, 12.3, -8.4)
        spun(
            p,
            "Accent",
            base,
            base + Vector((0, 0, 7.6)),
            [(0, 1.15), (0.08, 1.15), (0.12, 0.65), (0.35, 0.9), (0.5, 0.55), (0.82, 0.7), (0.88, 1.0), (1, 1.0)],
            16,
        )
        for z in (-8.0, -1.4):
            spun(p, "Gold", base + Vector((0, 0, z + 8.4)), base + Vector((0, 0, z + 9.0)), [(0, 1.25), (0.5, 1.45), (1, 1.25)], 16)
        spun(p, "Glow", base + Vector((0, 0, 8.2)), base + Vector((0, 0, 9.0)), [(0, 0.55), (0.6, 0.5), (1, 0.15)], 12)
    zring(p, "Secondary", -1.4, -0.55, 11.6, 13.0, 0.2, 64)
    zring(p, "Gold", -0.7, -0.35, 11.9, 12.5, 0.08, 64)
    zring(p, "Primary", -1.25, -0.7, 12.7, 13.3, 0.1, 64)  # a band of blue enamel
    for i in range(24):
        a = TAU * i / 24
        fine.bolt(frame(P3(a, 12.2, -0.4), X, Y), 0, 0, 0, 0.24, "Detail")
    # ---- two small upright wheels on the rim that look to drive the great one
    for i in (1, 4):
        a = TAU * i / 6 + 0.25 + TAU / 12
        out, side, up = P3(a, 1), P3(a + math.pi / 2, 1), Vector((0, 0, 1))
        c = out * 13.3 + Vector((0, 0, -5.0))
        f = frame(c, side, up)
        for k in range(36):
            t0 = TAU * k / 36
            ring = [(math.cos(t0 + TAU * j / 36) * r, math.sin(t0 + TAU * j / 36) * r) for r, j in ((2.5, 0), (3.15, 0.5), (2.5, 1))]
            p.slab("Gold", f, ring + [(math.cos(t0) * 2.0, math.sin(t0) * 2.0)][::-1], 0.6, 0.08)
        for k in range(4):
            t0 = TAU * k / 4 + 0.4
            p.bent(
                "Accent",
                [c + out * 0.3, c + out * 0.3 + side * math.cos(t0) * 2.3 + up * math.sin(t0) * 2.3],
                [0.7, 0.55],
                0.45,
                side * -math.sin(t0) + up * math.cos(t0),
            )
        spun(p, "Secondary", c - out * 1.3, c + out * 0.9, [(0, 0.9), (0.6, 0.85), (0.8, 0.6), (1, 0.4)], 14)
        p.bent(
            "Secondary",
            [out * 12.4 + Vector((0, 0, -8.6)), c - out * 0.9 + Vector((0, 0, -2.0)), c - out * 0.9],
            [1.8, 1.2, 1.1],
            0.7,
            side,
        )
    # ---- the heart: a lantern of light round the mast, caged in bronze
    spun(p, "Glow", (0, 0, -8.2), (0, 0, -4.8), [(0, 2.5), (0.5, 2.9), (1, 2.3)], 28)
    for i in range(8):
        a = TAU * i / 8
        pipe(p, "Secondary", [P3(a, 2.75, -8.3), P3(a, 3.3, -6.5), P3(a, 2.5, -4.6)], 0.32, 6, 4)
    zring(p, "Gold", -4.9, -4.4, 1.6, 2.8, 0.1, 32)
    # ---- the swash plate on its jacks, above the great wheel
    zring(p, "Accent", -0.2, 0.45, 1.7, 4.2, 0.18)
    for i in range(3):
        a = TAU * i / 3 + 0.25 + TAU / 6
        p.bent("Secondary", [P3(a, 11.9, -0.9), P3(a, 7.0, -0.5), P3(a, 3.9, 0.1)], [1.3, 1.0, 0.9], 0.6, P3(a + math.pi / 2, 1))
        p.piston(P3(a + 0.35, 5.2, -0.6), P3(a + 0.1, 3.9, 0.6), 0.4, 0.45)
    # ---- the sun on top stands still: a gilt boss with rays, on a spindle through the hub
    spun(crown, "Hardware", (0, 0, -0.2), (0, 0, 7.4), [(0, 1.0), (1, 1.0)], 20)
    spun(crown, "Secondary", (0, 0, 7.0), (0, 0, 7.9), [(0, 2.2), (0.4, 3.2), (1, 2.9)], 40)
    spun(crown, "Glow", (0, 0, 7.85), (0, 0, 9.3), [(0, 1.85), (0.35, 1.65), (0.7, 1.15), (0.92, 0.6), (1, 0.15)], 36)
    for i in range(16):
        a = TAU * i / 16
        long = 4.7 if i % 2 == 0 else 3.7
        q0, q1, q2 = P3(a - 0.13, 2.1), P3(a, long), P3(a + 0.13, 2.1)
        crown.loft("Gold", FLAT, [[(v.x, v.y, 7.7) for v in (q0, q1, q2)], [(v.x, v.y, z) for v, z in ((q0, 8.15), (q1, 7.95), (q2, 8.15))]])

    # ======== what spins: the hub, its pinion and the five oars ========
    f = b.node("fan", soft=0)
    zring(f, "Hardware", -7.8, 1.4, 1.15, 1.75, 0.12, 24)
    # the lower wheel on the mast turns against the great one above it
    zring(f, "Gold", -6.9, -6.3, 5.2, 6.4, 0.14, 48)
    gear(f, "Gold", 6.4, 40, -6.6, 0.5, 0.75)
    zring(f, "Gold", -6.9, -6.2, 1.6, 2.6, 0.1, 24)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        f.bent("Accent", [P3(a, 2.4, -6.6), P3(a, 5.4, -6.6)], [1.3, 0.8], 0.45, P3(a + math.pi / 2, 1))
    zring(f, "Accent", 0.6, 1.3, 2.0, 4.0, 0.16)
    trim = b.node("fanfine", soft=0, ornament=True)
    flat = b.node("keepfan_blade", soft=0)  # the blades themselves, whole on every mech
    # the hub: a temple drum, fluted, with a wreath of gold round it
    spun(f, "Secondary", (0, 0, 1.3), (0, 0, 7.0), [(0, 4.2), (0.1, 5.9), (0.2, 5.5), (0.8, 5.0), (0.9, 5.6), (1, 4.6)], 40)
    for i in range(20):
        a = TAU * i / 20
        pipe(f, "Accent", [P3(a, 5.6, 2.5), P3(a, 5.2, 4.2), P3(a, 5.1, 5.9)], 0.42, 6, 3)
    for z, r in ((2.0, 5.95), (6.4, 5.55)):
        zring(f, "Gold", z, z + 0.55, r - 0.6, r + 0.15, 0.14, 48)
    zring(b.node("keepfan_face", soft=0), "Detail", 6.9, 7.15, 3.0, 4.5, 0.06, 28)
    for i in range(5):
        a = TAU * i / 5
        with f.placed(Matrix.Rotation(a, 4, "Z")):
            with trim.placed(Matrix.Rotation(a, 4, "Z")), flat.placed(Matrix.Rotation(a, 4, "Z")):
                oar(f, trim, flat)
            spun(f, "Detail", (3.3, 2.1, 0.9), (6.4, 2.3, 3.0), [(0, 0.3), (1, 0.3)], 10)
            f.bent("Gold", [(6.6, 0.6, BLADE_Z - 0.8), (6.4, 2.3, BLADE_Z - 1.2)], [0.9, 0.7], 0.5, (0, 0, 1))
    balance(b, "keepfan_blade")  # the blades reach furthest

    # ======== the great wheel: Antikythera's four-spoked bronze, turning the other way ========
    w = b.node("wheel", soft=0)
    zring(w, "Accent", WHEEL_Z - 0.55, WHEEL_Z + 0.55, 8.9, 10.7, 0.2, 64)
    gear(w, "Accent", 10.7, 56, WHEEL_Z, 0.9, 1.05)
    zring(w, "Gold", WHEEL_Z + 0.45, WHEEL_Z + 0.8, 9.5, 10.0, 0.1, 64)
    zring(w, "Gold", WHEEL_Z - 0.6, WHEEL_Z + 0.8, 3.2, 4.5, 0.15, 40)
    for i in range(4):
        a = TAU * i / 4
        side = P3(a + math.pi / 2, 1)
        pts = [P3(a, 4.3, WHEEL_Z), P3(a, 6.6, WHEEL_Z), P3(a, 9.1, WHEEL_Z)]
        w.bent("Accent", pts, [3.3, 1.9, 3.1], 0.85, side)
        w.bent("Gold", [v + Vector((0, 0, 0.45)) for v in pts], [0.9, 0.5, 0.9], 0.3, side)
        for r in (5.0, 8.3):
            spun(w, "Detail", P3(a, r, WHEEL_Z + 0.4), P3(a, r, WHEEL_Z + 1.0), [(0, 0.55), (0.6, 0.5), (1, 0.25)], 10)
        # a little wheel rides between two spokes
        c = P3(a + TAU / 8, 6.6, WHEEL_Z)
        w.bent("Secondary", [P3(a + TAU / 8, 9.2, WHEEL_Z), c], [1.0, 0.9], 0.5, P3(a + TAU / 8 + math.pi / 2, 1))
        zring_at = lambda ch, z0, z1, r0, r1, c=c: w.loft(
            ch,
            FLAT,
            [
                [tuple(c + P3(TAU * k / 24, r, z - WHEEL_Z)) for k in range(24)]
                for z, r in ((z0, r0), (z0, r1), (z1, r1), (z1, r0), (z0, r0))
            ],
            False,
        )
        zring_at("Gold", WHEEL_Z - 0.2, WHEEL_Z + 0.55, 1.2, 1.9)
        for k in range(18):
            t0 = TAU * k / 18
            pts2 = [c + P3(t0 - 0.13, 1.8), c + P3(t0, 2.45), c + P3(t0 + 0.13, 1.8)]
            w.loft("Gold", FLAT, [[(v.x, v.y, z) for v in pts2] for z in (WHEEL_Z - 0.15, WHEEL_Z + 0.45)])
        spun(w, "Detail", c + Vector((0, 0, -0.3)), c + Vector((0, 0, 0.95)), [(0, 0.6), (0.7, 0.55), (1, 0.3)], 10)
        for k in range(3):
            w.bent("Gold", [c, c + P3(TAU * k / 3 + a, 1.4)], [0.5, 0.4], 0.35, P3(TAU * k / 3 + a + math.pi / 2, 1))
    return b
