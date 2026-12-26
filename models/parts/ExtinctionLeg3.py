"""Bare Bones: a two-legged mech's leg of old bone, a spine down the thigh and a cage of ribs down the shin round a green light.

The bones follow the vertebrae, ribs, shoulder blades and toe bones of a big theropod skeleton
(https://www.amnh.org/exhibitions/permanent/saurischian-dinosaurs/tyrannosaurus-rex). The bent mech leg follows the legs of
Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and
MechWarrior Online (https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1),
ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionLeg import ANKLE, HIP, KNEE, V, Xv, Yv, Zv, collar, hose, joint, ram, rivet_
from parts.ExtinctionLeg2 import core, drum_, make, struts

GRADE = "Extinction"
PAINTS = dict(
    Primary="#d6cba9",  # old bone
    Secondary="#4a4d3b",  # dried hide
    Accent="#7f8c4c",  # moss
    Hardware="#17191c",
    Detail="#878c90",
    Glow="#22d455",
)
GLOW = "#22d455"
PLAIN = 9000
STEPS = [(0.0, 0.1, 0.02), (0.01, 0.3, 0.05), (0.03, 0.62, 0.12), (0.15, 0.95, 0.3), (0.7, 1.0, 0.7)]


def rot(point):
    q = V(point)
    return STEPS, 0.5 + 0.55 * noise.noise(q * 0.45) + 0.4 * noise.noise(q * 1.2 + V((5.3, 1.1, 2.2)))


SHADES = {f"Glow.{cap}": lit(GLOW, rot) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- bones


def bone(p, pts, radii, ch="Primary", sides=6):
    """A bone through points, with its own thickness at each of them: thick knobs at the ends and a thin waist."""
    pts = [V(q) for q in pts]
    rings, last = [], None
    for i, c in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = last if last else (Xv if abs(t.x) < 0.8 else Zv)
        u = (u - t * u.dot(t)).normalized()
        last = u
        w = t.cross(u)
        rings.append([tuple(c + (u * math.cos(TAU * k / sides) + w * math.sin(TAU * k / sides)) * radii[i]) for k in range(sides)])
    p.far.loft(ch, FLAT, rings)


def long_bone(p, a, b, r, ch="Primary"):
    a, b = V(a), V(b)
    bone(p, [a, a.lerp(b, 0.08), a.lerp(b, 0.2), a.lerp(b, 0.5), a.lerp(b, 0.8), a.lerp(b, 0.92), b], [r * 0.7, r * 1.25, r * 0.95, r * 0.68, r * 0.95, r * 1.3, r * 0.75], ch)


def rib(p, pts, tall, thick, ch="Primary", band=0.3):
    """A flat curved rib, wide up and down. It thins toward its tip. An iron band with bolts goes round it at `band`."""
    path = curve([V(q) for q in pts], 2)
    n = len(path) - 1

    def ring_(i, grow=1.0):
        c = path[i]
        t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        up = (Zv - t * t.z).normalized()
        out = t.cross(up)
        k = 1.0 if i < n * 0.55 else 1.0 - (i / n - 0.55) * 0.95
        h, w = tall * k * grow, thick * (0.75 + 0.25 * k) * grow
        return [tuple(c + up * y * h + out * x * w) for x, y in ((0.3, -1), (1, 0), (0.3, 1), (-1, 0.55), (-1, -0.55))]

    p.far.loft(ch, FLAT, [ring_(i) for i in range(n + 1)])
    i = max(1, int(n * band))
    a, b = path[i], path[i + 1]
    d = (b - a).normalized()
    up = (Zv - d * d.z).normalized()
    out = d.cross(up)
    for part, chn, grow in ((p.far, "Hardware", 1.22),):
        loop_ = [V(q) for q in ring_(i, grow)]
        part.loft(chn, FLAT, [[tuple(q - d * 0.34) for q in loop_], [tuple(q + d * 0.34) for q in loop_]])
    for e in (-1, 1):
        rivet_(p, a + out * e * thick * 1.2, out * e, 0.3, "Detail")
    # A crack and two growth ridges in the old bone.
    for k in (0.52, 0.68):
        j = int(n * k)
        d = (path[j + 1] - path[j]).normalized()
        loop_ = [V(q) for q in ring_(j, 1.12)]
        p.trim.loft("Accent", FLAT, [[tuple(q - d * 0.17) for q in loop_], [tuple(q + d * 0.17) for q in loop_]])


def vertebra(p, at, up, back, wide, high, deep, ch="Primary", spike=2.0, wings=True):
    """One bone of a spine: a waisted drum, a spine that sticks out toward `back` and two short wings."""
    at, up, back = V(at), V(up).normalized(), V(back).normalized()
    back = (back - up * back.dot(up)).normalized()
    side = up.cross(back)

    def ring_(z, k):
        return [tuple(at + up * z * high + side * math.cos(TAU * (i + 0.5) / 7) * wide * k + back * math.sin(TAU * (i + 0.5) / 7) * deep * k) for i in range(7)]

    p.far.loft(ch, FLAT, [ring_(-0.5, 0.82), ring_(-0.28, 1.0), ring_(0.0, 0.76), ring_(0.28, 1.0), ring_(0.5, 0.82)])
    root_, tip = at + back * deep * 0.6, at + back * (deep + spike) - up * high * 0.45
    p.far.loft(ch, FLAT, [[tuple(c + side * w), tuple(c + up * h), tuple(c - side * w), tuple(c - up * h)]
                          for c, w, h in ((root_, wide * 0.32, high * 0.36), (root_.lerp(tip, 0.6) + up * 0.15, wide * 0.2, high * 0.27), (tip, 0.12, 0.14))])
    if wings:
        for s in (-1, 1):
            a = at + side * s * wide * 0.6
            bone(p, [a, a + side * s * wide * 0.6 + back * 0.3, a + side * s * wide * 0.85 + back * 0.55], [high * 0.24, high * 0.17, high * 0.24], ch, 4)
    f = frame(at - back * deep * 0.72, side, up)
    n = f.to_3x3() @ V((0, 0, 1))
    if n.dot(back) > 0:
        f = frame(at - back * deep * 0.72, -side, up)
    p.trim.slab("Secondary", f, box(-wide * 0.45, -high * 0.2, wide * 0.45, high * 0.2, 0.2), 0.4, 0.1)
    for s in (-1, 1):
        rivet_(p, at - back * (deep * 0.72 + 0.35) + side * s * wide * 0.28, -back, 0.27, "Detail")


def disc(p, a, b, r):
    """The moss grown gristle between two bones of a spine."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    m = a.lerp(b, 0.5)
    spun(p.far, "Accent", m - d * 0.45, m + d * 0.45, [(0, r), (1, r)], 6)


