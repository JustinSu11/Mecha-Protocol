"""One look = a few numbers. paint(view, look) gives the own color and the bumps of ground and rock; light() turns them into the picture Roblox would show."""

from defer import *

BASE = dict(
    sand="#8c595f",
    sand2="#855358",
    salt="#e2c9c0",
    salt_share=0.0,
    track="#6d484a",
    tracks=0.0,
    grit=0.10,
    mottle=0.07,
    pebbles=0.25,
    ripples=0.0,
    rock=("#d2827c", "#be7070", "#e0a29e"),
    strata=1.0,
    seam=0.35,
    cracks=0.5,
    blocks=0.08,
    varnish=0.0,
    varnish_color="#5a3033",
    foot=0.0,
    dust=0.35,
    rock_grain=0.12,
    bump=1.0,
    relief=1.0,
    tufts=0.0,
    tuft="#a88f5a",
    sun=1.0,
    amb=1.0,
    cool=0.0,
    crust=0.0,
    wet=0.0,
    scree=0.0,
    contact=0.0,
    ledge=0.0,
    patches=0.0,
    dry="#b98a7c",
    fade=0.5,
    relief_g=None,
    skirt=0.0,
)


def aa(foot, size):
    return np.clip(1.6 - foot * 3.2 / size, 0, 1)  # a pattern smaller than a few pixels fades out, as mip maps do


def rock_paint(k, p, f, n, c, over, H, r):
    """The own color and the bumps of rock at the places p, which look along n and are f studs wide. `c` is the color of the ground
    that lies on it, `over` how high it is over that ground, and `r` where it's rock at all."""
    vn = lambda sx, sz, s: vnoise(p, sx, sx, sz, s)
    one = lambda s, seed, z=None: vn(s, z or s, seed)
    # ---------- rock
    z = p[:, 2] + 10 * one(260, 61) + 3.2 * one(48, 62) + 0.9 * one(12, 63) * aa(f, 12)
    rng = np.random.default_rng(k.get("seed", 4))
    th = rng.choice([9, 13, 18, 26, 38, 52], 400, p=[0.16, 0.2, 0.22, 0.2, 0.14, 0.08])
    ed = np.cumsum(th) - 900.0
    j = np.searchsorted(ed, z)
    tone = rng.integers(0, 3, 401)
    shade = rng.normal(0, 0.10, 401).clip(-0.2, 0.2)
    pal = np.array([hx(h) for h in k["rock"]])
    mean = pal.mean(0)
    pc = pal[tone]
    pc = mean + (pc - mean) * k["strata"]
    a = pc[j] * (1 + shade[j] * k["strata"])[:, None]
    b = pc[j - 1] * (1 + shade[j - 1] * k["strata"])[:, None]
    dz = z - ed[j - 1]
    w = ease(dz / np.maximum(1.6, f * 1.5) + 0.0)[:, None]
    rc = b * (1 - w) + a * w
    fd_ = ease(0.5 + 0.8 * one(150, 65) + 0.5 * one(60, 66))
    rc = rc + (mean * (1 + 0.10 * one(90, 67))[:, None] - rc) * (k["fade"] * fd_)[:, None]
    under = np.clip(1 - dz / 2.6, 0, 1) * ease(1.8 - f / 2.0)
    edge_near = np.clip(1 - np.abs(dz - 0.6) / 1.3, 0, 1) * aa(f, 3)
    brk = ease(0.5 + 0.9 * one(44, 64))
    rc = rc * (1 - k["seam"] * (edge_near * brk))[:, None]
    H = np.where(r > 0.5, -edge_near * brk * 1.6, H)
    bk = np.zeros(len(p), "f4")
    jn = np.zeros(len(p), "f4")
    pw = np.c_[p[:, 0] + 9 * one(34, 71) + 2.6 * one(9, 74), p[:, 1] + 9 * one(34, 72) + 2.6 * one(9, 75), z + 5 * one(24, 73)].astype("f4")
    for sx, sz, wide, m in ((58, 95, 3.4, 1.0), (24, 20, 1.5, 0.75), (8.5, 6.5, 0.7, 0.5)):
        q = cells(pw, sx, sx, sz, int(sx), 0.85)
        e = q[:, 0] * min(sx, sz)
        vis = aa(f, wide * 3.2)
        wd = wide * np.clip(0.55 + 0.9 * vn(sx * 0.8, sz * 0.8, int(sx) + 5), 0.12, 1.6)
        line = np.clip(1.25 - e / wd, 0, 1) * vis * ease(0.12 + 1.25 * vn(sx * 1.7, sz * 1.7, int(sx) + 1))
        jn = np.maximum(jn, line * m)
        bk += (q[:, 1] - 0.5) * 2 * m * aa(f, sx * 0.6)
    rc = rc * (1 + k["blocks"] * bk)[:, None] * (1 - k["cracks"] * jn)[:, None]
    gr = one(26, 81) * 0.5 * aa(f, 26) + one(7, 82) * 0.55 * aa(f, 7) + one(2.4, 83) * 0.5 * aa(f, 2.4)
    rc = rc * (1 + k["rock_grain"] * gr)[:, None]
    H = np.where(r > 0.5, H - jn * 2.2 + bk * 0.9 + gr * 0.55 * k["bump"], H)
    if k["ledge"]:
        prof = rng.normal(0, 1.0, 401).clip(-1.6, 1.6)
        th_ = np.maximum(ed[np.minimum(j, 399)] - ed[j - 1], 1)
        fr = dz / th_
        step = prof[j - 1] * (1 - w[:, 0]) + prof[j] * w[:, 0]
        H = np.where(r > 0.5, H + k["ledge"] * (step * 1.7 * aa(f, 5) - 3.2 * (fr - 0.45) ** 2 * np.minimum(th_ / 14, 1.6) * aa(f, 9)), H)
        rc = rc * (1 - 0.22 * k["ledge"] * np.clip(1 - (1 - fr) * th_ / 3.5, 0, 1) * aa(f, 4) * brk)[:, None]
    if k["varnish"]:
        s = vn(13, 150, 91) * 0.6 + vn(34, 260, 92) * 0.7 + vn(5, 60, 93) * 0.3 * aa(f, 5)
        m = ease(s * 0.9 + 0.05) * k["varnish"] * ease((0.7 - n[:, 2]) / 0.3)
        rc = rc + (hx(k["varnish_color"]) * (1 + 0.1 * gr)[:, None] - rc) * m[:, None]
    if over is not None and k["foot"]:
        rc = rc * (1 - k["foot"] * np.exp(-over / 24))[:, None]
    if over is not None and k["skirt"]:
        sk = ease((9 + 9 * one(38, 96) + 4 * one(12, 97) - over) / 7) * k["skirt"]
        rc = rc + (c - rc) * (sk * 0.75)[:, None]
    up = ease((n[:, 2] + 0.12 * one(20, 95) - 0.72) / 0.16) * k["dust"]
    rc = rc + (c * 1.12 - rc) * up[:, None]
    return rc, H


