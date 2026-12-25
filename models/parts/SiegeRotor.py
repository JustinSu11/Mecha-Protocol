"""Siege rotor. So thick that nothing gets through: six short, broad slab blades with stepped armor, on a rotor head built like a
fortress turret, over a gearbox held up by buttress ribs and shock absorbers. It stands on the mech (-z)."""

from kit.tier_siege import *  # noqa: F403
from parts.JunkWing import dome, game
from parts.MilitaryRotor import post, rod, section, zring

GRADE = "Siege"
MESHES = meshes({"Primary.Fan": [("fan", None), ("boltfan", None)]})
MESHES.pop("Glow")
# How many triangles the model has that every mech carries.
PLAIN = 12000

BLADES = 6
# The height of the blades.
HIGH = 3.0
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
# Where the blade is along its length: (x, chord, thickness, twist, sweep back). Short, and broader towards the tip.
WHERE = ((10.0, 8.0, 1.25, 0.13, 0), (13.5, 10.0, 1.2, 0.11, 0), (27.6, 13.4, 1.05, 0.06, 0), (28.6, 13.4, 1.05, 0.06, 0))


def where(x):
    for a, b in zip(WHERE, WHERE[1:]):
        if a[0] <= x <= b[0]:
            k = (x - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * k for i in range(1, 5)]
    return list(WHERE[-1][1:] if x > WHERE[-1][0] else WHERE[0][1:])


def span(q, ch, x0, x1, u0=0.0, u1=1.0, grow=0.0):
    """A stretch of the blade, or a skin on top of it."""
    xs = sorted({x0, x1, *[w[0] for w in WHERE if x0 < w[0] < x1], (x0 + x1) / 2})
    q.loft(ch, FLAT, [section(x, *where(x), drop=HIGH, u0=u0, u1=u1, grow=grow) for x in xs])


def top(x, u, lift=0.0):
    """A point on the upper skin of the blade."""
    chord, thick, twist, aft = where(x)
    a = Vector(section(x, chord, thick, twist, aft, HIGH, max(0, u - 0.004), u + 0.004)[0])
    return a + Vector((0, -math.sin(twist), math.cos(twist))) * lift


UP = lambda x: Vector((0, -math.sin(where(x)[2]), math.cos(where(x)[2])))


def slab_on(q, ch, x0, x1, u0, u1, lift, th, cut=0.8):
    """An armor slab lying on the blade, with its corners cut and its edges stepped: `th` thick, its top `lift` + `th` up."""
    rings = []
    xs = (x0, x0 + cut, x1 - cut, x1)
    for x, inset_ in zip(xs, (0.07, 0.0, 0.0, 0.07)):
        us = [u0 + inset_ + (u1 - u0 - 2 * inset_) * i / 5 for i in range(6)]
        upper = [top(x, u, lift + th) for u in us]
        low = [top(x, u, lift - 0.1) for u in reversed(us)]
        rings.append([tuple(v) for v in upper + low])
    q.loft(ch, FLAT, rings)


def hugerivet(q, at, out, r=0.36, ch="Accent"):
    """The grade's huge rivet, cheap enough that the plain model keeps every one."""
    dome(q, at, out, r * 1.15, ch)


