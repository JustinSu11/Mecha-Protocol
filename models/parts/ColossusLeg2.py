"""Storm Pillar: rain-dark slate and pewter staves and drums, held by copper belts around a column of blue lightning.

The stacked belted shin and the broad boot follow the legs of MechWarrior 5 (https://store.steampowered.com/app/784080),
MechWarrior Online (https://store.steampowered.com/app/342200) and Phantom Brigade (https://store.steampowered.com/app/553540).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.ColossusLeg import (ANKLE, HIP, KNEE, MESHES, V, Xv, Yv, Zv, bar, core, drum, glowing, hatch, hose, make, plate_flat, ram,
                              rivet_, shield, trimmed, vents)

GRADE = "Colossus"
PAINTS = dict(
    Primary="#3d4b5b",  # rain-dark slate
    Secondary="#878f99",  # pewter
    Accent="#b0663a",  # copper
    Hardware="#17191c",
    Detail="#737c86",
    Glow="#4a9cff",
)
PLAIN = 9600
GLOW = "#4a9cff"
SHADES = glowing(GLOW, "#6cc4ff", "#1440e0", 0.55)


def octa(y, z, rx, ry, sides=8):
    return [(math.cos(TAU * (i + 0.5) / sides) * rx, y + math.sin(TAU * (i + 0.5) / sides) * ry, z) for i in range(sides)]


def belt_(p, ch, a, b, rx, ry, bolts=True, c=0.3):
    """A thick eight-sided belt from a to b, each (y, z), with cut edges and two bolts on every face."""
    (y0, z0), (y1, z1) = a, b
    def at(t, k):
        return octa(y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, rx - k, ry - k)
    long = abs(z1 - z0)
    p.far.loft(ch, FLAT, [at(0, c), at(c / long, 0), at(1 - c / long, 0), at(1, c)])
    if not bolts:
        return
    ring_ = [V(q) for q in at(0.5, 0)]
    for i in range(8):
        u, w = ring_[i], ring_[(i + 1) % 8]
        way = V((w.y - u.y, u.x - w.x, 0)).normalized()
        for t in (0.14, 0.38, 0.62, 0.86):
            rivet_(p, u.lerp(w, t), way, 0.3, "Detail")
        for t in (0.14, 0.86):
            block_(p, "Detail", u.lerp(w, t), way)


def block_(p, ch, at, way, half=0.27, high=0.26):
    """A small flat block that stands for a rivet on the far model."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    if abs(way.z) < 0.9:
        u = Zv.cross(way).normalized()
    v = way.cross(u)

    def ring_(deep, k):
        return [tuple(at + way * deep + (u * a + v * b) * k) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    p.far.loft(ch, FLAT, [ring_(-0.1, half), ring_(high, half * 0.8)])


def lightning(p, x, y, z, s, high):
    """A jagged bolt of lightning on a flank, in a slate bed."""
    f = face((x, y, z), (0, -s, 0), Z, (s, 0, 0))
    for pts, deep in (([(-0.35, 0.52), (1.2, 0.52), (0.05, -0.06), (-1.05, -0.06)], 0.45), ([(-0.2, 0.12), (1.05, 0.12), (-0.85, -0.52)], 0.65)):
        p.far.slab("Glow", f, [(u * 1.2 * s, v * high) for u, v in pts][:: int(s)], deep, 0.07)


def insulator(p, a, b, r):
    """A conductor between two belts: a dark rod with a stack of pewter discs."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    spun(p.far, "Secondary", a, b, [(0, r * 0.82), (1, r * 0.82)], 6)
    for t in (0.0, 1.0):
        c = a + d * long * t
        spun(p.far, "Accent", c - d * 0.35, c + d * 0.35, [(0, r * 1.3), (1, r * 1.3)], 6)
    for t in (0.25, 0.5, 0.75):
        c = a + d * long * t
        spun(p.far, "Secondary", c - d * 0.24, c + d * 0.24, [(0, r * 0.8), (0.3, r * 1.25), (0.7, r * 1.25), (1, r * 0.8)], 6)


def thigh(p):
    drum(p, HIP, 2.9, 4.45, "Accent", "Secondary")
    bar(p, (0, -0.4, 23.0), HIP, 2.0, ribs=False)
    low, high = V((0, 2.4, 4.6)), V((0, 0.3, 20.5))
    core(p, [(0.2, 20.6, 2.0, 2.0), (0.8, 16.0, 2.9, 2.7), (1.5, 11.0, 2.9, 2.7), (2.2, 6.6, 2.4, 2.3), (2.4, 4.4, 1.5, 1.5)], 5)

    # The neck above the knee: a dark fork down into the drum, with a pewter collar and ribs on both flanks.
    p.far.loft("Hardware", FLAT, [octa(2.2, 2.2, 2.3, 2.3), octa(2.3, 3.6, 3.0, 2.8), octa(2.35, 4.9, 3.0, 2.8)])
    p.far.loft("Secondary", FLAT, [octa(2.35, 3.95, 3.15, 2.95), octa(2.35, 4.15, 3.4, 3.2), octa(2.35, 4.5, 3.4, 3.2)])
    for s in (-1, 1):
        for dy in (-1.2, 1.2):
            p.far.slab("Secondary", face((s * 2.55, 2.3 + dy, 3.2), (0, -s, 0), Z, (s, 0, 0)), box(-0.4, -0.9, 0.4, 0.8, 0.15), 0.65, 0.12)
    # A plate on the ram's upper bracket. It also keeps the far model from holding shreds of rivets.
    p.slab("Detail", face((0, -4.3, 19.6), X, Z, (0, -1, 0)), box(-1.6, -0.45, 1.6, 0.45, 0.2), 0.45, 0.1)

    # Six staves around the lightning, slate and pewter by turns, with blue light in every slot.
    for i in range(6):
        a = TAU * i / 6
        o = V((math.sin(a), math.cos(a), 0))
        side = o.cross(Zv)
        ch = "Secondary" if i in (1, 3, 5) else "Primary"
        for k, (t, h, r, w) in enumerate(((0.74, 7.4, 3.2, (0.62, 0.92, 1.0)), (0.28, 7.0, 3.25, (1.0, 1.0, 0.7)))):
            at = low.lerp(high, t) + V((o.x * r * 1.18, o.y * r * 0.92, 0))
            place = shield(p, ch, at, (high - low), o, 3.55, h, w, 0.1, 0.9)
            trimmed(p, place, o, 0.9, None, 6, 0.26)
            if (i + k) % 2:
                vents(p, place, o, 0, 0.3 - 0.45 * k, 0.45, 4, 0.14, 0.9)
            else:
                hatch(p, place, o, 0, -0.05, 1.7, 2.6, "Primary" if ch == "Secondary" else "Secondary", 0.9)
            pipe(p.trim, "Accent", [place(u, 0.72 if k == 0 else -0.72, 1.0) for u in (-0.95, -0.5, 0, 0.5, 0.95)], 0.22, 8, 1)

    # Copper belts.
    for t, rx, ry in ((0.99, 4.6, 3.9), (0.51, 5.5, 4.55), (0.03, 4.0, 3.6)):
        c = low.lerp(high, t)
        belt_(p, "Accent", (c.y, c.z - 0.75), (c.y, c.z + 0.75), rx, ry)
    for s in (-1, 1):
        p.far.slab("Hardware", face((s * 4.1, 1.75, 8.9), (0, -s, 0), Z, (s, 0, 0)), box(-1.8, -2.75, 1.8, 2.75, 0.6), 0.85, 0.14)
        lightning(p, s * 5.0, 1.75, 8.9, s, 4.4)
        for dy in (-1.3, 1.3):
            for dz in (-2.1, 2.1):
                rivet_(p, (s * 4.9, 1.75 + dy, 8.9 + dz), (s, 0, 0), 0.26, "Accent")

    # The ram behind the thigh, between the top and the middle belt.
    for z, y in ((19.6, -2.6), (7.4, -0.8)):
        p.far.slab("Hardware", face((0, y - 1.7, z), X, Z, (0, -1, 0)), box(-2.4, -0.7, 2.4, 0.7, 0.3), 0.9, 0.15)
        bar(p, (0, y - 1.7, z), (0, y + 1.6, z), 0.9, ribs=False)
    for s in (-1, 1):
        ram(p, (s * 1.3, -4.9, 19.6), (s * 1.3, -3.2, 7.4), 0.72)
        hose(p, [(s * 3.0, -1.8, 22.0), (s * 3.9, -3.4, 17.0), (s * 3.9, -3.6, 11.0), (s * 2.8, -1.9, 5.4)], 0.34)


def shin(p):
    drum(p, KNEE, 2.95, 4.75, "Accent", "Accent")
    # The copper knee guard: two clamps with blue light between them.
    for z, y, w in ((2.9, 5.0, 6.6), (-0.3, 5.35, 7.4)):
        place = shield(p, "Accent", (0, y, z), Zv, Yv, w, 2.5, [0.92, 1.0, 0.92], 0.22, 1.25)
        trimmed(p, place, Yv, 1.25, None, 4, 0.34)
        vents(p, place, Yv, 0, 0.12, 0.3, 2, 0.45, 1.25)
        hatch(p, place, Yv, 0.62, 0, 1.3, 1.3, "Secondary", 1.25)
        hatch(p, place, Yv, -0.62, 0, 1.3, 1.3, "Secondary", 1.25)
    p.far.slab("Glow", face((0, 5.55, 1.3), X, Z, Y), box(-2.9, -0.45, 2.9, 0.45), 0.4, 0.05)
    for s in (-1, 1):
        for z in (2.8, -0.2):
            bar(p, KNEE + V((s * 1.9, 0.5, (z - 1.3) * 0.5)), (s * 2.0, 5.3, z), 0.6, ribs=False)

    top, bottom = V((0, 0.9, -1.8)), V((0, -1.2, -19.0))
    # The lid behind the knee: a dark socket, a pewter step and bolts.
    p.far.loft("Hardware", FLAT, [octa(-1.9, -1.95, 2.1, 2.0), octa(-1.9, -1.0, 2.1, 2.0), octa(-1.9, -0.75, 1.8, 1.7)])
    p.far.loft("Secondary", FLAT, [octa(-2.0, -0.9, 1.4, 1.25), octa(-2.0, -0.4, 1.4, 1.25), octa(-2.0, -0.2, 1.05, 0.95)])
    p.far.slab("Accent", face((0, -2.0, -0.3), X, Y, Z), box(-0.75, -0.35, 0.75, 0.35, 0.12), 0.4, 0.08)
    for s in (-1, 1):
        for y in (-0.9, -2.9):
            block_(p, "Detail", (s * 1.7, y, -0.8), Zv, 0.3, 0.3)
        for y in (-0.4, -2.2):
            block_(p, "Detail", (s * 4.1, y, -1.8), Zv, 0.4, 0.3)

    def yz(t):
        q = top.lerp(bottom, t)
        return (q.y, q.z)

    core(p, [(*yz(0.03), 2.4, 2.4), (*yz(0.1), 4.1, 3.7), (*yz(0.5), 4.2, 3.8), (*yz(0.9), 4.1, 3.7), (*yz(0.97), 2.6, 2.4)], 9)
    # The pillar: copper belts top and bottom, a pewter one in the middle, two slate drums, and light in the four gaps.
    belt_(p, "Accent", yz(0.11), yz(0.0), 5.35, 4.9)
    belt_(p, "Secondary", yz(0.555), yz(0.465), 5.6, 5.1)
    belt_(p, "Accent", yz(1.0), yz(0.885), 5.7, 5.2)
    for t0, t1 in ((0.175, 0.405), (0.615, 0.825)):
        belt_(p, "Primary", yz(t1), yz(t0), 4.95, 4.5, bolts=False, c=0.45)
        y, z = yz((t0 + t1) / 2)
        h = (t1 - t0) * 17.2
        for i in (1, 2, 3, 5, 6, 7):  # a plate on every face but the flanks
            o = V((math.cos(TAU * i / 8), math.sin(TAU * i / 8), 0))
            r = 1 / math.sqrt((o.x / 4.95) ** 2 + (o.y / 4.5) ** 2) * 0.92
            f = face(V((o.x * r, y + o.y * r, z)), Zv.cross(o), Z, o)
            p.far.slab("Secondary" if i % 2 or i == 2 else "Primary", f, box(-1.2, -h * 0.4, 1.2, h * 0.4, 0.35), 0.5, 0.1)
            for dz in (-0.55, 0.0, 0.55):
                p.trim.slab("Hardware", f, box(-0.75, dz - 0.14, 0.75, dz + 0.14, 0.08), 0.72, 0.05)
            for u in (-0.85, 0.85):
                for v_ in (-h * 0.29, h * 0.29):
                    p.trim.bolt(f, u, v_, 0.5, 0.2)
        for s in (-1, 1):
            p.far.slab("Hardware", face((s * 4.3, y, z), (0, -s, 0), Z, (s, 0, 0)), box(-1.9, -h * 0.46, 1.9, h * 0.46, 0.5), 0.75, 0.14)
            lightning(p, s * 5.15, y, z, s, h * 0.95)
    # Conductors across the gaps, at the four corners.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for t0, t1 in ((0.1, 0.48), (0.54, 0.9)):
                (y0, z0), (y1, z1) = yz(t0), yz(t1)
                insulator(p, (sx * 3.95, y0 + sy * 3.6, z0), (sx * 3.95, y1 + sy * 3.6, z1), 0.55)

    # The ram behind the shin, from the middle belt down to the bottom one.
    for t, y in ((0.51, -5.75), (0.94, -6.6)):
        _, z = yz(t)
        p.far.slab("Hardware", face((0, y + 0.55, z), X, Z, (0, -1, 0)), box(-2.6, -0.6, 2.6, 0.6, 0.25), 0.9, 0.14)
    for s in (-1, 1):
        ram(p, (s * 1.55, -6.25, yz(0.51)[1]), (s * 1.55, -6.9, yz(0.93)[1]), 0.62)
        hose(p, [(s * 2.2, -0.2, 0.0), (s * 3.0, -3.8, -2.4), (s * 2.4, -5.0, -6.0), (s * 1.6, -4.9, -10.4)], 0.34)
    bar(p, (0, -1.8, -17.6), ANKLE + V((0, 0, -0.7)), 1.0, ribs=False)


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.1, 3.75, "Accent", "Secondary")
    spun(p.far, "Hardware", (0, -2.4, -19.6), (0, -1.6, -22.6), [(0, 2.0), (0.5, 2.7), (1, 3.2)], 12)
    plate_flat(p, "Hardware", -25.0, -23.8, [(-3.6, -7.6), (3.6, -7.6), (5.0, -5.0), (5.6, 4.0), (3.9, 7.75), (-3.9, 7.75), (-5.6, 4.0), (-5.0, -5.0)])
    # A broad boot: a long slate toe, a pewter heel, copper caps, and a slot of light around the middle.
    plate_flat(p, "Glow", -23.95, -22.85, [(-4.2, -5.6), (4.2, -5.6), (4.7, 4.2), (-4.7, 4.2)])
    plate_flat(p, "Primary", -23.9, -21.9, [(-4.7, 0.6), (4.7, 0.6), (5.2, 4.0), (3.6, 7.35), (-3.6, 7.35), (-5.2, 4.0)], bevel=0.6)
    plate_flat(p, "Primary", -22.1, -20.9, [(-3.3, 0.9), (3.3, 0.9), (3.0, 3.4), (2.2, 4.6), (-2.2, 4.6), (-3.0, 3.4)], bevel=0.45)
    plate_flat(p, "Secondary", -23.9, -21.7, [(-3.4, -7.2), (3.4, -7.2), (4.7, -5.0), (4.7, -1.3), (-4.7, -1.3), (-4.7, -5.0)], bevel=0.55)
    plate_flat(p, "Secondary", -21.9, -20.8, [(-2.4, -5.9), (2.4, -5.9), (3.0, -3.0), (-3.0, -3.0)], bevel=0.4)
    plate_flat(p, "Accent", -22.3, -21.45, [(-2.4, 5.0), (2.4, 5.0), (2.0, 6.9), (-2.0, 6.9)], bevel=0.3)
    for s in (-1, 1):
        for y, ch in ((2.4, "Accent"), (-3.4, "Accent")):
            f = face((s * 4.45, y, -22.8), (0, -s, 0), Z, (s, 0, 0))
            p.far.slab(ch, f, box(-1.15, -0.95, 1.15, 0.95, 0.35), 0.85 if y > 0 else 0.55, 0.14)
            for u in (-0.6, 0.6):
                p.trim.bolt(f, u, 0, 0.85 if y > 0 else 0.55, 0.26)
        for y in (1.6, 3.4, 5.4):
            rivet_(p, (s * (3.7 if y < 5 else 3.2), y, -21.9), Zv, 0.28)
        for y in (-5.6, -2.2):
            rivet_(p, (s * 3.6, y, -21.75), Zv, 0.28)
        ram(p, (s * 3.0, -0.6, -19.2), (s * 3.9, 0.5, -22.4), 0.5)
    for y in (1.7, 2.6, 3.5):
        pipe(p.trim, "Hardware", [(-1.7, y, -20.82), (1.7, y, -20.82)], 0.2, 6, 1)
    for x in (-1.6, 0, 1.6):
        rivet_(p, (x, 5.9, -21.5), Zv, 0.28)


def build():
    return make("ColossusLeg2", PAINTS, (thigh, shin, foot), "Accent")
