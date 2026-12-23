"""Salvage wheel, "Patched Tire". One tire riveted together from pieces of six others (tractor, truck, bicycle, plane, mud and
forklift) on a painted tractor rim. A dynamo in the hub lights a ring of colored bulbs. The axle is x, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import lit

GRADE = "Salvage"
PAINTS = dict(
    Primary="#2fae62",
    Secondary="#73767c",
    Accent="#f4b51e",
    Hardware="#232125",
    Detail="#bcc0c4",
    Copper="#cf8c4c",
    Red="#d23a2a",
    Gold="#f4b51e",
    Ivory="#e6dec6",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Detail": [("*", ("Detail", "Secondary", "Ivory"))],
}
GLOW = "#ffffff"
PLAIN = 9000

BULBS = 15
RING = 5.3
# dark glass, color, hot middle
TINTS = [
    ((0.35, 0.02, 0.02), (1.0, 0.1, 0.06), (1.0, 0.6, 0.45)),
    ((0.35, 0.16, 0.0), (1.0, 0.62, 0.02), (1.0, 0.92, 0.55)),
    ((0.0, 0.25, 0.08), (0.08, 0.95, 0.3), (0.65, 1.0, 0.7)),
    ((0.02, 0.1, 0.4), (0.1, 0.5, 1.0), (0.65, 0.85, 1.0)),
    ((0.3, 0.0, 0.2), (1.0, 0.15, 0.7), (1.0, 0.7, 0.9)),
]


def bulb_look(at):
    """Which bulb a point is on, and how hot it is there. The lens in the middle of the hub is warm white."""
    r = math.hypot(at.y, at.z)
    if r < 3:
        return ((0.45, 0.18, 0.02), (1.0, 0.62, 0.15), (1.0, 0.93, 0.65)), 1 - r / 1.5
    i = round(math.atan2(at.z, at.y) / TAU * BULBS)
    a = TAU * i / BULBS
    off = math.hypot(r - RING, (math.atan2(at.z, at.y) - a + math.pi) % TAU * RING - math.pi * RING)
    return TINTS[i % 5], 1 - off / 0.75


SHADES = {"Glow": lit(GLOW, bulb_look)}


def W(a, r, x=0):
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72, a0=0.0, a1=None):
    """A ring around the axle from (x, r) points, or a piece of one."""
    if a1 is None:
        q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)
    else:
        q.loft(ch, FLAT, [[tuple(W(a0 + (a1 - a0) * i / n, r, x)) for x, r in prof] for i in range(n + 1)])


def on_side(a, r, x, s):
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def on_tread(a, r, x=0):
    return face(W(a, r, x), Vector((1, 0, 0)), W(a + math.pi / 2, 1), W(a, 1))


def carcass(w, ch, a0, a1, top, wide=3.25):
    """The body of one piece of tire: both side walls and a crown up to `top`."""
    lathe(
        w,
        ch,
        [(-2.3, 7.1), (-wide + 0.25, 7.5), (-wide, 8.8), (-wide, top - 1.1), (-wide + 0.45, top - 0.3), (-2.0, top),
         (2.0, top), (wide - 0.45, top - 0.3), (wide, top - 1.1), (wide, 8.8), (wide - 0.25, 7.5), (2.3, 7.1)],
        14, a0, a1,
    )  # fmt: skip


def tire(w):
    step = TAU / 6
    spans = [(k * step + 0.025 + 0.2, (k + 1) * step - 0.025 + 0.2) for k in range(6)]
    # 1: a tractor tire, with big slanted lugs
    a0, a1 = spans[0]
    carcass(w, "Hardware", a0, a1, 10.55, 3.4)
    for k in range(4):
        a = a0 + 0.13 + k * 0.23
        for s in (1, -1):
            a_ = a + (0.0 if s > 0 else 0.11)
            w.horn(
                "Hardware",
                [W(a_ + 0.11, 10.8, s * 0.15), W(a_ + 0.03, 11.0, s * 1.7), W(a_ - 0.05, 10.75, s * 3.15)],
                [0.42, 0.62, 0.55], 6, 0.85,
            )  # fmt: skip
    # 2: a truck tire: ribs that zigzag, and a white wall
    a0, a1 = spans[1]
    carcass(w, "Hardware", a0, a1, 10.8)
    for x in (-2.25, -0.75, 0.75, 2.25):
        pipe(w, "Hardware", [W(a0 + (a1 - a0) * i / 10, 10.95, x + (0.28 if i % 2 else -0.28)) for i in range(11)], 0.48, 6, 1)
    for s in (1, -1):
        lathe(w, "Ivory", [(s * 3.2, 8.5), (s * 3.42, 8.6), (s * 3.42, 9.45), (s * 3.2, 9.55)], 14, a0 + 0.04, a1 - 0.04)
    # 3: five bicycle tires side by side, with their tan walls
    a0, a1 = spans[2]
    carcass(w, "Hardware", a0, a1, 9.5, 3.0)
    for i, x in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
        hoop_ = [W(a0 + (a1 - a0) * k / 12, 10.6 - abs(x) * 0.12, x) for k in range(13)]
        pipe(w, "Hardware" if i % 2 == 0 else "Red", hoop_, 0.66, 8, 1)
        for dx in (-0.55, 0.55):
            pipe(w, "Copper", [W(a0 + (a1 - a0) * k / 12, 10.0 - abs(x) * 0.12, x + dx) for k in range(13)], 0.3, 6, 1)
    for s in (1, -1):
        lathe(w, "Copper", [(s * 2.95, 8.3), (s * 3.3, 8.45), (s * 3.3, 9.7), (s * 2.95, 9.85)], 14, a0 + 0.03, a1 - 0.03)
    # 4: a plane tire, grey and smooth, with straight grooves and painted marks
    a0, a1 = spans[3]
    carcass(w, "Secondary", a0, a1, 11.0, 3.3)
    for x0, x1 in ((-2.6, -1.6), (-1.25, -0.25), (0.25, 1.25), (1.6, 2.6)):
        lathe(w, "Secondary", [(x0, 10.9), (x0 + 0.15, 11.45), (x1 - 0.15, 11.45), (x1, 10.9)], 14, a0, a1)
    for s in (1, -1):
        lathe(w, "Red", [(s * 3.2, 9.7), (s * 3.42, 9.75), (s * 3.42, 10.0), (s * 3.2, 10.05)], 14, a0, a1)
        for k in range(5):
            w.slab("Ivory", on_side(a0 + 0.2 + k * 0.14, 8.8, s * 3.24, s), box(-0.42, -0.55, 0.42, 0.55, 0.14), 0.18, 0.04)
    # 5: a mud tire, all square knobs
    a0, a1 = spans[4]
    carcass(w, "Hardware", a0, a1, 10.5, 3.3)
    for k in range(6):
        a = a0 + 0.09 + k * 0.165
        for x in (-2.45, -0.82, 0.82, 2.45):
            off = 0.055 if abs(x) > 1 else 0
            w.slab("Hardware", on_tread(a + off, 10.35, x), box(-0.6, -0.55, 0.6, 0.55, 0.15), 1.1 if abs(x) < 1 else 0.85, 0.18)
        for s in (1, -1):
            w.slab("Hardware", on_side(a, 9.7, s * 3.15, s), box(-0.42, -0.9, 0.42, 0.9, 0.2), 0.45, 0.12)
    # 6: a solid red forklift tire with round holes
    a0, a1 = spans[5]
    carcass(w, "Red", a0, a1, 11.1, 3.35)
    for x in (-1.7, 0, 1.7):
        lathe(w, "Red", [(x - 0.6, 11.0), (x - 0.45, 11.45), (x + 0.45, 11.45), (x + 0.6, 11.0)], 14, a0, a1)
    for s in (1, -1):
        for k in range(4):
            c = W(a0 + 0.15 + k * 0.24, 9.35, s * 3.25)
            spun(w, "Hardware", c, c + Vector((s * 0.22, 0, 0)), [(0, 0.72), (0.8, 0.72), (1, 0.58)], 12)
    # the joints: a steel fishplate over each, down both walls, bolted and laced with wire
    for k in range(6):
        a = k * step + 0.2
        ch = "Accent" if k % 2 == 0 else "Detail"
        lathe(w, ch, [(-3.5, 10.0), (-2.9, 11.15), (-2.0, 11.5), (2.0, 11.5), (2.9, 11.15), (3.5, 10.0),
                      (3.35, 9.9), (2.75, 10.8), (-2.75, 10.8), (-3.35, 9.9)], 3, a - 0.055, a + 0.055)  # fmt: skip
        for x in (-1.5, 0, 1.5):
            w.bolt(on_tread(a, 11.45, x), 0, 0, 0, 0.26)
        for s in (1, -1):
            f = on_side(a, 9.15, s * 3.3, s)
            w.slab(ch, f, box(-0.6, -1.35, 0.6, 1.1, 0.3), 0.3, 0.08)
            for y in (-0.8, 0.45):
                w.bolt(f, 0, y, 0.3, 0.27)
            for e in (-1, 1):
                for y in (-1.0, -0.2, 0.6):
                    w.horn(
                        "Detail",
                        [W(a + e * 0.06, 9.15 + y, s * 3.5), W(a + e * 0.1, 9.45 + y, s * 3.62), W(a + e * 0.135, 9.35 + y, s * 3.4)],
                        [0.09, 0.1, 0.08], 5,
                    )  # fmt: skip


def rim(w, hoops):
    # the hoops are a node of their own that the plain model keeps as it is, or the rim turns into shards
    lathe(hoops, "Primary", [(-3.0, 7.55), (-3.15, 7.0), (-2.7, 6.5), (-2.0, 6.2), (2.0, 6.2), (2.7, 6.5), (3.15, 7.0), (3.0, 7.55),
                         (2.5, 7.35), (2.2, 6.85), (-2.2, 6.85), (-2.5, 7.35)], 30)  # fmt: skip
    for s in (1, -1):
        # the outer flange and the pressed ring that carries the bulbs
        lathe(hoops, "Primary", [(s * 2.6, 6.0), (s * 3.3, 6.2), (s * 3.45, 6.85), (s * 3.1, 7.2), (s * 2.6, 7.0)], 30)
        lathe(w, "Hardware", [(s * 1.9, 4.5), (s * 2.6, 4.6), (s * 2.65, 6.05), (s * 1.9, 6.15)], 60)
        for i in range(24):
            w.rivet(on_side(TAU * i / 24, 6.8, s * 3.3, s), 0, 0, 0, 0.17)
        # five pressed spokes with long holes between them
        for i in range(5):
            a = TAU * (i + 0.5) / 5 + math.pi / 2
            f = face(W(a, 0, s * 1.5), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            w.slab("Primary", f, [(-1.25, 1.5), (1.25, 1.5), (0.75, 3.2), (1.15, 4.75), (-1.15, 4.75), (-0.75, 3.2)], 0.9, 0.22)
            w.slab("Primary", f @ Matrix.Translation((0, 0, 0.85)), [(-0.3, 2.3), (0.3, 2.3), (0.22, 4.4), (-0.22, 4.4)], 0.35, 0.12)
            # a cast wheel weight hung on each spoke
            g = on_side(a, 3.75, s * 2.7, s)
            w.slab("Accent", g, [(-0.95, -0.75), (0.95, -0.75), (1.2, 0.65), (0, 0.95), (-1.2, 0.65)], 0.6, 0.18)
            for x in (-0.5, 0.5):
                w.bolt(g, x, 0, 0.6, 0.24)
        # the bulbs, each in a socket with two guard wires, and the red wire from one to the next
        for i in range(BULBS):
            a = TAU * i / BULBS
            c = W(a, RING, s * 2.55)
            out = Vector((s, 0, 0))
            spun(w, "Detail", c, c + out * 0.45, [(0, 0.78), (0.6, 0.82), (1, 0.72)], 10)
            tan = W(a + math.pi / 2, 1)
            pipe(w, "Detail", [c + out * 0.4 - tan * 0.7, c + out * 1.4, c + out * 0.4 + tan * 0.7], 0.09, 4, 3)
        pipe(w, "Red", [W(TAU * i / 45, RING + (0.85 if i % 3 else 0.55), s * 2.8) for i in range(46)], 0.13, 5, 2)
        # the dynamo: a finned drum on the hub with its copper windings in the open, and a lens in the middle
        spun(w, "Hardware", (s * 1.2, 0, 0), (s * 2.6, 0, 0), [(0, 3.0), (0.85, 3.0), (1, 2.75)], 32)
        lathe(w, "Detail", [(s * 2.55, 2.55), (s * 3.55, 2.55), (s * 3.65, 2.8), (s * 3.5, 3.0), (s * 2.55, 3.05)], 32)
        for i in range(8):
            a = TAU * i / 8
            coil(w, "Copper", W(a, 1.35, s * 3.0), W(a, 2.55, s * 3.0), 0.42, 5, 0.14, 4, 8)
            w.slab("Hardware", on_side(a + TAU / 16, 1.95, s * 2.55, s), box(-0.22, -0.65, 0.22, 0.65, 0.08), 0.9, 0.08)
            w.bolt(on_side(a + TAU / 16, 2.8, s * 3.55, s), 0, 0, 0, 0.18)
        spun(w, "Accent", (s * 2.6, 0, 0), (s * 3.55, 0, 0), [(0, 1.4), (0.8, 1.4), (1, 1.25)], 16)
        for i in range(3):
            a = TAU * i / 3 + 0.5
            pipe(w, "Detail", [W(a, 1.3, s * 3.5), W(a, 0.75, s * 4.35), (s * 4.55, 0, 0)], 0.12, 5, 3)


def glass(g):
    for s in (1, -1):
        for i in range(BULBS):
            c = W(TAU * i / BULBS, RING, s * 2.95)
            spun(g, "Glow", c, c + Vector((s * 0.95, 0, 0)), [(0, 0.55), (0.25, 0.68), (0.6, 0.6), (0.85, 0.4), (1, 0.08)], 10)
        spun(g, "Glow", (s * 3.3, 0, 0), (s * 4.15, 0, 0), [(0, 1.2), (0.35, 1.15), (0.7, 0.85), (0.9, 0.5), (1, 0.05)], 20)


def fork(p):
    """The still arm: a tractor's steering knuckle on a bent green tube, with a bottle dynamo that rides on the tire wall."""
    spun(p, "Detail", (-4.75, 0, 0), (-1.0, 0, 0), [(0, 0.8), (0.1, 1.05), (0.25, 1.05), (0.27, 0.75), (1, 0.75)], 20)
    spun(p, "Primary", (-4.7, 0, 0), (-3.7, 0, 0), [(0, 1.8), (0.2, 2.2), (0.8, 2.2), (1, 1.8)], 24)
    boltring(p, Vector((-4.7, 0, 0)), (0, -1, 0), (0, 0, 1), 1.55, 6, 0.24)
    pipe(p, "Primary", [(-4.0, 0, 1.5), (-4.05, -0.2, 6), (-4.0, -0.5, 9), (-3.2, -0.4, 10.9), (-1.6, 0, 11.3)], 0.85, 12, 5)
    for z in (2.7, 6.4, 8.7):
        spun(p, "Hardware", (-4.0, -0.22 - max(0, z - 6) * 0.1, z), (-4.0, -0.25 - max(0, z - 6) * 0.1, z + 0.6),
             [(0, 0.88), (0.2, 1.0), (0.8, 1.0), (1, 0.88)], 16)  # fmt: skip
    spring(p, (-4.35, 1.7, 1.4), (-4.35, 1.5, 9.4), 0.62, 9, 0.17, "Red", "Detail")
    lug(p, (-4.75, 1.7, 1.2), (-3.9, 1.7, 1.2), 0.55)
    lug(p, (-4.75, 1.5, 9.7), (-3.9, 1.5, 9.7), 0.55)
    # the bottle dynamo, its ribbed roller on the tire and its wire to the plate
    a, b = Vector((-4.3, -4.6, 7.9)), Vector((-4.25, -5.5, 5.4))
    spun(p, "Detail", a, b, [(0, 0.55), (0.1, 0.85), (0.55, 0.9), (0.62, 0.65), (1, 0.6)], 18)
    for t in (0.18, 0.4):
        spun(p, "Gold", a.lerp(b, t), a.lerp(b, t + 0.08), [(0, 0.96), (1, 0.96)], 18)
    spun(p, "Hardware", b, b.lerp(a, -0.4), [(0, 0.45), (0.2, 0.72), (0.9, 0.72), (1, 0.4)], 10)
    p.horn("Hardware", [(-4.35, -0.3, 8.6), (-4.6, -2.6, 8.4), (-4.45, -4.6, 7.2)], [0.42, 0.34, 0.45], 8)
    braid(p, [(-4.5, -4.5, 8.3), (-4.8, -3.6, 9.8), (-4.6, -2.2, 10.2), (-4.2, -1.3, 11.2)], 0.15, "Gold")
    p.slab("Hardware", frame((0, 0, 11.35), X, Y), box(-4.9, -3.3, 2.4, 3.3, 0.9), 0.65, 0.12)
    for x in (-3.9, 1.4):
        for y in (-2.45, 2.45):
            p.bolt(frame((x, y, 11.35), X, -Vector(Y)), 0, 0, 0, 0.3)
    stripes(p, face((-4.82, 0, 11.65), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 5.6, 0.6, 7, "Gold", "Hardware")


def build():
    b = Remake("SalvageWheel", (10, 24, 24), PAINTS, MESHES)
    b.round = (1, 2)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    tire(w)
    rim(w, b.node("keephoops", (0, 0, 0), None, 0))
    glass(b.node("bulbs", (0, 0, 0), None, 0))
    fork(b.main)
    b.shine = dict(
        Primary=(0.35, 0.34), Secondary=(0.2, 0.55), Accent=(0.45, 0.38), Hardware=(0.1, 0.66), Detail=(0.85, 0.32),
        Copper=(0.6, 0.45), Red=(0.15, 0.5), Gold=(0.6, 0.35), Ivory=(0, 0.65),
    )  # fmt: skip
    chips(w, 45, 3, "Primary", 0.8)
    return b
