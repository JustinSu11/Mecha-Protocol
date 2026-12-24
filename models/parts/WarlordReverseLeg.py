"""Raider's Haul: a reverse-joint leg of a night raider. A great treasure chest, its lid ajar over glowing coins, is strapped into
the thigh; a blade of blued steel wound with black rope is the shin, with grappling hooks at knee and heel and a stolen strongbox
swinging from a chain; three hooked anchor claws are the foot.

Made from scratch together with its effect. The pieces are those of a grappling hook (shank, eye, curved flukes, rope,
https://en.wikipedia.org/wiki/Grappling_hook) and of an iron-bound strongbox (straps, rivets, hasp, lock plate,
https://en.wikipedia.org/wiki/Strongbox). The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

import math

from kit.remake import TAU, Matrix, Remake, Vector, _curve, coil, frame, lug, noise, pipe

GRADE = "Warlord"
PLAIN = 8650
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
    "Accent.Thigh": [("thigh", ("Gold",)), ("studs", ("Gold",))],
    "Hardware.Thigh": [("thigh", ("Hardware",)), ("keepthigh", ("Hardware",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",)), ("keepshin", ("Primary",))],
    "Hardware.Shin": [("shin", ("Hardware",)), ("keepshin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",)), ("keepshin", ("Detail",)), ("shinstuds", ("Detail",))],
    # The stolen box that swings on its chain: its boards, and all of its gold.
    "Secondary.Shin": [("loot", ("Secondary",))],
    "Accent.Shin": [("loot", ("Gold",))],
    "Primary.Foot": [("foot", ("Primary",)), ("keepfoot", ("Primary",))],
    "Accent.Foot": [("foot", ("Gold",)), ("footstuds", ("Gold",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",)), ("keepfoot", ("Detail",)), ("footstuds", ("Detail",))],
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


def dome(p, color, at, out, r=0.26):
    """A rivet head."""
    at, out = Vector(at), Vector(out).normalized()
    p.turned(color, at - out * 0.2, at + out * r, [(0, r), (0.6, r * 0.85), (1, r * 0.3)], 7)


def block(p, color, x0, x1, y0, y1, z0, z1, c=0.14):
    """A bar of iron with cut corners."""
    ring = lambda z, k: [
        (x, y, z) for x, y in ((x0 + k, y0), (x1 - k, y0), (x1, y0 + k), (x1, y1 - k), (x1 - k, y1), (x0 + k, y1), (x0, y1 - k), (x0, y0 + k))
    ]
    p.loft(color, I, [ring(z0, c * 1.6), ring(z0 + c, c), ring(z1 - c, c), ring(z1, c * 1.6)])


# The chest in the thigh: its floor's middle, half width, half depth, the height of its walls and how far its lid is lifted.
FLOOR, CW, CD, CH, AJAR = Vector((0, -0.6, 7.7)), 3.95, 3.45, 5.0, 2.6


def side_rope(s):
    front = Vector((0, -THIGH.normalized().z, THIGH.normalized().y))
    return [
        HIP + X * s * 3.95,
        HIP.lerp(KNEE, 0.35) + X * s * 4.05 - front * 3.3,
        HIP.lerp(KNEE, 0.75) + X * s * 4.05 - front * 2.6,
        KNEE + X * s * 3.95,
    ]


def on_rope(s, z):
    """Where a side rope is at a height, and the way it runs there."""
    line = _curve(side_rope(s), 14)
    i = min(range(1, len(line) - 1), key=lambda i: abs(line[i].z - z))
    return line[i], (line[i + 1] - line[i - 1]).normalized()


def mounts(p, keep, studs):
    """Two iron frames around the chest that end in bolted feet on the thigh's ropes, a bracket under it and a brace."""
    for up in (0.85, 2.75):
        z = FLOOR.z + up
        for s in (1, -1):
            foot_at, way = on_rope(s, z)
            keep.turned("Hardware", foot_at - way * 0.62, foot_at + way * 0.62, [(0, 1.42), (0.15, 1.66), (0.85, 1.66), (1, 1.42)], 14)
            x0, x1 = sorted((s * 3.98, s * 4.55))
            block(keep, "Hardware", x0, x1, foot_at.y, FLOOR.y + CD + 0.85, z - 0.42, z + 0.42)
            block(keep, "Hardware", x0 - 0.05, x1 + 0.12, foot_at.y + 1.1, foot_at.y + 2.3, z - 0.75, z + 0.75)
            for dy in (1.45, 1.95):
                dome(studs, "Gold", (s * 4.67, foot_at.y + dy, z), X * s, 0.3)
            for y in (-2.4, -0.4, 1.6):
                dome(studs, "Gold", (s * 4.55, FLOOR.y + y, z), X * s, 0.24)
            dome(studs, "Gold", foot_at + X * s * 1.55, X * s, 0.36)
        front = FLOOR.y + CD + 0.4
        block(keep, "Hardware", -4.55, 4.55, front, front + 0.55, z - 0.4, z + 0.4)
        for x in (-4.0, -2.9, -0.9, 0.9, 2.9, 4.0):
            dome(studs, "Gold", (x, front + 0.55, z), Y, 0.22)
    under = FLOOR.z - 0.9
    for s in (1, -1):
        # A gusset from the shelf back to the thigh bone, and a brace from the shelf's front down to the rope above the knee.
        keep.loft(
            "Hardware",
            I,
            [[(x, y, z) for y, z in ((-4.6, under + 0.2), (0.6, under + 0.2), (-4.6, under - 2.6))] for x in (s * 1.5, s * 2.1)],
        )
        low, way = on_rope(s, 4.9)
        high = Vector((s * 3.2, FLOOR.y + 3.0, under + 0.1))
        low = low + Vector((-s * 0.4, 0, 0))
        along = (low - high).normalized()
        pipe(keep, "Hardware", [high, low], 0.55, 8, 1)
        for t in (0.04, 0.5, 0.94):
            c = high.lerp(low, t)
            keep.turned("Hardware", c - along * 0.35, c + along * 0.35, [(0, 0.6), (0.2, 0.85), (0.8, 0.85), (1, 0.6)], 10)
        low, way = on_rope(s, 4.9)
        keep.turned("Hardware", low - way * 0.5, low + way * 0.5, [(0, 1.42), (0.2, 1.62), (0.8, 1.62), (1, 1.42)], 14)
        dome(studs, "Gold", low + X * s * 1.5, X * s, 0.36)


