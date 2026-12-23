"""Drone of grade 4, Riot: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -2.9)
MESHES = {"Hardware.Fan": [("fan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Tier 4 Riot drone: a caged rotor, black body with hinged shield plates, a gun behind a ram bar, striped tube skids
    b = Remake("RiotDrone", (12, 12, 12), COL, MESHES)
    p = b.main
    E = lambda a, z=0: V3(math.cos(a), math.sin(a), 0) + V3(0, 0, z)

    def box3(ch, s, y0, y1, z0, z1, c=0.4, q=None):
        o = [(-s + c, z0), (s - c, z0), (s, z0 + c), (s, z1 - c), (s - c, z1), (-s + c, z1), (-s, z1 - c), (-s, z0 + c)]
        (q or p).loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    # ---- guard ring: two black tubes, striped sleeves, steel posts, a few bars over the top
    RR, Z0, Z1 = 5.55, 2.7, 4.45
    for z, r in ((Z0, 0.36), (Z1, 0.34)):
        pipe(p, "Hardware", [E(TAU * i / 32) * RR + V3(0, 0, z) for i in range(33)], r, 10, 1)
    for k in range(8):
        a = TAU * k / 8
        for i in range(3):
            a0 = a - 0.2 + i * 0.133
            spun(
                p,
                "Accent" if i % 2 == 0 else "Primary",
                E(a0) * RR + V3(0, 0, Z0),
                E(a0 + 0.14) * RR + V3(0, 0, Z0),
                [(0, 0.4), (0.1, 0.45), (0.9, 0.45), (1, 0.4)],
                10,
            )
        b0 = a + TAU / 16
        pipe(p, "Detail", [E(b0) * RR + V3(0, 0, Z0), E(b0) * RR + V3(0, 0, Z1)], 0.22, 8, 1)
        clampblock(p, E(a) * RR + V3(0, 0, Z1), (-math.sin(a), math.cos(a), 0), 0.3)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        pipe(p, "Hardware", [E(a) * RR + V3(0, 0, Z1), E(a) * 4.2 + V3(0, 0, 5.15), V3(0, 0, 5.3)], 0.2, 8, 1)
    spun(p, "Accent", (0, 0, 5.0), (0, 0, 5.65), [(0, 0.6), (0.5, 0.75), (1, 0.4)], 14)
    # struts from the body up to the ring
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        s = E(a)
        pipe(p, "Hardware", [V3(s.x * 1.9, s.y * 2.4, 1.3), E(a) * 3.6 + V3(0, 0, 2.3), E(a) * RR + V3(0, 0, Z0)], 0.34, 8, 1)
        clampblock(p, E(a) * 3.6 + V3(0, 0, 2.3), E(a) + V3(0, 0, 0.3), 0.34)
    # ---- motor on top of the body
    spun(p, "Detail", (0, 0, 1.5), (0, 0, 3.35), [(0, 1.5), (0.12, 1.7), (0.3, 1.3), (0.8, 1.2), (1, 0.5)], 20)
    for z in (2.25, 2.55, 2.85):
        spun(p, "Hardware", (0, 0, z), (0, 0, z + 0.16), [(0, 1.35), (0.3, 1.55), (0.7, 1.55), (1, 1.35)], 20)
    # ---- body: black hull, white belt, warning edges, white roof plate
    box3("Primary", 2.1, -3.4, 2.9, -1.9, 1.55, 0.7)
    box3("Hardware", 2.3, -2.9, -2.4, -2.1, 1.75, 0.7)
    box3("Hardware", 2.3, 2.0, 2.5, -2.1, 1.75, 0.7)
    p.slab("Secondary", face((0, -0.3, 1.55), Y, X, Z), box(-2.6, -1.55, 2.6, 1.55, 0.5), 0.3, 0.08)
    for s in (-1, 1):
        shield(p, face((s * 2.28, -0.25, 0.05), (0, s, 0), Z, (s, 0, 0)), 5.0, 2.9, "Secondary", "Primary", 0.34, True, True)
        cage(p, face((s * 2.68, -0.25, 0.35), (0, s, 0), Z, (s, 0, 0)), 2.6, 1.5, 0.3, 0.6, 0.08, 0.15)
        edge(p, face((s * 2.0, -0.25, -1.95), (0, s, 0), (s * 0.5, 0, 0.87), (s * 0.87, 0, -0.5)), 5.4, 0.65)
    # nose plate with a camera lens
    shield(p, face((0, 2.95, 0.25), (-1, 0, 0), Z, Y), 3.6, 2.5, "Secondary", "Primary", 0.35, False, True)
    spun(p, "Detail", (0, 3.2, 0.45), (0, 4.1, 0.45), [(0, 0.9), (0.6, 0.95), (1, 0.85)], 20)
    spun(p, "Hardware", (0, 4.0, 0.45), (0, 4.22, 0.45), [(0, 0.68), (0.6, 0.6), (1, 0.2)], 20)
    # rear battery block behind mesh
    box3("Hardware", 1.6, -4.5, -3.3, -1.5, 1.0, 0.35)
    for z in (-0.9, -0.2, 0.5):
        box3("Detail", 1.72, -4.3, -3.6, z - 0.16, z + 0.16, 0.1)
    cage(p, face((0, -4.5, -0.25), X, Z, (0, -1, 0)), 3.0, 2.1, 0.45, 0.6, 0.09, 0.17)
    # belly
    box3("Hardware", 1.5, -2.2, 1.8, -2.5, -1.8, 0.25)
    for y in (-1.5, -0.7, 0.1):
        box3("Detail", 1.6, y, y + 0.35, -2.62, -2.3, 0.08)
    # ---- short gun under the nose
    box3("Primary", 0.95, 0.4, 2.9, -3.55, -2.2, 0.3)
    box3("Secondary", 1.05, 1.0, 1.9, -3.65, -2.3, 0.3)
    spun(p, "Hardware", (0, 2.8, -2.9), (0, 5.5, -2.9), [(0, 0.66), (1, 0.6)], 16)
    for y in (3.2, 3.75, 4.3):
        spun(p, "Detail", (0, y, -2.9), (0, y + 0.25, -2.9), [(0, 0.6), (0.3, 0.75), (0.7, 0.75), (1, 0.6)], 16)
    spun(p, "Detail", (0, 5.15, -2.9), (0, 5.95, -2.9), [(0, 0.6), (0.2, 0.78), (0.85, 0.78), (1, 0.62), (0.99, 0.36), (0.7, 0.34)], 16)
    for x in (-1.05, 1.05):
        spun(p, "Accent", (x, 0.7, -2.9), (x, 2.2, -2.9), [(0, 0.45), (0.15, 0.55), (0.85, 0.55), (1, 0.45)], 14)
    # ram bar round the gun
    rambar(p, [(-1.9, 2.3, -1.8), (-1.9, 3.8, -2.4), (-1.6, 3.9, -4.0), (1.6, 3.9, -4.0), (1.9, 3.8, -2.4), (1.9, 2.3, -1.8)], 0.28, (2,))
    # ---- two landing skids
    for s in (-1, 1):
        x = s * 3.3
        rambar(p, [(x, -5.5, -4.6), (x, -4.2, -5.35), (x, 4.2, -5.35), (x, 5.5, -4.6)], 0.38, (0, 2))
        for y in (-2.4, 2.0):
            pipe(p, "Hardware", [(s * 1.6, y, -1.6), (s * 2.8, y, -3.2), (x, y, -5.4)], 0.34, 8, 1)
            clampblock(p, (x, y, -5.35), (0, 1, 0), 0.38)
            clampblock(p, (s * 2.8, y, -3.2), (s * 0.5, 0, -2.2), 0.3)
    pipe(p, "Detail", [(-2.8, -2.4, -3.2), (2.8, -2.4, -3.2)], 0.2, 8, 1)
    # ---- the rotor, its own node
    q = b.node("fan", (0, 0, 3.7))
    spun(q, "Detail", (0, 0, -0.4), (0, 0, 0.45), [(0, 0.7), (0.2, 1.0), (0.8, 1.0), (1, 0.6)], 20)
    spun(q, "Accent", (0, 0, 0.42), (0, 0, 0.85), [(0, 0.6), (0.5, 0.5), (1, 0.15)], 16)
    for i in range(4):
        a = TAU * i / 4
        e = V3(math.cos(a), math.sin(a), 0)
        t = V3(-e.y, e.x, 0)
        f = face((0, 0, 0), e, t * 0.97 + V3(0, 0, 0.24), t * -0.24 + V3(0, 0, 0.97))
        q.slab("Hardware", f, [(0.8, -0.5), (4.3, -1.15), (4.3, 0.85), (0.8, 0.45)], 0.2, 0.06)
        q.slab("Accent", f, [(4.25, -1.15), (4.98, -0.9), (4.98, 0.65), (4.25, 0.85)], 0.22, 0.06)
    chips(p, 16, 4, "Secondary", 0.35)
    look(b, **LOOK)
    return b
