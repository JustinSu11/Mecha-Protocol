"""Trebuchet Crawler: a siege spider leg with a stack of iron counterweight slabs on an arm behind the knee, and a hooked blade of keyed blocks.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2), tip (14,0,-20). Small pieces shared with SiegeSpiderLeg."""

from parts.SiegeSpiderLeg import *  # noqa: F403
from parts.SiegeSpiderLeg import LOOK, MESHES, PAINTS  # noqa: F401

GRADE = "Siege"
PLAIN = 9900

FRONT = Blade([(4.2, 11.6), (8.8, 5.4), (12.2, -2.0), (14.2, -11.0)], [(1.0, 8.6), (4.4, 2.8), (7.6, -3.8), (10.2, -11.8)])
CAP = Blade([(-12.0, 2.8), (-9.0, 5.8), (-5.4, 7.2), (-2.6, 7.6)], [(-10.8, 0.4), (-8.4, 1.6), (-5.6, 2.9), (-2.6, 4.4)])
WEIGHT = Axis((-6.1, 10.4), (-8.9, 18.6))


def thigh(k):
    mount(k)
    A = Axis((-12.8, 0), (-1, 6.6))
    joint_thigh(k, A)
    # three curved slabs that lap over each other from the hip to the knee, each on two stepped flank plates
    for i, (t0, t1, w) in enumerate(((0.0, 0.36, 3.3), (0.32, 0.68, 3.75), (0.64, 1.0, 3.45))):
        segment(k, "Secondary" if i == 1 else "Primary", CAP, t0, t1, -w, w, 2, 0.45, 1.0, 0.7, 0.45 if i < 2 else 0.0)
        for s in (1, -1):
            flank(k, "Primary" if i == 1 else "Secondary", CAP, t0 + 0.02, t1 - 0.03, 0.05, 0.7, s * (w - 0.9), s * (w + 0.35), 2, rivets=0)
            for t in (t0 + 0.09, t1 - 0.09):
                rivet(k, CAP(t, 0.38, s * (w + 0.3)), SIDE * s, 0.42)
                rivet(k, CAP(t, 1.0, s * (w - 1.0), 0.0), CAP.out(t), 0.42, "Detail" if i == 1 else "Accent")
        keyblock(k, "Accent", CAP((t0 + t1) / 2, 1.0, 0, 0.05), CAP.down(0.5), CAP.out((t0 + t1) / 2), 2.4, 2.0, 0.55)
    for s in (1, -1):
        keyblock(k, "Accent", CAP(0.5, 0.4, s * 4.0), CAP.down(0.5), SIDE * s, 2.0, 1.6, 0.55)


def weight(k):
    """Four thick iron slabs with a dark gap between each two, held by two keyed straps and two tie rods."""
    A = WEIGHT
    for i in range(4):
        u = 1.1 + i * 2.15
        wy, wn = (3.9, 4.6, 4.6, 3.9)[i], (2.2, 2.6, 2.6, 2.2)[i]
        block(k, "Secondary" if i % 2 else "Primary", A(u), SIDE, A.n, A.d, wy, wn, 0.85, 0.75)
        for s in (1, -1):
            for n in (-wn * 0.5, wn * 0.5):
                rivet(k, A(u, n, s * (wy - 0.06)), SIDE * s, 0.42)
            for y in (-wy * 0.55, wy * 0.55):
                rivet(k, A(u, s * (wn - 0.06), y), A.n * s, 0.42)
    block(k, "Hardware", A(4.3), SIDE, A.n, A.d, 2.9, 1.7, 3.9, 0.4)
    for s in (1, -1):
        # straps across the faces
        block(k, "Accent", A(4.3, s * 2.7), SIDE, A.d, A.n * s, 0.7, 3.95, 0.3, 0.14)
        for u in (2.2, 4.3, 6.4):
            rivet(k, A(u, s * 2.95), A.n * s, 0.4, "Detail")
    block(k, "Primary", A(8.9), SIDE, A.n, A.d, 2.0, 1.4, 0.5, 0.3)
    for y in (-1.1, 1.1):
        rivet(k, A(9.3, 0, y), A.d, 0.45)


