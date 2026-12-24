"""Pillar of Law: a leg built as a temple column of white marble staves with bright gold ends, ringed by floating tablets of the law.

The fluted shaft and the scrolled Ionic capital follow Greek temple columns (https://en.wikipedia.org/wiki/Ionic_order), the knee
medallion the scales of Justice (https://en.wikipedia.org/wiki/Lady_Justice). The bent mech leg follows the two-legged mechs of
Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and
MechWarrior Online (https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1),
ankle (0,-2.6,-18), sole z = -25."""

from parts.GodLeg import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#ebe7dc",  # white marble
    Secondary="#7c6432",  # old bronze
    Accent="#f2bc2c",  # bright gold
    Hardware="#1a1c21",
    Detail="#77808a",
    Glow="#ffd21e",
)
GLOW = "#ffd21e"
PLAIN = 10300
MESHES = meshes()


def warm(glow):
    steps = [(0.2, 0.08, 0.0), (0.55, 0.28, 0.0), (0.88, 0.55, 0.02), (1.0, 0.8, 0.12), (1.0, 0.97, 0.6)]

    def shown(at):
        q = V(at)
        return steps, 0.55 + 0.4 * noise.noise(q * 0.55) + 0.25 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))

    return lit(glow, shown)


SHADES = {f"Glow.{cap}": warm(GLOW) for cap in ("Thigh", "Shin", "Foot")}


def stave(p, a, b, out, w, deep, tip=1.0, channel="Primary"):
    """A marble stave with two flutes, and a pointed gold shoe on both ends."""
    a, b, out = V(a), V(b), V(out).normalized()
    up = (b - a).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)
    long = (b - a).length

    def ring_(c, wide, d):
        return [tuple(c + side * wide * x + out * d * y) for x, y in ((-1, -0.35), (-1, 0.45), (-0.62, 1), (0, 0.82), (0.62, 1), (1, 0.45), (1, -0.35))]

    rows = [(0.0, 0.8), (0.16, 0.96), (0.5, 1.08), (0.84, 0.96), (1.0, 0.82)]
    p.main.loft(channel, FLAT, [ring_(a.lerp(b, t), w * k, deep * k) for t, k in rows])
    for x in (-0.34, 0.34):  # the flutes: a dark groove strip raised out of each hollow
        pipe(p.far, "Secondary", [a.lerp(b, t) + side * w * k * x + out * (deep * k * 0.93 + 0.05) for t, k in rows[1:4]], 0.17, 3, 1)
    for end, way, k in ((a, -up, 0.8), (b, up, 0.82)):
        base = end - way * long * 0.11
        rings = [ring_(base, w * 1.14, deep * 1.2), ring_(end + way * 0.25, w * k * 1.2, deep * k * 1.28), ring_(end + way * (0.25 + tip * 0.55), w * 0.55, deep * 0.75), ring_(end + way * (0.25 + tip), 0.12, deep * 0.25)]
        if way.z < 0:
            rings = rings[::-1]
        p.far.loft("Accent", FLAT, rings)
        spot = base + out * deep * 1.16
        gem(p, spot + way * 0.55, out, w * 0.28)
        for x in (-0.6, 0.6):
            stud(p, a.lerp(b, 0.5) + (end - a.lerp(b, 0.5)) * 0.55 + side * w * x + out * deep * 0.95, out, 0.24, "Accent")


def band(p, at, rx, ry, high, ch="Accent", sides=16, studs=8):
    """A gold hoop around the staves, with bolts."""
    at = V(at)

    def pt(i, g, z):
        a = TAU * i / sides
        return tuple(at + Xv * math.cos(a) * (rx + g) + Yv * math.sin(a) * (ry + g) + Zv * z)

    rings = [[pt(i, g, z) for g, z in ((-0.45, -high / 2), (0, -high / 2), (0.18, 0), (0, high / 2), (-0.45, high / 2))] for i in range(sides + 1)]
    p.far.loft(ch, FLAT, rings, caps=False) if False else p.far.loft(ch, FLAT, rings)
    for i in range(studs):
        a = TAU * (i + 0.5) / studs
        out = V((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
        stud(p, at + V((math.cos(a) * rx, math.sin(a) * ry, 0)) + out * 0.08, out, 0.3, "Primary")


def tablet(p, at, out, w, h):
    """A floating tablet of the law: marble with a rounded head, a gold frame and raised lines of script."""
    at, out = V(at), V(out).normalized()
    f = face(at, Zv.cross(out), Z, out)
    shape = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * 0.22), (w * 0.28, h * 0.43), (0, h / 2), (-w * 0.28, h * 0.43), (-w / 2, h * 0.22)]
    p.main.slab("Primary", f @ Matrix.Translation((0, 0, -0.3)), shape, 0.65, 0.14)
    edge = [f @ V((x, y, 0.05)) for x, y in shape + shape[:1]]
    pipe(p.far, "Accent", edge, 0.24, 3, 1)
    pipe(p.trim, "Accent", edge, 0.27, 8, 1)
    for i, long in enumerate((0.62, 0.76, 0.54)):
        y = h * (0.12 - i * 0.2)
        p.far.slab("Secondary", f @ Matrix.Translation((0, y, 0.3)), box(-w * long / 2, -h * 0.045, w * long / 2, h * 0.045), 0.2, 0.05)
    spun(p.far, "Glow", f @ V((0, h * 0.29, 0.25)), f @ V((0, h * 0.29, 0.75)), [(0, w * 0.14), (1, w * 0.06)], 6)


