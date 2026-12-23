"""Angel's Leap: the whole leg is a great white recurve bow, drawn tight, about to shoot the mech into the air.

Thigh = upper limb and the riser with a sky-blue heart behind an openwork gold grille, shin = lower split limb, both bent
backward to the knee. The string runs in front from the hip tip to the heel tip and is drawn to a golden nock, with the arrow
through the knee. A pair of small feathered wings sweeps back from the ankle. The pieces are those of a takedown recurve:
riser, limbs, limb pockets and bolts, string, serving and nock
(https://lancasterarchery.com/blogs/guides-and-information/a-basic-guide-to-the-parts-of-a-bow)."""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "God"
PAINTS = dict(
    Primary="#f4f0e6",
    Secondary="#1c3fa8",
    Accent="#eaa552",
    Hardware="#262b38",
    Detail="#d5e6ff",
    Glow="#45bcff",
    Gold="#eaa552",
    Ivory="#e4eefc",
)
GLOW = "#45bcff"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Ivory"))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Accent", "Gold"))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware"))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary", "Ivory"))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent", "Gold", "Detail"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary", "Ivory"))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Accent.Foot": [("foot", ("Accent", "Gold", "Detail"))],
    # The loose feathers that drift.
    "Detail.Foot": [("drift", None)],
}

Xv, Yv, Zv = Vector(X), Vector(Y), Vector(Z)
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
CORE = Vector((0, -1.7, 12.4))
# Where the string hangs on the two tips of the bow, and where it is drawn to. The nock is close to the knee, so that both halves of
# the string still meet in its sleeve when the leg bends.
TOP, NOCK, LOW = Vector((0, 4.6, 22.2)), Vector((0, -3.6, 3.0)), Vector((0, 8.6, -15.6))

# The limbs, seen from the side. Both end in a tip that curls forward again, as a recurve does.
UPPER = [(0, 3.9, 23.0), (0, 1.0, 21.4), (0, -3.6, 18.0), (0, -6.4, 12.0), (0, -7.5, 6.5), (0, -8.0, 3.0)]
LOWER = [(0, -8.0, 3.0), (0, -8.7, -1.5), (0, -6.6, -8.0), (0, -1.6, -13.8), (0, 4.0, -17.0), (0, 8.0, -16.4)]


def shade_thigh(point, facing):
    def shown(at):
        steps = [linear("#0a2a9a"), linear("#1478e8"), linear("#6fd4ff"), linear("#f4ffff")]
        if (at - CORE).length < 3.6:
            d = math.hypot(at.y - CORE.y, at.z - CORE.z) / 2.9
            swirl = math.sin(math.atan2(at.z - CORE.z, at.y - CORE.y) * 3 + d * 6)
            return steps, 1.05 - d * 0.85 + 0.28 * swirl + 0.25 * (flicker(at, 0.9) - 0.5)
        return steps, 0.82 + 0.18 * math.sin(at.z * 1.3)

    return lit(GLOW, shown)(point, facing)


def shade_shin(point, facing):
    def shown(at):
        steps = [linear("#0a2a9a"), linear("#1478e8"), linear("#6fd4ff"), linear("#f4ffff")]
        return steps, 0.8 + 0.2 * math.sin(at.z * 1.3)

    return lit(GLOW, shown)(point, facing)


SHADES = {"Glow.Thigh": shade_thigh, "Glow.Shin": shade_shin}


def along_line(path):
    line = curve([Vector(q) for q in path], 8)

    def at(t):
        u = min(max(t, 0), 1) * (len(line) - 1)
        i = min(int(u), len(line) - 2)
        way = (line[i + 1] - line[i]).normalized()
        return line[i].lerp(line[i + 1], u - i), way, Xv.cross(way).normalized()

    return at


def leaf(p, ch, path, widths, thick, off=0.0, x=0.0, start=0.0, end=1.0):
    """One layer of a laminated limb: a flat beveled band along the curve. `off` moves it out of the curve, to the back or front."""
    at = along_line(path)
    rings = []
    for k in range(29):
        t = start + (end - start) * k / 28
        c, way, out = at(t)
        u = t * (len(widths) - 1)
        i = min(int(u), len(widths) - 2)
        w = widths[i] + (widths[i + 1] - widths[i]) * (u - i)
        h = thick * (0.65 if k in (0, 28) else 1)
        e = min(h * 0.6, 0.22)
        c = c + out * off + Xv * x
        rings.append(
            [
                tuple(c + Xv * a + out * b)
                for a, b in ((-w + e, -h), (w - e, -h), (w, -h + e), (w, h - e), (w - e, h), (-w + e, h), (-w, h - e), (-w, -h + e))
            ]
        )
    p.loft(ch, FLAT, rings)