def scapula(p, z, y, wide, long, lean, ch, seed):
    """A shoulder blade that floats behind the thigh and falls back, with a ridge down it and a ragged lower edge."""
    top = V((0, y, z))
    down = V((0, -math.sin(lean), -math.cos(lean)))
    out = V((0, -math.cos(lean), math.sin(lean)))

    def at(u, v, deep=0.0):
        return top + down * long * v + Xv * u * wide + out * (deep - u * u * 1.0)

    rows = [(0.0, 0.45), (0.2, 0.85), (0.45, 1.0), (0.7, 0.8), (0.88, 0.42), (1.0, 0.1)]
    rings = []
    for v, w in rows:
        rings.append([tuple(at(u * w, v, dp)) for u, dp in ((-1, 0.0), (-0.85, 0.55), (-0.2, 0.62), (0, 0.95), (0.2, 0.62), (0.85, 0.55), (1, 0.0), (0, -0.15))])
    p.far.loft(ch, FLAT, rings)
    bone(p, [at(0, -0.04, 0.8), at(0, 0.12, 1.05), at(0, 0.6, 1.0), at(0, 0.94, 0.75)], [0.75, 0.52, 0.4, 0.3], "Primary" if ch == "Secondary" else "Secondary", 6)
    for s in (-1, 1):
        for v, w, k in ((0.55, 0.95, 1.0),):
            a = at(s * w * 0.9, v, 0.2)
            bone(p, [a, a + Xv * s * 0.55 + down * 0.9 * k, a + Xv * s * 0.6 + down * 2.3 * k], [0.55, 0.36, 0.05], "Primary", 4)
        for v in (0.22, 0.55):
            rivet_(p, at(s * 0.55, v, 0.6), out, 0.36, "Detail")
        hole = [at(s * u, v, dp) for u, v, dp in ((0.24, 0.26, 0.64), (0.38, 0.28, 0.62), (0.56, 0.64, 0.54), (0.46, 0.66, 0.56))]
        p.far.loft("Hardware", FLAT, [[tuple(q - out * 0.2) for q in hole], [tuple(q + out * 0.22) for q in hole]])
    struts(p, (0, y + 2.6, z - long * 0.3), at(0, 0.35, 0.1), 0.55)


# ---------------------------------------------------------------- thigh

