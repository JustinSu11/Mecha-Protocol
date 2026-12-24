"""Old Bones: three huge bone claws dig into the ground and hold a grooved, burning pipe, with shells leaning between them.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionMortar import MESHES, at, band, bore, core, deck, floating, leaning, made, polar, sleeve
from parts.WarlordMortar import bar, bearing, block, bolt, drum, horn, hose, ram

GRADE = "Extinction"
PAINTS = {
    "Primary": "#cdb98c",
    "Secondary": "#4a433d",
    "Ivory": "#e9dcb6",
    "Accent": "#a96f2e",
    "Hardware": "#19181c",
    "Detail": "#7b828b",
    "Void": "#060607",
}
COLORS = ("#cdb98c", "#4a433d", "#a96f2e", "#19181c", "#7b828b")
GLOW = "#ee9410"
PLAIN = 10500
V = Vector
STEPS = [(0.3, 0.07, 0.0), (0.65, 0.2, 0.0), (0.95, 0.42, 0.0), (1.0, 0.65, 0.03), (1.0, 0.9, 0.3)]


def fire(point):
    q = V(point)
    return STEPS, 0.58 + 0.55 * noise.noise(q * 0.55) + 0.4 * noise.noise(q * 1.3 + V((1.1, 6.3, 2.2)))


SHADES = {"Glow": lit(GLOW, fire)}


def pipe_(k, o):
    """The grooved pipe: seven iron rings with fire in the grooves, a bone mouth and a breech."""
    with leaning(k, o):
        bore(k, 2.7)
        core(k, -11.8, -2.6, 3.15)
        for i in range(6):
            y = -11.3 + i * 1.55
            band(k, "Secondary", y, y + 0.95, 2.95, 4.05 - i * 0.04, 14, 0.25)
            band(o, "Detail", y + 0.33, y + 0.6, 3.6, 4.17 - i * 0.04, 16, 0.07)
        # The mouth: an old bone ring on iron, with a bronze lip and tooth bolts.
        band(k, "Hardware", -2.5, -1.3, 2.9, 3.9, 14)
        tube(k, "Primary", [(-1.6, 2.95), (-1.6, 4.15), (-1.3, 4.45), (-0.45, 4.45), (-0.15, 4.15), (-0.15, 3.0)], 10)
        tube(k, "Accent", [(-0.3, 2.7), (-0.3, 3.45), (-0.1, 3.55), (0.05, 3.4), (0.05, 2.82), (-0.08, 2.7)], 16)
        for i in range(10):
            a = 36 * i + 18
            bolt(k, polar(a, 4.25, -0.9), polar(a, 1, 0), 0.32, "Accent")
            bolt(o, polar(a, 3.85, -0.18), (0, 1, 0), 0.24, "Hardware")
        # The breech.
        drum(k, "Hardware", (0, -13.3, 0), (0, -11.2, 0), 3.6, 14, 0.3)
        band(k, "Accent", -12.0, -11.3, 3.3, 4.0)
        drum(k, "Primary", (0, -14.2, 0), (0, -13.1, 0), 3.0, 10, 0.35)
        drum(k, "Accent", (0, -14.75, 0), (0, -14.1, 0), 1.75, 10, 0.2)
        drum(k, "Glow", (0, -15.05, 0), (0, -14.7, 0), 0.9, 8, 0.05)
        for i in range(8):
            a = 45 * i + 20
            bolt(o, polar(a, 2.35, -14.2), (0, -1, 0), 0.34, "Detail")
            bolt(k, polar(a, 3.6, -12.6), polar(a, 1, 0), 0.3, "Detail")
        # A spine down the back of the pipe.
        for i in range(5):
            y = -10.85 + i * 1.55
            drum(k, "Ivory", (0, y - 0.5, 4.2 - i * 0.03), (0, y + 0.5, 4.2 - i * 0.03), 0.65, 7, 0.15)
            horn(k, [V((0, y, 4.5)), V((0, y - 0.2, 5.35)), V((0, y - 0.95, 5.75))], [0.42, 0.05], "Ivory", 5, smooth=1)


def thick(t):
    """A claw is fat for a third of its way and then thins to a needle point."""
    return 1.55 if t < 0.35 else max(0.06, 1.55 * (1 - ((t - 0.35) / 0.65) ** 1.7))


TIP = 0.69  # the share of a claw's way where its dark tip begins


def claw(k, o, angle, points, spur):
    """A huge claw from its knuckle at the pipe down to the point that digs into the ground, with a small spur that rises."""
    a = math.radians(angle)
    out = V((math.cos(a), math.sin(a), 0))
    # The claw is one smooth curve: bare horn for two thirds of its way, then a tip of dark old horn.
    path = curve([V(p) for p in points], 4)
    last = len(path) - 1
    cut = round(TIP * last)
    pipe(k, "Primary", path[: cut + 1], lambda t: thick(t * cut / last), 8, 1)
    pipe(k, "Secondary", path[cut:], lambda t: thick((cut + t * (last - cut)) / last) + 0.02, 8, 1)

    def place(t):
        i = max(1, min(len(path) - 2, round(t * (len(path) - 1))))
        return path[i], (path[i + 1] - path[i - 1]).normalized()

    for t, wide in ((0.14, 0.5), (0.44, 0.3)):
        q, d = place(t)
        drum(k, "Accent", q - d * wide, q + d * wide, thick(t) + 0.26, 8, 0)
        way = d.cross(out).normalized()
        for s in (1, -1):
            bolt(o, q + way * s * (thick(t) + 0.18), way * s, 0.34, "Detail")
    for t, wide in ((0.29, 0.24), (TIP, 0.3)):
        q, d = place(t)
        drum(k, "Accent", q - d * wide, q + d * wide, thick(t) + 0.2, 8, 0)
    # Dark growth cracks across both flanks.
    for t, lean in ((0.215, 1), (0.365, -1), (0.56, 1)):
        q, d = place(t)
        n = (out - d * out.dot(d)).normalized()
        way = d.cross(n).normalized()
        for s in (1, -1):
            crack = []
            for turn, along in ((-62, 0.0), (-22, 0.55), (10, -0.1), (50, 0.4)):
                a = math.radians(turn)
                at_, tan = place(t + lean * along * 0.045)
                side = way * s * math.cos(a) + (out - tan * out.dot(tan)).normalized() * math.sin(a)
                crack.append(at_ + side * (thick(t + lean * along * 0.045) * 0.95))
            pipe(k, "Secondary", crack, lambda u: 0.3 - 0.1 * abs(2 * u - 1), 4, 1)
    # A dark ridge down its back, with thorns.
    ridge = []
    for i in range(9):
        t = 0.18 + 0.5 * i / 8
        q, d = place(t)
        n = (out - d * out.dot(d)).normalized()
        ridge.append(q + n * (thick(t) * 0.92))
    pipe(k, "Secondary", ridge, lambda t: 0.45 - 0.3 * t, 4, 1)
    for i in (1, 3, 6):
        t = 0.18 + 0.5 * i / 8
        q, d = place(t)
        n = (out - d * out.dot(d)).normalized()
        horn(o, [ridge[i], ridge[i] + n * 0.5 - d * 0.1, ridge[i] + n * 0.55 - d * 0.9], [0.4, 0.04], "Ivory", 4, smooth=1)
    horn(k, [V(p) for p in spur], [0.8, 0.06], "Ivory", 6, bands=(0.3,), band="Accent", smooth=2)


def claws(k, o):
    pivot = at(-10.0)
    for s, angle in ((1, 30), (-1, 150)):
        c, n = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        claw(k, o, angle, [(s * 5.5, pivot.y, pivot.z), (s * 6.2, 2.5, -1.5), (c * 7.0, n * 7.0, -4.6), (c * 6.95, n * 6.95, -7.4), (c * 5.9, n * 5.9, -9.95)], [(s * 5.6, pivot.y - 0.2, pivot.z + 0.6), (s * 5.8, 0.9, 1.4), (s * 4.9, 2.3, 3.0)])
        bearing(k, o, s, pivot.y, pivot.z, 2.15, 3.0, "Accent", "Ivory")
    sleeve(k, o, pivot, 3.5, 4.9, 2.15)
    claw(k, o, -90, [(0, -4.3, 2.2), (0, -6.6, 1.2), (0, -7.6, -2.8), (0, -7.5, -6.8), (0, -5.9, -9.95)], [(0, -5.9, 1.9), (0, -6.0, 3.6), (0, -4.6, 4.9)])
    # The back claw holds the pipe in a saddle.
    drum(k, "Hardware", (-2.3, -3.9, 2.0), (2.3, -3.9, 2.0), 0.95, 10, 0.2)
    for x in (-1.75, 1.75):
        drum(k, "Accent", (x - 0.4, -3.9, 2.0), (x + 0.4, -3.9, 2.0), 1.2, 8, 0.12)
    for s in (-1, 1):
        drum(k, "Ivory", (s * 2.15, -3.9, 2.0), (s * 2.65, -3.9, 2.0), 0.72, 8, 0.15)
        bolt(k, (s * 2.6, -3.9, 2.0), (s, 0, 0), 0.34, "Accent")
    bar(k, "Detail", (0, -3.9, 2.0), tuple(at(-8.2, 2.6)), 0.75, 8)


def ground(k, o):
    """A round floor of old iron with glowing cracks, and the ground that the claws broke up."""
    d = random.Random(5)
    drum(k, "Hardware", (0, 0, -9.8), (0, 0, -9.25), 5.7, 9, 0.15)
    drum(k, "Glow", (0, 0, -9.3), (0, 0, -8.95), 5.35, 9, 0.04)
    drum(k, "Hardware", (0, 0, -9.0), (0, 0, -8.6), 4.7, 9, 0.12)
    drum(k, "Primary", (0, 0, -10), (0, 0, -9.65), 2.3, 10, 0.06)
    for i in range(9):
        u = polar(40 * i + 20, 1, 0)
        u, w = V((u.x, u.z, 0)), V((-u.z, u.x, 0))
        k.loft("Detail", FLAT, [[tuple(u * r + w * e + V((0, 0, z))) for r, e in ((2.6, -0.35), (5.4, -0.65), (5.4, 0.65), (2.6, 0.35))] for z in (-9.98, -9.68)])
        # The rim: iron blocks with a bronze cap.
        u = polar(40 * i + 20, 1, 0)
        u = V((u.x, u.z, 0))
        w = V((-u.y, u.x, 0))
        for ch, r0, r1, half, z0, z1 in (("Secondary", 4.6, 6.0, 1.6, -9.5, -8.35), ("Accent", 4.9, 5.8, 0.75, -8.45, -8.05)):
            (o if ch == "Accent" else k).loft(ch, FLAT, [[tuple(u * r + w * e + V((0, 0, z))) for r, e in ((r0, -half * 0.85), (r1, -half), (r1, half), (r0, half * 0.85))] for z in (z0, z1)])
        bolt(o, u * 5.35 + V((0, 0, -8.05)), (0, 0, 1), 0.3, "Detail")
        bolt(k, u * 5.95 + V((0, 0, -8.9)), u, 0.3, "Accent")
    for angle in (30, 150, -90):
        for j, turn in enumerate((-12, 2, 13)):
            u = polar(angle + turn, 1, 0)
            u = V((u.x, u.z, 0))
            w = V((-u.y, u.x, 0))
            foot_ = u * (6.3 if j != 1 else 7.0)
            base = [foot_ + w * -0.6 + V((0, 0, -9.5)), foot_ + w * 0.6 + V((0, 0, -9.5)), foot_ + u * 0.55 + V((0, 0, -9.5)), foot_ - u * 0.55 + V((0, 0, -9.5))]
            tip = foot_ + u * 0.45 + V((0, 0, d.uniform(-7.7, -7.0)))
            order = (0, 2, 1, 3)
            k.loft("Secondary", FLAT, [[tuple(base[q]) for q in order], [tuple(base[q].lerp(tip, 0.88)) for q in order]])
    deck(k, o, -8.6, 4.3)


def shells(k, o):
    """Four finned shells that lean between the claws, each in a cup and a clamp."""
    for angle in (68, 112, -28, 208):
        u = polar(angle, 1, 0)
        u = V((u.x, u.z, 0))
        w = V((-u.y, u.x, 0))
        a, b = u * 5.3 + V((0, 0, -8.3)), u * 4.4 + V((0, 0, -2.2))

        def p(t, a=a, b=b):
            return a.lerp(b, t)

        drum(k, "Hardware", u * 5.32 + V((0, 0, -8.7)), p(0.08), 1.1, 10, 0)
        bar(k, "Detail", p(0.06), p(0.3), 0.55, 8)
        spun(k, "Secondary", p(0.26), p(0.62), [(0, 0.8), (0.25, 1.22), (1, 1.22)], 10)
        drum(k, "Accent", p(0.6), p(0.68), 1.34, 10, 0)
        spun(k, "Secondary", p(0.67), b, [(0, 1.22), (0.4, 1.0), (0.75, 0.6), (1, 0.12)], 10)
        drum(k, "Glow", p(0.41), p(0.46), 1.27, 10, 0)
        side = (b - a).normalized()
        e1 = side.cross(w).normalized()
        for i in range(4):
            turn = TAU * (i + 0.5) / 4
            v = w * math.cos(turn) + e1 * math.sin(turn)
            t = side.cross(v).normalized() * 0.15
            k.loft("Accent", FLAT, [[tuple(p(q) + v * r + t * m) for q, r in ((0.05, 0.4), (0.05, 1.3), (0.17, 1.3), (0.31, 0.6))] for m in (-1, 1)])
        # The clamp that holds it, on a post from the floor.
        hold = p(0.52) - u * 1.45
        bar(k, "Hardware", u * 2.8 + V((0, 0, -8.7)), hold, 0.38, 6)
        drum(k, "Detail", hold - w * 0.8, hold + w * 0.8, 0.45, 6, 0.1)
        for s in (-1, 1):
            bolt(o, hold + w * s * 0.8, w * s, 0.3, "Accent")


def drive(k, o):
    ram(k, o, (0, 2.6, -8.5), at(-11.6, -3.5), 0.85)
    block(k, "Primary", -1.5, 1.5, 1.7, 3.5, -8.75, -7.9, 0.25)
    for s in (-1, 1):
        hose(k, o, [at(-14.4, 0.2, s * 1.4), (s * 2.3, -5.0, -6.2), (s * 3.2, -3.0, -7.0), (s * 3.0, -1.6, -8.5)], 0.45, every=2.6)


def build():
    b, k, o = made("ExtinctionMortar3", PAINTS)
    ground(k, o)
    pipe_(k, o)
    with leaning(k, o):
        for a, wide, y0, y1 in ((232, 36, -9.6, -4.4), (308, 36, -9.6, -4.4), (48, 30, -7.6, -3.2), (132, 30, -7.6, -3.2)):
            floating(k, o, a, wide, y0, y1, 4.75, 0.6, "Primary", post=3.2, stud="Accent")
    claws(k, o)
    shells(k, o)
    drive(k, o)
    return b
