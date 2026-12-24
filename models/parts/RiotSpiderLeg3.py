"""Riot Visor: a riot vehicle's crawler leg whose blade is a wide helmet visor with a meshed vision slot, under a domed hip guard.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. x is out, y is sideways across the leg's side view, z is up."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotSpiderLeg import (
    ANKLE, CH, I4, KNEE, MESHES, P, RISE, WAY, YY, Blade, band_on, beam, bone, cyl, hexb, hinge, hub, mesh, mount, node_build, on, point, rams_thigh, shin_rams,
    thigh_core,
)  # fmt: skip

GRADE = "Riot"
PLAIN = 9500

SHINWAY = (ANKLE - KNEE).normalized()


def on_shin(t):
    return KNEE + SHINWAY * t


VISOR = Blade([(-1.9, 17.3), (4.6, 12.3), (9.3, 4.2), (11.9, -5.6)], [0.7, 1.1, 1.1, 0.75], [3.3, 4.9, 5.1, 3.6], (1, 0, 0.5))


def thigh(q):
    mount(q)
    thigh_core(q)
    a = Blade([on(0.3, 1.15), on(2.7, 3.0), on(6.5, 2.5), on(8.9, 0.9)], [1.3, 3.0, 2.8, 1.4], [2.3, 4.2, 3.9, 2.4], RISE)
    a.core(q, "Primary", 0.04, 0.96, 0.8, 0.72)
    # the domed guard: three white lames, each over the next, black cheeks with a yellow plate
    for i, (u0, u1, grow, lift) in enumerate(((0.05, 0.36, 0.93, 0.0), (0.32, 0.68, 1.04, 0.14), (0.64, 1.0, 1.0, 0.0))):
        a.shield(q, "Secondary", u0, u1, grow, lift, 0.6, 0.35)
        w = a.w((u0 + u1) / 2) * grow * 0.66
        for y in (-w, w):
            for u in (u0 + 0.06, u1 - 0.05):
                a.bolt(q, u0, u1, u, y, grow=grow, lift=lift, keel=0.35)
    for u in (0.34, 0.66):
        hinge(q, a.at(u, 1.0, 0, 0.55), w=3.0)
    a.shield(q, "Primary", 0.42, 0.6, 0.5, 0.45, 0.45, 0.35, 1, 0.06)
    for u in (0.455, 0.53):
        a.shield(q, "Detail", u, u + 0.03, 0.34, 0.66, 0.35, 0.35, 1, 0.0)
    band_on(q, a, 0.17, 1.4, 4.4, 4, lift=0.75)
    band_on(q, a, 0.84, 1.3, 4.0, 3, lift=0.75)
    for s in (-1, 1):
        a.flank(q, "Primary", 0.14, 0.86, -0.75, 0.32, s, 0.6, 1.0, 0.18, 4)
        a.flank(q, "Accent", 0.34, 0.66, -0.45, 0.2, s, 0.9, 1.14, 0.12, 2)
        for u, k, y1 in ((0.2, 0.0, 1.0), (0.2, -0.5, 1.0), (0.8, 0.0, 1.0), (0.8, -0.5, 1.0), (0.42, -0.15, 1.14), (0.58, -0.15, 1.14)):
            hexb(q, a.on_flank(0.14, 0.86, u, k, s, y1) if y1 == 1.0 else a.on_flank(0.34, 0.66, u, k, s, y1), (0, s, 0), 0.36)
    # a second lame behind it, before the knee
    b = Blade([on(7.6, 0.6), on(9.8, 1.5), on(12.0, 0.9)], [1.4, 1.9, 1.2], [1.9, 2.25, 1.6], RISE)
    b.shield(q, "Secondary", 0.0, 1.0, 1.0, 0.35, 0.8, 0.3)
    b.shield(q, "Primary", 0.3, 0.66, 0.6, 0.62, 0.4, 0.3, 1, 0.1)
    for y in (-1.6, 1.6):
        for u in (0.15,):
            b.bolt(q, 0.0, 1.0, u, y * 0.85, grow=1.0, lift=0.35, keel=0.3)
    rams_thigh(q, 0.15)


def shin(q):
    hub(q, KNEE, 3.3, 2.2)
    bone(q)
    v = VISOR
    cuts = ((0.0, 0.33, 0.96, 0.0), (0.29, 0.7, 1.0, 0.16), (0.66, 1.0, 1.0, 0.02))
    for i, (u0, u1, grow, lift) in enumerate(cuts):
        v.shield(q, "Secondary", u0, u1, grow, lift, 0.9, 0.4)
    # the vision slot: a black window across the middle plate with a mesh guard over it
    v.shield(q, "Primary", 0.37, 0.62, 0.84, 0.42, 0.45, 0.4, 3, 0.16)
    u = 0.495
    mesh(q, v.at(u, 1.0, 0, 0.72), v.way(u).cross(v.n(u)), v.n(u).cross(v.way(u).cross(v.n(u))), 6.2, 5.0, 0.45, 4, 3)
    # black rims down both edges, with bolts, and a spine of raised bars
    for s in (-1, 1):
        for u0, u1 in ((0.04, 0.3), (0.31, 0.68), (0.69, 0.97)):
            um = (u0 + u1) / 2
            pts = [v.at(t, 1.0, s * (v.w(t) - 0.15), 0.12) for t in (u0, um, u1)]
            pipe(q, "Hardware", pts, 0.5, 6, 1)
            # steel standoff brackets, one every 2.5 studs, each with a bolted foot on the plate
            for p0, p1 in zip(pts, pts[1:]):
                d = (p1 - p0).normalized()
                n = d.cross(YY).normalized()
                n = n if n.dot(v.n(um)) > 0 else -n
                count = max(1, round((p1 - p0).length / 2.5))
                for i in range(count):
                    m = p0.lerp(p1, (i + 0.5) / count)
                    rings = [[m + d * x + YY * s * y + n * z for y, z in ((-1.35, -0.55), (0.66, -0.55), (0.66, 0.66), (-0.5, 0.66), (-1.35, 0.1))] for x in (-0.36, 0.36)]
                    q.loft("Detail", I4, rings)
    band_on(q, v, 0.075, 1.7, 5.0, 4, lift=0.6)
    band_on(q, v, 0.9, 1.8, 5.4, 4, lift=0.62)
    for u0, u1, grow, lift, us, ys in (
        (0.0, 0.33, 0.96, 0.0, (0.15, 0.28), (-0.68, -0.26, 0.26, 0.68)),
        (0.66, 1.0, 1.0, 0.02, (0.73,), (-0.68, -0.28, 0.28, 0.68)),
    ):
        for u in us:
            for y in ys:
                v.bolt(q, u0, u1, u, y * v.w(u), grow=grow, lift=lift, keel=0.4)
    # a raised badge on the upper and the lower plate
    for u0, u1 in ((0.19, 0.25), (0.755, 0.8)):
        v.shield(q, "Accent", u0, u1, 0.36, 0.5 if u0 < 0.5 else 0.45, 0.45, 0.4, 1, 0.1)
    for u in (0.31, 0.68):
        for s in (-1, 1):
            hinge(q, v.at(u, 1.0, s * v.w(u) * 0.42, 0.62), w=2.0, r=0.45)
    # behind the visor: a black frame of long and cross bars, with a plate and bolts
    for y in (-0.5, 0.5):
        pipe(q, "Hardware", [v.at(t, -0.1, y * v.w(t)) for t in (0.05, 0.3, 0.55, 0.8, 0.95)], 0.55, 6, 1)
    for t in (0.14, 0.4, 0.64, 0.86):
        w = v.w(t) * 0.86
        cyl(q, "Primary", v.at(t, -0.15, -w), v.at(t, -0.15, w), 0.55)
        for s in (-1, 1):
            cyl(q, "Detail", v.at(t, -0.15, s * w * 0.55 - 0.4), v.at(t, -0.15, s * w * 0.55 + 0.4), 0.75)
    # a black liner inside each plate, bolted on
    for u0, u1, grow, lift in cuts:
        v.shield(q, "Primary", u0 + 0.035, u1 - 0.035, grow * 0.74, lift - 0.78, 0.3, 0.0, 2)
        um = (u0 + u1) / 2
        for y in (-0.55, 0.55):
            hexb(q, v.at(um, 1.0, y * v.w(um), lift - 0.92), -v.n(um), 0.4)
    # two arms that hold it clear of the leg, with collars
    for t, u in ((3.0, 0.27), (13.0, 0.66)):
        for s in (-1, 1):
            a, b = on_shin(t) + YY * s * 0.9, v.at(u, 0.0, s * 2.0)
            beam(q, "Hardware", a, b, 0.55, 0.65)
            d = (b - a).normalized()
            for f, ch in ((0.3, "Accent"), (0.68, "Detail")):
                m = a.lerp(b, f)
                cyl(q, ch, m - d * 0.45, m + d * 0.45, 0.95)
        cyl(q, "Detail", on_shin(t) - YY * 1.8, on_shin(t) + YY * 1.8, 0.8)
        cyl(q, "Hardware", v.at(u, 0.0, -2.8), v.at(u, 0.0, 2.8), 0.6)
    # the small white guard low on the shin
    g = Blade([(3.9, 1.3), (7.4, -4.0), (11.2, -11.2)], [1.0, 1.4, 1.1], [1.6, 2.2, 1.4], (1, 0, 0.5))
    g.core(q, "Primary", 0.05, 0.95, 0.8, 0.8, 3)
    g.shield(q, "Secondary", 0.0, 0.55, 1.0, 0.0, 0.8, 0.3)
    g.shield(q, "Secondary", 0.5, 1.0, 1.05, 0.12, 0.8, 0.3)
    band_on(q, g, 0.76, 1.2, 2.8, 3, lift=0.62)
    for y in (-1.1, 1.1):
        g.bolt(q, 0.0, 0.55, 0.1, y, keel=0.3)
    shin_rams(q)


def build():
    return node_build("RiotSpiderLeg3", thigh, shin, point)
