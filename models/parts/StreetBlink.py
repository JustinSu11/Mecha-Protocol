"""StreetBlink: a jump gate of six bent cobalt covers on a dark ring, chrome pipes clamped to both faces, coil-overs under the side clamps."""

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
CZ = 1.0


def build():
    b = Remake("StreetBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    look3(b)
    ring_frame = frame((0, 0, CZ), X, Z)  # local z runs toward -y

    def on(deg, r, y=0.0):
        a = math.radians(deg)
        return V(math.cos(a) * r, y, CZ + math.sin(a) * r)

    def band(ch, r0, r1, a0, a1, y0, y1, c=0.15, n=6):
        arc(p, ch, ring_frame, r0, r1, math.radians(a0), math.radians(a1), -y1, -y0, c, n)

    # the dark ring under everything
    band("Hardware", 3.7, 5.3, 0, 180, -1.45, 1.45, 0.3, 16)
    band("Hardware", 3.7, 5.3, 180, 360, -1.45, 1.45, 0.3, 16)
    # six cobalt covers, dark joints between
    for mid in (90, 30, -30, -90, -150, 150):
        band("Primary", 4.35, 5.9, mid - 25, mid + 25, -1.9, 1.9, 0.35)
        for s in (1, -1):
            f = s * 1.9
            if mid in (90, 30, 150):
                for r0 in (5.22,):
                    band("Secondary", r0, r0 + 0.38, mid - 23.5, mid + 23.5, min(f, f + s * 0.1), max(f, f + s * 0.1), 0.04)
                for e in (-20, 20):
                    flush(p, on(mid + e, 4.55, f + s * 0.02), (0, s, 0), 0.19)
            else:
                for k in (-13, 0, 13):
                    o = on(mid + k, 5.12, f)
                    spun(p, "Accent", o - yv(s * 0.1), o + yv(s * 0.14), [(0, 0.5), (1, 0.45), (1, 0.33), (0, 0.28)], 14)
                    spun(p, "Hardware", o - yv(s * 0.05), o + yv(s * 0.04), [(0, 0.34), (1, 0.34)], 14)
                for e in (-21, 21):
                    flush(p, on(mid + e, 4.6, f + s * 0.02), (0, s, 0), 0.19)
    # hood stripes over the top and the upper shoulders, running front to back
    for mid in (90, 30, 150):
        for y0 in (-1.3, 0.3):
            band("Secondary", 5.82, 6.0, mid - 23.5, mid + 23.5, y0, y0 + 1.0, 0.04, 6)
        for e in (-19, 19):
            for y in (-1.6, 1.6):
                flush(p, on(mid + e, 5.85, y), on(mid + e, 1) - V(0, 0, CZ), 0.2)
    # polished pipe on both faces of the hole, with V-bands at the joints
    for y in (-1.72, 1.72):
        pipe(p, "Accent", [on(a, 4.05, y) for a in range(0, 361, 12)], 0.4, 10, 1)
        for a in (60, 120, -60, -120):
            t = V(-math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
            vband(p, on(a, 4.05, y), t, 0.4, 0.34)
    # joint latches on the outer side of the four free joints
    for a in (60, 120, -60, -120):
        band("Detail", 5.2, 5.75, a - 4, a + 4, -1.2, 1.2, 0.12, 2)
        for y in (-0.6, 0.6):
            flush(p, on(a, 5.76, y), on(a, 1) - V(0, 0, CZ), 0.24)
    # four short dark prongs into the hole
    for a in (45, 135, 225, 315):
        d = on(a, 1) - V(0, 0, CZ)
        spun(p, "Hardware", on(a, 4.4), on(a, 2.5), [(0, 1.0), (0.45, 0.85), (0.5, 0.62), (0.9, 0.45), (1, 0.28)], 8)
        spun(p, "Detail", on(a, 3.55), on(a, 3.15), [(0, 0.85), (0.2, 1.0), (0.8, 1.0), (1, 0.8)], 12)
    # two big clamps: jaw plates on both faces, a bridge outside, through bolts
    for s in (1, -1):
        mid = 0 if s > 0 else 180
        for y in (-1, 1):
            fr = face((0, y * 1.9, CZ), (1, 0, 0), (0, 0, 1), (0, y, 0))
            x0, x1 = sorted((s * 4.05, s * 6.75))
            p.slab("Primary", frame((0, y * 1.9, CZ), (y * -1, 0, 0), Z), box(*sorted((-y * x0, -y * x1))[:1], -1.35, sorted((-y * x0, -y * x1))[1], 1.35, 0.55), 0.6, 0.16)
            for x, z in ((4.7, 0.65), (4.7, -0.65), (6.2, 0.65), (6.2, -0.65)):
                flush(p, (s * x, y * 2.52, CZ + z), (0, y, 0), 0.27)
        p.slab("Hardware", frame((s * 5.7, -1.95, CZ), (0, 1, 0), (0, 0, 1)) if s > 0 else frame((-5.7, 1.95, CZ), (0, -1, 0), (0, 0, 1)), box(0, -1.05, 3.9, 1.05, 0.3), 0.75, 0.18)
        for y in (-1.1, 1.1):
            spun(p, "Accent", (s * 6.3, y, CZ), (s * 6.75, y, CZ), [(0, 0.55), (0.7, 0.55), (1, 0.42)], 12)
            spun(p, "Detail", (s * 6.7, y, CZ), (s * 6.98, y, CZ), [(0, 0.26), (1, 0.2)], 6)
        coilover(p, (s * 6.0, 0, -5.3), (s * 6.1, 0, -0.1), 0.66)
    # foot: dark sole plate, cobalt saddle with louvres and stripe
    p.slab("Hardware", frame((0, 0, -7.0), X, Y), box(-6.9, -3.4, 6.9, 3.4, 1.3), 0.6, 0.14)
    p.slab("Detail", frame((0, 0, -6.45), X, Y), box(-6.2, -2.8, 6.2, 2.8, 1.0), 0.3, 0.08)
    saddle = [(-4.3, -6.2), (4.3, -6.2), (4.3, -5.0), (2.6, -3.7), (-2.6, -3.7), (-4.3, -5.0)]
    p.loft("Primary", FLAT, [[(x * k, y, z) for x, z in saddle] for y, k in ((-2.55, 0.92), (-2.3, 1), (2.3, 1), (2.55, 0.92))])
    for y in (-1, 1):
        louvres(p, face((0, y * 2.55, -5.15), (1, 0, 0), (0, 0, 1), (0, y, 0)), 4.6, 1.9, 3)
        for x in (-3.0, -2.55, 2.55, 3.0):
            p.slab("Secondary", face((x, y * 2.55, -5.15), (1, 0, 0), (0, 0, 1), (0, y, 0)), box(-0.15, -0.95, 0.15, 0.95), 0.1, 0.03)
    for x in (-5.4, 5.4):
        for y in (-2.3, 2.3):
            flush(p, (x, y, -6.15), Z, 0.36)
    # side pipes along the foot, heat tinted tips
    for y, s in ((3.45, 1), (-3.45, -1)):
        pipe(p, "Accent", [(-s * 2.0, y * 0.6, -5.9), (-s * 3.0, y, -5.7), (-s * 2.0, y * 1.13, -5.7), (s * 1.0, y * 1.13, -5.7)], 0.55, 12, 4)
        pipetip(p, (s * 0.9, y * 1.13, -5.7), (s, 0, 0), 5.2, 0.62)
        vband(p, (-s * 0.4, y * 1.13, -5.7), (1, 0, 0), 0.57)
        for x in (-s * 1.8, s * 2.4):
            p.slab("Hardware", frame((x - 0.3, y * 0.62, -6.5), X, Y), box(0, -0.6, 0.6, 0.6, 0.1), 0.6, 0.08)
    # hoses from the saddle into the back of the covers
    for s in (1, -1):
        anline(p, [(s * 3.4, -2.4, -4.6), (s * 4.6, -3.4, -3.6), (s * 4.9, -3.2, -2.0), on(-35 if s > 0 else 215, 5.0, -1.9)], 0.26)
        anline(p, [(s * 2.0, 2.4, -4.3), (s * 2.4, 3.1, -3.7), on(-68 if s > 0 else 248, 4.6, 1.9)], 0.22)
    return b
