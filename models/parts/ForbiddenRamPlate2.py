"""Dead Stop: the second Forbidden ram plate. A clockwork behind a toothed jaw: gears that tick around a dial with a coiled spring.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/ram-clock.md). It is a showpiece: its
gears, hands and jaw have bones, which src/shared/RamClock.luau moves."""

import math

import bmesh
from mathutils import Matrix, Vector

from kit.block import BACK, FRONT, on
from kit.kit import box, frame, inset
from kit.moving import gear, ring
from kit.panel import pad
from parts.ForbiddenThruster2 import Showpiece, block, low_model, nut, poly_at

GRADE = "Forbidden"
# Iron, gold for all clockwork (brass and copper are shades of it), crimson enamel, dark steel, and pale steel for small pieces.
# The gold and the iron are redder than they should look, because the blue sky of the arena takes that away again.
COLORS = ("#6b4646", "#ee8c3c", "#8c0f2e", "#2e262e", "#8a828c")
GLOW = "#ff0a5a"
SIZE = (24, 8, 16)
BRASS, COPPER = (0.8, 0.62, 0.42), (0.52, 0.24, 0.24)

# The gears: name, where, how far in front of the middle, radius, teeth, shade. The same places are in RamClock.luau.
# tests/ramClock.luau turns them by a whole tooth and checks that no two touch.
BACK_ROW, FRONT_ROW = -2.5, -1.62
GEARS = [("Main", 0, 0, BACK_ROW, 5.3, 30, BRASS), ("Left", -8.15, 0, BACK_ROW, 3.3, 18, COPPER), ("Right", 8.15, 0, BACK_ROW, 3.3, 18, COPPER)]
GEARS += [("SmallLeft", -8.15, 0, FRONT_ROW, 2.45, 16, (1, 1, 1)), ("SmallRight", 8.15, 0, FRONT_ROW, 2.45, 16, (1, 1, 1))]
CORNERS = {"TopLeft": (-5.3, 5.3), "TopRight": (5.3, 5.3), "LowLeft": (-5.3, -5.3), "LowRight": (5.3, -5.3)}
GEARS += [(name, x, y, BACK_ROW, 2.55, 14, (1, 1, 1)) for name, (x, y) in CORNERS.items()]
DIAL, JAW = -0.95, -1.0


def turned_by(x, y, teeth):
    """How far a small gear is turned, so that its teeth sit in the gaps of the big one."""
    if x == 0 and y == 0:
        return 0
    way = math.atan2(y, x)
    return way + math.pi + way * 30 / teeth + math.pi / teeth


def at(x, y, front):
    """A spot seen from the front, x to the right and y up, in Blender's axes."""
    return tuple(on(FRONT, front) @ Vector((x, y, 0)))


PLACES = {name: at(x, y, z) for name, x, y, z, *_ in GEARS}
PLACES.update({"Spring": at(0, 0, DIAL), "Hour": at(0, 0, DIAL), "Minute": at(0, 0, DIAL), "Jaw": at(0, 0, JAW)})