def chest_studs(p):
    """Rivets along the iron bands of the great chest, and brass corners that the raiders have worn bright."""

    def at(x, y, z):
        return FLOOR + Vector((x, y, z))

    for x in (-CW * 0.96, -CW * 0.45, CW * 0.45, CW * 0.96):
        for i in (1, 2, 3, 4, 5, 6, 7):
            a = math.pi * i / 8
            y, z = -CD * math.cos(a), CD * 0.7 * math.sin(a)
            z += CH + 0.15 + AJAR * (y + CD) / (2 * CD) + 0.08
            out = Vector((0, -math.cos(a) * 0.7, math.sin(a))).normalized()
            dome(p, "Gold", at(x, y, z) + out * 0.3, out, 0.22)
        for z in (0.45, 1.9, CH * 0.75 - 0.9, CH - 0.7):
            dome(p, "Gold", at(x, CD + 0.36, z), Y, 0.2)
    for s in (1, -1):
        for x in (-CW * 0.96, CW * 0.96):
            for z in (0.05, CH - 0.65):
                block(p, "Gold", *sorted((FLOOR.x + x - 0.45, FLOOR.x + x + 0.45)), *sorted((FLOOR.y + s * (CD + 0.2), FLOOR.y + s * (CD + 0.52))), FLOOR.z + z, FLOOR.z + z + 0.55, 0.1)


