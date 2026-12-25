"""Crater Maker: a short fat pipe with a huge burned bell, plates of rock bolted around its fire and a crater for a foot.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from mathutils.bvhtree import BVHTree

from kit.remake import *  # noqa: F403
from kit.siege import stave
from parts.ExtinctionMortar import MESHES, at, band, bore, core, deck, leaning, made, polar, sleeve
from parts.WarlordMortar import bar, bearing, block, bolt, drum, hose, plate, ram

GRADE = "Extinction"
PAINTS = {
    "Primary": "#4b4f58",
    "Secondary": "#6f5747",
    "Ivory": "#97806a",
    "Accent": "#a95d27",
    "Hardware": "#1b191c",
    "Detail": "#80868f",
    "Void": "#060607",
}
COLORS = ("#4b4f58", "#6f5747", "#a95d27", "#1b191c", "#80868f")
GLOW = "#ff5a14"
PLAIN = 10500
V = Vector
STEPS = [(0.35, 0.035, 0.0), (0.75, 0.11, 0.0), (1.0, 0.28, 0.0), (1.0, 0.55, 0.04), (1.0, 0.85, 0.32)]


def fire(point):
    q = V(point)
    return STEPS, 0.62 + 0.55 * noise.noise(q * 0.55) + 0.4 * noise.noise(q * 1.3 + V((7.1, 2.3, 4.2)))


SHADES = {"Glow": lit(GLOW, fire)}


def rock(k, o, a, wide, y0, y1, r, thick=1.0, seed=1, ch="Secondary"):
    """A rough plate of rock that floats off the pipe: broken edges, a humped face, and a big bolt through it on a post."""
    d = random.Random(seed)
    n, m = 4, 3
    humps = [-0.35, 0.85, -0.25, 0.7, 0.0]
    ragged = [d.uniform(-4, 4) for _ in range((m + 1) * 2)]
    rings = []
    for j in range(m + 1):
        outer, inner = [], []
        a0, a1 = a - wide / 2 + ragged[2 * j], a + wide / 2 + ragged[2 * j + 1]
        for i in range(n + 1):
            edge = i in (0, n) or j in (0, m)
            y = y0 + (y1 - y0) * j / m
            if j in (0, m):
                y += d.uniform(-0.55, 0.55)
            turn = a0 + (a1 - a0) * i / n
            out = r - 0.55 + d.uniform(-0.25, 0.25) if edge else r - 0.2 + humps[(i * 2 + j * 3 + seed) % 5] + d.uniform(-0.1, 0.15)
            outer.append(tuple(polar(turn, out, y)))
            inner.append(tuple(polar(turn, r - thick, y)))
        rings.append(outer + inner[::-1])
    k.loft(ch, FLAT, rings)
    mid = (y0 + y1) / 2
    # The face is twisted and humped, so whatever sits on it asks the face how far out it is there.
    rows = [ring_[: n + 1] for ring_ in rings]
    face_ = BVHTree.FromPolygons(
        [p for row_ in rows for p in row_],
        [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)],
    )

    def on(turn, y, lift=0.0):
        way = polar(turn, 1, 0)
        hit = face_.ray_cast(polar(turn, r + 4, y), -way)[0]
        if hit is None:
            hit = face_.find_nearest(polar(turn, r, y))[0]
        return hit + way * lift
    for y in (y0 + 1.0, y1 - 1.0):
        bar(k, "Hardware", polar(a, 3.0, y), polar(a, r - thick + 0.2, y), 0.45, 6)
        way = polar(a - wide * 0.22, 1, 0)
        foot_ = on(a - wide * 0.22, y, -0.25)
        drum(k, "Accent", foot_, foot_ + way * 0.75, 0.55, 8, 0.12)
        bolt(k, foot_ + way * 0.7, way, 0.3, "Detail")
        bolt(o, on(a + wide * 0.24, y, -0.08), polar(a + wide * 0.24, 1, 0), 0.34, "Accent")
    # A broken crest of stone that stands out of the face.
    for turn, y, high in ((a + wide * 0.12, mid - 0.7, 1.15), (a - wide * 0.02, mid + 1.1, 0.8)):
        base = [on(turn + t, y + u, -0.15) for t, u in ((-9, -0.2), (0, -0.95), (10, 0.1), (-2, 0.9))]
        tip = on(turn + 3, y + 0.25, high)
        k.loft("Ivory", FLAT, [[tuple(q) for q in base], [tuple(q.lerp(tip, 0.85)) for q in base]])
    # Chips of lighter stone that stand proud.
    for i in range(1):
        turn, y = a + d.uniform(-0.12, 0.25) * wide, mid + d.uniform(-1.2, 1.2)
        low = [on(turn + t, y + u, -0.15) for t, u in ((-7, -0.4), (6, -0.6), (8, 0.35), (-4, 0.55))]
        top = on(turn, y, 0.55)
        o.loft("Ivory", FLAT, [[tuple(q) for q in low], [tuple(q.lerp(top, 0.7)) for q in low]])


def pipe_(k, o):
    with leaning(k, o):
        core(k, -11.4, -4.9, 3.15)
        # The breech.
        drum(k, "Hardware", (0, -13.0, 0), (0, -10.8, 0), 3.65, 14, 0.3)
        band(k, "Accent", -11.5, -10.8, 3.3, 4.05)
        drum(k, "Primary", (0, -14.1, 0), (0, -12.8, 0), 3.15, 10, 0.4)
        drum(k, "Hardware", (0, -14.8, 0), (0, -13.9, 0), 2.0, 10, 0.2)
        drum(k, "Glow", (0, -15.15, 0), (0, -14.7, 0), 1.1, 8, 0.05)
        for i in range(8):
            a = 45 * i + 20
            bolt(o, polar(a, 2.55, -14.1), (0, -1, 0), 0.34, "Accent")
            bolt(k, polar(a, 3.65, -12.0), polar(a, 1, 0), 0.34, "Detail")
        # Iron straps over the fire.
        for a in (50, 130, 215, 325):
            stave(k, "Hardware", a - 7, a + 7, [(-11.0, 3.65), (-5.2, 3.65)], 0.55, 1)
        for y in (-8.3,):
            band(k, "Hardware", y - 0.35, y + 0.35, 3.1, 3.75)
        band(k, "Primary", -5.7, -4.6, 2.9, 4.35, 14, 0.25)
        # The bell: a black throat, a lit seam and ten burned petals.
        tube(k, "Hardware", [(-5.0, 2.8), (-5.0, 3.6), (-3.2, 3.9), (-0.9, 4.75), (-0.9, 3.9), (-3.0, 3.0)], 20)
        tube(k, "Void", [(-4.9, 2.55), (-4.9, 2.9), (-2.9, 3.15), (-0.8, 4.05), (-0.3, 3.55), (-2.9, 2.85)], 20)
        drum(k, "Void", (0, -5.3, 0), (0, -4.8, 0), 2.8, 14, 0.1)
        band(k, "Glow", -4.6, -4.0, 3.7, 4.3, 20, 0.08)
        ends = (-0.3, -0.9, -0.45, -0.65, -0.25, -1.0, -0.5, -0.3, -0.8, -0.55)
        for i, end in enumerate(ends):
            a = 36 * i + 18
            stave(k, "Primary", a - 15.5, a + 15.5, [(-4.1, 4.4), (-2.6, 4.55), (-1.3, 4.95), (end, 5.3)], 0.65, 3)
            stave(k, "Hardware", a - 3.5, a + 3.5, [(-3.9, 4.65), (-2.6, 4.85), (-1.3, 5.22), (end - 0.45, 5.45)], 0.4, 1)
            bolt(k, polar(a - 9, 4.55, -3.3), polar(a - 9, 1, 0), 0.3, "Detail")
            bolt(k, polar(a + 9, 4.55, -3.3), polar(a + 9, 1, 0), 0.3, "Detail")
            # Cracks that still glow.
            if i % 2 == 0:
                for j, (turn, y, out) in enumerate(((a + 7, -2.6, 4.6), (a + 10, -2.0, 4.78), (a + 7.5, -1.45, 4.97))):
                    stave(o, "Glow", turn - 1.6, turn + 1.6, [(y - 0.35, out), (y + 0.3, out + 0.14)], 0.3, 1)
        # The burned lip.
        tube(k, "Accent", [(-1.0, 4.1), (-1.0, 4.9), (-0.7, 5.15), (-0.2, 5.15), (0.02, 4.9), (0.02, 3.75), (-0.2, 3.55), (-0.5, 4.0)], 20)
        tube(k, "Hardware", [(-0.1, 4.2), (-0.1, 4.55), (0.14, 4.45), (0.14, 4.3)], 20)
        for i in range(10):
            a = 36 * i + 36
            bolt(o, polar(a, 4.85, -0.1), (0, 1, 0), 0.22, "Detail")


def armor(k, o):
    with leaning(k, o):
        for n, (a, wide, y0, y1, r) in enumerate(((95, 74, -11.2, -5.8, 5.4), (180, 50, -9.0, -5.6, 5.1), (262, 74, -11.4, -5.9, 5.3), (2, 50, -8.6, -5.4, 5.0))):
            rock(k, o, a, wide, y0, y1, r, 1.0, 11 + n * 7)


def crater(k, o):
    """The foot: a black sole, glowing ground and a ring of thrown up rock."""
    d = random.Random(3)
    drum(k, "Hardware", (0, 0, -9.8), (0, 0, -9.25), 6.8, 16, 0.15)
    drum(k, "Glow", (0, 0, -9.3), (0, 0, -8.95), 6.3, 16, 0.04)
    drum(k, "Hardware", (0, 0, -9.0), (0, 0, -8.6), 5.3, 16, 0.1)
    drum(k, "Primary", (0, 0, -10), (0, 0, -9.65), 2.4, 10, 0.06)
    for i in range(8):
        u = polar(45 * i, 1, 0)
        u, w = V((u.x, u.z, 0)), V((-u.z, u.x, 0))
        k.loft("Detail", FLAT, [[tuple(u * r + w * e + V((0, 0, z))) for r, e in ((2.6, -0.35), (6.3, -0.7), (6.3, 0.7), (2.6, 0.35))] for z in (-9.98, -9.68)])
    n = 11
    for i in range(n):
        a = 360 * i / n + 8
        high = d.uniform(-7.5, -6.6)
        loops = []
        for turn, lift in ((a - 15, -0.9), (a - 7, 0.0), (a + 6, d.uniform(-0.5, 0.3)), (a + 15, -1.1)):
            u = polar(turn, 1, 0)
            u = V((u.x, u.z, 0))
            top = high + lift
            loops.append([tuple(u * r + V((0, 0, z))) for r, z in ((5.6, -9.55), (7.3, -9.75), (7.95, -9.1), (7.9, top), (7.0, top + 0.25), (5.9, -8.5))])
        k.loft("Secondary", FLAT, loops)
        u = polar(a, 1, 0)
        u = V((u.x, u.z, 0))
        w = V((-u.y, u.x, 0))
        low = [u * 7.6 + w * -0.9 + V((0, 0, high - 0.5)), u * 7.7 + w * 0.5 + V((0, 0, high - 0.45)), u * 6.5 + w * 0.6 + V((0, 0, high - 0.2))]
        tip = u * 7.55 + w * d.uniform(-0.4, 0.4) + V((0, 0, high + d.uniform(0.7, 1.4)))
        k.loft("Ivory", FLAT, [[tuple(q) for q in low], [tuple(q.lerp(tip, 0.9)) for q in low]])
        bolt(k, u * 7.55 + V((0, 0, -8.6)), u, 0.3, "Accent")
        bolt(o, u * 6.4 + V((0, 0, (high - 8.5) / 2 + 0.2)), V((-u.x * 0.4, -u.y * 0.4, 1)), 0.3, "Detail")
        side = polar(a + 16.4, 1, 0)
        side = V((side.x, side.z, 0))
        drum(k, "Primary", side * 7.1 + V((0, 0, -9.4)), side * 7.1 + V((0, 0, -7.9)), 0.5, 8, 0.12)
    deck(k, o, -8.6, 5.0)


CHEEK = [(-6.0, -8.7), (5.4, -8.7), (4.6, -5.8), (2.2, -0.8), (1.2, 0.5), (-1.7, 0.5), (-2.8, -1.0), (-5.4, -5.6)]


def cradle(k, o):
    """Two thick iron cheeks with stepped plates and a rock bolted to each, and the bearings."""
    pivot = at(-9.6)
    for s in (1, -1):
        plate(k, "Primary", CHEEK, s * 5.7, s * 6.6, 0.22)
        # Iron flanges along both slopes, with rivets.
        for (y0, z0), (y1, z1) in (((5.4, -8.5), (2.0, -0.9)), ((-2.6, -1.0), (-6.0, -8.5))):
            a, b = V((s * 6.65, y0, z0)), V((s * 6.65, y1, z1))
            bar(k, "Accent", a, b, 0.42, 6)
            for t in (0.2, 0.5, 0.8):
                bolt(o, a.lerp(b, t) + V((s * 0.3, 0, 0)), (s, 0, 0), 0.28, "Detail")
        bearing(k, o, s, pivot.y, pivot.z, 2.3, 3.2, "Accent", "Primary")
        rocky = [(-4.3, -7.9), (-0.7, -8.0), (-0.3, -5.6), (-1.6, -4.2), (-3.6, -4.9)]
        plate(k, "Secondary", rocky, s * 6.5, s * 7.25, 0.3)
        for y, z in ((-3.3, -7.2), (-1.4, -5.3)):
            bolt(k, (s * 7.2, y, z), (s, 0, 0), 0.4, "Accent")
        # Ribs on the inner face.
        inner = [(-3.9, -7.4), (3.7, -7.4), (1.5, -2.6), (-2.0, -2.6)]
        plate(k, "Hardware", inner, s * 5.75, s * 5.4, 0.14)
        for z, a, b in ((-6.3, -3.1, 2.9), (-4.8, -2.5, 2.2), (-3.4, -2.0, 1.5)):
            block(k, "Primary", s * 5.15, s * 5.5, a, b, z - 0.35, z + 0.35, 0.1)
            for y in (a + 0.5, b - 0.5):
                bolt(o, (s * 5.15, y, z), (-s, 0, 0), 0.24, "Accent")
        block(k, "Hardware", s * 6.45, s * 6.95, 0.4, 3.9, -7.6, -5.0, 0.15)
        for i in range(3):
            block(k, "Glow", s * 6.85, s * 7.1, 0.85 + i * 0.95, 1.4 + i * 0.95, -7.2, -5.4)
        block(o, "Detail", s * 7.0, s * 7.3, 0.6, 3.7, -6.45, -6.15)
        for y in (-4.8, 0.0, 4.2):
            block(k, "Hardware", s * 5.3, s * 7.3, y - 0.8, y + 0.8, -8.75, -7.95, 0.2)
            bolt(o, (s * 6.9, y, -7.95), (0, 0, 1), 0.3, "Detail")
    sleeve(k, o, pivot, 3.7, 5.7, 2.3)
    for y, z in ((-4.6, -7.2), (4.2, -7.4)):
        bar(k, "Detail", (-5.8, y, z), (5.8, y, z), 0.6, 8)
        for x in (-4.0, 4.0):
            drum(k, "Accent", (x - 0.45, y, z), (x + 0.45, y, z), 0.85, 8, 0.15)


def drive(k, o):
    for s in (-1, 1):
        ram(k, o, (s * 2.4, 5.2, -8.2), at(-10.9, -3.5, s * 2.4), 0.72)
        block(k, "Primary", s * 1.4, s * 3.4, 4.5, 6.0, -8.75, -7.9, 0.25)
        hose(k, o, [at(-14.0, 0.5, s * 1.6), (s * 2.3, -6.2, -5.2), (s * 3.0, -5.6, -7.0), (s * 3.1, -4.6, -8.5)], 0.45, every=2.6)
    ram(k, o, (0, -5.4, -8.3), at(-13.0, 2.7), 0.8)
    block(k, "Primary", -1.4, 1.4, -6.2, -4.6, -8.75, -7.9, 0.25)


def build():
    b, k, o = made("ExtinctionMortar2", PAINTS)
    crater(k, o)
    pipe_(k, o)
    armor(k, o)
    cradle(k, o)
    drive(k, o)
    return b
