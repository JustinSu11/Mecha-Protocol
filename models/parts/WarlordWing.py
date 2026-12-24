"""Warlord wing, "Lantern Raider", set Night Raid. A night raider's wing: near-black lacquered lamellar plates laced with indigo cord,
a saw-toothed trailing edge like a stealth bomber's, a lift fan like a throwing star, and a row of amber lanterns that hang in the
notches and breathe. The mech is at -x, +y is forward."""

from kit.remake import *  # noqa: F403
from kit.specials import balance, meshes

GRADE = "Warlord"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(
    Primary="#0d0c17", Secondary="#1e1f62", Accent="#3f3eaa", Gold="#c99a45", Hardware="#12131b", Detail="#7b819c", Ivory="#c8c4d8"
)
GLOW = "#ff9a1e"
MESHES = meshes({"Hardware.Fan": [("fan", None), ("keepfan", None)], "Primary.LawA": [("flap", None)]})
PLAIN = 9500


def glow_shade(point, _facing):
    """A lantern's light: bright around its middle and deeper orange at its caps. The stars on the crest stay bright."""
    k = 1.0 if point.z > 0.5 else max(0, 1 - abs(point.z + 1.0) / 1.4)
    return (1.0, 0.62 + 0.38 * k, 0.4 + 0.6 * k)


SHADES = {"Glow": glow_shade}

# The leading edge and the hinge line of the saw teeth, along the span: x, y.
LEAD = ((-28.0, 11.5), (-18.0, 11.6), (-4.0, 9.4), (10.0, 6.4), (22.0, 2.4), (27.0, -1.4), (29.6, -4.6))
HINGE = ((-28.0, -5.6), (-6.0, -5.2), (14.0, -5.6), (29.6, -6.2))
# The saw teeth behind the hinge line: where each starts, its point, and where it ends.
TEETH = (
    ((-24.4, -5.6), (-19.6, -14.4), (-9.6, -6.0)),
    ((-8.0, -6.0), (-1.4, -14.2), (7.4, -6.2)),
    ((9.0, -6.2), (15.0, -13.2), (21.6, -6.6)),
    ((23.0, -6.6), (27.0, -11.0), (29.6, -6.6)),
)
# Where a lantern hangs: in the root and in every notch between two teeth.
LANTERNS = ((-26.4, -9.4), (-8.8, -9.2), (8.2, -9.4), (22.3, -9.2))
FAN = Vector((-13.4, 2.6, 0))
FAN_R = 5.9


def lerp_at(table, x):
    for a, b in zip(table, table[1:]):
        if x <= b[0]:
            return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return table[-1][1]


def thick(x):
    return 1.75 - 1.15 * (x + 28) / 57.6


def top(x, y, lift=0.0):
    """How high the skin is: a wing section that is thickest a third of the way back."""
    lead, back = lerp_at(LEAD, x), lerp_at(HINGE, x)
    u = min(1, max(0, (lead - y) / max(0.1, lead - back)))
    shape = 0.35 + 0.65 * math.sin(math.pi * min(1, u * 0.75 + 0.14))
    return thick(x) * shape + lift


