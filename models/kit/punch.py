"""The punching arm: a gorilla's arm with a shoulder guard, a short upper arm, and a forearm that gets wider toward a huge fist.

It is built in three pieces that turn at the shoulder, the elbow and the wrist. Each piece hangs down (-Z) from its own joint, and
the front is +Y. The finish is that of kit/shell.py. Every forearm belongs to one design only. Guards and fists come back in
other pairs."""

import math

import bpy
from mathutils import Matrix, Vector

from kit import armfores as f
from kit import armguards as g
from kit import armhands as h
from kit.armbase import FORE, FRONT, SIDE, UPPER, bar, hub
from kit.kit import Part, box, frame
from kit.shell import CHIPS, chips

# How the arm hangs when it rests, in degrees: the upper arm leans back and the forearm comes forward. src/shared/ArmSkin.luau
# turns the pieces from here, so the numbers there have to match.
SHOULDER, ELBOW, WRIST = -15, 34, -8
HAND = 1.22  # how much bigger the fist is than it is drawn
SHOULDER_AT = (0, -3.0, 28.0)  # in the block

# The three designs of each grade, from 1 (Junk) to 12 (Forbidden).
DESIGNS = [
    [(g.guard_scrap, f.fore_scrap, h.hand_scrap), (g.guard_dome, f.fore_drum, h.hand_mitt), (g.guard_straps, f.fore_bare, h.hand_claw)],
    [(g.guard_crate, f.fore_steps, h.hand_sledge), (g.guard_leaves, f.fore_boom, h.hand_claw), (g.guard_dome, f.fore_scoop, h.hand_mitt)],
    [(g.guard_leaves, f.fore_tube, h.hand_duster), (g.guard_wedge, f.fore_pipes, h.hand_scrap), (g.guard_straps, f.fore_slats, h.hand_mitt)],
    [(g.guard_dome, f.fore_visor, h.hand_plate), (g.guard_crate, f.fore_shield, h.hand_duster), (g.guard_disc, f.fore_baton, h.hand_ram)],
    [(g.guard_ram, f.fore_ram, h.hand_ram), (g.guard_wedge, f.fore_glacis, h.hand_duster), (g.guard_disc, f.fore_twin, h.hand_plate)],
    [(g.guard_disc, f.fore_cone, h.hand_ball), (g.guard_crate, f.fore_tower, h.hand_duster), (g.guard_leaves, f.fore_press, h.hand_plate)],
    [(g.guard_beast, f.fore_beast, h.hand_beast), (g.guard_horn, f.fore_tusks, h.hand_mitt), (g.guard_fan, f.fore_fins, h.hand_talon)],
    [(g.guard_disc, f.fore_greave, h.hand_ram), (g.guard_ram, f.fore_crater, h.hand_lava), (g.guard_shards, f.fore_ice, h.hand_crystal)],
    [(g.guard_wedge, f.fore_split, h.hand_sledge), (g.guard_fan, f.fore_flames, h.hand_beast), (g.guard_dome, f.fore_spiral, h.hand_mitt)],
    [(g.guard_shards, f.fore_meteor, h.hand_lava), (g.guard_hoops, f.fore_ribs, h.hand_bone), (g.guard_cowl, f.fore_scythe, h.hand_talon)],
    [(g.guard_judge, f.fore_judge, h.hand_judge), (g.guard_cowl, f.fore_wings, h.hand_judge), (g.guard_halo, f.fore_sun, h.hand_seal)],
    [(g.guard_wedge, f.fore_hourglass, h.hand_seal), (g.guard_horn, f.fore_jaws, h.hand_claw), (g.guard_halo, f.fore_ring, h.hand_open)],
]


def upper(p, grade, guard):
    """The ball of the shoulder and a short, thick upper arm. The body is on the left (-X)."""
    p.turned("Hardware", (-9, 0, 0), (0, 0, 0), [(0, 5.4), (0.2, 5.4), (0.25, 4.4), (0.6, 4.4), (0.65, 5.0), (1, 5.0)], 32)
    hub(p, (0, 0, 0), 6.0, 5.2)
    bar(p, (0, 0, 0), (0, 0, -UPPER), 2.9, 2.7)
    for s in (1, -1):
        p.piston((s * 2.4, -4.0, -3.5), (s * 2.4, -3.6, -UPPER + 2.2), 1.15)
    bar(p, (0, -3.8, -4.4), (0, -3.8, -2.6), 3.8, 1.5)
    bar(p, (0, -3.4, -UPPER + 1.4), (0, -3.4, -UPPER + 3.2), 3.8, 1.5)
    hub(p, (0, 0, -UPPER), 5.6, 4.6)
    guard(p, grade)