SPINE = [(21.0, 3.9), (17.8, 4.55), (14.5, 4.85), (11.2, 4.75), (7.9, 4.45)]


def thigh(p):
    d = (KNEE - HIP).normalized()

    def on(t):
        return HIP.lerp(KNEE, t)

    for s in (-1, 1):  # yoke cheeks from the mount down to the hip
        f = face((s * 3.0, -0.7, 21.3), (0, -s, 0), Z, (s, 0, 0))
        p.far.slab("Hardware", f, box(-2.0, -2.4, 2.0, 2.1, 0.8), 0.9, 0.2)
        for u in (-1.2, 1.2):
            p.trim.bolt(f, u, 1.2, 0.9, 0.34)
    drum_(p, HIP, 2.9, 4.5)
    core(p, [on(0.14), on(0.36) + Yv * 0.3, on(0.64) + Yv * 0.4, on(0.86)], [1.5, 2.4, 2.2, 1.2], 15)

    # The spine down the front, and four ribs on each side that reach back round the light.
    for i, (z, y) in enumerate(SPINE):
        vertebra(p, (0, y, z), (0, 0, 1), (0, 1, 0), 1.9, 2.5, 1.3, "Primary", 1.0, False)
        struts(p, (0, 0.8, z - 0.4), (0, y - 0.8, z), 0.45)
        if i:
            disc(p, (0, SPINE[i - 1][1], SPINE[i - 1][0]), (0, y, z), 1.25)
    for i, (z, y) in enumerate(SPINE[1:4]):
        z += 0.4
        k = (0.96, 1.0, 0.9)[i]
        for s in (-1, 1):
            rib(p, [(s * 1.6, y - 0.1, z + 0.2), (s * 4.3 * k, y - 1.7, z - 0.3), (s * 5.1 * k, 0.4, z - 1.2), (s * 3.4 * k, -2.4, z - 2.4)], 0.9, 0.55)
    for s in (-1, 1):
        # Dark beams beside the light, and a hose.
        a, b = HIP + V((s * 2.4, -0.6, -1.0)), KNEE + V((s * 2.4, -0.8, 1.4))
        pipe(p.far, "Hardware", [a, a.lerp(b, 0.5) - Yv * 0.8, b], 0.65, 6, 1)
        for t in (0.3, 0.68):
            collar(p, a.lerp(b, t) - Yv * 0.8 * math.sin(math.pi * t), d, 1.0, 0.45, "Accent" if t > 0.5 else "Detail")
        hose(p, [(s * 1.6, -2.6, 19.0), (s * 1.9, -3.2, 15.0), (s * 1.9, -2.4, 9.6), (s * 1.7, -0.6, 4.6)], 0.34)
        for z, y in ((15.0, -3.15), (9.8, -2.42)):
            collar(p, V((s * 1.9, y, z)), V((0, 0.15, -1)).normalized(), 0.7, 0.4)
        # The knuckle of the thigh bone over the knee.
        long_bone(p, (s * 2.6, 0.2, 9.6), (s * 3.3, 2.0, 3.0), 1.05)
        collar(p, V((s * 2.95, 1.1, 6.3)), V((s * 0.1, 0.26, -0.96)).normalized(), 1.0, 0.5, "Accent")
        struts(p, (s * 1.4, 0.2, 9.4), (s * 2.6, 0.2, 9.4))

    # Three shoulder blades float behind, one over the next.
    scapula(p, 22.2, -3.2, 3.9, 6.6, 0.3, "Primary", 1)
    scapula(p, 18.0, -3.0, 3.6, 6.2, 0.34, "Secondary", 2)
    scapula(p, 13.9, -2.8, 3.2, 5.6, 0.36, "Primary", 3)

    joint(p, (-2.0, -3.4, 8.6), (2.0, -3.4, 8.6), 0.75)
    struts(p, (0, -1.0, 10.0), (0, -3.4, 8.6), 0.6)
    for s in (-1, 1):
        ram(p, (s * 0.85, -3.4, 8.6), (s * 0.85, -1.4, 3.6), 0.68, 0.42)
    joint(p, (-2.0, -1.4, 3.6), (2.0, -1.4, 3.6), 0.7)
    struts(p, (0, -1.4, 3.6), on(0.92), 0.55)


# ---------------------------------------------------------------- shin


