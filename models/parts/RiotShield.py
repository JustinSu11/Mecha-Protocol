"""RiotShield: a dish of eight white riot-shield petals on hinges and struts, with a caged emitter post on a striped foot."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 10500
UP = Matrix.Identity(4)
DISH = ((2.9, -0.7), (4.9, 0.3), (6.15, 1.7), (6.75, 3.4))  # the outside of the dish: radius and height


def polar(r, a, z):
    return V3(math.cos(a) * r, math.sin(a) * r, z)


def shell_(p, ch, a0, a1, profile, out, thick, n=4, top=0.0):
    """A curved plate on the dish: from angle a0 to a1, `out` off the dish and `thick` thick (inwards). The last edge is `top` radians shorter at each end."""
    rings = []
    for i, (r, z) in enumerate(profile):
        cut = top if i == len(profile) - 1 else 0.0
        angles = [a0 + cut + (a1 - a0 - 2 * cut) * k / n for k in range(n + 1)]
        rings.append([tuple(polar(r + out, a, z - out * 0.5)) for a in angles] + [tuple(polar(r + out - thick, a, z - out * 0.5 + thick * 0.5)) for a in angles[::-1]])
    p.loft(ch, UP, rings)


def lean(q):
    """The game shows one model of this grade, so every shape is built low and clean in a "keep" node: nothing gets reduced,
    and nothing tears. Lathed pieces get as many sides as their size needs, and every bolt is the same hex head, turned the
    same way."""
    full = q.turned
    q.full = full

    def turned(ch, a, b, prof, sides=24):
        r = max(r for _, r in prof)
        full(ch, a, b, prof, min(sides, 16 if r >= 1.5 else 10 if r >= 0.75 else 8 if r >= 0.4 else 6))

    def bolt(place, x, y, z, r=0.25, channel="Detail"):
        m = place @ Matrix.Translation((x, y, z))
        bm = q.mesh[channel]
        rings = [[bm.verts.new(m @ Vector((math.cos(TAU * i / 6) * 0.26 * k, math.sin(TAU * i / 6) * 0.26 * k, h))) for i in range(6)] for k, h in ((1, -0.06), (1, 0.18), (0.72, 0.26))]
        for low, high in zip(rings, rings[1:]):
            for i in range(6):
                bm.faces.new((low[i], low[(i + 1) % 6], high[(i + 1) % 6], high[i]))
        bm.faces.new(rings[-1])  # no underside: it sits on its plate

    q.turned, q.bolt = turned, bolt


def on_dish(c, offset, r0, z0, r1, z1, t, half, n):
    """A frame flat on a curved plate of the dish: on the facet at the angle `offset` from the petal's middle `c`, `t` of the
    way from the ring (r0, z0) to the ring (r1, z1). The plate spans 2 * `half` in `n` facets."""
    step = 2 * half / n
    k = int((offset + half) // step)
    a0, a1 = c - half + step * k, c - half + step * (k + 1)
    u = (c + offset - a0) / step
    low = polar(r0, a0, z0).lerp(polar(r0, a1, z0), u)
    high = polar(r1, a0, z1).lerp(polar(r1, a1, z1), u)
    up = (high - low).normalized()
    side = V3(-math.sin((a0 + a1) / 2), math.cos((a0 + a1) / 2), 0)
    return face(low.lerp(high, t), side, up, side.cross(up) if side.cross(up).z < 0 else up.cross(side))


def cage_foot(p, s):
    """The guard at the foot: four square posts on foot plates, 5 bars up and 3 across, all straight and evenly spaced."""
    x = s * 4.7

    def beam(ch, a, b, w):
        a, b = V3(*a), V3(*b)
        d = (b - a).normalized()
        u = V3(1, 0, 0)
        v = d.cross(u)
        h = w / 2
        p.loft(ch, UP, [[tuple(e + u * i * h + v * j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e in (a, b)])

    # two posts at the corners and two that divide the front, each on its own foot plate with two bolts
    for y in (-2.2, 2.2):
        for dx in (0, -0.85):
            px = x + s * dx
            beam("Hardware", (px, y, -5.95), (px, y, -3.3), 0.4)
            p.loft("Hardware", UP, [poly_at(z, ((px - 0.3, y - 0.55), (px + 0.3, y - 0.55), (px + 0.3, y + 0.55), (px - 0.3, y + 0.55))) for z in (-6.08, -5.85)])
            for k in (-0.36, 0.36):
                p.bolt(frame((px, y + k, -5.85), X, Y), 0, 0, 0)
        for z in (-3.5, -4.25, -5.0):  # the sides of the cage
            beam("Detail", (x, y, z), (x - s * 0.85, y, z), 0.18)
    for i in range(1, 6):
        y = -2.2 + 4.4 * i / 6
        beam("Detail", (x + s * 0.06, y, -5.85), (x + s * 0.06, y, -3.45), 0.2)
    for z in (-3.5, -4.3, -5.1):
        beam("Hardware", (x, -2.2, z), (x, 2.2, z), 0.24)


def build():
    b = Remake("RiotShield", (14, 14, 14), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    lean(p)
    b.shine = dict(LOOK)
    D = math.radians

    # ---- the dark dish with ribs
    shell_(p, "Hardware", 0, TAU, ((1.4, -0.7), (4.2, 0.4), (5.6, 1.7), (6.2, 3.1)), 0, 0.45, 24)
    for i in range(8):
        a = TAU * i / 8
        pipe(p, "Primary", [polar(1.8, a, -0.1), polar(3.8, a, 0.6), polar(5.1, a, 1.9), polar(5.8, a, 3.2)], 0.28, 5, 2)
    for r, z in ((3.5, 0.45), (5.15, 1.95)):
        arc(p, "Detail", UP, r - 0.45, r - 0.1, 0, TAU, z - 0.05, z + 0.3, 0.08, 16)

    # ---- eight petals
    for i in range(8):
        c = TAU * i / 8 + D(22.5)
        # the white ends inside the striped rim, a little narrower than it, so that no white tip shows in the gaps
        shell_(p, "Secondary", c - D(20), c + D(20), DISH[:-1] + ((6.66, 3.15),), 0, 0.5, top=D(1.4))
        shell_(p, "Primary", c - D(14), c + D(14), ((4.9, 0.3), (5.85, 1.3), (6.25, 2.0)), 0.2, 0.25, 2)
        # warning edge on the lip
        for k in range(4):
            a0 = c - D(19) + D(9.5) * k
            arc(p, "Accent" if k % 2 == 0 else "Primary", UP, 6.15, 7.0, a0, a0 + D(9.5), 3.1, 3.65, 0.08, 1)
        for k in (-8, 8):  # hex heads flat on the plates, all the same way round
            f = on_dish(c, D(k), 6.05, 1.2, 6.45, 1.9, 0.45, D(14), 2)
            p.bolt(f, 0, 0, 0)
            f = on_dish(c, D(k), 2.9, -0.7, 4.9, 0.3, 0.68, D(20), 4)
            p.bolt(f, 0, 0, 0)
        # hinge at the foot of the petal, and a strut from the neck
        e, t = polar(1, c, 0), V3(-math.sin(c), math.cos(c), 0)
        for s, ch in ((-0.55, "Hardware"), (0, "Detail"), (0.55, "Hardware")):
            spun(p, ch, e * 3.05 + t * (s - 0.27) + V3(0, 0, -0.85), e * 3.05 + t * (s + 0.27) + V3(0, 0, -0.85), [(0, 0.36), (1, 0.36)], 10)
        a, b_ = polar(2.3, c, -4.8), polar(5.0, c, 0.25)  # a strut: cylinder, gland and a thinner rod
        m = a.lerp(b_, 0.55)
        p.full("Hardware", a, m, [(0, 0.45), (0.86, 0.45), (0.9, 0.52), (1, 0.42)], 8)
        p.full("Detail", m, b_, [(0, 0.24), (0.86, 0.24), (0.9, 0.4), (1, 0.32)], 8)
        spun(p, "Accent", polar(5.0, c, 0.25) - t * 0.55, polar(5.0, c, 0.25) + t * 0.55, [(0, 0.35), (0.2, 0.48), (0.8, 0.48), (1, 0.35)], 14)

    # ---- emitter post: thick and blunt, in a guard of thick steel bars
    spun(p, "Hardware", (0, 0, -0.9), (0, 0, 0.5), [(0, 2.1), (0.7, 2.1), (1, 1.7)], 16)
    spun(p, "Primary", (0, 0, 0.4), (0, 0, 6.3), [(0, 1.3), (1, 1.15)], 16)
    for z in (1.4, 2.8, 4.2):
        spun(p, "Secondary" if z == 2.8 else "Accent", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, 1.3), (0.2, 1.65), (0.8, 1.65), (1, 1.3)], 16)
    spun(p, "Detail", (0, 0, 6.2), (0, 0, 7.0), [(0, 1.45), (0.55, 1.6), (1, 1.1)], 12)
    for i in range(6):
        a = TAU * i / 6
        pipe(p, "Detail", [polar(2.55, a, 0.1), polar(2.6, a, 4.9), polar(1.5, a, 6.4)], 0.2, 5, 1)
    for z in (2.0, 4.9):
        pipe(p, "Hardware", [polar(2.6, TAU * i / 12, z) for i in range(13)], 0.26, 5, 1)

    # ---- neck with bolted collars
    spun(p, "Hardware", (0, 0, -6.1), (0, 0, -0.7), [(0, 2.3), (1, 2.3)], 14)
    for z in (-5.5, -1.9):
        spun(p, "Primary", (0, 0, z - 0.45), (0, 0, z + 0.45), [(0, 2.45), (0.2, 2.85), (0.8, 2.85), (1, 2.45)], 16)
        for i in range(8):
            a = TAU * i / 8
            p.bolt(face(polar(2.82, a, z), V3(-math.sin(a), math.cos(a), 0), Z, polar(1, a, 0)), 0, 0, 0)

    # ---- foot: black octagon with a warning edge and bolt rows
    base = frame((0, 0, -7), X, Y)
    p.slab("Primary", base, box(-5.6, -5.6, 5.6, 5.6, 2.2), 0.95, 0.2)
    p.slab("Secondary", base @ Matrix.Translation((0, 0, 0.9)), box(-4.5, -4.5, 4.5, 4.5, 1.6), 0.3, 0.1)
    for a in (0, 90, 180, 270):
        e, t = polar(1, D(a), 0), polar(1, D(a + 90), 0)
        edge(p, face(e * 5.6 + V3(0, 0, -6.52), t, Z, e), 6.4, 0.75, 0)
        for k in (-1.6, -0.55, 0.55, 1.6) if a % 180 == 0 else (-2.4, -0.8, 0.8, 2.4):
            p.bolt(base, (e * 5.05 + t * k).x, (e * 5.05 + t * k).y, 0.95)

    # ---- on the foot: hinged shield plates front and back, mesh over the drums left and right
    for s in (-1, 1):
        f = face((0, s * 4.9, -4.5), X, (0, -s * 0.35, 0.94), (0, s * 0.94, 0.35))
        shield(p, f, 5.4, 2.6, "Secondary", "Primary", 0.3, False, False)
        for x in (-1.5, 1.5):
            hinge(p, face((x, s * 5.1, -5.75), X, Z, (0, s, 0)), 0, 0, 1.3, 0.3, 0.1)
            pipe(p, "Hardware", [(x, s * 2.2, -4.0), (x, s * 4.6, -4.4)], 0.34, 6, 1)
        for y in (-1.1, 1.1):  # a tank of 12 sides with a yellow strap and a valve
            full = [(0, 0.72), (0.06, 0.85), (0.86, 0.85), (1, 0.5)]
            x = s * 3.6
            p.full("Detail", (x, y, -5.85), (x, y, -3.75), full, 12)
            p.full("Accent", (x, y, -5.1), (x, y, -4.55), [(0, 0.86), (0.15, 0.97), (0.85, 0.97), (1, 0.86)], 12)
            # the valve: low and toward the bars, clear of the strut behind it
            w = s * 3.75
            p.full("Hardware", (w, y, -3.8), (w, y, -3.4), [(0, 0.16), (1, 0.16)], 6)
            p.full("Accent", (w, y, -3.45), (w, y, -3.23), [(0, 0.3), (1, 0.3)], 10)
            pipe(p, "Hardware", [(w, y, -3.65), (s * 3.0, y * 0.4, -3.6), (s * 2.1, y * 0.3, -3.55)], 0.2, 5, 1)
        cage_foot(p, s)
    return b
