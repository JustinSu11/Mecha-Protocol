"""Siege thruster. An engine in a collar of layered slabs with one thick bell. The mech is at +y, the flame goes to -y."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    # Siege thruster: mount plate at y = 10, engine in a collar of layered slabs, one thick bell that opens to -y
    b = Remake("SiegeThruster", (12, 20, 12), PAINT, MESHES)
    look(b, **LOOK)
    p = b.main
    p.bevel = 0
    M = lambda y0, y1, r0, r1, ch, sides=40, c=0.16: hoop(p, ch, y0, y1, r0, r1, c, sides)
    AX = [Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), Vector((0, 0, -1))]
    # ---- mount plate: layers facing back into the engine, bolts to the mech
    p.slab("Primary", frame((0, 10, 0), X, Z), box(-5.6, -5.6, 5.6, 5.6, 1.6), 0.9, 0.24)
    stack(p, face((0, 9.15, 0), X, Z, (0, -1, 0)), box(-5.3, -5.3, 5.3, 5.3, 1.6), ("Secondary",), 0.5, 0.4, 0)
    for x in (-1, 1):
        for z in (-1, 1):
            hugerivet(p, (x * 4.1, 8.65, z * 4.1), (0, -1, 0), 0.46)
    for e in AX:
        for k in (-1.7, 1.7):
            hugerivet(p, e * 4.55 + e.cross(Vector((0, 1, 0))) * k + yv(8.65), (0, -1, 0), 0.32)
    # ---- the engine body: dark machinery
    spun(p, "Hardware", yv(-3.2), yv(8.7), [(0, 2.9), (1, 2.9)], 32)
    for y in (6.4, 7.1, 7.8):
        M(y, y + 0.35, 2.8, 3.35, "Detail", 32, 0.1)
    keyring(p, (0, 5.7, 0), Y, 3.7, 0.7, 0.9, 8, "Primary", TAU / 16)
    keyring(p, (0, -1.7, 0), Y, 3.9, 0.9, 1.1, 8, "Primary", TAU / 16)
    # ---- the collar: four thick slabs in three layers, gaps at the corners show the machinery
    for i, e in enumerate(AX):
        s = e.cross(Vector((0, 1, 0)))
        fr = face(e * 3.55 + yv(2.0), Vector((0, 1, 0)), s, e)
        # u (second axis of the outline) runs across, the first along y
        o = [(-3.4, -1.9), (-2.5, -2.6), (2.5, -2.6), (3.4, -1.9), (3.4, 1.9), (2.5, 2.6), (-2.5, 2.6), (-3.4, 1.9)]
        z = stack(p, fr, o, ("Primary", "Secondary"), 0.65, 0.45, 0)
        n = fr.to_3x3() @ Vector((0, 0, 1))
        for u in (-2.3, 2.3):
            for v in (-1.45, 1.45):
                hugerivet(p, fr @ Vector((u, v, z)), n, 0.36)
        stack(p, fr @ Matrix.Translation((0, 0, z - 0.05)), box(-0.75, -2.2, 0.75, 2.2, 0.35), ("Primary",), 0.4, 0.3, 0)
        for u in (-1.55, 0, 1.55):
            hugerivet(p, fr @ Vector((0, u, z + 0.35)), n, 0.3, "Detail" if u == 0 else "Accent")
        scars(p, fr @ Matrix.Translation((1.85, 0, 0)), 2, 0.5, 0.8, z, 31 + i)
        scars(p, fr @ Matrix.Translation((-1.85, 0, 0)), 1, 0.4, 0.8, z, 61 + i)
    # ---- at the corners: buttress ribs from the mount and dark pipes behind them
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        buttress(p, e * 3.2 + yv(9.1), e * 3.2 + yv(3.4), e, 3.3, 0.75)
        pipe(p, "Detail", [e * 3.0 + yv(5.0), e * 3.75 + yv(3.6), e * 3.75 + yv(0.3), e * 3.0 + yv(-1.2)], 0.46, 10, 3)
        for y in (3.0, 0.9):
            spun(p, "Accent", e * 3.75 + yv(y), e * 3.75 + yv(y + 0.5), [(0, 0.66), (1, 0.66)], 12)
        for a in (-0.3, 0.3):
            ee, _ = E2(TAU * i / 4 + math.pi / 4 + a)
            pipe(p, "Hardware", [ee * 3.0 + yv(5.4), ee * 3.45 + yv(4.0), ee * 3.45 + yv(0), ee * 3.0 + yv(-1.4)], 0.26, 6, 3)
    # ---- the two side shock absorbers that hold the bell
    for i in (0, 2):
        e = AX[i]
        for z in (-3.25, 3.25):
            a = Vector((e.x * 3.6, 7.9, z))
            c = Vector((e.x * 3.6, -5.0, z))
            absorber(p, a, c, 0.66)
            p.slab("Primary", frame((e.x * 3.6 - 0.7, -5.0, z - 0.6 if z < 0 else z - 0.6), X, Z), box(0, 0, 1.4, 1.2, 0.3), 0.7, 0.14)

    # ---- the bell: thick, stepped, open to the back, dark inside
    def lathe(ch, prof, sides=48):
        tube(p, ch, prof, sides)

    lathe(
        "Primary", [(-9.2, 3.6), (-9.2, 5.15), (-8.6, 5.3), (-6.8, 4.15), (-4.8, 3.4), (-2.6, 3.2), (-2.6, 2.7), (-3.6, 2.7), (-6.5, 3.3)]
    )
    lathe("Hardware", [(-9.45, 3.5), (-6.5, 3.15), (-3.4, 2.5), (-3.4, 2.8), (-6.5, 3.4), (-9.45, 3.75)])
    M(-7.2, -6.35, 3.7, 4.75, "Secondary", 48, 0.18)
    M(-4.2, -3.6, 3.1, 3.85, "Accent", 48, 0.12)
    keyring(p, (0, -8.95, 0), Y, 5.5, 1.1, 1.7, 8, "Accent" if False else "Primary", TAU / 16, 48)
    M(-9.8, -9.5, 3.6, 5.1, "Primary", 48, 0.08)
    for i in range(16):
        e, t = E2(TAU * (i + 0.5) / 16)
        hugerivet(p, e * 4.45 + yv(-9.72), (0, -1, 0), 0.3)
        hugerivet(p, e * 4.72 + yv(-6.78), e, 0.26, "Detail")
    for i in range(18):  # inner petals
        e, t = E2(TAU * i / 18)
        pipe(p, "Primary" if i % 2 else "Hardware", [e * 3.45 + yv(-9.2), e * 3.05 + yv(-6.6), e * 2.45 + yv(-3.6)], 0.17, 5, 2)
    # the burner
    spun(p, "Hardware", yv(-3.0), yv(-3.5), [(0, 2.8), (1, 2.7)], 32)
    for r in (0.95, 1.95):
        tube(p, "Primary", [(-3.75, r - 0.18), (-3.75, r + 0.18), (-3.45, r + 0.18), (-3.45, r - 0.18)], 28)
    spun(p, "Accent", yv(-3.4), yv(-5.0), [(0, 0.85), (0.4, 0.75), (1, 0.15)], 18)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        pipe(p, "Primary", [e * 0.5 + yv(-3.7), e * 2.55 + yv(-3.55)], 0.16, 6, 1)
    chips(p, 24, 8, "Secondary", 0.8)
    chips(p, 14, 5, "Primary", 0.6)
    return b
