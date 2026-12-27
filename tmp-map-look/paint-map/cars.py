"""cars.py sheet | hills: crushed cars, vans and buses. `sheet` lays every kind out once, for prop.py to paint. `hills` piles copies of the painted ones up, so a whole
hill of cars needs one picture. The piles stand where the first arena's do (PILES in shared/scrap_cars.py), so what is solid stays the same."""
import json, math, random, sys, numpy as np
import re, bpy
SRC = open('/tmp/wt14/models/map/arenas/shared/scrap_cars.py').read(); PILES = eval(re.search(r"PILES = (\{.*?\n\})", SRC, re.S)[1])
PAINTS = ["#b5553f", "#d9a441", "#5f979c", "#e0d6c2", "#5c7899", "#8e4337", "#7f9c80", "#9a9a90"]; GLASS, TIRE, TRIM, DARK = "#27323c", "#24242a", "#8b8a86", "#1d1b20"
# kind: length, width, height, stations along the length as (place, height of the belt, height of the roof), how many copies in the sheet
KINDS = {"sedan": (13.4, 5.6, 3.7, [(-1, .5, .52), (-.6, .62, .66), (-.38, .62, 1), (.12, .62, .95), (.42, .6, .64), (1, .46, .48)], 5),
         "wagon": (13.8, 5.7, 3.9, [(-1, .55, .58), (-.92, .62, .98), (-.3, .62, .9), (.2, .62, .97), (.46, .6, .64), (1, .46, .48)], 4),
         "van": (17.5, 6.6, 5.8, [(-1, .55, .94), (-.5, .55, 1), (0, .52, .9), (.5, .55, .98), (.78, .52, .6), (1, .42, .46)], 5),
         "bus": (37, 8.2, 7.4, [(-1, .5, .93), (-.66, .5, 1), (-.33, .47, .9), (0, .5, .97), (.33, .46, .88), (.7, .5, 1), (1, .5, .95)], 4)}

def vehicle(kind, paint, seed):
    r = random.Random(seed); L, W, H, line, _ = KINDS[kind]; out = {c: [] for c in (paint, GLASS, TIRE, TRIM)}; ring = []
    for i, (x, belt, roof) in enumerate(line):
        cabin = roof - belt > .12; d = lambda k=.05: r.uniform(-k, k); half = W / 2 * (0.93 if i in (0, len(line) - 1) else 1); fold = r.uniform(-.09, .03) if 0 < i < len(line) - 1 else 0
        def point(y, z): return (x * L / 2 + d(.12) * 1.5, y * half, z * H)
        ring.append((cabin, [point(-.9 + d(), .1 + d(.03)), point(-1 - fold + d(.04), .34 + d(.03)), point(-1.0 + d(.04), belt + d(.03)), point(-(.78 if cabin else .9) + d(.04), roof + d(.04)),
                              point((.78 if cabin else .9) + d(.04), roof + d(.04)), point(1.0 + d(.04), belt + d(.03)), point(1 + fold + d(.04), .34 + d(.03)), point(.9 + d(), .1 + d(.03))]))
    for (c0, a), (c1, b) in zip(ring, ring[1:]):
        for j in range(7):
            glass = j in (2, 4) and (c0 or c1) or j == 3 and c0 != c1; color = GLASS if glass else paint; q = [a[j], b[j], b[j + 1], a[j + 1]]
            if glass and c0 and c1 and kind in ("van", "bus"):  # a post between the windows
                m0 = [tuple(p + (q_ - p) * .12 for p, q_ in zip(q[0], q[1])), tuple(p + (q_ - p) * .12 for p, q_ in zip(q[3], q[2]))]; out[paint].append([q[0], m0[0], m0[1], q[3]]); q = [m0[0], q[1], q[2], m0[1]]
            out[color].append(q)
    for end, (c, e), way in ((0, ring[0], 1), (1, ring[-1], -1)):
        low = [e[0], e[1], e[2], e[5], e[6], e[7]]; out[paint].append(low[::way]); out[GLASS if c else paint].append([e[2], e[3], e[4], e[5]][::way])
        x = e[0][0]; s = -1 if end == 0 else 1; a, b, y, z0, z1 = x - .1 * s, x + .42 * s, W * .47, .16 * H, .3 * H  # the bumper
        box = [(a, -y, z0), (b, -y * .9, z0), (b, y * .9, z0), (a, y, z0), (a, -y, z1), (b, -y * .9, z1), (b, y * .9, z1), (a, y, z1)]
        for f in ((4, 5, 6, 7), (1, 2, 6, 5)): out[TRIM].append([box[k] for k in (f if s > 0 else f[::-1])])
    lows = [(q[1][0], q[1][7]) for q in ring]
    for (a0, a1), (b0, b1) in zip(lows, lows[1:]): out[TIRE].append([a0, a1, b1, b0])
    for x in ((-.6, .62) if kind != "bus" else (-.62, .6)):
        for s in (-1, 1):
            R = min(.36 * H, 1.75); n = 7; cx, cz, y0, y1 = x * L / 2, R * .72 + .02 * H, s * W * .47, s * (W * .5 + .22); rim = [(cx + R * math.cos(t), cz + R * .8 * math.sin(t)) for t in (math.tau * (k + .5) / n for k in range(n))]
            disc = [(px, y1, pz) for px, pz in rim]; out[TIRE].append(disc if s < 0 else disc[::-1]); hub = [(cx + (px - cx) * .5, y1 + s * .06, cz + (pz - cz) * .5) for px, pz in rim]; out[TRIM].append(hub if s < 0 else hub[::-1])
    return {c: f for c, f in out.items() if f}

