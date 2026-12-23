"""Siege hover stabilizer, "Counterweight". Four stacks of cast crane weights ride around a hot bearing inside a squat cage of riveted
girders, and a flyball governor on top watches their speed. The cage looks the same from every side, so it stands, sticks out or
hangs below alike"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#f0a818",
    Secondary="#9a2f1c",
    Accent="#d6a04a",
    Hardware="#1f1c1b",
    Detail="#bfc3c6",
)
MESHES = {
    "Primary.HaloA": [("rotor*", None)],
    "Detail.HaloB": [("governor", None)],
    "Secondary": [("*", ("Secondary", "Accent", "Primary"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd08a"
PLAIN = 9000


def heat(point, _facing):
    """The bearing runs hot: yellow in the middle of the shaft, cherry red toward its ends."""
    k = min(1, abs(point.z) / 3.2)
    return (1, 0.42 - 0.3 * k, 0.1 - 0.08 * k)


SHADES = {"Glow": heat}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def at(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def out(a, r, z):
    """A plane on the rotor that looks away from its axis."""
    return face(at(a, r, z), at(a + math.pi / 2, 1, 0), Z, at(a, 1, 0))


def sector(a, half, r0, r1, n=6):
    """The outline of one crane weight seen from above, with cut corners."""
    outer = [(math.cos(a + half * (2 * i / n - 1)) * r1, math.sin(a + half * (2 * i / n - 1)) * r1) for i in range(n + 1)]
    inner = [(math.cos(a + half * s) * r0, math.sin(a + half * s) * r0) for s in (1, 0, -1)]
    return outer + inner


def build():
    b = Remake("SiegeHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: a short thick collar with a ring of bolts
    spun(p, "Hardware", (0, 0, -6), (0, 0, -5.45), [(0, 3.5), (0.3, 3.8), (1, 3.8)], 32)
    spun(p, "Secondary", (0, 0, -5.45), (0, 0, -4.4), [(0, 3.2), (0.25, 2.8), (0.75, 2.8), (1, 3.1)], 32)
    boltring(p, (0, 0, -5.43), X, Y, 3.35, 10, 0.24)
    # the cage: two eight sided girder rings, open in the middle, and four posts
    corners = [at(TAU * (i + 0.5) / 8, 5.75, 0) for i in range(8)]
    for z in (-3.95, 3.95):
        for i in range(8):
            u, v = corners[i] + Vector((0, 0, z)), corners[(i + 1) % 8] + Vector((0, 0, z))
            d = (v - u).normalized() * 0.2
            bar(p, "Secondary", u - d, v + d, 0.95, 0.8, 0.16)
            mid = (u + v) / 2
            e = Vector((mid.x, mid.y, 0)).normalized()
            f = face(mid + e * 0.46, v - u, Z, e)
            for x in (-1.4, -0.7, 0.7, 1.4):
                p.rivet(f, x, 0, 0.02, 0.15)
            p.slab("Hardware", f, box(-0.3, -0.3, 0.3, 0.3, 0.1), 0.14, 0.03)
        for k in range(4):  # spokes that carry the bearing
            a = TAU * k / 4 + TAU / 8
            bar(p, "Secondary", at(a, 0.8, z), at(a, 5.3, z), 0.75, 0.6, 0.12)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        e, t = at(a, 1, 0), at(a + math.pi / 2, 1, 0)
        bar(p, "Secondary", at(a, 5.25, -4.2), at(a, 5.25, 4.2), 0.95, 0.95, 0.18)
        for z in (-3.0, 3.0):  # gussets
            f = face(at(a, 5.75, z), t, Z, e)
            s = 1 if z < 0 else -1
            p.slab("Hardware", f, [(-0.55, -0.7 * s), (0.55, -0.7 * s), (0.3, 0.7 * s), (-0.3, 0.7 * s)][::s], 0.18, 0.05)
            p.bolt(f, 0, -0.35 * s, 0.18, 0.18)
            p.bolt(f, 0, 0.2 * s, 0.18, 0.18)
    # the bearing housings at both ends of the shaft
    for s in (-1, 1):
        spun(p, "Hardware", (0, 0, s * 3.45), (0, 0, s * 4.55), [(0, 1.45), (0.2, 1.7), (0.8, 1.7), (1, 1.25)], 24)
        spun(p, "Accent", (0, 0, s * 4.5), (0, 0, s * 4.9), [(0, 1.05), (0.6, 1.0), (1, 0.6)], 20)
        boltring(p, (0, 0, s * 4.53), X, Y if s > 0 else (0, -1, 0), 1.4, 6, 0.16)
        spun(p, "Accent", (0, 0, s * 3.15), (0, 0, s * 3.5), ring(1.2, 1.95, 0.35, 0.08), 28)
    # the hot shaft, with bronze collars between the weights' plates
    g = b.node("lit")
    spun(g, "Glow", (0, 0, -3.2), (0, 0, 3.2), [(0, 1.7), (0.5, 2.1), (1, 1.7)], 28)
    for k in range(8):  # iron bars around the hot shaft, so that it shows as a firebox and not as a lamp
        a = TAU * k / 8 + 0.2
        bar(p, "Hardware", at(a, 2.12, -3.2), at(a, 2.12, 3.2), 0.34, 0.3, 0.07)
    # the four stacks of weights: three cast plates each, with hazard paint, lugs and two tie bolts through the stack
    w = b.node("rotor")
    half = math.radians(27)
    for k in range(4):
        a = TAU * k / 4
        for i, z in enumerate((-3.0, -0.95, 1.1)):
            w.slab("Primary", frame((0, 0, z), X, Y), sector(a, half, 2.45, 4.5), 1.75, 0.2)
            # black hazard chevrons on the outer face
            for j in (-1, 0, 1):
                aa = a + j * 0.3
                r = 4.5 * math.cos(abs(j) * 0.02) + 0.0
                w.slab("Hardware", out(aa, r - 0.05, z + 0.88), [(-0.48, -0.66), (0.04, -0.66), (0.48, 0.66), (-0.04, 0.66)], 0.14, 0.03)
            # the handhold notch and steel corner plates
            for j in (-1, 1):
                w.bolt(out(a + j * 0.47, 4.46, z + 0.88), 0, 0, 0, 0.22)
        for j in (-1, 1):
            c = at(a + j * 0.25, 3.45, 0)
            spun(w, "Detail", (c.x, c.y, -3.3), (c.x, c.y, 3.15), [(0, 0.2), (1, 0.2)], 10)
            for z in (-3.3, 2.88):
                spun(w, "Detail", (c.x, c.y, z), (c.x, c.y, z + 0.38), ring(0, 0.45, 0.38, 0.08), 6)
        c = at(a, 3.45, 3.0)
        t = at(a + math.pi / 2, 0.55, 0)
        w.loop(
            "Hardware",
            [
                c - t + Vector((0, 0, -0.1)),
                c - t * 0.6 + Vector((0, 0, 0.38)),
                c + t * 0.6 + Vector((0, 0, 0.38)),
                c + t + Vector((0, 0, -0.1)),
            ],
            0.15,
            8,
        )
        # a spoke plate that ties the stack to the shaft
        for z in (-2.1, 2.2):
            bar(w, "Hardware", at(a, 1.9, z), at(a, 2.6, z), 1.1, 0.45, 0.1)
    for z in (-1.1, 0.95):
        spun(w, "Accent", (0, 0, z - 0.14), (0, 0, z + 0.14), ring(1.9, 2.4, 0.28, 0.06), 28)
    # on top the flyball governor, and a grease cup under the foot of each spoke
    q = b.node("governor")
    spun(q, "Detail", (0, 0, 4.85), (0, 0, 6.0), [(0, 0.3), (0.8, 0.3), (1, 0.18)], 12)
    spun(q, "Detail", (0, 0, 5.05), (0, 0, 5.35), ring(0, 0.62, 0.3, 0.07), 14)
    for s in (-1, 1):
        pipe(q, "Detail", [(0, 0, 5.85), (s * 1.0, 0, 5.6), (s * 1.75, 0, 5.3)], 0.15, 8, 1)
        pipe(q, "Detail", [(0, 0, 5.15), (s * 1.1, 0, 5.3)], 0.12, 8, 1)
        q.ball("Detail", (s * 1.9, 0, 5.28), 0.66, 18)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        c = at(a, 3.4, 4.2)
        spun(trim, "Accent", c, c + Vector((0, 0, 0.75)), [(0, 0.25), (0.35, 0.22), (0.5, 0.42), (0.85, 0.42), (1, 0.15)], 12)
    b.shine = dict(
        Primary=(0.25, 0.45),
        Secondary=(0.3, 0.55),
        Accent=(0.8, 0.35),
        Detail=(0.85, 0.32),
    )
    chips(p, 40, 3, "Secondary", 0.8)
    chips(w, 40, 5, "Primary", 0.7)
    return b
