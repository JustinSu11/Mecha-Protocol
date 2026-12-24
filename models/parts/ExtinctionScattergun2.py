"""Skystone: a double-barreled pump gun, two slim barrels side by side that break out of a block of floating stone with fire in its cracks.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionScattergun import V, barrel, bearing, close_wires, collar, deck, dots, flank, nodes, saddle, stud

GRADE = "Extinction"
MUZZLE = (0, 11.9, 1.0)
PAINTS = {
    "Primary": "#a39482",  # pale basalt, only the chips
    "Secondary": "#362d2b",  # dark basalt
    "Accent": "#b0773a",  # bronze
    "Gold": "#dfa848",
    "Hardware": "#17181c",
    "Detail": "#80868e",
    "Red": "#c23c14",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#f0660a"
PLAIN = 9000
Z0, WIDE, TUBE = 1.0, 1.18, -0.95


def rock(p, ch, base, out, along, outline, high, seed=0, top=0.62, tilt=0.0):
    """A broken boulder: `outline` in the plane along, out x along, rising `high` towards `out`: a wall, a hard cut shoulder and a flat
    tilted top, with more than the kit's crease angle between them, so nothing is shaded round. It returns a point maker for the top."""
    out, along = V(*out).normalized(), V(*along).normalized()
    side = out.cross(along)
    d = random.Random(seed)
    cu = sum(u for u, v in outline) / len(outline)
    cv = sum(v for u, v in outline) / len(outline)
    rough = [1 + d.uniform(-0.14, 0.1) for _ in outline]
    rings = []
    for t, k in ((0.0, 0.94), (0.55, 1.0), (1.0, top)):
        ring = []
        for (u, v), j in zip(outline, rough):
            u_, v_ = cu + (u - cu) * k * j, cv + (v - cv) * k * j
            ring.append(tuple(V(*base) + along * u_ + side * v_ + out * t * high * (1 + tilt * (u_ - cu))))
        rings.append(ring)
    p.loft(ch, FLAT, rings)

    def on_top(u, v, lift=0.0):
        return V(*base) + along * (cu + u) + side * (cv + v) + out * (high * (1 + tilt * u) + lift)

    return on_top, rings


def seam(p, pts, way, wide=0.24):
    """A crack with fire in it: a ribbon along the points that lie on a face, raised along `way`."""
    way = V(*way).normalized()
    pts = [V(*q) for q in pts]
    rings = []
    for i, q in enumerate(pts):
        d = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = way.cross(d).normalized() * wide * (1 - 0.7 * abs(2 * i / (len(pts) - 1) - 1))
        rings.append([tuple(q - side - way * 0.12), tuple(q + side - way * 0.12), tuple(q + side + way * 0.17), tuple(q - side + way * 0.17)])
    p.loft("Glow", FLAT, rings)


