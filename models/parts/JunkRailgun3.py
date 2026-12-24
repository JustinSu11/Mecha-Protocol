"""Four Pipe: four scrap pipes around the gap, held by mismatched plates, with a leaning wedge full of can capacitors as the back.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from parts.JunkRailgun import MESHES, PAINTS, Junk

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
PLAIN = 9000


def V(x, y, z):
    return Vector((x, y, z))


def build():
    j = Junk("JunkRailgun3")
    p, k = j.p, j.k

    def prism(q, ch, x0, x1, pts):
        """A block with the outline `pts` of (y, z), from x0 to x1."""
        q.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])

    def strut(ch, a, b, w=0.7, t=0.4, wide=(1, 0, 0), q=k):
        q.bent(ch, [V(*a), V(*b)], [w, w], t, wide)

    # ---------------- the leaning wedge: a dark core, its skins, and an edge of bent iron all round
    edge = [(-23.7, 0.7), (-20.4, -4.3), (-12.0, -4.15), (-3.6, -3.5), (-3.2, 3.6), (-9.0, 4.55), (-18.6, 3.3)]
    prism(k, "Hardware", -2.0, 2.0, edge)
    for s in (1, -1):
        for n, (ch, pts) in enumerate((
            ("Accent" if s > 0 else "Primary", [(-22.9, 0.6), (-20.2, -3.8), (-18.0, -3.75), (-17.0, -0.6), (-17.9, 3.0), (-18.7, 3.0)]),
            ("Accent", [(-17.6, 3.2), (-9.1, 4.3), (-3.6, 3.4), (-3.7, 2.0), (-8.0, 2.3), (-12.5, 2.0), (-17.2, 2.1)]),
            ("Accent" if s < 0 else "Secondary", [(-17.3, -2.3), (-13.0, -2.6), (-8.2, -2.2), (-3.8, -1.8), (-3.9, -3.2), (-12.0, -3.9), (-17.8, -3.9)]),
        )):
            prism(k, ch, s * 1.9, s * (2.45 + 0.06 * n), pts)
        for y, z in ((-21.2, 0.4), (-19.6, -2.8), (-18.8, 1.8), (-15.5, 3.0), (-11.0, 3.3), (-5.0, 2.8), (-15.6, -3.1), (-10.4, -3.1), (-5.0, -2.6)):
            j.stud((s * 2.5, y, z), (s, 0, 0), q=k)
        j.torn(p, "Secondary" if s > 0 else "Accent", j.side(s * 2.45, -20.1, -0.3, s), 3.4, 2.8, t=0.35, studs=3, stain=True)
        j.torn(p, "Primary", j.side(s * 2.5, -6.4, 2.7 if s > 0 else -2.55, s), 3.0, 1.7, t=0.35, studs=2)
        # three can capacitors stand in the open middle, strapped in with one bar
        for i, ch in enumerate(("Secondary", "Primary", "Secondary") if s > 0 else ("Primary", "Secondary", "Accent")):
            y = -14.9 + i * 3.7
            x = s * 2.75
            top = 1.45 + 0.25 * i
            j.drum(ch, (x, y, -2.25), (x, y + 0.15 * i, top), [(0, 1.1), (0.08, 1.42), (0.88, 1.42), (1, 1.1)], 12)
            j.drum("Hardware", (x, y + 0.04 * i, -1.5), (x, y + 0.06 * i, -0.9), [(0, 1.55), (1, 1.55)], 8)
            j.drum("Detail", (x, y + 0.15 * i, top - 0.05), (x, y + 0.16 * i, top + 0.55), [(0, 0.6), (0.6, 0.6), (1, 0.4)], 6)
        strut("Hardware", (s * 4.2, -16.6, 0.1), (s * 4.2, -5.6, 0.55), 0.75, 0.3, (0, 0, 1))
        for y, z in ((-16.4, 0.1), (-5.8, 0.55)):
            strut("Hardware", (s * 4.25, y, z), (s * 2.2, y, z), 0.7, 0.35, (0, 1, 0))
            j.stud((s * 4.3, y, z), (s, 0, 0), q=k)
        pipe(k, "Detail", [(s * 2.75, -14.9, 2.1), (s * 3.4, -13.0, 2.75), (s * 2.75, -11.2, 2.3), (s * 3.4, -9.4, 3.0), (s * 2.75, -7.4, 2.6), (s * 2.0, -4.4, 2.9)], 0.24, 5, 2)
        for y in (-17.6, -3.9):
            strut("Hardware", (s * 2.46, y, -3.7), (s * 2.46, y + 0.5, 3.1 if y < -10 else 3.3), 0.6, 0.35, (0, 1, 0))
    # the bent iron round the edge
    for a, b in zip(edge, edge[1:] + edge[:1]):
        for x in (-1.9, 1.9):
            strut("Hardware", (x, *a), (x, *b), 0.65, 0.45)
    # torn covers on the slopes of the back, one gone
    def skin(a, b, ch, w=4.6, x=0.0, sink=0.95, studs=4):
        a, b = V(0, *a), V(0, *b)
        along_ = (b - a).normalized()
        out = V(0, -along_.z, along_.y)
        mid = (a + b) / 2 + V(x, 0, 0)
        if out.dot(mid - V(x, -13, 0)) < 0:
            out = -out
        f = face(mid + out * 0.15, along_, (1, 0, 0), out)
        j.torn(p, ch, f, (b - a).length * sink, w, t=0.42, studs=studs, stain=ch == "Accent")
        return f

    skin((-18.6, 3.3), (-9.0, 4.55), "Primary", 4.7)
    f = skin((-9.0, 4.55), (-3.2, 3.6), "Secondary", 4.4)
    skin((-20.4, -4.3), (-12.0, -4.15), "Accent", 4.6)
    skin((-12.0, -4.15), (-3.6, -3.5), "Primary", 4.3)
    skin((-23.7, 0.7), (-18.6, 3.3), "Secondary", 4.2)
    skin((-23.7, 0.7), (-20.4, -4.3), "Accent", 4.0, studs=3)
    j.torn(p, "Accent", j.top(0.7, -14.0, 4.25), 3.6, 3.0, t=0.4, studs=3)
    j.torn(p, "Secondary", j.top(-0.6, -16.2, -4.45, -1), 3.0, 3.0, t=0.35, studs=3)
    j.weld([(-2.3, -9.3, 4.85), (-0.6, -9.0, 5.0), (0.8, -9.4, 4.85), (2.3, -9.1, 4.8)])
    j.weld([(-2.3, -12.2, -4.55), (0.2, -11.8, -4.8), (2.3, -12.3, -4.55)])
    # the butt: a welded knuckle
    j.drum("Primary", (-2.6, -23.2, 0.55), (2.6, -23.2, 0.55), [(0, 0.55), (0.1, 0.75), (0.9, 0.75), (1, 0.55)], 10)
    for x in (-1.5, 0.0, 1.5):
        j.drum("Hardware", (x - 0.28, -23.2, 0.55), (x + 0.28, -23.2, 0.55), [(0, 0.9), (1, 0.9)], 10)

    # ---------------- the yoke and the bearings
    j.jaws(-3.7, 2.2, 2.0, 0.95, 3.1, ("Secondary", "Primary", "Primary", "Secondary"))
    for s in (1, -1):
        j.torn(p, "Accent" if s > 0 else "Primary", j.top(0.2 * s, -1.0, s * 3.05, s), 4.4, 3.8, t=0.45, studs=4, stain=True)
        j.torn(p, "Secondary", j.top(-0.4 * s, 1.0, s * 3.55, s), 2.4, 2.2, t=0.35, studs=2)
        j.weld([(-2.0, -3.1, s * 3.5), (0.0, -3.3, s * 3.65), (2.0, -2.9, s * 3.5)])
    j.bearing("Primary")

    # ---------------- four pipes around the gap, each ending where its length of pipe ended
    X, Z = 1.65, 1.95
    ends = {(1, 1): 23.8, (-1, 1): 21.2, (1, -1): 22.2, (-1, -1): 23.8}
    for n, ((sx, sz), end) in enumerate(ends.items()):
        x, z = sx * X, sz * Z
        j.drum("Hardware", (x, 2.0, z), (x, end - 0.4, z), [(0, 0.85), (1, 0.85)], 10)
        # the bore, open at the front
        j.drum("Detail", (x, end - 1.1, z), (x, end, z), [(0, 1.18), (1, 1.18), (0.999, 0.65), (0.35, 0.58)], 10)
        # one long sleeve of another pipe on each, and dark clamps between: never more than three studs bare
        for i, y in enumerate((4.0, 7.0, 10.1, 13.0, 16.0, 18.7)):
            if y > end - 2.6:
                continue
            if i == (1, 3, 4, 2)[n]:
                j.band(("Primary", "Secondary", "Accent", "Primary")[n], y, x, z, 1.12, 2.4, 12)
            else:
                j.band("Hardware" if i % 2 else "Detail", y, x, z, 1.1, 0.6, 6)
        j.wrap((x, end - 2.2, z), (0, 1, 0), 0.98, 2, 0.45)
    # bright bars inside each pair
    for sz in (1, -1):
        j.block(k, "Detail", 0.85, 2.0, 20.8, sz * 1.9 - 0.3, sz * 1.9 + 0.3, 0.1)
        for y in (5.0, 11.6, 17.4):
            j.block(k, "Hardware", 1.2, y, y + 0.6, sz * 1.9 - 0.42, sz * 1.9 + 0.42, 0.0)

    # ---------------- mismatched plates over the pairs, each sits on two collars of its own
    for y, long, s, w, ch in ((3.0, 5.2, 1, 5.6, "Primary"), (9.6, 3.0, 1, 4.6, "Secondary"), (14.6, 4.6, 1, 5.2, "Primary"), (4.6, 3.2, -1, 4.8, "Secondary"), (9.4, 5.6, -1, 5.5, "Primary"), (16.8, 2.8, -1, 4.4, "Secondary")):
        z = s * (Z + 1.1)
        f = j.top((0.25 if long > 4 else -0.3) * s, y + long / 2, z, s)
        j.torn(k, ch, f, long, w, t=0.4, studs=3, stain=long > 4)
        if long > 4:
            j.torn(p, {"Primary": "Accent", "Accent": "Secondary", "Secondary": "Primary"}[ch], j.top(0.8 * s, y + long * 0.6, z + s * 0.36, s), long * 0.5, w * 0.45, t=0.3, studs=2)
        for yy in (y + 0.6, y + long - 0.6):
            for sx in (1, -1):
                j.block(k, "Hardware", (sx * X - 0.45, sx * X + 0.45), yy - 0.35, yy + 0.35, min(s * Z, z + s * 0.1), max(s * Z, z + s * 0.1), 0.15)

    # ---------------- three clamps join the top pair to the bottom pair, none made like another
    for y, ch, lean in ((8.6, "Accent", 0.5), (14.2, "Accent", -0.45), (19.9, "Accent", 0.3)):
        for s in (1, -1):
            strut(ch, (s * 2.95, y - lean, -Z - 0.6), (s * 2.95, y + lean, Z + 0.6), 0.95, 0.42, (0, 1, 0))
            for sz in (1, -1):
                j.band("Hardware", y + lean * sz, s * X, sz * Z, 1.1, 0.75, 8)
                j.stud((s * 3.15, y + lean * sz, sz * Z), (s, 0, 0), q=k)
            j.drum("Hardware", (s * 2.9, y, 0), (s * 3.45, y, 0), [(0, 0.65), (0.7, 0.65), (1, 0.45)], 8)
    for s, ch in ((1, "Secondary"), (-1, "Primary")):
        j.torn(p, ch, j.side(s * 2.65, 4.6, s * Z, s), 2.8, 1.8, t=0.4, studs=2)

    # ---------------- cables from the wedge to the pipes
    for s in (1, -1):
        j.hose([(s * 0.8, -7.0, s * 4.6), (s * 1.0, -4.0, s * 4.6), (s * 1.4, -0.5, s * 4.45), (s * 1.6, 2.0, s * 3.7), (s * 1.65, 3.6, s * 2.7)], 0.45)
    return j.done()
