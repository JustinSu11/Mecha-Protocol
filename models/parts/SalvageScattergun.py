"""Hail Mary: a lever gun with one flared barrel. A big steel loop hangs under it, and its shells lie across the roof."""

from kit.scatter import case, ring
from kit.shotgun import bearings, bore, clamp, receiver, roofshells, start, tubemag, wear

GRADE = "Salvage"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#a5642f", "#8f3528", "#c9c6bd", "#17191c", "#6d6a66")


def build():
    p = start("SalvageScattergun")
    z = 1.2
    with p.group("Receiver"):
        receiver(p, 2, [(-11.6, 1.6, -1.2, 1.9), (-10.2, 2.1, -2.2, 2.7), (-3.4, 2.2, -2.2, 2.9), (-2.0, 1.9, -1.6, 2.7)], 0.25)
    wear(p, 2, 50)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.4, 11.95, 1.35, 0, z, 1.85)
        for y in (3.2, 7.4):
            ring(p, "Accent", y, y + 0.7, 1.75, 1.2, 0, z, less=0.12)
        ring(p, "Accent", 11.2, 11.95, 2.0, 1.35, 0, z, less=0.12)
    with p.group("Tube magazine"):
        tubemag(p, 6.6, -1.15, r=0.85, cap="Accent")
        case(p, "Primary", [(-1.8, 1.6, -2.3, 0.6), (2.8, 1.45, -2.2, 0.5)], corner=0.4)
        clamp(p, 5.0, 1.2, -2.0, 1.4, corner=0.4)
    with p.group("Lever loop"):
        p.horn("Accent", [(0, -5.4, -2.0), (0, -4.6, -3.6), (0, -6.0, -4.55), (0, -8.8, -4.5), (0, -10.0, -3.4), (0, -9.2, -2.0)], [0.36, 0.36, 0.36, 0.36, 0.36, 0.36], 8, wide=(1, 0, 0))
    with p.group("Bearings"):
        bearings(p, -2.8, 0.3, 1.9)
    with p.group("Shells on the roof"):
        roofshells(p, -10.0, 4, 3.3)
    return p
