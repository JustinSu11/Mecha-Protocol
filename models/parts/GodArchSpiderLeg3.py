"""Archangel: an arched spider leg of white feathers with silver tips over sky blue light, with a wing spread from each side of
the knee and a floating halo over it.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.GodArchSpiderLeg2 import ARCH, FLOW, Blade, jewel, rams, stream
from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "God"
PLAIN = 10450
PAINTS = dict(
    Primary="#f4f1ea",  # white
    Secondary="#8d9fbd",  # silver
    Accent="#d3a94f",  # gold
    Gold="#d3a94f",
    Hardware="#17191c",
    Detail="#565d63",
    Glow="#2eb4ff",
)
GLOW = "#2eb4ff"
MESHES = meshes()

FEATHER = ((0.0, 0.4), (0.18, 0.82), (0.52, 1.0), (0.8, 0.8), (1.0, 0.1))


def feather(k, m, base, tip, wide, normal, bend=0.3, th=0.32, quill=True, barbs=True, rib=0.6, back=False):
    """A white feather with a silver end and a gold quill, on its `back` too where both sides show."""
    f = Blade(base, tip, wide, normal, bend, th, FEATHER)
    f.body(k, "Primary", "Secondary", 0.66)
    f.rib(k if quill else m, "Accent", 0.02, rib, 0.17, back)
    if back:  # two pairs of barbs that stay from afar
        for t in (0.24, 0.44):
            for s in (-1, 1):
                pipe(k, "Secondary", [f.at(t, 0, -th * 0.9 - 0.05), f.at(t + 0.16, s * 0.9, -th * 0.09 - 0.05)], 0.13, 3, 1)
    if barbs:
        f.veins(m, "Secondary", (0.2, 0.42), 0.09)
        for s in (-1, 1):  # quill on the silver end, close up
            pipe(m, "Primary", [f.at(0.68, 0, th * 1.4), f.at(0.78, s * 0.4, th * 1.0), f.at(0.86, s * 0.62, th * 0.7)], 0.09, 5, 1)
    return f


def tier(k, m, path, t0, t1, i):
    """One crab segment of plumage: a feather on the ridge and two on each flank, with their tips over the next segment."""
    span = t1 - t0
    mid = (t0 + t1) / 2
    feather(k, m, path.at(t0) + path.up(t0) * 0.55, path.at(t1 + span * 0.55) + path.up(t1) * 2.6, 1.55, path.up(mid), 0.5, 0.34)
    for s in (-1, 1):
        base = path.at(t0 - 0.02) + SIDE * s * 1.45 + path.up(t0) * 0.5
        tip = path.at(t1 + span * 0.75) + SIDE * s * (2.3 + 0.12 * (i % 2)) - path.up(t1) * 1.6
        feather(k, m, base, tip, 1.45, SIDE * s, 0.4)
        base = path.at(t0) + SIDE * s * 2.0 + path.up(t0) * 0.95
        tip = path.at(t1 + span * 0.12) + SIDE * s * 3.0 + path.up(t1) * 0.55
        feather(k, m, base, tip, 1.0, SIDE * s, 0.3, 0.3, i % 2 == 0)
        jewel(m, m, base + SIDE * s * 0.45, SIDE * s, 0.55)
        lathe(k, "Accent", base - SIDE * s * 0.35, base + SIDE * s * 0.6, [(0, 0.75), (1, 0.55)], 6)


def thigh(k, m):
    mount(k, m, "Primary")
    beam(k, m, th(2.0), th(19.7), 0.95, 1.0)
    stream(k, m, ARCH, 0.02, 0.92, 0.55)
    # The feathers point back toward the hip, the other way than on the shin.
    back = Way([ARCH.at(1 - j / 8) for j in range(9)], ARCH.sizes, CROWN)
    for i, t in enumerate((0.08, 0.3, 0.52)):
        tier(k, m, back, t, t + 0.2, i)
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        rams(k, m, a + SIDE * s * 1.3, b + SIDE * s * 1.3, 0.6)
        hose(k, m, [th(2.6, -0.8, s * 2.1), th(7.0, -1.3, s * 2.0), th(12.0, -0.9, s * 1.7), th(16.0, -1.3, s * 1.9), th(19.0, -0.6, s * 1.6)], 0.28)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Accent", q_ - SIDE * 2.2, q_ + SIDE * 2.2, 0.34, 6)
    for t in (7.4, 12.6):  # down feathers inside the bend
        for s in (-1, 1):
            feather(k, m, th(t, -0.6, s * 0.95), th(t - 2.6, -3.2, s * 1.05), 0.75, SIDE * s, 0.2, 0.3, False, False)


def wing(k, m, s):
    """A wing on one side of the knee, folded half open: a gold arm that climbs from the knee to the wrist, long flight feathers
    that stream back from it toward the hip, and a row of short ones over their roots."""
    y = SIDE * s * 3.55
    elbow, wrist = V((-0.4, 0, 15.3)) + y, V((-2.3, 0, 16.3)) + y
    root = KNEE + y
    flight = (  # from, the way in degrees in the side view, how long and how wide
        (wrist, 204, 9.0, 1.3),
        (wrist + V((0.25, 0, -0.45)), 215, 8.0, 1.35),
        (wrist + V((0.55, 0, -1.2)), 225, 7.8, 1.35),
        (elbow, 235, 7.4, 1.3),
        (elbow + V((0.3, 0, -1.0)), 246, 6.0, 1.2),
    )
    for i, (at, deg, long, wide) in enumerate(flight):
        a = math.radians(deg)
        way = V((math.cos(a), 0, math.sin(a)))
        out = SIDE * s * (0.24 * i)  # a clear step from one to the next, on the inside of the wing too
        feather(k, m, at + out - way * 0.3, at + way * long + out + SIDE * s * 0.45, wide, SIDE * s, 0.25, 0.22, rib=0.94, back=True)
        over = at + SIDE * s * (0.2 * i + 0.72)
        feather(k, m, over - way * 0.2, over + way * long * 0.42 + SIDE * s * 0.3, wide * 0.78, SIDE * s, 0.15, 0.22, True, False, rib=0.9)
    arm = [root, elbow + SIDE * s * 0.75, wrist + SIDE * s * 0.75]
    for p, q_ in zip(arm, arm[1:]):
        lathe(k, "Accent", p, q_, [(0, 0.8), (1, 0.65)], 4)
    for p, r in ((arm[1], 1.05), (arm[2], 0.95)):
        lathe(k, "Accent", p - SIDE * s * 0.6, p + SIDE * s * 0.45, [(0, r), (0.7, r), (1, r * 0.7)], 8)
        jewel(m, m, p + SIDE * s * 0.5, SIDE * s, r * 0.6)
    lathe(k, "Accent", root - SIDE * s * 0.6, root + SIDE * s * 0.9, [(0, 1.9), (0.6, 2.0), (0.8, 1.8), (1, 1.35)], 12)
    jewel(k, m, root + SIDE * s * 0.95, SIDE * s, 0.95)
    for i in range(8):
        a = TAU * i / 8
        rivet_(m, root + SIDE * s * 0.85 + V((math.cos(a), 0, math.sin(a))) * 1.48, SIDE * s, 0.22)


HALO = V((3.9, 0, 18.2))


def halo(k, m):
    n = V((0.3, 0.55, 0.78)).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)

    def around(r, count):
        return [HALO + (u * math.cos(TAU * i / count) + v * math.sin(TAU * i / count)) * r for i in range(count + 1)]

    pipe(k, "Accent", around(2.3, 9), 0.34, 4, 1)
    pipe(k, "Glow", around(1.7, 8), 0.27, 3, 1)
    for p in around(2.3, 6)[:-1]:
        way = (p - HALO).normalized()
        jewel(m, m, p + n * 0.25, n, 0.34)
        horn(k, "Accent", [p, p + way * 0.85], (0.3, 0.06), 3, 1)
        rod(m, "Accent", p - way * 0.7, p, 0.16, 8)
    # a gold stem from the knee drum holds its lowest point
    low = HALO - (V((0, 0, 1)) - n * n.z).normalized() * 2.3
    foot_ = V((2.7, 1.3, 15.0))
    lathe(k, "Accent", foot_, low, [(0, 0.55), (1, 0.34)], 5)
    lathe(k, "Glow", foot_.lerp(low, 0.45), foot_.lerp(low, 0.7), [(0, 0.66), (1, 0.6)], 4)


def shin(k, m):
    drum(k, m, KNEE, 2.6, 3.1, "Secondary")
    wing(k, m, 1)
    wing(k, m, -1)
    halo(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.8, 0.9)
    stream(k, m, FLOW, 0.1, 0.98, 0.5)
    for i, t in enumerate((0.12, 0.32, 0.52, 0.72)):
        tier(k, m, FLOW, t, t + 0.19, i)
    for s_t, t in ((5.6, 0.23), (10.4, 0.45), (15.0, 0.66), (19.6, 0.88)):
        beam(k, m, sh(s_t), FLOW.at(t) - FLOW.up(t) * 0.6, 0.4, 0.45)
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        rams(k, m, a + SIDE * s * 1.2, b + SIDE * s * 1.2, 0.52)
        hose(k, m, [sh(1.2, -0.6, s * 2.3), sh(6.0, -0.9, s * 1.9), sh(12.0, -0.4, s * 1.7), sh(18.0, -0.9, s * 1.5), sh(21.4, -0.2, s * 1.1)], 0.26)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.45, 0.6)
        rod(k, "Accent", q_ - SIDE * 1.9, q_ + SIDE * 1.9, 0.3, 6)


def foot(k, m):
    """Long flight feathers drawn together round one sharp point."""
    drum(k, m, ANKLE, 1.95, 2.3, "Primary")
    pts = horn(k, "Hardware", [ANKLE, ANKLE.lerp(TIP, 0.5) + V((0.2, 0, 0)), TIP], (1.2, 0.85, 0.05), 6, 4)
    for t, r in ((0.2, 1.55), (0.8, 0.74)):
        band(k, pts, t, r, "Accent", 0.6, 7)
    feather(k, m, ANKLE + V((1.1, 0, -0.2)), ANKLE.lerp(TIP, 0.93) + V((0.4, 0, 0)), 1.2, V((1, 0, 0.2)), 0.85, 0.36)
    for s in (-1, 1):
        feather(k, m, ANKLE + V((-0.3, s * 1.6, -0.2)), ANKLE.lerp(TIP, 0.84) + V((-0.3, s * 0.4, 0)), 1.35, SIDE * s, 0.7)
        feather(k, m, ANKLE + V((0.4, s * 2.2, -0.6)), ANKLE.lerp(TIP, 0.6) + V((0.5, s * 1.55, 0)), 0.85, SIDE * s, 0.4, 0.3)
        jewel(k, m, ANKLE + SIDE * s * 2.6, SIDE * s, 0.75)
    lathe(k, "Glow", ANKLE.lerp(TIP, 0.85), ANKLE.lerp(TIP, 0.9), [(0, 0.6), (1, 0.48)], 6)


def without_hidden(part):
    """The kit leaves hidden faces of more than one square stud alone. With four times the rays they can go too, and the far model
    has their triangles for the ribs."""
    trim = part.trim_hidden

    def both():
        gone, part.keeps, part.rays = trim(), 99.0, 5000
        return gone + trim()

    part.trim_hidden = both


def build():
    b = make("GodArchSpiderLeg3", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.15, 0.3), Secondary=(0.6, 0.28), Accent=(0.85, 0.28), Gold=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for name, part, _, _ in b.nodes:
        if name.startswith("keep"):
            without_hidden(part)
    return b
