"""Street thruster. A hot-rod jet: vented cobalt covers with twin stripes, side pipes, a chrome nozzle with heat tint. The mech is at +y, the flame goes to -y."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 14000


def build():
    # Street thruster: a hot-rod jet. Four vented cobalt cowls with twin stripes, side pipes with V-bands, coil-overs, a chrome nozzle with heat tint
    b = Remake("StreetThruster", (12, 20, 12), STREET, MESHES)
    look3(b)
    p = b.main
    whole = b.node("keep", soft=0)  # the stripes and the chrome bell, which the game model keeps smooth

    def lathe(ch, prof, n=40):
        tube(whole, ch, prof, n)

    # ---- mount plate: dark square, cobalt face frame, flush bolts in the corners
    def plate(ch, y0, y1, d, c):
        p.slab(ch, frame((0, y1, 0), X, Z), box(-d, -d, d, d, c), y1 - y0, 0.14)  # grows toward -y

    plate("Hardware", 9.35, 9.7, 5.2, 1.3)
    for u, v in ((0.45, 4.4), (4.4, 0.45)):
        p.slab("Detail", frame((0, 10.0, 0), X, Z), box(-u, -v, u, v, 0.2), 0.35, 0.08)
    hoop(p, "Accent", 9.6, 10.0, 1.6, 2.5, 0.12, 36)
    plate("Hardware", 8.5, 9.4, 5.75, 1.6)
    plate("Primary", 8.1, 8.55, 4.9, 1.4)
    for x, z in ((-4.7, -3.0), (-4.7, 3.0), (4.7, -3.0), (4.7, 3.0), (-3.0, 4.7), (3.0, 4.7), (-3.0, -4.7), (3.0, -4.7)):
        flush(p, (x * 1.02, 8.48, z * 1.02), (0, -1, 0), 0.32)
    # ---- the engine body
    spun(p, "Hardware", (0, 8.2, 0), (0, -5.2, 0), [(0, 3.4), (0.04, 2.9), (0.9, 2.9), (0.93, 3.5), (1, 3.5)], 36)
    for y in (6.6, 5.9, 5.2):
        hoop(p, "Detail", y, y + 0.34, 2.8, 3.45, 0.1, 36)
    # ---- the collar: four cobalt cowls, top and bottom with the twin stripe, the sides louvred
    COWL = [(-3.6, 4.15), (-2.6, 4.75), (2.8, 4.75), (4.2, 3.75)]
    for mid, half in ((90, 33), (270, 33), (0, 27), (180, 27)):
        skin(p, "Primary", COWL, mid - half, mid + half, 0.34, 0, seg=8)
        for y0, y1 in ((-3.75, -3.15), (2.6, 3.0)):
            skin(p, "Accent", COWL, mid - half - 1.5, mid + half + 1.5, 0.2, 0.28, y0=y0, y1=y1, seg=8)
        for d in (-half + 5, half - 5):
            a = math.radians(mid + d)
            n = Vector((math.cos(a), 0, math.sin(a)))
            for y in (-2.3, 2.1):
                flush(p, n * 5.05 + Vector((0, y, 0)), n, 0.2)
    for mid in (90, 270):
        twin(whole, COWL, mid, 0.34, y0=-3.15, y1=2.6, w=8.5)
        twin(whole, COWL, mid, 0.34, y0=3.0, y1=4.2, w=8.5)
    for s in (1, -1):
        louvres(p, frame((s * 5.0, 0.1, -0.75), (0, s, 0), Z), 4.8, 2.4, 3)
        twin(whole, COWL, 90 - s * 72, 0.34, y0=-3.15, y1=2.6, w=6.0)
    # ---- coil-overs on the four diagonals, from the mount to the rear band
    for k in range(4):
        a = math.radians(45 + 90 * k)
        n = Vector((math.cos(a), 0, math.sin(a)))
        coilover(p, n * 5.0 + Vector((0, 7.9, 0)), n * 5.1 + Vector((0, -2.2, 0)), 0.66)
        p.slab(
            "Hardware",
            face(n * 2.8 + Vector((0, -2.2, 0)) - n.cross(Vector(Y)) * 0.35, n, Y, n.cross(Vector(Y))),
            [(0, -0.5), (2.4, -0.4), (2.4, 0.4), (0, 0.5)],
            0.7,
            0.1,
        )
    # ---- two side pipes: primaries from the engine into a fat chrome pipe that turns out at the back
    for s in (1, -1):
        ports = [((s * 2.7, y, -1.2), (s * 4.0, y - 0.3, -2.5), (s * 4.55, y - 1.5, -3.4)) for y in (7.2, 5.6, 4.0)]
        header(p, ports, [None] * 3, 0.38)
        spun(p, "Accent", (s * 4.55, 6.6, -3.4), (s * 4.55, -3.6, -3.4), [(0, 0.2), (0.04, 0.7), (0.14, 0.92), (1, 0.95)], 28)
        vband(p, (s * 4.55, -3.2, -3.4), (0, -1, 0), 0.95)
        pipetip(p, (s * 4.55, -3.6, -3.4), (s * 0.06, -1, -0.04), 5.6, 0.92)
        anline(p, [(s * 2.6, 7.4, 1.6), (s * 4.3, 6.0, 2.6), (s * 4.2, 3.6, 3.0), (s * 3.2, 2.0, 2.6)], 0.28)
    # ---- the neck: a big V-band where the flared nozzle is clamped on
    vband(p, (0, -4.6, 0), (0, -1, 0), 3.05, 1.2)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        n = Vector((math.cos(a), 0, math.sin(a)))
        pipe(p, "Accent", [n * 3.2 + Vector((0, -3.4, 0)), n * 3.65 + Vector((0, -4.8, 0)), n * 3.75 + Vector((0, -6.6, 0))], 0.17, 14, 4)
    # ---- the nozzle: a flared chrome bell, heat tinted towards the rim, dark inside
    NOZ = [(-5.2, 3.3), (-6.4, 3.55), (-7.6, 3.95), (-8.0, 4.07), (-8.35, 4.18), (-8.6, 4.24), (-9.4, 4.4)]
    for y0, y1, ch in ((-5.2, -7.6, "Accent"), (-7.6, -8.15, "Copper"), (-8.15, -8.5, "Foam"), (-8.5, -9.4, "Accent")):
        prof = (
            [(y0, rad([(-y, r) for y, r in NOZ], -y0))]
            + [(y, r) for y, r in NOZ if y1 < y < y0]
            + [(y1, rad([(-y, r) for y, r in NOZ], -y1))]
        )
        tube(whole, ch, prof + [(y, r - 0.42) for y, r in reversed(prof)], 48)
    lathe("Accent", [(-10.0, 3.9), (-10.0, 4.3), (-9.75, 4.6), (-9.35, 4.6), (-9.2, 4.3), (-9.3, 3.8), (-9.8, 3.6)], 48)
    for y in (-6.3, -7.3):
        hoop(p, "Detail", y - 0.25, y, rad([(-a, r) for a, r in NOZ], -y) - 0.2, rad([(-a, r) for a, r in NOZ], -y) + 0.16, 0.08, 48)
    # inner petals, flame holder and burner
    spun(p, "Hardware", (0, -4.9, 0), (0, -5.4, 0), [(0, 3.45), (1, 3.45)], 40)
    for k in range(16):
        a0 = 360 / 16 * k
        skin(p, "Hardware" if k % 2 else "Detail", [(-9.4, 3.6), (-6.8, 3.0), (-5.4, 2.6)], a0 + 1, a0 + 20, 0.14, 0, seg=3)
    hoop(p, "Detail", -6.5, -6.05, 1.55, 2.05, 0.12, 36)
    hoop(p, "Copper", -6.3, -5.95, 0.7, 1.0, 0.1, 28)
    for k in range(6):
        a = TAU * k / 6
        n = Vector((math.cos(a), 0, math.sin(a)))
        pipe(p, "Detail", [n * 0.7 + Vector((0, -5.9, 0)), n * 2.85 + Vector((0, -5.9, 0))], 0.14, 8, 1)
    spun(p, "Hardware", (0, -5.3, 0), (0, -7.1, 0), [(0, 1.0), (0.4, 0.85), (0.75, 0.55), (1, 0.08)], 24)
    chips(p, 12, 3, "Primary", 0.6)
    return b
