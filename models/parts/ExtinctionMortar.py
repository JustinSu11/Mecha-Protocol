"""Sky Burial: a burning iron pipe inside a cage of long bent bone ribs, with its hide armor floating off the hot core.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from contextlib import contextmanager

from kit.mortar import pipe as lean_of
from kit.remake import *  # noqa: F403
from kit.siege import stave
from parts.WarlordMortar import bar, bearing, block, bolt, drum, horn, hose, mouth, plate, ram, rim

GRADE = "Extinction"
PAINTS = {
    "Primary": "#5e3322",
    "Secondary": "#d9cba3",
    "Ivory": "#efe4c4",
    "Accent": "#b0773a",
    "Hardware": "#19181c",
    "Detail": "#777f89",
    "Void": "#060607",
}
COLORS = ("#5e3322", "#d9cba3", "#b0773a", "#19181c", "#777f89")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#f27d12"
PLAIN = 10500
V = Vector
LEAN = lean_of("Mortar")  # the mouth is where today's pipe ends
STEPS = [(0.16, 0.02, 0.0), (0.42, 0.08, 0.0), (0.75, 0.22, 0.0), (0.97, 0.45, 0.01), (1.0, 0.78, 0.22)]


def fire(point):
    """Cloudy zones of heat, dark and bright."""
    q = V(point)
    return STEPS, 0.52 + 0.55 * noise.noise(q * 0.55) + 0.4 * noise.noise(q * 1.3 + V((3.1, 1.7, 5.2)))


SHADES = {"Glow": lit(GLOW, fire)}


# ---------------------------------------------------------------- what the three Extinction mortars are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def at(y, z=0.0, x=0.0):
    """A point in the space of the pipe, in the space of the part."""
    return LEAN @ V((x, y, z))


def polar(a, r, y):
    """A point around the pipe, in its own space. 90 degrees is the back of the mortar."""
    a = math.radians(a)
    return V((math.cos(a) * r, y, math.sin(a) * r))


@contextmanager
def leaning(k, o):
    with k.placed(LEAN), o.placed(LEAN):
        yield


def made(name, colors):
    b = Remake(name, (16, 20, 20), colors, MESHES)
    b.shine = dict(Primary=(0.3, 0.45), Secondary=(0.0, 0.55), Ivory=(0.0, 0.5), Accent=(0.85, 0.3), Hardware=(0.5, 0.4), Detail=(0.85, 0.35))
    # A small block of each channel inside the foot, or a mesh of kept shapes and ornaments would tear in the far model.
    b.main.bevel = 0
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        block(b.main, ch, i * 0.75 - 2.2, i * 0.75 - 1.6, -0.35, 0.35, -9.75, -9.15)
    return b, b.node("keep", soft=0), b.node("trim", soft=0, ornament=True)


def core(k, y0, y1, radius, sides=14, steps=8):
    """The hot core of the pipe: a knobbly body of light with many points, so that its heat can be cloudy."""
    rings = []
    for i in range(steps + 1):
        y = y0 + (y1 - y0) * i / steps
        r = radius + (0.12 if i % 2 else -0.04)
        rings.append([tuple(polar(360 * (j + 0.5 * (i % 2)) / sides, r, y)) for j in range(sides)])
    k.loft("Glow", FLAT, rings, False)  # open ends, so that the bore stays black


def deck(k, o, z, r=5.4):
    """The floor inside the foot: a hub, iron treads around it and their bolts, so that no bare disk shows."""
    drum(k, "Primary", (0, 0, z - 0.1), (0, 0, z + 0.25), 1.7, 10, 0.1)
    drum(k, "Accent", (0, 0, z + 0.15), (0, 0, z + 0.45), 0.8, 8, 0.08)
    for i in range(8):
        u = polar(45 * i + 12, 1, 0)
        u, w = V((u.x, u.z, 0)), V((-u.z, u.x, 0))
        k.loft("Detail" if i % 2 else "Primary", FLAT, [[tuple(u * d + w * e + V((0, 0, h))) for d, e in ((2.1, -0.35), (r, -0.85), (r, 0.85), (2.1, 0.35))] for h in (z - 0.1, z + 0.16)])
        bolt(o, u * (r - 0.6) + V((0, 0, z + 0.16)), (0, 0, 1), 0.26, "Accent")


def sleeve(k, o, pivot, x0, x1, r):
    """Clamp bands and a ribbed hide collar on a bearing drum, on both sides."""
    for s in (1, -1):
        for x, wide, ch, more in ((x0 + 0.45, 0.34, "Accent", 0.28), ((x0 + x1) / 2 + 0.2, 0.55, "Primary", 0.2)):
            drum(k, ch, (s * (x - wide), pivot.y, pivot.z), (s * (x + wide), pivot.y, pivot.z), r + more, 10, 0.1)
        for i in range(8):
            a = TAU * i / 8 + 0.4
            way = V((0, math.cos(a), math.sin(a)))
            bolt(o, V((s * ((x0 + x1) / 2 + 0.2), pivot.y, pivot.z)) + way * (r + 0.18), way, 0.22, "Detail")


def lathe(k, ch, prof, sides=14):
    """A hollow ring along the pipe from (y, r) points."""
    tube(k, ch, prof, sides)


def band(k, ch, y0, y1, r0, r1, sides=14, c=0.18):
    lathe(k, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], sides)


def bore(k, hole, deep=-7.0, sides=14):
    """The black inside of the pipe."""
    lathe(k, "Void", [(deep, hole + 0.3), (-0.4, hole + 0.3), (-0.4, hole), (deep, hole)], sides)
    drum(k, "Void", (0, deep - 0.3, 0), (0, deep + 0.2, 0), hole + 0.25, sides, 0.1)


def floating(k, o, a, wide, y0, y1, r, thick=0.6, ch="Primary", edge="Accent", post=3.0, n=3, stud="Secondary"):
    """An armor plate that floats off the core on two short posts, with a raised band at each end."""
    stave(k, ch, a - wide / 2, a + wide / 2, [(y0, r - 0.35), (y0 + 0.55, r), (y1 - 0.55, r), (y1, r - 0.35)], thick, n)
    for y in (y0 + 0.75, y1 - 0.75):
        stave(k, edge, a - wide / 2 - 2, a + wide / 2 + 2, [(y - 0.28, r + 0.22), (y + 0.28, r + 0.22)], 0.36, n)
        bar(k, "Hardware", polar(a, post - 0.1, y), polar(a, r - thick + 0.15, y), 0.34, 6)
        for d in (-0.32, 0.32):
            out = polar(a + wide * d, 1, 0)
            bolt(o, polar(a + wide * d, r + 0.18, y), out, 0.2, "Detail")
    mid = (y0 + y1) / 2
    stave(k, stud, a - wide * 0.17, a + wide * 0.17, [(mid - 0.75, r + 0.05), (mid - 0.25, r + 0.3), (mid + 0.75, r + 0.1)], 0.4, 2)
    for i in range(3):
        stave(o, "Hardware", a - wide * 0.34, a - wide * 0.22, [(mid - 0.9 + i * 0.7, r + 0.14), (mid - 0.55 + i * 0.7, r + 0.14)], 0.3, 1)
        stave(o, "Hardware", a + wide * 0.22, a + wide * 0.34, [(mid - 0.9 + i * 0.7, r + 0.14), (mid - 0.55 + i * 0.7, r + 0.14)], 0.3, 1)


# ---------------------------------------------------------------- Sky Burial


def foot(k, o):
    """A round nest: black sole, a seam of fire, slabs of hide armor with light between them and bird talons on the rim."""
    drum(k, "Hardware", (0, 0, -9.8), (0, 0, -9.3), 7.0, 18, 0.15)
    drum(k, "Glow", (0, 0, -9.4), (0, 0, -9.0), 6.9, 18, 0.04)
    drum(k, "Hardware", (0, 0, -9.1), (0, 0, -8.55), 5.9, 18, 0.15)
    drum(k, "Primary", (0, 0, -10), (0, 0, -9.65), 2.2, 10, 0.06)
    for i in range(8):
        u = polar(360 * i / 8, 1, 0)
        u, w = V((u.x, u.z, 0)), V((-u.z, u.x, 0))
        for p0, p1, wide, ch in ((2.7, 4.3, 0.55, "Detail"), (4.6, 6.7, 1.5, "Primary")):
            k.loft(ch, FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((p0, -wide * 0.4), (p1, -wide / 2), (p1, wide / 2), (p0, wide * 0.4))] for z in (-9.98, -9.68)])
    for i in range(8):
        m = 360 * i / 8 + 22.5
        turns = [math.radians(m + d) for d in (-19.5, -6.5, 6.5, 19.5)]
        out = [(math.cos(a) * 7.55, math.sin(a) * 7.55) for a in turns] + [(math.cos(a) * 5.3, math.sin(a) * 5.3) for a in turns[::-1]]
        k.slab("Primary", Matrix.Translation((0, 0, -9.35)), out, 1.0, 0.22)
        u = polar(m, 1, 0)
        u = V((u.x, u.z, 0))
        w = V((-u.y, u.x, 0))
        mid = u * 6.45
        k.loft("Secondary", FLAT, [[tuple(mid + w * p + u * q + V((0, 0, z))) for p, q in ((-1.4, -0.4), (1.4, -0.4), (1.1, 0.45), (-1.1, 0.45))] for z in (-8.45, -7.88)])
        for p in (-0.8, 0.8):
            bolt(o, mid + w * p + V((0, 0, -7.88)), (0, 0, 1), 0.24, "Accent")
        bolt(o, u * 7.5 + V((0, 0, -8.85)), u, 0.3, "Detail")
        for p in (-0.5, 0.5):
            block_at = u * 5.75 + w * p
            drum(o, "Detail", block_at + V((0, 0, -8.5)), block_at + V((0, 0, -8.2)), 0.22, 6, 0.06)
        # A talon between two slabs.
        v = polar(360 * i / 8, 1, 0)
        v = V((v.x, v.z, 0))
        drum(k, "Accent", v * 5.6 + V((0, 0, -8.6)), v * 5.6 + V((0, 0, -7.8)), 0.62, 8, 0.15)
        horn(k, [v * 5.6 + V((0, 0, -8.1)), v * 6.9 + V((0, 0, -7.75)), v * 7.75 + V((0, 0, -8.5)), v * 7.85 + V((0, 0, -9.8))], [0.55, 0.08], "Ivory", 6, smooth=2)


def pipe_(k, o):
    """The burning pipe: a core of fire in an iron cage, a thick iron mouth and a stepped breech."""
    with leaning(k, o):
        bore(k, 2.6)
        core(k, -11.6, -2.3, 3.05)
        for a in (15, 87, 159, 231, 303):
            stave(k, "Hardware", a - 7, a + 7, [(-11.8, 3.5), (-2.2, 3.5)], 0.5, 1)
        for y in (-10.4, -7.1, -3.9):
            band(k, "Hardware", y - 0.33, y + 0.33, 3.0, 3.65)
        # The mouth.
        band(k, "Hardware", -2.5, -1.0, 2.9, 3.55)
        mouth(k, o, 0, 3.35, 2.6, 3.8, "Accent", 16, 1.2)
        for i in range(10):
            a = 360 * i / 10 + 9
            bolt(o, polar(a, 3.5, -1.75), polar(a, 1, 0), 0.3, "Detail")
        # The breech.
        drum(k, "Hardware", (0, -13.6, 0), (0, -11.4, 0), 3.55, 14, 0.3)
        band(k, "Accent", -12.0, -11.35, 3.2, 3.95)
        drum(k, "Primary", (0, -14.4, 0), (0, -13.4, 0), 3.0, 10, 0.35)
        drum(k, "Accent", (0, -14.95, 0), (0, -14.3, 0), 1.75, 10, 0.2)
        drum(k, "Glow", (0, -15.2, 0), (0, -14.9, 0), 0.9, 8, 0.05)
        for i in range(8):
            a = 45 * i + 20
            bolt(o, polar(a, 2.35, -14.4), (0, -1, 0), 0.34, "Detail")
        for i in range(10):
            a = 36 * i
            bolt(o, polar(a, 3.55, -12.7), polar(a, 1, 0), 0.26, "Accent")


RIB = [(3.3, -12.7), (5.6, -11.4), (6.65, -8.2), (6.6, -5.0), (5.6, -1.8), (4.4, 0.0), (3.05, 0.8)]


def ribs(k, o):
    """Six long bent ribs that close above the mouth like a cage, tied by an iron hoop."""
    with leaning(k, o):
        for a in (42, 90, 138, 222, 270, 318):
            pts = [polar(a, r, y) for r, y in RIB]
            path = horn(k, pts, [1.0, 0.2], "Secondary", 6, smooth=2)
            for t in (0.3, 0.68):  # sharp bronze bands: they cost half the triangles of bevelled ones
                i = round(t * (len(path) - 1))
                way = (path[i + 1] - path[i - 1]).normalized()
                drum(k, "Accent", path[i] - way * 0.3, path[i] + way * 0.3, (1.0 - 0.8 * t**1.4) * 1.22, 8, 0)
            # A thick black boot that swallows the foot of the rib down to the breech, with a bronze lip round its mouth.
            d = (path[1] - path[0]).normalized()
            d2 = (path[3] - path[2]).normalized()
            pipe(k, "Hardware", [path[0] - d * 0.7, path[1], path[2] + d2 * 0.25], 1.3, 8, 1)
            drum(k, "Accent", path[2], path[2] + d2 * 0.55, 1.38, 8, 0)
            out = polar(a, 1, 0)
            way = (out - d * out.dot(d)).normalized()
            bolt(o, path[1] + way * 1.18, way, 0.4, "Detail")
            # Thorns on the back of each rib.
            for t in (0.19, 0.49):
                q = path[round(t * (len(path) - 1))]
                out = V((q.x, 0, q.z)).normalized()
                horn(o, [q + out * 0.35, q + out * 1.1 + V((0, 0.3, 0)), q + out * 1.35 + V((0, 1.2, 0))], [0.45, 0.04], "Ivory", 4, smooth=1)
        for y, r in ((-3.3, 5.85),):
            ring_ = [polar(a, r, y) for a in (42, 90, 138, 180, 222, 270, 318, 360, 402)]
            for p, q in zip(ring_, ring_[1:]):
                bar(k, "Detail", p, q, 0.26, 4)


def armor(k, o):
    with leaning(k, o):
        for a, wide, y0, y1 in ((0, 40, -7.6, -2.7), (180, 40, -7.6, -2.7), (66, 34, -10.4, -5.6), (114, 34, -8.6, -3.8), (246, 34, -8.2, -3.6), (294, 34, -10.6, -6.0)):
            floating(k, o, a, wide, y0, y1, 4.55, 0.6, post=3.2)


CHEEK = [(-5.6, -8.7), (5.2, -8.7), (4.3, -6.2), (1.9, -1.2), (1.2, 0.2), (-1.6, 0.2), (-2.4, -1.2), (-5.0, -5.8)]


def cradle(k, o):
    """Two hide cheeks with bone edges carry the pipe at its bearings, with a thigh bone braced along each."""
    pivot = at(-10.0)
    for s in (1, -1):
        plate(k, "Primary", CHEEK, s * 5.75, s * 6.55, 0.18)
        rim(k, "Accent", CHEEK, s * 5.75, s * 6.55, 0.55, 0.3)
        bearing(k, o, s, pivot.y, pivot.z, 2.25, 3.0, "Accent", "Secondary")
        # A vent with fire behind it, and a plate of bone.
        block(k, "Hardware", s * 6.45, s * 6.95, -2.9, 1.7, -6.9, -4.9, 0.12)
        for y in (-2.4, -1.0, 0.4):
            block(k, "Glow", s * 6.85, s * 7.1, y, y + 0.75, -6.55, -5.25)
        for y in (-1.45, -0.05):
            block(o, "Detail", s * 6.85, s * 7.3, y, y + 0.3, -6.9, -4.9)
        for y, z in ((-4.3, -7.3), (3.9, -7.3), (-3.6, -5.6), (3.0, -5.3), (-1.5, -0.7), (0.7, -0.7)):
            bolt(o, (s * 6.95, y, z), (s, 0, 0), 0.26, "Detail")
        # Two thigh bones from the foot up to the bearing.
        for y, lean in ((4.4, 1), (-4.6, -1)):
            a, c = V((s * 7.0, y, -8.1)), V((s * 7.0, pivot.y + lean * 1.3, pivot.z - 1.3))
            horn(k, [a, a.lerp(c, 0.5) + V((s * 0.15, lean * 0.35, 0)), c], [0.62, 0.5], "Secondary", 6, smooth=2)
            for q in (a, c):
                drum(k, "Ivory", q - V((s * 0.55, 0, 0)), q + V((s * 0.6, 0, 0)), 0.85, 8, 0.25)
                bolt(o, q + V((s * 0.55, 0, 0)), (s, 0, 0), 0.4, "Accent")
        # The inner face: a dark recess, bone frame ribs across it and a strap bolted down its middle.
        plate(k, "Hardware", [(-4.5, -7.7), (4.1, -7.7), (1.7, -2.5), (-2.4, -2.5)], s * 5.8, s * 5.45, 0.12)
        for z, a, c in ((-7.0, -4.3, 3.9), (-5.3, -3.6, 3.1), (-3.6, -2.9, 2.3)):
            block(k, "Secondary", s * 5.15, s * 5.55, a, c, z - 0.36, z + 0.36)
            for y in (a + 0.55, c - 0.55):
                bolt(o, (s * 5.2, y, z), (-s, 0, 0), 0.26, "Accent")
        plate(k, "Primary", [(-1.15, -7.6), (0.55, -7.6), (0.25, -3.2), (-0.85, -3.2)], s * 5.2, s * 4.85, 0.12)
        for z in (-7.0, -5.3, -3.6):
            bolt(o, (s * 4.9, -0.3, z), (-s, 0, 0), 0.3, "Accent")
        for y in (-4.6, 0.0, 4.4):
            block(k, "Hardware", s * 5.3, s * 7.3, y - 0.8, y + 0.8, -8.75, -8.0, 0.2)
    sleeve(k, o, pivot, 3.6, 5.75, 2.25)
    for y, z in ((-4.3, -7.3), (4.4, -7.5)):
        bar(k, "Detail", (-5.9, y, z), (5.9, y, z), 0.6, 8)
        for x in (-4.0, 4.0):
            drum(k, "Accent", (x - 0.45, y, z), (x + 0.45, y, z), 0.85, 8, 0.15)


def drive(k, o):
    deck(k, o, -8.55)
    for s in (-1, 1):
        ram(k, o, (s * 2.25, 4.9, -8.1), at(-11.4, -3.3, s * 2.25), 0.62)
        block(k, "Secondary", s * 1.25, s * 3.25, 4.2, 5.7, -8.65, -7.9, 0.25)
        hose(k, o, [at(-14.5, 0.3, s * 1.2), (s * 2.0, -6.0, -5.3), (s * 2.7, -5.6, -7.0), (s * 2.9, -4.9, -8.5)], 0.38, band="Accent", every=2.6)
    ram(k, o, (0, -5.6, -8.2), at(-13.0, 2.6), 0.7)
    block(k, "Secondary", -1.3, 1.3, -6.4, -4.9, -8.65, -7.9, 0.25)


def build():
    b, k, o = made("ExtinctionMortar", PAINTS)
    foot(k, o)
    pipe_(k, o)
    ribs(k, o)
    armor(k, o)
    cradle(k, o)
    drive(k, o)
    return b
