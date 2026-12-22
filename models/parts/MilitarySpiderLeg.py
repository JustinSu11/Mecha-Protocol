"""Recon Crawler: desert sand and black with pale blue marks."""

from kit import spiderleg

GRADE = "Military"
COLORS = ("#a79372", "#514f48", "#a5d2ce", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("MilitarySpiderLeg", 5)
