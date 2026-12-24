"""Broken Orbit: a pump shotgun that a broken world feeds. A cracked planet hangs in a pair of tongs with a belt of shells around its
waist, and the thin barrel runs through five broken rings that float around it, each one tighter than the last.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from parts.ForbiddenScattergun import MESHES, V, bearing, block, bolt, deck_of, disc, end_of, gilt, hose, line, muzzle, nodes, on_flank, raised, rod, round_shell, side_of, turned_right

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.8)
PAINTS = {
    "Primary": "#1d1514",
    "Secondary": "#a8260f",
    "Accent": "#bf9445",
    "Gold": "#e4b95f",
    "Hardware": "#332a28",
    "Detail": "#9b8f89",
    "Void": "#030202",
}
GLOW = "#ffc06a"
PLAIN = 10500

BZ, TZ = 0.8, -1.2  # the barrel and the tube of the magazine
WORLD = V(0, -7.35, 0)  # the middle of the planet
CRUST = 3.05
# Each ring: where along the gun, its inner and outer radius, half its width, the height of its middle, how it leans, and its pieces in degrees.
RINGS = [
    (-1.0, 4.12, 4.84, 0.46, 0.0, (0.05, -0.03), ((41, 137), (222, 318))),
    (1.35, 3.4, 4.05, 0.43, 0.1, (-0.06, 0.05), ((36, 122), (216, 323))),
    (3.3, 2.72, 3.3, 0.4, 0.25, (0.08, 0.06), ((8, 104), (132, 222), (252, 338))),
    (5.0, 2.12, 2.66, 0.36, 0.4, (-0.07, -0.07), ((52, 172), (202, 290), (320, 398))),
    (6.45, 1.6, 2.06, 0.32, 0.8, (0.06, 0.06), ((-50, 80), (110, 230))),
]


def fire(at, _normal):
    """The light: molten rock, yellow in the wounds of the planet and red in its cracks, and red where the rings broke."""
    if at[1] < -4.4:
        p = Vector(at) - WORLD
        near = max(p.normalized().dot(w) for w in WOUNDS)
        way = 0.95 - max(0, near - 0.72) * 1.35 - 0.5 * (flicker(at, 1.1) - 0.5)
    else:
        way = 0.86 - 0.3 * (flicker(at, 0.7) - 0.5)
    way = min(1, max(0.05, way))
    return (1 - 0.12 * way, (1 - way) ** 1.7 * 0.9 + 0.03, (1 - way) ** 3.0 * 0.7 + 0.002)


SHADES = {"Glow": fire}


def seg(k, ch, place, r0, r1, a0, a1, half, n=6, cut=0.16, jag=None, thin=None):
    """A thick piece of a ring in the plane of `place`, from a0 to a1 in radians. `jag` breaks its ends off unevenly, and `thin` says how
    much of its size is left along the way."""
    mid = (r0 + r1) / 2
    shape = [(r0, -half), (r1 - cut, -half), (r1, -half + cut), (r1, half - cut), (r1 - cut, half), (r0, half)]
    rings = []
    for i in range(n + 1):
        t = i / n
        much = thin(t) if thin else 1
        points = []
        for j, (r, h) in enumerate(shape):
            a = a0 + (a1 - a0) * t
            if jag and i in (0, n):
                a += (1 if i == 0 else -1) * jag[(j + (3 if i else 0)) % len(jag)] / mid
            rr = mid + (r - mid) * much
            points.append((math.cos(a) * rr, math.sin(a) * rr, h * much))
        rings.append(points)
    k.loft(ch, place, rings)


def strip(k, ch, place, r0, r1, a0, a1, h0, h1, n=6):
    """A thin flat piece of a ring."""
    rings = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        rings.append([(math.cos(a) * r, math.sin(a) * r, h) for r, h in ((r0, h0), (r1, h0), (r1, h1), (r0, h1))])
    k.loft(ch, place, rings)


def ring_place(y, z, lean):
    """The plane of a ring: its x is the gun's x, its y is up."""
    return Matrix.Translation((0, y, z)) @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Z") @ frame((0, 0, 0), X, Z)


