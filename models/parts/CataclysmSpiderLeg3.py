"""Rift Crawler: a spider leg of dark red rock that is split over glowing cracks, banded in iron around a molten core, with broken stones that circle it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmSpiderLeg import bone, frame_
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, bolt, collar, cuff, drum, lathe,
    line, make, saddle, shin_rams, sized, spike)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#8a2a20",  # dark red rock
    Secondary="#3b2326",  # burnt basalt
    Gold="#d98a34",  # hot copper
    Ivory="#a8624a",  # broken face of the rock
    Hardware="#151214",
    Detail="#857a78",
    Glow="#ff540e",
)
GLOW = "#ff540e"
PLAIN = 9000
SHINE = dict(Primary=(0.05, 0.7), Secondary=(0.15, 0.6), Gold=(0.9, 0.3), Ivory=(0.0, 0.7), Hardware=(0.55, 0.38), Detail=(0.85, 0.34))

# The cut of a rock: (out of the bend, across), with flat flanks.
CUT = [(-1.0, -0.6), (-0.6, -1.0), (0.45, -1.0), (0.95, -0.6), (1.1, 0.05), (0.9, 0.62), (0.4, 1.0), (-0.65, 1.0), (-1.0, 0.55)]


def chunk(q, t, at, sizes, t0, t1, ch="Primary", seed=1, flip=1, crack=True, plate="Secondary", band=None, back=False):
    """One broken block of rock along a path: ragged ends, flat flanks with a raised flake and a glowing crack on each, a
    ridge of broken stone on its back, and an iron band with copper bolts if asked for."""
    dice = random.Random(seed)

    def ways(u):
        c, d = at(u)
        n = d.cross(SIDE).normalized() * flip
        a, b = sized(sizes, u)
        return c, d, n, a, b

    span = t1 - t0
    us = [t0, t0 + span * 0.14, t0 + span * 0.5, t0 + span * 0.82, t1]
    ks = [0.72, 1.04, 0.94, 1.1, 0.74]
    rings = []
    for i, (u, k) in enumerate(zip(us, ks)):
        c, d, n, a, b = ways(u)
        end = i in (0, 4)
        rings.append([tuple(c + n * x * a * k * dice.uniform(0.9, 1.08) + SIDE * y * b * k + d * (dice.uniform(-0.7, 0.7) if end else 0)) for x, y in CUT])
    q.loft(ch, FLAT, rings)

    def flank(x, f, s, lift=0.0):
        """A point on a flank: x across the side view (-1 to 1), f along the rock (0 to 1)."""
        u = t0 + span * f
        c, d, n, a, b = ways(u)
        i = max(j for j in range(4) if us[j] <= u + 1e-6)
        k = ks[i] + (ks[i + 1] - ks[i]) * (u - us[i]) / (us[i + 1] - us[i])
        return c + n * x * a * k + SIDE * s * (b * k + lift)

    for s in (1, -1):
        if crack:
            pts = [flank(x, f, s, 0.04) for f, x in ((0.08, 0.3), (0.28, -0.05), (0.45, 0.22), (0.66, -0.12), (0.92, 0.12))]
            pipe(q, "Glow", pts, lambda w: 0.14 + 0.3 * math.sin(math.pi * (0.12 + 0.76 * w)), 4, 1)
            twig = [flank(0.22, 0.45, s, 0.04), flank(0.6, 0.56, s, 0.04), flank(0.85, 0.5, s, 0.0)]
            pipe(t, "Glow", twig, lambda w: 0.24 - 0.14 * w, 4, 1)
        # a flake of stone that stands proud on each side of the crack
        for shape, c2 in ((((0.18, -0.85), (0.5, -0.72), (0.64, -0.3), (0.36, -0.25)), plate),
                          (((0.48, 0.5), (0.88, 0.42), (0.82, -0.5), (0.58, -0.3)), "Ivory")):
            low = [flank(x, f, s, -0.15) for f, x in shape]
            high = [flank(x, f, s, 0.42) for f, x in shape]
            mid = sum(high, Vector()) / 4
            q.loft(c2, FLAT, [[tuple(p) for p in low], [tuple(p.lerp(mid, 0.16)) for p in high]])
        for f, x in ((0.3, -0.55), (0.7, 0.6)):
            bolt(t, flank(x, f, s, 0.36), SIDE * s, 0.26, "Gold")
    if back:
        # The back and outer face, split too: a glowing crack down the middle with broken plates of darker rock beside it.
        def top(f, y, lift=0.0):
            u = t0 + span * f
            c, d, n, a, b = ways(u)
            i = max(j for j in range(4) if us[j] <= u + 1e-6)
            k = ks[i] + (ks[i + 1] - ks[i]) * (u - us[i]) / (us[i + 1] - us[i])
            if n.x + n.z > 0:  # the keel of the cut looks outward
                high = 1.1 - 0.15 * (abs(y - 0.05) / 0.6) if -0.6 <= y <= 0.62 else 0.95 - 0.4 * (abs(y) - 0.6) / 0.4
            else:  # the block runs the other way, and its flat floor is the face on top
                high, n = 1.0 if abs(y) <= 0.6 else 1.0 - 0.4 * (abs(y) - 0.6) / 0.4, -n
            return c + n * (high * a * k * 1.04 + lift) + SIDE * y * b * k

        pts = [top(f, y, 0.06) for f, y in ((0.06, -0.05), (0.24, 0.24), (0.44, -0.18), (0.62, 0.2), (0.8, -0.14), (0.95, 0.08))]
        pipe(q, "Glow", pts, lambda w: 0.2 + 0.28 * math.sin(math.pi * (0.12 + 0.76 * w)), 4, 1)
        for shape, c2 in ((((0.08, -0.86), (0.5, -0.9), (0.42, -0.26), (0.14, -0.32)), "Ivory"),
                          (((0.28, 0.3), (0.66, 0.34), (0.76, 0.86), (0.34, 0.8)), "Secondary"),
                          (((0.6, -0.84), (0.94, -0.68), (0.88, -0.2), (0.64, -0.28)), "Secondary")):
            low = [top(f, y, -0.2) for f, y in shape]
            high = [top(f, y, 0.68) for f, y in shape]
            mid = sum(high, Vector()) / 4
            q.loft(c2, FLAT, [[tuple(p) for p in low], [tuple(p.lerp(mid, 0.14)) for p in high]])
            n = ways(t0 + span * shape[0][0])[2]
            bolt(t, mid, n if n.x + n.z > 0 else -n, 0.26, "Gold")
    # broken stone along the back
    for i, f in enumerate((0.3, 0.68)):
        u = t0 + span * f
        c, d, n, a, b = ways(u)
        root = c + n * a * 0.92 + SIDE * (b * 0.25 if i else -b * 0.25)
        spike(q if i else t, "Secondary" if i else "Ivory", root, n - d * 0.5, min(2.0, a * 0.8), min(0.75, a * 0.32), 4, None)
        for s in (1, -1):
            spike(t, "Ivory", c + n * a * 0.75 + SIDE * s * b * 0.72, n + SIDE * s * 0.7 + d * 0.3, 1.0, 0.34, 4, None)
    if band:
        u = t0 + span * band
        c, d, n, a, b = ways(u)
        hoop_ = [[tuple(c + d * w + n * x * a * 1.14 + SIDE * y * b * 1.13) for x, y in CUT] for w in (-0.45, 0.45)]
        q.loft("Hardware", FLAT, hoop_)
        for s in (1, -1):
            for x in (-0.45, 0.35):
                bolt(q, c + n * x * a * 1.14 + SIDE * s * b * 1.12, SIDE * s, 0.32, "Gold")
        bolt(q, c + n * a * 1.24, n, 0.34, "Detail")


def magma(q, t, at, sizes, ribs, flip=1):
    """The molten core under the rock, with black ribs round it where it shows."""
    rings = []
    for i in range(9):
        c, d = at(i / 8)
        n = d.cross(SIDE).normalized() * flip
        a, b = sized(sizes, i / 8)
        rings.append([tuple(c + n * x * a + SIDE * y * b) for x, y in CUT])
    q.loft("Glow", FLAT, rings)
    for u in ribs:
        c, d = at(u)
        n = d.cross(SIDE).normalized() * flip
        a, b = sized(sizes, u)
        q.loft("Hardware", FLAT, [[tuple(c + d * w + n * x * a * 1.2 + SIDE * y * b * 1.2) for x, y in CUT] for w in (-0.26, 0.26)])
        for s in (1, -1):
            bolt(t, c + SIDE * s * b * 1.18, SIDE * s, 0.24, "Detail")


def crust(q, at, sizes):
    """Slabs of black crust that float on the molten core, so that only cracks of light show between them."""
    dice = random.Random(17)
    for i, u in enumerate((0.04, 0.165, 0.295, 0.43, 0.57, 0.715, 0.855)):
        c, d = at(u)
        n = d.cross(SIDE).normalized()
        a, b = sized(sizes, u)
        for s in (1, -1):
            shape = [(x + dice.uniform(-0.2, 0.2), y + dice.uniform(-0.2, 0.2)) for x, y in ((-0.7, -0.75), (0.45, -0.55), (0.8, 0.3), (-0.1, 0.8), (-0.8, 0.25))]
            low = [c + d * w * 0.95 + n * x * a * 0.95 + SIDE * s * (b - 0.1) for x, w in shape]
            high = [c + d * w * 0.7 + n * x * a * 0.7 + SIDE * s * (b + 0.35) for x, w in shape]
            q.loft("Secondary" if (i + s) % 3 else "Primary", FLAT, [[tuple(p) for p in low], [tuple(p) for p in high]])


def stone(q, at, r, seed):
    """A loose stone, split in two over its own light."""
    dice = random.Random(seed)
    at = Vector(at)
    tilt = Matrix.Rotation(dice.uniform(-0.8, 0.8), 3, "Y") @ Matrix.Rotation(dice.uniform(-0.7, 0.7), 3, "X")
    around = [(math.cos(TAU * i / 6) * dice.uniform(0.6, 1.4), math.sin(TAU * i / 6) * dice.uniform(0.6, 1.4)) for i in range(6)]

    def ring_(z, k, lean=0.0, rough=0.0):
        return [tuple(at + tilt @ Vector((x * r * k + lean, y * r * k, (z + dice.uniform(-rough, rough)) * r))) for x, y in around]

    # a jagged top and a longer point under it, with the light in the split between them
    q.loft("Primary", FLAT, [ring_(0.14, 0.95), ring_(0.55, 1.05, 0.1, 0.22), ring_(1.2, 0.2, 0.35 * r)])
    q.loft("Glow", FLAT, [ring_(-0.16, 0.82), ring_(0.18, 0.82)])
    q.loft("Secondary", FLAT, [ring_(-1.35, 0.14, -0.3 * r), ring_(-0.6, 0.9, 0.0, 0.2), ring_(-0.12, 0.98)])


CROWN = line([(6.0, 6.2), (4.4, 10.2), (1.6, 13.4), (-2.0, 15.4), (-6.4, 15.8)], 8)
CROWN_SIZES = [(2.3, 2.2), (3.1, 3.0), (3.0, 2.9), (2.3, 2.2), (0.8, 0.9)]
OUTER = line([(9.4, 4.0), (11.2, 0.2), (11.7, -4.6), (11.5, -10.4)], 8)
OUTER_SIZES = [(1.5, 1.9), (2.1, 2.7), (2.0, 2.6), (1.4, 1.8)]
INNER = line([(4.5, 2.4), (6.6, -2.0), (8.3, -6.0), (9.5, -8.8)], 8)
INNER_SIZES = [(1.3, 1.8), (1.7, 2.3), (1.5, 2.1), (1.1, 1.6)]
CORE = line([(3.0, 9.4), (6.4, 4.8), (9.6, -2.0), (10.8, -9.0)], 8)


def stones(q):
    for i, (x, y, z, r) in enumerate((
        (-7.8, 2.6, 12.0, 0.95), (-2.4, -3.9, 18.4, 0.9), (7.6, 3.4, 13.6, 1.15), (9.0, -3.6, 9.4, 1.0), (13.0, 2.8, 5.0, 0.9),
        (2.2, -4.0, 3.4, 0.85), (3.6, 4.0, -2.0, 0.95), (6.4, -3.8, -8.0, 0.85), (-0.6, 4.2, 14.8, 0.6),
    )):
        stone(q, (x, y, z), r * 1.05, i + 3)


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 1.8 + RISE * 1.1, HIP + WAY * 6.6 + RISE * 2.0, HIP + WAY * 11.8 + RISE * 1.1])
    sizes = [(1.8, 2.0), (3.0, 3.2), (1.8, 2.0)]
    magma(q, t, at, [(1.1, 1.2), (1.9, 2.0), (1.1, 1.2)], (0.5,), -1 if RISE.dot(at(0.5)[1].cross(SIDE)) < 0 else 1)
    flip = -1 if RISE.dot(at(0.5)[1].cross(SIDE)) < 0 else 1
    chunk(q, t, at, sizes, 0.0, 0.44, "Primary", 11, flip, band=0.42, back=True)
    chunk(q, t, at, sizes, 0.57, 1.0, "Primary", 12, flip, back=True)
    stone(q, HIP + WAY * 6.4 + RISE * 7.2 + SIDE * 2.0, 1.0, 31)
    stone(q, HIP + WAY * 9.2 - RISE * 5.4 - SIDE * 3.0, 0.85, 32)


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary")
    for s in (1, -1):
        collar(q, "Glow", KNEE + SIDE * s * 4.1, SIDE, 1.9, 0.35, 12)
    bone(q, t)
    shin_rams(q)
    magma(q, t, CORE, [(1.1, 1.4), (1.5, 1.8), (1.4, 1.7), (0.9, 1.2)], (0.1, 0.23, 0.36, 0.5, 0.64, 0.79, 0.92))
    crust(q, CORE, [(1.1, 1.4), (1.5, 1.8), (1.4, 1.7), (0.9, 1.2)])
    magma(q, t, lambda u: CROWN(u * 0.84), [(1.0, 1.1), (1.6, 1.7), (1.6, 1.7), (1.2, 1.3), (0.7, 0.8)], (0.4, 0.82))
    # the hooked crown over the knee: three blocks
    chunk(q, t, CROWN, CROWN_SIZES, 0.0, 0.31, "Primary", 1, band=0.55, back=True)
    chunk(q, t, CROWN, CROWN_SIZES, 0.37, 0.66, "Primary", 2, back=True)
    chunk(q, t, CROWN, CROWN_SIZES, 0.72, 0.93, "Secondary", 3, plate="Primary", band=0.2)
    tip, d = CROWN(0.9)
    spike(q, "Secondary", tip, d + V(0, 0, -0.35), 2.6, 0.85, 5, None)
    # the outer slab and the inner one, split apart
    chunk(q, t, OUTER, OUTER_SIZES, 0.0, 0.29, "Secondary", 4, plate="Primary")
    chunk(q, t, OUTER, OUTER_SIZES, 0.35, 0.69, "Primary", 5, band=0.5, back=True)
    chunk(q, t, OUTER, OUTER_SIZES, 0.75, 1.0, "Primary", 6, back=True)
    chunk(q, t, INNER, INNER_SIZES, 0.02, 0.45, "Primary", 7, band=0.7)
    chunk(q, t, INNER, INNER_SIZES, 0.53, 1.0, "Secondary", 8, plate="Primary")
    for a, b in ((KNEE + V(0.2, 0, 1.6), CROWN(0.14)[0]), (KNEE + V(0.6, 0, 0.6), CROWN(0.45)[0]), (KNEE + SHIN * 4.2, INNER(0.14)[0]),
                 (KNEE + SHIN * 12.3, INNER(0.62)[0]), (KNEE + SHIN * 19.5, INNER(0.95)[0]), (CORE(0.3)[0], OUTER(0.2)[0]),
                 (CORE(0.66)[0], OUTER(0.55)[0]), (CORE(0.95)[0], OUTER(0.88)[0])):
        saddle(q, t, a, b, 0.75)
    cuff(q, t, "Secondary")
    stones(q)


def foot(q, t):
    """The ankle, and a ribbed iron stake between four fangs of rock."""
    drum(q, t, ANKLE, 1.85, 3.0, "Primary")
    d = (TIP - ANKLE).normalized()
    out = V(-d.z, 0, d.x)
    long = (TIP - ANKLE).length - 0.1
    pipe(q, "Hardware", [ANKLE + d * 0.3, ANKLE + d * 4.0, ANKLE + d * long], lambda u: (1.35, 1.1, 0.08)[round(u * 2)], 8, 1)
    for u, r in ((2.0, 1.85), (3.35, 1.6), (4.6, 1.3)):
        collar(q, "Hardware", ANKLE + d * u, d, r, 0.6, 10)
        collar(q, "Glow", ANKLE + d * (u + 0.5), d, r * 0.72, 0.4, 10)
        collar(t, "Gold", ANKLE + d * (u - 0.36), d, r * 0.9, 0.2, 10)
    for way, ch, far in ((out, "Primary", 5.4), (-out, "Secondary", 4.6), (SIDE, "Primary", 4.2), (-SIDE, "Primary", 4.2)):
        side = d.cross(way).normalized()
        rings = []
        for u, off, w, th in ((0.9, 1.5, 0.6, 0.35), (2.2, 1.95, 1.0, 0.55), (3.6, 1.55, 0.6, 0.45), (far, 0.6, 0.06, 0.05)):
            p = ANKLE + d * u + way * off
            rings.append([tuple(p + side * w * x + way * th * y) for x, y in ((-1, -0.2), (-0.4, 0.8), (0.3, 1.0), (1, 0.1), (0.2, -0.9))])
        q.loft(ch, FLAT, rings)
        pipe(q, "Glow", [ANKLE + d * u + way * off for u, off in ((1.5, 1.9), (2.4, 2.15), (3.4, 1.75))], 0.18, 4, 1)


def build():
    return make("CataclysmSpiderLeg3", PAINTS, SHINE, thigh, shin, foot)
