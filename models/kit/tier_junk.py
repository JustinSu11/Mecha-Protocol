"""Grade 1, Junk: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 1, JUNK. Rusty scrap held together by luck. Run after base.py. Signature: torn sheet (with holes), crooked welded patch, wire wrap, bent strap."""

from kit.tiers import *  # noqa: F403

JUNK = dict(
    Primary="#7e3b1f", Secondary="#48626d", Accent="#b3862e", Hardware="#201d1c", Detail="#6b625a", Red="#5e2c17"
)  # Red = deep rust
V = Vector


def junk_look(b):
    look(b, Primary=(0.25, 0.85), Secondary=(0.25, 0.75), Accent=(0.25, 0.75), Hardware=(0.65, 0.5), Detail=(0.7, 0.55), Red=(0.2, 0.9))


def torn(q, ch, P, nu, nv, th=0.28, holes=(), jag=0.35, seed=1, drop=()):
    """A thick torn sheet over the surface P(u, v), u and v from 0 to 1. Ragged edges; holes are (u, v, radius) in that space; drop = cells to leave out."""
    d = random.Random(seed)
    bm = q.mesh[ch]
    ju = [1 / nu, 1 / nv]
    G = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            if i in (0, nu):
                u += (1 if i == 0 else -1) * d.uniform(0, jag) * ju[0] * (2 if d.random() < 0.2 else 1)
            if j in (0, nv):
                v += (1 if j == 0 else -1) * d.uniform(0, jag) * ju[1] * (2 if d.random() < 0.2 else 1)
            if 0 < i < nu and 0 < j < nv:
                for hu, hv, hr in holes:  # ragged rim: points near a hole are pushed to its edge
                    du, dv = u - hu, v - hv
                    L = math.hypot(du, dv)
                    if L < hr * 1.5 and L > 1e-4:
                        k = hr * d.uniform(0.75, 1.35) / L
                        u, v = hu + du * k, hv + dv * k
            a = V(P(u, v))
            tu = V(P(u + 1e-3, v)) - V(P(u - 1e-3, v))
            tv = V(P(u, v + 1e-3)) - V(P(u, v - 1e-3))
            n = tu.cross(tv).normalized()
            G[i, j] = (a, n, (u, v))
    cells = [
        (i, j)
        for i in range(nu)
        for j in range(nv)
        if (i, j) not in drop and not any(math.hypot((i + 0.5) / nu - a, (j + 0.5) / nv - c) < r for a, c, r in holes)
    ]
    T, B = {}, {}

    def t(k):
        if k not in T:
            a, n, _ = G[k]
            T[k] = bm.verts.new(a + n * th / 2)
            B[k] = bm.verts.new(a - n * th / 2)
        return T[k]

    edges = {}
    for i, j in cells:
        c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        bm.faces.new([t(k) for k in c])
        bm.faces.new([B[k] for k in reversed(c)])
        for a, e in zip(c, c[1:] + c[:1]):
            if (e, a) in edges:
                del edges[e, a]
            else:
                edges[a, e] = 1
    for a, e in edges:
        bm.faces.new([T[e], T[a], B[a], B[e]])


def flat_(f, w, h):  # surface for torn(): a flat plate in frame f, centred
    return lambda u, v: f @ V(((u - 0.5) * w, (v - 0.5) * h, 0))


def weld(q, pts, r=0.17):
    bead(q, pts, r, "Detail", 3)


def wire(q, a, b, R, turns=4.5, r=0.1, ch="Detail"):
    """Wire wound by hand round a joint, with a loose end."""
    coil(q, ch, a, b, R, turns, r, 5, 14)
    f = along(V(a), V(b))
    L = (V(b) - V(a)).length
    pipe(q, ch, [f @ V((R, 0, 0)), f @ V((R + 0.5, 0.3, -0.3)), f @ V((R + 0.55, 0.9, -0.8))], r, 5)


def patch(q, ch, f, w, h, seed=2, turn=0.14):
    """A crooked piece of another sheet, welded on two sides, riveted at three corners (the fourth is missing)."""
    m = f @ Matrix.Rotation(turn, 4, "Z")
    torn(q, ch, flat_(m, w, h), 5, 4, 0.24, jag=0.3, seed=seed)
    at = lambda x, y: m @ V((x * w / 2, y * h / 2, 0.14))
    weld(q, [at(-1, -0.8), at(-1.02, 0), at(-0.97, 0.8)])
    weld(q, [at(-0.8, 1), at(0, 0.96), at(0.75, 1.02)], 0.15)
    for x, y in ((-0.68, -0.62), (0.68, -0.62), (0.68, 0.62)):
        q.bolt(m, x * w / 2, y * h / 2, 0.1, 0.2, "Detail")
    spun(
        q,
        "Hardware",
        at(-0.68, 0.62) - (m.to_3x3() @ V((0, 0, 0.06))),
        at(-0.68, 0.62) + (m.to_3x3() @ V((0, 0, 0.03))),
        [(0, 0.22), (1, 0.2)],
        8,
    )


def strap(q, pts, width, wide, ch="Hardware", th=0.22):
    """A bent flat strap, bolted at both ends."""
    q.bent(ch, pts, [width] * len(pts), th, wide)
    for a in (pts[0], pts[-1]):
        spun(q, "Detail", V(a) - V((0, 0, 0.28)), V(a) + V((0, 0, 0.28)), [(0, 0.2), (0.2, 0.28), (0.8, 0.28), (1, 0.2)], 6)


def rust(q, P, u, v, ru, rv, seed, th=0.1, lift=0.14):
    """A ragged rust blotch lying on the surface P (same surface as the sheet under it)."""
    d = random.Random(seed)
    ph = [d.uniform(0, 6) for _ in range(2)]

    def Q(a, c):
        an = a * TAU
        k = c * (1 + 0.18 * math.sin(3 * an + ph[0]) + 0.14 * math.sin(7 * an + ph[1]))
        U, W = u + math.cos(an) * ru * k, v + math.sin(an) * rv * k
        x = V(P(U, W))
        n = (V(P(U + 1e-3, W)) - V(P(U - 1e-3, W))).cross(V(P(U, W + 1e-3)) - V(P(U, W - 1e-3))).normalized()
        return x + n * (lift - 0.06 * c)

    bm = q.mesh["Red"]
    m = 18
    o = bm.verts.new(Q(0, 0))
    ring_ = [bm.verts.new(Q(i / m, 1)) for i in range(m)]
    pn = (V(P(u + 1e-3, v)) - V(P(u - 1e-3, v))).cross(V(P(u, v + 1e-3)) - V(P(u, v - 1e-3)))
    for i in range(m):
        f = bm.faces.new([o, ring_[i], ring_[(i + 1) % m]])
        f.normal_update()
        if f.normal.dot(pn) < 0:
            f.normal_flip()
