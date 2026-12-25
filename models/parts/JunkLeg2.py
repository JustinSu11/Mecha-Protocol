"""Downspout: a junk mech leg made of torn gutter pipes on a dark core, with rusted flanges and a crooked drain elbow.

References, the games on the reference sheet: Phantom Brigade https://store.steampowered.com/app/553540 , MechWarrior 5:
Mercenaries https://store.steampowered.com/app/784080 , MechWarrior Online https://store.steampowered.com/app/342200 .
y is forward. The helpers come from JunkLeg."""

from parts.JunkLeg import *  # noqa: F403


def tube_sheet(a, b, r, a0, a1, r1=None):
    """A sheet bent into a pipe round the line a to b, from the angle a0 to a1. 0 is the front, +90 degrees is +x."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    front = u.cross(X).normalized()
    if front.y < 0:
        front = -front

    def P(s, v):
        t = math.radians(a0 + (a1 - a0) * s)
        k = r + ((r1 or r) - r) * v
        return a.lerp(b, v) + X * math.sin(t) * k + front * math.cos(t) * k

    return Sheet(P, 0.45)


def flange(q, k, a, b, t, r, ch="Primary", h=0.95, bolts=(0, 55, -55, 115, -115, 180)):
    """A fat rusted pipe flange at the share t of the line a to b, with bolts round its rim."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    c = a.lerp(b, t)
    front = u.cross(X).normalized()
    if front.y < 0:
        front = -front
    spun(k, ch, c - u * h / 2, c + u * h / 2, [(0, r - 1.1), (0, r), (1, r), (1, r - 1.1), (0, r - 1.1)], 14)
    for deg in bolts:
        t_ = math.radians(deg)
        d = X * math.sin(t_) + front * math.cos(t_)
        bolt(q, c + d * (r - 0.05), d, 0.42)


def core(q, k, a, b, r, ribs=4):
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    spun(q, "Hardware", a, b, [(0, r), (1, r)], 8)
    for i in range(ribs):
        p = a.lerp(b, (i + 0.5) / ribs)
        cyl(q, "Detail", p - u * 0.3, p + u * 0.3, r + 0.6, 10)


def elbow(q, k, pts, r, ch="Secondary"):
    """A thin drain pipe with a crooked elbow, held by a rusted clip every few studs."""
    path = pipe(q, ch, [Vector(p) for p in pts], r, 7, 1)
    for a, b in zip(path, path[1:]):
        d = (b - a).normalized()
        for t in (0.08, 0.92) if (b - a).length > 3.6 else (0.5,):
            p = a.lerp(b, t)
            cyl(q, "Red", p - d * 0.4, p + d * 0.4, r * 1.4, 7)
    d = (path[-1] - path[-2]).normalized()
    cyl(q, "Accent", path[-1] - d * 0.3, path[-1] + d * 0.8, r * 1.35, 7)


def spokes(q, c, u, inner, outer, turn=0.0):
    """Three struts from the core to a pipe."""
    front = u.cross(X).normalized()
    if front.y < 0:
        front = -front
    for i in range(3):
        t = TAU * i / 3 + turn
        d = X * math.sin(t) + front * math.cos(t)
        beam(q, "Hardware", c + d * inner, c + d * outer, 0.4, 0.4)


def plugs(k, y, z, half, r, sides=12):
    """Closes the two ends of a drum of JunkLeg, which are open round the caps."""
    spun(k, "Hardware", (0.03 - half, y, z), (half - 0.03, y, z), [(0, r * 0.835), (1, r * 0.835)], sides)


