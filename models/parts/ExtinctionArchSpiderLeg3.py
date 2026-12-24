"""Glacier Spider: an arched spider leg whose pale ice crystals and frozen shells float over a core of blue light.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.ExtinctionArchSpiderLeg import cap, core, socket, tether, top
from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Extinction"
PLAIN = 10480
PAINTS = dict(
    Primary="#a4c2d8",  # pale ice
    Secondary="#4a5a72",  # deep ice and slate
    Accent="#e6eef2",  # frost
    Hardware="#17191c",
    Detail="#6b737f",
    Glow="#2f8cff",
)
GLOW = "#2f8cff"
MESHES = meshes()


def cold(point):
    q = V(point)
    return COLD, 0.5 + 0.55 * noise.noise(q * 0.55) + 0.35 * noise.noise(q * 1.3 + V((1.1, 4.7, 2.2)))


COLD = [(0.0, 0.03, 0.14), (0.0, 0.1, 0.42), (0.03, 0.3, 0.85), (0.15, 0.6, 1.0), (0.65, 0.92, 1.0)]
SHADES = {f"Glow.{cap_}": lit(GLOW, cold) for cap_ in ("Thigh", "Shin", "Foot")}


def crystal(q, base, tip, r, body="Primary", end="Accent", turn=0.3, sides=6, flat=1.0):
    """A six-sided ice crystal with a frosted point. `flat` squeezes it across the leg."""
    base, tip = V(base), V(tip)
    d = tip - base
    way = d.normalized()
    u = way.cross(SIDE)
    u = (u if u.length > 0.1 else way.orthogonal()).normalized()
    v = way.cross(u)

    def ring_(f, k):
        return [base + d * f + (u * math.cos(TAU * i / sides + turn) + v * math.sin(TAU * i / sides + turn) * flat) * r * k for i in range(sides)]

    solid(q, body, [ring_(0.0, 0.66), ring_(0.14, 1.0), ring_(0.66, 0.78)])
    solid(q, end, [ring_(0.66, 0.78), ring_(1.0, 0.05)])


def cluster(q, at, way, long, r, body="Primary"):
    """A crystal with two small ones at its foot, out of a dark setting."""
    at, way = V(at), V(way).normalized()
    socket(q, at, way, r * 0.95, "Hardware")
    crystal(q, at, at + way * long, r, body)
    u = way.orthogonal().normalized()
    for s, k in ((1, 0.55), (-1, 0.42)):
        lean = (way + u * s * 0.75).normalized()
        crystal(q, at + u * s * r * 0.6, at + u * s * r * 0.6 + lean * long * k, r * 0.52, "Secondary", "Primary", 0.9)


def crack(q, base, tip, r, turn=0.3, flat=1.0):
    """A crack with light in it, lying on the face of a crystal that looks to each flank."""
    base, tip = V(base), V(tip)
    d = tip - base
    way = d.normalized()
    u = way.cross(SIDE).normalized()
    v = way.cross(u)
    for face_ in (1, 4):  # the two faces of the six that look sideways
        a = turn + TAU * (face_ + 0.5) / 6
        out = u * math.cos(a) + v * math.sin(a) * flat
        along_ = -u * math.sin(a) + v * math.cos(a) * flat
        pts = [base + d * f + out * r * (1.0 - 0.42 * (f - 0.14)) * 0.87 + along_ * r * x
               for f, x in ((0.18, -0.12), (0.34, 0.2), (0.48, -0.16), (0.64, 0.08))]
        pipe(q, "Glow", pts, lambda w: 0.13 + 0.14 * math.sin(math.pi * w), 4, 1)


def frost(q, base, tip, r, f=0.45):
    """A dark clamp round a crystal."""
    base, tip = V(base), V(tip)
    way = (tip - base).normalized()
    c = base.lerp(tip, f)
    lathe(q, "Hardware", c - way * 0.32, c + way * 0.32, [(0, r * 1.05), (1, r * 1.0)], 6)


# ---------------------------------------------------------------- thigh

ARCH = Way([th(2.9, 0.5), th(8.0, 1.7), th(15.0, 1.9), th(21.4, 0.5)], [(2.1, 1.4), (2.9, 2.1), (2.9, 2.1), (1.8, 1.7)], CROWN)


def thigh(k, m):
    mount(k, m, "Secondary")
    beam(k, m, th(2.0), th(19.7), 0.9, 1.0)
    core(k, [th(2.8, 1.0), th(8.0, 1.8), th(14.0, 2.0), th(18.8, 1.1)], (1.1, 1.8, 1.75, 0.95), 51)
    # frozen shells over the light, each with a ridge of pale ice
    for i, (t0, t1) in enumerate(((0.03, 0.24), (0.29, 0.5), (0.55, 0.76), (0.81, 0.99))):
        cap(k, "Secondary", ARCH, t0, t1, 0.85, 1.0, 0.4)
        span = t1 - t0
        for u in (-0.62, 0.62):
            crystal(k, top(ARCH, t0 + span * 0.9, u, 0.0)[0], top(ARCH, t0 + span * 0.05, u * 0.9, 0.75)[0], 0.5, "Primary", "Accent", 0.2, 5)
            p, n = top(ARCH, t0 + span * 0.38, u * 0.45, 0.05)
            bolt(m, p, n, 0.34)
            rivet_(m, *top(ARCH, t0 + span * 0.7, u * 1.45, 0.12), 0.22)
        t = t0 + span * 0.5
        for s in (-1, 1):
            tether(k, th(2.0 + 19 * t, 0.3, s * 0.6), top(ARCH, t, s * 0.6, -0.8)[0])
        # a floating slab of ice on each flank
        c, n, d = ARCH.at(t), ARCH.up(t), ARCH.way(t)
        for s in (-1, 1):
            at = c + SIDE * s * 2.75 - n * 0.45
            crystal(k, at - d * 2.3 + n * 0.3, at + d * 2.5 - n * 0.9, 1.25, "Primary", "Accent", 0.0, 6, 0.42)
            crystal(k, at - d * 0.9 - n * 0.7, at + d * 0.5 - n * 2.6 + SIDE * s * 0.2, 0.55, "Accent", "Accent", 0.4, 5, 0.7)
            bolt(m, at - d * 0.3 + SIDE * s * 0.55, SIDE * s, 0.3, "Detail")
            tether(k, c - n * 0.5 + SIDE * s * 0.66, at + n * 0.02, 0.3)
    # the crest: three great crystals that stand up and rake back, the tallest beside the knee
    for t, tip, r in ((0.24, th(11.6, 6.6), 1.65), (0.5, th(16.6, 7.7), 1.9), (0.78, th(21.6, 7.1), 1.9)):
        root, n = top(ARCH, t, 0, -0.1)
        long = (tip - root).length
        cluster(k, root, tip - root, long, r)
        crack(k, root, tip, r)
        back = (tip - root).normalized()
        back = (back - n * 0.1 - CLIMB * 0.45).normalized()
        crystal(k, root - CLIMB * r * 0.7, root - CLIMB * r * 0.7 + back * long * 0.58, r * 0.55, "Secondary", "Accent", 0.2, 4)
        for s in (-1, 1) if t > 0.3 else ():  # the first one has no room for side shards
            p, _ = top(ARCH, t + 0.03, s * 0.7, -0.1)
            crystal(k, p, p.lerp(tip, 0.55) + SIDE * s * 1.3 - CLIMB * 0.8, 0.6, "Primary", "Accent", 0.5, 5, 0.7)
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.6)
        hose(k, m, every=4.2, pts=[th(2.6, -0.8, s * 1.9), th(7.0, -1.2, s * 2.0), th(12.0, -0.7, s * 1.6), th(16.0, -1.2, s * 1.8), th(18.8, -0.4, s * 1.4)], r=0.26)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 2.1, q_ + SIDE * 2.1, 0.34, 6)
    # icicles under the belly
    for t, long in ((6.6, 2.6), (10.6, 3.2), (14.6, 2.4)):
        lathe(k, "Secondary", th(t, -0.5, -1.4), th(t, -0.5, 1.4), [(0, 0.45), (0.15, 0.65), (0.85, 0.65), (1, 0.45)], 6)
        for s in (-1, 1):
            crystal(k, th(t, -0.6, s * 0.95), th(t - 1.1, -0.6 - long, s * 1.6), 0.5, "Primary", "Accent", 0.1, 5)


# ---------------------------------------------------------------- shin

FLOW = Way([P(3.8, 12.6), P(8.0, 5.8), P(10.8, -0.8), P(12.1, -7.6)], [(1.8, 1.2), (2.4, 1.8), (2.2, 1.7), (1.2, 1.0)], FRONT)


def shin(k, m):
    drum(k, m, KNEE, 2.9, 3.1, "Secondary")
    beam(k, m, sh(1.0), sh(21.6), 0.8, 0.9)
    core(k, [sh(2.4, 1.0), sh(8.0, 1.8), sh(14.0, 1.7), sh(20.4, 0.7)], (1.1, 1.6, 1.5, 0.75), 63)
    # the spike that stands up over the knee, on two posts from the joint
    foot_ = V((3.7, 0, 14.6))
    for s in (-1, 1):
        tether(k, KNEE + SIDE * s * 1.3, foot_ + SIDE * s * 1.0 + V((0, 0, 0.4)), 0.4)
    cluster(k, foot_, P(5.9, 19.8) - foot_, (P(5.9, 19.8) - foot_).length, 1.55)
    # five frozen blocks down the front, each a broad six-sided slab with gaps of light between them
    for i, t in enumerate((0.11, 0.31, 0.5, 0.69, 0.87)):
        c, n, d = FLOW.at(t), FLOW.up(t), FLOW.way(t)
        a, b = FLOW.size(t)
        cap(k, "Primary" if i % 2 == 0 else "Accent", FLOW, t - 0.08, t + 0.08, 0.95, 1.0, 0.5)
        crystal(k, top(FLOW, t + 0.075, 0, -0.1)[0], top(FLOW, t - 0.09, 0, 1.3)[0], 0.75, "Secondary", "Accent", 0.0, 6, 0.9)
        for s in (-1, 1):
            p, o = top(FLOW, t, s * 0.66, 0.08)
            bolt(m, p, o, 0.34, "Detail")
            rivet_(m, *top(FLOW, t + 0.045, s * 0.8, 0.15), 0.2)
            # a shard off each flank of the block, raked back toward the knee
            at = c + SIDE * s * (a + 0.25) - n * 0.3
            crystal(k, at + d * 1.5, at - d * 1.9 + n * 0.7 + SIDE * s * 0.55, 0.85, "Secondary" if i % 2 == 0 else "Primary", "Accent", 0.0, 6, 0.55)
            tether(k, c - n * 0.7 + SIDE * s * 0.5, at + d * 0.2, 0.28)
    for s_t, t in ((4.4, 0.11), (8.8, 0.31), (12.8, 0.5), (16.6, 0.69), (20.0, 0.87)):
        tether(k, sh(s_t), FLOW.at(t) + FLOW.up(t) * (FLOW.size(t)[1] - 0.6), 0.36)
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.15, b + SIDE * s * 1.15, 0.52)
        hose(k, m, every=4.2, pts=[sh(1.2, -0.6, s * 2.3), sh(6.0, -0.9, s * 1.8), sh(12.0, -0.4, s * 1.6), sh(18.0, -0.9, s * 1.4), sh(21.4, -0.2, s * 1.0)], r=0.25)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.45, 0.6)
        rod(k, "Detail", q_ - SIDE * 1.9, q_ + SIDE * 1.9, 0.3, 6)


# ---------------------------------------------------------------- foot


def foot(k, m):
    drum(k, m, ANKLE, 1.95, 2.3, "Secondary")
    mid = ANKLE.lerp(TIP, 0.55) + V((0.1, 0, 0))
    pts = horn(k, "Hardware", [ANKLE, mid, TIP], (1.35, 1.1, 0.05), 6, 4)
    core(k, [ANKLE.lerp(TIP, 0.12) + V((0.85, 0, 0)), ANKLE.lerp(TIP, 0.36) + V((1.05, 0, 0)), ANKLE.lerp(TIP, 0.62) + V((0.55, 0, 0))], (0.7, 1.0, 0.45), 9, 6, False)
    # one long crystal down the front of the point, and a shorter one on each flank
    a, b = ANKLE + V((1.2, 0, -0.4)), ANKLE.lerp(TIP, 0.88) + V((0.9, 0, 0))
    for f0, f1, wide in ((0.0, 0.47, 1.35), (0.3, 0.73, 1.15), (0.58, 1.0, 0.95)):
        base, tip = a.lerp(b, f0), a.lerp(b, f1) + V((0.3, 0, 0.05)) * (1.0 if f1 < 1 else 0.0)
        crystal(k, base, tip, wide, "Primary", "Accent", 0.0, 6, 0.95)
        crack(k, base, tip, wide, 0.0, 0.95)
        if f0:
            frost(k, base, tip, wide, 0.14)
    for t, r in ((0.2, 1.55), (0.66, 1.05)):
        band(k, pts, t, r, "Secondary", 0.65, 8)
    for s in (-1, 1):
        at = ANKLE.lerp(TIP, 0.24) + SIDE * s * 1.9
        crystal(k, at + V((-0.6, 0, 2.1)), ANKLE.lerp(TIP, 0.74) + SIDE * s * 0.8, 0.95, "Secondary", "Accent", 0.0, 6, 0.55)
        bolt(m, at + SIDE * s * 0.45, SIDE * s, 0.3, "Detail")
        tether(k, ANKLE.lerp(TIP, 0.24), at, 0.3)
        crystal(k, ANKLE + V((-1.0, s * 1.4, -0.5)), ANKLE + V((-2.5, s * 1.3, -4.0)), 0.6, "Primary", "Accent", 0.3, 5)


def build():
    b = make("ExtinctionArchSpiderLeg3", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.1, 0.25), Secondary=(0.2, 0.3), Accent=(0.3, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b
