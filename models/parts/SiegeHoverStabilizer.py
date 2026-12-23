"""Siege hover stabilizer, "Counterweight". The hot shaft of a tower crane's slewing gear stands bare in the middle, and three
big iron counterweights, each cast to another shape, hang on chains from three jib arms that reach far out past the tie rods.
The arms turn slowly around the shaft"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#4b4a50",
    Secondary="#b3321b",
    Accent="#f0b41c",
    Hardware="#1b1918",
    Detail="#b9bec4",
)
MESHES = {
    "Primary.HaloA": [("rotor*", None)],
    "Secondary": [("*", ("Secondary", "Accent"))],
    "Hardware": [("*", ("Hardware", "Primary"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd08a"
PLAIN = 9000


def heat(point, _facing):
    """The shaft runs hot: white yellow in the middle, cherry red toward its ends, with dark bands where the scale cracks."""
    k = min(1, abs(point.z) / 3.4)
    band = 0.55 if int((point.z + 10) * 2.2) % 3 == 0 else 1
    return (band * (1 - 0.3 * k), band * (0.55 - 0.45 * k), band * (0.16 - 0.14 * k))


SHADES = {"Glow": heat}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def at(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def chain(q, a, b, size=0.42):
    """Chain links from a to b, every other one turned a quarter."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    n = max(2, round((b - a).length / (size * 1.45)))
    for i in range(n):
        c = a.lerp(b, (i + 0.5) / n)
        w = u if i % 2 else v
        q.loop("Detail", [c + d * math.cos(TAU * k / 10) * size + w * math.sin(TAU * k / 10) * size * 0.62 for k in range(10)], 0.13, 6)


