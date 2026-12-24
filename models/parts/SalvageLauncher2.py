"""Coil Drum: a salvaged bazooka with an orange cooling coil round its barrel, over an open drum that shows six grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, donor, ratchet, strap
from parts.SalvageLauncher import MESHES, PAINTS, E, Gun  # noqa: F401

GRADE = "Salvage"
MUZZLE = (0, 13.9, 2.0)
PLAIN = 9000


def build():
    g = Gun("SalvageLauncher2", 2.0)
    p, z = g.p, g.z
    dz = -3.35  # the axle of the drum

    # ---- the barrel: a dark tube with a deep bore
    g.ring("Hardware", [(-3.0, 2.3), (-3.0, 3.0), (13.9, 3.0), (13.9, 2.72), (4.0, 2.45)], 14)
    g.lathe("Hardware", [(3.9, 2.5), (4.3, 2.5)], 14)

    # ---- the mouth, off a sea green machine
    g.ring("Accent", [(10.9, 3.0), (10.9, 3.9), (11.4, 4.5), (13.45, 4.5), (13.85, 4.1), (13.85, 3.0)], 14)
    g.ring("Ivory", [(13.55, 2.98), (13.55, 3.4), (14.0, 3.3), (14.0, 2.98)], 14)
    for i in range(8):
        g.bolt(g.at(45 * i + 22.5, 13.84, 3.75), (0, 1, 0), 0.31)
    g.hoop("Primary", 12.0, 12.6, 4.62, 4.0, 0.12, 14)
    for a in (45, 135, 225, 315):
        g.plate(g.face_at(a, 12.3, 4.5), 1.7, 2.1, 0.3, False)
    g.flange(9.6, 10.9, 4.25, 2.9)

    # ---- the cooling coil: one thick orange pipe wound round the barrel, held by two bolted steel combs
    coil(p, "Primary", (0, 1.5, z), (0, 9.3, z), 3.5, 6.5, 0.46, 6, 11)
    for a in (90, 270):
        f = g.face_at(a, 5.4, 3.92)
        g.slab("Ivory", f, 1.0, 8.4, 0.3, 0.2)
        for u in (-3.3, -1.1, 1.1, 3.3):
            g.bolt(f @ V(0, u, 0.3), E(a), 0.34)
    for s in (1, -1):
        g.hose([g.at(90 - s * 55, 9.0, 3.5), g.at(90 - s * 55, 9.6, 4.3), g.at(90 - s * 40, 10.9, 4.0)], 0.4, 9)
        # the steel nut covers the end of the hose, so the two don't lie in one plane
        end = g.at(90 - s * 40, 10.9, 4.0)
        d = (end - g.at(90 - s * 55, 9.6, 4.3)).normalized()
        spun(p, "Ivory", end - d * 0.1, end + d * 0.09, [(0, 0.6), (1, 0.6)], 6)
    g.flange(0.2, 1.6, 4.2, 2.9, turn=0.6)
    g.hoop("Primary", -1.75, -0.5, 3.5, 2.8, 0.2, 14)
    for a in (45, 90, 135):
        g.bolt(g.at(a, -1.1, 3.48), E(a), 0.34)

    # ---- the saddle that carries the bearings
    p.slab("Hardware", frame((0, -0.2, -1.6), (1, 0, 0), (0, 1, 0)), box(-4.3, -2.0, 4.3, 2.0, 0.5), 3.8, 0.2)
    g.bearing(4.2, cap="Primary")
    for s in (1, -1):
        g.plate(frame((s * 3.55, -0.2, 2.2), (1, 0, 0), (0, 1, 0)), 1.3, 3.6, 0.35, False)
        for y in (-1.5, 1.1):
            g.bolt((s * 3.6, y, 2.55), (0, 0, 1), 0.3)
    g.plate(frame((0, -0.2, -1.6), (1, 0, 0), (0, -1, 0)), 6.0, 3.2, 0.35)

    # ---- the housing: dark machinery in sea green plates, with a white hood on top
    core = [(2.3, 3.5), (3.5, 2.3), (3.5, -2.2), (2.3, -3.5), (-2.3, -3.5), (-3.5, -2.2), (-3.5, 2.3), (-2.3, 3.5)]
    p.loft("Hardware", FLAT, [[(x * k, y, z + h * k) for x, h in core] for y, k in ((-12.6, 0.9), (-12.0, 1.0), (-2.4, 1.0), (-1.9, 0.9))])
    for s in (1, -1):
        f = face((s * 3.45, -7.2, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        donor(p, "Accent", f, [(-5.0, -2.0), (-4.2, -2.6), (4.2, -2.6), (5.0, -1.8), (5.0, 2.0), (4.0, 2.6), (-5.0, 2.6)], 0.55)
        g.slab("Secondary", f @ Matrix.Translation((-2.2, 0, 0.45)), 3.6, 3.4, 0.3, 0.5)
        g.stencil(f @ Matrix.Translation((-2.2, 0, 0)), "63", 2.3, "Hardware", 0.75)
        g.louvres(f @ Matrix.Translation((1.5, 0, 0.55)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3.6, 4, 0.8)
        g.plate(f @ Matrix.Translation((4.1, 0, 0.4)), 1.3, 4.2, 0.32, False)
        for v in (-1.6, 1.6):
            g.bolt(f @ V(4.1, v, 0.72), (s, 0, 0), 0.3)
        # the sloped shoulders
        n = V(s * 0.7, 0, 0.72).normalized()
        fs = face((s * 2.9, -7.4, z + 2.9), (0, 1, 0), n.cross(V(0, 1, 0)), n)
        donor(p, "Secondary", fs, box(-4.4, -0.8, 4.4, 0.8, 0.35), 0.4)
        for u in (-3.6, 0.0, 3.6):
            g.bolt(fs @ V(u, 0, 0.38), n, 0.3)
    top = frame((0, -7.4, z + 3.45), (1, 0, 0), (0, 1, 0))
    donor(p, "Accent", top, box(-1.9, -4.6, 1.9, 4.6, 0.7), 0.55, 5, 2.8, 1.5)
    g.plate(top @ Matrix.Translation((0, 4.0, 0.5)), 3.0, 1.3, 0.35, False)
    strap(p, [(x, -3.4, z + h) for x, h in ((-4.25, -2.4), (-4.25, 2.3), (-2.8, 4.55), (2.8, 4.55), (4.25, 2.3), (4.25, -2.4), (2.6, -3.9), (-2.6, -3.9))], (0, 1, 0), 0.85, 0.22)
    ratchet(p, (4.35, -3.4, z + 0.3), (0, 0, 1), (1, 0, 0), 0.85)

    # ---- the breech at the back
    g.flange(-13.1, -12.0, 3.6, 1.8)
    g.lathe("Primary", [(-13.6, 2.2), (-13.2, 2.6), (-12.9, 2.6)], 14)
    g.lathe("Hardware", [(-13.9, 1.0), (-13.75, 1.6), (-13.5, 1.6)], 12)
    g.ring("Ivory", [(-14.0, 0.5), (-14.0, 1.05), (-13.85, 1.05), (-13.85, 0.5)], 12)

    # ---- the drum: two white discs, a dark axle and six fat grenades in the open
    for y0, y1, out in ((-13.0, -11.5, -1), (-5.4, -3.9, 1)):
        g.ring("Accent", [(y0, 1.0), (y0, 3.3), (y0 + 0.35, 3.65), (y1 - 0.35, 3.65), (y1, 3.3), (y1, 1.0)], 14, 0, dz)
        g.hoop("Secondary", y0 + 0.45, y1 - 0.45, 3.75, 3.4, 0.1, 14, 0, dz)
        face_y = y1 if out > 0 else y0
        g.lathe("Hardware", [(face_y - 0.25, 1.9), (face_y + 0.25, 1.9)], 12, 0, dz)
        g.lathe("Primary", [(face_y - 0.45, 0.8), (face_y + 0.45, 0.8)], 8, 0, dz)
        for i in range(6):
            a = 60 * i + 30
            g.bolt(g.at(a, face_y, 2.7, 0, dz), (0, out, 0), 0.34)
    g.lathe("Hardware", [(-11.6, 1.35), (-5.3, 1.35)], 10, 0, dz)
    for i in range(6):
        a = math.radians(60 * i)
        x, h = math.cos(a) * 2.45, dz + math.sin(a) * 2.45
        g.grenade((x, -11.6, h), (x, -5.6, h), 1.12, "Secondary", "Primary", "Hardware")
    strap(p, [g.at(30 * i, -10.2, 3.62, 0, dz) for i in range(12)], (0, 1, 0), 0.75, 0.22)
    ratchet(p, g.at(-28, -10.2, 3.72, 0, dz), E(62), E(-28), 0.8)
    # hangers: a steel plate from each disc up into the housing, and struts forward to the barrel
    for s in (1, -1):
        for y in (-12.25, -4.65):
            f = face((s * 2.75, y, -1.2), (0, 1, 0), (0, 0, 1), (s, 0, 0))
            g.plate(f, 1.4, 3.0, 0.45, False)
            g.bolt(f @ V(0, 0.8, 0.45), (s, 0, 0), 0.34)
            g.bolt(f @ V(0, -0.8, 0.45), (s, 0, 0), 0.34)
        g.brace((s * 2.6, -4.2, -3.6), (s * 2.6, 0.7, -1.3), (1, 0, 0))
        g.hose([(s * 1.4, -3.9, -4.6), (s * 1.7, -2.0, -4.3), (s * 1.6, -0.2, -2.6), (s * 1.3, 0.9, -1.0)], 0.4, 2.2)
    return g.b