def back_of(path, t):
    """The way out of the back of a limb: away from the string."""
    c, way, out = along_line(path)(t)
    return c, way, (out if out.y < 0 else -out)


def side_plate(p, ch, s, x, points, depth=0.6, c=0.18):
    """A plate on one side (s), `x` from the middle, with this (y, z) outline."""
    if s > 0:
        p.slab(ch, frame((x, 0, 0), Yv, Zv), points, depth, c)
    else:
        p.slab(ch, frame((-x, 0, 0), -Yv, Zv), [(-y, z) for y, z in points][::-1], depth, c)


def scroll(p, x, y, z, r, s, turn=0.0, ch="Gold", thick=0.17):
    """A curl of gold filigree on a side face."""
    pts = []
    for i in range(15):
        a = turn + s * i * 0.45
        k = r * (1 - i / 19)
        pts.append((x, y + math.cos(a) * k, z + math.sin(a) * k))
    pipe(p, ch, pts, lambda t: thick * (1.15 - 0.6 * t), 6, 2)


def drum(p, at, r, half):
    a, b = at - Xv * half, at + Xv * half
    spun(
        p, "Hardware", a, b, [(0, r * 0.7), (0.06, r), (0.25, r), (0.3, r * 0.78), (0.7, r * 0.78), (0.75, r), (0.94, r), (1, r * 0.7)], 28
    )
    for e, s in ((a, -1), (b, 1)):
        spun(p, "Gold", e - Xv * s * 0.1, e + Xv * s * 0.4, [(0, r * 0.82), (0.6, r * 0.8), (1, r * 0.62)], 24)
        spun(p, "Secondary", e + Xv * s * 0.35, e + Xv * s * 0.65, [(0, r * 0.5), (1, r * 0.36)], 16)
        spun(p, "Detail", e + Xv * s * 0.6, e + Xv * s * 0.95, [(0, r * 0.22), (1, r * 0.14)], 6)
        boltring(p, e + Xv * s * 0.38, Yv, Zv * s, r * 0.66, 6, r * 0.09, 0.3, "Detail")


def tip(p, path, end):
    """The nock at the end of a limb: a gold horn with a groove for the string."""
    c, way, back = back_of(path, end)
    out = -way if end < 0.5 else way
    spun(p, "Gold", c - out * 1.6, c + out * 1.3, [(0, 0.9), (0.15, 1.3), (0.4, 1.0), (0.5, 0.65), (0.62, 1.05), (1, 0.25)], 16)


