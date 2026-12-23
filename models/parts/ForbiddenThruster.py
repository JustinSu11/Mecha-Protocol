"""Forbidden thruster, "Starburner". A small star is burnt as fuel: three huge black claws hold it in an open cage, the
planets it once had still circle it, and its fire is drawn off in curling streams into a deep nozzle. The mech is at +y."""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#342c36",
    Hardware="#17141a",
    Gold="#a8802c",
    Detail="#8f8578",
    Red="#aa1e14",
    Copper="#b8541e",
    Foam="#2f8ce0",
    Ivory="#48b060",
    Rock="#3a302e",
    Accent="#d8b27a",
)
MESHES = {
    "Primary": [("main", ("Primary", "Red"))],
    "Secondary": [("main", ("Gold", "Detail"))],
    "Hardware": [("main", ("Hardware", "Copper", "Rock"))],
    "Accent.HaloA": [("orbit", None)],
    "Glow": [("main", ("Glow",))],
    "Glow.HaloB": [("star", ("Glow",))],
}
GLOW = "#bcbcbc"
PLAIN = 9000

STAR = Vector((0, 0.9, 0))
CORE, SKIN, ORBIT = 1.9, 2.65, 3.95
CLAWS = (math.radians(90), math.radians(210), math.radians(330))
# The way along a claw, from its root on the mount to its talon on the nozzle's collar, as (y, distance from the axis).
WAY = [(8.1, 2.3), (6.6, 4.3), (4.0, 5.0), (1.0, 5.15), (-1.8, 4.9), (-3.8, 4.0), (-5.1, 2.6)]
# The nozzle from its throat to its mouth, as (y, outer radius).
BELL = [(-4.9, 2.25), (-5.7, 2.8), (-6.7, 3.8), (-7.8, 4.75), (-8.9, 5.45), (-10.0, 5.95)]
# Where the planets sit on their orbits: (tilt of the orbit, turn of that tilt, angle on the orbit, size, kind)
WORLDS = (
    (0.34, 0.2, 0.15, 0.95, "sea"),
    (-0.3, 1.5, -0.55, 0.9, "cracked"),
    (0.22, -1.1, 2.3, 0.7, "ringed"),
    (-0.24, -0.3, 4.3, 0.62, "burnt"),
)


def surface(point, _facing):
    """The star's face: blood red with granules and black spots. The core inside it is blue-white."""
    q = point - STAR
    r = q.length
    if r < CORE + 0.12:
        hot = flicker(q, 2.2)
        return shade_star(point, _facing, [(0.12, 0.25, 0.95), (0.35, 0.65, 1.0), (0.9, 0.97, 1.0)], hot)
    if r > SKIN + 0.22:  # prominences and streams: red far out, orange and then white-hot near the surface
        way = 1 - (r - SKIN) / 1.3
        return shade_star(point, _facing, [(0.55, 0.03, 0.02), (1.0, 0.2, 0.05), (1.0, 0.62, 0.3)], way)
    grain = 0.5 + 0.6 * noise.noise(q * 2.3) + 0.35 * noise.noise(q * 5.1)
    spot = min(1, max(0, (noise.noise(q * 1.15 + Vector((3.1, 8.2, 1.7))) - 0.04) / 0.14))
    return shade_star(
        point, _facing, [(0.3, 0.02, 0.01), (0.62, 0.06, 0.03), (0.9, 0.17, 0.04), (1.0, 0.45, 0.12)], grain * (1 - 0.97 * spot)
    )


def shade_star(point, facing, steps, way):
    return lit(GLOW, lambda _at: (steps, way))(point, facing)


def liner(point, _facing):
    """Red-hot inside: white-orange in the throat, dark red at the lip."""
    if point.y > -3:  # the lamps on the claws and the fuel eye of the dish
        return lit(GLOW, lambda _at: ([(1.0, 0.12, 0.05), (1.0, 0.45, 0.2)], 0.3))(point, _facing)
    deep = min(1, max(0, (point.y + 9.6) / 5.6))
    grain = 0.12 * noise.noise(Vector((point.x, point.y * 0.25, point.z)) * 2.4)
    return lit(GLOW, lambda _at: ([(0.28, 0.01, 0.01), (0.66, 0.07, 0.03), (1.0, 0.32, 0.08), (1.0, 0.8, 0.62)], deep + grain))(
        point, _facing
    )


