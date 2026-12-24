"""Door Buster: a street-built break-open bazooka with a very wide short barrel on a big hinge, two latch arms over its
shoulders and a rack of three standing grenades on each flank of the breech.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V
from parts.StreetLauncher import MESHES, PAINTS, E, Gun

GRADE = "Street"
MUZZLE = (0, 13.9, 0.6)
PLAIN = 9500
Z = 0.6


def shell(g, x, y, z0, z1, r):
    """A short fat grenade that stands: bronze case, white body, chrome band and a round cobalt nose."""
    long = z1 - z0
    for ch, prof in (
        ("Accent", ((0, 0.9), (0.04, 1.0), (0.3, 1.0))),
        ("Secondary", ((0.3, 0.93), (0.56, 0.93))),
        ("Detail", ((0.56, 1.05), (0.64, 1.05))),
        ("Primary", ((0.64, 0.96), (0.82, 0.88), (0.93, 0.66), (1.0, 0.3))),
    ):
        g.k.loft(ch, FLAT, [[(x + math.cos(TAU * i / 10) * r * q, y + math.sin(TAU * i / 10) * r * q, z0 + long * t) for i in range(10)] for t, q in prof])


def side(k, ch, s, x, pts, th, bevel):
    """A plate on the flank at x that looks out to the side s, from (y, z) points: the same place on both sides."""
    q = [(s * y, z) for y, z in pts]  # face() turns its u axis round on the left side
    k.slab(ch, face((x, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0)), q if s > 0 else q[::-1], th, bevel)


def build():
    g = Gun("StreetLauncher2", Z)
    k = g.k

    # ---- the wide barrel: a thick dark tube, open and deep
    g.ring("Hardware", [(-4.4, 3.2), (-4.4, 4.05), (11.4, 4.05), (11.4, 3.85), (13.45, 3.85), (13.45, 3.4), (-1.0, 3.3), (-1.0, 3.2)], 16)
    g.lathe("Hardware", [(-4.4, 3.4), (-1.6, 3.4)], 12)
    g.ring("Detail", [(-1.6, 1.2), (-1.6, 2.1), (-1.0, 1.9), (-1.0, 1.4)], 12)

    # ---- its rear half: four cobalt covers, drilled on the flanks, louvred below, striped above
    S = [(-3.3, 4.0), (-2.9, 4.2), (4.0, 4.2), (4.4, 4.0)]
    for mid, half in ((90, 40), (270, 40), (0, 40), (180, 40)):
        g.skin("Primary", S, mid - half, mid + half, 0.32, 4)
        for d in (-half + 7,):
            g.bolt(g.at(mid + d, -2.4 if d < 0 else 3.4, 4.5), E(mid + d), 0.3)
    g.twin(S, 90, 0.3, 0.75, 0.4)
    g.louvres(g.face_at(270, 0.5, 4.45), 3.8, 5.2, 3)
    g.vband(-4.0, 4.25, 90, 16)
    g.vband(5.1, 4.2, 270, 16)

    # ---- the front half: cobalt again, with two white hoop stripes and chrome strakes
    F = [(5.9, 4.0), (6.2, 4.15), (10.9, 4.15), (11.2, 4.0)]
    g.ring("Primary", [(5.8, 3.9), (5.8, 4.3), (6.2, 4.45), (11.3, 4.45), (11.3, 3.9)], 16)
    for y in (7.2, 8.5):
        g.ring("Secondary", [(y, 4.3), (y, 4.62), (y + 0.75, 4.62), (y + 0.75, 4.3)], 16)
    for a in (45, 135, 225, 315):
        n = E(a)
        k.bent("Detail", [g.at(a, 6.0, 4.75), g.at(a, 11.2, 4.75)], [0.8] * 2, 0.34, V(-n.z, 0, n.x))
        for y in (6.5, 10.4):
            g.bolt(g.at(a, y, 4.95), n, 0.3, "Accent")
    for a in (0, 180):
        g.drilled(g.face_at(a, 10.15, 4.38), box(-1.5, -0.8, 1.5, 0.8, 0.35), [(0, 0)], 0.5, "Hardware", 0.3)

    # ---- the mouth: a very thick white ring with a chrome lip and a bronze seat
    g.ring("Accent", [(11.1, 4.2), (11.1, 4.85), (11.7, 4.95), (11.7, 4.2)], 16)
    g.ring("Secondary", [(11.6, 3.75), (11.6, 4.8), (12.0, 5.15), (13.5, 5.15), (13.75, 4.9), (13.75, 3.75)], 18)
    g.ring("Detail", [(13.65, 3.95), (13.65, 4.4), (13.95, 4.3), (13.95, 4.05)], 18)
    g.bolts(13.75, 4.72, range(20, 360, 40), 0.27, "Hardware", (0, 1, 0))
    for a in (45, 135, 225, 315):
        k.slab("Primary", g.face_at(a, 12.75, 5.0), box(-0.65, -0.65, 0.65, 0.65, 0.22), 0.34, 0.1)
        g.bolt(g.at(a, 12.75, 5.3), E(a), 0.3)

    # ---- the breech: a cobalt-capped dark block, lower than the barrel, so the grenades show above and below it
    def octo(w, lo, hi, c, y):
        return [(x, y, Z + z) for x, z in ((-w, lo + c), (-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c))]

    k.loft("Hardware", FLAT, [octo(3.2, -3.5, 3.0, 1.1, -12.2), octo(3.2, -3.5, 3.0, 1.1, -4.8)])
    k.loft("Detail", FLAT, [octo(3.55, -3.85, 3.35, 1.25, -5.7), octo(3.55, -3.85, 3.35, 1.25, -4.7)])
    k.loft("Primary", FLAT, [octo(2.5, -2.8, 2.3, 0.9, -13.7), octo(3.45, -3.75, 3.25, 1.2, -12.6), octo(3.45, -3.75, 3.25, 1.2, -11.6)])
    for a in (45, 135, 225, 315):
        g.bolt(g.at(a, -13.7, 2.5), (0, -1, 0), 0.3)
    g.lathe("Detail", [(-13.95, 1.2), (-13.75, 1.45), (-13.55, 1.45)], 14)
    g.lathe("Hardware", [(-14.0, 0.7), (-13.85, 0.75)], 10)
    for x in (-0.55, 0.55):  # twin stripe over the back cap
        k.slab("Secondary", frame((x, -12.1, Z + 3.22), (1, 0, 0), (0, 1, 0)), box(-0.3, -0.55, 0.3, 0.55, 0.08), 0.18, 0.04)
    g.louvres(face((0, -8.6, Z + 2.95), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 4.6, 5.6, 3)
    g.drilled(face((0, -8.6, Z - 3.45), (1, 0, 0), (0, 1, 0), (0, 0, -1)), box(-2.0, -2.7, 2.0, 2.7, 0.7), [(0, -1.3), (0, 1.3)], 0.65, "Primary", 0.45)

    # ---- the feed: three fat grenades stand in a rack on each flank
    for s in (1, -1):
        x = s * 5.1
        k.slab("Primary", frame((s * 4.3, -8.6, -3.3), (1, 0, 0), (0, 1, 0)), box(-2.0, -3.8, 2.0, 3.8, 0.45), 0.7, 0.15)
        for y in (-11.2, -8.6, -6.0):
            shell(g, x, y, -2.8, 5.2, 1.27)
        for z in (-0.5, 2.1):  # chrome rails round the rack, on posts out of the breech
            k.slab("Detail", face((s * 6.25, -8.6, z), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-3.75, -0.34, 3.75, 0.34, 0.12), 0.34, 0.08)
            for y in (-11.95, -5.25):
                k.slab("Hardware", frame((s * 4.75, y, z), (1, 0, 0), (0, 1, 0)), box(-1.7, -0.28, 1.45, 0.28, 0.06), 0.55, 0.08)
                g.bolt((s * 6.6, y + (0.15 if y < -8 else -0.15), z + 0.27), (s, 0, 0), 0.3, "Accent")

    # ---- the big hinge under the joint, in two cheek plates
    hy, hz = -3.6, -4.7
    spun(k, "Detail", (-3.4, hy, hz), (3.4, hy, hz), [(0, 1.35), (0.04, 1.55), (0.96, 1.55), (1, 1.35)], 14)
    for s in (1, -1):
        spun(k, "Hardware", (s * 1.0, hy, hz), (s * 2.0, hy, hz), ring(1.45, 1.85, 1.0, 0.15), 12)
        spun(k, "Primary", (s * 3.3, hy, hz), (s * 4.05, hy, hz), [(0, 1.9), (0.7, 1.9), (1, 1.55)], 14)
        spun(k, "Accent", (s * 4.0, hy, hz), (s * 4.45, hy, hz), [(0, 0.85), (0.7, 0.85), (1, 0.65)], 6)
        side(k, "Hardware", s, s * 2.4, [(hy - 2.8, -2.6), (hy - 0.8, hz - 0.6), (hy + 0.8, hz - 0.6), (hy + 3.2, -3.0), (hy + 2.2, -2.2), (hy - 2.2, -2.0)], 0.75, 0.12)

    # ---- two latch arms over the shoulders, from the breech to a pin on the barrel
    for s in (1, -1):
        side(k, "Detail", s, s * 2.9, [(-8.6, 3.9), (-4.0, 4.9), (2.6, 4.95), (3.9, 4.2), (4.6, 4.6), (4.4, 5.6), (3.0, 6.15), (-4.4, 6.1), (-8.8, 5.2)], 0.75, 0.15)
        for y, z in ((-7.8, 4.55), (-1.8, 5.5)):
            g.bolt((s * 3.65, y, z), (s, 0, 0), 0.36, "Accent")
        side(k, "Hardware", s, s * 2.8, box(3.2, 3.1, 4.6, 4.9, 0.25), 0.85, 0.1)  # the pin's lug on the barrel
        spun(k, "Accent", (s * 2.2, 3.9, 4.85), (s * 4.1, 3.9, 4.85), [(0, 0.4), (0.15, 0.55), (0.85, 0.55), (1, 0.4)], 8)
        k.slab("Primary", frame((s * 3.27, -1.7, 6.05), (0, 1, 0), (-1, 0, 0)), box(-2.4, -0.42, 2.4, 0.42, 0.16), 0.26, 0.06)
        side(k, "Hardware", s, s * 2.8, box(-8.6, 3.0, -7.2, 4.5, 0.3), 0.95, 0.12)

    # ---- two coil-over dampers under the barrel, from the hinge to the mouth ring
    for a in (232, 308):
        g.coilover(g.at(a, -3.0, 5.2), g.at(a, 9.6, 5.45), 0.72)
        k.bent("Hardware", [g.at(a, 9.9, 4.2), g.at(a, 9.9, 5.7)], [1.0, 0.8], 0.8, (0, 1, 0))
        k.bent("Hardware", [g.at(a, -3.4, 4.1), g.at(a, -3.4, 5.45)], [1.0, 0.8], 0.8, (0, 1, 0))

    # ---- two short side pipes with heat tint, low out of the breech
    for s in (1, -1):
        pts = [V(s * 2.6, -5.0, -3.0), V(s * 3.9, -6.6, -4.3), V(s * 4.0, -11.2, -4.4)]
        g.line(pts, 0.7, "Detail", 8, 3)
        g.tip((s * 4.0, -11.1, -4.4), (0, -1, 0), 2.6, 0.8)
        for y in (-7.6, -10.2):
            g.collar((s * 3.95, y, -4.35), (0, 1, 0), 0.94, 0.6, "Hardware")
            k.slab("Hardware", frame((s * 3.3, y, -3.9), (1, 0, 0), (0, 1, 0)), box(-0.8, -0.3, 0.8, 0.3, 0.06), 1.0, 0.08)

    g.bearing(4.5)
    return g.b