def thigh(p):
    # The plate that holds it to the mech.
    p.slab("Primary", frame((0, 0, 23.6), Xv, Yv), box(-5.0, -3.6, 5.0, 3.6, 1.4), 1.0, 0.3)
    p.slab("Gold", frame((0, 0, 23.25), Xv, Yv), box(-4.4, -3.1, 4.4, 3.1, 1.0), 0.45, 0.12)
    for x in (-3.9, 3.9):
        for y in (-2.6, 2.6):
            p.bolt(frame((x, y, 24.55), Xv, Yv), 0, 0, 0, 0.38, "Detail")
    drum(p, HIP, 2.5, 3.9)
    # The upper limb: white laminate, a dark core layer, a blue back and two gold edges.
    leaf(p, "Primary", UPPER, [1.6, 3.0, 3.9, 3.8, 3.0, 2.4], 0.7)
    leaf(p, "Hardware", UPPER, [1.2, 2.3, 3.0, 2.9, 2.3, 1.9], 0.3, 0.85, start=0.05, end=0.97)
    leaf(p, "Secondary", UPPER, [0.9, 1.9, 2.7, 2.7, 2.0, 1.6], 0.35, -0.95, start=0.1, end=0.9)
    for s in (-1, 1):
        leaf(p, "Gold", UPPER, [0.3, 0.36, 0.4, 0.4, 0.36, 0.3], 0.5, -0.4, s * 2.9, 0.18, 0.93)
        leaf(p, "Gold", UPPER, [0.16, 0.2, 0.22, 0.22, 0.2, 0.16], 0.2, -1.35, s * 1.1, 0.14, 0.86)
    # Gold clasps around the limb, each with a blue stone.
    for t in (0.3, 0.55, 0.8):
        c, way, back = back_of(UPPER, t)
        for k in (-1, 1):
            a = c + back * 1.1
            spun(p, "Gold", a + Xv * k * 0.2, a + Xv * k * 3.7, [(0, 0.55), (0.8, 0.5), (1, 0.8)], 8)
        spun(p, "Gold", c + back * 0.5, c + back * 1.5, [(0, 1.3), (0.6, 1.25), (1, 0.8)], 12)
        spun(p, "Secondary", c + back * 1.35, c + back * 1.9, [(0, 0.75), (0.6, 0.6), (1, 0.2)], 8)
    tip(p, UPPER, 0.0)
    # The riser: two sculpted white cheeks around the heart, open in the middle.
    cy, cz = CORE.y, CORE.z
    outer = [
        (-6.2, 15.0),
        (-2.2, 19.6),
        (-0.6, 17.4),
        (2.0, 16.4),
        (4.4, 12.4),
        (2.4, 9.8),
        (2.6, 7.4),
        (-1.8, 7.6),
        (-5.6, 4.6),
        (-6.6, 9.8),
    ]
    for s in (-1, 1):
        for i, (y, z) in enumerate(outer):
            y2, z2 = outer[(i + 1) % len(outer)]
            inner = lambda a, b: (cy + (a - cy) * 0.66, cz + (b - cz) * 0.66)
            quad = [inner(y, z), (y, z), (y2, z2), inner(y2, z2)]
            side_plate(p, "Primary", s, 2.85, quad, 0.85, 0.12)
            pipe(p, "Gold", [(s * 3.75, y, z), (s * 3.75, y2, z2)], 0.28, 8, 1)
        for i in (1, 3, 5, 8):
            y, z = outer[i]
            y, z = cy + (y - cy) * 0.83, cz + (z - cz) * 0.83
            spun(p, "Gold", (s * 3.6, y, z), (s * 4.25, y, z), [(0, 0.75), (0.7, 0.7), (1, 0.45)], 10)
            spun(p, "Secondary", (s * 4.15, y, z), (s * 4.6, y, z), [(0, 0.45), (1, 0.15)], 8)
        # Enamel panels on the upper and lower horn of the riser.
        side_plate(p, "Secondary", s, 3.65, [(-3.8, 16.2), (-2.4, 17.2), (0.4, 16.6), (-0.6, 15.9), (-2.8, 15.8)], 0.25, 0.08)
        side_plate(p, "Secondary", s, 3.65, [(-6.2, 8.0), (-3.0, 7.2), (-1.8, 8.3), (-3.8, 8.6), (-5.8, 9.6)], 0.25, 0.08)
        scroll(p, s * 4.0, -2.0, 16.5, 0.9, s)
        scroll(p, s * 4.0, -4.2, 8.3, 0.85, -s, 1.5)
        # The openwork grille: a ring and curved bars that leave the heart to be seen.
        ring_ = [(s * 3.45, cy + math.cos(a) * 3.35, cz + math.sin(a) * 3.35) for a in [TAU * i / 28 for i in range(29)]]
        pipe(p, "Gold", ring_, 0.33, 8, 1)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            bar = [
                (
                    s * (3.45 + 0.35 * math.sin(math.pi * k / 5)),
                    cy + math.cos(a + k * 0.2) * (3.3 - k * 0.5),
                    cz + math.sin(a + k * 0.2) * (3.3 - k * 0.5),
                )
                for k in range(6)
            ]
            pipe(p, "Gold", bar, 0.17, 6, 2)
        hub = [(s * 3.5, cy + math.cos(a) * 0.8, cz + math.sin(a) * 0.8) for a in [TAU * i / 14 for i in range(15)]]
        pipe(p, "Gold", hub, 0.2, 6, 1)
    # The heart: a cut stone of sky light, held between two dark collars.
    spun(p, "Glow", (-2.6, cy, cz), (2.6, cy, cz), [(0, 0.8), (0.12, 1.9), (0.3, 2.55), (0.5, 2.7), (0.7, 2.55), (0.88, 1.9), (1, 0.8)], 32)
    for s in (-1, 1):
        star = []
        for i in range(8):
            a, r = TAU * i / 8 + 0.4, 2.5 if i % 2 == 0 else 0.75
            star.append((cy + math.cos(a) * r, cz + math.sin(a) * r))
        side_plate(p, "Secondary", s, 2.8, star, 0.3, 0.08)
        spun(p, "Gold", (s * 3.0, cy, cz), (s * 3.75, cy, cz), [(0, 0.9), (0.6, 0.75), (1, 0.3)], 12)
    for a in (-1.2, 1.9):
        d = Vector((0, math.cos(a), math.sin(a)))
        spun(p, "Hardware", CORE + d * 2.4, CORE + d * 4.6, [(0, 0.5), (0.2, 0.9), (0.8, 0.75), (1, 0.95)], 10)
    # The limb pocket and its bolt.
    c, way, back = back_of(UPPER, 0.4)
    spun(p, "Detail", c - back * 0.3, c + back * 1.6, [(0, 1.5), (0.6, 1.4), (1, 0.8)], 8)
    # The arrow: a shaft from the nock through the knee to a golden broadhead behind it.
    spun(p, "Gold", (0, -8.0, 3.0), NOCK, [(0, 0.45), (1, 0.45)], 10)
    for t in (0.38,):
        c = Vector((0, -8.0 + 7.6 * t, 3.0))
        spun(p, "Secondary", c - Yv * 0.35, c + Yv * 0.35, [(0, 0.55), (0.3, 0.8), (0.7, 0.8), (1, 0.55)], 10)
    spun(p, "Gold", (0, -7.8, 3), (0, -10, 3), [(0, 0.8), (0.35, 0.6), (1, 0.3)], 10)
    for s in (-1, 1):
        side_plate(p, "Gold", s, 0.0, [(-10.0, 3.0), (-6.4, -0.6), (-7.8, 3.0), (-6.4, 6.6)], 0.4, 0.08)
    # Fletching: three short blue vanes before the nock.
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        out = Vector((math.cos(a), 0, math.sin(a)))
        p.slab("Secondary", frame((0, 0, 3), Yv, out), [(-6.6, 0.3), (-3.9, 0.3), (-4.8, 2.1), (-7.0, 2.1)], 0.18, 0.04)
    # The nock: a long golden sleeve that takes both halves of the string.
    spun(
        p,
        "Gold",
        NOCK - Zv * 3,
        NOCK + Zv * 3,
        [(0, 0.45), (0.1, 0.9), (0.22, 0.65), (0.42, 0.75), (0.5, 1.25), (0.58, 0.75), (0.78, 0.65), (0.9, 0.9), (1, 0.45)],
        16,
    )
    # The upper half of the string, with its servings.
    pipe(p, "Glow", [TOP, NOCK + Zv * 1.6], 0.34, 8, 1)
    for t in (0.08, 0.5, 0.82):
        c = TOP.lerp(NOCK, t)
        d = (NOCK - TOP).normalized()
        spun(p, "Gold", c - d * 0.6, c + d * 0.6, [(0, 0.35), (0.2, 0.6), (0.8, 0.6), (1, 0.35)], 10)
    pipe(p, "Gold", [(0, 3.4, 23.0), TOP], 0.5, 8, 1)


