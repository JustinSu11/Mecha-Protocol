"""Whale Fall: an arched spider leg built as the bones of a dead whale: chalk ribs round amber light, under a sea-stained spine.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.ExtinctionArchSpiderLeg import ARC, cap, core, socket, tether, top
from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Extinction"
PLAIN = 10480
PAINTS = dict(
    Primary="#d8d2bc",  # chalk bone
    Secondary="#596a5a",  # sea stain
    Accent="#9a7040",  # tarnished bronze
    Hardware="#17191c",
    Detail="#707983",
    Glow="#e28c14",
)
GLOW = "#e28c14"
MESHES = meshes()


def amber(point):
    q = V(point)
    return AMBER, 0.5 + 0.55 * noise.noise(q * 0.55) + 0.35 * noise.noise(q * 1.3 + V((5.1, 2.7, 1.2)))


AMBER = [(0.14, 0.02, 0.0), (0.4, 0.1, 0.0), (0.72, 0.28, 0.0), (0.98, 0.52, 0.02), (1.0, 0.82, 0.3)]
SHADES = {f"Glow.{cap_}": lit(GLOW, amber) for cap_ in ("Thigh", "Shin", "Foot")}


def bone(q, ch, pts, radii, sides=5, smooth=3):
    return horn(q, ch, pts, radii, sides, smooth)


def vertebra(k, m, at, along_, up, size):
    """One bone of the spine: a waisted body with a tall blade on top and a wing to each side."""
    at, d, n = V(at), V(along_).normalized(), V(up).normalized()
    ring_ = [[at + d * x * size + SIDE * u * w * size + n * v * h * size for u, v in ((-1, -0.5), (-0.8, 0.5), (0, 0.8), (0.8, 0.5), (1, -0.5), (0, -0.8))]
             for x, w, h in ((-0.95, 1.15, 0.9), (-0.55, 0.8, 0.7), (0.45, 0.85, 0.75), (0.85, 1.2, 0.95))]
    solid(k, "Primary", ring_)
    solid(k, "Primary", [[at + n * v * size + d * x * size + SIDE * u * size for u, x in ((-0.28, -0.6), (0.28, -0.6), (0.18, 0.55), (-0.18, 0.55))] for v in (0.3, 1.05)])
    solid(k, "Secondary", [[at + n * v * size + d * (x * w - back) * size + SIDE * u * size * w for u, x in ((-0.24, -0.55), (0.24, -0.55), (0.15, 0.5), (-0.15, 0.5))] for v, w, back in ((0.95, 1.0, 0.0), (1.75, 0.45, 0.55))])
    for s in (-1, 1):
        bone(k, "Primary", [at + SIDE * s * size * 0.7, at + SIDE * s * size * 1.65 + n * size * 0.15, at + SIDE * s * size * 2.15 - d * size * 0.5 - n * size * 0.1], (0.42 * size, 0.3 * size, 0.08), 4, 1)
        rivet_(m, at + SIDE * s * size * 1.1 + n * size * 0.3, n + SIDE * s * 0.4, 0.2)


# ---------------------------------------------------------------- thigh

SPINE = [th(2.8, 1.3), th(6.2, 3.4), th(11.0, 4.7), th(16.5, 4.5), th(20.6, 3.3), th(23.4, 1.0)]


def thigh(k, m):
    mount(k, m, "Secondary")
    beam(k, m, th(2.0), th(19.7), 0.9, 1.0)
    core(k, [th(2.8, 1.2), th(7.0, 2.0), th(13.0, 2.2), th(18.8, 1.4)], (1.2, 1.9, 1.85, 1.0), 31)
    spine = curve(SPINE, 6)

    def spine_at(t):
        x = min(max(t, 0), 1) * (len(spine) - 1)
        i = min(int(x), len(spine) - 2)
        d = (spine[i + 1] - spine[i]).normalized()
        n = V((-d.z, 0, d.x))
        return spine[i].lerp(spine[i + 1], x - i), d, (n if n.dot(CROWN) > 0 else -n)

    pipe(k, "Hardware", SPINE, 0.55, 4, 2)
    # the spine runs out past the knee in one long stained point
    path = horn(k, "Secondary", [th(19.6, 5.0), th(22.8, 4.6), th(25.6, 2.4)], (0.8, 0.55, 0.05), 5, 2)
    tether(k, th(21.0, 3.0), th(21.2, 4.95), 0.34)
    sizes = (0.72, 1.0, 1.2, 1.2, 1.13, 1.0)
    for i, size in enumerate(sizes):
        at, d, n = spine_at(0.09 + i * 0.146)
        vertebra(k, m, at, d, n, size)
        # A pair of great ribs from each vertebra, out around the light and in under it.
        t = 3.4 + i * 2.95
        big = (0.86, 1.0, 1.06, 1.04, 0.95, 0.82)[i]
        for s in (-1, 1):
            pts = [at + SIDE * s * 0.8, th(t - 0.2, 3.5 * big, s * 2.8 * big), th(t - 0.8, 1.2, s * 3.3 * big), th(t - 1.7, -0.9 * big, s * 2.9 * big), th(t - 2.7, -2.3 * big, s * 1.95 * big)]
            path = bone(k, "Primary", pts, (0.62, 0.72, 0.66, 0.46, 0.08), 5, 2)
            band(k, path, 0.16, 0.86, "Accent", 0.6, 6)
            band(m, path, 0.56, 0.68, "Secondary", 0.45, 8)
    # a sea-stained rail along each flank that the ribs rest on, held by posts out of the light
    for s in (-1, 1):
        rail = [th(2.0, 1.0, s * 2.3), th(7.0, 1.0, s * 2.85), th(12.5, 1.2, s * 2.85), th(17.6, 0.8, s * 2.2)]
        pipe(k, "Secondary", rail, 0.42, 4, 3)
        for t in (5.4, 14.4):
            tether(k, th(t, 1.0, s * 0.7), th(t, 1.05, s * 2.75), 0.3)
    for t in (4.0, 9.6, 15.0):
        tether(k, th(t, 1.6), spine_at((t - 1.6) / 21.0)[0], 0.34)
    # rams and hoses on the inside of the bend
    a, b = th(3.6, -2.9), th(17.2, -3.7)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.0, b + SIDE * s * 1.0, 0.6)
        hose(k, m, every=4.2, pts=[th(2.6, -0.8, s * 1.6), th(7.0, -1.3, s * 1.7), th(12.0, -0.8, s * 1.4), th(16.0, -1.3, s * 1.5), th(18.8, -0.4, s * 1.2)], r=0.26)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 1.8, q_ + SIDE * 1.8, 0.34, 6)


# ---------------------------------------------------------------- shin

JAW = Way([P(3.6, 13.0), P(7.9, 6.2), P(10.6, -0.4), P(11.9, -7.4)], [(1.7, 1.2), (2.3, 1.7), (2.2, 1.6), (1.1, 0.9)], FRONT)


def skull(k, m):
    """A small whale skull floats over the knee, its long beak down the shin."""
    out = V((0.5, 0, 0.87)).normalized()
    for s in (-1, 1):
        tether(k, KNEE + SIDE * s * 1.3, KNEE + out * 3.5 + SIDE * s * 1.1, 0.32)
    w = Way([KNEE + V((-1.8, 0, 2.3)), KNEE + V((0.9, 0, 2.3)), KNEE + V((3.4, 0, 0.4)), KNEE + V((5.2, 0, -2.6))], [(1.8, 1.0), (2.6, 1.7), (1.4, 1.2), (0.35, 0.4)], out)
    cap(k, "Primary", w, 0.0, 0.44, 0.9, 1.0, 0.2)
    cap(k, "Primary", w, 0.48, 1.0, 0.7, 1.0, 0.1)
    for s in (-1, 1):
        # a heavy brow over a dark socket with a light deep in it
        p, n = top(w, 0.34, s * 0.7, -0.65)
        lathe(k, "Hardware", p - SIDE * s * 0.5, p + SIDE * s * 0.35, [(0, 0.75), (1, 0.66)], 8)
        lathe(k, "Glow", p + SIDE * s * 0.25, p + SIDE * s * 0.55, [(0, 0.45), (1, 0.2)], 6)
        bone(k, "Secondary", [top(w, t, s * u, 0.15)[0] for t, u in ((0.1, 0.45), (0.3, 0.8), (0.52, 0.72))], (0.25, 0.55, 0.2), 4, 2)
        for t in (0.6, 0.72, 0.84):
            p, n = top(w, t, s * 0.62, 0.1)
            bolt(k, p, n, 0.3)
    bone(k, "Secondary", [top(w, t, 0, 0.12)[0] for t in (0.14, 0.5, 0.82)], (0.45, 0.35, 0.1), 4, 2)


def shin(k, m):
    drum(k, m, KNEE, 2.9, 3.1, "Secondary")
    skull(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.8, 0.9)
    core(k, [sh(2.8, 1.1), sh(8.0, 1.8), sh(14.0, 1.65), sh(20.2, 0.7)], (1.1, 1.6, 1.45, 0.75), 43)
    # the front of the shin: overlapping shells of chalk, sea stain grown along each
    for i, (t0, t1) in enumerate(((0.19, 0.39), (0.43, 0.63), (0.67, 0.85), (0.89, 1.0))):
        cap(k, "Primary", JAW, t0, t1, 0.8, 1.0, 0.5)
        span = t1 - t0
        bone(k, "Secondary", [top(JAW, t0 + span * f, 0, h)[0] for f, h in ((0.1, 0.05), (0.5, 0.4), (0.88, 0.55))], (0.3, 0.72, 0.15), 4, 1)
        e = t0 + span * 0.9
        pipe(k, "Accent", [JAW.at(e) + SIDE * u * JAW.size(e)[0] * 1.09 + JAW.up(e) * (v * JAW.size(e)[1] + 0.48) for u, v in ARC], 0.22, 3, 1)
        for s in (-1, 1):
            p, o = top(JAW, t0 + span * 0.4, s * 0.62, 0.1)
            bolt(k, p, o, 0.34)
            rivet_(m, *top(JAW, t0 + span * 0.72, s * 0.75, 0.2), 0.22)
    # the two jawbones: long bows on the flanks, from the knee down to the ankle
    for s in (-1, 1):
        path = bone(k, "Primary", [sh(0.6, 1.6, s * 2.9), sh(5.0, 4.0, s * 3.45), sh(11.0, 3.4, s * 3.2), sh(17.0, 1.8, s * 2.6), sh(21.2, 0.4, s * 1.7)], (0.75, 0.95, 0.85, 0.65, 0.2), 5, 3)
        for t, r in ((0.14, 1.08), (0.46, 1.12), (0.78, 0.84)):
            band(k, path, t, r, "Accent", 0.65, 6)
        for t in (0.26, 0.54):
            band(m, path, t, 1.02, "Secondary", 0.8, 8)
        for s_t, t in ((5.2, 0.26), (11.4, 0.54), (16.6, 0.77)):
            tether(k, sh(s_t, 0.8, s * 0.6), path[int(t * (len(path) - 1))], 0.3)
        # short ribs that hang from the jaw over the back of the shin
        for s_t in (7.2, 10.8, 14.4):
            bone(k, "Primary", [sh(s_t - 0.6, 2.8, s * 3.1), sh(s_t + 0.3, 0.2, s * 2.95), sh(s_t + 1.6, -1.7, s * 2.0)], (0.48, 0.4, 0.06), 4, 1)
    for s_t, t in ((8.0, 0.31), (13.0, 0.56), (18.0, 0.8)):
        tether(k, sh(s_t), JAW.at(t) + JAW.up(t) * (JAW.size(t)[1] - 0.6), 0.36)
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.05, b + SIDE * s * 1.05, 0.52)
        hose(k, m, every=4.2, pts=[sh(1.2, -0.6, s * 2.0), sh(6.0, -0.9, s * 1.6), sh(12.0, -0.4, s * 1.5), sh(18.0, -0.9, s * 1.3), sh(21.4, -0.2, s * 1.0)], r=0.25)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.45, 0.6)
        rod(k, "Detail", q_ - SIDE * 1.8, q_ + SIDE * 1.8, 0.3, 6)


# ---------------------------------------------------------------- foot


def foot(k, m):
    drum(k, m, ANKLE, 1.95, 2.3, "Secondary")
    mid = ANKLE.lerp(TIP, 0.55) + V((0.1, 0, 0))
    pts = horn(k, "Hardware", [ANKLE, mid, TIP], (1.35, 1.1, 0.05), 6, 4)
    core(k, [ANKLE.lerp(TIP, 0.12) + V((0.85, 0, 0)), ANKLE.lerp(TIP, 0.36) + V((1.05, 0, 0)), ANKLE.lerp(TIP, 0.62) + V((0.55, 0, 0))], (0.7, 0.95, 0.45), 7, 6, False)
    guard = Way([ANKLE + V((1.2, 0, -0.9)), ANKLE.lerp(TIP, 0.45) + V((1.15, 0, 0)), ANKLE.lerp(TIP, 0.86) + V((0.3, 0, 0))], [(1.3, 1.1), (1.3, 1.1), (0.15, 0.2)], (1, 0, 0.2))
    cap(k, "Primary", guard, 0.0, 0.46, 0.65, 1.0, 0.25)
    cap(k, "Primary", guard, 0.52, 1.0, 0.55, 1.0, 0.1)
    bone(k, "Secondary", [top(guard, t, 0, 0.1)[0] for t in (0.08, 0.26, 0.42)], (0.25, 0.45, 0.15), 4, 1)
    p, n = top(guard, 0.68, 0, 0.12)
    bolt(k, p, n, 0.4)
    for t, r in ((0.22, 1.55), (0.64, 1.05)):
        band(k, pts, t, r, "Accent", 0.65, 8)
    for s in (-1, 1):
        # a long splinter of chalk on each flank, beside the point
        path = bone(k, "Primary", [ANKLE + V((-0.4, s * 1.9, 0.2)), ANKLE.lerp(TIP, 0.34) + V((0.1, s * 1.95, 0)), ANKLE.lerp(TIP, 0.82) + V((0.1, s * 0.55, 0))], (0.75, 0.62, 0.06), 5, 2)
        band(k, path, 0.22, 0.95, "Accent", 0.55, 6)
        band(k, path, 0.52, 0.72, "Secondary", 0.55, 6)
        tether(k, ANKLE.lerp(TIP, 0.34), ANKLE.lerp(TIP, 0.34) + V((0.1, s * 1.95, 0)), 0.3)
        horn(k, "Secondary", [ANKLE + V((-1.1, s * 1.4, -0.6)), ANKLE + V((-2.3, s * 1.4, -2.0)), ANKLE + V((-2.1, s * 1.1, -4.0))], (0.55, 0.38, 0.04), 5, 2)


def build():
    b = make("ExtinctionArchSpiderLeg2", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.0, 0.6), Secondary=(0.1, 0.6), Accent=(0.85, 0.32), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b