def thigh(q, k):
    mount(q, k)
    drum(q, k, *HIP, 4.9, 2.7, "Primary")
    plugs(k, *HIP, 4.9, 2.7)
    a, b = Vector((0, 0.5, 19.4)), Vector((0, 2.8, 5.2))
    core(q, k, a.lerp(b, -0.1), a.lerp(b, 1.14), 2.3, 6)
    # a torn sheet bent round the back of the hip drum, with black left showing at its ends and under it
    def guard(u, v):
        t = math.radians(62 - 108 * v)  # from above the drum's back down to below it
        return Vector((2.0 - 3.9 * u, HIP[0] - math.cos(t) * 3.2, HIP[1] + math.sin(t) * 3.2))

    hip = Sheet(guard, 0.4).lay(q, "Secondary", 6, 6, jag=0.45, seed=15)
    hip.patch(q, "Accent", 0.14, 0.3, 0.62, 0.72, seed=16, skew=0.11)
    hip.strap(q, 0.86, 0.04, 0.96, 0.8, slope=-0.1)
    hip.bolts(q, (0.1, 0.12), (0.88, 0.14), (0.86, 0.6), (0.6, 0.1))
    rust(q, hip.P, 0.78, 0.4, 0.14, 0.12, 17, lift=0.26)
    flange(q, k, a, b, 0.05, 4.9, bolts=(0, 50, -50, 140, -140))
    flange(q, k, a, b, 0.5, 4.95)
    flange(q, k, a, b, 0.97, 4.8, bolts=(0, 55, -55, 120, 180))
    for t, turn in ((0.05, 0.3), (0.5, 0.6), (0.97, 0.3)):
        spokes(q, a.lerp(b, t), (b - a).normalized(), 2.0, 4.2, turn)
    top = tube_sheet(a.lerp(b, 0.08), a.lerp(b, 0.47), 4.2, -152, 152).lay(q, "Secondary", 13, 5, holes=[(0.69, 0.55, 0.075)], jag=0.2, seed=3)
    top.patch(q, "Accent", 0.34, 0.2, 0.52, 0.72, seed=4, skew=0.03)
    top.patch(q, "Primary", 0.75, 0.16, 0.9, 0.58, seed=5, skew=-0.04)
    top.strap(q, 0.86, 0.3, 0.7, 0.8)
    top.louvre(q, 0.18, 0.5, 2.4, 2.4, turn=0.12)
    top.bolts(q, (0.04, 0.2), (0.04, 0.8), (0.96, 0.2), (0.96, 0.8), (0.6, 0.16), (0.3, 0.84))
    top.weld(q, [(0.56, 0.08), (0.57, 0.5), (0.55, 0.92)])
    rust(q, top.P, 0.62, 0.8, 0.05, 0.12, 6, lift=0.28)
    # the lower pipe: a whole panel of it is gone on one side
    low = tube_sheet(a.lerp(b, 0.53), a.lerp(b, 0.94), 4.15, -155, 62, 3.95).lay(q, "Secondary", 10, 5, jag=0.3, seed=7)
    low.patch(q, "Primary", 0.56, 0.12, 0.8, 0.66, seed=8, skew=0.05)
    low.strap(q, 0.78, 0.04, 0.96, 0.8, slope=-0.06)
    low.hatch(q, 0.34, 0.4, 2.6, 2.8, "Accent", -0.14)
    low.bolts(q, (0.06, 0.16), (0.06, 0.6), (0.94, 0.18), (0.94, 0.55), (0.5, 0.12))
    low.weld(q, [(0.19, 0.06), (0.18, 0.5), (0.2, 0.9)])
    rust(q, low.P, 0.88, 0.4, 0.06, 0.14, 9, lift=0.28)
    motor = a.lerp(b, 0.74)
    cyl(q, "Accent", motor + X * 1.8, motor + X * 3.9, 1.6, 8)
    cyl(q, "Detail", motor + X * 3.8, motor + X * 4.3, 0.8, 6)
    pipe(q, "Detail", [a.lerp(b, 0.52) + X * 2.9, motor + Vector((3.6, 1.4, 1.6)), motor + Vector((3.4, 1.6, -1.6)), a.lerp(b, 0.95) + X * 2.9], 0.4, 5, 2)
    for deg in (78, 122):  # bent slats across the gap
        t = math.radians(deg)
        o = X * math.sin(t) + Vector((0, math.cos(t), 0))
        p0, p1 = a.lerp(b, 0.5) + o * 3.8, a.lerp(b, 0.97) + o * 3.6
        beam(q, "Hardware", p0, p1, 0.35, 0.35)
        bolt(q, p0.lerp(p1, 0.35) + o * 0.3, o, 0.36)
        bolt(q, p0.lerp(p1, 0.75) + o * 0.3, o, 0.36)
    elbow(q, k, [(-4.3, 0.2, 18.6), (-5.25, 0.8, 15.4), (-5.25, -0.4, 11.0), (-4.9, 1.4, 7.8), (-4.2, 2.4, 4.4)], 0.7, "Accent")
    # behind: one long ram between two rusted brackets
    for y, z in ((-3.9, 17.0), (-2.3, 5.0)):
        beam(q, "Red", (0, y, z), (0, y + 3.0, z + 0.3), 1.4, 0.7)
    ram(q, k, (0, -4.6, 17.0), (0, -3.0, 4.8), 0.85, "Accent")
    hose(q, q, [(2.4, -3.0, 18.0), (2.8, -4.7, 13.6), (2.6, -4.2, 9.2), (1.8, -2.4, 5.4)], 0.42)
    binding(q, a.lerp(b, 0.99), a.lerp(b, 1.07), 2.9, 2.5, 0.22)


