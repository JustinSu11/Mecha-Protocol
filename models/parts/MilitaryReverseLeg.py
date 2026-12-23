"""Military reverse-joint leg. Army steel from a factory: faceted olive plates with even rows of flush bolts over a dark frame, a big
actuator behind the thigh, a finned shin with twin rams, and a broad three-point foot. Latches, lifting eyes and bone stencils.
The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = {
    f"{channel}.{name}": [(name.lower(), colors)]
    for name in ("Thigh", "Shin", "Foot")
    for channel, colors in (
        ("Primary", ("Primary",)),
        ("Secondary", ("Secondary", "Hardware")),
        ("Accent", ("Accent",)),
        ("Detail", ("Detail",)),
    )
}

XV, YV, ZV = Vector(X), Vector(Y), Vector(Z)
# y is forward, so the knee that bends backward is at -y.
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
THIGH, SHIN = KNEE - HIP, ANKLE - KNEE
TF = Vector((0, -THIGH.z, THIGH.y)).normalized()
SF = Vector((0, -SHIN.z, SHIN.y)).normalized()
TU, SU = -THIGH.normalized(), -SHIN.normalized()


def th(t, ahead=0.0, out=0.0):
    return HIP + THIGH * t + TF * ahead + XV * out


def sh(t, ahead=0.0, out=0.0):
    return KNEE + SHIN * t + SF * ahead + XV * out


def beam(q, ch, stations, front, c=0.35):
    """A chamfered bar through (point, half width, half depth)."""
    front = Vector(front).normalized()
    rings = []
    for at, w, d in stations:
        k = min(c, w * 0.6, d * 0.6)
        pts = ((-w + k, -d), (w - k, -d), (w, -d + k), (w, d - k), (w - k, d), (-w + k, d), (-w, d - k), (-w, -d + k))
        rings.append([tuple(Vector(at) + XV * u + front * v) for u, v in pts])
    q.loft(ch, F, rings, True)


def drum(q, at, r, half):
    """A joint: a dark drum with steel bands, and on each side an olive cap, a bone ring and a ring of bolts."""
    prof = [(0, r * 0.8), (0.05, r), (0.2, r), (0.24, r * 0.84), (0.76, r * 0.84), (0.8, r), (0.95, r), (1, r * 0.8)]
    spun(q, "Hardware", at - XV * half, at + XV * half, prof, 28)
    for s in (-1, 1):
        e = at + XV * s * half
        spun(q, "Primary", e - XV * s * 0.1, e + XV * s * 0.45, [(0, r * 0.9), (0.6, r * 0.88), (1, r * 0.72)], 24)
        spun(q, "Accent", e + XV * s * 0.4, e + XV * s * 0.58, [(0, r * 0.52), (1, r * 0.5)], 20)
        spun(q, "Secondary", e + XV * s * 0.5, e + XV * s * 0.82, [(0, r * 0.4), (0.6, r * 0.38), (1, r * 0.25)], 16)
        boltring(q, e + XV * s * 0.46, Y, Z, r * 0.7, 6, 0.21)


def bar(q, a, b, r=0.22, ch="Detail"):
    pipe(q, ch, [a, b], r, 8, 1)


def thigh(p):
    # The square mount plate with its bolt rows.
    p.slab("Secondary", frame((0, 0, 24.0), X, Y), box(-4.9, -4.9, 4.9, 4.9, 1.3), 1.0, 0.22)
    p.slab("Hardware", frame((0, 0, 23.55), X, Y), box(-4.3, -4.3, 4.3, 4.3, 1.1), 0.5, 0.1)
    for s in (-1, 1):
        for f, a, b in ((FR((0, s * 4.9, 24.5), (0, s, 0), Z), -3.2, 3.2), (FR((s * 4.9, 0, 24.5), (s, 0, 0), Z), -3.2, 3.2)):
            row(p, f, (a, 0), (b, 0), 0, 5, 0.22)
    # The yoke: a cheek on each side of the hip drum.
    for s in (-1, 1):
        f = FR((s * 4.55, 0, 21.9), (s, 0, 0), Z)
        p.slab("Secondary", f, [(-3.5, 2.1), (-2.4, -1.6), (-1.2, -2.6), (1.2, -2.6), (2.4, -1.6), (3.5, 2.1)], 0.7, 0.2)
        for u in (-2.3, 2.3):
            flush(p, f, u, 1.2, 0.7, 0.27)
    drum(p, HIP, 2.55, 4.75)
    # The dark frame down to the knee.
    beam(p, "Hardware", [(th(0.07), 2.6, 1.7), (th(0.5), 3.0, 2.0), (th(0.86), 2.4, 1.4)], TF)
    # Front armor: a big faceted plate over a dark backing, and a second plate low on it.
    front = FR(th(0.45, 2.3), TF, TU)
    p.slab("Secondary", front, box(-4.75, -6.3, 4.75, 6.0, 1.6), 0.55, 0.14)
    plate(p, front @ Matrix.Translation((0, 1.2, 0.55)), 9.0, 9.0, "Primary", 0.65, 2.0)
    stencil(p, front @ Matrix.Translation((0, 2.6, 0)), "05", 2.0, 1.4)
    chevrons(p, front @ Matrix.Translation((0, -0.8, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3, 1.6, 1.4)
    ribbed(p, front @ Matrix.Translation((0, -4.9, 0.55)), 6.6, 2.5, "Primary", 0.55, 5)
    # Side armor, each with a ribbed cover, latches, a bone strip and a lifting eye.
    for s in (-1, 1):
        side = FR(th(0.47, -0.1, s * 3.9), (s, 0, 0), TU)
        p.slab("Secondary", side, box(-3.65, -6.4, 3.65, 6.4, 1.4), 0.4, 0.12)
        plate(p, side @ Matrix.Translation((0, 0.4, 0.38)), 6.6, 11.0, "Primary", 0.6, 1.4, raise_=False)
        ribbed(p, side @ Matrix.Translation((0, -1.7, 0.95)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 5.4, 3.3, "Secondary", 0.3, 4)
        for u in (-1.4, 1.4):
            latch(p, side @ Matrix.Translation((u, 2.0, 1.0)), 0.95)
        p.slab("Accent", side @ Matrix.Translation((0, 4.4, 0.95)), box(-1.6, -0.35, 1.6, 0.35, 0.15), 0.1, 0.02)
        eye(p, th(0.04, 0.4, s * 5.05), TU, 0.55, Y)
    # The actuator behind: a finned oil tank, a fat ram down to the knee, and two hoses.
    a, b = th(0.1, -3.5), th(0.55, -3.5)
    spun(p, "Secondary", a, b, [(0, 0.9), (0.06, 1.55), (0.94, 1.55), (1, 1.2)], 20)
    for t in (0.22, 0.36, 0.5, 0.64, 0.78):
        spun(p, "Detail", a.lerp(b, t), a.lerp(b, t + 0.06), [(0, 1.75), (0.5, 2.0), (1, 1.75)], 18)
    end = th(0.9, -2.0)
    spun(p, "Detail", b, b.lerp(end, 0.7), [(0, 0.75), (1, 0.75)], 16)
    spun(p, "Accent", b, b.lerp(end, 0.14), [(0, 1.15), (1, 1.0)], 16)
    spun(p, "Hardware", b.lerp(end, 0.65), end, [(0, 0.85), (0.3, 1.1), (1, 1.0)], 12)
    for s in (-1, 1):
        bar(p, end, end + XV * s * 2.6, 0.55, "Hardware")
        braid(p, [th(0.14, -3.6, s * 1.6), th(0.3, -4.3, s * 2.7), th(0.66, -3.9, s * 2.8), th(0.9, -1.6, s * 2.9)], 0.34, "Accent")
        for t in (0.3, 0.68):
            bar(p, th(t, -1.0, s * 2.0), th(t, -3.7, s * 2.6), 0.35, "Hardware")


def shin(p):
    drum(p, KNEE, 2.15, 4.8)
    # A slim dark spine with cooling fins.
    beam(p, "Hardware", [(sh(0.06), 2.0, 1.1), (sh(0.5), 1.5, 1.0), (sh(0.96), 1.7, 1.0)], SF)
    for i in range(6):
        t = 0.34 + i * 0.082
        beam(p, "Detail", [(sh(t), 2.6, 1.45), (sh(t + 0.028), 2.6, 1.45)], SF, 0)
    # The fork around the knee drum.
    for s in (-1, 1):
        beam(p, "Secondary", [(sh(0.04, 0, s * 3.3), 0.55, 1.4), (sh(0.26, 0, s * 3.0), 0.6, 1.5)], SF, 0.25)
    bar(p, sh(0.22, 0, -3.5), sh(0.22, 0, 3.5), 0.6, "Secondary")
    # One armor plate in front: a pointed, keeled shield, narrow at the ankle.
    f = FR(sh(0.52, 1.55), SF, SU)
    out = [(-1.9, -8.2), (1.9, -8.2), (2.4, -3.0), (3.7, 4.6), (2.3, 7.4), (0, 6.4), (-2.3, 7.4), (-3.7, 4.6), (-2.4, -3.0)]
    p.slab("Secondary", f, [(u * 1.1, v * 1.04) for u, v in out], 0.45, 0.12)
    p.slab("Primary", f @ Matrix.Translation((0, 0, 0.4)), out, 0.65, 0.22)
    p.slab("Primary", f @ Matrix.Translation((0, 0, 0.98)), [(-0.7, -7.2), (0.7, -7.2), (1.5, 4.6), (0, 5.6), (-1.5, 4.6)], 0.4, 0.25)
    for s in (-1, 1):
        row(p, f, (s * 1.65, -6.8), (s * 2.95, 3.9), 1.05, 7, 0.19)
    stencil(p, f @ Matrix.Translation((0, 0.8, 0)), "51", 1.05, 1.4)
    p.slab("Accent", f @ Matrix.Translation((0, -4.0, 1.36)), box(-1.0, -0.28, 1.0, 0.28, 0.1), 0.1, 0.02)
    for s in (-1, 1):
        latch(p, f @ Matrix.Translation((s * 2.2, 5.2, 1.05)), 0.7)
    # Twin rams behind.
    for s in (-1, 1):
        a, b = sh(0.14, -2.25, s * 1.8), sh(0.9, -2.0, s * 1.8)
        m = a.lerp(b, 0.56)
        spun(p, "Secondary", a, m, [(0, 0.6), (0.06, 0.95), (0.9, 0.95), (0.92, 1.15), (1, 1.1)], 18)
        for t in (0.15, 0.7):
            spun(p, "Accent", a.lerp(m, t), a.lerp(m, t + 0.09), [(0, 1.08), (1, 1.08)], 14)
        spun(p, "Detail", m, b, [(0, 0.55), (1, 0.55)], 14)
        for at, t in ((a, 0.14), (b, 0.9)):
            bar(p, at - XV * s * 0.3, at + XV * s * 0.9, 0.6, "Hardware")
            bar(p, at, sh(t, -0.4, s * 1.2), 0.45, "Hardware")
        braid(p, [sh(0.2, -2.6, s * 2.6), sh(0.42, -3.0, s * 3.2), sh(0.68, -2.2, s * 3.0), sh(0.88, -0.6, s * 2.4)], 0.26, "Accent")
    drum(p, ANKLE, 1.85, 3.4)


def foot(p):
    # The ankle block between two cheeks.
    for s in (-1, 1):
        f = FR((s * 3.55, 4, -19.5), (s, 0, 0), Z)
        p.slab("Secondary", f, [(-2.6, -3.6), (2.6, -3.6), (2.0, 1.6), (1.0, 3.0), (-1.0, 3.0), (-2.0, 1.6)], 0.75, 0.2)
        for u in (-1.6, 0, 1.6):
            flush(p, f, u, -2.6, 0.75, 0.25)
    beam(p, "Hardware", [((0, 4, -18.5), 3.3, 1.6), ((0, 4, -22.5), 3.4, 2.4)], Y)
    # The middle pad of the foot.
    beam(p, "Hardware", [((0, 3.6, -25), 4.0, 3.4), ((0, 3.6, -24.2), 4.3, 3.7)], Y, 0.8)
    beam(p, "Secondary", [((0, 3.6, -24.25), 4.4, 3.6), ((0, 3.6, -22.8), 4.4, 3.6), ((0, 3.8, -21.6), 3.4, 2.5)], Y, 1.0)
    ribbed(p, FR((0, -0.05, -22.9), (0, -1, 0), Z), 5.0, 1.9, "Secondary", 0.25, 5)
    for s in (-1, 1):
        x = XV * s * 3.55
        # A thick toe forward, with its own armor cap.
        beam(p, "Hardware", [(x + Vector((0, 4, -24.6)), 1.85, 0.4), (x + Vector((s * 0.3, 9.8, -24.6)), 1.6, 0.4)], Z, 0.25)
        beam(
            p,
            "Secondary",
            [
                (x + Vector((0, 4, -23.1)), 1.65, 1.2),
                (x + Vector((s * 0.2, 7.2, -23.4)), 1.65, 0.9),
                (x + Vector((s * 0.3, 9.6, -23.8)), 1.3, 0.5),
            ],
            Z,
        )
        cap = [
            (x + Vector((s * 0.1, 5.2, -21.9)), 1.9, 0.45),
            (x + Vector((s * 0.2, 7.6, -22.4)), 1.95, 0.45),
            (x + Vector((s * 0.35, 9.95, -23.6)), 1.5, 0.4),
        ]
        beam(p, "Primary", cap, Z, 0.4)
        slope = Vector((0, 0.45, 1)).normalized()
        g = FR(x + Vector((s * 0.15, 6.4, -21.68)), slope, Y)
        for u in (-1.2, 1.2):
            row(p, g, (u, -0.8), (u, 1.0), 0, 3, 0.19)
        p.slab("Accent", g, box(-0.55, -0.25, 0.55, 0.25, 0.1), 0.14, 0.02)
        # The ram that moves the toe.
        p.piston(Vector((s * 2.6, 5.2, -18.2)), Vector((s * 3.6, 7.6, -22.0)), 0.55, 0.45)
        eye(p, (s * 3.55, 4.6, -21.7), Z, 0.5, Y)
    # The heel spur with its cap and ram.
    beam(p, "Hardware", [((0, 1, -24.5), 1.5, 0.5), ((0, -8.6, -24.6), 1.1, 0.4)], Z, 0.25)
    beam(p, "Secondary", [((0, 1, -23.2), 1.5, 1.0), ((0, -5, -23.5), 1.3, 0.8), ((0, -8.4, -23.9), 1.0, 0.4)], Z)
    beam(p, "Primary", [((0, -2.6, -22.3), 1.8, 0.45), ((0, -6, -22.8), 1.7, 0.45), ((0, -8.8, -23.8), 1.2, 0.4)], Z, 0.4)
    g = FR((0, -4.3, -22.0), (0, -0.15, 1), Y)
    for u in (-1.1, 1.1):
        row(p, g, (u, -1.1), (u, 1.1), 0, 3, 0.19)
    p.piston(Vector((0, 2.6, -18.0)), Vector((0, -5.0, -22.4)), 0.65, 0.45)


def build():
    b = Remake("MilitaryReverseLeg", (12, 20, 50), COL, MESHES)
    look(b, **LOOK)
    nodes = {name: b.node(name, soft=0.08) for name in ("thigh", "shin", "foot")}
    thigh(nodes["thigh"])
    shin(nodes["shin"])
    foot(nodes["foot"])
    return b
