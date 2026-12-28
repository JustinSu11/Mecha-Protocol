"""GodCloak, "Total Eclipse". God cloak. Two halves of an astronomical clock's case, ivory, gold and night-blue star charts, stand half open
around a black disc that hides a sun. Only the corona shows, and the effect draws it. Small moons run on gold rails. The mech is at -z"""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "God"
PAINTS = dict(
    Primary="#c2b290",
    Secondary="#132a6e",
    Accent="#e8b23c",
    Hardware="#14131c",
    Detail="#b9bed0",
    Gold="#ffcf55",
    Ivory="#e2d7b8",
    Void="#000000",
)
MESHES = {
    # both moons run around the same axle, so one mesh turns them
    "Accent.HaloA": [("moonA", None), ("moonB", None)],
    # the big gold of the case is a mesh of its own, or the two golds together would be far over what one mesh can hold
    "Hardware": [("main", ("Gold",))],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    # black neon is the one black that no light falls on
    "Glow": [("*", ("Glow",)), ("disc", ("Void",))],
    "Secondary": [("*", ("Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Rock", "Foam"))],
}
GLOW = "#ffe6a8"
PLAIN = 9000


def _shade(at, _normal):
    if abs(at.y) < 0.66 and math.hypot(at.x / 0.983, at.z - MID) < 2.955:
        return (0.0, 0.0, 0.0)  # the disc
    color = (1.0, 0.8, 0.42) if math.hypot(at.x, at.z - MID) < 3.3 else (1.0, 0.92, 0.72)
    return tuple(min(1, a / b) for a, b in zip(linear(coded_neon(color)), linear(GLOW)))


SHADES = {"Glow": _shade}

# The lids: how far from the middle their rim and their crown are, their half depth and half height, and the height of their middle
X0, BULGE, RY, RZ, MID = 4.0, 2.2, 4.55, 5.7, 0.65
DISC = 2.95
RAIL_X, RAIL_R = 5.15, 5.75


def bead_(q, ch, c, r):
    """A small cut stud: round enough at its size, at a fraction of a ball's triangles."""
    q.turned(
        ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.25), (0.18, r * 0.82), (0.5, r), (0.82, r * 0.82), (1, r * 0.25)], 7
    )


def lid(side, rho, phi, off=0.0):
    """A point of one half of the case. rho is 0 at its crown and 1 at its rim, phi goes around: 0 is forward and a quarter turn is up."""
    k = max(0.0, 1.0 - min(rho, 1.0) ** 2) ** 0.62
    return Vector((side * (X0 + BULGE * k + off), RY * rho * math.cos(phi), MID + RZ * rho * math.sin(phi)))


def panel(q, ch, side, r0, r1, a0, a1, o0, o1, nr=6, na=10, bevel=0.06):
    """A thick curved piece of a lid between two circles and two angles, with cut edges."""
    rings = []
    for j in range(na + 1):
        a = a0 + (a1 - a0) * j / na
        rs = [r0, r0 + bevel / RZ] + [r0 + (r1 - r0) * i / nr for i in range(1, nr)] + [r1 - bevel / RZ, r1]
        out = [lid(side, r, a, o1 - (bevel if i in (0, len(rs) - 1) else 0)) for i, r in enumerate(rs)]
        back = [lid(side, r, a, o0) for r in reversed(rs)]
        rings.append([tuple(v) for v in out + back])
    q.loft(ch, FLAT, rings)


def arcline(q, ch, side, rho, a0, a1, off, r, n=24, sides=5):
    pipe(q, ch, [lid(side, rho, a0 + (a1 - a0) * i / n, off) for i in range(n + 1)], r, sides, 1)


def spoke(q, ch, side, a, r0, r1, off, r, n=7):
    pipe(q, ch, [lid(side, r0 + (r1 - r0) * i / n, a, off) for i in range(n + 1)], r, 5, 1)