def blade(q, bits):
    """One slab blade and everything out from the hub, built along +x."""
    z = HIGH
    X3 = lambda x, y, zz=0: Vector((x, y, z + zz))
    # the root: a fat bearing, a clevis of thick cheeks and the pin through them
    spun(q, "Hardware", X3(3.6, 0), X3(8.2, 0), [(0, 1.5), (1, 1.5)], 14)
    keyring(q, X3(6.6, 0), (1, 0, 0), 2.0, 1.3, 0.55, 5, "Secondary", 0.3, 24)
    for s in (-1, 1):
        q.slab(
            "Secondary",
            frame(X3(0, 0, s * 1.55 - 0.4), X, Y),
            [(4.0, -2.2), (8.0, -2.4), (11.4, -1.6), (11.4, 1.6), (8.0, 2.4), (4.0, 2.2)],
            0.8,
            0.18,
        )
    lug(q, X3(8.8, -2.9), X3(8.8, 2.9), 1.0)
    for y in (-1.0, 1.0):
        hugerivet(bits, X3(10.5, y, 2.0), Z, 0.55)
    # pitch horn
    q.slab("Primary", frame(X3(0, 0, -0.9), X, Y), [(6.0, 1.0), (8.6, 1.0), (7.0, 3.8), (5.4, 3.8)], 1.1, 0.2)
    lug(q, X3(6.2, 3.4, -1.2), X3(6.2, 3.4, 0.5), 0.6)
    # the blade: a thick slab of dark iron with a heavy nose
    span(q, "Primary", 10.6, 28.6)
    span(q, "Secondary", 11.6, 28.6, 0.0, 0.2, 0.28)
    # two layers of armor, stepped, a dark gap between the plates
    for x0, x1 in ((13.6, 20.2), (20.9, 26.0)):
        slab_on(q, "Hardware", x0 - 0.2, x1 + 0.2, 0.22, 0.93, 0.0, 0.25, 0.4)
        slab_on(q, "Secondary", x0, x1, 0.25, 0.9, 0.2, 0.4)
        slab_on(q, "Primary", x0 + 1.0, x1 - 1.0, 0.36, 0.77, 0.55, 0.4)
        for x in (x0 + 0.9, x1 - 0.9):
            for u in (0.3, 0.84):
                hugerivet(bits, top(x, u, 0.6), UP(x), 0.48)
        hugerivet(bits, top((x0 + x1) / 2, 0.57, 0.95), UP((x0 + x1) / 2), 0.55)
    # battle marks on the outer slabs
    for x, u in ((17.0, 0.56), (23.4, 0.45)):
        scars(bits, frame(top(x, u, 0.96), X, Y), 3, 1.3, 0.8, 0.0, int(x))
    # the root plate, one step higher
    slab_on(q, "Secondary", 10.6, 13.0, 0.04, 0.94, 0.35, 0.55, 0.5)
    for u in (0.2, 0.75):
        hugerivet(bits, top(11.8, u, 0.9), UP(11.8), 0.6)
    # thin oxblood bands, all round
    for x0 in (13.0, 26.3):
        span(q, "Accent", x0, x0 + 0.45, 0.0, 0.995, 0.33)
    # the tip block: a keyed bar of light iron across the end
    span(q, "Secondary", 27.1, 29.2, 0.0, 0.97, 0.5)
    for u in (0.14, 0.5, 0.84):
        hugerivet(bits, top(28.1, u, 0.5), UP(28.1), 0.55)
    # buttress ribs that carry the blade from below
    for u in (0.3, 0.62):
        a = top(11.0, u)
        q.slab(
            "Secondary", frame((a.x - 0.6, a.y, HIGH - 0.6), X, Z), [(0, 0), (11.0, 0), (11.0, -0.35), (4.5, -0.9), (0, -1.7)], 0.7, 0.14
        )


def octa(z, r, n=6, turn=0.0):
    return [(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)]


