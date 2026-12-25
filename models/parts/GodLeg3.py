"""Gatekeeper: two great wings of pearl and silver stand on the shin like the leaves of an open gate, with blue light behind them.

The layered flight feathers follow a bird's wing (https://en.wikipedia.org/wiki/Flight_feather), the knee's lock plate and the
barred shin the great doors of a city gate (https://en.wikipedia.org/wiki/City_gate). The bent mech leg follows the two-legged mechs
of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and
MechWarrior Online (https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1),
ankle (0,-2.6,-18), sole z = -25."""

from parts.GodLeg import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#e6ebf0",  # pearl
    Secondary="#3d6cae",  # gate blue
    Accent="#97a6bc",  # silver
    Hardware="#1a1c21",
    Detail="#646c7a",
    Glow="#2eb4ff",
)
GLOW = "#2eb4ff"
PLAIN = 10400
MESHES = meshes()


def deep_blue(glow):
    steps = [(0.0, 0.08, 0.35), (0.01, 0.3, 0.75), (0.08, 0.6, 1.0), (0.4, 0.85, 1.0), (0.85, 0.98, 1.0)]

    def shown(at):
        q = V(at)
        return steps, 0.55 + 0.4 * noise.noise(q * 0.5) + 0.25 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))

    return lit(glow, shown)


SHADES = {f"Glow.{cap}": deep_blue(GLOW) for cap in ("Thigh", "Shin", "Foot")}


def feather(p, line, wide, s, x_deep=0.3, channel="Primary", inlay="Secondary", quill=True, bolt=True):
    """One flight feather: a pointed pearl blade with a silver edge, a blue vane and a silver quill."""
    blade = Blade(line, wide, Xv * s, [x_deep * 0.4, x_deep, x_deep, x_deep * 0.4], 0.55, 0.6, 6)
    blade.sheet(p.main, channel, keel=0.12, across=4)
    blade.rim(p, "Accent", 0.37)
    blade.sheet(p.far, inlay, 0.2, 0.82, -0.56, -0.08, 0.27, 0.5, across=1, steps=3)
    if quill:
        pipe(p.far, "Accent", [blade.at(0.08 + 0.82 * i / 2, 0.1, 0.22) for i in range(3)], 0.2, 3, 1)
    for k in range(4):  # barbs
        t = 0.3 + 0.13 * k
        pipe(p.trim, "Accent", [blade.at(t, 0.14, 0.14), blade.at(t + 0.09, 0.75, 0.12)], 0.11, 6, 1)
    if bolt:
        gem(p, blade.at(0.14, 0.25, 0.25), blade.normal(0.14, 0.25), 0.34)
    for t in (0.3, 0.55):  # the back: two silver ribs
        blade.sheet(p.trim, "Accent", t - 0.025, t + 0.025, -0.8, 0.8, -0.74, 0.26, across=3, steps=1)
    return blade