def thigh(p):
    mount(p)
    drum(p, HIP, 4.2, 2.9)
    bones(p, HIP, KNEE, 1.6)
    core(p, (0, -0.4, 17.6), (0, 2.1, 6.0), [1.2, 2.2, 2.35, 2.1, 1.2])
    # The column: six fluted staves around the light.
    top, low = V((0, 0.0, 21.9)), V((0, 2.4, 6.2))
    for i in range(6):
        a = TAU * i / 6
        o = V((math.sin(a), math.cos(a), 0))
        k = 1.0 if i % 3 else 1.12
        stave(p, low + o * 2.75, top + o * 3.05, o, 1.08 * k, 1.05 * k)
    # A base hoop under the hip and a collar over the knee.
    band(p, (0, 0.55, 18.6), 4.15, 4.15, 1.0, studs=10)
    band(p, (0, 2.0, 9.4), 3.95, 3.95, 1.0, studs=10)
    for s in (-1, 1):
        lug(p, (s * 1.0, -0.6, 18.6), (s * 3.9, 0.5, 18.6), 0.55)
        lug(p, (s * 1.0, 1.8, 9.4), (s * 3.7, 2.0, 9.4), 0.55)
    # A short drum of marble and gold that closes the column over the knee.
    turned(p, "Primary", (0, 2.3, 4.9), (0, 2.6, 3.3), [(0, 2.3), (0.2, 2.6), (1, 2.3)], 10, 28, p.main)
    band(p, (0, 2.45, 4.1), 2.75, 2.75, 0.6, sides=12, studs=8)
    # Floating tablets of the law around the thigh.
    for i, a in enumerate((0.0, 1.62, math.pi, -1.62)):
        o = V((math.sin(a), math.cos(a), 0))
        wide = 5.0 if i in (1, 3) else 4.8
        spot = V((0, 1.3, 13.8)) + o * (5.0 if i in (1, 3) else 5.8)
        tablet(p, spot, o, wide * 0.84, 5.6)
        for z in (-1.6, 1.6):
            pipe(p.far, "Glow", [V((0, 1.3, 13.8 + z)) + o * 1.8, spot + V((0, 0, z)) - o * 0.2], 0.22, 4, 1)
            k = V((0, 1.3, 13.8 + z)) + o * 3.9
            turned(p, "Detail", k - o * 0.3, k + o * 0.3, [(0, 0.46), (1, 0.46)], 6, 14)
    # The ram behind.
    lug(p, (-2.3, -3.6, 16.6), (2.3, -3.6, 16.6), 0.75)
    for s in (-1, 1):
        ram(p, (s * 1.2, -3.6, 16.6), (s * 1.2, -1.4, 3.9), 0.72)
        hose(p, [(s * 2.2, -2.7, 20.6), (s * 2.9, -3.9, 15.0), (s * 2.9, -3.2, 9.6), (s * 2.3, -1.2, 4.4)], 0.32)
    lug(p, (-2.6, -1.4, 3.9), (2.6, -1.4, 3.9), 0.75)
    rod(p, (0, -3.6, 16.6), HIP + V((0, 0.4, -1.0)), 0.6)


def volute(p, x, y, z, r, turn):
    """One scroll of an Ionic capital: a marble roll with a gold spiral on its face."""
    turned(p, "Primary", (x, y - 1.0, z), (x, y + 0.6, z), [(0, r), (1, r)], 12, 30, p.main)
    pts = []
    for i in range(22):
        t = i / 21
        a = turn * t * TAU * 1.9 + math.pi / 2
        rr = r * (0.95 - 0.75 * t)
        pts.append(V((x + math.cos(a) * rr, y + 0.66 + t * 0.2, z + math.sin(a) * rr)))
    pipe(p.far, "Accent", pts[::2] + [pts[-1]], 0.22, 3, 1)
    pipe(p.trim, "Accent", pts, 0.26, 8, 2)
    gem(p, (x, y + 0.75, z), (0, 1, 0), r * 0.22)


