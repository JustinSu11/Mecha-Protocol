"""Drone of grade 3, Street: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -3.6)
MESHES = {"Hardware.Fan": [("fan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Street drone: a hot-rod flyer. Big four-blade rotor in a chrome guard hoop, cobalt striped pod, side pipes, coil-over skids
    _c = coil
    globals()["coil"] = lambda q, ch, a, b, R, turns, r, *k: _c(q, ch, a, b, R, turns, r, 5, 8)  # lighter springs
    b = Remake("StreetDrone", (12, 12, 12), STREET, MESHES)
    p = b.main
    RZ = 3.7

    # ---- guard hoop: a cobalt band with a white line between two chrome tubes
    def zring(q, ch, z, r0, r1, h, c, n=32):
        spun(q, ch, (0, 0, z - h / 2), (0, 0, z + h / 2), ring(r0, r1, h, c), n)

    zring(p, "Primary", RZ, 5.5, 5.82, 0.66, 0.08)
    zring(p, "Secondary", RZ, 5.76, 5.9, 0.2, 0.03)
    for dz in (-0.42, 0.42):
        zring(p, "Accent", RZ + dz, 5.46, 5.9, 0.2, 0.06)
    # ---- four arms from the mast to the hoop, under the rotor
    for k in range(4):
        a = math.radians(45 + 90 * k)
        n = V(math.cos(a), math.sin(a), 0)
        pipe(p, "Accent", [n * 0.8 + V(0, 0, 1.9), n * 3.0 + V(0, 0, 2.3), n * 5.5 + V(0, 0, 3.15)], 0.27, 12, 4)
        spun(p, "Detail", n * 5.15 + V(0, 0, RZ), n * 5.9 + V(0, 0, RZ), [(0, 0.3), (0.3, 0.52), (1, 0.48)], 10)
        flush(p, n * 5.9 + V(0, 0, RZ), n, 0.2)
    # ---- mast
    spun(p, "Hardware", (0, 0, 1.0), (0, 0, 3.55), [(0, 1.15), (0.3, 0.85), (0.8, 0.6), (1, 0.5)], 24)
    zring(p, "Accent", 1.85, 0.7, 1.2, 0.42, 0.12, 32)
    zring(p, "Detail", 2.55, 0.55, 0.9, 0.3, 0.08, 28)
    zring(p, "Red", 3.0, 0.45, 0.76, 0.26, 0.08, 24)
    # ---- the pod: cobalt, along y, hanging under the mast
    BY = [(-4.3, 0.9), (-3.7, 1.55), (-1.6, 1.9), (1.4, 1.9), (2.8, 1.6), (3.7, 1.15)]
    CZ = -0.6
    p.loft("Primary", F, [[(math.cos(TAU * i / 32) * r, y, CZ + math.sin(TAU * i / 32) * r) for i in range(24)] for y, r in BY], True)
    twin(p, BY, 52, 0.0, 0, CZ, -3.6, 2.7, 15)
    twin(p, BY, 128, 0.0, 0, CZ, -3.6, 2.7, 15)
    for y, r in ((-3.55, 1.64), (2.55, 1.72)):
        vband(p, (0, y, CZ), (0, 1, 0), r, 0.5)
    # ---- the eye at the nose: chrome bezel, dark glass
    spun(p, "Accent", (0, 3.6, CZ), (0, 4.45, CZ), [(0, 1.2), (0.4, 1.24), (0.8, 1.14), (1, 1.0), (1, 0.8), (0.6, 0.76)], 32)
    spun(p, "Hardware", (0, 3.9, CZ), (0, 4.5, CZ), [(0, 0.82), (0.6, 0.68), (1, 0.3)], 28)
    for s in (1, -1):
        flush(p, (s * 1.02, 4.4, CZ), (0, 1, 0), 0.1)
    # ---- back of the pod: velocity stack and two small fins
    spun(
        p,
        "Accent",
        (0, -4.2, CZ),
        (0, -5.2, CZ),
        [(0, 0.75), (0.5, 0.68), (0.75, 0.85), (0.93, 1.12), (1, 1.05), (1, 0.85), (0.5, 0.5)],
        28,
    )
    spun(p, "Hardware", (0, -4.4, CZ), (0, -4.85, CZ), [(0, 0.62), (1, 0.5)], 20)
    for s in (1, -1):
        O = V(s * 1.0, -3.0, CZ + 0.9)
        e = V(s * 0.75, 0, 0.66).normalized()
        t = V(0, 1, 0)
        nn = e.cross(t)
        for ch, pts, th in (
            ("Primary", [(0.6, 0), (-1.3, 2.0), (-2.5, 2.0), (-1.5, 0)], 0.13),
            ("Secondary", [(-0.6, 0.8), (-1.1, 1.35), (-2.2, 1.35), (-1.9, 0.8)], 0.18),
        ):
            Q = [O + t * y + e * h for y, h in pts]
            p.loft(ch, F, [[tuple(v - nn * th) for v in Q], [tuple(v + nn * th) for v in Q]], True)
        pipe(p, "Accent", [O + t * 0.7, O + t * -1.3 + e * 2.05, O + t * -2.55 + e * 2.05], 0.14, 8, 1)
    # ---- flank covers, drilled, and the polished pipes under them
    for s in (1, -1):
        fr = frame((s * 1.78, -0.3, CZ + 0.1), (0, s, 0), Z)
        drilled(p, fr, box(-1.75, -0.75, 1.75, 0.75, 0.35), [(-0.95, 0), (0, 0), (0.95, 0)], 0.34, "Primary", 0.34)
        ports = [((s * 1.3, y, CZ - 1.1), (s * 2.3, y - 0.3, CZ - 1.25), (s * 2.55, y - 1.2, CZ - 1.55)) for y in (1.9, 0.3)]
        header(p, ports, [None] * 2, 0.27)
        spun(p, "Accent", (s * 2.55, 1.7, CZ - 1.55), (s * 2.55, -2.6, CZ - 1.55), [(0, 0.12), (0.06, 0.46), (0.2, 0.58), (1, 0.6)], 20)
        vband(p, (s * 2.55, -2.4, CZ - 1.55), (0, -1, 0), 0.6)
        pipetip(p, (s * 2.55, -2.6, CZ - 1.55), (s * 0.06, -1, 0.05), 2.7, 0.6)
        if s > 0:
            anline(p, [(s * 1.2, -2.6, CZ + 1.1), (s * 2.1, -1.8, 1.7), (s * 1.8, -0.2, 1.9), (s * 0.7, 0.2, 2.1)], 0.2)
    # ---- belly: louvred tray and the gun
    p.slab("Hardware", frame((0, -0.4, CZ - 1.75), Y, X), box(-2.6, -1.3, 2.6, 1.3, 0.4), 0.5, 0.1)
    louvres(p, frame((0, -1.2, CZ - 2.25), Y, X), 3.2, 2.2, 3)
    GZ = -3.6
    p.slab("Hardware", frame((-0.5, 2.2, -2.3), Y, Z), box(-0.8, -1.2, 0.9, 0.35, 0.2), 1.0, 0.1)
    spun(p, "Primary", (0, 0.9, GZ), (0, 3.3, GZ), [(0, 0.45), (0.08, 0.82), (0.85, 0.82), (1, 0.62)], 20)
    for x in (-0.2, 0.2):
        p.slab("Secondary", frame((x - 0.11, 1.15, GZ + 0.78), X, Y), box(0, 0, 0.22, 1.75, 0.04), 0.1, 0.02)
    vband(p, (0, 3.35, GZ), (0, 1, 0), 0.68, 0.34)
    spun(p, "Hardware", (0, 3.3, GZ), (0, 5.3, GZ), [(0, 0.34), (1, 0.32)], 14)
    for y in (4.1, 4.55):
        spun(p, "Detail", (0, y, GZ), (0, y + 0.2, GZ), ring(0.3, 0.48, 0.2, 0.05), 14)
    spun(p, "Accent", (0, 5.1, GZ), (0, 5.95, GZ), [(0, 0.42), (0.15, 0.56), (0.85, 0.56), (1, 0.46), (1, 0.3), (0.7, 0.28)], 18)
    spun(p, "Hardware", (0, 5.4, GZ), (0, 5.9, GZ), [(0, 0.3), (1, 0.29)], 14)
    # ---- skids: chrome tubes turned up in front, on coil-overs
    for s in (1, -1):
        pipe(
            p,
            "Accent",
            [(s * 3.6, -4.4, -5.25), (s * 3.6, -3.4, -5.55), (s * 3.6, 3.0, -5.55), (s * 3.6, 4.3, -5.25), (s * 3.6, 5.1, -4.4)],
            0.34,
            10,
            3,
        )
        for y, d in (((-4.4, -5.25), -1), ((5.1, -4.4), 1)):
            spun(
                p,
                "Red" if d > 0 else "Detail",
                (s * 3.6, y[0] - 0.2, y[1] - 0.2),
                (s * 3.6, y[0] + 0.15, y[1] + 0.15),
                [(0, 0.36), (0.3, 0.48), (0.8, 0.48), (1, 0.3)],
                16,
            )
        for y in (2.2, -2.6):
            coilover(p, (s * 3.55, y * 1.15, -5.35), (s * 1.55, y * 0.85, -1.5), 0.5)
            p.slab("Hardware", frame((s * 3.6 - 0.4, y * 1.15 - 0.45, -5.6), X, Y), box(0, 0, 0.8, 0.9, 0.2), 0.45, 0.08)
        pipe(p, "Detail", [(s * 3.6, -0.3, -5.55), (0, -0.3, -3.0)], 0.2, 10, 1)
    # ---- the rotor
    q = b.node("fan", (0, 0, RZ))
    spun(q, "Accent", (0, 0, -0.35), (0, 0, 0.35), [(0, 0.7), (0.2, 1.15), (0.8, 1.15), (1, 0.95)], 32)
    spun(q, "Detail", (0, 0, 0.3), (0, 0, 0.75), [(0, 0.7), (0.6, 0.55), (1, 0.2)], 24)
    spun(q, "Accent", (0, 0, 0.65), (0, 0, 1.05), [(0, 0.25), (0.7, 0.2), (1, 0.03)], 14)
    for k in range(4):
        R = Matrix.Rotation(TAU * k / 4, 4, "Z")

        def blade(ch, stations, th):
            rings = []
            for r, y0, y1 in stations:
                rings.append([tuple(R @ v) for v in (V(r, y0, -0.2), V(r, y1, 0.2), V(r, y1 - 0.08, 0.2 + th), V(r, y0 + 0.08, -0.2 + th))])
            q.loft(ch, F, rings, True)

        blade("Hardware", [(0.9, -0.55, 0.55), (1.9, -1.15, 0.95), (4.4, -1.2, 1.1)], 0.14)
        blade("Accent", [(4.4, -1.2, 1.1), (4.9, -1.05, 0.95), (5.15, -0.6, 0.55)], 0.14)
        spun(q, "Detail", tuple(R @ V(0.8, 0, 0)), tuple(R @ V(1.9, 0, 0)), [(0, 0.34), (1, 0.22)], 10)
    chips(p, 8, 3, "Primary", 0.4)
    look3(b)
    return b
