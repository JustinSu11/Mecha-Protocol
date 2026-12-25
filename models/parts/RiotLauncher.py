"""Tear Gasser: a police riot bazooka, one wide tube in a slotted white shield sleeve with a caged slanted magazine of fat gas grenades.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
MUZZLE = (0, 13.9, 1.6)
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9500

Z0 = 1.6  # the bore
V = Vector


def E(deg):
    a = math.radians(deg)
    return V((math.cos(a), 0, math.sin(a)))


def FR(at, out, along=Y):
    """A plane that looks `out`: u runs along `along`."""
    n = V(out).normalized()
    u = V(along)
    u = (u - n * u.dot(n)).normalized()
    return frame(at, u, n.cross(u))


def on(deg, d, y, z=Z0):
    """A plane on the round of the tube: u goes forward, v around."""
    return FR(E(deg) * d + V((0, y, z)), E(deg))


def prism(p, ch, f, pts, z0, z1):
    p.loft(ch, f, [[(u, v, z) for u, v in pts] for z in (z0, z1)])


def bar(p, ch, f, u0, v0, u1, v1, z0, z1):
    prism(p, ch, f, box(u0, v0, u1, v1), z0, z1)


def lathe(p, ch, prof, z=Z0, x=0.0, sides=14, turn=0.0, caps=True):
    """Turned around a line along y, from (y, r) points."""
    a = [TAU * i / sides + turn for i in range(sides)]
    p.loft(ch, FLAT, [[(x + math.cos(t) * r, y, z + math.sin(t) * r) for t in a] for y, r in prof], caps)


def ring(p, ch, prof, ri, z=Z0, x=0.0, sides=14, turn=0.0):
    """A thick ring along y: (y, r) along the outside, `ri` inside."""
    y0, y1 = prof[0][0], prof[-1][0]
    lathe(p, ch, [*prof, (y1, ri), (y0, ri), prof[0]], z, x, sides, turn, False)


def band(p, ch, y0, y1, r, ri, c=0.2, z=Z0, sides=14, turn=0.0, x=0.0):
    ring(p, ch, [(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], ri, z, x, sides, turn)


def bolt(p, at, n, r=0.34, ch="Detail"):
    a, n = V(at), V(n).normalized()
    spun(p, ch, a - n * 0.08, a + n * 0.26, [(0, r), (1, r * 0.75)], 6)


def bolts(p, f, pts, z, r=0.32):
    n = f.to_3x3() @ V((0, 0, 1))
    for u, v in pts:
        bolt(p, f @ V((u, v, z)), n, r)


def warn(p, f, w, h, z=0.0, n=None):
    """A black and yellow edge, w along u and h along v."""
    n = n or max(2, round(w / (h * 1.5)))
    bar(p, "Accent", f, -w / 2, -h / 2, w / 2, h / 2, z - 0.1, z + 0.14)
    s = w / n
    for i in range(n):
        x = -w / 2 + s * i + 0.04
        prism(p, "Primary", f, [(x, -h / 2 + 0.03), (x + s * 0.45, -h / 2 + 0.03), (x + s * 0.93, h / 2 - 0.03), (x + s * 0.48, h / 2 - 0.03)], z + 0.08, z + 0.3)


def hinge(p, f, u, v, w=1.6, r=0.34, z=0.25):
    """Three knuckles on a pin, lying along u."""
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = u - w / 2 + w / 3 * i
        spun(p, ch, f @ V((a + 0.03, v, z)), f @ V((a + w / 3 - 0.03, v, z)), [(0, r), (1, r)], 8)


def shield(p, f, w, h, t=0.5, rim=True, hinges=True, stripe=True, ch="Secondary", pad="Primary", studs=True):
    """A riot shield plate with cut corners, w along u and h along v: a dark rim, a raised pad, hex bolts, hinges, a warning edge."""
    a, b = w / 2, h / 2
    c = min(w, h) * 0.22
    if rim:
        p.slab("Hardware", f @ Matrix.Translation((0, 0, -0.2)), box(-a - 0.22, -b - 0.22, a + 0.22, b + 0.22, c), 0.3, 0.06)
    p.slab(ch, f, box(-a, -b, a, b, c), t, 0.14)
    if stripe:
        sh = min(0.9, h * 0.24)
        warn(p, f @ Matrix.Translation((0, -b + sh / 2 + 0.18, 0)), w - 2 * c, sh, t)
    if pad:
        p.slab(pad, f @ Matrix.Translation((0, 0, t - 0.04)), box(-a * 0.55, -b * 0.12, a * 0.55, b * 0.4, min(a, b) * 0.14), 0.22, 0.06)
    if studs:
        bolts(p, f, [(sx * (a - 0.45), sy * (b - 0.45)) for sx in (-1, 1) for sy in ((1,) if stripe else (-1, 1))], t)
    if hinges:
        for s in (-1, 1):
            hinge(p, f, s * a * 0.45, b + 0.15, min(1.6, w * 0.26))


def mesh(p, f, w, h, nx, ny, z=0.5, t=0.22):
    """A steel mesh guard: a dark tube frame, thin steel wires and four bolted feet. w along u, h along v."""
    a, b = w / 2, h / 2
    for v in (-b, b):
        bar(p, "Hardware", f, -a - 0.2, v - 0.2, a + 0.2, v + 0.2, z - 0.2, z + 0.22)
    for u in (-a, a):
        bar(p, "Hardware", f, u - 0.2, -b + 0.2, u + 0.2, b - 0.2, z - 0.18, z + 0.2)
    for i in range(1, nx):
        u = -a + i * w / nx
        bar(p, "Detail", f, u - t / 2, -b, u + t / 2, b, z - 0.12, z + 0.08)
    for i in range(1, ny):
        v = -b + i * h / ny
        bar(p, "Detail", f, -a, v - t / 2, a, v + t / 2, z, z + 0.3)
    for u in (-a, a):
        for v in (-b, b):
            bar(p, "Hardware", f, u - 0.4, v - 0.4, u + 0.4, v + 0.4, -0.15, z + 0.26)
            bolts(p, f, [(u, v)], z + 0.26, 0.28)


def rod(p, ch, a, b, r, sides=6):
    spun(p, ch, a, b, [(0, r), (1, r)], sides)


def clampy(p, y, x, z, r, long=0.8, ch="Detail", sides=8):
    lathe(p, ch, [(y - long / 2, r * 0.8), (y - long / 2 + 0.14, r), (y + long / 2 - 0.14, r), (y + long / 2, r * 0.8)], z, x, sides)


def rambar(p, deg, d, y0, y1, r=0.42, z=Z0, sleeves=(), feet=2.6):
    """A tube ram bar along the gun, bent into it at both ends, with clamps and yellow sleeves."""
    e = E(deg)
    at = lambda y, k: e * k + V((0, y, z))  # noqa: E731
    pts = [at(y0 - 0.5, feet), at(y0 + 0.5, d), at(y1 - 0.5, d), at(y1 + 0.5, feet)]
    for a, b in zip(pts, pts[1:]):
        rod(p, "Hardware", a, b, r)
    c = e * d + V((0, 0, z))
    for y in (y0 + 0.6, y1 - 0.6):
        clampy(p, y, c.x, c.z, r * 1.55)
    for y in sleeves:
        clampy(p, y, c.x, c.z, r * 1.5, 1.3, "Accent")
        clampy(p, y, c.x, c.z, r * 1.62, 0.36, "Primary")


def grenade(p, a, b, r, nose="Secondary", sides=14):
    """A fat gas grenade from a to b: a yellow case with a rim, a black band and a blunt nose."""
    a, b = V(a), V(b)
    spun(p, "Accent", a, a.lerp(b, 0.58), [(0, r), (0.16, r), (0.2, r * 0.82), (0.32, r * 0.82), (0.36, r * 0.95), (1, r * 0.95)], sides)
    spun(p, "Primary", a.lerp(b, 0.55), a.lerp(b, 0.68), [(0, r), (1, r)], sides)
    spun(p, nose, a.lerp(b, 0.66), b, [(0, r * 0.95), (0.45, r * 0.86), (0.8, r * 0.58), (1, r * 0.3)], sides)


def bearing(p, inner, z=0.0, y=0.0, r=2.5):
    """The round black bearing on both sides, with a steel ring, a yellow hex cap and bolts."""
    for s in (1, -1):
        spun(p, "Hardware", (s * inner, y, z), (s * 5.9, y, z), [(0, r * 0.82), (1, r * 0.82)], 14)
        spun(p, "Primary", (s * 5.5, y, z), (s * 6.7, y, z), [(0, r * 0.92), (0.2, r), (0.85, r), (1, r * 0.9)], 14)
        spun(p, "Detail", (s * 6.55, y, z), (s * 6.85, y, z), [(0, r * 0.66), (1, r * 0.6)], 14)
        spun(p, "Accent", (s * 6.75, y, z), (s * 7.0, y, z), [(0, r * 0.36), (1, r * 0.3)], 6)
        for i in range(6):
            t = TAU * i / 6
            bolt(p, (s * 6.66, y + math.cos(t) * r * 0.82, z + math.sin(t) * r * 0.82), (s, 0, 0), 0.26)


def bore(p, floor, lip, ri, z=Z0, sides=14):
    """The open mouth: a dark liner down to a floor, and a steel lip."""
    ring(p, "Primary", [(floor, ri + 0.35), (lip - 0.35, ri + 0.35)], ri, z, sides=sides)
    lathe(p, "Primary", [(floor - 0.3, ri + 0.2), (floor + 0.1, ri + 0.2)], z, sides=sides)
    band(p, "Detail", lip - 0.45, lip, ri + 0.55, ri - 0.06, 0.14, z, sides)


def build():
    b = Remake("RiotLauncher", (14, 28, 14), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    p.bevel = 0
    turn = math.pi / 8  # flat faces on top, below and on the sides

    # ---- the one tube, dark from end to end
    lathe(p, "Hardware", [(-12.4, 2.7), (8.0, 2.7)])

    # ---- the back: a flared nozzle with a warning ring, and a white collar
    ring(p, "Primary", [(-14.0, 3.7), (-13.5, 4.0), (-11.9, 2.9)], 2.2, sides=8, turn=turn)
    band(p, "Accent", -13.75, -13.2, 4.3, 3.3, 0.14, sides=8, turn=turn)
    lathe(p, "Primary", [(-12.5, 2.3), (-12.3, 2.3)])
    for i in range(8):
        a = E(45 * i)
        bolt(p, a * 3.0 + V((0, -14.0, Z0)), (0, -1, 0), 0.3)
        if i % 2 == 0:
            prism(p, "Primary", on(45 * i, 3.93, -13.47), box(-0.3, -0.75, 0.3, 0.75), -0.1, 0.22)
    band(p, "Secondary", -12.0, -10.7, 4.0, 2.5, 0.3, sides=8, turn=turn)
    band(p, "Hardware", -10.75, -10.2, 3.5, 2.5, 0.1, sides=8, turn=turn)

    # ---- the receiver: a black eight sided body under four hinged white shields
    band(p, "Primary", -10.3, -2.6, 3.45, 2.5, 0.3, sides=8, turn=turn)
    for a in (0, 90, 180):
        f = on(a, 3.35, -6.45)
        shield(p, f, 6.6, 2.9, 0.5, hinges=True, stripe=a != 90, pad="Primary")
        for u in (-1.4, 0, 1.4):
            bar(p, "Detail", f, u - 0.3, 0.05, u + 0.3, 0.55, 0.4, 0.82)
    for a in (45, 135, 225, 315):
        rambar(p, a, 4.25, -11.3, -2.2, 0.42, sleeves=(-8.2, -5.0))

    # ---- the bearing collar, round the middle
    band(p, "Primary", -2.7, -1.9, 4.1, 2.5, 0.25, sides=8, turn=turn)
    band(p, "Secondary", -1.95, 1.95, 3.8, 2.5, 0.2, sides=8, turn=turn)
    band(p, "Primary", 1.9, 2.7, 4.1, 2.5, 0.25, sides=8, turn=turn)
    for a in (45, 135, 225, 315):
        f = on(a, 3.5, 0)
        p.slab("Primary", f, box(-1.6, -0.9, 1.6, 0.9, 0.3), 0.3, 0.08)
        bolts(p, f, [(-0.95, 0), (0.95, 0)], 0.3, 0.34)
    for a in (90, 270):
        f = on(a, 3.5, 0)
        p.slab("Hardware", f, box(-1.45, -0.95, 1.45, 0.95, 0.3), 0.32, 0.08)
        for u in (-0.6, 0.0, 0.6):
            bar(p, "Primary", f, u - 0.17, -0.65, u + 0.17, 0.65, 0.25, 0.5)
        bolts(p, f, [(-1.1, 0), (1.1, 0)], 0.32, 0.28)
    for s in (1, -1):
        f = FR((s * 3.4, 0, 0.0), (s, 0, 0))
        p.slab("Hardware", f, box(-2.6, -2.5, 2.6, 2.7, 0.9), 0.9, 0.2)
    bearing(p, 3.6, r=2.5)

    # ---- the slotted sleeve: four white shields full of holes, black corners, ribs behind the holes
    for y in (4.2, 6.2):
        band(p, "Detail", y, y + 0.55, 3.1, 2.6, 0.12)
    for a in (0, 90, 180, 270):
        f = on(a, 3.2, 6.0)
        for v in (-1.35, 1.35):
            p.slab("Secondary", f @ Matrix.Translation((0, v, 0)), box(-3.5, -0.48, 3.5, 0.48, 0.2), 0.62, 0.12)
        for u in (-3.05, -1.02, 1.02, 3.05):
            bar(p, "Secondary", f, u - 0.42, -0.95, u + 0.42, 0.95, 0.05, 0.46)
            for v in (-1.35, 1.35):
                bolts(p, f, [(u, v)], 0.62, 0.3)
    for a in (45, 135, 225, 315):
        f = on(a, 3.15, 6.0)
        bar(p, "Primary", f, -3.8, -0.75, 3.8, 0.75, 0, 0.55)
        for u in (-2.1, 2.1):
            p.slab("Accent", f @ Matrix.Translation((u, 0, 0.45)), box(-0.45, -0.95, 0.45, 0.95, 0.2), 0.34, 0.08)
            bolts(p, f, [(u, 0)], 0.79, 0.3)

    # ---- the mouth: a thick white ring with warning blocks, and the deep bore
    band(p, "Hardware", 9.6, 10.6, 3.9, 2.6, 0.2, sides=8, turn=turn)
    band(p, "Secondary", 10.5, 13.3, 4.25, 3.0, 0.4, sides=8, turn=turn)
    band(p, "Primary", 13.2, 13.75, 4.05, 2.9, 0.16, sides=8, turn=turn)
    bore(p, 7.9, 14.0, 2.55)
    for i in range(8):
        a = E(45 * i)
        bolt(p, a * 3.45 + V((0, 13.75, Z0)), (0, 1, 0), 0.34)
        f = on(45 * i, 4.25 * math.cos(turn), 11.9)
        if i % 2:
            warn(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.7, 1.9, 0.02, 2)
        else:
            p.slab("Primary", f, box(-0.8, -0.7, 0.8, 0.7, 0.25), 0.25, 0.07)
            bolts(p, f, [(-0.35, 0), (0.45, 0)], 0.25, 0.28)

    # ---- the slanted magazine: three fat grenades in a caged frame
    p.slab("Primary", frame((-2.1, 0, 0), (0, 1, 0), (0, 0, 1)), [(-9.9, -2.4), (-3.1, -2.4), (-3.3, -1.1), (-9.8, -1.1)], 4.2, 0.3)
    for y, z in ((-5.3, -3.2), (-4.6, -5.55)):
        grenade(p, (0, y - 2.6, z), (0, y + 3.0, z), 1.13)
    p.slab("Primary", frame((-1.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(-8.9, -4.55), (-4.1, -4.55), (-4.1, -4.2), (-8.9, -4.2)], 3.0, 0.08)
    for s in (1, -1):
        for pts in (
            [(-10.0, -2.0), (-8.9, -2.0), (-7.8, -6.9), (-8.9, -6.9)],
            [(-4.9, -2.0), (-4.0, -2.0), (-2.9, -6.9), (-3.8, -6.9)],
        ):
            out = pts
            side2 = frame((s * 1.35, 0, 0), (0, 1, 0), (0, 0, 1))
            prism(p, "Hardware", side2, out, *((0, 0.6) if s > 0 else (-0.6, 0)))
        flat = frame((s * 1.75, 0, 0), (0, 1, 0), (0, 0, 1))
        prism(p, "Detail", flat, [(-9.3, -4.55), (-3.4, -4.55), (-3.4, -4.2), (-9.3, -4.2)], *((-0.15, 0.36) if s > 0 else (-0.36, 0.15)))
        for y, z in ((-9.35, -2.6), (-4.3, -2.6), (-8.4, -6.3), (-3.3, -6.3)):
            bolt(p, (s * 1.95, y, z), (s, 0, 0), 0.34)
    base = frame((-2.0, 0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Primary", base, [(-9.0, -6.75), (-1.3, -6.75), (-1.5, -6.45), (-9.0, -6.45)], 4.0, 0.1)
    for s in (1, -1):
        warn(p, FR((s * 2.06, -5.2, -6.63), (s, 0, 0)), 6.6, 0.55, 0.05, 6)

    # under the floor: a raised hinged hatch between two cross ribs, corner bolts, a warning edge at the front
    under = FR((0, -5.55, -6.75), (0, 0, -1))  # u forward, v sideways
    p.slab("Secondary", under, box(-1.9, -1.45, 1.9, 1.45, 0.4), 0.1, 0.04)
    for v in (-0.55, 0.05, 0.65):
        bar(p, "Primary", under, -0.6, v - 0.16, 0.6, v + 0.16, 0.0, 0.25)
    for u in (-0.95, 0.95):
        hinge(p, under, u, 1.6, 1.2, 0.17, 0.08)
        bar(p, "Detail", under, u - 0.3, -1.35, u + 0.3, -0.95, 0.1, 0.25)
    for u in (-2.35, 2.35):
        bar(p, "Hardware", under, u - 0.28, -1.95, u + 0.28, 1.95, -0.1, 0.25)
        for v in (-1.45, 1.45):
            bolt(p, under @ V((u, v, 0.05)), (0, 0, -1), 0.3)
    for u in (-3.05,):
        for v in (-1.45, 1.45):
            bolt(p, under @ V((u, v, 0)), (0, 0, -1), 0.32)
    warn(p, FR((0, -2.1, -6.75), (0, 0, -1), (1, 0, 0)), 3.6, 0.85, -0.06, 4)

    # ---- the sight: a boxed optic on two posts, with a lens and a guard bar
    for y in (-8.4, -5.0):
        p.slab("Hardware", FR((0, y, 4.7), (0, 0, 1)), box(-0.45, -0.7, 0.45, 0.7, 0.2), 0.8, 0.1)
    lathe(p, "Primary", [(-9.0, 0.7), (-8.7, 0.85), (-4.7, 0.85), (-4.4, 1.05), (-3.7, 1.05)], 6.0, sides=10)
    lathe(p, "Detail", [(-3.75, 0.72), (-3.55, 0.66)], 6.0, sides=10)
    for y in (-7.9, -5.6):
        lathe(p, "Secondary", [(y - 0.45, 0.98), (y + 0.45, 0.98)], 6.0, sides=10)
    lathe(p, "Accent", [(-6.95, 0.93), (-6.55, 0.93)], 6.0, sides=10)

    return b
