"""Extinction wheel, "Comet Wheel". The hub is a comet's two-lobed nucleus, its tail winds out from it in three streams and
around the wheel as the tread, and black heat tiles float over it. The axle is x, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import flicker, lit

GRADE = "Extinction"
PAINTS = dict(
    Primary="#ff7a14",
    Accent="#c0241c",
    Hardware="#1c1a22",
    Detail="#c6bfc0",
    Gold="#ffc02e",
    Ivory="#f4ead6",
    Rock="#6a5a66",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Gold"))],
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail", "Rock", "Ivory"))],
}
GLOW = "#ffffff"
PLAIN = 9000

WHITE, YELLOW, ORANGE, DEEP = (1.0, 0.97, 0.85), (1.0, 0.72, 0.12), (1.0, 0.3, 0.02), (0.55, 0.02, 0.02)


def tail_look(at):
    """White at the comet, then yellow, orange and dark red outward, in streaks that wind with the tail. A thin blue ion tail
    lies between the streams, further in."""
    r = math.hypot(at.y, at.z)
    a = math.atan2(at.z, at.y)
    streak = flicker((math.cos((a - r * 0.42) * 3) * 2, math.sin((a - r * 0.42) * 3) * 2, r * 0.25), 1.0) - 0.5
    if r < 3.6:
        return (ORANGE, YELLOW, WHITE), flicker(at, 0.8)
    if at.x and abs(at.x) < 2.75:  # the ion tail
        return ((0.02, 0.05, 0.4), (0.02, 0.25, 1.0), (0.2, 0.8, 1.0)), 1 - (r - 3.5) / 6 + streak
    return (DEEP, ORANGE, YELLOW, WHITE), 1.08 - (r - 3) / 8.2 + streak * 0.7


SHADES = {"Glow": lit(GLOW, tail_look)}


def W(a, r, x=0):
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72, a0=0.0, a1=None):
    if a1 is None:
        q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)
    else:
        q.loft(ch, FLAT, [[tuple(W(a0 + (a1 - a0) * i / n, r, x)) for x, r in prof] for i in range(n + 1)])


def on_side(a, r, x, s):
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def on_tread(a, r, x=0):
    return face(W(a, r, x), Vector((1, 0, 0)), W(a + math.pi / 2, 1), W(a, 1))


def stream(q, ch, x, a0, r0, a1, r1, wide, thick, n=16):
    """One stream of the tail on a side face: a tapering ribbon that winds outward from the comet."""
    s = 1 if x > 0 else -1
    rings = []
    for i in range(n + 1):
        t = i / n
        a = a0 + (a1 - a0) * t
        r = r0 + (r1 - r0) * math.sin(t * math.pi / 2)
        w = wide * (0.45 + math.sin(math.pi * min(t * 0.8 + 0.1, 1))) * (1 - 0.75 * t**3)
        d = thick * (1 - 0.6 * t)
        rings.append([tuple(W(a, r + u * w, x + s * v * d)) for u, v in ((-0.5, 0), (-0.28, 1), (0.28, 1), (0.5, 0))])
    q.loft(ch, FLAT, rings)


def heads(w, glow):
    for s in (1, -1):
        for k in range(3):
            a = TAU * k / 3 + 0.3
            # red under orange under light: each stream is layered, and curls the same way on both faces
            stream(w, "Accent", s * 1.7, a, 2.6, a + 2.5, 8.9, 3.1, 0.55)
            stream(w, "Primary", s * 2.2, a + 0.06, 2.7, a + 2.2, 8.6, 2.1, 0.55)
            stream(glow, "Glow", s * 2.72, a + 0.1, 2.7, a + 1.9, 8.2, 1.15, 0.4)
            # the blue ion tail, straight out between two streams
            stream(glow, "Glow", s * 1.9, a + 1.45, 3.2, a + 1.85, 8.5, 1.05, 0.45, 8)
            # sparks of rock that the stream carries along
            for j, (t, r) in enumerate(((0.75, 5.2), (1.35, 6.9), (2.0, 7.9))):
                c = W(a + t, r - 1.55 + 0.3 * j, s * 2.5)
                w.boulder("Rock", c, (0.55 - 0.08 * j,) * 3)


def nucleus(w, glow):
    """The comet: two lobes with a neck, like the real ones, in an iron cradle. Light breaks out of its cracks and jets."""
    d = random.Random(11)
    for s in (1, -1):
        spun(glow, "Glow", (s * 2.0, 0, 0), (s * 3.8, 0, 0), [(0, 2.9), (0.5, 2.75), (0.8, 1.9), (1, 0.4)], 24)
        for y, z, size, x in ((-1.15, -0.85, 3.0, 2.8), (1.3, 1.05, 2.3, 2.9)):
            w.boulder("Rock", Vector((s * x, s * y, z)), (size * 0.5, size, size * 0.92))
        for i in range(6):
            a = TAU * i / 6 + 0.2
            pts = [W(a + 0.2 * k * (-1) ** k, 0.55 + k * 0.65, s * (4.55 - 0.13 * k * k)) for k in range(4)]
            pipe(glow, "Glow", pts, lambda t: 0.34 * (1 - t) + 0.08, 5, 2)
        for i in range(12):
            a = TAU * i / 12 + d.uniform(-0.15, 0.15)
            w.boulder("Rock", W(a, d.uniform(1.7, 2.5), s * d.uniform(3.3, 3.6)), (d.uniform(0.35, 0.6),) * 3)
        # the iron cradle that holds it
        lathe(w, "Hardware", [(s * 2.3, 3.0), (s * 3.2, 3.1), (s * 3.35, 3.5), (s * 2.9, 3.8), (s * 2.3, 3.75)], 40)
        for i in range(6):
            a = TAU * i / 6
            w.horn("Hardware", [W(a, 3.6, s * 3.0), W(a, 3.5, s * 4.0), W(a + 0.05, 2.8, s * 4.5)], [0.42, 0.36, 0.16], 6)
            w.bolt(on_side(a + TAU / 12, 3.4, s * 3.33, s), 0, 0, 0, 0.22)


def rim(w, glow):
    lathe(w, "Hardware", [(-2.6, 8.6), (-2.9, 9.2), (-2.6, 10.1), (2.6, 10.1), (2.9, 9.2), (2.6, 8.6), (1.8, 8.3), (-1.8, 8.3)], 64)
    for s in (1, -1):
        lathe(w, "Detail", [(s * 2.7, 8.55), (s * 3.15, 8.7), (s * 3.15, 9.15), (s * 2.7, 9.3)], 64)
        for i in range(24):
            w.rivet(on_side(TAU * i / 24, 8.93, s * 3.12, s), 0, 0, 0, 0.17)
        # the tread's glowing shoulder
        lathe(glow, "Glow", [(s * 2.75, 9.55), (s * 3.2, 9.65), (s * 3.15, 10.1), (s * 2.7, 10.3)], 64)
        for i in range(16):  # iron claws across the shoulder, so that the turning shows
            a = TAU * i / 16
            w.horn("Hardware", [W(a, 8.7, s * 3.2), W(a + 0.05, 9.8, s * 3.45), W(a + 0.11, 10.7, s * 2.7)], [0.38, 0.42, 0.25], 6, 0.6)
    # the tail wound around the wheel: swept blades of flame, long and short, all leaning the same way
    for i in range(20):
        a = TAU * i / 20
        for x, ch, lag, length, big in (
            (0.0, "Gold", 0.0, 0.5, 0.95),
            (-1.35, "Primary", 0.09, 0.44, 0.85),
            (1.35, "Primary", 0.09, 0.44, 0.85),
            (-2.4, "Accent", 0.2, 0.34, 0.6),
            (2.4, "Accent", 0.2, 0.34, 0.6),
        ):
            b0 = a + lag
            w.horn(
                ch,
                [W(b0, 10.45, x), W(b0 + length * 0.25, 10.85, x), W(b0 + length * 0.65, 10.7, x), W(b0 + length, 10.3, x)],
                [big * 0.6, big * 0.75, big * 0.45, 0.08], 6, 0.8, (1, 0, 0),
            )  # fmt: skip
    lathe(glow, "Glow", [(-2.2, 10.0), (-2.2, 10.4), (2.2, 10.4), (2.2, 10.0)], 64)


def tiles(w):
    """Six-sided black heat tiles that float over the tail, each with its orange edge and painted number."""
    six = [(math.cos(TAU * i / 6), math.sin(TAU * i / 6)) for i in range(6)]

    def tile(f, r):
        w.slab("Primary", f, [(x * r * 1.14, y * r * 1.14) for x, y in six], 0.16, 0.04)
        w.slab("Hardware", f @ Matrix.Translation((0, 0, 0.12)), [(x * r, y * r) for x, y in six], 0.34, 0.1)
        for k, long in enumerate((0.75, 0.45)):
            w.slab("Ivory", f @ Matrix.Translation((-r * 0.4, r * (0.18 - 0.36 * k), 0.44)), box(0, -0.08, r * long, 0.08), 0.07, 0.02)

    for i in range(5):  # over the tread, in pairs with a gap between them
        for e in (-0.11, 0.11):
            a = TAU * i / 5 + 0.55 + e
            tile(on_tread(a, 11.35, 0.55 if e > 0 else -0.55), 1.22)
    for s in (1, -1):
        for i in range(5):
            a = TAU * i / 5 + 0.55 + math.pi / 5
            tile(on_side(a, 8.3, s * 4.25, s), 1.35)
            tile(on_side(a + 0.29, 8.9, s * 4.05, s), 0.7)


def fork(p):
    """The still arm: two black struts with heat-stained collars and a red heat shield on a plate."""
    spun(p, "Detail", (-4.72, 0, 0), (-1.5, 0, 0), [(0, 0.8), (0.1, 1.1), (0.25, 1.1), (0.27, 0.8), (1, 0.8)], 20)
    spun(p, "Hardware", (-4.72, 0, 0), (-4.2, 0, 0), [(0, 1.6), (0.3, 2.1), (0.8, 2.1), (1, 1.7)], 8)
    boltring(p, Vector((-4.72, 0, 0)), (0, -1, 0), (0, 0, 1), 1.55, 8, 0.2)
    for y in (-1.5, 1.5):
        pipe(p, "Hardware", [(-4.15, y * 0.7, 0.8), (-4.2, y, 4), (-4.15, y * 1.25, 9), (-3.4, y * 1.2, 11.3)], 0.55, 10, 4)
        for k, ch in enumerate(("Accent", "Primary", "Gold")):
            z = 3.0 + k * 0.55
            spun(p, ch, (-4.18, y * (0.9 + 0.03 * k), z), (-4.18, y * (0.92 + 0.03 * k), z + 0.45), [(0, 0.66), (0.5, 0.8), (1, 0.66)], 14)
    p.slab(
        "Accent",
        face((-4.7, 0, 7.6), (0, -1, 0), (0, 0, 1), (-1, 0, 0)),
        [(-2.2, -1.5), (0, -2.3), (2.2, -1.5), (1.9, 1.9), (-1.9, 1.9)],
        0.28,
        0.1,
    )
    for y, z in ((-1.5, 8.9), (1.5, 8.9), (0, 5.9)):
        p.bolt(face((-4.72, y, z), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 0, 0, 0, 0.24)
    p.slab("Hardware", frame((0, 0, 11.35), X, Y), box(-4.9, -3.4, 2.4, 3.4, 0.9), 0.65, 0.12)
    for x in (-3.9, 1.4):
        for y in (-2.55, 2.55):
            p.bolt(frame((x, y, 11.35), X, -Vector(Y)), 0, 0, 0, 0.3)


def build():
    b = Remake("ExtinctionWheel", (10, 24, 24), PAINTS, MESHES)
    b.round = (1, 2)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    glow = b.node("light", (0, 0, 0), None, 0)
    rim(w, glow)
    heads(w, glow)
    nucleus(w, glow)
    tiles(w)
    fork(b.main)
    b.shine = dict(
        Primary=(0.5, 0.34), Accent=(0.45, 0.36), Hardware=(0.3, 0.5), Detail=(0.85, 0.32), Gold=(0.75, 0.25),
        Ivory=(0, 0.6), Rock=(0.1, 0.75),
    )  # fmt: skip
    return b
