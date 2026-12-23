"""Colossus drone, "Thunderbird". (Thunderhead set): a storm core in a glass ball, wings of lightning. y forward"""

from kit.specials import *  # noqa: F403

GRADE = "Colossus"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.9, -2.95)
PAINTS = dict(
    Primary="#1f4a94", Secondary="#5585c8", Accent="#d07a36", Hardware="#14161b", Detail="#b4bcc6", Ivory="#e8edf2", Copper="#d98a44"
)
MESHES = meshes({"Primary.HaloA": [("wingR", None)], "Primary.HaloB": [("wingL", None)]})


def storm(co, _no):
    """The storm in the glass ball: deep blue clouds with pale threads of lightning."""
    near = noise.noise_vector(co * 0.9)
    cloud = 0.5 + 0.5 * noise.noise(co * 1.4 + near * 1.6)
    thread = max(0, 1 - abs(noise.noise(co * 2.1 + near)) / 0.16)
    k = min(1, max(0, (cloud - 0.35) / 0.35))
    return (min(1, 0.08 + 0.3 * k + thread), min(1, 0.18 + 0.45 * k + thread), min(1, 0.45 + 0.45 * k + thread))


SHADES = {"Glow": storm}
GLOW = "#5684ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("ColossusDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector
    p.bevel = 0.03
    Yv = V_((0, 1, 0))
    Zv = V_((0, 0, 1))
    BALL = V_((0, 2.15, -0.15))
    RB = 1.9

    def stack(q, a, b_, r0, r1, n, ch="Ivory", core="Hardware"):
        """A ceramic insulator: sheds on a rod."""
        a, b_ = V_(a), V_(b_)
        spun(q, core, a, b_, [(0, r1 * 0.55), (1, r1 * 0.55)], 10)
        for i in range(n):
            u0 = a.lerp(b_, (i + 0.12) / n)
            u1 = a.lerp(b_, (i + 0.72) / n)
            r = r0 + (r1 - r0) * i / max(1, n - 1)
            spun(q, ch, u0, u1, [(0, r * 0.62), (0.25, r), (0.55, r * 0.96), (1, r * 0.5)], 16)

    def plate(q, ch, pts, lift=0.16, gap=0.05, up=None, screws=True):
        P_ = [V_(x) for x in pts]
        c = sum(P_, V_()) / len(P_)
        n = (P_[2] - P_[0]).cross(P_[-1] - P_[1]).normalized()
        if up is not None and n.dot(V_(up)) < 0:
            n = -n
            P_ = P_[::-1]

        def pull(d, h):
            return [tuple(x + (c - x).normalized() * d + n * h) for x in P_]

        q.loft(ch, F, [pull(gap, -0.08), pull(gap, lift * 0.55), pull(gap + lift * 0.8, lift)])
        if screws:
            for x in P_:
                s = x + (c - x) * min(0.45, 0.42 / max(0.01, (c - x).length)) + n * lift
                spun(q, "Detail", s, s + n * 0.09, [(0, 0.11), (1, 0.08)], 6)

    # ---------- the spine: a dark eight sided drum with the armor on it
    def octo(y, rx, rz, z=0.0):
        return [V_((math.cos(TAU * (i + 0.5) / 8) * rx, y, z + math.sin(TAU * (i + 0.5) / 8) * rz)) for i in range(8)]

    STA = [(-4.3, 0.8, 0.75), (-3.3, 1.5, 1.35), (-1.7, 1.95, 1.7), (-0.2, 1.85, 1.65), (0.55, 1.45, 1.35)]
    R = [octo(y, rx, rz) for y, rx, rz in STA]
    p.loft("Hardware", F, [[tuple(v) for v in r] for r in R])
    # storm blue armor on each face, long plates with gaps
    for k in range(4):
        for i in range(8):
            j = (i + 1) % 8
            A, B = R[k], R[k + 1]
            quad = [A[i], A[j], B[j], B[i]]
            c = sum(quad, V_()) / 4
            out = c - V_((0, c.y, 0))
            ch = "Primary" if i % 2 == 1 else "Secondary" if k % 2 == 0 else "Primary"
            if k in (1, 2) and i in (0, 3):  # side vents between plates
                p.vent(face(c + out.normalized() * 0.02, (B[i] - A[i]).normalized(), (A[j] - A[i]).normalized(), out), 0.9, 1.0, 4)
                continue
            plate(p, ch, quad, 0.2, 0.09, out)
    for k in (1, 2, 3):  # copper hoops in the seams
        y, rx, rz = STA[k]
        p.loop("Accent", [V_((math.cos(TAU * i / 32) * (rx + 0.12), y, math.sin(TAU * i / 32) * (rz + 0.12))) for i in range(32)], 0.12, 7)
    # ---------- the chest: a collar, the glass ball in a copper cage, held by four armored claws
    spun(p, "Hardware", yv(0.4), yv(1.0), [(0, 1.55), (0.5, 1.75), (1, 1.5)], 16)

    def ringy(q, ch, y, r, th, z=BALL.z, n=44):
        q.loop(ch, [V_((math.cos(TAU * i / n) * r, y, z + math.sin(TAU * i / n) * r)) for i in range(n)], th, 8)

    ringy(p, "Accent", 0.75, 1.72, 0.24)
    boltring(p, V_((0, 0.98, BALL.z)), X, Z, 1.55, 12, 0.12, 0, "Detail")

    def onball(lat, az, o=0.0):
        return BALL + V_((math.cos(lat) * math.cos(az), math.sin(lat), math.cos(lat) * math.sin(az))) * (RB + o)

    for k in range(4):
        az = TAU * k / 4 + math.pi / 4
        pts = [onball(l, az, 0.28) for l in (-1.0, -0.45, 0.1, 0.62, 0.98)]
        e = V_((math.cos(az), 0, math.sin(az)))
        t = V_((-e.z, 0, e.x))
        p.bent("Primary", [V_((e.x * 1.55, 0.3, BALL.z + e.z * 1.55))] + pts, [0.95, 1.05, 1.0, 0.82, 0.6, 0.22], 0.26, t, 0.07)
        p.bent("Secondary", [x + (x - BALL).normalized() * 0.16 for x in pts[:4]], [0.45, 0.45, 0.34, 0.1], 0.14, t, 0.04)
        for x in pts[1:4]:
            n = (x - BALL).normalized()
            spun(p, "Accent", x + n * 0.14, x + n * 0.34, [(0, 0.17), (1, 0.11)], 8)
        spun(p, "Detail", onball(0.98, az, 0.28), onball(1.2, az, 0.1), [(0, 0.14), (1, 0.05)], 8)
    # equator wire and the front lens ring
    p.loop("Accent", [onball(0.12, TAU * i / 48, 0.07) for i in range(48)], 0.065, 6)
    ringy(p, "Accent", BALL.y + RB * 0.94, RB * 0.36, 0.11)
    spun(p, "Detail", (0, BALL.y + RB - 0.1, BALL.z), (0, BALL.y + RB + 0.12, BALL.z), ring(0.12, 0.34, 0.22, 0.05), 12)
    cl = b.node("cloud", tuple(BALL), None, 0)
    cl.ball("Glow", (0, 0, 0), 1.45, 40)
    # electrodes inside the ball, front and back
    for s in (1, -1):
        spun(
            p, "Copper", BALL + V_((0, s * (RB - 0.05), 0)), BALL + V_((0, s * 0.9, 0)), [(0, 0.2), (0.7, 0.1), (0.75, 0.24), (1, 0.06)], 10
        )
    # ---------- the copper coil column on its back, with the toroid head
    CX = V_((0, -1.55, 0))
    Z_at = lambda z: CX + V_((0, 0, z))
    spun(p, "Primary", Z_at(1.4), Z_at(2.15), [(0, 1.25), (0.7, 1.1), (1, 0.9)], 8)
    spun(p, "Accent", Z_at(2.05), Z_at(2.3), ring(0.4, 1.02, 0.25, 0.05), 24)
    boltring(p, Z_at(2.32), X, Y, 0.86, 10, 0.1, 0, "Detail")
    stack(p, Z_at(2.3), Z_at(2.85), 0.82, 0.76, 2)
    spun(p, "Hardware", Z_at(2.8), Z_at(4.55), [(0, 0.52), (1, 0.46)], 18)
    coil(p, "Copper", Z_at(2.9), Z_at(4.3), 0.62, 11, 0.075, 5, 16)
    for i in range(4):
        e = V_((math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0))
        pipe(p, "Ivory", [Z_at(2.8) + e * 0.74, Z_at(4.45) + e * 0.66], 0.08, 6, 1)
    spun(p, "Accent", Z_at(4.35), Z_at(4.6), ring(0.3, 0.85, 0.25, 0.05), 24)
    p.loop("Detail", [Z_at(4.95) + V_((math.cos(TAU * i / 40) * 1.12, math.sin(TAU * i / 40) * 1.12, 0)) for i in range(40)], 0.4, 14)
    p.loop("Accent", [Z_at(4.95) + V_((math.cos(TAU * i / 40) * 1.53, math.sin(TAU * i / 40) * 1.53, 0)) for i in range(40)], 0.07, 6)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e = V_((math.cos(a), math.sin(a), 0))
        p.bent("Hardware", [Z_at(4.65), Z_at(4.95) + e * 0.85], [0.24, 0.24], 0.12, V_((-e.y, e.x, 0)), 0.02)
    spun(p, "Accent", Z_at(4.55), Z_at(5.35), [(0, 0.5), (0.6, 0.52), (1, 0.3)], 14)
    spun(p, "Detail", Z_at(5.3), Z_at(6.0), [(0, 0.2), (0.3, 0.14), (1, 0.02)], 8)
    # two small stays from the column to the back
    for s in (1, -1):
        pipe(p, "Copper", [Z_at(4.45) + V_((s * 0.7, 0, 0)), V_((s * 1.35, -2.4, 2.9)), V_((s * 1.3, -3.0, 1.35))], 0.09, 6, 4)
        stack(p, (s * 1.3, -3.0, 1.2), (s * 1.34, -2.6, 2.4), 0.26, 0.22, 3)
    # ---------- shoulders: pauldrons, insulators and copper electrodes
    for s in (1, -1):

        def sh(ch, pts, sizes, a=0, b_=1, sec=SECTION):
            shell(p, ch, pts, sizes, (s * 0.75, 0, 0.66), a, b_, (0, 1, 0), sec)

        pts = [(s * 1.75, -2.6, 0.75), (s * 2.25, -0.95, 1.15), (s * 1.8, 0.7, 0.9)]
        sh("Primary", pts, [(0.35, 0.25), (1.25, 0.75), (0.55, 0.35)], 0, 0.46, KEEL)
        sh("Primary", pts, [(0.35, 0.25), (1.25, 0.75), (0.55, 0.35)], 0.5, 1, KEEL)
        pipe(p, "Accent", [(s * 2.95, -2.0, 1.55), (s * 3.05, -0.95, 1.85), (s * 2.6, 0.2, 1.55)], 0.11, 7, 4)
        spun(p, "Hardware", (s * 1.7, -0.6, 0.85), (s * 2.55, -0.55, 0.95), [(0, 0.85), (1, 0.72)], 12)
        spun(p, "Accent", (s * 2.45, -0.55, 0.95), (s * 2.7, -0.55, 0.97), ring(0.3, 0.78, 0.25, 0.05), 20)
        stack(p, (s * 2.65, -0.55, 0.97), (s * 3.55, -0.55, 1.08), 0.72, 0.56, 4)
        spun(p, "Accent", (s * 3.5, -0.55, 1.08), (s * 3.85, -0.55, 1.12), [(0, 0.5), (1, 0.42)], 14)
        p.ball("Copper", (s * 4.0, -0.55, 1.14), 0.46, 16)
        p.loop(
            "Detail",
            [V_((s * 4.0, -0.55 + math.cos(TAU * i / 24) * 0.72, 1.14 + math.sin(TAU * i / 24) * 0.72)) for i in range(24)],
            0.09,
            6,
        )
        # a fat cable from the shoulder to the chest
        pipe(p, "Hardware", [(s * 2.6, -0.5, 0.4), (s * 2.55, 0.6, -0.5), (s * 1.75, 0.9, -1.2), (s * 1.1, 0.6, -1.35)], 0.22, 8, 5)
        for u in ((s * 2.55, 0.6, -0.5), (s * 1.75, 0.9, -1.2)):
            spun(
                p,
                "Accent",
                V_(u) - V_((s * -0.1, -0.05, 0.15)),
                V_(u) + V_((s * -0.1, -0.05, -0.15)) * -1 if False else V_(u) + V_((s * -0.1, 0.05, -0.14)),
                ring(0.1, 0.3, 0.25, 0.04),
                10,
            )
        # ---- the wing electrodes: a jointed spar with five steel feather rods, one piece that beats
        q = b.node("wing" + ("R" if s > 0 else "L"), (s * 4.0, -0.55, 1.14), None, 0.02)
        O = V_((s * 4.0, -0.55, 1.14))
        W = lambda x, y, z: V_((x * s, y, z)) - O
        spar = [W(4.0, -0.55, 1.14), W(4.6, -0.9, 2.9), W(5.45, -1.2, 3.65), W(5.95, -1.55, 3.6)]
        q.horn("Hardware", spar, [0.3, 0.25, 0.18, 0.12], 8)
        pipe(q, "Accent", [x + V_((0, 0.22, 0.1)) for x in spar], 0.07, 5, 4)
        for x, r in ((spar[0], 0.5), (spar[1], 0.42), (spar[2], 0.32)):
            spun(q, "Accent", x + V_((0, -0.3, 0)), x + V_((0, 0.3, 0)), [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 12)
            spun(q, "Detail", x + V_((0, 0.28, 0)), x + V_((0, 0.42, 0)), [(0, r * 0.4), (1, r * 0.3)], 6)
        tips = []
        BASE = [(4.15, -0.7, 1.55), (4.42, -0.82, 2.35), (4.85, -0.98, 3.1), (5.35, -1.17, 3.55), (5.82, -1.45, 3.65)]
        TIP = [(4.6, -2.3, -2.6), (5.5, -2.5, -1.7), (5.92, -2.55, -0.4), (5.95, -2.5, 1.0), (5.96, -2.7, 2.3)]
        for i, (a_, t_) in enumerate(zip(BASE, TIP)):
            a_, t_ = W(*a_), W(*t_)
            d = t_ - a_
            u = d.normalized()
            stack(q, a_, a_ + u * 0.65, 0.25, 0.2, 3)
            side = u.cross(V_((0, 1, 0))).normalized()
            q.bent(
                "Detail", [a_ + u * 0.6, a_ + d * 0.45, a_ + d * 0.78, t_ - u * 0.25], [0.42, 0.78 - 0.03 * i, 0.56, 0.18], 0.14, side, 0.04
            )
            q.bent(
                "Primary" if i % 2 == 0 else "Secondary", [a_ + u * 0.75, a_ + d * 0.42, a_ + d * 0.66], [0.2, 0.42, 0.16], 0.22, side, 0.03
            )
            for k in (0.3, 0.52, 0.74):
                spun(q, "Copper", a_ + d * k - u * 0.06, a_ + d * k + u * 0.06, [(0, 0.17), (1, 0.17)], 8)
            q.ball("Copper", tuple(t_), 0.17, 8)
            tips.append(list(t_ + O))
        b.spots["tips" + ("R" if s > 0 else "L")] = tips
        b.spots["spar" + ("R" if s > 0 else "L")] = [list(x + O) for x in spar]
    # ---------- the tail: three armored blades with copper rails, a spark gap between them
    for k, (x, z, L) in enumerate(((0, 0.55, 1.0), (1.35, -0.1, 0.86), (-1.35, -0.1, 0.86))):
        pts = [(x * 0.6, -3.5, z * 0.6), (x, -4.8, z), (x * 1.4, -3.5 - 2.5 * L, z * 1.5 + 0.2)]
        shell(p, "Primary" if k == 0 else "Secondary", pts, [(0.6, 0.4), (0.55, 0.35), (0.06, 0.08)], (0, 0, 1), 0, 0.5, (1, 0, 0), KEEL)
        shell(p, "Primary" if k == 0 else "Secondary", pts, [(0.6, 0.4), (0.55, 0.35), (0.06, 0.08)], (0, 0, 1), 0.54, 1, (1, 0, 0), KEEL)
        pipe(p, "Copper", [V_(pts[0]) + V_((0, 0, -0.3)), V_(pts[1]) + V_((0, 0, -0.35)), V_(pts[2]) + V_((0, 0, -0.1))], 0.11, 7, 5)
        p.ball("Copper", tuple(V_(pts[2]) + V_((0, 0.05, -0.08))), 0.17, 8)
    spun(p, "Hardware", yv(-4.2), yv(-4.75), [(0, 0.8), (0.4, 0.95), (1, 0.55)], 8)
    spun(p, "Accent", yv(-4.7), yv(-4.95), ring(0.15, 0.6, 0.25, 0.05), 16)
    # capacitor jars under the belly
    for s in (1, -1):
        spun(p, "Ivory", (s * 1.15, -3.3, -1.55), (s * 1.15, -1.3, -1.55), [(0, 0.3), (0.08, 0.55), (0.92, 0.55), (1, 0.3)], 14)
        for y in (-3.0, -2.3, -1.6):
            spun(p, "Accent", (s * 1.15, y - 0.09, -1.55), (s * 1.15, y + 0.09, -1.55), ring(0.5, 0.64, 0.18, 0.03), 16)
        pipe(p, "Copper", [(s * 1.15, -1.3, -1.55), (s * 1.2, -0.5, -2.0), (s * 0.75, 0.1, -2.5)], 0.12, 7, 4)
    # ---------- the twin gun, slung below on a yoke
    p.slab("Hardware", face((0, -1.3, -2.0), Y, Z, X), box(-0.9, -0.55, 1.2, 0.5, 0.2), 0.5, 0.08)
    spun(p, "Primary", (0, -1.9, -2.95), (0, 1.3, -2.95), [(0, 0.55), (0.1, 0.95), (0.8, 0.95), (1, 0.7)], 8)
    for y in (-1.4, 0.75):
        spun(p, "Accent", (0, y, -2.95), (0, y + 0.3, -2.95), ring(0.8, 1.05, 0.3, 0.06), 20)
    p.slab("Secondary", face((0, -0.2, -3.85), X, Y, -Zv), box(-0.55, -0.9, 0.55, 0.8, 0.2), 0.16, 0.05)
    for s in (1, -1):
        x, z = s * 0.72, -2.95
        spun(p, "Hardware", (x, 0.2, z), (x, 2.2, z), [(0, 0.38), (0.85, 0.38), (1, 0.3)], 12)
        spun(p, "Detail", (x, 2.2, z), (x, 4.9, z), [(0, 0.19), (1, 0.19)], 12)
        coil(p, "Copper", (x, 2.35, z), (x, 4.2, z), 0.3, 9, 0.07, 5, 12)
        stack(p, (x, 4.25, z), (x, 4.85, z), 0.36, 0.34, 2)
        spun(p, "Accent", (x, 4.85, z), (x, 5.25, z), [(0, 0.28), (0.3, 0.36), (1, 0.3)], 12)
        for dz in (0.22, -0.22):
            p.bent(
                "Detail", [(x, 5.2, z + dz), (x, 5.65, z + dz * 1.25), (x, 5.98, z + dz * 0.55)], [0.2, 0.16, 0.06], 0.11, (1, 0, 0), 0.02
            )
        p.bolt(face((s * 1.0, -0.5, -2.95), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 0, 0, -0.05, 0.2)
    b.spots["ball"] = list(BALL)
    b.spots["RB"] = RB
    b.shine = dict(
        Primary=(0.55, 0.34),
        Secondary=(0.55, 0.34),
        Accent=(0.95, 0.28),
        Copper=(0.95, 0.26),
        Hardware=(0.75, 0.4),
        Detail=(0.92, 0.26),
        Ivory=(0.05, 0.3),
    )
    chips(p, 24, 5, "Primary", 0.7)
    return b