def thigh(p, keep, studs):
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
        rope(p, side_rope(s), lambda q: 1.3 + 0.15 * math.sin(math.pi * q), ((0.2, "knot"), (0.43, "buckle"), (0.66, "plate"), (0.85, "knot")))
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
    floor = FLOOR
    chest(p, Matrix.Translation(floor), CW, CD, CH, AJAR)
    chest_studs(studs)
    mounts(p, keep, studs)
    p.slab(
        "Primary", frame(floor - Z * 0.9, X, Y), [(-4.35, -4.0), (4.35, -4.0), (4.35, 3.0), (2.6, 4.2), (-2.6, 4.2), (-4.35, 3.0)], 0.9, 0.25
    )
    # Black rope that ties the chest in: crossed over its sides.
    for s in (1, -1):
        x = X * s * 4.12
        for a, c in (((2.7, 7.8), (-2.9, 12.8)), ((-2.9, 8.0), (2.7, 12.4))):
            pipe(
                p,
                "Hardware",
                [floor + x + Y * a[0] + Z * (a[1] - 8.3), floor + x * 1.08, floor + x + Y * c[0] + Z * (c[1] - 8.3)],
                0.34,
                8,
                1,
            )
    pipe(p, "Hardware", [HIP.lerp(KNEE, 0.1) - front * 2, Vector((0, -5.5, 11)), KNEE - front * -1.0 + Z * 2], 0.8, 8, 6)


def armor_plate(p, rows):
    """A thick indigo plate along the shin with a silver edge. The rows are (share of the way, half width, inside, outside)."""
    rings = []
    for t, w, inner, outer in rows:
        c = 0.55 if outer > 0 else -0.55
        cross = ((-w, inner), (w, inner), (w, outer - c), (w - 0.6, outer), (-w + 0.6, outer), (-w, outer - c))
        rings.append([tuple(on(t, o, x)) for x, o in cross])
    p.loft("Primary", I, rings)
    for s in (1, -1):
        pipe(p, "Detail", [on(t, o - (0.5 if o > 0 else -0.5), s * (w - 0.05)) for t, w, _, o in rows], 0.27, 6, 1)
    for t, w, _, o in (rows[0], rows[-1]):
        c = 0.5 if o > 0 else -0.5
        pipe(p, "Detail", [on(t, o - c, -w), on(t, o, -w + 0.6), on(t, o, w - 0.6), on(t, o - c, w)], 0.27, 6, 1)


def band_round(p, t0, t1, centre, deep, turns=4):
    """Black rope wound round the whole shin, plates and core."""
    per = 12
    n = turns * per
    pts = []
    for i in range(n + 1):
        a = TAU * i / per
        pts.append(on(t0 + (t1 - t0) * i / n, centre + math.sin(a) * deep, math.cos(a) * 2.45))
    pipe(p, "Hardware", pts, 0.42, 5, 1)


