"""StreetRamPlate: a two-face cobalt wedge with a twin white stripe, chrome nerf pipe and ram studs, on coil-overs and a back plate."""

from kit.remake import *  # noqa: F403
from kit.tier_street import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(STREET)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Foam"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9500


def fy(x):
    """The front of the wedge at x."""
    return 3.0 - 3.5 * abs(x) / 12


def build():
    b = Remake("StreetRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    look3(b)

    def sheet(ch, s, pts, back, front):
        """A plate lying on one face of the wedge, from `back` to `front` of that face."""
        p.loft(ch, FLAT, [[(s * x, fy(x) + d, z) for x, z in pts] for d in (back, front)])

    def normal(s):
        return V(s * 3.5, 12, 0).normalized()

    def on(s, x, z, d=0.0):
        return V(s * x, fy(x) + d, z)

    def cover(s, x, z, d=0.0):
        return face(on(s, x, z, d), (12, -3.5 * s, 0), Z, normal(s))

    for s in (1, -1):
        sheet("Primary", s, [(0.14, -5.4), (11.9, -5.4), (11.9, 3.8), (8.4, 7.4), (0.14, 7.4)], -1.1, 0.0)
        # twin stripe beside the ridge, with a pinstripe
        sheet("Secondary", s, [(0.55, -5.3), (1.75, -5.3), (1.75, 7.3), (0.55, 7.3)], -0.02, 0.12)
        sheet("Secondary", s, [(2.1, -5.3), (2.5, -5.3), (2.5, 7.3), (2.1, 7.3)], -0.02, 0.12)
        # outer half: a drilled cover above a louvred one
        holes = [(x, z) for x in (-1.45, 0, 1.45) for z in (-0.8, 0.8)]
        p.slab("Hardware", cover(s, 8.85, 2.05), box(-2.7, -1.9, 2.7, 1.9, 0.7), 0.14, 0.04)
        drilled(p, cover(s, 8.85, 2.05, 0.1), box(-2.45, -1.65, 2.45, 1.65, 0.6), holes, 0.46, depth=0.26)
        for x in (-2.0, 2.0):
            for z in (-1.2, 1.2):
                flush(p, cover(s, 8.85, 2.05, 0.1) @ V(x, z, 0.28), normal(s), 0.22)
        p.slab("Hardware", cover(s, 8.85, -2.75), box(-2.7, -2.25, 2.7, 2.25, 0.6), 0.14, 0.04)
        louvres(p, cover(s, 8.85, -2.75, 0.1), 5.0, 4.1, 4)
        for z in (-4.6, -2.4, -0.3):
            flush(p, on(s, 3.3, z, 0.02), normal(s), 0.28)
        # ram stud: flange, thick polished barrel, V-band, flat drilled nose
        x = s * 4.7
        y0 = fy(4.7)
        spun(p, "Hardware", (x, y0 - 0.5, 1.0), (x, y0 + 0.45, 1.0), [(0, 1.95), (0.75, 1.95), (1, 1.7)], 20)
        spun(p, "Accent", (x, y0 + 0.3, 1.0), (x, 3.45, 1.0), [(0, 1.5), (1, 1.5)], 28)
        spun(p, "Accent", (x, 3.35, 1.0), (x, 3.85, 1.0), [(0, 1.5), (0.25, 1.6), (0.7, 1.6), (1, 1.4)], 28)
        spun(p, "Detail", (x, 3.8, 1.0), (x, 3.92, 1.0), [(0, 1.2), (1, 1.15)], 24)
        spun(p, "Hardware", (x, 3.88, 1.0), (x, 4.0, 1.0), [(0, 0.52), (1, 0.45)], 6)
        for i in range(6):
            a = TAU * i / 6
            c = V(x + math.cos(a) * 0.87, 3.86, 1.0 + math.sin(a) * 0.87)
            spun(p, "Accent", c, c + yv(0.14), [(0, 0.22), (1, 0.18)], 6)
        vband(p, (x, y0 + 1.05, 1.0), (0, 1, 0), 1.5, 0.5)
        # a small vented cover high on the face, clear of the stud
        louvres(p, cover(s, 5.6, 5.15), 5.0, 2.7, 3)
        # side edge rail and top tube
        pipe(p, "Accent", [on(s, 11.5, -5.4, 0.05), on(s, 11.5, 3.7, 0.05), on(s, 8.3, 7.4, -0.3), on(s, 0.1, 7.45, -0.3)], 0.36, 14, 1)
        for z in (-3.5, 2.4):
            spun(p, "Detail", on(s, 11.5, z - 0.35, 0.05), on(s, 11.5, z + 0.35, 0.05), [(0, 0.4), (0.25, 0.5), (0.75, 0.5), (1, 0.4)], 12)
        for x_ in (3.2, 6.8):
            spun(p, "Detail", on(s, x_ - 0.3, 7.45, -0.3), on(s, x_ + 0.3, 7.45, -0.3), [(0, 0.4), (0.25, 0.52), (0.75, 0.52), (1, 0.4)], 12)
    # ridge strip
    pipe(p, "Accent", [(0, 2.95, -5.4), (0, 2.95, 7.5)], 0.36, 12, 1)
    for z in (-4.2, -1.4, 1.4, 4.2, 6.6):
        spun(p, "Detail", (0, 2.9, z - 0.3), (0, 2.9, z + 0.3), [(0, 0.4), (0.25, 0.52), (0.75, 0.52), (1, 0.4)], 12)
    # bottom lip: thick dark beam, cobalt rub blocks, polished nerf pipe in front
    for s in (1, -1):
        sheet("Hardware", s, [(0.0, -8.0), (11.0, -8.0), (12.0, -7.0), (12.0, -5.35), (0.0, -5.35)], -1.5, 0.1)
        for x0, x1 in ((1.0, 3.4), (6.0, 8.4)):
            sheet("Primary", s, [(x0, -6.3), (x0 + 0.35, -6.5), (x1, -6.5), (x1, -5.4), (x0, -5.4)], 0.0, 0.3)
            for x_ in (x0 + 0.5, x1 - 0.5):
                flush(p, on(s, x_, -5.95, 0.32), normal(s), 0.24)
    pipe(p, "Accent", [on(-1, 11.4, -7.1, 0.3), on(1, 0, -7.1, 0.3), on(1, 11.4, -7.1, 0.3)], 0.68, 14, 1)
    for s in (1, -1):
        for x_ in (4.7, 9.6):
            vband(p, on(s, x_, -7.1, 0.3), (12, -3.5 * s, 0), 0.68, 0.55)
        pipetip(p, on(s, 11.2, -7.1, 0.3), (s * 12, -3.5, 0), 0.75, 0.68)
    # frame behind the faces: beams, uprights and wedge ribs up to the ridge
    for z in (-4.6, 0.0, 4.6):
        p.slab("Hardware", frame((0, 0, z - 0.45), X, Y), box(-10.8, -2.1, 10.8, -1.25, 0.2), 0.9, 0.12)
        p.slab("Hardware", frame((0, 0, z - 0.25), X, Y), [(-6.5, -1.4), (6.5, -1.4), (0.0, 1.95)], 0.5, 0.08)
    for x in (-10.3, -3.0, 3.0, 10.3):
        p.slab("Detail", frame((x - 0.4, -2.2, 0), X, Z), box(0, -5.8, 0.8, 5.8, 0.25), 0.9, 0.12)
        for z in (-4.6, 0, 4.6):
            flush(p, (x, -2.25, z), (0, -1, 0), 0.3)
    # back plate, cobalt, drilled, with the twin stripe
    p.slab("Hardware", frame((0, -3.3, 0), X, Z), box(-7.0, -5.6, 7.0, 5.6, 1.6), 0.3, 0.1)
    back = frame((0, -3.55, 0), X, Z)
    p.slab("Primary", back, box(-6.6, -5.2, 6.6, 5.2, 1.5), 0.3, 0.1)
    for x in (-1.5, 0.35):
        p.slab("Secondary", frame((x, -3.84, 0), X, Z), box(0, -5.1, 1.15, 5.1), 0.1, 0.03)
    for s in (1, -1):
        for z in (-3.0, 0.0, 3.0):
            o = V(s * 4.0, -3.82, z)
            spun(p, "Accent", o + yv(0.1), o - yv(0.14), [(0, 0.95), (1, 0.85), (1, 0.62), (0, 0.55)], 18)
            spun(p, "Hardware", o + yv(0.05), o - yv(0.04), [(0, 0.65), (1, 0.65)], 14)
        for z in (-4.4, 4.4):
            flush(p, (s * 5.7, -3.85, z), (0, -1, 0), 0.3)
        # four short push struts
        for z in (-3.6, 3.6):
            coilover(p, (s * 7.2, -3.25, z), (s * 9.6, -1.6, z * 1.2), 0.62)
            p.slab("Hardware", frame((s * 7.2 - 0.6, -3.05, z - 0.5), X, Z), box(0, 0, 1.2, 1.0, 0.2), 0.7, 0.1)
        # polished exhausts from behind the back plate out to the sides
        for z in (-6.3,):
            pipe(p, "Accent", [(s * 2.0, -3.0, -4.8), (s * 3.2, -2.9, z), (s * 6.0, -2.7, z), (s * 9.4, -2.7, z)], 0.62, 12, 4)
            pipetip(p, (s * 9.2, -2.7, z), (s, 0, 0), 2.6, 0.68)
            vband(p, (s * 7.2, -2.7, z), (1, 0, 0), 0.62)
        anline(p, [(s * 6.4, -3.2, 5.0), (s * 8.0, -3.0, 6.6), (s * 7.0, -1.8, 6.4), (s * 4.0, -1.6, 4.9)], 0.3)
    # top and bottom of the gap: a louvred cobalt box
    p.slab("Hardware", frame((0, 0, 5.0), X, Y), box(-5.0, -3.3, 5.0, -0.6, 0.4), 1.2, 0.15)
    louvres(p, frame((0, -1.95, 6.2), X, Y), 9.0, 2.5, 3)
    return b
