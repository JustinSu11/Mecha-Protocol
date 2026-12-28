"""Permafrost: a two-legged mech's leg of dark frozen stone round a blue core, its own blue-white ice blades floating off it.

The blades are hexagonal ice crystals that grow in clusters like the columns of hoarfrost, and the stone between them is
cracked basalt. Iron bands and struts hold them to the leg. The bent mech leg follows the legs of Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionLeg import ANKLE, HIP, KNEE, MESHES, V, Xv, Yv, Zv, bar, collar, hose, joint, mount, ram, rivet_

GRADE = "Extinction"
PAINTS = dict(
    Primary="#9fc4de",  # glacier ice
    Secondary="#3c4650",  # frozen basalt
    Accent="#eef4f8",  # hoarfrost
    Hardware="#17191c",
    Detail="#8b949e",
    Glow="#2f8cff",
)
GLOW = "#2f8cff"
PLAIN = 9000
STEPS = [(0.0, 0.03, 0.2), (0.0, 0.12, 0.55), (0.02, 0.32, 0.95), (0.12, 0.58, 1.0), (0.6, 0.9, 1.0)]


def frozen(point):
    q = V(point)
    return STEPS, 0.5 + 0.55 * noise.noise(q * 0.45) + 0.4 * noise.noise(q * 1.2 + V((2.3, 4.1, 1.2)))


SHADES = {f"Glow.{cap}": lit(GLOW, frozen) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- ice and stone


def ice(p, base, tip, r, out, flat=0.66, seed=1, bands=(), crack=True):
    """A hexagonal ice blade from base to tip, one ridge of it facing `out`, with a frost point. `bands` are the places of the
    iron clamps round it, as parts of its length."""
    base, tip = V(base), V(tip)
    d = tip - base
    long = d.length
    d.normalize()
    u = V(out) - d * V(out).dot(d)
    u.normalize()
    w = d.cross(u)
    rnd = random.Random(seed)
    j = [rnd.uniform(0.88, 1.1) for _ in range(6)]

    def ring_(t, k, grow=1.0):
        c = base + d * long * t
        return [tuple(c + (u * math.cos(TAU * i / 6) * flat + w * math.sin(TAU * i / 6)) * r * k * j[i] * grow) for i in range(6)]

    def width(t):
        pts = [(0, 0.5), (0.16, 1.0), (0.66, 0.84), (1, 0.03)]
        for (a, x), (b, y) in zip(pts, pts[1:]):
            if t <= b:
                return x + (y - x) * (t - a) / (b - a)
        return 0.03

    p.far.loft("Primary", FLAT, [ring_(t, width(t)) for t in (0, 0.16, 0.66)])
    p.far.loft("Accent", FLAT, [ring_(t, width(t), 1.02) for t in (0.66, 0.74, 1.0)])
    for t in bands:
        h = 0.45 / long
        p.far.loft("Hardware", FLAT, [ring_(t - h, width(t), 1.1), ring_(t + h, width(t), 1.1)])
        for e in (-1, 1):
            p.trim.loft("Detail", FLAT, [ring_(t + e * h - 0.12 / long, width(t), 1.15), ring_(t + e * h + 0.12 / long, width(t), 1.15)])
        for i in range(6):
            a, b = V(ring_(t, width(t), 1.1)[i]), V(ring_(t, width(t), 1.1)[(i + 1) % 6])
            q = a.lerp(b, 0.5)
            rivet_(p, q, q - (base + d * long * t), 0.27, "Detail")
    if crack and r > 1.3:
        for face_i, lo, hi in ((0, 0.28, 0.6), (5, 0.34, 0.56)):
            pts = []
            for k in range(4):
                t = lo + (hi - lo) * k / 3
                a, b = V(ring_(t, width(t))[face_i]), V(ring_(t, width(t))[(face_i + 1) % 6])
                pts.append(a.lerp(b, 0.35 + 0.3 * (k % 2)))
            pipe(p.far, "Secondary", pts, 0.21, 4, 1)  # the dark cracks show from far away too


def shard_(p, base, tip, r, out, ch="Primary", seed=2):
    """A small ice point that grows out of a bigger blade or a joint."""
    base, tip = V(base), V(tip)
    d = (tip - base).normalized()
    u = (V(out) - d * V(out).dot(d)).normalized()
    w = d.cross(u)
    mid = base.lerp(tip, 0.34)

    def ring_(c, k):
        return [tuple(c + (u * math.cos(TAU * i / 5) * 0.8 + w * math.sin(TAU * i / 5)) * k) for i in range(5)]

    p.far.loft(ch, FLAT, [ring_(base, r * 0.7), ring_(mid, r), ring_(tip, 0.05)])


def rock(p, at, size, seed, ch="Secondary"):
    """A block of broken basalt: seven-sided, uneven, with flat faces."""
    at = V(at)
    rnd = random.Random(seed)
    j = [rnd.uniform(0.82, 1.12) for _ in range(7)]
    rings = []
    for z, k in ((-1, 0.55), (-0.45, 1.0), (0.4, 0.94), (1, 0.5)):
        rings.append([tuple(at + V((math.cos(TAU * i / 7 + seed) * size[0] * k * j[i], math.sin(TAU * i / 7 + seed) * size[1] * k * j[i],
                                    z * size[2] + rnd.uniform(-0.25, 0.25)))) for i in range(7)])
    p.far.loft(ch, FLAT, rings)


def crack_(p, pts, r=0.2):
    pipe(p.far, "Glow", pts, r, 4, 1)


def plate_(p, at, out, outline, depth=0.75, ch="Secondary", up=Zv):
    """A stone or iron plate with a second layer and bolts, facing `out`."""
    at, out = V(at), V(out).normalized()
    right = V(up).cross(out).normalized()
    f = frame(at, right, out.cross(right))
    p.far.slab(ch, f, outline, depth, 0.2)
    p.trim.slab("Hardware", f @ Matrix.Translation((0, 0, depth - 0.05)), [(x * 0.55, y * 0.55) for x, y in outline], 0.25, 0.08)
    for x, y in outline:
        p.trim.bolt(f, x * 0.72, y * 0.72, depth, 0.28)


def root(p, at, r, seed, high=1.5):
    """The broken stone that a blade grows out of, with frost points on it."""
    at = V(at)
    rock(p, at, (r, r * 0.92, high), seed)
    out = V((at.x, at.y - 0.3, 0)).normalized()
    side = out.cross(Zv)
    for k, (u, z) in enumerate(((0.7, 0.2), (-0.65, -0.3))):
        q = at + out * r * 0.55 + side * r * u + Zv * z
        shard_(p, q, q + out * 1.0 + side * u * 0.5 + Zv * (0.9 if k else -0.9), 0.38, out, "Accent", seed + k)


def struts(p, a, b, r=0.42):
    """What holds a floating blade to the leg: a rod with a clamp foot at each end."""
    a, b = V(a), V(b)
    bar(p, a, b, r, "Detail")


# ---------------------------------------------------------------- thigh


def thigh(p):
    d = (KNEE - HIP).normalized()

    def on(t):
        return HIP.lerp(KNEE, t)

    for s in (-1, 1):  # yoke cheeks from the mount down to the hip
        f = face((s * 3.0, -0.7, 21.3), (0, -s, 0), Z, (s, 0, 0))
        p.far.slab("Hardware", f, box(-2.0, -2.4, 2.0, 2.1, 0.8), 0.9, 0.2)
        for u in (-1.2, 1.2):
            p.trim.bolt(f, u, 1.2, 0.9, 0.34)
    drum_(p, HIP, 3.0, 4.6)

    # The blue core down the middle, half covered by stone above and below it.
    core(p, [on(0.14), on(0.38) + Yv * 0.5, on(0.62) + Yv * 0.6, on(0.86)], [1.6, 2.5, 2.3, 1.2], 5)
    rock(p, (0, -0.2, 15.9), (3.0, 2.9, 2.0), 3)
    rock(p, (0, 0.5, 6.0), (2.7, 2.7, 2.1), 8)
    rock(p, (0, -1.2, 19.3), (2.5, 2.3, 1.7), 11)
    for s in (-1, 1):
        # Dark beams beside the core, with clamps and frosted coolant hoses.
        a, b = HIP + V((s * 2.8, 0, -1.0)), KNEE + V((s * 2.6, -0.4, 1.2))
        pipe(p.far, "Hardware", [a, a.lerp(b, 0.5) - Yv * 0.7, b], 0.7, 6, 1)
        for t in (0.2, 0.42, 0.64, 0.84):
            collar(p, a.lerp(b, t) - Yv * 0.7 * math.sin(math.pi * t), d, 1.05)
        hose(p, [(s * 2.3, -3.2, 18.6), (s * 3.2, -2.6, 14.2), (s * 2.9, -1.0, 9.4), (s * 2.0, -0.4, 4.4)], 0.36)
        for z, y in ((14.2, -2.55), (9.6, -1.1)):
            collar(p, V((s * (3.15 if z > 12 else 2.93), y, z)), V((0, 0.3, -1)).normalized(), 0.72, 0.4, "Accent")
        # A stone plate on each flank over the core.
        plate_(p, (s * 3.0, 0.3, 13.4), (s, 0.1, 0), [(-1.3, -2.4), (1.1, -1.8), (1.6, 1.0), (0.2, 2.7), (-1.5, 1.4)], 0.8)
        crack_(p, [(s * 4.0, 0.0, 15.3), (s * 4.0, 0.7, 13.8), (s * 4.0, 0.1, 13.0), (s * 4.0, 0.8, 11.6)])

    # Front: one great blade that floats before the thigh, pointing up, with a clamp and two daughters at its root.
    ice(p, (0, 4.5, 5.0), (0, 4.4, 23.6), 2.9, (0, 1, 0), 0.62, 21, bands=(0.17, 0.5))
    for s in (-1, 1):
        ice(p, (s * 2.1, 4.1, 6.0), (s * 3.5, 5.0, 15.0), 1.25, (s * 0.4, 1, 0), 0.7, 30 + s, bands=(0.2,), crack=False)
        shard_(p, (s * 1.5, 4.6, 7.4), (s * 2.2, 6.6, 11.2), 0.7, (0, 1, 0), "Accent")
    root(p, (0, 3.9, 5.7), 2.7, 41, 1.6)
    for z in (8.4, 14.6):
        struts(p, (0, 0.6 if z > 10 else 1.2, z), (0, 3.6, z), 0.55)
    # Sides: a tall blade off each flank.
    for s in (-1, 1):
        # They lean forward, so that their points pass in front of the hip drum and not through it.
        ice(p, (s * 4.3, 1.5, 8.4), (s * 4.6, 3.2, 22.4), 1.75, (s, 0.15, 0), 0.62, 40 + s, bands=(0.19,))
        root(p, (s * 3.9, 1.5, 8.6), 1.9, 43 + s, 1.4)
        shard_(p, (s * 4.4, 0.0, 10.0), (s * 5.4, -2.0, 14.8), 0.85, (s, 0, 0))
        shard_(p, (s * 4.4, 2.7, 10.4), (s * 5.3, 3.8, 15.0), 0.7, (s, 0, 0), "Accent")
        struts(p, (s * 2.4, 0.6, 11.2), (s * 4.0, 1.8, 11.2))
        struts(p, (s * 2.0, -0.2, 16.0), (s * 4.3, 2.4, 16.4))
    # Back: two blades that hang down off the haunch, and the ram between them.
    for s in (-1, 1):
        ice(p, (s * 2.7, -3.5, 20.8), (s * 3.3, -3.6, 6.6), 2.05, (s * 0.35, -1, 0), 0.68, 50 + s, bands=(0.18, 0.5))
        root(p, (s * 2.7, -3.2, 20.3), 2.1, 47 + s, 1.3)
        shard_(p, (s * 2.9, -4.2, 18.0), (s * 4.4, -6.4, 14.0), 0.85, (0, -1, 0), "Accent")
        struts(p, (s * 1.8, -1.0, 16.2), (s * 2.9, -3.2, 16.2))
    plate_(p, (0, -3.5, 16.4), (0, -1, 0), [(-1.3, -2.2), (1.3, -2.2), (1.6, 1.4), (0, 2.8), (-1.6, 1.4)], 0.8)
    crack_(p, [(0.5, -4.45, 18.3), (-0.3, -4.45, 16.8), (0.4, -4.45, 15.8), (-0.4, -4.45, 14.6)])

    joint(p, (-2.0, -3.6, 11.6), (2.0, -3.6, 11.6), 0.85)
    struts(p, (0, -1.2, 13.4), (0, -3.6, 11.6), 0.6)
    for s in (-1, 1):
        ram(p, (s * 0.85, -3.6, 11.6), (s * 0.85, -1.4, 3.8), 0.7, 0.42)
    joint(p, (-2.0, -1.4, 3.8), (2.0, -1.4, 3.8), 0.72)
    struts(p, (0, -1.4, 3.8), on(0.9), 0.55)


def core(p, pts, radii, seed, sides=8):
    """The cold core: a faceted body of blue light along a path, in iron hoops."""
    path = curve([V(q) for q in pts], 3)
    rnd = random.Random(seed)
    rings = []
    n = len(path) - 1
    for i, c in enumerate(path):
        x = i / n * (len(radii) - 1)
        k = min(int(x), len(radii) - 2)
        r = radii[k] + (radii[k + 1] - radii[k]) * (x - k)
        rings.append([tuple(c + V((math.cos(TAU * (j + 0.5 * (i % 2)) / sides), math.sin(TAU * (j + 0.5 * (i % 2)) / sides), 0)) * r * rnd.uniform(0.88, 1.1))
                      for j in range(sides)])
    p.far.loft("Glow", FLAT, rings)
    for t in (0.3, 0.68):
        i = int(t * n)
        x = t * (len(radii) - 1)
        k = min(int(x), len(radii) - 2)
        r = (radii[k] + (radii[k + 1] - radii[k]) * (x - k)) * 1.14
        loop_ = [path[i] + V((math.cos(TAU * j / 10) * r, math.sin(TAU * j / 10) * r, 0)) for j in range(11)]
        pipe(p.far, "Detail", loop_, 0.3, 4, 1)


def drum_(p, at, r, half):
    """A joint: a dark drum with iron bands, a steel flange, a stone cap and a blue eye on each end."""
    at = V(at)
    low = [(0, r * 0.72), (0.07, r), (0.2, r), (0.24, r * 0.82), (0.41, r * 0.82), (0.44, r * 0.95), (0.56, r * 0.95),
           (0.59, r * 0.82), (0.76, r * 0.82), (0.8, r), (0.93, r), (1, r * 0.72)]
    spun(p.far, "Hardware", at - Xv * half, at + Xv * half, low, 12)
    for t in (0.3, 0.66):
        spun(p.trim, "Detail", at - Xv * half * (1 - 2 * t), at - Xv * half * (1 - 2 * t - 0.14), [(0, r * 0.84), (0.2, r * 0.93), (0.8, r * 0.93), (1, r * 0.84)], 24)
    for i in range(10):
        a = TAU * i / 10
        e = V((0, math.cos(a), math.sin(a)))
        for s in (-1, 1):
            spun(p.trim, "Detail", at + Xv * s * half * 0.73 + e * r * 0.95, at + Xv * s * half * 0.73 + e * (r + 0.22), [(0, 0.26), (1, 0.18)], 6)
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p.far, "Detail", e - Xv * s * 0.2, e + Xv * s * 0.4, [(0, r * 0.82), (0.6, r * 0.82), (1, r * 0.68)], 12)
        boltring(p.trim, e + Xv * s * 0.38, Yv, Zv * s, r * 0.64, 8, r * 0.1, 0.2, "Hardware")
        spun(p.far, "Secondary", e + Xv * s * 0.3, e + Xv * s * 0.8, [(0, r * 0.48), (1, r * 0.4)], 7)
        spun(p.far, "Glow", e + Xv * s * 0.4, e + Xv * s * 0.98, [(0, r * 0.25), (1, r * 0.12)], 8)


# ---------------------------------------------------------------- shin


def shin(p):
    d = (ANKLE - KNEE).normalized()

    def on(t):
        return KNEE.lerp(ANKLE, t)

    drum_(p, KNEE, 2.5, 3.8)
    core(p, [on(0.1), on(0.34) + Yv * 0.4, on(0.64) + Yv * 0.3, on(0.9)], [1.4, 2.6, 2.3, 1.1], 7)
    rock(p, (0, 1.0, -4.0), (2.8, 2.7, 1.9), 5)
    rock(p, (0, -1.3, -13.4), (2.7, 2.6, 2.1), 14)

    # The cluster of blades that grows up from the ankle: a great one in front, two at the sides, two at the back.
    ice(p, (0, 2.2, -16.8), (0, 6.9, 5.6), 2.9, (0, 1, -0.2), 0.62, 61, bands=(0.2, 0.55))
    for s in (-1, 1):
        ice(p, (s * 2.9, 0.4, -16.6), (s * 4.7, 3.9, -1.0), 1.9, (s, 0.4, 0), 0.66, 70 + s, bands=(0.2, 0.55))
        ice(p, (s * 2.7, -2.6, -16.0), (s * 3.6, -4.9, -1.4), 1.8, (s * 0.4, -1, 0), 0.68, 80 + s, bands=(0.24,))
        ice(p, (s * 1.9, 3.0, -13.6), (s * 2.9, 6.9, -5.6), 1.1, (s * 0.4, 1, 0), 0.7, 90 + s, crack=False)
        shard_(p, (s * 3.6, -0.2, -10.0), (s * 5.45, -0.8, -3.8), 0.95, (s, 0, 0), "Accent")
        shard_(p, (s * 3.0, -3.6, -10.0), (s * 3.6, -6.4, -6.0), 0.85, (0, -1, 0), "Accent")
        for t, z in ((0.3, -5.0), (0.72, -12.6)):
            struts(p, on(t) + Xv * s * 1.6, (s * 3.7, 1.6 if z > -8 else 0.8, z), 0.4)
        struts(p, (s * 1.6, -0.8, -6.0), (s * 3.2, -3.6, -6.0))
        # Coolant pipes down the back with frost sleeves.
        hose(p, [KNEE + V((s * 1.9, -1.9, -1.0)), (s * 1.9, -2.6, -6.4), (s * 1.7, -3.2, -11.4), ANKLE + V((s * 1.5, -1.0, 1.6))], 0.36)
        for z, y in ((-6.4, -2.6), (-11.4, -3.2)):
            collar(p, V((s * 1.82 if z > -8 else s * 1.7, y, z)), d, 0.72, 0.4, "Accent")
    root(p, (0, 2.2, -15.4), 2.6, 63, 1.8)
    for s in (-1, 1):
        root(p, (s * 2.9, 0.4, -15.3), 2.2, 65 + s, 1.9)
        root(p, (s * 2.5, -2.4, -15.0), 2.0, 68 + s, 1.6)
    plate_(p, (0, 4.9, -8.2), (0, 1, -0.22), [(-1.1, -2.0), (0, -2.9), (1.1, -2.0), (1.3, 1.4), (-1.3, 1.4)], 0.8, "Secondary")
    struts(p, on(0.45), (0, 4.9, -8.0), 0.55)
    crack_(p, [(0.3, 5.9, -7.0), (-0.4, 5.85, -8.1), (0.3, 5.6, -9.2), (-0.1, 5.4, -10.3)], 0.18)

    # The ram behind the shin.
    joint(p, (-1.8, -4.2, -9.4), (1.8, -4.2, -9.4), 0.8)
    struts(p, on(0.45), (0, -4.2, -9.4), 0.55)
    for s in (-1, 1):
        ram(p, (s * 0.8, -4.2, -9.4), (s * 0.8, -4.4, -17.6), 0.66, 0.4)
    struts(p, (0, -4.4, -17.6), ANKLE, 0.6)
    joint(p, (-1.7, -4.4, -17.6), (1.7, -4.4, -17.6), 0.66)


# ---------------------------------------------------------------- foot


def hoof(p, top, low, out, w, seed):
    """A toe of the hoof: a block of ice, flat on the ground, with a frost edge and an iron band."""
    top, low = V(top), V(low)
    out = V((out[0], out[1], 0)).normalized()
    side = out.cross(Zv)

    def ring_(c, wide, deep):
        return [tuple(c + side * wide * u + out * deep * v) for u, v in ((-1, -0.7), (-0.55, -1), (0.55, -1), (1, -0.7), (0.85, 0.55), (0, 1), (-0.85, 0.55))]

    mid = top.lerp(low, 0.55) + out * 0.35
    p.far.loft("Secondary", FLAT, [ring_(top, w * 0.55, w * 0.45), ring_(mid, w * 0.95, w * 0.8)])
    end = V((low.x, low.y, -24.95))
    edge = mid.lerp(end, 0.62)
    p.far.loft("Primary", FLAT, [ring_(mid, w * 0.95, w * 0.8), ring_(edge, w * 0.99, w * 0.83)])
    p.far.loft("Accent", FLAT, [ring_(edge, w * 0.99, w * 0.83), ring_(end, w * 1.0, w * 0.85)])
    a = mid + out * w * 0.8 + Zv * 0.3  # one ice blade that lies over the toe
    shard_(p, a + Zv * 0.9, a + out * 0.9 - Zv * 2.3, w * 0.36, out, "Accent", seed)
    c = top.lerp(mid, 0.3)
    p.far.loft("Hardware", FLAT, [ring_(c - Zv * 0.35, w * 0.85, w * 0.72), ring_(c + Zv * 0.35, w * 0.72, w * 0.62)])
    for u in (-0.45, 0.45):  # on the two front faces of the band
        s = 1 if u > 0 else -1
        rivet_(p, c + side * w * 0.785 * u + out * w * 0.67 * 0.76, out * 0.91 + side * s * 0.41, 0.3, "Detail")


def foot(p):
    drum_(p, ANKLE + V((0, 0, -0.9)), 2.1, 3.5)
    # A stone ankle block and sole, with the blue light in its cracks.
    rock(p, (0, -1.0, -21.9), (3.4, 3.4, 1.9), 9)
    core(p, [(0, -0.6, -20.6), (0, 0.4, -22.0), (0, 1.0, -23.4)], [1.8, 2.6, 1.8], 12)
    p.far.slab("Hardware", face((0, 0.0, -25.0), X, Y, Z), [(-3.6, -4.6), (3.6, -4.6), (4.6, -1.0), (3.8, 4.0), (-3.8, 4.0), (-4.6, -1.0)], 0.9, 0.2)
    for s in (-1, 1):
        hoof(p, (s * 1.5, 1.8, -19.6), (s * 2.3, 4.2, -25), (s * 0.3, 1), 2.1, 3)
        hoof(p, (s * 3.0, -1.0, -20.4), (s * 4.5, -1.2, -25), (s, 0), 1.45, 4)
        shard_(p, (s * 3.0, 1.0, -21.0), (s * 5.2, 2.3, -23.4), 0.8, (s, 0, 1))
        struts(p, (s * 1.2, 0.0, -21.0), (s * 2.0, 2.0, -20.6))
    hoof(p, (0, -3.0, -19.8), (0, -4.8, -25), (0, -1), 2.4, 5)
    shard_(p, (0, 3.0, -20.0), (0, 5.2, -18.2), 0.9, (0, 0, 1), "Accent")


def build():
    return make("ExtinctionLeg2", PAINTS, thigh, shin, foot)


def make(name, paints, thigh_, shin_, foot_):
    b = Remake(name, (12, 16, 50), paints, MESHES)
    b.shine = dict(Primary=(0.3, 0.25), Secondary=(0.1, 0.7), Accent=(0.2, 0.4), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    mount(b.node("keepmount", soft=0))
    for nm, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        p = b.node(nm)
        p.far = b.node(f"keep{nm}", soft=0)  # clean low shapes that the far model keeps as they are
        p.trim = b.node(f"trim{nm}", soft=0, ornament=True)  # only close up
        build_(p)
    # One tiny stud of each color in every main node. A mesh with nothing but kept and close-up faces would keep the close-up
    # ones, torn to shards, in the far model.
    for nm, at in (("thigh", HIP), ("shin", KNEE), ("foot", ANKLE + V((0, 0, -0.9)))):
        q = next(n[1] for n in b.nodes if n[0] == nm)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            a = TAU * i / 5
            c = at + V((0, math.cos(a), math.sin(a))) * 0.5
            spun(q, ch, c - Xv * 0.1, c + Xv * 0.1, [(0, 0.1), (1, 0.1)], 6)
    return b