def thigh(p):
    mount(p)
    drum(p, HIP, 3.9, 2.9)
    bones(p, HIP, KNEE, 1.6)
    core(p, (0, -0.3, 17.0), (0, 2.0, 5.4), [1.0, 2.0, 2.1, 1.8, 1.0], sides=6)
    front = Blade([(0, 1.2, 23.0), (0, 2.9, 17.0), (0, 3.4, 10.6), (0, 3.5, 4.6)], [1.6, 3.1, 3.6, 2.4], Yv, [1.3, 2.4, 2.7, 1.5], 0.75, 0.85)
    petal(p, front)
    gem(p, front.at(0.7, 0, 0.5), front.normal(0.7, 0), 1.1)
    for u in (-0.73, 0.73):
        front.vent(p, 0.45, u, 4, 0.14, 0.055)
        front.studs(p, (0.2, 0.32, 0.62, 0.8), (u,), 0.3)
    front.sheet(p.far, "Accent", 0.555, 0.605, -1.06, 1.06, 0.8, 0.6, across=4, steps=1)  # a silver band across
    front.studs(p, (0.58,), (-0.8, 0.8), 0.3, "Primary", 0.75)
    for t in (0.45, 0.3):
        front.hatch(p, t, 0, 0.05, 0.26, "Primary", 0.75)
    for s in (-1, 1):
        rod(p, (s * 1.5, 1.0, 15.0), front.at(0.6, s * 0.4, -0.5), 0.4)
        rod(p, (s * 1.5, 2.0, 7.8), front.at(0.22, s * 0.35, -0.5), 0.4)
        # A small folded wing on each flank of the thigh: three feathers that fall to the back.
        for i in range(3):
            z, x = 21.6 - i * 4.4, 2.9 + i * 0.12
            feather(p, [(s * x, 1.0 + i * 0.6, z), (s * (x + 0.55), -1.8 + i * 0.5, z - 1.6), (s * (x + 0.5), -4.0 + i * 0.6, z - 4.4), (s * x, -5.6 + i * 0.9, z - 7.6)],
                    [0.15, 1.05, 1.4, 1.0], s, 0.3, "Primary" if i != 1 else "Secondary", "Secondary" if i != 1 else "Primary", True, i != 1)
            lug(p, (s * 1.3, -0.6 + i * 0.6, z - 1.2), (s * (x + 0.3), -0.8 + i * 0.6, z - 1.2), 0.55)
    # The ram behind.
    lug(p, (-2.2, -3.2, 15.0), (2.2, -3.2, 15.0), 0.8)
    for s in (-1, 1):
        ram(p, (s * 1.1, -3.2, 15.0), (s * 1.1, -1.2, 3.8), 0.75)
        hose(p, [(s * 1.9, -1.9, 20.6), (s * 2.3, -3.6, 17.6), (s * 2.6, -3.7, 10.0), (s * 2.0, -1.2, 4.4)], 0.32)
    lug(p, (-2.4, -1.2, 3.8), (2.4, -1.2, 3.8), 0.75)
    rod(p, (0, -3.2, 15.0), HIP + V((0, 0.2, -1.0)), 0.6)


def keyplate(p, at):
    """The knee guard: a pointed lock plate with a lit keyhole."""
    at = V(at)

    def shape(k, y):
        return [(at.x + x * k, at.y + y, at.z + z * k) for x, z in ((0, -3.6), (2.3, -1.4), (2.5, 1.6), (1.3, 3.0), (0, 3.9), (-1.3, 3.0), (-2.5, 1.6), (-2.3, -1.4))]

    p.main.loft("Primary", FLAT, [shape(1.0, -0.4), shape(1.0, 0.45), shape(0.86, 0.8)])
    edge = shape(0.97, 0.55)
    pipe(p.far, "Accent", edge + edge[:1], 0.34, 4, 1)
    pipe(p.trim, "Accent", edge + edge[:1], 0.37, 8, 1)
    p.far.loft("Secondary", FLAT, [shape(0.68, 0.5), shape(0.62, 1.05)])
    turned(p, "Glow", at + V((0, 0.9, 0.7)), at + V((0, 1.5, 0.7)), [(0, 0.8), (1, 0.65)], 10, 24)
    p.far.slab("Glow", face(at + V((0, 0.9, -0.2)), X, Z, Y), [(-0.6, -1.7), (0.6, -1.7), (0.28, 0.4), (-0.28, 0.4)], 0.5, 0.1)
    ring_pts = [at + V((math.cos(TAU * i / 10) * 1.05, 1.3, 0.7 + math.sin(TAU * i / 10) * 1.05)) for i in range(11)]
    pipe(p.far, "Accent", ring_pts, 0.22, 3, 1)
    for x, z in ((-1.75, 1.3), (1.75, 1.3), (-1.55, -1.1), (1.55, -1.1), (0, 2.85)):
        stud(p, at + V((x, 0.85, z)), (0, 1, 0), 0.26, "Primary")


