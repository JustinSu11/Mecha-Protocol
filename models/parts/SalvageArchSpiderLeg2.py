"""Jib Strider: an arched spider leg made of a crane's lattice jib with its winch, a telescoping outrigger post and a broad chisel.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SalvageSpiderLeg2 import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000

KNEE_, ANKLE_, TIP_ = P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)
CLIMB = (KNEE_ - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))


def arch(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone. The knee is 19.7 from the hip."""
    return HIP + CLIMB * t + CROWN * h + YY * y


def xz(p):
    return (p.x, p.z)


# Low, clean pieces: everything goes into the kept nodes as it is, so nothing gets thinned into splinters.


def hexb(q, at, n, r=0.36, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.1, at + n * r * 0.95, [(0, r), (1, r * 0.82)], 5)


def joint(k, q, at, half, r, cap, spokes=4):
    """A joint across the leg: a ribbed dark drum, a steel flange and a painted cap on both sides."""
    spun(k, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.8), (0.06, r), (0.27, r), (0.3, r * 0.8), (0.7, r * 0.8), (0.73, r), (0.94, r), (1, r * 0.8)], 12)
    for s in (-1, 1):
        cyl(k, "Ivory", at + YY * s * (half - 0.15), at + YY * s * (half + 0.3), r * 0.84, 12)
        cyl(k, cap, at + YY * s * (half + 0.2), at + YY * s * (half + 0.75), r * 0.46, 10)
        hexb(q, at + YY * s * (half + 0.72), (0, s, 0), r * 0.2)
        for i in range(spokes):
            a = TAU * i / spokes + 0.6
            hexb(q, at + Vector((math.cos(a) * r * 0.66, s * (half + 0.28), math.sin(a) * r * 0.66)), (0, s, 0), 0.38)


def hip_mount(k, q):
    """The round black bearing that joins the body."""
    spun(k, "Hardware", P(-14.7, 0), P(-13.3, 0), [(0, 2.6), (0.18, 3.2), (0.75, 3.2), (1, 2.6)], 14)
    # the face that looks back at the mech: a bolted steel flange, a painted cap and a bar over it
    cyl(k, "Ivory", P(-14.85, 0), P(-14.55, 0), 2.3, 12)
    cyl(k, "Primary", P(-14.92, 0), P(-14.7, 0), 1.15, 10)
    bar(k, "Hardware", P(-14.93, -2.3), P(-14.93, 2.3), 0.4, 0.07)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        hexb(q, Vector((-14.75, math.cos(a) * 1.75, math.sin(a) * 1.75)), (-1, 0, 0), 0.26)
    cyl(k, "Ivory", P(-13.5, 0), P(-12.9, 0), 2.85, 12)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        hexb(q, Vector((-12.9, math.cos(a) * 2.35, math.sin(a) * 2.35)), (1, 0, 0), 0.38)
    joint(k, q, HIP, 3.4, 2.05, "Primary", 3)


