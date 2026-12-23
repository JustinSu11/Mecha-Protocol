"""Raider's Haul: a reverse-joint leg of a night raider. A great treasure chest, its lid ajar over glowing coins, is strapped into
the thigh; a blade of blued steel wound with black rope is the shin, with grappling hooks at knee and heel and a stolen strongbox
swinging from a chain; three hooked anchor claws are the foot.

Made from scratch together with its effect. The pieces are those of a grappling hook (shank, eye, curved flukes, rope,
https://en.wikipedia.org/wiki/Grappling_hook) and of an iron-bound strongbox (straps, rivets, hasp, lock plate,
https://en.wikipedia.org/wiki/Strongbox). The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

import math

from kit.remake import TAU, Matrix, Remake, Vector, _curve, coil, frame, lug, noise, pipe

GRADE = "Warlord"
PLAIN = 9000
# The Night Raid's indigo, black rope, iron, stolen wood, gold and the amber of its coins.
PAINTS = {
    "Primary": "#4038b0",
    "Secondary": "#8a4a26",
    "Hardware": "#19171f",
    "Detail": "#9b9db2",
    "Gold": "#eeb238",
    "Glow": "#ffc040",
    "Accent": "#eeb238",
}
GLOW = "#ffc040"

MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Gold",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",))],
    # The stolen box that swings on its chain: its boards, and all of its gold.
    "Secondary.Shin": [("loot", ("Secondary",))],
    "Accent.Shin": [("loot", ("Gold",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Accent.Foot": [("foot", ("Gold",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",))],
}

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
I = Matrix.Identity(4)
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
THIGH, SHIN = KNEE - HIP, ANKLE - KNEE
WAY = SHIN.normalized()
FRONT = Vector((0, -WAY.z, WAY.y))
# Where the chain of the swinging box hangs from.
HOOK = Vector((0, -0.2, 0.2))


def weathered(point, _facing):
    much = 0.65 * noise.noise(point * 0.45) + 0.35 * noise.noise(point * 1.7)
    return 0.62 if much > 0.27 else 0.82 if much > 0.1 else 1.0


SHADES = {"Primary": weathered, "Secondary": weathered}


def on(t, out=0.0, side=0.0):
    return KNEE + SHIN * t + FRONT * out + X * side


def hook(p, root, way, curl, long, r):
    """One fluke: out along `way`, bent round toward `curl`, ending in a barbed point."""
    way, curl = way.normalized(), curl.normalized()
    pts = [root, root + way * long * 0.55, root + way * long + curl * long * 0.25, root + way * long * 0.9 + curl * long * 0.7]
    pipe(p, "Detail", pts, lambda q: r * (1.0 if q < 0.6 else 1.0 - (q - 0.6) * 2.1), 10, 8)
    tip = pts[-1]
    p.turned("Gold", tip - curl * 0.2 + way * 0.15, tip + curl * 0.9 - way * 0.35, [(0, r * 0.8), (1, 0.06)], 8)


def chest(p, place, w, d, h, ajar, seams=True):
    """A chest of boards with iron straps, a domed lid lifted by `ajar` and coins that glow inside. `place` has its floor's middle,
    with x across, y to the front and z up."""

    def at(x, y, z):
        return place @ Vector((x, y, z))

    def slabbed(color, x0, x1, y0, y1, z0, z1, c=0.25):
        ring = lambda z, k: [
            tuple(at(x, y, z))
            for x, y in (
                (x0 + c, y0),
                (x1 - c, y0),
                (x1, y0 + c),
                (x1, y1 - c),
                (x1 - c, y1),
                (x0 + c, y1),
                (x0, y1 - c),
                (x0, y0 + c),
            )
        ]
        p.loft(color, I, [ring(z0, 1), ring(z1, 1)])

    slabbed("Secondary", -w, w, -d, d, 0, h, 0.5)
    # The lid: a half barrel, hinged at the back and lifted at the front.
    rings = []
    for i in range(9):
        a = math.pi * i / 8
        y, z = -d * math.cos(a), d * 0.7 * math.sin(a)
        lift = ajar * (y + d) / (2 * d)
        rings.append((y, z + h + 0.15 + lift))
    p.loft("Secondary", I, [[tuple(at(x, y, z)) for y, z in rings] for x in (-w, w)])
    for x in (-w * 0.96, -w * 0.45, w * 0.45, w * 0.96):
        pipe(p, "Hardware", [at(x, y, z + 0.08) for y, z in rings], 0.34, 8, 1)
        pipe(p, "Hardware", [at(x, -d - 0.05, 0), at(x, -d - 0.05, h)], 0.34, 8, 1)
        pipe(p, "Hardware", [at(x, d + 0.05, 0), at(x, d + 0.05, h)], 0.34, 8, 1)
        for z in (h * 0.2, h * 0.75):
            for s in (-1, 1):
                p.turned("Gold", at(x, s * d, z), at(x, s * (d + 0.6), z), [(0, 0.28), (1, 0.14)], 6)
    # Gold rims of the mouth, the lock plate with its keyhole, and the heaped coins.
    for z0, z1, lift in ((h - 0.35, h, 0), (h + 0.15, h + 0.5, ajar)):
        for y, up in ((d + 0.05, lift), (-d - 0.05, 0)):
            pipe(p, "Gold", [at(-w, y, z1 + up - 0.2), at(w, y, z1 + up - 0.2)], 0.3, 8, 1)
    slabbed("Gold", -0.9, 0.9, d, d + 0.45, h - 2.0, h - 0.4, 0.3)
    p.turned("Hardware", at(0, d + 0.3, h - 1.2), at(0, d + 0.6, h - 1.2), [(0, 0.3), (1, 0.25)], 8)
    slabbed("Glow", -w + 0.45, w - 0.45, -d + 0.3, d - 0.25, h - 0.1, h + ajar * 0.62, 0.3)
    for i in range(22):
        x = (((i * 0.618) % 1) * 2 - 1) * (w - 0.8)
        y = d - 0.35 - (i % 4) * 0.55
        z = h + ajar * 0.6 * (y + d) / (2 * d) + 0.15 * (i % 2)
        p.turned("Gold", at(x, y, z), at(x + 0.12, y + 0.15, z + 0.28), [(0, 0.55), (0.8, 0.55), (1, 0.4)], 10)


def rope(p, pts, thick, ties):
    """Thick rope of three strands wound round each other along `pts`, tied with the lashings in `ties`: (how far along, kind).
    `thick` is the whole rope's radius, a function of the way along, 0 to 1."""
    line = _curve(pts, 14)
    long = [0.0]
    for a, b in zip(line, line[1:]):
        long.append(long[-1] + (b - a).length)
    frames, u = [], X
    for i, c in enumerate(line):
        ahead = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        u = (u - ahead * u.dot(ahead)).normalized()
        frames.append((c, ahead, u, ahead.cross(u)))
    for k in range(3):
        strand = []
        for i, (c, _, u, v) in enumerate(frames):
            turn = TAU * (k / 3 + long[i] / 6.5)
            strand.append(c + (u * math.cos(turn) + v * math.sin(turn)) * thick(long[i] / long[-1]) * 0.5)
        pipe(p, "Primary", strand, lambda q: thick(q) * 0.52, 7, 1)
    for t, kind in ties:
        i = min(range(len(line)), key=lambda i: abs(long[i] - long[-1] * t))
        c, ahead, _, _ = frames[i]
        r = thick(t)
        # The face of the lashing that looks away from the leg.
        out = X * (1 if c.x > 0.5 else -1 if c.x < -0.5 else 0)
        out = out if out.length else -ahead.cross(X)
        out = (out - ahead * out.dot(ahead)).normalized()
        side = ahead.cross(out)
        if kind == "knot":
            coil(p, "Hardware", c - ahead * 0.75, c + ahead * 0.75, r * 0.94, 3, 0.3, 6, 12)
            knob = c + out * r * 0.8
            p.turned("Hardware", knob - side * 0.7, knob + side * 0.7, [(0, 0.2), (0.3, 0.55), (0.7, 0.55), (1, 0.2)], 10)
        elif kind == "buckle":
            p.turned("Hardware", c - ahead * 0.5, c + ahead * 0.5, [(0, r), (0.2, r * 1.07), (0.8, r * 1.07), (1, r)], 16)
            mid = c + out * r * 1.08
            corners = [mid + ahead * a + side * b for a, b in ((-0.85, -0.75), (0.85, -0.75), (0.85, 0.75), (-0.85, 0.75))]
            pipe(p, "Gold", corners + corners[:1], 0.2, 6, 1)
            pipe(p, "Gold", [mid - ahead * 0.85, mid + ahead * 0.6 + out * 0.15], 0.17, 6, 1)
        else:
            p.turned("Gold", c - ahead * 0.85, c + ahead * 0.85, [(0, r), (0.12, r * 1.08), (0.88, r * 1.08), (1, r)], 8)
            for a in (-0.45, 0.45):
                stud = c + ahead * a + out * r * 1.03
                p.turned("Hardware", stud, stud + out * 0.3, [(0, 0.3), (1, 0.15)], 8)


