"""Bone Rain: a heavy slim barrel over two shell tubes and a pump, under long bone ribs that float off an amber core.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
MUZZLE = (0, 11.9, 1.2)
PAINTS = {
    "Primary": "#e3d6ae",  # bleached bone
    "Secondary": "#5c2c1e",  # dark hide
    "Accent": "#b0773a",  # bronze
    "Gold": "#dfa848",
    "Hardware": "#17181c",
    "Detail": "#80868e",
    "Red": "#a8261c",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#e8790f"
PLAIN = 9000


def V(*a):
    return Vector(a)


# ---------------------------------------------------------------- shared with Bone Rain's two sisters


def flank(p, ch, x, s, outline, deep, chamfer=0.1):
    """A plate on a flank from (y, z) points that run counterclockwise for the right side. It starts at x and grows outwards."""
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    p.slab(ch, frame((x * s, 0, 0), (0, s, 0), (0, 0, 1)), pts, deep, chamfer)


def trim(p, ch, x, s, outline, inner=0.3, high=0.16):
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    p.band(ch, frame((x * s, 0, 0), (0, s, 0), (0, 0, 1)), pts, 0.02, inner, 0, high)


def deck(p, ch, z, q, x0, x1, y0, y1, deep=0.4, cut=0.3):
    """A plate on the top (q = 1) or the belly (q = -1), which starts at z and grows away from the gun."""
    low, high = (z, z + deep) if q > 0 else (z - deep, z)
    p.slab(ch, frame((0, 0, low), X, Y), box(x0, y0, x1, y1, cut), high - low, min(0.12, deep * 0.3))


def stud(p, at, way, r=0.3, ch="Accent", high=None):
    """A six-sided bolt head, cheap enough for the far model."""
    at, way = V(*at), V(*way).normalized()
    p.turned(ch, at - way * 0.12, at + way * (high or r * 0.9), [(0, r), (0.65, r), (1, r * 0.6)], 6)


def collar(p, ch, x, z, y0, y1, r, sides=10):
    """A clamp around a tube that runs along y."""
    c = min(0.12, (y1 - y0) * 0.3)
    k = c / (y1 - y0)
    p.turned(ch, (x, y0, z), (x, y1, z), [(0, r - c), (k, r), (1 - k, r), (1, r - c)], sides)


def barrel(p, x, z, y0, r, y1=12.0, sides=12, muzzle="Accent"):
    """A slim barrel with a flared muzzle ring and a deep open bore."""
    long, bore = 0.9, r - 0.24
    p.turned("Hardware", (x, y0, z), (x, y1 - long + 0.04, z), [(0, r), (1, r)], sides)
    # The muzzle is a ring, lined in black: a deep hole with straight walls, and the black end of the barrel at the bottom.
    p.turned(muzzle, (x, y1 - long, z), (x, y1, z), [(0, r), (0.3, r + 0.22), (0.92, r + 0.22), (1, r + 0.1), (1, bore + 0.05), (0, bore + 0.05), (0, r)], sides)
    p.turned("Hardware", (x, y1 - long, z), (x, y1 - 0.02, z), [(0, bore + 0.1), (1, bore + 0.1), (1, bore - 0.08), (0, bore - 0.08), (0, bore + 0.1)], sides)


def shell_(p, at, r=0.55):
    """A shell that stands up: a red case, a brass head with its rim, and a primer."""
    c = V(*at)
    p.turned("Red", c + V(0, 0, -1.45), c + V(0, 0, 0.45), [(0, r * 0.7), (0.1, r), (1, r)], 10)
    p.turned("Gold", c + V(0, 0, 0.42), c + V(0, 0, 1.3), [(0, r + 0.04), (0.74, r + 0.04), (0.76, r + 0.13), (1, r + 0.09)], 10)
    p.turned("Hardware", c + V(0, 0, 1.28), c + V(0, 0, 1.46), [(0, r * 0.4), (1, r * 0.3)], 6)


def saddle(p, x, y0, n, z, step=1.35, plate="Hardware", strap="Secondary"):
    """A shell carrier on each flank."""
    end = y0 + step * (n - 1)
    for s in (1, -1):
        flank(p, plate, x - 0.75, s, [(y0 - 0.75, z - 0.95), (end + 0.75, z - 0.95), (end + 0.75, z + 0.7), (y0 - 0.75, z + 0.7)], 0.35)
        for i in range(n):
            shell_(p, (s * x, y0 + step * i, z))
        flank(p, strap, x + 0.3, s, [(y0 - 0.75, z - 0.75), (end + 0.75, z - 0.75), (end + 0.75, z - 0.15), (y0 - 0.75, z - 0.15)], 0.4)
        for y in (y0 - 0.78, end + 0.78):
            flank(p, "Accent", x - 0.75, s, [(y - 0.28, z - 1.15), (y + 0.28, z - 1.15), (y + 0.28, z + 0.95), (y - 0.28, z + 0.95)], 1.55, 0.14)
            stud(p, (s * (x + 0.8), y, z - 0.45), (s, 0, 0), 0.22, "Detail")


def bearing(p, small, ring="Accent", hub="Primary", inner=1.6):
    """The round black mount on both sides: a neck with two flanges and a cap whose rim is clamped by metal, so it is no wheel."""
    for s in (1, -1):
        out = lambda x: (s * x, 0, 0)
        p.turned("Hardware", out(inner), out(4.7), [(0, 1.5), (1, 1.5)], 12)
        p.turned(ring, out(2.15), out(2.85), [(0, 1.7), (0.3, 2.0), (0.7, 2.0), (1, 1.7)], 12)
        p.turned("Detail", out(3.5), out(4.1), [(0, 1.55), (0.25, 1.78), (0.75, 1.78), (1, 1.55)], 10)
        p.turned("Hardware", out(4.5), out(5.55), [(0, 1.8), (0.25, 2.15), (0.8, 2.15), (1, 1.95)], 14)
        p.turned(ring, out(5.4), out(5.78), [(0, 1.62), (0.6, 1.62), (1, 1.42)], 8)
        p.turned(hub, out(5.7), out(5.92), [(0, 0.98), (1, 0.86)], 8)
        p.turned("Glow", out(5.86), out(5.99), [(0, 0.45), (1, 0.3)], 8)
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            e, t = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
            f = frame(V(s * 4.55, 0, 0) + e * 2.1, (s, 0, 0), t)
            p.slab(ring, f, box(-0.1, -0.42, 1.25, 0.42, 0.14), 0.26 if f.to_3x3().col[2].dot(e) > 0 else -0.26, 0.07)
        for i in range(6):
            a = TAU * i / 6
            e, t = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
            stud(p, V(s * 5.76, 0, 0) + e * 1.28, (s, 0, 0), 0.19, "Detail")
            small.bolt(face(V(s * 4.3, 0, 0) + e * 1.5, t, (s, 0, 0), e), 0, 0, 0, 0.12)


def core(p, y0, y1, z0, z1, half=1.5):
    """The hot core: a black block with a band of amber light that shows in every gap of the armor."""
    p.slab("Hardware", frame((0, 0, z0), X, Y), box(-half, y0, half, y1, 0.35), z1 - z0, 0.2)
    for q in (0.27, 0.73):
        z = z0 + (z1 - z0) * q
        p.slab("Glow", frame((0, 0, z - 0.3), X, Y), box(-half - 0.14, y0 + 0.35, half + 0.14, y1 - 0.35, 0.1), 0.6, 0.08)
    for z, up in ((z0, -1), (z1, 1)):
        deck(p, "Glow", z - up * 0.1, up, -0.45, 0.45, y0 + 0.4, y1 - 0.4, 0.24, 0.1)


def breech(p, small, z, r=2.0, y=-9.5, ch="Secondary", teeth="Primary"):
    """The back end: stepped rings around an amber eye, with four short fangs. No stock."""
    p.turned(ch, (0, y - 0.8, z), (0, y + 0.3, z), [(0, r * 0.82), (0.3, r), (1, r)], 12)
    p.turned("Accent", (0, y - 1.3, z), (0, y - 0.7, z), [(0, r * 0.7), (0.4, r * 0.9), (1, r * 0.9)], 12)
    p.turned("Hardware", (0, y - 1.9, z), (0, y - 1.25, z), [(0, r * 0.45), (0.3, r * 0.62), (1, r * 0.66)], 12)
    p.turned("Glow", (0, y - 2.2, z), (0, y - 1.8, z), [(0, r * 0.18), (1, r * 0.34)], 8)
    for i in range(4):
        e, t = across(TAU * i / 4 + TAU / 8)
        p.horn(teeth, [e * r * 0.82 + V(0, y - 1.0, z), e * r * 1.12 + V(0, y - 1.75, z), e * r * 0.95 + V(0, y - 2.5, z)], [0.38, 0.24, 0.06], 5)
    for i in range(10):
        e, t = across(TAU * i / 10)
        small.bolt(face(e * r + V(0, y - 0.15, z), t, Y, e), 0, 0, 0, 0.14)


def lever(p, y, z, x):
    """The charging lever on each flank."""
    for s in (1, -1):
        p.turned("Detail", (s * (x - 0.3), y, z), (s * (x + 0.45), y, z), [(0, 0.55), (0.75, 0.55), (1, 0.4)], 8)
        p.horn("Accent", [(s * (x + 0.3), y, z), (s * (x + 0.45), y - 1.0, z + 0.35), (s * (x + 0.45), y - 1.9, z + 0.3)], [0.3, 0.24, 0.3], 6)


def close_wires(small, paths, r=0.17, ch="Accent"):
    """Cables with a clamp every few studs, only for close up."""
    for pts in paths:
        path = pipe(small, ch, pts, r, 6, 4)
        for i in range(3, len(path) - 2, 6):
            d = (path[i + 1] - path[i - 1]).normalized()
            small.turned("Detail", path[i] - d * 0.2, path[i] + d * 0.2, [(0, r * 1.6), (1, r * 1.6)], 8)


def nodes(name):
    b = Remake(name, (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    return b, b.node("keepbody", soft=0), b.node("small", soft=0, ornament=True)


def dots(b, at):
    """One tiny stud of each color in a mesh that is otherwise kept, or the far model would keep the close-up bolts, torn."""
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        b.main.turned(ch, (at[0] + i * 0.14 - 0.4, at[1], at[2]), (at[0] + i * 0.14 - 0.4, at[1], at[2] + 0.1), [(0, 0.05), (1, 0.03)], 4)


# ---------------------------------------------------------------- Bone Rain

Z0, TUBE = 1.2, -1.45


def barrel_and_tubes(p, small):
    barrel(p, 0, Z0, 0.6, 1.12)
    for y in (2.3, 5.2, 8.1):
        collar(p, "Accent", 0, Z0, y, y + 0.55, 1.34)
        collar(p, "Glow", 0, Z0, y + 0.75, y + 1.05, 1.2)
    collar(p, "Primary", 0, Z0, 9.55, 10.55, 1.36)
    # The sight on the muzzle band: a fang.
    p.horn("Primary", [(0, 9.7, Z0 + 1.2), (0, 10.0, Z0 + 2.0), (0, 10.6, Z0 + 2.3)], [0.34, 0.22, 0.05], 5)
    for i in range(3):
        y = 1.7 + i * 2.9
        for s in (1, -1):
            stud(small, (s * 1.1, y, Z0), (s, 0, 0), 0.2, "Detail")
    for s in (1, -1):
        x = s * 0.92
        p.turned("Hardware", (x, 0.6, TUBE), (x, 10.2, TUBE), [(0, 0.66), (1, 0.66)], 10)
        collar(p, "Accent", x, TUBE, 10.0, 10.75, 0.8, 10)
        collar(p, "Gold", x, TUBE, 10.7, 11.0, 0.45, 8)
        collar(p, "Detail", x, TUBE, 7.6, 8.0, 0.8, 10)
    # The bridges that hold the barrel and the two tubes together.
    for y in (8.75,):
        for s in (1, -1):
            flank(p, "Accent", 0.55, s, [(y - 0.4, TUBE - 0.4), (y + 0.4, TUBE - 0.4), (y + 0.3, Z0 - 0.2), (y - 0.3, Z0 - 0.2)], 0.85, 0.14)
            stud(p, (s * 1.4, y, -0.3), (s, 0, 0), 0.25, "Detail")
    # The pump: hide over both tubes, with bronze ends, ribs and two action bars.
    p.slab("Secondary", frame((0, 0, TUBE - 1.05), X, Y), box(-1.9, 3.1, 1.9, 6.9, 0.45), 1.75, 0.35)
    for y in (2.8, 6.65):
        p.slab("Accent", frame((0, 0, TUBE - 1.2), X, Y), box(-2.05, y, 2.05, y + 0.55, 0.3), 2.05, 0.15)
    for y in (3.75, 4.75, 5.75):
        p.slab("Hardware", frame((0, 0, TUBE - 1.18), X, Y), box(-2.0, y, 2.0, y + 0.45, 0.1), 0.4, 0.08)
        for s in (1, -1):
            flank(p, "Primary", 1.82, s, [(y - 0.1, TUBE - 0.75), (y + 0.6, TUBE - 0.75), (y + 0.4, TUBE + 0.55), (y - 0.3, TUBE + 0.55)], 0.28, 0.08)
    # Cross ribs on top of the pump.
    for y in (3.6, 4.45, 5.3, 6.15):
        p.slab("Hardware", frame((0, 0, TUBE + 0.6), X, Y), box(-1.5, y - 0.22, 1.5, y + 0.22), 0.38, 0.08)
    for s in (1, -1):
        flank(p, "Detail", 1.45, s, [(0.8, TUBE + 0.05), (3.0, TUBE + 0.05), (3.0, TUBE + 0.45), (0.8, TUBE + 0.45)], 0.25, 0.06)


def receiver(p, small):
    core(p, -9.4, 1.0, -2.15, 2.75)
    for s in (1, -1):
        upper = [(-9.6, 1.15), (-2.6, 1.15), (-1.9, 1.55), (1.15, 1.55), (1.15, 2.6), (0.5, 3.1), (-8.8, 3.1), (-9.6, 2.4)]
        rear = [(-9.6, -1.8), (-8.7, -2.5), (-3.0, -2.5), (-2.3, -1.6), (-2.3, 0.75), (-9.6, 0.75)]
        front = [(-1.9, -2.5), (0.5, -2.5), (1.15, -1.9), (1.15, 1.15), (-1.9, 1.15)]
        for shape, ch in ((upper, "Secondary"), (rear, "Secondary"), (front, "Primary")):
            flank(p, ch, 1.72, s, shape, 0.5, 0.16)
            trim(p if ch != "Primary" else small, "Accent", 2.2, s, shape, 0.28, 0.14)
        for y, z in ((-8.9, 2.55), (-3.4, 2.65), (0.5, 2.3), (0.45, -1.9)):
            stud(p, (s * 2.22, y, z), (s, 0, 0), 0.24, "Gold")
        # A row of vents and a loading gate in the upper plate.
        for i in range(4):
            y = -7.9 + i * 0.85
            flank(p, "Hardware", 2.15, s, [(y, 1.6), (y + 0.45, 1.6), (y + 0.75, 2.45), (y + 0.3, 2.45)], 0.16, 0.04)
        flank(p, "Detail", 2.15, s, [(-4.1, 1.55), (-2.7, 1.55), (-2.4, 1.95), (-2.7, 2.45), (-4.1, 2.45)], 0.2, 0.06)
        flank(p, "Glow", 2.3, s, [(-3.8, 1.85), (-2.9, 1.85), (-2.9, 2.15), (-3.8, 2.15)], 0.12, 0.03)
    # Top and belly: plates that stand off the core, with light between them.
    for y0, y1 in ((-9.3, -6.4), (-5.9, -2.9), (-2.4, 0.7)):
        deck(p, "Secondary", 2.95, 1, -1.55, 1.55, y0, y1, 0.42, 0.4)
        deck(p, "Accent", 3.3, 1, -0.45, 0.45, y0 + 0.5, y1 - 0.5, 0.25, 0.15)
        deck(p, "Secondary", -2.35, -1, -1.55, 1.55, y0, y1, 0.42, 0.4)
        deck(p, "Hardware", -2.7, -1, -1.0, 1.0, y0 + 0.45, y1 - 0.45, 0.3, 0.2)
        for x in (-1.1, 1.1):
            for y in ((y0 + y1) / 2,):
                stud(small, (x, y, 3.36), (0, 0, 1), 0.22, "Gold")
                stud(small, (x, y, -2.77), (0, 0, -1), 0.22, "Gold")
    close_wires(small, [[(s * 1.75, -9.6, -0.2), (s * 2.0, -10.0, 0.9), (s * 1.6, -9.5, 2.3)] for s in (1, -1)])
    for s in (1, -1):
        for y in (-9.0, -7.6, -6.2, -4.8, -3.4):
            small.bolt(frame((s * 2.22, y, 1.38), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)
            small.bolt(frame((s * 2.22, y, -2.2), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)


def rib(p, small, y, s, tip, wide, out):
    """One long bone plate of the cage, hung on the spine: it curves out, down and forward to a point."""
    path = [V(s * 0.3, y, 4.45), V(s * 1.8, y + 0.15, 4.3), V(s * out, y + 0.6, 3.25), V(s * (out + 0.2), y + 1.35, (3.25 + tip) / 2), V(s * (out - 0.5), y + 2.3, tip)]
    p.bent("Primary", path, [wide * 0.9, wide, wide * 1.05, wide * 0.75, 0.12], 0.46, (0, 1, 0), 0.15)
    # A bronze socket at the spine and a bolt at the bend.
    p.turned("Accent", (s * 0.4, y, 4.45), (s * 1.05, y + 0.06, 4.42), [(0, 0.48), (1, 0.42)], 6)
    stud(p, (s * (out + 0.21), y + 0.62, 3.22), (s, 0, 0.55), 0.24, "Gold", 0.38)


def spine(p, small):
    """The backbone that floats over the gun on three posts, with light between its bones."""
    p.turned("Glow", (0, -8.6, 4.4), (0, 4.6, 4.4), [(0, 0.26), (1, 0.26)], 8)
    for i in range(7):
        y = -8.4 + i * 2.1
        p.turned("Primary", (0, y - 0.7, 4.4), (0, y + 0.7, 4.4), [(0, 0.42), (0.2, 0.62), (0.5, 0.45), (0.8, 0.62), (1, 0.42)], 8)
        p.turned("Primary", (0, y + 0.1, 4.7), (0, y - 0.85, 5.05 if i % 2 else 4.95), [(0, 0.3), (1, 0.04)], 4)
    for y, low in ((-8.0, 3.2), (-1.8, 3.2), (4.0, Z0 + 1.2)):
        p.turned("Accent", (0, y, low), (0, y, 4.3), [(0, 0.55), (0.18, 0.36), (0.82, 0.36), (1, 0.5)], 8)
        collar_at = (low + 4.3) / 2
        p.turned("Detail", (0, y, collar_at - 0.15), (0, y, collar_at + 0.15), [(0, 0.48), (1, 0.48)], 8)
    collar(p, "Accent", 0, Z0, 3.55, 4.45, 1.34)
    p.horn("Primary", [(0, 4.6, 4.4), (0, 5.6, 4.1), (0, 6.3, 3.45)], [0.45, 0.3, 0.05], 6)


def cage(p, small):
    spine(p, small)
    for y, tip, wide, out in ((-8.3, 1.9, 0.8, 2.8), (-5.5, 1.75, 0.95, 3.05), (-2.7, 2.05, 1.05, 3.2), (0.1, 2.0, 1.1, 3.25), (2.9, 0.45, 1.1, 3.05)):
        for s in (1, -1):
            rib(p, small, y, s, tip, wide, out)
    # Belly ribs under the receiver, so the cage is around the gun and it reads the same upside down.
    for i, y in enumerate((-7.6, -4.6, -1.6)):
        for s in (1, -1):
            path = [V(s * 0.3, y, -3.0), V(s * 1.7, y - 0.2, -3.5), V(s * 2.7, y - 0.55, -3.3), V(s * 3.25, y - 1.0, -2.3)]
            p.bent("Primary", path, [0.8, 1.0, 0.85, 0.25], 0.4, (0, 1, 0), 0.13)
            stud(p, (s * 2.0, y - 0.28, -3.68), (s * 0.3, 0, -1), 0.24, "Gold", 0.36)
        p.turned("Accent", (0, y, -3.35), (0, y, -2.5), [(0, 0.55), (0.6, 0.4), (1, 0.52)], 8)
    p.turned("Glow", (0, -7.8, -3.05), (0, -1.4, -3.05), [(0, 0.22), (1, 0.22)], 8)


def build():
    b, p, small = nodes("ExtinctionScattergun")
    barrel_and_tubes(p, small)
    receiver(p, small)
    cage(p, small)
    saddle(p, 2.95, -7.8, 4, -0.55)
    bearing(p, small)
    breech(p, small, 0.35)
    dots(b, (0, -5, 3.55))
    return b