def piston(k, a, b, r, body):
    """A hydraulic ram with a gland, a band on the barrel and a steel eye at both ends."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.6)
    spun(k, body, a, m, [(0, r * 0.75), (0.08, r), (0.9, r), (1, r * 0.8)], 8)
    cyl(k, "Hardware", m - u * 0.45, m + u * 0.35, r * 1.35, 8)
    cyl(k, "Hardware", a.lerp(b, 0.24) - u * 0.3, a.lerp(b, 0.24) + u * 0.3, r * 1.22, 8)
    spun(k, "Ivory", m, b, [(0, r * 0.55), (1, r * 0.55)], 6)
    p = a.lerp(b, 0.81)
    cyl(k, "Hardware", p - u * 0.3, p + u * 0.3, r * 0.9, 8)
    for e in (a, b):
        cyl(k, "Ivory", e - YY * r * 1.45, e + YY * r * 1.45, r * 0.95, 6)


def hose(k, pts, r=0.32, clip="Accent"):
    """A black hose with a steel fitting at each end and a clip every few studs."""
    path = pipe(k, "Hardware", [Vector(p) for p in pts], r, 5, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(k, "Ivory", e - d * 0.17, e + d * 1.0, r * 1.55, 6)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    n = max(1, math.ceil(total / 3.0) - 1)
    for i in range(n):
        left = total * (i + 1) / (n + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(k, clip if i % 2 == 0 else "Ivory", at - u * 0.34, at + u * 0.34, r * 1.65, 6)


# The crane's jib: the top chord bows up, the lower one is straight, struts zig-zag between them.
TOP = [(1.2, 2.4), (3.8, 4.8), (9.0, 5.7), (13.6, 4.8), (17.8, 3.2)]
BASE = [(0.8, 0.3), (18.4, 0.6)]


def top_h(t):
    for (a, ha), (b, hb) in zip(TOP, TOP[1:]):
        if t <= b:
            return ha + (hb - ha) * max(t - a, 0) / (b - a)
    return TOP[-1][1]


def thigh(q, k):
    hip_mount(k, q)
    for s in (-1, 1):
        y = s * 2.3
        # the chords: orange tube on top, cream below
        for i, ((t0, h0), (t1, h1)) in enumerate(zip(TOP, TOP[1:])):
            bar(k, "Primary", arch(t0, h0, y), arch(t1, h1, y), 0.75, 0.8)
        bar(k, "Secondary", arch(0.6, 0.35, y * 1.05), arch(18.6, 0.6, y * 1.05), 0.75, 0.95)
        # a bolted steel shoe takes the foot of the top chord down into the hip drum
        bar(k, "Ivory", arch(0.55, 1.8, y), arch(2.3, 3.42, y), 0.92, 1.05)
        for t, h in ((1.05, 2.26), (1.85, 3.0)):
            hexb(q, arch(t, h, s * 3.2), (0, s, 0), 0.4)
        # the lattice, with a bolted steel gusset at every node
        nodes = [(2.6, 0.4), (4.2, 4.7), (7.0, 0.5), (9.6, 5.4), (12.2, 0.5), (14.2, 4.5), (16.8, 0.6)]
        for i, ((t0, h0), (t1, h1)) in enumerate(zip(nodes, nodes[1:])):
            bar(k, "Primary" if i % 2 else "Ivory", arch(t0, h0, y), arch(t1, h1, y), 0.34, 0.45)
        for i, (t, h) in enumerate(nodes):
            up = h > 2
            # the outer edge of a gusset follows its chord and stays inside it, so no point sticks out
            def edge(a):
                return top_h(a) + 0.5 if up else 0.3 + 0.3 * (a - 0.8) / 17.6 - 0.65

            pts = [(t - 0.8, edge(t - 0.8)), (t, edge(t)), (t + 0.8, edge(t + 0.8)), (t + 0.45, h + (-0.95 if up else 0.95)), (t - 0.45, h + (-0.95 if up else 0.95))]
            if i in (1, 3, 5) or i in (0, 6):
                plate(k, "Ivory", [xz(arch(a, b)) for a, b in pts], y + s * 0.3, y + s * 1.0, 0.15)
                for a in (t - 0.4, t + 0.4):
                    p = arch(a, h + (0.1 if up else -0.1))
                    hexb(q, (p.x, y + s * 1.0, p.z), (0, s, 0), 0.36)
        # sleeves on the lower chord and splices on the top one, from other machines
        for t, ch in ((4.6, "Accent"), (9.8, "Primary"), (14.6, "Accent")):
            bar(k, ch, arch(t - 0.9, 0.45, y * 1.07), arch(t + 0.9, 0.45, y * 1.07), 0.92, 1.15)
            hexb(q, arch(t, 0.45, s * 3.35), (0, s, 0), 0.42)
        for t in (6.4, 11.4):
            bar(k, "Hardware", arch(t - 0.5, top_h(t - 0.5), y), arch(t + 0.5, top_h(t + 0.5), y), 0.95, 1.0)
        # the number plate of the crane, hung across three struts
        sheet = [(7.6, 1.5), (12.0, 1.5), (11.6, 4.3), (8.0, 4.3)]
        plate(k, "Secondary", [xz(arch(a, b)) for a, b in sheet], s * 2.85, s * 3.35, 0.14)
        digits(k, arch(9.8, 2.9, s * 3.34), CLIMB if s < 0 else -CLIMB, CROWN, "28", 2.0, "Hardware")
        for a, b in ((8.15, 1.9), (11.45, 1.9), (8.45, 3.95), (11.15, 3.95)):
            p = arch(a, b)
            hexb(q, (p.x, s * 3.35, p.z), (0, s, 0), 0.34)
        # the rams under the jib and their hose
        piston(k, arch(2.2, -2.1, s * 1.3), arch(15.4, -2.0, s * 1.3), 0.68, "Accent")
        hose(k, [arch(1.4, -0.9, s * 3.0), arch(6.2, -2.3, s * 3.3), arch(12.6, -2.1, s * 3.2), arch(17.4, -0.6, s * 2.9)], 0.3, "Primary")
    for t in (2.2, 15.4):
        bar(k, "Ivory", arch(t, 0.2), arch(t, -2.4), 2.1, 0.55)
    # cross tubes that join the two sides
    for t, h in ((3.6, 4.6), (9.6, 5.6), (14.6, 4.4), (7.0, 0.5), (12.2, 0.5), (17.6, 1.0)):
        cyl(k, "Ivory", arch(t, h, -2.4), arch(t, h, 2.4), 0.45, 6)
    # inside the lattice: the winch with its wound rope, and the rope that runs up to the head
    cyl(k, "Accent", arch(4.6, 2.5, -1.9), arch(4.6, 2.5, 1.9), 1.25, 10)
    for y in (-1.75, 1.75):
        cyl(k, "Primary", arch(4.6, 2.5, y - 0.25), arch(4.6, 2.5, y + 0.25), 1.75, 10)
    for y in (-1.0, -0.35, 0.3, 0.95):
        cyl(k, "Hardware", arch(4.6, 2.5, y - 0.22), arch(4.6, 2.5, y + 0.22), 1.45, 10)
    bar(k, "Hardware", arch(4.6, 0.3), arch(4.6, 2.3), 1.0, 0.6)
    for y in (-0.5, 0.5):
        bar(k, "Hardware", arch(4.8, 3.85, y), arch(18.95, 1.95, y), 0.16, 0.16)
    # the eye on the knee drum that holds both ropes
    cyl(k, "Ivory", arch(19.0, 1.9, -0.95), arch(19.0, 1.9, 0.95), 0.45, 8)
    for s in (-1, 1):
        hexb(q, arch(19.0, 1.9, s * 0.95), (0, s, 0), 0.34)
    # a motor box with cooling fins behind the winch, and a hatch in the deck further up
    bar(k, "Hardware", arch(7.4, 1.9), arch(10.0, 2.0), 1.7, 1.0)
    for t in (7.9, 8.7, 9.5):
        bar(k, "Ivory", arch(t - 0.16, 2.0), arch(t + 0.16, 2.0), 2.0, 1.3)
    bar(k, "Accent", arch(10.8, 5.75), arch(13.0, 5.35), 2.0, 0.35)
    bar(k, "Hardware", arch(11.4, 6.15), arch(12.4, 5.98), 1.1, 0.18)
    for t, h in ((11.1, 6.05), (12.75, 5.75)):
        for y in (-1.5, 1.5):
            hexb(q, arch(t, h, y), CROWN, 0.34)
    # a ratchet strap round the jib near the knee
    # over the top of the chords and tight down both sides, so it ends nowhere
    loop = [(-3.2, -0.5), (-3.2, 4.65), (-2.65, 5.17), (2.65, 5.17), (3.2, 4.65), (3.2, -0.5), (0, -0.75)]
    pts = [arch(15.4, h, y) for y, h in loop]
    k.bent("Gold", pts + pts[:2], [1.0] * (len(pts) + 2), 0.3, CLIMB, 0.05)
    # the buckle and its handle lie flat on the strap
    bar(k, "Ivory", arch(14.75, 5.42, -0.5), arch(16.05, 5.42, -0.5), 0.75, 0.25)
    bar(k, "Primary", arch(15.0, 5.66, -0.5), arch(15.85, 5.66, -0.5), 0.4, 0.16)

# The outrigger post: it grows thicker toward the ankle, in telescoping stages.
POST = Blade([(6.3, 11.3), (9.9, 4.8), (12.7, -0.6), (14.3, -5.6)], [(3.9, 10.0), (6.9, 3.2), (9.3, -2.3), (10.8, -7.3)], [1.6, 2.2, 2.55, 2.9])


def square(t, grow=0.0, y=0.0):
    """The four corners of the post's cross section at t, a little inside or outside of it."""
    a, b = POST.at(t, 0.0, 0, -grow), POST.at(t, 1.0, 0, grow)
    w = POST.w(t) + grow
    return a, b, w


