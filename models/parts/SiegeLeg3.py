"""Double Barrel: a siege mech's leg with a thigh of three keyed armor blocks on four steel posts, and two great sprung barrels side by side for a shin, on a broad square pad.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward."""

from parts.SiegeLeg import *  # noqa: F403
from parts.SiegeLeg import CH, KNEE, MESHES, XA, V  # noqa: F401

GRADE = "Siege"
PAINTS = dict(PAINT)  # noqa: F405
PLAIN = 9500


def block(q, z0, z1, y0, y1, w, ch="Secondary", under="Primary"):
    """One thick block on the posts: a dark box, a stepped slab on the front and on each flank, a rivet at every corner."""
    zm, h = (z0 + z1) / 2, z0 - z1
    side(q, under, [(y0 + 0.5, z0), (y1 - 0.5, z0), (y1, z0 - 0.6), (y1, z1 + 0.6), (y1 - 0.5, z1), (y0 + 0.5, z1), (y0, z1 + 0.6), (y0, z0 - 0.6)], 0, w - 0.6, 0.35)
    side(q, under, [(y0 + 0.5, z0), (y1 - 0.5, z0), (y1, z0 - 0.6), (y1, z1 + 0.6), (y1 - 0.5, z1), (y0 + 0.5, z1), (y0, z1 + 0.6), (y0, z0 - 0.6)], 0, -w + 0.6, 0.35)
    f = face((0, y1, zm), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    q.slab(ch, f, box(-w + 1.0, -h / 2 + 0.35, w - 1.0, h / 2 - 0.35, 0.8), 0.8, 0.3)
    for x in (-w + 2.0, w - 2.0):
        for z in (-h / 2 + 1.1, h / 2 - 1.1):
            rivet(q, f @ V(x, z, 0.8), (0, 1, 0), 0.5)
    # the second step: an inset panel with two buttress ribs
    q.slab(under, f @ Matrix.Translation((0, 0, 0.6)), box(-2.4, -h / 2 + 0.85, 2.4, h / 2 - 0.85, 0.6), 0.65, 0.22)
    for x in (-0.95, 0.95):
        bar(q, ch, f @ V(x, -h / 2 + 1.2, 1.2), f @ V(x, h / 2 - 1.2, 1.2), 0.42, 0.36)
    for s in (-1, 1):
        rivet(q, f @ V(s * (w - 1.65), 0, 0.8), (0, 1, 0), 0.5)
    for s in (-1, 1):
        g = face((s * (w - 0.6), (y0 + y1) / 2, zm), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        d = (y1 - y0) / 2
        q.slab(ch, g, box(-d + 0.45, -h / 2 + 0.4, d - 0.45, h / 2 - 0.4, 0.8), 0.6, 0.22)
        for y in (-d + 1.3, d - 1.3):
            for z in (-h / 2 + 1.15, h / 2 - 1.15):
                rivet(q, g @ V(y, z, 0.6), (s, 0, 0), 0.4)


def post_y(z, y):
    """The posts of the thigh lean forward on the way down."""
    return y - 0.4 + (21.6 - z) / 16.4 * 2.2


def thigh(q):
    mount(q)
    drum(q, HIP, 5.35, 2.4)
    for s in (-1, 1):
        collar(q, s * 4.6, HIP, 2.9, 0.8)
    # four posts with collars, two in front and two behind
    for x in (-3.4, 3.4):
        for y in (3.0, -1.6):
            a, b = V(x, post_y(21.6, y), 21.6), V(x * 0.9, post_y(5.2, y), 5.2)
            cyl(q, "Detail" if y > 0 else "Hardware", a, b, 0.72, 8)
            u = (b - a).normalized()
            for t in (0.36, 0.64):
                c = a.lerp(b, t)
                cyl(q, "Primary", c - u * 0.45, c + u * 0.45, 1.05, 8)
                if y > 0:
                    cyl(q, "Accent", c - u * 0.12, c + u * 0.12, 1.14, 8)
    # the three blocks
    block(q, 22.7, 16.9, -0.6, 4.4, 5.2)
    block(q, 9.8, 4.6, 0.4, 5.6, 4.9)
    # the middle band: thinner, with thin oxblood strips and dovetail keys
    side(q, "Primary", [(-0.2, 14.5), (5.2, 14.5), (5.8, 13.9), (5.8, 12.2), (5.2, 11.6), (-0.2, 11.6), (-0.8, 12.2), (-0.8, 13.9)], -4.8, 4.8, 0.45)
    q.slab("Accent", face((0, 5.75, 13.05), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-4.0, -0.25, 4.0, 0.25, 0.1), 0.35, 0.08)
    for x in (-2.6, 2.6):
        keyblock(q, face((x, 5.8, 13.05), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 1.9, 2.7, 0.55, "Secondary")
    for s in (-1, 1):
        q.slab("Accent", face((s * 4.75, 2.5, 13.05), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-2.6, -0.25, 2.6, 0.25, 0.1), 0.35, 0.08)
        keyblock(q, face((s * 4.8, 2.5, 13.05), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 2.0, 2.7, 0.5, "Secondary")
    # the core inside the posts: a ribbed spine and one great spring behind it
    bar(q, "Hardware", (0, 0.6, 21.0), (0, 2.6, 5.4), 1.6, 1.2)
    absorber(q, (0, -2.4, 17.4), (0, -1.0, 4.6), 1.15, 4.0, split=0.4)
    bar(q, "Primary", (-2.2, -2.4, 17.6), (2.2, -2.4, 17.6), 0.6, 0.6)
    bar(q, "Hardware", (0, -2.2, 17.6), (0, 0.2, 17.6), 1.0, 0.7)
    bar(q, "Primary", (-2.2, -1.0, 4.4), (2.2, -1.0, 4.4), 0.6, 0.6)
    bar(q, "Hardware", (0, -1.0, 4.4), (0, 2.2, 4.4), 1.2, 0.6)
    # behind the hip
    armor(q, "Primary", [(-2.6, 22.6), (-4.4, 21.0), (-4.4, 18.8), (-3.0, 17.4)], [2.2, 2.9, 2.9, 2.2], 1.2, -1)
    panel(q, face((0, -4.4, 19.9), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 4.0, 1.9, "Secondary", 0.4, 0.34)
    for s in (-1, 1):
        hose(q, [(s * 1.8, -2.8, 18.6), (s * 2.5, -3.6, 14.0), (s * 2.4, -2.6, 9.0), (s * 2.0, -0.2, 5.8)], 0.36, (0.3, 0.65))
    # the thigh bone into the knee
    bar(q, "Hardware", (0, 2.4, 5.2), (0, 2.6, 1.0), 2.2, 1.8, 2.0, 1.5)
    bar(q, "Primary", (0, 2.45, 4.0), (0, 2.5, 2.9), 2.6, 2.15)


def knee_bars(q):
    """Two heavy ram bars over the knee, with stepped ends."""
    for z, y in ((3.3, 6.3), (-0.4, 6.7)):
        h = 1.5 if z > 0 else 1.25  # the lower one stays clear of the barrel lids
        side(q, "Primary", [(y - 2.2, z - 1.3), (y - 0.3, z - 1.3), (y + 0.3, z - 0.7), (y + 0.3, z + 0.7), (y - 0.3, z + 1.3), (y - 2.2, z + 1.3)], -3.6, 3.6, 0.3)
        q.slab("Secondary", face((0, y + 0.3, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-2.3, -0.9, 2.3, 0.9, 0.35), 0.45, 0.16)
        for s in (-1, 1):
            side(q, "Secondary", [(y - 2.4, z - h), (y - 0.2, z - h), (y + 0.5, z - 0.8), (y + 0.5, z + 0.8), (y - 0.2, z + h), (y - 2.4, z + h)], s * 2.9, s * 4.3, 0.3)
            rivet(q, (s * 4.3, y - 0.9, z), (s, 0, 0), 0.44)
            rivet(q, (s * 3.6, y + 0.5, z), (0, 1, 0), 0.4)
        for x in (-1.4, 1.4):
            rivet(q, (x, y + 0.75, z), (0, 1, 0), 0.42)
    q.slab("Accent", face((0, 4.9, 1.45), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-2.6, -0.2, 2.6, 0.2, 0.08), 0.3, 0.06)
    bar(q, "Hardware", (0, 2.6, 1.5), (0, 4.9, 1.5), 3.0, 1.9)


def shin(q):
    drum(q, KNEE, 3.55, 2.7)
    guard(q, KNEE, 2.7, 2.6)
    knee_bars(q)
    bar(q, "Hardware", (0, 2.6, 0.0), (0, -2.5, -17.6), 1.6, 1.4, 1.4, 1.2)
    side(q, "Hardware", [(-1.4, -3.4), (-3.6, -6.2), (-4.5, -10.8), (-4.8, -15.6), (-2.2, -15.6), (0.4, -5.0)], -1.3, 1.3, 0.25)
    for s in (-1, 1):  # the flanks of the calf: two slabs on the dark web
        side(q, "Primary", [(-2.2, -5.0), (-3.5, -6.8), (-3.9, -9.4), (-1.6, -9.0), (-0.6, -6.0)], s * 1.2, s * 1.9, 0.2)
        side(q, "Secondary", [(-2.4, -10.2), (-4.0, -10.4), (-4.4, -14.8), (-2.8, -15.0), (-1.8, -12.0)], s * 1.2, s * 2.0, 0.2)
        rivet(q, (s * 1.9, -2.4, -7.4), (s, 0, 0), 0.42)
        rivet(q, (s * 2.0, -3.3, -12.6), (s, 0, 0), 0.42)
    # the two barrels
    for s in (-1, 1):
        x = s * 2.65
        a, b = V(x, 2.9, -2.8), V(x, -0.5, -17.0)
        u = (b - a).normalized()
        a = a + u * 0.55  # clear of the knee slab above
        m = a.lerp(b, 0.62)
        cyl(q, "Secondary", a, m, 2.3, 14, 0.4)
        for t, r, w in ((0.05, 2.65, 0.5), (0.34, 2.55, 0.4), (0.6, 2.75, 0.6)):
            c = a.lerp(b, t)
            cyl(q, "Primary", c - u * w, c + u * w, r, 14, 0.22)
            for ang in (0.25, 1.15) if t != 0.34 else (0.7,):
                n = V(s * math.sin(ang), math.cos(ang), 0)
                rivet(q, c + n * (r - 0.06), n, 0.34)
        for t in (0.47,):
            c = a.lerp(b, t)
            cyl(q, "Accent", c - u * 0.18, c + u * 0.18, 2.42, 14, 0.06)
        cyl(q, "Detail", m, b, 1.05, 10)
        coil(q, "Secondary", m + u * 0.6, b - u * 0.9, 1.6, 2.8, 0.34, 4, 8)
        cyl(q, "Primary", b - u * 1.2, b + u * 0.2, 2.15, 14, 0.25)
        cyl(q, "Accent", b - u * 0.85, b - u * 0.5, 2.28, 14, 0.06)
    # the yokes that clamp the barrels to the bone
    for z in (-3.6, -9.8):
        t = (z + 2.8) / -14.2
        y, by = 2.9 - 3.4 * t, 2.6 - 5.1 * z / -17.6
        bar(q, "Primary", (-2.4, (y + by) / 2, z), (2.4, (y + by) / 2, z), 0.9, abs(y - by) / 2 + 0.5)
        keyblock(q, face((0, y + 0.55, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 1.5, 2.2, 0.9, "Detail")
    # the calf plate behind: two stepped slabs with keys
    calf = [(-2.2, -2.6), (-4.3, -5.6), (-5.3, -10.6), (-5.7, -16.2)]
    w = [2.8, 3.8, 4.0, 3.4]
    for top, low in ((-2.8, -8.6), (-9.8, -16.2)):
        line, ww = cut(calf, w, top, low)
        armor(q, "Primary", line, ww, 1.0, -1, c=0.55)
        line, ww = cut(calf, w, top - 0.7, low + 0.7)
        armor(q, "Secondary", line, [v - 0.85 for v in ww], 0.55, -1, c=0.3, lift=0.4)
        rib, _ = cut(calf, w, top - 1.0, low + 1.0)
        armor(q, "Primary", rib, [0.65] * len(rib), 0.4, -1, c=0.2, lift=0.7)
        for z in (top - 1.8, low + 1.8):
            y, n = at(calf, z, -1)
            rivet(q, V(0, y, z) + n * 0.68, n, 0.4)
        for z in (top - 1.6, low + 1.6):
            y, n = at(calf, z, -1)
            for s in (-1, 1):
                rivet(q, V(s * (cut(calf, w, z, z - 0.1)[1][0] - 1.5), y, z) + n * 0.4, n, 0.42)
    for x in (-1.3, 1.3):
        keyblock(q, on(calf, -9.2, -0.1, x, -1), 1.5, 2.3, 0.6, "Secondary")
    for z, y in ((-5.4, -4.0), (-12.8, -5.2)):
        bar(q, "Hardware", (0, y, z), (0, 2.6 - 5.1 * z / -17.6, z), 1.8, 0.9)


def foot(q):
    drum(q, ANKLE, 2.45, 1.85)
    guard(q, ANKLE, 1.85, 1.7, -0.3, 0.95)
    # the collar under the ankle: a dark core with two stepped rings and their bolts
    spun(q, "Hardware", (0, -1.6, -19.2), (0, -1.0, -22.8), [(0, 2.1), (1, 3.0)], 14)
    for c, r, ch in ((V(0, -1.45, -20.3), 2.8, "Secondary"), (V(0, -1.22, -21.55), 3.6, "Primary")):
        cyl(q, ch, c + V(0, -0.07, 0.4), c - V(0, -0.07, 0.4), r, 14, 0.2)
        for i in range(7):
            t = TAU * i / 7 + 0.2
            n = V(math.cos(t), math.sin(t), 0)
            rivet(q, c + n * (r - 0.06), n, 0.32)
    cyl(q, "Primary", (0, -1.08, -22.2), (0, -0.98, -22.9), 4.3, 14, 0.2)
    # the pad: a dark sole, a broad slab with cut corners and a stepped one on it
    f = face((0, 0, -25), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for y in (-6.1, -2.9, 0.3, 3.5):  # treads
        q.slab("Hardware", f, box(-5.2, y - 1.3, 5.2, y + 1.3, 0.5), 1.0, 0.2)
    q.slab("Hardware", f @ Matrix.Translation((0, -0.3, 0.5)), box(-4.6, -6.6, 4.6, 6.4, 1.4), 0.6, 0.05)
    q.slab("Primary", f @ Matrix.Translation((0, 0, 0.9)), box(-5.6, -7.2, 5.6, 6.6, 1.8), 1.5, 0.45)
    q.slab("Secondary", f @ Matrix.Translation((0, 0, 2.3)), box(-4.6, -5.6, 4.6, 3.0, 1.6), 0.55, 0.2)
    for x in (-3.5, 3.5):
        for y in (-4.4, 1.8):
            rivet(q, (x, y, -22.15), (0, 0, 1), 0.46)
    for s in (-1, 1):
        for y in (-4.4, -1.4, 1.6, 4.2):
            rivet(q, (s * 5.6, y, -23.35), (s, 0, 0), 0.42)
        for x in (s * 2.6,):
            rivet(q, (x, 6.6, -23.35), (0, 1, 0), 0.42)
            rivet(q, (x, -7.2, -23.35), (0, -1, 0), 0.42)
    # the toe cap, stepped
    toe = [(2.6, -20.9), (4.6, -21.5), (6.4, -22.9)]
    armor(q, "Secondary", toe, [2.5, 2.8, 2.6], 1.4, c=0.5)
    armor(q, "Primary", [(3.3, -21.11), (4.6, -21.5), (5.7, -22.36)], [1.4, 1.6, 1.5], 0.55, lift=0.35, c=0.25)
    for x in (-2.0, 2.0):
        for z in (-21.4, -22.4):
            y, n = at(toe, z)
            rivet(q, V(x, y, z) + n * 0.02, n, 0.36)


def build():
    return assemble("SiegeLeg3", thigh, shin, foot)
