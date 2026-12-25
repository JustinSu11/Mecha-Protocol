"""Portcullis: a four-legged mech's leg whose shin is five long iron bars behind four heavy crossbeams, like the gate of a keep, under a
broad roof slab of a thigh, on a split point.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import face
from parts.SiegeQuadLeg import *  # noqa: F403
from parts.SiegeQuadLeg import ANKLE, KNEE, LOOK, MESHES, PAINTS, TIP, T, YY  # noqa: F401

GRADE = "Siege"
PLAIN = 9500

W = (ANKLE - KNEE).normalized()
S = Path(KNEE - W * 10.5, KNEE + W * 24.0)
O = 10.5  # where the knee is along the run of the gate


def thigh(q):
    """A broad roof of two stepped slabs over the bone, buttress ribs on it, two shock absorbers under it."""
    mount(q)
    beam(q, "Hardware", T(1.5), T(16.6), 1.3, 1.25)
    shell_(q, "Primary", T, [(2.0, 3.5, 0.2, 2.6), (8.0, 4.7, 1.0, 3.6), (14.9, 4.4, 0.4, 3.2)], 0.8)
    shell_(q, "Secondary", T, [(2.6, 2.6, -1.4, 0.9), (8.0, 3.2, -1.7, 1.6), (13.9, 2.8, -1.5, 1.1)], 0.7, 0.3)
    # the second layer on the roof, in two courses with a keyed oxblood band between them
    for t0, t1, h0, h1 in ((2.9, 6.6, 2.95, 3.65), (9.4, 14.2, 3.85, 3.55)):
        shell_(q, "Secondary", T, [(t0, 3.1, h0 - 0.9, h0 + 0.3), (t1, 3.4, h1 - 0.9, h1 + 0.3)], 0.6, 0.3)
        m = (t0 + t1) / 2
        hm = (h0 + h1) / 2 + 0.3
        f = T.top(m, hm)
        pane(q, "Primary", f, rect(2.3, 3.0, 0.5), 0.35, 0.12)
        bolts2(q, [f @ V(0, y, 0.35) for y in (-0.8, 0.8)], out_(f), 0.5)
        bolts2(q, [T(t, hm, s * 2.35) for t in (t0 + 0.8, t1 - 0.8) for s in (-1, 1)], T.n(m), 0.45)
    shell_(q, "Accent", T, [(7.0, 4.95, 0.7, 4.25), (8.9, 4.95, 0.7, 4.25)], 0.9, 0.25)
    for s in (-1, 1):
        keyblock_(q, T.side(8.0, 2.4, 4.9, s), 0.85, 1.25, 0.45, "Primary", "Detail")
        for t, h in ((4.3, 1.45), (11.8, 1.9)):
            f = T.side(t, h, 3.75 if t < 7 else 4.55, s)
            pane(q, "Secondary", f, rect(3.4, 1.9, 0.45), 0.4, 0.12, -0.1)
            bolts2(q, [f @ V(x, 0, 0.3) for x in (-0.9, 0.9)], YY * s, 0.45)
        f = T.side(10.4, -0.2, 3.05, s)
        keyblock_(q, f, 0.8, 0.95, 0.4)
        f = T.side(5.0, -0.3, 2.85, s)
        keyblock_(q, f, 0.8, 0.95, 0.4)
    # the underside
    for t in (2.8, 13.6):
        beam(q, "Primary", T(t, -0.8), T(t, -3.6), 2.6, 0.75)
    for s in (-1, 1):
        absorber_(q, T(2.8, -3.5, s * 2.0), T(13.6, -3.5, s * 2.0), 0.95)
    for t in (6.2, 10.4):
        f = T.under(t, -1.55)
        pane(q, "Primary", f, rect(2.8, 2.6, 0.6), 0.4, 0.12)
        bolts2(q, [f @ V(x, 0, 0.4) for x in (-0.8, 0.8)], out_(f), 0.45)


def shin(q):
    disc(q, KNEE, 4.3, 3.1)
    beam(q, "Hardware", S(O - 1.0), S(O + 21.5), 1.5, 1.2)
    # ---- the five bars: four end in spikes below the third beam, the middle one runs on to the ankle
    for y in (-5.0, -2.5, 0.0, 2.5, 5.0):
        end = O + (17.2 if y else 18.0)
        spun(q, "Secondary", S(O - 6.5, 3.0, y), S(end, 2.6, y), [(0, 1.0), (1, 1.0)], 8)
        for t in (-1.6, 7.2):
            collar(q, S(O + t, 3.0 - t * 0.016, y), S.u(O), 1.25, "Hardware" if t != 7.2 else "Detail", 0.8, 8)
        if y:
            collar(q, S(end - 0.1, 2.6, y), S.u(O), 1.35, "Accent", 0.6, 8)
            spun(q, "Detail", S(end, 2.6, y), S(end + 3.2 - abs(y) * 0.2, 2.6, y), [(0, 1.15), (0.25, 1.15), (1, 0.08)], 8)
    # ---- the head beam, the two cross beams (one oxblood) and the foot beam
    shell_(q, "Primary", S, [(O - 9.8, 6.0, 0.8, 6.1), (O - 8.2, 6.6, 0.6, 6.4), (O - 4.6, 6.6, 0.6, 6.4)], 1.2, 0.4)
    f = S.top(O - 7.1, 6.4)
    pane(q, "Secondary", f, step_(4.2, 9.6, 0.9), 0.5, 0.16)
    keyblock_(q, f @ Matrix.Translation((0, 0, 0.5)), 1.2, 1.45, 0.45)
    bolts2(q, [f @ V(x, y, 0.5) for x in (-1.2, 1.2) for y in (-3.6, 3.6)], out_(f), 0.55)
    f = S.under(O - 7.0, 0.62)
    pane(q, "Secondary", f, rect(9.8, 3.6, 0.8), 0.45, 0.14)
    bolts2(q, [f @ V(x, 0, 0.45) for x in (-3.4, -1.1, 1.1, 3.4)], out_(f), 0.5)
    for t, ch, plate in ((O + 2.15, "Primary", "Secondary"), (O + 9.6, "Accent", "Primary")):
        shell_(q, ch, S, [(t, 6.3, 0.7, 4.9), (t + 2.8, 6.3, 0.7, 4.9)], 0.9, 0.3)
        f = S.top(t + 1.4, 4.9)
        for y in (-3.75, 0.0, 3.75):
            pane(q, plate, f, rect(2.2, 2.6, 0.4, 0, y), 0.4, 0.12)
            rivet(q, f @ V(0, y, 0.4), out_(f), 0.6, "Accent" if plate != "Primary" else "Detail")
        for s in (-1, 1):
            keyblock_(q, S.side(t + 1.4, 2.8, 6.25, s), 0.9, 1.35, 0.45, "Secondary", "Detail")
        f = S.under(t + 1.4, 0.72)
        pane(q, "Secondary", f, rect(8.0, 1.8, 0.4), 0.35, 0.1)
        bolts2(q, [f @ V(x, 0, 0.35) for x in (-2.8, 0, 2.8)], out_(f), 0.45)
    shell_(q, "Primary", S, [(O + 13.4, 5.9, 0.9, 4.7), (O + 15.8, 5.9, 0.9, 4.7)], 0.9, 0.3)
    f = S.top(O + 14.6, 4.7)
    for y in (-3.75, 0.0, 3.75):
        rivet(q, f @ V(0, y, 0), out_(f), 0.62)
    for s in (-1, 1):
        keyblock_(q, S.side(O + 14.6, 2.8, 5.85, s), 0.85, 1.1, 0.45)
    # ---- the neck down to the ankle, and the iron shoe at its end
    shell_(q, "Secondary", S, [(O + 15.6, 1.72, -0.7, 4.3), (O + 22.2, 1.72, -1.0, 3.4)], 0.5, 0.3)
    f = S.top(O + 18.4, 4.0)
    pane(q, "Primary", f, rect(2.6, 2.2, 0.5), 0.4, 0.12)
    rivet(q, f @ V(0, 0, 0.4), out_(f), 0.55)
    shell_(q, "Primary", S, [(O + 20.8, 3.7, -2.3, 3.6), (O + 23.6, 3.2, -2.1, 3.1), (O + 24.6, 2.4, -1.6, 2.2)], 0.9, 0.3)
    shell_(q, "Accent", S, [(O + 21.3, 4.1, -2.6, 3.9), (O + 22.6, 3.95, -2.5, 3.7)], 1.0, 0.2)
    for s in (-1, 1):
        keyblock_(q, S.side(O + 21.95, 0.5, 4.0, s), 0.6, 1.2, 0.4, "Primary", "Detail")
    f = S.top(O + 21.95, 3.82)
    bolts2(q, [f @ V(0, y, 0) for y in (-1.8, 1.8)], out_(f), 0.5, "Detail")
    # its top end
    f = face(S(O - 9.8, 3.45), YY, S.n(0.0), -S.u(0.0))
    pane(q, "Secondary", f, rect(8.6, 3.4, 0.8), 0.4, 0.14, -0.05)
    for x in (-1.5, 1.5):
        pane(q, "Hardware", f, rect(0.6, 2.2, 0.15, x), 0.3, 0.08, 0.35)
    bolts2(q, [f @ V(x, 0, 0.35) for x in (-3.3, 0, 3.3)], out_(f), 0.55)
    # the flanks of the head beam
    for s in (-1, 1):
        f = S.side(O - 6.9, 3.5, 6.55, s)
        pane(q, "Secondary", f, step_(3.4, 4.4, 0.7), 0.45, 0.14, -0.1)
        bolts2(q, [f @ V(x, y, 0.35) for x, y in ((-0.9, 1.3), (0.9, -1.3))], YY * s, 0.55)
        keyblock_(q, f @ Matrix.Translation((0, 0, 0.35)), 0.7, 0.75, 0.35)
    # ---- the bone on the inside with its shock absorbers
    bone_ = Path(KNEE, ANKLE)
    for t in (6.0, 12.0, 18.0):
        collar(q, bone_(t), bone_.u(t), 1.9, "Secondary" if t != 12 else "Accent", 1.1, 10)
    for t in (8.8, 21.0):
        beam(q, "Primary", bone_(t, -0.2), S(O + t + 1.0, 0.2), 0.9, 0.9)
        beam(q, "Primary", bone_(t, -0.3, -3.0), bone_(t, -0.3, 3.0), 0.7, 0.7, bone_.u(t))
    for s in (-1, 1):
        absorber_(q, bone_(8.8, -0.4, s * 2.8), bone_(21.0, -0.4, s * 2.8), 0.8, "Accent", "Secondary")
    hose(q, [KNEE + V(1.0, 3.6, -2.2), bone_(8, -2.6, 2.2), bone_(15, -2.2, 3.4), bone_(22.5, -1.0, 3.2)], 0.42)


def foot(q):
    """The ankle drum, a stepped iron collar, and a split point whose two tines close again at the tip."""
    disc(q, ANKLE, 3.0, 2.45, "Secondary", 4, 12)
    ax = Path(ANKLE, TIP)
    L = ax.length
    beam(q, "Hardware", ax(0.5), ax(3.6), 1.6, 1.5)
    shell_(q, "Accent", ax, [(1.6, 3.3, -2.2, 2.6), (3.5, 3.1, -2.0, 2.4)], 0.9, 0.3)
    for s in (-1, 1):
        keyblock_(q, ax.side(2.55, 0.2, 3.15, s), 0.8, 0.8, 0.4, "Primary", "Detail")
        rings = []
        for t, y0, y1, lo, hi in ((2.8, 0.7, 2.9, -1.6, 1.9), (5.2, 1.15, 2.7, -1.5, 1.9), (L, 0.0, 0.2, -0.1, 0.1)):
            sec = [(y0, lo), (y1, lo), (y1 + (0.35 if t < L else 0), (lo + hi) / 2), (y1, hi), (y0, hi)]
            rings.append([ax(t, h, y * s) for y, h in sec])
        q.loft("Primary", FLAT, rings)
        f = ax.side(4.2, 0.2, 2.9, s)
        pane(q, "Secondary", f, rect(2.0, 2.3, 0.5), 0.45, 0.14, -0.1)
        rivet(q, f @ V(0, 0, 0.35), YY * s, 0.55)
    f = ax.top(3.2, 2.45)
    pane(q, "Secondary", f, rect(2.0, 4.2, 0.45), 0.4, 0.12)
    bolts2(q, [f @ V(0, y, 0.4) for y in (-1.3, 1.3)], out_(f), 0.5)


def build():
    b = Remake("SiegeQuadLeg2", (40, 18, 43), PAINTS, MESHES)
    b.main.bevel = 0
    look(b, **LOOK)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node("keep" + name, soft=0))
    return b