def shin(p, loot, keep, studs):
    lug(p, KNEE - X * 5.5, KNEE + X * 5.5, 2.2)
    # Grappling hooks behind the knee, on both sides.
    for s in (1, -1):
        hook(p, KNEE + X * s * 4.4 + Y * 1.5, Vector((s * 0.12, -0.6, 0.75)), Vector((0, -0.6, -0.8)), 3.0, 0.62)
    # A dark core, a purple plate in front of it and one behind, below the swinging box.
    core = [(0.02, 1.2, -0.8, 1.5), (0.44, 1.45, -1.0, 1.7), (0.54, 1.5, -1.8, 1.7), (0.98, 1.15, -1.4, 1.2)]
    keep.loft("Hardware", I, [[tuple(on(t, o, x)) for x, o in ((-w, a), (w, a), (w, b), (-w, b))] for t, w, a, b in core])
    armor_plate(keep, [(0.07, 1.6, 1.2, 2.3), (0.24, 2.15, 1.4, 3.0), (0.62, 2.15, 1.4, 3.0), (0.93, 1.55, 0.9, 2.1)])
    armor_plate(keep, [(0.5, 1.7, -1.5, -2.5), (0.64, 2.15, -1.5, -3.1), (0.93, 1.55, -1.1, -2.2)])
    for t in (0.45, 0.55, 0.64):
        keep.turned("Hardware", on(t, 0.3, -1.9), on(t, 0.3, 1.9), [(0, 0.7), (0.1, 0.85), (0.9, 0.85), (1, 0.7)], 10)
    # A hatch on the front plate, and bolts on both.
    keep.loft("Primary", I, [[tuple(on(t, o, x)) for x, t in ((-w, 0.4), (w, 0.4), (w, 0.62), (-w, 0.62))] for o, w in ((2.9, 1.25), (3.35, 1.0))])
    for t in (0.42, 0.6):
        for s in (1, -1):
            dome(studs, "Detail", on(t, 3.35, s * 0.65), FRONT, 0.28)
    for t, o in ((0.12, 2.45), (0.2, 2.8), (0.66, 2.9), (0.9, 2.2), (0.56, -2.75), (0.66, -3.1), (0.9, -2.35)):
        for s in (1, -1):
            dome(studs, "Detail", on(t, o, s * 0.85), FRONT * (1 if o > 0 else -1), 0.3)
    # Rope in two places only.
    band_round(keep, 0.16, 0.33, 0.7, 2.75)
    band_round(keep, 0.71, 0.86, 0.0, 3.3)
    # A piston on each side, pinned to the core at both ends.
    for s in (1, -1):
        top, low = on(0.07, 0.1, s * 3.25), on(0.94, 0.1, s * 3.25)
        way = (low - top).normalized()
        middle = top.lerp(low, 0.56)
        keep.turned("Hardware", top, middle, [(0, 0.45), (0.04, 0.6), (0.94, 0.6), (1, 0.45)], 10)
        keep.turned("Detail", middle - way * 0.2, low, [(0, 0.36), (1, 0.36)], 8)
        for t in (0.05, 0.3, 0.54, 0.95):
            c = top.lerp(low, t)
            keep.turned("Detail", c - way * 0.28, c + way * 0.28, [(0, 0.5), (0.2, 0.72), (0.8, 0.72), (1, 0.5)], 10)
        for t in (0.07, 0.94):
            keep.turned("Hardware", on(t, 0.1, s * 0.8), on(t, 0.1, s * 3.75), [(0, 0.55), (0.9, 0.55), (1, 0.4)], 10)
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


