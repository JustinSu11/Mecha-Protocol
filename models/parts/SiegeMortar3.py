"""Stone Thrower: a flat-sided siege barrel between two long recoil cylinders in a low armored wedge, the next shell held on an arm behind.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from parts.SiegeMortar import *  # noqa: F403
from parts.SiegeMortar import T, foot, side, web

GRADE = "Siege"
PLAIN = 9500

KEY = [(-0.75, -0.7), (-0.25, -0.42), (0.25, -0.42), (0.75, -0.7), (0.75, 0.7), (0.25, 0.42), (-0.25, 0.42), (-0.75, 0.7)]


def across(k, ch, y0, z0, y1, z1, t, w, c=0.14):
    """A flat beam from (y0, z0) to (y1, z1), t thick in that plane and w wide."""
    a, b = Vector((y0, z0)), Vector((y1, z1))
    n = (b - a).normalized()
    n = Vector((-n.y, n.x)) * t / 2
    pts = [a - n, b - n, b + n, a + n]
    k.slab(ch, frame((-w / 2, 0, 0), (0, 1, 0), (0, 0, 1)), [tuple(p) for p in pts], w, c)


def barrel(k):
    """The flat-sided barrel, in the flat pipe: eight flats, two slab sleeves and a square-shouldered mouth."""
    hole = 2.65
    ring(k, "Primary", -3.1, -2.4, 3.7, hole, 8, 0.14)
    ring(k, "Hardware", -2.5, -2.1, 3.4, hole, 8, 0.06)
    ring(k, "Secondary", -2.2, -0.3, 4.1, hole, 8, 0.32)
    ring(k, "Primary", -0.4, 0.0, 3.75, hole, 8, 0.12)
    ring(k, "Accent", -0.1, 0.18, 3.15, 2.6, 8, 0.06)
    ring(k, "Hardware", -6.0, -0.08, 2.7, 2.5, 8, 0.04)
    rod(k, "Hardware", (0, -6.3, 0), (0, -5.9, 0), [(0, 2.68), (1, 2.68)], 8)
    rod(k, "Detail", (0, -5.9, 0), (0, -4.6, 0), [(0, 1.5), (0.5, 1.2), (1, 0.45)], 8)
    for i in range(8):
        n = E(45 * i + 22.5)
        rivet(k, n * 3.3 + V(0, -0.02, 0), (0, 1, 0), 0.3)
    for d in (90, 270, 0, 180):
        n = E(d)
        plate(k, "Primary", n * 3.68 + V(0, -1.25, 0), Y, n.cross(Vector(Y)), n, KEY, 0.45, 0.08)
        rivet(k, n * 4.1 + V(0, -1.25, 0), n, 0.34, "Detail")
    rod(k, "Hardware", (0, -14.6, 0), (0, -6.3, 0), [(0, 2.95), (1, 2.95)], 8)
    ring(k, "Hardware", -6.4, -3.0, 2.95, 2.6, 8, 0.08)
    ring(k, "Detail", -4.5, -3.9, 3.3, 2.8, 8, 0.14)
    for d in (90, 270):
        web(k, "Secondary", -5.2, -3.0, 2.6, d, 0.6, 1.0)
    for y0, y1 in ((-14.6, -10.0), (-9.2, -5.2)):
        ring(k, "Primary", y0, y1, 3.5, 2.8, 8, 0.2)
        for y in (y0, y1):
            ring(k, "Secondary", y - 0.4, y + 0.4, 3.85, 2.9, 8, 0.18)
            for d in (90, 270, 45, 135):
                n = E(d)
                rivet(k, n * 3.54 + V(0, y, 0), n, 0.34)
        h = (y1 - y0) / 2 - 0.55
        for d in (90, 270):
            n = E(d)
            t = n.cross(Vector(Y))
            at = n * 3.15 + V(0, (y0 + y1) / 2, 0)
            plate(k, "Secondary", at, Y, t, n, box(-h, -1.15, h, 1.15, 0.3), 0.5, 0.14)
            plate(k, "Primary", at + n * 0.48, Y, t, n, box(-h + 0.45, -0.6, h - 0.45, 0.6, 0.22), 0.3, 0.1)
            for u in (-h + 0.35, h - 0.35):
                for v in (-0.85, 0.85):
                    rivet(k, at + n * 0.5 + V(0, u, 0) + t * v, n, 0.26)
    ring(k, "Accent", -10.0 + 0.35, -9.55 + 0.35, 3.6, 2.8, 8, 0.06)
    # keyed slabs on the slanted flats of both sleeves
    for y in (-12.3, -7.2):
        for d in (45, 135, 225, 315):
            n = E(d)
            t = n.cross(Vector(Y))
            at = n * 3.15 + V(0, y, 0)
            plate(k, "Primary", at, Y, t, n, box(-1.15, -0.8, 1.15, 0.8, 0.25), 0.45, 0.1)
            for u in (-0.65, 0.65):
                rivet(k, at + n * 0.45 + V(0, u, 0), n, 0.26)
    # the breech block
    ring(k, "Secondary", -15.5, -14.9, 3.4, 1.0, 8, 0.2)
    ring(k, "Hardware", -15.85, -15.45, 2.5, 1.0, 8, 0.06)
    ring(k, "Primary", -16.2, -15.8, 2.2, 0.6, 8, 0.14)
    pin(k, "Detail", (0, -16.6, 0), (0, -16.1, 0), 0.9, 8)
    for i in range(4):
        rivet(k, E(90 * i + 45) * 2.7 + V(0, -15.5, 0), (0, -1, 0), 0.34)


def cylinders(k):
    """Two long recoil cylinders beside the barrel, their rods in a yoke under the mouth."""
    for s in (-1, 1):
        x, z = s * 4.55, 0.5
        pin(k, "Primary", (x, -12.8, z), (x, -6.0, z), 1.25, 10)
        pin(k, "Hardware", (x, -13.5, z), (x, -12.7, z), 0.9, 8)
        rivet(k, (x, -13.45, z), (0, -1, 0), 0.55)
        for y in (-11.9, -9.4, -6.6):
            pin(k, "Secondary", (x, y - 0.4, z), (x, y + 0.4, z), 1.5, 10)
            k.slab("Primary", frame((s * 2.7 - 0.8, y, z), (1, 0, 0), (0, 0, 1)), box(0, -0.6, 1.6, 0.6, 0.2), 0.6, 0.1)
        pin(k, "Accent", (x, -10.85, z), (x, -10.45, z), 1.36, 10)
        rod(k, "Detail", (x, -6.1, z), (x, -2.8, z), [(0, 0.66), (1, 0.66)], 8)
        pin(k, "Hardware", (x, -5.0, z), (x, -4.3, z), 0.9, 8)
        pin(k, "Secondary", (x, -3.3, z), (x, -1.5, z), 1.15, 8)
        rivet(k, (x, -1.52, z), (0, 1, 0), 0.6)
        k.slab("Secondary", frame((s * 4.1 - 1.0, -2.7, z), (1, 0, 0), (0, 0, 1)), box(0, -0.8, 2.0, 0.8, 0.3), -0.9, 0.12)


def wedge(k, s):
    """One side of the low wedge: a thick cheek with stepped slabs, a keyed band and buttresses."""
    side(k, "Primary", s, 4.1, [(-7.4, -8.2), (7.6, -8.2), (7.9, -7.2), (4.4, -3.6), (1.2, -1.5), (-3.6, -1.5), (-7.4, -4.8)], 1.7, 0.3)
    side(k, "Hardware", s, 5.75, [(-6.6, -7.2), (6.0, -7.2), (3.6, -4.2), (0.9, -2.4), (-3.3, -2.4), (-6.6, -5.0)], 0.25, 0.05)
    side(k, "Secondary", s, 5.95, [(-6.2, -6.9), (-1.9, -6.9), (-1.9, -2.9), (-3.2, -2.9), (-6.2, -5.1)], 0.6)
    side(k, "Secondary", s, 5.95, [(0.9, -6.9), (5.5, -6.9), (3.3, -4.3), (0.9, -2.9)], 0.6)
    side(k, "Secondary", s, 5.8, [(-7.2, -8.35), (7.5, -8.35), (7.5, -7.35), (-7.2, -7.35)], 0.95)
    side(k, "Accent", s, 6.7, [(-6.4, -8.0), (6.7, -8.0), (6.7, -7.7), (-6.4, -7.7)], 0.16, 0.04)
    for y in (-6.0, -2.4, 1.6, 5.4):
        rivet(k, (s * 6.75, y, -7.85), (s, 0, 0), 0.34)
    for y, z in ((-5.5, -6.2), (-2.7, -6.2), (-2.7, -3.6), (-4.9, -4.9), (1.7, -6.2), (4.4, -6.2), (1.7, -3.9)):
        rivet(k, (s * 6.53, y, z), (s, 0, 0), 0.38)
    # a louvred vent in the rear slab, a lifting block on the front one
    for z in (-5.4, -4.6, -3.8):
        side(k, "Primary", s, 6.45, box(-4.1, z - 0.24, -2.9, z + 0.24, 0.1), 0.4, 0.08)
    side(k, "Primary", s, 6.45, box(2.0, -5.9, 3.7, -4.6, 0.35), 0.5, 0.12)
    rivet(k, (s * 6.95, 2.85, -5.25), (s, 0, 0), 0.42, "Detail")
    # a locking bar under the trunnion, over the dark middle of the cheek
    side(k, "Primary", s, 5.95, box(-1.3, -6.7, 0.3, -4.6, 0.3), 0.45, 0.12)
    for z in (-6.1, -5.2):
        rivet(k, (s * 6.4, -0.5, z), (s, 0, 0), 0.34, "Detail")
    # the inner face of the cheek: two stepped slabs with rivets
    for y0, y1, z1 in ((-5.6, -2.6, -2.6), (0.4, 4.2, -4.4)):
        side(k, "Secondary", s, 3.75, box(y0, -6.6, y1, z1, 0.6), 0.45, 0.12)
        for y in (y0 + 0.7, y1 - 0.7):
            rivet(k, (s * 3.75, y, z1 - 0.7), (-s, 0, 0), 0.34)
            rivet(k, (s * 3.75, y, -5.9), (-s, 0, 0), 0.34)
    # the trunnion in its keyed cap
    P = T(0, -12.4, 0)
    side(k, "Secondary", s, 5.6, [(P.y - 2.2, P.z - 1.9), (P.y + 2.2, P.z - 1.9), (P.y + 2.2, P.z + 0.2), (P.y + 1.2, P.z + 1.8), (P.y - 1.2, P.z + 1.8), (P.y - 2.2, P.z + 0.2)], 0.95)
    pin(k, "Hardware", (s * 3.0, P.y, P.z), (s * 7.2, P.y, P.z), 1.7, 14)
    pin(k, "Detail", (s * 7.05, P.y, P.z), (s * 7.55, P.y, P.z), 1.3, 12)
    pin(k, "Accent", (s * 7.45, P.y, P.z), (s * 7.95, P.y, P.z), 0.65, 6)
    for i in range(6):
        t = TAU * i / 6
        rivet(k, (s * 7.55, P.y + math.cos(t) * 0.98, P.z + math.sin(t) * 0.98), (s, 0, 0), 0.22, "Secondary")


def loader(k):
    """The next shell on a jointed arm behind the barrel, clamped twice and pushed by a ram."""
    base, elbow, hand = V(0, -6.2, -6.8), V(0, -8.5, -1.4), V(0, -6.4, 3.0)
    d = V(0, math.sin(math.radians(28)), math.cos(math.radians(28)))
    seat = V(0, -5.0, 4.6)
    for a, b, r in ((base, elbow, 0.75), (elbow, hand, 0.65)):
        for s in (-1, 1):
            off = V(s * 0.85, 0, 0)
            rod(k, "Primary", a + off, b + off, [(0, r), (1, r * 0.92)], 6)
        u = b - a
        for t in (0.36, 0.68):
            pin(k, "Secondary", a + u * t + V(-1.55, 0, 0), a + u * t + V(1.55, 0, 0), 0.5, 6)
    for at, r in ((base, 1.2), (elbow, 1.15), (hand, 0.95)):
        pin(k, "Hardware", at + V(-1.8, 0, 0), at + V(1.8, 0, 0), r, 10)
        for s in (-1, 1):
            rivet(k, at + V(s * 1.8, 0, 0), (s, 0, 0), r * 0.55)
    for s in (-1, 1):
        side(k, "Secondary", s, 1.75, [(-7.6, -8.3), (-4.6, -8.3), (-5.2, -6.4), (-7.0, -6.2)], 0.6, 0.12)
    # the shell: tail fins, a dark stem, a fat iron body with an oxblood band and a blunt nose
    a, b = seat - d * 3.6, seat + d * 3.9
    L = b - a
    rod(k, "Hardware", a, a + L * 0.28, [(0, 0.75), (1, 0.85)], 8)
    rod(k, "Secondary", a + L * 0.25, a + L * 0.7, [(0, 1.0), (0.2, 1.65), (1, 1.65)], 12)
    rod(k, "Accent", a + L * 0.53, a + L * 0.62, [(0, 1.76), (1, 1.76)], 12)
    rod(k, "Primary", a + L * 0.69, a + L * 0.9, [(0, 1.6), (1, 0.9)], 12)
    rod(k, "Detail", a + L * 0.89, b, [(0, 0.95), (0.5, 0.75), (1, 0.25)], 10)
    across_d = V(0, d.z, -d.y)
    for way in (V(1, 0, 0), V(-1, 0, 0), across_d, -across_d):
        f = frame(a + d * 0.1, way, d)
        k.slab("Accent", f @ Matrix.Translation((0, 0, -0.17)), [(0.5, 0), (1.55, 0), (1.55, 1.1), (0.5, 2.0)], 0.34, 0.05)
    # two clamp bands on the shell, joined by a spine to the hand
    for t in (0.32, 0.47):
        pin(k, "Hardware", a + L * t, a + L * (t + 0.07), 1.92, 12)
    back = -across_d if across_d.y > 0 else across_d
    rod(k, "Primary", a + L * 0.3 + back * 1.9, a + L * 0.56 + back * 1.9, [(0, 0.55), (1, 0.55)], 6)
    rod(k, "Primary", hand, a + L * 0.36 + back * 1.9, [(0, 0.8), (1, 0.6)], 6)
    ram(k, V(0, -4.6, -7.0), elbow.lerp(hand, 0.4), 0.6)


def build():
    b = Remake("SiegeMortar3", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)
    foot(k)
    with k.placed(TUBE):
        barrel(k)
        cylinders(k)
    for s in (-1, 1):
        wedge(k, s)
    # ---- the glacis in front: a thick sloped slab, stepped, with keyed blocks
    across(k, "Primary", 7.6, -7.7, 5.0, -5.2, 1.1, 8.6, 0.25)
    across(k, "Secondary", 7.55, -6.85, 5.75, -5.1, 0.6, 5.6, 0.18)
    for x in (-2.2, 0.0, 2.2):
        for y, z in ((7.25, -6.2), (6.0, -5.0)):
            rivet(k, (x, y, z), (0, 0.69, 0.72), 0.36)
    for x in (-3.55, 3.55):
        across(k, "Hardware", 7.5, -6.8, 5.4, -4.8, 0.5, 0.8, 0.1)
        for y, z in ((7.1, -6.15), (5.9, -5.0)):
            rivet(k, (x, y, z), (0, 0.69, 0.72), 0.4, "Detail")
    # ---- the floor of the wedge behind, a cross beam between the cheeks and a buttress at each rear corner
    k.slab("Secondary", frame((-4.4, 0, 0), (0, 1, 0), (0, 0, 1)), box(-7.2, -8.1, -5.0, -6.7, 0.35), 8.8, 0.18)
    for x in (-3.2, 3.2):
        k.slab("Primary", frame((x - 0.55, 0, 0), (0, 1, 0), (0, 0, 1)), box(-7.45, -8.25, -4.75, -6.45, 0.4), 1.1, 0.12)
        rivet(k, (x, -7.4, -7.3), (0, -1, 0), 0.42)
        rivet(k, (x, -6.0, -6.47), (0, 0, 1), 0.36)
    # ---- recoil block under the breech
    for z0, z1, w, y0, y1, ch in ((-8.0, -6.8, 3.0, -3.6, 2.4, "Secondary"), (-6.9, -5.6, 2.3, -2.8, 1.4, "Primary")):
        k.slab(ch, frame((-w, 0, 0), (0, 1, 0), (0, 0, 1)), box(y0, z0, y1, z1, 0.25), w * 2, 0.14)
        for s in (-1, 1):
            rivet(k, (s * w, (y0 + y1) / 2, (z0 + z1) / 2), (s, 0, 0), 0.34)
    loader(k)
    return b