def scales(p, at):
    """The knee's medallion: a gold disc with the scales of Justice in relief."""
    at = V(at)
    turned(p, "Accent", at, at + Yv * 0.9, [(0, 2.55), (0.7, 2.55), (1, 2.25)], 14, 40, p.main)
    turned(p, "Secondary", at + Yv * 0.6, at + Yv * 1.1, [(0, 1.95), (1, 1.95)], 14, 40)
    y = at.y + 1.22
    pipe(p.far, "Primary", [(at.x, y, at.z - 1.55), (at.x, y, at.z + 1.5)], 0.22, 4, 1)
    pipe(p.far, "Primary", [(at.x - 1.45, y, at.z + 1.0), (at.x + 1.45, y, at.z + 1.0)], 0.2, 4, 1)
    pipe(p.far, "Primary", [(at.x - 0.7, y, at.z - 1.55), (at.x + 0.7, y, at.z - 1.55)], 0.2, 4, 1)
    for s in (-1, 1):
        x = at.x + s * 1.2
        for d in (-0.55, 0.55):
            pipe(p.trim, "Primary", [(x, y, at.z + 1.0), (x + d, y, at.z - 0.2)], 0.15, 6, 1)
        pipe(p.far, "Primary", [(x - 0.66, y, at.z - 0.15), (x, y, at.z - 0.62), (x + 0.66, y, at.z - 0.15)], 0.2, 3, 1)
    gem(p, (at.x, y, at.z + 1.6), (0, 1, 0), 0.3)
    for i in range(12):
        a = TAU * i / 12
        stud(p, at + V((math.cos(a) * 2.25, 0.85, math.sin(a) * 2.25)), (0, 1, 0), 0.2, "Primary")


def shin(p):
    drum(p, KNEE, 3.7, 2.55)
    bones(p, KNEE, ANKLE + V((0, 0, 0.4)), 1.5)
    scales(p, (0, 5.3, 2.2))
    for s in (-1, 1):
        rod(p, KNEE + V((s * 1.9, 0.6, 0.6)), (s * 1.2, 5.5, 2.2), 0.5)
    a, b = V((0, 1.2, -5.0)), V((0, -1.0, -15.4))
    core(p, a, b, [2.3, 2.5, 2.6, 2.6], cage=False)
    # The capital: a square slab under the knee and two scrolls.
    for z, w, d, ch, high in ((-2.2, 4.9, 3.9, "Primary", 0.9), (-3.15, 4.3, 3.4, "Accent", 0.8)):
        p.main.slab(ch, face((0, 1.9, z), X, Y, Z), box(-w, -d, w, d, 0.6), high, 0.18)
        for s in (-1, 1):
            for u in (-0.66, 0, 0.66):
                stud(p, (s * w, 1.9 + u * d, z + high / 2), (s, 0, 0), 0.24, "Accent" if ch == "Primary" else "Primary")
    for s in (-1, 1):
        volute(p, s * 3.85, 5.0, -4.0, 1.75, s)
    band(p, (0, 1.45, -4.2), 4.0, 3.5, 1.0, studs=10)
    # The shaft: ten staves with light between them.
    for i in range(8):
        angle = TAU * i / 8
        o = V((math.sin(angle), math.cos(angle), 0))
        stave(p, b + o * 3.55, a + o * 3.25, o, 0.9, 0.95, 0.55)
    # The base: two gold tori with a bronze hollow between.
    for z, y, r, high, ch in ((-15.6, -1.0, 4.6, 1.2, "Accent"), (-16.75, -1.2, 4.35, 0.8, "Secondary"), (-18.0, -1.4, 5.1, 1.5, "Accent")):
        band(p, (0, y, z), r, r * 0.95, high, ch, 16, 12 if ch == "Accent" else 6)
    turned(p, "Hardware", (0, -1.3, -15.3), (0, -1.4, -18.4), [(0, 4.0), (1, 4.3)], 10, 30, p.main)
    # The ram and hoses behind the shaft.
    lug(p, (-2.2, -4.0, -3.6), (2.2, -4.0, -3.6), 0.75)
    ram(p, (0, -4.6, -3.6), (0, -5.6, -14.6), 0.8)
    lug(p, (-2.2, -5.6, -14.6), (2.2, -5.6, -14.6), 0.75)
    rod(p, (0, -5.6, -14.6), (0, -3.6, -16.8), 0.65)
    rod(p, (0, -1.6, -2.2), (0, -4.3, -3.6), 0.6)
    for s in (-1, 1):
        hose(p, [KNEE + V((s * 2.3, -2.2, -1.2)), V((s * 2.6, -4.3, -6.6)), V((s * 2.5, -5.0, -11.4)), V((s * 2.0, -4.6, -16.6))], 0.3)


def build():
    return make("GodLeg2", PAINTS, MESHES, thigh, shin, foot)