def shin(k):
    drum(k, KNEE, 4.7, 2.8)
    spine(k, KNEE, ANKLE)
    weight(k)
    # ---- the two arms of the trebuchet, from the knee back to the weight, clamped and braced
    hinge = WEIGHT(2.6)
    mid = V(-2.6, 0, 11.4)
    for s in (1, -1):
        for p, q in ((V(1.6, 0, 8.0), mid), (mid, hinge)):
            d = (q - p).normalized()
            block(k, "Hardware", (p + q) / 2 + SIDE * s * 2.9, d.cross(SIDE), SIDE, d, 0.95, 0.65, (q - p).length / 2 + 0.35, 0.25)
            for t in (0.28, 0.74):
                block(k, "Primary" if t < 0.5 else "Secondary", p.lerp(q, t) + SIDE * s * 2.9, d.cross(SIDE), SIDE, d, 1.25, 0.9, 0.55, 0.3)
                rivet(k, p.lerp(q, t) + SIDE * s * 3.75, SIDE * s, 0.38)
        lathe(k, "Primary", hinge + SIDE * s * 3.6, hinge + SIDE * s * 5.0, [(0, 1.6), (0.7, 1.6), (1, 1.2)], 10)
        rivet(k, hinge + SIDE * s * 4.95, SIDE * s, 0.6)
    pin(k, "Detail", hinge - SIDE * 4.6, hinge + SIDE * 4.6, 0.7, 8, 0.12)
    pin(k, "Primary", mid - SIDE * 3.6, mid + SIDE * 3.6, 0.85, 8, 0.15)
    spine(k, KNEE, mid, 1.0, 1.0)
    # the strut that takes the swing of the weight
    absorber(k, mid + V(0.4, 0, 0.3), FRONT(0.05, 0.4), 1.0, 3)
    # ---- the blade: four keyed blocks of armor, each with a second layer, down to the ankle
    for i, (t0, t1) in enumerate(((0.0, 0.25), (0.27, 0.51), (0.53, 0.76), (0.78, 1.0))):
        w = (3.6, 3.8, 3.35, 2.8)[i]
        segment(k, "Secondary", FRONT, t0, t1, -w, w, 2)
        for s in (1, -1):
            flank(k, "Primary", FRONT, t0 + 0.025, t1 - 0.025, 0.14, 0.78, s * (w - 0.1), s * (w + 0.55), 2, rivets=0)
            for t, q in ((t0 + 0.065, 0.62), (t1 - 0.065, 0.3)):
                rivet(k, FRONT(t, q, s * (w + 0.5)), SIDE * s, 0.46)
        # a buttress bar across the inner face
        block(k, "Secondary" if i % 2 else "Primary", FRONT(t0 + 0.12, 0.0, 0, -0.1), SIDE, FRONT.down(t0 + 0.12), FRONT.out(t0 + 0.12), w * 0.8, 0.75, 0.4, 0.2)
        for y in (-w * 0.5, w * 0.5):
            rivet(k, FRONT(t0 + 0.12, 0.0, y, -0.45), -FRONT.out(t0 + 0.12), 0.42)
        segment(k, "Primary", FRONT, t0 + 0.035, t1 - 0.035, -w * 0.55, w * 0.55, 2, 0.88, 1.2, 0.3)
        t = (t0 + t1) / 2
        rivet(k, FRONT(t, 1.2, 0, -0.05), FRONT.out(t), 0.55)
        for y in (-w * 0.78, w * 0.78):
            rivet(k, FRONT(t, 1.0, y, -0.05), FRONT.out(t), 0.4, "Detail")
    for t in (0.26, 0.52, 0.77):
        segment(k, "Hardware", FRONT, t - 0.025, t + 0.025, -2.4, 2.4, 1, 0.12, 0.8, 0.3)
        for s in (1, -1):
            keyblock(k, "Accent", FRONT(t, 0.46, s * 3.0), FRONT.down(t), SIDE * s, 2.0, 1.7, 1.0)
    # arms that carry the blade on the bone
    for t in (0.13, 0.42, 0.68):
        a = FRONT(t, 0.2)
        d = (ANKLE - KNEE).normalized()
        spine(k, KNEE + d * max((a - KNEE).dot(d) - 1.0, 0.5), a, 0.8, 0.9)
    # ---- the absorber inside the bend
    a, b = V(-1.7, 0, 2.2), V(7.3, 0, -10.6)
    absorber(k, a, b, 1.1, 6)
    lugplate(k, "Primary", KNEE + V(0.2, 0, -1.0), a, 1.35, 0.85, 0.55)
    lugplate(k, "Primary", V(10.0, 0, -10.2), b, 1.35, 0.85, 0.55)
    d = (ANKLE - KNEE).normalized()
    for t in (0.5, 0.74):
        block(k, "Primary", KNEE.lerp(ANKLE, t), d.cross(SIDE), SIDE, d, 1.2, 1.2, 0.5, 0.3)
    for s in (1, -1):
        prism(k, "Primary", [V(x, 0, z) for x, z in ((9.6, -9.6), (12.8, -10.2), (13.4, -13.2), (10.6, -13.4))], s * 1.0, s * 2.7, 0.25)
        rivet(k, V(11.6, s * 2.65, -11.2), SIDE * s, 0.45)


def foot(k):
    drum(k, ANKLE, 3.0, 1.9)
    # a hooked claw: out and down, then in to one point
    claw = Blade([(13.0, -12.8), (14.45, -15.4), (14.55, -17.6), (13.9, -19.85)], [(10.4, -14.0), (12.0, -15.8), (12.8, -17.6), (13.8, -19.85)])
    segment(k, "Primary", claw, 0.0, 0.6, -1.7, 1.7, 3, c=0.4)
    k.loft(
        "Hardware",
        FLAT,
        [[claw(t, q, y * w) for q, y in ((0.05, -1), (0.95, -1), (0.95, 1), (0.05, 1))] for t, w in ((0.55, 1.25), (0.8, 0.8), (1.0, 0.06))],
    )
    for s in (1, -1):
        flank(k, "Secondary", claw, 0.06, 0.5, 0.2, 0.8, s * 1.6, s * 2.3, 2, rivets=0)
        for t in (0.15, 0.4):
            rivet(k, claw(t, 0.5, s * 2.25), SIDE * s, 0.42)
    segment(k, "Accent", claw, 0.5, 0.62, -1.95, 1.95, 1, -0.06, 1.06, 0.4)
    segment(k, "Secondary", claw, 0.08, 0.45, -1.1, 1.1, 2, 0.85, 1.22, 0.25)


def build():
    return make("SiegeSpiderLeg3", thigh, shin, foot)