def foot(p, keep, studs):
    lug(p, ANKLE - X * 4.6, ANKLE + X * 4.6, 2.2)
    # The shank of the anchor, down to its crown.
    crown = Vector((0, 2.0, -22.0))
    for s in (1, -1):
        pipe(p, "Primary", [ANKLE + X * s * 2.6, crown + X * s * 2.0 + Z * 0.6], 1.0, 10, 1)
    p.turned("Primary", (0, 3.6, -18.2), (0, 2.0, -22.4), [(0, 1.6), (0.4, 2.0), (1, 2.8)], 24)
    p.turned("Gold", (0, 2.0, -21.3), (0, 2.0, -22.7), [(0, 3.1), (0.3, 3.7), (0.7, 3.7), (1, 3.1)], 28)
    # The pad: a rim that stands on the ground, a ring inside it and a bolted hub, all seen from below.
    p.turned("Hardware", (0, 2.0, -22.7), (0, 2.0, -24.6), [(0, 3.0), (0.45, 4.0), (1, 4.35)], 28)
    for inner, outer in ((3.45, 4.35), (1.7, 2.35)):
        p.turned("Hardware", (0, 2.0, -24.4), (0, 2.0, -25.0), [(0, outer), (1, outer - 0.12), (1, inner + 0.12), (0, inner), (0, outer)], 28)
    p.turned("Gold", (0, 2.0, -24.4), (0, 2.0, -25.0), [(0, 0.9), (0.6, 0.8), (1, 0.4)], 12)
    for i in range(8):
        t = TAU * i / 8
        at = Vector((2.9 * math.cos(t), 2.0 + 2.9 * math.sin(t), -24.55))
        dome(studs, "Detail", at, -Z, 0.42)
        c = Vector((3.62 * math.cos(t + 0.39), 2.0 + 3.62 * math.sin(t + 0.39), -23.2))
        dome(studs, "Gold", c, Vector((math.cos(t + 0.39), math.sin(t + 0.39), 0.6)), 0.36)
    # Four heavy hook arms around the pad, each with a silver ridge, a rope eye and a barbed silver tip.
    for way, long in ((Vector((0.55, 0.84, 0)), 8.3), (Vector((-0.55, 0.84, 0)), 8.3), (Vector((0.5, -0.87, 0)), 9.8), (Vector((-0.5, -0.87, 0)), 9.8)):
        way = way.normalized()
        side = way.cross(Z)
        a = crown + way * 1.8 - Z * 0.4
        far = long - 2.2
        pts = [a, a + way * far * 0.4 + Z * 1.3, a + way * far * 0.8 + Z * 0.6, a + way * far - Z * 1.35]
        thick = lambda q: 1.85 - 0.9 * q
        line = pipe(keep, "Primary", pts, thick, 9, 4)
        pipe(keep, "Detail", [v + Z * (thick(i / (len(line) - 1)) * 0.93) for i, v in enumerate(line)], 0.34, 6, 1)
        for q in (0.3, 0.7):
            i = int(q * (len(line) - 1))
            ahead = (line[i + 1] - line[i - 1]).normalized()
            r = thick(q)
            keep.turned("Detail", line[i] - ahead * 0.28, line[i] + ahead * 0.28, [(0, r * 0.95), (0.2, r * 1.09), (0.8, r * 1.09), (1, r * 0.95)], 9)
            for k in (1, -1):
                dome(studs, "Gold", line[i] + side * k * (r * 1.02) + ahead * 0.65, side * k, 0.28)
        eye_at = line[int(0.5 * (len(line) - 1))] + Z * (thick(0.5) + 0.55)
        pipe(p, "Detail", [eye_at + way * math.cos(t) * 0.68 + Z * math.sin(t) * 0.68 for t in [TAU * k / 12 for k in range(13)]], 0.22, 6, 1)
        coil(p, "Hardware", eye_at - Z * 0.95 - way * 0.4, eye_at - Z * 0.6 + way * 0.4, 0.42, 2, 0.2, 6, 10)
        tip = pts[-1]
        down = (pts[-1] - pts[-2]).normalized()
        keep.turned("Detail", tip - down * 0.45, tip + down * 1.25, [(0, 0.95), (0.25, 1.22), (0.4, 0.85), (1, 0.05)], 9)
        for k in (1, -1):
            root = tip + side * k * 0.7
            keep.turned("Detail", root, root + side * k * 0.7 - down * 1.15 + Z * 0.25, [(0, 0.5), (1, 0.04)], 6)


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
    # The clean low shapes that the model on every mech keeps as they are, and the rivets that only show up close.
    for name in ("keepthigh", "keepshin", "keepfoot"):
        nodes[name] = b.node(name, soft=0)
    for name in ("studs", "shinstuds", "footstuds"):
        nodes[name] = b.node(name, soft=0, ornament=True)
    thigh(Paint(nodes["thigh"], {"Detail": "Gold", "Accent": "Gold"}), nodes["keepthigh"], nodes["studs"])
    shin(
        Paint(nodes["shin"], {"Gold": "Detail", "Accent": "Detail"}),
        Paint(nodes["loot"], {"Detail": "Gold", "Hardware": "Gold", "Glow": "Gold"}),
        nodes["keepshin"],
        nodes["shinstuds"],
    )
    foot(Paint(nodes["foot"], {"Accent": "Gold"}), nodes["keepfoot"], nodes["footstuds"])
    return b
