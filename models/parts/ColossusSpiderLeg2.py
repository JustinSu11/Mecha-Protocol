"""Cumulus: a spider leg whose hooked blade is a bank of piled storm clouds, scalloped armor in storm blue and pale grey over blue light, with brass lightning.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2), tip (14,0,-20). Small pieces shared with ColossusSpiderLeg."""

from kit.remake import *  # noqa: F403
from parts.ColossusSpiderLeg import ANKLE, HIP, KNEE, MESHES, SHIN, SIDE, Axis, V, band, bolt, cut, joint, lathe, make, mount, ring_, rock, shin_bones, stud, thigh_bones

GRADE = "Colossus"
PLAIN = 10400
GLOW = "#3c78ff"
PAINTS = {"Primary": "#36496b", "Secondary": "#b9c2cc", "Accent": "#c9a552", "Hardware": "#17191c", "Detail": "#6f747c", "Glow": GLOW}
WAY = SHIN
FRONT = V((-SHIN.z, 0, SHIN.x))
# Each cloud: its middle in the side view, its radius, and how far its storm plate stands out to the side.
CLOUDS = [((-0.9, 14.3), 5.1, 3.6), ((4.9, 7.0), 4.75, 3.95), ((9.2, -0.4), 4.15, 3.45), ((11.3, -7.6), 3.35, 2.95)]


def billow(c, d, n, a, b, lobes, turn=0.0, deep=0.2):
    """The scalloped outline of a cloud in the side view: `a` along d and `b` along n."""
    out = []
    for i in range(lobes * 3):
        t = TAU * i / (lobes * 3) + turn
        r = 1 - deep + deep * (0.0, 0.86, 0.86)[i % 3]
        out.append(c + d * math.cos(t) * a * r + n * math.sin(t) * b * r)
    return out


def puff(k, ch, at, y0, y1, c=0.3, rounds=1):
    """A thick scalloped plate from y0 out to y1, with rounded edges toward its outer face."""
    mid = sum(at, V((0, 0, 0))) / len(at)
    s = 1 if y1 > y0 else -1
    rings = [[p + SIDE * y0 for p in at], [p + SIDE * (y1 - s * c) for p in at], [p + (mid - p).normalized() * c * 0.95 + SIDE * y1 for p in at]]
    k.loft(ch, FLAT, rings)


def flash(k, t, c, d, n, y, s, size):
    """A brass lightning bolt that lies on a plate at y."""
    pts = [(-1.0, 0.25), (-0.1, 0.62), (-0.2, 0.12), (1.0, 0.3), (0.0, -0.6), (0.1, -0.08), (-0.95, -0.2)]
    at = [c + d * u * size + n * v * size for u, v in pts]
    k.loft("Accent", FLAT, [[p + SIDE * s * (y - 0.15) for p in at], [p + SIDE * s * (y + 0.42) for p in at]])
    for u, v in ((-0.55, 0.15), (0.45, 0.1)):
        bolt(t, c + d * u * size + n * v * size + SIDE * s * (y + 0.42), SIDE * s, 0.2, "Detail")