def lame(q, x, y0, wide, long, lift, high=None):
    """One lacquered scale of the armor: a round-ended plate whose rear end rides on the next row, laced with indigo cord."""
    h = wide / 2
    outline = [(-h, 0.0), (h, 0.0), (h, -long * 0.72), (h * 0.55, -long * 0.94), (0, -long), (-h * 0.55, -long * 0.94), (-h, -long * 0.72)]
    pts = [(x + a, y0 + b) for a, b in outline]
    high = high or top
    rise = lambda px, py, extra: (px, py, high(px, py) + lift * (y0 - py) / long + extra)
    q.loft(
        "Primary",
        FLAT,
        [
            [rise(px, py, -0.5) for px, py in pts],
            [rise(px, py, 0.12) for px, py in pts],
            [rise(x + (px - x) * 0.86, y0 + (py - y0) * 0.94 - 0.12, 0.42) for px, py in pts],
        ],
    )
    # the indigo edge round its free end
    edge = [rise(px, py, 0.22) for px, py in pts[2:]]
    pipe(q, "Secondary", [rise(x + h, y0, 0.22), *edge, rise(x - h, y0, 0.22)], 0.15, 6, 1)
    # two laced crosses and the knot holes
    for s in (-0.42, 0.42):
        cx, a, b = x + s * h, y0 - long * 0.18, y0 - long * 0.62
        for sx in (-1, 1):
            pipe(q, "Accent", [rise(cx - sx * 0.45, a, 0.5), rise(cx, (a + b) / 2, 0.66), rise(cx + sx * 0.45, b, 0.5)], 0.11, 5, 1)
        for yy in (a, b):
            q.rivet(Matrix.Translation(rise(cx, yy, 0.36)), 0, 0, 0, 0.2)


def skin(q):
    """The dark core under the plates, a closed wing section from the root to the tip."""
    xs = [-28.0 + 57.6 * i / 32 for i in range(33)]
    rings = []
    for x in xs:
        lead, back = lerp_at(LEAD, x), lerp_at(HINGE, x)
        us = [0, 0.04, 0.12, 0.3, 0.55, 0.8, 1.0]
        up = [(x, lead - (lead - back) * u, (top(x, lead - (lead - back) * u) - 0.35) if 0 < u < 1 else 0.0) for u in us]
        down = [(x, y, -z * 0.6) for x, y, z in reversed(up[1:-1])]
        rings.append(up + down)
    q.loft("Hardware", FLAT, rings)
    # spanwise ribs below
    for u in (0.3, 0.65):
        pipe(
            q,
            "Secondary",
            [
                (
                    x,
                    lerp_at(LEAD, x) - (lerp_at(LEAD, x) - lerp_at(HINGE, x)) * u,
                    -0.62 * top(x, lerp_at(LEAD, x) - (lerp_at(LEAD, x) - lerp_at(HINGE, x)) * u),
                )
                for x in xs
            ],
            0.3,
            6,
            1,
        )


def lantern(q, x, y):
    """A paper lantern in an iron cage, hung on a hooked arm behind the trailing edge."""
    hinge = lerp_at(HINGE, x)
    q.bent("Hardware", [(x, hinge + 0.4, 0.2), (x, (hinge + y) / 2, 1.55), (x, y, 0.9)], [0.75, 0.6, 0.5], 0.42, (1, 0, 0))
    spun(q, "Gold", (x, y, 0.55), (x, y, 1.1), [(0, 0.75), (0.4, 0.55), (0.7, 0.3), (1, 0.22)], 12)
    spun(q, "Gold", (x, y, 0.15), (x, y, 0.65), [(0, 1.3), (0.5, 1.45), (1, 0.6)], 6)
    spun(q, "Glow", (x, y, -2.2), (x, y, 0.25), [(0, 0.75), (0.2, 1.22), (0.5, 1.34), (0.8, 1.22), (1, 0.75)], 18)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        d = Vector((math.cos(a), math.sin(a), 0))
        pipe(
            q,
            "Hardware",
            [Vector((x, y, z)) + d * r for z, r in ((0.25, 1.05), (-0.3, 1.42), (-1.0, 1.54), (-1.7, 1.42), (-2.25, 0.95))],
            0.14,
            5,
            2,
        )
    spun(q, "Gold", (x, y, -2.65), (x, y, -2.1), [(0, 0.5), (0.3, 1.1), (1, 0.95)], 6)
    spun(q, "Secondary", (x, y, -4.2), (x, y, -2.6), [(0, 0.55), (0.5, 0.36), (0.75, 0.18), (1, 0.3)], 8)  # tassel


