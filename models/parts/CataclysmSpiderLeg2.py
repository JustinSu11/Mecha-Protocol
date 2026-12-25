"""Tidal Crawler: a spider leg whose blade is a row of four breaking waves, deep sea teal with foam white crests, over a cold blue core, with drops of armor that circle it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmSpiderLeg import bone, crack, frame_, shed
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, belly, bolt, cheek, collar, cuff,
    drum, keel, lathe, line, make, rim, saddle, shell_, shin_rams, sized, spike, studs, vents)

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#117482",  # deep sea teal
    Secondary="#14303c",  # abyss blue
    Gold="#d6c384",  # wet sand brass
    Ivory="#e6f3f0",  # foam
    Hardware="#10161a",
    Detail="#76868c",
    Glow="#28c8ff",
)
GLOW = "#28c8ff"
PLAIN = 9000
SHINE = dict(Primary=(0.45, 0.3), Secondary=(0.55, 0.36), Gold=(0.9, 0.28), Ivory=(0.0, 0.35), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))


def wave(q, t, pts, widths, thicks, teeth=(0.3, 0.48, 0.66), bands=(0.2, 0.46), side=1):
    """A breaking wave: a curved teal blade with a foam crest on its back, spray teeth, a lit slot on both flanks and dark bands.
    `pts` run from the root to the curled tip, `widths` are half widths in the side view and `thicks` across the leg."""
    at = line(pts, 8)

    def ways(u):
        c, d = at(u)
        n = SIDE.cross(d).normalized() * side
        (a,), (b,) = sized([(w,) for w in widths], u), sized([(w,) for w in thicks], u)
        return c, d, n, a, b

    def loft(ch, shape, u0, u1, steps, k=1.0):
        rings = []
        for i in range(steps + 1):
            c, d, n, a, b = ways(u0 + (u1 - u0) * i / steps)
            rings.append([tuple(c + n * x * a * k + SIDE * y * b * k) for x, y in shape])
        q.loft(ch, FLAT, rings)

    body = [(-1.0, -0.4), (-0.55, -1.0), (0.4, -1.0), (0.7, -0.55), (0.7, 0.55), (0.4, 1.0), (-0.55, 1.0), (-1.0, 0.4)]
    loft("Primary", body, 0.0, 1.0, 10)
    # the foam crest along the back, a little narrower than the blade, and a second dark lip under it
    loft("Ivory", [(0.55, -0.72), (1.0, -0.55), (1.22, 0.0), (1.0, 0.55), (0.55, 0.72)], 0.1, 1.0, 9)
    loft("Secondary", [(0.34, -1.13), (0.6, -1.13), (0.6, 1.13), (0.34, 1.13)], 0.04, 0.78, 7)
    for s in (1, -1):
        def on(u, x, lift, s=s):
            c, d, n, a, b = ways(u)
            return c + n * x * a + SIDE * s * (b + lift)

        pipe(q, "Hardware", [on(u, -0.28, 0.0) for u in (0.08, 0.28, 0.5, 0.7)], lambda u: 0.55 - 0.25 * u, 4, 1)
        pipe(q, "Glow", [on(u, -0.28, 0.48 - 0.2 * u) for u in (0.14, 0.3, 0.46, 0.62)], lambda u: 0.27 - 0.11 * u, 4, 1)
        pipe(q if widths[1] > 1.65 else t, "Gold", [on(u, -0.86, -0.3) for u in (0.04, 0.25, 0.48, 0.7, 0.9)], lambda u: 0.26 - 0.14 * u, 3, 1)
        for u in (0.16, 0.36, 0.57):
            bolt(t, on(u, 0.17, 0.02), SIDE * s, 0.28, "Detail")
    for u in bands:
        c, d, n, a, b = ways(u)
        for du, ch, k in ((0.0, "Hardware", 1.2),):
            loft(ch, body, u - 0.035, u + 0.035, 1, k)
        bolt(t, c - n * a * 1.2, -n, 0.3, "Gold")
        for s in (1, -1):
            bolt(t, c + SIDE * s * b * 1.2, SIDE * s, 0.3, "Gold")
    for u in teeth:
        c, d, n, a, b = ways(u)
        spike(q, "Ivory", c + n * a * 1.05, n * 0.6 + d * 0.85, 1.0 + a * 0.75, 0.3 + a * 0.14, 4, None)
    for i in range(5):  # beads of foam, close up only
        u = 0.22 + i * 0.14
        c, d, n, a, b = ways(u)
        for s in (1, -1):
            spike(t, "Ivory", c + n * a * 0.9 + SIDE * s * b * 0.6, n + SIDE * s * 0.6 + d * 0.3, 0.8, 0.22, 4, None)


BLADE = line([(0.0, 7.4), (3.6, 3.4), (6.8, -0.8), (9.6, -5.8), (11.6, -10.2)], 8)
SIZES = [(1.8, 1.3), (2.6, 1.8), (2.7, 1.9), (2.4, 1.8), (1.9, 1.5)]


def trunk(q, t):
    """The stem the waves grow from: overlapping crab plates over the blue core."""
    core = shell_(q, "Glow", BLADE, SIZES, 0.03, 0.97, 0.66, flare=1.04, n=5)
    for i, (t0, t1) in enumerate(((0.02, 0.2), (0.27, 0.45), (0.52, 0.7), (0.77, 0.97))):
        rim(t, core, t1 + 0.035, 1.08, 0.3, "Detail")
        p = shell_(q, "Secondary" if i % 2 else "Primary", BLADE, SIZES, t0, t1, 1.0, flare=1.18, n=2)
        rim(q, p, t1 - (t1 - t0) * 0.09, 1.2, 0.3, "Ivory")
        studs(t, p, t0, t1, ch="Gold")
        cheek(q, t, p, t0 + 0.01, t1 - 0.04, "Primary" if i % 2 else "Secondary", 0.3, 0.86)
        crack(q, lambda a, u, h, p=p: p(a, u, h + 0.34), t0 + 0.02, t1 - 0.05, 0.58, 0.22, 3, 0.16)
        belly(t, t, p, SIZES, (t0 + t1) / 2)


def waves(q, t):
    wave(q, t, [(1.6, 3.6), (3.8, 8.2), (3.4, 12.8), (1.0, 15.9), (-3.6, 17.6)], [1.2, 2.0, 1.8, 1.1, 0.07], [1.9, 2.1, 1.6, 1.0, 0.08], (0.34, 0.52, 0.7))
    wave(q, t, [(5.0, -0.8), (8.2, 1.6), (9.7, 4.8), (9.6, 7.6), (8.0, 10.4)], [1.0, 1.7, 1.45, 0.9, 0.06], [2.1, 2.3, 1.8, 1.1, 0.08], (0.38, 0.62))
    wave(q, t, [(7.8, -5.6), (10.6, -3.6), (12.2, -0.8), (12.3, 1.8), (10.9, 4.4)], [0.95, 1.55, 1.3, 0.8, 0.06], [2.0, 2.2, 1.7, 1.0, 0.08], (0.38, 0.62))
    wave(q, t, [(10.0, -10.0), (11.8, -8.4), (12.8, -6.2), (12.9, -3.8), (11.8, -1.8)], [0.8, 1.2, 1.0, 0.65, 0.06], [1.7, 1.9, 1.4, 0.85, 0.08], (0.45,), (0.28,))


def spray(q, t):
    """Drops of armor that circle the leg."""
    for i, (x, y, z, size) in enumerate((
        (-7.4, 2.8, 14.0, 0.95), (-1.4, -3.9, 17.9, 0.9), (7.4, 3.3, 12.4, 1.0), (9.8, -3.3, 8.0, 1.05), (12.4, 3.1, 2.4, 0.95),
        (13.2, -2.8, -2.8, 0.8), (3.4, -4.3, 2.2, 0.9), (6.6, 4.1, -6.6, 0.85),
    )):
        out = V(x - 3.0, y * 2.2, z - 1.0)
        shed(q, V(x, y, z), out, V(0.5, 0, -1), size * 1.15, "Ivory" if i % 3 == 0 else "Primary", "Gold" if i % 3 == 0 else "Ivory", i + 9, t)


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 1.8 + RISE * 0.6, HIP + WAY * 6.6 + RISE * 1.1, HIP + WAY * 11.6 + RISE * 0.6])
    sizes = [(2.2, 1.7), (3.4, 2.6), (2.2, 1.7)]
    core = shell_(q, "Glow", at, sizes, 0.08, 0.94, 0.66, flare=1.04, n=2)
    for i, (t0, t1) in enumerate(((0.0, 0.3), (0.37, 0.65), (0.72, 1.0))):
        p = shell_(q, "Secondary" if i == 1 else "Primary", at, sizes, t0, t1, 1.0, n=2)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.16, 0.3, "Ivory")
        studs(t, p, t0, t1, ch="Gold")
        cheek(q, t, p, t0 + 0.03, t1 - 0.06, "Primary" if i == 1 else "Secondary")
        crack(q, lambda a, u, h, p=p: p(a, u, h + 0.34), t0 + 0.04, t1 - 0.07, 0.5, 0.2, 3, 0.16)
    # the great wave of the thigh sweeps back over the hip
    wave(q, t, [(-1.4, 7.4), (-4.6, 8.0), (-8.2, 7.2), (-11.2, 6.6), (-14.4, 7.6)], [1.3, 1.6, 1.3, 0.8, 0.07], [1.8, 1.8, 1.4, 0.9, 0.08], (0.34, 0.6), (0.24,), -1)
    for u in (0.2, 0.62):
        a = HIP + WAY * (13.6 * (0.3 if u > 0.5 else 0.75))
        saddle(q, t, a, V(*[-4.0 - 6.0 * (u > 0.5), 0, 7.4 - 0.5 * (u > 0.5)]), 0.7)


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary")
    for s in (1, -1):
        collar(q, "Glow", KNEE + SIDE * s * 4.1, SIDE, 1.9, 0.35, 12)
    bone(q, t)
    shin_rams(q)
    for a, b in ((KNEE + V(0.2, 0, -0.4), BLADE(0.1)[0]), (KNEE + SHIN * 9.1, BLADE(0.42)[0]), (KNEE + SHIN * 14.5, BLADE(0.66)[0]),
                 (KNEE + SHIN * 19.5, BLADE(0.9)[0])):
        saddle(q, t, a, b, 0.8)
    trunk(q, t)
    waves(q, t)
    cuff(q, t, "Secondary")
    spray(q, t)


def foot(q, t):
    """The ankle, and a wave that hooks down into the one point, between two small fins."""
    drum(q, t, ANKLE, 1.85, 3.0, "Primary")
    wave(q, t, [(12.0, -13.4), (13.0, -15.2), (13.7, -17.6), (14.0, -19.9)], [1.7, 1.65, 1.1, 0.06], [1.6, 1.45, 0.95, 0.06], (0.28, 0.5), (0.2,))
    d = (TIP - ANKLE).normalized()
    pipe(q, "Hardware", [ANKLE + d * 0.6, ANKLE + d * 3.6 - V(1.1, 0, 0), TIP + V(-0.3, 0, 0.5)], lambda u: (1.3, 0.9, 0.1)[round(u * 2)], 6, 1)
    for s in (1, -1):
        root = ANKLE + SIDE * s * 2.4 + V(0.2, 0, -0.8)
        pipe(q, "Ivory", [root, root + V(-0.6, s * 0.3, -1.8), root + V(0.2, s * 0.1, -3.6)], lambda u: (0.65, 0.45, 0.06)[round(u * 2)], 5, 1)


def build():
    return make("CataclysmSpiderLeg2", PAINTS, SHINE, thigh, shin, foot)