def wing(p, s):
    """A great wing on one flank: a silver arm from the ankle to over the knee, five flight feathers and a row of coverts, with a
    sheet of blue light behind them."""

    def P(x, y, z):
        return (s * x, y, z)

    # The light behind the feathers.
    glow = Blade([P(3.2, -0.4, -15.0), P(3.6, -0.6, -9.0), P(3.8, -0.7, -2.0), P(3.8, 0.6, 6.5)], [0.6, 2.7, 2.6, 0.3], Xv * s, [0.1, 0.1, 0.1, 0.1], 0.4, 0.3, 8)
    glow.sheet(p.main, "Glow", across=3)
    for t in (0.16, 0.33, 0.5, 0.67, 0.84):  # silver ribs across the light
        glow.sheet(p.far, "Accent", t - 0.018, t + 0.018, -1.1, 1.1, 0.18, 0.76, across=3, steps=1)
    # Flight feathers: the outer ones lie on top.
    feather(p, [P(3.4, 0.4, -16.6), P(4.6, 1.5, -9.0), P(4.9, 3.0, 1.0), P(5.0, 3.0, 6.6), P(4.6, 2.3, 11.8)], [0.5, 1.05, 1.15, 0.9, 0.1], s, 0.3)
    feather(p, [P(3.5, -0.4, -16.2), P(4.6, -0.1, -9.0), P(5.16, 0.5, -1.0), P(4.85, -0.3, 8.8)], [0.5, 1.15, 1.15, 0.1], s, 0.3, "Secondary", "Primary")
    feather(p, [P(3.4, -0.9, -15.6), P(4.45, -2.0, -9.4), P(4.68, -2.7, -2.5), P(4.6, -3.8, 4.6)], [0.5, 1.1, 1.1, 0.1], s, 0.3)
    feather(p, [P(3.3, -1.3, -15.2), P(4.1, -3.5, -10.6), P(4.28, -4.8, -6.0), P(4.2, -6.2, -0.6)], [0.5, 1.0, 0.9, 0.1], s, 0.3, "Secondary", "Primary")
    feather(p, [P(3.2, -1.6, -15.6), P(3.7, -4.0, -14.0), P(3.85, -5.8, -11.6), P(3.7, -7.2, -7.8)], [0.4, 0.85, 0.75, 0.1], s, 0.3)
    # The arm along the front edge.
    arm = [P(3.2, 0.9, -17.0), P(4.7, 3.3, -9.0), P(5.25, 4.0, -0.5), P(5.2, 3.9, 6.0), P(4.6, 2.7, 11.6)]
    pipe(p.far, "Accent", arm, lambda t: 0.62 - 0.3 * t, 6, 1)
    pipe(p.trim, "Accent", arm, lambda t: 0.65 - 0.3 * t, 12, 5)
    path = curve([V(q) for q in arm], 6)
    for i in (3, 8, 13, 18):
        d = (path[i + 1] - path[i - 1]).normalized()
        turned(p, "Detail", path[i] - d * 0.45, path[i] + d * 0.45, [(0, 0.66), (0.2, 0.84), (0.8, 0.84), (1, 0.66)], 6, 16)
        gem(p, path[i] + V((s * 0.55, 0, 0)), (s, 0, 0), 0.32)
    # Where the arm and the feathers are bolted to the leg.
    for z, y, x in ((-9.0, 0.2, 4.4), (-3.6, 1.0, 4.9), (-15.2, -0.6, 3.6)):
        lug(p, (s * 1.3, y, z), (s * x, y, z), 0.7)