def on_lid(side, rho, phi, off):
    """A flat frame that lies on a lid and looks outward."""
    at = lid(side, rho, phi, off)
    u = lid(side, rho + 0.03, phi, off) - lid(side, max(0.0, rho - 0.03), phi, off)
    v = lid(side, rho, phi + 0.05, off) - lid(side, rho, phi - 0.05, off)
    n = u.cross(v)
    if n.x * side < 0:
        u, v = v, u
    u.normalize()
    v = (v - u * v.dot(u)).normalized()
    return frame(at, u, v)


def star_outline(n, r0, r1, turn=0.0):
    return [
        (math.cos(TAU * i / (2 * n) + turn) * (r0 if i % 2 == 0 else r1), math.sin(TAU * i / (2 * n) + turn) * (r0 if i % 2 == 0 else r1))
        for i in range(2 * n)
    ]


def moon(q, c, r, side):
    """The moon of the old clock: half silver, half night blue, in a gold collar."""
    c = Vector(c)
    for sg, ch in ((1, "Detail"), (-1, "Secondary")):
        q.turned(
            ch,
            c,
            c + Vector((0, sg * r, 0)),
            [(0, r), (0.3, r * 0.955), (0.6, r * 0.8), (0.82, r * 0.57), (0.95, r * 0.31), (1, r * 0.06)],
            20,
        )
    pipe(
        q,
        "Gold",
        [c + Vector((math.cos(a) * r * 1.03, 0, math.sin(a) * r * 1.03)) for a in (TAU * i / 24 for i in range(25))],
        r * 0.12,
        7,
        1,
    )
    spun(q, "Gold", c + Vector((0, 0, r * 0.9)), c + Vector((0, 0, r * 1.45)), [(0, r * 0.3), (0.5, r * 0.18), (1, r * 0.03)], 8)
    spun(q, "Gold", c - Vector((0, 0, r * 0.9)), c - Vector((0, 0, r * 1.45)), [(0, r * 0.3), (0.5, r * 0.18), (1, r * 0.03)], 8)
    # the carriage that rides on the rail
    spun(q, "Accent", c + Vector((-side * r * 0.8, 0, 0)), Vector((0, c.y, c.z)), [(0, 0.17), (0.5, 0.13), (1, 0.22)], 8)
    spun(q, "Gold", Vector((-0.24, c.y, c.z)), Vector((0.24, c.y, c.z)), [(0, 0.22), (0.2, 0.38), (0.8, 0.38), (1, 0.22)], 12)