def paint(v, look, kinds=None):
    k = {**BASE, **look}
    g = v.mask("ground")
    rockm = v.mask("landmark", "loose", "bed", "rock", "top")
    P, N, foot = v.P, v.N, v.foot
    steep = ease((0.80 - N[..., 2]) / 0.16)
    if v.kind is not None:
        steep = np.maximum(steep * (v.kind == 4), steep * 0.8 * (N[..., 2] < 0.68))
    rk = np.where(rockm, 1.0, np.where(g, steep, 0)).astype("f4")
    use = g | rockm
    i = np.nonzero(use.ravel())[0]
    p = P.reshape(-1, 3)[i].astype("f4")
    f = foot.ravel()[i]
    n = N.reshape(-1, 3)[i]
    r = rk.ravel()[i]
    vn = lambda sx, sz, s: vnoise(p, sx, sx, sz, s)
    one = lambda s, seed, z=None: vn(s, z or s, seed)
    col = np.zeros((len(i), 3), "f4")
    H = np.zeros(len(i), "f4")
    # ---------- ground
    big, mid = one(420, 1), one(130, 2)
    small = one(34, 3) * aa(f, 34)
    fine = one(9, 4) * aa(f, 9) * 0.6 + one(3.1, 5) * aa(f, 3.1) * 0.5 + one(1.1, 6) * aa(f, 1.1) * 0.4
    t = ease(0.5 + 0.75 * (big * 0.6 + mid * 0.6 + small * 0.25))
    c = hx(k["sand"]) * (1 - t[:, None]) + hx(k["sand2"]) * t[:, None]
    c = c * (1 + k["mottle"] * (mid * 0.7 + small * 0.8) + k["grit"] * fine)[:, None]
    fd = v.fd.ravel()[i]
    if k["patches"]:  # dry pale earth with coarser grain in broad fields
        q = ease((one(330, 14) * 0.7 + one(90, 15) * 0.45 + one(22, 16) * 0.2 * aa(f, 22) - 0.38) / 0.22) * k["patches"]
        gr2 = one(6, 17) * aa(f, 6) * 0.6 + one(2.2, 18) * aa(f, 2.2) * 0.6
        c = c + (hx(k["dry"]) * (1 + 0.16 * gr2 + 0.10 * small)[:, None] - c) * (q * 0.8)[:, None]
        H += q * gr2 * 0.8
    H += fine * 0.35 + 0.8 * one(11, 8) * aa(f, 11) * 0.5
    if k["ripples"]:
        w = p[:, 0] * 0.8 + p[:, 1] * 0.55 + 9 * one(70, 7)
        rip = np.sin(w / 6.5 * 2 * np.pi / 1.0 / 2) * aa(f, 13) * ease(0.4 + 0.9 * one(160, 8))
        H += rip * 0.8 * k["ripples"]
        c = c * (1 + 0.05 * rip * k["ripples"])[:, None]
    if k["salt_share"]:
        s = big * 0.55 + one(230, 11) * 0.75 + one(60, 12) * 0.28 + one(16, 13) * 0.12 * aa(f, 16)
        lv = np.quantile(one_ref(11), 1 - k["salt_share"])
        a = ease((s - lv) / 0.10 + 0.5) * ease((n[:, 2] - 0.93) / 0.04)
        q = cells(p * np.array([1, 1, 0], "f4"), 46, 46, 46, 21, 0.9)
        cr = np.clip(1.4 - q[:, 0] * 46 / 2.4, 0, 1) * aa(f, 5)
        q2 = cells(p * np.array([1, 1, 0], "f4"), 15, 15, 15, 27, 0.9)
        cr = np.maximum(cr, 0.55 * np.clip(1.4 - q2[:, 0] * 15 / 1.1, 0, 1) * aa(f, 3))
        sc = hx(k["salt"]) * (1 + 0.05 * (q[:, 1] - 0.5) + 0.06 * small + 0.05 * fine)[:, None] * (1 - 0.42 * cr)[:, None]
        if k["wet"]:
            wt = ease((s - lv + 0.55) / 0.30) * (1 - a) * k["wet"] * ease((n[:, 2] - 0.93) / 0.04)
            c = c * (1 - 0.42 * wt * (1 + 0.25 * small))[:, None] * (1 + wt[:, None] * np.array([0.06, -0.02, 0.02]))
        if k["crust"]:  # plates of salt with raised, white edges
            pp = p * np.array([1, 1, 0], "f4") + np.c_[one(30, 19), one(30, 20), np.zeros(len(i), "f4")].astype("f4") * 6
            Q1 = cells(pp, 58, 58, 58, 121, 0.9)
            Q2 = cells(pp, 19, 19, 19, 127, 0.9)
            e1 = np.clip(1 - Q1[:, 0] * 58 / 9, 0, 1) ** 1.5 * aa(f, 9)
            e2 = np.clip(1 - Q2[:, 0] * 19 / 4, 0, 1) ** 1.5 * aa(f, 4)
            grow = np.clip(e1 + 0.5 * e2, 0, 1.2)
            gap = np.clip(1 - Q1[:, 0] * 58 / 1.5, 0, 1) * aa(f, 3)
            plate = hx(k["salt"]) * np.array([0.80, 0.72, 0.72]) * (1 + 0.10 * (Q1[:, 1] - 0.5) + 0.08 * small + 0.07 * fine)[:, None]
            sc = plate + (hx(k["salt"]) * 1.12 - plate) * (grow * 0.85).clip(0, 1)[:, None]
            sc = sc * (1 - 0.5 * gap)[:, None]
            cr = -grow * 1.6 * k["crust"] + gap * 1.0
        c = c + (sc - c) * (a * 0.94)[:, None]
        H = H * (1 - 0.5 * a) - cr * a * 1.2
        rim = np.clip(1 - np.abs(s - lv + 0.10) / 0.07, 0, 1) * ease((n[:, 2] - 0.9) / 0.05)
        c = c * (1 - 0.16 * rim)[:, None]
    if k["pebbles"]:
        for sz, sd, w in ((15, 31, 1.0), (6, 35, 0.9), (2.6, 37, 0.8)):
            wp = p + np.c_[one(sz * 0.45, sd + 60), one(sz * 0.45, sd + 61), np.zeros(len(i), "f4")].astype("f4") * sz * 0.11
            q = cells(wp, sz, sz, sz * 3, sd, 0.95)
            d = np.sqrt((q[:, 2:4] ** 2).sum(1))
            size = 0.13 + 0.26 * ((q[:, 1] * 97.3) % 1)
            keep = (q[:, 1] < 0.10 + 0.42 * ease(one(95, 33) * 0.8 + 0.35 * one(28, 34))) & (n[:, 2] > 0.8)
            vis = aa(f, sz * 0.8)
            st = np.clip((size - d) / 0.05, 0, 1) * keep * vis
            side = (q[:, 2] * -v.SD[0] + q[:, 3] * -v.SD[1]) / (size + 1e-3)
            tint = 0.80 + 0.38 * ((q[:, 1] * 31.7) % 1)
            shade = np.clip((size + 0.07 - np.hypot(q[:, 2] + v.SD[0] * -0.10, q[:, 3] + v.SD[1] * -0.10)) / 0.07, 0, 1) * keep * vis * (1 - st)
            c = c * (1 - 0.34 * shade * k["pebbles"])[:, None]
            c = c + ((c * 0.55 + 0.45 * np.array([hx(h) for h in k["rock"]]).mean(0) * 0.62) * (tint * (1 + 0.30 * side))[:, None] - c) * (
                st * min(1, k["pebbles"] * 1.2) * w
            )[:, None].clip(0, 1)
            H += st * np.sqrt(np.clip(1 - (d / (size + 1e-3)) ** 2, 0, 1)) * sz * 0.10 * k["pebbles"]
    if k["scree"]:
        rockc = np.array([hx(h) for h in k["rock"]]).mean(0) * 0.80
        for sz, sd, reach in ((34, 231, 38), (17, 235, 70), (8, 239, 110), (3.6, 243, 150)):
            wp = p + np.c_[one(sz * 0.4, sd + 60), one(sz * 0.4, sd + 61), np.zeros(len(i), "f4")].astype("f4") * sz * 0.13
            q = cells(wp * np.array([1, 1, 0.3], "f4"), sz, sz, sz * 3, sd, 0.9)
            d = np.sqrt((q[:, 2:4] ** 2).sum(1))
            size = 0.20 + 0.26 * ((q[:, 1] * 97.3) % 1)
            keep = (q[:, 1] < 0.95 * k["scree"] * np.exp(-fd / reach) * ease(0.55 + 0.6 * one(120, 234))) & (n[:, 2] > 0.7)
            vis = aa(f, sz * 0.8)
            st = np.clip((size - d) / 0.045, 0, 1) * keep * vis
            sh = np.clip((size + 0.10 - np.hypot(q[:, 2] - v.SD[0] * 0.17, q[:, 3] - v.SD[1] * 0.17)) / 0.06, 0, 1) * keep * vis * (1 - st)
            side = (q[:, 2] * -v.SD[0] + q[:, 3] * -v.SD[1]) / size
            facet = ((q[:, 1] * 31.7) % 1 - 0.5) * 0.3
            c = c * (1 - 0.45 * sh)[:, None]
            c = c + (rockc * (1 + facet + 0.32 * side)[:, None] - c) * st[:, None]
            H += st * np.sqrt(np.clip(1 - (d / size) ** 2, 0, 1)) * sz * 0.16
    if k["contact"]:
        c = c * (1 - k["contact"] * np.exp(-fd / 16))[:, None]
    if k["tracks"]:
        # wheels and feet wear lanes: soft long lines along a warped field
        for ang, sd, sp in ((0.35, 41, 520), (1.7, 45, 640)):
            u = p[:, 0] * np.cos(ang) + p[:, 1] * np.sin(ang) + 90 * one(500, sd)
            d = np.abs((u / sp + 0.5) % 1 - 0.5) * sp
            lane = ease((46 - d) / 14) * ease(0.55 + 0.8 * one(700, sd + 1))
            rut = np.clip(1 - np.abs(np.abs(d - 17) - 0) / 5, 0, 1)
            m = (lane * 0.55 + rut * lane * 0.6) * k["tracks"] * ease((n[:, 2] - 0.9) / 0.05)
            c = c + (hx(k["track"]) * (1 + 0.1 * fine)[:, None] - c) * m[:, None].clip(0, 1)
            H -= rut * lane * 1.4 * k["tracks"]
    if k["tufts"]:
        q = cells(p * np.array([1, 1, 0], "f4"), 7, 7, 7, 51, 0.95)
        d = np.sqrt((q[:, 2:4] ** 2).sum(1))
        keep = q[:, 1] < k["tufts"] * ease(one(120, 53) * 1.1 + 0.2)
        st = np.clip((0.42 - d) * 5, 0, 1) * keep * np.maximum(aa(f, 7), 0.35)
        c = c + (hx(k["tuft"]) * (0.7 + 0.9 * q[:, 1] * 4)[:, None].clip(0.6, 1.3) - c) * st[:, None]
        H += st * 1.5
    over = None if v.low is None else np.maximum(p[:, 2] - v.low.ravel()[i], 0)
    rc, H = rock_paint(k, p, f, n, c, over, H, r)
    m = r[:, None]
    out = c * (1 - m) + rc * m
    D = v.D.copy().reshape(-1, 3)
    D[i] = out
    hh = np.zeros(v.id.size, "f4")
    hh[i] = H
    rg = k["relief"] if k["relief_g"] is None else k["relief_g"]
    hh = hh * np.where(rk.ravel() > 0.5, k["relief"], rg)
    return D.reshape(v.D.shape), hh.reshape(v.id.shape), use


