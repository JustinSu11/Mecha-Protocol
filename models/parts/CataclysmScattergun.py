"""Shrapnel Storm: a revolver shotgun. A cylinder of eight shells turns behind one long barrel with fins.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 2.4)
PAINTS = {
    "Primary": "#1c7a80",
    "Secondary": "#c2462a",
    "Ivory": "#e6dcc4",
    "Accent": "#e08a22",
    "Gold": "#e6b446",
    "Hardware": "#191c23",
    "Detail": "#b2bac4",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#5fe6ff"
PLAIN = 9000

AXIS = 2.4


def V(*a):
    return Vector(a)


def flank(q, ch, x, s, outline, deep, chamfer=0.1):
    """A plate on a flank from (y, z) points that run counterclockwise for the right side. x is where its inner face is."""
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    q.slab(ch, frame((x * s, 0, 0), (0, s, 0), (0, 0, 1)), pts, deep, chamfer)


def block(q, ch, x0, x1, y0, y1, z0, z1, c=0.12):
    """A closed box with small chamfers on the edges along x."""
    o = [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]
    q.loft(ch, FLAT, [[(x, y, z) for y, z in o] for x in (x0, x1)])


def band(q, ch, y0, y1, r0, r1, x=0.0, z=0.0, sides=12, c=0.08):
    """A collar around a barrel or a tube along the gun."""
    n = y1 - y0
    q.turned(ch, (x, y0, z), (x, y1, z), [(0, r0), (0, r1 - c), (c / n, r1), (1 - c / n, r1), (1, r1 - c), (1, r0), (0, r0)], sides)


def rod(q, ch, a, b, r, sides=8):
    q.turned(ch, a, b, [(0, r), (1, r)], sides)


def hose(q, ch, pts, r, clip_ch="Gold", every=2.0):
    """A round line with a clamp every few studs and a boot at both ends."""
    P = pipe(q, ch, pts, r, 6, 3)
    gone, last = 0.0, 0.0
    for a, b in zip(P, P[1:]):
        gone += (b - a).length
        if gone - last > every:
            d = (b - a).normalized()
            rod(q, clip_ch, b - d * 0.2, b + d * 0.2, r * 1.55, 8)
            last = gone
    for a, b in ((P[0], P[1]), (P[-1], P[-2])):
        rod(q, clip_ch, a, a + (b - a).normalized() * 0.55, r * 1.7, 8)


def shell(q, a, b, r, sides=12, hull="Secondary", crimp=True):
    """A shotgun shell from the middle of its brass base at a to the crimp at b."""
    q.turned("Gold", a, b, [(0, r * 0.9), (0.02, r * 1.14), (0.08, r * 1.14), (0.1, r), (0.34, r), (0.35, r * 0.86)], sides)
    end = [(0.97, r * 0.76), (0.97, r * 0.42), (0.93, 0.03)] if crimp else [(0.97, r * 0.76)]
    q.turned(hull, a, b, [(0.33, r * 0.9), (0.34, r * 0.98), (0.9, r * 0.98), *end], sides)


def bearing(q, small, s, inner=2.2, y=0.0, z=0.0, rim="Primary"):
    """The round black bearing on a flank: a neck, a drum, a rim, a gold ring and a steel nut."""
    at = lambda x: (s * x, y, z)
    q.turned("Hardware", at(inner), at(4.6), [(0, 1.5), (0.45, 1.5), (0.5, 1.2), (1, 1.2)], 14)
    q.turned("Hardware", at(4.4), at(5.6), [(0, 1.95), (0.15, 2.15), (0.8, 2.15), (1, 1.9)], 14)
    q.turned(rim, at(4.0), at(4.75), [(0, 1.6), (0, 2.3), (0.3, 2.45), (1, 2.45), (1, 1.6), (0, 1.6)], 14)
    q.turned("Gold", at(5.45), at(5.78), [(0, 1.2), (0.6, 1.2), (1, 1.02)], 14)
    q.turned("Detail", at(5.7), at(6.0), [(0, 0.6), (0.7, 0.6), (1, 0.42)], 6)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        small.bolt(frame((s * 5.55, y + math.cos(a) * 1.65, z + math.sin(a) * 1.65), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.17)


def shards(q, spots, axis_z=0.0, seed=9, mark=("Gold", "Ivory"), body="Primary"):
    """Broken pieces of armor that circle the gun, with light on their broken side. Each spot is (y, degrees, radius, size)."""
    dice = random.Random(seed)
    for i, (y, a, r, size) in enumerate(spots):
        a = math.radians(a)
        e, t = across(a)
        f = face(e * (r - 0.15) + V(0, y, axis_z), Y, t, e)
        shape = [(-1.35, -0.25), (-0.5, -0.85), (0.45, -0.55), (1.45, -0.1), (0.6, 0.7), (-0.2, 0.45), (-0.95, 0.75)]
        shape = [(x * size + dice.uniform(-0.1, 0.1), z * size * 0.95 + dice.uniform(-0.08, 0.08)) for x, z in shape]
        if Vector((0, 1, 0)).cross(t).dot(e) < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        q.loft("Glow", f, [[(x * 0.8, z * 0.8, h) for x, z in shape] for h in (-0.22, 0.08)])
        q.slab(body, f, shape, 0.5, 0.14)
        pip = [(-0.65 * size, 0), (0, -0.32 * size), (0.55 * size, 0), (0, 0.32 * size)]
        q.loft(mark[i % 2], f, [[(x, z, h) for x, z in pip] for h in (0.4, 0.72)])


def storm(q):
    spots = [
        (2.6, -38, 4.3, 1.0), (2.6, 218, 4.3, 1.0), (6.4, -8, 3.9, 0.9), (6.4, 188, 3.9, 0.9), (5.0, -90, 3.7, 0.9), (4.4, 32, 4.5, 0.95), (4.4, 148, 4.5, 0.95), 
        (8.4, -52, 3.7, 0.75), (8.4, 232, 3.7, 0.75), (-6.2, 38, 5.0, 0.8), (-6.2, 142, 5.0, 0.8), (-6.2, -38, 5.0, 0.8),
        (-6.2, 218, 5.0, 0.8), (-10.6, 0, 4.4, 0.75), (-10.6, 180, 4.4, 0.75),
    ]
    shards(q, spots)


def barrel(p, mouth, fin, small):
    mouth.turned("Hardware", (0, -3.4, AXIS), (0, 11.95, AXIS), [(0, 1.2), (1, 1.2), (1, 0.85), (0.8, 0.82), (0.8, 0.05)], 14)
    # The muzzle: a slotted brake between two gold rings, with light in the slots.
    band(mouth, "Gold", 11.35, 11.78, 1.0, 1.75, 0, AXIS)
    band(mouth, "Hardware", 10.55, 11.4, 1.1, 1.38, 0, AXIS)
    band(mouth, "Glow", 10.7, 11.2, 1.15, 1.46, 0, AXIS, c=0.04)
    for i in range(6):
        e, t = across(TAU * i / 6)
        rod(mouth, "Hardware", e * 1.52 + V(0, 10.4, AXIS), e * 1.52 + V(0, 11.5, AXIS), 0.24, 6)
    band(mouth, "Gold", 9.95, 10.6, 1.05, 1.72, 0, AXIS)
    band(mouth, "Primary", 8.3, 9.2, 1.05, 1.6, 0, AXIS)
    band(p, "Detail", 9.2, 9.45, 1.15, 1.42, 0, AXIS)
    # The fins: eight thin discs on a dark core, between two teal collars.
    band(fin, "Primary", 0.95, 1.75, 1.1, 2.15, 0, AXIS)
    band(fin, "Primary", 7.0, 7.75, 1.1, 2.15, 0, AXIS)
    for i in range(7):
        y = 2.2 + i * 0.68
        r = 1.92 - i * 0.04
        fin.turned("Detail" if i % 3 else "Accent", (0, y, AXIS), (0, y + 0.32, AXIS), [(0, 1.1), (0, r), (1, r), (1, 1.1)], 12)
    # Four square tie bars hold the fin stack. They stand clear of the discs, so they stay whole on the far model.
    for i in range(4):
        e, t = across(TAU * i / 4 + math.pi / 4)
        fin.slab("Gold", face(e * 1.95 + V(0, 0, AXIS), t, Y, e), box(-0.19, 1.4, 0.19, 7.35, 0), 0.38, 0)
    for x in (-1, 1):
        for y in (1.35, 7.35):
            small.bolt(frame((x * 2.05, y, AXIS), (0, x, 0), (0, 0, 1)), 0, 0, 0, 0.17)


def cylinder(p, drum, small):
    """Eight fat shells in the open between two toothed plates, around a core of light."""
    y0, y1 = -9.0, -3.2
    drum.turned("Glow", (0, y0 + 0.4, 0), (0, y1 - 0.4, 0), [(0, 1.7), (1, 1.7)], 14)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 2
        e, t = across(a)
        c = e * 2.75
        shell(drum, c + V(0, -8.55, 0), c + V(0, -3.35, 0), 0.92, 10, crimp=False)  # its end hides in the front plate
        # A dark clamp band breaks up each long case.
        drum.turned("Hardware", c + V(0, -5.3, 0), c + V(0, -4.75, 0), [(0, 0.8), (0, 1.05), (1, 1.05), (1, 0.8)], 10)
        small.turned("Detail", c + V(0, -8.7, 0), c + V(0, -8.52, 0), [(0, 0.3), (1, 0.36)], 8)
        # A black web between two shells, with a gold clip on it.
        e2, t2 = across(a + TAU / 16)
        rod(p, "Hardware", e2 * 2.0 + V(0, y0 + 0.4, 0), e2 * 2.0 + V(0, y1 - 0.4, 0), 0.34, 8)
        for y in (-7.2, -4.7):
            p.slab("Detail", face(e2 * 2.0 + V(0, y, 0), t2, Y, e2), box(-0.3, -0.22, 0.3, 0.22, 0.08), 0.55, 0.08)
    for a, b in ((y0 - 0.35, y0 + 0.35), (y1 - 0.65, y1 + 0.05)):
        band(drum, "Primary", a, b, 0.4, 3.35, c=0.14)
        band(drum, "Gold", a + 0.18, b - 0.18, 3.1, 3.62, c=0.08)
        # The teeth that turn the cylinder, one over each shell.
        for i in range(8):
            e, t = across(TAU * i / 8 + math.pi / 2)
            drum.slab("Primary", face(e * 3.4 + V(0, (a + b) / 2, 0), t, Y, e), box(-0.7, -0.4, 0.7, 0.4, 0.22), 0.55, 0)
            small.bolt(face(e * 3.95 + V(0, (a + b) / 2, 0), t, Y, e), 0, 0, 0, 0.16)


def frame_(p, body, plates, small):
    """The revolver frame: a breech block ahead of the cylinder, a recoil shield behind it, and a strap over and under."""
    front = [(-3.0, -3.0), (-2.2, -3.7), (0.4, -2.9), (1.1, -1.0), (1.1, 3.3), (0.1, 4.35), (-3.0, 4.35)]
    rear = [(-11.3, -2.4), (-10.0, -4.5), (-9.3, -4.5), (-9.3, 4.6), (-10.2, 4.6), (-11.3, 3.0)]
    for s in (1, -1):
        flank(body, "Hardware", 0, s, front, 2.1, 0.2)
        flank(body, "Hardware", 0, s, rear, 1.9, 0.2)
        # Broken armor on the breech: two plates with a jagged crack of light between them.
        flank(plates, "Glow", 2.05, s, [(-2.6, -0.6), (0.8, 0.2), (0.8, 2.4), (-2.6, 1.8)], 0.2, 0.03)
        upper = [(-2.85, 2.1), (-1.9, 1.55), (-1.2, 2.3), (-0.3, 1.55), (0.95, 2.4), (0.95, 3.2), (0.0, 4.15), (-2.85, 4.15)]
        lower = [(-2.85, -2.7), (-2.1, -3.45), (0.3, -2.7), (0.95, -1.0), (0.95, 0.9), (-0.1, 0.0), (-0.9, 0.95), (-1.9, 0.1), (-2.85, 0.7)]
        flank(plates, "Primary", 2.1, s, upper, 0.6, 0.18)
        flank(plates, "Primary", 2.1, s, lower, 0.6, 0.18)
        flank(p, "Ivory", 2.62, s, [(-2.4, 2.75), (-0.1, 2.75), (-0.5, 3.55), (-2.4, 3.55)], 0.24, 0.07)
        flank(p, "Gold", 2.62, s, [(-2.5, -2.5), (-1.9, -2.95), (0.2, -2.35), (-0.05, -1.9), (-2.5, -1.9)], 0.24, 0.07)
        for y, z in ((-2.4, 3.9), (-0.2, 3.8), (0.5, -0.6), (-2.4, -1.2), (-2.4, 0.1)):
            small.bolt(frame((s * 2.75, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.19)
        # The recoil shield: a teal cheek, an ivory gusset, three cooling ribs and a glow slit.
        cheek = [(-11.1, -2.2), (-10.0, -3.9), (-9.45, -3.9), (-9.45, 4.2), (-10.1, 4.2), (-11.1, 2.8)]
        flank(plates, "Primary", 1.9, s, cheek, 0.55, 0.18)
        for k, z in enumerate((-1.7, -0.6, 0.5)):
            # Kept, and well proud of the cheek: three even slots on the far model too.
            flank(plates, "Hardware", 2.4, s, [(-10.8, z), (-9.7, z), (-9.7, z + 0.6), (-10.8, z + 0.6)], 0.34, 0)
        flank(p, "Ivory", 2.4, s, [(-10.8, 1.7), (-9.7, 1.7), (-9.7, 3.6), (-10.1, 3.6), (-10.8, 2.6)], 0.28, 0.08)
        flank(p, "Glow", 2.4, s, [(-10.7, -2.45), (-9.75, -3.4), (-9.75, -2.45)], 0.18, 0.03)
        for y, z in ((-9.9, 3.9), (-9.9, -3.5), (-10.8, 1.3)):
            small.bolt(frame((s * 2.5, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.18)
    # The two straps that bridge the cylinder.
    for q in (1, -1):
        z = 4.05 if q > 0 else -4.55
        block(body, "Hardware", -0.85, 0.85, -10.2, -2.6, z, z + 0.5, 0.1)
        for y0, y1 in ((-9.5, -7.1), (-6.6, -4.9), (-4.4, -2.9)):
            block(plates, "Primary", -1.2, 1.2, y0, y1, *sorted((4.35 * q, 4.78 * q)), 0.14)
            block(plates, "Gold", -0.3, 0.3, y0 + 0.25, y1 - 0.25, *sorted((4.6 * q, 5.0 * q)), 0.06)
            for x in (-0.75, 0.75):
                small.bolt(frame((x, y0 + 0.4, 4.81 * q), X, (0, q, 0)), 0, 0, 0, 0.16)
        for y in (-6.85, -4.65):
            block(p, "Glow", -0.7, 0.7, y - 0.22, y + 0.22, *sorted((4.45 * q, 4.72 * q)), 0.05)
    # The top and bottom of the breech block.
    for y in (-2.3, -0.55):
        block(plates, "Ivory", -1.7, 1.7, y - 0.65, y + 0.65, 4.2, 4.75, 0.2)
        p.vent(frame((0, y, 4.75), X, Y), 2.0, 0.9, 3, "Hardware")
    block(plates, "Primary", -1.6, 1.6, -2.0, 0.2, -4.15, -3.0, 0.3)
    p.vent(frame((0, -0.9, -4.15), X, (0, -1, 0)), 2.0, 1.7, 4, "Hardware")
    for y in (-1.7, -0.1):
        for x in (-1.25, 1.25):
            small.bolt(frame((x, y, -4.15), X, (0, -1, 0)), 0, 0, 0, 0.18)


def breech_end(p, mech, small):
    """The back: a ratchet wheel that indexes the cylinder, with a ring of light."""
    band(mech, "Hardware", -11.75, -11.2, 0.05, 1.9)
    for i in range(10):
        e, t = across(TAU * i / 10)
        mech.slab("Gold", frame(e * 1.75 + V(0, -11.3, 0), e, t), [(0, -0.45), (0.7, -0.1), (0.15, 0.45)], 0.35, 0.06)
    band(mech, "Glow", -11.9, -11.7, 0.7, 1.2, c=0.03)
    mech.turned("Detail", (0, -12.0, 0), (0, -11.6, 0), [(0, 0.45), (0.3, 0.65), (1, 0.65)], 8)
    for i in range(6):
        e, t = across(TAU * i / 6)
        small.bolt(face(e * 1.5 + V(0, -11.75, 0), X, Z, (0, -1, 0)), 0, 0, 0, 0.16)
    for x in (-1, 1):
        # Kept, so it stays one round line of the same thickness on the far model.
        pts = [V(x * 1.0, -11.2, 3.0), V(x * 1.45, -11.75, 3.85), V(x * 1.3, -11.0, 4.65), V(x * 0.8, -9.8, 4.6)]
        line = pipe(mech, "Hardware", pts, 0.27, 6, 2)
        for a, b in ((line[0], line[1]), (line[-1], line[-2])):
            rod(mech, "Gold", a, a + (b - a).normalized() * 0.5, 0.42, 6)


def under(p, mech, small):
    """The ejector rod and the loading lever under the barrel."""
    mech.turned("Hardware", (0, 0.6, 0.0), (0, 8.6, 0.0), [(0, 0.6), (1, 0.6)], 10)
    for y0, y1, r in ((1.2, 2.0, 0.95), (4.2, 4.75, 0.82), (8.1, 8.9, 0.95)):
        band(mech, "Gold", y0, y1, 0.05, r, 0, 0.0)
    band(mech, "Secondary", 5.2, 7.6, 0.05, 0.85, 0, 0.0)
    for i in range(5):
        band(p, "Hardware", 5.45 + i * 0.44, 5.65 + i * 0.44, 0.6, 1.0, 0, 0.0)
    # Two lugs hang the rod from the barrel.
    for y in (1.6, 8.5):
        block(mech, "Primary", -0.45, 0.45, y - 0.35, y + 0.35, 0.5, 1.5, 0.1)
        for s in (1, -1):
            small.bolt(frame((s * 0.46, y, 1.0), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.18)
    for s in (1, -1):
        # A feed line: thick, with few faces, and kept, so it stays a line on the far model.
        pts = [V(s * 1.7, -2.0, -3.0), V(s * 1.6, 0.1, -3.55), V(s * 1.3, 2.6, -2.2), V(s * 0.6, 3.6, -0.3)]
        pipe(mech, "Hardware", pts, 0.3, 6, 1)
        for a, b in ((pts[0], pts[1]), (pts[3], pts[2])):
            d = (b - a).normalized()
            rod(mech, "Gold", a - d * 0.1, a + d * 0.45, 0.42, 6)


def build():
    b = Remake("CataclysmScattergun", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    barrel(p, b.node("keepmouth", soft=0), b.node("keepfins", soft=0), small)
    cylinder(p, b.node("keepdrum", soft=0), small)
    frame_(p, b.node("keepbody", soft=0), b.node("keepplates", soft=0), small)
    hubs = b.node("keephubs", soft=0)
    for s in (1, -1):
        bearing(hubs, small, s)
    breech_end(p, b.node("keepback", soft=0), small)
    under(p, b.node("keeprod", soft=0), small)
    storm(b.node("keepstorm", soft=0))
    return b
