"""Choir Crawler: a spider leg whose hooked blade is two tall pearl wings, rose gold inside, with a blue light and a row of organ pipes between them.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The long wings come from GodSpiderLeg."""

from kit.remake import *  # noqa: F403
from parts.GodSpiderLeg import SHINE, wing
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, bolt, collar, cuff, drum,
    lathe, line, make, point, rim, rod, saddle, shell_, shin_rams, sized, spine, thigh_frame)

GRADE = "God"
PAINTS = dict(
    Primary="#ece7e3",  # pearl
    Secondary="#a9b4c6",  # the blue shade of pearl
    Gold="#d28a6c",  # rose gold
    Hardware="#17191c",
    Detail="#767f8b",
    Glow="#0a84ff",
)
GLOW = "#0a84ff"
PLAIN = 9000

BLADE = line([(0.2, 10.4), (3.4, 6.6), (6.0, 2.4), (8.4, -2.4), (10.4, -7.0), (11.6, -10.2)], 8)
SIZES = [(1.6, 2.0), (2.2, 3.0), (2.4, 3.2), (2.2, 3.0), (1.8, 2.3), (1.5, 1.4)]
# The feathers of a wing, from the ground up: root, tip and half width in the side view, and how far from the middle.
FEATHERS = [
    ((10.2, -9.0), (13.6, -3.4), 1.15, 3.0),
    ((8.6, -5.6), (12.6, 1.8), 1.4, 3.45),
    ((6.8, -1.8), (11.0, 6.8), 1.55, 3.2),
    ((4.8, 2.4), (8.8, 11.6), 1.7, 3.75),
    ((2.8, 6.4), (5.4, 16.0), 1.75, 3.5),
    ((1.4, 9.0), (1.2, 19.0), 1.7, 4.25),
    ((0.6, 9.0), (-5.0, 19.4), 1.45, 4.9),
]


def feather(q, t, root, tip, wide, y, s, thick=0.3, rim_to=None):
    """One pearl feather of a wing: a pointed vane with a rose gold quill, a blue grey covert on the outside and a rose gold
    lining on the inside."""
    a, b = V(root[0], s * y, root[1]), V(tip[0], s * y, tip[1])
    d = (b - a).normalized()
    n = d.cross(SIDE).normalized()
    if n.x < 0:
        n = -n
    long = (b - a).length

    def at(u, x=0.0, h=0.0):
        return a.lerp(b, u) + n * (x * wide + math.sin(math.pi * u) * 0.6) + SIDE * s * h

    def loft(ch, stations, h0, h1):
        rings = []
        for u, x0, x1 in stations:
            rings.append([tuple(at(u, x0, h0)), tuple(at(u, x0 * 0.75, h1)), tuple(at(u, x1 * 0.75, h1)), tuple(at(u, x1, h0))])
        q.loft(ch, FLAT, rings)

    loft("Primary", ((0.0, -0.4, 0.4), (0.3, -1.0, 0.9), (0.68, -0.85, 0.95), (1.0, -0.04, 0.04)), -thick, thick)
    loft("Secondary", ((0.02, -0.34, 0.5), (0.26, -0.7, 0.68), (0.5, -0.5, 0.56), (0.66, -0.06, 0.06)), thick - 0.1, thick + 0.34)
    loft("Gold", ((0.1, -0.3, 0.3), (0.34, -0.5, 0.5), (0.7, -0.4, 0.4), (0.88, -0.05, 0.05)), -thick + 0.1, -thick - 0.3)
    # the blue light that shines out from between the two layers
    pipe(t if rim_to else q, "Glow", [at(u, 0.34, thick + 0.06) for u in (0.12, 0.34, 0.56)], lambda u: 0.34 - 0.12 * u, 4, 1)
    for h, to in ((thick + 0.42, q), (-thick - 0.36, t)):
        pipe(to, "Gold", [at(u, 0.0, h) for u in (0.04, 0.44, 0.84)], lambda u: 0.27 - 0.17 * u, 3, 1)
    for x in (-1, 1):
        pipe((q if x > 0 and not rim_to else t), "Gold", [at(0.02, x * 0.4), at(0.3, x * (0.96 if x < 0 else 0.86)), at(0.68, x * (0.82 if x < 0 else 0.92)), at(0.98, x * 0.08)] if x > 0 else [at(0.02, -0.4), at(0.3, -0.96), at(0.68, -0.82)], lambda u: 0.24 - 0.12 * u, 3, 1)
    bolt(t, at(0.14, 0.0, thick + 0.55), SIDE * s, 0.26, "Gold")
    for u in (0.55, 0.74):  # barbs, close up only
        for x in (-1, 1):
            beam(t, "Secondary", at(u - 0.05, 0.0, thick + 0.12), at(u + 0.1, x * 0.62, thick + 0.12), 0.16, 0.14, 0.04)


