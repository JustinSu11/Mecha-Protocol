"""Street hover pad. A polished duct ring under four striped cobalt cowls, a chrome-hubbed five-blade fan, coil-overs on the four
arms and twin heat-tinted pipes over the top. y is forward, z is up."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
MESHES = {
    "Hardware.Fan": [("fan", None)],
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory"))],
    "Accent": [("main", ("Accent", "Copper", "Red", "Foam", "Gold"))],
    "Hardware": [("main", ("Hardware", "Rock", "Void"))],
    "Detail": [("main", ("Detail",))],
}
PLAIN = 11000
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def flush(q, at, out, r=0.17):
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 14)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


def polar(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def lathe(q, ch, prof, sides=48):
    """A ring around z from (z, r) points."""
    q.loft(ch, FLAT, [[tuple(polar(TAU * i / sides, r, z)) for i in range(sides)] for z, r in prof + prof[:1]], False)


def duct(p):
    lathe(
        p, "Hardware", [(-3.3, 7.3), (-3.5, 7.9), (-3.3, 8.9), (-2.6, 9.4), (-0.2, 9.4), (0.4, 8.8), (0.4, 7.7), (-0.2, 7.2), (-2.8, 7.1)]
    )
    lathe(p, "Accent", [(-4.0, 7.6), (-4.0, 8.4), (-3.6, 8.8), (-3.1, 8.6), (-3.1, 7.5), (-3.6, 7.3)])
    for k in range(20):
        a = TAU * (k + 0.5) / 20
        flush(p, polar(a, 8.0, -4.0 + 0.04), -Z, 0.22)
    for k in range(4):  # armour cowls with gaps between
        mid = math.pi / 4 + k * math.pi / 2 + math.pi / 4
        a0, a1 = mid - 0.66, mid + 0.66
        arc(p, "Primary", FLAT, 9.15, 9.92, a0, a1, -2.7, 0.3, 0.25, 12, 0.92)
        arc(p, "Primary", FLAT, 7.9, 9.5, a0 + 0.03, a1 - 0.03, 0.3, 1.0, 0.2, 12, 0.92)
        for z0 in (-0.85, -0.2):
            arc(p, "Secondary", FLAT, 9.85, 10.0, a0 + 0.05, a1 - 0.05, z0, z0 + 0.4, 0.05, 12)
        for d in (-0.2, 0.0, 0.2):  # drilled dimples
            n = polar(mid + d, 1)
            o = polar(mid + d, 9.9, -1.7)
            spun(p, "Accent", o - n * 0.08, o + n * 0.14, [(0, 0.72), (1, 0.64), (1, 0.48), (0, 0.42)], 18)
            spun(p, "Hardware", o - n * 0.05, o + n * 0.05, [(0, 0.5), (1, 0.5)], 16)
        arc(p, "Accent", FLAT, 9.1, 9.97, a0 + 0.02, a1 - 0.02, -2.9, -2.45, 0.1, 12)
        for a in (a0 + 0.1, a1 - 0.1):
            flush(p, polar(a, 9.9, -1.7), polar(a, 1), 0.28)
        for a in (a0 + 0.17, a1 - 0.17):
            flush(p, polar(a, 8.75, 1.0), Z, 0.32)
        for d in (-0.22, 0.0, 0.22):  # louvres on top of each cowl
            a = mid + d
            p.slab(
                "Hardware",
                face(polar(a, 8.7, 0.98), polar(a + math.pi / 2, 1), polar(a, 1), Z),
                box(-0.5, -0.55, 0.5, 0.55, 0.2),
                0.14,
                0.04,
            )
    for k in range(4):  # clamp plates with a coil-over in each gap
        a = k * math.pi / 2 + math.pi / 4
        n, t = polar(a, 1), polar(a + math.pi / 2, 1)
        g = face(n * 9.3 + Z * -1.3, t, Z, n)
        p.slab("Detail", g, box(-1.0, -1.7, 1.0, 1.7, 0.4), 0.25, 0.08)
        for z in (-1.35, 1.35):
            p.slab("Primary", g @ Matrix.Translation((0, z, 0.2)), box(-0.85, -0.25, 0.85, 0.25, 0.1), 0.2, 0.05)
        coilover(p, n * 9.45 + Z * -2.6, n * 9.45 + Z * 0.3, 0.42)


def middle(p):
    # square mount plate on four arms
    p.slab("Primary", frame((0, 0, 2.7), X, Y), box(-4.6, -4.6, 4.6, 4.6, 1.2), 0.7, 0.18)
    p.slab("Hardware", frame((0, 0, 3.35), X, Y), box(-4.0, -4.0, 4.0, 4.0, 1.0), 0.65, 0.12)
    for x in (-3.3, 0, 3.3):
        for y in (-3.3, 0, 3.3):
            if x or y:
                flush(p, (x, y, 3.92), Z, 0.34)
    lathe(p, "Accent", [(3.7, 0.9), (3.7, 1.9), (3.95, 1.75), (3.95, 1.0)], 28)
    for x0 in (-0.65, 0.1):
        p.slab("Secondary", frame((x0 + 0.27, 0, 4.0), X, Y), box(-0.27, -0.85, 0.27, 0.85, 0.08), 0.06, 0.02)
    # motor under the plate
    spun(p, "Hardware", (0, 0, 2.8), (0, 0, -0.6), [(0, 3.0), (0.1, 2.5), (0.9, 2.3), (1, 1.6)], 32)
    for z in (0.3, 0.95, 1.6):
        lathe(p, "Detail", [(z, 2.0), (z, 2.85), (z + 0.12, 3.0), (z + 0.32, 2.85), (z + 0.32, 2.0)], 32)
    spun(p, "Detail", (0, 0, -0.6), (0, 0, -1.8), [(0, 0.6), (1, 0.6)], 16)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        u, t = polar(a, 1), polar(a + math.pi / 2, 1)
        g = face((0, 0, 1.55), u, t, Z)
        p.slab("Primary", g, [(2.4, -0.95), (7.9, -0.65), (7.9, 0.65), (2.4, 0.95)], 0.7, 0.18)
        for y0 in (-0.42, 0.1):
            p.slab("Secondary", g @ Matrix.Translation((0, 0, 0.7)), box(3.0, y0, 7.0, y0 + 0.32, 0.06), 0.12, 0.03)
        p.slab("Detail", face(u * 7.6 + Z * 0.3, u, Z, t), box(-0.5, -0.3, 0.5, 1.7, 0.2), 0.5, 0.08)
        coilover(p, u * 3.6 + Z * 3.3, u * 8.2 + Z * 1.8, 0.62)
    # guard vanes and a guard ring under the fan
    for k in range(4):
        a = k * math.pi / 2
        pipe(p, "Accent", [tuple(polar(a, 7.5, -3.5)), tuple(polar(a, 1.4, -3.55))], 0.26, 14, 1)
        fitting(p, polar(a, 7.5, -3.5), -polar(a, 1), 0.24, "Red", "Foam")
    lathe(p, "Detail", [(-3.75, 4.3), (-3.75, 4.75), (-3.35, 4.75), (-3.35, 4.3)], 36)
    spun(p, "Primary", (0, 0, -3.2), (0, 0, -3.95), [(0, 1.7), (0.6, 1.6), (1, 1.0)], 24)
    flush(p, (0, 0, -3.95), -Z, 0.5)
    # twin polished pipes over the top, one on each side of the plate
    for s in (1, -1):
        way = [(s * 2.3, -7.9, 0.9), (s * 5.3, -5.0, 2.5), (s * 5.6, 0, 2.8), (s * 5.3, 5.0, 2.5), (s * 2.3, 7.9, 0.9)]
        P = pipe(p, "Accent", way, 0.55, 16, 5)
        for i in (len(P) // 4, 3 * len(P) // 4):
            vband(p, P[i], P[i + 1] - P[i - 1], 0.55)
        for e, n in ((P[0], P[1]), (P[-1], P[-2])):
            fitting(p, e, n - e, 0.42, "Copper", "Foam")
        anline(p, [(s * 3.9, -2.4, 3.1), (s * 5.2, -2.8, 3.7), (s * 6.8, -4.2, 2.4), (s * 6.0, -6.0, 0.9)], 0.3)
        anline(p, [(s * 3.9, 2.4, 3.1), (s * 6.6, 2.0, 3.4), (s * 8.3, 1.0, 1.2)], 0.3)


def fan(q):
    spun(q, "Hardware", (0, 0, -1.3), (0, 0, -2.6), [(0, 1.7), (0.7, 1.7), (1, 1.4)], 28)
    spun(q, "Accent", (0, 0, -2.5), (0, 0, -3.15), [(0, 1.3), (0.5, 1.0), (1, 0.3)], 24)
    for k in range(5):
        a = TAU * k / 5
        rings = []
        for r, w, pitch, lead in ((1.4, 1.1, 0.55, 0.0), (3.2, 1.9, 0.48, 0.02), (5.2, 2.5, 0.38, 0.07), (6.7, 2.0, 0.32, 0.12)):
            u, t = polar(a + lead, 1), polar(a + lead + math.pi / 2, 1)
            c = u * r + Z * -2.3
            chord = t * math.cos(pitch) + Z * math.sin(pitch)
            n = u.cross(chord).normalized() * 0.16
            rings.append([tuple(c - chord * w * 0.5), tuple(c - n), tuple(c + chord * w * 0.5), tuple(c + n)])
        q.loft("Ivory", FLAT, rings)
        flush(q, polar(a + TAU / 10, 1.0, -2.6), -Z, 0.24)


def build():
    b = Remake("StreetHoverPad", (20, 20, 8), STREET, MESHES)
    b.round = (0, 1)
    look3(b)
    duct(b.main)
    middle(b.main)
    fan(b.node("fan"))
    return b
