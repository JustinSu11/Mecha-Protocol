"""Ice Shelf: a spider leg whose hooked blade is a calving glacier, cracked white-blue ice on a navy stone keel with blue light in the crevasses and icicles under it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2), tip (14,0,-20). Small pieces shared with ColossusSpiderLeg."""

from kit.remake import *  # noqa: F403
from parts.ColossusSpiderLeg import ANKLE, KNEE, MESHES, SHIN, SIDE, Axis, Blade, V, band, bolt, cracked, cut, joint, lathe, make, mount, ring_, rock, shin_bones, strip, stud, thigh_bones

GRADE = "Colossus"
PLAIN = 10450
GLOW = "#5a96f0"
PAINTS = {"Primary": "#2e3e5a", "Secondary": "#c3dcea", "Accent": "#6f9cc0", "Hardware": "#15171c", "Detail": "#77828e", "Glow": GLOW}

CAP = Blade([(-12.4, 3.9), (-9.4, 7.6), (-5.4, 9.2), (-1.8, 8.8)], [(-11.0, 0.8), (-8.4, 2.4), (-5.4, 3.8), (-2.2, 4.8)])
SHELF = Blade([(-4.4, 18.8), (2.4, 15.2), (8.0, 7.4), (11.8, -1.2), (13.7, -11.0)], [(-2.8, 14.2), (-1.4, 9.6), (1.8, 4.4), (6.2, -3.2), (9.8, -11.8)])


def icicle(k, root, long, r, sides=4, lean=(0, 0, 0), ch="Secondary"):
    """A hanging tooth of ice with a swelling under its root."""
    root = V(root)
    tip = root + V((0, 0, -long)) + V(lean)
    lathe(k, ch, root, tip, [(0, r * 0.7), (0.18, r), (0.52, r * 0.45), (0.6, r * 0.52), (1, 0.05)], sides)


def shard(k, B, t0, t1, ya, yb, high, dice):
    """One broken piece of ice on the ridge: a slanted top, higher at one corner than at the other."""
    base = [B(t0, 1.0, ya, -0.8), B(t1, 1.0, ya, -0.8), B(t1, 1.0, yb, -0.8), B(t0, 1.0, yb, -0.8)]
    mid = sum(base, V((0, 0, 0))) / 4
    out = B.out((t0 + t1) / 2)
    low = dice.randrange(4)
    top = [p.lerp(mid, dice.uniform(0.14, 0.26)) + out * (0.8 + high + (-0.45 if i in (low, (low + 1) % 4) else 0.2)) for i, p in enumerate(base)]
    k.loft("Secondary", FLAT, [base, top])


def broken(k, B, t0, t1, w, seed):
    """The ridge of one block: five or six shards at different heights, with the light of the crevasse between them."""
    dice = random.Random(seed * 3 + 1)
    each = (B(t0, 1.0) - B(t1, 1.0)).length
    gap = 0.17 / each * (t1 - t0)
    edges = (-0.82 * w, -0.3 * w, 0.24 * w, 0.82 * w)
    for c, (ya, yb) in enumerate(zip(edges, edges[1:])):
        cuts = [0.0, dice.uniform(0.36, 0.64), 1.0] if each < 8 else [0.0, dice.uniform(0.27, 0.36), dice.uniform(0.62, 0.72), 1.0]
        for j, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
            a, b = t0 + (t1 - t0) * u0, t0 + (t1 - t0) * u1
            shard(k, B, a + gap, b - gap, ya + 0.16, yb - 0.16, (0.15, 0.75, 0.4)[(c + j + seed) % 3] + (0.25 if c == 1 else 0.0), dice)


def cluster(k, B, t, y, count, size=1.0, high=1.0):
    """Two or three crystals that grow out of one spot of the ridge."""
    out = B.out(t)
    back = -B.down(t)
    for i, (dy, along, tall, r) in enumerate(((0.0, 0.0, 2.6, 0.55), (0.95, -0.75, 1.9, 0.42), (-0.85, 0.7, 1.7, 0.38))[:count]):
        root = B(t, 1.0, y + dy * size, 0.2) - back * along * size
        way = (out + back * 0.5 + SIDE * dy * 0.3).normalized()
        lathe(k, "Accent", root, root + way * tall * size * high, [(0, r * size), (0.68, r * size * 0.85), (1, 0.06)], 4)


