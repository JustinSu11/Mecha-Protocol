"""StreetShield: a shield projector of eight cobalt petals, striped and drilled in turn, on coil-overs, with a sprung emitter post."""

from kit.remake import *  # noqa: F403
from kit.tier_street import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(STREET)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Foam"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9500
# the dish from its floor to its rim, as (radius, height) of the outer skin
DISH = [(2.3, -0.2), (4.4, 0.55), (5.95, 1.75), (6.65, 3.4)]


def build():
    b = Remake("StreetShield", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    look3(b)

    def on(deg, r, z):
        a = math.radians(deg)
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def skin_z(r):
        return rad(DISH, r)

    def strip(ch, a0, a1, lift, th, pts=DISH, n=4):
        """A curved plate on the dish, from angle a0 to a1; a0 and a1 are numbers or functions of the radius."""
        rings = []
        for r, z in pts:
            lo, hi = (a(r) if callable(a) else a for a in (a0, a1))
            A = [lo + (hi - lo) * i / n for i in range(n + 1)]
            rings.append([tuple(on(a, r + lift, z - lift * 0.5)) for a in A] + [tuple(on(a, r + lift - th * 0.85, z - lift * 0.5 + th * 0.55)) for a in reversed(A)])
        p.loft(ch, FLAT, rings)

    for k in range(8):
        a = 45 * k
        strip("Primary", a - 18.5, a + 18.5, 0.0, 0.7, n=5)
        # the normal of the skin halfway up
        n_ = on(a, 0.9, -1.5).normalized()
        if k % 2 == 0:
            for s in (1, -1):
                mid = lambda r, s=s: a + s * math.degrees(0.62 / r)
                half = lambda r: math.degrees(0.33 / r)
                strip("Secondary", lambda r: mid(r) - half(r), lambda r: mid(r) + half(r), 0.12, 0.2, [(2.9, skin_z(2.9))] + DISH[1:3] + [(6.6, skin_z(6.6))], 1)
            for r in (3.4, 5.7):
                for e in (-14, 14):
                    flush(p, on(a + e, r, skin_z(r)), n_, 0.22)
        else:
            for r, hr, spread in ((3.7, 0.36, (-9, 9)), (5.1, 0.45, (-10, 10)), (6.15, 0.36, (0,))):
                for e in spread:
                    n2 = on(a + e, 1.0, -0.62 if r > 5.9 else -1.15).normalized() if r > 4.6 else on(a + e, 0.42, -1.0).normalized()
                    o = on(a + e, r, skin_z(r))
                    spun(p, "Accent", o - n2 * 0.12, o + n2 * 0.14, [(0, hr * 1.35), (1, hr * 1.2), (1, hr * 0.85), (0, hr * 0.75)], 14)
                    spun(p, "Hardware", o - n2 * 0.08, o + n2 * 0.05, [(0, hr * 0.88), (1, hr * 0.88)], 14)
        # chrome rim tube on each petal, bolted
        pipe(p, "Accent", [on(a + e, 6.45, 3.55) for e in (-19, -9.5, 0, 9.5, 19)], 0.42, 14, 1)
        for e in (-13, 13):
            spun(p, "Detail", on(a + e - 2.5, 6.45, 3.55), on(a + e + 2.5, 6.45, 3.55), [(0, 0.45), (0.2, 0.54), (0.8, 0.54), (1, 0.45)], 12)
        # rib inside, at the joint of two petals
        j = a + 22.5
        rib = [(1.6, 0.45), (2.6, 0.45), (4.3, 1.05), (5.6, 2.15), (6.15, 3.3)]
        side = on(j + 90, 0.24, 0)
        p.loft("Detail", FLAT, [[tuple(on(j, r, z) - side), tuple(on(j, r, z) + side), tuple(on(j, r - 0.35, z + 0.65) + side), tuple(on(j, r - 0.35, z + 0.65) - side)] for r, z in rib])
        # struts: coil-overs under the striped petals, chrome push tubes under the drilled ones
        if k % 2 == 0:
            coilover(p, on(a, 2.7, -4.8), on(a, 4.9, 0.0), 0.66)
        else:
            pipe(p, "Accent", [on(a, 2.0, -4.7), on(a, 4.6, 0.0)], 0.34, 14, 1)
            spun(p, "Detail", on(a, 2.95, -3.0), on(a, 3.65, -1.75), [(0, 0.44), (0.2, 0.58), (0.8, 0.58), (1, 0.44)], 12)
            lugs = on(a + 90, 0.55, 0)
            spun(p, "Hardware", on(a, 4.6, 0.05) - lugs, on(a, 4.6, 0.05) + lugs, [(0, 0.42), (0.2, 0.55), (0.8, 0.55), (1, 0.42)], 10)
    # the dark inside: floor of the dish and two chrome ribs around it
    p.turned("Hardware", (0, 0, 0), (0, 0, 1), [(-0.35, 0.1), (-0.3, 2.3), (0.55, 4.4), (1.75, 5.85), (2.1, 5.7), (1.15, 4.0), (0.55, 1.7), (0.55, 0.1)], 32)
    for r, z in ((3.45, 0.85), (5.0, 1.85)):
        pipe(p, "Accent", [on(a, r, z) for a in range(0, 361, 12)], 0.2, 8, 1)
    # emitter post: thick, with a spring round it, fins and a blunt cobalt nose
    spun(p, "Hardware", (0, 0, 0.2), (0, 0, 6.0), [(0, 1.15), (1, 1.1)], 16)
    spun(p, "Detail", (0, 0, 0.3), (0, 0, 1.3), [(0, 2.1), (0.7, 2.0), (1, 1.5)], 20)
    coil(p, "Ivory", (0, 0, 1.45), (0, 0, 3.8), 1.5, 4, 0.24, 6, 12)
    for z in (4.0, 4.65, 5.3):
        spun(p, "Accent", (0, 0, z), (0, 0, z + 0.36), [(0, 1.3), (0.25, 1.95), (0.75, 1.95), (1, 1.3)], 24)
    spun(p, "Primary", (0, 0, 5.75), (0, 0, 6.85), [(0, 1.3), (0.15, 1.75), (0.7, 1.75), (1, 1.35)], 24)
    spun(p, "Accent", (0, 0, 6.8), (0, 0, 7.0), [(0, 0.9), (1, 0.75)], 20)
    for a in range(0, 360, 60):
        flush(p, on(a, 1.15, 6.85), Z, 0.18)
    # neck with a V-band, and the foot
    spun(p, "Hardware", (0, 0, -5.4), (0, 0, 0.1), [(0, 2.4), (0.2, 1.8), (0.8, 1.8), (1, 2.6)], 24)
    for z in (-3.7, -1.5):
        vband(p, (0, 0, z), Z, 1.85, 0.75)
    spun(p, "Primary", (0, 0, -6.3), (0, 0, -4.8), [(0, 3.5), (0.2, 3.75), (0.7, 3.75), (1, 2.9)], 28)
    p.slab("Hardware", frame((0, 0, -7.0), X, Y), box(-5.2, -5.2, 5.2, 5.2, 2.2), 0.5, 0.14)
    p.slab("Detail", frame((0, 0, -6.55), X, Y), box(-4.5, -4.5, 4.5, 4.5, 1.9), 0.3, 0.08)
    for a in range(0, 360, 45):
        flush(p, on(a + 22.5, 4.25, -6.2), Z, 0.34)
    for a in (45, 135, 225, 315):
        d = on(a, 1, 0)
        louvres(p, face(on(a, 3.85, -5.65), (-d.y, d.x, 0), Z, d), 2.4, 1.2, 2, "Secondary")
    for a in (0, 90, 180):
        anline(p, [on(a + 14, 4.4, -6.0), on(a + 30, 4.6, -4.6), on(a + 30, 3.2, -3.0), on(a + 22, 2.0, -3.0)], 0.27)
    # polished pipe on the fourth side of the foot, heat tinted tips
    pipe(p, "Accent", [on(a, 4.7, -5.75) for a in range(240, 301, 12)], 0.55, 14, 1)
    for a, s in ((240, -1), (300, 1)):
        t = on(a + s * 90, 1, 0)
        pipetip(p, on(a, 4.7, -5.75) - t * 0.1, t, 2.0, 0.6)
    return b
