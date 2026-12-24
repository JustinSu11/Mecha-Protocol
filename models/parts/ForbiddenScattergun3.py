"""Broken Orbit: a pump shotgun that a broken world feeds. A cracked planet hangs in a pair of tongs with a belt of shells behind its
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

BZ, TZ = 0.8, -0.87  # the barrel and the tube of the magazine
WORLD = V(0, -7.35, 0)  # the middle of the planet
CRUST = 3.05
# Each ring: where along the gun, its inner and outer radius, the middle of its one break in degrees, and where its beams hold it. The
# breaks wind around the gun, and the one at the bottom lets the pump through.
RINGS = [
    (3.05, 3.48, 4.05, 48, (228, 108, -12)),
    (4.65, 3.1, 3.68, 122, (304, 182, 62)),
    (6.25, 2.68, 3.26, 196, (140, 55, 325)),
    (7.85, 2.28, 2.84, 270, (90, 205, 335)),
    (9.45, 1.88, 2.42, 340, (160, 40, 280)),
]
HALF = 0.38  # half the width of a ring


def fire(at, _normal):
    """The light: molten rock, yellow deep in the wounds of the planet and red at their edges. The beams are hot, and the rings glow red."""
    out = math.hypot(at[0], at[2] - BZ)
    if at[1] < -4.4:
        p = (Vector(at) - WORLD).normalized()
        near = max((p.dot(w) - much) / (1 - much) for w, much in WOUNDS)
        way = 0.97 - 1.05 * max(0, near) ** 1.3 + 1.6 * max(0, 0.13 - abs(noise.noise(Vector(at) * 0.75)))
    elif at[1] > 2 and 1.25 < out < min(RINGS, key=lambda ring: abs(ring[0] - at[1]))[1] + 0.06:
        way = 0.42
    else:
        way = 0.86 - 0.3 * (flicker(at, 0.7) - 0.5)
    way = min(0.9, max(0.05, way))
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


def bent(k, ch, place, shape, a0, a1, n, jag=None):
    """A ring with this cross-section of (radius, height) points, from a0 to a1 in radians. `jag` breaks its ends off unevenly."""
    rows = []
    for i in range(n + 1):
        row_ = []
        for j, (r, h) in enumerate(shape):
            a = a0 + (a1 - a0) * i / n
            if jag and i in (0, n):
                a += (1 if i == 0 else -1) * jag[(j + (3 if i else 0)) % len(jag)] / r
            row_.append((math.cos(a) * r, math.sin(a) * r, h))
        rows.append(row_)
    k.loft(ch, place, rows)


JAGS = ((0.0, 0.3, 0.1, 0.42, 0.18, 0.36), (0.25, 0.05, 0.4, 0.12, 0.34, 0.0), (0.38, 0.12, 0.3, 0.0, 0.28, 0.16))


def orbits(k, o):
    """Five broken rings around the bare barrel, each one tighter than the last: black inside, gold outside, with a line of fire all the
    way around. Each one has one clear break, and three thick beams hold it."""
    for i, (y, r0, r1, gap, beams) in enumerate(RINGS):
        place = Matrix.Translation((0, y, BZ)) @ frame((0, 0, 0), X, Z)
        wide = 0.85 / r1 if gap != 270 else 1.12 / r1
        a0, a1 = math.radians(gap) + wide, math.radians(gap) + TAU - wide
        n, mid, h, jag = 14, r0 + 0.24, HALF, JAGS[i % 3]
        bent(k, "Primary", place, [(r0, -h), (mid + 0.05, -h), (mid + 0.05, h), (r0, h)], a0, a1, n, jag[:4])
        gold = [(mid, -h - 0.06), (r1 - 0.12, -h - 0.06), (r1, -h + 0.07), (r1, h - 0.07), (r1 - 0.12, h + 0.06), (mid, h + 0.06)]
        bent(k, "Accent", place, gold, a0, a1, n, jag)
        e = 0.34 / r1
        bent(k, "Glow", place, [(r1 - 0.04, -0.13), (r1 + 0.06, -0.1), (r1 + 0.06, 0.1), (r1 - 0.04, 0.13)], a0 + e, a1 - e, n)
        # the molten heart shows where it broke
        for a, way in ((a0, -1), (a1, 1)):
            strip(k, "Glow", place, r0 + 0.12, r1 - 0.14, a - way * 0.5 / r0, a + way * 0.03, -h * 0.62, h * 0.62, 1)
        # close up: black clasps with a gold pin across it, bolts on both faces, and ribs on its inner side
        count = 12 - i
        for m in range(count):
            a = a0 + e * 1.8 + (a1 - a0 - 3.6 * e) * m / (count - 1)
            strip(o, "Primary", place, r1 - 0.05, r1 + 0.09, a - 0.17 / r1, a + 0.17 / r1, -h + 0.04, h - 0.04, 1)
            out = V(math.cos(a), math.sin(a), 0)
            up = place.to_3x3() @ V(0, 0, 1)
            spun(o, "Gold", place @ (out * (r1 + 0.05)), place @ (out * (r1 + 0.15)), [(0, 0.12), (1, 0.09)], 6)
            strip(o, "Hardware", place, r0 - 0.07, r0 + 0.04, a - 0.3 / r0, a + 0.3 / r0, -h + 0.09, h - 0.09, 1)
            for q in (1, -1):
                f = place @ (out * (mid - 0.11) + V(0, 0, q * h))
                spun(o, "Detail", f, f + up * q * 0.08, [(0, 0.08), (1, 0.06)], 6)
                b = a + (a1 - a0 - 3.6 * e) / (count - 1) / 2
                if m < count - 1:
                    strip(o, "Hardware", place, mid + 0.07, r1 - 0.17, b - 0.24 / r1, b + 0.24 / r1, *sorted((q * (h + 0.04), q * (h + 0.1))), 1)
        # the hub on the barrel, and the beams from it to the ring, in gold cups on both ends
        disc(k, "Primary", (0, y - 0.3, BZ), (0, y + 0.3, BZ), 1.34, 0, 12)
        disc(k, "Accent", (0, y - 0.1, BZ), (0, y + 0.1, BZ), 1.42, 0, 12)
        for deg in beams:
            way = place.to_3x3() @ V(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
            root = V(0, y, BZ)
            rod(k, "Glow", root + way * 1.3, root + way * (r0 + 0.05), 0.17, 6)
            if r0 > 2:
                rod(k, "Gold", root + way * 1.3, root + way * 1.62, 0.32, 6, 0.24)
                rod(k, "Gold", root + way * (r0 + 0.04), root + way * (r0 - 0.28), 0.32, 6, 0.24)


# Where the crust of the planet is gone: a canyon down each side, in front of the belt. Each spot of it is a direction and its cosine.
WOUNDS = [(V(side * x, y, z).normalized(), much) for side in (1, -1) for x, y, z, much in ((0.6, 0.36, 0.7, 0.955), (0.84, 0.36, 0.4, 0.935), (0.95, 0.26, 0.02, 0.925), (0.84, 0.36, -0.4, 0.945), (0.6, 0.36, -0.7, 0.955))]


def planet(k, o):
    """A world that broke: plates of black crust over fire, and a burning canyon with a gold edge down each side."""
    dice = random.Random(5)
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=3, radius=1)
    # Uneven plates: a few big ones, and small ones between them. Their borders zigzag, because the faces of the ball decide them.
    seeds_ = [(V(*(dice.gauss(0, 1) for _ in range(3))).normalized(), dice.choice((0.0, 0.12, 0.3))) for _ in range(13)]
    # The fire: close under the seams of the crust, and deep in the canyons, where it is finer so that its color can run from yellow to red.
    rough = bmesh.new()
    bmesh.ops.create_icosphere(rough, subdivisions=2, radius=1)
    near = lambda f: max((f.calc_center_median().normalized().dot(w) - much) / (1 - much) for w, much in WOUNDS)  # noqa: E731
    for shape, deep in ((rough, lambda co: 2.84), (ball, lambda co: 2.58 + 0.16 * noise.noise(co * 3.7))):
        made = {}
        for f in shape.faces:
            if near(f) > -1.1 if shape is ball else near(f) < -1.7 and f.calc_center_median().y < 0.8:
                for v in f.verts:
                    if v not in made:
                        made[v] = k.mesh["Glow"].verts.new(WORLD + v.co * deep(v.co))
                k.mesh["Glow"].faces.new([made[v] for v in f.verts])
    rough.free()
    plates, whose = {}, {}
    for f in ball.faces:
        c = f.calc_center_median().normalized()
        if c.y > 0.86 or max(c.dot(w) - much for w, much in WOUNDS) > 0.03 * noise.noise(c * 4):
            continue
        # By the big faces of a coarser ball, so that the borders are long and jagged and the plates cost little.
        whose[f.index] = max(range(len(seeds_)), key=lambda i: c.dot(seeds_[i][0]) + seeds_[i][1] + 0.16 * noise.noise(c * 3.1))
        plates.setdefault(whose[f.index], []).append(f)
    pits, moved = [], {}
    for i, faces in plates.items():
        middle = sum((f.calc_center_median() for f in faces), V(0, 0, 0)).normalized()
        lift = 0.10 * noise.noise(middle * 7)
        moved[i] = lambda co, middle=middle, lift=lift: WORLD + (co + (middle - co) * 0.075).normalized() * (CRUST + lift + 0.13 * noise.noise(co * 2.3))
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
            rod(k, "Gold", p, q, 0.085, 3)
    ball.free()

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
    """Nine shells stand around the back of the planet in a leaning belt. Its lower rail runs on as an orbit, under the canyons, to the
    collar of the receiver."""
    lean = Matrix.Translation(WORLD) @ Matrix.Rotation(-0.35, 4, "X")
    at = lambda a, r, z: lean @ V(math.sin(a) * r, math.cos(a) * r, z)  # noqa: E731
    n = 9
    a0, end = math.radians(100), math.radians(54)
    for i in range(n):
        a = a0 + (TAU - 2 * a0) * i / (n - 1)
        round_shell(k, o, at(a, 3.82, 1.25), at(a, 3.82, -1.25), 0.53, 10, head=0.32)
    flat = lean @ frame((0, 0, 0), Y, (-1, 0, 0))
    for z, b in ((0.0, a0 - 0.17), (-0.75, end)):
        strip(k, "Primary", flat, 4.24, 4.45, b, TAU - b, z - 0.16, z + 0.16, 10 if z else 8)
        strip(k if z else o, "Accent", flat, 4.41, 4.51, b, TAU - b, z - 0.06, z + 0.06, 10 if z else 30)
        for i in range(n - 1):
            a = a0 + (TAU - 2 * a0) * (i + 0.5) / (n - 1)
            bolt(o, at(a, 4.43, z), lean.to_3x3() @ V(math.sin(a), math.cos(a), 0), 0.13, "Accent")
    strip(k, "Accent", flat, 3.12, 3.34, a0, TAU - a0, -0.5, -0.2, 7)
    for s in (1, -1):
        # a cheek that closes the belt in front of the first shell
        a = s * (a0 - 0.19)
        f = face(at(a, 3.9, -0.2), lean.to_3x3() @ V(math.sin(a), math.cos(a), 0), lean.to_3x3() @ V(0, 0, 1), lean.to_3x3() @ V(math.cos(a) * s, -math.sin(a) * s, 0))
        gilt(k, f, box(-0.5, -0.95, 0.55, 1.05, 0.2), 0.36, rim=0.1, lip=0.4, c=0.08, under=0.11)
        bolt(o, f @ V(0, 0.72, 0.36), f.to_3x3() @ V(0, 0, 1), 0.16, "Accent")
        bolt(o, f @ V(0, -0.62, 0.36), f.to_3x3() @ V(0, 0, 1), 0.16, "Accent")
        for deg in (66, 77):
            strip(o, "Hardware", flat, 4.2, 4.56, *sorted(math.radians(s * (deg + d)) for d in (-2.6, 2.6)), -0.97, -0.53, 1)
            bolt(o, at(math.radians(s * deg), 4.55, -0.75), lean.to_3x3() @ V(math.sin(math.radians(s * deg)), math.cos(math.radians(deg)), 0), 0.13, "Gold")
        # the strut from the orbit to the collar
        a, b = at(s * end, 4.32, -0.75), V(s * 1.72, -4.98, -1.56)
        way = (b - a).normalized()
        rod(k, "Hardware", a - way * 0.25, b, 0.24, 8)
        disc(k, "Accent", a - way * 0.3, a + way * 0.16, 0.38, 0, 8)
        disc(k, "Accent", b - way * 0.5, b - way * 0.15, 0.36, 0, 8)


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
    rod(k, "Hardware", (0, 0.3, TZ), (0, 8.5, TZ), 0.56, 10)
    for y in (0.75, 2.1, 3.7, 5.3):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.28, TZ), 0.68, 0, 10)
    # cooling ribs on the bare barrel, between the hubs of the rings
    for y in (0.75, 1.15, 1.55, 1.95, 2.35, 3.75, 4.05, 5.35, 5.65):
        disc(o, "Hardware", (0, y, BZ), (0, y + 0.18, BZ), 1.06, 0, 20, 0.04)
    for y in (1.35, 2.15):
        disc(k, "Accent", (0, y, BZ), (0, y + 0.22, BZ), 1.1, 0, 14)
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
    spun(k, "Primary", (0, 6.55, TZ), (0, 8.25, TZ), [*((t, 0.88 * q) for t, q in prof), (0.94, 0.79), (1, 0.64)], 10)
    for y in (6.5, 8.12):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.2, TZ), 0.84, 0, 10)
    spun(k, "Gold", (0, 8.4, TZ), (0, 8.95, TZ), [(0, 0.62), (0.4, 0.66), (1, 0.32)], 8)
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