def cloud(k, t, i):
    (x, z), r, wide = CLOUDS[i]
    c = V((x, 0, z))
    d, n = WAY, FRONT
    # the blue light inside, half covered by the two storm plates and the rolls over the top
    core = billow(c, d, n, r * 0.9, r * 0.74, 5, 0.2, 0.08)
    k.loft("Glow", FLAT, [[p + SIDE * y for p in core] for y in (-1.75, 1.75)])
    for s in (1, -1):
        puff(k, "Primary", billow(c, d, n, r, r * 0.8, 7 - i // 2), s * 1.1, s * wide, 0.5)
        # a pale cloud on the storm one, higher and toward the front, and a small one on that
        a = c + d * r * -0.12 + n * r * 0.14
        puff(k, "Secondary", billow(a, d, n, r * 0.66, r * 0.55, 5, 0.3 + i), s * (wide - 0.25), s * (wide + 0.8), 0.4)
        b = c + d * r * -0.26 + n * r * 0.2
        puff(k, "Secondary", billow(b, d, n, r * 0.34, r * 0.3, 4, 0.9 * i), s * (wide + 0.6), s * (wide + 1.4), 0.35)
        stud(t if i % 2 else k, b + SIDE * s * (wide + 1.38), SIDE * s, 0.62, "Accent")
        flash(k, t, c + d * r * 0.42 - n * r * 0.3, d, n, wide, s, r * 0.46)
        # rain ribs under the cloud: a brass bar with rivets along the lower edge
        cut(k, "Detail", c - d * r * 0.08 - n * r * 0.56 + SIDE * s * (wide + 0.05), d, n, SIDE * s, r * 0.46, 0.28, 0.3)
        for u in (-0.4, -0.14, 0.12, 0.34):
            bolt(t, c + d * r * u - n * r * 0.56 + SIDE * s * (wide + 0.36), SIDE * s, 0.22, "Accent")
        for j in range(7):
            q = TAU * (j + 0.5) / 7
            bolt(t, c + d * math.cos(q) * r * 0.76 + n * math.sin(q) * r * 0.6 + SIDE * s * wide, SIDE * s, 0.24)
        # pale pebbles on the pale cloud
        for u, v, q in ((0.3, 0.05, 0.5), (-0.55, -0.05, 0.42), (0.02, 0.45, 0.46)):
            rock(t, "Secondary", a + d * r * u * 0.66 + n * r * v * 0.55 + SIDE * s * (wide + 0.78), d, SIDE * s, q * 1.5, q * 1.2, 0.42, i * 9 + int(u * 10) + 50, 0.15, 7)
    # rolls of cloud that lie across the front and the back, with the light between them
    for j, (deg, big) in enumerate(((150, 0.9), (112, 1.1), (68, 1.0), (30, 0.8))):
        q = math.radians(deg)
        out = d * math.cos(q) + n * math.sin(q)
        at = c + d * math.cos(q) * r * 0.86 + n * math.sin(q) * r * 0.7
        rock(k, "Secondary" if j % 2 else "Primary", at, SIDE, out, wide * 0.92, r * 0.19 * big, r * 0.17 * big, i * 11 + j, 0.14, 6)
        for y in (-wide * 0.48, wide * 0.48):
            band(t, "Accent", at + SIDE * y, SIDE, r * 0.2 * big, 0.35, 14)
    if i == 0:  # the top cloud also has a back that shows: two more rolls
        for j, deg in enumerate((192, 232)):
            q = math.radians(deg)
            out = d * math.cos(q) + n * math.sin(q)
            at = c + d * math.cos(q) * r * 0.82 + n * math.sin(q) * r * 0.66
            rock(k, "Secondary" if j else "Primary", at, SIDE, out, wide * 0.9, r * 0.17, r * 0.15, 90 + j, 0.14, 6)
            for y in (-wide * 0.48, wide * 0.48):
                band(t, "Accent", at + SIDE * y, SIDE, r * 0.19, 0.35, 14)
    for deg in (233 if i else 268, 304):  # braces across the inner side
        q = math.radians(deg)
        at = c + d * math.cos(q) * r * 0.66 + n * math.sin(q) * r * 0.56
        lathe(k, "Detail", at - SIDE * (wide + 0.3), at + SIDE * (wide + 0.3), [(0, 0.55), (1, 0.55)], 6)
        for y in (-0.7, 0.7):  # close-up clamps
            ring_(t, "Accent", at + SIDE * y, SIDE, 0.8, 0.4, 10)


def thigh(k, t):
    mount(k, t)
    A = Axis((-12.8, 0), (-1, 6.6))
    thigh_bones(k, t, A)
    lift = 0.8
    # a split barrel of storm with the light in its middle
    lathe(k, "Glow", A(3.0, lift), A(10.4, lift), [(0, 2.15), (1, 2.15)], 10)
    for u0, u1 in ((2.2, 4.9), (7.9, 11.0)):
        lathe(k, "Primary", A(u0, lift), A(u1, lift), [(0, 2.35), (0.14, 2.85), (0.86, 2.85), (1, 2.35)], 12)
    # scalloped pale collars, as of cloud
    for u, r, wide in ((2.35, 3.6, 0.8), (5.2, 3.55, 0.9), (7.7, 3.55, 0.9), (10.7, 3.45, 0.8)):
        c = A(u, lift)
        rim = [SIDE * math.cos(a) + A.n * math.sin(a) for a in (TAU * i / 18 for i in range(18))]
        sizes = [r * (0.84, 0.97, 0.99)[i % 3] for i in range(18)]
        k.loft("Secondary", FLAT, [[c + A.d * wide * h + w * q * m for w, q in zip(rim, sizes)] for h, m in ((-0.5, 0.86), (-0.18, 1.0), (0.5, 0.92))])
        for i in range(8):
            a = TAU * i / 8 + 0.3
            bolt(t, c + A.d * wide * 0.5 + (SIDE * math.cos(a) + A.n * math.sin(a)) * r * 0.66, A.d, 0.22, "Accent")
    for i in range(7):  # brass bars over the light
        a = math.pi * (-0.1 + 1.2 * i / 6)
        way = SIDE * math.cos(a) + A.n * math.sin(a)
        cut(k, "Accent", A(6.45, lift) + way * 2.45, way.cross(A.d), A.d, way, 0.28, 1.0, 0.3)
    for i in range(3):  # pale cloud humps on the barrel
        u = (3.2, 6.4, 9.4)[i]
        rock(k, "Secondary", A(u, lift + (3.0, 3.5, 2.9)[i]), A.d, A.n, (1.5, 1.8, 1.4)[i], (1.5, 1.8, 1.4)[i], (0.8, 0.9, 0.75)[i], 70 + i, 0.12, 6)
        ring_(t, "Accent", A(u, lift + (2.6, 3.0, 2.5)[i]), A.n, (1.45, 1.7, 1.35)[i], 0.35, 8)
    for s in (1, -1):
        flash(k, t, A(3.7, lift), A.d, A.n, 2.95, s, 1.7)
        flash(k, t, A(9.3, lift), A.d, A.n, 2.95, s, 1.6)


def shin(k, t):
    shin_bones(k, t)
    for i in range(4):
        cloud(k, t, i)
    # the knee carries the top cloud on a mast, and the bone carries the others
    for i, ((x, z), r, _) in enumerate(CLOUDS):
        c = V((x, 0, z))
        b = KNEE if i == 0 else KNEE + SHIN * max((c - KNEE).dot(SHIN) - 1.0, 1.0)
        d = (c - b).normalized()
        cut(k, "Hardware", (b + c) / 2, d.cross(SIDE), SIDE, d, 0.9, 1.3, (c - b).length / 2, 0.3, 8)
        ring_(k, "Accent", b.lerp(c, 0.55), d, 1.6, 0.6, 8)


def foot(k, t):
    """A lightning rod: a pale collar, the light in a brass cage, and four fins round one point."""
    joint(k, t, ANKLE, 2.9, 1.9)
    A = Axis((12, -13.2), (13.9, -19.85))
    lathe(k, "Hardware", A(1.0), A(2.0), [(0, 1.25), (1, 1.4)], 8)
    lathe(k, "Glow", A(1.9), A(4.0), [(0, 1.2), (0.5, 1.45), (1, 1.1)], 8)
    for u, r in ((2.0, 1.85), (4.1, 1.7)):
        ring_(k, "Secondary", A(u), A.d, r, 0.65, 10)
    lathe(k, "Primary", A(4.3), A(A.long), [(0, 1.3), (0.3, 1.0), (1, 0.08)], 8)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        way = A.n * math.cos(a) + SIDE * math.sin(a)
        cut(k, "Accent", A(3.05) + way * 1.55, A.d, way.cross(A.d), way, 1.35, 0.22, 0.25)
        stud(k, A(2.0) + way * 1.8, way, 0.3, "Detail")
        cut(k, "Primary", A(5.1) + way * 0.85, A.d, way.cross(A.d), way, 0.8, 0.3, 0.3)
        bolt(t, A(4.1) + way * 1.7, way, 0.22, "Accent")


def build():
    return make("ColossusSpiderLeg2", PAINTS, thigh, shin, foot)
