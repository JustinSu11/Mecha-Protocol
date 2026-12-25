"""Mortar Crawler: a siege spider leg whose shin is a pair of thick mortar tubes in riveted hoops, on a thigh that is a squat iron keg.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2), tip (14,0,-20). Small pieces shared with SiegeSpiderLeg."""

from parts.SiegeSpiderLeg import *  # noqa: F403
from parts.SiegeSpiderLeg import LOOK, MESHES, PAINTS  # noqa: F401

GRADE = "Siege"
PLAIN = 9900

TUBE = Axis((-0.6, 18.1), (11.4, -10.2))  # its n points out, away from the knee
Y_ = 2.6


def around(A, u, a, r, y=0.0):
    """A point at u on a tube along A, r out from its middle at angle a: 0 is out (A.n), 90 degrees is sideways."""
    out = A.n * math.cos(a) + SIDE * math.sin(a)
    return A(u, 0, y) + out * r, out


def head(k, s):
    """The closed head of a shock housing: a thick eight-sided slab cap in two steps, with red rivets and no hole."""
    A, y = TUBE, s * Y_

    def octagon(u, wy, wn, c):
        pts = ((-wy + c, -wn), (wy - c, -wn), (wy, -wn + c), (wy, wn - c), (wy - c, wn), (-wy + c, wn), (-wy, wn - c), (-wy, -wn + c))
        return [A(u, n, y + v) for v, n in pts]

    k.loft("Secondary", FLAT, [octagon(u, wy, wn, c) for u, wy, wn, c in ((3.9, 1.7, 2.1, 0.8), (4.2, 2.0, 2.4, 0.9), (5.2, 2.0, 2.4, 0.9))])
    k.loft("Primary", FLAT, [octagon(u, wy, wn, c) for u, wy, wn, c in ((4.9, 2.15, 2.65, 1.0), (5.35, 2.5, 3.05, 1.1), (7.3, 2.5, 3.05, 1.1), (7.75, 2.15, 2.65, 1.0))])
    for v, n in ((-0.8, 1.55), (0.8, 1.55), (-1.25, 0.0), (1.25, 0.0), (-0.8, -1.55), (0.8, -1.55)):
        rivet(k, A(3.95, n, y + v), -A.d, 0.42)
    rivet(k, A(3.95, 0, y), -A.d, 0.6, "Detail")
    for u in (5.9, 6.9):
        rivet(k, A(u, 3.0, y), A.n, 0.42)
        rivet(k, A(u, 0.9, y + s * 2.45), SIDE * s, 0.42)


def tube(k, s):
    A, y = TUBE, s * Y_
    lathe(k, "Secondary", A(5.8, 0, y), A(A.long - 1.0, 0, y), [(0, 1.9), (1, 1.9)], 12)
    head(k, s)
    # hoops, never more than three studs apart
    for u, ch, r in ((8.8, "Primary", 2.45), (13.0, "Accent", 2.25), (17.2, "Primary", 2.45), (21.4, "Accent", 2.25), (25.6, "Primary", 2.45)):
        band(k, ch, A(u, 0, y), A.d, r, 1.0 if r > 2.3 else 0.8, 12)
        for a in (0.0, 1.57, 0.75):
            p, out = around(A, u, s * a, r - 0.08, y)
            rivet(k, p, out, 0.38, "Accent" if ch == "Primary" else "Detail")
    # the breech: a stepped cap at the low end
    lathe(k, "Primary", A(A.long - 1.6, 0, y), A(A.long + 0.4, 0, y), [(0, 2.35), (0.7, 2.35), (1, 1.8)], 10)
    lathe(k, "Secondary", A(A.long + 0.3, 0, y), A(A.long + 1.0, 0, y), [(0, 1.35), (1, 1.0)], 8)
    rivet(k, A(A.long + 0.9, 0, y), A.d, 0.5)


def thigh(k):
    mount(k)
    A = Axis((-12.8, 0), (-1, 6.6))
    joint_thigh(k, A)
    n, R = 1.5, 2.6
    # the keg: a core, eight thick staves with a gap between each two, and three hoops
    lathe(k, "Hardware", A(1.6, n), A(11.2, n), [(0, R - 0.55), (1, R - 0.55)], 8)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        rings = []
        for u, r in ((1.9, R - 0.15), (4.2, R + 0.3), (8.6, R + 0.3), (10.9, R - 0.15)):
            rings.append([A(u, n) + (A.n * math.cos(a + da) + SIDE * math.sin(a + da)) * q for da, q in ((-0.34, r - 0.6), (0.34, r - 0.6), (0.3, r), (-0.3, r))])
        k.loft("Secondary" if i % 2 else "Primary", FLAT, rings)
    for u, ch, r in ((1.7, "Primary", R + 0.45), (6.4, "Accent", R + 0.55), (11.0, "Primary", R + 0.45)):
        band(k, ch, A(u, n), A.d, r, 1.1, 12)
        for i in range(8):
            a = TAU * i / 8
            p, out = around(A, u, a, r - 0.1)
            if math.cos(a) > -0.9:
                rivet(k, p + A.n * n, out, 0.4, "Detail" if ch == "Accent" else "Accent")
    # a saddle of slab armor on top and on each flank of the keg
    for u0, u1 in ((2.6, 5.5), (7.3, 10.2)):
        block(k, "Secondary", A((u0 + u1) / 2, n + R + 0.45), A.d, SIDE, A.n, (u1 - u0) / 2, 1.2, 0.45, 0.25)
        for y in (-0.65, 0.65):
            rivet(k, A((u0 + u1) / 2, n + R + 0.85, y), A.n, 0.42)
    for s in (1, -1):
        for u in (4.1, 8.7):
            block(k, "Primary", A(u, n, s * (R + 0.4)), A.d, A.n, SIDE * s, 1.4, 1.35, 0.45, 0.4)
            for du, dn in ((-0.8, 0.75), (0.8, -0.75)):
                rivet(k, A(u + du, n + dn, s * (R + 0.8)), SIDE * s, 0.4)