def lay():
    things, y, k = [], 0, 0
    for kind, (L, W, H, _, copies) in KINDS.items():
        for i in range(copies): things.append((kind, PAINTS[k % len(PAINTS)], 100 + k, (i * 60.0, y))); k += 1
        y += 40
    return things

def turned(points):  # the direction a face looks into
    p = np.array(points); return sum(np.cross(p[j] - p[0], p[j + 1] - p[0]) for j in range(1, len(p) - 1))

if sys.argv[1] == "sheet":
    faces = {}
    for kind, paint, seed, (x, y) in lay():
        for c, fs in vehicle(kind, paint, seed).items(): faces.setdefault(c, []).extend([[(p[0] + x, p[1] + y, p[2]) for p in f] for f in fs])
    faces[DARK] = [[(300, 0, 0), (312, 0, 0), (312, 0, 12), (300, 0, 12)]]
    V, F, parts = [], [], []
    for c, fs in faces.items():
        n = 0
        for f in fs:
            i = len(V); V += f
            for j in range(1, len(f) - 1): F.append((i, i + j, i + j + 1)); n += 1
        parts.append([c, "Metal", "dark" if c in (GLASS, TIRE, DARK) else c, n]); 
    parts = [[c, m, c if c in (GLASS, TIRE, DARK, TRIM) else p, n] for c, m, p, n in parts]
    np.savez_compressed("own/cars.npz", **{"Cars.v": np.array(V, "f4"), "Cars.f": np.array(F)}); json.dump({"Cars": {"group": "hill", "parts": parts, "size": 8}}, open("own/cars.json", "w")); print(len(V), "corners", len(F), "faces", len(lay()), "vehicles")