def arc(r, a, b, n):
    return [(r * math.cos(a + (b - a) * i / n), r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def flipped(outline):
    """The same outline upside down, still counterclockwise."""
    return [(x, -y) for x, y in reversed(outline)]


def low_gear(p, place, r, teeth, deep, tooth, spokes, seen=True):
    """The gear of the kit for the light model: the same teeth, one point on its inner edge for each of them, and no soft edges.
    `seen` says whether anybody can look at its back."""
    bm, step = p.mesh["Secondary"], math.tau / teeth
    rim = r - tooth - r * 0.16
    outer = [((i + a) * step, r - tooth * (1 - out)) for i in range(teeth) for a, out in ((-0.30, 0), (-0.17, 1), (0.17, 1), (0.30, 0))]
    inner = [((i - 0.5) * step, rim) for i in range(teeth)]

    def points(line, z):
        return [bm.verts.new(place @ Vector((math.cos(a) * q, math.sin(a) * q, z))) for a, q in line]

    low, high, under, over = points(outer, 0), points(outer, deep), points(inner, 0), points(inner, deep)
    n = len(outer)
    for i in range(n):
        bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
    for i in range(teeth):
        k = (i + 1) % teeth
        bm.faces.new((under[i], over[i], over[k], under[k]))
        bm.faces.new((over[i], *high[4 * i : 4 * i + 4], over[k]))
        bm.faces.new((over[k], high[4 * i + 3], high[(4 * i + 4) % n]))
        if seen:
            bm.faces.new((under[k], *reversed(low[4 * i : 4 * i + 4]), under[i]))
            bm.faces.new((low[(4 * i + 4) % n], low[4 * i + 3], under[k]))
    hub = r * 0.26
    for i in range(spokes):
        arm = [(hub * 0.8, -r * 0.09), (rim + 0.08, -r * 0.055), (rim + 0.08, r * 0.055), (hub * 0.8, r * 0.09)]
        p.loft("Secondary", place @ Matrix.Rotation(math.tau * (i + 0.5) / spokes, 4, "Z"), [poly_at(z, arm) for z in (0, deep * 0.72)])
    p.turned("Secondary", place @ Vector((0, 0, deep * 0.5)), place @ Vector((0, 0, deep + 0.12)), [(0, hub), (0.7, hub), (1, hub * 0.8)], 10)


def circle(p, channel, place, outer, inner, low, high, sides, soft):
    """A flat ring. The light model gets it without soft edges and without its hidden side."""
    if not p.far:
        ring(p, channel, place, outer, inner, low, high, sides, soft)
        return
    turns = [math.tau * i / sides for i in range(sides)]
    p.loft(channel, place, [[(math.cos(a) * r, math.sin(a) * r, z) for a in turns] for r, z in ((outer, low), (outer, high), (inner, high), (inner, low))], caps=False)


def dial(p):
    face = on(FRONT, DIAL)
    p.turned("Hardware", face @ Vector((0, 0, -0.75)), face @ Vector((0, 0, 0)), [(0, 4.5), (1, 4.45)] if p.far else [(0, 4.5), (0.9, 4.5), (1, 4.35)], 24 if p.far else 36)
    circle(p, "Secondary", face, 4.66, 4.3, -0.5, 0.32, 32 if p.far else 40, 0.12)
    for outer, inner in ((4.22, 4.1), (3.16, 3.07)):
        circle(p, "Glow", face, outer, inner, 0, 0.07, 32 if p.far else 48, 0.02)
    for i in range(60):
        turn = face @ Matrix.Rotation(math.tau * i / 60, 4, "Z")
        wide = 0.05 if i % 5 else 0.085
        p.loft("Glow", turn, [poly_at(z, box(-wide, 3.88 if i % 5 else 3.8, wide, 4.06)) for z in (0, 0.07)])
    # The hours are strokes, as many as on the approved dial: three at the top, then one, two, three around.
    for hour in range(12):
        turn, strokes = face @ Matrix.Rotation(-math.tau * hour / 12, 4, "Z"), 1 + hour % 3 if hour else 3
        for k in range(strokes):
            x = (k - (strokes - 1) / 2) * 0.21
            p.loft("Glow", turn, [poly_at(z, box(x - 0.05, 3.3, x + 0.05, 3.72)) for z in (0, 0.07)])


def spring(p):
    """A flat coil of three turns."""
    face, n, wide = on(FRONT, DIAL), 54 if p.far else 66, 0.13
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a, r = t * 3 * math.tau, 0.75 + t * 2.1
        outer.append((math.cos(a) * (r + wide), math.sin(a) * (r + wide)))
        inner.append((math.cos(a) * (r - wide), math.sin(a) * (r - wide)))
    rings = [[(*inner[i], 0), (*outer[i], 0), (*outer[i], 0.1), (*inner[i], 0.1)] for i in range(n + 1)]
    p.loft("Glow", face, rings)


def hand(p, long, wide, high, turn=0.0):
    blade = [(-wide, -0.9), (wide, -0.9), (wide * 0.8, long * 0.55), (wide * 1.9, long * 0.68), (0, long), (-wide * 1.9, long * 0.68), (-wide * 0.8, long * 0.55)]
    place = on(FRONT, DIAL + high) @ Matrix.Rotation(turn, 4, "Z")
    if p.far:
        block(p, "Secondary", place, blade, 0.18)
    else:
        p.slab("Secondary", place, blade, 0.18, 0.05, both=True)


DEEP = 1.05  # the frame of the jaw


def facing(x, y, z, way):
    """A plane in the axes of a face that looks along one of them: "+x", "-x", "+y" or "-y"."""
    u, v = {"+x": ((0, 1, 0), (0, 0, 1)), "-x": ((0, 0, 1), (0, 1, 0)), "+y": ((0, 0, 1), (1, 0, 0)), "-y": ((1, 0, 0), (0, 0, 1))}[way]
    return frame((x, y, z), u, v)


def tooth(p, x, s, low, high, long):
    """One tooth of the jaw, a tool that can be changed: a square socket with a pin on each side, a neck, and a wedge of gold whose
    tip is worn flat. It leans toward the middle, and `s` is 1 above and -1 below."""
    place, half, cut = on(FRONT, JAW + DEEP - 0.05), 1.15, 0.0 if p.far else 0.24
    tip, side = (x, s * (low + (high - low) * 0.22)), sorted((s * low, s * high))
    base = box(x - half, side[0], x + half, side[1], cut)

    def shrunk(k, z, slant=0.0):
        return [(tip[0] + (px - tip[0]) * k, tip[1] + (py - tip[1]) * k, z - slant * max(0, s * (py - tip[1]))) for px, py in base]

    middle = [(x + (px - x) * 0.76, sum(side) / 2 + (py - sum(side) / 2) * 0.72) for px, py in box(x - half, side[0], x + half, side[1])]
    with p.on_bone("Jaw", BRASS):
        p.loft("Secondary", place, [shrunk(1, 0.1), shrunk(1, 0.56)] if p.far else [shrunk(1, 0.1), shrunk(1, 0.5), shrunk(0.93, 0.62)])
    with p.on_bone("Jaw"):
        p.loft("Hardware", place, [poly_at(z, middle) for z in (0.5, 1.02)])
        p.loft("Secondary", place, [shrunk(0.86, 0.94), shrunk(0.86, 1.12), shrunk(0.29, long - 0.36), shrunk(0.2, long - 0.08, 0.16)])
        # Where the gold is worn off.
        p.loft("Detail", place, [shrunk(0.185, long - 0.14, 0.16), shrunk(0.165, long, 0.16)])
        for way in ("+x", "-x"):
            nut(p, place @ facing(x + (half if way == "+x" else -half), sum(side) / 2, 0.38, way), 0, 0, 0.19)
        if not p.far:
            nut(p, place @ facing(x, s * high, 0.36, "+y" if s > 0 else "-y"), 0, 0, 0.17)


def jaw(p):
    """The plate that hits: two bars with a round window between them, two ends, and teeth of gold along both edges."""
    face, start, n = on(FRONT, JAW), math.asin(3.7 / 5.35), 10 if p.far else 14
    front = on(FRONT, JAW + DEEP)
    window = arc(5.35, start, math.pi - start, n)
    top = [(11.7, 2.95), (11.7, 5.2), (9.5, 7.4), (2.2, 7.4), (1.2, 6.75), (-1.2, 6.75), (-2.2, 7.4), (-9.5, 7.4), (-11.7, 5.2), (-11.7, 2.95), (-9.7, 2.95), (-8.9, 3.7)]
    top += [*reversed(window), (8.9, 3.7), (9.7, 2.95)]
    # The strip that the teeth sit on takes the wear, like the bolted edge of a bulldozer's blade.
    low = math.asin(3.95 / 6.05)
    strip = [(9.6, 3.95), (9.8, 4.3), (10.95, 4.3), (10.95, 6.75), (10.3, 7.48), (-10.3, 7.48), (-10.95, 6.75), (-10.95, 4.3), (-9.8, 4.3), (-9.6, 3.95)]
    strip += arc(6.05, math.pi - low, low, n)
    for up in (True, False):
        turned = (lambda o: o) if up else flipped
        s = 1 if up else -1
        p.slab("Primary", face, turned(top), DEEP, 0.16, both=not p.far)
        p.slab("Hardware", on(FRONT, JAW + DEEP - 0.25), turned(strip), 0.42, 0.08)
        block(p, "Secondary", on(FRONT, JAW + DEEP - 0.1), turned(arc(5.95, start - 0.08, math.pi - start + 0.08, n + 2) + arc(5.42, math.pi - start + 0.04, start - 0.04, n + 2)), 0.34, 0.08)
        block(p, "Glow", on(FRONT, JAW + DEEP - 0.25), turned(arc(5.42, start, math.pi - start, n + 2) + arc(5.26, math.pi - start, start, n + 2)), 0.4, 0.03)
        for x in (-7.4, 7.4):
            block(p, "Glow", face, box(x - 1.45, min(s * 3.6, s * 3.8), x + 1.45, max(s * 3.6, s * 3.8)), DEEP + 0.08, 0.03)
        for side in (-1, 1):
            # The bolts of the strip in two rows, and the same strip on the edge of the frame, where one sees it from above.
            for x, y in ((3.75, 5.45), (5.0, 5.45), (5.5, 4.28), (6.7, 4.28), (7.9, 4.28), (9.1, 4.28)):
                nut(p, front @ Matrix.Translation((0, 0, 0.17)), side * x, s * y, 0.2)
            edge = face @ facing(side * 5.9, s * 7.36, DEEP / 2 - 0.12, "+y" if up else "-y")
            block(p, "Hardware", edge, box(-0.33, -3.35, 0.33, 3.35, 0.0) if up else box(-3.35, -0.33, 3.35, 0.33), 0.2, 0.06)
            for k in range(3):
                along = (k - 1) * 2.7
                nut(p, edge @ Matrix.Translation((0, 0, 0.2)), 0 if up else along, along if up else 0, 0.17)
        for i in range(8):
            middle = abs(i - 3.5)
            tooth(p, (i - 3.5) * 2.75, s, *((6.05, 7.5) if middle < 2 else (4.6, 7.25)), (3.66, 3.52, 3.0, 2.35)[int(middle)])
    for x in (-1, 1):
        mirrored = lambda o: [(x * a, b) for a, b in (o if x > 0 else reversed(o))]
        p.slab("Primary", face, box(min(x * 9.7, x * 11.7), -3.0, max(x * 9.7, x * 11.7), 3.0, 0.05), DEEP, 0.16, both=not p.far)
        for s in (1, -1):
            plate = [(10.0, 0.25), (11.35, 0.25), (11.35, 3.3), (10.0, 4.0)]
            outline = [(x * a, s * b) for a, b in plate]
            outline = outline if x * s > 0 else outline[::-1]
            block(p, "Accent", on(FRONT, JAW + DEEP - 0.02), outline, 0.36, 0.1)
            with p.on_bone("Jaw", BRASS):
                # A lip around the enamel, and a bracket around each corner of the frame, with a flap on its front.
                p.band("Secondary", front, outline, -0.17, 0.05, 0, 0.45)
                bent = [(11.66, 2.05), (11.84, 2.05), (11.84, 5.27), (9.98, 7.13), (9.83, 7.02), (11.66, 5.18)]
                flap = [(11.02, 4.42), (11.8, 4.05), (11.8, 5.22), (11.02, 6.0)]
                flat = lambda o: mirrored(o) if s > 0 else flipped(mirrored(o))
                block(p, "Secondary", face, flat(bent), DEEP + 0.12, 0.05, 0.12)
                block(p, "Secondary", front, flat(flap), 0.22, 0.06, -0.05)
            for a, b in ((11.4, 4.62), (11.35, 5.28)):
                nut(p, front @ Matrix.Translation((0, 0, 0.21)), x * a, s * b, 0.16)
            for b in (2.5, 3.5, 4.5):
                nut(p, face @ facing(x * 11.84, s * b, DEEP / 2 + 0.05, "+x" if x > 0 else "-x"), 0, 0, 0.13)


BODY = [(-10.8, -4.8), (-8.7, -6.8), (8.7, -6.8), (10.8, -4.8), (10.8, 4.8), (8.7, 6.8), (-8.7, 6.8), (-10.8, 4.8)]


def back(p):
    """The side that joins the mech. Around the pad: a rim in two steps, four ribs, two bolted covers, and the end of every axle in its
    bearing. Nothing reaches past the pad, so it stays flat to the mech."""
    if p.far:
        steps = [(-1.0, 2.8), (-0.55, 3.5), (-0.15, 3.5), (0, 3.36), (0, 2.52), (-0.4, 2.42), (-0.4, 1.85), (0, 1.75)]
        p.turned("Hardware", (0, -3.0, 0), (0, -4.0, 0), [(z + 1, r) for z, r in steps], 14)
    else:
        pad(p, on(BACK, 4.0), 3.5, 1.0)
    face = on(BACK, 3.5)
    with p.on_bone(shade=BRASS):
        circle(p, "Secondary", face, 2.4, 1.98, 0.0, 0.26, 14 if p.far else 24, 0.05)
    if p.far:
        for channel, outer, inner, high in (("Primary", 0.1, 0.55, 0.26), ("Hardware", 0.5, 0.9, 0.13)):
            edges = [[(q.x, q.y, z) for q in inset(BODY, d)] for d, z in ((outer, -0.05), (outer, high), (inner, high), (inner, -0.05))]
            p.loft(channel, face, edges, caps=False)
    else:
        p.band("Primary", face, BODY, 0.1, 0.55, 0, 0.26)
        p.band("Hardware", face, BODY, 0.5, 0.9, 0, 0.13)
        for x, y in ((0, 6.47), (3.4, 6.47), (6.8, 6.47), (9.52, 5.55), (10.47, 2.4)):
            for a, b in {(x, y), (-x, y), (x, -y), (-x, -y)}:
                nut(p, face @ Matrix.Translation((0, 0, 0.26)), a, b, 0.16)
    for turn in range(4):
        rib = face @ Matrix.Rotation(math.tau * (turn + 0.5) / 4, 4, "Z")
        block(p, "Primary", rib, [(3.3, -0.5), (6.8, -0.3), (6.8, 0.3), (3.3, 0.5)], 0.32, 0.1, -0.05)
    for x, y, r in ((8.15, 0, 1.35), (-8.15, 0, 1.35), *((x, y, 0.95) for x, y in CORNERS.values())):
        m = face @ Matrix.Translation((x, y, 0))
        a, b, n = m @ Vector((0, 0, 0)), m @ Vector((0, 0, 1)), 10 if p.far else 14 if r > 1 else 10
        p.turned("Hardware", a, b, [(-0.05, r), (0.3, r * 0.97)] if p.far else [(-0.05, r), (0.24, r), (0.3, r * 0.94), (0.3, r * 0.7), (0.2, r * 0.66)], n)
        with p.on_bone(shade=BRASS):
            p.turned("Secondary", a, b, [(0.1, r * 0.64), (0.38, r * 0.6)] if p.far else [(0.1, r * 0.64), (0.38, r * 0.6), (0.38, r * 0.42), (0.28, r * 0.4)], n)
        p.turned("Detail", a, b, [(0.2, r * 0.34), (0.45, r * 0.3)] if p.far else [(0.2, r * 0.36), (0.42, r * 0.36), (0.46, r * 0.3)], 6 if p.far else 10)
        if not p.far:
            for i in range(6 if r > 1 else 4):
                turn = math.tau * (i + 0.5) / (6 if r > 1 else 4)
                nut(p, m @ Matrix.Translation((0, 0, 0.3)), math.cos(turn) * r * 0.82, math.sin(turn) * r * 0.82, 0.12)
    for s in (1, -1):
        # A cover with a raised middle, and slats over the hole between the pad and the bearing at the side.
        m = face if s > 0 else face @ Matrix.Rotation(math.pi, 4, "Z")
        block(p, "Primary", m, box(-3.5, 3.85, 3.5, 5.75, 0.35), 0.2, 0.07, -0.05)
        block(p, "Hardware", m, box(-2.75, 4.2, 2.75, 5.4, 0.2), 0.32, 0.07, 0.1)
        for x in (-3.1, 0, 3.1):
            for y in (4.03, 5.57):
                if x or not p.far:
                    nut(p, m @ Matrix.Translation((0, 0, 0.2)), x, y, 0.15)
        block(p, "Primary", m, box(4.05, -1.75, 6.45, 1.75, 0.25), 0.14, 0.05, -0.05)
        for i in range(4):
            block(p, "Hardware", m @ Matrix.Translation((5.25, (i - 1.5) * 0.76, 0.12)) @ Matrix.Rotation(0.32, 4, "X"), box(-0.95, -0.27, 0.95, 0.27), 0.16, 0.04, -0.06)


def build(far=False):
    p = Showpiece("ForbiddenRamPlate2", SIZE, PLACES, seed=5)
    p.far = far
    back(p)
    # The back plate that carries every axle.
    p.slab("Hardware", on(FRONT, -3.5), BODY, 0.85, 0.18, both=not far)
    if not far:
        p.band("Primary", on(FRONT, -3.5), BODY, 0.25, 0.85, 0.85, 0.16)
    for name, x, y, z, r, *_ in GEARS:
        if z == BACK_ROW:
            p.turned("Hardware", at(x, y, -2.8), at(x, y, z + 0.02), [(0, r * 0.36), (0.6, r * 0.36), (1, r * 0.3)], 8 if far else 12)
    for name, x, y, z, r, teeth, shade in GEARS:
        deep = 0.72 if z == BACK_ROW else 0.55
        with p.on_bone(name, shade):
            turn = 0 if z == FRONT_ROW else turned_by(x, y, teeth)
            hidden = name == "Main" or z == FRONT_ROW
            place, tooth_deep, spokes = on(FRONT, z, x=x, y=y) @ Matrix.Rotation(turn, 4, "Z"), r * 0.13 + 0.14, 6 if r > 3 else 5
            if far:
                # The big one covers its own back with the plate, and the two in front theirs with the gears behind them.
                low_gear(p, place, r, teeth, deep, tooth_deep, spokes, not hidden)
            else:
                gear(p, "Secondary", place, r, teeth, deep, tooth_deep, spokes)
                if hidden:
                    bm, away = p.mesh["Secondary"], place.inverted()
                    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all((away @ v.co).z < 0.01 for v in f.verts)], context="FACES")
        if name != "Main":
            nut(p, on(FRONT, z + deep + 0.1), x, y, r * 0.15)
    # The dial stands on the hub of the big gear, and the hands on the dial.
    dial(p)
    with p.on_bone("Spring"):
        spring(p)
    with p.on_bone("Hour"):
        hand(p, 2.4, 0.22, 0.2, -math.tau * 0.72)
    with p.on_bone("Minute"):
        hand(p, 3.6, 0.15, 0.42)
    p.turned("Secondary", at(0, 0, DIAL), at(0, 0, DIAL + 0.75), [(0, 0.5), (0.8, 0.44), (1, 0.3)], 12)
    # Four cylinders that push the jaw. Their rods move with it.
    for x in (-10.2, 10.2):
        for y in (-5.4, 5.4):
            x_in, y_in = x * 0.94, y * 0.96
            steps = [(0, 1.05), (0.2, 1.05), (0.26, 0.92), (0.8, 0.92), (0.86, 1.02), (1, 0.98)] if far else [(0, 0.95), (0.06, 1.05), (0.2, 1.05), (0.26, 0.92), (0.8, 0.92), (0.86, 1.02), (0.96, 1.02), (1, 0.9)]
            p.turned("Primary", at(x_in, y_in, -3.0), at(x_in, y_in, -1.5), steps, 10 if far else 12)
            p.turned("Glow", at(x_in, y_in, -1.86), at(x_in, y_in, -1.72), [(0, 0.98), (1, 0.98)], 10 if far else 12)
            with p.on_bone("Jaw"):
                p.turned("Detail", at(x_in, y_in, -2.4), at(x_in, y_in, JAW + 0.2), [(0, 0.5), (0.85, 0.5), (0.86, 0.7), (1, 0.7)], 6 if far else 10)
    with p.on_bone("Jaw"):
        jaw(p)
    return p


def light(objects):
    """What every mech carries. Nothing of it turns on a wall, so each channel stays one piece."""
    part = build(far=True)
    finish = part.finish

    def without_foot():
        made, removed = finish()
        for o in made:
            o.vertex_groups.clear()
        return made, removed

    part.finish = without_foot
    return low_model(objects, part)