def build():
    b = Remake("SiegeHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: a slewing ring with teeth, and a short neck
    spun(p, "Hardware", (0, 0, -6), (0, 0, -5.45), [(0, 2.8), (0.3, 3.1), (1, 3.1)], 32)
    for k in range(20):
        a = TAU * k / 20
        bar(p, "Detail", at(a, 2.95, -5.73), at(a, 3.45, -5.73), 0.45, 0.42, 0.08)
    spun(p, "Secondary", (0, 0, -5.45), (0, 0, -4.5), [(0, 2.6), (0.25, 2.2), (0.75, 1.9), (1, 2.0)], 28)
    boltring(p, (0, 0, -5.43), X, Y, 2.65, 10, 0.22)
    # the hot shaft, bare in the middle between two bearing housings
    spun(p, "Glow", (0, 0, -3.8), (0, 0, 3.2), [(0, 1.05), (0.12, 1.3), (0.5, 1.5), (0.88, 1.3), (1, 1.05)], 28)
    for z in (-1.75, 1.15):
        spun(p, "Hardware", (0, 0, z - 0.2), (0, 0, z + 0.2), ring(1.25, 1.85, 0.4, 0.08), 28)
    for k in range(3):  # thin tie rods, between the arms
        a = TAU * k / 3 + TAU / 4 + TAU / 6
        pipe(p, "Detail", [at(a, 1.9, -4.2), at(a, 1.9, 3.5)], 0.14, 8, 1)
    for z0, z1 in ((-4.6, -3.6), (3.0, 4.0)):
        spun(p, "Hardware", (0, 0, z0), (0, 0, z1), [(0, 1.6), (0.2, 2.1), (0.8, 2.1), (1, 1.6)], 28)
        spun(p, "Accent", (0, 0, z1 - 0.12), (0, 0, z1 + 0.16), ring(1.0, 1.75, 0.28, 0.06), 28)
        boltring(p, (0, 0, z1 + 0.02), X, Y, 1.9, 8, 0.19)
    # grease: a brass pot on a pipe at the neck, and black drips under the upper bearing
    for k in range(5):
        a = TAU * k / 5 + 0.3
        spun(p, "Hardware", at(a, 1.62, 3.05), at(a, 1.55, 2.35 - 0.25 * (k % 3)), [(0, 0.26), (0.6, 0.13), (0.85, 0.2), (1, 0.04)], 10)
    spun(trim, "Accent", at(0.5, 2.5, -4.6), at(0.5, 2.5, -3.6), [(0, 0.3), (0.3, 0.5), (0.8, 0.45), (1, 0.2)], 12)
    pipe(trim, "Detail", [at(0.5, 2.5, -4.6), at(0.5, 2.2, -4.85), at(0.5, 1.6, -4.4)], 0.12, 8)

    # everything that turns: the crown, three lattice jibs and what hangs from them
    w = b.node("rotor")
    spun(w, "Hardware", (0, 0, 4.15), (0, 0, 4.95), [(0, 1.9), (0.3, 2.15), (0.8, 2.0), (1, 1.4)], 28)
    spun(w, "Accent", (0, 0, 4.9), (0, 0, 5.5), [(0, 1.0), (0.6, 0.9), (1, 0.35)], 20)
    for k in range(3):
        a = TAU * k / 3 + TAU / 4
        e, t = at(a, 1, 0), at(a + math.pi / 2, 1, 0)
        for s in (-1, 1):
            u, v = at(a, 1.4, 4.35) + t * s * 0.7, at(a, 5.7, 4.35) + t * s * 0.32
            bar(w, "Secondary", u, v, 0.58, 0.7, 0.12)
            bar(w, "Secondary", at(a, 0.6, 5.55), v, 0.36, 0.36, 0.07)
        for i in range(4):
            r0, r1 = 1.7 + i * 1.0, 2.2 + i * 1.0
            wide = lambda r: 0.7 - 0.38 * (r - 1.4) / 4.3
            bar(w, "Secondary", at(a, r0, 4.35) + t * wide(r0), at(a, r1, 4.35) - t * wide(r1), 0.3, 0.3, 0.05)
            bar(w, "Secondary", at(a, r1, 4.35) - t * wide(r1), at(a, r0 + 1.0, 4.35) + t * wide(r0 + 1.0), 0.3, 0.3, 0.05)
        # the pulley at the tip
        tip = at(a, 5.45, 4.0)
        spun(w, "Accent", tip - t * 0.3, tip + t * 0.3, [(0, 0.45), (0.2, 0.62), (0.5, 0.45), (0.8, 0.62), (1, 0.45)], 16)
        c = at(a, 4.45, 0)
        f = face(c + e * 1.0, t, Z, e)
        # three weights, each cast another way
        if k == 0:  # a stack of slabs
            low, high = -3.3, 1.5
            for i, (z, wx) in enumerate(((low, 2.9), (low + 1.25, 2.7), (low + 2.5, 2.4), (low + 3.75, 1.9))):
                w.slab("Primary", frame((c.x, c.y, z), t, e), box(-wx / 2, -0.95, wx / 2, 0.95, 0.35), 1.12, 0.18)
        elif k == 1:  # a great iron drum with a belly
            low, high = -3.5, 1.1
            spun(
                w,
                "Primary",
                (c.x, c.y, low),
                (c.x, c.y, high),
                [(0, 0.9), (0.08, 1.35), (0.3, 1.5), (0.55, 1.4), (0.75, 1.0), (0.9, 0.75), (1, 0.35)],
                24,
            )
            spun(w, "Hardware", (c.x, c.y, -2.35), (c.x, c.y, -1.95), ring(1.3, 1.62, 0.4, 0.07), 24)
        else:  # a wedge block, wide at the bottom
            low, high = -3.1, 1.6
            plane = face(c - e * 0.8, t, Z, e)
            w.slab(
                "Primary", plane, [(-1.45, low), (1.45, low), (1.45, low + 1.4), (0.75, high), (-0.75, high), (-1.45, low + 1.4)], 1.7, 0.25
            )
        # hazard stripes along the lower edge only
        front = {0: 0.97, 1: 1.45, 2: 0.95}[k]
        stripes(w, face(c + e * front + Vector((0, 0, low + 0.55)), t, Z, e), 2.0 if k != 1 else 1.3, 0.55, 4, "Accent", "Hardware")
        for x in (-0.55, 0.55):
            w.bolt(face(c + e * (front - 0.02) + Vector((0, 0, -0.9)), t, Z, e), x, 0, 0, 0.24)
        # the shackle and the chains up to the pulley
        eye = c + Vector((0, 0, high + 0.25))
        w.loop("Hardware", [eye + t * math.cos(TAU * i / 12) * 0.5 + Vector(Z) * math.sin(TAU * i / 12) * 0.45 for i in range(12)], 0.2, 8)
        chain(w, eye + Vector((0, 0, 0.3)), at(a, 5.2, 3.9))
        chain(w, eye + Vector((0, 0, 0.3)), at(a, 3.4, 4.2))
        # a spring damper from the weight back to the shaft's lower collar
        spring(w, at(a, 1.9, -1.75), at(a, 3.3, -1.75), 0.38, 5, 0.11, "Accent")
    b.shine = dict(
        Primary=(0.6, 0.5),
        Secondary=(0.3, 0.55),
        Accent=(0.5, 0.4),
        Detail=(0.85, 0.32),
    )
    chips(w, 50, 5, "Primary", 0.7)
    return b