def shin(k):
    drum(k, KNEE, 4.75, 2.8)
    spine(k, KNEE, ANKLE, 0.9, 0.85)
    A = TUBE
    for s in (1, -1):
        tube(k, s)
        # armor along the flank of each tube: a slab, a second stepped layer, keyed to it
        for u0, u1 in ((9.8, 16.2), (18.2, 24.6)):
            prism(k, "Primary", [A(u, m) for u, m in ((u0, -1.4), (u0, 0.8), (u0 + 1.0, 1.7), (u1 - 1.0, 1.7), (u1, 0.8), (u1, -1.4))], s * (Y_ + 1.7), s * (Y_ + 2.6), 0.25)
            prism(k, "Secondary", [A(u, m) for u, m in ((u0 + 0.9, -0.9), (u0 + 0.9, 0.7), (u0 + 1.7, 1.1), (u1 - 1.7, 1.1), (u1 - 0.9, 0.7), (u1 - 0.9, -0.9))], s * (Y_ + 2.55), s * (Y_ + 3.02), 0.18)
            for u in (u0 + 1.8, u1 - 1.8):
                rivet(k, A(u, 0.1, s * (Y_ + 2.97)), SIDE * s, 0.42)
        keyblock(k, "Accent", A(17.2, 0.1, s * (Y_ + 2.1)), A.d, SIDE * s, 2.6, 1.7, 0.7)
    # saddles that lock the two tubes together, stepped, on the outer face
    block(k, "Hardware", A(6.2, 0.0), SIDE, A.d, A.n, Y_, 1.2, 1.35, 0.3)
    for u in (15.1, 23.5):
        block(k, "Primary", A(u, 1.8), SIDE, A.d, A.n, 3.9, 1.5, 0.55, 0.35)
        block(k, "Secondary", A(u, 2.45), SIDE, A.d, A.n, 2.7, 1.0, 0.4, 0.25)
        for y in (-1.8, 0.0, 1.8):
            rivet(k, A(u, 2.8, y), A.n, 0.42, "Detail" if y == 0 else "Accent")
        block(k, "Hardware", A(u, 0.0), SIDE, A.d, A.n, Y_, 0.9, 1.35, 0.3)
    # keyed bars in the gap between the tubes, on both faces
    for u in (10.9, 19.3):
        block(k, "Accent", A(u, 1.15), SIDE, A.d, A.n, 1.5, 0.65, 0.5, 0.2)
        pin(k, "Detail", A(u, -0.6, -1.4), A(u, -0.6, 1.4), 0.55, 8, 0.1)
    # the arms from the knee to the tubes, with a buttress rib under them
    for u in (10.0, 16.0):
        spine(k, KNEE, A(u, -0.5), 1.0, 1.0)
        for t in (0.6,):
            d = (A(u, -0.5) - KNEE).normalized()
            block(k, "Primary", KNEE.lerp(A(u, -0.5), t), d.cross(SIDE), SIDE, d, 1.35, 1.35, 0.55, 0.3)
    # the recoil absorber inside the bend
    a, b = V(-1.6, 0, 2.2), V(7.4, 0, -10.6)
    absorber(k, a, b, 1.2, 6)
    lugplate(k, "Primary", KNEE + V(0.2, 0, -1.0), a, 1.4, 0.85, 0.55)
    lugplate(k, "Primary", V(10.0, 0, -10.2), b, 1.4, 0.85, 0.55)
    d = (ANKLE - KNEE).normalized()
    for t in (0.55, 0.77):
        block(k, "Secondary", KNEE.lerp(ANKLE, t), d.cross(SIDE), SIDE, d, 1.2, 1.2, 0.5, 0.3)
    # the yoke that carries the ankle, from both breeches
    for s in (1, -1):
        prism(k, "Primary", [V(x, 0, z) for x, z in ((9.2, -9.0), (12.4, -9.4), (13.4, -13.2), (10.6, -13.6))], s * 1.0, s * 2.9, 0.25)
        rivet(k, V(11.4, s * 2.85, -11.4), SIDE * s, 0.45)


def foot(k):
    drum(k, ANKLE, 3.1, 1.9)
    A = Axis((12, -13.2), (13.9, -19.85))
    # a mortar's spade: a round stake in two stepped collars, with three buttress fins
    lathe(k, "Primary", A(0.8), A(4.2), [(0, 1.5), (1, 1.25)], 10)
    for u, r in ((2.1, 1.85), (3.9, 1.65)):
        band(k, "Secondary" if u < 3 else "Accent", A(u), A.d, r, 0.8, 10)
    lathe(k, "Hardware", A(4.2), A(A.long), [(0, 1.15), (0.25, 0.95), (1, 0.08)], 8)
    for out in (A.n, SIDE, -SIDE):
        k.slab("Secondary", face(A(1.6) + out * 1.0 - out.cross(A.d).normalized() * 0.35, A.d, out, A.d.cross(out)), [(0, 0), (3.6, 0), (3.6, 0.4), (1.0, 1.15), (0, 1.15)], 0.7, 0.14)
        rivet(k, A(2.4) + out * 1.65, out, 0.34)


def build():
    return make("SiegeSpiderLeg2", thigh, shin, foot)