def shin(p):
    drum(p, KNEE, 3.2, 2.55)
    bones(p, KNEE, ANKLE + V((0, 0, 0.4)), 1.45)
    keyplate(p, (0, 5.3, 0.9))
    for s in (-1, 1):
        rod(p, KNEE + V((s * 1.7, 0.6, 0.6)), (s * 1.3, 5.2, 1.6), 0.5)
    core(p, (0, 2.2, -3.2), (0, -0.8, -16.2), [1.3, 2.0, 2.3, 2.0, 1.3], sides=6)
    # The gate's leaf in front of the shin, with two bars across and light between them.
    front = Blade([(0, 3.8, -2.4), (0, 3.3, -7.0), (0, 1.3, -12.6), (0, -0.7, -17.0)], [1.5, 2.2, 2.3, 1.7], Yv, [1.1, 2.0, 1.9, 1.5], 0.7, 0.7)
    petal(p, front, "Secondary", True, (0.3, 0.68))
    for t in (0.22, 0.5, 0.78):
        front.sheet(p.far, "Accent", t - 0.035, t + 0.035, -1.05, 1.05, 0.75, 0.55, across=4, steps=1)
        front.studs(p, (t,), (-0.8, 0.8), 0.3, "Primary", 0.7)
    for t in (0.36, 0.64):
        gem(p, front.at(t, 0, 0.55), front.normal(t, 0), 0.62)
    for s in (-1, 1):
        wing(p, s)
        hose(p, [KNEE + V((s * 2.2, -2.2, -1.0)), V((s * 2.4, -2.4, -6.4)), V((s * 2.2, -4.0, -11.6)), ANKLE + V((s * 1.8, -1.9, 1.0))], 0.3)
    # The ram behind the shin.
    lug(p, (-2.2, -2.8, -3.8), (2.2, -2.8, -3.8), 0.75)
    ram(p, (0, -3.2, -3.8), (0, -4.8, -15.0), 0.95)
    lug(p, (-2.2, -4.8, -15.0), (2.2, -4.8, -15.0), 0.75)
    rod(p, (0, -4.8, -15.0), ANKLE + V((0, -0.4, 0.2)), 0.7)
    rod(p, (0, 0.0, -2.4), (0, -3.2, -3.8), 0.65)


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.7)), 2.62, 1.8)
    core(p, (0, -2.4, -20.6), (0, 0.6, -22.2), [1.1, 1.6, 1.0], cage=False)
    # The long front toe and the thin high heel.
    toe(p, (0, -0.8, -21.0), (0, 3.4, -21.8), (0, 6.6, -23.6), 2.5)
    toe(p, (0, -3.0, -20.8), (0, -5.0, -21.9), (0, -5.9, -23.8), 1.4)
    for s in (-1, 1):
        # A winglet at the ankle.
        for i, (y, z, wide) in enumerate(((-5.9, -18.6, 1.15), (-5.8, -21.4, 1.3))):
            x = 3.5 + i * 0.45
            blade = Blade([(s * x, 0.2 - i * 0.2, -20.6 - i * 0.7), (s * (x + 0.45), -3.2, z - 0.7), (s * (x + 0.4), y, z)], [wide, wide, 0.12], Xv * s, [0.15, 0.35, 0.15], 0.6, 0.5, 6)
            blade.sheet(p.main, "Primary" if i == 0 else "Secondary", keel=0.12)
            blade.rim(p, "Accent", 0.3)
            inlay = "Secondary" if i == 0 else "Primary"  # the same stripe and quills as on the wing's feathers
            blade.sheet(p.far, inlay, 0.14, 0.76, -0.6, -0.1, 0.27, 0.5, across=1, steps=4)
            pipe(p.far, "Accent", [blade.at(0.08 + 0.82 * j / 3, 0.1, 0.22) for j in range(4)], 0.2, 3, 1)
            for k in range(3):
                t = 0.28 + 0.18 * k
                pipe(p.far, "Accent", [blade.at(t, 0.14, 0.14), blade.at(t + 0.09, 0.75, 0.12)], 0.16, 3, 1)
        lug(p, (s * 1.4, -1.0, -20.4), (s * 4.2, -1.0, -20.5), 0.6)
        gem(p, (s * 4.45, -1.0, -20.5), (s, 0, 0), 0.6)
    instep = Blade([(0, -1.0, -18.8), (0, 1.0, -19.7), (0, 3.0, -21.3)], [1.9, 1.7, 0.8], (0, 0.7, 0.75), [0.4, 0.5, 0.3], 0.55, 0.8, 6)
    instep.sheet(p.main, "Primary", keel=0.25)
    instep.rim(p, r=0.3)
    gem(p, instep.at(0.55, 0, 0.3), instep.normal(0.55, 0), 0.55)
    sole(p, ((3.0, 2.3), (-1.4, 3.1)), 2.3, -24.1)


def build():
    return make("GodLeg3", PAINTS, MESHES, thigh, shin, foot)
