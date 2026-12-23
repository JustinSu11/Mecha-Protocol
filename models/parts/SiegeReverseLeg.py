"""Trench Hopper: a reverse-joint leg whose shin is a steam hammer. A riveted boiler with a firedoor on each flank is the thigh, a
steam cylinder, two cast columns, a red hammer tup and a hot billet on its anvil are the shin, and a broad hobnailed iron shoe with
trench spades is the foot.

Made from scratch together with its effect. The pieces are those of a steam hammer (cylinder, piston rod, tup, guide columns,
anvil, https://en.wikipedia.org/wiki/Steam_hammer) and of a locomotive boiler (firebox, firedoor, bands, safety valve, chimney,
https://en.wikipedia.org/wiki/Fire-tube_boiler). The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

import math

from kit.remake import TAU, Matrix, Remake, Vector, boltring, box, frame, lug, noise, pipe

GRADE = "Siege"
PLAIN = 9000
# Engine green, hammer red, black iron, steel with brass, and the orange of a coal fire.
PAINTS = {
    "Primary": "#2f7a55",
    "Accent": "#c22d1d",
    "Hardware": "#201e22",
    "Detail": "#a7a9ad",
    "Gold": "#d79b35",
    "Glow": "#ff8a24",
}
GLOW = "#ff8a24"

MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Gold",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Gold",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Glow.Shin": [("shin", ("Glow",))],
    # The hammer and its rod, which rise and fall.
    "Accent.Shin": [("tup", None)],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Gold",))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
}

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
THIGH, SHIN = KNEE - HIP, ANKLE - KNEE
# Along the shin and out of its front.
WAY = SHIN.normalized()
FRONT = Vector((0, -WAY.z, WAY.y))


def sooty(point, _facing):
    much = 0.65 * noise.noise(point * 0.4) + 0.35 * noise.noise(point * 1.5)
    return 0.62 if much > 0.28 else 0.82 if much > 0.1 else 1.0


SHADES = {"Primary": sooty}


def on(t, out=0.0, side=0.0):
    """A point of the shin: t of the way down, `out` to the front."""
    return KNEE + SHIN * t + FRONT * out + X * side


def band(p, color, at, way, radius, long):
    way = way.normalized()
    p.turned(color, at - way * long / 2, at + way * long / 2, [(0, radius * 0.9), (0.2, radius), (0.8, radius), (1, radius * 0.9)], 32)


def block(p, color, t0, t1, wide, deep, cut=0.6, out=0.0, side=0.0):
    """An eight-sided block along the shin, with chamfered ends."""

    def ring(t, k):
        w, d, c = wide * k, deep * k, cut * k
        pts = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
        return [tuple(on(t, out + b, side + a)) for a, b in pts]

    e = 0.45 / SHIN.length
    p.loft(color, Matrix.Identity(4), [ring(t0, 0.86), ring(t0 + e, 1), ring(t1 - e, 1), ring(t1, 0.86)])


def thigh(p):
    way = THIGH.normalized()
    # The mounting plate and the saddle that holds the boiler.
    p.turned("Hardware", (0, 0, 25), (0, 0, 23.4), [(0, 4.9), (0.2, 5.3), (0.8, 5.3), (1, 4.6)], 32)
    boltring(p, (0, 0, 23.45), X, -Y, 4.4, 8, 0.36, 0.2)
    lug(p, HIP - X * 4.9, HIP + X * 4.9, 2.9)

    def at(t):
        # A little to the front of the bone, so that the barrel's back stays in the block.
        return HIP + THIGH * t + Vector((0, 1.0, 0))

    # The boiler: a fat barrel along the thigh with a domed end at each side, brass bands and rows of rivets.
    p.turned("Primary", at(0.08), at(0.84), [(0, 1.8), (0.07, 3.7), (0.14, 4.3), (0.5, 4.55), (0.86, 4.3), (0.93, 3.6), (1, 1.8)], 36)
    front = Vector((0, -way.z, way.y))
    for t in (0.19, 0.34, 0.68, 0.8):
        band(p, "Gold", at(t), way, 4.68, 0.55)
        for i in range(14):
            a = TAU * i / 14 + 0.2
            out = X * math.cos(a) + front * math.sin(a)
            c = at(t + 0.035) + out * 4.35
            p.turned("Detail", c, c + out * 0.38, [(0, 0.24), (1, 0.12)], 6)
    # A firedoor on each flank: a thick iron frame, the fire behind three bars, hinges and a latch.
    for s in (1, -1):
        c = at(0.52) + X * s * 4.1
        o = X * s
        p.turned("Hardware", c, c + o * 1.15, [(0, 3.3), (0.6, 3.3), (0.85, 3.05), (1, 2.45), (0.75, 2.35)], 32)
        p.turned("Glow", c + o * 0.6, c + o * 1.12, [(0, 2.36), (0.8, 2.25), (1, 1.4)], 32)
        for k in (-1.15, 0, 1.15):
            pipe(p, "Hardware", [c + o * 1.15 + Y * k - Z * 2.3, c + o * 1.35 + Y * k, c + o * 1.15 + Y * k + Z * 2.3], 0.24, 8, 4)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            q = c + o * 0.95 + (Y * math.cos(a) + Z * math.sin(a)) * 2.88
            p.turned("Gold", q, q + o * 0.45, [(0, 0.3), (1, 0.22)], 6)
        for k in (-1.3, 1.3):
            p.slab("Detail", frame(c + o * 1.1 + Y * 3.0 + Z * k, Y * s, Z), box(-0.7, -0.35, 0.5, 0.35, 0.12), 0.3, 0.08)
    # Chimney out of the back near the hip, with a flared cap.
    a = at(0.24) - front * 3.6
    top = a - front * 0.7 + Z * 3.6
    pipe(p, "Hardware", [a, a - front * 0.6 + Z * 0.8, top], 1.15, 14, 5)
    p.turned("Gold", top - Z * 0.3, top + Z * 1.3, [(0, 1.2), (0.3, 1.35), (0.8, 1.85), (1, 1.75), (0.95, 1.05)], 20)
    # Safety valve and whistle on the front.
    base = at(0.27) + front * 4.3
    p.turned("Gold", base, base + front * 1.7, [(0, 1.1), (0.3, 1.1), (0.4, 0.55), (0.65, 0.55), (0.72, 1.0), (1, 0.35)], 14)
    # A pressure gauge on the front.
    g = at(0.55) + front * 4.3
    p.turned("Gold", g, g + front * 0.9, [(0, 1.35), (0.7, 1.45), (1, 1.2), (0.85, 1.0)], 24)
    p.turned("Detail", g + front * 0.3, g + front * 0.8, [(0, 1.02), (1, 0.95)], 24)
    pipe(p, "Hardware", [g + front * 0.85, g + front * 0.9 + Vector((0.6, 0, 0.55))], 0.12, 6, 1)
    # Two copper-bright steam pipes down the back to the knee, and two iron side rods to the knee drum.
    for s in (1, -1):
        pipe(
            p,
            "Gold",
            [at(0.2) - front * 3.6 + X * s * 2.0, at(0.55) - front * 4.5 + X * s * 2.6, at(0.9) - front * 2.2 + X * s * 3.4],
            0.48,
            10,
            6,
        )
        a, c = at(0.76) + X * s * 4.4, KNEE + X * s * 4.6
        pipe(p, "Hardware", [a, c], 0.95, 10, 1)
        band(p, "Detail", a, c - a, 1.3, 0.8)


def shin(p, tup):
    lug(p, KNEE - X * 5.6, KNEE + X * 5.6, 2.2)
    # The steam cylinder under the knee: flanges, bolts, a lagging of green.
    p.turned("Hardware", on(0.02), on(0.11), [(0, 1.8), (1, 2.3)], 24)
    p.turned("Primary", on(0.11), on(0.33), [(0, 2.9), (0.08, 3.15), (0.92, 3.15), (1, 2.9)], 32)
    for t in (0.11, 0.33):
        p.turned("Detail", on(t - 0.018), on(t + 0.018), [(0, 3.4), (0.3, 3.75), (0.7, 3.75), (1, 3.4)], 32)
        for i in range(10):
            a = TAU * i / 10
            c = on(t - 0.035) + (X * math.cos(a) + FRONT * math.sin(a)) * 3.4
            p.turned("Gold", c, c + WAY * SHIN.length * 0.07, [(0, 0.28), (1, 0.28)], 6)
    band(p, "Gold", on(0.22), WAY, 3.28, 0.5)
    p.turned("Hardware", on(0.34), on(0.39), [(0, 1.7), (0.5, 1.5), (1, 1.0)], 20)
    # Steam chest and valve lever on the front of the cylinder.
    block(p, "Hardware", 0.14, 0.29, 1.3, 0.9, 0.4, out=3.5)
    pipe(p, "Detail", [on(0.2, 4.3), on(0.12, 6.0)], 0.3, 8, 1)
    p.turned("Accent", on(0.12, 6.0) - X * 0.8, on(0.12, 6.0) + X * 0.8, [(0, 0.35), (0.2, 0.6), (0.8, 0.6), (1, 0.35)], 12)
    # The two cast columns, spreading toward the anvil like an A, with ribs and guide rails.
    for s in (1, -1):
        path = [on(0.12, 0, s * 3.0), on(0.3, -0.3, s * 3.9), on(0.6, -0.4, s * 4.4), on(0.86, 0, s * 4.9), on(1.0, 0, s * 3.9)]
        pipe(p, "Primary", path, lambda q: 0.85 + 0.35 * q, 10, 6)
        pipe(p, "Detail", [on(0.38, 0.4, s * 3.15), on(0.78, 0.4, s * 3.35)], 0.42, 8, 1)
        for t in (0.42, 0.74):
            pipe(p, "Hardware", [on(t, 0.3, s * 3.2), on(t, -0.3, s * 4.6)], 0.5, 8, 1)
        for t in (0.36, 0.55, 0.86):
            c = on(t, -0.3, s * (4.3 if t < 0.5 else 4.9))
            p.turned("Gold", c, c + X * s * 0.9, [(0, 0.65), (0.6, 0.65), (1, 0.35)], 8)
    # Cross tie behind.
    pipe(p, "Hardware", [on(0.56, -1.8, -4.3), on(0.56, -2.6), on(0.56, -1.8, 4.3)], 0.55, 10, 5)
    # The hot billet on the anvil.
    p.turned(
        "Glow", on(0.795, 0.3, -2.7), on(0.795, 0.3, 2.7), [(0, 0.3), (0.12, 0.8), (0.3, 0.95), (0.7, 0.95), (0.88, 0.8), (1, 0.3)], 14
    )
    block(p, "Detail", 0.83, 0.87, 2.9, 3.0, 0.7, out=0.2)
    block(p, "Hardware", 0.87, 0.93, 2.2, 2.1, 0.7)
    block(p, "Hardware", 0.92, 1.0, 3.5, 2.9, 1.0)
    # The hammer: piston rod, a key collar and the heavy red tup with its steel die.
    tup.turned("Detail", on(0.22), on(0.52), [(0, 0.8), (1, 0.8)], 16)
    band(tup, "Gold", on(0.47), WAY, 1.45, 0.8)
    block(tup, "Accent", 0.49, 0.67, 2.75, 2.7, 0.9, out=0.3)
    for t in (0.53, 0.63):
        block(tup, "Detail", t - 0.012, t + 0.012, 2.95, 2.9, 1.0, out=0.3)
    block(tup, "Hardware", 0.665, 0.71, 2.2, 2.3, 0.6, out=0.3)
    for s in (1, -1):
        c = on(0.58, 0.3, s * 2.6)
        tup.turned("Gold", c, c + X * s * 0.55, [(0, 1.1), (0.6, 1.1), (1, 0.6)], 8)
    c = on(0.58, 3.0)
    tup.turned("Gold", c, c + FRONT * 0.45, [(0, 1.0), (0.6, 1.0), (1, 0.4)], 8)


def foot(p):
    lug(p, ANKLE - X * 4.8, ANKLE + X * 4.8, 2.1)

    def plate(z, rx, front, back, cut):
        return [
            (-rx + cut, back, z),
            (rx - cut, back, z),
            (rx, back + cut, z),
            (rx, front - cut * 1.6, z),
            (rx - cut * 1.6, front, z),
            (-rx + cut * 1.6, front, z),
            (-rx, front - cut * 1.6, z),
            (-rx, back + cut, z),
        ]

    here = Matrix.Identity(4)
    # Cheek plates from the ankle down to the shoe.
    for s in (1, -1):
        place = frame((s * 3.0, 0, 0), Y * s, Z)
        cheek = [(s * y, z) for y, z in ((2.6, -15.5), (5.6, -16.2), (8.2, -22.6), (-1.0, -22.6), (1.2, -18))]
        p.slab("Primary", place, cheek if s > 0 else cheek[::-1], 0.8, 0.2)
        for y, z in ((0.6, -21.5), (6.6, -21.5), (4.6, -18)):
            p.bolt(place, s * y, z, 0.8, 0.42, "Gold")
    pipe(p, "Detail", [(0, 4, -17), (0, 3.2, -22.4)], 1.5, 16, 1)
    # A thick spring buffer behind the ankle.
    pipe(p, "Gold", [(0, 1.8, -18), (0, -3.6, -22.2)], 0.75, 10, 1)
    for i in range(5):
        c = Vector((0, 1.0 - i * 0.95, -18.6 - i * 0.74))
        band(p, "Hardware", c, Vector((0, -5.4, -4.2)), 1.3, 0.45)
    # The broad shoe: a green deck on a black iron sole with a brass lip, hobnails and two trench spades.
    p.loft("Primary", here, [plate(-23.4, 5.2, 8.2, -5.0, 1.6), plate(-22.6, 5.0, 8.0, -4.8, 1.6), plate(-22.0, 3.6, 6.4, -3.2, 1.2)])
    p.loft("Detail", here, [plate(-23.75, 5.55, 8.7, -5.5, 1.7), plate(-23.35, 5.55, 8.7, -5.5, 1.7)])
    p.loft("Hardware", here, [plate(-25, 5.3, 8.4, -5.2, 1.7), plate(-24.7, 5.8, 9.0, -5.8, 1.8), plate(-23.75, 5.8, 9.0, -5.8, 1.8)])
    for x in (-4.1, 4.1):
        for y in (-3.6, -0.6, 2.4, 5.4):
            p.turned("Gold", (x, y, -22.9), (x, y, -22.2), [(0, 0.55), (0.6, 0.45), (1, 0.15)], 10)
    for x in (-3.2, 3.2):
        place = frame((x + 0.9, 0, 0), Y, Z)
        p.slab("Accent", place, [(6.2, -22.6), (7.6, -20.9), (9.4, -24.6), (8.0, -25)], 1.8, 0.35)
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 3.4, -5, -23.8), (s * 3.9, -7.6, -24.3), (s * 3.9, -8.5, -24.8)], 0.75, 8, 4)


class Paint:
    """The same piece, with some colors swapped: each mesh of the game model then holds one color only."""

    def __init__(self, part, swap):
        self.part, self.swap = part, swap

    def _to(self, color):
        return self.swap.get(color, color)

    def turned(self, color, *rest):
        self.part.turned(self._to(color), *rest)

    def loft(self, color, *rest):
        self.part.loft(self._to(color), *rest)

    def slab(self, color, *rest):
        self.part.slab(self._to(color), *rest)

    def bolt(self, place, x, y, z, r=0.34, channel="Detail"):
        self.part.bolt(place, x, y, z, r, self._to(channel))


def build():
    b = Remake("SiegeReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.4, 0.4), Accent=(0.4, 0.35), Hardware=(0.45, 0.5), Detail=(0.85, 0.3), Gold=(0.85, 0.3))
    nodes = {name: b.node(name, soft=0.08) for name in ("thigh", "shin", "foot", "tup")}
    thigh(Paint(nodes["thigh"], {"Detail": "Gold"}))
    shin(Paint(nodes["shin"], {"Accent": "Gold"}), Paint(nodes["tup"], {"Detail": "Accent", "Gold": "Accent", "Hardware": "Accent"}))
    foot(Paint(nodes["foot"], {"Detail": "Gold"}))
    return b