def flank_stones(p, small):
    """Three slabs of stone on each flank, broken apart: the fire shows in the jagged cracks between them."""
    rear = [(-9.9, -1.9), (-8.9, -2.55), (-6.7, -2.55), (-6.0, -1.4), (-6.9, -0.4), (-5.9, 0.7), (-6.6, 1.55), (-5.9, 3.0), (-8.6, 3.0), (-9.9, 2.0)]
    mid = [(-6.1, -2.55), (-2.6, -2.55), (-1.7, -1.2), (-2.6, -0.2), (-1.5, 1.0), (-2.1, 3.0), (-5.4, 3.0), (-6.1, 1.55), (-5.35, 0.7), (-6.35, -0.4), (-5.45, -1.4)]
    front = [(-2.0, -2.55), (0.2, -2.55), (1.05, -1.7), (1.05, 2.2), (0.3, 3.0), (-1.55, 3.0), (-0.95, 1.0), (-2.05, -0.2), (-1.15, -1.2)]
    for s in (1, -1):
        for shape, ch in ((rear, "Secondary"), (mid, "Secondary"), (front, "Secondary")):
            flank(p, ch, 1.66, s, shape, 0.62, 0.24)
        # Broken lumps on the slabs: dark ones, and a few small pale chips.
        for y, z, turn in ((-8.3, 1.9, 1), (-3.9, 2.15, 2), (-0.4, -1.75, 4)):
            rock(p, "Secondary", (s * 2.2, y, z), (s, 0, 0), (0, 1, 0.12), [(-1.1, -0.4), (-0.2, -0.72), (1.0, -0.45), (1.15, 0.3), (0.1, 0.72), (-0.9, 0.5)], 0.55, turn)
        for y, z, turn in ((-0.2, 1.95, 3), (-8.1, -1.8, 5)):
            rock(p, "Primary", (s * 2.2, y, z), (s, 0, 0), (0, 1, 0.3), [(-0.6, -0.25), (0.3, -0.45), (0.65, 0.15), (-0.2, 0.45)], 0.45, turn)
        # Side branches of the cracks, thin and slanted.
        for pts in ([(-9.3, 0.4), (-8.2, 0.55), (-7.4, 0.15), (-6.5, 0.05), (-6.45, 0.3), (-7.4, 0.45), (-8.2, 0.85), (-9.3, 0.62)],
                    [(-4.9, 0.9), (-4.1, 1.55), (-3.0, 1.35), (-2.2, 1.75), (-2.25, 1.95), (-3.05, 1.65), (-4.2, 1.85), (-5.1, 1.1)]):
            flank(p, "Glow", 2.2, s, pts, 0.14, 0.03)
        for y, z in ((-9.35, 2.0), (-6.9, 2.6), (-4.9, -2.1), (-3.0, -2.1), (0.45, 0.4)):
            small.bolt(frame((s * 2.28, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.17)


def crags(p, small):
    """Boulders that float over and under the core, each on a pillar of fire."""
    for q in (1, -1):
        z = 3.2 if q > 0 else -3.2
        for i, (y, long, high, ch) in enumerate(((-8.2, 1.5, 1.1, "Secondary"), (-4.8, 1.6, 1.3, "Primary"), (-1.35, 1.5, 1.15, "Secondary"))):
            if q < 0:
                high *= 0.72
            shape = [(-long, -0.7), (-long * 0.35, -1.65), (long * 0.7, -1.4), (long, -0.2), (long * 0.6, 1.5), (-long * 0.5, 1.6), (-long * 0.95, 0.7)]
            turn = -1 if i % 2 else 1  # which flank the small stone on top leaves free
            on_top, rings = rock(p, "Secondary", (0, y, z), (0, 0, q), (0, 1, 0), shape, high, 10 + i + q, 0.66, -0.2 if i == 1 else 0.2)
            free = q * turn  # v of the free flank: x = -q * v
            path = [on_top(-long * 0.42, free * 0.65, 0), on_top(-long * 0.1, free * 0.2, 0), on_top(long * 0.08, free * 0.55, 0), on_top(long * 0.4, free * 0.1, 0)]
            seam(p, path, (0, 0, q), 0.27)
            seam(p, [path[1], on_top(-long * 0.05, -free * 0.3, 0), on_top(-long * 0.36, -free * 0.6, 0)], (0, 0, q), 0.2)
            # Down the walls: from the shoulder of the stone to its foot, on both flanks.
            for side_ in (-1, 1):
                edges = [(j, (j + 1) % len(shape)) for j in range(len(shape))]
                j, k_ = max(edges, key=lambda e: side_ * (rings[1][e[0]][0] + rings[1][e[1]][0]))
                mix = lambda ring, t: V(*rings[ring][j]).lerp(V(*rings[ring][k_]), t)
                wall = (mix(1, 0.5) - mix(0, 0.5)).cross(mix(1, 1) - mix(1, 0))
                if wall.x * side_ < 0:
                    wall = -wall
                seam(p, [mix(2, 0.6), mix(1, 0.35), mix(1, 0.35).lerp(mix(0, 0.7), 0.5), mix(0, 0.55)], tuple(wall), 0.2)
            # A small pale chip of stone on top of each, off to one side.
            small_ = [(-0.55, -0.4), (0.2, -0.55), (0.65, 0.0), (0.25, 0.5), (-0.45, 0.35)]
            if i == 1:
                rock(p, "Primary", (turn * 0.75, y - 0.5, z + q * high * 0.75), (turn * q * 0.3, -0.25, q), (0, 1, 0), small_, 0.65, 20 + i, 0.3, 0.2)
            else:  # it stands on the tilted top of the stone, so the whole chip shows
                slope = high * 0.2
                rock(p, "Primary", tuple(on_top(0.4, -free * 0.5, -0.08)), (0, -slope, q), (0, 1, q * slope), small_, 0.45, 20 + i, 0.55, 0.1)
            p.turned("Glow", (0, y, z - q * 0.7), (0, y, z + q * 0.15), [(0, 0.95), (0.5, 0.5), (1, 0.75)], 6)
        # Bronze claws that reach up from the gun around the stones without touching them.
        for y in (-6.5, -3.05):
            for x in (-1.35, 1.35):
                p.horn("Accent", [(x * 0.9, y, z - q * 0.4), (x * 1.3, y, z + q * 0.45), (x * 0.8, y, z + q * 1.25)], [0.34, 0.26, 0.06], 4)
            p.turned("Detail", (-1.45, y, z - q * 0.15), (1.45, y, z - q * 0.15), [(0, 0.3), (1, 0.3)], 6)


def core(p):
    p.slab("Hardware", frame((0, 0, -2.45), X, Y), box(-1.5, -9.6, 1.5, 1.0, 0.35), 4.9, 0.2)
    for s in (1, -1):
        flank(p, "Glow", 1.45, s, [(-9.4, -2.0), (0.8, -2.0), (0.8, 2.4), (-9.4, 2.4)], 0.24, 0.05)
    for q in (1, -1):
        deck(p, "Glow", q * 2.4, q, -1.1, 1.1, -9.0, 0.5, 0.14, 0.2)
        deck(p, "Hardware", q * 2.5, q, -0.55, 0.55, -9.2, 0.7, 0.28, 0.15)
        for y in (-6.5, -3.05):
            deck(p, "Accent", q * 2.45, q, -1.6, 1.6, y - 0.35, y + 0.35, 0.45, 0.15)


def barrels(p, small):
    for x in (-WIDE, WIDE):
        barrel(p, x, Z0, 0.4, 0.98, sides=12)
        collar(p, "Glow", x, Z0, 9.75, 10.1, 1.06)
        for s_ in (1, -1):
            stud(p, (x, 10.6, Z0 + s_ * 1.1), (0, 0, s_), 0.2, "Detail")
    # Bands that tie the two barrels together.
    for y, deep in ((4.9, 0.7), (7.6, 0.6), (9.0, 0.6)):
        p.slab("Accent", face((0, y, Z0), X, Z, (0, -1, 0)), box(-2.35, -1.15, 2.35, 1.15, 0.85), deep, 0.14)
        for x in (-WIDE, 0, WIDE):
            stud(p, (x, y - deep / 2, Z0 + 1.14), (0, 0, 1), 0.24, "Gold")
        for s_ in (1, -1):
            stud(p, (s_ * 2.34, y - deep / 2, Z0), (s_, 0, 0), 0.25, "Detail")
    # The broken mouth of the stone block: jagged teeth of rock around the roots of the barrels.
    tooth = [(-0.5, -0.65), (0.6, -0.5), (0.75, 0.35), (-0.1, 0.7), (-0.7, 0.2)]
    for i, (x, z, long, ch) in enumerate((
        (-2.0, 2.4, 3.1, "Secondary"), (0.0, 2.65, 2.0, "Primary"), (2.0, 2.4, 2.6, "Secondary"), (2.4, 0.2, 2.0, "Secondary"),
        (-2.4, 0.2, 2.7, "Secondary"), (-1.95, -1.75, 2.2, "Primary"), (1.95, -1.75, 3.0, "Secondary"),
    )):
        rock(p, ch, (x, 0.5, z), (x * 0.07, 1, (z - Z0) * 0.07), (1, 0, 0), tooth, long * 0.85, 30 + i, 0.55, 0.25)
    collar(p, "Glow", -WIDE, Z0, 1.1, 1.6, 1.12)
    collar(p, "Glow", WIDE, Z0, 1.1, 1.6, 1.12)
    p.slab("Glow", face((0, 0.95, 0.2), X, Z, (0, -1, 0)), box(-2.0, -2.0, 2.0, 2.3, 0.9), 0.2, 0.05)
    p.slab("Hardware", face((0, 1.05, 0.2), X, Z, (0, -1, 0)), box(-1.6, -1.6, 1.6, 1.9, 0.7), 0.4, 0.1)


def pump(p, small):
    """The magazine tube under both barrels, with a pump faced in stone."""
    p.turned("Hardware", (0, 0.8, TUBE), (0, 10.4, TUBE), [(0, 0.74), (1, 0.74)], 10)
    collar(p, "Accent", 0, TUBE, 10.0, 10.8, 0.9)
    collar(p, "Gold", 0, TUBE, 10.75, 11.1, 0.5, 8)
    collar(p, "Detail", 0, TUBE, 8.0, 8.4, 0.9)
    p.slab("Accent", face((0, 8.65, 0.0), X, Z, (0, -1, 0)), box(-0.55, -1.0, 0.55, 0.5, 0.15), 0.6, 0.1)
    for s in (1, -1):
        flank(p, "Detail", 0.85, s, [(1.0, TUBE - 0.5), (3.6, TUBE - 0.5), (3.6, TUBE - 0.1), (1.0, TUBE - 0.1)], 0.28, 0.06)
    p.slab("Secondary", frame((0, 0, TUBE - 1.2), X, Y), box(-1.55, 3.5, 1.55, 7.0, 0.55), 1.4, 0.4)
    for y in (3.25, 6.75):
        p.slab("Accent", frame((0, 0, TUBE - 1.35), X, Y), box(-1.7, y, 1.7, y + 0.55, 0.16), 1.7, 0.14)
    for y in (4.15, 5.05, 5.95):
        rock(p, "Primary", (0, y + 0.1, TUBE - 1.15), (0, 0, -1), (0, 1, 0), [(-0.36, -1.3), (0.36, -1.15), (0.4, 1.2), (-0.34, 1.35)], 0.45, int(y * 7), 0.7)
        for s in (1, -1):
            flank(p, "Hardware", 1.5, s, [(y - 0.1, TUBE - 0.95), (y + 0.45, TUBE - 0.95), (y + 0.65, TUBE - 0.05), (y + 0.1, TUBE - 0.05)], 0.22, 0.06)


def back(p, small):
    """The breech end: a ring of standing stones around a furnace eye."""
    z = 0.1
    p.turned("Hardware", (0, -10.3, z), (0, -9.4, z), [(0, 1.7), (0.3, 2.05), (1, 2.05)], 10)
    p.turned("Accent", (0, -10.6, z), (0, -10.2, z), [(0, 1.25), (0.4, 1.55), (1, 1.55)], 10)
    p.turned("Glow", (0, -11.0, z), (0, -10.5, z), [(0, 0.5), (1, 0.95)], 8)
    shape = [(-0.5, -0.6), (0.55, -0.6), (0.7, 0.3), (0.0, 0.7), (-0.65, 0.3)]
    for i in range(6):
        e, t = across(TAU * i / 6 + TAU / 12)
        rock(p, "Secondary", tuple(e * 2.0 + V(0, -9.7, z)), tuple(e * 0.22 + V(0, -1, 0)), tuple(t), shape, 1.8, 40 + i, 0.55, 0.25)
    for i in range(8):
        e, t = across(TAU * i / 8)
        small.bolt(face(e * 1.4 + V(0, -10.6, z), t, Y, (0, -1, 0)), 0, 0, 0, 0.12)


def build():
    b, p, small = nodes("ExtinctionScattergun2")
    b.colors = PAINTS
    core(p)
    flank_stones(p, small)
    crags(p, small)
    barrels(p, small)
    pump(p, small)
    saddle(p, 2.95, -7.75, 4, -0.5, strap="Accent")
    bearing(p, small, hub="Primary")
    back(p, small)
    close_wires(small, [[(s * 2.1, -9.7, -1.0), (s * 2.5, -10.0, 0.4), (s * 1.8, -9.6, 1.8)] for s in (1, -1)])
    dots(b, (0, -5, 2.8))
    return b
