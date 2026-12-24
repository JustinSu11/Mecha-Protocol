"""Fender Crawler: a crab's hooked leg with a torn wheel arch over the knee, a bare bone below it and a scrap panel by the point.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.JunkSpiderLeg import *  # noqa: F403
from kit.tier_junk import V, rust, torn
from parts.JunkSpiderLeg import ANKLE, HEADS, HIP, I4, KNEE, MESHES, PAINTS, RISE, WAY, YY, P, on

GRADE = "Junk"
PLAIN = 9000
TIP = P(13.9, -19.95)
DOWN = Vector((13.0, 0, -19.8)).normalized()  # from the knee to the ankle
FRONT = Vector((-DOWN.z, 0, DOWN.x))


def bone(t, h=0.0, y=0.0):
    return KNEE + DOWN * t + FRONT * h + YY * y


GUARD = Horn([on(1.4, 0.9), on(3.3, 2.9), on(6.4, 2.6), on(8.6, 0.8)], [(2.4, 1.4), (4.3, 3.1), (3.9, 2.8), (2.4, 1.5)], RISE)
CUFF = Horn([on(7.4, 0.4), on(9.6, 1.4), on(12.0, 0.8)], [(2.2, 1.6), (2.7, 2.2), (1.7, 1.4)], RISE)
ARCH = Horn([P(-6.8, 13.0), P(-0.8, 13.8), P(4.6, 8.8), P(7.8, 1.0)], [(2.8, 1.7), (4.45, 3.0), (4.75, 3.2), (3.8, 2.0)], (0.5, 0, 1))
PANEL = Horn([P(8.1, -1.4, 1.2), P(10.5, -5.8, 1.2), P(12.2, -11.4, 1.0)], [(2.4, 1.7), (3.0, 2.3), (2.1, 1.6)], (1, 0, 0.5))


def over(h, t, y, dh):
    return h.at(t, y, 1 - 0.45 * y * y, 0, dh)


def thigh(q, k):
    mount(q, k)
    bar(q, "Hardware", on(0.5, 0), on(12.4, 0), 1.4, 1.0)
    g, c = GUARD, CUFF
    g.core(q, q, (0.35, 0.68), 0.62, 0.6, 0.1, 0.95)
    # the round guard over the hip, two torn skins, and the small cuff at the knee
    sheet(q, k, g.roof(0.02, 0.56, dh=0.0), "Secondary", 6, 6, 3, holes=[(0.3, 0.6, 0.13)])
    sheet(q, k, g.roof(0.48, 0.98, lift=-0.1, dh=0.35), "Secondary", 6, 5, 4)
    for s in (-1, 1):
        side = YY * s
        front = g.flank(s, 0.06, 0.52, -0.55, 0.55, lift=0.1)
        rear = g.flank(s, 0.46, 0.94, -0.55, 0.55, lift=0.25)
        sheet(q, k, front, "Secondary", 5, 4, 10 + s)
        sheet(q, k, rear, "Primary" if s < 0 else "Accent", 5, 4, 14 + s)
        patch_on(q, k, front, "Primary" if s < 0 else "Accent", 0.55, 0.5, 0.5, 0.55, side, 21 + s)
        patch_on(q, k, rear, "Secondary", 0.52, 0.45, 0.42, 0.55, side, 25 + s)
        weld(q, [g.at(0.5, s, -0.55, s * 0.35), g.at(0.5, s, 0.55, s * 0.35), g.at(0.5, s * 0.55, 0.87, 0, 0.45), g.at(0.5, 0, 1.0, 0, 0.5)], 0.22)
        # the rolled lip along the lower edge
        rod(q, q, [g.at(t, s, -0.62, s * 0.2) for t in (0.05, 0.3, 0.55, 0.8, 0.96)], 0.38, "Detail", "Hardware", 2.9, 1.35)
        sheet(q, k, c.flank(s, 0.35, 0.98, -0.6, 0.6, lift=0.2), "Primary", 3, 3, 30 + s)
    sheet(q, k, c.roof(0.3, 1.0, lift=0.3, dh=0.15), "Primary", 5, 4, 33)
    patch_on(q, k, g.roof(0.02, 0.56), "Primary", 0.7, 0.42, 0.45, 0.45, g.n(0.3), 41)
    patch_on(q, k, g.roof(0.48, 0.98, lift=-0.1, dh=0.35), "Accent", 0.34, 0.5, 0.45, 0.5, g.n(0.73), 42)
    rust(q, g.roof(0.02, 0.56), 0.3, 0.25, 0.15, 0.14, 43, lift=0.24)
    strap_round(q, q, g, 0.22, "Hardware", 0.55, -0.6, 0.4, 0.55)
    wrap(q, c, 0.62, 3, 0.55)
    for s, ch in ((-1, "Accent"), (1, "Secondary")):
        ram(q, k, on(1.4, -2.3, s * 1.4), on(11.0, -2.4, s * 1.4), 0.68, ch)
        rod(q, q, [on(0.8, -1.0, s * 3.0), on(4.0, -2.4, s * 3.4), on(8.0, -2.3, s * 3.2), on(10.8, -0.8, s * 2.6)], 0.34, "Hardware", "Detail")
    for t in (1.4, 11.0):
        bar(k, "Detail", on(t, -0.4), on(t, -2.6), 2.2, 0.45)


def lip(t):
    """How high the arch is cut out of each flank, as a share of the depth."""
    u = min(max((t - 0.12) / 0.74, 0), 1)
    return -0.72 + 0.78 * math.sin(u * math.pi) ** 0.7


def arch(q, k):
    """The big curved guard: two skins over the back, and flanks with a round cut where a wheel once turned."""
    h = ARCH
    h.core(q, q, (0.2, 0.82), 0.5, 0.36, 0.06, 0.96)
    sheet(q, k, h.roof(0.46, 0.99, lift=0.1, dh=-0.05), "Accent", 8, 6, 51, holes=[(0.24, 0.3, 0.13)], jag=0.36)
    sheet(q, k, h.roof(0.02, 0.52, lift=0.45, dh=0.1, grow=0.12), "Accent", 8, 6, 52, holes=[(0.7, 0.62, 0.11)])
    for s in (-1, 1):
        side = YY * s
        for j, (t0, t1, ch, lift) in enumerate(((0.03, 0.51, "Accent", 0.35), (0.47, 0.97, "Accent" if s < 0 else "Primary", 0.12))):
            def f(u, v, t0=t0, t1=t1, lift=lift, s=s):
                t = t0 + (t1 - t0) * u
                return h.at(t, s, lip(t) + (0.55 - lip(t)) * v, s * lift * u)

            sheet(q, k, f, ch, 8, 3, 60 + j * 2 + s, jag=0.18, bolts=((0.1, 0.55), (0.9, 0.55)))
            patch_on(q, k, f, ("Primary", "Secondary")[j] if s < 0 else ("Secondary", "Accent")[j], 0.3 if j == 0 else 0.66, 0.62, 0.28, 0.6, side, 70 + j * 2 + s)
            rust(q, f, 0.72 if j == 0 else 0.25, 0.6, 0.1, 0.22, 75 + j + s, lift=0.24)
        # the thick rolled lip of the cut, with a clip every few studs
        rod(q, q, [h.at(t, s, lip(t) - 0.03, s * 0.35) for t in (0.04, 0.13, 0.24, 0.36, 0.49, 0.62, 0.74, 0.85, 0.96)], 0.52, "Detail", "Hardware", 2.9, 1.28)
        # a swage line pressed along the flank
        for a, b in ((0.1, 0.28), (0.3, 0.48), (0.55, 0.72), (0.74, 0.9)):
            bar(q, "Hardware", h.at(a, s, 0.55, s * 0.25), h.at(b, s, 0.55, s * 0.25), 0.3, 0.26)
        weld(q, [h.at(0.49, s, lip(0.49) + 0.15, s * 0.45), h.at(0.49, s, 0.55, s * 0.5), h.at(0.49, s * 0.55, 0.87, 0, 0.55), h.at(0.49, 0, 1.0, 0, 0.62)], 0.24)
    front, rear = h.roof(0.02, 0.52, lift=0.45, dh=0.1, grow=0.12), h.roof(0.46, 0.99, lift=0.1, dh=-0.05)
    patch_on(q, k, front, "Primary", 0.34, 0.44, 0.46, 0.46, h.n(0.25), 81)
    # the blue patch is torn, holed, and has a rust scrap over one corner
    def blue(u, v):
        U, W = 0.66 + 0.44 * (u - 0.5), 0.5 + 0.48 * (v - 0.5) + 0.07 * (u - 0.5)
        return V(rear(U, W)) + facing(rear, U, W, h.n(0.72)) * 0.3

    torn(k, "Secondary", blue, 6, 6, 0.3, holes=[(0.42, 0.62, 0.16)], jag=0.6, seed=82)
    patch_on(k, k, blue, "Primary", 0.8, 0.22, 0.46, 0.42, h.n(0.72), 86, 0.34)
    for u, v in ((0.14, 0.14), (0.16, 0.84), (0.82, 0.82)):
        hexb(k, blue(u, v), facing(blue, u, v, h.n(0.72)), 0.42)
    weld(k, [V(blue(u, v)) + facing(blue, u, v, h.n(0.72)) * 0.2 for u, v in ((0.06, 0.12), (0.03, 0.4), (0.07, 0.65), (0.04, 0.9))], 0.24)
    # more scrap over the big yellow skin: ragged sheets that overlap, at both ends and on both shoulders
    for t0, t1, u0, u1, ch, lift, seed in (
        (0.73, 0.97, -0.95, 0.0, "Primary", 0.5, 301),
        (0.79, 0.99, -0.1, 0.9, "Accent", 0.72, 302),
        (0.25, 0.47, -1.02, -0.4, "Accent", 0.85, 303),
        (0.05, 0.27, -0.5, 0.55, "Primary", 0.9, 304),
        (0.52, 0.7, 0.45, 1.02, "Accent", 0.55, 305),
    ):
        f = h.roof(t0, t1, dh=lift, grow=0.15, u0=u0, u1=u1)
        torn(k, ch, f, 4, 4, 0.3, holes=[(0.55, 0.55, 0.2)] if seed == 303 else (), jag=0.6, seed=seed)
        for u, v in ((0.2, 0.2), (0.8, 0.8)):
            hexb(k, f(u, v), facing(f, u, v, h.n((t0 + t1) / 2)), 0.42)
    # a fat bead along the crack between the two skins, a second strap and wire round the lower half
    weld(k, [over(h, 0.49 + 0.018 * (-1) ** j, -0.9 + 0.3 * j, 0.62) for j in range(7)], 0.32)
    strap_round(k, k, h, 0.73, "Hardware", 0.45, -0.3, 0.65, 1.0)
    strap_round(k, k, h, 0.17, "Hardware", 0.45, -0.4, 0.6, 1.15)
    # three turns of wire over the lower end, cut off short of the hood's edges so that both ends lie on metal
    for t in (0.875, 0.91, 0.945):
        pts = [h.at(t, -1, -0.5, -0.4), h.at(t, -1, 0.5, -0.4), h.at(t, -0.55, 0.9, 0, 0.8), h.at(t, 0, 1.0, 0, 0.85),
               h.at(t, 0.55, 0.9, 0, 0.8), h.at(t + 0.008, 1, 0.5, 0.4), h.at(t + 0.008, 1, -0.5, 0.4)]
        pipe(k, "Detail", pts, 0.22, 4, 1)
    patch_on(q, k, rear, "Detail", 0.24, 0.3, 0.34, 0.32, h.n(0.6), 83)
    rust(q, rear, 0.3, 0.75, 0.2, 0.14, 84, lift=0.24)
    rust(q, front, 0.74, 0.22, 0.18, 0.14, 85, lift=0.24)
    # vent slots cut into the back, and a bent strap across the join
    for y in (-0.5, -0.15, 0.2):
        bar(k, "Hardware", over(h, 0.60, y, 0.42), over(h, 0.69, y, 0.42), 0.38, 0.18)
    strap_round(q, q, h, 0.385, "Hardware", 0.55, -0.05, 0.6, 0.85)
    # the dead lamp at the front end: a bent housing, a dark hole and a broken rim
    n = -h.along(0.04)
    at = h.c(0.05) + h.n(0.05) * 0.2
    cyl(k, "Detail", at - n * 0.3, at + n * 1.0, 1.75, 10, 0.2)
    cyl(k, "Hardware", at + n * 0.8, at + n * 1.2, 1.15, 10, 0.1)
    for y in (-1.9, 1.9):
        bar(q, "Primary", at - n * 1.6 + YY * y, at + n * 0.5 + YY * y * 0.85, 0.35, 0.6)
        hexb(q, at - n * 0.5 + YY * y * 1.1, (0, 1 if y > 0 else -1, 0), 0.42)
    # a damper left inside the arch: a rod with four thick dark ribs
    a, b = KNEE + Vector((2.0, 0, 2.0)), h.at(0.5, 0, -0.2)
    cyl(k, "Hardware", a, b, 0.6, 8)
    d = (b - a).normalized()
    for t in (0.3, 0.48, 0.66, 0.84):
        c = a.lerp(b, t)
        cyl(k, "Hardware", c - d * 0.22, c + d * 0.22, 1.25, 10, 0.1)


def panel(q, k):
    h = PANEL
    sheet(q, k, h.roof(0.02, 0.98, lift=0.3), "Primary", 6, 6, 91, holes=[(0.62, 0.66, 0.12)])
    for s in (-1, 1):
        f = h.flank(s, 0.03, 0.96, -0.6, 0.55, lift=0.3)
        sheet(q, k, f, "Primary", 6, 4, 93 + s)
        patch_on(q, k, f, "Secondary" if s > 0 else "Accent", 0.6, 0.45, 0.42, 0.6, YY * s, 95 + s)
        rust(q, f, 0.22, 0.6, 0.13, 0.2, 97 + s, lift=0.24)
        rod(q, q, [h.at(t, s * 0.8, -0.8, 0, -0.2) for t in (0.0, 0.5, 1.0)], 0.36, "Red", "Hardware")
    h.core(q, q, (0.3, 0.7), 0.55, 0.55, 0.05, 0.95)
    roof = h.roof(0.02, 0.98, lift=0.3)
    patch_on(q, k, roof, "Accent", 0.35, 0.3, 0.5, 0.34, h.n(0.3), 99)
    # the old handle on two posts
    a, b = over(h, 0.5, -0.45, 0.95), over(h, 0.76, -0.45, 1.0)
    bar(k, "Detail", a, b, 0.3, 0.3)
    for c, t in ((a, 0.53), (b, 0.73)):
        bar(q, "Hardware", c.lerp(over(h, t, -0.45, 0.1), 0.0), over(h, t, -0.45, 0.1), 0.34, 0.34)
    strap_round(q, q, h, 0.16, "Detail", 0.45, -0.65, 0.35, 0.65)


def shin(q, k):
    drum(q, k, KNEE, 4.3, 2.3, "Accent")
    # the plates that hold the arch on the knee
    for s in (-1, 1):
        for t in (0.34, 0.66):
            c = ARCH.at(t, 0, -0.1)
            a, b = KNEE + YY * s * 1.9, c + YY * s * 1.9
            bar(k, "Hardware", a, b, 0.55, 0.85)
            hexb(q, a.lerp(b, 0.55) + YY * s * 0.6, (0, s, 0), 0.45)
    arch(q, k)
    panel(q, k)
    # the bare bone: two rails with rungs, and bolted splints of other colors
    for s in (-1, 1):
        rod(q, q, [bone(1.0, 0, s * 1.3), bone(12.0, 0.2, s * 1.4), bone(22.6, 0, s * 1.2)], 0.55, "Hardware", "Detail", 2.8)
    bar(q, "Hardware", bone(1.0), bone(22.6), 0.9, 0.7)
    for i, t in enumerate((4.0, 7.2, 10.4, 13.6, 17.0, 20.4)):
        bar(q, ("Detail", "Primary", "Detail", "Accent")[i % 4], bone(t, -0.2, -2.0), bone(t + 0.5, -0.2, 2.0), 0.42, 0.34)
    for t, ch in ((7.6, "Secondary"), (12.4, "Accent")):
        for s in (-1, 1):
            def f(u, v, t=t, s=s):
                return bone(t - 1.7 + 3.4 * u, -1.1 + 2.2 * v, s * 2.1)

            sheet(q, k, f, ch, 3, 3, int(t) + s, jag=0.3)
    # the pin that the arch rests on
    a, b = bone(3.0, 0), bone(3.0, 5.4)
    cyl(k, "Detail", a, b, 1.0, 8)
    for t in (0.35, 0.75):
        c = a.lerp(b, t)
        cyl(q, "Hardware", c - FRONT * 0.35, c + FRONT * 0.35, 1.45, 8)
    for s, ch in ((-1, "Secondary"), (1, "Primary")):
        ram(q, k, P(0.1, 3.9, s * 1.7), P(7.3, -8.4, s * 1.7), 0.68, ch)
    rod(q, q, [P(0.6, 5.0, -2.8), P(6.0, 1.6, -3.8), P(8.6, -6.0, -3.2), P(11.2, -11.2, -2.2)], 0.46, "Hardware", "Accent")
    rod(q, q, [P(-0.6, 4.6, 3.0), P(2.2, -0.8, 3.6), P(7.0, -6.8, 3.6), P(10.4, -11.6, 2.4)], 0.34, "Red", "Detail")
    for x, z, bx, bz in ((0.1, 3.9, 2.2, 5.4), (7.3, -8.4, 9.2, -6.8)):
        bar(k, "Detail", P(x - 0.2, z - 0.1), P(bx, bz), 2.1, 0.55)


def foot(q, k):
    """A fork: two bent prongs side by side."""
    drum(q, k, ANKLE, 3.0, 2.1, "Primary", False)
    d = (TIP - ANKLE).normalized()
    for s in (-1, 1):
        way = Vector((0, s * 1.6, 0))
        pts = [ANKLE + way + Vector((0.1, 0, -0.6)), ANKLE.lerp(TIP, 0.5) + way * 1.1 + Vector((0.3, 0, 0)), TIP + way * 0.85]
        pipe(k, "Hardware", pts, lambda t: 1.35 if t < 0.45 else 1.35 - (t - 0.5) * 2.2, 8, 1)
        guard = Horn([ANKLE + way + Vector((1.1, 0, 0.2)), ANKLE.lerp(TIP, 0.4) + way * 1.1 + Vector((1.2, 0, 0)), ANKLE.lerp(TIP, 0.76) + way * 0.95 + Vector((0.6, 0, 0))], [(0.95, 0.7), (1.15, 0.8), (0.4, 0.3)], (1, 0, 0.3))
        sheet(q, k, guard.roof(0.0, 0.95), "Accent" if s < 0 else "Secondary", 3, 4, 110 + s, jag=0.3, bolts=((0.5, 0.2), (0.5, 0.6)))
        c = pts[0].lerp(pts[1], 0.65)
        cyl(q, "Detail", c - d * 0.35, c + d * 0.35, 1.5, 8)
    cyl(k, "Detail", ANKLE + Vector((0.6, -2.7, -3.0)), ANKLE + Vector((0.6, 2.7, -3.0)), 0.55, 8)
    for s in (-1, 1):
        hexb(q, ANKLE + Vector((0.6, s * 2.8, -3.0)), (0, s, 0), 0.6)
    ram(q, k, P(9.9, -11.4, 0), P(11.6, -16.0, 0), 0.6, "Accent")


def build():
    b = Remake("JunkSpiderLeg3", (30, 12, 40), PAINTS, MESHES)
    junk_look(b)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        HEADS.update({q: k, k: k})
        make(q, k)
    return b