def fore(p, grade, armor):
    """The forearm: the widest part of the arm, and widest near the wrist."""
    bar(p, (0, 0, 0), (0, 0, -FORE), 3.4, 3.2)
    p.turned("Hardware", (0, 0, -FORE + 2.6), (0, 0, -FORE - 0.6), [(0, 5.4), (0.3, 6.2), (0.45, 5.4), (0.6, 6.2), (0.8, 5.6), (1, 5.0)], 32)
    armor(p, grade)


def hand(p, grade, fist):
    p.ball("Hardware", (0, 0, 0.4), 5.0)
    p.loft("Hardware", frame((0, -0.4, 0), SIDE, FRONT), [[(x * k, y * k, z) for x, y in box(-7.4, -4.4, 7.4, 4.2, 1.6)] for z, k in ((-0.4, 0.8), (-2.0, 1.0), (-9.5, 0.98))])
    fist(p, grade)


def wear(p, grade, seed):
    chips(p, CHIPS[grade - 1] // 3, seed)
    if grade < 4:
        chips(p, CHIPS[grade - 1] // 6, seed + 1, "Secondary")


def merge(p, channel, into):
    """Puts one channel into another one."""
    mesh = bpy.data.meshes.new("merged")
    p.mesh[channel].to_mesh(mesh)
    p.mesh[into].from_mesh(mesh)
    p.mesh[channel].clear()
    bpy.data.meshes.remove(mesh)


def joints():
    """Where each piece stands when the arm rests."""
    turn = lambda degrees: Matrix.Rotation(math.radians(degrees), 4, "X")
    shoulder = Matrix.Translation(SHOULDER_AT) @ turn(SHOULDER)
    elbow = shoulder @ Matrix.Translation((0, 0, -UPPER)) @ turn(ELBOW)
    wrist = elbow @ Matrix.Translation((0, 0, -FORE)) @ turn(WRIST)
    return {"Upper": shoulder, "Fore": elbow, "Hand": wrist @ Matrix.Scale(HAND, 4)}


def mirror(objects):
    """Turns a finished arm into its mirror image, for the other side of a mech."""
    for o in objects:
        o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        o.data.flip_normals()


def brace(p, grade):
    """Posts from the bones to armor that touches nothing. From grade 10 up, armor of the forearm and the hand floats on purpose."""
    ends = {"Upper": ("Upper", "Fore"), "Fore": ("Fore", "Hand"), "Hand": ("Hand", "Hand")}
    places = {piece: place.translation for piece, place in joints().items()}
    done = set()
    for _ in range(12):
        loose = [(c.split(".")[1], Vector(at)) for c, at in p.loose(True) if not c.startswith("Glow")]
        loose = [(c, at) for c, at in loose if (c == "Upper" or grade < 10) and tuple(at) not in done]
        if not loose:
            return
        piece, at = loose[0]
        done.add(tuple(at))
        a, b = (places[end] for end in ends[piece])
        share = max(0, min(1, (at - a).dot(b - a) / (b - a).length_squared)) if b != a else 0
        start = a + (b - a) * share
        # A curved plate has its middle a little inside its bend.
        p.turned(f"Hardware.{piece}", start, at + (at - start).normalized() * 1.5, [(0, 1.7), (0.3, 1.2), (0.85, 1.2), (1, 1.6)], 12)


def arm(name, grade, design):
    p = Part(name, (24, 30, 76), seed=grade * 10 + design)
    makers = {"Upper": upper, "Fore": fore, "Hand": hand}
    for i, (piece, place) in enumerate(joints().items()):
        with p.piece(piece), p.placed(place):
            makers[piece](p, grade, DESIGNS[grade - 1][design - 1][i])
            wear(p, grade, grade * 100 + design * 10 + i)
            if grade > 6:
                # An arm has at most 15 meshes, and the glow needs its own.
                merge(p, "Detail", "Hardware")
    brace(p, grade)
    return p