def box_(k, ch, t0, t1, g0, g1, c=0.45):
    rings = []
    for t, g in ((t0, g0), (t1, g1)):
        a, b, w = square(t, g)
        out = (b - a).normalized()
        d = (b - a).length
        sec = [(-w + c, 0), (w - c, 0), (w, c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, c)]
        rings.append([a + YY * y + out * h for y, h in sec])
    k.loft(ch, I4, rings)


def head(q, k):
    """The jib's head over the knee: a sheave wheel between two bolted cheeks."""
    c = P(0.9, 16.9)
    for s in (-1, 1):
        cheek = [(-1.9, 14.0), (-1.6, 17.6), (0.2, 18.6), (2.2, 18.2), (4.6, 15.2), (3.4, 13.2), (0.8, 13.0)]
        plate(k, "Accent", cheek, s * 1.15, s * 2.0, 0.2)
        for x, z in ((-1.0, 14.8), (-0.8, 17.0), (3.4, 15.4), (2.6, 13.9)):
            hexb(q, (x, s * 2.0, z), (0, s, 0), 0.4)
        cyl(k, "Ivory", c + YY * s * 1.9, c + YY * s * 2.55, 1.05, 10)
        hexb(q, c + YY * s * 2.5, (0, s, 0), 0.55)
    spun(k, "Ivory", c - YY * 0.95, c + YY * 0.95, [(0, 2.4), (0.25, 2.4), (0.36, 1.75), (0.64, 1.75), (0.75, 2.4), (1, 2.4)], 14)
    # a painted guard over the wheel
    crown = [(-2.0, 17.2), (-0.6, 18.85), (1.4, 19.2), (3.2, 18.35), (4.4, 16.6)]
    norm = [(P(x, z) - c).normalized() for x, z in crown]
    rings = []
    for (x, z), n in zip(crown, norm):
        rings.append([P(x, z) + YY * y + n * h for y, h in ((-1.6, -0.55), (-1.6, 0), (-1.0, 0.35), (1.0, 0.35), (1.6, 0), (1.6, -0.55))])
    k.loft("Primary", I4, rings)
    top = [P(x, z) + n * 0.35 for (x, z), n in zip(crown, norm)]

    def on(i, t):
        """A point on the flat of the guard between two of its bends, and the way out from there."""
        d = (top[i + 1] - top[i]).normalized()
        m = Vector((-d.z, 0, d.x))
        return top[i].lerp(top[i + 1], t), m if m.dot(norm[i]) > 0 else -m

    # outer slope: a louvred steel plate off another machine
    a, m = on(3, 0.02)
    b, _ = on(3, 0.98)
    bar(k, "Ivory", a + m * 0.05, b + m * 0.05, 1.25, 0.2)
    for t in (0.22, 0.5, 0.78):
        bar(k, "Hardware", a.lerp(b, t - 0.075) + m * 0.27, a.lerp(b, t + 0.075) + m * 0.27, 0.95, 0.12)
    for t in (0.1, 0.9):
        for y in (-0.95, 0.95):
            hexb(q, a.lerp(b, t) + m * 0.22 + YY * y * 1.08, m, 0.26)
    # the flat before it: a welded seam
    a, m = on(2, 0.55)
    bar(k, "Hardware", a - (top[3] - top[2]).normalized() * 0.16 + m * 0.02, a + (top[3] - top[2]).normalized() * 0.16 + m * 0.02, 1.15, 0.14)
    # the side toward the mech: a bolted patch
    a, m = on(0, 0.12)
    b, _ = on(0, 0.92)
    bar(k, "Secondary", a + m * 0.04, b + m * 0.04, 1.15, 0.18)
    for t in (0.18, 0.82):
        for y in (-0.7, 0.7):
            hexb(q, a.lerp(b, t) + m * 0.2 + YY * y, m, 0.28)
    # a strap over the crest
    pts = [P(*crown[2]) + YY * y + norm[2] * h for y, h in ((-1.75, -0.45), (-1.72, 0.05), (-1.05, 0.47), (1.05, 0.47), (1.72, 0.05), (1.75, -0.45))]
    k.bent("Gold", pts, [0.8] * len(pts), 0.24, Vector((norm[2].z, 0, -norm[2].x)), 0.04)
    hexb(q, P(*crown[2]) + norm[2] * 0.56, norm[2], 0.24)

