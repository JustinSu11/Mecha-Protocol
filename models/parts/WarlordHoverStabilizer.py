"""Warlord hover stabilizer, "War Compass" (Night Raid). A raider's compass in a gimbal ring: a wide shallow bowl armored in black
iron war plates, and in it a big raised indigo card with an amber star that swings and hunts for north"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#1a1486",
    Secondary="#3a3644",
    Accent="#d86a0c",
    Hardware="#1d1a22",
    Gold="#eda425",
    Ivory="#efe4c6",
    Red="#c42b30",
    Copper="#ff8a12",
    Detail="#c9c3cf",
)
MESHES = {
    "Primary.HaloA": [("card*", None)],
    "Secondary": [("*", ("Secondary", "Primary"))],
    "Accent": [("*", ("Accent", "Gold", "Ivory", "Red", "Copper", "Detail"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 9000
# The card is a shallow cone, so that it shows from the side too: its rim, and how much it rises for each stud towards the middle.
RIM_R, RIM_Z, RISE = 4.25, 0.5, 0.52
TILT = math.atan(RISE)
# The gimbal ring hangs tipped on the two trunnions of the bowl, so that it shows as a ring of its own from every side.
SWUNG = Matrix.Translation((0, 0, -1.05)) @ Matrix.Rotation(0.2, 4, "X") @ Matrix.Translation((0, 0, 1.05))


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def on(a, r, lift=0.0, side=0.0):
    """A point over the card: at angle a and radius r, `side` studs to the left of that line and `lift` off the surface."""
    out = P2(a, math.sin(TILT)) + Vector((0, 0, math.cos(TILT)))
    return P2(a, r, RIM_Z + (RIM_R - r) * RISE) + P2(a + math.pi / 2, side) + out * lift


def zt(q, ch, prof, n=56, turn=0.0, place=FLAT):
    """A lathed ring around the mount axis from (z, r) points."""
    q.loft(
        ch,
        place,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def point(q, a, tip, wide, ridge, lift):
    """One point of the star: two facets, light and dark, over a raised ridge."""
    stations = [(0.45, 0.55), (1.35, 1.0), (tip * 0.62, 0.52), (tip, 0.03)]
    for side, ch in ((1, "Gold"), (-1, "Accent")):
        rings = []
        for r, w in stations:
            ring3 = [on(a, r, lift, side * wide * w), on(a, r, lift + ridge * (0.3 + 0.7 * w)), on(a, r, lift - 0.08)]
            rings.append([tuple(v) for v in (ring3 if side > 0 else ring3[::-1])])
        q.loft(ch, FLAT, rings)


def build():
    b = Remake("WarlordHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the collar: short and thick, black iron with two gold bands, buttress blocks and bolt heads
    zt(p, "Hardware", [(-6, 0.4), (-6, 3.45), (-5.75, 3.6), (-4.5, 3.25), (-4.15, 2.7), (-4.15, 0.4)])
    for z, r in ((-5.6, 3.72), (-4.55, 3.42)):
        zt(p, "Gold", [(z - 0.14, r - 0.45), (z - 0.14, r), (z, r + 0.1), (z + 0.14, r), (z + 0.14, r - 0.45)])
    for i in range(8):
        a = TAU * i / 8
        arc(p, "Secondary", FLAT, 3.1, 3.85, a - 0.24, a + 0.24, -5.45, -4.75, 0.14, 4)
        e = P2(a, 1)
        p.bolt(face(e * 3.86 + Vector((0, 0, -5.1)), P2(a + math.pi / 2, 1), Z, e), 0, 0, 0, 0.27)
    # the yoke: four forged arms from the collar to the gimbal ring, each with a strut
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        v = lambda r, z: e * r + Vector((0, 0, z))
        high = (SWUNG @ v(5.45, -1.05)).z
        p.bent("Hardware", [v(2.6, -4.9), v(4.3, -4.45), v(5.35, high - 1.8), v(5.5, high - 0.1)], [1.2, 1.0, 0.9, 1.0], 0.55, t, 0.14)
        p.bent("Gold", [v(3.0, -4.6), v(4.45, -4.1), v(5.4, high - 1.7), v(5.75, high - 0.3)], [0.3, 0.26, 0.24, 0.22], 0.2, t, 0.05)
        p.piston(v(2.4, -4.3), v(5.05, high - 0.9), 0.24, 0.32)
    # the gimbal ring: a heavy iron hoop with gold lips and studs, and amber night marks
    zt(p, "Hardware", [(-1.6, 5.3), (-1.6, 5.72), (-1.38, 5.92), (-0.72, 5.92), (-0.5, 5.72), (-0.5, 5.3)], 72, place=SWUNG)
    for z in (-1.62, -0.48):
        zt(p, "Gold", [(z - 0.09, 5.4), (z - 0.09, 5.78), (z + 0.09, 5.78), (z + 0.09, 5.4)], 72, place=SWUNG)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        f = SWUNG @ face(e * 5.88 + Vector((0, 0, -1.05)), t, Z, e)
        p.slab("Accent", f, poly(4, 0.56, 0), 0.14, 0.04)
        lamp = b.node(f"lamp{i}")
        lamp.slab("Glow", f @ Matrix.Translation((0, 0, 0.08)), poly(4, 0.36, 0), 0.16, 0.03)
    for i in range(16):
        e = P2(TAU * i / 16, 1)
        if i % 2 == 0:
            trim.rivet(SWUNG @ face(e * 5.92 + Vector((0, 0, -1.05)), P2(TAU * i / 16 + math.pi / 2, 1), Z, e), 0, 0, 0, 0.17)
    # the two trunnions that the bowl swings on, and two on the yoke side of the ring
    for s in (-1, 1):
        spun(p, "Gold", (s * 4.2, 0, -1.05), (s * 5.45, 0, -1.05), ring(0, 0.55, 0.85, 0.12), 20)
        spun(p, "Secondary", (s * 5.75, 0, -1.05), (s * 6.0, 0, -1.05), [(0, 0.62), (0.7, 0.55), (1, 0.3)], 8)
    # the bowl: wide and shallow, black iron with war plates lapped around it
    zt(
        p,
        "Hardware",
        [(-4.2, 0.4), (-4.2, 2.2), (-3.3, 3.4), (-2.0, 4.2), (-0.3, 4.4), (0.4, 4.4), (0.4, 4.2), (-0.4, 3.95), (-0.9, 0.4)],
    )
    for i in range(12):
        a = TAU * i / 12
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        v = lambda r, z: e * r + Vector((0, 0, z))
        p.bent("Gold", [v(2.35, -4.05), v(3.4, -3.25), v(4.25, -2.0), v(4.47, -0.5)], [0.35, 1.7, 2.25, 2.3], 0.16, t, 0.04)
        p.bent("Secondary", [v(2.45, -3.98), v(3.52, -3.2), v(4.35, -1.98), v(4.57, -0.55)], [0.25, 1.4, 1.95, 2.0], 0.22, t, 0.07)
        p.bent("Hardware", [v(3.1, -3.55), v(4.53, -2.0), v(4.75, -0.85)], [0.2, 0.42, 0.3], 0.2, t, 0.05)
        for dx in (-0.66, 0.66):
            trim.rivet(face(v(4.7, -1.0) + t * dx, t, Z, e), 0, 0, 0, 0.15)
    # the rim: a deep gold bezel with iron studs, the indigo light well inside it
    zt(p, "Gold", [(-0.2, 4.35), (-0.2, 4.6), (0.1, 4.7), (0.5, 4.64), (0.62, 4.5), (0.5, 4.36), (0.3, 4.36)], 72)
    for i in range(24):
        a = TAU * i / 24
        trim.bolt(face(P2(a, 4.52, 0.56), P2(a, 1), P2(a + math.pi / 2, 1), Z), 0, 0, 0, 0.13)
    zt(p, "Glow", [(0.28, 4.23), (0.28, 4.4), (0.52, 4.4), (0.52, 4.23)], 72)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        e = P2(a, 1)
        f = face(e * 4.48 + Vector((0, 0, -1.25)), P2(a + math.pi / 2, 1), Z, e)
        p.slab("Glow", f, [(-0.1, -0.75), (0.1, -0.75), (0.16, 0.5), (-0.16, 0.5)], 0.22, 0.02)
    # the card: indigo, a gold degree ring, the eight points of the amber star, and the north mark
    c = b.node("card", (0, 0, 0))
    zt(c, "Primary", [(0.2, 4.28), (RIM_Z, RIM_R), (RIM_Z + (RIM_R - 0.3) * RISE, 0.3), (0.2, 0.3)], 72)
    for r, w in ((4.17, 0.09), (3.38, 0.06)):
        z = RIM_Z + (RIM_R - r) * RISE
        zt(c, "Gold", [(z - w * 0.4, r + w), (z + 0.12, r + w * 0.6), (z + w * RISE + 0.12, r - w), (z, r - w)], 72)
    for i in range(32):
        if i % 4:
            a = TAU * i / 32
            wide = 0.09 if i % 2 else 0.15
            c.loft(
                "Ivory",
                FLAT,
                [[tuple(on(a, r, k, s)) for s, k in ((wide, 0), (0, 0.14), (-wide, 0), (0, -0.05))] for r in (3.5, 4.04)],
            )
    for i in range(4):
        a = TAU * i / 4 - math.pi / 2
        point(c, a, 4.25, 0.9, 0.5, 0.14)
        point(c, a + math.pi / 4, 3.3, 0.66, 0.32, 0.06)
    n = -math.pi / 2
    c.loft(
        "Red",
        FLAT,
        [
            [tuple(on(n, r, k, s)) for s, k in ((w, 0.45), (0, 0.8), (-w, 0.45), (0, 0.35))]
            for r, w in ((2.4, 0.04), (3.15, 0.5), (4.15, 0.03))
        ],
    )
    top = RIM_Z + RIM_R * RISE
    zt(c, "Gold", [(top - 0.5, 0.1), (top - 0.5, 1.0), (top - 0.1, 0.95), (top + 0.1, 0.55), (top + 0.1, 0.1)], 32)
    spun(c, "Copper", (0, 0, top), (0, 0, top + 0.75), [(0, 0.55), (0.4, 0.5), (0.75, 0.32), (1, 0.04)], 8)
    b.shine = dict(
        Primary=(0.35, 0.3),
        Secondary=(0.75, 0.36),
        Accent=(0.6, 0.3),
        Gold=(0.75, 0.32),
        Hardware=(0.6, 0.45),
        Ivory=(0.1, 0.5),
        Red=(0.2, 0.4),
        Copper=(0.3, 0.3),
    )
    chips(p, 40, 3, "Hardware", 0.7)
    return b


def night(point, _facing):
    """The marks on the gimbal ring are amber, the light in the bowl is indigo."""
    return (1.0, 0.55, 0.08) if math.hypot(point.x, point.y) > 5.4 else (0.3, 0.27, 1.0)


SHADES = {"Glow": night}