def wings(q, t):
    for s in (1, -1):
        for root, tip, wide, y in FEATHERS:
            feather(q, t, root, tip, wide, y, s)
        # the arm of the wing, which holds every quill
        roots = [V(r[0], s * (y - 0.1), r[1]) for r, _, _, y in FEATHERS[:6]]
        pipe(q, "Gold", roots, 0.55, 4, 1)
        for i, p in list(enumerate(roots))[::2]:
            collar(t, "Hardware", p, roots[min(i + 1, 5)] - roots[max(i - 1, 0)], 0.82, 0.8, 7)
        # two stays from the bone to the arm
        for i in (1, 3):
            p = roots[i]
            foot_ = KNEE + SHIN * max(1.0, (p - KNEE).dot(SHIN))
            foot_ = V(foot_.x, s * 0.8, foot_.z)
            rod(q, "Hardware", foot_, p, 0.48, 6)
            collar(t, "Gold", foot_.lerp(p, 0.55), p - foot_, 0.78, 0.55, 6)


def pipes(q, t):
    """The choir: a row of organ pipes on the outer side of the light, each with a lit mouth."""
    for i, (tt, long) in enumerate(((0.1, 3.2), (0.22, 4.4), (0.35, 5.0), (0.49, 4.4), (0.63, 3.8), (0.76, 3.2), (0.89, 2.4))):
        c, d = BLADE(tt)
        n = d.cross(SIDE).normalized()
        way = (n - d * 0.55).normalized()
        y = 0.8 if i % 2 else -0.8
        a = c + SIDE * y + n * 0.6
        b = a + way * long
        lathe(q, "Primary", a, b, [(0, 0.66), (1, 0.66)], 6)
        for f, ch, r in ((0.34, "Gold", 0.9), (0.96, "Gold", 0.98)):
            collar(q if f > 0.5 else t, ch, a.lerp(b, f), way, r, 0.55, 6)
        collar(q, "Glow", b + way * 0.34, way, 0.6, 0.24, 6)
        bolt(t, a.lerp(b, 0.65) + SIDE * (1 if y > 0 else -1) * 0.66, SIDE * (1 if y > 0 else -1), 0.24, "Gold")


def bells(q, t):
    """On each side of the knee a rose gold bell with the light in its mouth."""
    for s in (1, -1):
        e = KNEE + SIDE * s * 4.3
        out = SIDE * s
        lathe(q, "Gold", e, e + out * 1.35, [(0, 1.0), (0.45, 1.25), (0.82, 1.9), (1, 2.5)], 10)
        lathe(q, "Glow", e + out * 1.2, e + out * 1.5, [(0, 1.95), (1, 1.6)], 10)
        for i in range(3):  # bars across the mouth
            a = math.pi * i / 3 + 0.3
            w = V(math.cos(a), 0, math.sin(a)) * 2.2
            rod(q, "Gold", e + out * 1.55 - w, e + out * 1.55 + w, 0.24, 4)
        lathe(q, "Primary", e + out * 1.4, e + out * 1.7, [(0, 0.75), (1, 0.4)], 8)
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            bolt(t, e + out * 1.42 + V(math.cos(a), 0, math.sin(a)) * 2.15, out, 0.22, "Gold")