def shin(q, k):
    joint(k, q, KNEE_, 3.5, 2.3, "Accent", 4)
    head(q, k)
    p, u = KNEE_.lerp(POST.at(0.05, 0.5), 0.78), (POST.at(0.05, 0.5) - KNEE_).normalized()
    bar(k, "Ivory", p - u * 0.45, p + u * 0.45, 1.85, 1.45)
    for side in (-1, 1):
        hexb(q, p + YY * side * 1.85, (0, side, 0), 0.4)
    bone = P(11.0, -5.8)
    bar(k, "Hardware", KNEE_, POST.at(0.05, 0.5), 1.6, 1.2)
    bar(k, "Hardware", KNEE_, bone, 0.95, 0.8)
    for t in (0.12, 0.24):
        p = KNEE_.lerp(bone, t)
        cyl(k, "Ivory", p - YY * 1.35, p + YY * 1.35, 0.55, 6)
    # the stages of the post, each in the paint of its own donor, with a steel collar at each step
    for t0, t1, g0, g1, ch in ((0.02, 0.3, -0.15, 0.0, "Secondary"), (0.3, 0.64, 0.02, 0.0, "Secondary"), (0.64, 0.98, 0.05, 0.0, "Secondary")):
        box_(k, ch, t0, t1, g0, g1)
    for t, ch in ((0.02, "Accent"), (0.32, "Accent"), (0.66, "Accent"), (0.97, "Hardware")):
        box_(k, ch, t - 0.035, t + 0.035, 0.45, 0.45, 0.6)
        for s in (-1, 1):
            w = POST.w(t) + 0.45
            for kk in (0.25, 0.75):
                hexb(q, POST.at(t, kk, s * w), (0, s, 0), 0.34)
    for s in (-1, 1):
        # a window into each flank of every stage: a dark gasket, then a patch, slots or the number
        for t0, t1 in ((0.08, 0.27), (0.38, 0.6), (0.72, 0.93)):
            m = (t0 + t1) / 2
            y = s * (POST.w(m) + 0.05)
            pts = [POST.at(t0, 0.18), POST.at(t1, 0.18), POST.at(t1, 0.82), POST.at(t0, 0.82)]
            plate(k, "Hardware" if t0 < 0.7 else "Primary", [(p.x, p.z) for p in pts], y - s * 0.4, y + s * 0.2, 0.08)
        # top stage: three vent bars
        for t in (0.11, 0.175, 0.24):
            bar(k, "Ivory", POST.at(t, 0.28, s * (POST.w(t) + 0.3)), POST.at(t, 0.72, s * (POST.w(t) + 0.3)), 0.2, 0.34)
        # middle stage: the number
        m = 0.49
        right = -POST.down(m)
        if (YY * s).cross(right).z < 0:
            right = -right
        digits(k, POST.at(m, 0.5, s * (POST.w(m) + 0.27)), right, (YY * s).cross(right), "63", 2.2, "Secondary")
        # bottom stage: an old patch with new bolts
        pts = [POST.at(0.75, 0.28), POST.at(0.88, 0.28), POST.at(0.88, 0.72), POST.at(0.75, 0.72)]
        y = s * (POST.w(0.82) + 0.5)
        plate(k, "Ivory", [(p.x, p.z) for p in pts], y - s * 0.35, y, 0.12)
        for t in (0.77, 0.86):
            for kk in (0.36, 0.64):
                p = POST.at(t, kk)
                hexb(q, (p.x, y, p.z), (0, s, 0), 0.36)
        # the ram and a hose inside the bend
        a, b = P(1.4, 10.2, s * 1.45), P(8.4, -3.6, s * 1.45)
        piston(k, a, b, 0.6, "Primary")
        hose(k, [P(0.4, 11.4, s * 2.9), P(3.2, 5.2, s * 3.2), P(6.6, -1.2, s * 3.3), P(9.6, -5.6, s * 2.7)], 0.28)
        for t, x, z in ((0.14, 1.4, 10.2), (0.82, 8.4, -3.6)):
            bar(k, "Ivory", P(x, z, s * 1.45), POST.at(t, 0.1, s * 1.45), 0.4, 0.6)
    # the outer face: a hatch, a ladder step, a lamp box and a ratchet strap
    def face(t, y, h=0.0):
        return POST.at(t, 1.0, y, h)

    for t0, t1, g, ch, w in ((0.08, 0.26, 0.3, "Primary", 1.1), (0.37, 0.47, 0.3, "Ivory", 1.5), (0.71, 0.91, 0.32, "Accent", 1.9)):
        bar(k, ch, face(t0, 0, g - 0.1), face(t1, 0, g - 0.1), w, 0.34)
        for t in (t0 + 0.025, t1 - 0.025):
            for y in (-w + 0.45, w - 0.45):
                hexb(q, face(t, y, g + 0.2), POST.out(t), 0.34)
    for t in (0.76, 0.81, 0.86):
        bar(k, "Hardware", face(t - 0.01, 0, 0.62), face(t + 0.01, 0, 0.62), 1.4, 0.18)
    for t in (0.52, 0.58):
        for y in (-1.3, 1.3):
            bar(k, "Hardware", face(t, y, 0.0), face(t, y, 0.9), 0.22, 0.22)
        cyl(k, "Ivory", face(t, -1.6, 0.85), face(t, 1.6, 0.85), 0.34, 6)
    a, b, w = square(0.19, 0.2)
    loop = [a - YY * w, b - YY * w, b + YY * w, a + YY * w]
    k.bent("Gold", loop + loop[:2], [1.0] * 6, 0.26, POST.down(0.19), 0.04)
    at = face(0.19, 0.8, 0.95)
    bar(k, "Ivory", at - POST.down(0.19) * 0.8, at + POST.down(0.19) * 0.8, 0.6, 0.3)
    bar(k, "Primary", face(0.19, 0.8, 1.2), face(0.235, 0.8, 1.2), 0.45, 0.2)


