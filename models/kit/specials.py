"""What the scripts of the remade missiles, seekers, drones and repair beams share, on top of `remake.py`."""

import random

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.remake import FLAT, Vector, across, bmesh
from kit.remake import __all__ as REMAKE
from kit.shell import GROOVE, SECTION

F, E2, V3 = FLAT, across, Vector

__all__ = [*REMAKE, "E2", "F", "GROOVE", "SECTION", "V3", "X_", "balance", "inset", "meshes", "rock"]


def X_(v):
    return Vector((v, 0, 0))


def meshes(loose=None):
    """Which nodes and colors go into which mesh of the game model, at most six. `loose` names the nodes that move in the game:
    {"Primary.HaloA": [("rotor", None)]}. Each of them takes the place of a color of its own, which then shares a mesh."""
    loose = loose or {}
    steel, paint = ("Detail",), ("Primary",)
    own = {"Secondary": ("Secondary", "Ivory", "Foam"), "Accent": ("Accent", "Red", "Copper", "Gold")}
    if len(loose) > 0:
        steel += own.pop("Secondary")
    if len(loose) > 1:
        paint += own.pop("Accent")
    return {
        **loose,
        "Primary": [("*", paint)],
        **{mesh: [("*", colors)] for mesh, colors in own.items()},
        "Hardware": [("*", ("Hardware", "Rock", "Void"))],
        "Detail": [("*", steel)],
        "Glow": [("*", ("Glow",))],
    }


def balance(b, name, axle="z"):
    """The game turns a rotor about the middle of its mesh. With three blades, or bent ones, that isn't the hub, and the rotor
    would wobble. Four specks around the node `name`, as far out as its blades, put it there. The mesh has to hold the node
    `keep<name>` too."""
    rotor, at = next((part, at) for node, part, at, _ in b.nodes if node == name)
    across = [i for i in range(3) if i != "xyz".index(axle)]
    far = max(abs(v.co[i]) for bm in rotor.mesh.values() for v in bm.verts for i in across)
    specks = b.node(f"keep{name}", at, soft=0)
    for i in across:
        for side in (-far, far):
            spot = Vector((0, 0, 0))
            spot[i] = side
            corners = [(spot.x, spot.y, spot.z), (spot.x + 0.03, spot.y, spot.z), (spot.x, spot.y + 0.03, spot.z)]
            specks.loft("Hardware", Matrix(), [corners, [(x, y, z + 0.03) for x, y, z in corners]])


def rock(p, place, center, size, seed, ch="Rock", sub=3):
    """A piece of a meteorite: scooped out by its fall, not round."""
    r = random.Random(seed)
    dents = [
        (Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(0.12, 0.34), r.uniform(0.35, 0.75))
        for _ in range(13)
    ]
    for v in bmesh.ops.create_icosphere(p.mesh[ch], subdivisions=sub, radius=1)["verts"]:
        d = v.co.normalized()
        k = 1.0
        for n, deep, wide in dents:
            x = (d - n).length / wide
            if x < 1:
                k -= deep * (1 - x * x)
        k = min(k, 0.98)
        q = [max(-0.82, min(0.82, d[i] * k * 1.12)) for i in range(3)]
        v.co = place @ (Vector(center) + Vector([q[i] * size[i] for i in range(3)]))
