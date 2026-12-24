"""Billboard Crawler: a garage-built spider leg whose blade is four wide flat plates in cobalt and white, each lapping the next, on standoffs off a bare frame with pipes.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from parts.StreetSpiderLeg import *  # noqa: F403

GRADE = "Street"


def thigh(q):
    mount(q)
    thigh_bone(q, 1.5, "Accent")
    knee_stub(q)
    A = THIGH
    # three short shells, each over the next one, the middle one white
    for i, (u0, u1, w, h, ch, line) in enumerate(((0.8, 5.0, 3.0, 2.7, "Primary", "Secondary"), (4.3, 8.7, 3.6, 3.4, "Secondary", "Primary"), (8.0, 12.2, 3.9, 3.7, "Primary", "Secondary"))):
        rings = []
        for u, dn, dw in ((u0, -0.5, -0.5), (u0 + 0.5, 0, -0.2), (u1, 0.45, 0.1)):
            rings.append([A(u, n, y) for y, n in ((-w - dw, -0.4 - i * 0.2), (-w - dw, h - 1.3 + dn), (-w * 0.6, h + dn), (w * 0.6, h + dn), (w + dw, h - 1.3 + dn), (w + dw, -0.4 - i * 0.2))])
        solid(q, ch, rings)
        for y in (-0.75, 0.75):
            solid(q, line, [[A(u, h + dn + k, y + s) for s, k in ((-0.38, -0.08), (0.38, -0.08), (0.38, 0.18), (-0.38, 0.18))] for u, dn in ((u0 + 0.55, 0.02), (u1 - 0.15, 0.42))])
        for s in (1, -1):
            for u in (u0 + 1.3, u1 - 1.0):
                hole(q, face(A(u, 0.55, s * (w + 0.0)), A.d, A.n, SIDE * s), 0, 0, 0.02, 0.5)
            bolt(q, A((u0 + u1) / 2, h + 0.2, s * w * 0.62), A.n, 0.34)
        collar(q, A(u1 - 0.5, -0.1), A.d, 1.5, 0.7, "Accent", 8)
    for s in (1, -1):
        anline(q, [A(1.0, -0.8, s * 2.4), A(4.0, -1.5, s * 3.0), A(8.6, -1.2, s * 3.1), A(12.0, -0.3, s * 2.6)], 0.3)


MAST = V(-1.15, 0, 11.7)  # the top of the mast, behind the top plate
OUTWARD = V(0.84, 0, 0.543).normalized()
# Each plate: its upper end, its lower end, its half width.
PLATES = (((-2.5, 15.4), (1.7, 9.0), 4.3), ((1.0, 10.0), (5.5, 3.0), 4.9), ((4.7, 4.0), (9.1, -2.8), 4.75), ((8.3, -1.8), (12.5, -8.8), 4.1))


class Panel:
    """One flat plate: u runs down from its upper end, y sideways, n out of its face."""

    def __init__(self, top, low, w):
        out = V(OUTWARD.x, 0, OUTWARD.z)
        a, b = V(top[0], 0, top[1]) - out * 0.25, V(low[0], 0, low[1]) + out * 0.65
        self.a, self.d, self.long, self.w = a, (b - a).normalized(), (b - a).length, w
        self.n = V(-self.d.z, 0, self.d.x)
        if self.n.x < 0:
            self.n = -self.n

    def __call__(self, u, y=0.0, n=0.0):
        return self.a + self.d * u + SIDE * y + self.n * n

    def block(self, q, ch, u0, u1, y0, y1, n0, n1, c=0.0, lip=0.0):
        """A slab on the plate, with cut corners and sloped top edges."""
        c = min(c, (u1 - u0) * 0.3, (y1 - y0) * 0.3)

        def ring_(n, k):
            pts = ((u0 + k, y0 + c), (u0 + c, y0 + k), (u1 - c, y0 + k), (u1 - k, y0 + c), (u1 - k, y1 - c), (u1 - c, y1 - k), (u0 + c, y1 - k), (u0 + k, y1 - c))
            return [self(u, y, n) for u, y in pts] if c else [self(u, y, n) for u, y in ((u0 + k, y0 + k), (u1 - k, y0 + k), (u1 - k, y1 - k), (u0 + k, y1 - k))]

        solid(q, ch, [ring_(n0, 0), ring_(n1 - lip, 0), ring_(n1, lip)] if lip else [ring_(n0, 0), ring_(n1, 0)])

    def face(self, u, y, n):
        return face(self(u, y, n), SIDE, -self.d, self.n)


def shin(q):
    knee(q)
    low = V(11.8, 0, -12.6)
    # the bare frame from knee to ankle: two dark rails with rungs, a mast up to the top plate
    for s in (1, -1):
        solid(q, "Hardware", [[p + SIDE * (s * 1.25 + y) + V(0.83, 0, 0.55) * k for y, k in box(-0.45, -0.7, 0.45, 0.7, 0.2)] for p in (KNEE, low)])
        solid(q, "Hardware", [[p + SIDE * (s * 1.25 + y) + V(0.95, 0, 0.3) * k for y, k in box(-0.4, -0.55, 0.4, 0.55, 0.18)] for p in (KNEE + V(0, 0, 1.5), MAST)])
    for t in (0.14, 0.36, 0.58, 0.8, 0.97):
        p = KNEE.lerp(low, t)
        rod(q, "Accent", p - SIDE * 2.1, p + SIDE * 2.1, 0.5, 8)
        collar(q, p, SIDE, 0.85, 0.7, "Detail", 8)
    rod(q, "Accent", V(0.1, -2.1, 10.4), V(0.1, 2.1, 10.4), 0.5, 8)
    rod(q, "Accent", MAST - SIDE * 1.8, MAST + SIDE * 1.8, 0.45, 8)

    for i, (top, end, w) in enumerate(PLATES):
        P = Panel(top, end, w)
        ch, line = ("Primary", "Secondary") if i % 2 == 0 else ("Secondary", "Primary")
        L = P.long
        P.block(q, ch, 0, L, -w, w, -0.55, 0.45, 0.9, 0.22)
        P.block(q, "Hardware", 0.7, L - 0.7, -w + 0.6, w - 0.6, -0.95, -0.5, 0.6)  # the dark backing
        if i == 0:  # the top plate shows its back: a cobalt hatch with a white twin stripe and bolts
            P.block(q, "Primary", 0.9, 4.4, -w + 1.0, w - 1.0, -1.25, -0.9, 0.6)
            for y in (-0.55, 0.55):
                P.block(q, "Secondary", 1.1, 4.2, y - 0.33, y + 0.33, -1.45, -1.2)
            for s in (1, -1):
                for u in (1.6, 3.7):
                    bolt(q, P(u, s * (w - 1.8), -1.25), -P.n, 0.36)
        # chrome side rails and the rolled lower lip
        for s in (1, -1):
            P.block(q, "Accent", 1.0, L - 1.0, s * w - 0.3, s * w + 0.3, -0.7, 0.2)
            for u in (1.6, L - 1.6):
                bolt(q, P(u, s * (w + 0.28), -0.25), SIDE * s, 0.3)
            for u in (0.75, L - 0.75):
                bolt(q, P(u, s * (w - 1.0), 0.45), P.n, 0.36)
        rod(q, "Detail", P(L, -w * 0.62, -0.1), P(L, w * 0.62, -0.1), 0.45, 8)
        # the twin stripe down the middle, over the whole plate
        for y in (-0.62, 0.62):
            P.block(q, line, 0.25, L - 0.25, y - 0.4, y + 0.4, 0.4, 0.64)
        # each flank of the face has its own work: drilled holes, or a vent
        for s in (1, -1):
            y = s * (w * 0.5 + 0.55)
            if i % 2 == 0:
                for u in (L * 0.27, L * 0.5, L * 0.73):
                    hole(q, P.face(u, y, 0.45), 0, 0, 0, 0.62)
            else:  # a cobalt vent field: whole slats over its full width, each with a black slot under it
                y0, y1 = sorted((s * 1.18, s * (w - 0.45)))
                P.block(q, "Primary", L * 0.2, L * 0.8, y0, y1, 0.4, 0.62, 0.3, 0.06)
                for j in range(3):
                    u = L * 0.2 + L * 0.6 * (j + 0.5) / 3
                    P.block(q, "Hardware", u + 0.02, u + 0.56, y0 + 0.25, y1 - 0.25, 0.58, 0.72)
                    P.block(q, "Accent", u - 0.5, u + 0.06, y0 + 0.2, y1 - 0.2, 0.58, 0.92, 0, 0.1)
        # ribs and a hose clip behind, then standoffs to the frame
        for u in (L * 0.22, L * 0.78):
            P.block(q, "Detail", u - 0.35, u + 0.35, -w + 0.3, w - 0.3, -1.2, -0.5)
            for s in (1, -1):
                bolt(q, P(u, s * (w - 1.1), -1.2), -P.n, 0.34)
        for u in (L * 0.3, L * 0.72):
            at = P(u, 0, -0.8)
            if at.z > MAST.z:
                to = MAST  # behind the plate: nothing of the frame may reach through it
            elif at.z > KNEE.z:
                to = V(0.3, 0, min(at.z - 0.8, 12.2))
            else:
                t = min(max((at - KNEE).dot(low - KNEE) / (low - KNEE).length_squared, 0.03), 0.97)
                to = KNEE.lerp(low, t)
            d = (at - to).normalized()
            rod(q, "Hardware", to, at, 0.62, 8)
            collar(q, to.lerp(at, 0.55), d, 0.95, 0.6, "Accent", 8)

    # polished pipes between the frame and the plates, with heat-tinted ends
    for s in (1, -1):
        path = [V(1.0, s * 2.7, 5.6), V(4.4, s * 3.0, 1.6), V(7.4, s * 3.0, -3.0), V(9.4, s * 2.9, -6.2)]
        clamps(q, pipe_(q, path, 0.62, every=0, sides=6), 0.62)
        collar(q, path[0], path[1] - path[0], 1.0, 0.8, "Hardware", 8)
        pipetip(q, path[-1], path[-1] - path[-2], 2.6, 0.65, 8)
        rod(q, "Detail", V(1.0, s * 1.2, 5.6), V(1.0, s * 2.8, 5.6), 0.5, 6)
        rod(q, "Detail", V(8.0, s * 1.2, -4.2), V(8.0, s * 3.0, -4.0), 0.42, 6)
    # the coil-over across the inside of the bend
    a, c = V(-2.6, 0, 3.6), V(7.4, 0, -10.4)
    coilover(q, a, c, 1.05, spring_ch="Primary")
    for p, to in ((a, V(-1.4, 0, 6.4)), (c, KNEE.lerp(low, 0.78))):
        d = (to - p).normalized()
        k = d.cross(SIDE).normalized() * 0.65
        for y in (1.0, -1.0):
            solid(q, "Detail", [[e + SIDE * (y + dy) + k * j for e, j in ((p - d * 0.6, -1), (p - d * 0.6, 1), (to, 1), (to, -1))] for dy in (-0.25, 0.25)])


def foot(q):
    fork(q, "Secondary", "Primary", 1.75)


def build():
    return make("StreetSpiderLeg2", thigh, shin, foot)
