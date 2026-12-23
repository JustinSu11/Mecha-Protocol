"""Warlord hover stabilizer, "War Compass" (Night Raid). A raider's gimbal compass, open: a flat indigo star card tipped 30 degrees,
and around it a big war hoop that stands far up behind it, carried by two forged arms"""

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
    "Accent.HaloB": [("hoop*", None)],
    "Secondary": [("*", ("Secondary", "Primary"))],
    "Accent": [("*", ("Accent", "Gold", "Ivory", "Red", "Copper", "Detail"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 9000
# The card: its middle, how far it tips towards the front, and its radius.
CARD = Vector((0, 0, -0.45))
TIP = Matrix.Rotation(math.radians(30), 4, "X")
CARD_R = 4.0
# The hoop: the height of its two trunnions, how steep it stands, and its radius.
HIGH = 0.45
STEEP = Matrix.Rotation(math.radians(54), 4, "X")
HOOP = 5.3


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=64, place=FLAT):
    """A lathed ring around an upright axis from (z, r) points."""
    q.loft(ch, place, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)


def point(q, a, tip, wide, ridge, lift):
    """One point of the star: two flat facets, light and dark, over a low ridge."""
    for side, ch in ((1, "Gold"), (-1, "Accent")):
        rings = []
        for r, w in ((0.35, 0.6), (1.2, 1.0), (tip * 0.62, 0.5), (tip, 0.02)):
            left = P2(a + math.pi / 2, side * wide * w)
            ring3 = [P2(a, r, lift) + left, P2(a, r, lift + ridge * (0.3 + 0.7 * w)), P2(a, r, lift - 0.08)]
            rings.append([tuple(v) for v in (ring3 if side > 0 else ring3[::-1])])
        q.loft(ch, TIP, rings)


def build():
    b = Remake("WarlordHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the mount: a low eight sided iron plate with gold bands, bolts and raider teeth
    zt(p, "Hardware", [(-6, 0.3), (-6, 3.0), (-5.7, 3.25), (-4.9, 3.0), (-4.5, 2.2), (-4.5, 0.3)], 8)
    zt(p, "Gold", [(-5.55, 2.8), (-5.55, 3.34), (-5.3, 3.34), (-5.3, 2.8)], 8)
    zt(p, "Secondary", [(-4.55, 0.3), (-4.55, 1.9), (-4.1, 1.5), (-4.1, 0.3)], 8)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab(
            "Secondary",
            face(e * 3.0 + Vector((0, 0, -5.25)), t, Z, e),
            [(-0.75, -0.6), (0.75, -0.6), (0.6, 0.4), (0, 0.9), (-0.6, 0.4)],
            0.3,
            0.08,
        )
        p.bolt(face(e * 3.2 + Vector((0, 0, -5.45)), t, Z, e), 0, 0, 0, 0.24)
    # three rams that hold the card from below
    under = lambda x, y, z: CARD + TIP @ Vector((x, y, z))
    for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6):
        p.piston(P2(a, 1.5, -4.4), under(math.cos(a) * 2.3, math.sin(a) * 2.3, -0.9), 0.3, 0.42)
    spun(p, "Gold", (0, 0, -4.2), tuple(under(0, 0, -1.3)), [(0, 0.9), (0.3, 0.5), (0.8, 0.45), (1, 0.8)], 12)
    # two forged arms, out past the hoop, with a spur, a gold back and a hose
    for s in (-1, 1):
        v = lambda x, y, z: Vector((s * x, y, z))
        path = [v(2.3, 0, -5.0), v(4.5, 0, -4.4), v(5.75, 0, -2.5), v(5.75, 0, HIGH + 0.3)]
        p.bent("Hardware", path, [1.7, 1.45, 1.05, 1.3], 0.5, Y, 0.12)
        p.bent("Gold", [c + Vector((s * 0.24, 0, 0)) for c in path], [0.4, 0.36, 0.3, 0.34], 0.16, Y, 0.04)
        p.horn("Secondary", [v(5.4, 0, -3.4), v(5.9, 0, -3.9), v(5.95, 0, -5.0)], [0.45, 0.28, 0.03], 8)
        pipe(p, "Copper", [v(2.2, 1.1, -4.9), v(4.6, 1.0, -3.8), v(5.5, 0.6, -1.6)], 0.14, 6, 1)
        spun(p, "Gold", (s * 4.0, 0, HIGH - 0.45), (s * 6.0, 0, HIGH), [(0, 0.34), (0.75, 0.34), (0.76, 0.75), (1, 0.5)], 12)
    # the pan of the card: thin and flat, black iron with a gold bezel and the indigo light in its rim
    pan = [(-1.35, 0.3), (-1.2, 1.8), (-0.6, 3.9), (-0.3, 4.3), (0.0, 4.3), (-0.3, 0.3)]
    at = Matrix.Translation(CARD) @ TIP
    zt(p, "Hardware", pan, 64, at)
    zt(p, "Gold", [(-0.35, 4.2), (-0.35, 4.5), (-0.05, 4.62), (0.3, 4.45), (0.2, 4.22)], 64, at)
    zt(p, "Glow", [(0.2, 4.08), (0.2, 4.24), (0.38, 4.24), (0.38, 4.08)], 64, at)
    for i in range(16):
        a = TAU * i / 16
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.bent(
            "Secondary",
            [under(*(e * 1.6 + Vector((0, 0, -1.3)))), under(*(e * 3.9 + Vector((0, 0, -0.72))))],
            [0.2, 0.55],
            0.14,
            TIP.to_3x3() @ t,
            0.04,
        )
    # its back: a gold ring over the ribs and the indigo light under it
    zt(p, "Gold", [(-1.14, 2.5), (-1.14, 2.95), (-0.86, 3.05), (-0.86, 2.55)], 64, at)
    zt(p, "Glow", [(-1.3, 1.75), (-1.3, 2.05), (-1.1, 2.1), (-1.1, 1.8)], 64, at)
    for i in range(20):
        a = TAU * i / 20
        trim.rivet(at @ face(P2(a, 4.5, 0.05), P2(a + math.pi / 2, 1), Z, P2(a, 1)), 0, 0, 0, 0.17)
    # the card: a flat indigo disc, ivory degree marks, the eight points of the star and the red north
    c = b.node("card", CARD)
    zt(c, "Primary", [(-0.1, 0.3), (-0.1, CARD_R), (0.14, CARD_R), (0.2, 0.3)], 64, TIP)
    for r in (3.95, 3.15):
        zt(c, "Gold", [(0.1, r - 0.09), (0.1, r + 0.07), (0.32, r), (0.32, r - 0.05)], 64, TIP)
    for i in range(32):
        if i % 4:
            a = TAU * i / 32
            c.slab(
                "Ivory",
                TIP @ face(P2(a, 3.55, 0.2), P2(a + math.pi / 2, 1), P2(a, 1), Z),
                [(-0.08, -0.3), (0.08, -0.3), (0.13, 0.3), (-0.13, 0.3)],
                0.12,
                0.02,
            )
    for i in range(4):
        a = TAU * i / 4 + math.pi / 2
        if i:
            point(c, a, 3.9, 0.85, 0.34, 0.26)
        else:
            for side in (1, -1):
                c.loft(
                    "Red",
                    TIP,
                    [
                        [tuple(P2(a, r, z) + P2(a + math.pi / 2, w)) for w, z in ((ww, 0.3), (0, 0.65), (-ww, 0.3), (0, 0.2))]
                        for r, ww in ((0.35, 0.5), (1.3, 0.9), (3.9, 0.03))
                    ],
                )
        point(c, a + math.pi / 4, 2.9, 0.6, 0.2, 0.2)
    zt(c, "Gold", [(0.2, 0.1), (0.2, 0.85), (0.7, 0.7), (0.85, 0.2)], 24, TIP)
    spun(c, "Copper", tuple(TIP @ Vector((0, 0, 0.75))), tuple(TIP @ Vector((0, 0, 1.35))), [(0, 0.4), (0.6, 0.28), (1, 0.04)], 8)
    # the war hoop: black iron between gold lips, amber diamonds, teeth on its upper half and the finder on top
    h = b.node("hoop", (0, 0, HIGH))
    zt(
        h,
        "Hardware",
        [(-0.34, HOOP - 0.38), (-0.34, HOOP + 0.18), (-0.14, HOOP + 0.36), (0.14, HOOP + 0.36), (0.34, HOOP + 0.18), (0.34, HOOP - 0.38)],
        80,
        STEEP,
    )
    for z in (-0.36, 0.36):
        zt(h, "Gold", [(z - 0.11, HOOP - 0.3), (z - 0.11, HOOP + 0.22), (z + 0.11, HOOP + 0.22), (z + 0.11, HOOP - 0.3)], 80, STEEP)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        for side in (1, -1):
            f = STEEP @ face(e * (HOOP - 0.08) + Vector((0, 0, 0.48 * side)), t, e, Vector((0, 0, side)))
            h.slab("Gold", f, poly(4, 0.42, 0), 0.1, 0.03)
            h.slab("Copper", f @ Matrix.Translation((0, 0, 0.07)), poly(4, 0.27, 0), 0.12, 0.03)
    for k in range(-3, 4):
        if k:
            a = math.pi / 2 + k * 0.33
            e, t = P2(a, 1), P2(a + math.pi / 2, 1)
            h.horn(
                "Secondary",
                [STEEP @ (e * (HOOP + 0.2)), STEEP @ (e * (HOOP + 0.62) + t * 0.08 * k), STEEP @ (e * (HOOP + 0.95) + t * 0.25 * k)],
                [0.34, 0.2, 0.02],
                6,
            )
    f = STEEP @ face(Vector((0, HOOP + 0.55, 0)), (-1, 0, 0), (0, 1, 0), Z)
    h.slab("Gold", f, [(-0.25, -0.6), (0.25, -0.6), (0.8, 0.1), (0.25, 0.2), (0, 0.85), (-0.25, 0.2), (-0.8, 0.1)], 0.4, 0.08)
    h.slab("Copper", f @ Matrix.Translation((0, 0.05, 0.02)), poly(4, 0.36, 0), 0.52, 0.04)
    for s in (-1, 1):
        spun(h, "Secondary", (s * (HOOP - 0.5), 0, 0), (s * (HOOP + 0.3), 0, 0), ring(0, 0.45, 0.8, 0.1), 16)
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
    chips(p, 30, 3, "Hardware", 0.7)
    return b


SHADES = {"Glow": lambda point, _facing: (0.26, 0.18, 1.0)}