def build():
    b = Remake("SiegeRotor", (60, 60, 20), PAINT, MESHES)
    look(b, **LOOK)
    p = b.main
    bits = b.node("bolts", soft=0, ornament=True)
    p.bevel = 0.06
    # ---- the mounting foot: two slabs, stepped
    p.slab("Primary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.2), 0.8, 0.2)
    p.slab("Secondary", frame((0, 0, -9.3), X, Y), box(-4.4, -4.4, 4.4, 4.4, 1.2), 0.7, 0.2)
    for x in (-3.4, 0, 3.4):
        for y in (-3.4, 0, 3.4):
            if x or y:
                hugerivet(bits, (x * 1.1, y * 1.1, -8.6), Z, 0.55)
    # ---- the gearbox: a squat six sided bastion with thick bands
    p.loft("Primary", FLAT, [octa(-8.8, 4.8), octa(-8.0, 5.6), octa(-4.0, 5.6), octa(-2.4, 4.2)])
    p.loft("Hardware", FLAT, [octa(-6.6, 5.75), octa(-5.6, 5.75)])
    for z0 in (-8.1, -4.6):
        p.loft("Secondary", FLAT, [octa(z0, 5.75), octa(z0 + 0.15, 6.0), octa(z0 + 0.65, 6.0), octa(z0 + 0.8, 5.75)])
    p.loft("Accent", FLAT, [octa(-3.75, 5.75), octa(-3.5, 5.6)])
    for i in range(6):
        a = TAU * i / 6
        # an armor door with a slit on each face, and huge rivets round it
        out = P3(a + math.pi / 6, 1)
        side = P3(a + math.pi / 6 + math.pi / 2, 1)
        f = face(P3(a + math.pi / 6, 4.95, -6.0), side, Z, out)
        stack(p, f, box(-2.2, -1.9, 2.2, 1.9, 0.6), ("Secondary", "Primary"), 0.45, 0.45, 0)
        p.slab("Hardware", f @ Matrix.Translation((0, 0.2, 0.95)), box(-1.0, -0.22, 1.0, 0.22, 0.15), 0.1, 0.03)
        for u in (-1.35, 1.35):
            for v in (-1.0, 1.0):
                hugerivet(bits, f @ Vector((u, v, 0.9)), out, 0.36)
        # a buttress rib at every corner, out to the foot
        e = P3(a, 1)
        buttress(p, P3(a, 5.3, -9.0), P3(a, 11.6, -9.0), Z, 6.0, 1.3)
        p.slab("Secondary", frame(P3(a, 10.9, -9.7), e, P3(a + math.pi / 2, 1)), box(-1.1, -1.2, 1.5, 1.2, 0.4), 0.9, 0.2)
        hugerivet(bits, P3(a, 11.4, -8.8), Z, 0.55)
    # ---- shock absorbers that hold up the swash plate
    for i in range(3):
        a = TAU * i / 3 + math.pi / 6
        absorber(p, P3(a, 8.0, -6.6), P3(a, 5.0, -0.6), 0.85)
        p.slab("Primary", frame(P3(a, 5.3, -7.4), P3(a, 1), P3(a + math.pi / 2, 1)), box(0, -1.2, 3.4, 1.2, 0.3), 1.0, 0.2)
    keyring(p, (0, 0, -1.7), (0, 0, 1), 4.3, 1.3, 1.4, 8, "Secondary", 0.2)
    zring(p, "Primary", -0.9, -0.2, 2.2, 5.4, 0.18)
    zring(p, "Accent", -0.72, -0.38, 5.3, 5.55, 0.07)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    fb = b.node("boltfan", soft=0, ornament=True)
    post(f, "Hardware", (0, 0), -2.0, 6.0, 2.2, 20)
    zring(f, "Secondary", 0.0, 0.8, 2.0, 5.0, 0.18)
    for i in range(BLADES):
        a = TAU * i / BLADES
        place = Matrix.Rotation(a, 4, "Z")
        rod(f, place @ Vector((4.3, 2.6, 0.5)), place @ Vector((6.2, 3.4, HIGH - 1.1)), 0.36)
        with f.placed(place), fb.placed(place):
            blade(f, fb)
    # the turret: a thick drum, stepped roofs, vision slits and a cupola
    f.loft("Primary", FLAT, [octa(HIGH - 2.1, 5.4, 12), octa(HIGH - 1.5, 6.4, 12), octa(HIGH + 1.6, 6.4, 12), octa(HIGH + 2.4, 5.6, 12)])
    for z0 in (HIGH - 1.45, HIGH + 1.0):
        f.loft("Secondary", FLAT, [octa(z0, 6.5, 12), octa(z0 + 0.1, 6.75, 12), octa(z0 + 0.5, 6.75, 12), octa(z0 + 0.6, 6.5, 12)])
    for i in range(BLADES):
        a = TAU * (i + 0.5) / BLADES
        out, side = P3(a, 1), P3(a + math.pi / 2, 1)
        g = face(P3(a, 6.05, HIGH + 0.3), side, Z, out)
        stack(f, g, box(-2.1, -1.7, 2.1, 1.9, 0.5), ("Secondary", "Primary"), 0.45, 0.45, 0)
        f.slab("Hardware", g @ Matrix.Translation((0, 0.25, 0.95)), box(-1.0, -0.22, 1.0, 0.22, 0.15), 0.1, 0.03)
        for u in (-1.35, 1.35):
            for v in (-0.9, 1.1):
                hugerivet(fb, g @ Vector((u, v, 0.95)), out, 0.34)
    # merlons round the roof, like the top of a keep
    for i in range(BLADES):
        a = TAU * i / BLADES
        g = frame(P3(a, 5.55, HIGH + 2.3), P3(a, 1), P3(a + math.pi / 2, 1))
        f.slab("Secondary", g, box(-0.65, -1.25, 0.65, 1.25, 0.3), 1.7, 0.22)
        hugerivet(fb, P3(a, 5.55, HIGH + 4.0), Z, 0.45)
    hexa = [(v[0], v[1]) for v in octa(0, 4.4)]
    h = stack(f, frame((0, 0, HIGH + 2.4), X, Y), hexa, ("Secondary", "Primary"), 0.75, 0.8, 0)
    for v in octa(0, 3.6):
        hugerivet(fb, (v[0], v[1], HIGH + 3.2), Z, 0.62)
    z = HIGH + 2.4 + h
    keyring(f, (0, 0, z + 0.2), (0, 0, 1), 2.8, 0.8, 0.9, 6, "Secondary", 0.0, 24)
    spun(f, "Primary", (0, 0, z), (0, 0, z + 1.6), [(0, 2.3), (0.35, 2.25), (0.75, 1.6), (1, 0.8)], 16)
    zring(f, "Accent", z + 0.55, z + 0.8, 2.0, 2.4, 0.06, 24)
    hugerivet(fb, (0, 0, z + 1.55), Z, 0.75, "Secondary")
    return game(b, light={"Primary": 0.68, "Secondary": 0.65, "Accent": 0.8, "Detail": 0.75}, keep=("bolts", "boltfan"), spin=(0, 0))
