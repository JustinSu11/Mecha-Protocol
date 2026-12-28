"""Six Petals: a white and rose pump gun whose long slim barrel ends in a flower of six open petals.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.GodScattergun import V, band_y, flank, ring_y, trim

GRADE = "God"
MUZZLE = (0, 11.9, 1.4)
PAINTS = {
    "Primary": "#f4eee6",
    "Secondary": "#cc4f8c",
    "Accent": "#cf8c14",
    "Gold": "#f2b52a",
    "Hardware": "#1c1a24",
    "Detail": "#bcc0ca",
    "Red": "#a82a6c",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff5fb0"
PLAIN = 10700

# The barrel, around the height of the muzzle, and the tube magazine under it.
Z0, BORE, TUBE = 1.4, 1.05, -1.2


def petal(p, ch, mid, deg, stations, thick=0.3, cup=0.22, wide=1.0, sink=0.0, us=(-1, 0, 1)):
    """A cupped petal around a line along y through (0, mid). Each station is (y, how far out, half width)."""
    a = math.radians(deg)
    e, t = across(a)
    rings = []
    for y, r, w in stations:
        w, th = w * wide, min(thick, 0.12 + w * 0.3)
        top = [V(0, y, mid) + t * (u * w) + e * (r - sink - cup * u * u * min(w, 1.2) + (0.12 if u == 0 else 0)) for u in us]
        rings.append([tuple(v) for v in top] + [tuple(v - e * th) for v in reversed(top)])
    p.loft(ch, FLAT, rings)


def edges(p, mid, deg, stations, r=0.13, cup=0.22):
    """The gold rim around a petal and the vein down its back."""
    a = math.radians(deg)
    e, t = across(a)
    for u in (-1, 1):
        pipe(p, "Gold", [V(0, y, mid) + t * (u * w) + e * (out - cup * min(w, 1.2) - 0.1) for y, out, w in stations], r, 4, 1)
    pipe(p, "Gold", [V(0, y, mid) + e * (out + 0.14) for y, out, w in stations[:-1]], r * 1.3, 4, 1)


BIG = [(7.3, 1.62, 0.72), (8.3, 1.9, 1.0), (9.2, 2.4, 1.35), (10.1, 2.95, 1.6), (10.9, 3.45, 1.35), (11.55, 3.8, 0.78), (11.98, 4.1, 0.1)]
SMALL = [(7.7, 1.3, 0.4), (8.8, 1.6, 0.56), (9.8, 2.05, 0.68), (10.6, 2.55, 0.42), (11.15, 3.0, 0.07)]


def flower(p, small, keep):
    """Six big white petals with rose insides, six small ones between them, and what holds them."""
    for i in range(6):
        deg = 60 * i
        petal(keep, "Primary", Z0, deg, BIG)
        petal(keep, "Secondary", Z0, deg, BIG[1:-1], 0.3, 0.22, 0.66, 0.22)
        edges(keep, Z0, deg, BIG)
        petal(keep, "Secondary", Z0, deg + 30, SMALL, 0.26, 0.15)
        a = math.radians(deg + 30)
        e, t = across(a)
        pipe(small, "Gold", [V(0, y, Z0) + e * (out + 0.14) for y, out, w in SMALL], 0.14, 4, 1)
        # A stamen: a gold stalk with a bead of light, in front of the small petal.
        small.horn("Accent", [e * 0.9 + V(0, 9.4, Z0), e * 1.45 + V(0, 10.6, Z0), e * 1.65 + V(0, 11.45, Z0)], [0.14, 0.12, 0.1], 6)
        spun(small, "Glow", e * 1.65 + V(0, 11.3, Z0), e * 1.68 + V(0, 11.85, Z0), [(0, 0.08), (0.4, 0.26), (1, 0.05)], 8)
        # The hinge of the big petal, and a little ram that holds it open. Both ends sit in metal.
        a = math.radians(deg)
        e, t = across(a)
        hinge = e * 1.52 + V(0, 7.35, Z0)
        p.turned("Hardware", hinge - t * 0.62, hinge + t * 0.62, [(0, 0.3), (1, 0.3)], 8)
        for k in (-1, 1):
            small.turned("Gold", hinge + t * k * 0.6, hinge + t * k * 0.84, [(0, 0.2), (1, 0.12)], 8)
        small.turned("Detail", e * 1.25 + V(0, 6.9, Z0), e * 1.45 + V(0, 7.4, Z0), [(0, 0.19), (1, 0.19)], 8)
        p.turned("Detail", e * 1.45 + V(0, 7.35, Z0), e * 1.7 + V(0, 8.3, Z0), [(0, 0.13), (1, 0.13)], 6)
        small.turned("Accent", e * 1.6 + V(0, 8.15, Z0), e * 1.75 + V(0, 8.45, Z0), [(0, 0.2), (1, 0.2)], 8)
        for q in (0, 1):
            y, out, w = BIG[2 + q]
            small.bolt(face(e * (out + 0.26) + V(0, y, Z0), t, Y, e), 0, 0, 0, 0.16)
    # The calyx: the collar that the petals grow from, with light under it.
    band_y(p, "Accent", 6.75, 7.0, BORE - 0.05, BORE + 0.42, Z0, 12)
    band_y(p, "Glow", 7.02, 7.2, BORE - 0.05, BORE + 0.3, Z0, 12)
    band_y(p, "Hardware", 7.22, 7.75, BORE - 0.05, BORE + 0.5, Z0, 12)
    band_y(p, "Accent", 7.8, 8.15, BORE - 0.05, BORE + 0.3, Z0, 12)


def barrel(p, small, mouth, shield):
    mouth.turned("Hardware", (0, 0.4, Z0), (0, 11.9, Z0), [(0, BORE), (0.94, BORE), (0.96, BORE + 0.2), (1, BORE + 0.2), (1, BORE - 0.3), (0.86, BORE - 0.32), (0.86, 0.05)], 14)
    band_y(mouth, "Gold", 11.35, 11.86, BORE - 0.05, BORE + 0.32, Z0)
    band_y(mouth, "Glow", 10.9, 11.2, BORE - 0.05, BORE + 0.1, Z0)
    band_y(mouth, "Accent", 10.35, 10.7, BORE - 0.05, BORE + 0.22, Z0)
    band_y(mouth, "Gold", 5.35, 5.7, BORE - 0.05, BORE + 0.24, Z0)
    for y, node in ((8.6, p), (9.6, small)):
        band_y(node, "Secondary", y, y + 0.5, BORE - 0.05, BORE + 0.18, Z0, 12)
    # The pierced heat shield: a white sleeve with round holes, open underneath towards the pump.
    r0, r1 = 1.2, 1.52
    a0, a1 = -30, 210
    for y0, y1 in ((1.85, 3.85),):
        arc(shield, "Primary", frame((0, 0, Z0), X, Z), r0, r1, math.radians(a0), math.radians(a1), -y1, -y0, 0.1, 8)
    for i in range(8):
        a = math.radians(a0 + (i + 0.5) * (a1 - a0) / 8)
        e, t = across(a)
        for y in ((2.4, 3.35) if i % 2 else (2.9,)):
            shield.turned("Hardware", e * 1.38 + V(0, y, Z0), e * 1.66 + V(0, y, Z0), [(0, 0.34), (1, 0.3)], 6)
    for a in (a0, a1):
        e, t = across(math.radians(a))
        shield.bent("Gold", [e * 1.4 + V(0, 1.85, Z0), e * 1.4 + V(0, 3.85, Z0)], [0.42, 0.42], 0.42, t, 0.08)
    for y0, y1 in ((1.3, 2.0), (3.7, 4.2)):
        band_y(p, "Accent", y0, y1, BORE - 0.05, BORE + 0.62, Z0, 12)
        for i in range(8):
            e, t = across(TAU * i / 8 + 0.2)
            small.bolt(face(e * (BORE + 0.62) + V(0, (y0 + y1) / 2, Z0), t, Y, e), 0, 0, 0, 0.13)


def pump(p, small, keep):
    """The tube magazine under the barrel, and the pump that slides on it: white, with rose ribs, on two steel action bars."""
    keep.turned("Hardware", (0, 0.6, TUBE), (0, 7.0, TUBE), [(0, 0.72), (1, 0.72)], 12)
    keep.turned("Gold", (0, 6.9, TUBE), (0, 7.55, TUBE), [(0, 0.9), (0.6, 0.9), (1, 0.55)], 12)
    keep.turned("Glow", (0, 7.5, TUBE), (0, 7.8, TUBE), [(0, 0.34), (1, 0.14)], 8)
    keep.turned("Primary", (0, 2.3, TUBE), (0, 6.3, TUBE), [(0, 1.05), (0.06, 1.3), (0.94, 1.3), (1, 1.05)], 12)
    for y in (2.75, 3.55, 4.35, 5.15):
        band_y(keep, "Secondary", y, y + 0.48, 1.2, 1.55, TUBE, 10)
    for y in (2.15, 6.1):
        band_y(keep, "Accent", y, y + 0.34, 0.9, 1.5, TUBE, 10)
    for s in (1, -1):
        p.turned("Detail", (s * 1.32, 0.9, TUBE), (s * 1.32, 2.6, TUBE), [(0, 0.22), (1, 0.22)], 8)
        flank(p, "Accent", 1.15, s, [(1.75, TUBE - 0.4), (2.3, TUBE - 0.4), (2.3, TUBE + 0.4), (1.75, TUBE + 0.4)], 0.5, 0.1)
        # The bracket that ties the tube to the barrel.
    p.slab("Hardware", frame((-0.45, 6.5, -0.65), X, Y), box(0, 0, 0.9, 0.45, 0.1), 1.3, 0.08)
    for s in (1, -1):
        small.bolt(frame((s * 0.46, 6.72, 0.0), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)


def receiver(p, small, keep):
    """The flat-sided receiver: white plates, rose panels with a gold vine, scales like leaves on top and below."""
    core = [(-9.1, -1.8), (-8.0, -2.45), (-0.7, -2.45), (1.0, -1.6), (1.0, 2.7), (-0.3, 3.4), (-7.4, 3.4), (-9.1, 2.3)]
    flank(p, "Hardware", -1.65, 1, core, 3.3, 0.2)
    for s in (1, -1):
        upper = [(-9.2, 1.45), (-5.6, 1.7), (-2.6, 1.3), (1.2, 1.9), (1.2, 2.8), (-0.2, 3.7), (-7.4, 3.7), (-9.2, 2.5)]
        lower = [(-9.2, -1.9), (-8.0, -2.7), (-0.6, -2.7), (1.2, -1.8), (1.2, -1.0), (-2.6, -1.55), (-5.6, -1.2), (-9.2, -0.9)]
        for shape in (upper, lower):
            flank(keep, "Primary", 1.65, s, shape, 0.72, 0.2)
            trim(p, "Accent", 2.37, s, shape, 0.26, 0.14)
        flank(keep, "Secondary", 1.6, s, [(-8.9, -1.0), (-5.6, -1.3), (-2.6, -1.65), (0.6, -1.15), (0.6, 2.0), (-2.6, 1.45), (-5.6, 1.85), (-8.9, 1.6)], 0.45, 0.1)
        vine = [(-8.6, 0.0), (-6.8, 0.9), (-5.0, -0.2), (-3.2, -0.7), (-2.0, 0.3)]
        p.horn("Gold", [V(s * 2.1, y, z) for y, z in vine], [0.16, 0.2, 0.2, 0.18, 0.1], 4)
        for (y, z), (dy, dz) in (((-7.3, 0.75), (0.7, 0.75)), ((-5.9, 0.45), (0.95, -0.2)), ((-4.3, -0.55), (0.2, 1.0)), ((-3.4, -0.7), (1.1, -0.35))):
            along_y, across_z = (-dz, dy) if s > 0 else (-dz, dy)
            wide = V(0, along_y, across_z).normalized() * 0.3
            mid = V(s * 2.14, y + dy * 0.5, z + dz * 0.5)
            leaf = [V(s * 2.14, y, z), mid - wide, V(s * 2.14, y + dy, z + dz), mid + wide]
            if (leaf[1] - leaf[0]).cross(leaf[2] - leaf[0]).x * s < 0:
                leaf = leaf[::-1]
            p.loft("Gold", FLAT, [[tuple(v + V(s * d, 0, 0)) for v in leaf] for d in (-0.1, 0.1)][:: s])
        for y, z in ((-8.6, 2.2), (-6.6, 3.0), (-4.0, 3.0), (-1.4, 3.0), (0.4, 2.55), (-7.6, -2.0), (-4.6, -2.0), (-1.4, -2.0)):
            small.bolt(frame((s * 2.38, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.19)
        # The ejection port, with a shell in it.
        flank(p, "Hardware", 2.3, s, [(-6.0, 2.0), (-2.6, 2.0), (-2.3, 2.45), (-2.9, 3.0), (-5.7, 3.0), (-6.3, 2.5)], 0.14, 0.04)
        p.turned("Red", (s * 2.5, -5.5, 2.5), (s * 2.5, -3.7, 2.5), [(0, 0.3), (1, 0.3)], 10)
        p.turned("Gold", (s * 2.5, -3.72, 2.5), (s * 2.5, -2.95, 2.5), [(0, 0.34), (0.8, 0.34), (0.85, 0.4), (1, 0.4)], 10)
        p.turned("Glow", (s * 2.45, -5.95, 2.5), (s * 2.45, -5.55, 2.5), [(0, 0.3), (1, 0.3)], 8)
    # Above and below: leaves of armor that overlap, a gold vein on each, and light between them.
    for z, q in ((3.3, 1), (-2.35, -1)):
        for i, y in enumerate((-8.6, -6.0, -3.4, -0.9)):
            lift = 0.06 * i
            leaf = [(-0.75, y - 0.1), (0.75, y - 0.1), (1.6, y + 0.8), (1.35, y + 1.7), (0, y + 2.45), (-1.35, y + 1.7), (-1.6, y + 0.8)]
            if i == 3:
                leaf = [(-0.75, y), (0.75, y), (1.6, y + 0.7), (1.2, y + 1.5), (0, y + 2.0), (-1.2, y + 1.5), (-1.6, y + 0.7)]
            keep.slab("Primary", frame((0, 0, z - 0.1 + q * (0.12 + lift)), X, Y), leaf, 0.42, 0.14)
            face_z = z - 0.1 + q * (0.12 + lift) + (0.42 if q > 0 else 0)
            p.turned("Gold", (0, y + 0.1, face_z), (0, y + 2.0, face_z), [(0, 0.2), (0.3, 0.26), (1, 0.06)], 4)
            for x in (-0.8, 0.8):
                p.turned("Secondary", (x, y + 0.9, face_z - q * 0.1), (x, y + 0.9, face_z + q * 0.2), [(0, 0.36), (1, 0.26)], 6)
            small.turned("Glow", (-1.3, y + 0.15, z + q * 0.25), (1.3, y + 0.15, z + q * 0.25), [(0, 0.15), (1, 0.15)], 4)
    # The collar where the barrel and the tube leave the receiver.
    ring_y(keep, "Hardware", 0.7, 1.6, BORE - 0.05, BORE + 0.6, Z0, 14, 0.14)
    band_y(p, "Gold", 1.0, 1.3, BORE, BORE + 0.72, Z0, 12)
    ring_y(keep, "Hardware", 0.7, 1.5, 0.6, 1.2, TUBE, 14, 0.14)


def shells(p, keep, small):
    """A saddle on each flank with five shells that lean forward: brass bases up, rose cases."""
    x = 2.9
    lean = V(0, 0.6, 3.0).normalized()
    for s in (1, -1):
        flank(keep, "Hardware", 2.3, s, [(-8.7, -1.0), (-2.9, -1.0), (-2.3, 0.6), (-8.1, 0.6)], 0.3, 0.08)
        for i in range(4):
            c = V(s * x, -7.6 + i * 1.35, -0.1)
            at = lambda d: c + lean * d  # noqa: B023, E731
            keep.turned("Red", at(-2.0), at(0.45), [(0, 0.34), (0.1, 0.46), (1, 0.46)], 8)
            keep.turned("Gold", at(0.45), at(1.45), [(0, 0.5), (1, 0.56)], 8)
            small.turned("Detail", at(1.42), at(1.58), [(0, 0.22), (1, 0.18)], 8)
            small.turned("Glow", at(-2.15), at(-1.95), [(0, 0.2), (1, 0.28)], 8)
            band_frame = along(at(-0.45), at(0.05))
            keep.turned("Primary", at(-0.55), at(0.05), [(0, 0.54), (1, 0.54)], 8)
            small.bolt(frame(at(-0.25) + V(s * 0.54, 0, 0), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.13)
        for y0, y1 in (((-8.95, -8.45)), ((-2.75, -2.25))):
            flank(p, "Accent", 2.3, s, [(y0 - 0.2, -1.35), (y1 - 0.2, -1.35), (y1 + 0.2, 0.9), (y0 + 0.2, 0.9)], 0.95, 0.15)


def bud(p, small, keep):
    """The closed end at the back: a flower that has not opened yet, with a heart of light."""
    mid = 0.5
    spun(keep, "Hardware", (0, -9.75, mid), (0, -8.95, mid), [(0, 1.7), (0.3, 2.0), (1, 2.0)], 14)
    spun(p, "Gold", (0, -9.45, mid), (0, -9.15, mid), [(0, 2.0), (0.5, 2.2), (1, 2.0)], 14)
    spun(keep, "Glow", (0, -10.5, mid), (0, -9.7, mid), [(0, 1.2), (1, 1.45)], 14)
    closed = [(-9.5, 1.85, 0.8), (-10.3, 1.95, 0.9), (-11.0, 1.5, 0.66), (-11.6, 0.85, 0.34), (-11.95, 0.3, 0.06)]
    for i in range(6):
        petal(keep, "Primary" if i % 2 else "Secondary", mid, 60 * i + 30, closed, 0.34, 0.15)
        e, t = across(math.radians(60 * i + 30))
        pipe(keep, "Gold", [V(0, y, mid) + e * (r + 0.12) for y, r, w in closed], 0.14, 4, 1)
    spun(keep, "Gold", (0, -12.0, mid), (0, -11.3, mid), [(0, 0.08), (0.6, 0.45), (1, 0.55)], 8)


def drifting(p, small, keep):
    """Four long petals that float around the back, each on a curled gold stem from the receiver."""
    mid = 0.5
    shape = [(-4.3, 3.9, 0.2), (-5.3, 4.1, 0.6), (-6.8, 4.25, 0.8), (-8.4, 4.45, 0.55), (-9.9, 4.95, 0.07)]
    for deg in (48, 132, 228, 312):
        petal(keep, "Primary", mid, deg, shape, 0.34, 0.25)
        petal(keep, "Secondary", mid, deg, shape[1:-1], 0.3, 0.25, 0.6, 0.22)
        edges(p, mid, deg, shape, 0.14, 0.25)
        e, t = across(math.radians(deg))
        low = V(math.copysign(1.9, e.x), -4.4, 3.2 if e.z > 0 else -2.2)
        root = V(0, -5.2, mid) + e * 4.05
        pipe(keep, "Accent", [low, low.lerp(root, 0.5) + V(0, 0.9, 0) + e * 0.25, root], 0.23, 6, 1)
        for at, r in ((low, 0.45), (root, 0.36)):
            spun(p, "Gold", at - e * 0.25, at + e * 0.2, [(0, r), (1, r * 0.8)], 6)
        for y, out, w in shape[1:3]:
            small.turned("Glow", V(0, y, mid) + e * (out - 0.6), V(0, y, mid) + e * (out - 0.3), [(0, 0.2), (1, 0.32)], 8)


def hubs(p, small):
    """The bearings of GodScattergun, with fewer points and no faces inside, so that they stay whole far away."""
    for s in (1, -1):

        def disc(ch, x0, x1, prof):
            p.turned(ch, (s * x0, 0, 0), (s * x1, 0, 0), prof, 12)

        disc("Hardware", 2.2, 4.4, [(0, 1.7), (0.55, 1.7), (0.6, 1.9), (1, 1.9)])
        disc("Hardware", 4.35, 5.55, [(0, 2.05), (0.15, 2.2), (0.75, 2.2), (1, 1.95)])
        disc("Primary", 3.7, 4.5, [(0, 2.45), (0.3, 2.6), (1, 2.6)])
        disc("Accent", 4.45, 4.72, [(0, 2.45), (1, 2.45)])
        disc("Accent", 5.45, 5.78, [(0, 1.2), (0.6, 1.2), (1, 1.02)])
        p.turned("Detail", (s * 5.7, 0, 0), (s * 5.97, 0, 0), [(0, 0.58), (0.7, 0.58), (1, 0.42)], 6)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            small.bolt(frame((s * 5.5, math.cos(a) * 1.6, math.sin(a) * 1.6), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.15)


def build():
    b = Remake("GodScattergun2", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    flower(p, small, b.node("keepflower", soft=0))
    barrel(p, small, b.node("keepmouth", soft=0), b.node("keepshield", soft=0))
    pump(p, small, b.node("keeppump", soft=0))
    receiver(p, small, b.node("keepframe", soft=0))
    hubs(b.node("keephubs", soft=0), small)
    shells(p, b.node("keepshells", soft=0), small)
    bud(p, small, b.node("keepbud", soft=0))
    drifting(p, small, b.node("keepdrift", soft=0))
    return b
