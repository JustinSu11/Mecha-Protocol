"""Riot reverse-joint leg. White shield plates on a black frame, steel mesh over the pistons and hoses, tube ram bars, black and
yellow edges. y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = {
    **{f"{c}.Thigh": [("thigh", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")},
    **{f"{c}.Shin": [("shin", (c,))] for c in ("Primary", "Secondary", "Accent")},
    "Hardware.Shin": [("shin", ("Hardware", "Detail"))],
    "Primary.Foot": [("foot", ("Primary", "Secondary"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Hardware.Foot": [("foot", ("Hardware", "Detail"))],
}

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))


def axes(a, b):
    """Up along the piece (from b to a) and square to it, to the front."""
    up = (a - b).normalized()
    front = X_.cross(up)
    return up, front if front.y > 0 else -front


def beam(q, ch, a, b, w0, d0, w1, d1, front):
    rings = []
    for p, w, d in ((a, w0, d0), (b, w1, d1)):
        c = min(w, d) * 0.22
        o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
        rings.append([p + X_ * x + front * y for x, y in o])
    q.loft(ch, F, rings, True)


def piston(q, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    m = a + d * 0.6
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.06, r * 1.15), (0.9, r * 1.15), (1, r)], 14)
    spun(q, "Accent", m - d * 0.03, m + d * 0.05, [(0, r * 1.2), (0.2, r * 1.42), (0.8, r * 1.42), (1, r * 1.1)], 14)
    spun(q, "Detail", m, b, [(0, r * 0.62), (1, r * 0.62)], 14)
    for e, u in ((a, -d.normalized()), (b, d.normalized())):
        spun(q, "Detail", e - X_ * r * 1.3, e + X_ * r * 1.3, [(0, r * 0.7), (0.15, r), (0.85, r), (1, r * 0.7)], 10)


def joint(q, at, half, r, n=8):
    lug(q, at - X_ * half, at + X_ * half, r)
    for s in (-1, 1):
        fr = face(at + X_ * s * (half + 0.02), Y_, Z_, (s, 0, 0))
        frame(at + X_ * s * half, Y_, Z_)
        for i in range(n):
            t = TAU * i / n
            q.bolt(fr, math.cos(t) * r * 0.74, math.sin(t) * r * 0.74, 0.05, 0.27, "Detail")
        for x in (0.45, half * 0.55):
            spun(
                q,
                "Accent" if x > 1 else "Secondary",
                at + X_ * s * x,
                at + X_ * s * (x + 0.55),
                [(0, r), (0.2, r * 1.07), (0.8, r * 1.07), (1, r)],
                24,
            )


def thigh(q):
    up, fr = axes(HIP, KNEE)
    mid = (HIP + KNEE) / 2
    # mount plate on top, with warning edges and hex bolts
    top = face(Vector((0, 0, 23.7)), X_, Y_, Z_)
    q.slab("Primary", top, box(-5.4, -5.4, 5.4, 5.4, 1.1), 1.3, 0.2)
    q.slab("Hardware", face(Vector((0, 0, 23.3)), X_, Y_, Z_), box(-4.4, -4.4, 4.4, 4.4, 0.8), 0.5, 0.1)
    for s in (-1, 1):
        edge(q, face(Vector((0, s * 5.42, 24.35)), X_, Z_, (0, s, 0)), 8.4, 0.95)
        hexrow(q, face(Vector((s * 5.42, 0, 24.35)), Y_, Z_, (s, 0, 0)), (-3.6, 0), (3.6, 0), 5, 0.02, 0.3)
    # hip drum in a yoke
    joint(q, HIP, 4.7, 2.75)
    for s in (-1, 1):
        f = face(Vector((s * 5.0, 0, 22.0)), Y_, Z_, (s, 0, 0))
        q.slab("Primary", f, [(-3.6, 1.7), (-1.6, -2.4), (1.6, -2.4), (3.6, 1.7)], 0.75, 0.15)
        spun(q, "Detail", HIP + X_ * s * 5.6, HIP + X_ * s * 6.0, [(0, 1.1), (0.6, 1.1), (1, 0.75)], 14)
        hexrow(q, f, (-2.4, 1.0), (2.4, 1.0), 4, 0.75, 0.28)
    # frame
    beam(q, "Hardware", HIP - up * 1.5, KNEE + up * 1.2, 2.9, 2.5, 2.3, 2.1, fr)
    for k in (0.22, 0.45, 0.68, 0.86):
        c = HIP.lerp(KNEE, k)
        beam(q, "Detail", c + up * 0.35, c - up * 0.35, 3.3, 2.8, 3.3, 2.8, fr)
    # front shield
    f = face(mid + fr * 3.2 + up * 0.2, X_, up, fr)
    shield(q, f, 9.0, 10.8, "Secondary", "Primary", 0.6)
    cage(q, f @ Matrix.Translation((0, 1.0, 0.75)), 4.4, 3.4, 0.45, 0.8, 0.1, 0.22)
    # side shields
    for s in (-1, 1):
        f = face(mid + X_ * s * 4.5 - up * 0.3 + fr * 0.2, fr * -s, up, X_ * s)
        shield(q, f, 6.4, 10.4, "Secondary", "Primary", 0.55)
        cage(q, f @ Matrix.Translation((0, 1.0, 0.7)), 3.4, 3.4, 0.35, 0.8, 0.1, 0.2)
        for k in (-3, 3):
            pipe(q, "Hardware", [mid + up * k + X_ * s * 2.3, mid + up * k + X_ * s * 4.1], 0.55, 8, 1)
    # actuator behind, under mesh
    for s in (-1, 1):
        piston(q, HIP - fr * 3.1 + X_ * s * 1.25 - up * 1.6, KNEE - fr * 2.6 + X_ * s * 1.25 + up * 2.6, 0.8)
        for p in (HIP - up * 1.8, KNEE + up * 2.8):
            pipe(q, "Hardware", [p + X_ * s * 1.25 - fr * 1.2, p + X_ * s * 1.25 - fr * 3.0], 0.6, 8, 1)
    cage(q, face(mid - fr * 3.6 + up * 0.2, X_, up, -fr), 4.8, 8.4, 0.9, 1.05, 0.11, 0.24)
    for s in (-1, 1):
        pts = [HIP + X_ * s * 2.6 - fr * 1.0 - up * 2.5, mid + X_ * s * 3.0 - fr * 2.3, KNEE + X_ * s * 2.6 - fr * 0.8 + up * 3.0]
        pipe(q, "Detail", pts, 0.38, 8, 3)
        for p in (pts[0], pts[2]):
            spun(q, "Accent", p - up * 0.45, p + up * 0.45, [(0, 0.45), (0.2, 0.62), (0.8, 0.62), (1, 0.45)], 14)


def shin(q):
    up, fr = axes(KNEE, ANKLE)
    mid = (KNEE + ANKLE) / 2
    joint(q, KNEE, 4.8, 2.32)
    # two rails with braces, machinery between
    for s in (-1, 1):
        beam(q, "Hardware", KNEE + X_ * s * 1.9 - up * 1.0, ANKLE + X_ * s * 1.7 + up * 0.8, 0.55, 1.2, 0.5, 0.9, fr)
    beam(q, "Hardware", KNEE - up * 2.0, ANKLE + up * 2.0, 0.9, 0.7, 0.7, 0.6, fr)
    for k in (0.2, 0.4, 0.6, 0.8):
        c = KNEE.lerp(ANKLE, k)
        spun(q, "Detail", c - X_ * 2.75, c + X_ * 2.75, [(0, 0.35), (0.06, 0.6), (0.94, 0.6), (1, 0.35)], 10)
        spun(q, "Accent", c - X_ * 0.8, c + X_ * 0.8, [(0, 0.7), (0.15, 1.0), (0.85, 1.0), (1, 0.7)], 14)
    # one front plate, long, narrowing downward
    f = face(mid + fr * 1.75 + up * 0.3, X_, up, fr)
    out = [(-2.4, -7.2), (2.4, -7.2), (4.0, 3.4), (2.9, 6.4), (-2.9, 6.4), (-4.0, 3.4)]
    q.slab("Hardware", f @ Matrix.Translation((0, 0, -0.2)), [(x * 1.08, y * 1.03) for x, y in out], 0.35, 0.08)
    q.slab("Secondary", f, out, 0.7, 0.18)
    q.slab("Primary", f @ Matrix.Translation((0, 0, 0.62)), [(-0.9, -5.0), (0.9, -5.0), (1.7, 3.0), (0, 4.6), (-1.7, 3.0)], 0.3, 0.08)
    edge(q, f @ Matrix.Translation((0, 5.4, 0)), 4.0, 1.0, 0.72)
    edge(q, f @ Matrix.Translation((0, -6.2, 0)), 3.2, 1.0, 0.72)
    for s in (-1, 1):
        hexrow(q, f, (s * 3.0, 3.2), (s * 1.9, -5.0), 6, 0.7, 0.27)
        hinge(q, f, s * 1.1, 6.8, 1.3, 0.34, 0.3)
        rambar(
            q,
            [
                f @ Vector((s * 3.5, 5.0, 0.1)),
                f @ Vector((s * 4.1, 3.2, 1.3)),
                f @ Vector((s * 2.8, -4.6, 1.3)),
                f @ Vector((s * 2.1, -6.0, 0.2)),
            ],
            0.36,
            (1,),
        )
        clampblock(q, f @ Vector((s * 3.45, -0.7, 1.3)), up, 0.4)
        pipe(q, "Hardware", [f @ Vector((s * 2.6, -0.7, 0.3)), f @ Vector((s * 3.45, -0.7, 1.3))], 0.35, 8, 1)
    # twin pistons behind, in mesh
    for s in (-1, 1):
        piston(q, KNEE - up * 3.0 - fr * 2.4 + X_ * s * 1.25, ANKLE + up * 2.2 - fr * 2.2 + X_ * s * 1.25, 0.72)
        for p in (KNEE - up * 3.0, ANKLE + up * 2.2):
            pipe(q, "Hardware", [p + X_ * s * 1.25, p + X_ * s * 1.25 - fr * 2.3], 0.55, 8, 1)
        side = face(mid + X_ * s * 2.6 - up * 0.5, fr * -s, up, X_ * s)
        cage(q, side, 2.4, 6.6, 0.55, 0.9, 0.1, 0.2)
        pipe(
            q,
            "Detail",
            [KNEE - up * 2.5 + X_ * s * 2.2 + fr * 0.6, mid + X_ * s * 2.6 - fr * 0.4, ANKLE + up * 2.5 + X_ * s * 2.0],
            0.36,
            8,
            3,
        )


def foot(q):
    joint(q, ANKLE, 3.5, 2.05, 6)
    # neck and sole hub
    beam(q, "Hardware", ANKLE - Z_ * 1.0, Vector((0, 3.6, -23.0)), 1.8, 1.5, 2.4, 2.2, Y_)
    q.slab("Primary", face(Vector((0, 3.4, -25)), X_, Y_, Z_), box(-3.4, -2.6, 3.4, 2.8, 1.0), 2.3, 0.3)
    q.slab("Accent", face(Vector((0, 3.4, -22.7)), X_, Y_, Z_), box(-2.8, -2.2, 2.8, 2.3, 0.8), 0.4, 0.1)
    for s in (-1, 1):
        spun(q, "Hardware", Vector((s * 2.6, 3.6, -22.6)), Vector((s * 1.7, 4.0, -18.3)), [(0, 0.7), (0.5, 0.7), (1, 0.55)], 12)
        f = face(Vector((s * 3.75, 4.0, -19.0)), Y_ * s, Z_, (s, 0, 0))
        shield(q, f, 3.6, 3.8, "Primary", "Secondary", 0.4, False, False)
        # toe, splayed a little
        a, b = Vector((s * 3.0, 4.6, -22.9)), Vector((s * 4.0, 9.1, -23.9))
        d = (b - a).normalized()
        right = d.cross(Z_).normalized()

        def ring_at(p, w, lo, hi):
            return [p + right * x + Z_ * z for x, z in ((-w, lo), (w, lo), (w, hi * 0.3), (w * 0.65, hi), (-w * 0.65, hi), (-w, hi * 0.3))]

        q.loft("Hardware", F, [ring_at(a, 1.9, -2.1, 1.8), ring_at(b, 1.5, -1.1, 0.9)], True)
        cap = [ring_at(a + d * 0.8 + Z_ * 0.5, 2.15, -0.2, 1.9), ring_at(b + Z_ * 0.25, 1.75, -0.4, 1.15)]
        q.loft("Primary", F, cap, True)
        slope = ((b + Z_ * 1.4) - (a + d * 0.8 + Z_ * 2.4)).normalized()
        nrm = right.cross(slope).normalized()
        if nrm.z < 0:
            nrm = -nrm
        top = face((a + d * 0.8 + Z_ * 2.4).lerp(b + Z_ * 1.4, 0.5), right, -slope, nrm)
        q.slab("Secondary", top, box(-1.15, -1.9, 1.15, 1.9, 0.45), 0.35, 0.1)
        edge(q, top @ Matrix.Translation((0, -1.15, 0)), 2.0, 0.85, 0.37)
        for sx in (-0.75, 0.75):
            hexrow(q, top, (sx, 0.0), (sx, 1.3), 3, 0.35, 0.24)
        rambar(
            q,
            [b + right * -1.75 - d * 1.4, b + right * -1.2 + d * 0.15, b + right * 1.2 + d * 0.15, b + right * 1.75 - d * 1.4],
            0.36,
            (1,),
        )
        hinge(q, face(a + d * 0.8 + Z_ * 2.55, right, -d, Z_), 0, 0, 1.7, 0.36, 0.0)
    # heel spur
    beam(q, "Hardware", Vector((0, 1.4, -23.2)), Vector((0, -3.6, -24.3)), 1.3, 1.3, 0.8, 0.7, Z_)
    beam(q, "Primary", Vector((0, 1.0, -22.2)), Vector((0, -3.0, -23.6)), 1.5, 0.6, 1.0, 0.4, Z_)
    top = face(Vector((0, -1.0, -22.25)), X_, Vector((0, 4, 1.4)).normalized(), Vector((0, -1.4, 4)).normalized())
    edge(q, top, 2.0, 1.2, 0.15)
    for s in (-1, 1):
        piston(q, Vector((s * 1.0, -2.6, -23.0)), ANKLE + Vector((s * 1.0, -2.2, -0.4)), 0.42)


def build():
    b = Remake("RiotReverseLeg", (12, 20, 50), COL, MESHES)
    look(b, **LOOK)
    t = b.node("thigh", at=(0, 0, 0))
    s = b.node("shin", at=(0, 0, 0))
    f = b.node("foot", at=(0, 0, 0))
    thigh(t)
    shin(s)
    foot(f)
    chips(t, 14, 4, "Secondary", 0.45)
    chips(s, 8, 5, "Secondary", 0.45)
    return b
