"""Cataclysm hover stabilizer, "Eye of the Storm" (Hurricane). A deep rippled ball of water held in an open cradle, inside two heavy
vane rings that turn against each other: weather fins below, wind cups above, and a ring of rain between them"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#1668b8",
    Secondary="#14305a",
    Accent="#e09142",
    Hardware="#171a22",
    Detail="#c9d4dc",
    Ivory="#e8f2f4",
    Gold="#eeb845",
    Foam="#bdf4ff",
)
MESHES = {
    "Primary.HaloA": [("fins*", None)],
    "Secondary.HaloB": [("cups*", None)],
    "Glow.LawA": [("rain*", None)],
    "Accent": [("*", ("Accent", "Gold", "Detail", "Ivory", "Primary", "Secondary"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8ff0ff"
PLAIN = 9000
# The middle of the water ball and how big it is.
EYE, R = Vector((0, 0, 0.55)), 3.3


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=64, turn=0.0):
    """A lathed ring around the mount axis from (z, r) points."""
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def vane_ring(q, z, deck, trim_, way):
    """A heavy ring with a toothed edge and short turbine vanes all around, tipped so that they would be pushed `way`."""
    zt(q, deck, [(z - 0.42, 3.85), (z - 0.42, 4.45), (z - 0.2, 4.65), (z + 0.2, 4.65), (z + 0.42, 4.45), (z + 0.42, 3.85)])
    for k in (-0.44, 0.44):
        zt(q, trim_, [(z + k - 0.08, 3.95), (z + k - 0.08, 4.45), (z + k + 0.08, 4.45), (z + k + 0.08, 3.95)])
    for i in range(20):
        a = TAU * i / 20
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        lean = (t * way + Vector((0, 0, 0.85))).normalized()
        o = e * 4.85 + Vector((0, 0, z))
        q.slab("Detail", face(o, lean, e, lean.cross(e)), [(-0.62, -0.3), (0.62, -0.3), (0.42, 0.42), (-0.2, 0.55)], 0.16, 0.04)
        q.bolt(face(e * 4.25 + Vector((0, 0, z + 0.5)), e, t, Z), 0, 0, 0, 0.13)


def build():
    b = Remake("CataclysmHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the collar: short and thick, a storm drain with copper bands, ribs and bolts
    zt(p, "Hardware", [(-6, 0.4), (-6, 3.4), (-5.7, 3.6), (-4.6, 3.3), (-4.15, 2.6), (-4.15, 0.4)])
    for z, r in ((-5.6, 3.72), (-4.6, 3.45)):
        zt(p, "Accent", [(z - 0.15, r - 0.45), (z - 0.15, r), (z, r + 0.12), (z + 0.15, r), (z + 0.15, r - 0.45)])
    for i in range(12):
        a = TAU * i / 12
        arc(p, "Secondary", FLAT, 3.15, 3.82, a - 0.15, a + 0.15, -5.42, -4.78, 0.13, 3)
        e = P2(a, 1)
        p.bolt(face(e * 3.84 + Vector((0, 0, -5.1)), P2(a + math.pi / 2, 1), Z, e), 0, 0, 0, 0.22)
    # the cup under the water, and three claws that hug the ball and carry the rollers the rings run on
    zt(p, "Accent", [(-4.2, 0.4), (-4.2, 1.5), (-3.2, 2.0), (-2.5, 2.35), (-2.3, 2.1), (-2.9, 1.4), (-3.0, 0.4)])
    for i in range(3):
        a = TAU * i / 3 + 0.5
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        v = lambda r, z: e * r + Vector((0, 0, z))
        path = [v(2.4, -4.5), v(3.5, -3.2), v(3.72, -1.2), v(3.68, 1.0), v(3.1, 3.1), v(1.9, 4.15)]
        p.bent("Hardware", path, [1.2, 0.95, 0.75, 0.7, 0.75, 0.55], 0.45, t, 0.12)
        p.bent("Accent", [c + e * 0.28 for c in path], [0.28] * 6, 0.16, t, 0.04)
        for z in (-1.0, 2.1):
            spun(p, "Gold", v(3.55, z) - t * 0.6, v(3.55, z) + t * 0.6, ring(0, 0.46, 1.2, 0.1), 16)
        p.piston(v(2.0, -4.35), v(3.5, -2.3), 0.24, 0.32)
        spun(p, "Gold", v(1.9, 3.95), v(1.9, 4.45), [(0, 0.45), (0.6, 0.4), (1, 0.12)], 12)
    # the water: a deep ball, its skin lifted in ripples
    w = b.node("water", (0, 0, 0))
    made = bmesh.new()
    bmesh.ops.create_icosphere(made, subdivisions=6, radius=R)
    for v in made.verts:
        d = v.co.normalized()
        wave = 0.09 * math.sin(d.z * 17 + 2.5 * math.sin(d.x * 4 + d.y * 3)) + 0.11 * noise.noise(d * 3.1)
        v.co = EYE + d * (R + wave)
    mesh = bpy.data.meshes.new("water")
    made.to_mesh(mesh)
    made.free()
    w.mesh["Glow"].from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    # the lower ring carries four weather fins on arms, the upper ring four wind cups on arms
    fins = b.node("fins", (0, 0, 0))
    vane_ring(fins, -1.55, "Primary", "Ivory", 1)
    for i in range(4):
        a = TAU * i / 4
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        z = Vector((0, 0, -1.55))
        pipe(fins, "Accent", [e * 4.55 + z, e * 5.75 + z], 0.17, 8, 1)
        f = face(e * 5.45 + z, t, Z, e)
        fins.slab("Ivory", f, [(-1.3, -0.95), (-0.1, -0.42), (0.6, 0), (-0.1, 0.42), (-1.3, 0.95), (-0.95, 0)], 0.22, 0.05)
        fins.slab(
            "Primary",
            f @ Matrix.Translation((0, 0, 0.08)),
            [(-1.1, -0.68), (-0.2, -0.25), (-0.2, 0.25), (-1.1, 0.68), (-0.82, 0)],
            0.22,
            0.04,
        )
        fins.slab("Gold", f, [(0.5, -0.5), (1.35, 0), (0.5, 0.5), (0.75, 0)], 0.28, 0.06)
        spun(fins, "Gold", e * 4.6 + z, e * 4.95 + z, ring(0, 0.38, 0.35, 0.07), 12)
    cups = b.node("cups", (0, 0, 0))
    vane_ring(cups, 2.0, "Secondary", "Accent", -1)
    for i in range(3):
        a = TAU * i / 3 + 0.3
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        z = Vector((0, 0, 2.0))
        tip = e * 4.95 + Vector((0, 0, 3.35))
        pipe(cups, "Accent", [e * 4.3 + z, e * 4.85 + z + Vector((0, 0, 0.45)), tip], 0.2, 8, 4)
        cups.turned(
            "Primary",
            tip - t * 0.55,
            tip + t * 0.6,
            [(0, 0.1), (0.1, 0.45), (0.35, 0.72), (0.7, 0.86), (1, 0.9), (1.0, 0.76), (0.7, 0.7), (0.3, 0.45), (0.2, 0.05)],
            24,
        )
        cups.turned("Ivory", tip + t * 0.5, tip + t * 0.72, ring(0.76, 0.99, 0.22, 0.05), 24)
        cups.turned("Gold", tip - t * 0.82, tip - t * 0.5, [(0, 0.06), (1, 0.3)], 12)
    # the ring of rain that falls between the two vane rings: slanted drops, heavy end first
    rain = b.node("rain", (0, 0, 0))
    for i in range(44):
        a = TAU * i / 44
        t = P2(a + math.pi / 2, 1)
        lift = 0.25 + 0.55 * math.sin(a * 4)
        foot = P2(a, 5.45 + 0.3 * math.sin(i * 2.4), lift - 0.45 + 0.3 * math.sin(i * 4.1))
        head = foot + t * 0.75 + Vector((0, 0, 0.55 + 0.2 * math.sin(i * 1.7)))
        spun(rain, "Glow", foot, head, [(0, 0.02), (0.12, 0.13), (0.3, 0.1), (1, 0.01)], 6)
    b.shine = dict(
        Primary=(0.55, 0.28), Secondary=(0.55, 0.34), Accent=(0.85, 0.34), Detail=(0.8, 0.32), Ivory=(0.15, 0.4), Gold=(0.75, 0.32)
    )
    b.spots["eye"] = list(EYE)
    chips(p, 30, 3, "Secondary", 0.7)
    return b


def water(point):
    """Deep at the bottom and lighter on top, with bright lines where the ripples cross. Rain drops stay light."""
    d = point - EYE
    if d.length > R + 0.4:
        return [(0.29, 0.66, 0.88), (0.62, 0.88, 1.00)], 0.6
    high = min(1, max(0, (d.z + R) / (2 * R)))
    crest = max(0, 1 - abs(noise.noise(d * 0.75 + noise.noise_vector(d * 0.5))) * 3.2)
    return [
        (0.01, 0.03, 0.16),
        (0.02, 0.19, 0.48),
        (0.06, 0.43, 0.75),
        (0.24, 0.77, 0.94),
        (0.78, 0.96, 1.00),
    ], 0.68 * high + 0.36 * crest**2


SHADES = {"Glow": lit(GLOW, water)}
