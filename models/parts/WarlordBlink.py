"""WarlordBlink, "Ambush". Warlord blink, "Ambush", Night Raid. A giant spring trap, set and open: two toothed jaws on a hinge, a long leaf spring on each flank, a trigger pan over a pit where something breathes"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#35247c", Secondary="#5d5f70", Accent="#c8913a", Hardware="#15141b", Detail="#b9bdc8", Ivory="#eadfbf", Gold="#eaa838", Copper="#8a4a2c", Red="#c81f18")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#c4a0ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def breath(point, _facing):
    """The pit swirls with violet light and dark smoke. The eye, the rim and the slots burn amber."""
    r = point.xy.length
    if not (-2.45 < point.z < -2.05 and r < 3.3):
        return (1.0, 1.0, .15)
    a = math.atan2(point.y, point.x) + r * .9
    p = Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, r * 1.4))
    s = 0.5 + 0.5 * noise.noise(p * 1.3 + noise.noise_vector(p) * .8)
    v = min(1, max(0, (s - .34) / .36))
    warm = max(0, (2.0 - r) / 1.0)
    return (min(1, .04 + .45 * v * v + .8 * warm), .01 + .22 * v * v + .5 * warm, .14 + .86 * v)


SHADES = {"Glow": breath}


def build():
    b = Remake("WarlordBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V3 = Vector; d = random.Random(3)
    def sweep(q, ch, pts, side, w, h, c=.12, smooth=1):
        """A bar with cut corners along a path. side stays the direction of its width."""
        P = [V3(x) for x in pts]; side = V3(side); rings = []; m = len(P) - 1
        for i, a in enumerate(P):
            t = (P[min(i + 1, m)] - P[max(i - 1, 0)]).normalized(); s = (side - t * side.dot(t)).normalized(); n = t.cross(s)
            ww, hh = (w(i / m) if callable(w) else w), (h(i / m) if callable(h) else h); cc = min(c, ww * .45, hh * .45)
            rings.append([tuple(a + s * u + n * v) for u, v in ((-ww + cc, -hh), (ww - cc, -hh), (ww, -hh + cc), (ww, hh - cc), (ww - cc, hh), (-ww + cc, hh), (-ww, hh - cc), (-ww, -hh + cc))])
        q.loft(ch, FLAT, rings)
    def zt(q, ch, prof, n=40, c=(0, 0, 0), sq=1.0): q.loft(ch, FLAT, [[(c[0] + math.cos(TAU * i / n) * r, c[1] + math.sin(TAU * i / n) * r * sq, c[2] + z) for i in range(n)] for z, r in prof + prof[:1]], False)
    # ---- the foot: a bolted plate, a neck and the two bed bars of the trap
    zt(p, "Hardware", [(-7, .5), (-7, 4.7), (-6.75, 5.0), (-6.45, 5.0), (-6.25, 4.5), (-6.25, .5)], 8)
    zt(p, "Accent", [(-6.3, 3.7), (-6.3, 4.15), (-6.08, 4.15), (-6.08, 3.7)], 32)
    zt(p, "Secondary", [(-6.3, .3), (-6.3, 3.0), (-5.9, 2.6), (-5.6, 2.6), (-5.5, .3)], 16)
    for i in range(8): a = TAU * (i + .5) / 8; p.bolt(frame((math.cos(a) * 4.55, math.sin(a) * 4.55, -6.25), X, Y), 0, 0, 0, .25)
    p.slab("Hardware", frame((0, 0, -5.75), X, Y), box(-6.6, -1.05, 6.6, 1.05, .35), .6, .12); p.slab("Secondary", frame((0, 0, -5.2), X, Y), box(-5.9, -.62, 5.9, .62, .25), .28, .07)
    p.slab("Hardware", frame((0, 0, -5.75), X, Y), box(-1.3, -5.2, 1.3, 5.2, .6), .5, .12)
    for s in (1, -1):
        for x in (-4.6, -3.2, -1.8, 1.8, 3.2, 4.6): p.rivet(frame((x, s * .85, -5.15), X, Y), 0, 0, 0, .17)
        # feet of the cross bar: clamps with a brass cap that the jaws rest against
        p.slab("Primary", frame((0, s * 4.6, -5.3), X, Y), box(-1.7, -.75, 1.7, .75, .3), .55, .12); p.slab("Accent", frame((0, s * 4.6, -4.75), X, Y), box(-1.2, -.4, 1.2, .4, .18), .2, .05)
        for x in (-1.35, 1.35): p.bolt(frame((x, s * 4.6, -4.75), X, Y), 0, 0, 0, .2)
        gauge(p, frame((0, s * 5.42, -5.45), (-s, 0, 0), Z), .62) if s > 0 else label(p, frame((0, s * 5.22, -5.45), (-s, 0, 0), Z), 2.4, .8)
    slot = b.node("slots", (0, 0, 0))
    for s in (1, -1):
        for x in (-3.3, -2.5, 2.5, 3.3): slot.slab("Glow", frame((x, s * 1.02, -5.45), (-s, 0, 0), Z), box(-.22, -.2, .22, .2, .08), .08, .02); p.slab("Secondary", frame((x, s * 1.0, -5.45), (-s, 0, 0), Z), box(-.36, -.3, .36, .3, .1), .07, .02)
    # ---- the hinge: a post at each end holds the long axle
    for x in (-5.0, 5.0):
        p.slab("Hardware", frame((x - .42, 0, -5.3), Y, Z), [(-1.6, 0), (1.6, 0), (.95, 3.1), (.4, 3.55), (-.4, 3.55), (-.95, 3.1)], .84, .14)
        p.slab("Primary", frame((x + (.4 if x > 0 else -.62), 0, -5.1), Y, Z), [(-1.1, 0), (1.1, 0), (.6, 2.2), (-.6, 2.2)], .22, .05)
        for y, z in ((-.65, -4.7), (.65, -4.7), (0, -3.5)): p.bolt(frame((x + (.62 if x > 0 else -.62), y, z), Y if x > 0 else -V3(Y), Z), 0, 0, 0, .2)
    for s in (1, -1):
        spun(p, "Detail", (-5.7, s * .75, -2.6), (5.7, s * .75, -2.6), [(0, .2), (.01, .3), (.99, .3), (1, .2)], 14)
        for x in (-5.75, 5.75): spun(p, "Accent", (x - .22, s * .75, -2.6), (x + .22, s * .75, -2.6), [(0, .42), (.3, .55), (.8, .55), (1, .4)], 6)
    # ---- the two jaws
    A = math.radians(39); R, H = 5.3, 8.0; tips = []
    for s, n in ((1, "jawF"), (-1, "jawB")):
        at = V3((0, s * .75, -2.6)); q = b.node(n, at); up = V3((0, s * math.sin(A), math.cos(A))); nin = V3((0, -s * math.cos(A), math.sin(A)))  # up the jaw, and towards the other jaw
        def pt(th, k=1.0, off=0.0, R=R, H=H): c, sn = math.cos(th), math.sin(th); return V3((math.copysign(abs(c) ** .8, c) * R * k, 0, 0)) + up * (abs(sn) ** .8 * H * k + .0) + nin * off
        TH = [math.pi * i / 40 for i in range(41)]
        sweep(q, "Hardware", [pt(t) for t in TH], nin, .34, .55)  # the bar itself
        spun(q, "Hardware", (-5.3, 0, 0), (5.3, 0, 0), [(0, .45), (1, .45)], 16)
        for x in (-3.4, -1.1, 1.1, 3.4): spun(q, "Secondary", (x - .35, 0, 0), (x + .35, 0, 0), [(0, .5), (.2, .66), (.8, .66), (1, .5)], 16)
        for k, (a0, a1) in enumerate(((3, 8), (9, 15), (16, 24), (25, 31), (32, 37))):  # armor plates riveted on the outside of the bar, with a brass lip
            ts = TH[a0:a1 + 1]; sweep(q, "Primary", [pt(t, 1.035, -.42) for t in ts], nin, .2, .66, .1); sweep(q, "Accent", [pt(t, 1.11, -.36) for t in ts], nin, .2, .09, .03); sweep(q, "Primary", [pt(t, .93, -.3) for t in ts[1:-1]], nin, .2, .14, .04)
            for t in (ts[1], ts[len(ts) // 2], ts[-2]): q.rivet(frame(pt(t, 1.035, -.63), up.cross(nin) if s > 0 else -up.cross(nin), up if s > 0 else up), 0, 0, 0, .17) if False else spun(q, "Detail", pt(t, 1.035, -.58), pt(t, 1.035, -.80), [(0, .2), (.6, .19), (1, .08)], 8)
        for t in (8.5, 15.5, 24.5, 31.5):  # clamps over the joints of the plates
            th = math.pi * t / 40; c0 = pt(th); e = (pt(th + .02) - pt(th - .02)).normalized(); sweep(q, "Secondary", [c0 - e * .28, c0 + e * .28], nin, .72, .86, .14); spun(q, "Gold", c0 - nin * .7, c0 - nin * .92, [(0, .3), (.7, .28), (1, .16)], 6)
        # a second bow inside, carried by short struts, so the jaw is a frame and not one wire
        TI = [math.pi * i / 30 for i in range(3, 28)]; sweep(q, "Secondary", [pt(t, .7, -.1) for t in TI], nin, .16, .24, .06)
        for t in (4, 9, 14, 16, 21, 26): th = math.pi * t / 30; spun(q, "Hardware", pt(th, .7, -.1), pt(th, .96, -.05), [(0, .24), (.15, .15), (.85, .15), (1, .24)], 8)
        # teeth: long and short in turn, staggered between the two jaws, each in a brass socket
        N = 9
        for i in range(N):
            th = math.pi * (.09 + .82 * (i + (.22 if s > 0 else -.02)) / (N - .8)); base = pt(th, .97, .2); inward = (up * H * .5 - pt(th, 1.0)).normalized(); L = (2.5 if i % 2 == 0 else 1.75) * (1.12 if 3 <= i <= 5 else 1)
            L *= .95; dr = (nin * .8 - inward * .55).normalized(); base = pt(th, 1.0, .25); mid = base + dr * L * .55 - inward * .08; tip = base + dr * L * .95 + nin * .35 + inward * .1
            spun(q, "Accent", base - dr * .12, base + dr * .42, [(0, .55), (.6, .58), (1, .44)], 8); q.horn("Ivory", [base + dr * .2, mid, tip], [.45, .3, .02], 8)
            tips.append([n] + list(tip))
        for x in (-1, 1):  # gussets at the corners of the jaw
            o = V3((x * 5.0, 0, .2)); sweep(q, "Secondary", [o, o + up * 2.4 - V3((x * .1, 0, 0))], nin, .55, lambda u: .75 * (1 - u * .6))
            for u in (.6, 1.6): spun(q, "Detail", o + up * u - nin * .4, o + up * u - nin * .85, [(0, .2), (1, .12)], 6)
    # ---- the long springs: three leaves each, rolled at the end, with a collar that squeezes both jaws
    for s in (1, -1):
        path = [(s * 5.55, 0, -.75), (s * 6.45, 0, -1.6), (s * 6.95, 0, -3.0), (s * 6.75, 0, -4.3), (s * 5.9, 0, -4.85), (s * 4.2, 0, -5.0), (s * 1.8, 0, -5.0)]
        for k, ch in enumerate(("Secondary", "Detail", "Secondary")):
            P = curve([V3(x) for x in path], 6); c = V3((s * 4.2, 0, -2.9)); P = [x + (c - x).normalized() * .27 * k for x in P]; m = len(P); sweep(p, ch, P[k:m - k * 3], Y, 1.05 - .16 * k, .11, .04)
        for i in (1, 3, 5):
            P = curve([V3(x) for x in path], 6); x = P[int(i / 6.4 * (len(P) - 1))]; c = V3((s * 4.2, 0, -2.9)); t = (P[int(i / 6.4 * (len(P) - 1)) + 1] - x).normalized(); sweep(p, "Hardware", [x + (c - x).normalized() * .3 - t * .25, x + (c - x).normalized() * .3 + t * .25], Y, 1.18, .5, .1)
            for y in (-.7, .7): o = x - (c - x).normalized() * .18; spun(p, "Gold", o + V3((0, y, 0)), o + V3((0, y, 0)) - (c - x).normalized() * .28, [(0, .2), (1, .14)], 6)
        P = curve([V3(x) for x in path], 6); c_ = V3((s * 4.2, 0, -2.9)); m_ = len(P)
        for y in (-.62, .62): sweep(p, "Accent", [x + (x - c_).normalized() * .13 + V3((0, y, 0)) for x in P[1:int(m_ * .7)]], Y, .09, .07, .02)
        sweep(p, "Primary", [x + (x - c_).normalized() * .14 for x in P[2:int(m_ * .62)]], Y, .36, .07, .02)
        for i in range(3, int(m_ * .62), 3): x = P[i]; n_ = (x - c_).normalized(); spun(p, "Detail", x + n_ * .15, x + n_ * .36, [(0, .2), (.6, .19), (1, .08)], 8)
        spun(p, "Hardware", (s * 6.65, -1.25, -4.25), (s * 6.65, 1.25, -4.25), [(0, .3), (.08, .5), (.92, .5), (1, .3)], 14)
        for y in (-1.3, 1.3): spun(p, "Accent", (s * 6.65, y - .14, -4.25), (s * 6.65, y + .14, -4.25), [(0, .3), (.5, .42), (1, .3)], 6)
        ring_ = [(s * 5.62, math.cos(TAU * i / 24) * abs(math.cos(TAU * i / 24)) ** -.3 * 2.35 if abs(math.cos(TAU * i / 24)) > 1e-3 else 0, -1.25 + math.sin(TAU * i / 24) * .95) for i in range(24)]
        p.loop("Accent", ring_, .3, 8)
        for y in (-2.45, 2.45): spun(p, "Hardware", (s * 5.62, y - .2, -1.25), (s * 5.62, y + .2, -1.25), [(0, .3), (.5, .52), (1, .3)], 10)
    # ---- the trigger pan over the pit, its post and the dog that holds the jaw
    zt(p, "Hardware", [(-5.3, .4), (-5.3, 1.3), (-4.3, .9), (-2.0, .8), (-1.8, 1.2), (-1.65, 1.0), (-1.65, .4)], 16)
    for i in range(3): zt(p, "Accent", [(-4.7 + i * .5, .9), (-4.7 + i * .5, 1.25), (-4.5 + i * .5, 1.25), (-4.5 + i * .5, .9)], 16)
    zt(p, "Secondary", [(-2.8, 3.15), (-2.8, 3.55), (-2.4, 3.8), (-1.95, 3.7), (-1.8, 3.45), (-1.95, 3.15)], 36, sq=.92)
    rim = b.node("rim", (0, 0, 0))
    zt(p, "Hardware", [(-3.4, 2.4), (-3.4, 3.1), (-2.75, 3.5), (-2.75, 2.4)], 24, sq=.92)
    for i in range(24): a = TAU * i / 24; (rim if i % 2 else p).slab("Glow" if i % 2 else "Detail", face(V3((math.cos(a) * 3.72, math.sin(a) * 3.72 * .92, -2.35)), (-math.sin(a), math.cos(a), 0), Z, (math.cos(a), math.sin(a), 0)), box(-.16, -.3, .16, .3, .06), .14, .03)
    pit = b.node("pit", (0, 0, -2.2)); zt(pit, "Glow", [(-.1, .7), (-.1, 3.25), (.05, 3.25), (.05, .7)], 40, sq=.92)
    for i in range(3): a = TAU * i / 3 + .55; sweep(p, "Hardware", [(0, 0, -4.6), (math.cos(a) * 3.4, math.sin(a) * 3.1, -2.7)], (-math.sin(a), math.cos(a), 0), .24, .2)
    for i in range(16): a = TAU * i / 16; p.bolt(frame((math.cos(a) * 3.55, math.sin(a) * 3.55 * .92, -1.86), X, Y), 0, 0, 0, .15)
    q = b.node("pan", (0, 0, -.6)); zt(q, "Hardware", [(-1.3, .2), (-1.3, .55), (-.3, .65), (-.3, .2)], 12)
    zt(q, "Secondary", [(-.35, .3), (-.35, 1.9), (-.12, 2.25), (.14, 2.2), (.14, .3)], 8); zt(q, "Accent", [(.08, 1.72), (.08, 2.08), (.34, 2.02), (.38, 1.82), (.3, 1.72)], 32); zt(q, "Primary", [(.1, .5), (.1, 1.72), (.28, 1.6), (.28, .9), (.1, .8)], 8)
    slit = b.node("eye", (0, 0, -.42)); zt(slit, "Glow", [(-.04, .02), (-.04, .9), (.22, .82), (.55, .45), (.6, .02)], 8)
    for x in (-.42, .42): sweep(q, "Hardware", [(x, -.95, .34), (x, -.5, .52), (x, .5, .52), (x, .95, .34)], X, .09, .08, .02)
    zt(q, "Gold", [(.1, .84), (.1, 1.08), (.42, 1.02), (.42, .9)], 24)
    lamp = b.node("lamp", (0, 0, -.6))
    for i in range(12): a = TAU * i / 12; lamp.slab("Glow", face(V3((math.cos(a) * 2.2, math.sin(a) * 2.2, -.12)), (-math.sin(a), math.cos(a), 0), Z, (math.cos(a), math.sin(a), 0)), box(-.3, -.12, .3, .12, .05), .1, .02)
    for i in range(8): a = TAU * (i + .5) / 8; q.bolt(frame((math.cos(a) * 1.38, math.sin(a) * 1.38, .28), X, Y), 0, 0, 0, .16)
    p.horn("Detail", [(2.0, 0, -.6), (2.9, .2, -.25), (3.3, .7, -.6), (3.4, 1.2, -2.3)], [.2, .24, .2, .12], 8); spun(p, "Gold", (2.9, -.25, -1.1), (2.9, .65, -1.1), [(0, .2), (.3, .34), (.7, .34), (1, .2)], 8); sweep(p, "Hardware", [(2.9, .2, -2.2), (2.9, .2, -.4)], Y, .16, .14)
    # ---- the chain that holds it to the mech: oval links round the foot, and a stake ring
    def link(o, t, up, L=.62, w=.34, r=.11, ch="Detail"):
        o, t, up = V3(o), V3(t).normalized(), V3(up); s = up.cross(t).normalized()
        p.loop(ch, [o + t * (math.cos(TAU * i / 10) * L) + s * (math.sin(TAU * i / 10) * w) for i in range(10)], r, 6)
    def chain(pts, step=.86):
        P = curve([V3(x) for x in pts], 12); acc = 0; k = 0
        for i in range(1, len(P) - 1):
            acc += (P[i] - P[i - 1]).length
            if acc >= step: acc = 0; t = P[i + 1] - P[i - 1]; side = V3(Z).cross(t).normalized(); link(P[i], t, side if k % 2 else V3(Z) , ch="Detail" if k % 2 else "Secondary"); k += 1
    chain([(3.0, 4.0, -6.0), (5.2, 2.2, -5.95), (5.5, -1.2, -5.95), (3.9, -4.3, -5.9), (.6, -5.9, -5.8), (-2.8, -5.2, -5.9), (-4.9, -2.8, -6.0), (-5.4, .8, -5.95), (-4.2, 3.6, -6.0)])
    p.loop("Accent", [(-3.9 + math.cos(TAU * i / 20) * .9, 4.2 + math.sin(TAU * i / 20) * .9, -5.95) for i in range(20)], .22, 8)
    for x, y in ((3.0, 4.0),): spun(p, "Hardware", (x, y, -6.4), (x, y, -5.6), [(0, .5), (.8, .5), (1, .3)], 10)
    b.shine = dict(Primary=(.4, .34), Secondary=(.8, .36), Accent=(.9, .3), Detail=(.9, .27), Gold=(.95, .25), Ivory=(.1, .42), Hardware=(.65, .45))
    b.spots["tips"] = tips


    return b
