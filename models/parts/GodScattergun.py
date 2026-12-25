"""Thunderclap: a noble over and under gun whose two slim barrels float a thunder halo and white wing plates around them.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "God"
MUZZLE = (0, 11.9, 0.9)
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#0e6e55",
    "Accent": "#cf8c14",
    "Gold": "#f2b52a",
    "Hardware": "#171b24",
    "Detail": "#b9bec8",
    "Red": "#c4202c",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#2599dc"
PLAIN = 9000

# The two barrels, around the height of the muzzle.
TOP, LOW, BORE = 2.3, -0.5, 1.02


def V(*a):
    return Vector(a)


def side(x, s):
    """A plane on a flank that looks outwards, with u along the gun (backward on the left) and v up."""
    return frame((x, 0, 0), (0, s, 0), (0, 0, 1))


def flank(p, ch, x, s, outline, deep, chamfer=0.1):
    """A plate on a flank from (y, z) points that run counterclockwise for the right side."""
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    p.slab(ch, side(x * s, s), pts, deep, chamfer)


def trim(p, ch, x, s, outline, inner=0.3, high=0.14):
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    p.band(ch, side(x * s, s), pts, 0.02, inner, 0, high)


def ring_y(p, ch, y0, y1, r0, r1, z, sides=20, c=0.08):
    """A collar around a barrel."""
    p.turned(ch, (0, y0, z), (0, y1, z), [(0, r0), (0, r1 - c), (c / (y1 - y0), r1), (1 - c / (y1 - y0), r1), (1, r1 - c), (1, r0), (0, r0)], sides)


def band_y(p, ch, y0, y1, r0, r1, z, sides=14):
    """A plain collar with square edges, for the clean low nodes."""
    p.turned(ch, (0, y0, z), (0, y1, z), [(0, r0), (0, r1), (1, r1), (1, r0), (0, r0)], sides)


def barrels(p, small, shield, mouth, rib):
    for z in (TOP, LOW):
        # The tube with its open bore, and a flare at the end.
        mouth.turned("Hardware", (0, -0.5, z), (0, 12.0, z), [(0, BORE), (0.93, BORE), (0.975, BORE + 0.3), (1, BORE + 0.3), (1, BORE - 0.28), (0.86, BORE - 0.3), (0.86, 0.05)], 14)
        ring_y(mouth, "Gold", 11.3, 11.86, BORE + 0.05, BORE + 0.46, z, 14, 0.14)
        band_y(mouth, "Accent", 10.4, 10.75, BORE - 0.05, BORE + 0.26, z)
        band_y(mouth, "Glow", 10.8, 11.12, BORE - 0.05, BORE + 0.14, z)
        ring_y(p, "Detail", 9.0, 9.25, BORE - 0.05, BORE + 0.14, z)
        ring_y(p, "Accent", 6.9, 7.55, BORE - 0.05, BORE + 0.3, z)
        ring_y(p, "Secondary", 7.6, 8.7, BORE - 0.05, BORE + 0.16, z)
        ring_y(p, "Accent", 8.75, 9.0, BORE - 0.05, BORE + 0.3, z)
        for i in range(6):
            e, t = across(TAU * i / 6 + 0.5)
            small.bolt(face(e * (BORE + 0.3) + V(0, 7.2, z), t, Y, e), 0, 0, 0, 0.12)
        # The pierced heat shield: white slats with slots between them, over light.
        ring_y(p, "Accent", 1.15, 1.85, BORE - 0.05, BORE + 0.45, z)
        ring_y(p, "Accent", 6.2, 6.75, BORE - 0.05, BORE + 0.42, z)
        for i in range(6):
            a = TAU * i / 6 + TAU / 12
            e, t = across(a)
            pts = [e * (BORE + 0.2) + V(0, 1.7, z), e * (BORE + 0.2) + V(0, 6.3, z)]
            shield.bent("Primary", pts, [0.82, 0.82], 0.26, t, 0.08)
            for y in (2.7, 4.05, 5.4):
                shield.turned("Hardware", e * (BORE + 0.25) + V(0, y, z), e * (BORE + 0.4) + V(0, y, z), [(0, 0.3), (1, 0.27)], 6)
    # What holds the two together: three bridges with a jewel on each flank.
    for y, wide in ((1.8, 1.15), (7.2, 0.95), (10.55, 0.8)):
        for s in (1, -1):
            flank(p, "Primary" if y < 8 else "Accent", wide, s, [(y - 0.55, -0.2), (y + 0.55, -0.2), (y + 0.3, 0.9), (y + 0.55, 2.0), (y - 0.55, 2.0), (y - 0.3, 0.9)], 0.34, 0.1)
            p.turned("Gold", (s * (wide + 0.3), y, 0.9), (s * (wide + 0.7), y, 0.9), [(0, 0.45), (0.5, 0.4), (1, 0.18)], 8)
    # A spine of light between the barrels, with a spark at the mouth.
    p.turned("Glow", (0, 1.4, 0.9), (0, 10.4, 0.9), [(0, 0.34), (1, 0.34)], 10)
    for y in (3.4, 5.0, 8.3, 9.6):
        p.turned("Accent", (0, y, 0.9), (0, y + 0.35, 0.9), [(0, 0.44), (0.5, 0.56), (1, 0.44)], 8)
    spun(p, "Glow", (0, 11.2, 0.9), (0, 11.9, 0.9), [(0, 0.2), (0.5, 0.34), (1, 0.04)], 8)
    # The action: black blocks that lock the barrels into the receiver, with steel bands.
    for z in (TOP, LOW):
        ring_y(p, "Hardware", 0.3, 1.15, BORE - 0.05, BORE + 0.55, z, 20, 0.14)
        ring_y(p, "Detail", 0.55, 0.85, BORE, BORE + 0.66, z)
        ring_y(p, "Hardware", 8.95, 10.45, BORE - 0.1, BORE + 0.06, z)
    # The rib on top, on little posts, with dark slots and a bead at the end. All clean, so the far model keeps them.
    top = TOP + BORE
    for y in (1.2, 3.0, 4.8, 6.6, 8.4, 10.2):
        rib.slab("Gold", frame((-0.16, y - 0.2, top - 0.05), X, Y), box(0, 0, 0.32, 0.4, 0.08), 0.75, 0.05)
    rib.slab("Accent", frame((-0.5, 0.4, top + 0.6), X, Y), box(0, 0, 1.0, 10.9, 0.3), 0.34, 0.1)
    for i in range(7):
        rib.slab("Hardware", frame((-0.55, 1.75 + i * 1.3, top + 0.7), X, Y), box(0, 0, 1.1, 0.66, 0.08), 0.34, 0.03)
    rib.turned("Gold", (0, 10.75, top + 0.85), (0, 10.75, top + 1.55), [(0, 0.24), (0.45, 0.38), (0.8, 0.3), (1, 0.1)], 12)


def receiver(p, small):
    """The flat-sided heart: a white frame with jade panels in gold, the hinge that breaks it open, and the lever on top."""
    body = [(-9.0, -1.7), (-7.8, -2.55), (-1.0, -2.55), (1.15, -1.7), (1.15, 3.4), (-0.6, 3.9), (-6.6, 3.9), (-9.0, 2.6)]
    core = [(-8.8, -1.4), (-7.6, -2.2), (-1.1, -2.2), (0.9, -1.5), (0.9, 3.1), (-0.7, 3.55), (-6.5, 3.55), (-8.8, 2.4)]
    flank(p, "Hardware", -1.6, 1, core, 3.2, 0.2)
    for s in (1, -1):
        upper = [(-9.0, 1.5), (-5.0, 1.25), (-2.2, 2.25), (1.15, 2.25), (1.15, 3.4), (-0.6, 3.9), (-6.6, 3.9), (-9.0, 2.6)]
        lower = [(-9.0, -1.7), (-7.8, -2.55), (-1.3, -2.55), (1.15, -1.7), (1.15, -0.95), (-1.6, -1.55), (-8.2, -0.95), (-9.0, -0.6)]
        for shape in (upper, lower):
            flank(p, "Primary", 1.6, s, shape, 0.8, 0.22)
            trim(p, "Accent", 2.4, s, shape, 0.3, 0.14)
        # The jade panel between them, with a gold bolt of thunder on it.
        panel = [(-8.6, -0.45), (-1.9, -1.0), (-1.9, 1.75), (-4.9, 0.95), (-8.6, 1.1)]
        flank(p, "Secondary", 1.6, s, panel, 0.42, 0.1)
        bolt_ = [(-8.1, 0.05), (-5.6, -0.6), (-5.9, -0.1), (-3.0, -0.55), (-5.0, 0.55), (-4.8, 0.05), (-8.1, 0.6)]
        flank(p, "Gold", 1.95, s, [(-8.1, -0.05), (-5.55, -0.45), (-5.6, 0.45), (-8.1, 0.65)], 0.22, 0.05)
        flank(p, "Gold", 1.95, s, [(-5.85, -0.05), (-2.5, -0.7), (-5.0, 0.6)], 0.26, 0.05)
        del bolt_
        for y, z in ((-8.4, 2.3), (-6.4, 3.35), (-3.6, 3.35), (-0.6, 3.25), (0.6, 2.75), (-7.6, -1.85), (-4.6, -1.95), (-1.6, -1.95)):
            small.bolt(frame((s * 2.42, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.2)
        # Open works in the upper flank: a black window with the hammer's cogs and a pipe of light.
        flank(p, "Hardware", 2.38, s, [(-6.8, 1.85), (-3.2, 1.85), (-2.6, 2.25), (-2.9, 3.15), (-6.5, 3.15), (-7.1, 2.5)], 0.14, 0.04)
        for y, rad in ((-6.1, 0.55), (-4.95, 0.42), (-3.95, 0.55)):
            p.turned("Detail", (s * 2.45, y, 2.5), (s * 2.72, y, 2.5), [(0, rad), (0.8, rad), (1, rad * 0.7)], 8)
            p.turned("Gold", (s * 2.68, y, 2.5), (s * 2.84, y, 2.5), [(0, rad * 0.45), (1, rad * 0.3)], 6)
        p.turned("Glow", (s * 2.62, -5.6, 2.98), (s * 2.62, -3.4, 2.98), [(0, 0.14), (1, 0.14)], 8)
        # The hinge at the front: a gold wheel with jade and a pin.
        p.turned("Hardware", (s * 1.8, 0.2, -1.65), (s * 2.75, 0.2, -1.65), [(0, 1.0), (1, 0.95)], 20)
        p.turned("Gold", (s * 2.65, 0.2, -1.65), (s * 3.0, 0.2, -1.65), [(0, 0.82), (0.7, 0.8), (1, 0.6)], 20)
        p.turned("Secondary", (s * 2.95, 0.2, -1.65), (s * 3.15, 0.2, -1.65), [(0, 0.45), (1, 0.34)], 6)
    # Top and bottom: cooling slots of light in gold frames, and the plates that hold them.
    for z, q in ((3.55, 1), (-2.2, -1)):
        for y0 in (-7.6, -5.4, -3.2):
            p.slab("Glow", frame((-0.9, y0, z + q * 0.05 - 0.1), X, Y), box(0, 0, 1.8, 1.5, 0.3), 0.2, 0.05)
            for k in range(3):
                p.turned("Hardware", (-1.1, y0 + 0.28 + k * 0.48, z + q * 0.28), (1.1, y0 + 0.28 + k * 0.48, z + q * 0.28), [(0, 0.12), (1, 0.12)], 8)
            for x in (-1.45, 0.95):
                p.slab("Accent", frame((x, y0 - 0.2, z - 0.25 + q * 0.2), X, Y), box(0, 0, 0.5, 1.9, 0.15), 0.5, 0.12)
        for y in (-8.35, -1.0):
            p.slab("Primary", frame((-1.7, y - 0.55, z - 0.3 + q * 0.25), X, Y), box(0, 0, 3.4, 1.1, 0.4), 0.6, 0.18)
            for x in (-1.2, 1.2):
                small.bolt(frame((x, y, z + q * 0.55), X, (0, q, 0)), 0, 0, 0, 0.22)
    # The lever that opens it.
    p.turned("Gold", (0, -0.4, 3.6), (0, -0.4, 4.4), [(0, 0.8), (0.6, 0.75), (1, 0.5)], 16)
    p.horn("Accent", [(0, -0.4, 4.25), (0.5, -2.2, 4.55), (1.25, -3.3, 4.45)], [0.42, 0.3, 0.45], 8, 0.6, (1, 0, 0))
    # The breech end: no stock, a stepped thunder drum with a sunburst.
    spun(p, "Secondary", (0, -10.2, 0.75), (0, -8.8, 0.75), [(0, 1.75), (0.2, 2.15), (0.8, 2.15), (1, 1.9)], 24)
    spun(p, "Accent", (0, -10.55, 0.75), (0, -10.05, 0.75), [(0, 1.7), (0.4, 2.3), (1, 2.3)], 24)
    spun(p, "Primary", (0, -11.3, 0.75), (0, -10.45, 0.75), [(0, 1.0), (0.3, 1.5), (1, 1.75)], 24)
    spun(p, "Glow", (0, -11.55, 0.75), (0, -11.2, 0.75), [(0, 0.55), (1, 0.85)], 16)
    spun(p, "Gold", (0, -12.0, 0.75), (0, -11.5, 0.75), [(0, 0.08), (0.6, 0.4), (1, 0.6)], 10)
    for i in range(10):
        e, t = across(TAU * i / 10)
        p.horn("Gold", [e * 1.45 + V(0, -10.9, 0.75), e * 2.45 + V(0, -10.6, 0.75), e * 3.0 + V(0, -10.0, 0.75)], [0.3, 0.2, 0.03], 4, 0.6, t)


def bearings(p, small):
    """A round black bearing on each flank, with a white and a gold rim: clean rings that the far model keeps."""
    for s in (1, -1):
        out = lambda x: (s * x, 0, 0)
        p.turned("Hardware", out(2.2), out(4.4), [(0, 1.7), (0.25, 1.7), (0.3, 1.45), (0.55, 1.45), (0.6, 1.9), (1, 1.9)], 14)
        p.turned("Hardware", out(4.35), out(5.55), [(0, 2.05), (0.15, 2.2), (0.75, 2.2), (1, 1.95)], 14)
        p.turned("Primary", out(3.7), out(4.5), [(0, 1.8), (0, 2.45), (0.3, 2.6), (1, 2.6), (1, 1.8), (0, 1.8)], 14)
        p.turned("Accent", out(4.45), out(4.72), [(0, 2.12), (0, 2.45), (1, 2.45), (1, 2.12), (0, 2.12)], 14)
        p.turned("Accent", out(5.45), out(5.78), [(0, 1.2), (0.6, 1.2), (1, 1.02)], 14)
        p.turned("Detail", out(5.7), out(5.97), [(0, 0.58), (0.7, 0.58), (1, 0.42)], 6)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            small.bolt(frame((s * 5.5, math.cos(a) * 1.6, math.sin(a) * 1.6), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.15)


def shells(p, shell_, small):
    """A saddle on each flank with four fat shells: brass heads up, red cases down."""
    x = 3.15
    for s in (1, -1):
        flank(p, "Hardware", 2.35, s, [(-8.4, -1.1), (-2.45, -1.1), (-2.45, 0.9), (-8.4, 0.9)], 0.35, 0.1)
        for i in range(4):
            y = -7.85 + i * 1.5
            c = V(s * x, y, 0)
            shell_.turned("Red", c + V(0, 0, -2.2), c + V(0, 0, 0.5), [(0, 0.45), (0.1, 0.6), (1, 0.6)], 12)
            shell_.turned("Hardware", c + V(0, 0, -0.75), c + V(0, 0, -0.2), [(0, 0.71), (1, 0.71)], 12)
            small.bolt(frame((s * (x + 0.74), y, -0.47), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)
            shell_.turned("Gold", c + V(0, 0, 0.5), c + V(0, 0, 1.55), [(0, 0.63), (0.76, 0.63), (0.78, 0.7), (1, 0.66)], 12)
            p.turned("Detail", c + V(0, 0, 1.53), c + V(0, 0, 1.66), [(0, 0.28), (1, 0.22)], 8)
        for y in (-8.7, -2.6):
            flank(p, "Accent", 2.35, s, [(y - 0.3, -1.5), (y + 0.3, -1.5), (y + 0.3, 1.2), (y - 0.3, 1.2)], 1.2, 0.15)


def wing(p, root, ahead, out, length, wide, thick=0.36, rim="Accent"):
    """A floating blade of white with a gold edge: a long feather with a kink like a bolt of thunder."""
    root, ahead, out = V(*root), V(*ahead).normalized(), V(*out).normalized()
    across_ = ahead.cross(out).normalized()
    u = out
    shape = [(0, -0.35), (0.3, -0.55), (0.62, -0.25), (0.55, -0.62), (1.0, 0.1), (0.66, 0.32), (0.7, 0.62), (0.25, 0.55), (0.04, 0.25)]
    pts = [(a * length, b * wide) for a, b in shape]
    f = frame(root - across_ * thick / 2, ahead, u)
    p.slab("Primary", f, pts, thick, 0.1)
    n = (f.to_3x3() @ V(0, 0, 1)).normalized()
    for q, off in ((1, thick - 0.02), (-1, -0.12)):
        inner = [(a * 0.62 + length * 0.17, b * 0.42 + wide * 0.02) for a, b in pts]
        p.slab(rim, f @ Matrix.Translation((0, 0, off)), inner, 0.14, 0.04)
    p.horn("Gold", [root + ahead * a * length + u * b * wide for a, b in ((0.0, 0.25), (0.25, 0.55), (0.7, 0.62), (0.66, 0.32), (1.0, 0.1))], [0.14, 0.2, 0.2, 0.16, 0.05], 6)
    return n


def floating(p, small):
    """What the thunder carries: white plates under the barrels, two wings at the back and a broken halo around the breech."""
    # Under the barrels: a keel of white plates that hang free, each smaller than the one behind it.
    for i, (y, long, wide) in enumerate(((1.7, 4.6, 2.05), (5.7, 3.9, 1.75), (9.0, 3.0, 1.4))):
        z = -3.25 - 0.05 * i
        deep = 1.55 - 0.24 * i
        for s in (1, -1):
            shape = [(y, z - 0.1), (y + long * 0.3, z - deep), (y + long * 0.62, z - deep * 0.5), (y + long * 0.56, z - deep * 0.95), (y + long, z - 0.15), (y + long * 0.72, z + 0.3), (y + long * 0.82, z + 0.75), (y + long * 0.18, z + 0.8)]
            flank(p, "Primary", wide - 0.55, s, shape, 0.45, 0.14)
            trim(p, "Accent", wide - 0.11, s, shape, 0.28, 0.14)
            flank(p, "Secondary", wide - 0.12, s, [(y + long * 0.2, z - 0.05), (y + long * 0.34, z - deep * 0.55), (y + long * 0.66, z - deep * 0.2), (y + long * 0.6, z + 0.38), (y + long * 0.25, z + 0.4)], 0.2, 0.05)
            p.turned("Gold", (s * wide, y + long * 0.43, z), (s * (wide + 0.35), y + long * 0.43, z), [(0, 0.42), (0.5, 0.36), (1, 0.14)], 8)
        p.slab("Hardware", frame((-wide + 0.55, y + long * 0.16, z - 0.3), X, Y), box(0, 0, 2 * (wide - 0.55), long * 0.66, 0.2), 0.85, 0.15)
        p.turned("Glow", (0, y + long * 0.24, z - 0.34), (0, y + long * 0.74, z - 0.34), [(0, 0.12), (0.2, 0.3), (0.8, 0.3), (1, 0.12)], 8)
        for q in (0.3, 0.68):
            p.slab("Accent", frame((-wide + 0.5, y + long * q - 0.2, z - 0.72), X, Y), box(0, 0, 2 * (wide - 0.5), 0.4, 0.12), 0.45, 0.08)
            for x in (-0.6, 0.6):
                small.bolt(frame((x * (wide - 0.4), y + long * q, z - 0.72), X, (0, -1, 0)), 0, 0, 0, 0.18)
        p.turned("Glow", (0, y + long * 0.12, z + 0.72), (0, y + long * 0.86, z + 0.72), [(0, 0.12), (0.2, 0.26), (0.8, 0.26), (1, 0.12)], 8)
        for q in (0.3, 0.5, 0.7):
            p.slab("Accent", frame((-wide + 0.5, y + long * q - 0.17, z + 0.62), X, Y), box(0, 0, 2 * (wide - 0.5), 0.34, 0.1), 0.45, 0.08)
        p.turned("Gold", (0, y + long * 0.8, z), (0, y + long * 1.05, z), [(0, 0.45), (0.5, 0.4), (1, 0.04)], 8)
    for s in (1, -1):
        # Above and below the breech, wings that sweep back.
        wing(p, (s * 3.95, -5.9, 2.74), (0, -1, 0.1), (s * 0.62, 0, 0.78), 6.1, 1.95)
        wing(p, (s * 4.15, -5.9, -3.0), (0, -1, -0.12), (s * 0.66, 0, -0.75), 5.8, 1.75)
        # And small ones beside the barrels.
        wing(p, (s * 2.7, 5.6, 0.9), (0, -1, 0), (s, 0, 0), 3.6, 1.5, 0.3, "Secondary")
    halo(p)


def bolt_of_light(p, points, r):
    """A jagged stroke of lightning."""
    pts = [V(*q) for q in points]
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized() * r * 0.5
        p.turned("Glow", a - d, b + d, [(0, r * 0.5), (0.2, r), (0.8, r), (1, r * 0.5)], 6)


def halo(p):
    """The halo of thunder: a heavy crescent of white and gold above the breech and one below it, open at the flanks."""
    mid = V(0, -5.6, 0.45)
    for q in (1, -1):
        turn = Matrix.Translation(mid - V(0, 0, 0 if q > 0 else 0.55)) @ Matrix.Rotation(q * 0.28, 4, "X")

        def at(deg, r, y=0.0):
            a = math.radians(deg)
            return turn @ V(math.cos(a) * r, y, q * math.sin(a) * r)

        def band(ch, r0, r1, a0, a1, y0, y1, c, n):
            # The frame's angle runs the other way round from the one in `at`.
            a0, a1 = sorted((math.radians(-q * a0), math.radians(-q * a1)))
            arc(p, ch, turn @ frame((0, 0, 0), X, (0, 0, -1)), r0, r1, a0, a1, y0, y1, c, n)

        band("Hardware", 3.85, 4.4, 43, 137, -0.4, 0.4, 0.12, 16)
        for a0, a1 in ((45, 63), (67, 87), (93, 113), (117, 135)):
            band("Primary", 3.7, 4.58, a0, a1, -0.58, 0.58, 0.22, 6)
        band("Gold", 4.45, 4.75, 48, 82, -0.3, 0.3, 0.1, 8)
        band("Gold", 4.45, 4.75, 98, 132, -0.3, 0.3, 0.1, 8)
        band("Glow", 3.5, 3.8, 50, 130, -0.22, 0.22, 0.08, 14)
        for deg in (55, 73, 107, 125):
            band("Secondary", 3.85, 4.38, deg - 6, deg + 6, -0.68, 0.68, 0.14, 3)
        for deg in (43, 137):
            p.turned("Hardware", at(deg, 4.15, -0.75), at(deg, 4.15, 0.75), [(0, 0.36), (0.15, 0.5), (0.85, 0.5), (1, 0.36)], 14)
            p.turned("Gold", at(deg, 4.15, 0.7), at(deg, 4.15, 0.98), [(0, 0.42), (1, 0.25)], 8)
            p.turned("Gold", at(deg, 4.15, -0.98), at(deg, 4.15, -0.7), [(0, 0.25), (1, 0.42)], 8)
        # The crown of the crescent: a jewel between two prongs.
        p.turned("Accent", at(90, 4.1, -0.8), at(90, 4.1, 0.8), [(0, 0.45), (0.2, 0.7), (0.8, 0.7), (1, 0.45)], 8)
        p.turned("Glow", at(90, 4.1, -0.92), at(90, 4.1, 0.92), [(0, 0.2), (0.15, 0.36), (0.85, 0.36), (1, 0.2)], 8)
        for deg in (78, 102):
            p.horn("Gold", [at(deg, 4.4), at(deg + (deg - 90) * 0.2, 4.7, -0.6), at(deg, 4.7, -1.7)], [0.34, 0.22, 0.03], 4)
        # Lightning from the crescent into the gun.
        top = 3.6 if q > 0 else -2.2
        for x in (-1, 1):
            a, b = at(90 - x * 34, 3.6), V(x * 0.8, -4.3 + x * 0.9, top)
            m1 = a.lerp(b, 0.36) + V(x * 0.45, 0.6, 0)
            m2 = a.lerp(b, 0.64) + V(-x * 0.35, -0.4, 0)
            bolt_of_light(p, [a, m1, m2, b], 0.17)


def build():
    b = Remake("GodScattergun", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    barrels(p, small, b.node("keepshield", soft=0), b.node("keepmouth", soft=0), b.node("keeprib", soft=0))
    receiver(p, small)
    bearings(b.node("keephubs", soft=0), small)
    shells(p, b.node("keepshells", soft=0), small)
    floating(p, small)
    return b
