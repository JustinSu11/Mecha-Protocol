"""Wall Hopper: a fat old siege pipe in thick iron hoops, held in two slab cheeks with a toothed tilting arc on each side.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from kit.mortar import pipe as lean
from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK  # noqa: F401
from parts.SiegeLauncher import E, V, pin, plate, ram, ring, rivet, rod, scar

GRADE = "Siege"
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9500

TUBE = lean("Quick fuse")  # the pipe drawn flat: mouth at y = 0, z to the back of the mortar


def T(x, y, z):
    return TUBE @ V(x, y, z)


def disc(k, ch, prof, sides=16, turn=None, x=0.0, y=0.0):
    """Something round and upright, from (z, r) points."""
    turn = math.pi / sides if turn is None else turn
    k.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides + turn) * r, y + math.sin(TAU * i / sides + turn) * r, z) for i in range(sides)] for z, r in prof])


def block(k, ch, z0, z1, r0, r1, a0, a1, c=0.14):
    """A faceted block of a ring around the upright axis."""
    k.loft(ch, FLAT, [[(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((r0, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0, z1))] for a in (a0, a1)])


def side(k, ch, s, x, outline, depth, c=0.2):
    """A slab that stands along y. The outline is (y, z) and it grows away from the middle, from |x|."""
    pts = [(a * s, b) for a, b in outline]
    k.slab(ch, frame((s * x, 0, 0), (0, s, 0), (0, 0, 1)), pts if s > 0 else pts[::-1], depth, c)


def foot(k):
    """The round foot: a black sole, two stepped slab decks, keyed blocks around the rim, huge rivets, ribs below."""
    disc(k, "Hardware", [(-9.65, 6.4), (-9.35, 6.9), (-8.9, 6.9)], 16)
    disc(k, "Primary", [(-9.4, 7.3), (-9.2, 7.5), (-8.65, 7.5), (-8.45, 7.2)], 16)
    disc(k, "Hardware", [(-8.55, 6.3), (-8.25, 6.3)], 16)
    disc(k, "Secondary", [(-8.35, 6.6), (-8.0, 6.6), (-7.8, 6.25)], 16)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        block(k, "Secondary", -9.55, -8.5, 6.9, 7.68, a - 0.2, a + 0.2)
        n = V(math.cos(a), math.sin(a), 0)
        rivet(k, n * 7.55 + V(0, 0, -9.02), n, 0.36)
        rivet(k, n * 6.9 + V(0, 0, -8.5), (0, 0, 1), 0.4, "Accent")
        b = TAU * i / 8
        block(k, "Accent", -9.2, -8.82, 7.0, 7.62, b - 0.14, b + 0.14, 0.06)
    # the underside: ribs, a hub, four bolted pads
    L, w = 6.0, 0.6
    plus = [(w, w), (w, L), (-w, L), (-w, w), (-L, w), (-L, -w), (-w, -w), (-w, -L), (w, -L), (w, -w), (L, -w), (L, w)]
    k.loft("Secondary", FLAT, [[tuple(Matrix.Rotation(0.4, 4, "Z") @ V(x, y, z)) for x, y in plus] for z in (-9.8, -9.45)])
    disc(k, "Primary", [(-10.0, 1.5), (-9.6, 1.8)], 8, 0.4)
    for i in range(4):
        a = TAU * i / 4 + 0.4 + math.pi / 4
        x, y = math.cos(a) * 4.1, math.sin(a) * 4.1
        disc(k, "Primary", [(-9.9, 1.2), (-9.55, 1.5)], 8, 0, x, y)
        disc(k, "Detail", [(-10.0, 0.45), (-9.8, 0.55)], 6, 0, x, y)


def web(k, ch, y0, y1, r0, deg, h0, h1, w=0.7):
    """A buttress rib on the flat pipe: from y0 to y1, standing h0 and h1 high on the radius r0."""
    n = E(deg)
    t = n.cross(Vector(Y))
    k.loft(ch, FLAT, [[tuple(n * r + Vector((0, y, 0)) + t * d) for y, r in ((y0, r0), (y1, r0), (y1, r0 + h1), (y0, r0 + h0))] for d in (-w / 2, w / 2)])


def collar(k, a, b, r):
    """A clamp band half way up the bright rod of a shock absorber."""
    d = Vector(b) - Vector(a)
    pin(k, "Hardware", Vector(a) + d * 0.71, Vector(a) + d * 0.8, r * 0.8, 6, 0.08)


def mouth(k, ro=3.9, sides=12, ch="Secondary", deep=6.0):
    """The stepped mouth with keyed blocks and a deep black bore. In the flat pipe."""
    hole = 2.65
    ring(k, "Primary", -2.5, -1.85, ro - 0.3, hole, sides, 0.14)
    ring(k, "Hardware", -1.95, -1.6, ro - 0.55, hole, sides, 0.06)
    ring(k, ch, -1.7, -0.3, ro, hole, sides, 0.3)
    ring(k, "Primary", -0.4, 0.0, ro - 0.35, hole, sides, 0.12)
    ring(k, "Accent", -0.1, 0.18, 3.05, 2.6, sides, 0.06)
    ring(k, "Hardware", -deep, -0.08, 2.7, 2.48, 14, 0.04)
    rod(k, "Hardware", (0, -deep - 0.3, 0), (0, -deep + 0.1, 0), [(0, 2.68), (1, 2.68)], 14)
    rod(k, "Detail", (0, -deep + 0.1, 0), (0, -deep + 1.4, 0), [(0, 1.5), (0.5, 1.2), (1, 0.45)], 10)


def build():
    b = Remake("SiegeMortar", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)
    foot(k)
    with k.placed(TUBE):
        mouth(k)
        for i in range(8):
            n = E(45 * i + 15)
            rivet(k, n * 3.25 + V(0, -0.02, 0), (0, 1, 0), 0.26)
        for d in (45, 135, 225, 315):
            n = E(d)
            plate(k, "Primary", n * 3.68 + V(0, -1.0, 0), Y, n.cross(Vector(Y)), n,
                  [(-0.75, -0.7), (-0.25, -0.42), (0.25, -0.42), (0.75, -0.7), (0.75, 0.7), (0.25, 0.42), (-0.25, 0.42), (-0.75, 0.7)], 0.45, 0.08)
            rivet(k, n * 4.1 + V(0, -1.0, 0), n, 0.3, "Detail")
        # the pipe: a dark core with staves, and thick hoops
        ring(k, "Hardware", -6.3, -2.3, 3.0, 2.6, 12, 0.08)
        rod(k, "Hardware", (0, -14.2, 0), (0, -6.0, 0), [(0, 3.0), (1, 3.0)], 12)
        for y0, y1 in ((-5.0, -2.55), (-8.3, -6.0), (-10.7, -9.3), (-13.4, -12.0)):
            for i in range(8):
                d = 45 * i + 22.5 if y0 < -9 else 45 * i
                n = E(d)
                t = n.cross(Vector(Y))
                plate(k, "Secondary" if i % 2 else "Primary", n * 2.8 + V(0, (y0 + y1) / 2, 0), Y, t, n,
                      box(-(y1 - y0) / 2 - 0.05, -1.05, (y1 - y0) / 2 + 0.05, 1.05, 0.18), 0.55, 0.14)
                if y1 - y0 > 2 and i % 2 == 0:
                    rivet(k, n * 3.32 + V(0, (y0 + y1) / 2, 0), n, 0.34)
        for y, w, r, ch in ((-5.55, 1.15, 3.8, "Secondary"), (-8.8, 1.15, 3.9, "Secondary"), (-11.35, 1.4, 4.0, "Primary"), (-13.95, 1.3, 4.2, "Secondary")):
            ring(k, ch, y - w / 2, y + w / 2, r, 2.9, 12, 0.24)
            ring(k, "Accent", y + w / 2 - 0.05, y + w / 2 + 0.28, r - 0.3, 2.9, 12, 0.06)
            for i in range(12):
                if i % 3 != 1:
                    n = E(30 * i)
                    rivet(k, n * (r * math.cos(math.pi / 12) - 0.03) + V(0, y, 0), n, 0.38)
        for d in (90, 270, 210, 330):
            web(k, "Primary", -5.0, -2.45, 3.0, d, 0.45, 0.72)
        # the breech: stepped caps and a lifting knob
        ring(k, "Primary", -15.0, -14.5, 3.5, 1.0, 12, 0.18)
        ring(k, "Hardware", -15.3, -14.95, 2.6, 1.0, 12, 0.06)
        ring(k, "Secondary", -15.75, -15.25, 2.4, 0.6, 12, 0.18)
        pin(k, "Detail", (0, -16.3, 0), (0, -15.6, 0), 1.0, 8)
        for i in range(4):
            rivet(k, E(90 * i + 45) * 2.95 + V(0, -14.95, 0), (0, -1, 0), 0.34)
        # the vent hatch on top of the breech end
        at = V(0, -9.9, 3.45)
        plate(k, "Secondary", at, Y, X, Z, box(-0.65, -0.9, 0.65, 0.9, 0.25), 0.4)
        pin(k, "Hardware", at + V(-0.9, 0, 0.5), at + V(0.9, 0, 0.5), 0.22, 6)

    # ---- the cradle: two thick cheeks of layered slabs, the trunnions and the toothed arcs
    P = T(0, -11.35, 0)  # the pivot
    for s in (-1, 1):
        out = [(-7.0, -8.0), (6.4, -8.0), (6.4, -6.4), (3.6, -5.4), (2.0, -0.9), (-2.2, -0.9), (-3.6, -4.6), (-7.0, -5.6)]
        side(k, "Primary", s, 4.4, out, 1.35, 0.25)
        side(k, "Hardware", s, 5.7, [(-6.0, -7.7), (5.4, -7.7), (2.0, -2.0), (-2.0, -2.0)], 0.3, 0.05)
        # keyed stiffeners on the dark web: up both slopes, with a bolted block at each foot
        for d in (-1, 1):
            lo, hi = (d * 5.6 - 0.3, -7.2), (d * 2.4 - 0.3, -2.6)
            beam = [(lo[0] - 0.55, lo[1]), (lo[0] + 0.55, lo[1]), (hi[0] + 0.55, hi[1]), (hi[0] - 0.55, hi[1])]
            side(k, "Secondary", s, 5.95, beam, 0.4, 0.1)
            for t in (0.2, 0.55):
                rivet(k, (s * 6.33, lo[0] + (hi[0] - lo[0]) * t, lo[1] + (hi[1] - lo[1]) * t), (s, 0, 0), 0.3)
            y = d * 2.6 - 0.3
            side(k, "Primary", s, 5.95, box(y - 0.9, -6.75, y + 0.9, -5.6, 0.3), 0.45, 0.1)
            rivet(k, (s * 6.38, y, -6.18), (s, 0, 0), 0.34, "Detail")
        side(k, "Secondary", s, 5.9, [(-6.6, -7.9), (6.0, -7.9), (6.0, -6.8), (-6.6, -6.8)], 0.6)
        side(k, "Accent", s, 6.45, [(-5.8, -7.5), (5.2, -7.5), (5.2, -7.2), (-5.8, -7.2)], 0.16, 0.04)
        for y in (-6.1, -2.0, 2.0, 5.5):
            rivet(k, (s * 6.5, y, -7.35), (s, 0, 0), 0.34, "Accent")
        # the cap of the trunnion, a slab with stepped shoulders
        side(k, "Secondary", s, 5.7, [(P.y - 2.4, P.z - 1.9), (P.y + 2.4, P.z - 1.9), (P.y + 2.4, P.z - 0.4), (P.y + 1.4, P.z + 1.3), (P.y - 1.4, P.z + 1.3), (P.y - 2.4, P.z - 0.4)], 0.7)
        pin(k, "Hardware", (s * 3.0, P.y, P.z), (s * 7.2, P.y, P.z), 1.85, 14)
        pin(k, "Detail", (s * 7.05, P.y, P.z), (s * 7.55, P.y, P.z), 1.45, 12)
        pin(k, "Accent", (s * 7.45, P.y, P.z), (s * 7.95, P.y, P.z), 0.7, 6)
        for i in range(6):
            t = TAU * i / 6
            rivet(k, (s * 7.55, P.y + math.cos(t) * 1.08, P.z + math.sin(t) * 1.08), (s, 0, 0), 0.24, "Secondary")
        # a keyed steel collar half way out on the trunnion drum, with oxblood bolts around it
        pin(k, "Secondary", (s * 5.0, P.y, P.z), (s * 6.05, P.y, P.z), 2.2, 14, 0.18)
        for i in range(8):
            t = TAU * (i + 0.5) / 8
            n = V(0, math.cos(t), math.sin(t))
            rivet(k, V(s * 5.52, P.y, P.z) + n * 2.15, n, 0.34)
        # the inner face of the cheek: two stepped buttress ribs, front and back, with rivets
        for foot_, head in ((3.0, 1.35), (-2.9, -1.6)):
            for x, half, z1, ch in ((3.95, 0.75, -1.5, "Secondary"), (3.7, 0.36, -2.3, "Primary")):
                z0 = -7.9
                lean_ = lambda z: foot_ + (head - foot_) * (z + 7.9) / 6.4
                side(k, ch, s, x, [(lean_(z0) - half, z0), (lean_(z0) + half, z0), (lean_(z1) + half, z1), (lean_(z1) - half, z1)], 0.5, 0.1)
            for z in (-5.2, -3.6):
                rivet(k, (s * 3.7, lean_(z), z), (-s, 0, 0), 0.34)
        # the toothed arc under the pivot, hung from it by two arms, and the pinion that drives it
        def A(deg, r):
            a = math.radians(deg)
            return (P.y + math.cos(a) * r, P.z + math.sin(a) * r)

        degs = [208 + i * 10 for i in range(13)]
        side(k, "Detail", s, 6.55, [A(d, 3.55) for d in degs] + [A(d, 2.75) for d in degs[::-1]], 0.6, 0.1)
        for d in degs[:-1]:
            side(k, "Detail", s, 6.62, [A(d + 2, 3.45), A(d + 3.2, 4.05), A(d + 6.8, 4.05), A(d + 8, 3.45)], 0.46, 0.05)
        for d in (222, 318):
            a, c = A(d, 1.3), A(d, 3.1)
            rod(k, "Primary", (s * 6.85, a[0], a[1]), (s * 6.85, c[0], c[1]), [(0, 0.45), (1, 0.45)], 6)
            rivet(k, (s * 7.15, c[0], c[1]), (s, 0, 0), 0.32, "Accent")
        g = A(270, 4.8)
        pin(k, "Hardware", (s * 5.6, g[0], g[1]), (s * 7.3, g[0], g[1]), 0.95, 10)
        for i in range(8):
            t = TAU * i / 8
            rod(k, "Detail", (s * 6.9, g[0], g[1]), (s * 6.9, g[0] + math.cos(t) * 1.3, g[1] + math.sin(t) * 1.3), [(0, 0.3), (1, 0.22)], 6)
        rivet(k, (s * 7.28, g[0], g[1]), (s, 0, 0), 0.5, "Accent")
        # buttress ribs that brace the cheek on the deck, front and back
        for y, to in ((5.2, 7.0), (-6.2, -7.7)):
            pts = [(s * 5.5, -8.1), (s * 7.0, -8.1), (s * 5.5, -5.9)]
            loop = [[(x, y + d, z) for x, z in (pts if s > 0 else pts[::-1])] for d in (-0.4, 0.4)]
            k.loft("Secondary", FLAT, loop)
        scar(k, (s * 5.76, 2.9, -5.3), (0, s, 0), (0, 0, 1), (s, 0, 0), 1.1, 0.8)

    # ---- between the cheeks: cross beams, the elevating shaft, two shock absorbers and the breech block
    for y, z in ((5.6, -7.3), (-6.2, -6.6)):
        k.slab("Primary", frame((-4.6, 0, 0), (0, 1, 0), (0, 0, 1)), box(y - 0.8, z - 0.75, y + 0.8, z + 0.75, 0.3), 9.2, 0.1)
        for x in (-2.9, 0, 2.9):
            k.slab("Secondary", frame((x - 0.55, 0, 0), (0, 1, 0), (0, 0, 1)), box(y - 1.0, z - 0.55, y + 1.0, z + 0.95, 0.25), 1.1, 0.1)
            rivet(k, (x, y, z + 0.92), (0, 0, 1), 0.34)
    g = (P.y, P.z - 4.8)
    pin(k, "Secondary", (-5.6, g[0], g[1]), (5.6, g[0], g[1]), 0.5, 8)
    for x in (-3.0, 0, 3.0):
        pin(k, "Hardware", (x - 0.45, g[0], g[1]), (x + 0.45, g[0], g[1]), 0.8, 8)
    for s in (-1, 1):
        top = T(s * 2.5, -6.0, -3.9)
        base = V(s * 2.5, 6.0, -7.6)
        ram(k, base, top, 0.8)
        collar(k, base, top, 0.8)
        pin(k, "Secondary", base + V(-0.9, 0, -0.45), base + V(0.9, 0, -0.45), 0.7, 8)
        lug0 = T(s * 2.5, -6.0, -2.3)
        rod(k, "Primary", lug0, top, [(0, 0.85), (1, 0.75)], 8)
    # the recoil block that the breech sits back on
    for i, (z0, z1, w, y0, y1, ch) in enumerate(((-8.0, -7.0, 3.6, -5.2, 1.2, "Secondary"), (-7.1, -6.0, 3.0, -4.6, 0.4, "Hardware"), (-6.1, -5.0, 2.6, -3.9, -0.2, "Primary"))):
        k.slab(ch, frame((-w, 0, 0), (0, 1, 0), (0, 0, 1)), box(y0, z0, y1, z1, 0.25), w * 2, 0.14)
        for s in (-1, 1):
            rivet(k, (s * w, y0 + 1.2, (z0 + z1) / 2), (s, 0, 0), 0.36)
    k.slab("Primary", frame((0, 3.3, -7.85), (1, 0, 0), (0, 1, 0)), box(-2.2, -1.3, 2.2, 1.3, 0.5), 0.45, 0.14)
    k.slab("Hardware", frame((0, 3.3, -7.45), (1, 0, 0), (0, 1, 0)), box(-1.4, -0.75, 1.4, 0.75, 0.25), 0.25, 0.08)
    for x in (-0.7, 0.0, 0.7):
        pin(k, "Detail", (x, 2.7, -7.15), (x, 3.9, -7.15), 0.22, 6, 0.06)
    for x in (-1.75, 1.75):
        for y in (2.5, 4.1):
            rivet(k, (x, y, -7.42), (0, 0, 1), 0.32)
    for s in (-1, 1):
        pipe(k, "Hardware", [(s * 2.0, 3.4, -7.6), (s * 3.6, 3.8, -7.0), (s * 3.3, 5.6, -6.9), (s * 2.5, 6.0, -6.6)], 0.34, 6, 2)
        pin(k, "Detail", (s * 3.5, 4.2, -7.0), (s * 3.45, 4.9, -6.95), 0.52, 8)
    for x in (-2.0, 2.0):
        rivet(k, (x, -5.15, -7.5), (0, -1, 0), 0.4)
    return b