if sys.argv[1] == "hills":
    import hidden
    z = np.load("props/Cars.npz"); v, t, uv, n = z["v"], z["t"], z["uv"], z["n"]; mid = v[t].mean(1); cells = {}
    for i, (kind, paint, seed, (x, y)) in enumerate(lay()):
        own = (abs(mid[:, 0] - x) < 25) & (abs(mid[:, 1] - y) < 10); cells.setdefault(kind, []).append((paint, v[t[own]] - [x, y, 0], uv[own], n[own]))
    darkuv = uv[(mid[:, 0] > 295)][0].mean(0)
    for name in sys.argv[2:]:
        (whole, high, deep), sunk, D, piles = PILES[name]; r = random.Random(sum(map(ord, name)) + 5); P, U, N, solid = [], [], [], []
        def put(kind, paint, x, y, zz, yaw, pitch=0.0, roll=0.0, squash=1.0):
            _, p, u, m = min(cells[kind], key=lambda c: (c[0] != paint, r.random())); a, b, c = yaw, pitch, roll
            R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(c), -math.sin(c)], [0, math.sin(c), math.cos(c)]])
            P.append((p * [1, 1, squash]) @ R.T + [x, y, zz]); U.append(u); N.append(m @ R.T)
        for cx, dy, w, h, yaw in piles:
            top, z0 = h - sunk if h + 0 > high else h, -sunk; yaw = math.radians(yaw); co, si = math.cos(yaw), math.sin(yaw); run, left, last = None, 0, None; lean = r.uniform(-.03, .03), r.uniform(-.02, .04)
            while z0 < top - 2:
                kind = r.choices(["sedan", "wagon", "van", "bus"], [3, 2, 3, 2 if last != "bus" and w > 36 else 0])[0]; last = kind; L, W, H, _, _ = KINDS[kind]
                if left <= 0: run, left = r.choice(PAINTS), r.randint(2, 4)
                left -= 1; nx, ny = max(1, round(w / (L * 1.04))), max(2, round(D / (W * 1.02))); sx, sy = w / nx, D / ny; crush = r.uniform(.84, .97); shift = r.uniform(-1.6, 1.6), r.uniform(-1.2, 1.2)
                for i in range(nx):
                    for j in range(ny):
                        if 0 < i < nx - 1 and 0 < j < ny - 1 and z0 + 2 * H < top: continue
                        if nx > 1 and 0 < j < ny - 1 and i not in (0, nx - 1) and z0 + 2 * H < top: continue
                        paint = run if r.random() < .74 else r.choice(PAINTS); x = (i + .5) * sx - w / 2 + shift[0] + r.uniform(-.9, .9) + lean[0] * z0; y = (j + .5) * sy - D / 2 + shift[1] + r.uniform(-.7, .7) + lean[1] * z0
                        put(kind, paint, cx + x * co - y * si, dy + x * si + y * co, z0, yaw + r.uniform(-.05, .05) + (math.pi if r.random() < .5 else 0), r.uniform(-.02, .02), r.uniform(-.03, .03), crush)
                z0 += H * crush * .97
            hx, hy = w / 2 - 3.2, D / 2 - 3.6; b = [(cx + (x + lean[0] * q) * co - (y + lean[1] * q) * si, dy + (x + lean[0] * q) * si + (y + lean[1] * q) * co, q) for q in (-sunk, z0 - 5) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]  # the dark inside
            for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
                q = np.array([b[k] for k in f]); m = np.cross(q[1] - q[0], q[2] - q[0]); m /= np.linalg.norm(m); P.append(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])); U.append(np.broadcast_to(darkuv, (2, 3, 2))); N.append(np.broadcast_to(m, (2, 3, 3)))
            kind = r.choice(["sedan", "van", "wagon"]); put(kind, r.choice(PAINTS), cx + r.uniform(-6, 6), dy + r.uniform(-12, 12), z0 - .6, r.uniform(0, 6), r.uniform(-.12, .12), r.uniform(-.1, .1))  # one lies loose on top
        for side in (-1, 1):  # and some fell down
            for k in range(7):
                kind = r.choice(["sedan", "sedan", "wagon", "van"]); y = side * r.uniform(D / 2 + 6, deep / 2 - 8); put(kind, r.choice(PAINTS), (k + r.uniform(.1, .9)) * whole / 7 - whole / 2, y, r.uniform(-2.2, -.4), r.uniform(0, 6.3), r.uniform(-.16, .16), r.uniform(-.25, .25))
        P, U, N = np.concatenate(P), np.concatenate(U), np.concatenate(N); flat, back = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True); tri = back.reshape(-1, 3)
        ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]) & (P[:, :, 2].max(1) > -1); P, U, N, tri = P[ok], U[ok], N[ok], tri[ok]; stay = hidden.looked_at(flat, tri, 0.7, 3); print(name, len(stay), "triangles,", int(stay.sum()), "of them can be seen", np.ptp(P[stay].reshape(-1, 3), axis=0).round())
        P, U, N = P[stay], U[stay], N[stay]; flat, back = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True); np.savez_compressed(f"props/CarHill{name}.npz", v=flat.astype("f4"), t=back.reshape(-1, 3), uv=U.astype("f4"), n=N.astype("f4"))
