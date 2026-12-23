"""Colossus hover stabilizer, "Keystone" (Volcano). Four basalt arches rise from a ring of basalt columns over a bowl of lava and
carry an iron crown. From it one huge keystone hangs on chains, and swings a little to keep the mech level."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#5a5862", Accent="#c4632a", Hardware="#1c1a20", Detail="#a8a29c", Gold="#e8a23c")
MESHES = {
    "Primary.HaloA": [("key", ("Primary", "Accent", "Hardware", "Detail", "Gold"))],
    "Glow.HaloA": [("key", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Detail"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff7a1c"
PLAIN = 9000
LAVA = -3.7


U = Vector((0, 0, 1))


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=48, turn=0.0):
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def stone(q, ch, a, b, wa, wb, side, ta, tb):
    """One cut stone from a to b: wa, wb are half its width across, ta, tb half its depth. The edges are chamfered."""
    d = (b - a).normalized()
    up = d.cross(side).normalized()
    rings = []
    for k, shrink in ((0, 0.78), (0.14, 1.0), (0.86, 1.0), (1, 0.78)):
        c = a.lerp(b, k)
        w, t = (wa + (wb - wa) * k) * shrink, (ta + (tb - ta) * k) * shrink
        rings.append(
            [
                tuple(c + side * x * w + up * y * t)
                for x, y in ((-0.7, -1), (0.7, -1), (1, -0.6), (1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6), (-1, -0.6))
            ]
        )
    q.loft(ch, FLAT, rings)


def build():
    b = Remake("ColossusHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the foot: an iron plate and the basalt drum that holds the lava
    zt(p, "Hardware", [(-6, 0.3), (-6, 4.3), (-5.6, 4.5), (-5.2, 4.3), (-5.2, 0.3)])
    zt(p, "Primary", [(-5.3, 0.3), (-5.3, 3.9), (-4.4, 4.2), (-3.5, 4.0), (-3.3, 3.5), (-3.6, 3.25), (-4.2, 2.9), (-4.2, 0.3)], 12)
    zt(p, "Accent", [(-4.95, 3.7), (-4.95, 4.45), (-4.8, 4.6), (-4.55, 4.6), (-4.4, 4.45), (-4.4, 3.7)])
    # hexagonal basalt columns of all heights around the drum
    for i in range(24):
        a = TAU * i / 24
        if i % 6 == 3:
            continue
        top = -3.9 + 1.9 * abs(math.sin(i * 2.3)) ** 2
        foot = P2(a, 4.55, -5.6)
        head = Vector((foot.x, foot.y, top))
        spun(p, "Primary", foot, head, [(0, 0.45), (0.06, 0.56), (0.9, 0.56), (1, 0.4)], 6)
        spun(p, "Glow", head - U * 0.05, head + U * 0.1, [(0, 0.22), (1, 0.1)], 6)
        trim.bolt(face(P2(a, 5.12, -5.2), P2(a + math.pi / 2, 1), Z, P2(a, 1)), 0, 0, 0, 0.18)
    # the lava: a swelling skin with a crust of dark plates on it
    for j, (r, h) in enumerate(((3.3, 0.0), (2.4, 0.18), (1.4, 0.32), (0.5, 0.42))):
        zt(p, "Glow", [(LAVA - 0.3, 0.1), (LAVA - 0.3, r), (LAVA + h, r - 0.45), (LAVA + h + 0.1, 0.1)], 40, j * 0.2)
    for i in range(9):
        a, r = i * 2.4, 0.9 + 2.0 * ((i * 0.37) % 1)
        at = P2(a, r, LAVA + 0.42 - r * 0.12)
        spun(p, "Hardware", at - U * 0.1, at + U * 0.14, [(0, 0.42 + 0.2 * math.sin(i)), (1, 0.22)], 5)
    # four arches of cut stone with lava in their joints and iron straps
    path = [(4.55, -3.9), (5.35, -2.0), (5.55, 0.2), (5.15, 2.3), (4.1, 3.95), (2.55, 4.95)]
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4 + 0.22
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        pts = [e * r + U * z for r, z in path]
        pipe(p, "Glow", [c for c in pts], 0.34, 8, 3)
        for k in range(5):
            s, f = pts[k], pts[k + 1]
            d = (f - s).normalized()
            wide = 1.0 - 0.09 * k
            stone(p, "Primary", s + d * 0.13, f - d * 0.13, wide, wide - 0.09, t, 0.68 - 0.03 * k, 0.65 - 0.03 * k)
            mid = s.lerp(f, 0.5)
            out = d.cross(t).normalized()
            if out.dot(e) < 0:
                out = -out
            # a raised carved tile on the outer face of each stone
            stone(p, "Primary", mid - d * 0.55 + out * 0.68, mid + d * 0.55 + out * 0.68, wide * 0.55, wide * 0.5, t, 0.16, 0.16)
            spun(trim, "Glow", mid + out * 0.8, mid + out * 0.93, [(0, 0.17), (1, 0.07)], 4)
        # basalt columns that have grown out of the arch's shoulder
        for k, side, tall in ((1, 0.55, 0.9), (2, -0.35, 1.5), (2, 0.4, 1.0), (3, 0.0, 1.35)):
            foot = pts[k].lerp(pts[k + 1], 0.45) + t * side
            d = (pts[k + 1] - pts[k]).normalized()
            out = d.cross(t).normalized()
            if out.dot(e) < 0:
                out = -out
            away = (out + U * 0.45).normalized()
            head = foot + away * (0.55 + tall * 0.62)
            head = Vector((head.x, head.y, min(head.z, 5.9)))
            spun(p, "Primary", foot, head, [(0, 0.36), (0.1, 0.45), (0.88, 0.45), (1, 0.28)], 6)
            spun(p, "Glow", head - away * 0.04, head + away * 0.09, [(0, 0.2), (1, 0.08)], 6)
        for k in (1, 3, 4):
            d = (pts[k + 1] - pts[k - 1]).normalized()
            stone(p, "Accent", pts[k] - d * 0.24, pts[k] + d * 0.24, 1.1 - 0.09 * k, 1.1 - 0.09 * k, t, 0.82, 0.82)
            for side in (-1, 1):
                c = pts[k] + t * side * (1.05 - 0.09 * k)
                spun(p, "Gold", c, c + t * side * 0.3, [(0, 0.34), (0.6, 0.3), (1, 0.14)], 10)
    # the crown the arches carry: a heavy iron ring with teeth, pulleys for the chains
    zt(p, "Hardware", [(4.7, 2.05), (4.7, 2.85), (4.95, 3.05), (5.35, 2.85), (5.35, 2.05)])
    zt(p, "Accent", [(5.3, 2.2), (5.3, 2.75), (5.55, 2.6), (5.55, 2.3)])
    for i in range(16):
        a = TAU * i / 16
        spun(p, "Gold", P2(a, 2.95, 5.0), P2(a, 3.35, 5.0), [(0, 0.22), (0.5, 0.2), (1, 0.06)], 6)
    # the keystone: a great wedge, wide on top, with a molten heart on every face and under its foot
    k = b.node("key", (0, 0, 5.0))
    o = Vector((0, 0, -5.0))
    zt(
        k,
        "Primary",
        [(o.z + z, r) for z, r in ((-0.55, 0.3), (-0.55, 1.3), (-0.2, 1.55), (2.9, 3.05), (3.35, 2.75), (3.35, 0.3))],
        8,
        TAU / 16,
    )
    for z, r in ((0.05, 1.68), (2.55, 2.98)):
        zt(
            k,
            "Accent",
            [(o.z + z - 0.22, r - 0.5), (o.z + z - 0.22, r), (o.z + z, r + 0.14), (o.z + z + 0.22, r + 0.1), (o.z + z + 0.22, r - 0.5)],
            8,
            TAU / 16,
        )
    zt(k, "Gold", [(-1.65, 0.3), (-1.65, 1.75), (-1.45, 1.95), (-1.3, 1.6), (-1.3, 0.3)], 24)
    for i in range(8):
        a = TAU * i / 8
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        lo, hi = e * 1.62 + U * (o.z + 0.5), e * 2.65 + U * (o.z + 2.15)
        up = (hi - lo).normalized()
        n = t.cross(up).normalized()
        if n.dot(e) < 0:
            n = -n
        mid = lo.lerp(hi, 0.5) + n * 0.02
        if i % 2 == 0:
            # a window of lava in an iron frame, with two bars
            k.slab("Glow", face(mid, t, up, n), [(-0.36, -0.82), (0.36, -0.82), (0.62, 0.82), (0, 1.05), (-0.62, 0.82)], 0.16, 0.03)
            for side in (-1, 1):
                pipe(k, "Gold", [lo + t * side * 0.48 + n * 0.1, hi + t * side * 0.74 + n * 0.1], 0.14, 6, 1)
            for q_ in (0.35, 0.68):
                c = lo.lerp(hi, q_) + n * 0.2
                pipe(k, "Hardware", [c - t * 0.6, c + t * 0.6], 0.1, 6, 1)
        else:
            stone(k, "Accent", lo + n * 0.1, hi + n * 0.1, 0.25, 0.4, t, 0.14, 0.14)
        k.bolt(face(e * 3.05 + U * (o.z + 2.55), t, Z, e), 0, 0, 0, 0.2)
    spun(k, "Glow", Vector((0, 0, o.z - 0.5)), Vector((0, 0, o.z - 1.7)), [(0, 1.0), (0.3, 0.85), (1, 0.03)], 6)
    for i in range(6):
        a = TAU * i / 6
        k.bent(
            "Gold",
            [P2(a, 1.2, o.z - 0.45), P2(a, 1.15, o.z - 1.0), P2(a, 0.45, o.z - 1.55)],
            [0.3, 0.22, 0.1],
            0.18,
            P2(a + math.pi / 2, 1),
            0.04,
        )
    # four chains up to the crown, link by link
    for i in range(4):
        a = TAU * i / 4
        foot, head = P2(a, 2.05, o.z + 3.3), P2(a, 2.45, -0.05)
        for j in range(5):
            c = foot.lerp(head, (j + 0.5) / 5)
            d = (head - foot).normalized()
            side = (P2(a, 1) if j % 2 else P2(a + math.pi / 2, 1)) * 0.2
            h = d * 0.24
            pipe(k, "Detail", [c - h - side, c + h - side, c + h * 1.4, c + h + side, c - h + side, c - h * 1.4, c - h - side], 0.085, 5, 1)
        spun(k, "Gold", foot - U * 0.25, foot + U * 0.15, [(0, 0.34), (1, 0.2)], 10)
    spun(k, "Gold", Vector((0, 0, o.z + 3.3)), Vector((0, 0, o.z + 3.95)), [(0, 1.3), (0.4, 1.1), (0.55, 0.6), (1, 0.35)], 8)
    b.shine = dict(Primary=(0.15, 0.75), Accent=(0.8, 0.38), Detail=(0.8, 0.35), Gold=(0.8, 0.3), Hardware=(0.6, 0.45))
    chips(p, 40, 8, "Primary", 0.8)
    return b


def lava(point):
    n = flicker(point, 0.9)
    return [(0.45, 0.04, 0.0), (0.85, 0.16, 0.0), (1.0, 0.4, 0.02), (1.0, 0.68, 0.14), (1.0, 0.92, 0.55)], (n + 0.12) * 0.85


SHADES = {"Glow": lit(GLOW, lava)}
