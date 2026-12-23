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
PLAIN = 9900
UP = Matrix.Identity(4)


def winding(p, zc, outer, turns):
    """One coil: thick bare wire wound around a black former."""
    w, rm, h = 0.33, 0.7, 0.78
    R = outer - rm - w
    n = turns * 7
    pts = []
    for i in range(n + 1):
        t = TAU * i / n
        r, z = R + rm * math.cos(turns * t), zc + h * math.sin(turns * t)
        pts.append(V3(math.cos(t) * r, math.sin(t) * r, z))
    pipe(p, "Detail", pts, w, 6, 1)
    arc(p, "Hardware", UP, R - 0.6, R + 0.55, 0, TAU, zc - 0.65, zc + 0.65, 0.25, 24)


def build():
    b = Remake("RiotEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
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
        hexrow(p, base, ((e * 5.2 - t * 2.6).x, (e * 5.2 - t * 2.6).y), ((e * 5.2 + t * 2.6).x, (e * 5.2 + t * 2.6).y), 4, 0.95, 0.24)

    # ---- core: a thick black post with steel collars
    spun(p, "Hardware", (0, 0, -6), (0, 0, 5.6), [(0, 2.4), (0.06, 2.4), (0.09, 1.7), (1, 1.7)], 14)
    for z in (-4.6, -1.15, 2.35):
        spun(p, "Detail", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, 1.8), (0.2, 2.15), (0.8, 2.15), (1, 1.8)], 14)

    # ---- three coils, 6.5, 5.5 and 4.5
    coils = ((-2.75, 6.5, 22), (0.75, 5.5, 18), (4.1, 4.5, 15))
    for zc, outer, turns in coils:
        winding(p, zc, outer, turns)
        # black split clamps with a yellow band on the diagonals, each with a bolt on top
        for a in (45, 135, 225, 315):
            c = D(a)
            arc(p, "Accent", UP, outer - 0.3, outer + 0.1, c - D(6), c + D(6), zc - 0.35, zc + 0.35, 0.06, 1)
            arc(p, "Primary", UP, outer - 2.05, outer + 0.02, c - D(8), c + D(8), zc - 1.12, zc + 1.12, 0.3, 2)
            for r in (outer - 0.45, outer - 1.55):
                p.bolt(frame((math.cos(c) * r, math.sin(c) * r, zc + 1.12), X, Y), 0, 0, -0.05, 0.25)
        # white guard plates left and right, warning blocks on their lower edge
        for a in (0, 180):
            c = D(a)
            arc(p, "Secondary", UP, outer - 0.3, outer + 0.18, c - D(24), c + D(24), zc - 0.75, zc + 1.0, 0.14, 5)
            for k in range(5):
                a0 = c - D(22) + D(8.8) * k
                arc(p, "Accent" if k % 2 == 0 else "Primary", UP, outer - 0.25, outer + 0.3, a0, a0 + D(8.8), zc - 0.95, zc - 0.35, 0.05, 1)
            e = V3(math.cos(c), math.sin(c), 0)
            for k in (-17, 17):
                at = V3(math.cos(c + D(k)) * (outer + 0.1), math.sin(c + D(k)) * (outer + 0.1), zc + 0.45)
                spun(p, "Detail", at, at + at.normalized() * 0.28, [(0, 0.27), (0.7, 0.27), (1, 0.17)], 6)
            hinge(p, face(e * (outer - 0.35) + V3(0, 0, zc + 1.05), (-e.y, e.x, 0), -e, Z), 0, 0, 1.6, 0.3, 0.1)

    # ---- four white upright brackets with ribbed insulators under each coil
    for a in (45, 135, 225, 315):
        e = V3(math.cos(D(a)), math.sin(D(a)), 0)
        t = V3(-e.y, e.x, 0)
        p.slab("Secondary", face(e * 2.15 - t * 0.35, e, Z, -t), [(0, -6.0), (1.2, -6.0), (0.55, -3.6), (0.55, 5.6), (0, 5.6)], 0.7, 0.14)
        for zc, outer, _ in coils:
            at = e * (outer - 1.05)
            pipe(p, "Hardware", [e * 2.4 + V3(0, 0, zc - 1.6), at + V3(0, 0, zc - 1.6)], 0.34, 6, 1)
            spun(p, "Secondary", at + V3(0, 0, zc - 1.8), at + V3(0, 0, zc - 0.7), [(0, 0.45), (0.2, 0.75), (0.4, 0.45), (0.6, 0.75), (0.8, 0.45), (1, 0.55)], 14)

    # ---- blunt flat cap with a warning band and bolts
    spun(p, "Primary", (0, 0, 5.4), (0, 0, 6.75), [(0, 2.6), (0.2, 3.2), (0.8, 3.2), (1, 2.75)], 16)
    for k in range(16):
        arc(p, "Accent" if k % 2 == 0 else "Primary", UP, 3.0, 3.36, TAU * k / 16, TAU * (k + 1) / 16, 5.75, 6.35, 0.05, 1)
    spun(p, "Secondary", (0, 0, 6.7), (0, 0, 7.0), [(0, 1.9), (0.6, 1.9), (1, 1.7)], 16)
    boltring(p, (0, 0, 6.75), (1, 0, 0), (0, 1, 0), 2.3, 8, 0.24)

    # ---- between foot and lower coil: capacitors behind steel mesh on four sides
    for a in (0, 90, 180, 270):
        e, t = V3(math.cos(D(a)), math.sin(D(a)), 0), V3(-math.sin(D(a)), math.cos(D(a)), 0)
        for s in (-1.1, 1.1):
            at = e * 4.0 + t * s
            spun(p, "Detail", at + V3(0, 0, -5.8), at + V3(0, 0, -4.1), [(0, 0.8), (0.85, 0.8), (1, 0.45)], 8)
            spun(p, "Accent", at + V3(0, 0, -5.25), at + V3(0, 0, -4.8), [(0, 0.9), (1, 0.9)], 14)
        cage(p, face(e * 4.3 + V3(0, 0, -4.9), t, Z, e), 4.4, 1.8, 0.85, 1.1, 0.15, 0.24)

    # ---- one thick yellow-clamped cable from the foot to each coil, front and back
    for s in (-1, 1):
        for x, (zc, outer, _) in zip((-1.6, 0.0, 1.6), coils):
            y = s * math.sqrt(max(1.0, (outer - 0.5) ** 2 - x * x))
            start = V3(x * 1.7, s * 5.5, -6.0)
            end = V3(x, y, zc - 0.7)
            mid = V3(x * 1.6, s * min(6.6, abs(y) + 0.9), (start.z + end.z) / 2)
            pipe(p, "Hardware", [start, mid, end], 0.34, 6, 4)
            for at, d in ((start, mid - start), (end, mid - end)):
                fitting(p, at, d, 0.28, "Accent", "Detail")

    chips(p, 7, 5, "Secondary", 0.5)
    return b