def foot(q, k):
    joint(k, q, ANKLE_, 3.1, 2.1, "Primary", 4)
    u = (TIP_ - ANKLE_).normalized()
    n = Vector((-u.z, 0, u.x))  # outward

    def ring_at(t, w, d, off=0.0):
        c = ANKLE_.lerp(TIP_, t) + n * off
        sec = [(-w, -d * 0.5), (-w * 0.85, -d), (w * 0.85, -d), (w, -d * 0.5), (w, d * 0.5), (w * 0.85, d), (-w * 0.85, d), (-w, d * 0.5)]
        return [c + YY * y + n * h for y, h in sec]

    # a broad chisel that widens downward to one edge
    k.loft("Hardware", I4, [ring_at(*r) for r in ((0.08, 1.5, 1.4), (0.42, 2.0, 1.2), (0.74, 2.7, 0.75), (1.0, 2.9, 0.1))])
    k.loft("Ivory", I4, [ring_at(*r) for r in ((0.72, 2.85, 0.9), (0.84, 3.0, 0.6))])
    # orange wear plate outside, a cream one inside
    k.loft("Primary", I4, [ring_at(t, w, 0.45, o) for t, w, o in ((0.18, 1.3, 1.35), (0.45, 1.9, 1.1), (0.68, 2.4, 0.75))])
    k.loft("Secondary", I4, [ring_at(t, w, 0.35, -o) for t, w, o in ((0.26, 1.2, 1.3), (0.6, 2.1, 0.95))])
    for t, off in ((0.25, 1.75), (0.55, 1.4)):
        for y in (-0.8, 0.8):
            hexb(q, ANKLE_.lerp(TIP_, t) + n * off + YY * y, n, 0.38)
    for y in (-1.1, 1.1):
        bar(k, "Hardware", ANKLE_.lerp(TIP_, 0.34) + n * (-1.6) + YY * y, ANKLE_.lerp(TIP_, 0.52) + n * (-1.45) + YY * y, 0.24, 0.18)
    for s in (-1, 1):
        pts = [ANKLE_.lerp(TIP_, t) + n * h for t, h in ((0.14, -1.3), (0.14, 1.4), (0.46, 1.0), (0.6, -0.2), (0.4, -1.2))]
        plate(k, "Accent", [(p.x, p.z) for p in pts], s * 1.6, s * 2.75, 0.2)
        for t, h in ((0.21, -0.6), (0.21, 0.7), (0.42, 0.2)):
            p = ANKLE_.lerp(TIP_, t) + n * h
            hexb(q, (p.x, s * 2.75, p.z), (0, s, 0), 0.36)
        p = ANKLE_.lerp(TIP_, 0.66)
        cyl(k, "Ivory", p + YY * s * 2.1, p + YY * s * 3.1, 0.55, 8)
    a = ANKLE_.lerp(TIP_, 0.33)
    cyl(k, "Ivory", a - YY * 3.0, a + YY * 3.0, 0.45, 6)


def build():
    b = Remake("SalvageArchSpiderLeg2", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        k = b.node("keep" + name, soft=0)
        make(k, k)
    return b
