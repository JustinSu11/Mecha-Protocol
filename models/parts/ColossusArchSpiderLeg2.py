"""Ziggurat: a thin, high arched spider leg of stepped sandstone temples strung on a beam of golden light, four up the thigh and
three down the shin, with bronze cornices and doorways, and a stepped chisel for a foot.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0),
knee (1.5,0,13.6), ankle (11.2,0,-6.5), tip (14.2,0,-20)."""

from parts.ColossusArchSpiderLeg import *  # noqa: F403

GRADE = "Colossus"
PLAIN = 10300
PAINTS = dict(
    Primary="#cbb07a",  # sandstone
    Secondary="#6a533f",  # dark sandstone
    Accent="#92592a",  # bronze
    Hardware="#17191c",
    Detail="#8a857c",
    Glow="#ffb72e",
)
GLOW = "#ffb72e"


def slab(k, ch, seg, t0, t1, h0, h1, y0, y1, c=0.2, lean=0.25):
    """A course of dressed stone: its outer face is a little shorter than its inner one."""
    d = min(lean, (t1 - t0) * 0.15)
    prism(k, ch, seg, [(t0, h0), (t1, h0), (t1 - d * 0.3, h0 + c), (t1 - d, h1), (t0 + d, h1), (t0 + d * 0.3, h0 + c)], y0, y1, c)


def temple(k, m, seg, t0, t1, h, hh, hy, seed):
    """One stepped temple around the beam: two courses with a lit gap, a bronze cornice, two terraces above, and on each flank
    a stepped porch with a golden doorway and a stair."""
    low, top = h - hh, h + hh * 0.55
    mid = (low + top) / 2
    # the two courses, and between them the dark inner stone with the light in its slots
    slab(k, "Primary", seg, t0, t1, low, mid - 0.28, -hy, hy, 0.25)
    slab(k, "Primary", seg, t0 + 0.12, t1 - 0.12, mid + 0.28, top, -hy + 0.1, hy - 0.1, 0.25)
    prism(k, "Hardware", seg, oct2(t0 + 0.5, t1 - 0.5, mid - 0.5, mid + 0.5, 0.1), -hy + 0.4, hy - 0.4, 0.05)
    # cornice, then the terraces
    slab(k, "Accent", seg, t0 - 0.05, t1 + 0.05, top - 0.12, top + 0.42, -hy - 0.22, hy + 0.22, 0.14, 0.1)
    slab(k, "Secondary", seg, t0 + 0.45, t1 - 0.45, top + 0.3, top + 1.25, -hy * 0.74, hy * 0.74, 0.2)
    slab(k, "Primary", seg, t0 + 1.0, t1 - 1.0, top + 1.15, top + 2.05, -hy * 0.45, hy * 0.45, 0.18)
    slab(k, "Accent", seg, t0 + 1.35, t1 - 1.35, top + 1.95, top + 2.35, -hy * 0.24, hy * 0.24, 0.1, 0.1)
    tm = (t0 + t1) / 2
    for y in (-hy * 0.58, hy * 0.58):
        bolt(m, seg(t0 + 0.95, top + 1.25, y), seg.n, 0.3)
        bolt(m, seg(t1 - 0.95, top + 1.25, y), seg.n, 0.3)
    for s in (1, -1):
        # corner piers
        for a, b in ((t0 + 0.1, t0 + 0.85), (t1 - 0.85, t1 - 0.1)):
            prism(k, "Secondary", seg, [(a, low + 0.25), (b, low + 0.25), (b - 0.1, top - 0.1), (a + 0.1, top - 0.1)], s * (hy - 0.3), s * (hy + 0.45), 0.14)
            bolt(m, seg((a + b) / 2, top - 0.65, s * (hy + 0.45)), SIDE * s, 0.3)
        # the porch: a bronze frame around the golden door, under a stepped gable
        w = min(1.05, (t1 - t0) / 2 - 1.05)
        prism(k, "Accent", seg, [(tm - w - 0.35, low - 0.05), (tm + w + 0.35, low - 0.05), (tm + w + 0.15, mid + 0.55), (tm - w - 0.15, mid + 0.55)], s * (hy - 0.2), s * (hy + 0.6), 0.12)
        prism(k, "Glow", seg, [(tm - w * 0.6, low + 0.3), (tm + w * 0.6, low + 0.3), (tm + w * 0.45, mid + 0.15), (tm - w * 0.45, mid + 0.15)], s * (hy + 0.4), s * (hy + 0.78), 0.08)
        prism(k, "Primary", seg, oct2(tm - w - 0.55, tm + w + 0.55, mid + 0.45, mid + 1.0, 0.15), s * (hy - 0.2), s * (hy + 0.85), 0.14)
        prism(m, "Primary", seg, oct2(tm - w * 0.6, tm + w * 0.6, mid + 0.9, top + 0.05, 0.12), s * (hy - 0.2), s * (hy + 0.7), 0.12)
        # stair in front of the door
        for i, (grow, out) in enumerate(((0.75, 1.25), (0.5, 1.6))):
            prism(m, "Secondary", seg, oct2(tm - w * grow - 0.2, tm + w * grow + 0.2, low - 0.45 + i * 0.12, low + 0.45 - i * 0.2, 0.1), s * (hy - 0.2 + i * 0.1), s * (hy + out - 0.35), 0.1)
        for a in (-1, 1):
            rivet_(m, seg(tm + a * (w + 0.15), mid - 0.3, s * (hy + 0.6)), SIDE * s, 0.24, "Detail")
    # chips and joints, only close up
    rnd = random.Random(seed)
    for i in range(10):
        s = 1 if i % 2 else -1
        at = seg(rnd.uniform(t0 + 0.7, t1 - 0.7), top + 1.2, s * rnd.uniform(hy * 0.5, hy * 0.68))
        r = rnd.uniform(0.22, 0.4)
        m.turned("Primary" if i % 3 else "Secondary", at - seg.n * 0.1, at + seg.n * r * 1.4, [(0, r), (0.7, r * 0.8), (1, r * 0.3)], 4)
    for s in (1, -1):
        for a in (-0.55, 0.55):
            at = seg(tm + a * (t1 - t0) * 0.55, mid, s * (hy - 0.05))
            bar(m, "Hardware", at - seg.n * (hh * 0.55), at - seg.n * 0.5, 0.08, 0.14)


