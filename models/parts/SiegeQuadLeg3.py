"""Forge Block: a four-legged mech's leg with a wedge of a thigh, an anvil of a block over the knee, a pale sprung waist and a heavy
foot block on a needle.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import face
from parts.SiegeQuadLeg import *  # noqa: F403
from parts.SiegeQuadLeg import ANKLE, KNEE, LOOK, MESHES, PAINTS, TIP, T, YY  # noqa: F401

GRADE = "Siege"
PLAIN = 9500

W = (ANKLE - KNEE).normalized()
O = 10.0  # where the knee is along the run of the blocks
S = Path(KNEE - W * O, KNEE + W * 26.0)


def thigh(q):
    """One wedge, thin at the hip and high at the knee, in three steps, with a heavy band."""
    mount(q)
    beam(q, "Hardware", T(1.5), T(16.6), 1.3, 1.25)
    shell_(q, "Primary", T, [(2.2, 2.3, -0.9, 2.2), (7.4, 2.9, -1.3, 3.8), (14.6, 3.8, -2.0, 5.6)], 0.9)
    # three courses of slabs that climb along the roof
    for t0, t1, w0, w1, h0, h1 in ((2.7, 5.9, 2.0, 2.3, 2.45, 3.35), (6.4, 9.6, 2.4, 2.75, 3.65, 4.55), (10.1, 13.3, 2.9, 3.3, 4.75, 5.6)):
        shell_(q, "Secondary", T, [(t0, w0, h0 - 1.3, h0 + 0.35), (t1, w1, h1 - 1.3, h1 + 0.35)], 0.55, 0.3)
        m, hm, w = (t0 + t1) / 2, (h0 + h1) / 2 + 0.35, (w0 + w1) / 2
        f = frame(T(m, hm), (T(t1, h1) - T(t0, h0)).normalized(), YY)
        pane(q, "Primary", f, rect(1.5, w * 1.0, 0.35), 0.3, 0.1)
        bolts2(q, [f @ V(x, y, 0) for x in (-1.05, 1.05) for y in (-w * 0.6, w * 0.6)], out_(f), 0.45)
        rivet(q, f @ V(0, 0, 0.3), out_(f), 0.5, "Detail")
    shell_(q, "Accent", T, [(12.2, 4.25, -2.35, 5.35), (14.0, 4.4, -2.5, 5.75)], 1.0, 0.25)
    for s in (-1, 1):
        keyblock_(q, T.side(13.1, 1.5, 4.25, s), 0.75, 1.3, 0.45, "Primary", "Detail")
        for t, h, w, wide, high in ((5.0, 0.9, 2.55, 2.8, 2.2), (9.3, 1.3, 3.1, 3.8, 3.6)):
            f = T.side(t, h, w, s)
            pane(q, "Secondary", f, rect(wide, high, 0.55), 0.45, 0.14, -0.1)
            bolts2(q, [f @ V(x, y, 0.35) for x, y in ((-wide * 0.3, -high * 0.25), (wide * 0.3, high * 0.25))], YY * s, 0.5)
        keyblock_(q, T.side(9.3, 1.3, 3.45, s), 0.7, 0.8, 0.35)
    # the underside: ribs, two shock absorbers and belly slabs
    for t in (2.8, 13.4):
        beam(q, "Primary", T(t, -0.8), T(t, -3.6), 2.6, 0.75)
    for s in (-1, 1):
        absorber_(q, T(2.8, -3.4, s * 2.0), T(13.4, -3.4, s * 2.0), 0.95, "Accent", "Primary")
    for t, h in ((6.0, -1.15), (10.2, -1.6)):
        f = T.under(t, h)
        pane(q, "Secondary", f, rect(3.2, 2.8, 0.6), 0.4, 0.12)
        bolts2(q, [f @ V(x, 0, 0.4) for x in (-0.9, 0.9)], out_(f), 0.45)


def shin(q):
    disc(q, KNEE, 4.4, 3.1)
    # ---- the anvil block: a dark body, an oxblood slab on each flank, a thick band
    shell_(q, "Primary", S, [(O - 9.6, 5.2, 1.0, 8.4), (O - 7.6, 5.8, 0.4, 9.0), (O + 0.4, 5.8, 0.2, 9.0), (O + 3.4, 4.8, 0.4, 7.9)], 1.4)
    shell_(q, "Accent", S, [(O - 4.4, 6.4, -0.1, 9.45), (O - 2.0, 6.4, -0.1, 9.45)], 1.6, 0.3)
    shell_(q, "Secondary", S, [(O - 10.1, 4.3, 2.0, 7.6), (O - 9.3, 4.6, 1.8, 7.8)], 1.1, 0.25)
    for s in (-1, 1):
        keyblock_(q, S.side(O - 3.2, 4.6, 6.3, s), 0.95, 1.7, 0.5, "Primary", "Detail")
        for t, wide in ((O - 6.9, 4.4), (O + 0.3, 3.9)):
            f = S.side(t, 4.6, 5.8, s)
            pane(q, "Accent", f, step_(wide, 6.0, 0.9), 0.45, 0.15, -0.1)
            pane(q, "Secondary", f, rect(wide - 1.7, 3.0, 0.5), 0.35, 0.1, 0.35)
            bolts2(q, [f @ V(x, y, 0.35) for x in (-wide / 2 + 0.7, wide / 2 - 0.7) for y in (-2.2, 2.2)], YY * s, 0.5, "Detail")
            rivet(q, f @ V(0, 0, 0.7), YY * s, 0.6)
    # its top end: a stepped hatch with a keyed bar
    f = face(S(O - 10.1, 4.8), YY, S.n(0.0), -S.u(0.0))
    pane(q, "Primary", f, rect(6.6, 4.4, 1.0), 0.4, 0.14, -0.05)
    keyblock_(q, f @ Matrix.Translation((0, 0, 0.35)), 1.5, 1.2, 0.4)
    bolts2(q, [f @ V(x, y, 0.35) for x in (-2.4, 2.4) for y in (-1.3, 1.3)], out_(f), 0.55)
    # its outer face: two stepped hatches
    for t, wide in ((O - 6.9, 4.4), (O + 0.4, 3.6)):
        f = S.top(t, 9.0)
        pane(q, "Secondary", f, step_(wide, 8.4, 1.0), 0.55, 0.18, -0.1)
        pane(q, "Primary", f, rect(wide * 0.55, 4.6, 0.55), 0.35, 0.12, 0.45)
        bolts2(q, [f @ V(x, y, 0.45) for x in (-wide * 0.3, wide * 0.3) for y in (-3.3, 3.3)], out_(f), 0.55)
        bolts2(q, [f @ V(0, y, 0.8) for y in (-1.3, 1.3)], out_(f), 0.45, "Detail")
    f = S.under(O - 7.0, 0.55)
    pane(q, "Secondary", f, rect(8.4, 4.0, 0.9), 0.45, 0.14)
    bolts2(q, [f @ V(x, y, 0.45) for x in (-3.0, 3.0) for y in (-1.0, 1.0)], out_(f), 0.5)
    for x in (-1.0, 1.0):
        pane(q, "Hardware", f, rect(0.6, 2.6, 0.15, x), 0.3, 0.08, 0.4)
    # ---- the pale waist: a slim core with two shock absorbers on each flank and collars
    shell_(q, "Detail", S, [(O + 2.6, 3.4, 0.7, 6.8), (O + 8.6, 2.4, 0.9, 5.4), (O + 14.6, 3.6, 0.3, 6.6)], 0.9, 0.3)
    for t, w, hi in ((O + 5.6, 3.3, 6.45), (O + 11.6, 3.4, 6.35)):
        shell_(q, "Primary", S, [(t - 0.55, w, 0.4, hi), (t + 0.55, w, 0.4, hi)], 1.0, 0.2)
        f = S.top(t, hi)
        bolts2(q, [f @ V(0, y, 0) for y in (-1.5, 1.5)], out_(f), 0.45)
    # flat plates that lie on the flanks of the waist: (t, half width there, how fast it widens, length)
    for s in (-1, 1):
        for t, w, grow, long in ((O + 8.6, 2.55, 0.0, 2.2), (O + 13.15, 3.31, 0.2, 1.8)):
            at = S(t, 3.1, s * w)
            run = (S(t + 1, 3.1, s * (w + grow)) - at).normalized()
            f = frame(at, -run * s, S.n(t))
            pane(q, "Primary", f, rect(long, 1.9, 0.35), 0.42, 0.12)
            bolts2(q, [f @ V(x * long * 0.24, 0, 0.42) for x in (-1, 1)], out_(f), 0.42)
    f = S.top(O + 8.6, 5.4)
    pane(q, "Secondary", f, rect(2.2, 3.0, 0.5), 0.4, 0.12)
    bolts2(q, [f @ V(0, y, 0.4) for y in (-0.8, 0.8)], out_(f), 0.45)
    for s in (-1, 1):
        absorber_(q, S(O + 2.6, 3.4, s * 4.4), S(O + 14.8, 3.4, s * 4.4), 0.9, "Accent", "Secondary")
        for t in (O + 2.8, O + 14.6):
            beam(q, "Primary", S(t, 3.4, s * 1.8), S(t, 3.4, s * 4.6), 0.8, 0.8, S.u(t))
    # ---- the foot block
    shell_(q, "Primary", S, [(O + 14.2, 4.6, -1.0, 6.6), (O + 16.4, 5.3, -1.6, 7.2), (O + 22.8, 5.0, -1.8, 6.4)], 1.3)
    shell_(q, "Secondary", S, [(O + 22.2, 3.9, -2.2, 4.8), (O + 23.8, 3.3, -1.9, 4.0)], 1.0, 0.25)
    shell_(q, "Accent", S, [(O + 15.0, 5.6, -1.7, 7.45), (O + 16.6, 5.75, -1.9, 7.65)], 1.5, 0.25)
    f = S.top(O + 19.9, 6.8)
    f = frame(S(O + 19.9, 6.8), (S(O + 22.8, 6.4) - S(O + 16.4, 7.2)).normalized(), YY)
    pane(q, "Secondary", f, step_(4.6, 7.4, 1.0), 0.55, 0.18, -0.15)
    pane(q, "Accent", f, rect(2.6, 4.4, 0.6), 0.35, 0.12, 0.4)
    bolts2(q, [f @ V(x, y, 0.4) for x in (-1.6, 1.6) for y in (-2.9, 2.9)], out_(f), 0.55)
    bolts2(q, [f @ V(0, y, 0.75) for y in (-1.2, 1.2)], out_(f), 0.45, "Detail")
    for s in (-1, 1):
        f = S.side(O + 19.7, 2.4, 5.15, s)
        pane(q, "Secondary", f, step_(5.0, 6.2, 1.0), 0.5, 0.16, -0.1)
        pane(q, "Accent", f, rect(2.6, 2.8, 0.5), 0.35, 0.1, 0.4)
        bolts2(q, [f @ V(x, y, 0.4) for x in (-1.6, 1.6) for y in (-2.2, 2.2)], YY * s, 0.48, "Detail")
        rivet(q, f @ V(0, 0, 0.75), YY * s, 0.6, "Detail")
    for t, h in ((O + 16.6, -1.65), (O + 20.6, -1.75)):
        f = S.under(t, h)
        pane(q, "Secondary", f, rect(7.6, 2.8, 0.7), 0.45, 0.14)
        bolts2(q, [f @ V(x, 0, 0.45) for x in (-2.6, 0, 2.6)], out_(f), 0.5)
    # ---- the bone on the inside of the bend
    bone_ = Path(KNEE, ANKLE)
    beam(q, "Hardware", KNEE, bone_(23.5), 1.3, 1.1)
    for t in (5.5, 10.5, 15.5):
        collar(q, bone_(t), bone_.u(t), 1.95, "Secondary" if t != 10.5 else "Accent", 1.1, 10)
    for t in (7.5, 19.0):
        beam(q, "Primary", bone_(t, -0.2), S(O + t, 1.4), 0.9, 0.9)
        beam(q, "Primary", bone_(t, -0.3, -3.0), bone_(t, -0.3, 3.0), 0.7, 0.7, bone_.u(t))
    for s in (-1, 1):
        absorber_(q, bone_(7.5, -0.4, s * 2.8), bone_(19.0, -0.4, s * 2.8), 0.75, "Accent", "Primary")
    hose(q, [KNEE + V(1.0, 3.8, -2.0), bone_(8, -2.6, 2.0), bone_(15, -2.2, 3.4), bone_(21.5, -0.6, 3.6)], 0.42)


def foot(q):
    """The ankle drum and a long needle with stepped collars, under an iron guard."""
    disc(q, ANKLE, 3.0, 2.45, "Secondary", 4, 12)
    ax = Path(ANKLE, TIP)
    L = ax.length
    spun(q, "Hardware", ax(0.6), ax(L), [(0, 2.2), (0.4, 2.1), (0.62, 1.4), (1, 0.08)], 10)
    for t, r, ch in ((2.6, 2.8, "Accent"), (4.4, 2.45, "Detail"), (5.9, 1.9, "Secondary")):
        collar(q, ax(t), ax.u(0), r, ch, 0.7, 10)
    shell_(q, "Primary", ax, [(0.8, 2.0, 1.0, 2.9), (2.4, 2.2, 1.4, 3.5), (4.6, 0.9, 0.9, 2.2)], 0.5, 0.3)
    f = ax.top(2.3, 3.4)
    pane(q, "Accent", f, rect(2.0, 2.8, 0.5), 0.4, 0.12)
    bolts2(q, [f @ V(0, y, 0.4) for y in (-0.7, 0.7)], out_(f), 0.45, "Detail")
    for s in (-1, 1):
        f = ax.side(2.6, 0.5, 2.25, s)
        pane(q, "Secondary", f, rect(2.4, 2.0, 0.5), 0.45, 0.14, -0.1)
        rivet(q, f @ V(0, 0, 0.35), YY * s, 0.55)


def build():
    b = Remake("SiegeQuadLeg3", (40, 18, 43), PAINTS, MESHES)
    b.main.bevel = 0
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + name, soft=0))
    return b
