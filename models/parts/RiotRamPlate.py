"""RiotRamPlate: a wedge of two hinged riot shields with mesh guards, a tube ram bar and striped lip, sprung on a dark frame."""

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
PLAIN = 9800
L = 12.5  # length of one wedge face, from the ridge to the side


def build():
    b = Remake("RiotRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    b.shine = dict(LOOK)

    for s in (-1, 1):
        u, n = V3(s * 12, -3.5, 0).normalized(), V3(s * 3.5, 12, 0).normalized()
        mid = V3(s * 6, 1.25, 0)
        f = face(mid, u, Z, n)  # z = 0 is the front of the armor

        def at(pts, s=s):  # points given as (distance from the ridge, height)
            out = [((d - L / 2) if s < 0 else (L / 2 - d), z) for d, z in pts]
            area = sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(out, out[1:] + out[:1]))
            return out if area > 0 else out[::-1]

        def lx(d, s=s):
            return (d - L / 2) if s < 0 else (L / 2 - d)

        def lay(h, f=f):
            return f @ Matrix.Translation((0, 0, h))

        # black backing, white shield plate, black reinforcement band
        p.slab("Primary", lay(-1.05), at([(0, -6.0), (12.4, -6.0), (12.4, 4.5), (9.3, 7.55), (0, 7.55)]), 0.65, 0.18)
        p.slab("Secondary", lay(-0.45), at([(0.7, -5.2), (11.9, -5.2), (11.9, 4.2), (9.0, 7.05), (0.7, 7.05)]), 0.45, 0.14)
        p.slab("Primary", lay(-0.05), at([(0.9, -0.85), (11.7, -0.85), (11.7, 0.75), (0.9, 0.75)]), 0.24, 0.07)
        hexrow(p, f, (lx(1.6), -0.05), (lx(11.1), -0.05), 6, 0.18, 0.3)
        # viewing grille behind a mesh guard
        p.slab("Hardware", lay(-0.05), at([(3.0, 2.0), (9.0, 2.0), (9.0, 5.7), (3.0, 5.7)]), 0.14, 0.05)
        for k in range(3):
            p.slab("Primary", lay(0.05), at([(3.5, 2.5 + k * 1.05), (8.5, 2.5 + k * 1.05), (8.5, 3.05 + k * 1.05), (3.5, 3.05 + k * 1.05)]), 0.18, 0.05)
        cage(p, lay(0.0) @ Matrix.Translation((lx(6.0), 3.85, 0)), 6.6, 4.1, 0.6, 1.25, 0.16, 0.26)
        # hex bolt rows and hinges
        hexrow(p, f, (lx(1.35), 1.5), (lx(1.35), 6.4), 5, 0.02, 0.28)
        hexrow(p, f, (lx(11.25), -4.4), (lx(11.25), 3.6), 7, 0.02, 0.28)
        hexrow(p, f, (lx(1.5), -4.6), (lx(10.4), -4.6), 8, 0.02, 0.26)
        for d in (2.4, 7.4):
            hinge(p, lay(-0.1), lx(d), 7.25, 1.9, 0.36, 0.2)
        # heavy bottom lip with the warning edge
        p.slab("Primary", lay(-1.2), at([(0, -8.0), (12.4, -8.0), (12.4, -5.5), (0, -5.5)]), 1.6, 0.3)
        edge(p, lay(0.4) @ Matrix.Translation((0, -6.75, 0)), 11.6, 1.7, 0.0)
        for d in (1.5, 6.2, 10.9):
            p.slab("Hardware", lay(-0.2), at([(d - 0.45, -5.9), (d + 0.45, -5.9), (d + 0.45, -5.0), (d - 0.45, -5.0)]), 0.85, 0.15)
            p.bolt(lay(0.65), lx(d), -5.35, 0, 0.27)

        # ram stud
        x, z = s * 4.1, -2.9
        spun(p, "Hardware", (x, 1.0, z), (x, 2.4, z), [(0, 1.95), (0.8, 1.95), (1, 1.7)], 16)
        spun(p, "Primary", (x, 2.2, z), (x, 3.7, z), [(0, 1.5), (1, 1.5)], 16)
        spun(p, "Accent", (x, 2.75, z), (x, 3.25, z), [(0, 1.5), (0.15, 1.62), (0.85, 1.62), (1, 1.5)], 16)
        spun(p, "Detail", (x, 3.6, z), (x, 4.0, z), [(0, 1.5), (0.45, 1.5), (1, 1.15)], 16)
        boltring(p, (x, 2.45, z), (1, 0, 0), (0, 0, 1), 1.72, 6, 0.24)

        # side ram bar on clamps
        rambar(p, [(s * 7.0, -3.2, 6.2), (s * 11.4, -0.9, 5.3), (s * 11.4, -0.9, -4.8), (s * 7.0, -3.2, -5.6)], 0.5, (1,))
        for z in (3.4, -3.4):
            pipe(p, "Hardware", [(s * 8.6, -1.2, z), (s * 11.4, -0.9, z)], 0.38, 8, 1)
            clampblock(p, (s * 11.4, -0.9, z), Z, 0.46)

        # sprung struts from the dark frame to the back plate
        for x, z in ((s * 7.3, 4.0), (s * 7.3, -4.0), (s * 2.6, 0.2)):
            a, c = V3(x, -3.2, z), V3(x, -1.2 if abs(x) > 4 else 1.4, z)
            spring(p, a, c, 0.95 if abs(x) > 4 else 0.8, 3, 0.26)
        p.slab("Hardware", face((s * 7.9, -1.3, 0), Y, Z, (s, 0, 0)), box(-0.65, -4.6, 0.65, 4.6, 0.2), 0.8, 0.15)
        cage(p, face((s * 8.6, -2.0, 0), Y, Z, (s, 0, 0)), 2.6, 7.4, 0.7, 1.35, 0.17, 0.25)

    # the ridge: a thick post with warning sleeves and clamps
    rambar(p, [(0, 3.25, -5.6), (0, 3.25, 7.45)], 0.55, (0,))
    for z in (-5.2, 0.0, 7.0):
        clampblock(p, (0, 3.2, z), Z, 0.56)

    # dark frame and back plate
    for z in (-4.4, 4.4):
        p.slab("Hardware", frame((0, -1.3, z - 0.55), X, Y), box(-8.4, -0.65, 8.4, 0.65, 0.3), 1.1, 0.2)
    p.slab("Hardware", frame((-1.0, -0.6, -4.4), X, Y), box(0, -0.6, 2.0, 1.9, 0.3), 8.8, 0.25)
    back = face((0, -2.6, 0), X, Z, (0, -1, 0))
    p.slab("Primary", back, box(-9.0, -5.6, 9.0, 5.6, 1.6), 1.0, 0.25)
    for z in (-4.6, 4.6):
        edge(p, back @ Matrix.Translation((0, z, 1.0)), 13.0, 1.1, 0.02)
    for x in (-7.8, 7.8):
        hexrow(p, back, (x, -3.6), (x, 3.6), 5, 1.0, 0.3)
    p.slab("Secondary", back @ Matrix.Translation((0, 0, 0.92)), box(-5.0, -2.8, 5.0, 2.8, 0.8), 0.14, 0.05)

    # on the back plate: a guarded junction panel; on top and below: mesh over the springs, and two hoses
    cage(p, back @ Matrix.Translation((0, 0, 1.17)), 9.0, 4.6, 0.0, 1.5, 0.17, 0.26)
    for z, d in ((4.95, 1), (-4.95, -1)):
        cage(p, face((0, -1.85, z), X, Y, (0, 0, d)), 10.0, 1.7, 0.75, 1.3, 0.16, 0.24)
        for x in (-6.6, 6.6):
            pipe(p, "Accent" if d > 0 else "Hardware", [(x, -3.1, z), (x * 0.95, -2.0, z + d * 1.0), (x * 0.9, -0.9, z)], 0.36, 8, 4)
            fitting(p, (x, -3.1, z), (0, 0.6, d), 0.3, "Detail")

    chips(p, 16, 6, "Secondary", 0.7)
    return b
