"""SiegeRamPlate, "GateCrusher". Siege ram plate "Gate Crusher": a bundle of iron-bound logs hung on chains in an oak frame, with a square head of blunt pyramids still hot from the forge. +y front"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#7a431f", Secondary="#3a3a42", Accent="#c8963c", Hardware="#141416", Detail="#8d8a86", Gold="#e0b050", Copper="#5e3218", Foam="#5e3218", Ivory="#c99560", Red="#8e2416")
MESHES = {
    "Accent.HaloA": [("gearL", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


STEPS = [(0.10, 0.03, 0.01), (0.30, 0.08, 0.01), (0.66, 0.22, 0.01), (0.96, 0.40, 0.03), (1.0, 0.58, 0.10), (1.0, 0.83, 0.48)]


def forge(point, facing):
    """Hot stone: orange, pale only in the middle of each face, with rough dark crust and edges that cool softly."""
    y = point.y / 0.788
    dx, dz = abs(point.x) / (0.96 * 0.978) - 3.2, abs(point.z) / 0.959 - 3.3
    half = max(0.4, 1.42 - 0.63 * max(0, y - 3.2))
    u, w = sorted((abs(dx) / half, abs(dz) / half))
    edge = max(0, min(1, (u - 0.45) / 0.5))
    root = max(0, min(1, (3.3 - y) / 0.6))
    cloud = noise.noise(point * 1.7) + 0.6 * noise.noise(point * 3.6)
    spot = max(0, min(1, (cloud - 0.02) * 1.9))
    way = 0.68 + 0.22 * noise.noise(point * 0.9 + Vector((7, 1, 3))) - 0.46 * edge - 0.45 * root - 0.4 * spot
    way += 0.3 * facing.z - 0.16 * abs(facing.x)
    way -= 0.2 * max(0, 1 - (w - u) / 0.2) * min(1, w * 2)
    way += 0.2 * max(0, y - 3.9) + 0.3 * max(0, 1 - u * 1.8) * max(0, 1 - abs(y - 3.8))
    if y < 2.9:
        way = 0.12 + 0.3 * max(0, noise.noise(point * 1.6))
    return lit(GLOW, lambda _: (STEPS, way))(point, facing)


SHADES = {"Glow": forge}


def build():
    b = Remake("SiegeRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(17)
    def block(q, ch, x0, x1, y0, y1, z0, z1, c=.2): q.slab(ch, Matrix.Translation((0, 0, z0)), box(x0, y0, x1, y1, c), z1 - z0, min(c, .2), True)
    def stud(q, at, n, r=.24, ch="Detail"): at, n = Vector(at), Vector(n).normalized(); spun(q, ch, at - n * .05, at + n * r * 1.1, [(0, r * 1.2), (.35, r * 1.1), (.75, r * .72), (1, r * .15)], 8)
    def link(q, a, c, n, r=.55, t=.19, ch="Secondary", sag=.0):
        a, c = Vector(a), Vector(c); P = lambda u: a.lerp(c, u) + Vector((0, 0, -sag * 4 * u * (1 - u)))
        for i in range(n):
            m = P((i + .5) / n); d = P((i + 1) / n) - P(i / n); L = d.length * .76; d.normalize(); s1 = d.cross(Vector(Y)).normalized(); w = s1 if i % 2 else d.cross(s1)
            q.loop(ch, [m + d * math.cos(TAU * k / 12) * L + w * math.sin(TAU * k / 12) * r for k in range(9)], t, 5)
    # ---- the ram: nine logs, two iron bands, chain lugs
    ram = b.node("ram")
    for ix in (-1, 0, 1):
        for iz in (-1, 0, 1):
            x, z = ix * 3.05, iz * 3.15; r = 1.55 + rr.uniform(-.06, .05); w = rr.random()
            spun(ram, "Primary", (x, -3.3, z), (x, 2.1, z), [(0, r * .9), (.04, r), (.97, r), (1, r * .95)], 18)
            if abs(ix) + abs(iz):
                for a in [TAU * k / 7 + w for k in range(7) if (math.cos(TAU * k / 7 + w) * ix + math.sin(TAU * k / 7 + w) * iz) > .2]:
                    y0 = rr.uniform(-2.8, -1.2); pipe(ram, "Hardware", [(x + math.cos(a) * r * .985, y0 + k * .7, z + math.sin(a) * r * .985) for k in range(rr.randint(2, 4))], .045, 4, 1)
            for k, rad in enumerate((r * .78, r * .52, r * .26)): hoop(ram, "Ivory" if k != 1 else "Copper", -3.42 - k * .03, -3.25, rad - .2, rad, .03, 18, Matrix.Translation((x, 0, z)))
    for y0, y1 in ((-2.75, -1.75), (.1, 1.15)):
        for s in (1, -1):
            block(ram, "Secondary", s * 4.55 - .3, s * 4.55 + .3, y0, y1, -5.0, 5.0, .12); block(ram, "Secondary", -4.85, 4.85, y0, y1, s * 4.85 - .28, s * 4.85 + .28, .1)
            for k in range(6):
                u = -3.75 + k * 1.5; stud(ram, (s * 4.85, (y0 + y1) / 2, u), (s, 0, 0), .25); stud(ram, (u, (y0 + y1) / 2, s * 5.12), (0, 0, s), .25)
    # four outer logs beside the head, so the bundle shows from the front: iron caps with blunt points, two bands, hung straight from the top beam
    for sx in (1, -1):
        for sz in (1, -1):
            x, z, r = sx * 6.85, sz * 2.35, 1.42
            spun(ram, "Primary", (x, -3.3, z), (x, 2.7, z), [(0, r * .9), (.04, r), (.5, r * .97), (1, r)], 20)
            for k, rad in enumerate((r * .75, r * .45)): hoop(ram, "Ivory", -3.42 - k * .03, -3.25, rad - .2, rad, .03, 18, Matrix.Translation((x, 0, z)))
            for y0 in (-2.75, .1, 2.0): hoop(ram, "Secondary", y0, y0 + .75, r - .2, r + .22, .1, 16, Matrix.Translation((x, 0, z)))
            for y0 in (2.35,):
                for k in range(8): an = TAU * (k + .5) / 8; e = Vector((math.cos(an), 0, math.sin(an))); stud(ram, Vector((x, y0, z)) + e * (r + .22), e, .18)
            spun(ram, "Secondary", (x, 2.65, z), (x, 3.55, z), [(0, r * 1.08), (.75, r * 1.05), (1, r * .9)], 20); hoop(ram, "Accent", 3.45, 3.75, r * .48, r * .72, .08, 20, Matrix.Translation((x, 0, z))); spun(ram, "Detail", (x, 3.5, z), (x, 4.1, z), [(0, r * .46), (.55, r * .44), (1, r * .3)], 4); [stud(ram, (x + math.cos(TAU * k / 8) * r * .82, 3.55, z + math.sin(TAU * k / 8) * r * .82), (0, 1, 0), .14) for k in range(8)]
            block(ram, "Accent", x - .5, x + .5, -1.6, -.6, z + sz * 1.25 - .25, z + sz * 1.25 + .45, .2)
            ram.loop("Accent", [(x + math.cos(TAU * k / 12) * .5, -1.1, z + sz * 2.0 + math.sin(TAU * k / 12) * .5) for k in range(12)], .18, 8)
            link(ram, (x, -1.1, z + sz * 2.1), (x + sx * .35, -.2, sz * 6.55), 4, .55, .2, "Detail")
            link(ram, (x + sx * 1.35, 1.2, z), (sx * 9.3, .5, sz * 6.3), 5, .42, .15, "Secondary", .15)
            block(p, "Accent", x + sx * .35 - .7, x + sx * .35 + .7, -.9, .75, sz * 6.55 - .4, sz * 6.55 + .4, .2); stud(p, (x + sx * .35, .75, sz * 6.55), (0, 1, 0), .32, "Detail")
            block(p, "Accent", sx * 9.3 - .45, sx * 9.3 + .45, -.3, .95, sz * 6.3 - .45, sz * 6.3 + .45, .2)
    # ---- the head: a forged collar, a glowing bed, nine blunt pyramids with light between them
    head = b.node("head")
    block(head, "Secondary", -5.2, 5.2, 1.7, 2.7, -5.4, 5.4, .55)
    for z in (-5.0, 5.0):
        for x in (-4.9, 4.9): stud(head, (x, 2.7, z), (0, 1, 0), .34, "Gold")
    def sq(a, y, cx, cz): return [(cx - a, y, cz - a), (cx + a, y, cz - a), (cx + a, y, cz + a), (cx - a, y, cz + a)]
    def rough(q, cx, cz, n=7):
        """A hot stone with a knobbly face, fine enough to carry its dark spots."""
        prof = [(1.28, 2.65), (1.42, 2.8), (1.42, 3.0), (1.12, 3.2), (.99, 3.5), (.86, 3.8), (.73, 4.1), (.6, 4.4), (.46, 4.72), (.34, 4.95), (.1, 5.04)]
        corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        rings = []
        for a, y in prof:
            ring_ = []
            for k in range(4):
                (ax, az), (bx, bz) = corners[k], corners[(k + 1) % 4]
                for i in range(n):
                    t = i / n
                    at = Vector((cx + a * (ax + (bx - ax) * t), y, cz + a * (az + (bz - az) * t)))
                    bump = .13 * noise.noise(at * 2.3) if y > 3.1 else 0
                    ring_.append((at.x + bump * (ax + bx) / 2, at.y + bump * .5, at.z + bump * (az + bz) / 2))
            rings.append(ring_)
        q.loft("Glow", FLAT, rings)
    for ix in (-1, 0, 1):
        for iz in (-1, 0, 1):
            x, z = ix * 3.2, iz * 3.3
            hot = "Glow" if ix and iz else "Secondary"
            if hot == "Glow":
                rough(head, x, z)
            else:
                head.loft(hot, FLAT, [sq(1.28, 2.65, x, z), sq(1.42, 2.8, x, z), sq(1.42, 3.0, x, z), sq(1.12, 3.2, x, z), sq(.46, 4.72, x, z), sq(.36, 4.85, x, z)])
                head.loft("Detail", FLAT, [sq(.52, 4.65, x, z), sq(.5, 4.86, x, z), sq(.32, 5.0, x, z)])
            for dx, dz in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)): stud(head, (x + dx, 3.0, z + dz), (0, 1, 0), .15)
    hb = b.node("seams"); hb.slab("Glow", frame((0, 2.62, 0), X, Z) if False else Matrix.Translation((0, 0, -4.9)), box(-4.7, 2.55, 4.7, 2.84), 9.8, .05)
    # brass frame of the head, with big rivets, and iron cheek straps reaching back over the logs
    for s in (1, -1):
        block(head, "Accent", -5.55, 5.55, 1.75, 2.6, s * 5.45 - .3, s * 5.45 + .3, .15); block(head, "Accent", s * 5.3 - .3, s * 5.3 + .3, 1.75, 2.6, -5.2, 5.2, .15)
        for k in range(9): u = -4.6 + k * 1.15; stud(head, (u, 2.18, s * 5.75), (0, 0, s), .22, "Gold"); stud(head, (s * 5.6, 2.18, u), (s, 0, 0), .22, "Gold")
        for x in (-3.1, 0, 3.1):
            block(head, "Secondary", x - .5, x + .5, -.2, 2.0, s * 5.05 - .2, s * 5.05 + .2, .1); stud(head, (x, .3, s * 5.25), (0, 0, s), .26); stud(head, (x, 1.3, s * 5.25), (0, 0, s), .26)
        for z in (-3.15, 0, 3.15):
            block(head, "Secondary", s * 5.0 - .2, s * 5.0 + .2, -.05, 2.0, z - .45, z + .45, .1); stud(head, (s * 5.2, 1.0, z), (s, 0, 0), .24)
    for q_ in (head, hb):
        for bm in q_.mesh.values():
            for v in bm.verts: v.co.x *= .96
    # ---- the frame: two oak posts, two oak beams, iron shoes, braces, brass caps
    for s in (1, -1):
        block(p, "Foam", s * 10.25 - 1.0, s * 10.25 + 1.0, -2.3, .7, -6.3, 6.3, .3)
        block(p, "Copper", -10.6, 10.6, -2.5, .5, s * 7.15 - .75, s * 7.15 + .75, .3)
        for x in (-6.8, -2.6, 2.6, 6.8):
            block(p, "Secondary", x - .45, x + .45, -2.65, .65, s * 7.15 - .92, s * 7.15 + .92, .15)
            for y in (-1.8, -.2): stud(p, (x, y, s * 8.07), (0, 0, s), .24)
            for z in (-.4, .4): stud(p, (x, .65, s * 7.15 + z), (0, 1, 0), .2, "Gold")
        for k in range(9):
            x0 = rr.uniform(-9, 7); z = s * 7.15 + rr.uniform(-.5, .5); pipe(p, "Hardware", [(x0, .52, z), (x0 + rr.uniform(.8, 1.8), .52, z + rr.uniform(-.08, .08))], .04, 4, 1)
        for t in (1, -1):
            # corner shoe: iron box with a brass cap and a blunt spike that hits after the head
            c = Vector((s * 10.55, -.8, t * 6.95)); block(p, "Secondary", c.x - 1.45, c.x + 1.45, -2.8, 1.0, c.z - 1.05, c.z + 1.05, .35)
            p.loft("Secondary", FLAT, [sq(.95, 1.0, c.x, c.z), sq(.9, 1.4, c.x, c.z), sq(.38, 2.75, c.x, c.z)]); p.loft("Accent", FLAT, [sq(.44, 2.6, c.x, c.z), sq(.3, 3.0, c.x, c.z), sq(.14, 3.1, c.x, c.z)])
            for dx in (-1.05, 1.05):
                for dz in (-.68, .68): stud(p, (c.x + dx, 1.0, c.z + dz), (0, 1, 0), .2, "Gold")
            block(p, "Accent", c.x - 1.25, c.x + 1.25, -2.4, .6, c.z + t * 1.0 - .16, c.z + t * 1.0 + .16, .15)
            # a brace in the corner
            pipe(p, "Secondary", [(s * 9.4, -2.0, t * 3.6), (s * 6.0, -2.0, t * 6.6)], .42, 8, 1)
            for q_ in ((s * 9.4, -2.0, t * 3.6), (s * 6.0, -2.0, t * 6.6)): spun(p, "Secondary", (q_[0], -2.6, q_[2]), (q_[0], -1.45, q_[2]), [(0, .65), (1, .55)], 12); stud(p, (q_[0], -1.45, q_[2]), (0, 1, 0), .3)
        # iron straps round the post
        for z in (-4.6, -1.4, 1.4, 4.6):
            block(p, "Secondary", s * 10.25 - 1.15, s * 10.25 + 1.15, -2.45, .85, z - .35, z + .35, .15)
            for dx in (-.65, .65): stud(p, (s * 10.25 + dx, .85, z), (0, 1, 0), .2)
            stud(p, (s * 11.4, -.8, z), (s, 0, 0), .25)
        # a mantlet of planks on the outer side of the post, iron bound
        for k, z in enumerate((-4.0, -2.0, 0.0, 2.0, 4.0)):
            block(p, "Foam", s * 11.55 - .28, s * 11.55 + .28, -2.2 + .12 * (k % 2), .9 - .1 * (k % 3), z - .93, z + .93, .12); stud(p, (s * 11.83, .25, z), (s, 0, 0), .18); stud(p, (s * 11.83, -1.6, z), (s, 0, 0), .18)
        for y in (-1.0, .45): block(p, "Secondary", s * 11.9 - .12, s * 11.9 + .12, y - .2, y + .2, -5.0, 5.0, .06)
        # the winch wheel on the post: brass gear with spokes, turning
        at = Vector((s * 10.25, 1.35, -3.0 * 1)); g = b.node("gear" + ("R" if s > 0 else "L"), at)
        hoop(g, "Accent", -.3, .3, 1.15, 1.6, .1, 36)
        for i in range(16):
            a = TAU * i / 16; g.loft("Accent", FLAT, [[(math.cos(a + da) * r_, y, math.sin(a + da) * r_) for da, r_ in ((-.13, 1.55), (.13, 1.55), (.07, 2.02), (-.07, 2.02))] for y in (-.24, .24)])
        for i in range(4): a = TAU * i / 4; pipe(g, "Gold", [(0, 0, 0), (math.cos(a) * 1.3, 0, math.sin(a) * 1.3)], .2, 8, 1); stud(g, (math.cos(a) * 1.38, .3, math.sin(a) * 1.38), (0, 1, 0), .16, "Gold")
        spun(g, "Secondary", (0, -.45, 0), (0, .55, 0), [(0, .65), (.6, .65), (.7, .45), (1, .35)], 16); spun(g, "Gold", (0, .5, 0), (0, .85, 0), [(0, .3), (1, .18)], 6)
        spun(p, "Secondary", at - Vector((0, .9, 0)), at - Vector((0, .3, 0)), [(0, .9), (1, .75)], 16)
        p.slab("Secondary", frame((s * 10.25 - .25, 1.7, -.95), X, Z), [(0, .5), (.2, -.45), (.5, .55)], .35, .05); stud(p, (s * 10.25, 1.7, -.4), (0, 1, 0), .3)
        # a brass shield with a gate key, on the post above the wheel
        f = frame((s * 10.25, .9, 2.9), (-1, 0, 0), Z); p.slab("Accent", f, [(-.95, 1.3), (-.95, -.2), (0, -1.45), (.95, -.2), (.95, 1.3)], .35, .1); p.slab("Red", f @ Matrix.Translation((0, 0, .32)), [(-.68, 1.05), (-.68, -.12), (0, -1.05), (.68, -.12), (.68, 1.05)], .12, .03)
        p.loop("Gold", [(s * 10.25 + math.cos(TAU * k / 10) * .28, 1.4, 3.4 + math.sin(TAU * k / 10) * .28) for k in range(10)], .09, 6); pipe(p, "Gold", [(s * 10.25, 1.4, 3.1), (s * 10.25, 1.4, 2.2)], .09, 6, 1); pipe(p, "Gold", [(s * 10.25, 1.4, 2.35), (s * 10.55, 1.4, 2.35)], .09, 6, 1)
    # ---- behind: the thrust block, buffer springs and the back frame that joins the mech
    for x in (-3.05, 3.05):
        for z in (-3.15, 3.15): spring(p, (x, -3.95, z), (x, -3.2, z), .8, 2.0, .17, "Detail", "Hardware")
    for x in (-6.4, 6.4): block(p, "Secondary", x - .6, x + .6, -4.0, -2.8, -6.6, 6.6, .2)
    for z in (-6.0, -3.15, 3.15, 6.0):
        block(p, "Hardware", -10.0, 10.0, -3.9, -3.3, z - .4, z + .4, .15)
        for x in (-9.3, -6.4, -1.5, 1.5, 6.4, 9.3): stud(p, (x, -3.9, z), (0, -1, 0), .26)
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 6.4, -3.5, -5.6), (s * 10.0, -2.4, 0), (s * 6.4, -3.5, 5.6)], .4, 8, 1)
        for z in (-4.6, 4.6): pipe(p, "Secondary", [(s * 10.0, -2.2, z), (s * 6.8, -3.5, z)], .45, 8, 1)
    # the lintel: a small hood over the head, and a sill under it, both bolted iron
    for s in (1, -1):
        for x in (-4.3, 0, 4.3):
            block(p, "Secondary", x - .35, x + .35, -1.6, .2, s * 6.25 - .35, s * 6.25 + .35, .12)
            spun(p, "Accent", (x, -.7, s * 6.4), (x, -.7, s * 5.85), [(0, .5), (1, .4)], 12)
    b.shine = dict(Primary=(.05, .6), Copper=(.05, .62), Foam=(.05, .62), Ivory=(.05, .55), Secondary=(.75, .42), Accent=(.9, .3), Gold=(.95, .26), Detail=(.85, .4), Hardware=(.6, .5), Red=(.3, .4))
    chips(p, 30, 2, "Secondary", .6); chips(p, 20, 6, "Copper", .8)


    return b