def shin(p):
    d = (ANKLE - KNEE).normalized()

    def on(t):
        return KNEE.lerp(ANKLE, t)

    drum_(p, KNEE, 2.55, 3.7)
    core(p, [on(0.1), on(0.32) + Yv * 0.3, on(0.62) + Yv * 0.3, on(0.9)], [1.5, 2.9, 2.6, 1.2], 23)

    # The kneecap in front, and a mossy bone boss on each side.
    vertebra(p, (0, 5.0, 1.0), (0, 0, 1), (0, 1, 0), 1.7, 2.8, 1.1, "Primary", 0.9, False)
    struts(p, KNEE, (0, 4.6, 1.0), 0.7)
    for s in (-1, 1):
        f = face((s * 3.75, 2.0, 0.9), (0, -s, 0), Z, (s, 0, 0))
        p.far.slab("Accent", f, [(-2.2, -0.6), (-1.0, -3.9), (0.6, -4.9), (1.8, -0.8), (1.6, 2.8), (0.0, 4.4), (-1.8, 2.6)], 0.95, 0.35)
        c = V((s * 4.6, 2.0, 1.1))
        spun(p.far, "Secondary", c, c + Xv * s * 0.6, [(0, 1.7), (0.6, 1.6), (1, 1.25)], 8)
        spun(p.far, "Primary", c + Xv * s * 0.5, c + Xv * s * 1.2, [(0, 1.05), (0.6, 0.85), (1, 0.3)], 7)
        for u, v in ((-1.4, 1.8), (1.0, 2.2), (-1.3, -1.4), (0.5, -3.5)):
            p.trim.bolt(f, u, v, 0.95, 0.3)

    # The breast bone down the front, where the ribs end.
    front_rail = [V((0, 4.5, -3.6)), V((0, 4.4, -7.4)), V((0, 3.4, -11.6)), V((0, 1.6, -16.0))]
    pipe(p.far, "Hardware", front_rail, 0.55, 5, 1)
    for i in (0, 2):
        a, b = front_rail[i], front_rail[i + 1]
        collar(p, a.lerp(b, 0.5), (b - a).normalized(), 0.95, 0.5, "Accent")
        struts(p, on(0.2 + 0.28 * i), a.lerp(b, 0.5), 0.4)

    # Five pairs of ribs from the back round to the front.
    for i in range(5):
        z = -2.8 - i * 2.65
        k = (0.9, 1.0, 1.0, 0.9, 0.74)[i]
        back = -2.6 - (0.2, 0.7, 0.8, 0.6, 0.3)[i]
        nose = (5.0, 5.0, 4.4, 3.6, 2.6)[i]
        for s in (-1, 1):
            rib(p, [(s * 1.9, back, z + 0.3), (s * 4.4 * k, back + 1.2, z), (s * 5.2 * k, 0.9, z - 0.7), (s * 3.6 * k, nose - 0.6, z - 1.6), (s * 0.5, nose - 0.1, z - 2.2)], 0.66, 0.5, band=0.2)
            a, b = on(0.12 + 0.17 * i), V((s * 1.9, back, z + 0.3))
            pipe(p.far, "Detail", [a, b], 0.36, 3, 1)
            spun(p.trim, "Detail", a, b, [(0, 0.4), (1, 0.4)], 10)

    # The small of the spine at the back, over the ram.
    last = None
    for i, (z, y) in enumerate(((-2.8, -3.9), (-5.6, -4.4), (-8.4, -4.3))):
        vertebra(p, (0, y, z), (0, 0, 1), (0, -1, 0), 1.3, 2.1, 1.0, "Primary", 0.3, False)
        struts(p, (0, -1.0, z), (0, y + 0.6, z), 0.45)
        if last:
            disc(p, last, (0, y, z), 0.95)
        last = (0, y, z)

    # A long dried hide is still bolted over that spine, from the knee down to the ram.
    hide = [((-3.7, -0.4), 0.9), ((-5.4, -2.8), 2.0), ((-5.9, -5.8), 2.4), ((-5.6, -8.6), 1.9), ((-4.7, -11.6), 0.25)]
    rings = [[(-w, y + 0.55, z), (-w * 0.55, y - 0.1, z), (0, y - 0.45, z), (w * 0.55, y - 0.1, z), (w, y + 0.55, z), (0, y + 0.35, z)] for (y, z), w in hide]
    p.far.loft("Secondary", FLAT, rings)
    for (y, z), w in hide[1:4]:
        pipe(p.far, "Accent", [(-w - 0.05, y + 0.55, z), (-w * 0.55, y - 0.2, z), (0, y - 0.55, z), (w * 0.55, y - 0.2, z), (w + 0.05, y + 0.55, z)], 0.26, 4, 1)
        # The bolts sit on the hide where it is, because it bends in above each band.
        (y1, z1), w1 = hide[hide.index(((y, z), w)) - 1]
        t = 0.8 / (z1 - z)
        yy, ww = y + (y1 - y) * t, w + (w1 - w) * t
        for x in (-ww * 0.5, ww * 0.5):
            rivet_(p, (x, yy - 0.13, z + 0.8), (0, -1, 0), 0.3, "Detail")

    # The ram behind the lower shin.
    joint(p, (-1.8, -4.2, -10.6), (1.8, -4.2, -10.6), 0.75)
    struts(p, on(0.5), (0, -4.2, -10.6), 0.55)
    for s in (-1, 1):
        ram(p, (s * 0.8, -4.2, -10.6), (s * 0.8, -4.4, -17.6), 0.66, 0.4)
        hose(p, [KNEE + V((s * 1.5, -2.0, -0.6)), (s * 1.3, -2.8, -7.0), (s * 1.3, -3.0, -12.6), ANKLE + V((s * 1.3, -0.8, 1.6))], 0.32)
        for z, y in ((-7.0, -2.8), (-12.6, -3.0)):
            collar(p, V((s * 1.3, y, z)), d, 0.66, 0.4)
    struts(p, (0, -4.4, -17.6), ANKLE, 0.6)
    joint(p, (-1.7, -4.4, -17.6), (1.7, -4.4, -17.6), 0.66)