THIGHS = [(1.3 + i * 4.62, 5.45 + i * 4.62, 0.7 + i * 0.28, 1.75 + i * 0.36, 2.45 + i * 0.55) for i in range(4)]
SHINS = [(2.6, 8.0, 0.7, 1.55, 2.5), (8.8, 14.7, 0.8, 1.95, 3.15), (15.5, 21.6, 0.8, 2.35, 3.85)]


def beam(k, seg, t0, t1, h, r0, r1):
    """The golden light that the temples are strung on: an eight-sided beam, half covered."""
    k.turned("Glow", seg(t0, h), seg(t1, h), [(0, r0), (1, r1)], 8)
    bar(k, "Hardware", seg(t0, h - r0 - 0.2), seg(t1, h - r1 - 0.2), 0.55, 1.1)


def thigh(k, m):
    mount(k, m)
    T = THIGH
    beam(k, T, 0.4, 19.0, 0.3, 1.15, 1.85)
    for i, (t0, t1, h, hh, hy) in enumerate(THIGHS):
        temple(k, m, T, t0, t1, h, hh, hy, 5 + i)
    # bronze yokes in the gaps: the light shows past them on both sides
    for i in range(3):
        t = THIGHS[i][1] + 0.24
        for y in (-1.15, 1.15):
            prism(k, "Accent", T, oct2(t - 0.55, t + 0.55, -1.4, 2.9 + 0.3 * i, 0.15), y - 0.28, y + 0.28, 0.08)
    # the ram across the inside of the bend, on lugs under both ends
    ram(k, T(2.6, -4.0), T(15.6, -3.2), 0.66)
    for s in (1, -1):
        prism(k, "Accent", T, [(1.8, -0.2), (4.4, -0.2), (3.3, -4.3), (2.0, -4.3)], s * 0.82, s * 1.35, 0.14)
        prism(k, "Accent", T, [(14.2, -0.2), (17.0, -0.2), (16.2, -3.6), (15.0, -3.6)], s * 0.82, s * 1.35, 0.14)
        hose(k, [T(1.8, -0.9, s * 2.1), T(5.6, -2.2, s * 2.2), T(10.4, -2.1, s * 2.0), T(16.2, -0.7, s * 1.9)], 0.3)