def shin(q, t):
    drum(q, t, KNEE, 2.9, 3.6, "Primary")
    bells(q, t)
    spine(q, t, gap=3.1)
    shin_rams(q)
    core = shell_(q, "Glow", BLADE, SIZES, 0.02, 0.97, 0.9, flare=1.04, n=7)
    for i, tt in enumerate((0.14, 0.28, 0.42, 0.56, 0.7, 0.84, 0.94)):
        rim(t if tt in (0.28, 0.56, 0.94) else q, core, tt, 1.1, 0.36, "Gold" if i % 2 == 0 else "Detail")
    for u in (-0.84, 0.84):
        pipe(q, "Secondary", [core(0.03 + 0.93 * i / 9, u, 0.06)[0] for i in range(10)], 0.3, 3, 1)
    pipe(q, "Gold", [core(0.04 + 0.9 * i / 7, 0.0, 0.1)[0] for i in range(8)], 0.34, 4, 1)
    pipes(q, t)
    wings(q, t)
    # the lower pair of long rose gold pinions under the knee
    for s in (1, -1):
        pts = [V(5.6, s * 3.0, -2.0), V(1.0, s * 4.4, 3.0), V(-3.4, s * 4.9, 9.4), V(-8.8, s * 5.2, 11.8)]
        wing(q, t, pts, [0.4, 1.2, 1.1, 0.06], 0.38, "Gold", "Primary", "Secondary", ribs=(0.3, 0.6), glow=False)
        p = line(pts, 9)(0.1)[0]
        foot_ = KNEE + SHIN * max(1.0, (p - KNEE).dot(SHIN))
        rod(q, "Hardware", V(foot_.x, s * 0.8, foot_.z), p, 0.45, 6)
    for a, tt in ((KNEE + V(0.6, 0, 1.0), 0.14), (KNEE + SHIN * 8.0, 0.45), (KNEE + SHIN * 15.0, 0.72), (KNEE + SHIN * 20.0, 0.91)):
        c, d = BLADE(tt)
        saddle(q, t, a, c - d.cross(SIDE).normalized() * sized(SIZES, tt)[1] * 0.3, 0.8)
    cuff(q, t, "Primary", "Gold")


def thigh(q, t):
    thigh_frame(q, t)
    at = line([HIP + WAY * 1.6 + RISE * 1.0, HIP + WAY * 6.4 + RISE * 1.7, HIP + WAY * 12.0 + RISE * 0.9])
    sizes = [(1.4, 1.2), (2.4, 2.0), (2.2, 1.8), (1.4, 1.2)]
    core = shell_(q, "Glow", at, sizes, 0.04, 0.95, 0.85, flare=1.04, n=2)
    for tt in (0.22, 0.5, 0.78):
        rim(q, core, tt, 1.12, 0.34, "Gold")
    # three rows of small wings over the light, each lying on the next
    for i, (u0, lift) in enumerate(((2.6, 2.5), (6.2, 3.1), (9.8, 2.6))):
        for s in (1, -1):
            a = HIP + WAY * (u0 + 2.6) + RISE * (lift - 0.8)
            b = HIP + WAY * (u0 - 2.4) + RISE * (lift + 1.5)
            feather(q, t, (a.x, a.z), (b.x, b.z), 1.35, 1.5 + 0.55 * (i % 2), s, rim_to=t)
        a = HIP + WAY * (u0 + 2.6) + RISE * (lift - 0.8)
        p = at((u0 + 1.4) / 13)[0]
        rod(q, "Hardware", p - SIDE * 2.0, p + SIDE * 2.0, 0.4, 6)
        for s in (1, -1):
            rod(t, "Gold", p + SIDE * s * 1.5, a.lerp(HIP + WAY * (u0 - 2.4) + RISE * (lift + 1.5), 0.25) + SIDE * s * (1.5 + 0.55 * (i % 2)), 0.34, 5)
    # two long pinions on the flanks that end in points behind the hip
    for s in (1, -1):
        a, m, b = [HIP + WAY * u + RISE * h + SIDE * s * y for u, h, y in ((11.4, -0.4, 3.0), (6.4, 0.2, 4.4), (0.4, 3.6, 5.2))]
        wing(q, t, [a, m, b], [0.5, 1.2, 1.1, 0.06], 0.38, "Primary", "Gold", "Gold", ribs=(0.32, 0.62), glow=True)
        for f in (7.0, 10.6):
            end = line([a, m, b], 9)(1 - (f - 1) / 12)[0]
            rod(q, "Hardware", HIP + WAY * f + SIDE * s * 0.8, end, 0.42, 5)


def foot(q, t):
    point(q, t, "Primary", "Secondary", "Gold", "Gold")
    for s in (1, -1):
        e = ANKLE + SIDE * s * 3.6
        lathe(q, "Gold", e, e + SIDE * s * 0.9, [(0, 1.0), (0.6, 1.4), (1, 2.1)], 10)
        lathe(q, "Glow", e + SIDE * s * 0.75, e + SIDE * s * 1.05, [(0, 1.5), (1, 1.2)], 10)
        for i in range(3):
            a = math.pi * i / 3
            w = V(math.cos(a), 0, math.sin(a)) * 1.75
            rod(q, "Gold", e + SIDE * s * 1.08 - w, e + SIDE * s * 1.08 + w, 0.22, 4)


def build():
    return make("GodSpiderLeg2", PAINTS, SHINE, thigh, shin, foot, clean=True)
