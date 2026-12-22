"""Point of No Return, set Event Horizon: a railgun around a black hole, with a broken ring of armor that turns around it.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older railguns. It is a showpiece:
src/shared/BlackHoleGun.luau has how it moves."""

import math
import random

import numpy as np
from mathutils import Matrix, Vector

from kit.bones import lighten, object_from
from kit.kit import Part, box, frame
from kit.moving import Moving
from kit.scratch import arc, rock
from kit.shell import KEEL, shell
from kit.skies import clouds

GRADE = "Forbidden"
# Dark violet steel, black steel for the hole, gold, black steel, and old gold.
COLORS = ("#34324a", "#07060c", "#c9a76a", "#0f1015", "#8c7448")
# The brightest light. Darker light is a little deeper too.
GLOW = "#cdb6ff"
SIZE = (10, 48, 10)
# The ring stands above and below the block, as in the approved preview. What gets hit is still the block.
STICKS_OUT = (0, 0, 6.7)

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# Where the hole is on the long axis and how big it is.
HOLE, RADIUS = -8.5, 3.0
HUB = Vector((0, HOLE, 0))
# The plane of the disc of light, tilted a little.
DISC = Matrix.Translation(HUB) @ Matrix.Rotation(-0.30, 4, "Y") @ Matrix.Rotation(0.12, 4, "X")
RING = 14
# Pieces of the ring that got loose, and how far out they hang.
LOOSE = {3: 0.25, 4: 0.9, 10: 0.35}
# The plates over and under the barrel, and beside it: where, how long, how wide.
OVER = ((4.3, 6.6, 2.1), (10.6, 5.6, 1.75), (16.0, 4.8, 1.4), (20.8, 4.4, 1.05))
BESIDE = ((5.0, 5.0, 1.15), (10.4, 4.4, 0.95), (15.2, 3.8, 0.75))
TAILS = 4


def shine(much):
    """How much of the paint is left, from 0 to 1 for the brightest."""
    s = np.clip(np.asarray(much, float), 0, 1)
    return np.stack([s**1.5, s**2.1, s], -1)


def on_ring(a):
    """The directions out and along the ring at this angle. It stands along the gun."""
    return Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))


def ring_place(i):
    a = TAU * i / RING
    out, _ = on_ring(a)
    gone = LOOSE.get(i, 0)
    return HUB + out * (0.2 + (0.12 if i % 2 else 0) + gone) + X * gone * 0.5 * (1 if i % 2 else -1)


def plate_places():
    """Where each plate of the barrel hangs: its middle, its length and width, its height, and the ways out and sideways."""
    made = []
    for s in (1, -1):
        for k, (y, long, wide) in enumerate(OVER):
            made.append((Vector((0, y, s * (3.0 + 0.03 * k))), long, wide, 1.35 - 0.16 * k, Z * s, X))
        for k, (y, long, wide) in enumerate(BESIDE):
            made.append((Vector((s * (2.9 + 0.1 * k), y, 0)), long, wide, 0.8 - 0.1 * k, X * s, Z))
    return made


def tail_places():
    made = []
    for i in range(TAILS):
        a = TAU * i / TAILS + math.pi / 4
        out = Vector((math.cos(a), 0, math.sin(a)))
        made.append((out * 2.4 + Y * -18.6, 9.0 if i < 2 else 7.6, 1.55, 1.3, out, Vector((-math.sin(a), 0, math.cos(a)))))
    return made


