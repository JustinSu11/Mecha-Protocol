"""Three Halos: two slim barrels side by side that pass through three floating gold halos and end in small flares.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.GodScattergun import V, band_y, flank, trim

GRADE = "God"
MUZZLE = (0, 11.9, 0.8)
PAINTS = {
    "Primary": "#138a6e",
    "Secondary": "#eef2e6",
    "Accent": "#cf8c14",
    "Gold": "#f6bc2e",
    "Hardware": "#16201f",
    "Detail": "#b9c2c4",
    "Ivory": "#2f55d0",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#35f0b8"
PLAIN = 10700

# The two barrels, at the height of the muzzle and this far to each side.
Z0, OUT, BORE = 0.8, 1.35, 0.94
HALOS = ((3.1, 4.0), (6.5, 3.7), (9.4, 3.25))


def collar(p, ch, x, y0, y1, r0, r1, sides=14, c=0.0):
    prof = [(0, r0), (0, r1 - c), (c / (y1 - y0), r1), (1 - c / (y1 - y0), r1), (1, r1 - c), (1, r0), (0, r0)]
    p.turned(ch, (x, y0, Z0), (x, y1, Z0), prof if c else [(0, r0), (0, r1), (1, r1), (1, r0), (0, r0)], sides)


def brick(p, ch, x0, x1, y0, y1, z0, z1):
    """A small box with square edges: cheap enough to stay whole far away."""
    p.loft(ch, FLAT, [[(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for z in (min(z0, z1), max(z0, z1))])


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


def barrels(p, small, mouth):
    for s in (1, -1):
        x = s * OUT
        mouth.turned("Hardware", (x, -0.5, Z0), (x, 12.0, Z0), [(0, BORE), (0.9, BORE), (0.975, 1.25), (1, 1.25), (1, 0.86), (0.88, 0.62), (0.88, 0.05)], 14)
        collar(mouth, "Gold", x, 11.45, 11.86, 1.0, 1.36)
        collar(mouth, "Glow", x, 10.75, 11.05, 0.85, 1.14)
        collar(mouth, "Secondary", x, 10.25, 10.65, 0.85, 1.16)
        for y in (1.6, 4.6, 7.55):
            collar(p, "Gold", x, y, y + 0.34, 0.9, 1.22, 10)
            collar(p, "Secondary", x, y + 0.34, y + 0.98, 0.9, 1.12, 10)
            collar(p, "Gold", x, y + 0.98, y + 1.32, 0.9, 1.22, 10)
        for i in range(5):
            e, t = across(math.radians(-72 + i * 36 + (0 if s > 0 else 180)))
            for y in (5.28, 8.68):
                small.turned("Glow", e * 0.95 + V(x, y, Z0), e * 1.12 + V(x, y, Z0), [(0, 0.17), (1, 0.14)], 8)
    # A thread of light between the barrels.
    p.turned("Glow", (0, 1.4, Z0), (0, 10.3, Z0), [(0, 0.3), (1, 0.3)], 8)


def halos(p, small, keep):
    """Three gold rings around both barrels, each smaller than the one behind it, held by four short stays of a clamp."""
    for y, r in HALOS:
        mid = V(0, y, Z0)
        keep.turned("Gold", (0, y - 0.27, Z0), (0, y + 0.27, Z0), [(0, r - 0.45), (0, r - 0.13), (0.3, r), (0.7, r), (1, r - 0.13), (1, r - 0.45), (0, r - 0.45)], 20)
        # A second, thin ring of light that floats inside, in four pieces.
        for a in (45, 135, 225, 315):
            arc(keep, "Glow", frame(mid, X, Z), r - 0.82, r - 0.55, math.radians(a - 30), math.radians(a + 30), -0.16, 0.16, 0.0, 2, 0.6)
        # The clamp around both barrels and its four stays.
        for s in (1, -1):
            x = s * OUT
            collar(keep, "Primary", x, y - 0.45, y + 0.45, 0.9, 1.3)
            keep.turned("Hardware", (s * (OUT + 1.15), y, Z0), (s * (r - 0.4), y, Z0), [(0, 0.24), (1, 0.2)], 8)
            p.turned("Gold", (s * (OUT + 1.2), y, Z0), (s * (OUT + 1.55), y, Z0), [(0, 0.5), (1, 0.4)], 8)
        keep.slab("Primary", frame((-0.55, y - 0.36, Z0 - 1.25), X, Y), box(0, 0, 1.1, 0.72, 0.15), 2.5, 0.12)
        for q in (1, -1):
            keep.turned("Hardware", (0, y, Z0 + q * 1.2), (0, y, Z0 + q * (r - 0.4)), [(0, 0.24), (1, 0.2)], 8)
            p.turned("Gold", (0, y, Z0 + q * 1.22), (0, y, Z0 + q * 1.62), [(0, 0.52), (1, 0.4)], 8)
        # Where the stays meet the ring: a jade stone in a white setting.
        for a in (0, 90, 180, 270):
            e, t = across(math.radians(a))
            keep.slab("Secondary", face(e * (r - 0.64) + V(0, y - 0.45, Z0), Y, t, e), [(0, 0), (0.45, -0.5), (0.9, 0), (0.45, 0.5)], 0.74, 0.14)
            keep.turned("Primary", mid + e * (r + 0.05), mid + e * (r + 0.18), [(0, 0.3), (1, 0.14)], 6)
        # Rays of the halo, where the block has room for them.
        for a in (30, 60, 120, 150, 210, 240, 300, 330):
            e, t = across(math.radians(a))
            long = 0.85 if a in (30, 150, 210, 330) else 0.65
            keep.turned("Accent", mid + e * (r - 0.15), mid + e * (r + long), [(0, 0.3), (1, 0.03)], 4)
        for a in range(8):
            e, t = across(TAU * a / 8 + TAU / 16)
            small.bolt(face(e * (r - 0.25) + V(0, y - 0.29, Z0), X, Z, (0, -1, 0)), 0, 0, 0, 0.13)
            small.bolt(face(e * (r - 0.25) + V(0, y + 0.29, Z0), X, Z, (0, 1, 0)), 0, 0, 0, 0.13)


def pump(p, small, keep):
    """A tube magazine under the two barrels, with a short jade pump on it and its two action bars."""
    z = -0.75
    keep.turned("Hardware", (0, 0.8, z), (0, 8.4, z), [(0, 0.62), (1, 0.62)], 8)
    keep.turned("Gold", (0, 8.3, z), (0, 9.0, z), [(0, 0.8), (0.6, 0.8), (1, 0.45)], 10)
    keep.turned("Glow", (0, 8.95, z), (0, 9.2, z), [(0, 0.3), (1, 0.12)], 8)
    keep.turned("Primary", (0, 3.9, z), (0, 5.8, z), [(0, 0.95), (0.08, 1.2), (0.92, 1.2), (1, 0.95)], 12)
    for y in (4.2, 4.75, 5.3):
        band_y(keep, "Secondary", y, y + 0.3, 1.1, 1.42, z, 10)
    for y in (7.5, 1.9):
        band_y(p, "Gold", y, y + 0.36, 0.55, 0.9, z, 10)
    for s in (1, -1):
        p.turned("Detail", (s * 1.0, 0.9, z - 0.35), (s * 1.0, 4.1, z - 0.35), [(0, 0.2), (1, 0.2)], 8)
        p.slab("Accent", frame((s * 0.95 - 0.35, 3.85, z - 0.65), X, Y), box(0, 0, 0.7, 0.45, 0.1), 0.6, 0.08)


def receiver(p, small, keep):
    """The flat-sided receiver: jade steps like a shrine, white frames, gold edges and a window of light."""
    core = [(-9.0, -1.7), (-7.9, -2.3), (0.8, -2.3), (0.8, 2.9), (-7.9, 2.9), (-9.0, 2.3)]
    flank(keep, "Hardware", -1.75, 1, core, 3.5, 0.2)
    for s in (1, -1):
        upper = [(-9.2, 1.7), (1.2, 1.7), (1.2, 2.7), (-0.6, 2.7), (-0.6, 3.25), (-2.4, 3.25), (-2.4, 3.75), (-6.6, 3.75), (-6.6, 3.25), (-8.2, 3.25), (-8.2, 2.7), (-9.2, 2.7)]
        lower = [(-9.2, -1.0), (-9.2, -1.9), (-8.2, -1.9), (-8.2, -2.4), (-6.6, -2.4), (-6.6, -2.85), (-2.4, -2.85), (-2.4, -2.4), (-0.6, -2.4), (-0.6, -1.9), (1.2, -1.9), (1.2, -1.0)]
        for shape in (upper, lower):
            flank(keep, "Primary", 1.7, s, shape, 0.68, 0.16)
        for shape in ([(-9.0, 1.85), (1.0, 1.85), (1.0, 2.45), (-9.0, 2.45)], [(-9.0, -1.52), (1.0, -1.52), (1.0, -1.08), (-9.0, -1.08)]):
            flank(keep, "Secondary", 2.3, s, shape, 0.28, 0.08)
        for y0, y1, z0, z1 in ((-6.3, -2.7, 2.7, 3.45), (-6.3, -2.7, -2.6, -1.9)):
            flank(p, "Secondary", 2.3, s, [(y0, z0), (y1, z0), (y1 - 0.5, z1), (y0 + 0.5, z1)], 0.22, 0.06)
            trim(p, "Accent", 2.52, s, [(y0, z0), (y1, z0), (y1 - 0.5, z1), (y0 + 0.5, z1)], 0.2, 0.12)
        for z in (2.45, -1.82):
            flank(p, "Gold", 2.3, s, [(-9.1, z), (1.1, z), (1.1, z + 0.15), (-9.1, z + 0.15)], 0.45, 0.05)
        for y, z in ((-8.6, 2.15), (-5.4, 2.15), (-2.0, 2.15), (0.5, 2.15), (-8.6, -1.4), (-5.4, -1.4), (-2.0, -1.4), (0.5, -1.4)):
            small.bolt(frame((s * 2.57, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.19)
        # The window behind the shells: dark, with slots of light.
        flank(p, "Hardware", 1.75, s, [(-8.9, -0.95), (-2.6, -0.95), (-2.6, 1.6), (-8.9, 1.6)], 0.25, 0.06)
        for y in (-8.2, -6.6, -5.0, -3.4):
            p.turned("Glow", (s * 2.0, y, -0.8), (s * 2.0, y, 1.45), [(0, 0.18), (1, 0.18)], 4)
        # The charging handle, in front of the shells.
        p.turned("Hardware", (s * 2.3, -2.3, 2.9), (s * 2.9, -2.3, 2.9), [(0, 0.34), (1, 0.3)], 6)
        p.turned("Gold", (s * 2.85, -2.3, 2.9), (s * 3.45, -2.3, 2.9), [(0, 0.46), (0.25, 0.56), (0.8, 0.56), (1, 0.4)], 8)
    # Top and bottom: stepped jade roofs with white ridges, and light between them.
    for q in (1, -1):
        edge = Z0 + q * 2.45 if q > 0 else -2.45
        for y0, y1, w, lift in ((-8.6, -6.2, 1.35, 0.0), (-5.9, -3.0, 1.55, 0.3), (-2.7, -0.3, 1.35, 0.0), (0.0, 1.0, 1.1, -0.3)):
            z = edge + q * lift
            keep.slab("Primary", frame((0, 0, min(z - q * 0.4, z + q * 0.35)), X, Y), [(-w, y0), (w, y0), (w + 0.35, y0 + 0.4), (w + 0.35, y1 - 0.4), (w, y1), (-w, y1), (-w - 0.35, y1 - 0.4), (-w - 0.35, y0 + 0.4)], 0.75, 0.18)
            keep.slab("Secondary", frame((-0.45, y0 + 0.2, z + q * 0.45 - 0.14), X, Y), box(0, 0, 0.9, y1 - y0 - 0.4, 0.2), 0.28, 0.08)
            for x in (-0.95, 0.95):
                brick(p, "Accent", x - 0.2, x + 0.2, y0 + 0.3, y1 - 0.3, z + q * 0.38 - 0.1, z + q * 0.38 + 0.12)
                small.bolt(frame((x, (y0 + y1) / 2, z + q * 0.5), X, (0, q, 0)), 0, 0, 0, 0.17)
            p.turned("Glow", (-w, y1 + 0.15, z - q * 0.15), (w, y1 + 0.15, z - q * 0.15), [(0, 0.17), (1, 0.17)], 4)
    # Where the barrels leave: a white breech block with gold collars.
    keep.slab("Secondary", frame((-2.25, 0.9, Z0 - 1.3), X, Y), box(0, 0, 4.5, 0.7, 0.3), 2.6, 0.2)
    for s in (1, -1):
        collar(keep, "Gold", s * OUT, 1.35, 1.95, 0.9, 1.3)
        for z in (Z0 - 0.85, Z0 + 0.85):
            small.bolt(frame((s * 2.0, 1.62, z), X, (0, 1, 0)), 0, 0, 0, 0.16)


def shells(p, small, keep):
    """On each flank, four shells that lie on their sides over each other, in a gold cradle: brass bases back, cobalt cases."""
    for s in (1, -1):
        x = s * 2.7
        for i in range(4):
            z = -0.92 + i * 0.8
            keep.turned("Ivory", (x, -7.0, z), (x, -3.0, z), [(0, 0.32), (0.9, 0.32), (1, 0.18)], 8)
            keep.turned("Gold", (x, -8.3, z), (x, -6.98, z), [(0, 0.39), (1, 0.39)], 8)
            small.turned("Hardware", (x, -8.42, z), (x, -8.28, z), [(0, 0.14), (1, 0.17)], 8)
            small.turned("Secondary", (x, -3.02, z), (x, -2.86, z), [(0, 0.16), (1, 0.11)], 8)
        for y in (-6.75, -4.0):
            flank(keep, "Accent", 2.0, s, [(y - 0.2, -1.35), (y + 0.2, -1.35), (y + 0.2, 1.9), (y - 0.2, 1.9)], 0.55, 0.08)
            flank(keep, "Hardware", 3.05, s, [(y - 0.24, -1.1), (y + 0.24, -1.1), (y + 0.24, 1.68), (y - 0.24, 1.68)], 0.28, 0.08)
            for z in (-0.52, 0.28, 1.08):
                small.bolt(frame((s * 3.33, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)


def tail(p, small, keep):
    """The back end: an eight-sided cap in steps, with a jewel of light and four gold claws around it."""
    mid = V(0, 0, 0.5)
    for ch, y0, y1, r in (("Primary", -9.8, -8.9, 2.25), ("Secondary", -10.5, -9.75, 1.75), ("Primary", -11.1, -10.45, 1.3)):
        keep.turned(ch, (0, y0, 0.5), (0, y1, 0.5), [(0, r - 0.3), (0.35, r), (1, r)], 8)
        keep.turned("Gold", (0, y1 - 0.3, 0.5), (0, y1 - 0.02, 0.5), [(0, r - 0.1), (0, r + 0.16), (1, r + 0.16), (1, r - 0.1), (0, r - 0.1)], 8)
    keep.turned("Glow", (0, -12.0, 0.5), (0, -11.0, 0.5), [(0, 0.08), (0.5, 0.8), (1, 0.55)], 8)
    for a in (45, 135, 225, 315):
        e, t = across(math.radians(a))
        pipe(keep, "Accent", [mid + e * 1.9 + V(0, -9.3, 0), mid + e * 2.2 + V(0, -10.6, 0), mid + e * 1.25 + V(0, -11.55, 0), mid + e * 0.6 + V(0, -11.7, 0)], 0.2, 6, 1)


def shards(p, small, keep):
    """Above and below: a long white blade that floats on two pillars of light, with jade inside a gold edge."""
    for q in (1, -1):
        base = 4.3 if q > 0 else -3.75
        shape = [(-10.9, base + q * 0.35), (-8.4, base - q * 0.4), (-2.2, base - q * 0.28), (0.6, base), (-2.6, base + q * 0.42), (-7.4, base + q * 0.5), (-8.8, base + q * 0.2)]
        if q < 0:
            shape = shape[::-1]
        flank(keep, "Secondary", -0.28, 1, shape, 0.56, 0.12)
        pipe(p, "Gold", [(0, y, z) for y, z in shape + shape[:1]], 0.15, 4, 1)
        for s in (1, -1):
            flank(p, "Primary", 0.24, s, [(-8.3, base - q * 0.08), (-2.4, base - q * 0.05), (-3.2, base + q * 0.22), (-7.6, base + q * 0.25)][:: 1 if q > 0 else -1], 0.16, 0.04)
            for y in (-7.0, -5.4, -3.8):
                small.turned("Gold", (s * 0.36, y, base + q * 0.08), (s * 0.55, y, base + q * 0.08), [(0, 0.24), (1, 0.1)], 6)
        for y in (-6.6, -3.6):
            foot = Z0 + 2.9 if q > 0 else -2.9
            keep.turned("Gold", (0, y, foot - q * 0.3), (0, y, foot + q * 0.34), [(0, 0.55), (1, 0.4)], 10)
            keep.turned("Glow", (0, y, foot), (0, y, base), [(0, 0.2), (1, 0.2)], 8)


def build():
    b = Remake("GodScattergun3", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    barrels(p, small, b.node("keepmouth", soft=0))
    halos(p, small, b.node("keephalos", soft=0))
    pump(p, small, b.node("keeppump", soft=0))
    receiver(p, small, b.node("keepframe", soft=0))
    hubs(b.node("keephubs", soft=0), small)
    shells(p, small, b.node("keepshells", soft=0))
    tail(p, small, b.node("keeptail", soft=0))
    shards(p, small, b.node("keepshards", soft=0))
    return b
