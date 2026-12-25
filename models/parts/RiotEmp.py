"""RiotEmp: three wound coil rings stacked on a black core, clamped and guarded with white plates, over a caged foot."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 10500
UP = Matrix.Identity(4)


def turns(q, ch, zc, r0, r1, half, bar, a0, a1, n, wide=None, inner=True):
    """A winding: n closed square loops of square bar, side by side at the same step from angle a0 to a1. Each loop lies in a
    plane through the axis, from radius r0 to r1 and `half` above and below zc. `wide` is the bar's width along the ring.
    Without `inner` the faces around the hole are left out, for a former that fills the hole."""
    w = (bar if wide is None else wide) / 2
    big = ((r0, -half), (r0, half), (r1, half), (r1, -half))
    small = ((r0 + bar, bar - half), (r0 + bar, half - bar), (r1 - bar, half - bar), (r1 - bar, bar - half))
    bm = q.mesh[ch]
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        e, t = V3(math.cos(a), math.sin(a), 0), V3(-math.sin(a), math.cos(a), 0)
        sides = ((big, -w), (big, w), (small, w), (small, -w))
        made = [[bm.verts.new(e * r + t * x + V3(0, 0, zc + z)) for r, z in ring] for ring, x in sides]
        for j in range(4 if inner else 3):
            # the outside, the far face, the hole and the near face
            low_, high = made[j], made[(j + 1) % 4]
            if not inner and j == 2:
                low_, high = made[3], made[0]
            for i in range(4):
                bm.faces.new((low_[i], low_[(i + 1) % 4], high[(i + 1) % 4], high[i]))


def dome(q, ch, place, rings):
    """A short post from a ring of points to a ring above it, closed on top only: the underside sits in a plate."""
    bm = q.mesh[ch]
    low_, high = [[bm.verts.new(place @ V3(*p)) for p in ring] for ring in rings]
    n = len(low_)
    for i in range(n):
        bm.faces.new((low_[i], low_[(i + 1) % n], high[(i + 1) % n], high[i]))
    bm.faces.new(high)


def block(q, ch, r0, r1, a0, a1, z0, z1, n=1):
    """A piece of a ring with square edges, in n straight steps: far fewer triangles than `arc`."""
    rings = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        rings.append([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    q.loft(ch, UP, rings)


def low(q):
    """Turns every bolt and rivet that q makes from here on into a plain six-sided stud."""

    def stud(place, x, y, z, r, channel):
        m = place @ Matrix.Translation((x, y, z))
        rings = [[(math.cos(TAU * i / 6) * r * k, math.sin(TAU * i / 6) * r * k, h) for i in range(6)] for k, h in ((1.1, -0.05), (0.85, r * 0.8))]
        dome(q, channel, m, rings)

    q.bolt = lambda place, x, y, z, r=0.34, channel="Detail": stud(place, x, y, z, r, channel)
    q.rivet = lambda place, x, y, z, r=0.2, plain=False: stud(place, x, y, z, r, "Detail")


def torus(q, ch, zc, r, thick, sides=20, round_=5):
    """A round ring around the z axis."""
    prof = [(0.5 + 0.5 * math.sin(TAU * i / round_), r + thick * math.cos(TAU * i / round_)) for i in range(round_)]
    spun(q, ch, (0, 0, zc - thick), (0, 0, zc + thick), prof + prof[:1], sides)


def build():
    b = Remake("RiotEmp", (14, 14, 14), PAINTS, MESHES)
    # Everything is built low and clean and kept exactly as it is, so that nothing gets torn by taking triangles away.
    p = b.node("keep", soft=0)
    low(p)
    b.shine = dict(LOOK)
    D = math.radians

    # ---- foot: black octagon with a warning edge and bolt rows
    base = frame((0, 0, -7), X, Y)
    p.slab("Primary", base, box(-5.8, -5.8, 5.8, 5.8, 2.2), 0.95, 0.2)
    p.slab("Hardware", base @ Matrix.Translation((0, 0, 0.9)), box(-4.6, -4.6, 4.6, 4.6, 1.6), 0.4, 0.1)
    for a in (0, 90, 180, 270):
        e, t = V3(math.cos(D(a)), math.sin(D(a)), 0), V3(-math.sin(D(a)), math.cos(D(a)), 0)
        f = face(e * 5.8 + V3(0, 0, -6.52), t, Z, e)
        edge(p, f, 6.8, 0.75, 0)
        hexrow(p, base, ((e * 5.2 - t * 2.6).x, (e * 5.2 - t * 2.6).y), ((e * 5.2 + t * 2.6).x, (e * 5.2 + t * 2.6).y), 3, 0.95, 0.3)

    # ---- core: a thick black post with steel collars
    spun(p, "Hardware", (0, 0, -6), (0, 0, 5.6), [(0, 2.4), (0.06, 2.4), (0.09, 1.7), (1, 1.7)], 12)
    for z in (-4.6, -1.15, 2.35):
        spun(p, "Detail", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, 1.8), (0.2, 2.15), (0.8, 2.15), (1, 1.8)], 10)

    # ---- three coils, 6.5, 5.5 and 4.5
    coils = ((-2.75, 6.5, 8), (0.75, 5.5, 8), (4.1, 4.5, 8))
    for zc, outer, n in coils:
        # the winding runs from clamp to clamp, just behind the guard plates, over a round dark ring
        torus(p, "Hardware", zc, outer - 1.28, 0.58)
        for q in range(4):
            turns(p, "Detail", zc, outer - 2.23, outer - 0.33, 0.95, 0.4, D(90 * q - 37), D(90 * q + 37), n, 0.36)
        # black split clamps with a yellow band on the diagonals, each with a bolt on top
        for a in (45, 135, 225, 315):
            c = D(a)
            block(p, "Accent", outer - 0.3, outer + 0.1, c - D(6), c + D(6), zc - 0.35, zc + 0.35, 1)
            block(p, "Primary", outer - 2.05, outer + 0.02, c - D(8), c + D(8), zc - 1.12, zc + 1.12, 2)
            for r in (outer - 0.45, outer - 1.55):
                p.bolt(frame((math.cos(c) * r, math.sin(c) * r, zc + 1.12), X, Y), 0, 0, -0.05, 0.25)
        # white guard plates left and right, warning blocks on their lower edge
        for a in (0, 180):
            c = D(a)
            block(p, "Secondary", outer - 0.3, outer + 0.18, c - D(24), c + D(24), zc - 0.75, zc + 1.0, 5)
            for k in range(5):
                a0 = c - D(22) + D(8.8) * k
                block(p, "Accent" if k % 2 == 0 else "Primary", outer - 0.25, outer + 0.3, a0, a0 + D(8.8), zc - 0.95, zc - 0.35, 1)
            e = V3(math.cos(c), math.sin(c), 0)
            for k in (-17, 17):
                at = V3(math.cos(c + D(k)) * (outer + 0.1), math.sin(c + D(k)) * (outer + 0.1), zc + 0.45)
                p.bolt(frame(at, (-math.sin(c + D(k)), math.cos(c + D(k)), 0), Z), 0, 0, 0.05, 0.27)
            t = V3(-e.y, e.x, 0)
            top = e * (outer - 0.1) + V3(0, 0, zc + 1.15)
            spun(p, "Detail", top - t * 0.8, top + t * 0.8, [(0, 0.24), (1, 0.24)], 8)
            p.slab("Hardware", frame(e * (outer - 0.8) + V3(0, 0, zc + 0.98), e, t), box(0, -0.8, 0.7, 0.8, 0.12), 0.2, 0.05)

    # ---- four white upright brackets with ribbed insulators under each coil
    for a in (45, 135, 225, 315):
        e = V3(math.cos(D(a)), math.sin(D(a)), 0)
        t = V3(-e.y, e.x, 0)
        p.slab("Secondary", face(e * 2.15 - t * 0.35, e, Z, -t), [(0, -6.0), (1.2, -6.0), (0.55, -3.6), (0.55, 5.6), (0, 5.6)], 0.7, 0.14)
        for zc, outer, _ in coils:
            at = e * (outer - 1.05)
            pipe(p, "Hardware", [e * 2.4 + V3(0, 0, zc - 1.6), at + V3(0, 0, zc - 1.6)], 0.34, 6, 1)
            spun(p, "Secondary", at + V3(0, 0, zc - 1.8), at + V3(0, 0, zc - 1.0), [(0, 0.42), (1, 0.42)], 6)
            for dz in (-1.8, -1.35):
                spun(p, "Secondary", at + V3(0, 0, zc + dz), at + V3(0, 0, zc + dz + 0.28), [(0, 0.75), (1, 0.75)], 10)

    # ---- blunt flat cap with a warning band and bolts
    spun(p, "Primary", (0, 0, 5.4), (0, 0, 6.75), [(0, 2.6), (0.2, 3.2), (0.8, 3.2), (1, 2.75)], 16)
    for k in range(16):
        block(p, "Accent" if k % 2 == 0 else "Primary", 3.0, 3.36, TAU * k / 16, TAU * (k + 1) / 16, 5.75, 6.35, 1)
    spun(p, "Secondary", (0, 0, 6.7), (0, 0, 7.0), [(0, 1.9), (0.6, 1.9), (1, 1.7)], 16)
    boltring(p, (0, 0, 6.75), (1, 0, 0), (0, 1, 0), 2.3, 8, 0.24)

    # ---- between foot and lower coil: capacitors behind steel mesh on four sides
    for a in (0, 90, 180, 270):
        e, t = V3(math.cos(D(a)), math.sin(D(a)), 0), V3(-math.sin(D(a)), math.cos(D(a)), 0)
        for s in (-1.1, 1.1):
            at = e * 3.55 + t * s
            spun(p, "Detail", at + V3(0, 0, -5.8), at + V3(0, 0, -4.1), [(0, 0.8), (0.85, 0.8), (1, 0.45)], 6)
            spun(p, "Accent", at + V3(0, 0, -5.25), at + V3(0, 0, -4.8), [(0, 0.9), (1, 0.9)], 8)
        front = e * 4.65 + V3(0, 0, -4.9)
        # straight square posts that stand on the foot, straight rails between them
        for x in (-2.2, 2.2):
            p.slab("Hardware", frame(front + t * x + V3(0, 0, -1.2), e, t), box(-0.19, -0.19, 0.19, 0.19), 2.3, 0.04)
            p.slab("Hardware", frame(front + t * x - e * 1.1 + V3(0, 0, 0.9), t, Z), box(-0.15, -0.15, 0.15, 0.15), 0.95, 0.03)
        for z in (-0.9, 0.9):
            p.slab("Hardware", frame(front + t * 2.05 + V3(0, 0, z), e, Z), box(-0.17, -0.17, 0.17, 0.17), 4.1, 0.03)
        for x in (-1.32, -0.44, 0.44, 1.32):
            pipe(p, "Detail", [front + t * x + V3(0, 0, -0.9), front + t * x + V3(0, 0, 0.9)], 0.15, 4, 1)
        pipe(p, "Detail", [front - t * 2.1 + e * 0.1, front + t * 2.1 + e * 0.1], 0.15, 4, 1)

    # ---- one thick yellow-clamped cable from the foot to each coil, front and back, past the lower rings on their outside
    for s in (-1, 1):
        for x, n in zip((-1.6, 0.0, 1.6), range(3)):
            zc, outer, _ = coils[n]

            def at(r, z, x=x):
                return V3(x, s * math.sqrt(r * r - x * x), z)

            r, z = outer - 0.45, zc - 1.5
            end = at(r, z)
            # the plug stands upright and whole on the dark foot, inside the warning edge
            way = [V3(x * 1.7, s * 5.2, -5.6), V3(x * 1.7, s * 5.25, -4.95)]
            if n == 0:
                way += [V3(x * 1.6, s * 6.0, -4.6)]
            else:
                way += [at(6.35, -3.9), at(6.35, -1.7)]
            if n == 2:
                way += [at(5.4, 0.6), at(5.3, 1.9)]
            way += [end]
            pipe(p, "Hardware", way, 0.28, 6, 2)
            foot = V3(way[0].x, way[0].y, 0)
            spun(p, "Accent", foot + V3(0, 0, -6.1), foot + V3(0, 0, -5.35), [(0, 0.45), (0.85, 0.45), (1, 0.36)], 8)
            # the upper plug: all yellow and as big as the lower one, under a black flange on the winding
            spun(p, "Accent", end - V3(0, 0, 0.3), end + V3(0, 0, 0.5), [(0, 0.38), (0.15, 0.5), (1, 0.5)], 8)
            spun(p, "Primary", end + V3(0, 0, 0.45), end + V3(0, 0, 0.65), [(0, 0.6), (1, 0.6)], 8)

    chips(b.main, 7, 5, "Secondary", 0.5)
    return b
