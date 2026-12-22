"""Mosquito: a thin barrel on a patched box, and an old searchlight on a bent bracket that keeps turning toward whatever moves."""

from kit.tracker import ball, bearings, cable, case, fork, frame, jacket, lens, muzzle, pipe, receiver, start, wear

GRADE = "Junk"
MUZZLE = (0, 9.9, -1.2)
COLORS = ("#a4532a", "#5f7d8c", "#c9a13b", "#1c1d1f", "#9a9a97")


def build():
    p = start("JunkSeeker")
    with p.group("Housing"):
        receiver(p, 1, [(-9.0, 1.4, -2.4, -0.4), (-7.4, 1.9, -2.9, 0.1), (-0.4, 2.0, -2.8, 0.1), (1.4, 1.6, -2.3, -0.2)], 0.3)
    wear(p, 1)
    with p.group("Barrel"):
        muzzle(p, 0, -1.2, 0.8, 9.9, 0.72)
        jacket(p, "Secondary", 0, -1.2, 2.0, 7.0, 1.12, 4, 6)
    with p.group("Bracket"):
        fork(p, "Hardware", 0.6, 1.95, 2.25, -0.3, 0.85, 0.45)
        case(p, "Hardware", [(-0.8, 2.3, -0.4, 0.3), (1.7, 2.3, -0.4, 0.3)], corner=0.3)
    with p.group("Searchlight"):
        ball(p, "Secondary", 0.6, 1.95, 1.85)
        lens(p, 2.1, 1.95, 1.7, 1, "Primary", long=1.5)
    with p.group("Magazine"):
        p.slab("Secondary", frame((-0.75, 0, 0), (0, 1, 0), (0, 0, 1)), [(-6.6, -2.6), (-4.4, -2.6), (-4.0, -3.9), (-6.1, -3.9)], 1.5, 0.12)
        case(p, "Accent", [(-6.9, 2.05, -3.0, 0.2), (-6.2, 2.1, -3.05, 0.25)], corner=0.3)
    with p.group("Cable"):
        cable(p, [(0.5, -1.0, 2.6), (0.7, -3.2, 3.2), (0.6, -5.4, 1.8), (0.4, -6.0, -0.1)], 0.24)
        cable(p, [(-0.5, -1.0, 2.2), (-0.8, -3.0, 2.4), (-0.7, -4.6, 1.2), (-0.5, -5.0, -0.1)], 0.2, "Accent")
    with p.group("Bearings"):
        bearings(p, -3.0, -1.3)
    return p