def thigh(p):
    way = THIGH.normalized()
    front = Vector((0, -way.z, way.y))
    p.turned("Hardware", (0, 0, 25), (0, 0, 23.4), [(0, 4.8), (0.2, 5.2), (0.8, 5.2), (1, 4.5)], 32)
    p.turned("Gold", (0, 0, 23.5), (0, 0, 22.8), [(0, 4.6), (1, 4.0)], 32)
    for i in range(8):
        t = TAU * i / 8
        p.bolt(frame((0, 0, 22.9), X, -Y), 3.6 * math.cos(t), 3.6 * math.sin(t), 0, 0.36, "Detail")
    lug(p, HIP - X * 5.2, HIP + X * 5.2, 2.6)
    # Two curved indigo side ropes from hip to knee that cradle the chest.
    for s in (1, -1):
        pts = [
            HIP + X * s * 3.95,
            HIP.lerp(KNEE, 0.35) + X * s * 4.05 - front * 3.3,
            HIP.lerp(KNEE, 0.75) + X * s * 4.05 - front * 2.6,
            KNEE + X * s * 3.95,
        ]
        rope(p, pts, lambda q: 1.3 + 0.15 * math.sin(math.pi * q), ((0.2, "knot"), (0.43, "buckle"), (0.66, "plate"), (0.85, "knot")))
    for t in (0.12, 0.88):
        pipe(p, "Hardware", [HIP.lerp(KNEE, t) - X * 4.6, HIP.lerp(KNEE, t) + X * 4.6], 0.9, 10, 1)
    # The thigh bone behind the chest, with struts that carry the shelf and a band that holds the lid.
    mid = HIP.lerp(KNEE, 0.5) - front * 1.6
    rope(p, [HIP, mid, KNEE], lambda q: 1.65, ((0.25, "plate"), (0.52, "knot"), (0.8, "buckle")))
    for s in (1, -1):
        x = X * s * 2.6
        pipe(p, "Detail", [mid + x * 0.4 + Z * -4.0, Vector((0, 0.6, 6.4)) + x], 0.6, 10, 1)
        pipe(p, "Hardware", [HIP.lerp(KNEE, 0.14) + x * 0.6, Vector((0, -1.6, 17.4)) + x], 0.55, 8, 1)
    # The chest, upright on a shelf in the front of the thigh, lid ajar to the front.
    floor = Vector((0, -0.8, 7.6))
    chest(p, Matrix.Translation(floor), 4.4, 3.8, 5.6, 2.8)
    p.slab(
        "Primary", frame(floor - Z * 0.9, X, Y), [(-4.8, -4.2), (4.8, -4.2), (4.8, 3.2), (2.8, 4.6), (-2.8, 4.6), (-4.8, 3.2)], 0.9, 0.25
    )
    # Black rope that ties the chest in: crossed over its sides.
    for s in (1, -1):
        x = X * s * 4.75
        for a, c in (((3.0, 7.8), (-3.2, 14.0)), ((-3.2, 8.0), (3.0, 13.6))):
            pipe(
                p,
                "Hardware",
                [floor + x + Y * a[0] + Z * (a[1] - 8.3), floor + x * 1.08, floor + x + Y * c[0] + Z * (c[1] - 8.3)],
                0.36,
                8,
                1,
            )
    pipe(p, "Hardware", [floor + X * 4.4 + Z * 2.6, floor + Y * 3.7 + Z * 2.2, floor - X * 4.4 + Z * 2.6], 0.4, 8, 5)
    pipe(p, "Hardware", [HIP.lerp(KNEE, 0.1) - front * 2, Vector((0, -5.5, 11)), KNEE - front * -1.0 + Z * 2], 0.8, 8, 6)