_ref = {}


def one_ref(seed):
    if seed not in _ref:
        q = np.random.default_rng(1).uniform(-8000, 8000, (200000, 3)).astype("f4")
        q[:, 2] = 0
        n = lambda s, d: vnoise(q, s, s, s, d)
        _ref[seed] = n(420, 1) * 0.55 + n(230, 11) * 0.75 + n(60, 12) * 0.28
    return _ref[seed]


STEEP = 1.0  # a normal map leans at most this much, as a slope


def bumped(v, h, use):
    """normals with the bumps in them (Mikkelsen's screen way)"""
    P, N = v.P, v.N
    dx = lambda a: np.diff(a, axis=1, append=a[:, -1:])
    dy = lambda a: np.diff(a, axis=0, append=a[-1:])
    sx, sy = dx(P), dy(P)
    hx_, hy_ = dx(h), dy(h)
    r1 = np.cross(sy, N)
    r2 = np.cross(N, sx)
    det = (sx * r1).sum(2)
    g = (np.sign(det) * hx_)[..., None] * r1 + (np.sign(det) * hy_)[..., None] * r2
    big = np.linalg.norm(sx, axis=2) + np.linalg.norm(sy, axis=2) > v.foot * 14
    sl = np.linalg.norm(g, axis=2) / np.maximum(np.abs(det), 1e-9)
    g = g / np.sqrt(1 + (sl / STEEP) ** 2)[..., None]
    n = np.abs(det)[..., None] * N - g
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    bad = ~use | big | (np.abs(det) < 1e-9)
    n[bad] = N[bad]
    return n


FIT = dict(sun=1.0, amb=1.0, exp=1.0, sat=1.0, haze=0.000055, hazec=(0.62, 0.74, 0.86))


def tone(x):
    return x


def light(v, D, h, use, look={}):
    k = {**BASE, **look}
    n = bumped(v, h, use)
    L = v.SD
    nl = v.N @ L
    nb = n @ L
    turn = np.where(nl > 0.03, np.clip(nb / np.maximum(nl, 0.03), 0, 2.2), 1.0)
    S, A = v.S * (np.where(use, turn, 1.0)[..., None]), v.A
    am = np.array([1 - 0.10 * k["cool"], 1, 1 + 0.14 * k["cool"]])
    x = D * (S * FIT["sun"] * k["sun"] + A * FIT["amb"] * k["amb"] * am)
    return x