def shin(p):
    drum(p, KNEE, 2.2, 3.6)
    # The limb pocket under the knee.
    c, way, back = back_of(LOWER, 0.12)
    for s in (-1, 1):
        side_plate(p, "Gold", s, 2.9, [(-10.0, 1.0), (-7.0, 2.2), (-6.0, -2.4), (-8.0, -5.4), (-9.6, -2.6)], 0.55, 0.15)
        side_plate(p, "Secondary", s, 3.4, [(-9.2, 0.0), (-7.6, 0.6), (-7.0, -2.0), (-8.1, -3.8), (-8.9, -2.0)], 0.3, 0.1)
        for y, z in ((-8.4, -0.6), (-7.9, -2.8)):
            p.bolt(face((s * 3.7, y, z), Yv * s, Zv, Xv * s), 0, 0, 0, 0.4, "Detail")
    # The lower limb is split in two slim blades, unlike the broad upper one.
    for s in (-1, 1):
        x = s * 1.75
        leaf(p, "Primary", LOWER, [1.2, 1.25, 1.35, 1.15, 1.0, 0.7], 0.65, 0, x)
        leaf(p, "Secondary", LOWER, [0.8, 0.95, 1.05, 0.85, 0.7, 0.4], 0.3, 0.85, x, 0.08, 0.9)
        leaf(p, "Gold", LOWER, [0.22, 0.26, 0.28, 0.24, 0.2, 0.16], 0.82, 0, x + s * 1.15, 0.05, 0.95)
        leaf(p, "Hardware", LOWER, [0.8, 0.9, 0.9, 0.8, 0.6, 0.4], 0.25, -0.75, x, 0.1, 0.85)
    # Bridges between the blades, a blue stone in each, and filigree on the outer sides.
    for t in (0.34, 0.58, 0.8):
        c, way, back = back_of(LOWER, t)
        spun(p, "Gold", c - Xv * 3.3, c + Xv * 3.3, [(0, 0.45), (0.05, 0.85), (0.14, 0.55), (0.86, 0.55), (0.95, 0.85), (1, 0.45)], 12)
        for k in (-1, 1):
            spun(p, "Secondary", c + Xv * k * 3.2, c + Xv * k * 3.7, [(0, 0.6), (1, 0.2)], 8)
        spun(p, "Gold", c - back * 0.7, c + back * 0.7, [(0, 0.9), (0.3, 1.15), (0.7, 1.15), (1, 0.9)], 12)
        spun(p, "Glow", c + back * 0.6, c + back * 1.35, [(0, 0.75), (0.5, 0.65), (1, 0.15)], 8)
    for t, s0 in ((0.45, 1), (0.69, -1)):
        c, way, back = back_of(LOWER, t)
        for s in (-1, 1):
            scroll(p, s * 3.15, c.y, c.z, 1.25, s * s0, 1.0, "Gold", 0.22)
    tip(p, LOWER, 1.0)
    pipe(p, "Gold", [(0, 7.4, -16.5), LOW], 0.55, 8, 1)
    # The lower half of the string.
    pipe(p, "Glow", [NOCK, LOW], 0.34, 8, 1)
    for t in (0.2, 0.55, 0.9):
        c = NOCK.lerp(LOW, t)
        d = (LOW - NOCK).normalized()
        spun(p, "Gold", c - d * 0.6, c + d * 0.6, [(0, 0.35), (0.2, 0.6), (0.8, 0.6), (1, 0.35)], 10)