def shin(p, loot):
    lug(p, KNEE - X * 5.5, KNEE + X * 5.5, 2.2)
    # Grappling hooks behind the knee, on both sides.
    for s in (1, -1):
        hook(p, KNEE + X * s * 4.4 + Y * 1.5, Vector((s * 0.12, -0.6, 0.75)), Vector((0, -0.6, -0.8)), 3.0, 0.62)
    # The shank: a blade of indigo steel, broad at the middle, with a gold spine.
    place = frame((0.8, 0, 0), Y, Z)
    pts = [on(0.03, 1.2), on(0.3, 2.8), on(0.62, 2.3), on(0.97, 1.0), on(0.97, -0.9), on(0.6, -1.6), on(0.28, -2.0), on(0.05, -1.3)]
    p.slab("Primary", place, [(v.y, v.z) for v in pts], 1.6, 0.35)
    pipe(p, "Gold", [on(0.05, 1.5), on(0.3, 3.1), on(0.62, 2.6), on(0.95, 1.3)], 0.35, 8, 8)
    pipe(p, "Detail", [on(0.08, -1.7), on(0.3, -2.3), on(0.62, -1.9), on(0.95, -1.2)], 0.3, 8, 8)
    for t in (0.15, 0.4, 0.65, 0.88):
        for s in (1, -1):
            c = on(t, 0.3, s * 0.8)
            p.turned("Gold", c, c + X * s * 0.5, [(0, 0.7), (0.6, 0.7), (1, 0.35)], 8)
    # Black rope wound round the blade in two bundles.
    for t0, t1 in ((0.18, 0.36), (0.7, 0.86)):
        coil(p, "Hardware", on(t0, 0.4), on(t1, 0.3), 2.9, 5, 0.48, 8, 20)
    # A spare coil of rope hung on the side.
    for s in (1, -1):
        c = on(0.52, -0.2, s * 2.0)
        for k in range(3):
            r = 2.3 - 0.45 * k
            pipe(
                p,
                "Hardware",
                [c + X * s * 0.35 * k + (Y * math.cos(a) + Z * math.sin(a)) * r for a in [TAU * i / 20 for i in range(21)]],
                0.34,
                7,
                1,
            )
    # The arm that holds the chain, and the stolen strongbox swinging behind the shin.
    pipe(p, "Detail", [on(0.1, -1.2), HOOK + Y * -3.8 + Z * 1.0, HOOK + Y * -5.9 + Z * 0.2], 0.6, 10, 5)
    top = HOOK + Y * -5.9
    for i in range(4):
        c = top - Z * (0.55 + i * 0.95)
        u = X if i % 2 else Y
        pipe(loot, "Detail", [c + u * 0.42 * math.cos(a) + Z * 0.68 * math.sin(a) for a in [TAU * k / 12 for k in range(13)]], 0.17, 6, 1)
    chest(loot, Matrix.Translation(top + Z * -8.3), 3.0, 2.1, 3.0, 1.2)
    for s in (1, -1):
        pipe(loot, "Hardware", [top - Z * 4.1, top + X * s * 2.2 - Z * 5.9], 0.25, 6, 1)