def build():
    b = Remake("GodCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(11)
    V_ = Vector
    D = math.radians
    fine = b.node("fine", soft=0, ornament=True)

    # ---- the two halves of the case
    for side in (1, -1):
        # the inside: a night sky with gold meridians, seen through the slit
        panel(p, "Secondary", side, 0.02, 0.93, -math.pi, math.pi, -0.42, -0.14, 7, 44)
        for i in range(12):
            a = TAU * i / 12 + D(15)
            spoke(p, "Accent", side, a, 0.12, 0.93, -0.47, 0.085, 5)
            fine.rivet(on_lid(side, 0.7, a, -0.14), 0, 0, 0, 0.09, True)
            for rho in (0.5, 0.82):
                m = lid(side, rho, a, -0.55)
                bead_(p, "Gold", m, 0.15)
        for rho, r in ((0.3, 0.1), (0.64, 0.09), (0.93, 0.16)):
            arcline(p, "Gold", side, rho, -math.pi, math.pi, -0.46, r, 32, 4)
        # the ivory frame: eight stones of a ring, with gold clasps over the joints
        for i in range(8):
            a0, a1 = TAU * i / 8 + D(3), TAU * (i + 1) / 8 - D(3)
            top = i in (1, 2)  # the two stones at the crown have come loose
            q = p
            if top:
                q = b.node(f"crown{side > 0:d}_{i}", lid(side, 0.95, (a0 + a1) / 2, 0.0), soft=0)
                origin = lid(side, 0.95, (a0 + a1) / 2, 0.0)
            start = {c: len(m.verts) for c, m in q.mesh.items()}
            panel(q, "Primary", side, 0.83, 1.0, a0, a1, -0.22, 0.34, 3, 8, 0.14)
            panel(q, "Ivory", side, 0.865, 0.965, a0 + D(4), a1 - D(4), 0.3, 0.46, 1, 7, 0.08)
            arcline(q, "Accent", side, 0.875, a0 + D(5), a1 - D(5), 0.5, 0.055, 8, 4)
            arcline(q, "Accent", side, 0.955, a0 + D(5), a1 - D(5), 0.5, 0.055, 8, 4)
            am = (a0 + a1) / 2
            q.slab("Gold", on_lid(side, 0.915, am, 0.45), star_outline(4, 0.46, 0.14), 0.14, 0.04)
            q.slab("Secondary", on_lid(side, 0.915, am, 0.56), poly(8, 0.14), 0.12, 0.04)
            for a in (a0 + D(9), am - D(8), am + D(8), a1 - D(9)):
                q.rivet(on_lid(side, 0.915, a, 0.46), 0, 0, 0, 0.11, True)
            if top:
                for c, m in q.mesh.items():
                    m.verts.ensure_lookup_table()
                    for v in m.verts[start.get(c, 0) :]:
                        v.co -= origin
        arcline(p, "Gold", side, 1.01, -math.pi, math.pi, 0.02, 0.2, 48, 6)
        arcline(p, "Accent", side, 0.825, -math.pi, math.pi, 0.26, 0.11, 48, 5)
        for i in range(8):
            a = TAU * i / 8
            # a clasp over each joint of the frame
            panel(p, "Gold", side, 0.8, 1.03, a - D(3.6), a + D(3.6), 0.1, 0.62, 3, 2, 0.1)
            p.rivet(on_lid(side, 0.95, a, 0.62), 0, 0, 0, 0.17, True)
            p.rivet(on_lid(side, 0.85, a, 0.62), 0, 0, 0, 0.12, True)
        # the star chart: six fields of enamel with their constellations
        for i in range(6):
            a0, a1 = TAU * i / 6 + D(2.5), TAU * (i + 1) / 6 - D(2.5)
            panel(p, "Secondary", side, 0.54, 0.82, a0, a1, -0.14, 0.22, 3, 8, 0.1)
            spoke(p, "Gold", side, TAU * i / 6, 0.52, 0.83, 0.26, 0.11)
            stars = [(rr.uniform(0.58, 0.78), a0 + (a1 - a0) * (k + rr.uniform(0.2, 0.8)) / 5) for k in range(5)]
            pipe(fine, "Gold", [lid(side, r, a, 0.27) for r, a in stars], 0.035, 5, 1)
            for k, (r, a) in enumerate(stars):
                fine.slab("Gold", on_lid(side, r, a, 0.22), star_outline(4, 0.27 if k == 2 else 0.17, 0.055, k), 0.1, 0.02)
            for k in range(9):
                fine.rivet(on_lid(side, 0.795, a0 + (a1 - a0) * (k + 0.5) / 9, 0.22), 0, 0, 0, 0.055, True)
            spoke(fine, "Detail", side, (a0 + a1) / 2, 0.55, 0.6, 0.24, 0.04, 3)
        # the zodiac ring
        panel(p, "Gold", side, 0.43, 0.54, -math.pi, math.pi, 0.0, 0.42, 1, 40, 0.07)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            panel(p, "Ivory", side, 0.447, 0.523, a - D(11), a + D(11), 0.4, 0.5, 1, 4, 0.03)
            f = on_lid(side, 0.485, a, 0.5)
            fine.slab("Secondary", f, (star_outline(3, 0.17, 0.07, i), poly(4, 0.14), poly(3, 0.17, i))[i % 3], 0.07, 0.015)
            spoke(fine, "Accent", side, TAU * i / 12, 0.43, 0.545, 0.46, 0.045, 3)
        # the dial: night blue with gold hours, an ivory moon window and two hands
        panel(p, "Secondary", side, 0.02, 0.43, -math.pi, math.pi, 0.0, 0.3, 4, 40, 0.08)
        arcline(p, "Ivory", side, 0.34, -math.pi, math.pi, 0.31, 0.075, 40)
        for i in range(24):
            a = TAU * i / 24
            spoke(fine, "Gold", side, a, 0.365 if i % 2 == 0 else 0.39, 0.42, 0.33, 0.05 if i % 2 == 0 else 0.03, 3)
        # the eccentric ring of an astrolabe
        ecc = [
            Vector((side * (X0 + BULGE + 0.62), 0.55 + math.cos(a) * 1.35, MID + 0.65 + math.sin(a) * 1.35))
            for a in (TAU * i / 40 for i in range(41))
        ]
        pipe(p, "Accent", ecc, 0.11, 8, 1)
        for i in (3, 13, 23, 33):
            pipe(p, "Accent", [ecc[i], Vector((side * (X0 + BULGE + 0.36), ecc[i].y * 0.8, MID + (ecc[i].z - MID) * 0.8))], 0.07, 6, 1)
        hub = Vector((side * (X0 + BULGE + 0.2), 0, MID))
        spun(p, "Gold", hub, hub + V_((side * 0.72, 0, 0)), [(0, 0.55), (0.3, 0.55), (0.45, 0.3), (0.8, 0.3), (1, 0.12)], 16)
        for ang, long, tip in ((D(62), 2.55, "sun"), (D(218), 1.8, "moon")):
            f = frame(
                (side * (X0 + BULGE + (0.62 if tip == "sun" else 0.48)), 0, MID),
                (0, math.cos(ang), math.sin(ang)),
                (0, -math.sin(ang) * side, math.cos(ang) * side),
            )
            if f.to_3x3().col[2].x * side < 0:
                f = frame(f.translation, (0, math.cos(ang), math.sin(ang)), (0, math.sin(ang) * side, -math.cos(ang) * side))
            p.slab(
                "Gold",
                f,
                [(-0.7, -0.14), (0.3, -0.19), (long, -0.05), (long + 0.35, 0), (long, 0.05), (0.3, 0.19), (-0.7, 0.14)],
                0.13,
                0.03,
            )
            f2 = f @ Matrix.Translation((long * 0.72, 0, 0))
            p.slab(
                "Gold",
                f2,
                star_outline(8, 0.48, 0.26)
                if tip == "sun"
                else [(math.cos(a) * 0.4, math.sin(a) * 0.4) for a in (D(40 + 28 * i) for i in range(11))]
                + [(math.cos(a) * 0.24 + 0.16, math.sin(a) * 0.3) for a in (D(270 - 28 * i * 0.9) for i in range(8))],
                0.17,
                0.04,
            )
        # the gold rail around the case, on four brackets, for the moon
        rail = [Vector((side * RAIL_X, math.cos(a) * RAIL_R, MID + math.sin(a) * RAIL_R)) for a in (TAU * i / 56 for i in range(57))]
        pipe(p, "Accent", rail, 0.13, 6, 1)
        for i in range(4):
            a = TAU * i / 4 + D(45)
            foot = lid(side, 0.93, a, 0.2)
            end = Vector((side * RAIL_X, math.cos(a) * RAIL_R, MID + math.sin(a) * RAIL_R))
            pipe(p, "Gold", [foot, foot.lerp(end, 0.55) + V_((side * 0.2, 0, 0)), end], 0.15, 6, 2)
            spun(p, "Ivory", end - V_((0.3, 0, 0)), end + V_((0.3, 0, 0)), [(0, 0.2), (0.25, 0.32), (0.75, 0.32), (1, 0.2)], 10)
        # ---- hinge: the lid stands on a barrel like a watch case
        low = lid(side, 1.0, D(-90))
        for k, y in enumerate((-2.0, -1.0, 0.0, 1.0, 2.0)):
            spun(
                p,
                "Gold" if k % 2 == 0 else "Detail",
                (low.x, y - 0.46, -5.2),
                (low.x, y + 0.46, -5.2),
                [(0, 0.34), (0.1, 0.46), (0.9, 0.46), (1, 0.34)],
                10,
            )
        pipe(p, "Gold", [(low.x, -2.75, -5.2), (low.x, 2.75, -5.2)], 0.2, 8, 1)
        for y in (-2.0, 0.0, 2.0):
            p.horn(
                "Primary", [(low.x - side * 0.9, y, -6.25), (low.x - side * 0.15, y, -5.85), (low.x, y, -5.3)], [0.55, 0.4, 0.28], 6, 0.8
            )
        for y in (-3.6, 3.6):
            # a gold brace from the plate to the frame of the lid
            top = lid(side, 0.93, D(-90) + D(38) * (1 if y > 0 else -1) * 1.0, -0.2)
            p.piston((side * 2.9, y * 0.95, -6.2), top, 0.25, 0.4)
            bead_(p, "Gold", top, 0.34)

    # ---- the black disc on its stalk: nothing else is this dark
    c = V_((0, 0, MID))
    disc = b.node("disc", soft=0)
    for sg in (1, -1):
        disc.turned("Void", c, c + V_((0, sg * 0.55, 0)), [(0, DISC), (0.45, DISC), (0.78, DISC - 0.1), (1, DISC - 0.45)], 72)
        disc.turned("Void", c + V_((0, sg * 0.5, 0)), c + V_((0, sg * 0.62, 0)), [(0, DISC - 0.35), (1, 0.05)], 72)
    ring = [c + V_((math.cos(a) * (DISC + 0.05), 0, math.sin(a) * (DISC + 0.05))) for a in (TAU * i / 72 for i in range(73))]
    pipe(disc, "Glow", ring, 0.075, 8, 1)
    base = MID - DISC
    spun(
        p,
        "Gold",
        (0, 0, -6.1),
        (0, 0, base + 0.06),
        [(0, 0.75), (0.12, 0.75), (0.2, 0.32), (0.45, 0.26), (0.52, 0.5), (0.6, 0.26), (0.85, 0.22), (0.92, 0.5), (1, 0.34)],
        14,
    )
    cradle = [c + V_((math.sin(a) * (DISC + 0.24), 0, -math.cos(a) * (DISC + 0.24))) for a in (D(-38 + 76 * i / 16) for i in range(17))]
    pipe(p, "Gold", cradle, 0.19, 8, 1)
    for v in (cradle[0], cradle[-1]):
        bead_(p, "Ivory", v, 0.3)

    # ---- the plate that goes on the mech: ivory edge, blue field, a gear train of the clockwork
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.9, -4.4, 4.9, 4.4, 1.5), 0.45, 0.14)
    p.slab("Primary", frame((0, 0, -6.6), X, Y), box(-4.5, -4.0, 4.5, 4.0, 1.4), 0.34, 0.1)
    p.slab("Secondary", frame((0, 0, -6.32), X, Y), box(-3.9, -3.4, 3.9, 3.4, 1.2), 0.14, 0.05)
    p.band("Gold", frame((0, 0, -6.3), X, Y), box(-4.3, -3.8, 4.3, 3.8, 1.35), 0, 0.3, 0.04, 0.22)
    for x in (-3.55, 3.55):
        for y in (-3.05, 3.05):
            p.bolt(frame((x, y, -6.2), X, Y), 0, 0, 0, 0.27)
    for x, y, r, n in ((0, 0, 1.45, 18), (1.75, -2.0, 0.85, 11), (-1.7, 2.05, 0.95, 12), (-2.0, -1.7, 0.6, 8), (1.9, 1.8, 0.62, 8)):
        f = frame((x, y, -6.2), X, Y)
        teeth = []
        for i in range(n):
            for k, rad in ((0.0, r * 0.84), (0.2, r), (0.5, r), (0.7, r * 0.84)):
                a = TAU * (i + k) / n
                teeth.append((math.cos(a) * rad, math.sin(a) * rad))
        p.slab("Accent", f, teeth, 0.24, 0.02)
        p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.22)), poly(12, r * 0.6), 0.08, 0.02)
        for i in range(4):
            p.slab(
                "Gold",
                f @ Matrix.Translation((0, 0, 0.28)) @ Matrix.Rotation(TAU * i / 4, 4, "Z"),
                box(0, -r * 0.09, r * 0.68, r * 0.09),
                0.08,
                0.02,
            )
        p.bolt(f, 0, 0, 0.3, r * 0.2)
    for y, sg in ((4.4, 1), (-4.4, -1)):
        f = face(V_((0, y, -6.77)), V_((-sg, 0, 0)), V_((0, 0, 1)), V_((0, sg, 0)))
        p.slab("Gold", f, box(-2.4, -0.2, 2.4, 0.2, 0.12), 0.12, 0.03)
        for k in range(9):
            fine.slab("Secondary", f @ Matrix.Translation((-2.0 + k * 0.5, 0, 0.12)), star_outline(4, 0.17, 0.05, k * 0.4), 0.06, 0.012)

    # ---- the moons on their rails
    for name, side, ang in (("moonA", 1, D(128)), ("moonB", -1, D(20))):
        at = V_((side * RAIL_X, 0, MID))
        q = b.node(name, at, soft=0)
        for k, (a, r) in enumerate(((ang, 0.62), (ang + math.pi * 0.93, 0.36))):
            moon(q, V_((side * (0.55 if k == 0 else 0.4), math.cos(a) * RAIL_R, math.sin(a) * RAIL_R)), r, side)

    # ---- loose pieces of the case drift above the two crowns
    for i, (x, y, z, w) in enumerate(
        (
            (2.7, 2.6, 6.2, 0.75),
            (-2.6, -2.7, 6.3, 0.85),
            (2.9, -2.4, 5.6, 0.5),
            (-2.9, 2.3, 5.9, 0.55),
            (5.6, 5.2, -3.6, 0.7),
            (-5.6, -5.1, -3.4, 0.75),
            (-5.4, 5.3, 4.9, 0.6),
            (5.3, -5.4, 5.0, 0.65),
        )
    ):
        q = b.node(f"bit{i}", (x, y, z), soft=0)
        f = frame((0, 0, 0), (1, 0, 0.15), (0, 0.55, 0.85))
        outline = [(-w, -w * 0.3), (0, -w * 0.75), (w, -w * 0.2), (w * 0.35, w * 0.65), (-w * 0.5, w * 0.5)]
        q.slab("Primary", f, outline, 0.26, 0.06)
        q.slab("Gold", f @ Matrix.Translation((0, 0, 0.22)), [(a * 0.68, c_ * 0.68) for a, c_ in outline], 0.1, 0.02)
        q.slab("Secondary", f @ Matrix.Translation((0, 0, 0.3)), star_outline(4, w * 0.42, w * 0.12), 0.08, 0.015)

    # in the game the loose stones of the two crowns hang where the effect of the preview holds them: lifted off and apart
    for name, _, at, _ in b.nodes:
        if name.startswith("crown"):
            b.poses[name] = ((math.copysign(0.22, at.x), 0.0, 0.55), 0.0)

    for n_ in b.nodes:
        n_[1].bevel = 0
    b.spots.update(
        mid=[0, 0, MID],
        disc=DISC,
        rail=[RAIL_X, RAIL_R],
        stars=[list(lid(s, 0.68, TAU * i / 6 + 0.55, 0.45)) for s in (1, -1) for i in range(6)],
    )
    b.shine = dict(
        Primary=(0.1, 0.38),
        Ivory=(0.05, 0.32),
        Secondary=(0.45, 0.24),
        Accent=(0.95, 0.36),
        Gold=(0.95, 0.34),
        Detail=(0.9, 0.24),
        Hardware=(0.55, 0.4),
        Void=(0.0, 1.0),
    )
    return b
