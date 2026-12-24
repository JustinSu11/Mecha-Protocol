"""Powder Keg: a siege grenade launcher whose tube is a barrel of thick iron staves in heavy riveted hoops, fed by a ring of six fat grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, V  # noqa: F401

GRADE = "Siege"
MUZZLE = (0, 13.9, 0)
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9500


# ---- pieces that the Siege launchers share: clean low shapes, which the game keeps as they are


def E(deg):
    """The way out from the bore at an angle: 0 is +x, 90 is up."""
    a = math.radians(deg)
    return V(math.cos(a), 0, math.sin(a))


def rivet(k, at, out, r=0.36, ch="Accent"):
    """The huge domed rivet of the grade, with few triangles."""
    at, n = Vector(at), Vector(out).normalized()
    k.turned(ch, at - n * 0.08, at + n * r * 0.95, [(0, r), (1, r * 0.55)], 6)


def ring(k, ch, y0, y1, ro, ri, sides=12, c=0.18, turn=None, z=0.0):
    """A thick ring around the bore with cut outer edges. Its flats look up, down and to the sides."""
    turn = math.pi / sides if turn is None else turn
    pts = [(y0, ro - c), (y0 + c, ro), (y1 - c, ro), (y1, ro - c), (y1, ri), (y0, ri)]
    loops = [[(math.cos(turn + TAU * i / sides) * r, y, z + math.sin(turn + TAU * i / sides) * r) for i in range(sides)] for y, r in pts]
    k.loft(ch, FLAT, loops + loops[:1], False)


def rod(k, ch, a, b, prof, sides=10):
    k.turned(ch, a, b, prof, sides)


def pin(k, ch, a, b, r, sides=10, c=0.14):
    """A short round piece with cut ends."""
    L = (Vector(b) - Vector(a)).length
    k.turned(ch, a, b, [(0, r - c), (c / L, r), (1 - c / L, r), (1, r - c)], sides)


def plate(k, ch, at, right, up, out, outline, depth, c=0.12):
    k.slab(ch, face(at, right, up, out), outline, depth, c)


def oct_(w, h, c):
    return box(-w, -h, w, h, c)


def bearing(k, r=2.4, inner=4.0):
    """The round black bearing in the middle of both sides, which the mech holds."""
    for s in (-1, 1):
        rod(
            k,
            "Hardware",
            (s * inner, 0, 0),
            (s * 6.7, 0, 0),
            [(0, r), (0.35, r), (0.42, r * 0.84), (0.66, r * 0.84), (0.72, r), (0.93, r), (1, r * 0.9)],
            16,
        )
        rod(k, "Detail", (s * 6.6, 0, 0), (s * 6.85, 0, 0), [(0, r * 0.66), (1, r * 0.58)], 14)
        rod(k, "Accent", (s * 6.78, 0, 0), (s * 7.0, 0, 0), [(0, r * 0.3), (1, r * 0.28)], 6)
        for i in range(6):
            t = TAU * i / 6 + TAU / 12
            rivet(k, (s * 6.7, math.cos(t) * r * 0.8, math.sin(t) * r * 0.8), (s, 0, 0), 0.25, "Detail")


def grenade(k, base, d, R, L, band="Accent", nose="Secondary"):
    """A fat grenade: a dark case, a steel shell with an oxblood driving band and a blunt iron nose."""
    base, d = Vector(base), Vector(d).normalized()

    def at(t):
        return base + d * (L * t)

    rod(k, "Hardware", at(0), at(0.12), [(0, R * 0.86), (1, R)], 10)
    rod(k, "Detail", at(0.1), at(0.6), [(0, R * 0.93), (1, R * 0.93)], 10)
    rod(k, band, at(0.4), at(0.52), [(0, R * 1.02), (1, R * 1.02)], 10)
    rod(k, nose, at(0.57), at(1.0), [(0, R), (0.2, R * 0.97), (0.65, R * 0.66), (1, R * 0.16)], 10)


def ram(k, a, b, r=0.55):
    """A short shock absorber: fat sleeve, bright rod, collars and an eye at each end."""
    a, b = Vector(a), Vector(b)
    d = b - a
    pin(k, "Primary", a + d * 0.04, a + d * 0.55, r, 8)
    rod(k, "Accent", a + d * 0.42, a + d * 0.52, [(0, r * 1.16), (1, r * 1.16)], 8)
    rod(k, "Detail", a + d * 0.5, a + d * 0.97, [(0, r * 0.55), (1, r * 0.55)], 6)
    for e in (a, b):
        s = d.normalized().orthogonal().normalized()
        rod(k, "Hardware", e - s * r, e + s * r, [(0, r * 0.8), (1, r * 0.8)], 6)


def rib(k, ch, y0, y1, r0, deg, h0, h1, w=0.7):
    """A buttress rib on the tube: from y0 to y1, rising from its foot at r0 by h0 and h1."""
    n = E(deg)
    f = face(n * r0 + V(0, 0, 0), Y, n.cross(Vector(Y)), n.cross(Vector(Y)))
    u = (f.to_3x3() @ V(0, 1, 0)).normalized()
    sg = 1 if u.dot(n) > 0 else -1
    pts = [(y0, 0), (y1, 0), (y1, h1), (y0, h0)]
    if sg < 0:
        pts = [(x, -y) for x, y in pts][::-1]
    elif (y1 - y0) < 0:
        pts = pts[::-1]
    f.translation = f.translation - (f.to_3x3() @ V(0, 0, 1)) * w / 2
    k.slab(ch, f, pts, w, 0.12)


def scar(k, at, right, up, out, length=1.2, turn=0.6):
    f = face(at, right, up, out) @ Matrix.Rotation(turn, 4, "Z")
    k.slab("Detail", f, [(-length / 2, 0), (0, -0.14), (length / 2, 0.02), (0, 0.14)], 0.07, 0.01)


# ---- the Powder Keg


def R(y):
    """The bulge of the keg."""
    return 5.15 - 1.25 * ((y - 0.6) / 7.6) ** 2


def build():
    b = Remake("SiegeLauncher", (14, 28, 14), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)

    # ---- the keg: a dark core, twelve thick staves with a gap between each two
    ys = [-6.8, -4.0, -1.5, 0.6, 2.8, 5.4, 8.3]
    loops = [[(math.cos(TAU * i / 12 + TAU / 24) * (R(y) - 0.5), y, math.sin(TAU * i / 12 + TAU / 24) * (R(y) - 0.5)) for i in range(12)] for y in ys]
    k.loft("Hardware", FLAT, loops)
    for i in range(12):
        a = 30 * i
        rings = []
        for y in ys:
            r = R(y)
            pts = [(-12.6, r - 0.62), (12.6, r - 0.62), (12.6, r - 0.14), (10.8, r + 0.02), (-10.8, r + 0.02), (-12.6, r - 0.14)]
            rings.append([tuple(E(a + da) * rr + V(0, y, 0)) for da, rr in pts])
        k.loft("Secondary" if i % 2 == 0 else "Primary", FLAT, rings)

    # ---- four thick hoops with a huge rivet on every other stave, oxblood bands beside the end ones
    for y, w, ch in ((-6.3, 1.3, "Primary"), (-3.25, 0.95, "Secondary"), (4.1, 0.95, "Secondary"), (7.5, 1.3, "Primary")):
        r = R(y) + 0.42
        ring(k, ch, y - w / 2, y + w / 2, r, r - 0.75, 12, 0.22)
        for i in range(12):
            a = 30 * i
            if (abs(y) > 5 and i % 2 == 0) or (abs(y) < 5 and i % 4 == 1):
                rivet(k, E(a) * (r * math.cos(math.pi / 12) - 0.04) + V(0, y, 0), E(a), 0.4 if abs(y) > 5 else 0.34)
    for y in (-5.45, 6.65):
        ring(k, "Accent", y - 0.16, y + 0.16, R(y) + 0.22, R(y) - 0.2, 12, 0.06)
    # keyed blocks lock the end hoops to the staves
    for y, s in ((-4.95, 1), (6.05, -1)):
        for a in (30, 150, 210, 330):
            n = E(a)
            plate(k, "Primary" if a % 60 else "Secondary", n * (R(y) - 0.12) + V(0, y, 0), Y, n.cross(Vector(Y)), n,
                  [(-0.8, -0.75), (-0.25, -0.45), (0.25, -0.45), (0.8, -0.75), (0.8, 0.75), (0.25, 0.45), (-0.25, 0.45), (-0.8, 0.75)], 0.55)
            rivet(k, n * (R(y) + 0.43) + V(0, y, 0), n, 0.28, "Detail")
    # second layer of armor over the belly, stepped, above, below and on the four shoulders
    for a in (90, 270):
        n = E(a)
        t = n.cross(Vector(Y))
        at = n * (R(0.6) - 0.14) + V(0, 0.45, 0)
        plate(k, "Primary", at, Y, t, n, oct_(2.9, 1.45, 0.5), 0.5, 0.16)
        plate(k, "Secondary", at + n * 0.48, Y, t, n, oct_(2.0, 0.85, 0.35), 0.45, 0.14)
        for u in (-2.4, 2.4):
            rivet(k, at + n * 0.48 + V(0, u, 0), n, 0.36)
        for u in (-1.1, 1.1):
            rivet(k, at + n * 0.9 + V(0, u, 0), n, 0.3, "Detail")
    for a in (30, 150, 210, 330):
        n = E(a)
        t = n.cross(Vector(Y))
        at = n * (R(0.6) - 0.12) + V(0, 0.45, 0)
        # a filler hatch with its latch bar
        plate(k, "Secondary" if a in (30, 210) else "Primary", at, Y, t, n, oct_(1.3, 0.95, 0.35), 0.36)
        pin(k, "Hardware", at + n * 0.45 + V(0, -0.8, 0), at + n * 0.45 + V(0, 0.8, 0), 0.22, 8, 0.06)
        for u in (-0.85, 0.85):
            rivet(k, at + n * 0.34 + V(0, u, 0), n, 0.3)
        scar(k, n * (R(-1.6) + 0.0) + V(0, -1.75, 0), Y, t, n, 1.1, 0.7)

    # ---- the neck: dark, with buttress ribs to the mouth and four shock absorbers
    ring(k, "Hardware", 8.1, 10.8, 3.95, 3.4, 12, 0.1)
    ring(k, "Detail", 8.9, 9.25, 4.15, 3.8, 12, 0.08)
    for a in (0, 90, 180, 270):
        rib(k, "Secondary", 8.0, 10.6, 3.7, a, 0.75, 1.75, 0.85)
    for a in (45, 135, 225, 315):
        ram(k, E(a) * 4.55 + V(0, 8.2, 0), E(a) * 4.55 + V(0, 10.6, 0), 0.6)

    # ---- the mouth: as wide as the keg, three stepped layers, deep dark bore
    ring(k, "Primary", 10.4, 11.3, 5.4, 3.5, 12, 0.2)
    ring(k, "Hardware", 11.25, 11.6, 4.9, 3.5, 12, 0.05)
    ring(k, "Secondary", 11.55, 13.25, 5.8, 3.5, 12, 0.34)
    ring(k, "Primary", 13.2, 13.85, 5.0, 3.55, 12, 0.2)
    ring(k, "Accent", 13.7, 14.0, 4.05, 3.45, 12, 0.07)
    ring(k, "Hardware", 6.0, 13.75, 3.52, 3.3, 14, 0.04)
    rod(k, "Hardware", (0, 5.8, 0), (0, 6.3, 0), [(0, 3.4), (1, 3.4)], 14)
    rod(k, "Detail", (0, 6.3, 0), (0, 7.6, 0), [(0, 1.7), (0.5, 1.45), (1, 0.6)], 12)
    for i in range(8):
        a = 45 * i + 22.5
        rivet(k, E(a) * 4.52 + V(0, 13.82, 0), (0, 1, 0), 0.34)
    for i in range(12):
        a = 30 * i
        n = E(a)
        d = 5.8 * math.cos(math.pi / 12)
        if i % 3 == 0:
            t = n.cross(Vector(Y))
            plate(k, "Primary", n * (d - 0.1) + V(0, 12.4, 0), Y, t, n,
                  [(-1.0, -0.8), (-0.35, -0.5), (0.35, -0.5), (1.0, -0.8), (1.0, 0.8), (0.35, 0.5), (-0.35, 0.5), (-1.0, 0.8)], 0.5)
            rivet(k, n * (d + 0.38) + V(0, 12.4, 0), n, 0.34)
        elif i % 3 == 2:
            rivet(k, n * (d - 0.02) + V(0, 12.4, 0), n, 0.42)

    # ---- the sides: a stepped saddle plate and the bearing
    for s in (-1, 1):
        n = V(s, 0, 0)
        plate(k, "Primary", (s * 4.3, 0, 0), Y, Z, n, oct_(2.75, 2.75, 1.1), 1.0, 0.2)
        for y in (-2.25, 2.25):
            for z in (-2.25, 2.25):
                rivet(k, (s * 5.27, y * 0.93, z * 0.93), n, 0.34)
    bearing(k, 2.3, 5.0)

    # ---- the head of the keg at the back
    ring(k, "Primary", -7.65, -6.7, 4.5, 1.6, 12, 0.22)
    ring(k, "Secondary", -8.15, -7.6, 3.6, 1.6, 12, 0.18)
    for i in range(6):
        a = 60 * i
        rivet(k, E(a) * 2.85 + V(0, -8.1, 0), (0, -1, 0), 0.34)

    # ---- the feed: six fat grenades in a ring around a dark spindle
    rod(k, "Hardware", (0, -13.3, 0), (0, -7.6, 0), [(0, 1.7), (1, 1.7)], 12)
    ring(k, "Detail", -10.4, -9.95, 2.25, 1.6, 12, 0.1)
    for i in range(6):
        a = 60 * i + 90
        e = E(a)
        c = e * 4.45
        grenade(k, c + V(0, -13.7, 0), (0, 1, 0), 1.38, 5.45)
        rod(k, "Accent", c + V(0, -13.95, 0), c + V(0, -13.65, 0), [(0, 0.45), (1, 0.55)], 8)
        t = e.cross(Vector(Y))
        # arms front and back hold each grenade, a clamp goes around it
        for y, dep, ch in ((-8.5, 0.7, "Secondary"),):
            plate(k, ch, c * 0.5 + V(0, y, 0), t, e, (0, 1, 0), [(-0.9, -1.1), (0.9, -1.1), (1.05, 1.9), (0.55, 2.55), (-0.55, 2.55), (-1.05, 1.9)], dep, 0.14)
        ring_c = [(c + V(math.cos(TAU * j / 14) * r, y, math.sin(TAU * j / 14) * r)) for y, r in ((-12.45, 1.3), (-12.45, 1.58), (-11.9, 1.58), (-11.9, 1.3)) for j in range(14)]
        loops = [[tuple(p) for p in ring_c[j * 14 : j * 14 + 14]] for j in range(4)]
        k.loft("Primary", FLAT, loops + loops[:1], False)
        plate(k, "Primary", e * 1.6 + V(0, -12.17, 0), t, Y, e, oct_(0.45, 0.3, 0.1), 1.5, 0.08)
    ring(k, "Secondary", -13.85, -13.3, 2.5, 0.9, 12, 0.18)
    pin(k, "Accent", (0, -14.0, 0), (0, -13.6, 0), 1.0, 8)
    for i in range(6):
        rivet(k, E(60 * i + 30) * 1.85 + V(0, -13.83, 0), (0, -1, 0), 0.3, "Detail")
    return b