SHADES = {"Glow": liner, "Glow.HaloB": surface}


def on_way(points, s):
    """A point of a claw's way, at the share s of its length, and the direction there, both as (y, r)."""
    pts = [Vector((y, r)) for y, r in points]
    smooth = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(10):
            t = k / 10
            smooth.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    smooth.append(pts[-1])
    lengths = [0]
    for a, b in zip(smooth, smooth[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    want = min(max(s, 0), 1) * lengths[-1]
    for i in range(len(smooth) - 1):
        if lengths[i + 1] >= want:
            a, b = smooth[i], smooth[i + 1]
            return a.lerp(b, (want - lengths[i]) / max(lengths[i + 1] - lengths[i], 1e-6)), (b - a).normalized()
    return smooth[-1], (smooth[-1] - smooth[-2]).normalized()


def claw_frame(angle, s):
    """A place on a claw: its middle, the way out from it and the way across it."""
    e, t = across(angle)
    (y, r), (dy, dr) = on_way(WAY, s)
    # In the (y, r) plane the outward side of a way that runs backward is (dr, -dy).
    out = (e * -dy + yv(dr)).normalized()
    return e * r + yv(y), out, t


def claw(p, angle):
    size = lambda s: (2.2 - 1.05 * s, 1.05 - 0.45 * s)  # across and through

    def at(s, x, z):
        c, out, t = claw_frame(angle, s)
        return tuple(c + t * x + out * z)

    pipe(p, "Hardware", [at(i / 16, 0, -0.1) for i in range(17)], lambda u: 0.52 - 0.2 * u, 10, 2)
    for k, (s0, s1) in enumerate(((0.03, 0.3), (0.34, 0.64), (0.68, 0.9))):
        rings, n = [], 9
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            w, h = size(s)
            if i in (0, n):
                w, h = w * 0.82, h * 0.82
            w, h = w / 2, h / 2
            rings.append(
                [
                    at(s, x, z)
                    for x, z in (
                        (-w * 0.75, -h),
                        (w * 0.75, -h),
                        (w, -h * 0.45),
                        (w, h * 0.35),
                        (w * 0.3, h),
                        (-w * 0.3, h),
                        (-w, h * 0.35),
                        (-w, -h * 0.45),
                    )
                ]
            )
        p.loft("Primary", FLAT, rings)
        run = [s0 + 0.012 + (s1 - s0 - 0.024) * i / 8 for i in range(9)]
        for side in (-1, 1):  # tarnished gold edges, riveted
            pipe(p, "Gold", [at(s, side * size(s)[0] * 0.5, size(s)[1] * 0.18) for s in run], 0.13, 6, 1)
            for s in run[1:-1:2]:
                c = Vector(at(s, side * size(s)[0] * 0.5, -size(s)[1] * 0.12))
                e = claw_frame(angle, s)[2] * side
                spun(p, "Detail", c - e * 0.05, c + e * 0.17, [(0, 0.14), (0.6, 0.14), (1, 0.06)], 8)
        red = []  # the blood red blaze down the keel
        for i, s in enumerate(run[1:-1]):
            w, h = size(s)
            wide = w * (0.2 if i not in (0, 6) else 0.07)
            red.append([at(s, x, h * 0.5 + z) for x, z in ((-wide, -0.06), (wide, -0.06), (wide * 0.55, 0.15), (-wide * 0.55, 0.15))])
        p.loft("Red", FLAT, red)
        # a small swept blade on the last two plates
        if k:
            s = s0 + (s1 - s0) * 0.45
            base = [Vector(at(s - 0.06, 0, size(s)[1] * 0.45)), Vector(at(s + 0.06, 0, size(s)[1] * 0.45))]
            tip = Vector(at(s + 0.1, 0, size(s)[1] * 0.45 + 0.4))
            t = claw_frame(angle, s)[2]
            p.loft("Gold", FLAT, [[tuple(v + t * d) for v in (base[0], base[1], tip)] for d in (-0.14, 0.14)])
    # the great spur at the claw's shoulder, black with a gold point, that hooks back over the cage
    e, _ = across(angle)
    spur = [Vector(at(0.13, 0, 0.2)), e * 5.4 + yv(7.3), e * 5.55 + yv(5.6), e * 5.55 + yv(3.9)]
    way = curve(spur, 8)
    cut = int(len(way) * 0.68)
    pipe(p, "Primary", way[: cut + 1], lambda u: 0.72 - 0.4 * u, 6, 1)
    pipe(p, "Gold", way[cut:], lambda u: 0.34 * (1 - u) + 0.03, 6, 1)
    pipe(p, "Red", [v + e * (0.58 - 0.36 * i / cut) for i, v in enumerate(way[: cut - 2])], 0.1, 6, 1)
    for s, r in ((0.32, 0.72), (0.66, 0.66), (0.91, 0.52)):  # knuckles
        c, out, t = claw_frame(angle, s)
        w = size(s)[0] * 0.55
        spun(
            p,
            "Hardware",
            c - t * w,
            c + t * w,
            [(0, r * 0.7), (0.08, r), (0.2, r), (0.24, r * 0.8), (0.76, r * 0.8), (0.8, r), (0.92, r), (1, r * 0.7)],
            20,
        )
        for side in (-1, 1):
            a = c + t * (w * side)
            spun(p, "Gold", a - t * (0.05 * side), a + t * (0.25 * side), [(0, r * 0.62), (0.6, r * 0.62), (1, r * 0.3)], 16)
            spun(p, "Red", a + t * (0.2 * side), a + t * (0.34 * side), [(0, r * 0.26), (1, r * 0.14)], 10)
    # the great talon: it reaches back over the nozzle and curls in, black with a long gold point
    e, _ = across(angle)
    fang = curve([Vector(at(0.8, 0, 0.1)), e * 5.25 + yv(-3.9), e * 5.35 + yv(-5.6), e * 4.95 + yv(-7.0), e * 4.45 + yv(-7.6)], 8)
    cut = int(len(fang) * 0.55)
    pipe(p, "Primary", fang[: cut + 1], lambda u: 0.82 - 0.36 * u, 6, 1)
    pipe(p, "Gold", fang[cut:], lambda u: 0.46 * (1 - u) ** 0.8 + 0.03, 6, 1)
    pipe(p, "Red", [v + e * (0.66 - 0.3 * i / cut) for i, v in enumerate(fang[2 : cut - 1])], 0.11, 6, 1)
    a = fang[cut]
    d = (fang[cut + 1] - fang[cut - 1]).normalized()
    spun(p, "Gold", a - d * 0.3, a + d * 0.3, [(0, 0.55), (0.2, 0.66), (0.8, 0.66), (1, 0.55)], 14)
    # the talon bites into the nozzle's collar, and a second hooked one reaches for the star
    pipe(p, "Gold", [at(0.9, 0, 0), at(0.96, 0, 0.05), at(1.0, 0, -0.25)], lambda u: 0.55 * (1 - u) + 0.08, 6, 5)
    pipe(p, "Gold", [at(0.69, 0, -0.45), at(0.75, 0, -1.25), at(0.81, 0, -1.5)], lambda u: 0.34 * (1 - u) + 0.04, 6, 5)
    pipe(p, "Gold", [at(0.3, 0, -0.45), at(0.25, 0, -1.3), at(0.2, 0, -1.6)], lambda u: 0.34 * (1 - u) + 0.04, 6, 5)
    # two fuel rails down the inner face, clamped
    for side in (-1, 1):
        rail = [at(s, side * (size(s)[0] * 0.34), -size(s)[1] * 0.5 - 0.22) for s in [0.02 + 0.9 * i / 14 for i in range(15)]]
        pipe(p, "Copper", rail, 0.17, 8, 2)
        for s in (0.14, 0.5, 0.82):
            c = Vector(at(s, side * (size(s)[0] * 0.34), -size(s)[1] * 0.5 - 0.22))
            d = Vector(at(s + 0.02, side * (size(s)[0] * 0.34), -size(s)[1] * 0.5 - 0.22)) - c
            d.normalize()
            spun(p, "Gold", c - d * 0.2, c + d * 0.2, [(0, 0.25), (0.2, 0.3), (0.8, 0.3), (1, 0.25)], 10)
    # a piston from the mount that holds the claw open
    e, _ = across(angle)
    a, b = e * 1.9 + yv(8.3), Vector(at(0.36, 0, -0.55))
    p.piston(a, b, 0.42, 0.4)
    # a red lamp in the first plate
    c, out, _ = claw_frame(angle, 0.17)
    h = size(0.17)[1] * 0.5
    spun(p, "Hardware", c + out * h, c + out * (h + 0.28), [(0, 0.48), (0.7, 0.45), (1, 0.34)], 12)
    spun(p, "Glow", c + out * (h + 0.2), c + out * (h + 0.4), [(0, 0.27), (0.7, 0.2), (1, 0.05)], 12)


def nozzle(p, liner_node):
    def radius(y):
        for (y0, r0), (y1, r1) in zip(BELL, BELL[1:]):
            if y1 <= y <= y0:
                return r0 + (r1 - r0) * (y0 - y) / (y0 - y1)
        return BELL[-1][1] if y < -5 else BELL[0][1]

    prof = [(y, r - 0.12) for y, r in BELL] + [(y, r - 0.55) for y, r in reversed(BELL)]
    tube(liner_node, "Hardware", prof, 32)
    # the hot inside: the plain model keeps it as it is, or it breaks into dark slivers
    tube(liner_node, "Glow", [(y, r - 0.5) for y, r in BELL] + [(y, r - 0.72) for y, r in reversed(BELL)], 32)
    spun(p, "Glow", yv(-4.95), yv(-5.2), [(0, 1.7), (0.6, 1.6), (1, 0.5)], 32)
    spun(p, "Hardware", yv(-5.15), yv(-6.3), [(0, 0.75), (0.3, 0.7), (0.7, 0.45), (1, 0.05)], 16)
    for i in range(10):
        e, t = across(TAU * i / 10)
        pipe(p, "Hardware", [e * 0.6 + yv(-5.35), e * 1.2 + t * 0.35 + yv(-5.35), e * 1.8 + t * 0.2 + yv(-5.2)], 0.17, 6, 3)
    hoop(p, "Gold", -5.45, -5.15, 1.0, 1.25, 0.06, 32)
    # ribs outside: black armor with a gold spine
    for i in range(12):
        e, t = across(TAU * i / 12 + 0.13)
        rings, spine = [], []
        for k in range(9):
            y = -5.5 - 4.2 * k / 8
            r, w = radius(y), 0.22 + 0.34 * k / 8
            rings.append([tuple(e * a + t * b + yv(y)) for a, b in ((r - 0.2, -w), (r + 0.1, -w * 0.6), (r + 0.1, w * 0.6), (r - 0.2, w))])
            spine.append(tuple(e * (r + 0.1) + yv(y)))
        p.loft("Primary", FLAT, rings)
        pipe(p, "Gold" if i % 2 else "Red", spine, 0.11, 6, 1)
        # a swept tooth on the lip
        q, _u = across(TAU * i / 12 + 0.13)
        pipe(p, "Gold", [q * 5.65 + yv(-9.4), q * 5.82 + yv(-9.85), q * 5.68 + yv(-10.0)], lambda u: 0.3 * (1 - u) + 0.05, 6, 3)
    for y, ch, th in ((-6.2, "Gold", 0.32), (-7.9, "Red", 0.42), (-9.4, "Gold", 0.46)):
        r = radius(y)
        hoop(p, ch, y - th / 2, y + th / 2, r - 0.25, radius(y - th / 2) + 0.06, 0.1, 48)
        for i in range(12):
            e, _ = across(TAU * (i + 0.5) / 12 + 0.13)
            spun(p, "Detail", e * (r - 0.05) + yv(y), e * (r + 0.22) + yv(y), [(0, 0.17), (0.6, 0.17), (1, 0.08)], 8)
    # the collar the talons bite into
    hoop(p, "Primary", -5.4, -4.4, 1.7, 2.75, 0.2, 36)
    hoop(p, "Gold", -4.5, -4.15, 1.7, 2.35, 0.1, 36)
    hoop(p, "Gold", -5.6, -5.35, 2.2, 2.95, 0.08, 36)
    for i in range(18):
        e, t = across(TAU * i / 18)
        p.bolt(face(e * 2.75 + yv(-4.9), t, yv(1), e), 0, 0, -0.03, 0.2, "Detail")


def mount(p):
    spun(p, "Hardware", yv(9.75), yv(9.1), [(0, 3.3), (0.3, 3.7), (0.75, 3.7), (1, 3.3)], 40)
    # the coupling on the mount's face, up to the mech
    hoop(p, "Gold", 9.65, 10.0, 2.5, 3.0, 0.08, 40)
    hoop(p, "Primary", 9.65, 10.0, 0.8, 1.5, 0.1, 32)
    boltring(p, yv(9.75), X, Z, 2.0, 8, 0.3, 0.2)
    hoop(p, "Gold", 8.75, 9.2, 2.4, 3.85, 0.14, 40)
    spun(p, "Primary", yv(9.1), yv(7.4), [(0, 3.3), (0.15, 3.3), (0.2, 2.9), (0.8, 2.9), (0.85, 3.2), (1, 3.0)], 32)
    for i in range(18):  # cooling fins
        e, t = across(TAU * i / 18)
        p.slab(
            "Gold" if i % 3 == 0 else "Hardware",
            face(e * 2.9 + yv(8.25) - t * 0.14, e, yv(1), t),
            box(-0.1, -0.55, 0.75, 0.55, 0.2),
            0.28,
            0.05,
        )
    boltring(p, yv(9.2), X, Z, 3.35, 12, 0.26, 0.13)
    # the dark dish that looks at the star, with a gold rim and a red eye of fuel
    spun(p, "Hardware", yv(7.5), yv(6.4), [(0, 2.3), (0.4, 2.6), (0.8, 2.7), (0.9, 2.45), (0.75, 1.9), (0.55, 1.0), (0.5, 0.5)], 40)
    hoop(p, "Gold", 6.3, 6.6, 2.4, 2.75, 0.06, 40)
    for i in range(12):
        e, _ = across(TAU * i / 12)
        pipe(p, "Primary", [e * 2.4 + yv(6.55), e * 1.6 + yv(6.85), e * 0.7 + yv(6.9)], 0.13, 6, 3)
    spun(p, "Glow", yv(6.9), yv(6.6), [(0, 0.6), (0.6, 0.45), (1, 0.1)], 20)
    for a in CLAWS:
        e, t = across(a)
        # root housings of the claws, and a braided feed hose between them
        p.slab("Primary", face(e * 3.2 + yv(8.2), t, yv(1), e), box(-1.55, -1.2, 1.55, 1.3, 0.5), 0.55, 0.14)
        p.slab("Red", face(e * 3.75 + yv(8.25), t, yv(1), e), box(-0.9, -0.65, 0.9, 0.7, 0.3), 0.16, 0.05)
        for x in (-1.2, 1.2):
            for y in (-0.8, 0.9):
                p.bolt(face(e * 3.75 + yv(8.2), t, yv(1), e), x, y, -0.03, 0.2, "Detail")
        m, mt = across(a + math.pi / 3)
        pipe(p, "Copper", [m * 3.0 + yv(8.9), m * 4.3 + yv(7.4), m * 3.2 + yv(5.9), m * 2.4 + yv(6.4)], 0.34, 10, 6)
        for c, d in ((m * 4.1 + yv(7.75), m * 0.3 - yv(0.95)), (m * 3.8 + yv(6.55), -m * 0.75 - yv(0.65))):
            d.normalize()
            spun(p, "Gold", c - d * 0.25, c + d * 0.25, [(0, 0.45), (0.2, 0.55), (0.8, 0.55), (1, 0.45)], 12)


def star(s):
    # The blue-white core, and the red skin around it with rifts that show the core.
    bmesh.ops.create_icosphere(s.mesh["Glow"], subdivisions=3, radius=CORE)
    skin = bmesh.new()
    bmesh.ops.create_icosphere(skin, subdivisions=5, radius=SKIN)
    rifts = []
    for f in skin.faces:
        c = f.calc_center_median()
        if noise.noise(c * 0.85 + Vector((1.3, 4.7, 2.2))) + 0.25 * noise.noise(c * 3.1) > 0.3:
            rifts.append(f)
    bmesh.ops.delete(skin, geom=rifts, context="FACES")
    for v in skin.verts:
        v.co *= 1 + 0.05 * noise.noise(v.co * 2.3) + 0.03 * noise.noise(v.co * 5.1)
    mesh = bpy.data.meshes.new("skin")
    skin.to_mesh(mesh)
    s.mesh["Glow"].from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    skin.free()
    # prominences: thick arcs of fire that rise and fall back
    d = random.Random(11)
    for i, (lon, lat, span, high) in enumerate(
        (
            (0.3, 0.5, 0.9, 1.15),
            (1.9, -0.3, 0.75, 0.95),
            (3.3, 0.35, 1.0, 1.2),
            (4.6, -0.6, 0.8, 1.0),
            (5.5, 0.15, 0.55, 0.7),
            (2.5, 1.1, 0.7, 0.9),
        )
    ):
        m = Vector((math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)))
        side = m.orthogonal().normalized()
        side.rotate(Matrix.Rotation(d.uniform(0, 3), 3, m))
        for strand, (lift, thick) in enumerate(((1.0, 0.3), (0.72, 0.13))):
            pts = []
            for k in range(11):
                u = k / 10
                a = (u - 0.5) * span * (1 - 0.2 * strand)
                way = m * math.cos(a) + side * math.sin(a)
                way = (way + m.cross(side) * 0.14 * math.sin(u * 9 + i + strand * 2)).normalized()
                pts.append(way * (SKIN - 0.1 + high * lift * math.sin(math.pi * u) ** 0.8))
            pipe(s, "Glow", pts, lambda u: thick * (1.25 - 0.75 * math.sin(math.pi * u)), 8, 2)


def streams(s):
    """The fire that is drawn off: curling tongues from the back of the star into the nozzle's throat. It is in the star's own
    frame, which is around STAR, and turns with it, so the streams swirl."""
    for k in range(4):
        pts = []
        for i in range(15):
            u = i / 14
            a = k * TAU / 4 + u * 2.6
            r = 2.0 * (1 - u) ** 1.1 + 0.5 + 0.25 * math.sin(math.pi * u)
            pts.append(Vector((math.cos(a) * r, -1.8 - 4.2 * u, math.sin(a) * r)))
        pipe(s, "Glow", pts, lambda u: 0.07 + 0.36 * math.sin(math.pi * min(1, u * 0.9 + 0.05)) * (1 - 0.3 * u), 8, 2)


def planets(o):
    """Built around 0, which is the star's middle."""
    for tilt, turn, angle, size, kind in WORLDS:
        lean = Matrix.Rotation(turn, 3, "Y") @ Matrix.Rotation(tilt, 3, "X")
        way = lambda a, r=ORBIT, lean=lean: lean @ Vector((math.cos(a) * r, 0, math.sin(a) * r))
        pipe(o, "Gold", [way(TAU * i / 56) for i in range(57)], 0.06, 6, 1)
        for i in range(6):  # beads on the orbit, like marks on an orrery
            c, n = way(TAU * i / 6 + angle + 0.3), way(TAU * i / 6 + angle + 0.34)
            d = (n - c).normalized()
            spun(o, "Gold", c - d * 0.14, c + d * 0.14, [(0, 0.08), (0.5, 0.19), (1, 0.08)], 8)
        at = way(angle)
        if kind == "sea":
            planet(
                o,
                at,
                size,
                lambda q: (
                    "Gold"
                    if q.length and abs(q.normalized().z) > 0.9
                    else "Ivory"
                    if noise.noise(q * 2.4 + Vector((5, 1, 2))) > 0.06
                    else "Foam"
                ),
            )
        elif kind == "burnt":
            planet(o, at, size, lambda q: "Hardware" if noise.noise(q * 4) > -0.05 else "Rock", 0.14)
        elif kind == "ringed":
            planet(o, at, size, lambda q: "Copper" if math.sin((q.z + q.x * 0.3) * 13) > 0.15 else "Accent")
            flat = Matrix.Translation(at) @ Matrix.Rotation(0.5, 4, "X") @ Matrix.Rotation(0.3, 4, "Y")
            for r0, r1, ch in ((1.22, 1.55, "Accent"), (1.62, 1.82, "Gold")):
                prof = [(-0.05, size * r0), (-0.05, size * r1), (0.05, size * r1), (0.05, size * r0)]
                tube(o, ch, prof, 32, flat)
        else:  # cracked in two, with a glowing heart between the halves
            n = Vector((0.55, 0.2, 0.8)).normalized()
            for side in (-1, 1):
                planet(o, at, size, lambda q: "Rock", 0.1, cut=(n * side, 0.26))
            made = bmesh.ops.create_icosphere(o.mesh["Copper"], subdivisions=2, radius=size * 0.72)["verts"]
            for v in made:
                v.co += at


def planet(o, at, size, color, rough=0.0, cut=None):
    """A little world, each face in its own color. `cut` keeps only the half that the way points at, a bit apart."""
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=4 if size > 0.7 else 3, radius=size)
    if rough:
        for v in ball.verts:
            v.co *= 1 + rough * noise.noise(v.co * 3.5)
    if cut:
        way, gap = cut
        jag = lambda c: c.dot(way) - 0.2 * noise.noise(c * 3.0) * size
        bmesh.ops.delete(ball, geom=[f for f in ball.faces if jag(f.calc_center_median()) < 0.02], context="FACES")
        edge = [e for e in ball.edges if e.is_boundary]
        rim = bmesh.ops.extrude_edge_only(ball, edges=edge)["geom"]
        for v in [x for x in rim if isinstance(x, bmesh.types.BMVert)]:
            v.co *= 0.55
    # sort the faces by color
    groups = {}
    for f in ball.faces:
        groups.setdefault(color(f.calc_center_median()), []).append(f)
    shift = at + (cut[0] * cut[1] if cut else Vector())
    for ch, faces in groups.items():
        made = {}
        for f in faces:
            for v in f.verts:
                if v not in made:
                    made[v] = o.mesh[ch].verts.new(v.co + shift)
            o.mesh[ch].faces.new([made[v] for v in f.verts])
    ball.free()


def build():
    b = Remake("ForbiddenThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    b.shine = dict(
        Primary=(0.75, 0.38),
        Gold=(0.9, 0.36),
        Hardware=(0.7, 0.5),
        Red=(0.5, 0.35),
        Copper=(0.8, 0.35),
        Detail=(0.8, 0.4),
        Foam=(0.1, 0.5),
        Ivory=(0.1, 0.7),
        Rock=(0.1, 0.9),
        Accent=(0.2, 0.6),
    )
    mount(p)
    for a in CLAWS:
        claw(p, a)
    nozzle(p, b.node("keepliner", soft=0))
    s = b.node("star", tuple(STAR), None, 0)
    star(s)
    streams(s)
    planets(b.node("orbit", tuple(STAR), None, 0))
    b.spots = {
        "star": list(STAR),
        "worlds": [
            list(STAR + Matrix.Rotation(t, 3, "Y") @ Matrix.Rotation(i, 3, "X") @ Vector((math.cos(a) * ORBIT, 0, math.sin(a) * ORBIT)))
            for i, t, a, _s, _k in WORLDS
        ],
    }
    return b
