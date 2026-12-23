"""Warlord hover pad, "Banner Wind". A black lacquered war drum with six war banners hanging from L frames around it, and under it a
rotor whose six blades are lances with their banner cloth stretched behind them. A paper lantern hangs in the middle. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#b3123f",
    Secondary="#241c28",
    Accent="#d19a24",
    Hardware="#151217",
    Detail="#c6ccd4",
    Red="#8c0c30",
    Ivory="#efe3cb",
)
MESHES = {
    "Detail.Fan": [("fan", None)],
    "Primary.HaloA": [("banners", ("Primary", "Red", "Accent", "Ivory", "Hardware", "Secondary", "Detail"))],
    "Glow.HaloB": [("banners", ("Glow",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary", "Hardware", "Detail", "Ivory", "Primary", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff4fa0"
PLAIN = 9000
BANNER_R = 10.3
HALF = 2.45
COUNT = 4


def fire(point, _facing):
    """The lantern burns pale in its middle; the hems are white-pink at the cloth and deep crimson at the tips."""
    if point.xy.length < 3:
        return lit(GLOW, lambda at: (((0.75, 0.05, 0.3), (1.0, 0.32, 0.62), (1.0, 0.72, 0.82)), 1 - abs(at.z + 2.9) / 1.1))(point, _facing)
    return lit(GLOW, lambda at: (((0.45, 0.0, 0.08), (0.95, 0.04, 0.3), (1.0, 0.4, 0.6)), (at.z + 3.8) / 1.5))(point, _facing)


SHADES = {"Glow": fire}


def around(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def disc(q, ch, prof, sides=40, at=(0, 0)):
    z0, z1 = prof[0][0], prof[-1][0]
    q.turned(ch, (at[0], at[1], z0), (at[0], at[1], z1), [((z - z0) / (z1 - z0), r) for z, r in prof], sides)


def band(q, ch, z0, z1, r0, r1, sides=48, c=0.1):
    q.turned(ch, (0, 0, z0), (0, 0, z1), ring(r0, r1, z1 - z0, c), sides)


def cloth(q, ch, point, normal, thick, nu, nv):
    """A sheet of cloth: `point(u, v)` over 0..1 and its normal there, `thick` studs through."""
    rings = []
    for i in range(nu + 1):
        u = i / nu
        side = []
        for s in (1, -1):
            run = [point(u, j / nv) + normal(u, j / nv) * s * thick / 2 for j in range(nv + 1)]
            side.append(run if s > 0 else run[::-1])
        rings.append([tuple(p) for p in side[0] + side[1]])
    q.loft(ch, FLAT, rings)


def banner(q, glow, i):
    """One nobori: a pole and a crossbar, cloth on loops that billows a little, a gold crest, a torn hem that burns."""
    a = TAU * (i + 0.5) / COUNT
    e, t = around(a, 1), around(a + math.pi / 2, 1)
    up = Vector(Z)
    top, hem = 2.55, -2.3
    at = lambda x, z, out=0.0: e * (BANNER_R + out) + t * x + up * z

    def billow(x, z):
        low = (top - z) / (top - hem)
        return 0.8 * low + 0.4 * math.sin(math.pi * low * 0.9) * math.cos(x / HALF * 1.3) + 0.2 * low * math.sin(x * 2.6 + i)

    def sheet(x0, x1, z0, z1, out=0.0, torn=False):
        def point(u, v):
            x = x0 + (x1 - x0) * u
            low = z1
            if torn:
                low = z1 + (0.1, -0.95, -0.1, -0.7, 0.2, -1.0, -0.15, -0.8, 0.1)[round(u * 8)]
            z = z0 + (low - z0) * v
            return at(x, z, billow(x, z) + out)

        return point

    cloth(q, "Primary", sheet(-HALF, HALF, top, hem, torn=True), lambda u, v: e, 0.22, 8, 7)
    for side in (1, -1):  # dressed on both faces, the inner one shows from below
        for x0, x1 in ((-HALF + 0.12, -HALF + 0.5), (HALF - 0.5, HALF - 0.12)):
            cloth(q, "Accent", sheet(x0, x1, top, hem + 0.1, side * 0.16), lambda u, v: e, 0.1, 1, 8)
        cloth(q, "Ivory", sheet(-HALF + 0.5, HALF - 0.5, -1.15, -1.6, side * 0.16), lambda u, v: e, 0.1, 6, 1)
        cloth(q, "Hardware", sheet(-HALF + 0.5, HALF - 0.5, -1.75, -2.0, side * 0.16), lambda u, v: e, 0.1, 6, 1)
        # the crest: a gold ring around three flames that chase each other
        mid = 0.6
        f = face(at(0, mid, billow(0, mid) + side * 0.24), t * side, Z, e * side)
        q.band("Accent", f, poly(16, 1.32), 0.0, 0.26, 0.0, 0.14)
        for k in range(3):
            turn = TAU * k / 3 + math.pi / 2
            flame = [(0.05, -0.02), (0.55, 0.12), (0.92, 0.55), (0.45, 0.45), (0.12, 0.6), (-0.22, 0.34)]
            c, s = math.cos(turn), math.sin(turn)
            q.slab("Ivory", f, [(x * c - y * s, x * s + y * c) for x, y in flame], 0.16, 0.03)
    # crossbar, pole down one side, the loops that hold the cloth, brass knobs
    pipe(q, "Hardware", [at(-HALF - 0.45, top + 0.22), at(HALF + 0.3, top + 0.22)], 0.2, 8, 1)
    pipe(q, "Secondary", [at(-HALF - 0.28, 3.3), at(-HALF - 0.28, -2.9)], 0.24, 10, 1)
    for x in (-1.8, -0.6, 0.6, 1.8):
        spun(q, "Ivory", at(x - 0.2, top + 0.2), at(x + 0.2, top + 0.2), [(0, 0.32), (0.5, 0.36), (1, 0.32)], 10)
    for z in (1.6, 0.2, -1.2):
        spun(q, "Ivory", at(-HALF - 0.28, z - 0.18), at(-HALF - 0.28, z + 0.18), [(0, 0.34), (0.5, 0.39), (1, 0.34)], 10)
    for x, z, d in ((HALF + 0.3, top + 0.22, t), (-HALF - 0.45, top + 0.22, -t), (-HALF - 0.28, -2.9, -up), (-HALF - 0.28, 3.3, up)):
        spun(q, "Accent", at(x, z) - d * 0.05, at(x, z) + d * 0.55, [(0, 0.3), (0.3, 0.42), (0.75, 0.26), (1, 0.06)], 10)
    # a red horsehair tassel under the pole
    for k in range(5):
        off = e * 0.18 * math.cos(TAU * k / 5) + t * 0.18 * math.sin(TAU * k / 5)
        pipe(q, "Red", [at(-HALF - 0.28, -3.1), at(-HALF - 0.28, -3.5) + off, at(-HALF - 0.28, -3.85) + off * 1.6], 0.09, 5, 2)
    # the fire that eats the hem: flat tongues that start on the cloth and lick down
    for k in range(5):
        x = -HALF + 0.4 + k * (2 * HALF - 0.8) / 4
        high = (0.7, 1.35, 0.85, 1.55, 0.75, 1.2, 0.9)[(k * 3 + i) % 7]
        lean = 0.22
        out = billow(x, hem) + 0.02 + 0.08 * (k % 2)
        path = [at(x, hem + 0.2, out), at(x + lean, hem - high * 0.4, out + 0.05), at(x + lean * 0.3, hem - high * 0.75, out + 0.1), at(x + lean * 1.2, hem - high, out + 0.12)]
        path = curve(path, 2)
        wide = [0.56 * math.sin(math.pi * (0.28 + 0.72 * n / (len(path) - 1))) + 0.04 for n in range(len(path))]
        glow.bent("Glow", path, wide, 0.22, t, 0.07)


def build():
    b = Remake("WarlordHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    p.bevel = 0.05

    # the mount on the drum
    p.slab("Secondary", Matrix.Translation((0, 0, 3.3)), poly(8, 3.4, math.pi / 8), 0.6, 0.18)
    boltring(p, (0, 0, 3.9), X, Y, 2.6, 8, 0.24, 0.0, "Accent")
    # the war drum: a black barrel, red heads, gold hoops and two rows of big tacks, carrying rings
    disc(p, "Secondary", [(0.1, 4.2), (0.7, 4.85), (1.7, 5.15), (2.7, 4.85), (3.3, 4.2)], 48)
    for z, r in ((0.15, 4.45), (3.1, 4.55)):
        band(p, "Accent", z - 0.25, z + 0.25, r - 0.6, r + 0.15, 48)
    for z, r in ((0.65, 4.86), (2.75, 4.86)):
        for k in range(30):
            u = around(TAU * k / 30, 1)
            at = u * r + Vector((0, 0, z))
            spun(p, "Accent", at - u * 0.1, at + u * 0.24, [(0, 0.24), (0.6, 0.2), (1, 0.05)], 8)
    for i in range(COUNT):
        a = TAU * (i + 0.5) / COUNT
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        # a red lacquer crest plate, and the arm that carries the banner
        f = face(around(a, 5.12, 1.7), t, Z, e)
        p.slab("Primary", f, poly(6, 1.0, math.pi / 6), 0.25, 0.07)
        p.band("Accent", f, poly(6, 1.05, math.pi / 6), 0.0, 0.2, 0.2, 0.14)
        jewel = around(a, 5.3, 1.7)
        spun(b.node(f"eye{i}", soft=0), "Glow", jewel, jewel + e * 0.3, [(0, 0.34), (0.6, 0.26), (1, 0.08)], 10)
        side = t * -(HALF + 0.28)
        pipe(p, "Secondary", [around(a, 3.6, 3.15), e * BANNER_R + side + Vector((0, 0, 2.95))], 0.3, 8, 1)
        pipe(p, "Hardware", [around(a, 4.9, 0.6), e * 8.3 + side * 0.78 + Vector((0, 0, 2.85))], 0.17, 6, 1)
        spun(p, "Accent", e * BANNER_R + side + Vector((0, 0, 2.6)), e * BANNER_R + side + Vector((0, 0, 3.2)), ring(0.18, 0.48, 0.6, 0.08), 12)
        # a rope laced from hoop to hoop between the arms
        for k in range(3):
            a0, a1, a2 = (a + TAU / COUNT * (k + h / 2) / 3 for h in (0, 1, 2))
            pipe(p, "Ivory", [around(a0, 4.75, 3.0), around(a1, 5.3, 0.5), around(a2, 4.75, 3.0)], 0.13, 6, 1)

    # the banners
    hung = b.node("banners", soft=0.03)
    flames = hung
    for i in range(COUNT):
        banner(hung, flames, i)

    # the axle, down through the rotor to the lantern
    disc(p, "Hardware", [(0.2, 2.0), (-0.3, 1.5), (-1.9, 0.6), (-2.1, 0.55)], 24)
    # the paper lantern: gold caps, black hoops around the light
    core = b.node("core", soft=0)
    disc(core, "Glow", [(-2.15, 0.7), (-2.4, 1.2), (-2.9, 1.38), (-3.4, 1.2), (-3.65, 0.7)], 24)
    for z, r in ((-2.45, 1.26), (-2.9, 1.42), (-3.35, 1.26)):
        band(p, "Hardware", z - 0.06, z + 0.06, r - 0.14, r + 0.05, 24, 0.03)
    disc(p, "Accent", [(-1.95, 0.6), (-2.1, 1.05), (-2.25, 0.85)], 20)
    disc(p, "Accent", [(-3.55, 1.0), (-3.72, 1.15), (-3.8, 1.0)], 8)
    for k in range(3):
        turn = TAU * k / 3
        c, s = math.cos(turn), math.sin(turn)
        flame = [(0.05, -0.02), (0.55, 0.12), (0.92, 0.55), (0.45, 0.45), (0.12, 0.6), (-0.22, 0.34)]
        p.slab("Hardware", face((0, 0, -3.82), X, Y, (0, 0, -1)), [(x * c - y * s, x * s + y * c) for x, y in flame], 0.14, 0.03)

    # the rotor: six lances, each with its banner cloth stretched out behind it at a pitch
    f = b.node("fan", soft=0.03)
    disc(f, "Accent", [(0.1, 2.0), (-0.2, 2.5), (-0.9, 2.5), (-1.4, 1.9), (-1.55, 1.2)], 32)
    boltring(f, (0, 0, -1.56), X, -Vector(Y), 1.55, 6, 0.2)
    for i in range(6):
        a = TAU * i / 6
        e, t = around(a, 1), around(a + math.pi / 2, 1)
        z = -0.55

        def point(u, v, a=a):
            r = 2.3 + 5.2 * u
            chord = 2.0 + 2.0 * u
            if round(u * 8) % 2 and v == 1:  # the torn trailing edge
                chord -= 0.5
            turn = a - v * chord / r
            return around(turn, r, -0.55 - v * chord * 0.48 - 0.18 * math.sin(math.pi * v))

        def normal(u, v, a=a):
            return (Vector(Z) * 0.9 - around(a + math.pi / 2, 0.43)).normalized()

        cloth(f, "Primary" if i % 2 else "Ivory", point, normal, 0.2, 8, 4)
        for v0, v1 in ((0.45, 0.68),):
            for s in (1, -1):
                cloth(
                    f,
                    "Accent" if i % 2 else "Red",
                    lambda u, v, s=s: point(u, v0 + (v1 - v0) * v) + normal(u, v) * s * 0.14,
                    normal,
                    0.08,
                    8,
                    1,
                )
        # the lance: black shaft, gold ferrules, a broad steel head, two gold clamps for the cloth
        pipe(f, "Hardware", [e * 2.0 + Vector((0, 0, z)), e * 7.6 + Vector((0, 0, z))], 0.27, 10, 1)
        for r in (2.7, 4.9, 7.1):
            spun(f, "Accent", e * (r - 0.22) + Vector((0, 0, z)), e * (r + 0.22) + Vector((0, 0, z)), ring(0.2, 0.46, 0.44, 0.07), 12)
        head = [(0, 0), (0.45, 0.5), (0.18, 0.75), (0, 1.75), (-0.18, 0.75), (-0.45, 0.5)]
        f.slab("Detail", frame(e * 7.55 + Vector((0, 0, z - 0.1)), t, e), head, 0.22, 0.08)
    b.shine = dict(
        Primary=(0.1, 0.6),
        Secondary=(0.55, 0.24),
        Accent=(0.95, 0.3),
        Detail=(0.9, 0.22),
        Hardware=(0.6, 0.4),
        Red=(0.1, 0.6),
        Ivory=(0.05, 0.65),
    )
    b.spots = dict(banner=BANNER_R)
    return b