class Gun(Moving):
    """Has the light too: `lit` adds a mesh whose points glow by themselves."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.light = []

    def lit(self, points, faces, much, bone="Root", channel="Glow"):
        self.light.append((channel, points, faces, much, bone))

    def finish(self):
        for channel, points, faces, much, bone in self.light:
            n = len(points)
            colors = shine(much) if channel == "Glow" else np.ones((n, 3))
            self.glass.append(object_from(channel, points, faces, np.zeros((n, 1), int), np.ones((n, 1)), [bone], colors))
        return super().finish()

    def window(self, place, outline, seed, bone):
        """A window full of stars: violet clouds that get dark, and small bright points over them."""
        middle = Vector((sum(q[0] for q in outline) / len(outline), sum(q[1] for q in outline) / len(outline)))
        edge = []
        for i, a in enumerate(outline):
            a, b = Vector(a), Vector(outline[(i + 1) % len(outline)])
            cuts = max(1, round((b - a).length / 0.8))
            edge += [a.lerp(b, k / cuts) for k in range(cuts)]
        points, faces, n = [], [], len(edge)
        for share in (1, 0.66, 0.33):
            points += [place @ (middle + (q - middle) * share).to_3d() for q in edge]
        points.append(place @ middle.to_3d())
        for k in range(2):
            for i in range(n):
                j = (i + 1) % n
                faces += [(k * n + i, k * n + j, k * n + n + j), (k * n + i, k * n + n + j, k * n + n + i)]
        faces += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        at = np.array(points)
        sky = clouds(at[:, 0] * 0.9 + seed * 3.7, at[:, 1] * 0.9, at[:, 2] * 0.9)
        self.lit(points, faces, 0.10 + 0.75 * np.clip((sky - 0.45) * 3, 0, 1) ** 1.3, bone)
        dice = random.Random(seed)
        for _ in range(max(3, round(n / 3))):
            q = middle + (Vector(edge[dice.randrange(n)]) - middle) * dice.uniform(0.1, 0.8)
            r = dice.choice((0.035, 0.05, 0.09))
            spot = [place @ Vector((q.x + dx * r, q.y + dy * r, 0.03)) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            self.lit(spot, [(0, 1, 2), (0, 2, 3)], [1] * 4, bone)


def plate(p, bone, at, long, wide, high, out, side, seed):
    """A dark plate with a gold spine, and a window full of stars on both sides of it."""
    with p.on_bone(bone):
        shell(p, "Primary", [at - Y * long / 2, at, at + Y * long / 2], [(wide * 0.8, high * 0.8), (wide, high), (wide * 0.62, high * 0.6)], out, 0, 1, side, KEEL)
        p.slab("Accent", frame(at - side * 0.13 + out * high * 0.9 - Y * long * 0.4, side, Y), box(0, 0, 0.26, long * 0.74, 0.06), 0.22, 0.05)
        for s in (1, -1):
            outline = [(-long * 0.34, 0), (long * 0.30, 0), (long * 0.36, wide * 0.22), (long * 0.26, wide * 0.5), (-long * 0.30, wide * 0.5)]
            up = side * s * 0.82 - out * 0.62
            spot = at + side * s * wide * 0.22 + out * high * 0.70
            place = frame(spot, Y, up)
            if place.col[2].to_3d().dot(out) < 0:
                place, outline = frame(spot, -Y, up), [(-a, b) for a, b in outline][::-1]
            p.band("Accent", place, outline, -0.12, 0.06, 0.02, 0.22)
            p.window(place @ Matrix.Translation((0, 0, 0.13)), outline, seed + (s > 0), bone)


def hole(p):
    """The black hole. Two balls that are turned inside out glow around it, so there is a bright line around it from every side."""
    for r, much, channel in ((RADIUS, 0, "Secondary"), (RADIUS * 1.075, 1.0, "Glow"), (RADIUS * 1.2, 0.5, "Glow")):
        points, faces, sides, rows = [], [], 40, 20
        for k in range(rows + 1):
            b = math.pi * k / rows
            points += [HUB + Vector((math.sin(b) * math.cos(TAU * i / sides), math.sin(b) * math.sin(TAU * i / sides), math.cos(b))) * r for i in range(sides)]
        for k in range(rows):
            for i in range(sides):
                a, b = k * sides + i, k * sides + (i + 1) % sides
                faces += [(a, a + sides, b + sides)] if k < rows - 1 else []
                faces += [(a, b + sides, b)] if k else []
        if channel == "Glow":
            faces = [f[::-1] for f in faces]
        p.lit(points, faces, [much] * len(points), "Root", channel)


def swirl(p, inner, outer, start, turn, wide, much, bone, lift=0.0, steps=26):
    """A flat band of light that runs into the hole along a spiral, seen from above and below. It is dark and thin at its outer end."""
    points, shades, faces = [], [], []
    for i in range(steps + 1):
        u = i / steps
        a = start + turn * (0.6 * u + 0.4 * u * u)
        r = outer + (inner - outer) * u**0.8
        half = wide * (0.15 + 0.85 * u) * (0.7 + 0.3 * math.sin(u * 11 + start * 3)) * min(1, (1 - u) * 6 + 0.35) / 2
        for w in (-half, half):
            points.append(DISC @ Vector((math.cos(a) * (r + w), math.sin(a) * (r + w), lift * (1 - u))))
            shades.append(much * (0.25 + 0.75 * u**1.2))
    n = len(points)
    for i in range(steps):
        a = 2 * i
        faces += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    # Both sides, because the game only draws the front of a triangle.
    p.lit(points + points, faces + [tuple(q + n for q in f[::-1]) for f in faces], shades + shades, bone)


def disc(p):
    """The light around the hole: two layers of bands that turn. The game adds the soft, wide light around them."""
    for i in range(12):
        swirl(p, RADIUS * 1.08, 5.05, TAU * i / 12, 2.6, 1.0, 1.0, "Disc", 0.05)
    for i in range(7):
        swirl(p, RADIUS * 1.25, 5.1, TAU * i / 7 + 0.3, 1.7, 0.5, 0.62, "Disc", 0.3)
    # A thin line of light straight up and down, up to the ring. The game adds a soft one around it.
    up = (DISC.to_3x3() @ Z).normalized()
    for s in (1, -1):
        points, shades, faces = [], [], []
        for i in range(9):
            u = i / 8
            for k in range(4):
                a = TAU * k / 4
                side = X * math.cos(a) + Y * math.sin(a)
                points.append(HUB + up * s * (RADIUS * 0.98 + 4.0 * u) + side * 0.13 * (1 - u) ** 0.7)
                shades.append(0.95 - 0.75 * u)
        for i in range(8):
            for k in range(4):
                a, b = i * 4 + k, i * 4 + (k + 1) % 4
                f = [(a, b, b + 4), (a, b + 4, a + 4)]
                faces += f if s > 0 else [t[::-1] for t in f]
        p.lit(points, faces, shades, "Root")


def flow(p):
    """Light that runs down the barrel into the hole. It winds like a screw, so it runs when it turns."""
    for q in range(3):
        points, shades, faces, steps = [], [], [], 64
        for i in range(steps + 1):
            u = i / steps
            a = q * TAU / 3 + u * 11
            r = 0.75 * (1 - 0.3 * u)
            for k in range(3):
                b = TAU * k / 3
                at = r + 0.12 * math.cos(b) * min(1, u * 9, (1 - u) * 20 + 0.2)
                points.append(Vector((math.cos(a) * at, 23.4 - 21.9 * u + 0.15 * math.sin(b), math.sin(a) * at)))
                shades.append(0.78 + 0.22 * math.sin(u * 26 + q * 2))
        for i in range(steps):
            for k in range(3):
                a, b = i * 3 + k, i * 3 + (k + 1) % 3
                faces += [(a, b, b + 3), (a, b + 3, a + 3)]
        p.lit(points, faces, shades, "Flow")


def steel(p):
    """What stays still: the mount, the spear at the back, the two rails with their hoops, and the prongs of the muzzle."""
    p.turned("Hardware", (-5, 5, 0), (-1.0, 5, 0), [(0, 2.9), (0.16, 2.9), (0.2, 2.4), (0.6, 2.0), (1, 1.8)])
    p.turned("Hardware", (0, -23.6, 0), (0, -14.6, 0), [(0, 0.3), (0.08, 1.2), (0.24, 1.3), (0.26, 1.9), (0.4, 1.9), (0.42, 1.3), (0.6, 1.3), (0.62, 2.0), (0.8, 2.0), (0.9, 2.6), (1, 1.2)])
    p.turned("Hardware", (0, -2.9, 0), (0, 1.6, 0), [(0, 1.0), (0.12, 1.9), (0.3, 2.5), (0.75, 2.5), (0.85, 2.1), (1, 1.6)], 32)
    along_y = frame((0, 0, 0), X, -Z)
    for y, inner, outer, wide in ((-15.2, 1.3, 2.75, 0.6), (-1.35, 2.2, 2.75, 0.5)):
        arc(p, "Accent", inner, outer, 0, TAU, y - wide / 2, y + wide / 2, 0.12, 32, along_y)
    for y in (3.5, 9.5, 15.5, 21):
        arc(p, "Hardware", 1.9, 2.3, 0, TAU, y - 0.3, y + 0.3, 0.12, 32, along_y)
        arc(p, "Accent", 2.22, 2.46, 0, TAU, y - 0.11, y + 0.11, 0.05, 32, along_y)
    for s in (1, -1):
        p.slab("Hardware", frame((-0.4, 1.0, s * 1.45 - 0.35), Z, X), box(0, 0, 0.7, 0.8, 0.16), 22.2, 0.1)
    for i in range(6):
        a = TAU * i / 6
        out = Vector((math.cos(a), 0, math.sin(a)))
        p.horn("Accent", [out * 2.0 + Y * 20.8, out * 2.75 + Y * 22.2, out * 1.9 + Y * 23.9], [0.32, 0.28, 0.04], 6, 0.6, (-math.sin(a), 0, math.cos(a)))
    with p.on_bone("Root", (0.35, 0.22, 0.8)):
        p.turned("Glow", (0, -20.0, 0), (0, -18.3, 0), [(0, 1.42), (1, 1.42)])
        for s in (1, -1):
            p.slab("Glow", frame((-0.16, 1.4, s * 1.06 - 0.06), Z, X), box(0, 0, 0.12, 0.32, 0.03), 21.6, 0.02)


def ring(p):
    """Fourteen pieces of armor around the hole. Every second one is bigger and has a spike, and all have windows on both sides."""
    half = TAU / RING / 2 - 0.035
    for i in range(RING):
        a, big, bone = TAU * i / RING, i % 2 == 0, f"Ring{i + 1}"
        place = Matrix.Translation(ring_place(i)) @ frame((0, 0, 0), Y, Z)
        top = 9.3 if big else 8.8
        out, along = on_ring(a)
        with p.on_bone(bone):
            arc(p, "Primary", 7.7, top, a - half, a + half, -0.95, 0.95, 0.35, 6, place)
            arc(p, "Accent", 7.45, 7.75, a - half * 0.92, a + half * 0.92, -0.55, 0.55, 0.1, 6, place)
            for s in (1, -1):
                arc(p, "Accent", top - 0.1, top + 0.12, a - half * 0.8, a + half * 0.8, s * 0.6 - 0.12, s * 0.6 + 0.12, 0.06, 6, place)
                # The window, with a gold line on its inner and outer edge.
                low, high = 8.0, top - 0.35
                arc(p, "Accent", low - 0.1, low + 0.02, a - half * 0.8, a + half * 0.8, s * 0.98 - 0.06, s * 0.98 + 0.06, 0.02, 6, place)
                arc(p, "Accent", high - 0.02, high + 0.1, a - half * 0.8, a + half * 0.8, s * 0.98 - 0.06, s * 0.98 + 0.06, 0.02, 6, place)
                turns = [a - half * 0.78 + half * 1.56 * k / 6 for k in range(7)]
                outline = [(math.cos(q) * low, math.sin(q) * low) for q in turns[::-1]] + [(math.cos(q) * high, math.sin(q) * high) for q in turns]
                if s < 0:
                    outline = [(x, -y) for x, y in outline][::-1]
                p.window(place @ (Matrix.Identity(4) if s > 0 else Matrix.Rotation(math.pi, 4, "X")) @ Matrix.Translation((0, 0, 0.985)), outline, 40 + 2 * i + (s > 0), bone)
            if big:
                spike = [(-0.7, 0), (0.7, 0), (0.3, 0.7), (0, 1.7), (-0.3, 0.7)]
                p.slab("Accent", frame(ring_place(i) + out * 9.15 - X * 0.26, along, out), spike, 0.52, 0.14, both=True)


def gimbal(p):
    """A thin gold hoop with marks on it, at a slant so that it stays clear of the mech."""
    place = Matrix.Translation(HUB) @ Matrix.Rotation(math.radians(48), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
    with p.on_bone("Gimbal"):
        arc(p, "Accent", 6.15, 6.5, 0, TAU, -0.17, 0.17, 0.08, 64, place)
        for i in range(24):
            a, long = TAU * i / 24, 0.8 if i % 6 == 0 else 0.35
            out = Vector((math.cos(a), math.sin(a), 0))
            mark = [(-0.12, 0), (0.12, 0), (0.05, long), (-0.05, long)]
            p.slab("Accent", place @ frame(out * 6.2 - Z * 0.1, (-out.y, out.x, 0), -out), mark, 0.2, 0.03)


def rocks(p):
    """Loose rocks that were pulled in. They hang around the ring and turn with it."""
    dice = random.Random(9)
    with p.on_bone("Ring"):
        for i in range(9):
            out, _ = on_ring(TAU * (i + 0.25) / 9)
            at = HUB + out * dice.uniform(9.7, 10.7) + X * dice.choice((-1, 1)) * dice.uniform(1.3, 3.2)
            size = dice.uniform(0.3, 0.7)
            turn = Matrix.Rotation(dice.uniform(0, 6), 4, "X") @ Matrix.Rotation(dice.uniform(0, 6), 4, "Y")
            rings = []
            for k in range(5):
                h = math.sin(math.pi * (k + 0.35) / 4.7)
                rings.append([(math.cos(TAU * q / 6) * size * h * dice.uniform(0.7, 1.1), math.sin(TAU * q / 6) * size * h * dice.uniform(0.7, 1.1), (k - 2) * size * 0.55) for q in range(6)])
            p.loft("Detail", Matrix.Translation(at) @ turn, rings)


def rubble():
    """The rocks around the hole, flat in the plane of its light. The game turns them."""
    p = Part("HoleRubble", (30, 30, 6), seed=5)
    p.bevel = 0
    dice = random.Random(40)
    for i in range(14):
        a, r = TAU * i / 14 + dice.uniform(0, 0.5), dice.uniform(10.5, 14.5)
        size = 0.35 + 0.75 * dice.random() ** 1.6
        at = Matrix.Translation((math.cos(a) * r, math.sin(a) * r, dice.uniform(-2.4, 2.4)))
        rock(p, "Primary", at, (size * 1.2, size, size * 0.85), 40 + i, 1)
    return p.finish()[0]


# What the game turns around the hole.
EFFECTS = {"HoleRubble": rubble}


def build():
    places = {"Disc": HUB, "Flow": (0, 0, 0), "Gimbal": HUB, "Ring": HUB}
    places |= {f"Ring{i + 1}": HUB for i in range(RING)}
    places |= {f"Plate{i + 1}": q[0] for i, q in enumerate(plate_places())}
    places |= {f"Tail{i + 1}": q[0] for i, q in enumerate(tail_places())}
    p = Gun("ForbiddenRailgun", SIZE, {k: tuple(v) for k, v in places.items()}, seed=12)
    steel(p)
    hole(p)
    disc(p)
    flow(p)
    ring(p)
    gimbal(p)
    rocks(p)
    for name, spots in (("Plate", plate_places()), ("Tail", tail_places())):
        for i, spot in enumerate(spots):
            plate(p, f"{name}{i + 1}", *spot, seed=100 + i * 2 + (60 if name == "Tail" else 0))
    return p


def light(objects):
    """What every mech carries. It looks right on every side of a mech, so nothing turns on a wall."""
    for o in objects:
        o.vertex_groups.clear()
    made = lighten(objects, {"Primary": 2600, "Secondary": 700, "Accent": 3600, "Hardware": 1200, "Glow": 5200, "Detail": 200})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(30))
    return made