def feather(p, x, root, angle, long, wide, ch="Ivory", quill="Gold", thick=0.34):
    """A broad feather in the side plane, sweeping backward at `angle` above the floor, with a gold quill and a blue tip."""
    ay, az = -math.cos(angle), math.sin(angle)
    by, bz = math.sin(angle), math.cos(angle)  # toward the top edge

    def at(u, v):
        bend = 0.09 * long * u * u
        return (root[0] + ay * long * u + by * (v * wide + bend), root[1] + az * long * u + bz * (v * wide + bend))

    s = 1 if x > 0 else -1
    body = [at(0, -0.2), at(0.3, -0.5), at(0.72, -0.48), at(0.8, 0.36), at(0.5, 0.5), at(0.2, 0.38), at(0, 0.2)]
    side_plate(p, ch, s, abs(x), body, thick, 0.1)
    end = [at(0.72, -0.48), at(0.9, -0.3), at(1.0, 0.06), at(0.92, 0.3), at(0.8, 0.36)]
    side_plate(p, "Secondary" if ch == "Ivory" and quill == "Gold" else ch, s, abs(x), end, thick, 0.1)
    qx = x + s * (thick + 0.02)
    pipe(p, quill, [(qx, *at(u, 0.02)) for u in (0, 0.3, 0.6, 0.93)], lambda t: 0.27 * (1 - 0.7 * t), 6, 4)


