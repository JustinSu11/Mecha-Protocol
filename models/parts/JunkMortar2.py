"""Boiler Shot: an old boiler with a bell mouth, held in two cheeks on a deck that rides on three car springs from three wrecks.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.mortar import pipe as leaning
from kit.tier_junk import V, junk_look, rust, strap
from kit.tier_junk import torn as sheet

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {c: [("*", (c, "Red") if c == "Primary" else (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9000

M = leaning("Mortar")  # the pipe drawn lying flat: the mouth at y = 0, +z to the back of the mortar


def S(back, x=0.0, z=0.0):
    """A place on the leaning pipe, `back` studs behind its mouth."""
    return M @ V((x, -back, z))


def ev(d):
    """Away from the pipe, in its own space: 0 is to the right, 90 to the back, 270 to the front."""
    return V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))


def pt(d, y, r):
    return ev(d) * r + V((0, y, 0))


def curved(a0, a1, y0, y1, r0, r1=None):
    """A surface round the pipe for torn() and rust()."""
    r1 = r0 if r1 is None else r1

    def P(u, v):
        a = math.radians(a1 + (a0 - a1) * u)
        r = r0 + (r1 - r0) * v + 0.04 * math.sin(u * 8 + v * 7)
        return (math.cos(a) * r, y0 + (y1 - y0) * v, math.sin(a) * r)

    return P


def torn(q, ch, P, nu, nv, th=0.28, holes=(), jag=0.35, seed=1):
    """The torn sheet of the grade with fewer cells: every mech carries this model."""
    sheet(q, ch, P, max(3, round(nu * 0.62)), max(2, round(nv * 0.62)), th, holes=holes, jag=jag, seed=seed)


def weld(q, pts, r=0.2):
    """A fat weld bead, drop by drop."""
    pipe(q, "Detail", pts, lambda t: r * (1.35 if int(t * (len(pts) - 1) + 0.5) % 2 else 1.0), 4, 1)


def wire(q, a, b, R, turns=2.0, r=0.17, ch="Detail"):
    coil(q, ch, a, b, R, turns, r, 4, 8)


def stud(q, a, n, r=0.34, ch="Detail"):
    a, n = V(a), V(n).normalized()
    spun(q, ch, a - n * 0.12, a + n * 0.3, [(0, r * 1.1), (1, r * 0.82)], 4)


def rod(q, ch, a, b, r, sides=6, c=0.2):
    """A round bar with chamfered ends."""
    if r < 0.45:  # thin ones are plain
        spun(q, ch, a, b, [(0, r), (1, r)], min(sides, 5))
        return
    n = (V(b) - V(a)).length
    k = min(c / n, 0.25)
    spun(q, ch, a, b, [(0, r * 0.78), (k, r), (1 - k, r), (1, r * 0.78)], sides)


def collar(q, ch, at, d, r, w=0.6, sides=8):
    at, d = V(at), V(d).normalized() * (w / 2)
    spun(q, ch, at - d, at + d, [(0, r), (1, r)], sides)


def band(q, ch, y0, y1, r0, r1, sides):
    """A flat strap ring round the pipe."""
    tube(q, ch, [(y0, r0), (y0, r1), (y1, r1), (y1, r0)], sides)


def disc_points(r, n, jag=0.0, seed=1, at=(0, 0)):
    d = random.Random(seed)
    return [(at[0] + math.cos(TAU * i / n) * (r - d.uniform(0, jag)), at[1] + math.sin(TAU * i / n) * (r - d.uniform(0, jag))) for i in range(n)]


def flat_ring(q, ch, at, z0, z1, r0, r1, sides=24, c=0.2):
    """A ring that lies flat."""
    stand = Matrix.Translation((at[0], at[1], 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    hoop(q, ch, z0, z1, r0, r1, c, sides, stand)


def sector(q, ch, at, a0, a1, r0, r1, z, th, seed, holes=()):
    """A torn sheet lying on a round deck."""

    def P(u, v):
        a = math.radians(a0 + (a1 - a0) * u)
        r = r0 + (r1 - r0) * v
        return (at[0] + math.cos(a) * r, at[1] + math.sin(a) * r, z)

    torn(q, ch, P, 7, 3, th, holes=holes, jag=0.45, seed=seed)


def build():
    b = Remake("JunkMortar2", (16, 20, 20), PAINTS, MESHES)
    p = b.node("keep", soft=0)
    foot(p)
    springs(p)
    deck(p)
    with p.placed(M):
        boiler(p)
        bell(p)
    fittings(p)
    cradle(p)
    chips(p, 5, 3, "Secondary", 1.0)
    junk_look(b)
    return b


def ev_flat(d):
    return V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))


def foot(p):
    p.slab("Hardware", frame((0, 0, -10), (1, 0, 0), (0, 1, 0)), disc_points(7.45, 18), 0.9, 0.3)
    p.slab("Primary", frame((0, 0, -9.2), (1, 0, 0), (0, 1, 0)), disc_points(7.25, 18, 0.5, 4), 0.65, 0.2)
    for a, ch, a1, r0, seed in ((15, "Secondary", 70, 2.0, 61), (250, "Detail", 292, 3.0, 63)):
        sector(p, ch, (0, 0), a, a1, r0, 7.1, -8.5, 0.22, seed)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        if i != 3:  # one bolt is gone
            stud(p, (math.cos(a) * 6.3, math.sin(a) * 6.3, -8.4), (0, 0, 1), 0.48)
    # between the grey and the yellow spring: a torn blue sheet over a black hole, a yellow one, a bent strap and a hose
    sector(p, "Hardware", (0, 0), 124, 158, 3.0, 6.4, -8.46, 0.2, 64)
    sector(p, "Secondary", (0, 0), 110, 170, 2.4, 7.0, -8.3, 0.28, 65, holes=[(0.55, 0.55, 0.2)])
    sector(p, "Accent", (0, 0), 172, 204, 2.8, 6.9, -8.34, 0.26, 66)
    e, side = ev_flat(166), ev_flat(256)
    p.bent("Hardware", [e * r + V((0, 0, z)) for r, z in ((2.3, -8.3), (3.4, -7.9), (6.0, -7.9), (7.2, -8.4))], [0.9] * 4, 0.3, side)
    for r in (3.7, 5.7):
        stud(p, e * r + V((0, 0, -7.72)), (0, 0, 1), 0.38)
    for r, a in ((6.2, 116), (6.0, 194)):
        stud(p, ev_flat(a) * r + V((0, 0, -8.1)), (0, 0, 1), 0.38)
    hose = [V((-0.8, 4.9, -8.2)), V((-3.2, 4.5, -7.5)), V((-5.2, 1.6, -7.2)), V((-5.3, -1.0, -7.5)), V((-4.6, -2.4, -8.0))]
    pipe(p, "Detail", hose, 0.45, 6, 1)
    for i in (1, 2, 3):
        collar(p, "Accent" if i == 2 else "Hardware", hose[i], hose[i + 1] - hose[i - 1], 0.68, 0.6, 8)
    # and between the blue and the grey spring: a yellow scrap in the middle and an angle iron from seat to seat
    sector(p, "Accent", (0, 0), -15, 78, 0.6, 4.3, -8.3, 0.26, 67, holes=[(0.45, 0.55, 0.2)])
    iron = [V((3.6, -1.7, -8.0)), V((3.2, 0.9, -7.75)), V((0.8, 3.3, -7.95))]
    p.bent("Hardware", iron, [0.9] * 3, 0.34, V((0.72, 0.7, 0)))
    for at in (iron[0].lerp(iron[1], 0.55), iron[1].lerp(iron[2], 0.5)):
        stud(p, at + V((0, 0, 0.17)), (0, 0, 1), 0.4)
    # a leaf spring from a fourth wreck, laid across the back of the foot and strapped down
    for i, (w, ch) in enumerate(((4.3, "Hardware"), (3.4, "Secondary"), (2.4, "Accent"))):
        z = -8.35 + 0.34 * i
        p.bent(ch, [(-w, -4.75, z + 0.25), (0, -4.95, z), (w, -4.75, z + 0.25)], [1.05] * 3, 0.34, (0, 1, 0))
    for x in (-2.0, 2.0):
        p.slab("Detail", frame((x, -4.9, -8.5), (1, 0, 0), (0, 1, 0)), box(-0.4, -0.95, 0.4, 0.95, 0.2), 1.3, 0.14)
        stud(p, (x, -4.9, -7.2), (0, 0, 1), 0.34)
    for a0 in (80, 330):
        weld(p, [(math.cos(math.radians(a0 + i * 9)) * 6.9, math.sin(math.radians(a0 + i * 9)) * 6.9, -8.42) for i in range(5)], 0.24)


def springs(p):
    # three springs from three wrecks: one grey, one yellow, one black with a splint
    for a, ch, turns, thick in ((90, "Detail", 2.4, 0.43), (210, "Accent", 2.7, 0.4), (330, "Secondary", 2.2, 0.46)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        low, top = V((c * 4.9, s * 4.9 - 0.6, -8.55)), V((c * 4.6, s * 4.6 - 0.8, -4.35))
        u = (top - low).normalized()
        rod(p, "Hardware", low, low.lerp(top, 0.55), 0.6, 8)
        rod(p, "Detail", low.lerp(top, 0.5), top, 0.34, 8)
        coil(p, ch, low + u * 0.6, top - u * 0.6, 1.32, turns, thick, 5, 8)
        for e, k in ((low, 1), (top, -1)):
            spun(p, "Hardware" if k < 0 else "Red", e - u * k * 0.1, e + u * k * 0.65, [(0, 1.75), (0.5, 1.75), (0.75, 1.45), (1, 0.9)], 10)
        for i in range(3):
            t = TAU * i / 3 + 0.5
            stud(p, low + V((math.cos(t) * 1.5, math.sin(t) * 1.5, 0.25)), (0, 0, 1), 0.28)
    # the splint on the right spring: an angle iron, lashed with two turns of wire
    at = V((4.6 * 0.866 + 1.55, -3.1, -6.4))
    p.bent("Primary", [at + V((0.0, 0.0, -1.9)), at + V((0.3, 0, 0)), at + V((-0.1, 0, 1.7))], [0.7, 0.75, 0.65], 0.34, (0, 1, 0))
    for dz in (-1.35, 1.2):
        collar(p, "Hardware", at + V((0.05, 0, dz)), (0, 0, 1), 0.62, 0.45, 8)


def deck(p):
    at = (0, -1.3)
    flat_ring(p, "Hardware", at, -4.55, -3.7, 4.35, 6.75, 18, 0.22)
    for a0, a1, ch, seed in ((-35, 48, "Primary", 71), (52, 128, "Accent", 72), (135, 232, "Primary", 73), (240, 318, "Red", 74)):
        sector(p, ch, at, a0, a1, 4.55, 6.85, -3.6, 0.3, seed, holes=[(0.5, 0.5, 0.17)] if seed == 73 else ())
    for d in (-20, 70, 110, 210, 295):
        a = math.radians(d)
        stud(p, (math.cos(a) * 6.15, math.sin(a) * 6.15 - 1.3, -3.5), (0, 0, 1), 0.36)
    for d0 in (38, 125, 230):
        weld(p, [(math.cos(math.radians(d0 + i * 4)) * r, math.sin(math.radians(d0 + i * 4)) * r - 1.3, -3.42) for i, r in enumerate((4.6, 5.3, 6.0, 6.7))], 0.2)
    # a bent rail round the back of the deck, on four posts
    rail = [(math.cos(math.radians(d)) * r, math.sin(math.radians(d)) * r - 1.3, z) for d, r, z in ((200, 6.6, -2.3), (235, 6.9, -2.1), (270, 6.8, -2.6), (305, 6.9, -2.2), (340, 6.6, -2.3))]
    pipe(p, "Detail", rail, 0.26, 5, 1)
    for x, y, z in (rail[0], rail[1], rail[3], rail[4]):
        rod(p, "Hardware", (x * 0.94, (y + 1.3) * 0.94 - 1.3, -3.7), (x, y, z), 0.34, 6)
        collar(p, "Accent", (x, y, z), (0, 0, 1), 0.48, 0.45, 6)


def boiler(p):
    """Drawn in the space of the pipe."""
    body = [(-13.3, 3.0), (-12.8, 4.05), (-11.9, 4.55), (-5.9, 4.55), (-5.0, 4.15), (-4.5, 3.2)]
    tube(p, "Secondary", [*body, (-4.5, 2.8)], 18)
    spun(p, "Hardware", (0, -9.4, 0), (0, -9.0, 0), [(0, 2.7), (1, 2.7)], 16)
    # two riveted bands and the seam between them
    for y, ch in ((-11.45, "Hardware"), (-6.3, "Hardware")):
        band(p, ch, y - 0.45, y + 0.45, 4.3, 4.92, 18)
        for d in range(12, 372, 60):
            stud(p, pt(d, y, 4.9), ev(d), 0.3)
    weld(p, [pt(d, -8.8 + 0.14 * math.sin(d / 23), 4.58) for d in range(0, 361, 45)], 0.22)
    # patches, and one plate gone at the front that shows the fire tubes
    torn(p, "Primary", curved(-40, 42, -11.0, -7.4, 4.72), 7, 4, 0.28, holes=[(0.5, 0.45, 0.15)], jag=0.55, seed=4)
    torn(p, "Accent", curved(52, 108, -8.6, -6.9, 4.75), 6, 3, 0.26, jag=0.55, seed=9)
    torn(p, "Red", curved(140, 205, -10.9, -8.0, 4.72), 5, 3, 0.26, jag=0.55, seed=11)
    torn(p, "Primary", curved(150, 200, -12.9, -11.9, 4.45, 4.7), 5, 2, 0.24, jag=0.5, seed=12)
    torn(p, "Red", curved(30, 95, -12.8, -11.9, 4.35, 4.7), 5, 2, 0.24, jag=0.5, seed=13)
    torn(p, "Hardware", curved(236, 306, -10.8, -7.0, 4.6), 6, 4, 0.14, jag=0.05, seed=2)
    for d in (250, 263, 276, 289):
        rod(p, "Detail", pt(d, -10.6, 4.68), pt(d, -7.2, 4.68), 0.32, 6)
    for y in (-10.0, -7.9):
        p.bent("Red", [pt(d, y, 4.95) for d in (244, 263, 281, 298)], [0.5] * 4, 0.3, (0, 1, 0))
    torn(p, "Accent", curved(302, 345, -10.8, -6.9, 4.8), 4, 4, 0.28, jag=0.6, seed=19)
    for d, y in ((-30, -10.4), (30, -8.0), (60, -7.6), (98, -7.9), (150, -10.2), (195, -8.5), (312, -10.2), (336, -7.5)):
        stud(p, pt(d, y, 4.9), ev(d), 0.3)
    for d, y, seed in ((15, -10.3, 3), (170, -9.3, 5), (320, -8.2, 7), (75, -10.2, 8), (220, -7.6, 9), (112, -10.6, 12)):
        rust(p, curved(d - 20, d + 20, y - 1.0, y + 1.0, 4.62 if d in (75, 112, 220) else 4.9), 0.5, 0.5, 0.34, 0.34, seed, lift=0.1)
    # the bottom of the boiler: a domed end with a drain cock
    spun(p, "Hardware", (0, -13.2, 0), (0, -14.3, 0), [(0, 3.2), (0.3, 3.1), (0.75, 2.2), (1, 0.9)], 18)
    band(p, "Detail", -13.5, -13.0, 2.6, 3.55, 14)
    for d in range(30, 390, 90):
        stud(p, pt(d, -13.6, 3.2), (0, -1, 0), 0.32)
    rod(p, "Accent", (0, -14.0, 0), (0, -15.2, 0), 0.55, 8)
    collar(p, "Hardware", (0, -14.9, 0), (0, 1, 0), 0.8, 0.5, 8)


def bell(p):
    """The neck and the bell mouth, drawn in the space of the pipe. The mouth is at y = 0."""
    tube(p, "Hardware", [(-5.0, 3.3), (-2.5, 3.25), (-2.5, 3.0), (-5.0, 3.0)], 16)
    for y in (-4.25, -3.2):
        band(p, "Detail", y - 0.26, y + 0.26, 3.1, 3.75, 16)
    for d in range(10, 370, 60):
        rod(p, "Accent", pt(d, -4.5, 3.55), pt(d, -2.9, 3.55), 0.24, 4)
    wire(p, (0, -3.95, 0), (0, -3.45, 0), 3.5, 2.0, 0.17)
    # the bell: thick, open, and dark inside
    out = [(-2.9, 3.35), (-2.0, 3.6), (-1.1, 4.1), (-0.35, 4.75), (0.0, 4.72)]
    tube(p, "Accent", [*out, (0.0, 3.55), (-1.6, 3.05), (-2.9, 2.85)], 18)
    # the black liner runs down to the floor of the boiler, so no blue shows inside the bore
    tube(p, "Hardware", [(-9.15, 2.75), (-5.2, 2.7), (-2.9, 2.82), (-1.6, 3.0), (-0.45, 3.36), (-0.02, 3.52), (-1.6, 2.86), (-5.2, 2.6), (-9.15, 2.5)], 18)
    band(p, "Red", -3.05, -2.45, 3.2, 3.85, 18)
    # a cracked lip: a welded strip, clamps over the rim and a torn sheet round the flare
    torn(p, "Primary", curved(150, 250, -2.3, -0.4, 3.82, 4.85), 7, 3, 0.26, jag=0.55, seed=25)
    torn(p, "Secondary", curved(20, 70, -2.0, -0.45, 3.95, 4.85), 4, 2, 0.24, jag=0.5, seed=27)
    weld(p, [pt(310 + 9 * math.sin(i * 2), y, r) for i, (y, r) in enumerate(((-2.6, 3.55), (-1.8, 3.82), (-1.1, 4.2), (-0.4, 4.82)))], 0.2)
    for d, ch in ((95, "Primary"), (200, "Detail"), (335, "Secondary")):
        p.bent(ch, [pt(d, -2.7, 3.7), pt(d, -1.2, 4.3), pt(d, -0.25, 4.95), pt(d, 0.2, 4.6), pt(d, 0.14, 3.9)], [1.1] * 5, 0.34, ev(d + 90))
        stud(p, pt(d, -1.7, 4.2), ev(d), 0.34)
    for d in range(20, 380, 45):
        stud(p, pt(d, 0.0, 4.15), (0, 1, 0), 0.32, "Hardware" if d % 72 else "Detail")


def fittings(p):
    with p.placed(M):
        # the steam pipe: out of the bottom, up the back right, into the neck
        run = [pt(45, -11.7, 4.6), pt(45, -11.2, 5.9), pt(40, -8.0, 6.15), pt(48, -5.0, 5.9), pt(55, -3.9, 3.6)]
        pipe(p, "Accent", run, 0.5, 6, 2)
        for d, y, r in ((45, -11.6, 5.0), (42, -9.6, 6.1), (42, -7.2, 6.1), (50, -4.7, 5.4)):
            collar(p, "Hardware", pt(d, y, r), (0, 1, 0) if r > 5.8 else ev(d), 0.82, 0.55, 8)
        hub = pt(40, -8.4, 6.2)
        out = ev(40)
        rod(p, "Detail", hub, hub + out * 1.0, 0.34, 6)
        side = out.cross(V((0, 1, 0)))
        ringpts = [hub + out * 1.0 + V((0, math.cos(TAU * i / 10), 0)) * 1.15 + side * math.sin(TAU * i / 10) * 1.15 for i in range(10)]
        p.loop("Red", ringpts, 0.24, 5)
        for i in (0, 3, 7):
            rod(p, "Red", hub + out * 1.0, ringpts[i], 0.17, 5)
        # the water glass on the back left, between two cocks, behind a guard of two bars
        for y in (-10.6, -7.3):
            rod(p, "Detail", pt(135, y, 4.4), pt(135, y, 5.75), 0.42, 8)
            collar(p, "Accent", pt(135, y, 5.6), (0, 1, 0), 0.62, 0.7, 8)
        rod(p, "Secondary", pt(135, -10.4, 5.6), pt(135, -7.5, 5.6), 0.36, 8)
        for d in (127, 143):
            rod(p, "Hardware", pt(d, -10.7, 5.7), pt(d, -7.2, 5.7), 0.18, 5)
        # the fire door on the back, with two hinges and a latch
        o = pt(92, -10.0, 4.45)
        n = ev(92)
        spun(p, "Hardware", o, o + n * 0.75, [(0, 1.75), (0.7, 1.75), (1, 1.55)], 14)
        spun(p, "Primary", o + n * 0.7, o + n * 1.0, [(0, 1.35), (0.6, 1.3), (1, 1.0)], 14)
        side = V((0, 1, 0)).cross(n)
        for dy in (-0.7, 0.7):
            rod(p, "Detail", o + n * 0.95 - side * 1.9 + V((0, dy - 0.3, 0)), o + n * 0.95 - side * 1.9 + V((0, dy + 0.3, 0)), 0.32, 6)
            p.bent("Detail", [o + n * 0.95 - side * 1.9 + V((0, dy, 0)), o + n * 1.1 + V((0, dy, 0))], [0.4, 0.4], 0.3, (0, 1, 0))
        rod(p, "Accent", o + n * 1.25 + side * 0.2, o + n * 1.25 + side * 2.1, 0.24, 6)
        stud(p, o + n * 0.95 + side * 0.9, n, 0.4)
        # a safety valve with its lever and weight, and a whistle
        foot_ = pt(103, -6.9, 4.5)
        n = ev(103)
        rod(p, "Detail", foot_, foot_ + n * 1.5, 0.55, 8)
        collar(p, "Hardware", foot_ + n * 0.6, n, 0.85, 0.5, 8)
        rod(p, "Hardware", foot_ + n * 1.6 + V((0, 1.0, 0)), foot_ + n * 1.6 - V((0, 2.4, 0)), 0.22, 6)
        collar(p, "Red", foot_ + n * 1.6 - V((0, 2.0, 0)), (0, 1, 0), 0.65, 0.7, 8)
        w = pt(70, -5.6, 4.1)
        n = ev(70)
        rod(p, "Accent", w, w + n * 1.6, 0.3, 6)
        spun(p, "Accent", w + n * 1.5, w + n * 2.7, [(0, 0.3), (0.2, 0.62), (0.85, 0.62), (1, 0.3)], 8)
    # the pressure gauge on the front right, on a stalk
    a, c = M @ pt(318, -5.8, 4.4), M @ pt(326, -5.6, 5.7)
    n = (M.to_3x3() @ ev(326) + V((0, 0.8, 0))).normalized()
    pipe(p, "Detail", [a, c], 0.3, 6, 1)
    spun(p, "Accent", c - n * 0.3, c + n * 0.55, [(0, 1.0), (0.4, 1.25), (0.85, 1.25), (1, 1.05)], 14)
    spun(p, "Detail", c + n * 0.5, c + n * 0.62, [(0, 0.92), (1, 0.92)], 14)
    side = n.cross(V((0, 0, 1))).normalized()
    up = side.cross(n)
    for u, v in ((0.6, 0.5), (-0.15, -0.1)):
        rod(p, "Hardware", c + n * 0.68, c + n * 0.68 + side * u + up * v, 0.12, 5)


def cradle(p):
    pivot = S(9.0)
    y0, z0 = pivot.y, pivot.z
    for s, ch, other in ((1, "Primary", "Accent"), (-1, "Red", "Secondary")):
        outline = [(y0 - 3.6, -3.7), (y0 + 3.6, -3.7), (y0 + 1.7, z0 + 0.6), (y0 + 0.9, z0 + 1.5), (y0 - 0.9, z0 + 1.5), (y0 - 1.7, z0 + 0.6)]
        f = frame((s * 5.15, 0, 0), (0, s, 0), (0, 0, 1))
        pts = [(y * s, z) for y, z in outline]
        p.slab(ch, f, pts if s > 0 else pts[::-1], 0.65, 0.18)
        x = s * 5.9
        for a, c in (((y0 - 3.2, -3.4), (y0 - 1.3, z0 + 0.4)), ((y0 + 3.2, -3.4), (y0 + 1.3, z0 + 0.4))):
            strap(p, [(x, a[0], a[1]), (x, c[0], c[1])], 0.7, (0, 1, 0), "Hardware", 0.34)
        p.slab(other, frame((s * 5.75, y0, -2.35), (0, s, 0), (0, 0, 1)), box(-1.1, -0.8, 1.1, 0.75, 0.3), 0.35, 0.1)
        for y in (y0 - 0.75, y0 + 0.75):
            stud(p, (s * 6.1, y, -2.35), (s, 0, 0), 0.28)
        # the trunnion: a boss on the boiler, a drum in the cheek and a big nut
        rod(p, "Detail", (s * 3.9, y0, z0), (s * 5.3, y0, z0), 1.45, 12)
        spun(p, "Hardware", (s * 5.7, y0, z0), (s * 6.55, y0, z0), [(0, 1.5), (0.7, 1.5), (1, 1.2)], 14)
        spun(p, "Accent", (s * 6.5, y0, z0), (s * 7.25, y0, z0), [(0, 0.8), (0.7, 0.8), (1, 0.55)], 6)
        for i in range(5):
            t = TAU * i / 5
            stud(p, (s * 6.55, y0 + math.cos(t) * 1.1, z0 + math.sin(t) * 1.1), (s, 0, 0), 0.24)
    # the screw that lays the gun, from the back of the deck up to the boiler
    a, c = V((0, -7.3, -3.6)), S(11.3, 0, 4.3)
    rod(p, "Hardware", a, a.lerp(c, 0.6), 0.62, 8)
    rod(p, "Detail", a.lerp(c, 0.55), c, 0.38, 8)
    for t in (0.66, 0.75, 0.84):
        collar(p, "Detail", a.lerp(c, t), c - a, 0.56, 0.2, 8)
    collar(p, "Accent", a.lerp(c, 0.58), c - a, 0.95, 0.6, 8)
    hub = a.lerp(c, 0.4)
    axis = (c - a).normalized()
    side = V((1, 0, 0))
    up = axis.cross(side)
    wheel = [hub + side * math.cos(TAU * i / 12) * 2.1 + up * math.sin(TAU * i / 12) * 2.1 for i in range(12)]
    p.loop("Accent", wheel, 0.28, 5)
    for i in (0, 4, 8):
        rod(p, "Detail", hub, wheel[i], 0.2, 5)
    for e in (a, c):
        rod(p, "Secondary", e - V((0.75, 0, 0)), e + V((0.75, 0, 0)), 0.6, 8)
    # a split hose from the drain cock down to the foot
    end = S(15.0)
    pipe(p, "Hardware", [end, end + V((0.8, -1.2, -1.0)), (2.0, -3.6, -7.6), (2.2, -3.4, -8.6)], 0.42, 6, 2)
    collar(p, "Accent", (2.1, -3.5, -8.2), (0, 0, 1), 0.66, 0.7, 8)
    collar(p, "Detail", end + V((0.6, -0.9, -0.75)), (0.6, -0.8, -0.6), 0.64, 0.6, 8)