def shelf_piece(k, t, B, t0, t1, w, seed, nu=2, lip=True):
    """One block of the glacier: navy stone under, the light in a crevasse, broken ice over both flanks and along the ridge."""
    for s in (1, -1):
        strip(k, "Glow", B, t0 + 0.012, t1 - 0.012, s * 0.02, s * (w - 0.75), 0.18, 0.93)
        cracked(k, "Secondary", B, t0 + 0.012, t1 - 0.012, 0.27, 0.93, s * (w - 0.95), s * (w + 0.15), 2, 2 if nu > 1 else 1, 0.44, seed + s + 1, 0.3, 0.34)
        # the navy stone keel along the inner edge
        cracked(k, "Primary", B, t0, t1, -0.05, 0.22, s * 0.35, s * (w + 0.45), nu, 1, 0.2, seed + 9, 0.2, 0.3)
        for u in (0.18, 0.5, 0.82):
            tt = t0 + (t1 - t0) * u
            bolt(t, B(tt, 0.09, s * (w + 0.45)), SIDE * s, 0.3)
        rock(t, "Secondary", B((t0 + t1) / 2, 0.62, s * (w + 0.1)), B.down((t0 + t1) / 2), SIDE * s, 0.9, 0.55, 0.4, seed + 3, 0.3, 6)
    broken(k, B, t0 + 0.012, t1 - 0.02, w, seed)
    if lip:  # a steel-ice clamp that overlaps the next block
        d = B.down(t1)
        cut(k, "Accent", B(t1, 1.0), SIDE, d, B.out(t1), w + 0.32, 0.45, 0.62, 0.22, 8)
        for s in (1, -1):
            cut(k, "Accent", B(t1, 0.56, s * (w + 0.2)), d, B.out(t1), SIDE * s, 0.46, (B(t1, 1.0) - B(t1, 0.12)).length / 2, 0.42)
            stud(k, B(t1, 0.62, s * (w + 0.55)), SIDE * s, 0.55, "Detail")
            bolt(t, B(t1, 0.3, s * (w + 0.6)), SIDE * s, 0.34)
        for y in (-w * 0.55, w * 0.55):
            bolt(t, B(t1, 1.0, y, 0.55), B.out(t1), 0.42)
    for u in (0.3, 0.74):  # ribs across the underside
        tt = t0 + (t1 - t0) * u
        cut(k, "Primary", B(tt, 0.02), SIDE, B.down(tt), -B.out(tt), w - 0.25, 0.5, 0.42)
        for y in (-w * 0.55, 0, w * 0.55):
            bolt(t, B(tt, 0.02, y, -0.42), -B.out(tt), 0.26)


def thigh(k, t):
    mount(k, t)
    A = Axis((-12.8, 0), (-1, 6.6))
    thigh_bones(k, t, A)
    for i, (t0, t1, w) in enumerate(((0.0, 0.46, 3.2), (0.5, 0.97, 3.55))):
        shelf_piece(k, t, CAP, t0, t1, w, 13 + i * 6, 2, i == 0)
    # snow crystals on the thigh's back
    for i, (tt, high, r) in enumerate(((0.24, 2.0, 0.9), (0.66, 2.5, 1.05), (0.86, 1.6, 0.75))):
        o = CAP.out(tt)
        rock(k, "Secondary", CAP(tt, 1.0, (i - 1) * 1.1, high * 0.5), o, -CAP.down(tt), high * 0.75, r, r, 80 + i, 0.15, 5)
        ring_(k, "Primary", CAP(tt, 1.0, (i - 1) * 1.1, 0.9), o, r * 1.2, 0.45, 5)
    for x, y, long in ((-10.4, 2.6, 2.6), (-8.0, -2.7, 3.2), (-5.4, 2.7, 2.4)):
        tt = (x + 11.0) / 9.0
        icicle(k, CAP(tt, 0.1, y), long, 0.62)