def shin(k, m):
    S = SHIN
    drum(k, m, KNEE, 3.0, 2.6, "Primary", 6)
    beam(k, S, 0.6, 22.0, 0.55, 1.1, 1.8)
    for i, (t0, t1, h, hh, hy) in enumerate(SHINS):
        temple(k, m, S, t0, t1, h, hh, hy, 15 + i)
    for t, high in ((8.4, 3.0), (15.1, 3.6)):
        for y in (-1.2, 1.2):
            prism(k, "Accent", S, oct2(t - 0.7, t + 0.7, -1.3, high, 0.18), y - 0.3, y + 0.3, 0.08)
    ram(k, S(2.4, -3.0), S(18.8, -3.0), 0.55)
    for t0, t1, h in ((1.0, 3.9, -3.3), (17.4, 20.2, -3.3)):
        prism(k, "Accent", S, [(t0, 0.0), (t1, 0.0), (t1 - 0.6, h), (t0 + 0.6, h)], -0.45, 0.45, 0.12)
    for s in (1, -1):
        hose(k, [S(0.9, -0.9, s * 2.2), S(5.5, -2.0, s * 2.2), S(11.0, -1.8, s * 2.3), S(16.0, -2.0, s * 2.2), S(21.4, -0.4, s * 1.7)], 0.3)


def foot(k, m):
    drum(k, m, ANKLE, 2.7, 1.9, "Primary", 5)
    F = Seg(ANKLE, TIP)
    long = F.long
    # the chisel: stepped courses that get wider across and thinner, down to a bronze edge and a steel point
    bar(k, "Hardware", F(0.3, 0), F(9.6, 0), 0.9, 1.2)
    for t0, t1, h, y, ch in ((2.0, 4.6, 1.75, 1.7, "Primary"), (4.9, 7.5, 1.45, 2.2, "Secondary"), (7.8, 10.2, 1.15, 2.7, "Primary")):
        slab(k, ch, F, t0, t1, -h, h, -y, y, 0.25, 0.45)
        slab(k, "Accent", F, t0 - 0.2, t0 + 0.3, -h - 0.25, h + 0.25, -y - 0.25, y + 0.25, 0.12, 0.05)
        for s in (1, -1):
            tm = (t0 + t1) / 2 + 0.15
            prism(k, "Accent", F, oct2(tm - 0.75, tm + 0.75, -0.8, 0.8, 0.3), s * (y - 0.25), s * (y + 0.28), 0.1)
            prism(k, "Glow", F, oct2(tm - 0.4, tm + 0.4, -0.45, 0.45, 0.2), s * (y + 0.15), s * (y + 0.52), 0.06)
            for a in (-0.55, 0.55):
                bolt(m, F((t0 + t1) / 2 + 0.2, a * h * 1.35, s * y), SIDE * s, 0.24)
    slab(k, "Accent", F, 10.0, 11.3, -0.95, 0.95, -2.85, 2.85, 0.18, 0.3)
    prism(k, "Detail", F, [(11.0, -0.8), (long, -0.08), (long, 0.08), (11.0, 0.8)], -2.45, 2.45, 0.1)
    for s in (1, -1):
        for a in (-1.8, -0.6, 0.6, 1.8):
            bolt(m, F(10.6, 0.78 * s, a), F.n * s, 0.26, "Detail")


def build():
    return make("ColossusArchSpiderLeg2", PAINTS, thigh, shin, foot)