# ---------------------------------------------------------------- foot


def toe(p, a, b, c, r, sleeve=True):
    """A toe of three bones: the long one from the ankle, a knuckle, and a broad blunt last bone flat on the ground."""
    a, b, c = V(a), V(b), V(c)
    out = V((c.x - a.x, c.y - a.y, 0)).normalized()
    side = out.cross(Zv)
    long_bone(p, a, b, r * 0.72)

    def ring_(q, wide, low, high):
        return [tuple(V((q.x, q.y, 0)) + side * wide * u + Zv * (low + (high - low) * v)) for u, v in ((-1, 0), (-0.85, 0.65), (0, 1), (0.85, 0.65), (1, 0))]

    mid = b.lerp(c, 0.55)
    p.far.loft("Primary", FLAT, [ring_(b - out * 0.2, r * 0.75, b.z - r * 0.8, b.z + r * 0.8), ring_(mid, r * 1.05, -24.6, mid.z + r * 0.75),
                                 ring_(c + out * 0.5, r * 0.75, -24.75, -23.8)])
    spun(p.far, "Accent" if sleeve else "Detail", b - side * r * 1.15, b + side * r * 1.15, [(0, r * 0.4), (0.15, r * 0.62), (0.85, r * 0.62), (1, r * 0.4)], 8)
    for s in (-1, 1):
        rivet_(p, b + side * s * r * 1.15, side * s, 0.34, "Detail")
    p.far.loft("Hardware", FLAT, [ring_(mid - out * 1.0, r * 0.8, -25.0, -24.45), ring_(c + out * 0.2, r * 0.6, -25.0, -24.5)])


def foot(p):
    drum_(p, ANKLE + V((0, 0, -0.9)), 2.1, 3.4)
    core(p, [(0, -1.8, -20.6), (0, 0.2, -21.6), (0, 1.6, -22.6)], [1.6, 2.0, 1.2], 31)
    p.far.slab("Hardware", face((0, -0.6, -25.0), X, Y, Z), [(-2.6, -2.8), (2.6, -2.8), (3.2, 0.2), (2.0, 2.8), (-2.0, 2.8), (-3.2, 0.2)], 2.3, 0.4)
    vertebra(p, (0, 1.6, -20.4), (0, -0.5, 1), (0, 0.9, 0.5), 2.0, 1.8, 1.2, "Primary", 0.6, False)
    toe(p, (0, 1.0, -21.2), (0, 3.4, -22.4), (0, 5.4, -24.0), 1.4)
    for s in (-1, 1):
        toe(p, (s * 1.8, 0.0, -21.2), (s * 3.4, 2.2, -22.6), (s * 4.4, 4.0, -24.0), 1.25)
        toe(p, (s * 2.2, -1.6, -21.6), (s * 3.9, -2.4, -22.8), (s * 4.7, -3.6, -24.0), 1.0, False)
        struts(p, (s * 1.0, -2.0, -19.4), (s * 2.4, -0.2, -22.0))
    toe(p, (0, -2.6, -21.2), (0, -4.2, -22.3), (0, -5.5, -24.0), 1.35)


def build():
    return make("ExtinctionLeg3", PAINTS, thigh, shin, foot)