def shin(k, t):
    shin_bones(k, t, "Primary", "Secondary")
    cuts = ((0.0, 0.17, 2.7), (0.19, 0.38, 3.9), (0.4, 0.6, 4.3), (0.62, 0.81, 3.75), (0.83, 1.0, 2.9))
    for i, (t0, t1, w) in enumerate(cuts):
        shelf_piece(k, t, SHELF, t0, t1, w, 33 + i * 6, 2 if i in (1, 2) else 1, i < 4)
    # the sharp top of the shelf
    tip = SHELF(0.0, 0.62)
    d = -SHELF.down(0.02)
    rock(k, "Secondary", tip + d * 0.5, d, SHELF.out(0.02), 1.5, 1.7, 1.4, 101, 0.12, 6)
    # groups of crystals on every block, the two lowest ones too
    for tt, y, count, size, high in ((0.11, 1.1, 2, 1.05, 0.8), (0.29, -1.5, 3, 1.3, 1.05), (0.5, 1.5, 2, 1.3, 1.05), (0.715, -1.1, 3, 1.15, 0.9), (0.89, 0.6, 2, 1.0, 0.62)):
        cluster(k, SHELF, tt, y, count, size, high)
    # icicles under the blade, on both edges
    for i, (tt, long) in enumerate(((0.18, 3.4), (0.39, 4.2), (0.61, 3.4), (0.82, 2.2))):
        w = cuts[i][2]
        for s, q in ((1, 1.0), (-1, 0.75)):
            a = SHELF(tt, 0.1, s * (w + 0.35))
            icicle(k, a, long * q * 1.35, 0.8)
            icicle(k, a + SHELF.down(tt) * 1.25 + SIDE * s * 0.1, long * q * 0.8, 0.55, 4)
        icicle(t, SHELF(tt - 0.05, 0.04, 0.6), long * 0.45, 0.35, 8)
        icicle(t, SHELF(tt - 0.08, 0.04, -0.9), long * 0.35, 0.3, 8)
    # snow ledges with teeth across the back of the top block
    for tt, q, wide in ((0.035, 0.3, 2.2), (0.11, 0.02, 2.6)):
        at = SHELF(tt, q, 0, -0.3)
        cut(k, "Accent", at, SIDE, SHELF.down(tt), -SHELF.out(tt), wide, 0.55, 0.5, 0.2, 8)
        for j, y in enumerate((-0.7, 0.05, 0.75)):
            icicle(k, at + SIDE * y * wide - SHELF.out(tt) * 0.2, (2.4, 3.4, 2.0)[j], 0.55)
    # arms that carry the shelf
    for tt in (0.1, 0.34, 0.56, 0.78):
        a = SHELF(tt, 0.25)
        b = KNEE if tt < 0.2 else KNEE + SHIN * max((a - KNEE).dot(SHIN) - 1.2, 1.0)
        d = (a - b).normalized()
        cut(k, "Hardware", (a + b) / 2, d.cross(SIDE), SIDE, d, 0.85, 1.2, (a - b).length / 2, 0.3, 8)
        ring_(k, "Accent", b.lerp(a, 0.55), d, 1.55, 0.55, 7)


def foot(k, t):
    """An ice axe: a navy collar, an ice tooth and two steel picks beside it that close into one point."""
    joint(k, t, ANKLE, 2.9, 1.9, "Secondary", "Primary")
    A = Axis((12, -13.2), (13.9, -19.85))
    lathe(k, "Hardware", A(1.0), A(2.6), [(0, 1.3), (1, 1.3)], 8)
    ring_(k, "Primary", A(2.3), A.d, 1.8, 0.8, 10)
    ring_(k, "Accent", A(3.2), A.d, 1.6, 0.4, 10)
    lathe(k, "Glow", A(2.6), A(3.7), [(0, 1.35), (1, 1.2)], 8)
    lathe(k, "Secondary", A(3.4), A(A.long), [(0, 1.35), (0.22, 1.55), (0.6, 0.75), (0.64, 0.85), (1, 0.06)], 6)
    for s in (1, -1):
        way = SIDE * s
        rings = []
        for u, off, a_, b_ in ((1.8, 1.5, 0.8, 0.3), (3.4, 2.0, 1.05, 0.45), (5.2, 1.25, 0.65, 0.35), (6.5, 0.4, 0.1, 0.1)):
            c = A(u) + way * off
            rings.append([c + A.n * a_ * x + way * b_ * y for x, y in ((-1, 0), (-0.5, 0.8), (0.5, 0.8), (1, 0), (0, -0.8))])
        k.loft("Primary", FLAT, rings)
        stud(k, A(3.3) + way * 2.4, way, 0.42, "Detail")
        for u in (2.4, 4.4):
            bolt(t, A(u) + way * (2.15 if u < 3 else 1.95), way, 0.24)
    for s in (1, -1):
        cut(k, "Secondary", A(3.3) + A.n * s * 1.5, A.d, SIDE, A.n * s, 1.0, 0.75, 0.3)


def build():
    return make("ColossusSpiderLeg3", PAINTS, thigh, shin, foot)