def foot(p):
    drum(p, ANKLE, 2.0, 4.0)
    # The ankle block down to the sole.
    p.loft(
        "Primary",
        FLAT,
        [
            poly_at(z, [(-w, a), (w, a), (w, b), (-w, b)])
            for z, w, a, b in ((-23.6, 3.2, 0.6, 7.0), (-21.0, 3.0, 1.4, 6.4), (-18.4, 2.2, 2.4, 5.6))
        ],
    )
    p.slab("Gold", frame((0, 4.0, -21.6), Xv, Yv), box(-3.6, -3.2, 3.6, 3.2, 1.0), 0.6, 0.18)
    spun(p, "Secondary", (0, 6.2, -20.4), (0, 7.4, -20.6), [(0, 1.5), (0.6, 1.3), (1, 0.6)], 8)
    for s in (-1, 1):
        # A split toe: two armored halves with blue inlay and gold points.
        def top(y, x0, x1, z0=-25.0, z1=-23.0):
            a, b = sorted((s * x0, s * x1))
            return [(a, y, z0), (b, y, z0), (b - 0.35, y, z1), (a + 0.35, y, z1)]

        p.loft(
            "Primary",
            FLAT,
            [top(-0.6, 0.6, 5.2, z1=-23.2), top(3.0, 0.6, 5.9, z1=-22.4), top(6.4, 0.6, 5.4, z1=-23.0), top(8.4, 1.0, 4.6, z1=-23.6)],
        )
        p.loft("Gold", FLAT, [top(8.3, 1.0, 4.6, z1=-23.6), top(10.0, 2.0, 3.4, z1=-24.4)])
        p.loft("Secondary", FLAT, [top(1.0, 1.9, 4.2, -22.9, -22.0), top(4.0, 1.9, 4.6, -22.9, -21.9), top(7.0, 2.4, 3.8, -23.4, -22.7)])
        pipe(p, "Gold", [(s * 3.1, 0.4, -22.0), (s * 3.2, 4.0, -21.6), (s * 3.1, 7.6, -22.8)], 0.25, 8, 3)
        for y in (0.8, 3.4, 6.0):
            p.bolt(face((s * 5.35, y, -24.0), Yv * s, Zv, Xv * s), 0, 0, 0, 0.45, "Gold")
        # The heel spur with its pad.
        p.loft("Primary", FLAT, [top(-0.5, 0.8, 4.2, z1=-23.2), top(-3.4, 1.4, 3.6, z1=-23.8)])
        p.loft("Gold", FLAT, [top(-3.3, 1.4, 3.6, z1=-23.8), top(-5.0, 2.0, 3.0, z1=-24.5)])
        # The wing: a gold shoulder and four large feathers.
        x = s * 4.0
        root = (3.2, -16.6)
        for i, (angle, long, wide) in enumerate(((1.08, 11.0, 2.2), (0.68, 13.8, 2.5), (0.3, 13.8, 2.5), (-0.07, 10.5, 2.2))):
            feather(p, x + s * 0.3 * i, root, angle, long, wide)
        for i, (angle, long, wide) in enumerate(((0.88, 5.6, 1.8), (0.48, 6.2, 1.9))):
            feather(p, x + s * (1.3 + 0.1 * i), root, angle, long, wide, "Ivory", "Gold", 0.25)
        spun(p, "Gold", (s * 3.2, *root), (s * 5.5, *root), [(0, 1.8), (0.6, 1.75), (1, 1.1)], 14)
        spun(p, "Secondary", (s * 5.4, *root), (s * 5.75, *root), [(0, 0.85), (1, 0.35)], 8)
        scroll(p, s * 5.6, root[0], root[1], 1.6, s, 2.0, "Gold", 0.2)


def drift(p):
    """Small loose feathers behind the wings."""
    for x, y, z, a, long in (
        (5.0, -6.4, -5.6, 0.5, 2.6),
        (-5.0, -6.4, -5.6, 0.5, 2.6),
        (4.2, -7.6, -17.0, 0.15, 2.2),
        (-4.2, -5.0, -1.8, 0.9, 2.0),
    ):
        feather(p, x, (y, z), a, long, 1.0, "Ivory", "Gold", 0.16)


def build():
    b = Remake("GodReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.25, 0.35),
        Secondary=(0.55, 0.25),
        Accent=(0.85, 0.3),
        Gold=(0.85, 0.3),
        Hardware=(0.6, 0.4),
        Detail=(0.8, 0.25),
        Ivory=(0.1, 0.5),
    )
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    drift(b.node("drift"))
    return b