def shin(q, k):
    drum(q, k, *KNEE, 3.8, 2.5, "Accent")
    plugs(k, *KNEE, 3.8, 2.5)
    cap = front_sheet([(4.4, 6.0, 1.8), (1.6, 7.1, 3.0), (-1.4, 6.4, 2.3)], 1.0, 0.7).lay(q, "Primary", 5, 4, jag=0.3, seed=20)
    cap.patch(q, "Secondary", 0.2, 0.22, 0.66, 0.66, seed=21, skew=0.08)
    cap.bolts(q, (0.18, 0.14), (0.82, 0.14), (0.24, 0.86), (0.76, 0.86))
    for x in (-1.5, 1.5):
        beam(q, "Hardware", (x, 2.8, 1.0), (x, 5.9, 1.4), 0.45, 0.8)
    a, b = Vector((0, 1.6, -2.4)), Vector((0, -1.6, -17.0))
    core(q, k, (0, 2.6, 0.2), (0, -2.4, -18.0), 1.9, 7)
    parts = ((0.3, 0.0, 0.29, 4.35), (-0.3, 0.37, 0.64, 4.0), (0.2, 0.73, 1.0, 3.6))
    colors = ("Secondary", "Primary", "Secondary")
    for i, ((x, t, u, r), ch) in enumerate(zip(parts, colors)):
        off = X * x + Vector((0, x * 1.5, 0))
        p0, p1 = a.lerp(b, t) + off, a.lerp(b, u) + off
        flange(q, k, p0, p1, 0.04, r + 0.65, "Primary" if i != 1 else "Accent", 0.8, (0, 60, -60, 125, 180))
        flange(q, k, p0, p1, 0.96, r + 0.55, "Primary" if i != 1 else "Accent", 0.8, (30, -30, 95, -95))
        for t_ in (0.04, 0.96):
            spokes(q, p0.lerp(p1, t_) , (p1 - p0).normalized(), 1.0, r - 0.1, 0.5 * i)
        front = 0.5 - 25 * i / 320
        s = tube_sheet(p0.lerp(p1, 0.05), p0.lerp(p1, 0.95), r, -160 + 25 * i, 160 + 25 * i).lay(
            q, ch, 13, 4, holes=[(0.66, 0.5, 0.07)] if i == 0 else [], jag=0.18, seed=22 + i
        )
        if i == 0:  # the two drums under the big sheet have no patches of their own at the front
            s.patch(q, "Accent", front - 0.11, 0.18, front + 0.07, 0.8, seed=26, skew=-0.03)
            s.weld(q, [(front + 0.13, 0.04), (front + 0.14, 0.96)])
        s.patch(q, ("Primary", "Accent", "Accent")[i], front + 0.2, 0.22, front + 0.32, 0.7, seed=30 + i, skew=0.03)
        s.strap(q, 0.55 if i == 1 else 0.82, front - 0.34, front - 0.19, 0.8)
        s.bolts(q, (front - 0.22, 0.3), (front - 0.42, 0.32), (front + 0.4, 0.5), r=0.38)
        rust(q, s.P, front - 0.25, 0.4, 0.05, 0.2, 40 + i, lift=0.28)
    # one large torn sheet of a gutter, hammered over the rings of the two lower drums
    big = tube_sheet(a.lerp(b, 0.47) + X * -0.1, a.lerp(b, 0.9) + X * -0.1, 4.95, -30, 66, 4.55).lay(q, "Secondary", 7, 7, holes=[(0.64, 0.66, 0.12)], jag=0.45, seed=61)
    big.patch(q, "Primary", 0.1, 0.12, 0.5, 0.42, seed=62, skew=0.1)
    big.patch(q, "Accent", 0.22, 0.66, 0.46, 0.88, seed=63, skew=-0.12)
    big.strap(q, 0.53, -0.04, 1.04, 0.9, slope=0.12)
    big.bolts(q, (0.08, 0.06), (0.9, 0.08), (0.92, 0.42), (0.08, 0.9), (0.9, 0.92), r=0.38)
    big.weld(q, [(0.62, 0.05), (0.66, 0.3), (0.6, 0.45)])
    rust(q, big.P, 0.8, 0.22, 0.09, 0.1, 64, lift=0.3)
    binding(q, a.lerp(b, 0.3), a.lerp(b, 0.36), 2.7, 2.5, 0.22)
    elbow(q, k, [(4.2, 0.6, -0.8), (5.2, 0.6, -5.0), (4.6, -1.8, -9.4), (4.6, -1.4, -13.4), (3.6, -2.4, -17.0)], 0.66, "Accent")
    # behind: a ram on two lugs
    for y, z in ((-4.4, -4.2), (-5.6, -15.6)):
        beam(q, "Red", (0, y, z), (0, y + 3.6, z), 1.0, 0.7)
    ram(q, k, (0, -4.9, -4.0), (0, -5.8, -15.8), 0.62, "Primary", clamps=(0.3,))
    hose(q, q, [(-2.6, -1.4, -1.0), (-3.4, -3.8, -6.0), (-2.8, -4.4, -11.6), (-2.0, -3.6, -17.0)], 0.4, "Detail")