def build():
    b = Remake("WarlordWing", (60, 30, 10), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.25, 0.55), Secondary=(0.4, 0.45), Accent=(0.3, 0.45), Gold=(0.9, 0.3), Hardware=(0.6, 0.4), Detail=(0.85, 0.35)
    )
    p = b.main
    p.bevel = 0.05
    skin(p)
    # ---- the armor: three rows of lames, each row over the next, broken by the ring of the fan
    for row in range(3):
        x = -26.6 + 1.5 * (row % 2)
        k = 0
        while x < 27.2:
            wide = 3.7 - 1.3 * (x + 27) / 56
            lead, back = lerp_at(LEAD, x), lerp_at(HINGE, x)
            chord = lead - back - 1.6
            y0 = lead - 1.7 - chord * row / 3.05
            long = chord / 3 * 1.14
            mid = Vector((x, y0 - long / 2, 0))
            if (mid - FAN).length > FAN_R + 1.8 + wide / 2 - 0.6 and long > 1.0:
                lame(p, x, y0, wide - 0.24, long, 0.55)
            x += wide
            k += 1
    # ---- the leading edge: a thick armored roll in sleeves, each sleeve ringed in brass, an indigo cord along it
    lx = [-27.8, -20.6, -13.4, -6.2, 1.0, 8.2, 15.4, 22.6, 29.0]
    for i, (x0, x1) in enumerate(zip(lx, lx[1:])):
        a = Vector((x0, lerp_at(LEAD, x0) - 0.7, 0.15))
        c = Vector((x1, lerp_at(LEAD, x1) - 0.7, 0.15))
        r = 1.7 - 0.13 * i
        spun(p, "Primary", a, c, [(0, r * 0.85), (0.05, r), (0.88, r * 0.96), (0.9, r * 0.76), (1, r * 0.72)], 16)
        d = (c - a).normalized()
        spun(p, "Gold", a + d * 0.2, a + d * 0.9, [(0, r), (0.3, r * 1.18), (0.7, r * 1.18), (1, r)], 16)
        pipe(p, "Accent", [a.lerp(c, e) + Vector((0, 0.25, r * 0.98)) for e in (0.16, 0.5, 0.84)], 0.2, 6, 1)
        for e in (0.32, 0.62):
            m = a.lerp(c, e)
            p.bent(
                "Secondary",
                [
                    m + Vector((0, -r * 1.02, -0.2)),
                    m + Vector((0, -r * 0.7, r * 0.8)),
                    m + Vector((0, 0, r * 1.06)),
                    m + Vector((0, r * 0.75, r * 0.75)),
                ],
                [1.0, 1.0, 1.0, 0.6],
                0.26,
                (1, 0, 0),
            )
    tip = Vector((29.0, lerp_at(LEAD, 29.0) - 0.7, 0.15))
    spun(p, "Gold", tip - Vector((0.5, -0.15, 0)), tip + Vector((0.9, -0.45, 0)), [(0, 0.85), (0.4, 0.7), (1, 0.05)], 10)
    # the hinge rail of the teeth
    for x0, x1 in ((-27.0, -9.0), (-8.6, 7.8), (8.2, 22.2), (22.6, 29.2)):
        spun(
            p, "Secondary", (x0, lerp_at(HINGE, x0), 0), (x1, lerp_at(HINGE, x1), 0), [(0, 0.45), (0.04, 0.65), (0.96, 0.65), (1, 0.45)], 12
        )
    # ---- the root: a fork on the cube, with a round brass crest
    face_ = frame((-30, 1.6, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Hardware", face_, box(-9.6, -4.6, 9.6, 4.6, 2.2), 1.4, 0.3)
    p.slab("Secondary", face_ @ Matrix.Translation((0, 0, 1.3)), box(-8.6, -3.6, 8.6, 3.6, 1.8), 0.6, 0.14)
    for y in (-8.6, 8.6):
        for z in (-2.4, 2.4):
            p.bolt(face_, y, z, 1.4, 0.55, "Gold")
    jaw = [(-28.8, -5.6), (-25.0, -5.0), (-21.0, 0.0), (-20.4, 4.0), (-22.6, 9.2), (-25.6, 11.2), (-28.8, 11.0)]
    for z in (2.0, -3.4):
        p.slab("Primary", frame((0, 0, z), X, Y), jaw, 1.4, 0.35)
        rim = [(x, y, z + 1.45) for x, y in jaw]
        pipe(p, "Gold", rim, 0.3, 6, 1)
    crest = Vector((-24.6, 3.0, 3.4))
    spun(p, "Gold", crest, crest + Vector((0, 0, 0.55)), [(0, 3.0), (0.6, 3.0), (1, 2.6)], 32)
    spun(p, "Hardware", crest + Vector((0, 0, 0.4)), crest + Vector((0, 0, 0.75)), [(0, 2.3), (1, 2.15)], 32)
    # a crescent moon and three stars, the raider's mark
    moon = [crest + Vector((math.cos(a) * 1.35, math.sin(a) * 1.35, 0.85)) for a in (math.radians(70 + 220 * i / 14) for i in range(15))]
    pipe(p, "Ivory", moon, lambda t: 0.08 + 0.45 * math.sin(math.pi * t), 8, 1)
    for x, y, r in ((0.5, 0.7, 0.42), (0.9, -0.5, 0.3), (-0.1, -0.15, 0.22)):
        c = crest + Vector((x, y, 0.7))
        spun(p, "Glow", c, c + Vector((0, 0, 0.35)), [(0, r), (0.6, r * 0.9), (1, r * 0.4)], 5)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        p.bolt(frame((crest.x + math.cos(a) * 2.65, crest.y + math.sin(a) * 2.65, 3.95), X, Y), 0, 0, 0, 0.22, "Detail")
    # ---- the lift fan's duct: an iron ring through the wing, a brass lip, stators below
    for z0, z1, r0, r1, ch in (
        (-2.6, 2.0, FAN_R, FAN_R + 1.0, "Hardware"),
        (2.0, 2.55, FAN_R, FAN_R + 1.5, "Gold"),
        (2.55, 2.9, FAN_R + 0.25, FAN_R + 0.75, "Secondary"),
    ):
        sides = 48
        p.loft(
            ch,
            FLAT,
            [
                [tuple(FAN + Vector((math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z))) for i in range(sides)]
                for z, r in ((z0, r0), (z0, r1), (z1 - 0.15, r1), (z1, r1 - 0.15), (z1, r0), (z0, r0))
            ],
            False,
        )
    for i in range(12):
        a = TAU * i / 12
        p.bolt(frame(FAN + Vector((math.cos(a) * (FAN_R + 1.15), math.sin(a) * (FAN_R + 1.15), 2.55)), X, Y), 0, 0, 0, 0.24, "Detail")
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.bent(
            "Secondary",
            [FAN + Vector((0, 0, -2.1)), FAN + Vector((math.cos(a) * FAN_R, math.sin(a) * FAN_R, -2.1))],
            [0.8, 0.8],
            0.4,
            (0, 0, 1),
        )
    spun(p, "Hardware", FAN + Vector((0, 0, -2.4)), FAN + Vector((0, 0, -0.6)), [(0, 0.8), (0.5, 1.8), (1, 1.6)], 20)
    # ---- lanterns in the notches
    for x, y in LANTERNS:
        lantern(p, x, y)

    # ======== the lift fan: a throwing star ========
    f = b.node("fan", at=(FAN.x, FAN.y, 1.9), soft=0)
    for i in range(5):
        a = TAU * i / 5
        polar = lambda da, r, z, a=a: Vector((math.cos(a + da) * r, math.sin(a + da) * r, z))
        rings = []
        for r, lead, back, z in ((1.3, 0.55, -0.45, 0.0), (3.0, 0.62, -0.28, 0.12), (4.6, 0.55, -0.02, 0.24), (5.55, 0.42, 0.34, 0.3)):
            rings.append(
                [
                    tuple(polar(lead, r, z - 0.28)),
                    tuple(polar(lead * 0.6 + back * 0.4, r, z + 0.3)),
                    tuple(polar(back, r, z + 0.55)),
                    tuple(polar(back, r, z + 0.3)),
                ]
            )
        f.loft("Detail", FLAT, rings)
        pipe(f, "Accent", [polar(0.55, 1.6, -0.2), polar(0.62, 3.0, -0.1), polar(0.55, 4.6, 0.05), polar(0.42, 5.5, 0.1)], 0.18, 6, 2)
    spun(f, "Gold", (0, 0, -0.5), (0, 0, 1.3), [(0, 1.5), (0.6, 1.6), (0.75, 1.2), (1, 0.4)], 24)
    for i in range(5):
        f.bolt(frame((math.cos(TAU * i / 5 + 0.6) * 1.05, math.sin(TAU * i / 5 + 0.6) * 1.05, 1.0), X, Y), 0, 0, 0, 0.22, "Detail")
    balance(b, "fan")

    # ======== the saw teeth: control surfaces that tip together ========
    flap = b.node("flap", at=(0, lerp_at(HINGE, 0), 0), soft=0)
    y_hinge = lerp_at(HINGE, 0)
    for a, point, c in TEETH:
        a, point, c = Vector((*a, 0)), Vector((*point, 0)), Vector((*c, 0))
        local = lambda v, z: (v.x, v.y - y_hinge, z)
        outline = [
            a + Vector((0, -0.7, 0)),
            a.lerp(point, 0.6) + Vector((-0.5, -0.3, 0)),
            point,
            c.lerp(point, 0.6) + Vector((0.5, -0.3, 0)),
            c + Vector((0, -0.7, 0)),
        ]
        mid = sum(outline, Vector()) / len(outline)
        flap.loft(
            "Primary",
            FLAT,
            [[local(v, -0.28) for v in outline], [local(v, 0.18) for v in outline], [local(v.lerp(mid, 0.1), 0.6) for v in outline]],
        )
        pipe(flap, "Secondary", [local(v, 0.2) for v in outline], 0.34, 6, 1)
        # two rows of smaller lames on it, each narrower than the one ahead
        for row, (wide, y0) in enumerate(((2.9, -0.9), (2.7, -3.6))):
            line = y0 + (a.y + c.y) / 2 - 0.3
            if point.y > line - 3.0:
                continue
            k = (line - 2.0 - a.y) / (point.y - a.y)
            l, r = a.x + (point.x - a.x) * k, c.x + (point.x - c.x) * k
            n = int((r - l) / wide)
            for i in range(n):
                x = (l + r) / 2 + (i - (n - 1) / 2) * wide
                lame(flap, x, line - y_hinge, wide - 0.22, 3.0, 0.4, lambda px, py: 0.5 + 0.25 * row)
        for v in (a.lerp(c, 0.15), a.lerp(c, 0.85)):
            spun(
                flap,
                "Gold",
                local(v + Vector((-1.0, -0.1, 0)), 0),
                local(v + Vector((1.0, -0.1, 0)), 0),
                [(0, 0.55), (0.15, 0.85), (0.85, 0.85), (1, 0.55)],
                12,
            )
        end = point + Vector((0, 1.3, 0))
        spun(flap, "Gold", local(end, 0.3), local(end, 1.05), [(0, 0.55), (0.6, 0.5), (1, 0.2)], 6)
    b.spots["lanterns"] = [[x, y, -0.9] for x, y in LANTERNS]
    b.spots["fan"] = [FAN.x, FAN.y, -3.0, FAN_R]
    b.spots["edge"] = [[x, lerp_at(LEAD, x), 0.6] for x in (-20, -6, 8, 20, 29)]
    return b
