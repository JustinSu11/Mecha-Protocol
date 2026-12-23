"""Military hover pad. A factory army lift fan: a thick dark duct with four faceted olive armor segments, a bolted square mount
plate on four arms, a five-blade fan over steel guard vanes and two braided hoses across the top."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = {"Hardware.Fan": [("fan", None)]}
MESHES.update({c: [("main", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")})


def E(a):
    return Vector((math.cos(a), math.sin(a), 0))


def ring_z(q, ch, z0, z1, r0, r1, sides=44, c=0.25):
    h = z1 - z0
    prof = [(0, r1 - c), (c / h, r1), (1 - c / h, r1), (1, r1 - c), (1, r0 + c), (1 - c / h, r0), (c / h, r0), (0, r0 + c), (0, r1 - c)]
    spun(q, ch, (0, 0, z0), (0, 0, z1), prof, sides)


def band(q, ch, a0, a1, section, steps=6):
    """A faceted arc: a section of (radius, z) swept from angle a0 to a1."""
    q.loft(ch, FLAT, [[tuple(E(a0 + (a1 - a0) * i / steps) * r + Vector((0, 0, z))) for r, z in section] for i in range(steps + 1)], True)


def duct(p, marks):
    # The duct ring with a bone lip below and a steel lip above.
    ring_z(p, "Hardware", -2.9, 1.5, 7.5, 9.0)
    ring_z(p, "Secondary", -3.4, -2.8, 7.8, 9.2, 44, 0.12)
    ring_z(p, "Accent", -2.8, -2.5, 8.6, 9.5, 44, 0.08)
    ring_z(p, "Detail", 1.4, 1.85, 7.7, 9.0, 44, 0.12)
    for i in range(4):
        a = i * TAU / 4
        half = 0.66
        # A faceted armor segment, chamfered top and bottom.
        band(
            p,
            "Primary",
            a - half,
            a + half,
            [(8.6, -2.5), (9.4, -2.5), (9.95, -1.8), (9.95, 1.0), (9.2, 2.1), (8.2, 2.1), (8.2, 1.5), (8.6, 1.5)],
        )
        band(p, "Secondary", a - half * 0.62, a + half * 0.62, [(9.8, -1.5), (10.0, -1.3), (10.0, 0.6), (9.8, 0.8)], 4)
        # Flush bolts in even rows along the top slope and the lower edge.
        for k in range(6):
            t = a - half * 0.86 + half * 1.72 * k / 5
            e = E(t)
            flush(p, FR(e * 8.75 + Vector((0, 0, 2.1)), Z, e), 0, 0, 0, 0.23)
        for k in (-1, -0.82, 0.82, 1):
            e = E(a + half * 0.9 * k)
            flush(p, FR(e * 9.93 + Vector((0, 0, -0.4)), e, Z), 0, 0, 0, 0.23)
        # A stencil on two segments, a ribbed cover on the others.
        e = E(a)
        f = FR(e * 9.98 + Vector((0, 0, -0.35)), e, Z)
        if i % 2:
            stencil(marks, f, "05", 1.5, 0.05)
        else:
            ribbed(p, f, 3.6, 1.8, "Secondary", 0.12, 4)
        for k in (-0.36, 0.36):
            e = E(a + k)
            latch(p, FR(e * 9.15 + Vector((0, 0, 1.75)), (e.x * 0.75, e.y * 0.75, 0.66), Z), 0.55)
        # The gap between two segments: a clamp with cooling fins, an arm up to the mount and a lifting eye.
        d = a + TAU / 8
        e = E(d)
        for j in range(4):
            z = -2.2 + j * 0.95
            band(p, "Detail", d - 0.085, d + 0.085, [(8.8, z), (9.65, z), (9.65, z + 0.35), (8.8, z + 0.35)], 2)
        rings = []
        for r, z, w, h in ((8.4, 1.6, 1.15, 0.8), (5.6, 3.0, 0.9, 0.75), (3.0, 2.9, 1.0, 0.75)):
            t = Vector((-e.y, e.x, 0))
            c = e * r + Vector((0, 0, z))
            rings.append(
                [
                    tuple(c + t * u + Vector((0, 0, v)))
                    for u, v in ((-w, -h / 2), (w, -h / 2), (w, h / 4), (w * 0.6, h / 2), (-w * 0.6, h / 2), (-w, h / 4))
                ]
            )
        p.loft("Secondary", FLAT, rings, True)
        eye(p, e * 8.4 + Vector((0, 0, 2.0)), Z, 0.7, (-e.y, e.x, 0))
        p.piston(e * 7.6 + Vector((0, 0, 0.2)), e * 3.4 + Vector((0, 0, 2.4)), 0.42, 0.4)


def mount(p, marks):
    # The square mount plate and the motor under it.
    p.slab("Secondary", frame((0, 0, 3.0), X, Y), box(-4.3, -4.3, 4.3, 4.3, 1.2), 0.7, 0.2)
    p.slab("Primary", frame((0, 0, 3.6), X, Y), box(-3.6, -3.6, 3.6, 3.6, 1.0), 0.4, 0.15)
    for s in (-1, 1):
        row(p, frame((0, 0, 4.0), X, Y), (s * 3.0, -2.6), (s * 3.0, 2.6), 0, 5, 0.25)
        row(p, frame((0, 0, 4.0), X, Y), (-1.6, s * 3.0), (1.6, s * 3.0), 0, 3, 0.25)
    stencil(marks, frame((0, 0, 4.0), X, Y), "05", 1.8, 0.04)
    spun(p, "Hardware", (0, 0, 3.1), (0, 0, -0.4), [(0, 3.0), (0.6, 2.8), (1, 2.2)], 24)
    for j in range(4):
        ring_z(p, "Detail", 0.2 + j * 0.6, 0.45 + j * 0.6, 2.4, 3.35, 24, 0.05)
    spun(p, "Detail", (0, 0, -0.3), (0, 0, -1.4), [(0, 0.9), (1, 0.9)], 12)


def hoses(p):
    for s in (-1, 1):
        pts = [
            Vector((s * 2.2, -s * 2.4, 2.4)),
            Vector((s * 4.9, -s * 2.0, 3.2)),
            Vector((s * 7.2, -s * 0.9, 3.0)),
            Vector((s * 8.4, -s * 0.6, 1.9)),
        ]
        braid(p, pts, 0.42, "Accent")
        p.slab(
            "Hardware",
            frame(E(math.atan2(-0.6, 8.4) if s > 0 else math.atan2(0.6, -8.4)) * 8.5 + Vector((0, 0, 1.6)), X, Y),
            box(-0.6, -0.6, 0.6, 0.6, 0.2),
            0.6,
            0.1,
        )


def guards(p):
    """Steel vanes under the fan, on a small hub."""
    for k in (-4.6, 0.0, 4.6):
        half = math.sqrt(7.9**2 - k * k)
        p.slab("Secondary" if k == 0 else "Detail", frame((0, k, -3.7), X, Y), box(-half, -0.22, half, 0.22, 0.08), 0.45, 0.08)
    p.slab("Secondary", frame((0, 0, -3.75), X, Y), box(-0.45, -7.9, 0.45, 7.9, 0.15), 0.4, 0.08)
    spun(p, "Primary", (0, 0, -3.3), (0, 0, -4.0), [(0, 1.7), (0.6, 1.6), (1, 1.1)], 20)
    boltring(p, (0, 0, -3.95), X, Y, 0.85, 6, 0.2)


def fan(q):
    """Five broad twisted blades with steel leading edges around a banded hub."""
    spun(q, "Detail", (0, 0, -0.9), (0, 0, -2.9), [(0, 2.0), (0.15, 2.5), (0.7, 2.5), (1, 1.9)], 24)
    for i in range(5):
        a = TAU * i / 5
        rings, edge = [], []
        for r, lead, trail, z in ((2.2, 0.36, -0.3, -1.85), (4.8, 0.36, -0.36, -1.9), (7.2, 0.27, -0.33, -1.9)):
            p0, p1 = E(a + lead) * r + Vector((0, 0, z + 0.6)), E(a + trail) * r + Vector((0, 0, z - 0.6))
            up = Vector((0, 0, 0.14))
            rings.append([tuple(p0 - up), tuple(p1 - up), tuple(p1 + up), tuple(p0 + up)])
            edge.append(p0)
        q.loft("Detail", FLAT, rings, True)
        pipe(q, "Hardware", edge, 0.24, 8, 3)


def build():
    b = Remake("MilitaryHoverPad", (20, 20, 8), COL, MESHES)
    b.round = (0, 1)
    look(b, **LOOK)
    marks = b.node("keep", soft=0)
    duct(b.main, marks)
    mount(b.main, marks)
    hoses(b.main)
    guards(b.main)
    fan(b.node("fan", soft=0.06))
    return b