def shell_sheet(tip, rows):
    """Half a pipe over the foot, running from the ankle to the toe (tip > 0) or to the heel. rows: (share, half width, height)."""
    y0 = 0.4 if tip > 0 else -1.6

    def P(u, v):
        a = math.pi * (0.03 + 0.94 * u)
        z = rows[0][0] - v * (rows[0][0] - rows[-1][0])
        side = -1 if tip > 0 else 1
        return Vector((side * math.cos(a) * interp(rows, z, 1), y0 + (tip - y0) * v, -24.15 + math.sin(a) * interp(rows, z, 2)))

    return Sheet(P, 0.45)


def foot(q, k):
    ankle_joint(q, k, "Primary")
    plugs(k, *ANKLE, 2.45, 2.0)
    for y0, y1, w0, w1 in ((-0.6, 7.8, 5.3, 3.8), (-0.9, -7.4, 4.2, 3.0)):
        beam(k, "Hardware", (0, y0, -24.4), (0, y1, -24.4), w0, 0.42, w1, 0.42)
    cleats(q, (0.8, 3.2, 5.6), 3.4)
    cleats(q, (-2.4, -4.4, -6.4), 2.4)
    for x in (-3.0, 0.0, 3.0):
        bolt(q, (x, 7.8, -24.4), (0, 1, 0), 0.36)
    toe_ = shell_sheet(7.7, [(1.0, 5.0, 4.6), (0.45, 5.2, 3.0), (0.0, 3.8, 1.2)]).lay(q, "Secondary", 9, 6, holes=[(0.76, 0.42, 0.085)], jag=0.18, seed=50)
    toe_.strap(q, 0.34, 0.03, 0.97, 0.9)
    toe_.strap(q, 0.8, 0.03, 0.97, 0.8)
    toe_.patch(q, "Primary", 0.3, 0.44, 0.56, 0.72, seed=51, skew=0.06)
    toe_.patch(q, "Accent", 0.06, 0.06, 0.28, 0.28, seed=52, skew=-0.05)
    toe_.louvre(q, 0.5, 0.17, 2.6, 1.6, 2, "Accent")
    toe_.bolts(q, (0.82, 0.14), (0.7, 0.62), (0.2, 0.64), (0.06, 0.9), (0.94, 0.9), (0.7, 0.92))
    heel = shell_sheet(-7.3, [(1.0, 4.0, 3.9), (0.45, 4.1, 2.8), (0.0, 3.0, 1.2)]).lay(q, "Primary", 7, 5, jag=0.2, seed=53)
    heel.strap(q, 0.5, 0.04, 0.96, 0.9)
    heel.patch(q, "Secondary", 0.34, 0.08, 0.66, 0.4, seed=54, skew=0.06)
    heel.bolts(q, (0.16, 0.16), (0.84, 0.16), (0.2, 0.8), (0.8, 0.8))
    for s in (-1, 1):
        elbow(q, k, [(s * 5.15, -0.6, -23.4), (s * 5.2, 2.6, -23.3), (s * 4.4, 6.0, -23.6)], 0.5, "Red")
    beam(k, "Hardware", (0, -2.4, -20.4), (0, 1.0, -22.4), 2.2, 1.3)
    binding(q, (0, -2.5, -20.8), (0, -1.9, -19.8), 2.2, 2.5, 0.22)


def build():
    b = Remake("JunkLeg2", (12, 16, 50), JUNK, MESHES)
    junk_look(b)
    for piece, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(piece, soft=0), b.node("keep" + piece, soft=0))
    return b