def foot(p):
    lug(p, ANKLE - X * 4.6, ANKLE + X * 4.6, 2.2)
    # The shank of the anchor, down to its crown.
    crown = Vector((0, 2.0, -22.0))
    for s in (1, -1):
        pipe(p, "Primary", [ANKLE + X * s * 2.6, crown + X * s * 2.0 + Z * 0.6], 1.0, 10, 1)
    p.turned("Primary", (0, 3.6, -18.2), (0, 2.0, -22.4), [(0, 1.6), (0.4, 2.0), (1, 2.8)], 24)
    p.turned("Gold", (0, 2.0, -21.6), (0, 2.0, -23.0), [(0, 3.1), (0.3, 3.7), (0.7, 3.7), (1, 3.1)], 28)
    p.turned("Hardware", (0, 2.0, -23.0), (0, 2.0, -25.0), [(0, 3.0), (0.5, 4.0), (1, 4.4)], 28)
    for i in range(8):
        t = TAU * i / 8
        c = Vector((3.3 * math.cos(t), 2.0 + 3.3 * math.sin(t), -22.3))
        p.turned("Detail", c, c + Z * 0.7, [(0, 0.45), (1, 0.15)], 8)
    # Three broad claws: two to the front and one back, each a thick fluke that comes down to a gold point.
    for way in (Vector((0.62, 0.8, 0)), Vector((-0.62, 0.8, 0)), Vector((0, -1, 0))):
        way = way.normalized()
        a = crown + way * 2.2 - Z * 0.6
        pts = [a, a + way * 2.8 + Z * 0.7, a + way * 5.2 - Z * 0.4, a + way * 5.8 - Z * 1.9]
        pipe(p, "Primary", pts, lambda q: 1.45 - 0.55 * q, 10, 8)
        pipe(p, "Detail", [v + Z * (1.45 - 0.55 * i / 3) for i, v in enumerate(pts)], 0.34, 8, 8)
        p.turned("Gold", pts[-1] + Z * 0.5, pts[-1] - Z * 0.55 + way * 0.3, [(0, 1.0), (1, 0.12)], 10)
        side = way.cross(Z)
        for s in (1, -1):
            hook(p, a + way * 3.6 + Z * 0.3, way * 0.3 + side * s, Vector((0, 0, -1)), 1.7, 0.45)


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
    b = Remake("WarlordReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.55, 0.35), Secondary=(0.1, 0.7), Hardware=(0.2, 0.7), Detail=(0.85, 0.3), Gold=(0.9, 0.3))
    nodes = {name: b.node(name, soft=0.08) for name in ("thigh", "shin", "foot")}
    nodes["loot"] = b.node("loot", soft=0.08)
    thigh(Paint(nodes["thigh"], {"Detail": "Gold", "Accent": "Gold"}))
    shin(
        Paint(nodes["shin"], {"Gold": "Detail", "Accent": "Detail"}),
        Paint(nodes["loot"], {"Detail": "Gold", "Hardware": "Gold", "Glow": "Gold"}),
    )
    foot(Paint(nodes["foot"], {"Accent": "Gold"}))
    return b