JAGS = ((0.0, 0.3, 0.1, 0.42, 0.18, 0.36), (0.25, 0.05, 0.4, 0.12, 0.34, 0.0), (0.38, 0.12, 0.3, 0.0, 0.28, 0.16))


def orbits(k, o):
    """Five broken rings of black armor around the barrel. Fire shows where they broke, and hot threads hold them."""
    for i, (y, r0, r1, half, z, lean, pieces) in enumerate(RINGS):
        place = ring_place(y, z, lean)
        disc(k, "Primary", (0, y - 0.32, BZ), (0, y + 0.32, BZ), 1.36 - 0.04 * i, 0, 12)
        disc(k, "Accent", (0, y - 0.09, BZ), (0, y + 0.09, BZ), 1.43 - 0.04 * i, 0, 12)
        for j, (d0, d1) in enumerate(pieces):
            a0, a1 = math.radians(d0), math.radians(d1)
            long = a1 - a0
            n = max(4, round(long / 0.34))
            seg(k, "Primary", place, r0, r1, a0, a1, half, n, 0.13, JAGS[(i + j) % 3])
            # the molten heart of the ring sticks out where it broke
            e = 0.1 / r0
            strip(k, "Glow", place, r0 + 0.17, r1 - 0.17, a0 - e, a1 + e, -half * 0.5, half * 0.5, 4)
            # thin gold on both edges, and one hot line between them
            e = 0.5 / r1
            for q in (1, -1):
                strip(k, "Accent", place, r1 - 0.06, r1 + 0.07, a0 + e, a1 - e, q * (half - 0.24), q * (half - 0.12), n)
                strip(o, "Accent", place, r0 - 0.04, r0 + 0.05, a0 + e, a1 - e, q * (half - 0.14), q * (half - 0.06), n * 2)
            strip(k, "Glow", place, r1 - 0.05, r1 + 0.035, a0 + e * 1.5, a1 - e * 1.5, -0.06, 0.06, n)
            count = max(2, round(long * r1 / 2.6))
            for m in range(count):
                a = a0 + e * 1.6 + (long - 3.2 * e) * m / (count - 1)
                out = V(math.cos(a), math.sin(a), 0)
                # a black clasp across the ring, and a pin through its side
                strip(o, "Primary", place, r1 - 0.05, r1 + 0.1, a - 0.2 / r1, a + 0.2 / r1, -half + 0.03, half - 0.03, 1)
                for q in (1, -1):
                    f = place @ (out * (r0 + r1) / 2 + V(0, 0, q * half))
                    spun(o, "Accent", f, f + place.to_3x3() @ V(0, 0, q * 0.06), [(0, 0.17), (1, 0.15)], 12)
                    spun(o, "Hardware", f, f + place.to_3x3() @ V(0, 0, q * 0.12), [(0, 0.1), (1, 0.08)], 6)
            # the thread of light that holds it, from a gold tooth on the barrel to one on the ring
            c = (a0 + a1) / 2
            foot = place @ V(math.cos(c) * (r0 + 0.05), math.sin(c) * (r0 + 0.05), 0)
            root = V(0, y, BZ)
            way = (foot - root).normalized()
            rod(k, "Glow", root + way * 1.2, foot, 0.1, 4)
            if r0 > 1.9:
                rod(k, "Gold", root + way * 1.25, root + way * 1.7, 0.24, 5, 0.1)
                rod(k, "Gold", foot + way * 0.05, foot - way * 0.4, 0.26, 5, 0.1)
    # Pieces that broke out, still in their orbits.
    for i, deg, out, turn in ((1, 139, 0.1, 0.3), (2, 237, 0.1, -0.3), (2, 118, 0.1, 0.3), (3, 305, 0.1, 0.3)):
        y, r0, r1, half, z, lean, _ = RINGS[i]
        a = math.radians(deg)
        r = (r0 + r1) / 2 + out
        place = ring_place(y, z, lean) @ Matrix.Translation((math.cos(a) * r, math.sin(a) * r, 0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(turn, 4, "Y")
        h, w = (r1 - r0) * 0.48, 0.32
        shape = ((h, -w), (h * 0.8, w * 0.9), (-h * 0.4, w), (-h, 0.1), (-h * 0.7, -w))
        k.loft("Primary", place, [[(x * m, yy * m, zz) for x, yy in shape] for m, zz in ((0.6, -half * 0.8), (1, -half * 0.4), (0.9, half * 0.5), (0.55, half * 0.85))])
        k.loft("Glow", place, [[(x * 1.03, yy * 1.03, zz) for x, yy in shape] for zz in (-half * 0.1, half * 0.06)])


# Where the crust of the planet is gone, on both sides of the gun.
WOUNDS = [V(0.72, -0.28, 0.63).normalized(), V(-0.7, -0.05, 0.71).normalized(), V(0.66, 0.1, -0.74).normalized(), V(-0.72, -0.34, -0.6).normalized()]


def planet(k, o):
    """A world that broke: plates of black crust over fire, gold around its wounds, and the pieces that came off hang over them."""
    dice = random.Random(5)
    rows = 11
    spun(k, "Glow", WORLD - V(0, 0, 2.66), WORLD + V(0, 0, 2.66), [((1 - math.cos(math.pi * i / rows)) / 2, max(0.05, math.sin(math.pi * i / rows) * 2.66)) for i in range(rows + 1)], 18)
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=3, radius=1)
    # Uneven plates: a few big ones, and small ones between them. Their borders zigzag, because the faces of the ball decide them.
    seeds_ = [(V(*(dice.gauss(0, 1) for _ in range(3))).normalized(), dice.choice((0.0, 0.12, 0.3))) for _ in range(13)]
    plates, whose = {}, {}
    for f in ball.faces:
        c = f.calc_center_median().normalized()
        if c.y > 0.86 or max(c.dot(w) for w in WOUNDS) > 0.905 + 0.05 * noise.noise(c * 4):
            continue
        # By the big faces of a coarser ball, so that the borders are long and jagged and the plates cost little.
        whose[f.index] = max(range(len(seeds_)), key=lambda i: c.dot(seeds_[i][0]) + seeds_[i][1] + 0.16 * noise.noise(c * 3.1))
        plates.setdefault(whose[f.index], []).append(f)
    pits, moved = [], {}
    for i, faces in plates.items():
        middle = sum((f.calc_center_median() for f in faces), V(0, 0, 0)).normalized()
        lift = 0.10 * noise.noise(middle * 7)
        moved[i] = lambda co, middle=middle, lift=lift: WORLD + (co + (middle - co) * 0.035).normalized() * (CRUST + lift + 0.13 * noise.noise(co * 2.3))
        crust_plate(k, faces, moved[i], 0.62)
        # Pits in the crust, never two close together.
        for f in dice.sample(faces, len(faces)):
            c = f.calc_center_median().normalized()
            if all(whose.get(g.index) == whose[f.index] for v in f.verts for g in v.link_faces) and all(c.dot(p) < 0.95 for p in pits):
                pits.append(c)
                at, r = WORLD + f.calc_center_median() * (CRUST + lift + 0.13 * noise.noise(c * 2.3)), dice.uniform(0.24, 0.42)
                spun(o, "Hardware", at - c * 0.06, at + c * 0.09, [(0, r * 1.45), (0.7, r * 1.2), (1, r)], 9)
                spun(o, "Void", at, at + c * 0.105, [(0, r * 0.78), (1, r * 0.78)], 9)
    # A thin gold edge around each wound.
    for e in ball.edges:
        near = [whose[f.index] for f in e.link_faces if f.index in whose]
        if len(near) == 1:
            p, q = (moved[near[0]](v.co) for v in e.verts)
            rod(o, "Gold", p, q, 0.07, 5)
    ball.free()
    # What broke out hangs over the wounds.
    for w in WOUNDS:
        for m in range(3):
            side = w.orthogonal().normalized()
            side = Matrix.Rotation(TAU * m / 3 + 0.5, 3, w) @ side
            at = WORLD + (w * 3.42 + side * (0.62 + 0.14 * m))
            size = (0.52, 0.4, 0.3)[m]
            rod(o, "Glow", WORLD + w * 2.5 + side * 0.4, at, 0.13, 5, 0.06)
            turn = Matrix.Translation(at) @ along((0, 0, 0), w).to_3x3().to_4x4() @ Matrix.Rotation(dice.uniform(-0.4, 0.4), 4, "X")
            pts = [(math.cos(TAU * j / 5 + m) * size * dice.uniform(0.75, 1.2), math.sin(TAU * j / 5 + m) * size * dice.uniform(0.75, 1.2)) for j in range(5)]
            k.loft("Primary", turn, [[(x * q, yy * q, z) for x, yy in pts] for q, z in ((0.55, -0.24), (1, -0.02), (0.75, 0.2))])


def crust_plate(k, faces, shape, deep):
    """One plate of the crust: these faces of the ball, moved by `shape`, with walls down to the fire."""
    bm = k.mesh["Primary"]
    own = set(faces)
    top = {}
    low = {}
    for f in faces:
        for v in f.verts:
            if v not in top:
                at = shape(v.co)
                top[v] = bm.verts.new(at)
    for f in faces:
        bm.faces.new([top[v] for v in f.verts])
    for f in faces:
        for e in f.edges:
            if sum(g in own for g in e.link_faces) == 1:
                loop = next(q for q in f.loops if q.edge == e)
                a, b = loop.vert, loop.link_loop_next.vert
                for v in (a, b):
                    if v not in low:
                        low[v] = bm.verts.new(top[v].co - (top[v].co - WORLD).normalized() * deep)
                bm.faces.new((top[b], top[a], low[a], low[b]))


def belt_of_shells(k, o):
    """Fifteen shells stand around the waist of the planet, in a leaning belt with a gap where it runs into the receiver."""
    lean = Matrix.Translation(WORLD) @ Matrix.Rotation(-0.2, 4, "X")
    at = lambda a, r, z: lean @ V(math.sin(a) * r, math.cos(a) * r, z)  # noqa: E731
    n = 15
    a0 = math.radians(43)
    for i in range(n):
        a = a0 + (TAU - 2 * a0) * i / (n - 1)
        round_shell(k, o, at(a, 3.82, 1.25), at(a, 3.82, -1.25), 0.53, 8, head=0.32)
    flat = lean @ frame((0, 0, 0), Y, (-1, 0, 0))
    for z in (0.0, -0.75):
        strip(k, "Primary", flat, 4.26, 4.45, a0 - 0.1, TAU - a0 + 0.1, z - 0.15, z + 0.15, 15)
        strip(o, "Accent", flat, 4.41, 4.49, a0 - 0.1, TAU - a0 + 0.1, z - 0.05, z + 0.05, 44)
        for i in range(n - 1):
            a = a0 + (TAU - 2 * a0) * (i + 0.5) / (n - 1)
            bolt(o, at(a, 4.43, z), lean.to_3x3() @ V(math.sin(a), math.cos(a), 0), 0.13, "Accent")
    strip(k, "Accent", flat, 3.12, 3.34, a0, TAU - a0, -0.5, -0.2, 9)


def tongs(k, o):
    """Two black arms reach back from the receiver and hold the planet from above and from below."""
    for q, end in ((1, 104), (-1, 112)):
        place = frame(WORLD, Y, (0, 0, q))
        a0, a1 = math.radians(38), math.radians(end)
        thin = lambda t: 1 if t < 0.6 else 1 - (t - 0.6) * 0.9  # noqa: E731
        seg(k, "Primary", place, 3.25, 3.95, a0, a1, 0.8, 6, 0.24, thin=thin)
        for s in (1, -1):
            rows = []
            for i in range(7):
                a, m = a0 + (a1 - a0) * i / 6, thin(i / 6)
                r, h = 3.6 + 0.25 * m, s * 0.73 * m
                rows.append([(math.cos(a) * (r + b), math.sin(a) * (r + b), h + c) for b, c in ((-0.1, s * 0.12), (0.13, s * 0.06), (0.14, -s * 0.1))])
            k.loft("Accent", place, rows)
        strip(k, "Glow", place, 3.9, 3.99, a0 + 0.25, a0 + (a1 - a0) * 0.62, -0.2, 0.2, 4)
        for i in range(5):
            a = a0 + 0.3 + (a1 - a0) * 0.12 * i
            strip(o, "Hardware", place, 3.91, 4.07, a - 0.04, a + 0.04, -0.34, 0.34, 1)
        for h in (-0.36, 0.36):
            strip(o, "Gold", place, 3.91, 4.02, a0 + 0.2, a0 + (a1 - a0) * 0.66, h - 0.05, h + 0.05, 14)
        for i in range(7):
            a = a0 + 0.15 + (a1 - a0) * 0.1 * i
            for h in (-0.8, 0.8):
                bolt(o, place @ V(math.cos(a) * 3.55, math.sin(a) * 3.55, h), place.to_3x3() @ V(0, 0, h), 0.12)
            strip(o, "Hardware", place, 3.16, 3.28, a - 0.05, a + 0.05, -0.6, 0.6, 1)
        # the pad at its end that presses on the crust
        tip = place @ V(math.cos(a1) * 3.62, math.sin(a1) * 3.62, 0)
        way = (WORLD - tip).normalized()
        rod(k, "Primary", tip - way * 0.4, tip + way * 0.55, 0.62, 10, 0.72)
        disc(k, "Accent", tip - way * 0.12, tip + way * 0.08, 0.76, 0, 10)
        bolt(o, tip - way * 0.4, -way, 0.24, "Gold")
        # the joint where the arm hangs on the receiver
        root = V(0, -4.35, q * 2.6)
        rod(k, "Hardware", root - V(1.15, 0, 0), root + V(1.15, 0, 0), 0.68, 10)
        for s in (1, -1):
            disc(k, "Accent", root + V(s * 1.1, 0, 0), root + V(s * 1.35, 0, 0), 0.5, 0, 8)
            bolt(o, root + V(s * 1.34, 0, 0), (s, 0, 0), 0.24, "Gold")


def receiver(k, o):
    """The flat-sided box between the world and the barrel."""
    block(k, "Hardware", -1.4, 1.4, -5.0, 0.3, -2.55, 2.55)
    disc(k, "Primary", (0, -5.35, 0), (0, -4.55, 0), 2.35, 0, 14, 0.16)
    disc(k, "Accent", (0, -5.1, 0), (0, -4.85, 0), 2.45, 0, 14)
    for q in (1, -1):
        gilt(k, deck_of(q, 2.5), box(-1.25, -3.55, 1.25, -0.5, 0.4), 0.6, c=0.14)
        for x in (-0.6, 0.6):
            raised(k, "Glow", deck_of(q, 0), box(x - 0.17, -2.95, x + 0.17, -1.1), 2.9, 3.16, 0.03)
            line(o, "Gold", deck_of(q, 3.09), box(x - 0.3, -3.1, x + 0.3, -0.95, 0.1), 0.09, 0.07)
            for y in (-2.6, -2.03, -1.45):
                raised(o, "Hardware", deck_of(q, 0), box(x - 0.24, y - 0.09, x + 0.24, y + 0.09), 3.08, 3.26, 0.03)
        for s in (1, -1):
            # the flank, over and under the bearing
            pts = [(-4.6, 0.5), (-4.6, 1.9), (-4.1, 2.4), (0.1, 2.4), (0.1, 1.7), (-2.0, 1.55), (-2.6, 0.5)]
            gilt(k, side_of(s, 1.35), on_flank(s, [(a, q * b) for a, b in pts]), 0.55, rim=0.11, c=0.12)
            raised(k, "Glow", side_of(s, 0), on_flank(s, [(-3.9, q * 1.0), (-3.9, q * 1.4), (-3.0, q * 1.4), (-3.2, q * 1.0)]), 1.86, 1.98, 0.02)
            line(o, "Gold", side_of(s, 1.9), on_flank(s, [(-4.05, q * 0.87), (-4.05, q * 1.53), (-2.8, q * 1.53), (-3.12, q * 0.87)]), 0.08, 0.08)
            for y in (-3.65, -3.4):
                raised(o, "Hardware", side_of(s, 0), on_flank(s, box(y - 0.06, q * 1.2 - 0.26, y + 0.06, q * 1.2 + 0.26)), 1.9, 2.08, 0.02)
            for y, z in ((-4.25, 0.75), (-4.2, 1.95), (-2.4, 2.1), (-0.3, 2.1), (-1.4, 1.95)):
                bolt(o, (s * 1.9, y, q * z), (s, 0, 0), 0.13, "Accent")
            hose(k, o, [(s * 1.7, -4.3, q * 2.05), (s * 2.3, -3.6, q * 2.55), (s * 2.35, -2.2, q * 2.75), (s * 1.6, -0.9, q * 2.5)], 0.2)
    # the neck in front, which the barrel and the tube come out of
    oct_ = [(-1.8, -1.8), (-1.1, -2.7), (1.1, -2.7), (1.8, -1.8), (1.8, 1.9), (1.1, 2.8), (-1.1, 2.8), (-1.8, 1.9)]
    f = end_of(1, -0.35)
    k.slab("Primary", f, turned_right(oct_), 0.95, 0.16, both=True)
    k.slab("Accent", f @ Matrix.Translation((0, 0, 0.32)), inset(turned_right(oct_), -0.1), 0.26, 0.05, both=True)


def front(k, o):
    """The bare barrel, the tube with its pump, and a pierced shield over the hot end."""
    rod(k, "Hardware", (0, 0.3, BZ), (0, 7.5, BZ), 0.95, 14)
    rod(k, "Hardware", (0, 10.2, BZ), (0, 11.0, BZ), 0.9, 10)
    rod(k, "Hardware", (0, 0.3, TZ), (0, 9.9, TZ), 0.58, 10)
    for y in (0.7, 2.3, 4.1, 5.6):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.3, TZ), 0.72, 0, 10)
    # the shield: black slats over glowing metal, between gold bands
    rod(k, "Glow", (0, 7.35, BZ), (0, 10.3, BZ), 0.98, 14)
    for y in (7.1, 8.65, 10.2):
        disc(k, "Accent", (0, y, BZ), (0, y + 0.2, BZ), 1.2, 0, 14)
    for i in range(7):
        a = TAU * i / 7 + math.pi / 2
        e, t = across(a)
        for y0, y1 in ((7.3, 8.65), (8.85, 10.2)):
            f = face(V(0, y0, BZ) + e * 0.92, t, Y, e)
            k.slab("Primary", f, box(-0.33, 0, 0.33, y1 - y0), 0.2, 0.05)
            for y in (0.32, 0.92):
                o.turned("Accent", f @ V(0, y, 0.18), f @ V(0, y, 0.25), [(0, 0.2), (1, 0.18)], 12)
                o.turned("Void", f @ V(0, y, 0.2), f @ V(0, y, 0.27), [(0, 0.12), (1, 0.12)], 10)
    # the pump
    prof = [(0, 0.7), (0.04, 0.88)]
    for i in range(3):
        prof += [(0.14 + 0.27 * i, 0.9), (0.25 + 0.27 * i, 0.9), (0.28 + 0.27 * i, 0.74), (0.38 + 0.27 * i, 0.74)]
    spun(k, "Primary", (0, 7.05, TZ), (0, 9.05, TZ), [*prof, (0.94, 0.9), (1, 0.72)], 10)
    for y in (7.0, 8.9):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.22, TZ), 0.95, 0, 10)
    spun(k, "Gold", (0, 9.7, TZ), (0, 10.3, TZ), [(0, 0.7), (0.4, 0.74), (1, 0.36)], 8)
    block(k, "Primary", -0.3, 0.3, 9.72, 10.15, TZ + 0.4, BZ - 0.8)
    muzzle(k, o, 0, BZ, 10.5, 11.9, 1.18, 0.8, 14)
    for i in range(8):
        e, t = across(TAU * (i + 0.5) / 8)
        f = face(V(0, 10.92, BZ) + e * 1.13, t, Y, e)
        raised(o, "Glow", f, box(-0.1, -0.2, 0.1, 0.2), 0, 0.09, 0.02)
        line(o, "Gold", f @ Matrix.Translation((0, 0, 0.03)), box(-0.2, -0.3, 0.2, 0.3, 0.08), 0.07, 0.06)


def build():
    b, k, o = nodes("ForbiddenScattergun3", PAINTS, MESHES)
    planet(k, o)
    belt_of_shells(k, o)
    tongs(k, o)
    receiver(k, o)
    front(k, o)
    orbits(k, o)
    bearing(k, o)
    return b
